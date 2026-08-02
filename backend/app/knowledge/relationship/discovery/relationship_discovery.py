"""
Relationship Discovery — Orchestrator for the relationship discovery pipeline.

This module defines RelationshipDiscovery, the engine that runs
all relationship discovery strategies against a collection of
BusinessConcepts and produces a RelationshipDiscoveryResult.

It is an orchestrator, not a matcher. It delegates all inference
to strategies and performs only coordination: running strategies,
collecting candidates, deduplicating, and building the result.

Architectural invariants:
    - Does not mutate concepts or stores.
    - Does not accept, reject, or register relationships.
    - Applies a deterministic orchestration policy to the candidates
      produced by the supplied strategies.
    - Deduplication policy: keep highest confidence per unique
      (source_id, target_id, relationship_type).

FROZEN. Do not add acceptance logic, registration, store access,
or persistence to this class.
"""

from typing import Iterable

from ...model.business_concept import BusinessConcept
from .relationship_candidate import RelationshipCandidate
from .relationship_discovery_result import RelationshipDiscoveryResult
from .relationship_discovery_strategy import RelationshipDiscoveryStrategy
from ..model.relationship_type import RelationshipType


class RelationshipDiscovery:
    """
    Orchestrates relationship discovery across multiple strategies.

    RelationshipDiscovery is the engine that runs the relationship
    discovery pipeline. It accepts a collection of BusinessConcepts
    and a set of strategies, runs each strategy, collects their
    candidates, deduplicates, and returns a RelationshipDiscoveryResult.

    It owns no inference logic. All signal extraction is delegated
    to strategies. The orchestrator only coordinates.

    Strategies are passed explicitly, not via a registry. This
    keeps dependencies obvious and tests simple.
    """

    def __init__(
        self,
        strategies: tuple[RelationshipDiscoveryStrategy, ...],
    ) -> None:
        """Initialize the discovery engine.

        Args:
            strategies: The strategies to execute. Strategies are run
                        in the order provided.
        """
        for strategy in strategies:
            if not isinstance(strategy, RelationshipDiscoveryStrategy):
                raise TypeError(
                    f"Every strategy must implement "
                    f"RelationshipDiscoveryStrategy. "
                    f"Got {type(strategy).__name__}."
                )

        self._strategies: tuple[RelationshipDiscoveryStrategy, ...] = strategies

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def discover(
        self,
        concepts: Iterable[BusinessConcept],
    ) -> RelationshipDiscoveryResult:
        """Run relationship discovery against a collection of concepts.

        Executes every strategy in order, collects all candidates,
        deduplicates by (source_id, target_id, relationship_type)
        keeping the highest confidence, and returns a
        RelationshipDiscoveryResult.

        Args:
            concepts: The BusinessConcepts to analyze. Any iterable.
                      Materialized internally for repeated iteration
                      across multiple strategies.

        Returns:
            A RelationshipDiscoveryResult containing deduplicated
            candidates.
        """
        # Materialize once for multiple strategy iterations
        concepts_tuple = tuple(concepts)

        # --- 1. Run every strategy ----------------------------------
        all_candidates: list[RelationshipCandidate] = []

        for strategy in self._strategies:
            candidates = strategy.discover(concepts_tuple)

            if not isinstance(candidates, tuple):
                raise TypeError(
                    f"Strategy '{strategy.name}' returned "
                    f"{type(candidates).__name__}, expected tuple."
                )

            for candidate in candidates:
                if not isinstance(candidate, RelationshipCandidate):
                    raise TypeError(
                        f"Strategy '{strategy.name}' returned an item "
                        f"of type {type(candidate).__name__}; "
                        f"expected RelationshipCandidate."
                    )

            all_candidates.extend(candidates)

        # --- 2. Deduplicate -----------------------------------------
        deduplicated = self._deduplicate(tuple(all_candidates))

        # --- 3. Build result ----------------------------------------
        return RelationshipDiscoveryResult(candidates=deduplicated)

    # ------------------------------------------------------------------
    # Deduplication
    # ------------------------------------------------------------------

    @staticmethod
    def _deduplicate(
        candidates: tuple[RelationshipCandidate, ...],
    ) -> tuple[RelationshipCandidate, ...]:
        """Deduplicate candidates by (source_id, target_id, type).

        When multiple strategies produce candidates for the same
        relationship, only the candidate with the highest confidence
        is kept. If confidences are equal, the first candidate
        encountered wins.

        This is orchestration policy, not domain logic. It lives here
        because there is currently one policy and extracting it would
        create an abstraction with a single implementation.

        Deduplication preserves the order of first occurrence.
        This relies on Python 3.7+ dict insertion order.

        Args:
            candidates: Raw candidates from all strategies.

        Returns:
            Deduplicated candidates in order of first occurrence.
        """
        best: dict[
            tuple[str, str, RelationshipType],
            RelationshipCandidate,
        ] = {}

        for candidate in candidates:
            key = (
                candidate.source_id,
                candidate.target_id,
                candidate.relationship_type,
            )
            existing = best.get(key)

            if existing is None or candidate.confidence > existing.confidence:
                best[key] = candidate

        return tuple(best.values())