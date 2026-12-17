"""Python side of the "Try it" page. JavaScript calls these functions, and gets JSON back from the ones with results."""

import json
from dataclasses import asdict

from xl_script import analysis
from xl_script.cli import defined_variables, names, run_file, run_repl_line, variables

__all__ = [
    "check",
    "complete",
    "complete_repl",
    "function_at",
    "function_at_repl",
    "highlight",
    "run_repl_line",
    "run_script",
    "signature_at",
    "signature_at_repl",
]


def run_script(text):
    with open("script.xlscript", "w", encoding="utf-8") as file:
        file.write(text)
    # Run with no variables set, then put the REPL's variables back.
    saved = dict(names), dict(variables)
    names.clear()
    variables.clear()
    try:
        run_file("script.xlscript")
    except SystemExit as e:
        print(e)
    finally:
        for current, before in zip((names, variables), saved, strict=True):
            current.clear()
            current.update(before)


def highlight(text):
    return json.dumps(
        [{"line": line, "start": t.start, "end": t.end, "kind": t.kind} for line, t in analysis.highlight(text)]
    )


def check(text):
    return json.dumps([asdict(found) for found in analysis.check(text)])


def complete(text, line, col):
    return json.dumps([asdict(item) for item in analysis.complete(text, line, col)])


def complete_repl(text, line, col):
    return json.dumps([asdict(item) for item in analysis.complete(text, line, col, defined_variables())])


def signature_at(text, line, col, defined=()):
    found = analysis.signature_at(text, line, col, defined)
    return json.dumps(found and asdict(found))


def signature_at_repl(text, line, col):
    return signature_at(text, line, col, defined_variables())


def function_at(text, line, col, defined=()):
    found = analysis.function_at(text, line, col, defined)
    return json.dumps(found and {"line": line, **asdict(found)})


def function_at_repl(text, line, col):
    return function_at(text, line, col, defined_variables())
