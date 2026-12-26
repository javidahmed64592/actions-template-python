"""Tests that the rulesets match the workflows, as a required check without a job blocks every pull request."""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize(
    ("ruleset", "workflow"),
    [("CI - Python", "ci"), ("CI - NPM", "ci"), ("Docs", "docs")],
)
def test_required_checks_are_jobs(ruleset: str, workflow: str) -> None:
    """Each check that a ruleset requires is a job in the workflow."""
    rules = json.loads((ROOT / "rulesets" / f"{ruleset}.json").read_text(encoding="utf-8"))["rules"]
    lines = (ROOT / ".github" / "workflows" / f"{workflow}.yml").read_text(encoding="utf-8").splitlines()
    checks = [
        check["context"]
        for rule in rules
        if rule["type"] == "required_status_checks"
        for check in rule["parameters"]["required_status_checks"]
    ]
    assert checks
    assert [check for check in checks if f"  {check}:" not in lines] == []
