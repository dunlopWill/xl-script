"""Tests for `xl_script.prompt`."""

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.completion import CompleteEvent
from prompt_toolkit.document import Document
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from xl_script.analysis import Variable
from xl_script.prompt import ScriptCompleter, argument_hint, create_prompt


def completions(text, cursor=None, requested=False):
    event = CompleteEvent(text_inserted=not requested, completion_requested=requested)
    return list(ScriptCompleter(lambda: [Variable("Price")]).get_completions(Document(text, cursor), event))


def test_completes_variable_with_original_spelling():
    first = completions("2 * pri")[0]

    assert (first.text, first.start_position) == ("Price", -3)


@pytest.mark.parametrize(
    ("text", "cursor", "inserted"),
    [("roun", None, "ROUND("), ("pi", None, "PI()"), ("tru", None, "TRUE"), ("roun(1, 2)", 4, "ROUND")],
)
def test_function_brackets(text, cursor, inserted):
    assert inserted in [completion.text for completion in completions(text, cursor)]


def test_empty_line_only_lists_everything_when_asked():
    assert completions("") == []
    assert completions("", requested=True)[0].text == "Price"


def test_argument_hint_highlights_current_argument():
    hint = argument_hint(Document("ROUND(1, "))

    assert "".join(text for _, text in hint).startswith("ROUND(number, num_digits)  ")
    assert [text for style, text in hint if style] == ["num_digits"]


def test_no_argument_hint_outside_a_function():
    assert argument_hint(Document("1 + ")) == []


def test_prompt_returns_typed_line():
    with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
        pipe.send_text("1 + 1\r")

        assert create_prompt(lambda: []).prompt() == "1 + 1"


def test_argument_hint_for_a_function_the_user_defined():
    hint = argument_hint(Document("double("), [Variable("double", ["x"], "LAMBDA(x, x * 2)")])

    assert "".join(text for _, text in hint) == "double(x)  Defined as LAMBDA(x, x * 2)"
