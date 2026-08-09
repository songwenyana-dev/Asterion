"""
Orchestration Result — Canonical output of the Asterion orchestration layer.

This module defines OrchestrationResult, the immutable result produced
by AsterionOrchestrator. It carries the AnalysisExecution (engine outputs)
and the Dashboard (presentation artifact) as sibling consumers.

FROZEN. Add new fields as the platform evolves without changing the
process() signature.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from app.value_objects.analysis_execution import AnalysisExecution


@dataclass(frozen=True, slots=True)
class OrchestrationResult:
    """Complete output of an orchestration run.

    Carries both the raw engine outputs (for reasoning) and the
    presentation-ready dashboard. These are sibling consumers
    of the analysis phase.
    """

    analysis_execution: AnalysisExecution
    """Raw outputs from all analytical engines."""

    dashboard: Mapping[str, Any] = field(default_factory=dict)
    """Presentation-ready dashboard built by DashboardEngine."""