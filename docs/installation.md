# Installation

You can [try xlscript in your browser](try-it.md) without installing anything. To use it on your computer, install it as described here.

## Dependencies

### Python

!!! info "Python 3.12 or higher"

    xlscript is written in Python, so you need Python 3.12 or higher to run it.

Go to [python.org/downloads/](https://www.python.org/downloads/) to install Python.

### uv

[uv](https://docs.astral.sh/uv/) is a free tool for managing Python packages and tools.

Follow the instructions and download it at [https://docs.astral.sh/uv/getting-started/installation/](https://docs.astral.sh/uv/getting-started/installation/).

## Install xlscript

Open the terminal and run:

```bash
uv tool install 'xlscriptpy[lsp,tables]'
```

!!! warning "xlscriptpy"

    The package is called `xlscriptpy`, make sure to include **py** at the end.

!!! tip "Optional extras"

    The `[lsp,tables]` part installs two optional extras. xlscript works without them, but they're worth having:

    - `lsp` adds [editor support](lsp.md): colours, underlined mistakes, suggestions and help as you type.
    - `tables` adds `GROUPBY` and `PIVOTBY` for [summarising tables](usage.md#summarise-tables). It's a larger download.

    To leave both out, run `uv tool install xlscriptpy`. To install just one, name it alone, for example `'xlscriptpy[lsp]'`.

Then check that it works:

```bash
xlscript --help
```

If you see a list of options, you're ready to [write your first script](tutorial.md).

!!! failure "Command not found?"

    If the terminal can't find `xlscript`, run `uv tool update-shell`, then open a new terminal and try again.
