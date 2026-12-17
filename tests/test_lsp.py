"""Tests for `xl_script.lsp`, talking to a real server process like an editor does."""

import asyncio
import sys

import pytest
from lsprotocol import types
from pygls.lsp.client import LanguageClient

from xl_script.analysis import CATALOGUE, HIGHLIGHT_KINDS, signature_text

URI = "file:///script.xlscript"


def with_server(text, use, capabilities=None):
    """Open a script in a new server, then return the result of `use(client, published)`."""

    async def run():
        client = LanguageClient("test", "1")
        published = asyncio.Queue()

        @client.feature(types.TEXT_DOCUMENT_PUBLISH_DIAGNOSTICS)
        def receive(params):
            published.put_nowait(params)

        await client.start_io(sys.executable, "-m", "xl_script", "--lsp")
        await client.initialize_async(types.InitializeParams(capabilities=capabilities or types.ClientCapabilities()))
        client.initialized(types.InitializedParams())
        client.text_document_did_open(types.DidOpenTextDocumentParams(types.TextDocumentItem(URI, "xlscript", 1, text)))
        result = await use(client, published)
        await client.shutdown_async(None)
        client.exit(None)
        await client.stop()
        return result

    return asyncio.run(asyncio.wait_for(run(), timeout=30))


def at(line, character):
    return {"text_document": types.TextDocumentIdentifier(URI), "position": types.Position(line, character)}


def test_mistakes_are_published_when_opened_changed_and_closed():
    async def use(client, published):
        opened = await published.get()
        client.text_document_did_change(
            types.DidChangeTextDocumentParams(
                types.VersionedTextDocumentIdentifier(version=2, uri=URI),
                [types.TextDocumentContentChangeWholeDocument("SUM(1)\nfoo")],
            )
        )
        changed = await published.get()
        client.text_document_did_close(types.DidCloseTextDocumentParams(types.TextDocumentIdentifier(URI)))
        return opened, changed, await published.get()

    opened, changed, closed = with_server('x = 1\r\n"😋" & SUMM(1)\r\n', use)

    [mistake] = opened.diagnostics
    assert mistake.message == "Unknown function `SUMM`. Did you mean `SUM`?"
    # The emoji counts as 2 columns.
    assert mistake.range == types.Range(types.Position(1, 7), types.Position(1, 11))
    assert [found.range.start.line for found in changed.diagnostics] == [1]
    assert not closed.diagnostics


def test_completion():
    async def use(client, _):
        return await client.text_document_completion_async(types.CompletionParams(**at(1, 8)))

    items = with_server("Stdev = 1\n1 + stde", use)

    assert items[0].label == "Stdev"
    assert [item.sort_text for item in items] == sorted(item.sort_text for item in items)
    dotted = next(item for item in items if item.label == "STDEV.S")
    assert dotted.text_edit == types.TextEdit(types.Range(types.Position(1, 4), types.Position(1, 8)), "STDEV.S")


@pytest.mark.parametrize(("text", "active"), [("ROUND(1", 0), ("ROUND(1, ", 1), ("ROUND(1, 2, ", 2)])
def test_signature_help(text, active):
    async def use(client, _):
        return await client.text_document_signature_help_async(types.SignatureHelpParams(**at(0, len(text))))

    found = with_server(text, use)

    assert found.signatures[0].label == "ROUND(number, num_digits)"
    assert found.active_parameter == active
    assert found.signatures[0].active_parameter == active


def test_hover():
    async def use(client, _):
        return [
            await client.text_document_hover_async(types.HoverParams(**at(line, character)))
            for line, character in [(1, 6), (1, 12), (0, 3)]
        ]

    function, variable, comment = with_server("# ROUND(1)\nx = round(price, 2)", use)

    assert "ROUND(number, num_digits)" in function.contents.value
    assert function.range == types.Range(types.Position(1, 4), types.Position(1, 9))
    assert variable is None
    assert comment is None


def test_help_for_functions_that_the_script_defines():
    async def use(client, _):
        return (
            await client.text_document_signature_help_async(types.SignatureHelpParams(**at(1, 6))),
            await client.text_document_hover_async(types.HoverParams(**at(1, 2))),
        )

    offsets = types.ClientSignatureParameterInformationOptions(label_offset_support=True)
    information = types.ClientSignatureInformationOptions(parameter_information=offsets)
    signature_help = types.SignatureHelpClientCapabilities(signature_information=information)
    capabilities = types.ClientCapabilities(
        text_document=types.TextDocumentClientCapabilities(signature_help=signature_help)
    )
    found, hover = with_server("sales = LAMBDA(s, t, s * t)\nsales(1, 2)", use, capabilities)

    assert found.signatures[0].label == "sales(s, t)"
    # The `s` inside the brackets, not the one at the start of `sales`.
    assert [tuple(parameter.label) for parameter in found.signatures[0].parameters] == [(6, 7), (9, 10)]
    assert "sales(s, t)" in hover.contents.value
    assert "Example" not in hover.contents.value


@pytest.mark.parametrize("name", CATALOGUE)
def test_editors_can_find_each_argument_in_the_signature(name):
    """Editors highlight the first match for an argument, so it mustn't appear earlier inside another one."""
    signature = signature_text(name)
    position = len(name) + 1
    for arg in CATALOGUE[name].args:
        assert signature.index(arg) == position
        position += len(arg) + len(", ")


def test_colours_are_sent_as_relative_positions():
    async def use(client, _):
        params = types.SemanticTokensParams(types.TextDocumentIdentifier(URI))
        return await client.text_document_semantic_tokens_full_async(params)

    found = with_server('# a\r\n\r\n"😋" & x\r\n', use)

    kinds = HIGHLIGHT_KINDS
    assert list(found.data) == [
        *(0, 0, 3, kinds.index("comment"), 0),
        *(2, 0, 4, kinds.index("string"), 0),  # The emoji counts as 2 columns.
        *(0, 5, 1, kinds.index("operator"), 0),
        *(0, 2, 1, kinds.index("variable"), 0),
    ]
