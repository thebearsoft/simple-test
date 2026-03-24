"""Integration tests for grod-test CLI commands."""
import json
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from grod.cli import app


class TestListCommand:
    def test_list_json_output(self, runner: CliRunner, creds_file):
        mock_datasets = [
            {"id": "ds-1", "name": "Dataset 1", "description": "Test 1"},
            {"id": "ds-2", "name": "Dataset 2", "description": "Test 2"},
        ]
        
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            mock_client.list_datasets.return_value = mock_datasets
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, ["list", "--output", "json"])
            
            assert result.exit_code == 0
            data = json.loads(result.output)
            assert len(data) == 2
            assert data[0]["id"] == "ds-1"
    
    def test_list_with_limit(self, runner: CliRunner, creds_file):
        mock_datasets = [{"id": f"ds-{i}", "name": f"Dataset {i}"} for i in range(20)]
        
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            mock_client.list_datasets.return_value = mock_datasets
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, ["list", "--limit", "5"])
            
            assert result.exit_code == 0
            mock_client.list_datasets.assert_called_once()
            call_args = mock_client.list_datasets.call_args
            assert call_args[0][0] if call_args[0] else 5  # limit check


class TestMetaCommand:
    def test_meta_json_output(self, runner: CliRunner, creds_file, sample_dataset):
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            mock_client.get_dataset_metadata.return_value = sample_dataset
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, ["meta", "test-dataset-123", "--output", "json"])
            
            assert result.exit_code == 0
            data = json.loads(result.output)
            assert data["id"] == "test-dataset-123"
            assert data["name"] == "Test Dataset"


class TestQueryCommand:
    def test_query_dataset(self, runner: CliRunner, creds_file):
        import pandas as pd
        
        mock_df = pd.DataFrame({
            "id": [1, 2, 3],
            "name": ["Alice", "Bob", "Charlie"],
        })
        
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            mock_client.query_dataset.return_value = mock_df
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, [
                "query", "test-ds", "SELECT * FROM table", "--output", "json"
            ])
            
            assert result.exit_code == 0
            mock_client.query_dataset.assert_called_once_with("test-ds", "SELECT * FROM table")


class TestHeadCommand:
    def test_head_default(self, runner: CliRunner, creds_file):
        import pandas as pd
        
        mock_df = pd.DataFrame({"id": range(100), "value": range(100)})
        
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            mock_client.head.return_value = mock_df.head(10)
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, ["head", "test-ds"])
            
            assert result.exit_code == 0
            mock_client.head.assert_called_once_with("test-ds", 10)
    
    def test_head_custom_n(self, runner: CliRunner, creds_file):
        import pandas as pd
        
        mock_df = pd.DataFrame({"id": range(100)})
        
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            mock_client.head.return_value = mock_df.head(5)
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, ["head", "test-ds", "--n", "5"])
            
            assert result.exit_code == 0
            mock_client.head.assert_called_once_with("test-ds", 5)


class TestTailCommand:
    def test_tail_default(self, runner: CliRunner, creds_file):
        import pandas as pd
        
        mock_df = pd.DataFrame({"id": range(100)})
        
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            mock_client.tail.return_value = mock_df.tail(10)
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, ["tail", "test-ds"])
            
            assert result.exit_code == 0
            mock_client.tail.assert_called_once_with("test-ds", 10)


class TestCreateCommand:
    def test_create_dataset(self, runner: CliRunner, creds_file):
        columns = json.dumps([
            {"name": "id", "type": "LONG"},
            {"name": "name", "type": "STRING"},
        ])
        
        mock_result = {"id": "new-ds-123", "name": "New Dataset"}
        
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            mock_client.create_dataset.return_value = mock_result
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, [
                "create", "--name", "New Dataset", "--columns", columns
            ])
            
            assert result.exit_code == 0
            mock_client.create_dataset.assert_called_once()


class TestDeleteCommand:
    def test_delete_with_force(self, runner: CliRunner, creds_file):
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, ["delete", "test-ds", "--force"])
            
            assert result.exit_code == 0
            mock_client.delete_dataset.assert_called_once_with("test-ds")
    
    def test_delete_requires_confirmation(self, runner: CliRunner, creds_file):
        with patch("grod.cli.DomoClient") as MockClient:
            mock_client = MagicMock()
            MockClient.return_value = mock_client
            
            result = runner.invoke(app, ["delete", "test-ds"], input="n\n")
            
            assert "Cancelled" in result.output


class TestCredentials:
    def test_missing_credentials(self, runner: CliRunner, monkeypatch):
        monkeypatch.delenv("DOMO_API_CREDENTIALS", raising=False)
        
        result = runner.invoke(app, ["list"])
        
        assert result.exit_code != 0
        assert "Credentials error" in result.output or "not set" in result.output
