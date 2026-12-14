"""Tests for `xl_script.fixes`."""

import pytest

from xl_script import cli


def result(formula, capsys):
    cli.run_line(formula)
    return capsys.readouterr().out.strip()


def test_randbetween_returns_every_whole_number_in_range(capsys):
    assert {result("RANDBETWEEN(1, 3)", capsys) for _ in range(200)} == {"1", "2", "3"}


@pytest.mark.parametrize(
    ("formula", "expected"),
    [
        ("RANDBETWEEN(1.5, 2.5)", "2"),
        ("RANDBETWEEN(5, 1)", "#NUM!"),
        ("RANDBETWEEN(1/0, 2)", "#DIV/0!"),
        ("RANDBETWEEN({1,5}, {1,5})", "[[1 5]]"),
        ('REGEXTEST("order 123", "[0-9]+")', "True"),
        ('REGEXTEST("order", "[0-9]+")', "False"),
        ('REGEXTEST("a1", "^1")', "False"),
        ('REGEXTEST("ABC", "b")', "False"),
        ('REGEXTEST("ABC", "b", 1)', "True"),
        ('REGEXTEST(123, "^123$")', "True"),
        ('REGEXTEST({"a1","b"}, "[0-9]")', "[[True False]]"),
        ('REGEXTEST("a", "(")', "[[#VALUE!]]"),
        ('REGEXTEST(NA(), "a")', "#N/A"),
        ('IF(REGEXTEST("x1", "[0-9]"), "yes", "no")', "yes"),
        ("ROWS({1,2,3;4,5,6})", "2"),
        ("COLUMNS({1,2,3;4,5,6})", "3"),
        ("ROWS({1,2,3})", "1"),
        ("ROWS(5)", "1"),
        ("ROWS(1/0)", "#DIV/0!"),
        ("ROWS({1;#N/A})", "2"),
        ("ROWS(FILTER({1;2;3}, {1;2;3} > 1)) + 1", "3.0"),
        ('TRIM("  a   b ")', "a b"),
    ],
)
def test_fixed_functions(formula, expected, capsys):
    assert result(formula, capsys) == expected
