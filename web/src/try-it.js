// "Try it" pages: run xlscript in Pyodide, as an editable script and/or a REPL.
// Each panel is optional, so a page can hold either or both.
import { createEditor, createReplInput } from "./editor.js";
import pageSource from "./page.py";

const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
const WHEEL_URL = new URL(`../wheels/${WHEEL}`, document.currentScript.src);

const scriptRun = document.getElementById("xlscript-run");
const scriptOutput = document.getElementById("xlscript-output");

const replInput = document.getElementById("xl-repl-input");
const replOutput = document.getElementById("xl-repl-output");

const scriptInput = document.getElementById("xlscript-input");
const editor = scriptInput && createEditor(scriptInput, () => scriptRun.click());

function print(output, text) {
  output.textContent += `${text}\n`;
  output.scrollTop = output.scrollHeight;
}

// Wrap a function from page.py that returns JSON.
const fromJson = (pythonFunction) => (...args) => JSON.parse(pythonFunction(...args));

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

function setUpScript(pyodide, page, analysis) {
  function run() {
    scriptOutput.textContent = "";
    pyodide.setStdout({ batched: (text) => print(scriptOutput, text) });
    page.run_script(editor.getText());
  }

  editor.setAnalysis(analysis);
  scriptRun.addEventListener("click", run);
  scriptRun.disabled = false;
  run();
}

function setUpRepl(pyodide, page, analysis) {
  // Include the variables that are set in the REPL too.
  const replAnalysis = {
    ...analysis,
    complete: fromJson(page.complete_repl),
    function_at: fromJson(page.function_at_repl),
    signature_at: fromJson(page.signature_at_repl),
  };
  createReplInput(replInput, replAnalysis, (line) => {
    print(replOutput, `> ${line}`);
    pyodide.setStdout({ batched: (text) => print(replOutput, text) });
    page.run_repl_line(line);
  });
  replOutput.textContent = "Ready\n";
}

async function start() {
  const { pyodide, page } = await loadPython();
  const analysis = Object.fromEntries(
    ["check", "complete", "function_at", "highlight", "signature_at"].map((name) => [name, fromJson(page[name])]),
  );
  if (editor) setUpScript(pyodide, page, analysis);
  if (replInput) setUpRepl(pyodide, page, analysis);
}

start().catch((error) => {
  console.error(error);
  const message = "Could not load xlscript. Check your connection and reload the page.\n";
  for (const output of [scriptOutput, replOutput]) {
    if (output) output.textContent = message;
  }
});
