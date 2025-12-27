"""CLI interface using typer."""

from pathlib import Path
from typing import Annotated, Optional

import typer

from .converter import convert_spreadsheet_to_testcases

app = typer.Typer(
    name="delivery",
    help="Convert spreadsheet test cases to testcase JSON files and Python test file.",
    add_completion=False,
)


@app.command()
def convert(
    input_file: Annotated[
        Path,
        typer.Argument(
            help="Path to input file (CSV or Excel)",
            exists=True,
            file_okay=True,
            dir_okay=False,
            readable=True,
        ),
    ],
    output_dir: Annotated[
        Path,
        typer.Option(
            "--output",
            "-o",
            help="Output directory for all outputs",
        ),
    ] = Path("./output"),
    sheet: Annotated[
        Optional[str],
        typer.Option(
            "--sheet",
            "-s",
            help="Excel sheet name (default: first sheet)",
        ),
    ] = None,
    scenario: Annotated[
        str,
        typer.Option(
            "--scenario",
            help="Scenario name for the generated test file",
        ),
    ] = "sandbox_external_retail",
    test_file: Annotated[
        str,
        typer.Option(
            "--test-file",
            help="Name of the generated Python test file",
        ),
    ] = "test_external_retail_delivery.py",
) -> None:
    """
    Convert spreadsheet test cases to testcase JSON files and Python test file.

    Reads Excel or CSV files containing test case definitions and converts them
    to the standardized testcase JSON format used by the test framework.

    Output structure:
        output_dir/
        ├── test_external_retail_delivery.py  # Generated Python test file
        └── testcases/                         # Testcase JSON files
            ├── ST002-001.json
            └── ...

    Examples:
        delivery data.xlsx --output ./output
        delivery data.csv -o ./output
        delivery data.xlsx --sheet "Sheet2" -o ./output
        delivery data.xlsx --scenario my_scenario --test-file test_my_scenario.py
    """
    typer.echo(f"Converting: {input_file}")
    typer.echo(f"Output: {output_dir}")
    if sheet:
        typer.echo(f"Sheet: {sheet}")
    typer.echo(f"Scenario: {scenario}")
    typer.echo(f"Test file: {test_file}")
    typer.echo()

    try:
        summary = convert_spreadsheet_to_testcases(
            input_file, output_dir, sheet, scenario, test_file
        )

        typer.secho("✓ Conversion complete!", fg=typer.colors.GREEN)
        typer.echo()
        typer.echo(f"  Input records:     {summary.total_input_records}")
        typer.echo(f"  Output testcases:  {summary.total_output_testcases}")
        typer.echo(f"  Deduplicated:      {summary.deduplicated_count}")
        typer.echo(f"  Output directory:  {summary.output_directory}")
        typer.echo()

        typer.echo("Generated files:")
        typer.echo(f"  - {test_file}")
        typer.echo(f"  - testcases/")
        if summary.testcase_ids:
            for testcase_id in summary.testcase_ids[:5]:
                typer.echo(f"      - {testcase_id}.json")
            if len(summary.testcase_ids) > 5:
                typer.echo(f"      ... and {len(summary.testcase_ids) - 5} more")

    except ValueError as e:
        typer.secho(f"Error: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from e
    except Exception as e:
        typer.secho(f"Unexpected error: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from e


def main() -> None:
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
