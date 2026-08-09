"""
Reasoning Orchestrator — Coordinates all ReasoningBuilders and assembles
a canonical ReasoningTrace.

This module defines ReasoningOrchestrator, the final coordination
layer of the reasoning subsystem. It receives raw engine outputs,
delegates translation to each engine's ReasoningBuilder, concatenates
the resulting ReasoningSteps, and assembles a ReasoningTrace.

The orchestrator coordinates. It does not translate, reason, filter,
deduplicate, sort, or build reports. Those responsibilities belong
to builders, validators, and the Intelligence layer.

Execution order (FROZEN):
    Optimization → Intelligence → Forecasting → Statistics → Discovery

FROZEN. Do not add translation logic, filtering, or report building.
"""

from collections.abc import Mapping
from typing import Any

from app.reasoning.model.reasoning_step import ReasoningStep
from app.reasoning.model.reasoning_trace import ReasoningTrace
from .reasoning_builder import ReasoningBuilder


class ReasoningOrchestrator:
    """Coordinates all ReasoningBuilders into a ReasoningTrace.

    Receives raw engine outputs as mappings, delegates each to its
    corresponding builder, concatenates all resulting ReasoningSteps
    in frozen execution order, and assembles a ReasoningTrace.

    The orchestrator is mechanical. It does not interpret, modify,
    or filter steps. Empty builders (Statistics, Discovery) naturally
    contribute nothing without special handling.
    """

    def __init__(
        self,
        optimization_builder: ReasoningBuilder,
        forecasting_builder: ReasoningBuilder,
        statistics_builder: ReasoningBuilder,
        discovery_builder: ReasoningBuilder,
        intelligence_builder: ReasoningBuilder,
    ) -> None:
        """Initialize with all engine-specific builders.

        Args:
            optimization_builder: Translates Optimization Engine output.
            forecasting_builder: Translates Forecasting Engine output.
            statistics_builder: Translates Statistics Engine output.
            discovery_builder: Translates Discovery Engine output.
            intelligence_builder: Translates Intelligence Engine output.
        """
        self._optimization_builder = optimization_builder
        self._forecasting_builder = forecasting_builder
        self._statistics_builder = statistics_builder
        self._discovery_builder = discovery_builder
        self._intelligence_builder = intelligence_builder

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build(
        self,
        optimization_output: Mapping[str, Any] | None = None,
        forecasting_output: Mapping[str, Any] | None = None,
        statistics_output: Mapping[str, Any] | None = None,
        discovery_output: Mapping[str, Any] | None = None,
        intelligence_output: Mapping[str, Any] | None = None,
        trace_id: str = "",
    ) -> ReasoningTrace:
        """Run all builders and assemble a ReasoningTrace.

        Each engine output is delegated to its corresponding builder.
        Builders that return empty tuples (Statistics, Discovery)
        naturally contribute nothing. Order is frozen.

        Args:
            optimization_output: Raw Optimization Engine output.
            forecasting_output: Raw Forecasting Engine output.
            statistics_output: Raw Statistics Engine output.
            discovery_output: Raw Discovery Engine output.
            intelligence_output: Raw Intelligence Engine output.
            trace_id: Identifier for the assembled trace.

        Returns:
            A ReasoningTrace containing all translated steps in
            canonical execution order.
        """
        steps: list[ReasoningStep] = []

        # Optimization first (UNDERSTANDING → ANALYSIS → EXPLANATION)
        if optimization_output is not None:
            steps.extend(self._optimization_builder.build(optimization_output))

        # Intelligence before Forecasting (DECISION before EXPLANATION)
        if intelligence_output is not None:
            steps.extend(self._intelligence_builder.build(intelligence_output))

        # Forecasting (ANALYSIS → EXPLANATION)
        if forecasting_output is not None:
            steps.extend(self._forecasting_builder.build(forecasting_output))

        # Statistics (empty by design)
        if statistics_output is not None:
            steps.extend(self._statistics_builder.build(statistics_output))
        print("========== STAGE ORDER ==========")
        for s in steps:
            print(f"  {s.producer}: {s.stage.value} ({s.type.value})")
        print("================================")

        # Discovery (empty by design)
        if discovery_output is not None:
            steps.extend(self._discovery_builder.build(discovery_output))

        return ReasoningTrace(
            id=trace_id,
            steps=tuple(steps),
        )