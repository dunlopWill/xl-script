"""Tests for the Python side of the "Try it" page, in web/src/page.py."""

import importlib.util
import json
from pathlib import Path

import pytest

from xl_script import cli


@pytest.fixture
def page(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cli.names.clear()
    cli.variables.clear()
    spec = importlib.util.spec_from_file_location("page", Path(__file__).parent.parent / "web/src/page.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_scripts_and_the_repl_have_separate_variables(page, capsys):
    page.run_repl_line("Cost = 5")
    page.run_script("price = 20\nprice * 2")
    page.run_script("Cost")
    page.run_repl_line("csot")

    output = capsys.readouterr().out.splitlines()
    assert output[0] == "40.0"
    assert output[1] == "script.xlscript:1:1: `Cost` isn't defined yet"
    assert "Did you mean `Cost`?" in output[2]


def test_only_the_repl_suggests_its_variables(page):
    page.run_repl_line("Cost = 5")

    assert json.loads(page.complete_repl("cos", 1, 3))[0]["label"] == "Cost"
    assert "Cost" not in [item["label"] for item in json.loads(page.complete("cos", 1, 3))]


def test_analysis_is_returned_as_json(page):
    assert json.loads(page.check("foo"))[0]["message"] == "`foo` isn't defined yet"
    assert json.loads(page.highlight("# a")) == [{"line": 1, "start": 0, "end": 3, "kind": "comment"}]
    assert json.loads(page.complete("roun", 1, 4))[0]["label"] == "ROUND"
    assert json.loads(page.signature_at("ROUND(1, ", 1, 9))["active"] == 1
    assert json.loads(page.signature_at("1", 1, 1)) is None
    assert json.loads(page.function_at("ROUND(1, 2)", 1, 2))["signature"] == "ROUND(number, num_digits)"
    assert json.loads(page.function_at("1", 1, 1)) is None


def test_only_the_repl_explains_its_functions(page):
    page.run_repl_line("Double = LAMBDA(x, x * 2)")

    assert json.loads(page.signature_at_repl("double(", 1, 7))["args"] == ["x"]
    assert json.loads(page.function_at_repl("double(1)", 1, 2))["signature"] == "Double(x)"
    assert json.loads(page.signature_at("double(", 1, 7)) is None
    assert json.loads(page.function_at("double(1)", 1, 2)) is None
