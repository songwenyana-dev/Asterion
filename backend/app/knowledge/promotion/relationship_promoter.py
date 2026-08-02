"""
Relationship Promoter — Promotes relationship candidates to
accepted knowledge.

This module defines RelationshipPromoter, the component that
bridges discovery and authoritative knowledge for relationships.

It is mechanical, not intelligent. It delegates acceptance
decisions to an AcceptancePolicy. It does not infer, modify,
or evaluate candidates beyond what the policy provides.

Architectural invariants:
    - Never performs inference or discovery.
    - Never modifies candidates, confidence, or evidence.
    - Never implements policy logic.
    - Provenance is materialized from the candidate, not manufactured.
    - Registration is atomic: the candidate is fully validated
      by the policy before any state is mutated.

FROZEN. Do not add inference, policy logic, or store access
beyond registration.
"""

from ..api.knowledge_view import KnowledgeView
from ..model.business_concept import Provenance
from ..relationship.model.business_relationship import BusinessRelationship
from ..relationship.discovery.relationship_candidate import RelationshipCandidate
from ..relationship.registry.relationship_store import RelationshipStore
from .acceptance_policy import AcceptancePolicy


# ---------------------------------------------------------------------------
# Materialization — candidate → accepted knowledge
# ---------------------------------------------------------------------------

def materialize_relationship(
    candidate: RelationshipCandidate,
) -> BusinessRelationship:
    """Materialize a BusinessRelationship from an accepted candidate.

    Provenance is materialized from the candidate's existing fields.
    The candidate already carries source, evidence, and confidence.
    """
    return BusinessRelationship(
        source_id=candidate.source_id,
        target_id=candidate.target_id,
        relationship_type=candidate.relationship_type,
        provenance=Provenance(
            source=candidate.strategy_name,
            evidence=candidate.evidence,
            confidence=candidate.confidence,
        ),
    )


# ---------------------------------------------------------------------------
# RelationshipPromoter
# ---------------------------------------------------------------------------

class RelationshipPromoter:
    """
    Promotes relationship candidates to accepted knowledge.

    RelationshipPromoter sits at the boundary between discovery
    and authoritative knowledge. It receives a candidate, asks
    the acceptance policy whether to proceed, materializes a
    BusinessRelationship, and registers it in the store.

    It owns no decision logic. All acceptance criteria live in
    the policy. The promoter is purely mechanical.
    """

    def __init__(
        self,
        policy: AcceptancePolicy[RelationshipCandidate],
        knowledge: KnowledgeView,
        store: RelationshipStore,
    ) -> None:
        """Initialize the promoter.

        Args:
            policy: The acceptance policy that decides whether a
                    candidate should be promoted.
            knowledge: Read-only access to accepted knowledge for
                       the policy to evaluate against.
            store: The registry where accepted relationships are stored.
        """
        if not isinstance(policy, AcceptancePolicy):
            raise TypeError(
                f"policy must implement AcceptancePolicy. "
                f"Got {type(policy).__name__}."
            )
        if not isinstance(knowledge, KnowledgeView):
            raise TypeError(
                f"knowledge must implement KnowledgeView. "
                f"Got {type(knowledge).__name__}."
            )
        if not isinstance(store, RelationshipStore):
            raise TypeError(
                f"store must be a RelationshipStore. "
                f"Got {type(store).__name__}."
            )

        self._policy: AcceptancePolicy[RelationshipCandidate] = policy
        self._knowledge: KnowledgeView = knowledge
        self._store: RelationshipStore = store

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def promote(
        self,
        candidate: RelationshipCandidate,
    ) -> BusinessRelationship | None:
        """Promote a candidate to accepted knowledge.

        Asks the acceptance policy whether the candidate should be
        promoted. If rejected, returns None. If accepted, materializes
        a BusinessRelationship, registers it in the store, and
        returns the accepted relationship.

        Args:
            candidate: The proposed relationship to promote.

        Returns:
            The registered BusinessRelationship if promoted.
            None if the policy rejected the candidate.
        """
        if not isinstance(candidate, RelationshipCandidate):
            raise TypeError(
                f"candidate must be a RelationshipCandidate. "
                f"Got {type(candidate).__name__}."
            )

        # --- 1. Evaluate policy -------------------------------------
        accepted = self._policy.evaluate(candidate, self._knowledge)

        if not isinstance(accepted, bool):
            raise TypeError(
                f"Policy returned {type(accepted).__name__}; "
                f"expected bool."
            )

        if not accepted:
            return None

        # --- 2. Materialize accepted relationship -------------------
        relationship = materialize_relationship(candidate)

        # --- 3. Register --------------------------------------------
        self._store.register(relationship)

        return relationship