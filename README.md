# xl-script

![PyPI version](https://img.shields.io/pypi/v/xlscriptpy.svg)

A scripting language for busy professionals

* GitHub: <https://github.com/dunlopWill/xl-script/>
* PyPI package: <https://pypi.org/project/xlscriptpy/>
* Created by: **[Will Dunlop](https://willdunlop.me/)** | GitHub <https://github.com/dunlopWill> | PyPI <https://pypi.org/user/dunlopWill/>
* Free software: MIT License

## Features

* TODO

## Documentation

Documentation is built with [Zensical](https://zensical.org/) and deployed to Azure Static Web Apps.

* **Live site:** <https://dunlopWill.github.io/xl-script/>
* **Preview locally:** `just docs-serve` (serves at <http://localhost:8000>)
* **Build:** `just docs-build`

API documentation is auto-generated from docstrings using [mkdocstrings](https://mkdocstrings.github.io/).

Docs deploy automatically on push to `main` via GitHub Actions. To enable this, go to your repo's Settings > Pages and set the source to **GitHub Actions**.

## Development

To set up for local development:

```bash
# Clone your fork
git clone git@github.com:your_username/xl-script.git
cd xl-script

# Install in editable mode with live updates
uv tool install --editable .
```

This installs the CLI globally but with live updates - any changes you make to the source code are immediately available when you run `xl_script`.

Run tests:

```bash
uv run pytest
```

Run quality checks (format, lint, type check, test):

```bash
just qa
```

## Author

xl-script was created in 2026 by Will Dunlop.

Built with [Cookiecutter](https://github.com/cookiecutter/cookiecutter) and the [audreyfeldroy/cookiecutter-pypackage](https://github.com/audreyfeldroy/cookiecutter-pypackage) project template.
