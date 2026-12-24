"""Tests for the script that python-security-check runs Bandit with."""

from pathlib import Path

import pytest
import scan


@pytest.fixture
def package(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return the empty package folder of a project that is the current folder."""
    monkeypatch.chdir(tmp_path)
    folder = Path("package")
    folder.mkdir()
    return folder


@pytest.mark.parametrize(
    "comment",
    [
        "# nosec B404 - runs git, no shell",
        "# nosec: B404, B603 - runs git, no shell",
        "# noqa: S603  # nosec B603 - no shell",
        "# noqa: S603",
        "# an ordinary comment",
    ],
)
def test_explained_exceptions_are_fine(comment: str) -> None:
    """The rule and the reason are enough, also after another comment."""
    assert scan.comment_problem(comment) is None


@pytest.mark.parametrize(
    ("comment", "problem"),
    [
        ("# nosec", "rule and the reason"),
        ("#nosec - no shell", "rule and the reason"),
        ("# nosec B404", "rule and the reason"),
        ("# nosec B404 -", "rule and the reason"),
        ("# noqa: S603  # nosec", "rule and the reason"),
        ("# nosec blacklist - no shell", "rule and the reason"),
        ("# nosec B999 - no shell", "no rule B999"),
        ("# nosec B404, B999 - no shell", "no rule B999"),
    ],
)
def test_unexplained_exceptions_are_refused(comment: str, problem: str) -> None:
    """Bandit takes most of these to hide everything on the line."""
    assert problem in str(scan.comment_problem(comment))


@pytest.mark.parametrize(
    ("code", "result", "output"),
    [
        ("x = 1\n", 0, "no problems"),
        ("import subprocess\n", 1, "file=package/code.py,line=1,title=B404"),
        ("import subprocess  # nosec B404 - runs git, no shell\n", 0, "no problems"),
        ("import subprocess  # nosec\n", 1, "title=Unexplained exception"),
        ("import subprocess  # nosec B403 - the wrong rule\n", 1, "title=B404"),
        ('x = "# nosec"\n', 0, "no problems"),
        ("def (:\n", 1, "can't read this file"),
    ],
)
def test_checks_a_package(
    code: str, result: int, output: str, package: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Bandit itself runs here, so this also notices when an update changes how it works."""
    (package / "code.py").write_text(code, encoding="utf-8")
    assert scan.main(["scan.py", str(package)]) == result
    assert output in capsys.readouterr().out
    assert scan.REPORT.is_file()


@pytest.mark.parametrize("folder", ["", "package", "missing"])
def test_no_code_fails(folder: str, package: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A wrong folder doesn't pass for safe code."""
    assert package.is_dir()
    assert scan.main(["scan.py", folder]) == 1
    assert "::error" in capsys.readouterr().out


def test_an_old_report_is_not_used(package: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When Bandit fails to start, the check fails instead of reading the last report."""
    (package / "code.py").write_text("x = 1\n", encoding="utf-8")
    scan.REPORT.write_text('{"results": [], "errors": []}', encoding="utf-8")
    monkeypatch.setattr(scan.sys, "executable", "false")
    assert scan.main(["scan.py", str(package)]) == 1
