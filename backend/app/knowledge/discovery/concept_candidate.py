# =============================================================================
# ARCHITECTURAL DECISION
#
# This file defines the output value object produced by discovery strategies.
#
# It is considered FROZEN.
#
# ConceptCandidate is a pure value object. It carries data, not behavior.
# It represents a proposed match between a dataset column and a known
# BusinessConcept. It does not perform matching, resolve conflicts,
# register concepts, or modify any state.
#
# A candidate is a hypothesis, not a decision. The orchestration layer
# decides which candidates to accept, reject, or surface for human review.
#
# Do not add resolution logic, registration logic, confidence aggregation,
# or store references without architectural review.
# =============================================================================

"""
Concept Candidate — A proposed match between a column and a concept.

This module defines ConceptCandidate, a pure value object representing
one proposed match discovered by a strategy during business concept
discovery.

A candidate says: "Strategy X believes column Y in the dataset
represents concept Z, with confidence W, based on evidence E."

It is not a decision. It is a proposal. The orchestration layer
decides what to do with it.
"""

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping


# Canonical empty evidence shared by all candidates without evidence.
_EMPTY_EVIDENCE: Mapping[str, Any] = MappingProxyType({})


@dataclass(frozen=True, slots=True)
class ConceptCandidate:
    """
    A proposed match between a dataset column and a known BusinessConcept.

    Immutable. Pure data. No behavior, no resolution, no registration.

    A ConceptCandidate is produced by a DiscoveryStrategy and consumed
    by BusinessConceptDiscovery, which aggregates, deduplicates, and
    returns them to the orchestration layer.

    The concept is referenced by its stable ID (e.g., "business.revenue"),
    not by a BusinessConcept object. This keeps discovery independent
    of object lifetime and store state. The orchestrator resolves the
    ID to an object via ConceptStore.get() if needed.

    Confidence is assigned by the strategy that produced this candidate.
    The discovery engine never modifies confidence. It only deduplicates.
    """

    concept_id: str
    """Stable ID of the BusinessConcept this column is believed to represent.

    Example: "business.revenue", "finance.cost", "marketing.cac"

    This is a reference, not an object. The orchestrator resolves it
    via ConceptStore.get() to obtain the full BusinessConcept.
    """

    column_name: str
    """Name of the column in the source dataset that produced this match.

    This is the raw column name as it appears in the DatasetProfile,
    not a normalized version. Example: "SalaryExpense", "REVENUE_Q3".
    """

    confidence: float
    """How confident the strategy is in this match.

    Range: 0.0 to 1.0.
        0.0: No confidence. Should be discarded.
        0.5: Plausible but uncertain.
        0.8: Strong match. Suitable for automatic registration.
        1.0: Certain (e.g., exact alias match with no ambiguity).

    Confidence is assigned by the strategy and never modified by
    the discovery engine. Different strategies may produce different
    confidences for the same (column, concept) pair. The engine
    keeps the highest-confidence candidate during deduplication.
    """

    strategy_name: str
    """Name of the strategy that produced this candidate.

    Example: "ColumnNameMatcher", "DataTypeMatcher", "LLMMatcher"

    Used for provenance, debugging, and confidence weighting.
    The orchestrator can use this to apply strategy-specific
    acceptance thresholds.
    """

    evidence: Mapping[str, Any] = field(
        default_factory=lambda: _EMPTY_EVIDENCE
    )
    """Structured evidence supporting this match.

    Defaults to an empty immutable mapping. Strategies that have
    evidence to record should provide it; strategies that don't
    (e.g., an exact alias match where the match itself is the
    evidence) may leave it empty.

    When provided, wrapped in MappingProxyType for immutability.
    Consumers must treat this mapping as read-only.

    Examples:
        ColumnNameMatcher:
            {
                "method": "alias_match",
                "matched_alias": "salary",
                "normalized_column": "salaryexpense",
            }

        DataTypeMatcher:
            {
                "method": "dtype_hint",
                "expected_type": "float",
                "actual_dtype": "float",
            }
    """

    def __post_init__(self) -> None:
        """Validate invariants on construction.

        Uses object.__setattr__ because the dataclass is frozen.
        """
        if not self.concept_id or not self.concept_id.strip():
            raise ValueError("concept_id is required and cannot be empty")

        if not self.column_name or not self.column_name.strip():
            raise ValueError("column_name is required and cannot be empty")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                f"Confidence must be between 0.0 and 1.0. Got {self.confidence}"
            )

        if not self.strategy_name or not self.strategy_name.strip():
            raise ValueError("strategy_name is required and cannot be empty")

        # Wrap evidence in MappingProxyType for immutability
        if not isinstance(self.evidence, MappingProxyType):
            object.__setattr__(
                self,
                "evidence",
                MappingProxyType(dict(self.evidence)),
            )