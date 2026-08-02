"""
Relationship Discovery Result — Aggregate output of relationship discovery.

This module defines RelationshipDiscoveryResult, a pure value object
representing the deduplicated output of a relationship discovery run.

It is a simple container. It does not process, deduplicate, sort,
or modify the candidates it receives. It only validates structural
invariants.

FROZEN. Do not add deduplication, sorting, filtering, execution
metrics, operational metadata, or strategy execution records
without architectural review.
"""

from dataclasses import dataclass

from .relationship_candidate import RelationshipCandidate


@dataclass(frozen=True, slots=True)
class RelationshipDiscoveryResult:
    """
    Deduplicated output of a relationship discovery run.

    Immutable. Pure data. No behavior, no processing, no modification.

    RelationshipDiscoveryResult holds the deduplicated candidates
    produced during a single discovery run. RelationshipDiscovery
    guarantees that at most one candidate exists for each
    (source_id, target_id, relationship_type) combination. The
    specific deduplication policy is an orchestration concern,
    not part of this value object.

    The candidates tuple preserves whatever order the orchestrator
    provided.
    """

    candidates: tuple[RelationshipCandidate, ...] = ()
    """Deduplicated candidates produced during the discovery run.

    Guarantees at most one candidate per unique (source_id, target_id,
    relationship_type) combination. The orchestrator resolves
    duplicates according to its configured policy before constructing
    this result.

    May be empty if no strategies produced relationships.

    Must not be None. Use an empty tuple to represent no candidates.
    Every element must be a RelationshipCandidate instance.
    """

    def __post_init__(self) -> None:
        """Validate structural invariants on construction."""
        if self.candidates is None:
            raise ValueError(
                "candidates cannot be None. Use an empty tuple to "
                "represent no candidates."
            )

        for candidate in self.candidates:
            if not isinstance(candidate, RelationshipCandidate):
                raise TypeError(
                    f"Every candidate must be a RelationshipCandidate. "
                    f"Got {type(candidate).__name__}: {candidate!r}"
                )