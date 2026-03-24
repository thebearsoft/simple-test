"""Pytest configuration and fixtures for grod-test."""
import os
import tempfile
from pathlib import Path
from typing import Generator

import pytest
import yaml
from typer.testing import CliRunner

from grod.cli import app
from grod.client import DomoClient
from grod.config import load_credentials


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def creds_file(tmp_path: Path) -> Generator[Path, None, None]:
    creds = {
        "client_id": "test-client-id",
        "client_secret": "test-client-secret",
        "api_host": "api.domo.com",
    }
    creds_path = tmp_path / "credentials.yaml"
    with open(creds_path, "w") as f:
        yaml.dump(creds, f)
    
    old_creds = os.environ.get("DOMO_API_CREDENTIALS")
    os.environ["DOMO_API_CREDENTIALS"] = str(creds_path)
    
    yield creds_path
    
    if old_creds:
        os.environ["DOMO_API_CREDENTIALS"] = old_creds
    else:
        os.environ.pop("DOMO_API_CREDENTIALS", None)


@pytest.fixture
def domo_client(creds_file: Path) -> DomoClient:
    return DomoClient()


@pytest.fixture
def sample_dataset() -> dict:
    return {
        "id": "test-dataset-123",
        "name": "Test Dataset",
        "description": "A test dataset for unit tests",
        "rows": 100,
        "columns": [
            {"name": "id", "type": "LONG"},
            {"name": "name", "type": "STRING"},
            {"name": "value", "type": "DECIMAL"},
        ],
    }


@pytest.fixture
def sample_dataframe():
    import pandas as pd
    return pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"],
        "value": [10.5, 20.5, 30.5],
    })
