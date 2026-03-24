"""Domo client wrapper using pydomo SDK."""
from typing import Any

import pandas as pd
from pydomo import Domo
from pydomo.datasets import Column, ColumnType, DataSetRequest, Schema

from grod.config import load_credentials


class DomoClient:
    def __init__(self, creds: dict | None = None):
        if creds is None:
            creds = load_credentials()

        self._domo = Domo(
            creds["client_id"],
            creds["client_secret"],
            creds["api_host"],
            use_https=True,
        )
        self._datasets = self._domo.datasets

    def list_datasets(self) -> list[dict[str, Any]]:
        response = self._datasets.list()
        return response

    def get_dataset_metadata(self, dataset_id: str) -> dict[str, Any]:
        return self._datasets.get(dataset_id)

    def query_dataset(self, dataset_id: str, sql: str) -> pd.DataFrame:
        return self._datasets.execute_dataframe_query(
            dataset_id,
            sql
        )

    def get_dataset_data(
        self,
        dataset_id: str,
        limit: int = 1000,
        offset: int = 0
    ) -> pd.DataFrame:
        return self._datasets.get_data(
            dataset_id,
            limit=limit,
            offset=offset
        )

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
        schema = Schema()
        for col in columns:
            schema.add_column(Column(ColumnType.from_string(col["type"]), col["name"]))

        dsr = DataSetRequest(name=name, description=description)
        dsr.schema = schema

        return self._datasets.create(dsr)

    def update_dataset(
        self,
        dataset_id: str,
        data: pd.DataFrame
    ) -> dict[str, Any]:
        return self._datasets.update_data(dataset_id, data)

    def delete_dataset(self, dataset_id: str) -> bool:
        self._datasets.delete(dataset_id)
        return True

    def get_dataflow(self, dataflow_id: str) -> dict[str, Any]:
        return self._domo.dataprojects.get(dataflow_id)

    def list_dataflows(self) -> list[dict[str, Any]]:
        return self._domo.dataprojects.list()
