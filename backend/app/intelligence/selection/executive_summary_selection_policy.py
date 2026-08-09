"""
Executive Summary Selection Policy — Selects key steps for the executive summary.
"""

from app.reasoning.model.reasoning_step import ReasoningStep
from app.reasoning.model.reasoning_step_type import ReasoningStepType
from app.reasoning.model.reasoning_trace import ReasoningTrace
from app.intelligence.selection.summary_selection_policy import SummarySelectionPolicy


class ExecutiveSummarySelectionPolicy(SummarySelectionPolicy):
    """Selects RECOMMENDATION and WARNING steps for executive summaries."""

    _IMPORTANT_TYPES = frozenset({
        ReasoningStepType.RECOMMENDATION,
        ReasoningStepType.WARNING,
    })

    def select(
        self,
        reasoning_trace: ReasoningTrace,
    ) -> tuple[ReasoningStep, ...]:
        return tuple(
            step
            for step in reasoning_trace.steps
            if step.type in self._IMPORTANT_TYPES
        )