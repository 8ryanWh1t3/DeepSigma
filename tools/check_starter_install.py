"""Time a fresh install from the checked ZIP. The package index is used unless --wheelhouse is set."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time
from zipfile import ZipFile

from starter import ARCHIVE, NAME, ROOT, verify


def check(wheelhouse: Path | None) -> None:
    start = time.monotonic()
    print(f"{platform.system()} {platform.machine()} | Python {platform.python_version()}", flush=True)
    print(verify(ROOT), flush=True)
    with tempfile.TemporaryDirectory(prefix="ds-starter-") as tmp:
        directory = Path(tmp)
        with ZipFile(ROOT / ARCHIVE) as bundle:
            bundle.extractall(directory)
        demo = directory / NAME
        env = dict(os.environ, PYTHONPATH="", PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
        subprocess.run([sys.executable, "-m", "venv", ".venv"], cwd=demo, env=env, check=True)
        python = demo / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        options = ["--no-index", "--find-links", str(wheelhouse.resolve())] if wheelhouse else []
        subprocess.run([python, "-m", "pip", "--disable-pip-version-check", "install",
                        "--no-cache-dir", *options, "-r", "requirements.txt"],
                       cwd=demo, env=env, check=True)

        def run(*args: str) -> str:
            return subprocess.check_output([python, "-m", "public_demo", *args],
                                           cwd=demo, env=env, text=True, timeout=60)

        print(run(), end="")
        print(f"Seconds through first replay (excluding download): {time.monotonic() - start:.2f}")
        print(run("ci8"), end="")
        decisions = json.loads(run("--json"))["cases"]
        if {k: v["status"] for k, v in decisions.items()} != {
            "complete": "CLOSED", "missing_observation": "HOLD", "drift_return": "REVIEW"
        } or any(r["authorizes_apply"] for r in decisions.values()):
            raise SystemExit("Unexpected decision replay")
        scores = json.loads(run("ci8", "--json"))["cases"]
        if (scores["complete"]["total"] != 84.5 or scores["missing_patch_latency"]["total"] is not None
                or scores["missing_patch_latency"]["status"] != "WITHHELD"):
            raise SystemExit("Unexpected CI8 example")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheelhouse", type=Path, help="Use only local wheels for the offline check")
    check(parser.parse_args().wheelhouse)

