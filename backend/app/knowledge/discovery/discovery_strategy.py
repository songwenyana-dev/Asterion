# =============================================================================
# ARCHITECTURAL DECISION
#
# This file defines the contract that every discovery strategy must
# satisfy.
#
# It is considered FROZEN.
#
# DiscoveryStrategy is a Protocol, not an ABC. Strategies are defined
# by what they can do, not by what they inherit from. Any object that
# implements `name` and `discover()` is a valid strategy.
#
# Do not add priority, enabled/disabled flags, weights, configuration,
# initialization, shutdown, version, logger, or any other orchestration
# concern to this protocol. Those belong to the discovery engine or
# dependency injection layer.
# =============================================================================

"""
Discovery Strategy — Protocol for business concept discovery strategies.

This module defines DiscoveryStrategy, the Protocol that every
discovery strategy must satisfy.

A strategy is a pure function: given a DatasetProfile and a
ConceptStore, it returns candidate matches. It must not mutate
the store, register concepts, or produce side effects.

This is the first behavioral abstraction in the knowledge package.
All previous files defined pure value objects. This file defines
a contract for behavior.
"""

from typing import Protocol, runtime_checkable

from ..profiling.dataset_profile import DatasetProfile
from ..registry.concept_store import ConceptStore
from .concept_candidate import ConceptCandidate


@runtime_checkable
class DiscoveryStrategy(Protocol):
    """
    Protocol for a business concept discovery strategy.

    A DiscoveryStrategy examines a dataset profile and proposes
    which known BusinessConcepts its columns represent.

    It is a Protocol, not an abstract base class. Any object that
    implements `name` and `discover()` is a valid strategy. No
    inheritance required.

    Architectural invariants:
        - Strategies must treat ConceptStore as read-only. They may
          look up concepts but must never register, modify, or delete.
        - Strategies must not mutate the DatasetProfile.
        - Strategies must be side-effect-free. They return candidates;
          they do not change external state.
        - Concept creation belongs to the bootstrap layer. Discovery
          only identifies existing concepts.
        - Strategies should produce deterministic output for the same
          DatasetProfile and ConceptStore. Given identical inputs, a
          strategy should return the same candidate sequence. This
          enables reproducible pipelines, testable behavior, and
          future caching.
    """

    @property
    def name(self) -> str:
        """Human-readable strategy name.

        Used for provenance in ConceptCandidate.strategy_name and
        for recording which strategies ran in DiscoveryResult.

        Example: "ColumnNameMatcher", "DataTypeMatcher"
        """
        ...

    def discover(
        self,
        profile: DatasetProfile,
        store: ConceptStore,
    ) -> tuple[ConceptCandidate, ...]:
        """Propose candidate matches for columns in the dataset profile.

        Given a dataset profile and a concept store, examine each
        column and return zero or more ConceptCandidates representing
        proposed matches to known BusinessConcepts.

        Args:
            profile: The statistical profile of the dataset to analyze.
            store: The concept registry to query for known concepts.
                   Treated as read-only. Must not be mutated.

        Returns:
            A tuple of ConceptCandidate instances. May be empty if
            no matches were found. May contain multiple candidates
            for the same column if multiple concepts are plausible.
        """
        ...