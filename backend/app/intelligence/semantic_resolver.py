"""
Semantic Resolver — Maps dataset columns to business concepts.

This module connects the Knowledge Layer to the analytical pipeline.
It resolves column names to BusinessConcepts using the ConceptStore,
providing semantic meaning to raw data fields.

Design constraints:
    - Lightweight integration. Does not modify the knowledge layer.
    - Resolves at analysis time, not at query time.
    - Falls back gracefully when no concept matches.
    - Does not invent semantic meaning.
"""

from __future__ import annotations

import logging

from app.knowledge.bootstrap.bootstrapper import Bootstrapper
from app.knowledge.bootstrap.loaders.static_loader import StaticLoader
from app.knowledge.registry.concept_store import ConceptStore

logger = logging.getLogger(__name__)


class SemanticResolver:
    """
    Resolves dataset columns to business concepts.

    Uses the Knowledge Layer's ConceptStore to map column names
    to semantically meaningful business concepts.
    """

    def __init__(self) -> None:
        self._store: ConceptStore | None = None

    def _ensure_bootstrap(self) -> None:
        """Lazily bootstrap the knowledge layer."""
        if self._store is None:
            try:
                loader = StaticLoader()
                strategies = ()
                bootstrapper = Bootstrapper(loader, strategies)
                self._store = bootstrapper.bootstrap()._store
            except Exception as exc:
                logger.warning(
                    "Failed to bootstrap knowledge layer: %s. "
                    "Semantic resolution will be unavailable.",
                    exc,
                )
                self._store = False

    def resolve_column(self, column_name: str) -> dict | None:
        """
        Resolve a single column name to a business concept.

        Args:
            column_name: The dataset column name.

        Returns:
            A dict with concept information, or None if no match.
        """
        if not column_name:
            return None

        self._ensure_bootstrap()

        if not self._store or self._store is False:
            return None

        try:
            concept = self._store.resolve(column_name)
            if concept:
                return {
                    "concept_id": concept.id,
                    "concept_name": concept.name,
                    "semantic_type": concept.semantic_type.value,
                    "confidence": 1.0,
                    "aliases": sorted(list(concept.aliases))[:5],
                    "description": concept.description[:100] if concept.description else None,
                }
        except Exception as exc:
            logger.debug(
                "Could not resolve column '%s': %s",
                column_name,
                exc,
            )

        return None

    def resolve_dataframe(self, dataframe: "pd.DataFrame") -> dict[str, dict | None]:
        """
        Resolve all columns in a dataframe to business concepts.

        Args:
            dataframe: The source dataset.

        Returns:
            A mapping of column_name -> concept info (or None).
        """
        if dataframe is None or dataframe.empty:
            return {}

        return {
            column: self.resolve_column(column)
            for column in dataframe.columns
        }
