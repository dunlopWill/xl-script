# Coming from spreadsheets

Most of what you know about formulas in Excel or LibreOffice Calc works in xlscript. This page covers what's different. If you're new here, start with the [tutorial](tutorial.md).

## At a glance

| In a spreadsheet | In xlscript |
| --- | --- |
| `=ROUND(2.345, 2)` | `ROUND(2.345, 2)` |
| Type `85` in cell `B2` | `rate = 85` |
| `=B1*B2` | `hours * rate` |
| `=SUM(B2:B5)` | `SUM(sales)` |
| Values in `B2:B5` | `sales = {1200, 950, 1430, 800}` |
| A table in `A1:B2` | `rates = {"Basic", 0.05; "Gold", 0.15}` |
| Fill a formula down a column | `sales * 10%` works on the whole list |
| Format a cell as a number | `TEXT(total, "#,##0.00")` |
| A note on a cell | `# A comment on its own line` |
| Press Enter to recalculate | Run the script again |

## What's different

**There are no cells.** Use variables and lists instead of references like `A1` or `B2:B5`. xlscript can't read values from a spreadsheet file, so type or paste them into the script.

**Formulas don't start with `=`.** In a script, `=` after a name stores a value, as in `rate = 85`. Inside a formula it still compares two values, as in `IF(rate = 85, "Yes", "No")`.

**Order matters.** A script runs once, from top to bottom. Define a variable before you use it. If you change it later on, earlier results stay the same.

**Use commas between arguments, and a point for decimals.** Depending on your language settings, your spreadsheet may use `=ROUND(2,345; 2)`. In xlscript, always write `ROUND(2.345, 2)`. Semicolons are only for separating rows in curly brackets.

**Each formula goes on one line.** If a formula gets too long, split it into steps and give each one a name.

**Dates are numbers.** `DATE(2026, 3, 31)` gives `46112`, the number a spreadsheet stores behind the scenes. Use `TEXT` to show it as a date:

```text title="dates.xlscript"
invoice_date = DATE(2026, 3, 31)
due_date = invoice_date + 30

invoice_date
"Payment due: " & TEXT(due_date, "dd mmm yyyy")
"Working days: " & NETWORKDAYS(invoice_date, due_date)
```

```text title="Output"
46112
Payment due: 30 Apr 2026
Working days: 23
```

## Rules of your own

When a formula needs to do the same steps for every item in a list, use `MAP` with `LAMBDA`, as in recent versions of Excel. This pays 5% commission on the first 1,000 of each person's sales, and 10% on the rest:

```text title="commission.xlscript"
sales = {1200, 950, 1430, 800}
commission = MAP(sales, LAMBDA(s, MIN(s, 1000) * 5% + MAX(s - 1000, 0) * 10%))

TEXTJOIN(", ", TRUE, TEXT(commission, "0.00"))
"Total: " & TEXT(SUM(commission), "0.00")
```

```text title="Output"
70.00, 47.50, 93.00, 40.00
Total: 250.50
```

`LAMBDA(s, ...)` means "call each item `s`, then work this out". `MAP` does it for every item.

You can also give a `LAMBDA` a name and use it like any other function, without the Name Manager:

```text title="tiers.xlscript"
commission = LAMBDA(s, MIN(s, 1000) * 5% + MAX(s - 1000, 0) * 10%)

commission(1200)
```

```text title="Output"
70.0
```

See [Write your own function](building-blocks.md#write-your-own-function) for more.

## Finding functions

!!! note

    Most common Excel functions are included, but not all of them. If one is missing, xlscript tells you when you run the script and may suggest a similar name.

See [all the functions](functions.md), with an example of each. You can also start typing a name in the [browser](try-it.md) or the [REPL](usage.md#use-the-repl). Both suggest functions that match, and show which arguments they need.
