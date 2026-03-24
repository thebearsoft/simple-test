"""grod-test CLI - Query Domo ETL data from the command line."""
import json
from enum import Enum

import pandas as pd
import typer
from rich.console import Console
from rich.table import Table

from grod.client import DomoClient
from grod.config import DomoCredentialsError

app = typer.Typer(help="grod-test: Query Domo ETL data from CLI")
console = Console()


class OutputFormat(str, Enum):
    json = "json"
    table = "table"


def get_client() -> DomoClient:
    try:
        return DomoClient()
    except DomoCredentialsError as e:
        raise typer.Exit(f"Credentials error: {e}")


@app.command()
def list(
    output: OutputFormat = typer.Option("table", "--output", "-o", help="Output format"),
    limit: int = typer.Option(50, "--limit", "-l", help="Max datasets to return"),
):
    client = get_client()
    datasets = client.list_datasets()[:limit]

    if output == OutputFormat.json:
        typer.echo(json.dumps(datasets, default=str))
    else:
        table = Table(title="Domo Datasets")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Description", style="yellow")

        for ds in datasets:
            table.add_row(
                ds.get("id", "N/A"),
                ds.get("name", "N/A"),
                ds.get("description", "")[:50]
            )
        console.print(table)


@app.command()
def meta(
    dataset_id: str = typer.Argument(..., help="Dataset ID to get metadata for"),
    output: OutputFormat = typer.Option("json", "--output", "-o", help="Output format"),
):
    client = get_client()
    metadata = client.get_dataset_metadata(dataset_id)

    if output == OutputFormat.json:
        typer.echo(json.dumps(metadata, default=str))
    else:
        table = Table(title=f"Dataset: {dataset_id}")
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")

        for key, value in metadata.items():
            if isinstance(value, (dict, list)):
                value = json.dumps(value, default=str)[:100]
            table.add_row(key, str(value)[:100])
        console.print(table)


@app.command()
def query(
    dataset_id: str = typer.Argument(..., help="Dataset ID to query"),
    sql: str = typer.Argument(..., help="SQL query to execute"),
    output: OutputFormat = typer.Option("table", "--output", "-o", help="Output format"),
    limit: int = typer.Option(1000, "--limit", "-l", help="Row limit"),
):
    client = get_client()
    df = client.query_dataset(dataset_id, sql)

    if limit:
        df = df.head(limit)

    if output == OutputFormat.json:
        typer.echo(json.dumps(df.to_dict(orient="records"), default=str, indent=2))
    else:
        console.print(df)


@app.command()
def head(
    dataset_id: str = typer.Argument(..., help="Dataset ID"),
    n: int = typer.Option(10, "--n", "-n", help="Number of rows"),
    output: OutputFormat = typer.Option("table", "--output", "-o", help="Output format"),
):
    client = get_client()
    df = client.head(dataset_id, n)

    if output == OutputFormat.json:
        typer.echo(json.dumps(df.to_dict(orient="records"), default=str))
    else:
        console.print(df)


@app.command()
def tail(
    dataset_id: str = typer.Argument(..., help="Dataset ID"),
    n: int = typer.Option(10, "--n", "-n", help="Number of rows"),
    output: OutputFormat = typer.Option("table", "--output", "-o", help="Output format"),
):
    client = get_client()
    df = client.tail(dataset_id, n)

    if output == OutputFormat.json:
        typer.echo(json.dumps(df.to_dict(orient="records"), default=str))
    else:
        console.print(df)


@app.command()
def create(
    name: str = typer.Option(..., "--name", "-n", help="Dataset name"),
    columns: str = typer.Option(..., "--columns", "-c", help="Columns as JSON array"),
    description: str = typer.Option("", "--description", "-d", help="Dataset description"),
    output: OutputFormat = typer.Option("json", "--output", "-o", help="Output format"),
):
    client = get_client()
    cols = json.loads(columns)
    result = client.create_dataset(name, cols, description)

    if output == OutputFormat.json:
        typer.echo(json.dumps(result, default=str))
    else:
        typer.echo(f"Created dataset: {result.get('id')}")


@app.command()
def update(
    dataset_id: str = typer.Argument(..., help="Dataset ID to update"),
    file: str = typer.Option(..., "--file", "-f", help="CSV/JSON file to upload"),
    output: OutputFormat = typer.Option("json", "--output", "-o", help="Output format"),
):
    client = get_client()

    if file.endswith(".csv"):
        df = pd.read_csv(file)
    elif file.endswith(".json"):
        df = pd.read_json(file)
    else:
        raise typer.Exit("Only CSV and JSON files supported")

    result = client.update_dataset(dataset_id, df)

    if output == OutputFormat.json:
        typer.echo(json.dumps(result, default=str))
    else:
        typer.echo(f"Updated dataset: {dataset_id}")


@app.command()
def delete(
    dataset_id: str = typer.Argument(..., help="Dataset ID to delete"),
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation"),
):
    if not force:
        confirm = typer.confirm(f"Delete dataset {dataset_id}?")
        if not confirm:
            raise typer.Exit("Cancelled")

    client = get_client()
    client.delete_dataset(dataset_id)
    typer.echo(f"Deleted dataset: {dataset_id}")


if __name__ == "__main__":
    app()
