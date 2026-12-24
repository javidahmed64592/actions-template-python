"""Tests for the script that python-security-check audits dependencies with."""

import subprocess
import tomllib
from datetime import date
from pathlib import Path

import audit
import pytest

ENTRY = """
[[tool.security-check.ignore]]
id = "CVE-2026-12345"
reason = "Not used here."
until = 2027-01-31
"""
IGNORED = audit.Ignored("CVE-2026-12345", "Not used here.", date(2027, 1, 31))


def test_no_section_ignores_nothing() -> None:
    """A project without the section is audited in full."""
    assert audit.read_ignored(tomllib.loads("[project]\nname = 'x'")) == []
    assert audit.audit_arguments([], date(2027, 1, 1)) == ["--desc"]


def test_reads_every_entry() -> None:
    """Each entry becomes an ignored vulnerability."""
    second = ENTRY.replace("12345", "99999")
    assert [item.id for item in audit.read_ignored(tomllib.loads(ENTRY + second))] == [
        "CVE-2026-12345",
        "CVE-2026-99999",
    ]


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        (ENTRY.replace('reason = "Not used here."\n', ""), "exactly these fields"),
        (ENTRY.replace("until = 2027-01-31\n", ""), "exactly these fields"),
        (ENTRY + 'untill = "x"\n', "exactly these fields"),
        (ENTRY.replace('"Not used here."', '" "'), "text in reason"),
        (ENTRY.replace('"CVE-2026-12345"', "12345"), "text in id"),
        (ENTRY.replace("2027-01-31", '"2027-01-31"'), "date without quotes"),
        (ENTRY.replace("2027-01-31", "2027-01-31T00:00:00"), "date without quotes"),
        (ENTRY.replace("[[", "[").replace("]]", "]"), "two brackets"),
        ("[tool.security-check]\nignored = []", "can only have"),
    ],
)
def test_incomplete_entries_are_refused(text: str, problem: str) -> None:
    """A mistake stops the check, instead of quietly ignoring more or less than meant."""
    with pytest.raises(audit.ConfigError, match=problem):
        audit.read_ignored(tomllib.loads(text))


def test_ignored_through_its_last_day(capsys: pytest.CaptureFixture[str]) -> None:
    """The date is the last day that the vulnerability is ignored."""
    assert audit.audit_arguments([IGNORED], IGNORED.until) == ["--desc", "--ignore-vuln", "CVE-2026-12345"]
    assert "::notice" in capsys.readouterr().out


def test_counts_again_after_its_last_day(capsys: pytest.CaptureFixture[str]) -> None:
    """An exception ends by itself, and the log says so."""
    assert audit.audit_arguments([IGNORED], date(2027, 2, 1)) == ["--desc"]
    assert "::warning" in capsys.readouterr().out


@pytest.mark.parametrize("code", [0, 1])
def test_returns_the_audits_exit_code(code: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The check fails when pip-audit finds something that isn't ignored."""
    (tmp_path / "pyproject.toml").write_text(ENTRY.replace("2027-01-31", "9999-12-31"), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    commands: list[list[str]] = []

    def run(command: list[str], *, check: bool) -> subprocess.CompletedProcess[str]:
        assert not check
        commands.append(command)
        return subprocess.CompletedProcess(command, code)

    monkeypatch.setattr(audit.subprocess, "run", run)
    assert audit.main() == code
    assert commands[0][1:] == ["-m", "pip_audit", "--desc", "--ignore-vuln", "CVE-2026-12345"]


def test_a_mistake_fails_without_an_audit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The error says what is wrong with the entry."""
    (tmp_path / "pyproject.toml").write_text(ENTRY.replace("until", "til"), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    assert audit.main() == 1
    assert "::error" in capsys.readouterr().out
