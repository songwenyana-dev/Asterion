# =============================================================================
# ARCHITECTURAL DECISION
#
# This file defines the immutable in-memory registry for BusinessConcepts.
#
# It is considered FROZEN.
#
# New capabilities belong in discovery engines, repositories,
# ontology layers, persistence layers, or reasoning engines.
#
# Do not extend this class without an architectural review.
# =============================================================================

"""
ConceptStore — Single source of truth for BusinessConcepts.

This module defines the in-memory repository for BusinessConcept
instances. It owns two indexes:
    - _concepts: concept ID → BusinessConcept
    - _aliases:  alias → concept ID

It does not discover, reason, persist, or call external services.
It is a pure registry with O(1) lookup, atomic registration, and
deterministic insertion-order traversal.

Design invariants:
    - Every concept ID is unique.
    - Every alias maps to exactly one concept ID.
    - Registration is atomic: all-or-nothing.
    - No internal state is exposed directly.
    - Query normalization is deliberately redundant with
      BusinessConcept alias normalization. The store does not
      trust callers to pre-normalize input.
    - The concept ID is itself indexed as an alias, so resolve()
      uses _aliases as the single lookup path.
    - exists() checks identity (is this ID registered?), not
      resolvability (can this string find a concept?). Those are
      different questions answered by different methods.

FROZEN. Do not add update, delete, versioning, graph traversal,
parent/child relationships, ontology, semantic reasoning, fuzzy
matching, embeddings, LLM integration, persistence, or caching.
Those belong in higher layers.
"""

from typing import Optional

from ..model.business_concept import BusinessConcept


# ---------------------------------------------------------------------------
# Domain Exceptions
# ---------------------------------------------------------------------------


class ConceptStoreError(Exception):
    """Base exception for all ConceptStore errors."""


class ConceptAlreadyExistsError(ConceptStoreError):
    """Raised when registering a concept with a duplicate ID."""

    def __init__(self, concept_id: str) -> None:
        self.concept_id = concept_id
        super().__init__(
            f"Concept already exists: '{concept_id}'"
        )


class ConceptNotFoundError(ConceptStoreError):
    """Raised when a requested concept ID is not in the store.

    Used by get(), which requires exact-ID lookup and treats a
    missing concept as an error. Not used by resolve(), which
    returns None for misses.
    """

    def __init__(self, concept_id: str) -> None:
        self.concept_id = concept_id
        super().__init__(
            f"Concept not found: '{concept_id}'"
        )


class AliasConflictError(ConceptStoreError):
    """Raised when an alias is already claimed by a different concept."""

    def __init__(
        self,
        alias: str,
        existing_concept_id: str,
        attempted_concept_id: str,
    ) -> None:
        self.alias = alias
        self.existing_concept_id = existing_concept_id
        self.attempted_concept_id = attempted_concept_id
        super().__init__(
            f"Alias '{alias}' is already registered to concept "
            f"'{existing_concept_id}'. Cannot reassign to "
            f"'{attempted_concept_id}'."
        )


# ---------------------------------------------------------------------------
# ConceptStore
# ---------------------------------------------------------------------------


