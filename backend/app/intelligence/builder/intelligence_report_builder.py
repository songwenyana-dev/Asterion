"""
Intelligence Report Builder — Protocol for constructing IntelligenceReports.

This module defines IntelligenceReportBuilder, the Protocol that
every report builder must satisfy.

A builder coordinates collaborators to produce a valid
IntelligenceReport from a ReasoningTrace. It does not generate
summaries, validate traceability, or create identifiers itself.

The builder trusts that the supplied ReasoningTrace satisfies all
Reasoning domain invariants. It does not revalidate the reasoning
model.

FROZEN. The protocol is stable. Implementations may vary in their
validation failure policy (raise, log, return partial, retry)
without changing consumers.
"""

from typing import Protocol, runtime_checkable

from app.reasoning.model.reasoning_trace import ReasoningTrace
from ..intelligence_report import IntelligenceReport


@runtime_checkable
class IntelligenceReportBuilder(Protocol):
    """Constructs an IntelligenceReport from a ReasoningTrace."""

    def build(
        self,
        reasoning_trace: ReasoningTrace,
    ) -> IntelligenceReport:
        """Build an IntelligenceReport from a reasoning trace.

        Args:
            reasoning_trace: The complete reasoning chain, assumed
                to satisfy all Reasoning domain invariants.

        Returns:
            A valid IntelligenceReport with a synthesized summary.
        """
        ...