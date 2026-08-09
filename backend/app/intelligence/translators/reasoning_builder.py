"""
Reasoning Builder — Protocol for converting engine outputs into
canonical ReasoningSteps.

This module defines ReasoningBuilder, the Protocol that every
engine-specific translator must satisfy.

Each translator converts one engine's output format into the
canonical ReasoningStep language. The IntelligenceEngine delegates
to translators; it never creates ReasoningSteps directly.

FROZEN. The protocol is stable. New engines only require new
translators, never changes to the IntelligenceEngine.
"""

from collections.abc import Mapping
from typing import Any, Protocol, runtime_checkable

from app.reasoning.model.reasoning_step import ReasoningStep


@runtime_checkable
class ReasoningBuilder(Protocol):
    """Converts an engine's output into canonical ReasoningSteps.

    Each engine (Optimization, Forecasting, Discovery, Statistics)
    has its own translator implementing this protocol. Translators
    own the knowledge of their engine's output format.

    Engine outputs are expected to be structured mappings. If
    future engines produce dedicated domain objects instead of
    dictionaries, this protocol can be refined.
    """

    def build(
        self,
        engine_output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Convert engine output into ReasoningSteps.

        Args:
            engine_output: The structured output from an analytical
                engine. The translator owns the knowledge of this
                format.

        Returns:
            Canonical ReasoningSteps in the order they should appear
            in the trace. May be empty if the engine produced no
            reportable output.
        """
        ...