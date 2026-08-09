"""
Analysis Execution — Immutable transport object for engine outputs.

This module defines AnalysisExecution, the canonical output of the
analysis layer. It carries the raw outputs from all analytical
engines without behavior, orchestration, or report logic.

It exists solely to transport engine outputs to the reasoning
subsystem without coupling the orchestrator to reasoning internals.

FROZEN. Do not add methods, orchestration logic, or report rendering.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class AnalysisExecution:
    """Immutable collection of raw engine outputs.

    Each field is the raw output dict from one analytical engine.
    Fields may be None if the engine did not run or produced no output.
    """

    optimization: Mapping[str, Any] | None = None
    """Raw output from the Optimization Engine."""

    forecasting: Mapping[str, Any] | None = None
    """Raw output from the Forecasting Engine."""

    statistics: Mapping[str, Any] | None = None
    """Raw output from the Statistics Engine."""

    discovery: Mapping[str, Any] | None = None
    """Raw output from the Discovery Engine."""

    intelligence: Mapping[str, Any] | None = None
    """Raw output from the Intelligence Engine."""