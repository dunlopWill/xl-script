"""Language server, which gives editors the same help as the REPL. Start it with `xl_script --lsp`."""

from importlib.metadata import version

from lsprotocol import types
from pygls.capabilities import get_capability
from pygls.lsp.server import LanguageServer
from pygls.workspace import TextDocument

from xl_script.analysis import (
    HIGHLIGHT_KINDS,
    Signature,
    check,
    complete,
    function_at,
    highlight,
    signature_at,
    word_before,
)

server = LanguageServer("xl-script", version("xlscriptpy"))


def _position(document: TextDocument, position: types.Position) -> tuple[int, int]:
    """Return the line and column `analysis` uses for an editor position. Editors count some emoji as 2 columns."""
    found = document.position_codec.position_from_client_units(document.source.split("\n"), position)
    return found.line + 1, found.character


def _range(document: TextDocument, line: int, start: int, end: int) -> types.Range:
    return document.position_codec.range_to_client_units(
        document.source.split("\n"),
        types.Range(types.Position(line - 1, start), types.Position(line - 1, end)),
    )


@server.feature(types.TEXT_DOCUMENT_DID_OPEN)
@server.feature(types.TEXT_DOCUMENT_DID_CHANGE)
def publish_mistakes(ls: LanguageServer, params: types.DidOpenTextDocumentParams | types.DidChangeTextDocumentParams):
    document = ls.workspace.get_text_document(params.text_document.uri)
    diagnostics = [
        types.Diagnostic(
            range=_range(document, found.line, found.start, found.end),
            message=found.message,
            severity=types.DiagnosticSeverity.Error,
            source="xl-script",
        )
        for found in check(document.source)
    ]
    ls.text_document_publish_diagnostics(
        types.PublishDiagnosticsParams(uri=document.uri, version=document.version, diagnostics=diagnostics)
    )


@server.feature(types.TEXT_DOCUMENT_DID_CLOSE)
def clear_mistakes(ls: LanguageServer, params: types.DidCloseTextDocumentParams):
    ls.text_document_publish_diagnostics(types.PublishDiagnosticsParams(uri=params.text_document.uri, diagnostics=[]))


@server.feature(types.TEXT_DOCUMENT_COMPLETION, types.CompletionOptions(trigger_characters=["."]))
def completions(ls: LanguageServer, params: types.CompletionParams) -> list[types.CompletionItem]:
    document = ls.workspace.get_text_document(params.text_document.uri)
    line, col = _position(document, params.position)
    word = word_before(document.source.split("\n")[line - 1][:col])
    # Say what to replace, because editors may not treat names with dots, such as STDEV.S, as one word.
    replaced = _range(document, line, col - len(word), col)
    return [
        types.CompletionItem(
            label=item.label,
            kind=types.CompletionItemKind.Variable if item.kind == "variable" else types.CompletionItemKind.Function,
            detail=item.signature or None,
            documentation=item.description or None,
            sort_text=f"{index:04}",  # Editors sort by name otherwise.
            text_edit=types.TextEdit(replaced, item.label),
        )
        for index, item in enumerate(complete(document.source, line, col))
    ]


def _argument_labels(ls: LanguageServer, signature: Signature) -> list[str | tuple[int, int]]:
    """Say where each argument is in the signature, if the editor allows it.

    Otherwise editors look for the text, and would find the `s` of `sales(s)` in the wrong place.
    """
    option = "text_document.signature_help.signature_information.parameter_information.label_offset_support"
    if not get_capability(ls.client_capabilities, option):
        return list(signature.args)
    labels = []
    start = len(signature.name) + 1
    for arg in signature.args:
        labels.append((start, start + len(arg)))
        start += len(arg) + len(", ")
    return labels


@server.feature(types.TEXT_DOCUMENT_SIGNATURE_HELP, types.SignatureHelpOptions(trigger_characters=["(", ","]))
def signature_help(ls: LanguageServer, params: types.SignatureHelpParams) -> types.SignatureHelp | None:
    document = ls.workspace.get_text_document(params.text_document.uri)
    found = signature_at(document.source, *_position(document, params.position))
    if not found:
        return None
    # An index past the end means no argument is highlighted.
    active = len(found.args) if found.active is None else found.active
    signature = types.SignatureInformation(
        label=found.label,
        documentation=found.description,
        parameters=[types.ParameterInformation(label=label) for label in _argument_labels(ls, found)],
        # Set here as well because it is sent as null otherwise, which noice.nvim can't handle.
        active_parameter=active,
    )
    return types.SignatureHelp(signatures=[signature], active_signature=0, active_parameter=active)


@server.feature(types.TEXT_DOCUMENT_HOVER)
def hover(ls: LanguageServer, params: types.HoverParams) -> types.Hover | None:
    document = ls.workspace.get_text_document(params.text_document.uri)
    line, col = _position(document, params.position)
    found = function_at(document.source, line, col)
    if not found:
        return None
    text = f"```xlscript\n{found.signature}\n```\n\n{found.description}"
    if found.example:
        text += f"\n\nExample: `{found.example}`"
    return types.Hover(
        contents=types.MarkupContent(types.MarkupKind.Markdown, text),
        range=_range(document, line, found.start, found.end),
    )


@server.feature(
    types.TEXT_DOCUMENT_SEMANTIC_TOKENS_FULL,
    types.SemanticTokensLegend(token_types=HIGHLIGHT_KINDS, token_modifiers=[]),
)
def colours(ls: LanguageServer, params: types.SemanticTokensParams) -> types.SemanticTokens:
    document = ls.workspace.get_text_document(params.text_document.uri)
    data = []
    previous = types.Position(0, 0)
    for line, token in highlight(document.source):
        found = _range(document, line, token.start, token.end)
        # Each position is relative to the one before it, and columns start again on a new line.
        lines_down = found.start.line - previous.line
        column = found.start.character - (0 if lines_down else previous.character)
        length = found.end.character - found.start.character
        data += [lines_down, column, length, HIGHLIGHT_KINDS.index(token.kind), 0]
        previous = found.start
    return types.SemanticTokens(data=data)
