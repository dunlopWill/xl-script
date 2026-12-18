# Usage

This page covers every way to run xlscript. If you're new to scripting, start with the [tutorial](tutorial.md).

## Run a script

Write one formula or variable per line and save it as a plain text file ending in `.xlscript`, for example `script.xlscript`:

```text title="script.xlscript"
# Work out an order total
price = 20
qty = 3
discount = IF(qty >= 3, 0.1, 0)
total = price * qty * (1 - discount)

ROUND(total, 2)
TRIM("  thanks   for your order  ")
```

Then run it:

```sh
xlscript script.xlscript
```

It prints the result of each line that isn't a variable:

```text
54.0
thanks for your order
```

You can [edit and run this script in your browser](try-it.md#run-a-script) to see how changes affect the result.

Blank lines and lines starting with `#` are ignored. The script is [checked for mistakes](#check-a-script-for-mistakes) first. If there are any, it lists them and nothing runs. If a line still fails while running, the script stops and shows the line number.

If a printed result is an error such as `#DIV/0!` or `#N/A`, the rest of the script still runs, but the exit code is 1 and the line number is shown. To return something else instead, wrap the formula in `IFERROR`. An error stored in a variable doesn't count unless it's printed.

## Check a script for mistakes

Add `--check` to look for mistakes without running the script:

```sh
xlscript --check script.xlscript
```

It lists every mistake it finds, with the line and column:

```text
script.xlscript:4:12: Unknown function `SUMM`. Did you mean `SUM`?
script.xlscript:7:1: `ROUND(number, num_digits)` needs 2 arguments, but got 1
```

The exit code is 1 if there are any mistakes, and 0 if there are none. It can't find mistakes that depend on values, such as dividing by a variable that is 0.

## Summarise tables

`GROUPBY` and `PIVOTBY` need the `tables` extra, which is a larger download. They aren't available in the browser.

```sh
uv tool install 'xlscriptpy[tables]'
```

Use a `LAMBDA` to say how to summarise each group:

```text
GROUPBY({"a";"b";"a"}, {1;2;3}, LAMBDA(v, SUM(v)))
```

To install this and the editor support together, use `'xlscriptpy[lsp,tables]'`.

## Get help in your editor

xlscript has a language server, which colours your script, underlines mistakes, suggests variables and functions, and explains functions as you type. Install it with the `lsp` extra:

```sh
uv tool install 'xlscriptpy[lsp]'
```

### Neovim

This needs Neovim 0.11 or later. Save this as `~/.config/nvim/plugin/xlscript.lua`:

```lua title="~/.config/nvim/plugin/xlscript.lua"
vim.filetype.add({ extension = { xlscript = "xlscript" } })

vim.api.nvim_create_autocmd("FileType", {
  pattern = "xlscript",
  callback = function()
    vim.bo.commentstring = "# %s"
  end,
})

vim.lsp.config("xlscript", {
  cmd = { "xlscript", "--lsp" },
  filetypes = { "xlscript" },
})
vim.lsp.enable("xlscript")
```

Then open a `.xlscript` file. Press `K` on a function to see what it does. If nothing happens, run `:checkhealth vim.lsp`.

### VS Code

Install the [xlscript extension](https://marketplace.visualstudio.com/items?itemName=WillDunlop.xlscript) from the Visual Studio Marketplace, or run this in a terminal:

```sh
code --install-extension WillDunlop.xlscript
```

You can also search for **xlscript** in the Extensions view in VS Code.

Then open a `.xlscript` file. Press the play button at the top right, or Ctrl+F5, to save and run it. Point at a function to see what it does. If VS Code can't find `xlscript`, set `xlscript.path` in your settings to its full path.

### Other editors

Set up a language server for `.xlscript` files that runs `xlscript --lsp` and communicates over standard input and output.

## Use the REPL

Run `xlscript` without a file to type formulas one at a time. Press Enter on an empty line to quit. If a line has a mistake, the REPL explains it and you can try again.

```text
$ xlscript
> price = 20
> price * 3
60.0
> prise * 3
Error: `prise` isn't defined yet. Did you mean `price`?
```

As you type, the REPL suggests variables and functions. Press Tab or the arrow keys to choose one, then Enter to accept it. Inside a function, the bottom of the screen shows what each argument is, with the current one underlined. With no suggestion list open, the up and down arrow keys go through earlier lines.

You can also [try it in your browser](try-it.md).

## Use it from Python

```pyodide session="demo" install="xlscriptpy"
from xlscript.cli import run_line

run_line('name = "  hello   world  "')
run_line("TRIM(name)")
```
