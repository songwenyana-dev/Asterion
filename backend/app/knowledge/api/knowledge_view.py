"""
Knowledge View — Read-only boundary of the Knowledge Layer.

This module defines KnowledgeView, the Protocol that defines the
stable read capabilities exposed by the Knowledge Layer. Consumers
depend on this protocol rather than on registry implementations.

It is a capability-oriented interface, not a store-oriented one.
Methods are added only when a demonstrated consumer need cannot
be satisfied by existing capabilities.

FROZEN. Add new methods only when a concrete consumer requires
them. Do not add speculative lookups or navigation methods without
a demonstrated use case.
"""

from typing import Protocol, runtime_checkable

from ..relationship.model.relationship_type import RelationshipType


@runtime_checkable
class KnowledgeView(Protocol):
    """
    Read-only access to the Knowledge Layer's accepted state.

    KnowledgeView is the stable read boundary of the Knowledge Layer.
    It defines what consumers are allowed to ask of authoritative
    knowledge without depending on how knowledge is stored, indexed,
    or persisted.

    It is not a store. It is not owned by any single consumer.
    """

    def concept_exists(self, concept_id: str) -> bool:
        """Check whether a concept exists in accepted knowledge.

        Args:
            concept_id: The stable concept ID (e.g., "finance.revenue").

        Returns:
            True if the concept exists in accepted knowledge.
        """
        ...

    def relationship_exists(
        self,
        source_id: str,
        target_id: str,
        relationship_type: RelationshipType,
    ) -> bool:
        """Check whether a relationship exists in accepted knowledge.

        Args:
            source_id: The source concept ID.
            target_id: The target concept ID.
            relationship_type: The type of relationship.

        Returns:
            True if the relationship exists in accepted knowledge.
        """
        ...