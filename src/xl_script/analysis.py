"""Find mistakes in a script, and suggest completions, without running it.

Lines are numbered from 1. Columns are counted from 0, so `line[start:end]` is the text a diagnostic refers to.
"""

import difflib
import json
import re
import warnings
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from importlib.resources import files
from importlib.util import find_spec

import formulas

from xl_script.parser import parse


@dataclass(frozen=True)
class Diagnostic:
    """A mistake in a script."""

    line: int
    start: int
    end: int
    message: str


@dataclass(frozen=True)
class Variable:
    """A name that a script has set. `args` is None unless it's a function, made with LAMBDA."""

    name: str
    args: list[str] | None = None
    formula: str = ""

    @property
    def signature(self) -> str:
        return "" if self.args is None else f"{self.name}({', '.join(self.args)})"

    @property
    def description(self) -> str:
        return "" if self.args is None else f"Defined as {self.formula}"


@dataclass(frozen=True)
class Item:
    """A completion. `signature` and `description` are empty for variables that aren't functions."""

    label: str
    kind: str  # "variable" or "function"
    signature: str = ""
    description: str = ""


@dataclass(frozen=True)
class Signature:
    """Help for the function call around the cursor. `active` is the index in `args` of the argument being typed."""

    name: str
    args: list[str]
    active: int | None  # None if there are too many arguments.
    description: str

    @property
    def label(self) -> str:
        return f"{self.name}({', '.join(self.args)})"


@dataclass(frozen=True)
class FunctionHelp:
    """Help for the function name between two columns. `example` is empty for functions that the script defines."""

    start: int
    end: int
    signature: str
    description: str
    example: str = ""


@dataclass(frozen=True)
class Function:
    """Help for a function. Arguments in [brackets] are optional, and "..." means any number more."""

    category: str  # A heading on the "Functions" page of the docs.
    args: list[str]
    doc: str
    example: str
    common: bool = False
    needs: str = ""  # A package from the `tables` extra.

    @property
    def min_args(self) -> int:
        return sum(arg != "..." and not arg.startswith("[") for arg in self.args)

    @property
    def max_args(self) -> int | None:
        return None if "..." in self.args else len(self.args)

    @property
    def is_available(self) -> bool:
        return not self.needs or find_spec(self.needs) is not None


CATALOGUE = {
    name: Function(**entry)
    for name, entry in json.loads(files("xl_script").joinpath("functions.json").read_text(encoding="utf-8")).items()
}

# `formulas` has code that Python warns about the first time it is loaded, which get_functions() does below.
warnings.filterwarnings("ignore", category=SyntaxWarning)

# Copied at import, because `formulas` adds unknown names to its own dictionary when a script uses them.
# LET and LAMBDA are handled by its parser instead of being listed.
KNOWN_FUNCTIONS = frozenset(formulas.get_functions()) | {"LET", "LAMBDA"}
# Functions that can be given another function to use.
TAKES_FUNCTION = {"MAP", "REDUCE", "SCAN", "BYROW", "BYCOL", "MAKEARRAY", "GROUPBY", "PIVOTBY", "LET"}
COMMON_FUNCTIONS = [name for name, entry in CATALOGUE.items() if entry.common]
# Common functions come first. Functions without help aren't suggested, because they don't work in a script:
# they need spreadsheet cells or extra packages, or are only used inside `formulas`.
SUGGESTED_FUNCTIONS = sorted(CATALOGUE, key=lambda name: (name not in COMMON_FUNCTIONS, name))

TOKEN = re.compile(
    r"""
    (?P<space>\s+)
  | (?P<string>"(?:[^"]|"")*")
  | (?P<error>\#(?:N/A|[A-Z0-9/]+[!?]))
  | (?P<ref>[\w.$]*[$!:][\w.$!:]+)
  | (?P<number>(?:\d+\.?\d*|\.\d+))
  | (?P<name>[^\W\d][\w.]*)
  | (?P<other>.)
    """,
    re.VERBOSE | re.IGNORECASE,
)


@dataclass(frozen=True)
class Token:
    kind: str
    text: str
    start: int
    end: int


@dataclass
class Call:
    name: Token
    args: list[list[Token]] = field(default_factory=lambda: [[]])

    @property
    def arg_count(self) -> int:
        return 0 if self.args == [[]] else len(self.args)


