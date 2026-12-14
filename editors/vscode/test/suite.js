const assert = require("node:assert/strict");
const { chmodSync, mkdtempSync, rmSync, writeFileSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join } = require("node:path");
const { commands, extensions, languages, Position, tasks, Uri, window, workspace, WorkspaceEdit } = require("vscode");

async function until(check, what) {
  for (let tries = 0; tries < 150; tries++) {
    const found = await check();
    if (found) return found;
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw new Error(`Timed out waiting for ${what}`);
}

exports.run = async () => {
  const folder = mkdtempSync(join(tmpdir(), "xlscript-test-"));
  const settings = workspace.getConfiguration("xlscript");
  const errors = [];
  const showErrorMessage = window.showErrorMessage;
  window.showErrorMessage = async (message) => void errors.push(message);
  try {
    const file = join(folder, "test.xlscript");
    writeFileSync(file, "# Total\ntotal = SUM(1, 2)\nROUND(totl, 1)\n");
    const document = await workspace.openTextDocument(Uri.file(file));
    await window.showTextDocument(document);
    assert.equal(document.languageId, "xlscript");

    const mistakes = () => languages.getDiagnostics(document.uri);
    await until(() => mistakes().length, "a mistake");
    assert.match(mistakes()[0].message, /totl/);
    assert.equal(mistakes()[0].range.start.line, 2);

    const at = new Position(1, 9);
    const hovers = await commands.executeCommand("vscode.executeHoverProvider", document.uri, at);
    assert.match(hovers[0].contents[0].value, /SUM\(/);

    const list = await commands.executeCommand("vscode.executeCompletionItemProvider", document.uri, new Position(2, 3));
    assert.ok(list.items.some((item) => item.label === "ROUND"));

    const help = await commands.executeCommand("vscode.executeSignatureHelpProvider", document.uri, new Position(1, 12), "(");
    assert.match(help.signatures[0].label, /^SUM\(/);

    const tokens = await commands.executeCommand("vscode.provideDocumentSemanticTokens", document.uri);
    assert.ok(tokens.data.length > 0);

    assert.equal(workspace.getConfiguration("editor", document).get("semanticHighlighting.enabled"), true);

    await commands.executeCommand("editor.action.commentLine");
    assert.ok(document.lineAt(0).text.startsWith("Total"), "the comment is toggled off");
    await commands.executeCommand("undo");

    await commands.executeCommand("xlscript.restart");
    await until(() => mistakes().length, "a mistake after restarting");
    assert.deepEqual(errors, []);

    // Run a script, with an unsaved change and a name that a shell would split up.
    const script = join(folder, "it's a $(test).xlscript");
    writeFileSync(script, "1 + 1\n");
    const opened = await workspace.openTextDocument(Uri.file(script));
    await window.showTextDocument(opened);
    const exits = [];
    const listener = tasks.onDidEndTaskProcess((event) => {
      // The first task in a window without a folder ends without running, and is run again.
      if (event.exitCode !== undefined) exits.push(event.exitCode);
    });
    const execution = await commands.executeCommand("xlscript.run");
    assert.deepEqual(execution.task.execution.args, [script]);
    await until(() => exits.length === 1, "the script to run");
    const edit = new WorkspaceEdit();
    edit.insert(opened.uri, new Position(0, 0), "1 +\n");
    await workspace.applyEdit(edit);
    await commands.executeCommand("xlscript.run", opened.uri);
    await until(() => exits.length === 2, "the changed script to run");
    listener.dispose();
    assert.equal(opened.isDirty, false);
    assert.equal(exits[0], 0);
    assert.notEqual(exits[1], 0, "the mistake that was just typed is reported");

    // A path that doesn't exist.
    await settings.update("path", join(folder, "missing"), true);
    await until(() => errors.some((message) => message.includes("There's no program")), "the missing message");
    assert.equal(mistakes().length, 0);

    // A server that stops straight away, as it does without the `lsp` extra.
    if (process.platform !== "win32") {
      const broken = join(folder, "broken");
      writeFileSync(broken, "#!/bin/sh\necho 'needs extra packages' >&2\nexit 1\n");
      chmodSync(broken, 0o755);
      await settings.update("path", broken, true);
      await until(() => errors.some((message) => message.includes("didn't start")), "the failed message");
      assert.match(errors.at(-1), /needs extra packages/);
    }

    // It recovers once the setting is fixed.
    await settings.update("path", undefined, true);
    await until(() => mistakes().length, "a mistake after recovering");
    assert.ok(extensions.getExtension("dunlopwill.xlscript").isActive);
    assert.equal(errors.length, process.platform === "win32" ? 1 : 2, errors.join("\n"));
    writeFileSync(process.env.XLSCRIPT_TEST_RESULT, "passed");
  } catch (error) {
    writeFileSync(process.env.XLSCRIPT_TEST_RESULT, error.stack);
    throw error;
  } finally {
    window.showErrorMessage = showErrorMessage;
    rmSync(folder, { recursive: true, force: true });
  }
};
