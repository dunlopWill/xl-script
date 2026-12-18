# Help with mistakes

`xlscript --check` checks your whole script before running it and helps you to identify mistakes:

```bash
xlscript --check buggy.xlscript
# buggy.xlscript:1:1: Unknown function `SUMM`. Did you mean `SUM`?
```
