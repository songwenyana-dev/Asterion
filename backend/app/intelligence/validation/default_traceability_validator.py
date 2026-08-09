"""
Default Traceability Validator — Structural traceability validation.

This module defines DefaultTraceabilityValidator, the first concrete
implementation of TraceabilityValidator. It enforces structural
traceability using only what the current reasoning model can prove.

Phase 1 validates only the structural traceability requirements
that can be deterministically verified using the current domain
model.

Phase 2 will introduce richer validation when summaries become
structured value objects with explicit ReasoningStep references.

This validator does NOT perform NLP, keyword detection, regex
extraction, or concept rediscovery. Knowledge owns meaning.
Reasoning owns claims. The validator only checks structural
consistency between artifacts the system already produces.
"""

from app.core.validation.validation_result import ValidationResult
from app.reasoning.model.reasoning_trace import ReasoningTrace
from .traceability_validator import TraceabilityValidator


class DefaultTraceabilityValidator(TraceabilityValidator):
    """Validates structural traceability of a summary against a trace.

    Enforces only what the current reasoning model can prove:
        - Summary is non-empty.
        - The reasoning trace is trusted to satisfy its own invariants
          (minimum one step, canonical stage order, acyclic dependencies).

    Does not perform semantic analysis, keyword detection, or
    concept rediscovery. Those belong to Phase 2 when summaries
    carry structured references to ReasoningSteps.
    """

    def validate(
        self,
        summary: str,
        reasoning_trace: ReasoningTrace,
    ) -> ValidationResult:
        """Validate structural traceability.

        Ensures the generated summary artifact satisfies the minimum
        structural requirements for traceability validation.

        Args:
            summary: The generated summary to validate.
            reasoning_trace: The reasoning chain to validate against.
                             Trusted to satisfy its own invariants.

        Returns:
            ValidationResult with violations if any rules fail.
        """
        violations: list[str] = []

        # --- Summary must not be empty -------------------------------
        if not summary or not summary.strip():
            violations.append(
                "Summary is empty. An executive summary must contain "
                "a synthesis of the reasoning trace."
            )

        return ValidationResult(
            is_valid=len(violations) == 0,
            violations=tuple(violations),
        )