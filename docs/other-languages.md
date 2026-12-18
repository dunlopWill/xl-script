# Coming from other languages

If you already write Python or JavaScript, most of xlscript will feel familiar. But it follows spreadsheet rules, not the rules of either language. This page covers the differences that are most likely to surprise you.

If you're new to xlscript, start with the [building blocks](building-blocks.md).

## At a glance

| Idea | Python | JavaScript | xlscript |
| --- | --- | --- | --- |
| Show a value | `print(x)` | `console.log(x)` | `x` on its own line |
| Store a value | `x = 5` | `let x = 5` | `x = 5` |
| Equal, not equal | `==` `!=` | `===` `!==` | `=` `<>` |
| Join text | `"a" + "b"` | `"a" + "b"` | `"a" & "b"` |
| Power | `2 ** 3` | `2 ** 3` | `2 ^ 3` |
| True and false | `True` `False` | `true` `false` | `TRUE` `FALSE` |
| A list | `[1, 2, 3]` | `[1, 2, 3]` | `{1, 2, 3}` |
| First item | `xs[0]` | `xs[0]` | `INDEX(xs, 1)` |
| A function | `lambda x: x * 2` | `x => x * 2` | `LAMBDA(x, x * 2)` |
| Comment | `# note` | `// note` | `# note` |
| No answer | Raise an exception | `NaN`, `Infinity` or `undefined` | An [error value](building-blocks.md#errors) such as `#DIV/0!` |

## Text that looks like a number

Like JavaScript, xlscript turns text into a number when a calculation needs one. Unlike JavaScript, `+` always adds. Use `&` to join text:

```text title="text-and-numbers.xlscript"
"10" * 6
"10" + "5"
"10" - "3"
"10" & 5
```

```text title="Output"
60.0
15.0
7.0
105
```

| Formula | Python | JavaScript | xlscript |
| --- | --- | --- | --- |
| `"10" * 6` | `"101010101010"` | `60` | `60` |
| `"10" + "5"` | `"105"` | `"105"` | `15` |
| `"" + 1` | `TypeError` | `"1"` | `#VALUE!` |
| `"abc" * 2` | `"abcabc"` | `NaN` | `#VALUE!` |

The text has to look like a number. `" 10 "` and `"1e3"` both work, but `""` and `"abc"` give `#VALUE!`.

`TRUE` and `FALSE` count as 1 and 0, as in both languages, so `TRUE + TRUE` gives `2`.

## Comparisons

Comparisons don't convert anything, which is the opposite of calculations. A number never equals text, even text that looks the same:

```text title="compare.xlscript"
"10" = 10
"10" + 0 = 10
```

```text title="Output"
False
True
```

When the types differ, numbers come before text, and text comes before `TRUE` and `FALSE`. So `"10" > 9` is `True`, and so is `TRUE > 100`.

Comparing text ignores capitals, so `"apple" = "APPLE"` is `True`.

### Don't chain comparisons

In Python, `1 < 2 < 3` checks both comparisons. In xlscript, it compares from left to right, like JavaScript. Then the rule above makes the answer different from both:

| Formula | Python | JavaScript | xlscript |
| --- | --- | --- | --- |
| `1 < 2 < 3` | `True` | `true` | `False` |
| `3 > 2 > 1` | `True` | `false` | `True` |

`1 < 2` gives `TRUE`, and `TRUE < 3` is `False` because `TRUE` comes after every number.

!!! tip

    Use `AND(1 < 2, 2 < 3)` instead.

## Arithmetic

All numbers are decimals, as in JavaScript, so `7 / 2` gives `3.5` and `12 * 85` gives `1020.0`.

!!! warning "Rounding"

    Numbers have the same rounding as both languages too, so `0.1 + 0.2` gives `0.30000000000000004`. Use `ROUND` before you show or compare money.

Some operators and functions work differently from Python or JavaScript:

| Formula | Python | JavaScript | xlscript |
| --- | --- | --- | --- |
| `2 ^ 3` | `1` (XOR) | `1` (XOR) | `8` |
| `-2 ^ 2` | `-4` (`-2 ** 2`) | `SyntaxError` | `4` |
| `2 ^ 3 ^ 2` | `512` (`2 ** 3 ** 2`) | `512` | `64` |
| `1 / 0` | `ZeroDivisionError` | `Infinity` | `#DIV/0!` |
| `MOD(-7, 3)` | `2` (`-7 % 3`) | `-1` (`-7 % 3`) | `2` |
| `ROUND(2.5, 0)` | `2` (`round(2.5)`) | `3` (`Math.round(2.5)`) | `3` |
| `ROUND(-2.5, 0)` | `-2` (`round(-2.5)`) | `-2` (`Math.round(-2.5)`) | `-3` |
| `INT(-3.5)` | `-4` (`math.floor`) | `-4` (`Math.floor`) | `-4` |

In xlscript:

- `^` raises to a power. A minus sign at the start applies first, and `^` works from left to right. Use brackets to make the order clear: `-(2 ^ 2)`.
- `ROUND` rounds halves away from zero, as spreadsheets do.

## TRUE and FALSE in decisions

`IF` accepts numbers, so `0` is false and any other number is true. It doesn't accept text, so there's no idea of "truthy" text as in Python or JavaScript:

```text title="if.xlscript"
IF(1, "yes", "no")
IF(0, "yes", "no")
IF("", "yes", "no")
```

```text title="Output"
yes
no
#VALUE!
```

!!! tip

    To check for empty text, use a comparison such as `name <> ""`.

## Errors are values

In Python, dividing by zero raises an exception and stops the program. In xlscript, it gives the value `#DIV/0!`. It works like `NaN` in JavaScript: every calculation that uses it gives the same error, and the script carries on.

`IFERROR` does the job of `try` and `except`, or `try` and `catch`:

```text title="iferror.xlscript"
average = 100 / 0

average + 1
IFERROR(average, 0)
```

```text title="Output"
#DIV/0!
0
```

!!! info "Exit code"

    If a line shows an error, the exit code is 1. See [Run a script](usage.md#run-a-script).

## Names

Capitals don't matter in names. `Rate` and `rate` are the same variable, and `sum` is the same as `SUM`.

`TRUE` and `FALSE` are reserved. You can't reuse the name of a built-in function either, such as `FACT` or `SUM`.

## Counting starts at 1

Positions start at 1, not 0. `MID("hello", 1, 1)` gives `h`, and `INDEX(xs, 1)` gives the first item.

## Lists work like arrays in NumPy

An operator on a list works on every item, as in NumPy or pandas. A row and a column combine into a table:

```text title="lists.xlscript"
{1, 2, 3} + 1
{1, 2, 3} * {1, 2, 3}
{1, 2, 3} + {10; 20}
```

```text title="Output"
[[2.0 3.0 4.0]]
[[1.0 4.0 9.0]]
[[11.0 12.0 13.0]
 [21.0 22.0 23.0]]
```

!!! warning "Comparing a list"

    That also means `{1, 2, 3} = 2` gives a list, `[[False True False]]`, rather than a single answer. In Python, `[1, 2, 3] == 2` is `False`.

## Functions

`LAMBDA` makes a function, like `lambda` in Python or an arrow function in JavaScript. `MAP`, `REDUCE` and `SCAN` do what you'd expect from their names in other languages.

There are two differences.

**A function keeps the values it was made with.** In Python and JavaScript, a function looks up a variable when it runs, so it sees later changes. In xlscript, it doesn't:

```text title="closure.xlscript"
rate = 10%
fee = LAMBDA(s, s * rate)
rate = 50%

fee(100)
```

```text title="Output"
10.0
```

The same Python code gives `50.0`.

**A function can't call itself.** Use `REDUCE`, `SCAN` or `MAKEARRAY` where you'd use recursion. To add up a list, for example, use `SUM`, or `REDUCE(0, xs, LAMBDA(total, x, total + x))`.

## What you won't find

- **Loops:** work on the whole list at once, or use `MAP`.
- **`print`:** a formula on its own line is shown, as in a notebook or a REPL.
- **Imports:** every function is already there.
- **Files and the network:** a script can't read or change anything outside itself.
- **Several lines per statement:** each formula goes on one line. Split long formulas into named steps.

## Where to go next

- [Building blocks](building-blocks.md): everything the language is made from
- [Functions](functions.md): every function, with an example of each
- [Try it](try-it.md): run any example on this page in your browser
