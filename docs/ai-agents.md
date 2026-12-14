# AI agents

AI agents such as Claude Code and Codex can write xl-script for you. You describe the calculation, and the agent writes the script, checks it and runs it.

Scripts suit this well because you can check the agent's work. If you know spreadsheet formulas, you can read every step and change the numbers yourself.

## Give your agent the skill

A **skill** is a folder of instructions that an agent reads when it needs them. The [xlscript skill](https://github.com/dunlopWill/xl-script/tree/main/src/xl_script/.agents/skills/xlscript) teaches an agent how the language works and how it differs from Excel.

You need [uv](installation.md#install-xl-script) first.

### In a Python project

Add xl-script to your project, then use [Library Skills](https://library-skills.io/) to set up the skill. Run these in your project folder:

```sh
uv add 'xlscriptpy[lsp]'
uvx library-skills --skill xlscript
```

Choose `.agents/skills` for Codex and most other agents, or `.claude/skills` for Claude Code. You can choose both.

This links to the skill inside the installed package, so it updates when you update xl-script. The `lsp` extra lets the agent look up functions.

To set it up without any questions, add `--yes`. That uses `.agents/skills`, so add `--claude` as well if you use Claude Code:

```sh
uvx library-skills --skill xlscript --yes --claude
```

### Without a Python project

Library Skills only looks in Python and Node.js projects. To use the skill anywhere else, install xl-script as a tool:

```sh
uv tool install 'xlscriptpy[lsp]'
```

Then download [the xl-script repository](https://github.com/dunlopWill/xl-script/archive/refs/heads/main.zip) and copy the folder `src/xl_script/.agents/skills/xlscript` to the place your agent looks:

| Agent | In one folder | Everywhere |
| --- | --- | --- |
| Claude Code | `.claude/skills/xlscript` | `~/.claude/skills/xlscript` |
| Codex | `.agents/skills/xlscript` | `~/.agents/skills/xlscript` |

Folders that start with a dot may be hidden in your file manager. For other agents, check their documentation for where skills go.

## Ask for a script

Describe the calculation, the numbers and what you want to see:

```text
Write an xl-script that works out sales commission. Pay 5% on the first 1,000
of each person's sales and 10% on the rest. Sales were Ana 1200, Ben 950 and
Cal 1430. Show each person's commission and the total.
```

You might get something like this:

```text title="commission.xlscript"
# Inputs
names = {"Ana", "Ben", "Cal"}
sales = {1200, 950, 1430}
threshold = 1000

# Calculations
commission = MAP(sales, LAMBDA(s, MIN(s, threshold) * 5% + MAX(s - threshold, 0) * 10%))
lines = names & ": " & TEXT(commission, "#,##0.00")

# Output
TEXTJOIN(CHAR(10), TRUE, lines)
"Total: " & TEXT(SUM(commission), "#,##0.00")
```

```text title="Output"
Ana: 70.00
Ben: 47.50
Cal: 93.00
Total: 210.50
```

The agent should use the skill whenever you mention xl-script or a `.xlscript` file. To ask for it by name, type `/xlscript` in Claude Code or `$xlscript` in Codex.

You can also ask an agent to explain a script, fix one, or turn spreadsheet formulas into one. xl-script can't open spreadsheet files, so paste in the formulas and values.

!!! tip "Check the result"

    Agents make mistakes, and a script can run without errors and still be wrong. Read the formulas, and try numbers where you already know the answer.

## How agents check their work

These work with any agent that can run commands, with or without the skill:

| Command | What the agent gets |
| --- | --- |
| `xl_script --check script.xlscript` | Every mistake, with its line and column, without running the script. The exit code is 1 if there are any. |
| `xl_script script.xlscript` | The results. The exit code is still 0 if a result is an error such as `#N/A`, so the agent needs to read the output. |
| `xl_script --lsp` | A [language server](usage.md#get-help-in-your-editor), for agents that can connect to one. It reports mistakes and describes functions. |

The skill includes a small program that asks the language server about functions, so the agent can look up what your version supports instead of guessing.
