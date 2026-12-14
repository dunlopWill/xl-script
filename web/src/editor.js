// Script editor and REPL input: CodeMirror, with colours, mistakes and help from xl_script.analysis.
import {
  acceptCompletion,
  autocompletion,
  completionStatus,
  moveCompletionSelection,
  selectedCompletionIndex,
} from "@codemirror/autocomplete";
import { defaultKeymap, history, historyKeymap } from "@codemirror/commands";
import { forceLinting, linter } from "@codemirror/lint";
import { EditorState, StateEffect, StateField } from "@codemirror/state";
import { Decoration, EditorView, hoverTooltip, keymap, lineNumbers, showTooltip } from "@codemirror/view";

// Python counts an emoji as 1 character, but JavaScript counts most as 2.
const toPython = (text, index) => [...text.slice(0, index)].length;
const fromPython = (text, index) => [...text].slice(0, index).join("").length;

function pythonPosition(doc, pos) {
  const line = doc.lineAt(pos);
  return [line.number, toPython(line.text, pos - line.from)];
}

function editorRange(doc, { line, start, end }) {
  const { from, text } = doc.line(line);
  return { from: from + fromPython(text, start), to: from + fromPython(text, end) };
}

function element(tag, className, ...children) {
  const node = document.createElement(tag);
  node.className = className;
  node.append(...children);
  return node;
}

const analysisLoaded = StateEffect.define();

// The analysis functions, or null until Python has loaded.
const analysisField = StateField.define({
  create: () => null,
  update: (analysis, transaction) =>
    transaction.effects.find((effect) => effect.is(analysisLoaded))?.value ?? analysis,
});

function colours(state) {
  const analysis = state.field(analysisField);
  if (!analysis) return Decoration.none;
  const marks = analysis.highlight(state.doc.toString()).map((token) => {
    const { from, to } = editorRange(state.doc, token);
    return Decoration.mark({ class: `xl-hl-${token.kind}` }).range(from, to);
  });
  return Decoration.set(marks);
}

const colourField = StateField.define({
  create: colours,
  update: (current, transaction) =>
    transaction.docChanged || transaction.effects.some((effect) => effect.is(analysisLoaded))
      ? colours(transaction.state)
      : current,
  provide: (field) => EditorView.decorations.from(field),
});

function mistakes({ state }) {
  const found = state.field(analysisField)?.check(state.doc.toString()) ?? [];
  return found.map((mistake) => ({
    ...editorRange(state.doc, mistake),
    severity: "error",
    message: mistake.message,
  }));
}

function completions({ state, pos, explicit }) {
  const analysis = state.field(analysisField);
  const word = state.doc.lineAt(pos).text.slice(0, pos - state.doc.lineAt(pos).from).match(/[\p{L}\p{N}_.]*$/u)[0];
  if (!analysis || (!word && !explicit)) return null;
  const options = analysis.complete(state.doc.toString(), ...pythonPosition(state.doc, pos)).map((item) => ({
    label: item.label,
    type: item.kind,
    detail: item.signature.slice(item.label.length),
    info: item.description || undefined,
    apply: insertedText(item, state.sliceDoc(pos, pos + 1)),
  }));
  // Keep Python's order, which puts variables and common functions first.
  return options.length ? { from: pos - word.length, options, filter: false } : null;
}

function insertedText({ label, kind, signature }, nextCharacter) {
  if (kind !== "function" || ["TRUE", "FALSE"].includes(label) || nextCharacter === "(") return label;
  return label + (signature.endsWith("()") ? "()" : "(");
}

// Tab picks the first suggestion if none is selected. Enter only picks one that is selected, so that it
// still starts a new line after typing a whole name.
function tabCompletes(view) {
  if (completionStatus(view.state) !== "active") return false;
  if (selectedCompletionIndex(view.state) === null) moveCompletionSelection(true)(view);
  return acceptCompletion(view);
}

