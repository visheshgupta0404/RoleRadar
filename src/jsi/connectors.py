"""Bounded public-feed adapters. Only canonical job fields are retained."""

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen

from .contracts import timestamp
from .pipeline import ingest_rows
from .storage import connect
from .locking import exclusive

SOURCES = {
    "joa": {
        "url": "https://api.jobopportunitiesapi.org/v1/jobs",
        "name": "Job Opportunities API",
        "credit": "Data: Job Opportunities API",
        "attribution": "https://jobopportunitiesapi.org",
        "license": "API terms permit retained analysis/display within the account's record allowance",
        "geography": "India only; source-published country required; work arrangements vary",
    },
    "himalayas": {
        "url": "https://himalayas.app/jobs/api/search",
        "name": "Himalayas",
        "attribution": "https://himalayas.app",
        "license": "API attribution terms; no redistribution to third-party aggregators",
        "geography": "Remote roles explicitly listing India; not the entire Indian market",
    },
    "jobtech": {
        "url": "https://jobsearch.api.jobtechdev.se/search",
        "name": "Arbetsförmedlingen / JobTech",
        "attribution": "https://data.jobtechdev.se/dataset/job-ads/",
        "license": "CC0",
        "geography": "Sweden-focused",
    },
    "remoteok": {
        "url": "https://remoteok.com/api",
        "name": "Remote OK",
        "attribution": "https://remoteok.com",
        "license": "API use with source links",
        "geography": "Remote listings; eligibility varies",
    },
}
RELEVANT = re.compile(
    r"\b(data\s+engineer(?:ing)?|(?:machine learning|ml|ai)\s+engineer(?:ing)?)\b", re.I
)


class _NoCredentialRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(
            req.full_url, code, "authenticated redirect refused", headers, fp
        )


def fetch_json(url: str, attempts: int = 3, *, headers: dict | None = None):
    for attempt in range(attempts):
        try:
            opener = build_opener(_NoCredentialRedirect()).open if headers else urlopen
            with opener(
                Request(
                    url,
                    headers={
                        "User-Agent": "RoleRadar/0.3 personal-research",
                        "Accept": "application/json",
                        **(headers or {}),
                    },
                ),
                timeout=20,
            ) as response:
                payload = response.read(10_000_001)
                if len(payload) > 10_000_000:
                    raise ValueError("feed exceeds 10 MB response bound")
                return json.loads(payload)
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == attempts - 1:
                raise
            retry = exc.headers.get("Retry-After", "")
            delay = 2**attempt
            if retry:
                try:
                    delay = max(delay, int(retry))
                except ValueError:
                    delay = max(
                        delay,
                        (
                            parsedate_to_datetime(retry) - datetime.now(timezone.utc)
                        ).total_seconds(),
                    )
            if delay > 30:
                raise  # Defer the run rather than violate a long server-requested wait.
            time.sleep(delay)
        except (URLError, TimeoutError):
            if attempt == attempts - 1:
                raise
            time.sleep(2**attempt)


def _posted(value):
    try:
        return timestamp(value) if value else None
    except ValueError:
        return None  # Do not guess the timezone of source-local timestamps.


