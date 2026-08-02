"""
Domain — Business domains for organizing concepts.

This module defines the Domain enum, which categorizes business
concepts by their functional area. Domains help organize the
catalog, enable domain-scoped discovery, and provide context
for engines and user interfaces.

Used in BusinessConcept.metadata under MetadataKeys.DOMAIN.

FROZEN. Do not add members without architectural review. A new
domain should only be added when a set of related concepts
genuinely requires it.
"""

from enum import StrEnum


class Domain(StrEnum):
    """Business domain for categorizing concepts."""

    FINANCE = "finance"
    """Financial concepts: revenue, costs, profit, budgets, tax."""

    SALES = "sales"
    """Sales concepts: customers, products, orders, campaigns."""

    MARKETING = "marketing"
    """Marketing concepts: campaigns, leads, acquisition, channels."""

    HUMAN_RESOURCES = "human_resources"
    """HR concepts: employees, salaries, departments, headcount."""

    OPERATIONS = "operations"
    """Operations concepts: inventory, suppliers, production, capacity."""

    TIME = "time"
    """Temporal concepts: dates, months, quarters, years."""

    GEOGRAPHY = "geography"
    """Geographic concepts: countries, regions, cities, branches."""