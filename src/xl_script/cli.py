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

warnings.filterwarnings("ignore", category=SyntaxWarning)

# -------------------------------------------------------
# TRIM fix


def excel_trim(text):
    return " ".join(p for p in str(text).split(" ") if p)


formulas.get_functions()["TRIM"] = lambda x: np.vectorize(excel_trim, otypes=[object])(x).view(Array)
# --------------------------------------------------------

names = {}


def run_line(line):
    name, eq, expr = line.partition("=")
    if not (eq and name.strip().isidentifier()):
        name, expr = "", line
    f = formulas.Parser().ast("=" + expr.strip())[1].compile()
    result = f(*[names[n] for n in f.inputs])
    if name:
        names[name.strip().upper()] = result
    else:
        print(result)


def run_file(path):
    with open(path, encoding="utf-8") as file:
        for number, line in enumerate(file, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                run_line(line)
            except Exception as e:
                sys.exit(f"{path}:{number}: {e!r}")


def repl():
    while line := input("> "):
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
) -> None:
    """Run an xl-script file, or start the REPL."""
    if script:
        run_file(script)
    else:
        repl()


if __name__ == "__main__":
    app()
