from pathlib import Path

WORKFLOW = (Path(__file__).parent.parent / ".github/workflows/ci.yml").read_text()


def test_pages_artifact_is_named_per_run_attempt() -> None:
    """A rerun keeps the earlier attempt's artifact, and two can't share a name."""
    assert 'echo "name=github-pages-${{ github.run_attempt }}" >> "$GITHUB_OUTPUT"' in WORKFLOW
    assert "name: ${{ steps.pages-artifact.outputs.name }}\n" in WORKFLOW


def test_deploy_asks_for_the_name_the_upload_job_passed_on() -> None:
    """Rerunning only the deploy must not make a name from its own attempt number."""
    assert "pages-artifact: ${{ steps.pages-artifact.outputs.name }}\n" in WORKFLOW
    assert "artifact_name: ${{ needs.reports.outputs.pages-artifact }}\n" in WORKFLOW
