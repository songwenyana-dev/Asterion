"""
Bootstrapper — Assembles the Knowledge Layer subsystem.

This module defines Bootstrapper, the assembly point that wires
together all frozen components into a ready-to-use discovery engine.

It is an assembler, not an orchestrator. It does not define concepts,
execute discovery, validate datasets, or contain business logic.
It only wires dependencies together.

Architectural invariants:
    - The bootstrapper owns no business logic.
    - The bootstrapper depends on abstractions (ConceptLoader protocol,
      DiscoveryStrategy protocol), not concrete implementations.
    - Every component it creates is already frozen elsewhere.
    - The bootstrapper is the only place where the subsystem is
      assembled. Change the bootstrapper to change the wiring;
      don't scatter assembly across the codebase.

FROZEN. Do not add business logic, discovery execution, concept
definition, or configuration parsing to this class.
"""

from ..discovery.business_concept_discovery import BusinessConceptDiscovery
from ..discovery.candidate_resolver import CandidateResolver
from ..discovery.discovery_strategy import DiscoveryStrategy
from ..discovery.strategy_registry import StrategyRegistry
from ..model.business_concept import BusinessConcept
from ..registry.concept_store import ConceptStore
from .loaders.concept_loader import ConceptLoader


class Bootstrapper:
    """
    Assembles the Knowledge Layer into a ready-to-use discovery engine.

    The bootstrapper is the single assembly point for the entire
    knowledge subsystem. It takes a concept loader and discovery
    strategies, wires them together with the frozen components
    (ConceptStore, StrategyRegistry, CandidateResolver), and returns
    a configured BusinessConceptDiscovery engine.

    Usage:
        loader = StaticLoader()
        strategies = (ColumnNameMatcher(),)

        bootstrapper = Bootstrapper(loader, strategies)
        discovery = bootstrapper.bootstrap()

        result = discovery.discover(profile)
    """

    def __init__(
        self,
        loader: ConceptLoader,
        strategies: tuple[DiscoveryStrategy, ...],
    ) -> None:
        """Initialize the bootstrapper.

        Args:
            loader: The concept loader that produces BusinessConcepts.
                    Must implement ConceptLoader protocol.
            strategies: The discovery strategies to register. Each must
                        implement DiscoveryStrategy protocol. Strategies
                        are registered in the order provided, which
                        determines execution order during discovery.
        """
        if not isinstance(loader, ConceptLoader):
            raise TypeError(
                f"loader must implement ConceptLoader. "
                f"Got {type(loader).__name__}."
            )

        for strategy in strategies:
            if not isinstance(strategy, DiscoveryStrategy):
                raise TypeError(
                    f"Every strategy must implement DiscoveryStrategy. "
                    f"Got {type(strategy).__name__}."
                )

        self._loader: ConceptLoader = loader
        self._strategies: tuple[DiscoveryStrategy, ...] = strategies

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def bootstrap(self) -> BusinessConceptDiscovery:
        """Assemble and return a configured discovery engine.

        Steps:
            1. Create the concept store.
            2. Load concepts from the loader and register them.
            3. Create the strategy registry.
            4. Register all discovery strategies.
            5. Create the candidate resolver.
            6. Assemble and return BusinessConceptDiscovery.

        Returns:
            A fully configured BusinessConceptDiscovery engine ready
            for use with DatasetProfile instances.
        """
        # --- 1. Create store ----------------------------------------
        store = ConceptStore()

        # --- 2. Load and register concepts --------------------------
        concepts = self._loader.load()

        if not isinstance(concepts, tuple):
            raise TypeError(
                f"{type(self._loader).__name__}.load() returned "
                f"{type(concepts).__name__}; expected tuple."
            )

        for concept in concepts:
            if not isinstance(concept, BusinessConcept):
                raise TypeError(
                    f"{type(self._loader).__name__}.load() returned "
                    f"an item of type {type(concept).__name__}; "
                    f"expected BusinessConcept."
                )
            store.register(concept)

        # --- 3. Create strategy registry ----------------------------
        strategy_registry = StrategyRegistry()

        # --- 4. Register strategies ---------------------------------
        for strategy in self._strategies:
            strategy_registry.register(strategy)

        # --- 5. Create resolver -------------------------------------
        resolver = CandidateResolver()

        # --- 6. Assemble discovery engine ---------------------------
        return BusinessConceptDiscovery(
            store=store,
            strategies=strategy_registry,
            resolver=resolver,
        )