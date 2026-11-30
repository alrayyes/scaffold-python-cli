import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).parent.parent
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]


def test_the_lockfile_carries_the_project_version() -> None:
    """A release that bumps only pyproject.toml leaves the next `uv run` dirty."""
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    versions = [p["version"] for p in lock["package"] if p["name"] == PROJECT["name"]]
    assert versions == [PROJECT["version"]]


def test_release_please_bumps_the_lockfile() -> None:
    config = json.loads((ROOT / "release-please-config.json").read_text())
    assert {
        "type": "toml",
        "path": "uv.lock",
        "jsonpath": f"$.package[?(@.name.value=='{PROJECT['name']}')].version",
    } in config["packages"]["."]["extra-files"]
