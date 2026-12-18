---
name: xlscript
description: Write, edit, check and run xlscript (.xlscript) files, a scripting language made of spreadsheet formulas. Use when working with a .xlscript file, or when asked to turn a spreadsheet calculation into a script.
---

# xlscript

Each line of a `.xlscript` file is one Excel-style formula. `name = formula` stores a value; any other line prints its result.

## Commands

Use the first that applies, and run every command below the same way:

- **In the xlscript repo, or a uv project that depends on `xlscriptpy`:** `uv run xlscript`, since a global `xlscript` may be a different version.
- **Installed:** `xlscript`
- **Otherwise:** `uvx --from 'xlscriptpy[lsp]' xlscript`

Always pass a file: without one, `xlscript` starts a REPL and waits for input.

`scripts/lookup.py`, in this skill's folder, asks the language server (`xlscript --lsp`) which functions exist. It uses the `xlscript` on the PATH:

```sh
uv run <skill folder>/scripts/lookup.py XLOOKUP TEXTJOIN    # arguments, description and example
uv run <skill folder>/scripts/lookup.py "working days"      # search names and descriptions
```

If `xlscript` isn't installed, or lacks the `lsp` extra, use `uv run --no-project --with 'xlscriptpy[lsp]' <skill folder>/scripts/lookup.py ...`.

## Steps

1. **Look up the functions** you plan to use. Many Excel functions are missing (`SEQUENCE`, `OFFSET` and `INDIRECT`, for example). Done when the lookup has shown every function you'll call.
2. **Write the script** in three parts: inputs, calculations, then output. Name each intermediate step.
3. **Check it** with `xlscript --check file.xlscript`, which reports every mistake as `file:line:column: message` without running anything. If your editor tools are connected to the language server, its diagnostics are the same check. Done when it prints `No mistakes found`.
4. **Run it** with `xlscript file.xlscript` and read every line of the output. The exit code is 1 if a printed result is `#N/A`, `#VALUE!` or `#DIV/0!`, but **an error stored in a variable prints nothing and doesn't change the exit code**. Done when no unintended error value appears and you have confirmed the key figures independently. To trace a wrong result, put variable names on their own lines in a temporary copy.

## Example

```text
# Inputs
month_end = DATE(2026, 3, 31)
names = {"Ana", "Ben", "Cal"}
sales = {1200, 950, 1430}
target = 1000

# Calculations
status = IF(sales >= target, "on target", "below target")
commission = MAP(sales, LAMBDA(s, MIN(s, 1000) * 5% + MAX(s - 1000, 0) * 10%))
lines = names & ": " & TEXT(commission, "#,##0.00") & " (" & status & ")"

# Output
"Commission for " & TEXT(month_end, "mmmm yyyy")
TEXTJOIN(CHAR(10), TRUE, lines)
"Top seller: " & XLOOKUP(MAX(sales), sales, names)
```

```text
Commission for March 2026
Ana: 70.00 (on target)
Ben: 47.50 (below target)
Cal: 93.00 (on target)
Top seller: Cal
```

## Language rules

**Lines**
- Formulas have no leading `=`, and each fits on one line. Split long ones into named steps.
- Comments start with `#` and take a whole line.
- Lines run once, top to bottom. Changing a variable later leaves earlier results as they were.

**Names**
- Use letters, digits and underscores, starting with a letter. Case is ignored, so `Rate` and `rate` are the same variable.

**Values**
- Text takes straight double quotes; write `""` for a quote inside text.
- Write numbers in full: `1000`, not `1,000` or `1e3`. `5%` works.
- Dates are serial numbers: build them with `DATE(2026, 3, 31)` and show them with `TEXT(d, "dd mmm yyyy")`. Always use `dd` and `mm`, not `d` or `m`, which show 30 as 3 and 10 as 1.
- All data is written in the script. There are no cell references, file access or user input, so paste in or generate the data as arrays.

**Arrays**
- `{1, 2, 3}` is a row, `{1; 2; 3}` is a column, and `{"a", 1; "b", 2}` is a table.
- Arithmetic, `&`, `IF` and `TEXT` work on whole arrays. Keep arrays that go together in the same direction: a row combined with a column gives a grid.
- `SORT` and `UNIQUE` compare whole rows, so they leave `{3, 1, 2}` unchanged. Store lists you'll pass to them as columns.

**Functions of your own**
- Name a `LAMBDA` to reuse it: `tax = LAMBDA(x, x * 20%)`, then `tax(50)`. Or write it directly inside `MAP`, `REDUCE`, `SCAN`, `BYROW`, `BYCOL` or `MAKEARRAY`.
- For each item of an array, use `MAP(sales, tax)`. `tax(sales)` passes the whole array, so `MIN`, `MAX` or `SUM` inside it silently combine every item.
- A function can't call itself, return another `LAMBDA`, or share a name with a built-in function. It keeps the variable values from when it was defined.

**Output**
- A bare array prints in Python style, such as `[[120.0 0]]`. Use `TEXTJOIN` with `CHAR(10)` for one item per line, and `TEXT` to format numbers.

## Differences from Excel that `--check` misses

| Instead of | Write | Because |
| --- | --- | --- |
| `INDEX(t, 2, 0)` for a whole row or column | `CHOOSEROWS(t, 2)` or `CHOOSECOLS(t, 2)` | `INDEX` silently returns a single value |
| `{a, 3}` where `a` is an array | `HSTACK(a, 3)` or `VSTACK(a, 3)` | Arrays in braces nest instead of joining |
| `TAKE(t, , 2)` with a skipped argument | `CHOOSECOLS(t, 1, 2)` | It gives `#VALUE!` |

`GROUPBY` and `PIVOTBY` need the `tables` extra (`'xlscriptpy[lsp,tables]'`).
