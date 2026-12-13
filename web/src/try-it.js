// "Try it" page: runs xl-script in Pyodide, as an editable script and a REPL.
import { createEditor } from "./editor.js";
import pageSource from "./page.py";

const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
const WHEEL_URL = new URL(`../wheels/${WHEEL}`, document.currentScript.src);

const scriptRun = document.getElementById("xl-script-run");
const scriptOutput = document.getElementById("xl-script-output");

const replForm = document.getElementById("xl-repl-form");
const replInput = document.getElementById("xl-repl-input");
const replOutput = document.getElementById("xl-repl-output");

const editor = createEditor(document.getElementById("xl-script-input"), () => scriptRun.click());

const history = [];
let position = 0;

function print(output, text) {
  output.textContent += `${text}\n`;
  output.scrollTop = output.scrollHeight;
}

function showHistory(offset) {
  position = Math.min(Math.max(position + offset, 0), history.length);
  replInput.value = history[position] ?? "";
}

async function loadPython() {
  const { loadPyodide } = await import(PYODIDE_URL);
  const pyodide = await loadPyodide();
  await pyodide.loadPackage("micropip");

  // The wheel's name stays the same between releases, so check that the browser's copy is up to date.
  const response = await fetch(WHEEL_URL, { cache: "no-cache" });
  if (!response.ok) throw new Error(`Could not download ${WHEEL_URL}: ${response.status}`);
  pyodide.FS.writeFile(`/tmp/${WHEEL}`, new Uint8Array(await response.arrayBuffer()));
  await pyodide.pyimport("micropip").install(`emfs:/tmp/${WHEEL}`);

  pyodide.FS.writeFile("/home/pyodide/page.py", pageSource);
  return { pyodide, page: pyodide.pyimport("page") };
}

function setUpScript(pyodide, page) {
  function run() {
    scriptOutput.textContent = "";
    pyodide.setStdout({ batched: (text) => print(scriptOutput, text) });
    page.run_script(editor.getText());
  }

  const fromJson = (name) => [name, (...args) => JSON.parse(page[name](...args))];
  editor.setAnalysis(
    Object.fromEntries(["check", "complete", "function_at", "highlight", "signature_at"].map(fromJson)),
  );
  scriptRun.addEventListener("click", run);
  scriptRun.disabled = false;
  run();
}

function setUpRepl(pyodide, page) {
  replForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const line = replInput.value.trim();
    if (!line) return;
    history.push(line);
    position = history.length;
    replInput.value = "";
    print(replOutput, `> ${line}`);
    pyodide.setStdout({ batched: (text) => print(replOutput, text) });
    page.run_repl_line(line);
  });

  replInput.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowUp" && event.key !== "ArrowDown") return;
    event.preventDefault();
    showHistory(event.key === "ArrowUp" ? -1 : 1);
  });

  replOutput.textContent = "Ready\n";
  replInput.disabled = false;
}

async function start() {
  const { pyodide, page } = await loadPython();
  setUpScript(pyodide, page);
  setUpRepl(pyodide, page);
}

start().catch((error) => {
  console.error(error);
  const message = "Could not load xl-script. Check your connection and reload the page.\n";
  scriptOutput.textContent = message;
  replOutput.textContent = message;
});
