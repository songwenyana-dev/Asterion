"""
Reasoning Chain — A chain of evidence leading to a conclusion.

A ReasoningChain represents a structured argument: observation leads
to evidence, which leads to interpretation, which leads to implication,
which leads to a recommendation.

Design constraints:
    - Pure value object. No behavior beyond validation.
    - Immutable after construction.
    - Steps must be ordered logically. Each step should reference
      the previous step's evidence or conclusion.
    - Confidence is explicit and never exceeds what the evidence
      supports.
"""

from dataclasses import dataclass, field
from typing import Sequence

from .evidence import Evidence


@dataclass(frozen=True, slots=True)
class ReasoningChain:
    """
    A structured chain of reasoning from observation to recommendation.

    Attributes:
        observation: What was observed in the data or analysis.
        evidence: Evidence supporting the observation.
        interpretation: What the evidence means.
        implication: What the interpretation implies for the business.
        recommendation: What should be done about it.
        confidence: Overall confidence in the chain.
            Range: 0.0 to 1.0.
        is_causal: Whether the chain claims causality.
            If False, the chain only claims correlation or association.
        limitations: Known limitations of this reasoning.
    """

    observation: str
    evidence: Sequence[Evidence]
    interpretation: str
    implication: str
    recommendation: str
    confidence: float = 0.0
    is_causal: bool = False
    limitations: Sequence[str] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not self.observation or not self.observation.strip():
            raise ValueError("observation is required and cannot be empty")
        if not self.evidence:
            raise ValueError("evidence is required and cannot be empty")
        if not self.interpretation or not self.interpretation.strip():
            raise ValueError("interpretation is required and cannot be empty")
        if not self.implication or not self.implication.strip():
            raise ValueError("implication is required and cannot be empty")
        if not self.recommendation or not self.recommendation.strip():
            raise ValueError("recommendation is required and cannot be empty")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                f"confidence must be between 0.0 and 1.0. Got {self.confidence}"
            )
        if self.is_causal and not any(
            e.evidence_type in (
                # These types can potentially support causal claims
            )
            for e in self.evidence
        ):
            pass
