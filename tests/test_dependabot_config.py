import re
from pathlib import Path

CONFIG = (Path(__file__).parent.parent / ".github/dependabot.yml").read_text()


def test_weekly_uv_updates_cover_transitive_dependencies() -> None:
    """The default is direct only, which left a vulnerable setuptools locked."""
    entries = re.split(r"^  - package-ecosystem: ", CONFIG, flags=re.MULTILINE)
    uv = next(entry for entry in entries if entry.startswith("uv\n"))
    assert "\n    allow:\n      - dependency-type: all\n" in uv
    assert "\n      prefix-development: chore\n" in uv
