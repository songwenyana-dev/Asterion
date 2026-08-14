"""
Evidence — A traceable unit of analytical support.

An Evidence record ties a claim to its source in the dataset or in
an analytical engine output. It is never fabricated: every field
must point to real data, a real calculation, or a real engine result.

Design constraints:
    - Pure value object. No behavior, no computation, no inference.
    - Immutable after construction.
    - Every field must be populated with actual evidence. If evidence
      is unavailable, use None or an empty collection, never invent
      values.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping


class EvidenceType(str, Enum):
    """Classification of what kind of evidence supports a claim."""

    DATASET_COLUMN = "dataset_column"
    """A raw column from the uploaded dataset."""

    STATISTICAL_RESULT = "statistical_result"
    """A descriptive statistic (mean, median, std, etc.)."""

    CORRELATION = "correlation"
    """A correlation coefficient between two columns."""

    MODEL_METRIC = "model_metric"
    """A machine learning evaluation metric (accuracy, r2, etc.)."""

    FEATURE_IMPORTANCE = "feature_importance"
    """A feature importance score from a trained model."""

    FORECAST_VALUE = "forecast_value"
    """A point forecast from a time-series model."""

    FORECAST_ERROR = "forecast_error"
    """A forecast error metric (RMSE, MAE, etc.)."""

    OPTIMIZATION_VARIABLE = "optimization_variable"
    """A decision variable value from an optimization solution."""

    OPTIMIZATION_CONSTRAINT = "optimization_constraint"
    """A constraint from an optimization model."""

    OPTIMIZATION_OBJECTIVE = "optimization_objective"
    """The objective function from an optimization model."""

    DISCOVERED_PATTERN = "discovered_pattern"
    """A pattern discovered by the discovery engine."""

    SOURCE_OBSERVATION = "source_observation"
    """A direct observation from the data (e.g., '12% of rows are missing')."""

    BUSINESS_RULE = "business_rule"
    """A known business rule or domain constraint."""

    HEURISTIC = "heuristic"
    """A heuristic-based inference explicitly declared as heuristic."""

    UNAVAILABLE = "unavailable"
    """Evidence is not available for this claim."""


@dataclass(frozen=True, slots=True)
class Evidence:
    """
    A traceable unit of analytical support.

    Every significant claim in an intelligence report should be
    backed by one or more Evidence records.

    Attributes:
        evidence_type: What kind of evidence this is.
        description: Human-readable description of the evidence.
        source: The specific source (column name, engine output path,
            calculation reference, etc.).
        value: The actual evidence value (number, string, dict, etc.).
            Must be real data, not fabricated.
        confidence: How confident we are in this evidence.
            Range: 0.0 to 1.0.
        is_heuristic: True if this evidence is based on a heuristic
            rather than a mathematical calculation.
        metadata: Additional structured context.
    """

    evidence_type: EvidenceType
    description: str
    source: str
    value: Any = None
    confidence: float = 1.0
    is_heuristic: bool = False
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.evidence_type:
            raise ValueError("evidence_type is required")
        if not self.description or not self.description.strip():
            raise ValueError("description is required and cannot be empty")
        if not self.source or not self.source.strip():
            raise ValueError("source is required and cannot be empty")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                f"confidence must be between 0.0 and 1.0. Got {self.confidence}"
            )
