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

Blank lines and lines starting with `#` are ignored. The script is [checked for mistakes](#check-a-script-for-mistakes) first. If there are any, it lists them and nothing runs. If a line still fails while running, the script stops and shows the line number.

## Check a script for mistakes

Add `--check` to look for mistakes without running the script:

```sh
xl_script --check script.txt
```

It lists every mistake it finds, with the line and column:

```text
script.txt:4:12: Unknown function `SUMM`. Did you mean `SUM`?
script.txt:7:1: `ROUND(number, num_digits)` needs 2 arguments, but got 1
```

The exit code is 1 if there are any mistakes, and 0 if there are none. It can't find mistakes that depend on values, such as dividing by a variable that is 0. It only checks the number of arguments for common functions.

## Use the REPL

Run `xl_script` without a file to type formulas one at a time. Press Enter on an empty line to quit. If a line has a mistake, the REPL explains it and you can try again.

```text
$ xl_script
> price = 20
> price * 3
60.0
> prise * 3
Error: `prise` isn't defined yet. Did you mean `PRICE`?
```

As you type, the REPL suggests variables and functions. Press Tab or the arrow keys to choose one, then Enter to accept it. Inside a common function, the bottom of the screen shows what each argument is, with the current one underlined. With no suggestion list open, the up and down arrow keys go through earlier lines.

You can also [try it in your browser](try-it.md), without the suggestions.

## Use it from Python

```pyodide session="demo" install="xlscriptpy"
from xl_script.cli import run_line

run_line('name = "  hello   world  "')
run_line("TRIM(name)")
```
