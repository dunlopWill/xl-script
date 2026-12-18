# xlscript

**The programming language you already know. Time to go sheet-less.**

## Vision

Everyone should be able to script with confidence and safety.

## Features

- [Batteries included](#batteries-included)
- [Auto-completion](#auto-completion)
- [Help with mistakes](#help-with-mistakes)
- [IDE support](#ide-support)

### Batteries included

The functions and abstractions you want to use are immediately available to you.

`SUMIF`, `COUNTIF` and `AVERAGEIF` work just as they do in a spreadsheet, with lists in place of ranges:

```text title="sales.xlscript"
regions = {"North"; "South"; "North"; "East"; "South"}
sales = {1200; 950; 1430; 800; 1100}

SUMIF(regions, "North", sales)
COUNTIF(sales, ">1000")
AVERAGEIF(regions, "South", sales)
```

```text title="Output"
2630.0
3
1025.0
```

See [functions](./functions.md) for a full list.

### Auto-completion

The REPL suggests variables and functions as you type, saving you from looking up details in the docs.

Start typing a function and the REPL lists the ones that match, with their arguments:

```text
> SUMI
  SUMIF    SUMIF(range, criteria, [sum_range])
  SUMIFS   SUMIFS(sum_range, criteria_range1, criteria1, ...)
```

Once you're inside the brackets, the bottom of the screen shows what each argument is, with the one you're on underlined:

```text
> SUMIF(regions, 

SUMIF(range, criteria, [sum_range])  Adds the values that meet a condition.
```

It knows your variables too, so `sa` suggests `sales`. [Try it in your browser](try-it.md#use-the-repl).

### Help with mistakes

`xlscript --check` checks your whole script before running it and helps you to identify mistakes:

```bash
xlscript --check buggy.xlscript
# buggy.xlscript:1:1: Unknown function `SUMM`. Did you mean `SUM`?
```

### IDE support

There is an LSP for xlscript and a [VS Code extension](https://marketplace.visualstudio.com/items?itemName=WillDunlop.xlscript). See [Get help in your editor](usage.md#get-help-in-your-editor) to set them up.

In VS Code, open a `.xlscript` file and press the play button at the top right, or Ctrl+F5, to run it. Your script is coloured, and it has the same suggestions and argument hints as the REPL.

Mistakes are underlined as you type, so you can fix them before you run anything:

```text title="report.xlscript"
regions = {"North"; "South"; "North"}
sales = {1200; 950; 1430}

ROUND(SUMIF(region, "North", sales))
^^^^^       ^^^^^^
```

```text title="xlscript --check report.xlscript"
report.xlscript:4:1: `ROUND(number, num_digits)` needs 2 arguments, but got 1
report.xlscript:4:13: `region` isn't defined yet. Did you mean `regions`?
```

Point at a function to see what it does:

```text title="Hover on SUMIF"
SUMIF(range, criteria, [sum_range])

Adds the values that meet a condition.
```

The language server works in any editor that supports LSP, such as Neovim.

## Philosophy

xlscript is designed around the following principles:

- [Familiarity](#familiarity)
- [Portability](#portability)
- [Read-only](#read-only)
- [Trustable](#trustable)
- [Usability](#usability)

### Familiarity

Many white-collar workers have, unwittingly, learned to program in spreadsheets by applying formulas/functions:

> "…Excel is the world’s most widely used functional programming language."" - [Simon Peyton Jones](https://simon.peytonjones.org/)

And, they have demonstrated technical aptitude for some time:

> "…it turns out that people in the accounts department have been doing FP [Functional Programming] for longer than they [developers] have." - [Kevlin Henney](https://x.com/kevlinhenney?lang=en)

Often the next suggested step is to learn a new programming or scripting language like Python. But this often requires time that not everyone always has.

xlscript aims to have as small a learning curve as possible and enable fluency from day one.

If you can write spreadsheet formulas, you can already write xlscript.

### Portability

People should be able to use their skills outside of the place they acquired them.

xlscript allows you to use your existing knowledge independently of the spreadsheet applications where they were first practiced.

### Read-only

To give people confidence that their script won't cause any damage. They should be able to script without worrying about the impact of side-effects.

xlscript takes a read-only approach. You cannot create, update or delete files on your system with it. This is a core feature rather than a limitation.

### Trustable

Increasingly, the world is leaning towards AI assisted and agentic engineering.

This often takes the form of AI agents generating scripts and small programmes to complete work.

Such scripts are the source of trust of what the AI did. Summaries and descriptions can be misleading and/or incomplete. The code contains the full details.

xlscript aims to be a code medium that is easy to understand, so that users can validate and trust in the implementation AI gives.

### Usability

xlscript optimizes for ease of use.

For example, the REPL includes completion functionality to save you from looking up features from the docs.

There is only the standard library and everything is included by default. You don't need to import anything, its just available to you immediately.

## You've been programming all along

A formula like `=IF(B2>=10, B2*0.95, B2)` takes a value, makes a decision and returns a result. That's a program. It just lives in a cell.

xlscript lets you take that skill out of the spreadsheet:

- **Use the functions you know.** `SUM`, `IF`, `ROUND`, `XLOOKUP`, `TEXT`, `PMT` and hundreds more.
- **Use names instead of cell addresses.** `hours * rate` is easier to check than `B2*C2`.
- **Read it from top to bottom.** Every step is visible, with nothing hidden in a cell.
- **Get help with mistakes.** xlscript checks your whole script before running it, then tells you where each mistake is and often how to fix it.

The ideas you pick up, such as variables, lists and conditions, are the same ones used in languages like Python.

## What it doesn't do

xlscript doesn't open or change spreadsheet files, and it has no cells. You put the values you need in the script itself. It suits calculations you repeat, want to explain to someone, or want to keep separate from a workbook.

## Where to go next

- [Tutorial](tutorial.md): go from "Hello, world!" to a month-end report
- [Building blocks](building-blocks.md): the values and actions every script is made from
- [Coming from spreadsheets](spreadsheets.md): what's the same and what's different
- [Coming from other languages](other-languages.md): how xlscript compares with Python and JavaScript
- [Installation](installation.md): put xlscript on your computer
- [Usage](usage.md): every way to run xlscript, and how to set up your editor
- [AI agents](ai-agents.md): have an agent write scripts that you can read and check
- [API Reference](api.md): for Python developers
