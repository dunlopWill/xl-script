# Functions

These are the functions you can use in a script. Use your browser's find (Ctrl+F, or Cmd+F on a Mac) to look for one by name or by what it does.

Arguments in `[brackets]` are optional, and `...` means you can add as many more as you like.

```python exec="true" idprefix=""
from xl_script.analysis import CATALOGUE, COMMON_FUNCTIONS, signature_text


def print_table(names):
    print("| Function | What it does | Example |")
    print("| --- | --- | --- |")
    for name in names:
        function = CATALOGUE[name]
        note = " Needs the [`tables` extra](usage.md#summarise-tables)." if function.needs else ""
        cells = [f"`{signature_text(name)}`", function.doc + note, f"`{function.example}`"]
        print("|", " | ".join(cell.replace("|", r"\|") for cell in cells), "|")
    print()


print("## Common functions\n")
print_table(sorted(COMMON_FUNCTIONS))

print("## All functions\n")
for category in sorted({function.category for function in CATALOGUE.values()}):
    print(f"### {category}\n")
    print_table(sorted(name for name, function in CATALOGUE.items() if function.category == category))
```
