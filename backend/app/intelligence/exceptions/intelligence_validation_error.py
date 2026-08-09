"""
Intelligence Validation Error — Raised when an IntelligenceReport
cannot be constructed due to validation failure.

This module defines IntelligenceValidationError, the domain-specific
exception for Intelligence validation failures.
"""


class IntelligenceValidationError(Exception):
    """Raised when an IntelligenceReport fails validation.

    Indicates that a generated summary does not satisfy the
    Intelligence domain's traceability requirements.
    """