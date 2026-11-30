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


def test_ci_rejects_a_stale_lockfile() -> None:
    """`--frozen` installs from uv.lock without checking it; `--locked` fails."""
    ci = (ROOT / ".github/workflows/ci.yml").read_text()
    syncs = [line.strip() for line in ci.splitlines() if "uv sync" in line and "run:" in line]

    assert syncs
    assert all("--locked" in line for line in syncs), syncs
