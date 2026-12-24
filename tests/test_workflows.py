import os
import re
import subprocess
from pathlib import Path

import pytest

WORKFLOW = (Path(__file__).parent.parent / ".github/workflows/ci.yml").read_text()


def test_pages_artifact_is_named_per_run_attempt() -> None:
    """A rerun keeps the earlier attempt's artifact, and two can't share a name."""
    assert 'echo "name=github-pages-${{ github.run_attempt }}" >> "$GITHUB_OUTPUT"' in WORKFLOW
    assert "name: ${{ steps.pages-artifact.outputs.name }}\n" in WORKFLOW


def test_deploy_asks_for_the_name_the_upload_job_passed_on() -> None:
    """Rerunning only the deploy must not make a name from its own attempt number."""
    assert "pages-artifact: ${{ steps.pages-artifact.outputs.name }}\n" in WORKFLOW
    assert "artifact_name: ${{ needs.reports.outputs.pages-artifact }}\n" in WORKFLOW


@pytest.mark.parametrize(("vulture_exit", "step_passes"), [(0, True), (3, True), (1, False)])
def test_vulture_step_reports_findings_but_fails_a_broken_run(
    tmp_path: Path, vulture_exit: int, step_passes: bool
) -> None:
    """vulture exits 3 on findings. Any other non-zero exit means it didn't run."""
    command = re.search(r"run: (uv run vulture.*)$", WORKFLOW, re.MULTILINE)
    assert command, "ci.yml has no vulture step"
    uv = tmp_path / "uv"
    uv.write_text(f"#!/bin/sh\nexit {vulture_exit}\n")
    uv.chmod(0o755)
    result = subprocess.run(
        ["bash", "-ec", command[1]], env={"PATH": f"{tmp_path}:{os.environ['PATH']}"}
    )
    assert (result.returncode == 0) is step_passes