def normalize(source: str, payload, observed_at: str) -> list[dict]:
    if source == "himalayas":
        if not isinstance(payload, dict) or not isinstance(payload.get("jobs"), list):
            raise ValueError("Himalayas schema changed")
        rows = []
        now = datetime.fromisoformat(observed_at).timestamp()
        for row in payload["jobs"]:
            if not isinstance(row, dict):
                raise ValueError("invalid job object")
            title = row.get("title", "")
            if not isinstance(title, str) or not RELEVANT.search(title):
                continue
            countries = row.get("locationRestrictions")
            # Empty worldwide lists, APAC, unknown, and timezone-only matches are excluded.
            if not isinstance(countries, list) or not any(
                isinstance(c, str) and c.strip().casefold() in ("india", "in")
                for c in countries
            ):
                continue
            zones = row.get("timezoneRestrictions", [])
            if not isinstance(zones, list):
                raise ValueError("invalid timezone restrictions")
            if zones and 5.5 not in zones:
                continue
            expiry = row.get("expiryDate")
            if isinstance(expiry, (int, float)) and expiry <= now:
                continue
            description, identity = row.get("description"), row.get("guid")
            if (
                not isinstance(description, str)
                or not description.strip()
                or not identity
            ):
                raise ValueError(
                    "relevant posting missing full description or identity"
                )
            posted = row.get("pubDate")
            rows.append(
                {
                    "source": source,
                    "source_id": identity,
                    "title": title,
                    "company": row.get("companyName") or "Unknown employer",
                    "description": description,
                    "location": "Remote, India",
                    "observed_at": observed_at,
                    "posted_at": datetime.fromtimestamp(
                        posted, timezone.utc
                    ).isoformat()
                    if isinstance(posted, (int, float))
                    else None,
                    "url": row.get("applicationLink") or identity,
                    "expires_at": datetime.fromtimestamp(
                        expiry, timezone.utc
                    ).isoformat()
                    if type(expiry) in (int, float)
                    else None,
                    "countries": countries,
                    "work_mode": "remote",
                }
            )
        return rows
    if source == "jobtech":
        if not isinstance(payload, dict) or not isinstance(payload.get("hits"), list):
            raise ValueError("JobTech schema changed")
        raw = payload["hits"]
    else:
        if not isinstance(payload, list):
            raise ValueError("Remote OK schema changed")
        raw = [row for row in payload if isinstance(row, dict) and row.get("id")]
    rows = []
    for row in raw:
        title = row.get("headline" if source == "jobtech" else "position", "")
        if not isinstance(title, str) or not RELEVANT.search(title):
            continue
        if source == "jobtech":
            description = (row.get("description") or {}).get("text", "")
            location = (
                ", ".join(
                    filter(
                        None,
                        [
                            (row.get("workplace_address") or {}).get("city"),
                            (row.get("workplace_address") or {}).get("country"),
                        ],
                    )
                )
                or "unknown"
            )
            company = (row.get("employer") or {}).get("name", "Unknown employer")
            url = row.get("webpage_url", "")
            posted = _posted(row.get("publication_date"))
        else:
            description, company = (
                row.get("description", ""),
                row.get("company", "Unknown employer"),
            )
            location, url, posted = (
                row.get("location") or "unknown",
                row.get("url", ""),
                _posted(row.get("date")),
            )
        if not description or not row.get("id"):
            raise ValueError("relevant posting has missing description or identity")
        rows.append(
            {
                "source": source,
                "source_id": str(row["id"]),
                "title": title,
                "company": company,
                "description": description,
                "location": location,
                "observed_at": observed_at,
                "posted_at": posted,
                "url": url,
            }
        )
    return rows


def collect(
    database: Path,
    source: str = "himalayas",
    pages: int = 2,
    fetcher=fetch_json,
    *,
    respect_cache: bool = True,
) -> dict:
    if source == "joa":
        raise ValueError("use collect-joa with an explicit record budget")
    if source not in SOURCES or not 1 <= pages <= 5:
        raise ValueError("unknown source or invalid page limit (1–5)")
    with exclusive(database.with_suffix(".collect.lock")):
        if respect_cache and source == "himalayas":
            with connect(database) as db:
                previous = db.execute(
                    "SELECT finished_at FROM fetch_runs WHERE source=? AND status='success' ORDER BY id DESC LIMIT 1",
                    (source,),
                ).fetchone()
            if (
                previous
                and (
                    datetime.now(timezone.utc)
                    - datetime.fromisoformat(previous["finished_at"])
                ).total_seconds()
                < 86400
            ):
                return {
                    "status": "cached",
                    "source": source,
                    "reason": "provider_daily_cache",
                    "fetched": False,
                }
        return _collect(database, source, pages, fetcher)


