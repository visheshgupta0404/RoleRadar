"""Small transient feed audit. Never persists feed payloads or descriptions."""

import argparse
import json
import re
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from pathlib import Path

SOURCES = {
    "remoteok": "https://remoteok.com/api",
    "arbeitnow": "https://www.arbeitnow.com/api/job-board-api",
}


def fetch(url):
    for attempt in range(3):
        try:
            with urlopen(
                Request(
                    url,
                    headers={
                        "User-Agent": "JobSkillIntelligence-Feasibility/0.1",
                        "Accept": "application/json",
                    },
                ),
                timeout=30,
            ) as response:
                payload = response.read(10_000_001)
                if len(payload) > 10_000_000:
                    raise ValueError("Response exceeds audit size bound")
                return json.loads(payload)
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            time.sleep(
                min(
                    10,
                    max(
                        2**attempt,
                        int(exc.headers.get("Retry-After", "0"))
                        if exc.headers.get("Retry-After", "").isdigit()
                        else 0,
                    ),
                )
            )
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def summarize(source, payload):
    rows = (
        [r for r in payload if isinstance(r, dict) and r.get("id")]
        if source == "remoteok"
        else payload["data"]
    )
    if not rows:
        raise ValueError("No job records; possible schema change")
    lengths = [len(r.get("description") or "") for r in rows]
    titles = [str(r.get("position", r.get("title", ""))) for r in rows]
    # Candidate counts only: language, role, geography and seniority require review.
    de = [
        i
        for i, title in enumerate(titles)
        if re.search(r"\bdata\s+engineer(?:ing)?\b", title, re.I)
    ]
    ml = [
        i
        for i, title in enumerate(titles)
        if re.search(r"\b(?:machine learning|ML)\s+engineer(?:ing)?\b", title, re.I)
    ]
    ids = [str(r.get("id", r.get("slug", ""))) for r in rows]
    dates = [str(r.get("date", r.get("created_at", ""))) for r in rows]
    return {
        "records": len(rows),
        "nonempty_descriptions": sum(n > 0 for n in lengths),
        "raw_html_length_min": min(lengths),
        "raw_html_length_max": max(lengths),
        "raw_html_over_5000": sum(n > 5000 for n in lengths),
        "de_title_candidates": len(de),
        "ml_title_candidates": len(ml),
        "missing_location": sum(not r.get("location") for r in rows),
        "missing_source_id": sum(not x for x in ids),
        "duplicate_source_ids": len(ids) - len(set(ids)),
        "missing_posted_date": sum(not x for x in dates),
        "date_field": "date (ISO string)"
        if source == "remoteok"
        else "created_at (epoch seconds)",
        "next_page_present": bool(payload.get("links", {}).get("next"))
        if isinstance(payload, dict)
        else None,
        "pagination_followed": False,
        "completeness": "unverified; HTML length is not completeness",
        "eligible_geography": "unverified; no target country supplied",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="audit/latest.json")
    args = parser.parse_args()
    report = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "scope": "one response per source; aggregate only",
        "sources": {},
    }
    for source, url in SOURCES.items():
        try:
            report["sources"][source] = {
                "url": url,
                "status": "ok",
                **summarize(source, fetch(url)),
            }
        except Exception as exc:
            report["sources"][source] = {
                "url": url,
                "status": "failed",
                "error_type": type(exc).__name__,
            }
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return int(any(r["status"] != "ok" for r in report["sources"].values()))


if __name__ == "__main__":
    raise SystemExit(main())
