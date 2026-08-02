"""
Acceptance Policy — Promotion abstraction for evaluating whether
a candidate should become accepted knowledge.

This module defines AcceptancePolicy, the single promotion
abstraction for the Knowledge Layer. Promoters depend on this
protocol to decide whether a candidate should be promoted.

The protocol is generic over the candidate type. All policies
read from the same KnowledgeView, the stable read boundary of
the Knowledge Layer.

FROZEN. Do not add additional methods, richer return types, or
alternative knowledge abstractions without architectural review.
"""

from typing import Protocol, TypeVar, runtime_checkable

from ..api.knowledge_view import KnowledgeView

CandidateT = TypeVar("CandidateT", contravariant=True)


@runtime_checkable
class AcceptancePolicy(Protocol[CandidateT]):
    """Evaluates whether a candidate should be promoted.

    A policy receives a candidate and read-only access to accepted
    knowledge. Returns True if the candidate should be promoted to
    accepted knowledge; otherwise returns False.

    The protocol is generic over the candidate type. Policies
    receive the candidate they are designed to evaluate and query
    accepted knowledge through KnowledgeView.

    Policies must not mutate accepted knowledge or external state.
    For the same candidate and knowledge state, they should produce
    the same decision.
    """

    def evaluate(
        self,
        candidate: CandidateT,
        knowledge: KnowledgeView,
    ) -> bool:
        """Evaluate whether the candidate should be promoted.

        Args:
            candidate: The proposed knowledge to evaluate.
            knowledge: Read-only access to accepted knowledge.

        Returns:
            True if the candidate should be promoted to accepted
            knowledge. False otherwise.
        """
        ...