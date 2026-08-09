"""
Evidence — Structured support for an assertion.

This module defines Evidence, the immutable value object representing
a single piece of support backing an assertion Asterion makes.

Evidence never makes claims. It only supports claims made by
Assertions. It is factual, traceable, and carries optional
confidence when the evidence itself has uncertainty.

Design invariants:
    - Evidence supports claims; it does not make them.
    - Evidence may support multiple assertions.
    - Metadata is an escape hatch, not a primary extension mechanism.
    - Evidence is immutable and canonical (all strings normalized).

FROZEN. Do not add assertion-level fields (stage, type, message).
Evidence supports claims; it does not make them.
"""

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping

from .evidence_kind import EvidenceKind


@dataclass(frozen=True, slots=True)
class Evidence:
    """A single piece of support backing an assertion.

    Evidence is factual and traceable. It answers "what supports
    this claim?" without making claims of its own.

    Every piece of evidence carries:
        source:     The origin of this evidence.
        kind:       What type of evidence it is.
        summary:    A human-readable description.
        reference:  Where to find the supporting artifact (optional).
        confidence: How certain the evidence itself is (optional).
        metadata:   Producer-specific details (escape hatch, optional).
    """

    source: str
    """The origin of this evidence.

    Examples:
        "StatisticalEngine"
        "KnowledgeLayer"
        "OptimizationEngine"
        "ForecastingEngine"
        "manual:domain_expert"
    """

    kind: EvidenceKind
    """The semantic category of this evidence.

    Must be a member of EvidenceKind. Describes what the evidence
    represents, not which algorithm produced it.
    """

    summary: str
    """Human-readable description of the evidence.

    Examples:
        "Correlation coefficient = 0.81 across 48 observations"
        "Column 'Revenue' matched to finance.revenue (confidence 0.98)"
        "Optimization solution: objective value = R12.4M"
    """

    reference: str | None = None
    """Pointer to the supporting artifact.

    Examples:
        A concept ID: "finance.revenue"
        A relationship key: "finance.profit:DERIVED_FROM:finance.revenue"
        A result ID: "optimization:opt_2024_001"
        None if the evidence is self-contained in the summary.
    """

    confidence: float | None = None
    """Confidence in this specific piece of evidence, if applicable.

    Range: 0.0 to 1.0. None means confidence is not applicable
    (e.g., for deterministic rules or explicit assumptions).

    This is the confidence of the evidence itself, not the
    confidence of the assertion it supports.
    """

    metadata: Mapping[str, Any] = field(
        default_factory=lambda: MappingProxyType({})
    )
    """Producer-specific details that do not fit in the core model.

    Metadata is reserved for information that does not belong in
    the core Evidence fields. Consumers should not rely on metadata
    for business semantics. It is an escape hatch, not a primary
    extension mechanism.

    Wrapped in MappingProxyType for immutability.

    Examples:
        {"correlation_method": "pearson", "p_value": 0.001}
        {"matched_alias": "sales", "match_method": "column_name_matcher"}
    """

    def __post_init__(self) -> None:
        """Validate and normalize on construction."""
        if not self.source or not self.source.strip():
            raise ValueError("source is required and cannot be empty")

        if not isinstance(self.kind, EvidenceKind):
            raise TypeError(
                f"kind must be an EvidenceKind. "
                f"Got {type(self.kind).__name__}."
            )

        if not self.summary or not self.summary.strip():
            raise ValueError("summary is required and cannot be empty")

        if self.confidence is not None and not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                f"confidence must be between 0.0 and 1.0. "
                f"Got {self.confidence}."
            )

        # Normalize strings
        object.__setattr__(self, "source", self.source.strip())
        object.__setattr__(self, "summary", self.summary.strip())

        if self.reference is not None:
            object.__setattr__(self, "reference", self.reference.strip())

        # Wrap metadata in MappingProxyType for immutability
        if not isinstance(self.metadata, MappingProxyType):
            object.__setattr__(
                self,
                "metadata",
                MappingProxyType(dict(self.metadata)),
            )