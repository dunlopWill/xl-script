# xlscript for VS Code

Help with writing [xlscript](https://docs.xlscript.org/) files in VS Code. Open a `.xlscript` file to get:

- a play button that runs the script, or press Ctrl+F5
- colours and a file icon
- mistakes underlined as you type
- suggestions for variables and functions
- an explanation when you point at a function, and its arguments as you fill them in

## Set up

The extension needs `xlscript` with the `lsp` extra:

```sh
uv tool install 'xlscriptpy[lsp]'
```

Then run **xlscript: Restart Language Server** from the Command Palette.

## If it doesn't work

- **`xlscript` isn't found:** set `xlscript.path` to its full path. To see the path, run `which xlscript` in a terminal, or `where xlscript` on Windows.
- **The icon is missing:** some file icon themes don't show icons from other extensions. The default theme, Seti, does.
- **Anything else:** look in the **Output** panel and choose **xlscript** from the list.
