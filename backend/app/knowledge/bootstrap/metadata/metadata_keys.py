"""
Metadata Keys — Standardized vocabulary for BusinessConcept metadata.

This module defines MetadataKeys, the canonical set of keys used
in the metadata dictionary of every BusinessConcept in the catalog.

Centralizing keys prevents typos ("measure" vs "measurement") and
ensures every engine queries metadata consistently.

FROZEN. Do not add keys without architectural review. Every key
added here becomes a contract that all concepts must satisfy and
all engines may depend on.
"""

from enum import StrEnum


class MetadataKeys(StrEnum):
    """Standard keys for BusinessConcept metadata."""

    DOMAIN = "domain"
    """Business domain this concept belongs to (e.g., FINANCE, SALES)."""

    MEASUREMENT = "measurement"
    """Unit of measurement (e.g., CURRENCY, PERCENTAGE, QUANTITY)."""

    AGGREGATION = "aggregation"
    """Default aggregation method (e.g., SUM, MEAN, COUNT)."""

    IDENTIFIER = "identifier"
    """Whether this concept is an identifier (e.g., CustomerID, OrderID)."""

    TEMPORAL = "temporal"
    """Temporal classification (e.g., DATE, MONTH, TIMESTAMP)."""

    KIND = "kind"
    """Concept kind (e.g., MEASURE, IDENTIFIER, DIMENSION, EVENT)."""