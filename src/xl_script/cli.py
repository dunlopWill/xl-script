"""Console script for xl_script."""

import typer
from rich.console import Console

from xl_script import utils

app = typer.Typer()
console = Console()


@app.command()
def main() -> None:
    """Console script for xl_script."""
    console.print("Replace this message by putting your code into "
               "xl_script.cli.main")
    console.print("See Typer documentation at https://typer.tiangolo.com/")
    utils.do_something_useful()


if __name__ == "__main__":
    app()
