"""
Architectural Invariants: Relationship Promotion Pipeline

This module validates the Knowledge Layer's promotion architecture
through five independent integration tests. Each test proves one
invariant using only production components.

Invariants verified:
    1. A valid discovered relationship can become accepted knowledge.
    2. A candidate below the confidence threshold is rejected.
    3. A candidate with a missing source concept is rejected.
    4. A candidate with a missing target concept is rejected.
    5. A duplicate relationship is prevented from double registration.

Note: Concepts are registered directly into ConceptStore rather than
through the full bootstrap subsystem (which depends on the business
concepts catalog, still being refined).
"""

from app.knowledge.model.business_concept import BusinessConcept, Provenance, SemanticType
from app.knowledge.registry.concept_store import ConceptStore
from app.knowledge.relationship.model.relationship_type import RelationshipType
from app.knowledge.relationship.discovery.relationship_candidate import RelationshipCandidate
from app.knowledge.relationship.discovery.relationship_discovery import RelationshipDiscovery
from app.knowledge.relationship.discovery.relationship_discovery_strategy import (
    RelationshipDiscoveryStrategy,
)
from app.knowledge.relationship.registry.relationship_store import RelationshipStore
from app.knowledge.api.default_knowledge_view import DefaultKnowledgeView
from app.knowledge.promotion.policies.minimum_confidence_relationship_policy import (
    MinimumConfidenceRelationshipPolicy,
)
from app.knowledge.promotion.relationship_promoter import RelationshipPromoter


# ---------------------------------------------------------------------------
# Deterministic Discovery Strategy (test-only)
# ---------------------------------------------------------------------------

class DeterministicRelationshipStrategy(RelationshipDiscoveryStrategy):
    """Returns a fixed candidate for known concept pairs."""

    @property
    def name(self) -> str:
        return "DeterministicRelationshipStrategy"

    def discover(
        self,
        concepts: tuple[BusinessConcept, ...],
    ) -> tuple[RelationshipCandidate, ...]:
        concept_ids = {c.id for c in concepts}

        if "finance.profit" in concept_ids and "finance.revenue" in concept_ids:
            return (
                RelationshipCandidate(
                    source_id="finance.profit",
                    target_id="finance.revenue",
                    relationship_type=RelationshipType.DERIVED_FROM,
                    confidence=1.0,
                    strategy_name=self.name,
                    evidence={"method": "deterministic_test"},
                ),
            )

        return ()


# ===========================================================================
# Test 1 — Happy Path
# ===========================================================================

def test_discovered_relationship_can_become_accepted_knowledge() -> None:
    """Invariant: A valid discovered relationship can be promoted into
    authoritative knowledge and retrieved through KnowledgeView."""

    # -- Arrange -----------------------------------------------------------

    revenue = BusinessConcept(
        id="finance.revenue",
        name="Revenue",
        description="Total income from business operations.",
        semantic_type=SemanticType.METRIC,
        provenance=Provenance(
            source="test",
            evidence={"method": "test_bootstrap"},
            confidence=1.0,
        ),
    )

    profit = BusinessConcept(
        id="finance.profit",
        name="Profit",
        description="Net earnings after expenses.",
        semantic_type=SemanticType.METRIC,
        provenance=Provenance(
            source="test",
            evidence={"method": "test_bootstrap"},
            confidence=1.0,
        ),
    )

    concept_store = ConceptStore()
    concept_store.register(revenue)
    concept_store.register(profit)

    relationship_store = RelationshipStore()
    knowledge_view = DefaultKnowledgeView(concept_store, relationship_store)
    policy = MinimumConfidenceRelationshipPolicy(minimum_confidence=0.8)
    promoter = RelationshipPromoter(policy, knowledge_view, relationship_store)

    strategy = DeterministicRelationshipStrategy()
    discovery = RelationshipDiscovery(strategies=(strategy,))

    # -- Act ---------------------------------------------------------------

    result = discovery.discover(concepts=(revenue, profit))

    promoted = None
    for candidate in result.candidates:
        promoted = promoter.promote(candidate)
        if promoted is not None:
            break

    # -- Assert ------------------------------------------------------------

    assert promoted is not None, (
        "Expected the relationship to be promoted, but promoter returned None"
    )

    assert knowledge_view.relationship_exists(
        source_id="finance.profit",
        target_id="finance.revenue",
        relationship_type=RelationshipType.DERIVED_FROM,
    ), (
        "KnowledgeView must expose the promoted relationship through "
        "the public read boundary"
    )

    assert relationship_store.count() == 1, (
        f"Expected exactly 1 relationship in the store, got {relationship_store.count()}"
    )


