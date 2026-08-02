"""
Temporal Type — Classification of time-related business concepts.

This module defines the TemporalType enum, which classifies how
a business concept relates to time. This replaces a simple boolean
with richer semantics: a Date concept and a Month concept are both
temporal, but engines need to distinguish between them.

Used in BusinessConcept.metadata under MetadataKeys.TEMPORAL.

FROZEN. Do not add members without architectural review.
"""

from enum import StrEnum


class TemporalType(StrEnum):
    """Classification of time-related business concepts."""

    DATE = "date"
    """A specific calendar date (e.g., Order Date, Invoice Date)."""

    MONTH = "month"
    """A calendar or fiscal month."""

    QUARTER = "quarter"
    """A fiscal or calendar quarter."""

    YEAR = "year"
    """A fiscal or calendar year."""

    WEEK = "week"
    """A calendar or fiscal week."""

    TIMESTAMP = "timestamp"
    """A precise point in time with date and time components."""

    DURATION = "duration"
    """A span of time (e.g., Lead Time, Processing Time, Age)."""

    CUSTOM = "custom"
    """A non-standard time period (e.g., Fiscal Period, Campaign Window,
    Academic Semester, Rolling 30 Days)."""