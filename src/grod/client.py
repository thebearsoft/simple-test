"""Domo client wrapper using direct HTTP requests with developer token."""
from typing import Any

import pandas as pd
import requests

from grod.config import load_credentials


class DomoClient:
    def __init__(self, creds: dict | None = None):
        if creds is None:
            creds = load_credentials()

        self.base_url = creds["base_url"].rstrip("/")
        self.token = creds["developer_token"]
        self.session = requests.Session()
        self.session.headers.update({
            "X-DOMO-Developer-Token": self.token,
            "Content-Type": "application/json",
        })

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}/{path.lstrip('/')}"
        response = self.session.request(method, url, **kwargs)
        response.raise_for_status()
        return response

    def list_datasets(self) -> list[dict[str, Any]]:
        response = self._request("GET", "/v1/datasets")
        return response.json()

    def get_dataset_metadata(self, dataset_id: str) -> dict[str, Any]:
        response = self._request("GET", f"/v1/datasets/{dataset_id}")
        return response.json()

    def query_dataset(self, dataset_id: str, sql: str) -> pd.DataFrame:
        payload = {"sql": sql}
        response = self._request(
            "POST",
            f"/v1/datasets/{dataset_id}/query",
            json=payload
        )
        return pd.DataFrame(response.json())

    def get_dataset_data(
        self,
        dataset_id: str,
        limit: int = 1000,
        offset: int = 0
    ) -> pd.DataFrame:
        response = self._request(
            "GET",
            f"/v1/datasets/{dataset_id}/data",
            params={"limit": limit, "offset": offset}
        )
        return pd.DataFrame(response.json())

    def head(self, dataset_id: str, n: int = 10) -> pd.DataFrame:
        return self.get_dataset_data(dataset_id, limit=n, offset=0)

    def tail(self, dataset_id: str, n: int = 10) -> pd.DataFrame:
        df = self.get_dataset_data(dataset_id, limit=10000)
        return df.tail(n)

    def create_dataset(
        self,
        name: str,
        columns: list[dict[str, str]],
        description: str = ""
    ) -> dict[str, Any]:
        schema = [{"name": col["name"], "type": col["type"]} for col in columns]
        payload = {
            "name": name,
            "description": description,
            "schema": {"columns": schema},
        }
        response = self._request("POST", "/v1/datasets", json=payload)
        return response.json()

    def update_dataset(
        self,
        dataset_id: str,
        data: pd.DataFrame
    ) -> dict[str, Any]:
        payload = data.to_dict(orient="records")
        response = self._request(
            "PUT",
            f"/v1/datasets/{dataset_id}/data",
            json=payload
        )
        return response.json()

    def delete_dataset(self, dataset_id: str) -> bool:
        self._request("DELETE", f"/v1/datasets/{dataset_id}")
        return True

    def get_dataflow(self, dataflow_id: str) -> dict[str, Any]:
        response = self._request("GET", f"/v1/dataflows/{dataflow_id}")
        return response.json()

    def list_dataflows(self) -> list[dict[str, Any]]:
        response = self._request("GET", "/v1/dataflows")
        return response.json()
