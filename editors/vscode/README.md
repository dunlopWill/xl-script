# xl-script for VS Code

Help with writing [xl-script](https://dunlopWill.github.io/xl-script/) files in VS Code. Open a `.xlscript` file to get:

- a play button that runs the script, or press Ctrl+F5
- colours and a file icon
- mistakes underlined as you type
- suggestions for variables and functions
- an explanation when you point at a function, and its arguments as you fill them in

## Set up

The extension needs `xl_script` with the `lsp` extra:

```sh
uv tool install 'xlscriptpy[lsp]'
```

Then run **xl-script: Restart Language Server** from the Command Palette.

## If it doesn't work

- **`xl_script` isn't found:** set `xlscript.path` to its full path. To see the path, run `which xl_script` in a terminal, or `where xl_script` on Windows.
- **The icon is missing:** some file icon themes don't show icons from other extensions. The default theme, Seti, does.
- **Anything else:** look in the **Output** panel and choose **xl-script** from the list.
