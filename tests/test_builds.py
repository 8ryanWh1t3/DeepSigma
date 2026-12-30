"""Exercise the wheel checks with synthetic packages. No installation required."""
from pathlib import Path
import warnings
from zipfile import ZipFile

import pytest

from tools import verify


def sample(root: Path, change: str):
    package = root / "sample"
    package.mkdir()
    (package / "__init__.py").write_bytes(b"")
    (package / "data.json").write_bytes(b"{}")
    info = {"name": "demo", "version": "1.2.3"}
    wheel = root / "demo.whl"
    with ZipFile(wheel, "w") as z:
        name = "other" if change == "name" else info["name"]
        version = "1.2.2" if change == "version" else info["version"]
        z.writestr("demo-1.2.3.dist-info/METADATA", f"Name: {name}\nVersion: {version}\n")
        z.writestr("sample/__init__.py", b"")
        if change != "missing":
            z.writestr("sample/data.json", b"[]" if change == "stale" else b"{}")
        if change == "duplicate":
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                z.writestr("sample/data.json", b"{}")
        if change == "extra":
            z.writestr("other/__init__.py", b"")
    return wheel, root, "sample", info


def test_matching_wheel(tmp_path):
    verify.verify_payload(*sample(tmp_path, "none"))


@pytest.mark.parametrize("change", ["name", "version", "missing", "stale", "duplicate", "extra"])
def test_wheel_mismatch_stops_install(tmp_path, change):
    with pytest.raises(ValueError):
        verify.verify_payload(*sample(tmp_path, change))


def test_documented_wheel_scope():
    assert set(verify.WHEELS) == {
        "OPENSHELL", "pyAltCog", "pyCONTRAST", "pyDOGE", "pyONTOLOGY", "pyCART_v0_1_0",
    }
    for name in verify.WHEELS:
        assert f"](../{name}/)" in (verify.ROOT / "docs/build-checks.md").read_text(encoding="utf-8")

