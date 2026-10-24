"""Run the release checks without fetching jobs or generating human labels."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import re
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=Path("work/verification/latest.json")
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    node = shutil.which("node")
    if not node:
        parser.error(
            "Node.js is required for frontend checks; install it before release verification"
        )
    checks = [
        (
            "python_lint",
            [
                sys.executable,
                "-m",
                "ruff",
                "check",
                "src",
                "tests",
                "scripts/verify.py",
                "scripts/verify_snapshot.py",
            ],
        ),
        (
            "python_format",
            [
                sys.executable,
                "-m",
                "ruff",
                "format",
                "--check",
                "src",
                "tests",
                "scripts/verify.py",
                "scripts/verify_snapshot.py",
            ],
        ),
        (
            "python_and_real_http_tests",
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        ),
        ("frontend_calculations", [node, "tests/frontend-insights.cjs"]),
        ("product_js_syntax", [node, "--check", "src/jsi/static/app.js"]),
        ("job_summary_js_syntax", [node, "--check", "src/jsi/static/job-summary.js"]),
        ("navigation_js_syntax", [node, "--check", "src/jsi/static/navigation.js"]),
        ("role_tools_js_syntax", [node, "--check", "src/jsi/static/role-tools.js"]),
        ("exports_js_syntax", [node, "--check", "src/jsi/static/exports.js"]),
        ("flow_js_syntax", [node, "--check", "src/jsi/static/flow.js"]),
        ("annotation_js_syntax", [node, "--check", "src/jsi/static/annotation.js"]),
        (
            "annotation_text_js_syntax",
            [node, "--check", "src/jsi/static/annotation-text.js"],
        ),
        (
            "synthetic_benchmark",
            [
                sys.executable,
                "-m",
                "jsi.cli",
                "benchmark",
                "examples/annotations.synthetic.json",
            ],
        ),
    ]
    results = []
    for name, command in checks:
        started = time.perf_counter()
        process = subprocess.run(
            command,
            cwd=root,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=180,
        )
        result = {
            "name": name,
            "passed": process.returncode == 0,
            "duration_seconds": round(time.perf_counter() - started, 3),
        }
        if name == "python_and_real_http_tests":
            output = process.stdout + process.stderr
            count = re.search(r"Ran (\d+) tests", output)
            skipped = re.search(r"skipped=(\d+)", output)
            result["test_count"] = int(count.group(1)) if count else None
            result["skipped_tests"] = int(skipped.group(1)) if skipped else 0
            if result["skipped_tests"]:
                result["passed"] = False
        if not result["passed"]:
            result["diagnostic_tail"] = (process.stdout + process.stderr)[-4000:]
        results.append(result)
        print(f"{name}: {'PASS' if result['passed'] else 'FAIL'}", flush=True)
    digest = hashlib.sha256()
    for folder in ("src", "tests", "scripts"):
        for path in sorted((root / folder).rglob("*")):
            if (
                path.is_file()
                and "__pycache__" not in path.parts
                and path.suffix
                in (".py", ".js", ".cjs", ".html", ".css", ".ps1", ".json")
            ):
                digest.update(str(path.relative_to(root)).replace("\\", "/").encode())
                digest.update(path.read_bytes())
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "python": sys.version.split()[0],
        "source_sha256": digest.hexdigest(),
        "checks": results,
        "passed": all(c["passed"] for c in results),
        "scope": "software verification; synthetic benchmark is not real-data ML accuracy",
    }
    destination = root / args.output
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