# ===========================================================================
# Test 2 — Low Confidence Rejection
# ===========================================================================

def test_rejects_candidate_below_confidence_threshold() -> None:
    """Invariant: A candidate with confidence below the policy threshold
    is rejected and never enters the store."""

    # -- Arrange -----------------------------------------------------------
    revenue = BusinessConcept(
        id="finance.revenue",
        name="Revenue",
        description="Total income from business operations.",
        semantic_type=SemanticType.METRIC,
        provenance=Provenance(
            source="test",
            evidence={"method": "test_bootstrap"},
            confidence=1.0,
        ),
    )

    profit = BusinessConcept(
        id="finance.profit",
        name="Profit",
        description="Net earnings after expenses.",
        semantic_type=SemanticType.METRIC,
        provenance=Provenance(
            source="test",
            evidence={"method": "test_bootstrap"},
            confidence=1.0,
        ),
    )

    concept_store = ConceptStore()
    concept_store.register(revenue)
    concept_store.register(profit)

    relationship_store = RelationshipStore()
    knowledge_view = DefaultKnowledgeView(concept_store, relationship_store)

    # Threshold is 0.8; candidate confidence is 0.5
    policy = MinimumConfidenceRelationshipPolicy(minimum_confidence=0.8)
    promoter = RelationshipPromoter(policy, knowledge_view, relationship_store)

    candidate = RelationshipCandidate(
        source_id="finance.profit",
        target_id="finance.revenue",
        relationship_type=RelationshipType.DERIVED_FROM,
        confidence=0.5,  # Below threshold
        strategy_name="DeterministicRelationshipStrategy",
        evidence={"method": "deterministic_test"},
    )

    # -- Act ---------------------------------------------------------------
    promoted = promoter.promote(candidate)

    # -- Assert ------------------------------------------------------------
    assert promoted is None, (
        "Expected low-confidence candidate to be rejected"
    )

    assert relationship_store.count() == 0, (
        "Store must remain empty when candidate is rejected"
    )

    assert not knowledge_view.relationship_exists(
        source_id="finance.profit",
        target_id="finance.revenue",
        relationship_type=RelationshipType.DERIVED_FROM,
    ), "KnowledgeView must not expose a rejected relationship"


# ===========================================================================
# Test 3 — Missing Source Concept
# ===========================================================================

def test_rejects_candidate_with_missing_source_concept() -> None:
    """Invariant: A candidate whose source concept is not in accepted
    knowledge is rejected."""

    # -- Arrange -----------------------------------------------------------
    # Only register the target, not the source
    revenue = BusinessConcept(
        id="finance.revenue",
        name="Revenue",
        description="Total income from business operations.",
        semantic_type=SemanticType.METRIC,
        provenance=Provenance(
            source="test",
            evidence={"method": "test_bootstrap"},
            confidence=1.0,
        ),
    )

    concept_store = ConceptStore()
    concept_store.register(revenue)
    # finance.profit is NOT registered

    relationship_store = RelationshipStore()
    knowledge_view = DefaultKnowledgeView(concept_store, relationship_store)
    policy = MinimumConfidenceRelationshipPolicy(minimum_confidence=0.8)
    promoter = RelationshipPromoter(policy, knowledge_view, relationship_store)

    candidate = RelationshipCandidate(
        source_id="finance.profit",  # Not in store
        target_id="finance.revenue",
        relationship_type=RelationshipType.DERIVED_FROM,
        confidence=1.0,
        strategy_name="DeterministicRelationshipStrategy",
        evidence={"method": "deterministic_test"},
    )

    # -- Act ---------------------------------------------------------------
    promoted = promoter.promote(candidate)

    # -- Assert ------------------------------------------------------------
    assert promoted is None, (
        "Expected candidate with missing source to be rejected"
    )

    assert relationship_store.count() == 0


