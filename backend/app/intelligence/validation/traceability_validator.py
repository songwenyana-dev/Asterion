"""
Traceability Validator — Protocol for validating summary traceability.

This module defines TraceabilityValidator, the Protocol that every
traceability validator must satisfy.

A validator verifies that a generated summary satisfies the
Intelligence domain's traceability requirements. Phase 1 enforces
structural traceability. Phase 2 will enforce semantic traceability
once summaries become structured value objects.

FROZEN. The protocol is stable. Concrete implementations may
evolve from structural to semantic validation without changing
this contract.
"""

from typing import Protocol, runtime_checkable

from app.core.validation.validation_result import ValidationResult
from app.reasoning.model.reasoning_trace import ReasoningTrace


@runtime_checkable
class TraceabilityValidator(Protocol):
    """Validates that a summary satisfies traceability requirements.

    The validator checks that a generated summary is supported by
    the reasoning trace it claims to summarize. Phase 1 enforces
    structural traceability (deterministic rules). Phase 2 will
    enforce semantic traceability once summaries are structured.

    The validator does not generate content, repair summaries, or
    decide policy. It only produces a ValidationResult describing
    what passed or failed.
    """

    def validate(
        self,
        summary: str,
        reasoning_trace: ReasoningTrace,
    ) -> ValidationResult:
        """Validate that the summary is traceable to the reasoning trace.

        Args:
            summary: The generated summary to validate.
            reasoning_trace: The reasoning chain the summary claims
                             to summarize.

        Returns:
            A ValidationResult indicating whether the summary
            satisfies traceability requirements, with human-readable
            violations if it does not.
        """
        ...