import re
from pathlib import Path

WORKFLOW = (Path(__file__).parent.parent / ".github/workflows/prose.yml").read_text()


def test_prose_checks_run_on_every_pull_request() -> None:
    """main requires them, and a check skipped by a path filter stays pending."""
    trigger = re.search(r"^  pull_request:\n((?:    .*\n)*)", WORKFLOW, re.MULTILINE)
    assert trigger, "prose.yml has no pull_request trigger"
    assert trigger[1] == ""
