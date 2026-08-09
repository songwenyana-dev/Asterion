"""
Reasoning Stage — The major phases of Asterion's reasoning process.

This module defines ReasoningStage, the immutable vocabulary for
classifying the cognitive stages Asterion progresses through when
analyzing data and producing business decisions.

The stages represent Asterion's canonical reasoning model and,
by extension, the cognitive journey presented to users. They are
not tied to any specific engine or implementation.

Design invariants:
    - Stages describe reasoning, never implementation.
    - Stages represent the canonical reasoning model. Changes are
      expected to be extremely rare because they affect the public
      reasoning contract presented throughout the platform.
    - Engines contribute reasoning steps to stages.
    - A stage must never imply a specific algorithm.
    - Engine names must never become stages.
"""

from enum import StrEnum


class ReasoningStage(StrEnum):
    """The five phases of Asterion's reasoning process.

    These stages represent the five questions every decision-maker
    expects an intelligent system to answer:
        UNDERSTANDING:  What is this data?
        ANALYSIS:       What patterns exist?
        REASONING:      What do those patterns imply?
        DECISION:       What should we do?
        EXPLANATION:    Why should we trust this recommendation?

    Stages are timeless. They describe the cognitive progression
    from raw data to explainable decisions, regardless of which
    engines are involved or what capabilities Asterion gains.
    """

    UNDERSTANDING = "understanding"
    """Identifying what is present in the data: columns, types,
    business concepts, data quality characteristics."""

    ANALYSIS = "analysis"
    """Discovering patterns, trends, correlations, anomalies,
    and semantic relationships between business concepts."""

    REASONING = "reasoning"
    """Synthesizing observations into conclusions, hypotheses,
    opportunities, risks, and decision alternatives."""

    DECISION = "decision"
    """Selecting or proposing a preferred course of action based
    on available evidence."""

    EXPLANATION = "explanation"
    """Providing the evidence, rationale, assumptions, confidence,
    limitations, and traceability supporting a conclusion or
    recommendation."""


# ---------------------------------------------------------------------------
# Canonical ordering
# ---------------------------------------------------------------------------

CANONICAL_REASONING_FLOW: tuple[ReasoningStage, ...] = (
    ReasoningStage.UNDERSTANDING,
    ReasoningStage.ANALYSIS,
    ReasoningStage.REASONING,
    ReasoningStage.DECISION,
    ReasoningStage.EXPLANATION,
)
"""The canonical progression of reasoning stages.

Used by the Intelligence Engine, Dashboard Engine, and frontend
to render Asterion's reasoning in a consistent order. Every
consumer that needs the stage ordering should reference this
tuple rather than hardcoding the sequence.
"""