"""Run pip-audit, leaving out the vulnerabilities that the project ignores for now.

A project lists them in its pyproject.toml, each with a reason and the last day that it's ignored:

    [[tool.security-check.ignore]]
    id = "CVE-2026-12345"
    reason = "Why it doesn't affect this project, and when the fix is expected."
    until = 2027-01-31
"""

import subprocess  # nosec B404 - runs pip-audit with checked arguments, no shell
import sys
import tomllib
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

FIELDS = {"id", "reason", "until"}


class ConfigError(Exception):
    """The project's list of ignored vulnerabilities can't be used as it is."""


@dataclass(frozen=True)
class Ignored:
    """A vulnerability that is ignored up to and including a day."""

    id: str
    reason: str
    until: date


def read_ignored(pyproject: dict[str, Any]) -> list[Ignored]:
    """Return the ignored vulnerabilities in a pyproject.toml, or raise ConfigError if an entry isn't complete."""
    section = pyproject.get("tool", {}).get("security-check", {})
    if not isinstance(section, dict) or set(section) - {"ignore"}:
        msg = "[tool.security-check] can only have [[tool.security-check.ignore]] entries."
        raise ConfigError(msg)
    entries = section.get("ignore", [])
    if not isinstance(entries, list):
        msg = "Write [[tool.security-check.ignore]] with two brackets on each side."
        raise ConfigError(msg)
    return [_read_entry(entry, number) for number, entry in enumerate(entries, start=1)]


def _read_entry(entry: Any, number: int) -> Ignored:  # noqa: ANN401
    where = f"[[tool.security-check.ignore]] number {number}"
    if not isinstance(entry, dict) or set(entry) != FIELDS:
        msg = f"{where} needs exactly these fields: id, reason and until."
        raise ConfigError(msg)
    for field in ("id", "reason"):
        if not isinstance(entry[field], str) or not entry[field].strip():
            msg = f"{where} needs text in {field}."
            raise ConfigError(msg)
    # A datetime is a date too, but can't be compared with one.
    if not isinstance(entry["until"], date) or isinstance(entry["until"], datetime):
        msg = f"{where} needs a date without quotes in until, such as 2027-01-31."
        raise ConfigError(msg)
    return Ignored(entry["id"].strip(), " ".join(entry["reason"].split()), entry["until"])


def audit_arguments(ignored: list[Ignored], today: date) -> list[str]:
    """Return pip-audit's arguments, and print what is ignored and what no longer is."""
    arguments = ["--desc"]
    for item in ignored:
        if today > item.until:
            print(
                f"::warning title=Exception ended::{item.id} was ignored until {item.until} and counts again. "
                "Update the package and remove the entry, or give it a new date."
            )
            continue
        print(f"::notice title=Ignored vulnerability::{item.id} until {item.until}: {item.reason}")
        arguments += ["--ignore-vuln", item.id]
    return arguments


def main() -> int:
    """Audit the project in the current folder, and return pip-audit's exit code."""
    try:
        ignored = read_ignored(tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8")))
    except ConfigError as error:
        print(f"::error title=pyproject.toml::{error}")
        return 1
    command = [sys.executable, "-m", "pip_audit", *audit_arguments(ignored, datetime.now(UTC).date())]
    sys.stdout.flush()
    return subprocess.run(command, check=False).returncode  # noqa: S603  # nosec B603 - no shell


if __name__ == "__main__":
    sys.exit(main())
