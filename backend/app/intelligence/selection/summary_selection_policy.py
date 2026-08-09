"""
Summary Selection Policy — Protocol for selecting which ReasoningSteps
to include in an executive summary.

This module defines SummarySelectionPolicy, the Protocol that every
selection policy must satisfy.

A selection policy decides which steps from a ReasoningTrace are
significant enough to appear in an executive summary. It is pure
policy: it selects, it does not generate, compress, or render.

Different policies may select different subsets:
    - ExecutiveSelectionPolicy: recommendations + warnings
    - ComprehensiveSelectionPolicy: all steps
    - ObservationsOnlyPolicy: observations only
    - CustomSelectionPolicy: caller-defined criteria

FROZEN. The protocol is stable. Policies are swappable without
changing the generator.
"""

from typing import Protocol, runtime_checkable

from app.reasoning.model.reasoning_step import ReasoningStep
from app.reasoning.model.reasoning_trace import ReasoningTrace


@runtime_checkable
class SummarySelectionPolicy(Protocol):
    """Selects which ReasoningSteps to include in a summary.

    A selection policy owns the decision about what matters.
    The generator owns synthesis. These are different responsibilities.
    """

    def select(
        self,
        reasoning_trace: ReasoningTrace,
    ) -> tuple[ReasoningStep, ...]:
        """Select steps from the trace for inclusion in a summary.

        Args:
            reasoning_trace: The complete reasoning chain.

        Returns:
            The selected steps in their original trace order.
            May be empty if no steps meet the policy criteria.
        """
        ...