"""
Minimum Confidence Relationship Acceptance Policy — Accepts
relationship candidates that meet a confidence threshold and
pass basic knowledge validation.

This module defines the first concrete acceptance policy for
the promotion layer. It validates that both endpoint concepts
exist in accepted knowledge, the relationship is not a duplicate,
and the candidate's confidence meets a configurable threshold.
"""

from dataclasses import dataclass

from ...api.knowledge_view import KnowledgeView
from ...relationship.discovery.relationship_candidate import RelationshipCandidate
from ..acceptance_policy import AcceptancePolicy


@dataclass(frozen=True, slots=True)
class MinimumConfidenceRelationshipPolicy(
    AcceptancePolicy[RelationshipCandidate]
):
    """Accepts candidates meeting confidence and knowledge criteria.

    A candidate is accepted when:
        - The source concept exists in accepted knowledge.
        - The target concept exists in accepted knowledge.
        - The relationship is not already registered.
        - The candidate's confidence >= the configured threshold.

    Immutable. The threshold is fixed at construction time.
    """

    minimum_confidence: float = 0.8
    """The minimum confidence required for acceptance.

    Must be between 0.0 and 1.0. Defaults to 0.8.
    """

    def __post_init__(self) -> None:
        """Validate the threshold on construction."""
        if not isinstance(self.minimum_confidence, (int, float)):
            raise TypeError(
                f"minimum_confidence must be a real number. "
                f"Got {type(self.minimum_confidence).__name__}."
            )
        if not 0.0 <= self.minimum_confidence <= 1.0:
            raise ValueError(
                f"minimum_confidence must be between 0.0 and 1.0. "
                f"Got {self.minimum_confidence}."
            )

    # ------------------------------------------------------------------
    # AcceptancePolicy implementation
    # ------------------------------------------------------------------

    def evaluate(
        self,
        candidate: RelationshipCandidate,
        knowledge: KnowledgeView,
    ) -> bool:
        """Evaluate whether the candidate should be promoted.

        Args:
            candidate: The proposed relationship.
            knowledge: Read-only access to accepted knowledge.

        Returns:
            True if all acceptance criteria are met.
        """
        # --- Confidence threshold ------------------------------------
        if candidate.confidence < self.minimum_confidence:
            return False

        # --- Endpoint existence --------------------------------------
        if not knowledge.concept_exists(candidate.source_id):
            return False

        if not knowledge.concept_exists(candidate.target_id):
            return False

        # --- Duplicate detection -------------------------------------
        if knowledge.relationship_exists(
            candidate.source_id,
            candidate.target_id,
            candidate.relationship_type,
        ):
            return False

        return True