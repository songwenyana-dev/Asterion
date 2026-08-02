"""
Measurement — Standardized measurement units for business concepts.

This module defines the Measurement enum, which classifies what
unit a business concept is measured in. This is an intrinsic
property of the concept, not an implementation hint for any
specific engine.

Used in BusinessConcept.metadata under MetadataKeys.MEASUREMENT.

FROZEN. Do not add members without architectural review.
"""

from enum import StrEnum


class Measurement(StrEnum):
    """Unit of measurement for a business concept."""

    CURRENCY = "currency"
    """Monetary value (e.g., Revenue, Cost, Salary)."""

    PERCENTAGE = "percentage"
    """Ratio or proportion expressed as a percentage (e.g., Margin, Discount)."""

    QUANTITY = "quantity"
    """Physical count or amount (e.g., Inventory, Units Sold, Headcount)."""

    COUNT = "count"
    """Discrete countable value (e.g., Number of Customers, Orders)."""

    DURATION = "duration"
    """Time span (e.g., Lead Time, Processing Time)."""

    RATIO = "ratio"
    """Unitless ratio (e.g., Conversion Rate, Click-Through Rate)."""

    BOOLEAN = "boolean"
    """True/false value (e.g., IsActive, HasChurned)."""

    TEXT = "text"
    """Free-form text (e.g., Description, Notes)."""

    NONE = "none"
    """No meaningful measurement unit (e.g., identifiers, labels)."""