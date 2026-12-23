"""Keep the withdrawn starter distribution out of the public branch during review."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_starter_is_source_and_notices_only():
    starter = ROOT / "starter"
    assert {p.name for p in starter.iterdir()} == {"README.md", "NOTICE.md", "requirements.txt"}
    assert "distribution paused" in (starter / "README.md").read_text(encoding="utf-8").lower()


def test_no_starter_downloads_or_archive_jobs():
    paths = [ROOT / "README.md", ROOT / "PUBLIC_SYNC.md", *ROOT.glob("docs/*.md"),
             *ROOT.glob("starter/*.md"), *ROOT.glob(".github/workflows/*.y*ml")]
    for path in paths:
        text = path.read_text(encoding="utf-8").lower()
        assert "deep-sigma-starter.zip" not in text, path
        assert "tools/starter.py" not in text, path
        assert "check_starter_install.py" not in text, path

