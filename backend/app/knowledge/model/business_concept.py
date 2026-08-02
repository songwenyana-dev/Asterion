# =============================================================================
# ARCHITECTURAL DECISION
#
# This file defines Asterion's core semantic primitive.
#
# It is considered FROZEN.
#
# New capabilities belong in repositories, stores, ontology,
# reasoning engines, or discovery engines.
#
# Do not extend this class without an architectural review.
# =============================================================================

"""
Business Concept domain model for Asterion Knowledge Layer.

This module defines the foundational primitive for representing
business meaning across the platform.

A BusinessConcept is the canonical representation of a real-world
business idea: Revenue, Customer, MarketingSpend, ChurnRate.

It is NOT a column name. It is NOT a dataset field. It is the thing
those fields refer to. Multiple columns across multiple datasets
can resolve to the same concept.

Design constraints:
    - Pure domain object. No persistence, no discovery, no resolution.
    - Immutable after construction.
    - Contains only what is true today, not what may be needed later.
    - Stable identity via human-readable qualified names.
    - Carries aliases so lookup engines can index them, but does not
      perform resolution itself.
    - Every concept carries provenance. No exceptions.
    - No persistence concerns. Timestamps, versions, and audit trails
      belong to the repository layer, not the domain model.

FROZEN. This file is complete. Do not add relationships, parents,
children, scores, confidence, resolver logic, repository references,
graph pointers, ontology IDs, engine references, or any other
concern that belongs to a different layer.
"""

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from types import MappingProxyType
from typing import Any, FrozenSet, Mapping


# ---------------------------------------------------------------------------
# ID Format
# ---------------------------------------------------------------------------

CONCEPT_ID_PATTERN = re.compile(
    r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$"
)
"""
Allowed concept ID format.

Rules:
    - Lowercase only.
    - Dot-separated segments.
    - Each segment must start with a letter.
    - Segments may contain letters, digits, and underscores.
    - No leading/trailing dots, no consecutive dots, no other characters.

Valid:
    "business.revenue"
    "finance.ebitda"
    "marketing.customer_acquisition_cost"
    "sales.lead"
    "inventory"

Invalid:
    "Business.Revenue"   (uppercase)
    ".revenue"           (leading dot)
    "revenue."           (trailing dot)
    "business..revenue"  (consecutive dots)
    "business.revenue$"  (special characters)
    "123.revenue"        (segment starts with digit)
    "_private.revenue"   (segment starts with underscore)
"""


# ---------------------------------------------------------------------------
# Canonical empty metadata
# ---------------------------------------------------------------------------

DEFAULT_METADATA: MappingProxyType = MappingProxyType({})
"""
Single canonical instance of an empty metadata mapping.

Used as the default value for BusinessConcept.metadata to avoid
creating multiple empty MappingProxyType instances. Not a
performance optimization—a semantic one. There is exactly one
empty metadata, and all concepts without custom metadata share it.
"""


# ---------------------------------------------------------------------------
# Semantic Type
# ---------------------------------------------------------------------------


