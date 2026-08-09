"""
Report Id Generator — Protocol for generating IntelligenceReport identifiers.

This module defines ReportIdGenerator, the Protocol that every
report ID generator must satisfy.

Identity generation is a separate responsibility from report
construction. The builder delegates ID creation to this protocol.

FROZEN. The protocol is stable. Implementations may vary
(UUID, sequential, business-keyed) without changing the builder.
"""

from typing import Protocol, runtime_checkable


@runtime_checkable
class ReportIdGenerator(Protocol):
    """Generates unique identifiers for IntelligenceReports."""

    def generate(self) -> str:
        """Generate a unique report identifier.

        Returns:
            A string suitable for use as an IntelligenceReport.id.
        """
        ...