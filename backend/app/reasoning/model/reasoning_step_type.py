"""
Reasoning Step Type — The kinds of assertions Asterion can make.

This module defines ReasoningStepType, the immutable vocabulary for
classifying what kind of reasoning a single step represents.

Step types describe the nature of an assertion, not the engine that
produced it. They are stable across all current and future engines.

These step types intentionally form a small, closed vocabulary.
New reasoning capabilities should express themselves using these
types rather than introducing new ones.

Design invariants:
    - Step types describe reasoning, never implementation.
    - Engine outputs (forecast, optimization, correlation) are not
      step types. They are evidence that supports step types.
    - Step types are mutually exclusive within a single step.
    - The vocabulary must survive new engines (LLM, causal inference,
      simulation, multi-agent planning) without change.
    - Step types must not duplicate stage names.
    - Every reasoning step should remain understandable without
      requiring knowledge of the producing engine.
"""

from enum import StrEnum


class ReasoningStepType(StrEnum):
    """The kinds of assertions Asterion can make during reasoning.

    Each step type answers a different question about what happened:
        OBSERVATION:    What do we see?
        INFERENCE:      What does it mean?
        HYPOTHESIS:     What might be true or worth exploring?
        RECOMMENDATION: What should we do?
        JUSTIFICATION:  Why should we believe this?
        WARNING:        What are the risks or limitations?

    These types are timeless. Every engine — statistical, knowledge,
    optimization, forecasting, future AI copilots — expresses its
    output through these same six types.
    """

    OBSERVATION = "observation"
    """A fact derived directly from data, profiling, or engine output.
    
    Examples:
        "Revenue column detected with currency values."
        "Dataset contains 14 numeric variables."
        "Marketing spend is strongly associated with revenue growth."
    """

    INFERENCE = "inference"
    """A conclusion drawn from one or more observations.
    
    Examples:
        "Revenue growth is concentrated in Region A."
        "The dataset belongs to the Finance domain."
        "Marketing spend shows diminishing returns."
    """

    HYPOTHESIS = "hypothesis"
    """A plausible explanation, scenario, or decision alternative that
    requires further evaluation or validation.
    
    Examples:
        "Increasing inventory before December may reduce stockouts."
        "Reducing discounting may improve profit margin."
        "Expanding into Region B may increase market share."
    """

    RECOMMENDATION = "recommendation"
    """A suggested action with expected impact.
    
    Asterion recommends; humans (or downstream systems) decide.
    
    Examples:
        "Increase inventory by 18% before Q4."
        "Reduce discounting by 5%."
        "Allocate marketing budget to Region A."
    """

    JUSTIFICATION = "justification"
    """Evidence, rationale, and traceability supporting a conclusion
    or recommendation.
    
    Examples:
        "Supported by 48 months of historical data."
        "Forecast confidence: 94%."
        "Optimization objective: Maximize Profit."
    """

    WARNING = "warning"
    """A risk, limitation, assumption, or uncertainty.
    
    Examples:
        "Historical data covers only one economic cycle."
        "Customer concentration risk detected."
        "Assumes current market conditions persist."
    """