"""Open the local India product, reusing a healthy instance when available."""

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import urlopen
import webbrowser

URL = "http://127.0.0.1:8765"


def ready():
    try:
        with urlopen(URL + "/api/report?role=data", timeout=2) as response:
            data = json.load(response)
        return data.get("product") == "RoleRadar" and data.get("market") == "india"
    except (OSError, ValueError):
        return False


def main():
    root = Path(__file__).resolve().parents[2]
    if not ready():
        with socket.socket() as probe:
            if probe.connect_ex(("127.0.0.1", 8765)) == 0:
                print(
                    "Port 8765 is already in use by another service. RoleRadar was not started."
                )
                return 1
        database = root / "data/roleradar-india.sqlite"
        if not database.is_file():
            print("India job data is missing. See README.md for the collection step.")
            return 1
        logs = root / "work/logs"
        logs.mkdir(parents=True, exist_ok=True)
        args = [
            sys.executable,
            "-m",
            "jsi.web",
            "--database",
            str(database),
            "--production",
        ]
        pilot = root / "data/annotations/india-development-pilot.json"
        if pilot.is_file():
            args += ["--annotations", str(pilot)]
        with (logs / "launcher.log").open("a", encoding="utf-8") as output:
            process = subprocess.Popen(
                args,
                cwd=root,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=output,
                env={**os.environ, "ROLERADAR_BIND": "127.0.0.1", "PORT": "8765"},
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
        for _ in range(15):
            if ready():
                break
            if process.poll() is not None:
                break
            time.sleep(0.3)
        if not ready():
            print("RoleRadar could not start. Details are in work/logs/launcher.log.")
            return 1
    webbrowser.open(URL)
    print("RoleRadar is running at " + URL + ". You can close this launcher window.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
