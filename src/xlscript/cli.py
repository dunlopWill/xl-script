"""Console script for xlscript."""

import sys
from pathlib import Path
from typing import Annotated

import numpy as np
import typer
from formulas.tokens.operand import XlError
from rich.console import Console

from xlscript import fixes
from xlscript.analysis import Variable, check, define, split_assignment
from xlscript.parser import parse

fixes.apply()

names = {}
variables = {}  # How each name was typed, and the arguments it takes if it's a function.


def evaluate(line):
    """Run one line. Return its result, or None if it assigns a variable."""
    name, expr = split_assignment(line)
    f = parse(expr)[1].compile()
    result = f(*[names[n] for n in f.inputs])
    if name:
        names[name.upper()] = result
        variables[name.upper()] = define(name, expr, variables)
        return None
    return result


def run_line(line):
    if (result := evaluate(line)) is not None:
        print(result)


def contains_error(value):
    """Whether a result is an Excel error such as #DIV/0!, or an array with one anywhere inside it."""
    if isinstance(value, XlError):
        return True
    # Arrays can hold other arrays: {1, 1/0} gives Array([[1, Array(#DIV/0!)]]).
    return isinstance(value, np.ndarray) and any(contains_error(item) for item in value.flat)


def defined_variables():
    return [variables.get(name, Variable(name)) for name in names]


def find_mistakes(path, text):
    return [f"{path}:{found.line}:{found.start + 1}: {found.message}" for found in check(text, defined_variables())]


def run_file(path):
    """Run a script. If it has mistakes, exit with a list of them instead of running any of it.

    Exit with 1 at the end if any printed result is an Excel error. Errors caught with IFERROR,
    or stored in a variable and never printed, don't count.
    """
    with open(path, encoding="utf-8") as file:
        text = file.read()
    if mistakes := find_mistakes(path, text):
        sys.exit("\n".join(mistakes))
    failed = False
    for number, line in enumerate(text.split("\n"), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            result = evaluate(line)
        except Exception as e:
            sys.exit(f"{path}:{number}: {e!r}")
        if result is None:
            continue
        print(result)
        if contains_error(result):
            failed = True
            sys.stdout.flush()  # So the message lands after the result when both go to one place.
            print(f"{path}:{number}: the result is an error", file=sys.stderr)
    if failed:
        sys.exit(1)


def check_file(path):
    """Print the mistakes in a script without running it. Return whether there are none."""
    mistakes = find_mistakes(path, path.read_text(encoding="utf-8"))
    print("\n".join(mistakes) or "No mistakes found")
    return not mistakes


def run_repl_line(line):
    line = line.strip()
    if not line or line.startswith("#"):
        return
    if mistakes := check(line, defined_variables()):
        for found in mistakes:
            print("Error:", found.message)
        return
    try:
        run_line(line)
    except Exception as e:
        print("Error:", repr(e))


def line_reader():
    """Return a function that asks for input, with completion if this is a terminal."""
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        return lambda: input("> ")
    # Imported here because running a script doesn't need it.
    from xlscript.prompt import create_prompt

    return create_prompt(defined_variables).prompt


def repl():
    read = line_reader()
    while text := read():
        # Pasting several lines into a terminal gives them all at once.
        for line in text.splitlines():
            run_repl_line(line)


def run_language_server():
    try:
        from xlscript.lsp import server
    except ModuleNotFoundError as e:
        if e.name not in ("lsprotocol", "pygls"):
            raise
        sys.exit("The language server needs extra packages. Install them with: uv tool install 'xlscriptpy[lsp]'")
    server.start_io()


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
    lsp: Annotated[bool, typer.Option("--lsp", help="Start the language server. Editors run this for you.")] = False,
) -> None:
    """Run an xlscript file, or start the REPL."""
    if lsp:
        run_language_server()
        return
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
