"""Tests for `xl_script.analysis`."""

import logging

import pytest

from xl_script import cli
from xl_script.analysis import (
    CATALOGUE,
    KNOWN_FUNCTIONS,
    Variable,
    check,
    complete,
    function_at,
    highlight,
    signature_at,
)


@pytest.fixture(autouse=True)
def clear_names():
    cli.names.clear()
    cli.variables.clear()


def problems(text):
    """Return (line number, underlined text, message) for each mistake."""
    lines = text.split("\n")
    return [(d.line, lines[d.line - 1][d.start : d.end], d.message) for d in check(text)]


VALID = [
    "# Order total\n\nprice = 20\nqty = 3\nprice * qty",
    "  price = 20\n  PRICE + 1",
    "x = 1\nx = x + 1",
    "qty = 3\nIF(qty >= 3, 0.1, 0)",
    "a = 1\nb = 2\na-b = 3",
    "1 = 1",
    "50% + 2^3",
    "TRUE",
    "IF(TRUE,,3)",
    'LEN("a, (b) # ""c""")',
    "SUM({1,2;3,4})",
    "ROUND(SUM(1, 2, 3), MAX(1, 2))",
    "IFERROR(#N/A, 0)",
    "stdev.s(1, 2)",
    "LET(a, 1, b, a + 1, a + b)",
    "SUM(MAP({1,2}, LAMBDA(v, v * 2)))",
    "SUM(MAP({1,2}, LAMBDA(x, SUM(MAP({1,2}, LAMBDA(y, x * y))))))",
    "double = LAMBDA(x, x * 2)\nDouble(4) + double(1)\nSUM(MAP({1,2}, double))",
    "inc = LAMBDA(x, x + 1)\ntwice = LAMBDA(f, x, f(f(x)))\ntwice(inc, 5)",
    "inc = LAMBDA(x, x + 1)\ninc = LAMBDA(x, inc(x) * 2)\ninc(1)",
    "inc = LAMBDA(x, x + 1)\nadd_one = inc\nadd_one(1)",
    "LET(f, LAMBDA(x, x * 2), f(4))",
    'greeting = LAMBDA("a, (b)")\ngreeting()',
    "max = 3\nMAX(1, max)",
]


@pytest.mark.parametrize("text", VALID)
def test_valid_scripts_have_no_mistakes_and_run(text):
    assert check(text) == []
    for line in text.split("\n"):
        if line.strip() and not line.startswith("#"):
            cli.run_line(line)


@pytest.mark.parametrize(
    ("text", "underlined", "message"),
    [
        ("SUMM(1)", "SUMM", "Did you mean `SUM`?"),
        ("QQZZXX(1)", "QQZZXX", "Unknown function `QQZZXX`"),
        ("foo + 1", "foo", "isn't defined yet"),
        ("pi * 2", "pi", "write `PI()`"),
        ("1 + (2", "(", "Missing `)`"),
        ("{1,2", "{", "Missing `}`"),
        ("SUM(1))", ")", "Unexpected `)`"),
        ("ROUND(1)", "ROUND", "`ROUND(number, num_digits)` needs 2 arguments, but got 1"),
        ("PI(1)", "PI", "needs 0 arguments, but got 1"),
        ("LEN()", "LEN", "needs 1 argument, but got 0"),
        ("IF(1, 2, 3, 4)", "IF", "needs 2 to 3 arguments, but got 4"),
        ("SUM()", "SUM", "needs at least 1 argument, but got 0"),
        ("VLOOKUP(1, {1,2})", "VLOOKUP", "needs 3 to 4 arguments, but got 2"),
        ("true = 4", "true", "reserved"),
        ("r1c1 = 4", "r1c1", "reserved"),
        ("a-b = 3", "a-b", "isn't a valid variable name"),
        ("tax rate = 3", "tax rate", "isn't a valid variable name"),
        ("2x = 3", "2x", "isn't a valid variable name"),
        ("x =", "=", "Nothing after `=`"),
        ("1 +", "+", "Nothing after `+`"),
        ("1 == 1", "==", "single `=`"),
        ('LEN("abc)', '"abc)', "Missing closing"),
        ("LEN(“abc”)", "“", "straight quotes"),
        ("LEN('abc')", "'", "double quotes"),
        ("x = 3 # note", "# note", "own line"),
        ("SUM (1, 2)", "SUM (", "Remove the space"),
        ("SUM(A1:B2)", "A1:B2", "Cell references"),
        ("1 + \\", "\\", "Unexpected `\\`"),
        ("LAMBDA()", "LAMBDA()", "Not a valid formula"),
        (",%", ",%", "Not a valid formula"),
        ("SUM(1;2)", "SUM(1;2)", "Not a valid formula"),
        ("sum = LAMBDA(x, x)\nsum(1, 2)", "sum", "already a built-in function"),
        ("countdown = LAMBDA(n, countdown(n - 1))", "countdown", "can't use itself"),
        ("adder = LAMBDA(n, LAMBDA(x, x + n))", "LAMBDA", "can't be another `LAMBDA`"),
    ],
)
def test_mistakes(text, underlined, message):
    [(line, actual, actual_message)] = problems(text)

    assert line == 1
    assert actual == underlined
    assert message in actual_message