def _collect(database: Path, source: str, pages: int, fetcher) -> dict:
    if source not in SOURCES or not 1 <= pages <= 5:
        raise ValueError("unknown source or invalid page limit (1–5)")
    started = datetime.now(timezone.utc).isoformat(timespec="microseconds")
    query = '"data engineer" OR "machine learning engineer" OR "ML engineer" OR "AI engineer"'
    with connect(database) as db, db:
        run_id = db.execute(
            "INSERT INTO fetch_runs(source,started_at,status,query) VALUES(?,?,'running',?)",
            (
                source,
                started,
                "India explicit; worldwide excluded; DE/ML/AI title cohort"
                if source == "himalayas"
                else query
                if source == "jobtech"
                else "latest API feed",
            ),
        ).lastrowid
    rows, pages_read, received = [], 0, 0
    started_clock = time.perf_counter()
    metrics = {"page_limit_per_query": pages, "bounded_sample": True}
    try:
        requests = [(None, page) for page in range(pages if source == "jobtech" else 1)]
        if source == "himalayas":
            requests = [
                (term, page)
                for term in (
                    "data engineer",
                    "machine learning engineer",
                    "ML engineer",
                    "AI engineer",
                )
                for page in range(pages)
            ]
        completed_terms = set()
        for term, page in requests:
            if term is not None and term in completed_terms:
                continue
            url = SOURCES[source]["url"]
            if source == "himalayas":
                url += "?" + urlencode(
                    {
                        "q": term,
                        "country": "IN",
                        "exclude_worldwide": "true",
                        "sort": "relevant",
                        "page": page + 1,
                    }
                )
                if pages_read:
                    time.sleep(1)  # Provider asks for bounded, daily cached collection.
            if source == "jobtech":
                # Search is candidate retrieval; title matching applies after retrieval.
                url += "?" + urlencode({"q": query, "limit": 100, "offset": page * 100})
            payload = fetcher(url)
            received += (
                len(payload.get("jobs", []))
                if source == "himalayas"
                else len(payload.get("hits", []))
                if source == "jobtech"
                else max(0, len(payload) - 1)
            )
            rows.extend(normalize(source, payload, started))
            pages_read += 1
            if source == "himalayas" and len(payload["jobs"]) < payload.get(
                "limit", 20
            ):
                completed_terms.add(term)
            if source == "jobtech" and len(payload["hits"]) < 100:
                break
        # Source pagination must complete within this bounded run before any postings commit.
        unique = {}
        for row in rows:
            key = row["source_id"]
            if key in unique and unique[key] != row:
                raise ValueError(
                    "source changed within paginated snapshot; retry later"
                )
            unique[key] = row
        result = (
            ingest_rows(list(unique.values()), database)
            if unique
            else {"records_received": 0, "observations_inserted": 0}
        )
        metrics.update(
            pages_read=pages_read,
            retrieved_records=received,
            relevant_occurrences=len(rows),
            query_overlap_removed=len(rows) - len(unique),
            duration_seconds=round(time.perf_counter() - started_clock, 3),
        )
        with connect(database) as db, db:
            db.execute(
                "UPDATE fetch_runs SET finished_at=?, status='success', records_received=?, observations_inserted=?,metrics_json=? WHERE id=?",
                (
                    datetime.now(timezone.utc).isoformat(),
                    result["records_received"],
                    result["observations_inserted"],
                    json.dumps(metrics),
                    run_id,
                ),
            )
        return {
            "source": source,
            "run_id": run_id,
            "pages_read": pages_read,
            "status": "success",
            "coverage": metrics,
            **result,
        }
    except Exception as exc:
        metrics.update(
            pages_read=pages_read,
            retrieved_records=received,
            duration_seconds=round(time.perf_counter() - started_clock, 3),
        )
        with connect(database) as db, db:
            db.execute(
                "UPDATE fetch_runs SET finished_at=?,status='failed',error_type=?,metrics_json=? WHERE id=?",
                (
                    datetime.now(timezone.utc).isoformat(),
                    type(exc).__name__,
                    json.dumps(metrics),
                    run_id,
                ),
            )
        raise
