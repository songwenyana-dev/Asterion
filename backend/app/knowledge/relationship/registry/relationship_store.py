"""
Relationship Store — Authoritative registry of accepted relationships.

This module defines RelationshipStore, the single source of truth
for accepted BusinessRelationships in the Knowledge Layer.

It is a registry, not a discovery engine. It stores accepted
relationships and provides indexed lookup. It does not propose,
deduplicate, accept, reject, or infer relationships.

Design invariants:
    - Stores only accepted BusinessRelationship instances.
    - Never stores RelationshipCandidates (those are proposals).
    - Every relationship is unique by (source_id, target_id, type).
    - No mutation beyond registration.
    - No discovery, no inference, no persistence.

FROZEN. Do not add discovery logic, acceptance policies, confidence
scoring, or persistence without architectural review.
"""

from ..model.business_relationship import BusinessRelationship
from ..model.relationship_type import RelationshipType


class RelationshipStore:
    """
    Authoritative registry of accepted BusinessRelationships.

    Responsibilities:
        - Store accepted relationships.
        - Enforce uniqueness by (source_id, target_id, type).
        - Provide indexed lookup by source, target, or pair.

    Non-responsibilities:
        - Discovery, proposal, acceptance decisions.
        - Deduplication of candidates.
        - Confidence scoring.
        - Persistence.

    Lookup characteristics:
        - outgoing(): indexed by source, returns all matches.
        - incoming(): indexed by target, returns all matches.
        - between(): scans outgoing edges of the source concept.
        - exists(): O(1) by primary key.

    No ordering guarantees are made. The order of results may vary
    and should not be relied upon.
    """

    def __init__(self) -> None:
        # Primary storage: (source_id, target_id, type) → relationship
        self._relationships: dict[
            tuple[str, str, RelationshipType], BusinessRelationship
        ] = {}

        # Index: source_id → set of (target_id, type) keys
        self._by_source: dict[str, set[tuple[str, RelationshipType]]] = {}

        # Index: target_id → set of (source_id, type) keys
        self._by_target: dict[str, set[tuple[str, RelationshipType]]] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def register(self, relationship: BusinessRelationship) -> None:
        """Register an accepted relationship.

        Registration is atomic: validation and uniqueness checks
        complete before any state is mutated.

        Raises:
            TypeError: If relationship is not a BusinessRelationship.
            ValueError: If an identical relationship already exists.
        """
        if not isinstance(relationship, BusinessRelationship):
            raise TypeError(
                f"relationship must be a BusinessRelationship. "
                f"Got {type(relationship).__name__}."
            )

        key = (
            relationship.source_id,
            relationship.target_id,
            relationship.relationship_type,
        )

        if key in self._relationships:
            raise ValueError(
                f"A relationship already exists: "
                f"{relationship.source_id} "
                f"{relationship.relationship_type.value} "
                f"{relationship.target_id}"
            )

        # --- commit -------------------------------------------------
        self._relationships[key] = relationship

        # Update source index
        if relationship.source_id not in self._by_source:
            self._by_source[relationship.source_id] = set()
        self._by_source[relationship.source_id].add(
            (relationship.target_id, relationship.relationship_type)
        )

        # Update target index
        if relationship.target_id not in self._by_target:
            self._by_target[relationship.target_id] = set()
        self._by_target[relationship.target_id].add(
            (relationship.source_id, relationship.relationship_type)
        )

    def outgoing(
        self,
        source_id: str,
    ) -> tuple[BusinessRelationship, ...]:
        """Return all relationships where the given concept is the source.

        Returns all matching relationships. No ordering is guaranteed.
        Returns an empty tuple if the concept has no outgoing relationships.
        """
        keys = self._by_source.get(source_id, set())
        return tuple(
            self._relationships[(source_id, target_id, rel_type)]
            for target_id, rel_type in keys
        )

    def incoming(
        self,
        target_id: str,
    ) -> tuple[BusinessRelationship, ...]:
        """Return all relationships where the given concept is the target.

        Returns all matching relationships. No ordering is guaranteed.
        Returns an empty tuple if the concept has no incoming relationships.
        """
        keys = self._by_target.get(target_id, set())
        return tuple(
            self._relationships[(source_id, target_id, rel_type)]
            for source_id, rel_type in keys
        )

    def between(
        self,
        source_id: str,
        target_id: str,
    ) -> tuple[BusinessRelationship, ...]:
        """Return all relationships between two specific concepts.

        Returns all matching relationships of any type. No ordering
        is guaranteed. Returns an empty tuple if no relationships exist.
        """
        results: list[BusinessRelationship] = []

        outgoing_keys = self._by_source.get(source_id, set())
        for tid, rel_type in outgoing_keys:
            if tid == target_id:
                results.append(
                    self._relationships[(source_id, target_id, rel_type)]
                )

        return tuple(results)

    def exists(
        self,
        source_id: str,
        target_id: str,
        relationship_type: RelationshipType,
    ) -> bool:
        """Check whether a specific relationship is registered."""
        key = (source_id, target_id, relationship_type)
        return key in self._relationships

    def all(self) -> tuple[BusinessRelationship, ...]:
        """Return all registered relationships. No ordering guaranteed."""
        return tuple(self._relationships.values())

    def count(self) -> int:
        """Return the number of registered relationships."""
        return len(self._relationships)