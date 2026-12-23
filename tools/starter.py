"""Build or compare the public source starter without importing the demo."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "deep-sigma-starter"
ARCHIVE = Path("starter") / f"{NAME}.zip"
CHECKSUM = Path("starter") / f"{NAME}.zip.sha256"
# Changes to the archive require an explicit source list review.
SOURCES = (
    "starter/README.md", "starter/NOTICE.md", "starter/requirements.txt",
    "public_demo/__init__.py", "public_demo/__main__.py", "public_demo/ci8.py",
    "public_demo/episode.json", "public_demo/replay.py", "public_demo/world.ttl",
)


def render(root: Path) -> bytes:
    output = BytesIO()
    with ZipFile(output, mode="w", compression=ZIP_STORED) as bundle:
        for source in SOURCES:
            path = root / source
            if not path.is_file() or path.resolve() != path:
                raise ValueError(f"Expected a regular source file at {source}")
            # Canonical text and fixed ZIP metadata make the build platform-independent.
            data = path.read_text(encoding="utf-8").encode("utf-8")
            info = ZipInfo(f"{NAME}/{source.removeprefix('starter/')}", (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data)
    data = output.getvalue()
    if len(data) >= 1_000_000:
        raise ValueError("Starter must stay below 1 MB before dependency installation")
    return data


def verify(root: Path, *, build: bool = False) -> str:
    root = root.resolve()
    data = render(root)
    digest = hashlib.sha256(data).hexdigest()
    expected = f"{digest}  {ARCHIVE.name}\n".encode("ascii")
    for name, payload in ((ARCHIVE, data), (CHECKSUM, expected)):
        path = root / name
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Unexpected link at {name}")
        if build:
            path.write_bytes(payload)
        if not path.is_file() or path.read_bytes() != payload:
            raise ValueError(f"Stale {name}. Review the inputs and run python tools/starter.py build")
    return f"{ARCHIVE.name} | {len(data)} bytes | SHA-256 {digest}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    args = parser.parse_args()
    print(verify(ROOT, build=args.action == "build"))


if __name__ == "__main__":
    main()

