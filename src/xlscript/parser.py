"""Parse formulas, with support for calling functions that a script defines, such as `double = LAMBDA(x, x * 2)`."""

from collections import OrderedDict

import formulas
from formulas.tokens.function import Lambda
from formulas.tokens.operand import Range


class _Lambda(Lambda):
    """`formulas` gets the variables a LAMBDA or LET needs wrong if it contains another LAMBDA, or calls a variable."""

    def _process(self, attr, match, context=None, parser=None):
        attr = super()._process(attr, match, context, parser)
        if function := attr.get("func"):
            needed = function["calculation"].compile().inputs or ()
            function["external_inputs"] = OrderedDict(
                (name, Range(name, context, parser)) for name in needed if name not in function["vars"]
            )
        return attr


class _Parser(formulas.Parser):
    filters = [_Lambda if token is Lambda else token for token in formulas.Parser.filters]


def parse(expr: str):
    """Return the tokens in a formula, and a builder that can compile it. The formula has no `=` at the start."""
    # With `is_cell`, a function that `formulas` doesn't know is looked up as a variable.
    return _Parser(is_cell=True).ast("=" + expr.strip())
