"""
Concept Kind — Classification of what a business concept represents.

This module defines the ConceptKind enum, which classifies the
fundamental role a concept plays in analysis. This is distinct
from SemanticType (which describes the thing itself): ConceptKind
describes how the concept is used in analytical contexts.

Examples:
    - Revenue:     ConceptKind.MEASURE
    - CustomerID:  ConceptKind.IDENTIFIER
    - Region:      ConceptKind.DIMENSION
    - Order:       ConceptKind.EVENT
    - CustomerName: ConceptKind.ATTRIBUTE

Used in BusinessConcept.metadata under MetadataKeys.KIND.

FROZEN. Do not add members without architectural review.
"""

from enum import StrEnum


class ConceptKind(StrEnum):
    """Analytical role of a business concept."""

    MEASURE = "measure"
    """A quantitative value that can be aggregated, compared, or optimized.
    Examples: Revenue, Cost, Profit, Quantity, Headcount."""

    IDENTIFIER = "identifier"
    """A value that uniquely identifies an entity or event.
    Examples: CustomerID, OrderID, ProductID, EmployeeID."""

    DIMENSION = "dimension"
    """A categorical value used for grouping, filtering, or slicing data.
    Examples: Region, Country, ProductCategory, Department."""

    ATTRIBUTE = "attribute"
    """A descriptive property of an entity that is not typically used
    for grouping or aggregation.
    Examples: CustomerName, ProductDescription, Color, Email."""

    EVENT = "event"
    """Something that occurs at a point in time and may have associated
    measures.
    Examples: Order, Payment, Shipment, Login, Churn."""

    REFERENCE = "reference"
    """A value that refers to another entity without itself being an
    identifier.
    Examples: ManagerID, ParentProductID, ReferringCustomerID."""