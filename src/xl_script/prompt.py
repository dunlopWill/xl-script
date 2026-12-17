"""Prompt for the REPL, with completion and hints about function arguments."""

from collections.abc import Callable, Iterable

from prompt_toolkit import PromptSession
from prompt_toolkit.application import get_app
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.filters import completion_is_selected
from prompt_toolkit.formatted_text import FormattedText
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.styles import Style

from xl_script.analysis import Item, Variable, complete, signature_at, word_before


class ScriptCompleter(Completer):
    def __init__(self, get_variables: Callable[[], Iterable[Variable]]):
        self.get_variables = get_variables

    def get_completions(self, document, complete_event):
        word = word_before(document.current_line_before_cursor)
        # With nothing typed, only list everything if the user asks by pressing Tab.
        if not word and not complete_event.completion_requested:
            return
        line, col = document.cursor_position_row + 1, document.cursor_position_col
        for item in complete(document.text, line, col, self.get_variables()):
            yield Completion(
                _inserted_text(item, document.current_char),
                start_position=-len(word),
                display=item.label,
                display_meta=item.signature or item.kind,
            )


def _inserted_text(item: Item, next_char: str) -> str:
    if item.kind != "function" or item.label in ("TRUE", "FALSE") or next_char == "(":
        return item.label
    return item.label + ("()" if item.signature.endswith("()") else "(")


def argument_hint(document, variables: Iterable[Variable] = ()) -> list[tuple[str, str]]:
    """Return the signature of the function being typed, with the current argument highlighted."""
    found = signature_at(document.text, document.cursor_position_row + 1, document.cursor_position_col, variables)
    if not found:
        return []
    hint = [("", f"{found.name}(")]
    for index, arg in enumerate(found.args):
        if index:
            hint.append(("", ", "))
        hint.append(("class:current-argument" if index == found.active else "", arg))
    return [*hint, ("", f")  {found.description}")]


def create_prompt(get_variables: Callable[[], Iterable[Variable]]) -> PromptSession[str]:
    """Create the REPL prompt. `get_variables` returns the variables that are set."""
    keys = KeyBindings()

    @keys.add("enter", filter=completion_is_selected)
    def choose_completion(event):
        """Keep the chosen completion and carry on typing, instead of running the unfinished line."""
        event.current_buffer.complete_state = None

    return PromptSession(
        "> ",
        completer=ScriptCompleter(get_variables),
        key_bindings=keys,
        bottom_toolbar=lambda: FormattedText(argument_hint(get_app().current_buffer.document, get_variables())),
        style=Style.from_dict({"bottom-toolbar": "noreverse", "current-argument": "bold underline"}),
    )
