"""
Business Concept Discovery — Orchestrator for the discovery pipeline.

This module defines BusinessConceptDiscovery, the engine that runs
all registered discovery strategies against a dataset profile and
produces a DiscoveryResult.

It is an orchestrator, not a matcher. It delegates matching logic
to strategies and deduplication policy to CandidateResolver. The
orchestrator only coordinates: run strategies, collect candidates,
resolve duplicates, build result.

Architectural invariants:
    - Treats ConceptStore as read-only.
    - Never normalizes names, resolves concepts, or matches aliases.
    - Never registers concepts.
    - Never modifies strategies.
    - Deterministic output for the same inputs.

FROZEN. The discovery foundation is complete. New capability should
come from adding strategies, not modifying the orchestrator.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..registry.concept_store import ConceptStore
from .candidate_resolver import CandidateResolver
from .concept_candidate import ConceptCandidate
from .discovery_result import DiscoveryResult
from .strategy_registry import StrategyRegistry

if TYPE_CHECKING:
    from ..profiling.dataset_profile import DatasetProfile


class BusinessConceptDiscovery:
    """
    Orchestrates business concept discovery across multiple strategies.

    BusinessConceptDiscovery is the engine that runs the discovery
    pipeline. It accepts a dataset profile, runs every registered
    strategy against it, collects their candidates, resolves
    duplicates via the injected policy, and returns a DiscoveryResult.

    It owns no matching logic and no resolution policy. All signal
    extraction is delegated to strategies. All deduplication policy
    is delegated to CandidateResolver. The orchestrator only
    coordinates the pipeline.

    Constructor dependencies are explicit:
        - store: where to look up known concepts (read-only)
        - strategies: which strategies to run (in insertion order)
        - resolver: how to deduplicate candidates (policy)
    """

    def __init__(
        self,
        store: ConceptStore,
        strategies: StrategyRegistry,
        resolver: CandidateResolver,
    ) -> None:
        """Initialize the discovery engine.

        Args:
            store: The concept registry. Treated as read-only during
                   discovery.
            strategies: The registry of strategies to execute.
            resolver: The deduplication policy.
        """
        if not isinstance(store, ConceptStore):
            raise TypeError(
                f"store must be a ConceptStore. "
                f"Got {type(store).__name__}."
            )
        if not isinstance(strategies, StrategyRegistry):
            raise TypeError(
                f"strategies must be a StrategyRegistry. "
                f"Got {type(strategies).__name__}."
            )
        if not isinstance(resolver, CandidateResolver):
            raise TypeError(
                f"resolver must be a CandidateResolver. "
                f"Got {type(resolver).__name__}."
            )

        self._store: ConceptStore = store
        self._strategies: StrategyRegistry = strategies
        self._resolver: CandidateResolver = resolver

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def discover(self, profile: DatasetProfile) -> DiscoveryResult:
        """Run discovery against a dataset profile.

        Executes every registered strategy in insertion order,
        collects all candidates, resolves duplicates via the
        injected policy, and returns a DiscoveryResult.

        Args:
            profile: The dataset profile to analyze. Must have a
                     `columns` attribute. Duck-typed.

        Returns:
            A DiscoveryResult containing resolved candidates and
            the names of strategies that were executed.
        """
        # --- 1. Run every strategy ----------------------------------
        all_candidates: list[ConceptCandidate] = []

        for strategy in self._strategies.all():
            candidates = strategy.discover(profile, self._store)

            if not isinstance(candidates, tuple):
                raise TypeError(
                    f"Strategy '{strategy.name}' returned "
                    f"{type(candidates).__name__}, expected tuple."
                )

            for candidate in candidates:
                if not isinstance(candidate, ConceptCandidate):
                    raise TypeError(
                        f"Strategy '{strategy.name}' returned an item "
                        f"of type {type(candidate).__name__}; "
                        f"expected ConceptCandidate."
                    )

            all_candidates.extend(candidates)

        # --- 2. Resolve duplicates ----------------------------------
        resolved = self._resolver.resolve(tuple(all_candidates))

        # --- 3. Build result ----------------------------------------
        return DiscoveryResult(
            candidates=resolved,
            strategies_run=self._strategies.names,
        )