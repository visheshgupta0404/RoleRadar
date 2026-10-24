"""Local CLI. No scheduled collection or implicit source retention."""

import argparse
import json
import logging
from pathlib import Path
import sqlite3
from urllib.error import HTTPError

from .pipeline import ingest, report
from .evaluation import evaluate, prepare, read_dataset, write_draft
from .connectors import collect
from .dedup import candidates
from .roles import PROFILES


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database", type=Path, default=Path("data/roleradar-india.sqlite")
    )
    sub = parser.add_subparsers(dest="command", required=True)
    importer = sub.add_parser(
        "import", help="import supplied postings you have permission to process"
    )
    importer.add_argument("input", type=Path)
    sub.add_parser("report", help="print latest snapshot report as JSON")
    annotation = sub.add_parser(
        "prepare-annotations", help="export unreviewed drafts from permitted local data"
    )
    annotation.add_argument("--output", type=Path, required=True)
    annotation.add_argument("--limit", type=int, default=30)
    annotation.add_argument("--role", choices=("all", *PROFILES), default="all")
    annotation.add_argument(
        "--language", choices=("all", "en-likely", "other-or-unknown"), default="all"
    )
    scorer = sub.add_parser(
        "evaluate", help="score baseline against explicitly reviewed annotations"
    )
    preflight = sub.add_parser(
        "review-readiness",
        help="check draft progress and split leakage without scoring",
    )
    preflight.add_argument("input", type=Path)
    scorer.add_argument("input", type=Path)
    scorer.add_argument("--split", choices=("development", "test"), default="test")
    scorer.add_argument(
        "--extractor", choices=("baseline", "rules", "ml"), default="baseline"
    )
    scorer.add_argument("--model", type=Path)
    comparison = sub.add_parser(
        "benchmark",
        help="compare extractors on the same reviewed split with provenance and timing",
    )
    comparison.add_argument("input", type=Path)
    comparison.add_argument("--split", choices=("development", "test"), default="test")
    comparison.add_argument("--model", type=Path)
    collector = sub.add_parser(
        "collect", help="bounded collection from reviewed public API sources"
    )
    collector.add_argument(
        "--source", choices=("himalayas", "jobtech", "remoteok"), default="himalayas"
    )
    collector.add_argument("--pages", type=int, default=2)
    joa = sub.add_parser(
        "collect-joa", help="budgeted India collection using local JOA_API_KEY"
    )
    joa.add_argument("--records", type=int, default=100)
    joa.add_argument(
        "--resume",
        action="store_true",
        help="continue a matching successful private checkpoint",
    )
    collector.add_argument(
        "--force-refresh",
        action="store_true",
        help="bypass the daily cache only when the provider permits it",
    )
    sub.add_parser(
        "duplicate-candidates",
        help="review-only lexical duplicate candidates; no auto-merge",
    )
    trainer = sub.add_parser(
        "train", help="train context classifier on reviewed development annotations"
    )
    trainer.add_argument("input", type=Path)
    trainer.add_argument("--output", type=Path, required=True)
    trainer.add_argument(
        "--allow-synthetic",
        action="store_true",
        help="tooling checks only, never human accuracy",
    )
    pairs_cmd = sub.add_parser(
        "evaluate-pairs", help="compare duplicate methods on reviewed held-out pairs"
    )
    pairs_cmd.add_argument("input", type=Path)
    pairs_cmd.add_argument("--threshold", type=float, default=0.7)
    sub.add_parser("health", help="freshness, latest fetch and database availability")
    sub.add_parser(
        "quality",
        help="India coverage, expiry completeness and source/employer concentration",
    )
    backup_cmd = sub.add_parser("backup", help="create a consistent new SQLite backup")
    backup_cmd.add_argument("output", type=Path)
    warehouse_cmd = sub.add_parser(
        "warehouse", help="typed DuckDB/Parquet export; install analytics extra"
    )
    warehouse_cmd.add_argument("output", type=Path)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        if args.command == "import":
            result = ingest(args.input, args.database)
        elif args.command == "prepare-annotations":
            result = write_draft(
                args.output,
                prepare(args.database, args.limit, args.role, args.language),
            )
        elif args.command == "review-readiness":
            from .review import readiness

            result = readiness(read_dataset(args.input))
        elif args.command == "evaluate":
            from .model import load

            result = evaluate(
                read_dataset(args.input),
                args.split,
                args.extractor,
                load(args.model) if args.model else None,
            )
        elif args.command == "benchmark":
            from .benchmark import benchmark
            from .model import load

            result = benchmark(
                read_dataset(args.input),
                args.split,
                load(args.model) if args.model else None,
            )
        elif args.command == "collect-joa":
            from .joa import collect_joa

            result = collect_joa(args.database, args.records, resume=args.resume)
        elif args.command == "collect":
            result = collect(
                args.database,
                args.source,
                args.pages,
                respect_cache=not args.force_refresh,
            )
        elif args.command == "duplicate-candidates":
            result = {
                "candidates": candidates(report(args.database)["postings"]),
                "decision": "human_review_required",
            }
        elif args.command == "train":
            from .model import train

            artifact = train(read_dataset(args.input), args.allow_synthetic)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as output:
                json.dump(artifact, output, indent=2)
            result = {
                "status": artifact["status"],
                "training_records": artifact["training_records"],
                "label_provenance": artifact["label_provenance"],
            }
        elif args.command == "quality":
            from .quality import quality

            result = quality(args.database)
        elif args.command in ("health", "backup", "warehouse"):
            from .operations import health, backup, warehouse

            result = (
                health(args.database)
                if args.command == "health"
                else backup(args.database, args.output)
                if args.command == "backup"
                else warehouse(args.database, args.output)
            )
        elif args.command == "evaluate-pairs":
            from .pair_evaluation import evaluate_pairs

            result = evaluate_pairs(read_dataset(args.input), args.threshold)
        else:
            result = report(args.database)
    except (ValueError, OSError, sqlite3.Error, ImportError) as exc:
        # Do not log document text, paths, credentials, or source payloads.
        logging.error(
            json.dumps(
                {
                    "event": "command_failed",
                    "command": args.command,
                    "error_type": type(exc).__name__,
                    **({"http_status": exc.code} if isinstance(exc, HTTPError) else {}),
                }
            )
        )
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
