// "Try it" page: runs xlscriptpy in Pyodide, as an editable script and a REPL.
(() => {
  const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

  const SETUP = `
import micropip
await micropip.install("xlscriptpy")
from xl_script.cli import names, run_file, run_line

def step(line):
    try:
        run_line(line)
    except Exception as e:
        print("Error:", repr(e))

def run_script(text):
    with open("script.xlscript", "w", encoding="utf-8") as file:
        file.write(text)
    # Run with no variables set, then put the REPL's variables back.
    repl_names = dict(names)
    names.clear()
    try:
        run_file("script.xlscript")
    except SystemExit as e:
        print(e)
    finally:
        names.clear()
        names.update(repl_names)
`;

  const scriptInput = document.getElementById("xl-script-input");
  const scriptRun = document.getElementById("xl-script-run");
  const scriptOutput = document.getElementById("xl-script-output");

  const replForm = document.getElementById("xl-repl-form");
  const replInput = document.getElementById("xl-repl-input");
  const replOutput = document.getElementById("xl-repl-output");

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

  function setUpScript(pyodide) {
    const runScript = pyodide.globals.get("run_script");

    function run() {
      scriptOutput.textContent = "";
      pyodide.setStdout({ batched: (text) => print(scriptOutput, text) });
      runScript(scriptInput.value);
    }

    scriptRun.addEventListener("click", run);
    scriptInput.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" || !(event.ctrlKey || event.metaKey)) return;
      event.preventDefault();
      run();
    });

    scriptRun.disabled = false;
    run();
  }

  function setUpRepl(pyodide) {
    const step = pyodide.globals.get("step");

    replForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const line = replInput.value.trim();
      if (!line) return;
      history.push(line);
      position = history.length;
      replInput.value = "";
      print(replOutput, `> ${line}`);
      pyodide.setStdout({ batched: (text) => print(replOutput, text) });
      step(line);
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
    const { loadPyodide } = await import(PYODIDE_URL);
    const pyodide = await loadPyodide();
    await pyodide.loadPackage("micropip");
    await pyodide.runPythonAsync(SETUP);
    setUpScript(pyodide);
    setUpRepl(pyodide);
  }

  start().catch((error) => {
    console.error(error);
    const message = "Could not load xl-script. Check your connection and reload the page.\n";
    scriptOutput.textContent = message;
    replOutput.textContent = message;
  });
})();
