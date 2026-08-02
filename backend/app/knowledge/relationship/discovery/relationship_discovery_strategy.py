"""
Relationship Discovery Strategy — Protocol for relationship discovery.

This module defines RelationshipDiscoveryStrategy, the Protocol
that every relationship discovery strategy must satisfy.

A strategy is a read-only component. Given a collection of
BusinessConcepts, it proposes relationships without mutating
concepts or external state.

Architectural invariants:
    - Strategies receive concepts, not a store. They depend on
      domain objects, not infrastructure.
    - Strategies must not rely on or mutate shared state.
    - Strategies propose; they do not accept, reject, or register.
    - Strategies are side-effect-free with respect to their inputs.

FROZEN. Do not add store access, concept discovery, thresholds,
or configuration to this protocol.
"""

from typing import Iterable, Protocol, runtime_checkable

from ...model.business_concept import BusinessConcept
from .relationship_candidate import RelationshipCandidate


@runtime_checkable
class RelationshipDiscoveryStrategy(Protocol):
    """
    Protocol for a relationship discovery strategy.

    A RelationshipDiscoveryStrategy examines a collection of
    BusinessConcepts and proposes relationships between them.

    It is a Protocol, not an abstract base class. Any object that
    implements `name` and `discover()` is a valid strategy. No
    inheritance required.

    Strategies receive concepts directly, not a ConceptStore.
    This keeps them independent of storage infrastructure and
    focused purely on relationship inference.
    """

    @property
    def name(self) -> str:
        """Human-readable strategy name.

        Used for provenance in RelationshipCandidate.strategy_name.

        Example: "ForeignKeyMatcher", "NamePatternMatcher"
        """
        ...

    def discover(
        self,
        concepts: Iterable[BusinessConcept],
    ) -> tuple[RelationshipCandidate, ...]:
        """Propose relationships among the given concepts.

        Examines the provided concepts and returns zero or more
        RelationshipCandidates representing proposed relationships.

        Args:
            concepts: The BusinessConcepts to analyze. May be any
                      iterable. Strategies should not assume indexing
                      or random access unless they document that
                      requirement.

        Returns:
            A tuple of RelationshipCandidate instances. May be empty
            if no relationships are discovered.
        """
        ...