"""Typer CLI for BioKG SignMapper — biokg-sign."""


import typer
from rich.console import Console
from rich.table import Table

from biokg_signmapper.core import map_edges, summarize_signs
from biokg_signmapper.io import read_csv, write_csv, write_report
from biokg_signmapper.utils import check_python_version

app = typer.Typer(
    name="biokg-sign",
    help="Map raw KG relation strings to controlled biological signs.",
    no_args_is_help=True,
)

console = Console()


@app.command()
def map(
    input: str = typer.Argument(..., help="Path to input CSV file with edge table."),
    source_col: str = typer.Option(
        "source", "--source-col", "-s", help="Column name for source nodes."
    ),
    target_col: str = typer.Option(
        "target", "--target-col", "-t", help="Column name for target nodes."
    ),
    relation_col: str = typer.Option(
        "relation",
        "--relation-col",
        "-r",
        help="Column name for raw relation text.",
    ),
    out: str | None = typer.Option(
        None, "--out", "-o", help="Path to write the mapped CSV (default: stdout summary only)."
    ),
    summary_out: str | None = typer.Option(
        None,
        "--summary-out",
        help="Path to write sign-distribution JSON report.",
    ),
) -> None:
    """Map raw relation strings to controlled signs and optionally save results."""
    check_python_version()

    # ---- Read ----
    try:
        df = read_csv(
            input,
            source_col=source_col,
            target_col=target_col,
            relation_col=relation_col,
        )
    except FileNotFoundError as exc:
        console.print(f"[bold red]Error:[/bold red] {exc}")
        raise typer.Exit(code=1)
    except ValueError as exc:
        console.print(f"[bold red]Error:[/bold red] {exc}")
        raise typer.Exit(code=1)

    console.print(f"[dim]Read {len(df)} edges from {input}[/dim]")

    # ---- Map ----
    mapped_df = map_edges(
        df, source_col=source_col, target_col=target_col, relation_col=relation_col
    )
    summ_df = summarize_signs(mapped_df)

    # ---- Display summary table ----
    table = Table(title="Sign Distribution Summary")
    table.add_column("Sign", style="cyan", no_wrap=True)
    table.add_column("Count", justify="right", style="magenta")
    table.add_column("Pct (%)", justify="right", style="green")

    for _, row in summ_df.iterrows():
        table.add_row(row["sign"], str(row["count"]), f"{row['pct']:.1f}")

    console.print()
    console.print(table)
    console.print()

    # ---- Optional outputs ----
    if out:
        saved = write_csv(mapped_df, out)
        console.print(f"[green]Mapped edges saved to[/green] {saved}")

    if summary_out:
        total_edges = len(mapped_df)
        report_path = write_report(summ_df, summary_out, total_edges=total_edges)
        console.print(f"[green]Summary report saved to[/green] {report_path}")

    # If no output files requested, at least indicate where data could go
    if not out and not summary_out:
        console.print(
            "[yellow]Hint:[/yellow] use [bold]--out[/bold] and/or "
            "[bold]--summary-out[/bold] to save results."
        )


@app.command()
def version() -> None:
    """Print version and exit."""
    from biokg_signmapper import __version__

    console.print(f"biokg-signmapper v{__version__}")


def main() -> None:
    """Entry point for console_script."""
    app()


if __name__ == "__main__":
    main()
