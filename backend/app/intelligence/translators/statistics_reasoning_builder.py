"""
Statistics Reasoning Builder — Translates Statistics Engine output
into canonical ReasoningSteps.

This module defines StatisticsReasoningBuilder.

The Statistics Engine currently exposes descriptive metrics only.
ReasoningBuilders translate an engine's reasoning contract into
canonical ReasoningSteps. Since the Statistics Engine currently
exposes no reasoning contract, this translator intentionally
returns no steps.

If the Statistics Engine later exposes explicit statistical
observations, those observations will be translated here without
interpretation, following the same frozen principles as the other
reasoning builders.

Translation Principles (FROZEN):
    1. Translator preserves engine output. Never invents.
    2. Translator never reasons. Engine reasoned already.
    3. Translator never interprets. Engine intent is preserved.
    4. Translator ignores engine internals.
    5. Translator ignores presentation artifacts.
    6. Confidence comes from the engine or is 0.0.
    7. Every step records its producer.
    8. IDs are deterministic and traceable.
    9. Titles and messages preserve engine wording. The translator
       may concatenate engine fields; it may not narrate them.
"""

from collections.abc import Mapping
from typing import Any

from app.reasoning.model.reasoning_step import ReasoningStep
from .reasoning_builder import ReasoningBuilder


class StatisticsReasoningBuilder(ReasoningBuilder):
    """Translates Statistics Engine output into ReasoningSteps.

    Currently returns no steps. Descriptive statistics are measurements,
    not reasoning. When the engine evolves to produce explicit
    observations, this translator will map them following the reference
    pattern established by Optimization and Forecasting.
    """

    ENGINE_NAME = "StatisticsEngine"

    def build(
        self,
        engine_output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Convert statistics output into ReasoningSteps.

        Returns an empty tuple. Descriptive statistics are data,
        not reasoning. Reasoning may later be synthesized by
        higher-level engines from these metrics.
        """
        _ = engine_output
        return ()