# xlscript

![PyPI version](https://img.shields.io/pypi/v/xlscriptpy.svg)

**The programming language you already know.**

If you can write `=IF(A1>10, "Yes", "No")`, you can write xlscript. Spreadsheet formulas, no grid.

```text
# Work out an order total
price = 20
qty = 3
discount = IF(qty >= 3, 0.1, 0)
total = price * qty * (1 - discount)

ROUND(total, 2)
```

📖 **Documentation: <https://docs.xlscript.org/>**

## Try it

No install needed: [run a script](https://docs.xlscript.org/try-it/) or [use the REPL](https://docs.xlscript.org/repl/) in your browser.

## Install

Needs Python 3.12+ and [uv](https://docs.astral.sh/uv/getting-started/installation/):

```bash
uv tool install 'xlscriptpy[lsp][tables]'
xlscript script.xlscript
```

See [Install](https://docs.xlscript.org/installation/) and [Usage](https://docs.xlscript.org/usage/) for details.

## Learn more

* [Tutorial](https://docs.xlscript.org/tutorial/): from "Hello, world!" to a month-end sales report, no programming experience needed.
* [Function reference](https://docs.xlscript.org/functions/): every function, with examples.
* [Editor support](https://docs.xlscript.org/lsp/): a language server, plus a [VS Code extension](https://marketplace.visualstudio.com/items?itemName=WillDunlop.xlscript) and [Neovim](https://docs.xlscript.org/neovim/) setup.
* [Coming from spreadsheets](https://docs.xlscript.org/spreadsheets/) or [from Python or JavaScript](https://docs.xlscript.org/other-languages/).

## Development

```bash
git clone git@github.com:dunlopWill/xlscript.git
cd xlscript
uv tool install --editable .   # install the CLI with live updates
just qa                        # format, lint, type check, test
just docs-serve                # preview the docs at http://localhost:8000
```

See [CONTRIBUTING.md](https://github.com/dunlopWill/xlscript/blob/main/CONTRIBUTING.md) for more.

## License

MIT. Created in 2026 by [Will Dunlop](https://willdunlop.me/).
