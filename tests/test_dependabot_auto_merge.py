from pathlib import Path

WORKFLOW = (
    Path(__file__).parent.parent / ".github/workflows/dependabot-auto-merge.yml"
).read_text()


def test_merges_are_armed_with_a_token_that_triggers_workflows() -> None:
    """A merge made with GITHUB_TOKEN starts no workflows, so release.yml never ran."""
    assert "\non: pull_request_target\n" in WORKFLOW
    assert "GH_TOKEN: ${{ secrets.RELEASE_TOKEN }}" in WORKFLOW
    assert "if: github.actor == 'dependabot[bot]'" in WORKFLOW


def test_the_privileged_job_never_checks_out_code() -> None:
    """pull_request_target holds secrets, so the pull request's code must not run."""
    assert "actions/checkout" not in WORKFLOW
