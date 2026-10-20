"""Exercise the actual production WSGI server, including its HTTP body limit."""

import http.client
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest

from src.jsi.evaluation import prepare
from src.jsi.pipeline import ingest


@unittest.skipUnless(importlib.util.find_spec("waitress"), "serve extra not installed")
class HttpIntegrationTests(unittest.TestCase):
    def test_real_annotation_save_above_one_kilobyte_and_size_rejection(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            database = root / "data.sqlite"
            ingest(Path(__file__).parents[1] / "src/jsi/fixtures/demo.json", database)
            annotations = root / "labels.json"
            annotations.write_text(json.dumps(prepare(database)), encoding="utf-8")
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "src.jsi.web",
                    "--database",
                    str(database),
                    "--annotations",
                    str(annotations),
                    "--production",
                    "--port",
                    str(port),
                ],
                cwd=Path(__file__).parents[1],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                env={
                    **os.environ,
                    "ROLERADAR_BIND": "127.0.0.1",
                    "ROLERADAR_ALLOWED_HOSTS": "127.0.0.1,localhost",
                },
            )
            connection = None
            try:
                for _ in range(40):
                    try:
                        connection = http.client.HTTPConnection(
                            "127.0.0.1", port, timeout=5
                        )
                        connection.request("GET", "/api/annotations")
                        response = connection.getresponse()
                        draft = json.loads(response.read())
                        self.assertEqual(response.status, 200)
                        break
                    except (OSError, http.client.HTTPException):
                        if connection:
                            connection.close()
                        time.sleep(0.1)
                else:
                    self.fail("production server did not start")
                self.assertEqual(draft["review_summary"]["human_reviewed"], 0)
                self.assertIsNone(draft["review_summary"]["accuracy"])
                payload = {
                    "revision": draft["revision"],
                    "record_id": draft["dataset"]["records"][0]["id"],
                    "changes": {"notes": "x" * 4000},
                }
                body = json.dumps(payload).encode()
                self.assertGreater(len(body), 1024)
                headers = {
                    "Content-Type": "application/json",
                    "X-RoleRadar-Token": draft["csrf_token"],
                    "Origin": f"http://127.0.0.1:{port}",
                }
                connection.request("POST", "/api/annotations", body, headers)
                response = connection.getresponse()
                self.assertEqual(response.status, 200)
                self.assertTrue(response.getheader("X-Request-ID"))
                saved = json.loads(response.read())
                self.assertEqual(saved["dataset"]["records"][0]["notes"], "x" * 4000)
                self.assertFalse(saved["dataset"]["records"][0]["reviewed"])
                self.assertEqual(saved["review_summary"]["human_reviewed"], 0)
                self.assertEqual(
                    saved["review_summary"]["unreviewed"],
                    len(saved["dataset"]["records"]),
                )
                self.assertIsNone(saved["review_summary"]["accuracy"])
                connection.request("PUT", "/api/annotations", b"{}", headers)
                response = connection.getresponse()
                self.assertEqual(response.status, 405)
                response.read()
                connection.request("POST", "/api/annotations", b"x" * 100001, headers)
                response = connection.getresponse()
                self.assertEqual(response.status, 413)
                # Oversized bodies may be rejected before they are consumed;
                # the server can reset this connection after sending 413.
                response.close()
            finally:
                if connection:
                    connection.close()
                process.terminate()
                process.wait(timeout=5)
