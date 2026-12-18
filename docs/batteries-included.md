# Batteries included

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
