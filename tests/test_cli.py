"""Tests for the `xl_script` command."""

import pytest
from typer.testing import CliRunner

from xl_script import cli

runner = CliRunner()


@pytest.fixture(autouse=True)
def clear_names():
    cli.names.clear()


def test_runs_script_file(tmp_path):
    script = tmp_path / "script.txt"
    script.write_text("# Order total\nprice = 20\nqty = 3\n\nprice * qty\n", encoding="utf-8")

    result = runner.invoke(cli.app, [str(script)])

    assert result.exit_code == 0, result.output
    assert result.output == "60.0\n"


def test_script_error_reports_line_number(tmp_path):
    script = tmp_path / "script.txt"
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
