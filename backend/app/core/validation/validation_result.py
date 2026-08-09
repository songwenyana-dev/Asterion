"""
Validation Result — The immutable outcome of a validation operation.

This module defines ValidationResult, a foundational value object
representing the outcome of validating something against a set of
domain invariants.

It communicates *that* validation succeeded or failed. It does not
communicate *how* validation was performed or *what should happen*
after validation. Those concerns belong to validators, policies,
and orchestration layers.

Design invariants:
    - is_valid is True if and only if violations is empty.
    - Every violation is a non-empty, normalized, human-readable
      description.
    - The object never contains contradictory state.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ValidationResult:
    """The immutable outcome of a validation operation.

    Represents whether validation passed or failed, and if it
    failed, what violations were found.

    This is a foundational value object, not tied to any specific
    domain. It can be reused by traceability validators, knowledge
    validators, business rule validators, dataset validators,
    optimization model validators, and forecast validators.
    """

    is_valid: bool
    """True if validation passed (no violations found)."""

    violations: tuple[str, ...] = field(default_factory=tuple)
    """Human-readable descriptions of validation failures.

    Empty when is_valid is True. Each violation describes one
    specific way the subject failed validation. All violations
    are normalized (whitespace stripped) and non-empty.
    """

    def __post_init__(self) -> None:
        """Enforce invariants and normalize on construction."""
        # --- Normalize violations ------------------------------------
        normalized = tuple(
            violation.strip() for violation in self.violations
        )

        # --- Reject empty violations ---------------------------------
        if any(not violation for violation in normalized):
            raise ValueError(
                "Violations cannot contain empty descriptions. "
                "Every violation must be a non-empty, human-readable "
                "explanation of what failed."
            )

        object.__setattr__(self, "violations", normalized)

        # --- Enforce consistency -------------------------------------
        if self.is_valid and self.violations:
            raise ValueError(
                "is_valid is True but violations were provided. "
                "A valid result must have no violations."
            )

        if not self.is_valid and not self.violations:
            raise ValueError(
                "is_valid is False but no violations were provided. "
                "An invalid result must explain what failed."
            )