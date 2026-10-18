"""Validated, source-independent posting contract."""

from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlsplit


def timestamp(value: str) -> str:
    """Require an explicit timezone and normalize to UTC."""
    if not isinstance(value, str):
        raise ValueError("timestamp must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("invalid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat(timespec="microseconds")


@dataclass(frozen=True)
class Posting:
    source: str
    source_id: str
    title: str
    company: str
    description: str
    observed_at: str
    location: str = "unknown"
    posted_at: str | None = None
    url: str = ""
    expires_at: str | None = None
    countries: tuple[str, ...] = ()
    work_mode: str = "unknown"

    @classmethod
    def from_dict(cls, row: dict) -> "Posting":
        if not isinstance(row, dict):
            raise ValueError("posting must be an object")
        required = (
            "source",
            "source_id",
            "title",
            "company",
            "description",
            "observed_at",
        )
        for key in required:
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"{key} must be a nonempty string")
            maximum = 2_000_000 if key == "description" else 2000
            if len(row[key]) > maximum:
                raise ValueError(f"{key} exceeds its length limit")
        location = row.get("location", "unknown")
        if not isinstance(location, str) or not location.strip():
            raise ValueError("location must be a nonempty string or omitted")
        url = row.get("url", "")
        if not isinstance(url, str) or (
            url
            and (
                urlsplit(url).scheme not in ("https", "http")
                or not urlsplit(url).hostname
                or urlsplit(url).username
                or any(c.isspace() or ord(c) < 32 for c in url)
            )
        ):
            raise ValueError("url must be an HTTP(S) source link without credentials")
        countries = row.get("countries", [])
        if (
            not isinstance(countries, (list, tuple))
            or len(countries) > 250
            or any(
                not isinstance(c, str) or not c.strip() or len(c) > 100
                for c in countries
            )
        ):
            raise ValueError("countries must be a bounded list of country labels")
        work_mode = row.get("work_mode", "unknown")
        if work_mode not in ("unknown", "remote", "hybrid", "onsite"):
            raise ValueError("invalid work mode")
        return cls(
            **{key: row[key].strip() for key in required if key != "observed_at"},
            observed_at=timestamp(row["observed_at"]),
            location=location.strip(),
            posted_at=timestamp(row["posted_at"])
            if row.get("posted_at") is not None
            else None,
            url=url,
            expires_at=timestamp(row["expires_at"])
            if row.get("expires_at") is not None
            else None,
            countries=tuple(sorted({c.strip() for c in countries})),
            work_mode=work_mode,
        )
