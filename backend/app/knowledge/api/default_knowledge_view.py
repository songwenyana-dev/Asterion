"""
Default Knowledge View — Default implementation of KnowledgeView.

This module defines DefaultKnowledgeView, the production adapter
that bridges the KnowledgeView protocol to the underlying concept
and relationship stores.

It is an adapter, not a service. It delegates every query directly
to the stores without caching, validation, policy logic, inference,
or mutation.

FROZEN. Do not add caching, validation, or business logic.
"""

from ..registry.concept_store import ConceptStore
from ..relationship.registry.relationship_store import RelationshipStore
from ..relationship.model.relationship_type import RelationshipType
from .knowledge_view import KnowledgeView


class DefaultKnowledgeView(KnowledgeView):
    """Default implementation of KnowledgeView."""

    def __init__(
        self,
        concept_store: ConceptStore,
        relationship_store: RelationshipStore,
    ) -> None:
        self._concept_store = concept_store
        self._relationship_store = relationship_store

    # ------------------------------------------------------------------
    # KnowledgeView implementation
    # ------------------------------------------------------------------

    def concept_exists(self, concept_id: str) -> bool:
        """Check whether a concept exists in accepted knowledge."""
        return self._concept_store.exists(concept_id)

    def relationship_exists(
        self,
        source_id: str,
        target_id: str,
        relationship_type: RelationshipType,
    ) -> bool:
        """Check whether a relationship exists in accepted knowledge."""
        return self._relationship_store.exists(
            source_id,
            target_id,
            relationship_type,
        )