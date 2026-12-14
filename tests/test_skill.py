"""Tests for the agent skill that comes with the package."""

import re
import subprocess
import sys
from importlib.resources import files

from xl_script.cli import names, run_file

SKILL = files("xl_script").joinpath(".agents/skills/xlscript")


def test_example_gives_the_output_shown(tmp_path, capsys):
    names.clear()
    script, output = re.findall(r"```text\n(.*?)```", SKILL.joinpath("SKILL.md").read_text(encoding="utf-8"), re.DOTALL)
    path = tmp_path / "example.xlscript"
    path.write_text(script, encoding="utf-8")

    run_file(path)

    assert capsys.readouterr().out == output


def test_lookup_asks_the_language_server_about_functions():
    command = [sys.executable, str(SKILL.joinpath("scripts/lookup.py")), "index", "working days", "nonsense"]
    result = subprocess.run(command, capture_output=True, text=True, timeout=60)

    assert "INDEX(array, row_num, [column_num], [area_num])" in result.stdout
    assert "Example: `INDEX(" in result.stdout
    assert "  NETWORKDAYS(" in result.stdout
    assert "No function matches `nonsense`" in result.stdout
    assert result.returncode == 1
