"""Corrections for functions that `formulas` gets wrong."""

import math
import random
import re

import formulas
import numpy as np
from formulas.functions import Array, wrap_func, wrap_ufunc
from formulas.tokens.operand import Error, XlError


def _trim(text):
    return " ".join(p for p in str(text).split(" ") if p)


def trim(text):
    return np.vectorize(_trim, otypes=[object])(text).view(Array)


def _randbetween(bottom, top):
    """`formulas` returns numbers that aren't whole."""
    if isinstance(bottom, bool) or isinstance(top, bool):
        return Error.errors["#VALUE!"]
    low, high = math.ceil(bottom), math.floor(top)
    return random.randint(low, high) if low <= high else Error.errors["#NUM!"]


def _as_text(value):
    if isinstance(value, bool):
        return str(value).upper()
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _regextest(text, pattern, case_sensitivity=0):
    """`formulas` only looks for a match at the start of the text."""
    if case_sensitivity not in (0, 1):
        return Error.errors["#VALUE!"]
    flags = re.IGNORECASE if case_sensitivity else 0
    return re.search(_as_text(pattern), _as_text(text), flags) is not None


def _size(axis):
    """`formulas` can only measure cell ranges, not arrays."""

    def size(array):
        array = np.atleast_2d(array)
        # A single error is a mistake to pass on, but errors inside a larger array still count.
        if array.size == 1 and isinstance(array.item(), XlError):
            return array.item()
        return array.shape[axis]

    return wrap_func(size)


def apply():
    """Replace the functions in `formulas` with the corrected ones."""
    functions = formulas.get_functions()
    functions["TRIM"] = trim
    functions["ROWS"] = _size(0)
    functions["COLUMNS"] = _size(1)
    functions["RANDBETWEEN"] = wrap_ufunc(_randbetween, input_parser=lambda *args: args)
    functions["REGEXTEST"] = functions["_XLFN.REGEXTEST"] = wrap_ufunc(
        _regextest, input_parser=lambda *args: args, check_nan=False
    )
