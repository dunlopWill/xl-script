# Philosophy

xlscript is built on the following principles:

- [Familiarity](#familiarity)
- [Portability](#portability)
- [Read-only](#read-only)
- [Trustable](#trustable)
- [Usability](#usability)

## Familiarity

Many white-collar workers have, unwittingly, learned to program in spreadsheets by applying formulas/functions:

!!! quote "Simon Peyton Jones"

    "…Excel is the world’s most widely used functional programming language."

    — [Simon Peyton Jones](https://simon.peytonjones.org/)

And, they have demonstrated technical aptitude for some time:

!!! quote "Kevlin Henney"

    "…it turns out that people in the accounts department have been doing FP [Functional Programming] for longer than they [developers] have."

    — [Kevlin Henney](https://x.com/kevlinhenney?lang=en)

Often the next suggested step is to learn a new programming or scripting language like Python. But this often requires time that not everyone always has.

xlscript aims to have as small a learning curve as possible and enable fluency from day one.

If you can write spreadsheet formulas, you can already write xlscript.

## Portability

People should be able to use their skills outside of the place they acquired them.

xlscript allows you to use your existing knowledge independently of the spreadsheet applications where they were first practiced.

## Read-only

To give people confidence that their script won't cause any damage. They should be able to script without worrying about the impact of side-effects.

xlscript takes a read-only approach. You cannot create, update or delete files on your system with it. This is a core feature rather than a limitation.

## Trustable

Increasingly, the world is leaning towards AI assisted and agentic engineering.

This often takes the form of AI agents generating scripts and small programmes to complete work.

Such scripts are the source of trust of what the AI did. Summaries and descriptions can be misleading and/or incomplete. The code contains the full details.

xlscript aims to be a code medium that is easy to understand, so that users can validate and trust in the implementation AI gives.

## Usability

xlscript optimizes for ease of use.

For example, the REPL includes completion functionality to save you from looking up features from the docs.

There is only the standard library and everything is included by default. You don't need to import anything, its just available to you immediately.