FUNCTION = "Commission = LAMBDA(sale, rate, sale * rate)"


@pytest.mark.parametrize(
    ("line", "underlined", "message"),
    [
        ("commission(1)", "commission", "`Commission(sale, rate)` needs 2 arguments, but got 1"),
        ("comission(1, 2)", "comission", "Did you mean `Commission`?"),
        ("commission", "commission", "is a function. To use it, write `Commission(sale, rate)`"),
        ("commission * 2", "commission", "is a function"),
        ("ROUND(commission, 2)", "commission", "is a function"),
        ("LAMBDA(x, commission)", "commission", "is a function"),
        ("price = 3", None, None),
        ("total = 5 * commission(1, 2)", None, None),
        ("MAP({1,2}, {3,4}, commission)", None, None),
    ],
)
def test_functions_that_the_script_defines(line, underlined, message):
    found = problems(f"{FUNCTION}\n{line}")

    if message is None:
        assert found == []
        return
    [(number, actual, actual_message)] = found
    assert (number, actual) == (2, underlined)
    assert message in actual_message


def test_calling_a_value():
    [(_, underlined, message)] = problems("price = 5\ntotal = price\ntotal(3)")

    assert underlined == "total"
    assert message == "`total` is a value, not a function. To multiply, use `*`"


def test_unfinished_function_is_only_reported_once():
    assert [line for line, _, _ in problems("f = LAMBDA(x, (x * 2)\nf(1)")] == [1]


def test_help_for_functions_that_the_script_defines():
    text = f"{FUNCTION}\ncommission(5, "
    variable = Variable("Commission", ["sale", "rate"], "LAMBDA(sale, rate, sale * rate)")

    for found in (signature_at(text, 2, 14), signature_at("commission(5, ", 1, 14, [variable])):
        assert found and found.active == 1
        assert found.label == "Commission(sale, rate)"
    too_many = signature_at(text + "1, ", 2, 17)
    assert too_many and too_many.active is None
    assert signature_at("total = 1\ntotal(", 2, 6) is None

    item = complete(f"{FUNCTION}\ncomm", 2, 4)[0]
    assert (item.label, item.kind, item.signature) == ("Commission", "function", "Commission(sale, rate)")

    help = function_at(text, 2, 3)
    assert help and help.signature == "Commission(sale, rate)"
    assert help.description == "Defined as LAMBDA(sale, rate, sale * rate)"


def test_suggests_variable_with_original_spelling():
    [(line, underlined, message)] = problems("Price = 20\nprise * 2")

    assert (line, underlined) == (2, "prise")
    assert "Did you mean `Price`?" in message


def test_missing_operator():
    [(_, underlined, _)] = problems("a = 1\nb = 2\na b")

    assert underlined == "a b"


def test_variable_must_be_defined_before_use():
    assert [line for line, _, _ in problems("x + 1\nx = 2\nx + 1")] == [1]


def test_accepts_variables_that_are_already_defined():
    assert check("price * 2", [Variable("PRICE")]) == []


def test_mistake_in_assignment_is_not_repeated_on_later_lines():
    assert [line for line, _, _ in problems("x = SUMM(1)\nx + 1")] == [1]


def test_reports_every_mistake_in_column_order():
    assert [found[:2] for found in problems("  foo + SUMM(ROUND(1))\nbar")] == [
        (1, "foo"),
        (1, "SUMM"),
        (1, "ROUND"),
        (2, "bar"),
    ]


def test_running_an_unknown_function_does_not_make_it_known():
    logging.disable(logging.CRITICAL)
    try:
        with pytest.raises(Exception, match="SUMM"):
            cli.run_line("SUMM(1)")
    finally:
        logging.disable(logging.NOTSET)

    assert len(check("SUMM(1)")) == 1


@pytest.mark.parametrize("name", CATALOGUE)
def test_catalogue_example_works(name, capsys):
    example = CATALOGUE[name].example

    assert name in KNOWN_FUNCTIONS
    assert f"{name}(" in example
    assert check(example) == []
    cli.run_line(example)
    assert "#" not in capsys.readouterr().out


def test_complete_variables_come_before_functions():
    items = complete("Summary = 1\nsu", 2, 2)

    assert (items[0].label, items[0].kind) == ("Summary", "variable")
    total = next(item for item in items if item.label == "SUM")
    assert total.kind == "function"
    assert total.signature == "SUM(number1, [number2], ...)"
    assert total.description


