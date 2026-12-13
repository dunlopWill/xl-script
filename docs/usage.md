# Usage

## Run a script

Write one formula or variable per line and save it as a text file, for example `script.txt`:

```text title="script.txt"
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
xl_script script.txt
```

It prints the result of each line that isn't a variable:

```text
54.0
thanks for your order
```

You can [edit and run this script in your browser](try-it.md#run-a-script) to see how changes affect the result.

Blank lines and lines starting with `#` are ignored. If a line fails, the script stops and shows the line number.

## Use the REPL

Run `xl_script` without a file to type formulas one at a time. Press Enter on an empty line to quit.

```text
$ xl_script
> price = 20
> price * 3
60.0
```

You can also [try it in your browser](try-it.md).

## Use it from Python

```pyodide session="demo" install="xlscriptpy"
from xl_script.cli import run_line

run_line('name = "  hello   world  "')
run_line("TRIM(name)")
```
