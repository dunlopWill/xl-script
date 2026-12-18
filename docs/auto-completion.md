# Auto-completion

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

It knows your variables too, so `sa` suggests `sales`. [Try it in your browser](repl.md).
