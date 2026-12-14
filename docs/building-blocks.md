# Building blocks

xl-script is a small language. Everything in it is made from a few kinds of value and a few ways to use them. This page describes each one, so you know what you have to work with.

If you haven't written a script before, start with the [tutorial](tutorial.md) and come back here when you want the full picture.

## At a glance

Every value is one of these:

| Value | Example | Use it for |
| --- | --- | --- |
| [Number](#numbers) | `85`, `0.5`, `5%` | Amounts, percentages and dates |
| [Text](#text) | `"Acme Ltd"` | Names, labels and messages |
| [TRUE or FALSE](#true-and-false) | `TRUE` | Answers to yes or no questions |
| [Error](#errors) | `#DIV/0!` | Showing that something went wrong |
| [List or table](#lists-and-tables) | `{1200, 950, 1430}` | Several values together |

And these are the things you can do with them:

| Action | Example |
| --- | --- |
| [Show a result](#show-a-result) | `hours * rate` |
| [Name a value](#name-a-value) | `rate = 85` |
| [Combine values with operators](#combine-values-with-operators) | `price * 2` |
| [Use a function](#use-a-function) | `ROUND(total, 2)` |
| [Write your own rule](#write-your-own-rule) | `LAMBDA(s, s * 10%)` |

## Values

### Numbers

Write numbers with digits and a point for decimals. Add `%` for a percentage, which is the same as dividing by 100:

```text title="numbers.xlscript"
85
0.5
5%
12 * 85
```

```text title="Output"
85
0.5
0.05
1020.0
```

Whole numbers and decimals are the same kind of value, so `1020.0` is the same as `1020`. Use [`TEXT`](tutorial.md#4-make-the-results-readable) to choose how a number looks.

Don't put commas in numbers: write `1000`, not `1,000`.

#### Dates are numbers too

A date is the number of days since the start of 1900, as it is in a spreadsheet. That means you can add days to it. Create one with `DATE`, and show it with `TEXT`:

```text title="dates.xlscript"
invoice_date = DATE(2026, 3, 31)

invoice_date
TEXT(invoice_date + 30, "dd mmm yyyy")
```

```text title="Output"
46112
30 Apr 2026
```

### Text

Put text inside straight double quotes. To include a double quote in the text, type it twice:

```text title="text.xlscript"
"Acme Ltd"
"She said ""yes"""
```

```text title="Output"
Acme Ltd
She said "yes"
```

### TRUE and FALSE

You can type `TRUE` and `FALSE` yourself, but they usually come from a comparison. Functions such as `IF` use them to make decisions:

```text title="true-false.xlscript"
hours = 12
is_large = hours >= 10

is_large
IF(is_large, "Large job", "Small job")
```

```text title="Output"
True
Large job
```

xl-script shows them as `True` and `False`.

### Errors

When a formula can't give an answer, its result is an error, such as `#DIV/0!` or `#N/A`. An error is a value like any other: you can name it, and any calculation that uses it usually gives the same error. `IFERROR` replaces it with something more useful:

```text title="errors.xlscript"
average = 100 / 0

average
average + 1
IFERROR(average, "No sales yet")
```

```text title="Output"
#DIV/0!
#DIV/0!
No sales yet
```

An error value doesn't stop the script, and you won't see it until you show the result.

These are different from mistakes such as a misspelled name, which xl-script [finds before it runs your script](usage.md#check-a-script-for-mistakes).

### Lists and tables

Curly brackets hold several values together. Commas separate the values in a row, and semicolons start a new row:

| Shape | Example |
| --- | --- |
| Row | `{1200, 950, 1430}` |
| Column | `{1200; 950; 1430}` |
| Table | `{"Basic", 0.05; "Gold", 0.15}` |

Use one wherever you'd use a range in a spreadsheet:

```text title="lists.xlscript"
sales = {1200, 950, 1430}
rates = {"Basic", 0.05; "Gold", 0.15}

SUM(sales)
VLOOKUP("Gold", rates, 2, FALSE)
```

```text title="Output"
3580.0
0.15
```

Calculations work on every value at once, so there's no need to fill a formula down:

```text title="commission.xlscript"
sales = {1200, 950, 1430}

sales * 10%
```

```text title="Output"
[[120.0 95.0 143.0]]
```

Lists and tables are the same thing in different shapes. Excel calls them both **arrays**, and you'll see that word in the names of some function arguments.

## Actions

A script is a series of lines that run once, from top to bottom. Each line either shows a result or names a value. Blank lines and [comments](#leave-a-comment) are skipped.

### Show a result

Write a formula on its own line to see its result. There's no `=` at the start:

```text title="show.xlscript"
12 * 85
"Hello"
```

```text title="Output"
1020.0
Hello
```

### Name a value

Write a name, then `=`, then a formula. This stores the result without showing it, and you can use the name on any later line:

```text title="names.xlscript"
hours = 12
rate = 85
total = hours * rate

total
```

```text title="Output"
1020.0
```

Named values are called **variables**. Names use letters, digits and underscores, and start with a letter. Capitals don't matter, so `Rate` and `rate` are the same.

If you change a variable, results you've already worked out [stay the same](tutorial.md#3-give-things-names).

### Combine values with operators

| Operators | What they do | Example | Result |
| --- | --- | --- | --- |
| `+` `-` `*` `/` | Add, subtract, multiply, divide | `7 / 2` | `3.5` |
| `^` | Raise to a power | `2 ^ 3` | `8.0` |
| `%` | Divide by 100 | `5%` | `0.05` |
| `&` | Join as text | `"Week " & 2` | `Week 2` |
| `=` `<>` | Equal, not equal | `5 <> 4` | `True` |
| `<` `>` `<=` `>=` | Compare size | `5 <= 4` | `False` |

Multiplying and dividing happen before adding and subtracting. Use round brackets to change the order: `2 + 3 * 4` gives `14.0`, and `(2 + 3) * 4` gives `20.0`.

`=` has two jobs. After a name at the start of a line, it stores a value. Anywhere else, it checks whether two values are equal:

```text title="equals.xlscript"
rate = 85
IF(rate = 85, "Standard rate", "Special rate")
```

```text title="Output"
Standard rate
```

### Use a function

Write the function's name, then its arguments in round brackets, separated by commas. You can put one function inside another:

```text title="functions.xlscript"
sales = {1200, 950, 1430}

ROUND(AVERAGE(sales), 2)
```

```text title="Output"
1193.33
```

Functions do most of the work in xl-script. Even making a decision is a function, `IF`. They're all available straight away, with nothing to import. See [the full list](functions.md).

### Write your own rule

`LAMBDA` describes a calculation of your own. Give it a name for the value it receives, then the formula to work out. Functions such as `MAP` then use it on each value in a list:

```text title="rule.xlscript"
sales = {1200, 950, 1430}
bonuses = MAP(sales, LAMBDA(s, MAX(s - 1000, 0) * 10%))

TEXTJOIN(", ", TRUE, bonuses)
```

```text title="Output"
20, 0, 43
```

Here `s` stands for each sale in turn, and only exists inside the `LAMBDA`.

These functions accept a `LAMBDA`:

| Function | What it does with your rule |
| --- | --- |
| `MAP` | Uses it on each value |
| `BYROW`, `BYCOL` | Uses it on each row or column |
| `REDUCE` | Combines all the values into one result |
| `SCAN` | Like `REDUCE`, but keeps each step, such as a running total |
| `MAKEARRAY` | Builds a new table from row and column numbers |

Always write the `LAMBDA` directly inside one of these functions. Unlike in Excel, you can't give it a name and use it later.

### Leave a comment

Start a line with `#` to write a note for people reading the script. Comments need their own line:

```text title="comment.xlscript"
# Agreed with the client in March
rate = 85
```

## What you won't find

Some things you may know from spreadsheets or other languages are left out:

- **Cells and ranges:** use names and lists instead of `B2` or `B2:B5`.
- **Files:** a script can't open, change or delete files, so it's safe to run.
- **Loops:** calculate with a whole list at once, or use `MAP`.
- **Imports:** every function is already there.

## Putting the blocks together

This script uses every block on this page:

```text title="summary.xlscript"
# Sales summary
names = {"Ana", "Ben", "Cal"}
sales = {1200, 950, 1430}
target = 1000

bonuses = MAP(sales, LAMBDA(s, MAX(s - target, 0) * 10%))
all_on_target = MIN(sales) >= target

"Total bonus: " & TEXT(SUM(bonuses), "0.00")
IF(all_on_target, "Everyone hit the target", "Not everyone hit the target")
"Dee sold: " & IFERROR(XLOOKUP("Dee", names, sales), "no sales found")
```

```text title="Output"
Total bonus: 63.00
Not everyone hit the target
Dee sold: no sales found
```

## Where to go next

- [Try it](try-it.md): run any example on this page in your browser
- [Functions](functions.md): every function, with an example of each
- [Coming from spreadsheets](spreadsheets.md): what's the same and what's different
