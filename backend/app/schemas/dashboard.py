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
    completeness_percent: float


class EvidenceSchema(BaseModel):
    evidence_type: str
    description: str
    source: str
    value: Any = None
    confidence: float = 1.0
    is_heuristic: bool = False


class ReasoningChainSchema(BaseModel):
    observation: str
    evidence: list[EvidenceSchema]
    interpretation: str
    implication: str
    recommendation: str
    confidence: float
    is_causal: bool = False
    limitations: list[str] = []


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

    reasoning_chains: list[ReasoningChainSchema] = []

    evidence_registry: list[EvidenceSchema] = []

    execution_context: dict[str, Any] = {}