// Starts the language server, `xl_script --lsp`, which gives help with writing scripts, and runs scripts.
import { execFile } from "node:child_process";
import { accessSync, constants, statSync } from "node:fs";
import { homedir } from "node:os";
import { delimiter, dirname, isAbsolute, join } from "node:path";
import {
  commands,
  env,
  ProcessExecution,
  Task,
  TaskPanelKind,
  TaskRevealKind,
  tasks,
  TaskScope,
  window,
  workspace,
} from "vscode";
import { LanguageClient } from "vscode-languageclient/node";

const INSTALL = "uv tool install 'xlscriptpy[lsp]'";

let client;
let output;
let queue = Promise.resolve();
let unstarted; // The script that was last run, until its process starts.

function isProgram(path) {
  try {
    accessSync(path, constants.X_OK);
    return statSync(path).isFile();
  } catch {
    return false;
  }
}

/** Return the full path to `xl_script`, or undefined if it isn't installed. */
function findServer() {
  const chosen = workspace.getConfiguration("xlscript").get("path").trim();
  if (chosen) return isProgram(chosen) ? chosen : undefined;
  const name = process.platform === "win32" ? "xl_script.exe" : "xl_script";
  // An editor opened from the desktop may not have the same PATH as a terminal, so also look where uv installs it.
  const folders = [...(process.env.PATH ?? "").split(delimiter), join(homedir(), ".local", "bin")];
  // Skip relative folders, because they could find a program inside the workspace.
  return folders.filter(isAbsolute).map((folder) => join(folder, name)).find(isProgram);
}

async function explainMissing() {
  const chosen = workspace.getConfiguration("xlscript").get("path").trim();
  const message = chosen
    ? `There's no program at ${chosen}. Check the xlscript.path setting.`
    : `xl_script isn't installed, so you can't run scripts or get help with them. Install it with: ${INSTALL}`;
  const buttons = chosen ? ["Open Settings"] : ["Copy Command", "Open Settings"];
  const answer = await window.showErrorMessage(message, ...buttons);
  if (answer === "Copy Command") await env.clipboard.writeText(INSTALL);
  if (answer === "Open Settings") await commands.executeCommand("workbench.action.openSettings", "xlscript.path");
}

/** Return why the server can't start, such as a missing `lsp` extra, or undefined if it can. */
function findProblem(command) {
  return new Promise((resolve) => {
    // With no input, a working server stops straight away without an error.
    const child = execFile(command, ["--lsp"], { timeout: 30_000 }, (error, _stdout, stderr) => {
      resolve(error ? stderr.trim() || error.message : undefined);
    });
    child.stdin?.on("error", () => {});
    child.stdin?.end();
  });
}

async function stop() {
  const old = client;
  client = undefined;
  // This fails if the server never started, which doesn't matter here.
  await old?.dispose().catch(() => {});
}

async function start() {
  await stop();
  const command = findServer();
  if (!command) {
    void explainMissing();
    return;
  }
  // Check first, because the client shows dozens of errors if the server doesn't start.
  const problem = await findProblem(command);
  if (problem) {
    output.error(`${command} --lsp: ${problem}`);
    // The last line of a Python error is the useful one.
    const summary = problem.split("\n").at(-1);
    void window.showErrorMessage(`The xl-script language server didn't start. ${summary}`, "Show Output").then((answer) => {
      if (answer) output.show();
    });
    return;
  }
  client = new LanguageClient(
    "xlscript",
    "xl-script",
    { command, args: ["--lsp"] },
    { documentSelector: [{ language: "xlscript" }], outputChannel: output },
  );
  // The client explains any errors itself.
  await client.start().catch((error) => output.error(error));
}

/** Start the server again, one restart at a time. */
function restart() {
  queue = queue.then(start);
  return queue;
}

/**
 * Run a script again if it didn't start. In a window without a folder, VS Code ends the first task without running it.
 * Such a task has no process ID, unlike one that was stopped by closing the terminal.
 */
function retryUnstarted() {
  const isOurs = (event) => event.execution.task.source === "xl-script";
  return [
    tasks.onDidStartTaskProcess((event) => {
      if (isOurs(event) && event.processId !== undefined) unstarted = undefined;
    }),
    tasks.onDidEndTaskProcess((event) => {
      if (!isOurs(event) || !unstarted) return;
      const task = unstarted;
      unstarted = undefined; // Only try once more.
      if (event.exitCode === undefined) void tasks.executeTask(task);
    }),
  ];
}

/** Save a script and run it in the terminal panel. The play button passes the file it belongs to. */
async function run(uri = window.activeTextEditor?.document.uri) {
  if (!uri) return;
  const document = await workspace.openTextDocument(uri);
  // A new file has to be given a name first. This is undefined if that's cancelled, or the file can't be saved.
  const saved = document.isDirty || document.isUntitled ? await workspace.save(uri) : uri;
  if (!saved) return;
  const command = findServer();
  if (!command) {
    await explainMissing();
    return;
  }
  // A task passes the file name as it is, so spaces and quotes work in any shell.
  const execution = new ProcessExecution(command, [saved.fsPath], { cwd: dirname(saved.fsPath) });
  const folder = workspace.getWorkspaceFolder(saved) ?? TaskScope.Workspace;
  const task = new Task({ type: "xlscript" }, folder, "Run Script", "xl-script", execution, []);
  task.presentationOptions = { reveal: TaskRevealKind.Always, panel: TaskPanelKind.Dedicated, clear: true, echo: false };
  unstarted = task;
  return tasks.executeTask(task);
}

export async function activate(context) {
  output = window.createOutputChannel("xl-script", { log: true });
  context.subscriptions.push(
    output,
    ...retryUnstarted(),
    commands.registerCommand("xlscript.run", run),
    commands.registerCommand("xlscript.restart", restart),
    workspace.onDidChangeConfiguration((event) => {
      if (event.affectsConfiguration("xlscript.path")) void restart();
    }),
  );
  await restart();
}

export function deactivate() {
  return stop();
}
