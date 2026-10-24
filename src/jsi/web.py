"""Loopback development server and WSGI application for RoleRadar."""

import argparse
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
import os
from pathlib import Path
import sqlite3
import secrets
import time
import uuid
from urllib.parse import parse_qs, urlsplit
from .pipeline import ingest
from .product import dashboard, catalog_metadata
from .operations import health
from .annotation import AnnotationStore, ConflictError
from .extraction import TAXONOMY
from .quality import quality
from .review import readiness
from .locking import BusyError
from . import __version__
from .roles import public_catalog

MAX_ANNOTATION_BODY = 100_000

ASSETS = Path(__file__).parent / "static"
FILES = {
    "/": ("index.html", "text/html"),
    "/profile": ("index.html", "text/html"),
    "/report": ("index.html", "text/html"),
    "/skills": ("index.html", "text/html"),
    "/jobs": ("index.html", "text/html"),
    "/about": ("index.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/navigation.js": ("navigation.js", "text/javascript"),
    "/role-tools.js": ("role-tools.js", "text/javascript"),
    "/exports.js": ("exports.js", "text/javascript"),
    "/flow.js": ("flow.js", "text/javascript"),
    "/flow.css": ("flow.css", "text/css"),
    "/insights.js": ("insights.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
    "/roleradar-logo.svg": ("roleradar-logo.svg", "image/svg+xml"),
    "/annotate": ("annotate.html", "text/html"),
    "/annotation.js": ("annotation.js", "text/javascript"),
    "/annotation-text.js": ("annotation-text.js", "text/javascript"),
    "/job-summary.js": ("job-summary.js", "text/javascript"),
}
HEADERS = [
    ("Cache-Control", "no-store"),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    (
        "Content-Security-Policy",
        "default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
    ),
]


def dispatch(database: Path, path: str, query: str):
    if path == "/roles.js":
        return (
            200,
            ("const RoleRadarRoles=" + json.dumps(public_catalog()) + ";").encode(),
            "text/javascript",
        )
    if path == "/api/live":
        return (
            200,
            json.dumps(
                {"product": "RoleRadar", "version": __version__, "status": "alive"}
            ).encode(),
            "application/json",
        )
    if path == "/api/catalog":
        try:
            return (
                200,
                json.dumps(catalog_metadata(database)).encode(),
                "application/json",
            )
        except (ValueError, sqlite3.Error, OSError):
            return 503, b'{"error":"catalog_unavailable"}', "application/json"
    if path == "/api/quality":
        try:
            return 200, json.dumps(quality(database)).encode(), "application/json"
        except (ValueError, sqlite3.Error, OSError):
            return 503, b'{"error":"quality_unavailable"}', "application/json"
    if path in FILES:
        filename, mime = FILES[path]
        return 200, (ASSETS / filename).read_bytes(), mime
    if path == "/api/health":
        try:
            state = health(database)
        except (ValueError, OSError, sqlite3.Error):
            return (
                503,
                b'{"status":"unavailable","reason":"database_unreadable"}',
                "application/json",
            )
        return (
            (503 if state["status"] in ("unavailable", "empty") else 200),
            json.dumps(state).encode(),
            "application/json",
        )
    if path == "/api/report":
        if not database.is_file():
            return 503, b'{"error":"database_missing"}', "application/json"
        try:
            params = parse_qs(query, max_num_fields=20)
            allowed = {
                "role",
                "location",
                "source",
                "work_mode",
                "view",
                "level",
                "language",
                "requirement",
                "extractor",
                "deduplicate",
            }
            if set(params) - allowed or any(
                len(value) != 1 for value in params.values()
            ):
                raise ValueError("invalid query parameters")
            kwargs = {
                key: value[0]
                for key, value in params.items()
                if key not in ("deduplicate", "view")
            }
            if "deduplicate" in params:
                if params["deduplicate"][0] not in ("true", "false"):
                    raise ValueError("invalid boolean")
                kwargs["deduplicate"] = params["deduplicate"][0] == "true"
            view = params.get("view", ["full"])[0]
            if view not in ("full", "product"):
                raise ValueError("unsupported report view")
            result = dashboard(database, market="india", **kwargs)
            if view == "product":
                for posting in result["postings"]:
                    posting.pop("mentions", None)
                    for mention in posting["visible_mentions"]:
                        mention.pop("context", None)
            result["response_view"] = view
            return (
                200,
                json.dumps(result, separators=(",", ":")).encode(),
                "application/json",
            )
        except ValueError:
            return 400, b'{"error":"invalid_filters"}', "application/json"
        except (OSError, sqlite3.Error):
            return 503, b'{"error":"data_unavailable"}', "application/json"
    return 404, b'{"error":"not_found"}', "application/json"


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, database: Path, **kwargs):
        self.database = database
        super().__init__(*args, **kwargs)

    def log_message(self, format, *args):
        pass

    def do_GET(self):
        hosts = {
            f"127.0.0.1:{self.server.server_port}",
            f"localhost:{self.server.server_port}",
        }
        if self.headers.get("Host") not in hosts:
            status, body, mime = (
                403,
                b'{"error":"host_not_allowed"}',
                "application/json",
            )
        else:
            parsed = urlsplit(self.path)
            status, body, mime = dispatch(self.database, parsed.path, parsed.query)
        self.send_response(status)
        for key, value in HEADERS:
            self.send_header(key, value)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def create_server(database: Path, port: int = 8765):
    return ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, database=database))


