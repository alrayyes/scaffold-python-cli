from pathlib import Path

WORKFLOW = (
    Path(__file__).parent.parent / ".github/workflows/dependabot-auto-merge.yml"
).read_text()
CODE = "\n".join(line for line in WORKFLOW.splitlines() if not line.lstrip().startswith("#")) + "\n"
GATE = (
    "if: github.event.pull_request.user.login == 'dependabot[bot]'"
    " && github.event.pull_request.head.repo.full_name == github.repository\n"
)


def test_merges_are_armed_with_a_token_that_triggers_workflows() -> None:
    """A merge made with GITHUB_TOKEN starts no workflows, so release.yml never ran."""
    assert "\non: pull_request\n" in CODE
    assert "GH_TOKEN: ${{ secrets.RELEASE_TOKEN }}" in CODE
    assert "\npermissions: {}\n" in CODE


def test_only_a_dependabot_pull_request_from_this_repository_reaches_the_token() -> None:
    """The actor is whoever caused the event, so a fork's pull request can borrow it."""
    assert GATE in CODE
    assert "pull_request_target" not in CODE
    assert "github.actor" not in CODE
    assert "actions/checkout" not in CODE