function argumentHint(state) {
  const { head, empty } = state.selection.main;
  const found = empty && state.field(analysisField)?.signature_at(state.doc.toString(), ...pythonPosition(state.doc, head));
  if (!found) return null;
  const args = found.args.flatMap((arg, index) => [
    index ? ", " : "",
    element("span", index === found.active ? "xl-current-argument" : "", arg),
  ]);
  const create = () => ({
    dom: element(
      "div",
      "xl-help",
      element("code", "", `${found.name}(`, ...args, ")"),
      element("div", "", found.description),
    ),
  });
  return { pos: head, above: true, create };
}

const argumentHintField = StateField.define({
  create: argumentHint,
  update: (current, transaction) =>
    transaction.docChanged || transaction.selection ? argumentHint(transaction.state) : current,
  provide: (field) => showTooltip.from(field),
});

const functionHelp = hoverTooltip(({ state }, pos) => {
  const found = state.field(analysisField)?.function_at(state.doc.toString(), ...pythonPosition(state.doc, pos));
  if (!found) return null;
  const { from, to } = editorRange(state.doc, found);
  const create = () => ({
    dom: element(
      "div",
      "xl-help",
      element("code", "", found.signature),
      element("div", "", found.description),
      // Functions that the script defines have no example.
      ...(found.example ? [element("div", "", "Example: ", element("code", "", found.example))] : []),
    ),
  });
  return { pos: from, end: to, create };
});

// Colours, suggestions and help, for both the script editor and the REPL.
const languageHelp = [
  colourField,
  argumentHintField,
  functionHelp,
  autocompletion({ override: [completions], selectOnOpen: false }),
];

/** Replace a textarea with an editor. `run` is called when the user presses Ctrl+Enter. */
export function createEditor(textarea, run) {
  const view = new EditorView({
    state: EditorState.create({
      doc: textarea.value,
      extensions: [
        keymap.of([
          {
            key: "Mod-Enter",
            run: () => {
              run();
              return true;
            },
          },
          { key: "Tab", run: tabCompletes },
          ...defaultKeymap,
          ...historyKeymap,
        ]),
        history(),
        lineNumbers(),
        EditorView.lineWrapping,
        EditorView.contentAttributes.of({ "aria-labelledby": textarea.labels[0].id }),
        analysisField,
        languageHelp,
        linter(mistakes, { delay: 400 }),
      ],
    }),
  });
  textarea.labels[0].addEventListener("click", () => view.focus());
  textarea.replaceWith(view.dom);

  return {
    getText: () => view.state.doc.toString(),
    setAnalysis(analysis) {
      view.dispatch({ effects: analysisLoaded.of(analysis) });
      forceLinting(view);
    },
  };
}

/**
 * Replace the REPL's input with an editor. `run` is called with each line when the user presses Enter.
 *
 * Pasting can add several lines, which run one after another, as they do in a terminal.
 */
export function createReplInput(input, analysis, run) {
  const entered = [];
  let position = 0;

  function setText(view, text) {
    view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: text }, selection: { anchor: text.length } });
  }

  function submit(view) {
    const lines = view.state.doc.toString().split("\n").map((line) => line.trim()).filter(Boolean);
    entered.push(...lines);
    position = entered.length;
    setText(view, "");
    lines.forEach(run);
    return true;
  }

  function showEntered(offset) {
    return (view) => {
      position = Math.min(Math.max(position + offset, 0), entered.length);
      setText(view, entered[position] ?? "");
      return true;
    };
  }

  const view = new EditorView({
    state: EditorState.create({
      extensions: [
        // While suggestions are open, autocompletion handles the arrow keys, and Enter if one is selected.
        keymap.of([
          { key: "Enter", run: submit, shift: submit },
          { key: "Mod-Enter", run: submit },
          { key: "ArrowUp", run: showEntered(-1) },
          { key: "ArrowDown", run: showEntered(1) },
          { key: "Tab", run: tabCompletes },
          ...defaultKeymap,
          ...historyKeymap,
        ]),
        history(),
        EditorView.lineWrapping,
        EditorView.contentAttributes.of({ "aria-label": input.getAttribute("aria-label") }),
        analysisField.init(() => analysis),
        languageHelp,
      ],
    }),
  });
  input.labels[0].addEventListener("click", () => view.focus());
  input.replaceWith(view.dom);
}
