# Tutorial: your first scripts

In this tutorial you'll write a one-line script, then build up to a month-end sales report. You need to be comfortable with formulas like `=SUM(A1:A10)` and `=IF(A1>10, "Yes", "No")`. You don't need any programming experience.

There are two ways to follow along:

- **In your browser:** open [Try it](try-it.md#run-a-script), replace the example with each script below, and press **Run**.
- **On your computer:** [install xlscript](installation.md) first. Step 1 shows you how to save and run a file.

!!! tip "Type, don't paste"

    Type the scripts out rather than pasting them if you can. Making small mistakes, and fixing them, is a good way to learn.

## 1. Say hello

By tradition, the first program you write in any language says hello.

**Write it.** Make a folder called `scripts`. Open a plain text editor, such as Notepad on Windows or TextEdit on a Mac, and type this line:

```text title="hello.xlscript"
"Hello, world!"
```

**Save it** in your `scripts` folder as `hello.xlscript`.

!!! tip "Saving as plain text"

    - **Notepad:** set **Save as type** to **All files**, or you'll get `hello.xlscript.txt`.
    - **TextEdit:** choose **Format > Make Plain Text** before you save.
    - Don't use Word or LibreOffice Writer. They save formatting along with your text.

**Run it.** Open a terminal in your `scripts` folder:

- **Windows 11:** right-click the folder in File Explorer and choose **Open in Terminal**.
- **Mac:** open the Terminal app, type `cd` and a space, drag the folder onto the window, and press Return.
- **Linux:** right-click the folder in your file manager and look for **Open in Terminal**.

Then type this command and press Enter:

```sh
xlscript hello.xlscript
```

```text title="Output"
Hello, world!
```

You've written and run a program. In a spreadsheet you'd have typed `="Hello, world!"` into a cell. In a script there's no cell, so you leave out the `=` at the start.

## 2. Do some sums

A script can have as many lines as you like. It runs them from top to bottom, and shows the result of each one.

Save this as `sums.xlscript` and run it with `xlscript sums.xlscript`:

```text title="sums.xlscript"
# A few sums to try
12 * 85
(100 + 50) / 4
ROUND(100 / 3, 2)
```

```text title="Output"
1020.0
37.5
33.33
```

- Lines starting with `#` are **comments**. They're notes for people, and xlscript ignores them. A comment needs its own line.
- Blank lines are ignored too, so use them to space things out.
- Some whole numbers are shown with `.0` at the end. `1020.0` is the same as `1020`, and step 4 shows how to tidy it up.

## 3. Give things names

In a spreadsheet you put 12 in `B1`, 85 in `B2`, and write `=B1*B2`. In a script, you give each value a name:

```text title="invoice.xlscript"
hours = 12
rate = 85
total = hours * rate

total
```

```text title="Output"
1020.0
```

These names are called **variables**. A line like `hours = 12` stores a value without showing anything. To see a value, put its name on a line of its own, like the last line here.

Names can use letters, digits and underscores, and must start with a letter. So `tax_rate` works, but `tax rate` and `2nd_rate` don't. Capitals don't matter: `Rate` and `rate` are the same variable.

**Try it:** change `hours` to 20 and run the script again.

!!! note "Scripts don't recalculate"

    When you change a cell, a spreadsheet updates everything that depends on it. A script runs each line once, in order:

    ```text title="order.xlscript"
    rate = 85
    total = 12 * rate
    rate = 100
    total
    ```

    ```text title="Output"
    1020.0
    ```

    `total` was worked out while `rate` was still 85, so changing `rate` later doesn't affect it.

## 4. Make the results readable

A number on its own doesn't explain much. Join text and values with `&`, and use `TEXT` to format numbers, just as you would in a cell:

```text title="invoice.xlscript"
client = "Acme Ltd"
hours = 12
rate = 85
total = hours * rate

"Invoice for " & client
"Amount due: " & TEXT(total, "#,##0.00")
```

```text title="Output"
Invoice for Acme Ltd
Amount due: 1,020.00
```

!!! warning "Quote your text"

    Text always goes inside double quotes. Without them, xlscript thinks `Acme` is the name of a variable.

## 5. Make decisions

`IF` works the way you're used to. Here it gives a 5% discount for 10 hours or more:

```text title="invoice.xlscript"
client = "Acme Ltd"
hours = 12
rate = 85

subtotal = hours * rate
discount_rate = IF(hours >= 10, 5%, 0)
discount = subtotal * discount_rate
total = subtotal - discount

"Invoice for " & client
"Subtotal: " & TEXT(subtotal, "#,##0.00")
"Discount: " & TEXT(discount, "#,##0.00")
"Amount due: " & TEXT(total, "#,##0.00")
```

```text title="Output"
Invoice for Acme Ltd
Subtotal: 1,020.00
Discount: 51.00
Amount due: 969.00
```

You could squeeze all of this into one long formula, but with a name for each step you can see how it works and check each part.

For more than two outcomes, use `IFS` instead of putting one `IF` inside another. It uses the first test that's true, and `TRUE` at the end means "otherwise":

```text title="size.xlscript"
hours = 12
IFS(hours >= 40, "Large job", hours >= 10, "Medium job", TRUE, "Small job")
```

```text title="Output"
Medium job
```

**Try it:** set `hours` to 5 in both scripts. What do you expect to see?

## 6. Work with lists

Instead of a range like `B2:B5`, a script uses a **list**: values in curly brackets, separated by commas. Give the list a name, then use it wherever you'd use a range:

```text title="sales.xlscript"
sales = {1200, 950, 1430, 800}

SUM(sales)
AVERAGE(sales)
MAX(sales)
COUNTIF(sales, ">=1000")
```

```text title="Output"
4380.0
1095.0
1430
2
```

You can also calculate with a whole list at once. In a spreadsheet you'd write a formula and fill it down. Here, one line does the lot:

```text title="bonus.xlscript"
sales = {1200, 950, 1430, 800}
bonuses = IF(sales >= 1000, sales * 10%, 0)

bonuses
SUM(bonuses)
```

```text title="Output"
[[120.0 0 143.0 0]]
263.0
```

The square brackets show that the result is a list. Step 8 shows how to lay one out neatly.

## 7. Look things up

`XLOOKUP` finds a value in one list and returns the matching value from another:

```text title="lookup.xlscript"
names = {"Ana", "Ben", "Cal", "Dee"}
sales = {1200, 950, 1430, 800}

"Ben sold " & XLOOKUP("Ben", names, sales)
"Top seller: " & XLOOKUP(MAX(sales), sales, names)
```

```text title="Output"
Ben sold 950
Top seller: Cal
```

If you prefer `VLOOKUP`, make a table by putting a semicolon between rows:

```text title="rates.xlscript"
rates = {"Basic", 0.05; "Silver", 0.1; "Gold", 0.15}

VLOOKUP("Gold", rates, 2, FALSE)
VLOOKUP("Bronze", rates, 2, FALSE)
IFERROR(VLOOKUP("Bronze", rates, 2, FALSE), "No such plan")
```

```text title="Output"
0.15
#N/A
No such plan
```

You'll recognise `#N/A`. Errors such as `#N/A` and `#DIV/0!` mean the same as in a spreadsheet, and `IFERROR` handles them the same way.

## 8. Put it all together

This report uses everything so far. The only new trick is `TEXTJOIN` with `CHAR(10)`, which is a line break, to show a list with one item per line.

```text title="report.xlscript"
# Month-end sales report

# Update these each month
month_end = DATE(2026, 3, 31)
names = {"Ana", "Ben", "Cal", "Dee"}
sales = {1200, 950, 1430, 800}
target = 1000

# Work out the results
total = SUM(sales)
on_target = COUNTIF(sales, ">=" & target)
top_seller = XLOOKUP(MAX(sales), sales, names)
status = IF(sales >= target, "on target", "below target")
lines = names & ": " & TEXT(sales, "#,##0") & " (" & status & ")"

# Show the report
"Sales report for " & TEXT(month_end, "mmmm yyyy")
REPT("-", 27)
TEXTJOIN(CHAR(10), TRUE, lines)
REPT("-", 27)
"Total: " & TEXT(total, "#,##0")
"On target: " & on_target & " of " & COUNT(sales)
"Top seller: " & top_seller
```

```text title="Output"
Sales report for March 2026
---------------------------
Ana: 1,200 (on target)
Ben: 950 (below target)
Cal: 1,430 (on target)
Dee: 800 (below target)
---------------------------
Total: 4,380
On target: 2 of 4
Top seller: Cal
```

The script has three parts: the values that change, the calculations, and the results. Many programs are laid out this way. Next month you only need to edit the top part and run it again.

!!! tip "Save the report to a file"

    If you're using a terminal, you can save the report to a file instead of showing it on screen:

    ```sh
    xlscript report.xlscript > report.txt
    ```

## 9. Fix mistakes

Everyone makes mistakes when they write scripts, including people who do it for a living. Finding and fixing them is called **debugging**. This script has two:

```text title="oops.xlscript"
price = 20
quantity = 3

prise * quantity
ROUND(price / quantity)
```

```text title="Output"
oops.xlscript:4:1: `prise` isn't defined yet. Did you mean `price`?
oops.xlscript:5:1: `ROUND(number, num_digits)` needs 2 arguments, but got 1
```

Each message starts with the file name, the line number, and how far along the line the problem is. So the first mistake is on line 4, at character 1.

xlscript checks the whole script before it runs any of it, so you can fix everything in one go. These are some common messages:

| Message | What to do |
| --- | --- |
| `Hello` isn't defined yet | If it's text, put it in double quotes. If it's a variable, check the spelling and define it on an earlier line. |
| Use straight quotes (`"`) around text | Your editor has swapped in curly quotes. Retype them in a plain text editor. |
| Comments must be on their own line | Move the `#` comment to the line above. |
| Cell references like `A1:A3` aren't supported | Use a variable or a list instead. |
| Not a valid formula | Check for an `=` at the start of the line, or for semicolons between arguments. Use commas. |

!!! tip "No messages, wrong answer?"

    A script can run without any messages and still give the wrong answer. When that happens, put a variable's name on its own line to see its value, and work through the steps until you find one that looks wrong.

**Try it:** fix both mistakes in `oops.xlscript`.

## What you've learned

You now know many of the main ideas in programming. You knew most of them already, under different names:

| In a spreadsheet | In programming |
| --- | --- |
| A named cell | A variable |
| Text in a cell | A string |
| `TRUE` and `FALSE` | Booleans |
| `IF` and `IFS` | Conditions |
| A range | A list or array |
| `SUM(...)`, `ROUND(...)` | Calling a function |
| The values inside a function's brackets | Arguments |
| Working out why you got `#N/A` | Debugging |

These ideas carry over to other languages. Here's part of step 3 and step 5 in Python:

```python
hours = 12
rate = 85
discount_rate = 0.05 if hours >= 10 else 0
total = hours * rate * (1 - discount_rate)
print(total)
```

You can probably read most of it.

## Next steps

- Pick a small calculation you do every week and turn it into a script.
- Read [Coming from spreadsheets](spreadsheets.md) for a summary of the differences.
- [Use the REPL](usage.md#use-the-repl) to try formulas one at a time.
- [Set up your editor](lsp.md) to colour your scripts and suggest functions as you type.
