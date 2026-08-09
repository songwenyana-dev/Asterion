"""
Intelligence Report — The intelligence product produced from a
completed reasoning session.

This module defines IntelligenceReport, the primary artifact
produced by the Intelligence domain. It packages a synthesized
summary together with the complete reasoning trace into a single
immutable domain object.

The reasoning trace remains the authoritative source of all claims.
The summary exists only to reduce cognitive load and must never
introduce information not already supported by the trace.

Design invariants:
    - The report composes; it does not duplicate.
    - The reasoning trace is the authoritative source of all claims.
    - The summary is a semantic synthesis of the reasoning trace.
      Every statement within it must be traceable to one or more
      ReasoningSteps. The summary must never introduce new knowledge.
"""

from dataclasses import dataclass

from app.reasoning.model.reasoning_trace import ReasoningTrace


@dataclass(frozen=True, slots=True)
class IntelligenceReport:
    """The intelligence product produced from a completed reasoning session.

    Packages a synthesized summary together with the complete
    reasoning trace into a single immutable domain object.

    The report does not duplicate information from the trace.
    The trace is the single source of truth for all claims.
    The summary exists only to reduce cognitive load and must
    never introduce information not already supported by the trace.
    """

    id: str
    """Unique identifier for this report."""

    summary: str
    """Semantic synthesis of the reasoning trace.

    Summarizes the most important findings, recommendations,
    and confidence for quick consumption. Every statement in
    the summary must be traceable to one or more ReasoningSteps
    in the associated trace.

    The summary must never introduce new knowledge not already
    supported by the reasoning trace.
    """

    reasoning_trace: ReasoningTrace
    """The complete reasoning chain this report is based on.

    The trace is the authoritative source. Every claim in the
    summary must be traceable to a step in this trace.
    """

    def __post_init__(self) -> None:
        """Validate invariants on construction."""
        if not self.id or not self.id.strip():
            raise ValueError("id is required and cannot be empty")

        if not self.summary or not self.summary.strip():
            raise ValueError("summary is required and cannot be empty")

        if not isinstance(self.reasoning_trace, ReasoningTrace):
            raise TypeError(
                f"reasoning_trace must be a ReasoningTrace. "
                f"Got {type(self.reasoning_trace).__name__}."
            )

        # Normalize
        object.__setattr__(self, "id", self.id.strip())
        object.__setattr__(self, "summary", self.summary.strip())