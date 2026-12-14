"""Tests for the `xl_script` command."""

import sys

import pytest
from typer.testing import CliRunner

from xl_script import cli

runner = CliRunner()


@pytest.fixture(autouse=True)
def clear_names():
    cli.names.clear()
    cli.spellings.clear()


def test_runs_script_file(tmp_path):
    script = tmp_path / "script.xlscript"
    script.write_text("# Order total\nprice = 20\nqty = 3\n\nprice * qty\n", encoding="utf-8")

    result = runner.invoke(cli.app, [str(script)])

    assert result.exit_code == 0, result.output
    assert result.output == "60.0\n"


def test_script_error_reports_line_number(tmp_path):
    script = tmp_path / "script.xlscript"
    script.write_text("price = 20\nprice * missing\n", encoding="utf-8")

    result = runner.invoke(cli.app, [str(script)])

    assert result.exit_code == 1
    assert f"{script}:2:" in result.output


def test_missing_script_file(tmp_path):
    result = runner.invoke(cli.app, [str(tmp_path / "missing.txt")])

    assert result.exit_code == 2


def test_starts_repl_without_script():
    result = runner.invoke(cli.app, [], input="price = 20\nprice * 3\n\n")

    assert result.exit_code == 0, result.output
    assert "60.0" in result.output


def test_check_reports_every_mistake_without_running(tmp_path):
    script = tmp_path / "script.xlscript"
    script.write_text("1 + 1\nx = SUMM(1)\nfoo\n", encoding="utf-8")

    result = runner.invoke(cli.app, ["--check", str(script)])

    assert result.exit_code == 1
    assert result.output.splitlines() == [
        f"{script}:2:5: Unknown function `SUMM`. Did you mean `SUM`?",
        f"{script}:3:1: `foo` isn't defined yet",
    ]


def test_check_valid_script(tmp_path):
    script = tmp_path / "script.xlscript"
    script.write_text("price = 20\nprice * 3\n", encoding="utf-8")

    result = runner.invoke(cli.app, [str(script), "--check"])

    assert result.exit_code == 0, result.output
    assert result.output == "No mistakes found\n"


def test_check_needs_a_script():
    assert runner.invoke(cli.app, ["--check"]).exit_code == 2


def test_script_with_mistakes_does_not_run(tmp_path):
    script = tmp_path / "script.xlscript"
    script.write_text("1 + 41\nSUMM(1)\nfoo\n", encoding="utf-8")

    result = runner.invoke(cli.app, [str(script)])

    assert result.exit_code == 1
    assert result.output.splitlines() == [
        f"{script}:2:1: Unknown function `SUMM`. Did you mean `SUM`?",
        f"{script}:3:1: `foo` isn't defined yet",
    ]


def test_script_reports_errors_the_check_cannot_predict(tmp_path, monkeypatch):
    def fail(line):
        raise ValueError("unexpected")

    monkeypatch.setattr(cli, "run_line", fail)
    script = tmp_path / "script.xlscript"
    script.write_text("\n1 + 1\n", encoding="utf-8")

    result = runner.invoke(cli.app, [str(script)])

    assert result.exit_code == 1
    assert f"{script}:2: ValueError('unexpected')" in result.output


def test_repl_explains_mistakes_and_carries_on():
    lines = ["price = 20", "qty = 3", "price qty", "SUMM(price)", "total = foo", "total", "price * qty", "", ""]

    result = runner.invoke(cli.app, [], input="\n".join(lines))

    assert result.exit_code == 0, result.output
    assert [line.replace("> ", "") for line in result.output.splitlines() if line.strip("> ")] == [
        "Error: Missing operator between `price` and `qty`",
        "Error: Unknown function `SUMM`. Did you mean `SUM`?",
        "Error: `foo` isn't defined yet",
        "Error: `total` isn't defined yet",
        "60.0",
    ]


def test_repl_suggests_variables_as_they_were_typed():
    result = runner.invoke(cli.app, [], input="Price = 20\nprise\n\n")

    assert "Did you mean `Price`?" in result.output


def test_repl_runs_each_pasted_line(monkeypatch, capsys):
    pasted = iter(["# Order\nprice = 20\n\nprice * 3", ""])
    monkeypatch.setattr(cli, "line_reader", lambda: lambda: next(pasted))

    cli.repl()

    assert capsys.readouterr().out == "60.0\n"


def test_lsp_explains_missing_packages(monkeypatch):
    monkeypatch.delitem(sys.modules, "xl_script.lsp", raising=False)
    monkeypatch.setitem(sys.modules, "pygls", None)
    monkeypatch.setitem(sys.modules, "lsprotocol", None)

    result = runner.invoke(cli.app, ["--lsp"])

    assert result.exit_code == 1
    assert "xlscriptpy[lsp]" in result.output
