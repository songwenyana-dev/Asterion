"""
Aggregation — Standardized aggregation methods for business concepts.

This module defines the Aggregation enum, which specifies the
default method for aggregating a business concept across multiple
records. This is an intrinsic property of the concept: Revenue
naturally sums, while Margin naturally averages.

Used in BusinessConcept.metadata under MetadataKeys.AGGREGATION.

FROZEN. Do not add members without architectural review.
"""

from enum import StrEnum


class Aggregation(StrEnum):
    """Default aggregation method for a business concept."""

    SUM = "sum"
    """Additive across records (e.g., Revenue, Cost, Quantity)."""

    MEAN = "mean"
    """Average across records (e.g., Margin, Unit Price, Discount Rate)."""

    MEDIAN = "median"
    """Median value across records (e.g., Salary, Response Time, Delivery Time)."""

    COUNT = "count"
    """Count of distinct records (e.g., Customer, Order, Employee)."""

    MIN = "min"
    """Minimum value across records."""

    MAX = "max"
    """Maximum value across records."""

    LAST = "last"
    """Most recent value (e.g., Closing Balance, Inventory Level)."""

    NONE = "none"
    """Not meaningful to aggregate (e.g., Identifiers, Names, Dates)."""