def create_app(database: Path, allowed_hosts=None, annotation_path: Path | None = None):
    allowed_hosts = set(allowed_hosts or ("localhost", "127.0.0.1"))
    store = AnnotationStore(annotation_path) if annotation_path else None
    csrf_token = secrets.token_urlsafe(32)

    def application(environ, start_response):
        started = time.perf_counter()
        request_id = uuid.uuid4().hex
        host = environ.get("HTTP_HOST", "").split(":")[0].lower()
        if host not in allowed_hosts:
            status, body, mime = (
                403,
                b'{"error":"host_not_allowed"}',
                "application/json",
            )
        elif environ.get("REQUEST_METHOD") not in ("GET", "HEAD") and not (
            environ.get("REQUEST_METHOD") == "POST"
            and environ.get("PATH_INFO") == "/api/annotations"
            and store is not None
        ):
            status, body, mime = (
                405,
                b'{"error":"method_not_allowed"}',
                "application/json",
            )
        elif environ.get("PATH_INFO") == "/api/annotations" and store is not None:
            try:
                method = environ.get("REQUEST_METHOD")
                if method in ("GET", "HEAD"):
                    result = store.read()
                elif method == "POST":
                    origin = environ.get("HTTP_ORIGIN")
                    host_header = environ.get("HTTP_HOST", "")
                    if origin not in (
                        None,
                        "http://" + host_header,
                        "https://" + host_header,
                    ) or not secrets.compare_digest(
                        environ.get("HTTP_X_ROLERADAR_TOKEN", ""), csrf_token
                    ):
                        raise PermissionError("invalid origin or token")
                    length = int(environ.get("CONTENT_LENGTH") or 0)
                    if (
                        not 0 < length <= MAX_ANNOTATION_BODY
                        or environ.get("CONTENT_TYPE") != "application/json"
                    ):
                        raise ValueError("invalid body")
                    result = store.save(json.loads(environ["wsgi.input"].read(length)))
                else:
                    raise ValueError("unsupported method")
                result.update(
                    csrf_token=csrf_token,
                    taxonomy=sorted(TAXONOMY),
                    review_summary=readiness(result["dataset"]),
                )
                status, body, mime = (
                    200,
                    json.dumps(result).encode(),
                    "application/json",
                )
            except (ConflictError, BusyError):
                status, body, mime = (
                    409,
                    b'{"error":"revision_conflict"}',
                    "application/json",
                )
            except PermissionError:
                status, body, mime = 403, b'{"error":"forbidden"}', "application/json"
            except (ValueError, OSError, KeyError, TypeError):
                status, body, mime = (
                    400,
                    b'{"error":"invalid_annotation"}',
                    "application/json",
                )
        elif environ.get("REQUEST_METHOD") not in ("GET", "HEAD"):
            status, body, mime = (
                405,
                b'{"error":"method_not_allowed"}',
                "application/json",
            )
        else:
            try:
                status, body, mime = dispatch(
                    database,
                    environ.get("PATH_INFO", "/"),
                    environ.get("QUERY_STRING", ""),
                )
            except Exception as exc:
                logging.error(
                    json.dumps(
                        {"event": "request_failed", "error_type": type(exc).__name__}
                    )
                )
                status, body, mime = (
                    500,
                    b'{"error":"internal_error"}',
                    "application/json",
                )
        phrases = {
            200: "OK",
            400: "Bad Request",
            403: "Forbidden",
            404: "Not Found",
            405: "Method Not Allowed",
            409: "Conflict",
            500: "Internal Server Error",
            503: "Service Unavailable",
        }
        start_response(
            f"{status} {phrases[status]}",
            HEADERS
            + [
                ("Content-Type", mime + "; charset=utf-8"),
                ("Content-Length", str(len(body))),
                ("X-Request-ID", request_id),
            ],
        )
        logging.info(
            json.dumps(
                {
                    "event": "http_request",
                    "request_id": request_id,
                    "method": environ.get("REQUEST_METHOD"),
                    "status": status,
                    "duration_ms": round((time.perf_counter() - started) * 1000, 2),
                    "response_bytes": len(body),
                }
            )
        )
        return [b"" if environ.get("REQUEST_METHOD") == "HEAD" else body]

    return application


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database",
        type=Path,
        default=Path(
            os.environ.get("ROLERADAR_DATABASE", "data/roleradar-india.sqlite")
        ),
    )
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8765")))
    parser.add_argument("--demo", action="store_true")
    parser.add_argument(
        "--production",
        action="store_true",
        help="serve via optional Waitress WSGI server",
    )
    parser.add_argument(
        "--annotations",
        type=Path,
        help="enable local human annotation API for a prepared draft",
    )
    args = parser.parse_args()
    if args.demo:
        args.database = args.database.parent / "roleradar-demo.sqlite"
        ingest(Path(__file__).parent / "fixtures" / "demo.json", args.database)
    elif not args.database.is_file():
        parser.error(
            "database not found; import/collect permitted postings first, or use --demo"
        )
    if args.production or args.annotations:
        from waitress import serve

        hosts = os.environ.get("ROLERADAR_ALLOWED_HOSTS", "localhost,127.0.0.1").split(
            ","
        )
        host = os.environ.get("ROLERADAR_BIND", "127.0.0.1")
        if args.annotations and host not in ("127.0.0.1", "localhost", "::1"):
            parser.error("the annotation workspace must bind to loopback only")
        print(f"RoleRadar WSGI: http://{host}:{args.port}", flush=True)
        serve(
            create_app(args.database, hosts, args.annotations),
            host=host,
            port=args.port,
            threads=4,
            max_request_body_size=MAX_ANNOTATION_BODY,
        )
    else:
        with create_server(args.database, args.port) as server:
            print(
                f"RoleRadar local preview: http://127.0.0.1:{server.server_port}",
                flush=True,
            )
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
