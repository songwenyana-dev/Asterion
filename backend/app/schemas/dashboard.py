from typing import Any

from pydantic import BaseModel


class DatasetSchema(BaseModel):
    dataset_id: str
    filename: str


class OverviewSchema(BaseModel):
    health_score: int
    assessment: str
    rows: int
    columns: int
    missing_values: int
    duplicate_rows: int
    memory_usage_kb: float
    numeric_columns: list[str]
    categorical_columns: list[str]


class DashboardSchema(BaseModel):

    dataset: DatasetSchema

    overview: OverviewSchema

    statistics: dict[str, Any]

    analytics: dict[str, Any]

    predictive: dict[str, Any]

    forecasting: dict[str, Any]

    optimization: dict[str, Any]

    executive_summary: dict[str, Any]

    discoveries: dict[str, Any]

    insights: dict[str, Any]

    recommendations: dict[str, Any]

    visualizations: dict[str, Any]

    report: dict[str, Any]