class ConceptStore:
    """
    In-memory registry of BusinessConcepts.

    Responsibilities:
        - Store concepts by ID.
        - Index aliases for fast resolution.
        - Enforce uniqueness invariants.
        - Provide O(1) lookup by ID or alias.
        - Return deterministic insertion-ordered traversal.

    Non-responsibilities:
        - Discovery, reasoning, persistence, LLM calls.
        - Mutation beyond initial registration.
        - Confidence scoring or evidence evaluation.

    API design:
        get(id) → BusinessConcept | raises ConceptNotFoundError
            Use when the caller knows the concept should exist.
            A missing concept is a programming error.

        resolve(name) → BusinessConcept | None
            Use when the caller is searching by a user-provided
            or dataset-derived name. A miss is expected and
            returns None, not an exception.

        exists(id) → bool
            Use to check whether a specific concept ID is
            registered. Answers identity, not resolvability.
    """

    def __init__(self) -> None:
        self._concepts: dict[str, BusinessConcept] = {}
        self._aliases: dict[str, str] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def register(self, concept: BusinessConcept) -> None:
        """Register a concept in the store.

        Registration is atomic: all validations pass before any
        internal state is mutated. If any check fails, the store
        is left unchanged.

        The concept ID, canonical name, and all explicit aliases
        are indexed for O(1) resolution.

        Raises:
            TypeError: If concept is not a BusinessConcept.
            ConceptAlreadyExistsError: If concept.id is already registered.
            AliasConflictError: If any alias is claimed by a different concept.
        """
        if not isinstance(concept, BusinessConcept):
            raise TypeError(
                f"register() expects a BusinessConcept. "
                f"Got {type(concept).__name__}."
            )

        # --- pre-validate every constraint --------------------------
        if concept.id in self._concepts:
            raise ConceptAlreadyExistsError(concept.id)

        # Collect all terms that must be unique: ID, name, and explicit aliases.
        normalized_terms: set[str] = set()

        normalized_terms.add(self._normalize(concept.id))
        normalized_terms.add(self._normalize(concept.name))

        for alias in concept.aliases:
            normalized_terms.add(self._normalize(alias))

        # Check every term against existing aliases.
        for normalized in normalized_terms:
            owner_id = self._aliases.get(normalized)
            if owner_id is not None and owner_id != concept.id:
                raise AliasConflictError(
                    alias=normalized,
                    existing_concept_id=owner_id,
                    attempted_concept_id=concept.id,
                )

        # --- commit -------------------------------------------------
        self._concepts[concept.id] = concept

        for normalized in normalized_terms:
            self._aliases[normalized] = concept.id

    def get(self, concept_id: str) -> BusinessConcept:
        """Look up a concept by its exact ID.

        Raises:
            ConceptNotFoundError: If the ID is not registered.
        """
        if concept_id not in self._concepts:
            raise ConceptNotFoundError(concept_id)
        return self._concepts[concept_id]

    def resolve(self, name: str) -> Optional[BusinessConcept]:
        """Resolve a name to a BusinessConcept.

        The name may be:
            - A concept ID (e.g., "business.revenue")
            - A canonical display name (e.g., "Revenue")
            - An alias (e.g., "sales", "turnover", "REV")

        Normalization is applied: case-insensitive, whitespace-trimmed.

        Uses a single lookup path: every term (ID, name, alias) is
        indexed in _aliases, so resolution is one dict lookup.

        Returns:
            The matching BusinessConcept, or None if no match is found.
        """
        normalized = self._normalize(name)
        concept_id = self._aliases.get(normalized)
        if concept_id is None:
            return None
        return self._concepts[concept_id]

    def exists(self, concept_id: str) -> bool:
        """Check whether a specific concept ID is registered.

        Answers identity, not resolvability. Only returns True
        if the exact concept ID string is registered, not if
        the string happens to be an alias or canonical name.

        For resolvability checks, use resolve().
        """
        return concept_id in self._concepts

    def all(self) -> tuple[BusinessConcept, ...]:
        """Return all registered concepts in insertion order.

        Insertion order is deterministic: it matches the sequence
        of successful `register()` calls. This guarantees reproducible
        iteration for tests, exports, explanations, and documentation.
        """
        return tuple(self._concepts.values())

    def count(self) -> int:
        """Return the number of registered concepts."""
        return len(self._concepts)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _normalize(text: str) -> str:
        """Normalize a lookup string.

        Deliberately redundant with BusinessConcept alias normalization.
        The domain model guarantees stored data is clean. The store
        guarantees tolerant lookup without trusting callers to
        pre-normalize input.

        These are different responsibilities. Do not remove one because
        the other exists.
        """
        return text.strip().lower()