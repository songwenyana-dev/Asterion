"""
Business Relationship — A connection between two BusinessConcepts.

This module defines BusinessRelationship, the central value object
of the relationship subsystem. It represents a directed, typed
connection between two business concepts, identified by their
stable concept IDs.

It is a pure value object: immutable, no behavior, no discovery,
no persistence. It carries only the relationship data and its
provenance.

Design invariants:
    - Relationships connect concepts, not columns or datasets.
    - Concepts are referenced by ID, not by object reference.
    - Every relationship is directional: source → target.
    - Every relationship has a type from RelationshipType.
    - Every relationship carries provenance.
    - Timestamps and audit metadata belong to the store, not the
      value object. A relationship is knowledge, not an event.

FROZEN. Do not add behavior, discovery logic, persistence concerns,
timestamps, weights, formulas, or cardinality metadata to this class.
"""

from dataclasses import dataclass

from ...model.business_concept import Provenance
from .relationship_type import RelationshipType


@dataclass(frozen=True, slots=True)
class BusinessRelationship:
    """
    A directed, typed connection between two BusinessConcepts.

    Immutable. Pure data. No behavior, no discovery, no persistence.

    Concepts are referenced by their stable IDs (e.g., "finance.revenue",
    "finance.profit"), not by BusinessConcept objects. This keeps
    relationships independent of concept object lifetime and makes
    them serializable, cacheable, and easy to persist.

    Direction matters. The relationship reads naturally as:

        source <relationship_type> target

    Example:
        BusinessRelationship(
            source_id="finance.profit",
            target_id="finance.revenue",
            relationship_type=RelationshipType.DERIVED_FROM,
            provenance=...,
        )

    Reads as: Profit DERIVED_FROM Revenue.
    """

    source_id: str
    """Stable ID of the source concept.

    The source is the subject of the relationship. In "Profit
    DERIVED_FROM Revenue", Profit is the source.

    Normalized to stripped whitespace on construction.
    """

    target_id: str
    """Stable ID of the target concept.

    The target is the object of the relationship. In "Profit
    DERIVED_FROM Revenue", Revenue is the target.

    Normalized to stripped whitespace on construction.
    """

    relationship_type: RelationshipType
    """The type of relationship from source to target.

    Must be a member of RelationshipType. The type determines
    how engines interpret and use the relationship.
    """

    provenance: Provenance
    """Origin and evidence for this relationship.

    Required. Every relationship must carry provenance so the
    platform can answer: who or what defined this connection,
    based on what evidence, and with what confidence.
    """

    def __post_init__(self) -> None:
        """Validate and normalize on construction.

        Although this dataclass is frozen, IDs are normalized during
        construction using object.__setattr__ so every instance has
        canonical identifiers. This prevents duplicate relationships
        caused solely by whitespace differences.

        Validation order: provenance, relationship_type, string type
        checks, normalization, empty checks, self-reference check.
        """
        # --- provenance --------------------------------------------------
        if not isinstance(self.provenance, Provenance):
            raise TypeError(
                f"provenance must be a Provenance. "
                f"Got {type(self.provenance).__name__}."
            )

        # --- relationship_type -------------------------------------------
        if not isinstance(self.relationship_type, RelationshipType):
            raise TypeError(
                f"relationship_type must be a RelationshipType. "
                f"Got {type(self.relationship_type).__name__}."
            )

        # --- source_id must be a string ----------------------------------
        if not isinstance(self.source_id, str):
            raise TypeError(
                f"source_id must be a str. "
                f"Got {type(self.source_id).__name__}."
            )

        # --- target_id must be a string ----------------------------------
        if not isinstance(self.target_id, str):
            raise TypeError(
                f"target_id must be a str. "
                f"Got {type(self.target_id).__name__}."
            )

        # --- normalize IDs -----------------------------------------------
        object.__setattr__(self, "source_id", self.source_id.strip())
        object.__setattr__(self, "target_id", self.target_id.strip())

        # --- validate non-empty ------------------------------------------
        if not self.source_id:
            raise ValueError("source_id is required and cannot be empty")

        if not self.target_id:
            raise ValueError("target_id is required and cannot be empty")

        # --- validate no self-reference ----------------------------------
        if self.source_id == self.target_id:
            raise ValueError(
                f"A concept cannot have a relationship with itself. "
                f"source_id and target_id are both '{self.source_id}'."
            )