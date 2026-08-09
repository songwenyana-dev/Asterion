"""
Reasoning Step — A single atomic claim made during Asterion's
reasoning process.

This module defines ReasoningStep, the atomic unit of reasoning
in Asterion. Each step is a single claim backed by evidence,
belonging to a reasoning stage, classified by type, and carrying
confidence.

Reasoning steps are the universal language that every engine —
Optimization, Forecasting, Discovery, Statistics, Knowledge,
and future AI capabilities — uses to express its output.

Design invariants:
    - A reasoning step represents exactly one atomic claim. If a
      statement contains multiple independently verifiable claims,
      it should be represented as multiple reasoning steps linked
      through depends_on.
    - Reasoning steps carry domain data only. Presentation concerns
      (labels, priority, icons) belong to rendering layers.

FROZEN. Do not add presentation concerns (confidence labels,
priority, rendering hints). Reasoning steps are domain objects,
not UI artifacts.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone

from .evidence import Evidence
from .reasoning_stage import ReasoningStage
from .reasoning_step_type import ReasoningStepType


@dataclass(frozen=True, slots=True)
class ReasoningStep:
    """A single evidence-backed claim made during reasoning.

    A reasoning step answers one question at one stage of the
    cognitive journey. It says: "Asterion claims X, based on
    evidence Y, with confidence Z."

    Every step has:
        id:         Unique identifier within a trace.
        stage:      Where in the reasoning process this belongs.
        type:       What kind of claim this is.
        title:      Short human-readable summary.
        message:    Full explanation of the claim.
        confidence: Numeric confidence (0.0 to 1.0).
        producer:   Which engine or component created this step.
        evidence:   Supporting evidence (may be empty).
        depends_on: IDs of steps this one builds upon.
        created_at: When this step was produced.
    """

    id: str
    """Unique identifier for this step within a ReasoningTrace.

    Used for dependency references via depends_on.
    """

    stage: ReasoningStage
    """The reasoning stage this step belongs to.

    Determines where in the cognitive journey (Understanding →
    Analysis → Reasoning → Decision → Explanation) this claim
    appears.
    """

    type: ReasoningStepType
    """The kind of claim being made.

    Observation, Inference, Hypothesis, Recommendation,
    Justification, or Warning.
    """

    title: str
    """Short human-readable summary of the claim.

    Suitable for headlines, cards, timeline entries, and
    executive summaries.

    Examples:
        "Revenue identified as a financial metric"
        "Marketing spend strongly associated with revenue growth"
        "Increase inventory by 18% before Q4"
    """

    message: str
    """Full explanation of the claim.

    Provides context and detail beyond the title. Written in
    business language understandable without engine knowledge.

    Examples:
        "Column 'Revenue' contains currency values and matches
         the finance.revenue concept with 98% confidence."
        "Across 48 monthly observations, marketing spend showed
         a strong positive association with revenue growth after
         controlling for seasonal effects."
    """

    confidence: float
    """Numeric confidence in this claim.

    Range: 0.0 to 1.0. Represents Asterion's certainty in the
    claim. Presentation layers (frontend, reports) may convert
    this to labels like 'High' or 'Very High' but those are
    rendering policies, not domain concepts.
    """

    producer: str
    """Which engine or component created this reasoning step.

    Accommodates engines, algorithms, human reviewers, and
    future services.

    Examples:
        "StatisticalEngine"
        "KnowledgeLayer"
        "OptimizationEngine"
        "ForecastingEngine"
        "HumanReviewer"
        "SimulationEngine"
    """

    evidence: tuple[Evidence, ...] = field(default_factory=tuple)
    """Supporting evidence for this claim.

    May be empty if the claim is self-evident or produced by
    a component that does not provide structured evidence.
    Evidence may be shared across multiple reasoning steps.
    """
    

    depends_on: tuple[str, ...] = ()
    """IDs of reasoning steps this one builds upon.

    Enables reasoning chains and dependency graphs. A step
    that depends on others should only be considered valid
    if its dependencies are also valid.
    """

    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    """UTC timestamp of when this step was produced."""

    def __post_init__(self) -> None:
        """Validate invariants on construction."""
        if not self.id or not self.id.strip():
            raise ValueError("id is required and cannot be empty")

        if not isinstance(self.stage, ReasoningStage):
            raise TypeError(
                f"stage must be a ReasoningStage. "
                f"Got {type(self.stage).__name__}."
            )

        if not isinstance(self.type, ReasoningStepType):
            raise TypeError(
                f"type must be a ReasoningStepType. "
                f"Got {type(self.type).__name__}."
            )

        if not self.title or not self.title.strip():
            raise ValueError("title is required and cannot be empty")

        if not self.message or not self.message.strip():
            raise ValueError("message is required and cannot be empty")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                f"confidence must be between 0.0 and 1.0. "
                f"Got {self.confidence}."
            )

        if not self.producer or not self.producer.strip():
            raise ValueError("producer is required and cannot be empty")

        # Normalize strings
        object.__setattr__(self, "id", self.id.strip())
        object.__setattr__(self, "title", self.title.strip())
        object.__setattr__(self, "message", self.message.strip())
        object.__setattr__(self, "producer", self.producer.strip())