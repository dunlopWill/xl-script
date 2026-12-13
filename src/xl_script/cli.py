"""Console script for xl_script."""

import sys
import warnings
from pathlib import Path
from typing import Annotated

import formulas
import numpy as np
import typer
from formulas.functions import Array
from rich.console import Console

from xl_script.analysis import check, split_assignment

warnings.filterwarnings("ignore", category=SyntaxWarning)

# -------------------------------------------------------
# TRIM fix


def excel_trim(text):
    return " ".join(p for p in str(text).split(" ") if p)


formulas.get_functions()["TRIM"] = lambda x: np.vectorize(excel_trim, otypes=[object])(x).view(Array)
# --------------------------------------------------------

names = {}


def run_line(line):
    name, expr = split_assignment(line)
    f = formulas.Parser().ast("=" + expr.strip())[1].compile()
    result = f(*[names[n] for n in f.inputs])
    if name:
        names[name.upper()] = result
    else:
        print(result)


def find_mistakes(path, text):
    return [f"{path}:{found.line}:{found.start + 1}: {found.message}" for found in check(text, names)]


def run_file(path):
    """Run a script. If it has mistakes, exit with a list of them instead of running any of it."""
    with open(path, encoding="utf-8") as file:
        text = file.read()
    if mistakes := find_mistakes(path, text):
        sys.exit("\n".join(mistakes))
    for number, line in enumerate(text.split("\n"), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            run_line(line)
        except Exception as e:
            sys.exit(f"{path}:{number}: {e!r}")


def check_file(path):
    """Print the mistakes in a script without running it. Return whether there are none."""
    mistakes = find_mistakes(path, path.read_text(encoding="utf-8"))
    print("\n".join(mistakes) or "No mistakes found")
    return not mistakes


def repl():
    while line := input("> "):
        if mistakes := check(line, names):
            for found in mistakes:
                print("Error:", found.message)
            continue
        try:
            run_line(line)
        except Exception as e:
            print("Error:", repr(e))


app = typer.Typer()
console = Console()


@app.command()
def main(
    script: Annotated[
        Path | None,
        typer.Argument(exists=True, dir_okay=False, help="Script file to run. Leave out to start the REPL."),
    ] = None,
    check_only: Annotated[
        bool, typer.Option("--check", help="Look for mistakes in the script without running it.")
    ] = False,
) -> None:
    """Run an xl-script file, or start the REPL."""
    if check_only:
        if not script:
            raise typer.BadParameter("--check needs a script file")
        raise typer.Exit(0 if check_file(script) else 1)
    if script:
        run_file(script)
    else:
        repl()


if __name__ == "__main__":
    app()
