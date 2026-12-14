"""Python side of the "Try it" page. JavaScript calls these functions, and gets JSON back from the ones with results."""

import json
from dataclasses import asdict

from xl_script import analysis
from xl_script.cli import names, run_file, run_repl_line, spellings, variable_names

__all__ = [
    "check",
    "complete",
    "complete_repl",
    "function_at",
    "highlight",
    "run_repl_line",
    "run_script",
    "signature_at",
]


def run_script(text):
    with open("script.xlscript", "w", encoding="utf-8") as file:
        file.write(text)
    # Run with no variables set, then put the REPL's variables back.
    saved = dict(names), dict(spellings)
    names.clear()
    spellings.clear()
    try:
        run_file("script.xlscript")
    except SystemExit as e:
        print(e)
    finally:
        for current, before in zip((names, spellings), saved, strict=True):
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
    return json.dumps([asdict(item) for item in analysis.complete(text, line, col, variable_names())])


def signature_at(text, line, col):
    found = analysis.signature_at(text, line, col)
    return json.dumps(found and asdict(found))


def function_at(text, line, col):
    token = analysis.function_at(text, line, col)
    if not token:
        return json.dumps(None)
    name = token.text.upper()
    entry = analysis.CATALOGUE[name]
    return json.dumps(
        {
            "line": line,
            "start": token.start,
            "end": token.end,
            "signature": analysis.signature_text(name),
            "description": entry.doc,
            "example": entry.example,
        }
    )
