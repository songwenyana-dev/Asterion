"""
Relationship Candidate — A proposed relationship between two concepts.

This module defines RelationshipCandidate, a pure value object
representing one proposed relationship discovered by a strategy
during relationship discovery.

A candidate says: "Strategy X believes concept A relates to
concept B as type T, with confidence W, based on evidence E."

It is not a decision. It is a proposal. The orchestration layer
decides which candidates to accept as BusinessRelationships.
The orchestrator may use confidence when deciding whether to
accept a candidate, but never modifies it.

FROZEN. Do not add resolution logic, registration logic, store
references, or acceptance/rejection flags without architectural
review.
"""

from collections.abc import Mapping as MappingABC
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping

from ..model.relationship_type import RelationshipType


# Canonical empty evidence shared by all candidates without evidence.
_EMPTY_EVIDENCE: Mapping[str, Any] = MappingProxyType({})


@dataclass(frozen=True, slots=True)
class RelationshipCandidate:
    """
    A proposed relationship between two BusinessConcepts.

    Immutable. Pure data. No behavior, no resolution, no registration.

    A RelationshipCandidate is produced by a RelationshipDiscoveryStrategy
    and consumed by RelationshipDiscovery, which aggregates, deduplicates,
    and returns them to the orchestration layer.

    Concepts are referenced by their stable IDs (e.g., "finance.profit",
    "finance.revenue"), not by BusinessConcept objects. This keeps
    discovery independent of object lifetime and store state.

    Confidence is assigned by the strategy that produced this candidate.
    The discovery engine never modifies confidence. It only deduplicates.
    The orchestrator may use confidence when deciding whether to accept
    a candidate, but never modifies it.
    """

    source_id: str
    """Stable ID of the source concept.

    The source is the subject of the proposed relationship.
    In "Profit DERIVED_FROM Revenue", Profit is the source.

    Normalized to stripped whitespace on construction.
    """

    target_id: str
    """Stable ID of the target concept.

    The target is the object of the proposed relationship.
    In "Profit DERIVED_FROM Revenue", Revenue is the target.

    Normalized to stripped whitespace on construction.
    """

    relationship_type: RelationshipType
    """The proposed type of relationship from source to target.

    Must be a member of RelationshipType.
    """

    confidence: float
    """How confident the strategy is in this proposed relationship.

    Range: 0.0 to 1.0.
        0.0: No confidence. Should be discarded.
        0.5: Plausible but uncertain.
        0.8: Strong evidence. Commonly sufficient for automatic
             acceptance, depending on orchestration policy.
        1.0: Certain (e.g., explicitly defined in the ontology).

    Confidence is assigned by the strategy and never modified by
    the discovery engine.
    """

    strategy_name: str
    """Name of the strategy that produced this candidate.

    Example: "ForeignKeyMatcher", "NamePatternMatcher", "LLMMatcher"

    Used for provenance, debugging, and confidence weighting.
    Normalized to stripped whitespace on construction.
    """

    evidence: Mapping[str, Any] = field(
        default_factory=lambda: _EMPTY_EVIDENCE
    )
    """Structured evidence supporting this proposed relationship.

    Defaults to an empty immutable mapping. Strategies that have
    evidence to record should provide it; strategies that don't
    may leave it empty.

    When provided, wrapped in MappingProxyType for immutability.
    Consumers must treat this mapping as read-only.

    Examples:
        ForeignKeyMatcher:
            {
                "method": "foreign_key_match",
                "source_column": "customer_id",
                "target_column": "customer_id",
            }

        NamePatternMatcher:
            {
                "method": "name_pattern",
                "pattern": "source contains target name",
            }
    """

    def __post_init__(self) -> None:
        """Validate and normalize on construction.

        Although this dataclass is frozen, values are normalized during
        construction using object.__setattr__ so every instance has
        canonical identifiers. This prevents duplicate candidates
        caused solely by whitespace differences.

        Validation order: types, normalization, empty checks,
        self-reference, confidence range, evidence freezing.
        """
        # --- relationship_type -------------------------------------------
        if not isinstance(self.relationship_type, RelationshipType):
            raise TypeError(
                f"relationship_type must be a RelationshipType. "
                f"Got {type(self.relationship_type).__name__}."
            )

        # --- source_id must be a string ----------------------------------
        if not isinstance(self.source_id, str):
            raise TypeError(
                f"source_id must be a str. "
                f"Got {type(self.source_id).__name__}."
            )

        # --- target_id must be a string ----------------------------------
        if not isinstance(self.target_id, str):
            raise TypeError(
                f"target_id must be a str. "
                f"Got {type(self.target_id).__name__}."
            )

        # --- strategy_name must be a string ------------------------------
        if not isinstance(self.strategy_name, str):
            raise TypeError(
                f"strategy_name must be a str. "
                f"Got {type(self.strategy_name).__name__}."
            )

        # --- confidence must be a real number ----------------------------
        if not isinstance(self.confidence, (int, float)):
            raise TypeError(
                f"confidence must be a real number. "
                f"Got {type(self.confidence).__name__}."
            )

        # --- evidence must be a Mapping ----------------------------------
        if not isinstance(self.evidence, MappingABC):
            raise TypeError(
                f"evidence must be a Mapping. "
                f"Got {type(self.evidence).__name__}."
            )

        # --- normalize ---------------------------------------------------
        object.__setattr__(self, "source_id", self.source_id.strip())
        object.__setattr__(self, "target_id", self.target_id.strip())
        object.__setattr__(self, "strategy_name", self.strategy_name.strip())

        # --- validate non-empty ------------------------------------------
        if not self.source_id:
            raise ValueError("source_id is required and cannot be empty")

        if not self.target_id:
            raise ValueError("target_id is required and cannot be empty")

        if not self.strategy_name:
            raise ValueError("strategy_name is required and cannot be empty")

        # --- validate no self-reference ----------------------------------
        if self.source_id == self.target_id:
            raise ValueError(
                f"A concept cannot have a relationship with itself. "
                f"source_id and target_id are both '{self.source_id}'."
            )

        # --- validate confidence range -----------------------------------
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                f"Confidence must be between 0.0 and 1.0. Got {self.confidence}"
            )

        # --- freeze evidence ---------------------------------------------
        if not isinstance(self.evidence, MappingProxyType):
            object.__setattr__(
                self,
                "evidence",
                MappingProxyType(dict(self.evidence)),
            )