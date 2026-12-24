"""Run Bandit on a folder, and fail on anything it finds that the code doesn't explain.

An exception is a comment on the line itself, with the rule and the reason:

    import subprocess  # nosec B404 - runs git with fixed arguments, no shell

Bandit takes a comment without a rule, or with a rule that doesn't exist, to hide everything on the line. It also
passes when the folder is missing or a file can't be read. All of those fail here.
"""

import json
import re
import subprocess  # nosec B404 - runs Bandit on a folder of the project, no shell
import sys
import tokenize
from collections.abc import Iterator
from pathlib import Path

from bandit.core.extension_loader import MANAGER

REPORT = Path("bandit-report.json")
ARGUMENTS = 2
# Bandit looks for this anywhere in a comment, such as after a "noqa".
NOSEC = re.compile(r"#\s*nosec\b:?(?P<rest>[^#]*)")
EXPLAINED = re.compile(r"\s*(?P<rules>B\d+(?:\s*,\s*B\d+)*)\s+-\s+\S")


def error(file: str, line: int, title: str, message: str) -> None:
    """Print an error that GitHub shows on the line."""
    print(f"::error file={file},line={line},title={title}::{message}")


def comment_problem(comment: str) -> str | None:
    """Return what is wrong with a comment's exception, or None if it's fine or has none."""
    for nosec in NOSEC.finditer(comment):
        explained = EXPLAINED.match(nosec["rest"])
        if explained is None:
            return "Write the rule and the reason, such as: # nosec B404 - runs git, no shell"
        for rule in re.split(r"\s*,\s*", explained["rules"]):
            if not MANAGER.check_id(rule):
                return f"Bandit has no rule {rule}, so this would hide everything on the line."
    return None


def comments(file: Path) -> Iterator[tuple[int, str]]:
    """Return the comments in a file with their line numbers."""
    with tokenize.open(file) as source:
        for token in tokenize.generate_tokens(source.readline):
            if token.type == tokenize.COMMENT:
                yield token.start[0], token.string


def check_comments(folder: Path) -> int:
    """Report the exceptions that aren't explained, and return how many there are."""
    found = 0
    for file in sorted(folder.rglob("*.py")):
        try:
            for line, comment in comments(file):
                if problem := comment_problem(comment):
                    error(str(file), line, "Unexplained exception", problem)
                    found += 1
        except (SyntaxError, tokenize.TokenError, UnicodeDecodeError):
            continue  # Bandit can't read it either, and reports it
    return found


def run_bandit(folder: Path) -> int:
    """Run Bandit, report what it finds, and return how many findings and unreadable files there are."""
    REPORT.unlink(missing_ok=True)
    command = [sys.executable, "-m", "bandit", "-q", "-r", str(folder), "-f", "json", "-o", str(REPORT)]
    done = subprocess.run(command, check=False, capture_output=True, text=True)  # noqa: S603  # nosec B603 - no shell
    if not REPORT.is_file():
        print(done.stderr)
        error("pyproject.toml", 1, "Bandit", "Bandit didn't write a report; its output is above.")
        return 1
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    for finding in report["results"]:
        text = f"{finding['issue_text']} ({finding['issue_severity'].lower()} severity) {finding['more_info']}"
        error(finding["filename"], finding["line_number"], finding["test_id"], text)
    for unread in report["errors"]:
        error(unread["filename"], 1, "Bandit can't read this file", unread["reason"])
    return len(report["results"]) + len(report["errors"])


def main(arguments: list[str]) -> int:
    """Check the folder named in the arguments, and return 1 if anything is wrong."""
    if len(arguments) != ARGUMENTS or not arguments[1]:
        print("::error title=Bandit::Name the folder to check.")
        return 1
    folder = Path(arguments[1])
    if next(folder.rglob("*.py"), None) is None:
        print(f"::error title=Bandit::There is no Python code in {folder}. Set the action's path input to the code.")
        return 1
    problems = check_comments(folder) + run_bandit(folder)
    print(f"Bandit checked {folder}: {problems or 'no'} problem{'' if problems == 1 else 's'}.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
