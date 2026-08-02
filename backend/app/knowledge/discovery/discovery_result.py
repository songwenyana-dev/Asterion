# =============================================================================
# ARCHITECTURAL DECISION
#
# This file defines the aggregate result produced by business concept
# discovery.
#
# It is considered FROZEN.
#
# DiscoveryResult is a pure value object. It carries data, not behavior.
# It does not deduplicate, sort, filter, merge, or modify candidates.
# Those are orchestration concerns belonging to BusinessConceptDiscovery.
#
# It contains only data that belongs to the result itself: the
# candidates produced and the strategies that ran. It does not
# duplicate information available elsewhere (e.g., dataset name
# belongs to DatasetProfile, not here).
#
# Do not add deduplication, sorting, confidence merging, conflict
# resolution, filtering, derived views, convenience accessors,
# __len__, __iter__, or lookup helpers without architectural review.
# =============================================================================

"""
Discovery Result — Aggregate output of business concept discovery.

This module defines DiscoveryResult, a pure value object representing
the complete output of a discovery run across all strategies.

It is a simple container. It does not process, deduplicate, sort,
or modify the candidates it receives. It only validates structural
invariants.
"""

from dataclasses import dataclass

from .concept_candidate import ConceptCandidate


@dataclass(frozen=True, slots=True)
class DiscoveryResult:
    """
    Aggregate output of a business concept discovery run.

    Immutable. Pure data. No behavior, no processing, no modification.

    DiscoveryResult holds all candidates produced by all strategies
    during a single discovery run. It does not deduplicate, sort,
    filter, or merge them. Those operations are performed by
    BusinessConceptDiscovery before constructing this result.

    The candidates tuple preserves whatever order the orchestrator
    provided. If the orchestrator wants deterministic ordering, it
    must sort before constructing this object.

    It contains only data that belongs to the result. It does not
    duplicate information available from the DatasetProfile or
    any other source.
    """

    candidates: tuple[ConceptCandidate, ...] = ()
    """All candidates produced during the discovery run.

    May contain duplicates (same column_name and concept_id from
    different strategies). May be unsorted. May be empty if no
    strategies produced matches.

    Must not be None. Use an empty tuple to represent no candidates.
    Every element must be a ConceptCandidate instance.
    """

    strategies_run: tuple[str, ...] = ()
    """Names of the strategies that were executed in this discovery run,
    in execution order.

    Example: ("ColumnNameMatcher", "DataTypeMatcher")

    This records which strategies contributed (or could have
    contributed) to the result. Must not be None. Every element
    must be a non-empty string. An empty tuple means no strategies
    were run.
    """

    def __post_init__(self) -> None:
        """Validate structural invariants on construction."""
        if self.candidates is None:
            raise ValueError(
                "candidates cannot be None. Use an empty tuple to "
                "represent no candidates."
            )

        for candidate in self.candidates:
            if not isinstance(candidate, ConceptCandidate):
                raise TypeError(
                    f"Every candidate must be a ConceptCandidate. "
                    f"Got {type(candidate).__name__}: {candidate!r}"
                )

        if self.strategies_run is None:
            raise ValueError(
                "strategies_run cannot be None. "
                "Use an empty tuple to represent no strategies."
            )

        for strategy in self.strategies_run:
            if not isinstance(strategy, str):
                raise TypeError(
                    f"Every strategy name must be a str. "
                    f"Got {type(strategy).__name__}: {strategy!r}"
                )
            if not strategy.strip():
                raise ValueError("Strategy names cannot be empty.")