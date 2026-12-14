# xl-script

**If you can write a spreadsheet formula, you can write a script.**

xl-script is a small scripting language made of the formulas you already know from Excel and LibreOffice Calc. You write them in a plain text file, one per line, and run the file.

```text title="invoice.xlscript"
# Work out an invoice
hours = 12
rate = 85
discount = IF(hours >= 10, 5%, 0)
total = hours * rate * (1 - discount)

"Amount due: " & TEXT(total, "#,##0.00")
```

```text title="Output"
Amount due: 969.00
```

[Start the tutorial](tutorial.md){ .md-button .md-button--primary }
[Try it in your browser](try-it.md){ .md-button }

## You've been programming all along

A formula like `=IF(B2>=10, B2*0.95, B2)` takes a value, makes a decision and returns a result. That's a program. It just lives in a cell.

xl-script lets you take that skill out of the spreadsheet:

- **Use the functions you know.** `SUM`, `IF`, `ROUND`, `XLOOKUP`, `TEXT`, `PMT` and hundreds more.
- **Use names instead of cell addresses.** `hours * rate` is easier to check than `B2*C2`.
- **Read it from top to bottom.** Every step is visible, with nothing hidden in a cell.
- **Get help with mistakes.** xl-script checks your whole script before running it, then tells you where each mistake is and often how to fix it.

The ideas you pick up, such as variables, lists and conditions, are the same ones used in languages like Python.

## What it doesn't do

xl-script doesn't open or change spreadsheet files, and it has no cells. You put the values you need in the script itself. It suits calculations you repeat, want to explain to someone, or want to keep separate from a workbook.

## Where to go next

- [Tutorial](tutorial.md): go from "Hello, world!" to a month-end report
- [Coming from spreadsheets](spreadsheets.md): what's the same and what's different
- [Installation](installation.md): put xl-script on your computer
- [Usage](usage.md): every way to run xl-script, and how to set up your editor
- [AI agents](ai-agents.md): have an agent write scripts that you can read and check
- [API Reference](api.md): for Python developers
