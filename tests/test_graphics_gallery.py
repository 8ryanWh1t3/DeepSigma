"""Keep the teaching gallery connected and its original image bytes pinned."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from tools import public_sync

ROOT = Path(__file__).resolve().parents[1]
GALLERY = "docs/workbook-graphics.md"
IMAGE_DIR = "docs/images/workbook-gallery/"


def test_gallery_is_linked_and_pinned():
    page = ROOT / GALLERY
    manifest = json.loads(public_sync.MANIFEST.read_text(encoding="utf-8"))["sha256"]
    assert GALLERY in manifest and manifest[GALLERY] == public_sync.digest(page)
    for guide, link in {
        "README.md": "docs/workbook-graphics.md",
        "docs/README.md": "workbook-graphics.md",
        "docs/diagrams.md": "workbook-graphics.md",
        "docs/images/README.md": "../workbook-graphics.md",
    }.items():
        assert f"]({link})" in (ROOT / guide).read_text(encoding="utf-8")
    featured = set()
    for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
        url = urlsplit(link)
        assert not url.scheme and not url.netloc
        target = (page.parent / unquote(url.path)).resolve()
        assert target.is_relative_to(ROOT) and target.is_file(), link
        relative = target.relative_to(ROOT).as_posix()
        if relative.startswith(IMAGE_DIR):
            featured.add(relative)
            assert manifest[relative] == hashlib.sha256(target.read_bytes()).hexdigest()
    assert len(featured) == 8
    assert featured == {p.relative_to(ROOT).as_posix() for p in (ROOT / IMAGE_DIR).iterdir()}
    assert featured == {p for p in manifest if p.startswith(IMAGE_DIR)}


def test_binary_gallery_digests_preserve_crlf(tmp_path):
    payload = b"\x00\r\n\xff"
    for ext in (".png", ".jpg", ".jpeg", ".zip", ".whl"):
        path = tmp_path / ("image" + ext)
        path.write_bytes(payload)
        assert public_sync.digest(path) == hashlib.sha256(payload).hexdigest()
    path = tmp_path / "example.md"
    path.write_bytes(b"line\r\n")
    assert public_sync.digest(path) == hashlib.sha256(b"line\n").hexdigest()
