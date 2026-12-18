# Installation

You can [try xlscript in your browser](try-it.md) without installing anything. To run scripts saved on your computer, install it as described here.

## Install xlscript

You'll type a few commands into a terminal. To open one, search for **Terminal** in the Start menu on Windows (or **PowerShell** on older versions), or in Spotlight on a Mac.

**1. Install uv.** [uv](https://docs.astral.sh/uv/) is a free tool that installs xlscript and everything it needs, including Python.

=== "Windows"

    ```powershell
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```

=== "Mac and Linux"

    ```sh
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

Close the terminal and open a new one, so that it can find uv.

On a work computer, you may need to ask your IT team to do this.

**2. Install xlscript.**

```sh
uv tool install xlscriptpy
```

The package is called `xlscriptpy`, but the command you run is `xlscript`.

**3. Check that it works.**

```sh
xlscript --help
```

If you see a list of options, you're ready to [write your first script](tutorial.md). If the terminal can't find `xlscript`, run `uv tool update-shell`, then open a new terminal and try again.

## Update xlscript

```sh
uv tool upgrade xlscriptpy
```

## Use pip instead

If you already have Python 3.12 or later, you can use `pip`:

```sh
pip install xlscriptpy
```

To add xlscript to a Python project that uses uv, run `uv add xlscriptpy`.

## From source

The source files for xlscript can be downloaded from the [GitHub repo](https://github.com/dunlopWill/xlscript).

You can either clone the public repository:

```sh
git clone https://github.com/dunlopWill/xlscript
```

Or download the [tarball](https://github.com/dunlopWill/xlscript/tarball/main):

```sh
curl -OJL https://github.com/dunlopWill/xlscript/tarball/main
```

Once you have a copy of the source, you can install it with:

```sh
cd xlscript
uv sync
```
