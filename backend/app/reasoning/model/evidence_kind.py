"""
Evidence Kind — The semantic categories of evidence.

This module defines EvidenceKind, the immutable vocabulary for
classifying what kind of support a piece of evidence represents.

Evidence kinds describe the nature of the evidence, not the engine
or algorithm that produced it. They are stable across all current
and future analytical capabilities.

Design invariants:
    - Evidence kinds describe what evidence represents, not how
      it was produced.
    - Engine names (Forecast, Optimization, Knowledge Layer) are
      not evidence kinds. They are sources recorded on Evidence.
    - Kinds are semantic, not algorithmic. A future causal engine,
      simulation engine, or LLM should use these same categories.
    - Evidence is factual. Patterns, trends, and conclusions are
      assertions, not evidence.
"""

from enum import StrEnum


class EvidenceKind(StrEnum):
    """The semantic categories of evidence supporting an assertion.

    Each kind answers: "What type of support is this?"
        MEASUREMENT:    A quantitative observation or statistic.
        CONCEPT:        A semantic match from the Knowledge Layer.
        RELATIONSHIP:   A known or discovered semantic connection.
        MODEL_RESULT:   Output from an analytical or optimization model.
        CONSTRAINT:     A limitation discovered or imposed.
        ASSUMPTION:     An explicit assumption made during reasoning.
        RULE:           A deterministic business or domain rule.
    """

    MEASUREMENT = "measurement"
    """A quantitative observation or statistical result.

    Examples:
        Correlation coefficient = 0.81
        Mean revenue = R2.4M
        Row count = 48
        Forecast accuracy = 94%
        Coefficient of variation = 0.03
    """

    CONCEPT = "concept"
    """A semantic match from the Knowledge Layer.

    Examples:
        Column 'Revenue' matched to finance.revenue
        Column 'Region' matched to geo.region
        Semantic type: METRIC, ENTITY, CONSTRAINT
    """

    RELATIONSHIP = "relationship"
    """A known or discovered semantic connection between concepts.

    Examples:
        Profit DERIVED_FROM Revenue
        Customer BELONGS_TO Region
        Marketing Spend ASSOCIATED_WITH Revenue
    """

    MODEL_RESULT = "model_result"
    """Output from an analytical, statistical, or optimization model.

    Broader than 'forecast' or 'optimization'. Covers any model
    result that supports an assertion.

    Examples:
        Optimization solution (objective value, decision variables)
        Forecast projection (point estimate, confidence interval)
        Regression coefficients
        Cluster assignment
        Anomaly detection result
    """

    CONSTRAINT = "constraint"
    """A limitation discovered in data or imposed by business rules.

    Examples:
        Budget ≤ R10M
        Inventory capacity = 5,000 units
        Missing data for Region C (only 6 of 48 periods)
        Marketing Spend cannot exceed 15% of Revenue
    """

    ASSUMPTION = "assumption"
    """An explicit assumption made during reasoning.

    Assumptions are not facts. They are conditions that Asterion
    accepts as true for the purpose of analysis.

    Examples:
        Market conditions remain stable.
        Historical relationships continue into the forecast period.
        Inflation remains constant at current rates.
    """

    RULE = "rule"
    """A deterministic business or domain rule.

    Rules are always true within their defined scope. They are not
    discovered; they are defined or applied.

    Examples:
        Profit = Revenue − Cost
        VAT = 15% of Revenue
        Customer ID must be unique
        Shipping cost is weight-based
    """