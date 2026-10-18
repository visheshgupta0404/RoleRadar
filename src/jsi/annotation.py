"""Local annotation persistence with optimistic concurrency and revision history."""

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
import threading

from .evaluation import _validated
from .locking import exclusive


class ConflictError(ValueError):
    pass


class AnnotationStore:
    def __init__(self, path: Path):
        self.path = path
        self.lock = threading.Lock()

    def read(self) -> dict:
        payload = self.path.read_bytes()
        if len(payload) > 10_000_000:
            raise ValueError("annotation input exceeds 10 MB")
        data = json.loads(payload.decode("utf-8-sig"))
        if not isinstance(data.get("records"), list):
            raise ValueError("annotation file has no records")
        digest = hashlib.sha256(payload).hexdigest()
        return {"dataset": data, "revision": digest}

    def save(self, payload: dict) -> dict:
        if not isinstance(payload, dict) or set(payload) != {
            "revision",
            "record_id",
            "changes",
        }:
            raise ValueError("invalid annotation request")
        with self.lock, exclusive(self.path.with_suffix(".annotation.lock")):
            current = self.read()
            if payload["revision"] != current["revision"]:
                raise ConflictError("annotations changed; reload before saving")
            data = current["dataset"]
            record = next(
                (r for r in data["records"] if r["id"] == payload["record_id"]), None
            )
            changes = payload["changes"]
            allowed = {
                "annotator",
                "reviewed",
                "split",
                "cluster_id",
                "minutes_spent",
                "labels",
                "notes",
            }
            if (
                record is None
                or not isinstance(changes, dict)
                or set(changes) - allowed
            ):
                raise ValueError("unknown record or unsupported changes")
            updated = {**record, **changes}
            if type(updated.get("reviewed")) is not bool:
                raise ValueError("reviewed must be a boolean")
            updated["annotation_type"] = (
                "human" if updated.get("reviewed") is True else "unreviewed"
            )
            updated["reviewed_at"] = (
                datetime.now(timezone.utc).isoformat()
                if updated.get("reviewed")
                else None
            )
            if updated.get("minutes_spent") is not None and (
                type(updated["minutes_spent"]) not in (float, int)
                or not 0 <= updated["minutes_spent"] <= 1440
            ):
                raise ValueError("invalid annotation duration")
            if (
                not isinstance(updated.get("notes", ""), str)
                or len(updated.get("notes", "")) > 5000
            ):
                raise ValueError("invalid notes")
            # Draft spans are validated without inventing persisted label provenance.
            checked = deepcopy(updated)
            if not checked.get("reviewed"):
                checked.update(
                    reviewed=True,
                    annotation_type="synthetic",
                    annotator="draft-validation",
                    cluster_id=checked.get("cluster_id") or checked["id"],
                )
            _validated({"schema_version": 1, "records": [checked]})
            record.update(updated)
            # A digest-named history snapshot is immutable and safe to create once.
            history = self.path.parent / ".annotation-history"
            history.mkdir(exist_ok=True)
            previous = history / (current["revision"] + ".json")
            if not previous.exists():
                with previous.open("xb") as output:
                    output.write(self.path.read_bytes())
            fd, temporary = tempfile.mkstemp(dir=self.path.parent, suffix=".json")
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as output:
                    json.dump(data, output, indent=2)
                    output.write("\n")
                    output.flush()
                    os.fsync(output.fileno())
                os.replace(temporary, self.path)
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
            return self.read()