# ===========================================================================
# Test 4 — Missing Target Concept
# ===========================================================================

def test_rejects_candidate_with_missing_target_concept() -> None:
    """Invariant: A candidate whose target concept is not in accepted
    knowledge is rejected."""

    # -- Arrange -----------------------------------------------------------
    # Only register the source, not the target
    profit = BusinessConcept(
        id="finance.profit",
        name="Profit",
        description="Net earnings after expenses.",
        semantic_type=SemanticType.METRIC,
        provenance=Provenance(
            source="test",
            evidence={"method": "test_bootstrap"},
            confidence=1.0,
        ),
    )

    concept_store = ConceptStore()
    concept_store.register(profit)
    # finance.revenue is NOT registered

    relationship_store = RelationshipStore()
    knowledge_view = DefaultKnowledgeView(concept_store, relationship_store)
    policy = MinimumConfidenceRelationshipPolicy(minimum_confidence=0.8)
    promoter = RelationshipPromoter(policy, knowledge_view, relationship_store)

    candidate = RelationshipCandidate(
        source_id="finance.profit",
        target_id="finance.revenue",  # Not in store
        relationship_type=RelationshipType.DERIVED_FROM,
        confidence=1.0,
        strategy_name="DeterministicRelationshipStrategy",
        evidence={"method": "deterministic_test"},
    )

    # -- Act ---------------------------------------------------------------
    promoted = promoter.promote(candidate)

    # -- Assert ------------------------------------------------------------
    assert promoted is None, (
        "Expected candidate with missing target to be rejected"
    )

    assert relationship_store.count() == 0


# ===========================================================================
# Test 5 — Duplicate Rejection
# ===========================================================================

def test_rejects_duplicate_relationship() -> None:
    """Invariant: A relationship already present in accepted knowledge
    is rejected by the promotion policy and is not promoted again."""

    # -- Arrange -----------------------------------------------------------
    revenue = BusinessConcept(
        id="finance.revenue",
        name="Revenue",
        description="Total income from business operations.",
        semantic_type=SemanticType.METRIC,
        provenance=Provenance(
            source="test",
            evidence={"method": "test_bootstrap"},
            confidence=1.0,
        ),
    )

    profit = BusinessConcept(
        id="finance.profit",
        name="Profit",
        description="Net earnings after expenses.",
        semantic_type=SemanticType.METRIC,
        provenance=Provenance(
            source="test",
            evidence={"method": "test_bootstrap"},
            confidence=1.0,
        ),
    )

    concept_store = ConceptStore()
    concept_store.register(revenue)
    concept_store.register(profit)

    relationship_store = RelationshipStore()
    knowledge_view = DefaultKnowledgeView(concept_store, relationship_store)
    policy = MinimumConfidenceRelationshipPolicy(minimum_confidence=0.8)
    promoter = RelationshipPromoter(policy, knowledge_view, relationship_store)

    candidate = RelationshipCandidate(
        source_id="finance.profit",
        target_id="finance.revenue",
        relationship_type=RelationshipType.DERIVED_FROM,
        confidence=1.0,
        strategy_name="DeterministicRelationshipStrategy",
        evidence={"method": "deterministic_test"},
    )

    # First promotion — should succeed
    first = promoter.promote(candidate)
    assert first is not None, "First promotion should succeed"
    assert relationship_store.count() == 1

    # -- Act ---------------------------------------------------------------
    # Second promotion of identical candidate — rejected by the policy.
    # MinimumConfidenceRelationshipPolicy checks KnowledgeView for
    # existing relationships and returns False before reaching the store.
    second = promoter.promote(candidate)

    # -- Assert ------------------------------------------------------------
    assert second is None, (
        "Expected duplicate promotion to be rejected by the policy"
    )

    assert relationship_store.count() == 1, (
        f"Store must still contain exactly 1 relationship after duplicate "
        f"attempt, got {relationship_store.count()}"
    )