def split_assignment(line: str) -> tuple[str, str]:
    """Split a line into a variable name and a formula. The name is empty if the line isn't an assignment."""
    name, eq, expr = line.partition("=")
    if eq and name.strip().isidentifier():
        return name.strip(), expr
    return "", line


def define(name: str, expr: str, variables: Mapping[str, Variable]) -> Variable:
    """Describe the variable that an assignment sets. `variables` is the ones before it, by uppercase name."""
    tokens = [token for token in _scan(expr, 0) if token.kind != "space"]
    if len(tokens) == 1 and (same := variables.get(tokens[0].text.upper())):
        return Variable(name, same.args, same.formula)
    return Variable(name, _lambda_args(tokens), expr.strip())


def _define_all(lines, defined):
    """Return the variables that are set after some lines, by uppercase name."""
    variables = {variable.name.upper(): variable for variable in defined}
    for line in lines:
        name, expr = split_assignment(line)
        if name:
            variables[name.upper()] = define(name, expr, variables)
    return variables


def check(text: str, defined: Iterable[Variable] = ()) -> list[Diagnostic]:
    """Return the mistakes in a script, in order. `defined` is the variables that are already set."""
    diagnostics = []
    variables = _define_all([], defined)
    for number, line in enumerate(text.split("\n"), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        name, expr = split_assignment(line)
        problems = _check_line(line, name, expr, variables)
        diagnostics += [Diagnostic(number, start, end, message) for start, end, message in sorted(problems)]
        if name:
            # Define it even if the formula is wrong, so later lines don't report the same mistake again.
            variables[name.upper()] = define(name, expr, variables)
    return diagnostics


def word_before(text: str) -> str:
    """Return the unfinished name at the end of some text, which a completion would replace."""
    match = re.search(r"[\w.]*$", text)
    return match.group() if match else ""


def complete(text: str, line: int, col: int, defined: Iterable[Variable] = ()) -> list[Item]:
    """Return the variables and functions that could be typed at a position, variables first.

    `defined` is the variables that are already set.
    """
    lines = text.split("\n")
    before = lines[line - 1][:col]
    if before.lstrip().startswith("#") or before.count('"') % 2:
        return []
    prefix = word_before(before).upper()

    items = [
        Item(found.name, "variable" if found.args is None else "function", found.signature, found.description)
        for key, found in sorted(_define_all(lines[: line - 1], defined).items())
        if key.startswith(prefix)
    ]
    for name in SUGGESTED_FUNCTIONS:
        if name.startswith(prefix) and CATALOGUE[name].is_available:
            items.append(Item(name, "function", signature_text(name), CATALOGUE[name].doc))
    return items


def signature_at(text: str, line: int, col: int, defined: Iterable[Variable] = ()) -> Signature | None:
    """Return help for the innermost function call around a position, or None if there isn't any.

    `defined` is the variables that are already set.
    """
    lines = text.split("\n")
    before = lines[line - 1][:col]
    if before.lstrip().startswith("#"):
        return None
    tokens = _scan(before, 0)
    # Ignore an unfinished string, because it could contain commas and parentheses.
    unfinished = next((index for index, token in enumerate(tokens) if token.text == '"'), len(tokens))
    _, unclosed = _walk_calls(tokens[:unfinished])
    call = next((call for call in reversed(unclosed) if call), None)
    if not call:
        return None

    name = call.name.text.upper()
    active = len(call.args) - 1
    if name not in KNOWN_FUNCTIONS:
        variable = _define_all(lines[: line - 1], defined).get(name)
        if not variable or variable.args is None:
            return None
        return Signature(
            variable.name, variable.args, active if active < len(variable.args) else None, variable.description
        )
    if name not in CATALOGUE:
        return None
    entry = CATALOGUE[name]
    if active >= len(entry.args):
        active = len(entry.args) - 1 if entry.max_args is None else None
    return Signature(name, entry.args, active, entry.doc)


def function_at(text: str, line: int, col: int, defined: Iterable[Variable] = ()) -> FunctionHelp | None:
    """Return help for the function whose name is at a position, or None if there isn't any.

    `defined` is the variables that are already set.
    """
    lines = text.split("\n")
    current = lines[line - 1]
    if current.lstrip().startswith("#"):
        return None
    tokens = _scan(current, 0)
    for index, token in enumerate(tokens):
        if token.kind != "name" or not token.start <= col <= token.end:
            continue
        name = token.text.upper()
        if _is_function(tokens, index) and name in KNOWN_FUNCTIONS:
            if name not in CATALOGUE:
                return None
            entry = CATALOGUE[name]
            return FunctionHelp(token.start, token.end, signature_text(name), entry.doc, entry.example)
        variable = _define_all(lines[: line - 1], defined).get(name)
        if variable and variable.args is not None:
            return FunctionHelp(token.start, token.end, variable.signature, variable.description)
        return None
    return None


# The names are from the language server protocol. It has none for constants, so TRUE and #N/A are keywords.
HIGHLIGHT_KINDS = ["comment", "string", "number", "keyword", "function", "variable", "operator"]


def highlight(text: str) -> list[tuple[int, Token]]:
    """Return the parts of a script to colour, with their line numbers. Each `kind` is one of HIGHLIGHT_KINDS."""
    highlights = []
    for number, line in enumerate(text.split("\n"), 1):
        line = line.rstrip()
        if line.lstrip().startswith("#"):
            start = line.index("#")
            highlights.append((number, Token("comment", line[start:], start, len(line))))
            continue
        tokens = _scan(line, 0)
        for index, token in enumerate(tokens):
            if token.text == '"':
                # The text isn't finished yet, so it runs to the end of the line.
                highlights.append((number, Token("string", line[token.start :], token.start, len(line))))
                break
            if kind := _highlight_kind(tokens, index):
                highlights.append((number, Token(kind, token.text, token.start, token.end)))
    return highlights


def _highlight_kind(tokens, index):
    token = tokens[index]
    if token.kind in ("string", "number"):
        return token.kind
    if token.kind == "error" or token.text.upper() in ("TRUE", "FALSE"):
        return "keyword"
    if token.kind == "name":
        return "function" if _is_function(tokens, index) else "variable"
    return "operator" if token.text in "+-*/^&%=<>" else None


def _check_line(line, name, expr, variables):
    """Yield (start, end, message) for each mistake in a line."""
    if name and _is_reserved(name):
        start = line.index(name)
        yield start, start + len(name), f"`{name}` is reserved, so it can't be used as a variable name"
    elif name.upper() in KNOWN_FUNCTIONS and define(name, expr, variables).args is not None:
        start = line.index(name)
        yield start, start + len(name), f"`{name}` is already a built-in function, so choose another name for yours"

    offset = len(line) - len(expr)
    if not expr.strip():
        yield offset - 1, offset, "Nothing after `=`"
        return

    tokens = _scan(expr, offset)
    parsed = _parse(expr)
    undefined = [] if parsed is None else _undefined_names(tokens, variables)

    if not name and (bad_name := _bad_variable_name(line, tokens, parsed, variables)):
        yield bad_name
    elif parsed is None:
        yield _syntax_error(tokens)
    else:
        yield from _missing_operators(tokens)
        for token in tokens:
            if token.kind == "ref":
                yield token.start, token.end, f"Cell references like `{token.text}` aren't supported"
            elif token.text == "\\":
                yield token.start, token.end, "Unexpected `\\`"
        for token in undefined:
            yield token.start, token.end, _undefined_message(token.text, variables)
        local = _local_names(tokens)
        for call in _calls(tokens):
            if message := _call_error(call, name, variables, local):
                yield call.name.start, call.name.end, message
        yield from _misplaced_functions(tokens, name, variables, local)


def _parse(expr):
    """Return the tokens `formulas` finds in a formula, or None if it isn't valid."""
    try:
        return parse(expr)[0]
    except Exception:
        # Usually a FormulaError, but some invalid formulas make the parser fail with other errors.
        return None


def _is_reserved(name):
    """Whether a formula would read `name` as something else, such as the value TRUE."""
    parsed = _parse(name)
    return parsed is None or [token.name for token in parsed] != [name.upper()] or name.upper() in ("TRUE", "FALSE")


def _scan(expr, offset):
    return [
        Token(match.lastgroup or "", match.group(), match.start() + offset, match.end() + offset)
        for match in TOKEN.finditer(expr)
    ]


def _is_function(tokens, index):
    return tokens[index].kind == "name" and index + 1 < len(tokens) and tokens[index + 1].text == "("


def _calls(tokens):
    """Return the function calls in a formula, with the tokens of each argument."""
    return _walk_calls(tokens)[0]


def _walk_calls(tokens):
    """Return every function call, and a stack of the brackets left open, outermost first."""
    calls = []
    stack: list[Call | None] = []  # None is a plain parenthesis or an array.
    for index, token in enumerate(tokens):
        if token.kind == "space":
            continue
        if token.text in (")", "}") and stack:
            stack.pop()
        if token.text == "," and stack and stack[-1]:
            stack[-1].args.append([])
            enclosing = stack[:-1]
        else:
            enclosing = stack
        for call in enclosing:
            if call:
                call.args[-1].append(token)
        if token.text == "(" and index and _is_function(tokens, index - 1):
            call = Call(tokens[index - 1])
            calls.append(call)
            stack.append(call)
        elif token.text in ("(", "{"):
            stack.append(None)
    return calls, stack


def _lambda_args(tokens):
    """Return the names a LAMBDA takes, or None if a formula isn't just a LAMBDA. The tokens have no spaces."""
    if not tokens or tokens[0].text.upper() != "LAMBDA" or not (calls := _calls(tokens)):
        return None
    *args, _ = calls[0].args
    inside = {token for arg in calls[0].args for token in arg}
    # The LAMBDA ends with the formula, or its closing bracket is missing, which is reported separately.
    if tokens[-1] in inside or tokens[-2] in inside:
        return ["".join(token.text for token in arg) for arg in args]
    return None


def _local_names(tokens):
    """Return the names created by LET and LAMBDA, in uppercase."""
    local = set()
    for call in _calls(tokens):
        function = call.name.text.upper()
        if function in ("LET", "LAMBDA"):
            step = 2 if function == "LET" else 1
            for arg in call.args[:-1:step]:
                if len(arg) == 1:
                    local.add(arg[0].text.upper())
    return local


def _undefined_names(tokens, variables):
    local = _local_names(tokens)
    return [
        token
        for index, token in enumerate(tokens)
        if token.kind == "name"
        and not _is_function(tokens, index)
        and token.text.upper() not in local | variables.keys() | {"TRUE", "FALSE"}
    ]


def _undefined_message(name, variables):
    key = name.upper()
    if match := difflib.get_close_matches(key, variables, n=1):
        return f"`{name}` isn't defined yet. Did you mean `{variables[match[0]].name}`?"
    if key in KNOWN_FUNCTIONS:
        return f"`{name}` isn't defined yet. To use the function, write `{signature_text(key) or key + '()'}`"
    return f"`{name}` isn't defined yet"


def _misplaced_functions(tokens, assigned, variables, local):
    """Find functions used as if they were values. They can only be renamed, or given to a function that uses them."""
    tokens = [token for token in tokens if token.kind != "space"]
    allowed = set(tokens) if assigned and len(tokens) == 1 else set()
    for call in _calls(tokens):
        name = call.name.text.upper()
        if name == "LAMBDA" and _lambda_args(call.args[-1]) is not None:
            token = call.args[-1][0]
            yield token.start, token.end, "The result of a `LAMBDA` can't be another `LAMBDA`"
        args = call.args[:-1] if name == "LET" else call.args
        if name in TAKES_FUNCTION or (name not in KNOWN_FUNCTIONS and name in local | variables.keys()):
            allowed |= {arg[0] for arg in args if len(arg) == 1}
    for index, token in enumerate(tokens):
        if token.kind != "name" or token in allowed or _is_function(tokens, index) or token.text.upper() in local:
            continue
        variable = variables.get(token.text.upper())
        if variable and variable.args is not None:
            yield token.start, token.end, f"`{token.text}` is a function. To use it, write `{variable.signature}`"


def _call_error(call, assigned, variables, local):
    """Explain what's wrong with a call, if anything. `assigned` is the name that the line sets."""
    name = call.name.text.upper()
    variable = variables.get(name)
    if name not in KNOWN_FUNCTIONS:
        if name in local:
            return None
        if variable and variable.args is None:
            return f"`{call.name.text}` is a value, not a function. To multiply, use `*`"
        if variable:
            count = len(variable.args)
            return _arg_count_error(variable.signature, count, count, call.arg_count)
        if name == assigned.upper():
            return f"`{call.name.text}` can't use itself"
        functions = [key for key, found in variables.items() if found.args is not None]
        if match := difflib.get_close_matches(name, functions, n=1):
            return f"Unknown function `{call.name.text}`. Did you mean `{variables[match[0]].name}`?"
        match = difflib.get_close_matches(name, COMMON_FUNCTIONS, n=1) or difflib.get_close_matches(
            name, SUGGESTED_FUNCTIONS, n=1
        )
        return f"Unknown function `{call.name.text}`" + (f". Did you mean `{match[0]}`?" if match else "")

    if variable and variable.args is not None:
        return None  # The script tried to replace a built-in function, which has already been reported.
    entry = CATALOGUE.get(name)
    if not entry:
        return None
    if not entry.is_available:
        return f"`{name}` needs the `tables` extra. Install it with: uv tool install 'xlscriptpy[tables]'"
    return _arg_count_error(signature_text(name), entry.min_args, entry.max_args, call.arg_count)


def _arg_count_error(signature, low, high, count):
    if count >= low and (high is None or count <= high):
        return None
    if high is None:
        expected = f"at least {low}"
    elif low == high:
        expected = str(low)
    else:
        expected = f"{low} to {high}"
    plural = "" if (high or low) == 1 else "s"
    return f"`{signature}` needs {expected} argument{plural}, but got {count}"


def signature_text(name: str) -> str:
    """Return a function with its arguments, or nothing if there is no help for it."""
    return f"{name}({', '.join(CATALOGUE[name].args)})" if name in CATALOGUE else ""


def _missing_operators(tokens):
    """Yield names separated only by a space. Excel reads that as a cell range, which gives 0 here."""
    for left, space, right in zip(tokens, tokens[1:], tokens[2:], strict=False):
        if (left.kind, space.kind, right.kind) == ("name", "space", "name"):
            yield left.start, right.end, f"Missing operator between `{left.text}` and `{right.text}`"


def _bad_variable_name(line, tokens, parsed, variables):
    """Spot an assignment whose name isn't allowed, such as `tax-rate = 0.2`.

    `a - b = 3` is also a valid comparison, so this only applies if no part of the name is a variable.
    """
    match = re.match(r"\s*([\w.][\w.\- ]*?)\s*=(?!=)", line)
    if not match:
        return None
    names = [token.text.upper() for token in tokens if token.kind == "name" and token.end <= match.end(1)]
    if not names or any(name in variables or name in ("TRUE", "FALSE") for name in names):
        return None
    message = f"`{match[1]}` isn't a valid variable name. Use letters, digits and underscores, starting with a letter"
    return match.start(1), match.end(1), message


def _syntax_error(tokens):
    """Explain why a formula couldn't be parsed, as specifically as possible."""
    tokens = [token for token in tokens if token.kind != "space"]
    opened = []
    for previous, token in zip([None, *tokens], tokens, strict=False):
        if token.text == '"':
            return token.start, tokens[-1].end, 'Missing closing `"`'
        if token.text in ("“", "”"):
            return token.start, token.end, 'Use straight quotes (`"`) around text'
        if token.text == "'":
            return token.start, token.end, 'Use double quotes (`"`) around text'
        if token.text == "#":
            return token.start, tokens[-1].end, "Comments must be on their own line"
        if token.text == "=" and previous and previous.text == "=":
            return previous.start, token.end, "Use a single `=` to compare values"
        if token.text in ("(", "{"):
            opened.append(token)
        elif token.text in (")", "}"):
            if not opened or opened.pop().text + token.text not in ("()", "{}"):
                return token.start, token.end, f"Unexpected `{token.text}`"
    if opened:
        missing = ")" if opened[-1].text == "(" else "}"
        return opened[-1].start, opened[-1].end, f"Missing `{missing}` to close this `{opened[-1].text}`"
    for previous, token in zip(tokens, tokens[1:], strict=False):
        if token.text == "(" and previous.text.upper() in KNOWN_FUNCTIONS and previous.end < token.start:
            return previous.start, token.end, f"Remove the space between `{previous.text}` and `(`"
    if tokens[-1].text in ("+", "-", "*", "/", "^", "&", "<", ">", "="):
        return tokens[-1].start, tokens[-1].end, f"Nothing after `{tokens[-1].text}`"
    return tokens[0].start, tokens[-1].end, "Not a valid formula"
