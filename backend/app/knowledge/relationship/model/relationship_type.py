"""
Relationship Type — Classification of business relationships.

This module defines RelationshipType, the vocabulary for classifying
how two BusinessConcepts relate to each other.

The vocabulary is intentionally small. Six types cover the majority
of enterprise relationships:

    IS_A              — subtype/specialization
    BELONGS_TO        — membership, composition, classification
    DERIVED_FROM      — semantic dependency (not a formula)
    REFERENCES        — semantic reference (not a foreign key)
    MEASURES          — a metric quantifies an entity
    ASSOCIATED_WITH   — fallback for known-but-unspecified connections

Design invariants:
    - Relationships are directional. The relationship reads naturally
      as: source <relationship> target.
    - Relationship types describe business semantics, not storage
      implementation. FOREIGN_KEY, JOINS_WITH, and PRIMARY_KEY are
      database concepts, not knowledge layer concepts.
    - Every relationship type should be independently meaningful.
      When two types overlap, prefer the more specific one.
    - Relationships connect concepts, not columns, tables, or datasets.

FROZEN. Extend only when a demonstrated need cannot be satisfied
by the current vocabulary.
"""

from enum import StrEnum


class RelationshipType(StrEnum):
    """Classification of how two BusinessConcepts relate to each other.

    All relationships are directional and read naturally as:

        source <relationship_type> target

    Examples:
        Profit DERIVED_FROM Revenue    (Profit depends on Revenue)
        Invoice REFERENCES Customer    (Invoice points to Customer)
        Revenue MEASURES Product       (Revenue quantifies Product)
    """

    # -- Hierarchy ----------------------------------------------------------

    IS_A = "is_a"
    """A subtype or specialization relationship.

    The source is a more specific version of the target.

    Reads as: source IS_A target

    Examples:
        NetProfit IS_A Profit
        EBIT IS_A Profit
        CorporateCustomer IS_A Customer
    """

    # -- Structural ---------------------------------------------------------

    BELONGS_TO = "belongs_to"
    """A membership, compositional, or classification relationship.

    The source is a member, part, or instance of the target.

    Reads as: source BELONGS_TO target

    Examples:
        OrderLine BELONGS_TO Order            (composition)
        Employee BELONGS_TO Department         (membership)
        Product BELONGS_TO ProductCategory     (classification)

    Note: This type intentionally unifies membership, composition,
    and classification. These may become separate relationship types
    in a future architectural revision if discovery requires finer
    semantic distinctions.
    """

    # -- Derivation ---------------------------------------------------------

    DERIVED_FROM = "derived_from"
    """A semantic dependency relationship.

    The source concept's value depends on or is computed from the
    target concept. This indicates a semantic dependency, not an
    implementation formula. Formulas belong to a separate subsystem.

    Reads as: source DERIVED_FROM target

    Examples:
        Profit DERIVED_FROM Revenue
        Profit DERIVED_FROM Cost
        Margin DERIVED_FROM Profit
    """

    # -- Reference ----------------------------------------------------------

    REFERENCES = "references"
    """A semantic reference relationship.

    The source concept refers to the target concept for identity,
    context, or association without containing, deriving from,
    or specializing it.

    This often corresponds to a foreign-key relationship in
    relational databases, but the relationship is defined at the
    business level rather than the storage level.

    Reads as: source REFERENCES target

    Examples:
        Invoice REFERENCES Customer
        Payment REFERENCES Invoice
        Order REFERENCES Product
    """

    # -- Measurement --------------------------------------------------------

    MEASURES = "measures"
    """A metric-to-entity measurement relationship.

    The source concept quantitatively describes, measures, or
    evaluates the target concept.

    Reads as: source MEASURES target

    Examples:
        Revenue MEASURES Product
        Salary MEASURES Employee
        Price MEASURES Product
        Inventory MEASURES Warehouse
        SatisfactionScore MEASURES Customer
        RiskScore MEASURES Supplier
    """

    # -- Fallback -----------------------------------------------------------

    ASSOCIATED_WITH = "associated_with"
    """A known but unspecified connection between two concepts.

    Use only when the relationship is confirmed to exist but the
    precise nature cannot be determined. Prefer a more specific type
    whenever possible.

    Do not use this as a default for unverified connections. Absence
    of evidence is not evidence of association.

    Reads as: source ASSOCIATED_WITH target
    """