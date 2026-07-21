from typing import Any

from pydantic import BaseModel


class DatasetPreviewSchema(BaseModel):
    dataset_id: str
    columns: list[str]
    rows: list[dict[str, Any]]
    total_rows: int
    total_columns: int