class SemanticType(Enum):
    """
    Classification of what a business concept fundamentally represents.

    These are intrinsic semantic categories, not modeling roles.
    A Customer is an ENTITY regardless of whether it is used as a
    dimension in a particular analysis.

    This taxonomy is drawn from patterns observed across optimization,
    forecasting, causal reasoning, and simulation workloads.
    """

    METRIC = "metric"
    """A quantitative measure. e.g., Revenue, ChurnRate, Margin."""

    ENTITY = "entity"
    """A distinct business object with identity. e.g., Customer, Store, Product."""

    RESOURCE = "resource"
    """A consumable or allocatable asset. e.g., Budget, Inventory, Headcount."""

    CONSTRAINT = "constraint"
    """A limitation or boundary. e.g., MaxSpend, RegulatoryLimit, MinCoverage."""

    OBJECTIVE = "objective"
    """A goal or target to optimize toward. e.g., ProfitMaximization, CostReduction."""

    EVENT = "event"
    """Something that occurs at a point in time. e.g., Purchase, Login, Churn."""

    TIME = "time"
    """A temporal reference point or period. e.g., FiscalQuarter, CampaignWindow."""

    OTHER = "other"
    """Semantic type is known but does not fit current categories.
    This is an explicit choice, not a default. It signals that the
    taxonomy may need expansion."""


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Provenance:
    """
    Origin and evidentiary basis for a concept definition.

    Every concept carries provenance so the platform can answer:
    - Who or what defined this?
    - Based on what evidence?
    - How confident are we in this specific evidence?

    Evidence is structured as a mapping, not a string. This allows
    engines to record rich, queryable provenance without string
    serialization. The structure is intentionally open; schemas
    are enforced at the repository/validation layer, not here.

    Frozen: provenance records are immutable once created.
    """

    source: str
    """Who or what created this definition.
    
    Examples:
        - "user:alice.chen@asterion.com"
        - "engine:BusinessConceptDiscovery:v1.2"
        - "import:salesforce_crm_connector"
    """

    evidence: Mapping[str, Any]
    """Structured evidence supporting this definition.

    The evidence mapping is intentionally open. It carries whatever
    information the defining source can provide to justify the concept.
    
    Examples:
        Manual bootstrap:
            {"method": "manual_bootstrap", "rationale": "Core business concept"}
        
        Keyword-based discovery:
            {
                "method": "keyword_match",
                "column": "SalaryExpense",
                "matched_alias": "salary",
                "score": 0.87,
            }
        
        LLM-assisted discovery:
            {
                "method": "llm_suggestion",
                "engine": "BusinessConceptDiscovery",
                "dataset": "finance.employee_costs",
                "column_profile": {"dtype": "float64", "min": 0, "max": 500000},
                "llm_reasoning": "Column contains non-negative continuous values "
                                 "consistent with compensation costs.",
            }
    
    Wrapped in MappingProxyType for immutability.
    """

    confidence: float
    """How certain we are that this provenance is correct.
    
    Range: 0.0 to 1.0.
        0.0: No confidence. Should not be used for decisions.
        0.5: Plausible but unverified.
        0.8: Strong evidence. Suitable for production.
        1.0: Axiomatically true (human-defined, definitional).
    
    This answers "how confident are we in THIS evidence?"
    Not "how confident are we in the concept overall?"
    Concept-level confidence is a composite derived from all
    provenance records, which is a repository concern.
    """

    recorded_at: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )
    """UTC timestamp of when this provenance was recorded."""

    def __post_init__(self):
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                f"Confidence must be between 0.0 and 1.0. Got {self.confidence}"
            )

        # Wrap evidence in MappingProxyType for immutability
        if not isinstance(self.evidence, MappingProxyType):
            object.__setattr__(
                self,
                "evidence",
                MappingProxyType(dict(self.evidence)),
            )


