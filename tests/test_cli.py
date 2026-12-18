"""Tests for the `xlscript` command."""

import sys

import pytest
from typer.testing import CliRunner

from xlscript import cli

runner = CliRunner()


@pytest.fixture(autouse=True)
def clear_names():
    cli.names.clear()
    cli.variables.clear()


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


@pytest.mark.parametrize("line", ["1/x", "NA()", "{1, 2} / x", "{1; 1} / {1; x}"])
def test_printing_an_error_value_exits_with_1(tmp_path, line):
    script = tmp_path / "script.xlscript"
    script.write_text(f"x = 0\n{line}\n1 + 1\n", encoding="utf-8")

    result = runner.invoke(cli.app, [str(script)])

    assert result.exit_code == 1
    assert f"{script}:2: the result is an error" in result.stderr
    # The rest of the script still runs.
    assert result.stdout.endswith("2.0\n")


@pytest.mark.parametrize(
    "lines",
    [
        'x = 0\nIFERROR(1/x, "none")\n',
        'x = 0\ny = 1/x\nIFERROR(y, "none")\n',
        "x = 0\ny = 1/x\n1 + 1\n",
    ],
)
def test_errors_that_are_not_printed_exit_with_0(tmp_path, lines):
    script = tmp_path / "script.xlscript"
    script.write_text(lines, encoding="utf-8")

    result = runner.invoke(cli.app, [str(script)])

    assert result.exit_code == 0, result.output


def test_repl_carries_on_after_an_error_value():
    result = runner.invoke(cli.app, input="1/0\n1 + 1\n\n")

    assert result.exit_code == 0, result.output
    assert "#DIV/0!" in result.output
    assert "2.0" in result.output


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

    monkeypatch.setattr(cli, "evaluate", fail)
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
    monkeypatch.delitem(sys.modules, "xlscript.lsp", raising=False)
    monkeypatch.setitem(sys.modules, "pygls", None)
    monkeypatch.setitem(sys.modules, "lsprotocol", None)

    result = runner.invoke(cli.app, ["--lsp"])

    assert result.exit_code == 1
    assert "xlscriptpy[lsp]" in result.output


@pytest.mark.parametrize(
    ("lines", "output"),
    [
        (["tier = LAMBDA(s, MIN(s, 1000) * 5% + MAX(s - 1000, 0) * 10%)", "tier(1200)", "tier(950)"], "70.0\n47.5\n"),
        # A function keeps the values it was made with.
        (["rate = 2", "scale = LAMBDA(x, x * rate)", "rate = 10", "scale(3)"], "6.0\n"),
        # Functions can use each other, and arguments are matched by position rather than name.
        (["k = 10", "h = LAMBDA(b, a, b - a * k)", "m = LAMBDA(z, h(z, 1) + k)", "h(100, 2)", "m(3)"], "80.0\n3.0\n"),
        (["inc = LAMBDA(x, x + 1)", 'IFERROR(inc(1 / 0), "None")'], "None\n"),
        (["inc = LAMBDA(x, x + 1)", "SUM(MAP({1, 2}, LAMBDA(v, inc(v) * 2)))"], "10.0\n"),
    ],
)
def test_functions_that_the_script_defines(tmp_path, lines, output):
    script = tmp_path / "script.xlscript"
    script.write_text("\n".join(lines), encoding="utf-8")

    result = runner.invoke(cli.app, [str(script)])

    assert result.exit_code == 0, result.output
    assert result.output == output


def test_repl_remembers_functions():
    result = runner.invoke(cli.app, [], input="Double = LAMBDA(x, x * 2)\ndouble(4)\ndouble(1, 2)\n\n")

    assert "8.0" in result.output
    assert "`Double(x)` needs 1 argument, but got 2" in result.output
