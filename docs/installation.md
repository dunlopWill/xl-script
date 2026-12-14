# Installation

You can [try xl-script in your browser](try-it.md) without installing anything. To run scripts saved on your computer, install it as described here.

## Install xl-script

You'll type a few commands into a terminal. To open one, search for **Terminal** in the Start menu on Windows (or **PowerShell** on older versions), or in Spotlight on a Mac.

**1. Install uv.** [uv](https://docs.astral.sh/uv/) is a free tool that installs xl-script and everything it needs, including Python.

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

**2. Install xl-script.**

```sh
uv tool install xlscriptpy
```

The package is called `xlscriptpy`, but the command you run is `xl_script`.

**3. Check that it works.**

```sh
xl_script --help
```

If you see a list of options, you're ready to [write your first script](tutorial.md). If the terminal can't find `xl_script`, run `uv tool update-shell`, then open a new terminal and try again.

## Update xl-script

```sh
uv tool upgrade xlscriptpy
```

## Use pip instead

If you already have Python 3.12 or later, you can use `pip`:

```sh
pip install xlscriptpy
```

To add xl-script to a Python project that uses uv, run `uv add xlscriptpy`.

## From source

The source files for xl-script can be downloaded from the [GitHub repo](https://github.com/dunlopWill/xl-script).

You can either clone the public repository:

```sh
git clone https://github.com/dunlopWill/xl-script
```

Or download the [tarball](https://github.com/dunlopWill/xl-script/tarball/main):

```sh
curl -OJL https://github.com/dunlopWill/xl-script/tarball/main
```

Once you have a copy of the source, you can install it with:

```sh
cd xl-script
uv sync
```
