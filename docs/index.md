# xlscript

**The programming language you already know.**

If you can write `=IF(A1>10, "Yes", "No")`, you can write xlscript. Spreadsheet formulas, no grid. **Go sheet-less** today: [try it in your browser](try-it.md) or [follow the tutorial](tutorial.md).

!!! quote "Kevlin Henney"

    "…it turns out that people in the accounts department have been doing FP [Functional Programming] for longer than they [developers] have."

    — [Kevlin Henney](https://x.com/kevlinhenney?lang=en)

## Install

```bash
uv tool install 'xlscriptpy[lsp][tables]'
```

Needs [uv](https://docs.astral.sh/uv/getting-started/installation/) and Python 3.12+. See [Install](installation.md) for the details.

## Where to next

<div class="grid cards" markdown>

- :material-play-circle: **Try it in your browser**

    ---

    Nothing to install. Run a script or type formulas into the [REPL](repl.md).

    [:octicons-arrow-right-24: Use the REPL](repl.md)

    [:octicons-arrow-right-24: Run a script](try-it.md)

- :material-school: **Follow the tutorial**

    ---

    Go from "Hello, world!" to a month-end sales report. No programming experience needed.

    [:octicons-arrow-right-24: Start the tutorial](tutorial.md)

- :material-function-variant: **Browse the functions**

    ---

    Every function you can use, with what it does and an example.

    [:octicons-arrow-right-24: Function reference](functions.md)

- :material-microsoft-visual-studio-code: **Write it in VS Code**

    ---

    Colouring, completion, hover help and a run button, from the official extension.

    [:octicons-arrow-right-24: Get the extension](https://marketplace.visualstudio.com/items?itemName=WillDunlop.xlscript) · [Setup](vscode.md)

</div>

Prefer another editor? xlscript ships a [language server](lsp.md) that also works with [Neovim](neovim.md) and [other editors](other-editors.md).
