"""
Strategy Registry — Registry of discovery strategies.

This module defines StrategyRegistry, an in-memory registry for
DiscoveryStrategy instances. It is the dependency that enables
BusinessConceptDiscovery to be open for extension without modification.

It is intentionally minimal. It stores strategies, enforces uniqueness
by name, and provides iteration. It does not execute strategies,
filter them, sort them, or configure them.

FROZEN. Do not add remove, clear, get, exists, enable, disable,
priority, or weight without architectural review.
"""

from .discovery_strategy import DiscoveryStrategy


class StrategyRegistry:
    """
    In-memory registry of DiscoveryStrategy instances.

    Responsibilities:
        - Store DiscoveryStrategy instances by name.
        - Enforce name uniqueness.
        - Provide deterministic iteration order.

    Non-responsibilities:
        - Executing strategies (that's BusinessConceptDiscovery).
        - Filtering, sorting, or prioritizing strategies.
        - Configuration or dependency injection.
    """

    def __init__(self) -> None:
        self._strategies: dict[str, DiscoveryStrategy] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def register(self, strategy: DiscoveryStrategy) -> None:
        """Register a discovery strategy.

        Raises:
            TypeError: If strategy does not implement DiscoveryStrategy.
            ValueError: If the strategy name is empty or already registered.
        """
        if not isinstance(strategy, DiscoveryStrategy):
            raise TypeError(
                f"Strategy must implement DiscoveryStrategy. "
                f"Got {type(strategy).__name__}."
            )

        if not strategy.name or not strategy.name.strip():
            raise ValueError("Strategy name cannot be empty.")

        if strategy.name in self._strategies:
            raise ValueError(
                f"A strategy named '{strategy.name}' is already registered."
            )

        self._strategies[strategy.name] = strategy

    def all(self) -> tuple[DiscoveryStrategy, ...]:
        """Return all registered strategies in insertion order."""
        return tuple(self._strategies.values())

    @property
    def names(self) -> tuple[str, ...]:
        """Return strategy names in insertion order."""
        return tuple(self._strategies.keys())

    def count(self) -> int:
        """Return the number of registered strategies."""
        return len(self._strategies)