def test_complete_inside_unfinished_formula():
    assert [item.label for item in complete("price = 2\nROUND(pric", 2, 10)][0] == "price"


def test_complete_matches_dotted_functions():
    assert [item.label for item in complete("stdev.", 1, 6)] == ["STDEV.P", "STDEV.S"]


def test_complete_ignores_variables_defined_later():
    assert "xyz" not in [item.label for item in complete("xy\nxyz = 1", 1, 2)]


@pytest.mark.parametrize("text", ["# su", 'LEN("su'])
def test_no_completions_in_comments_or_text(text):
    assert complete(text, 1, len(text)) == []


def test_complete_includes_variables_already_defined():
    assert complete("pri", 1, 3, [Variable("Price")])[0].label == "Price"


def test_complete_puts_common_functions_first():
    labels = [item.label for item in complete("s", 1, 1)]

    assert labels.index("SUM") < labels.index("SCAN")


@pytest.mark.parametrize(
    ("before", "name", "argument"),
    [
        ("ROUND(", "ROUND", "number"),
        ("x = round(1.5, ", "ROUND", "num_digits"),
        ("ROUND(SUM(1, 2), ", "ROUND", "num_digits"),
        ("ROUND(SUM(1", "SUM", "number1"),
        ("ROUND((1 + 2", "ROUND", "number"),
        ("LARGE({1,2,3", "LARGE", "array"),
        ("LARGE({1,2,3}, ", "LARGE", "k"),
        ("SUM(1, 2, 3, 4, 5", "SUM", "..."),
        ('LEFT("a, (b', "LEFT", "text"),
        ('LEFT("a, (b", ', "LEFT", "[num_chars]"),
    ],
)
def test_signature_at(before, name, argument):
    found = signature_at(before, 1, len(before))

    assert found and found.active is not None
    assert (found.name, found.args[found.active]) == (name, argument)


def test_signature_at_with_too_many_arguments():
    found = signature_at("ROUND(1, 2, ", 1, 12)

    assert found and found.active is None


@pytest.mark.parametrize("before", ["", "1 + ", "ROUND(1, 2)", "(1 + ", "# ROUND(", "SUMM(", "ROUND(ROW("])
def test_no_signature(before):
    assert signature_at(before, 1, len(before)) is None


def test_signature_at_uses_the_cursor_position():
    found = signature_at("x = 1\nROUND(1, 2)", 2, 7)

    assert found and found.active == 0


def test_complete_hides_internal_functions():
    assert not [item.label for item in complete("", 1, 0) if item.label.startswith("_")]


def test_highlight():
    text = '  # Note\n\nx = IF(true, 1.5, "a, b") & #N/A\nLEN("sum(1'

    assert [(line, token.kind, token.text) for line, token in highlight(text)] == [
        (1, "comment", "# Note"),
        (3, "variable", "x"),
        (3, "operator", "="),
        (3, "function", "IF"),
        (3, "keyword", "true"),
        (3, "number", "1.5"),
        (3, "string", '"a, b"'),
        (3, "operator", "&"),
        (3, "keyword", "#N/A"),
        (4, "function", "LEN"),
        (4, "string", '"sum(1'),
    ]
    lines = text.split("\n")
    assert all(lines[line - 1][token.start : token.end] == token.text for line, token in highlight(text))


def test_function_categories():
    """Each category is a heading in the docs, so this catches a misspelled one."""
    assert {function.category for function in CATALOGUE.values()} == {
        "Arrays",
        "Dates and times",
        "Engineering",
        "Finance",
        "Information",
        "Logic",
        "Lookup",
        "Maths",
        "Probability and tests",
        "Statistics",
        "Text",
    }


def test_functions_without_help():
    """If this fails after updating `formulas`, add help for the new functions that work."""
    undocumented = {name for name in KNOWN_FUNCTIONS if not name.startswith("_")} - CATALOGUE.keys()

    assert undocumented == {
        # Need spreadsheet cells.
        *("AREAS", "COLUMN", "ISFORMULA", "ROW"),
        # Need packages that aren't installed: statsmodels and bahttext.
        *("BAHTTEXT", "FORECAST.ETS", "FORECAST.ETS.CONFINT", "FORECAST.ETS.SEASONALITY", "FORECAST.ETS.STAT"),
        # Only used inside `formulas`.
        *("ARRAY", "ARRAYROW", "DUMMYFUNCTION", "SINGLE"),
    }
    assert not undocumented & {item.label for item in complete("", 1, 0)}


def test_functions_that_need_a_missing_package(monkeypatch):
    formula = CATALOGUE["GROUPBY"].example
    assert "GROUPBY" in [item.label for item in complete("group", 1, 5)]

    monkeypatch.setattr("xl_script.analysis.find_spec", lambda name: None)

    assert "xlscriptpy[tables]" in problems(formula)[0][2]
    assert complete("group", 1, 5) == []
