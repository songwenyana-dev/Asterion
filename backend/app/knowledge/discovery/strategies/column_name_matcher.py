"""
Column Name Matcher — Discovery strategy based on column name resolution.

This module defines ColumnNameMatcher, the first concrete discovery
strategy. It matches dataset columns to BusinessConcepts by delegating
to ConceptStore.resolve().

It does NOT perform its own normalization, alias matching, fuzzy
matching, or any string processing. All resolution logic belongs to
ConceptStore. This strategy is a thin adapter between the profiling
layer and the registry.

Architectural invariant:
    ColumnNameMatcher assumes store.resolve() handles all normalization.
    It passes raw column names and trusts the store to do the rest.
    If resolution rules change (synonyms, case-insensitivity, etc.),
    only ConceptStore needs to change. Every strategy benefits.
"""

from ...profiling.dataset_profile import DatasetProfile
from ...registry.concept_store import ConceptStore
from ..concept_candidate import ConceptCandidate
from ..discovery_strategy import DiscoveryStrategy


class ColumnNameMatcher(DiscoveryStrategy):
    """
    Matches dataset columns to BusinessConcepts by column name.

    This strategy treats every column name as a lookup key into the
    ConceptStore. If the store can resolve the name to a concept,
    a candidate is produced with maximum confidence.

    The strategy is intentionally thin. It does not:
        - Normalize column names (ConceptStore handles this)
        - Search aliases directly (ConceptStore handles this)
        - Perform fuzzy matching (future strategy)
        - Iterate over all concepts (O(columns), not O(columns × concepts))

    Confidence:
        Resolved matches receive confidence 1.0. The resolution is
        deterministic: the column name exactly matches a registered
        alias, canonical name, or concept ID after normalization.
    """

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------

    _MATCH_CONFIDENCE: float = 1.0
    """Confidence assigned to successfully resolved column names.

    Set to 1.0 because exact alias/name resolution is deterministic.
    If future enhancements introduce tiers (e.g., exact match vs.
    substring match), they should use different confidence levels
    or become separate strategies.
    """

    @property
    def name(self) -> str:
        """Human-readable strategy name."""
        return "ColumnNameMatcher"

    # ------------------------------------------------------------------
    # Discovery
    # ------------------------------------------------------------------

    def discover(
        self,
        profile: DatasetProfile,
        store: ConceptStore,
    ) -> tuple[ConceptCandidate, ...]:
        """Propose candidates for every resolvable column name.

        Iterates through all columns in the profile and attempts to
        resolve each one via store.resolve(). Columns that resolve
        successfully become candidates. Columns that don't resolve
        are silently skipped.

        Args:
            profile: The dataset profile to analyze.
            store: The concept registry. Treated as read-only.

        Returns:
            Tuple of ConceptCandidate instances, one per successfully
            resolved column. May be empty.
        """
        candidates: list[ConceptCandidate] = []

        for column in profile.columns:
            concept = store.resolve(column.name)

            if concept is None:
                continue

            candidates.append(
                ConceptCandidate(
                    concept_id=concept.id,
                    column_name=column.name,
                    confidence=self._MATCH_CONFIDENCE,
                    strategy_name=self.name,
                )
            )

        return tuple(candidates)