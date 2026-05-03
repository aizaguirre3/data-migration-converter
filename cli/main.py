import json
import sys
from pathlib import Path

import click

from data_migration.converter import load_file, list_formats
from data_migration.mapper import apply_schema, list_transforms
from data_migration.validator import validate
from data_migration.reporter import print_console, to_excel


@click.group()
def cli():
    """Data Migration Converter — load, map, validate, report."""


@cli.command()
@click.argument("input_file", type=click.Path(exists=True, dir_okay=False))
@click.argument("output_file", type=click.Path(dir_okay=False))
@click.option(
    "--schema", "schema_file",
    type=click.Path(exists=True, dir_okay=False), required=True,
    help="JSON schema mapping target columns to source columns + transforms.",
)
def convert(input_file, output_file, schema_file):
    """Convert + remap an input file using a schema."""
    df = load_file(input_file)
    schema = json.loads(Path(schema_file).read_text())
    out = apply_schema(df, schema)
    out_ext = Path(output_file).suffix.lower()
    if out_ext == ".csv":
        out.to_csv(output_file, index=False)
    elif out_ext in (".xlsx", ".xls"):
        out.to_excel(output_file, index=False)
    elif out_ext == ".json":
        out.to_json(output_file, orient="records", indent=2)
    else:
        raise click.UsageError(f"Unsupported output format: {out_ext}")
    click.echo(f"Wrote {len(out)} rows to {output_file}")


@cli.command("validate")
@click.argument("input_file", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--rules", "rules_file",
    type=click.Path(exists=True, dir_okay=False), required=True,
    help="JSON list of validation rules.",
)
@click.option(
    "--report", "report_file",
    type=click.Path(dir_okay=False), default=None,
    help="Optional path to write a multi-sheet Excel report.",
)
def validate_cmd(input_file, rules_file, report_file):
    """Validate a file against a rules JSON."""
    df = load_file(input_file)
    rules = json.loads(Path(rules_file).read_text())
    issues = validate(df, rules)
    print_console(issues)
    if report_file:
        to_excel(issues, df, report_file)
        click.echo(f"Report written to {report_file}")
    if issues:
        sys.exit(1)


@cli.command()
def formats():
    """List supported file formats and transforms."""
    click.echo("Input/Output formats: " + ", ".join(list_formats()))
    click.echo("Transforms: " + ", ".join(list_transforms()))


if __name__ == "__main__":
    cli()