# ---------------------------------------------------------------------------
# BusinessConcept
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BusinessConcept:
    """
    A canonical business concept in the Asterion Knowledge Layer.

    BusinessConcept is the atomic unit of semantic understanding.
    Every engine queries the Knowledge Layer to resolve data into
    these concepts before performing analysis.

    Identity:
        Concepts use stable, human-readable qualified names as
        identifiers (e.g., "business.revenue", "finance.ebitda").
        These IDs are portable across deployments and never change.
        They are the primary key for all cross-references.

    Aliases:
        A concept knows the names by which it might be referenced.
        Aliases are normalized to lowercase on construction.
        Non-string aliases are rejected explicitly.
        The ConceptStore indexes these aliases for lookup. The concept
        owns the knowledge of its aliases; the store owns the index.

    Immutability:
        Frozen dataclass. Once defined, a concept's identity and
        core properties are stable. Evolution (renaming, retyping)
        will be handled by the repository layer when it is built,
        not by mutating existing concepts.

    Persistence separation:
        This object carries no timestamps, version numbers, or audit
        fields. Those concerns belong to the repository layer. A
        BusinessConcept is a domain value, not a database record.

    FROZEN. Do not add fields. Do not add behavior.
    """

    id: str
    """Stable, human-readable qualified name.

    Must be unique within the Knowledge Layer.
    Must match CONCEPT_ID_PATTERN.
    
    Examples:
        "business.revenue"
        "business.cost"
        "finance.ebitda"
        "marketing.customer_acquisition_cost"
        "sales.lead"
    
    This is the primary key. It does not change.
    """

    name: str
    """Canonical display name.

    Examples: "Revenue", "Customer Acquisition Cost", "EBITDA"
    
    This is what users see in the UI and in explanations.
    It may differ from the id suffix for readability.
    """

    provenance: Provenance = field()
    """Origin and evidence for this concept definition.

    Required. Every concept must carry provenance. None is rejected
    at construction time.

    Example for a bootstrapped concept:
        Provenance(
            source="manual",
            evidence={"method": "manual_bootstrap", "rationale": "Core business concept"},
            confidence=1.0,
        )
    """

    description: str = ""
    """Human-readable definition of what this concept means.

    A concept without a description is ambiguous. The platform
    should encourage enrichment before production use.
    
    Example:
        "Total revenue recognized in accordance with ASC 606,
         including product sales, service fees, and subscription
         revenue, net of discounts and returns."
    """

    semantic_type: SemanticType = SemanticType.OTHER
    """Intrinsic semantic category of this concept.

    Defaults to OTHER, meaning the type is not yet classified.
    Concepts should be classified before use in production reasoning.
    """

    aliases: FrozenSet[str] = field(default_factory=frozenset)
    """Alternative names that may resolve to this concept.

    Aliases are normalized to lowercase and trimmed on construction.
    Non-string values are rejected with TypeError.
    Empty or whitespace-only strings are rejected with ValueError.
    
    Examples for "business.revenue":
        {"sales", "turnover", "income", "topline", "rev"}
    
    These are indexed by the ConceptStore for column-to-concept
    resolution. The concept owns the knowledge of its aliases.
    The store owns the index and performs the lookup.
    
    FrozenSet: aliases are immutable after construction.
    An empty set means no known aliases.
    """

    metadata: Mapping[str, Any] = field(
        default_factory=lambda: DEFAULT_METADATA
    )
    """Additional structured information about this concept.

    Stored as key-value pairs accessible via normal dict syntax.
    Immutable by default via MappingProxyType. Defaults to the
    canonical empty metadata instance.
    
    Use cases:
        - Industry tags: {"industry": "retail"}
        - Unit of measure: {"unit": "USD"}
        - Aggregation hint: {"default_aggregation": "sum"}
        - Data type hint: {"expected_type": "float64"}
    
    This is intentionally unstructured. Structured metadata
    schemas belong to the repository/ontology layer, not the
    domain primitive.
    """

    def __post_init__(self):
        """Validate and normalize on construction.

        Uses object.__setattr__ because the dataclass is frozen.
        """
        # --- id ----------------------------------------------------------
        if not self.id or not self.id.strip():
            raise ValueError("Concept id is required and cannot be empty")

        if not CONCEPT_ID_PATTERN.fullmatch(self.id):
            raise ValueError(
                f"Concept id must match pattern: lowercase dot-separated "
                f"identifiers, each segment starting with a letter. "
                f"Got '{self.id}'"
            )

        # --- name --------------------------------------------------------
        if not self.name or not self.name.strip():
            raise ValueError("Concept name is required and cannot be empty")

        # --- provenance --------------------------------------------------
        if self.provenance is None:
            raise ValueError(
                "BusinessConcept requires provenance. "
                "Every concept must carry its origin and evidence."
            )

        # --- aliases -----------------------------------------------------
        validated_aliases = []
        for alias in self.aliases:
            if not isinstance(alias, str):
                raise TypeError(
                    f"Alias must be a string. "
                    f"Got {type(alias).__name__}: {alias!r}"
                )
            stripped = alias.strip()
            if not stripped:
                raise ValueError("Aliases cannot be empty or whitespace-only")
            validated_aliases.append(stripped.lower())

        normalized_aliases = frozenset(validated_aliases)
        if normalized_aliases != self.aliases:
            object.__setattr__(self, "aliases", normalized_aliases)

        # --- metadata ----------------------------------------------------
        if not isinstance(self.metadata, MappingProxyType):
            object.__setattr__(
                self,
                "metadata",
                MappingProxyType(dict(self.metadata)),
            )