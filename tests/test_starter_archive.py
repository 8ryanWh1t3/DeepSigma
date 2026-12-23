"""Enforce the public archive's exact contents and reproducibility."""
import hashlib
from io import BytesIO
from pathlib import Path
import shutil
from zipfile import ZipFile

import pytest

from tools import starter


ROOT = Path(__file__).resolve().parents[1]


def test_source_archive_matches_reviewed_files():
    starter.verify(ROOT)
    data = (ROOT / starter.ARCHIVE).read_bytes()
    assert len(data) < 1_000_000
    assert (ROOT / starter.CHECKSUM).read_text().split() == [
        hashlib.sha256(data).hexdigest(), starter.ARCHIVE.name,
    ]
    with ZipFile(BytesIO(data)) as archive:
        expected = {
            "README.md", "NOTICE.md", "requirements.txt", "public_demo/__main__.py",
            "public_demo/__init__.py", "public_demo/replay.py", "public_demo/ci8.py",
            "public_demo/episode.json", "public_demo/world.ttl",
        }
        assert sorted(archive.namelist()) == sorted(f"{starter.NAME}/{n}" for n in expected)
        assert archive.testzip() is None


def test_archive_is_independent_of_local_files_and_line_endings(tmp_path):
    for name in starter.SOURCES:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text((ROOT / name).read_text(encoding="utf-8"), encoding="utf-8", newline="\r\n")
    (tmp_path / "public_demo" / "scratch.json").write_text("{}")
    starter.verify(tmp_path, build=True)
    assert (tmp_path / starter.ARCHIVE).read_bytes() == (ROOT / starter.ARCHIVE).read_bytes()


@pytest.mark.parametrize("changed", ["public_demo/world.ttl", starter.ARCHIVE, starter.CHECKSUM])
def test_stale_archive_inputs_and_tampering_fail(tmp_path, changed):
    for name in (*starter.SOURCES, starter.ARCHIVE, starter.CHECKSUM):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, path)
    with (tmp_path / changed).open("ab") as f:
        f.write(b"\nextra")
    with pytest.raises(ValueError, match="Stale"):
        starter.verify(tmp_path)

