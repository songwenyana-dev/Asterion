"""
Discovery Reasoning Builder — Translates Discovery Engine output
into canonical ReasoningSteps.

This module defines DiscoveryReasoningBuilder.

The Discovery Engine's current public contract contains classifications
and measurements rather than explicit reasoning. Column categories
(numeric, categorical, datetime, identifiers) are data characteristics,
not reasoning claims.

ReasoningBuilders translate an engine's reasoning contract into
canonical ReasoningSteps. Since the Discovery Engine currently
exposes no reasoning contract, this translator intentionally
returns no steps.

Higher-level engines may later use these classifications as inputs
to produce explicit reasoning. If the Discovery Engine later produces
explicit discoveries (e.g., "Column X appears to be a strong predictor
of Column Y"), those will be translated here without interpretation,
following the same frozen principles as the other reasoning builders.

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


class DiscoveryReasoningBuilder(ReasoningBuilder):
    """Translates Discovery Engine output into ReasoningSteps.

    Currently returns no steps. The Discovery Engine classifies
    columns; it does not produce reasoning claims. When the engine
    evolves to produce explicit discoveries, this translator will
    map them following the reference pattern.
    """

    ENGINE_NAME = "DiscoveryEngine"

    def build(
        self,
        engine_output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Convert discovery output into ReasoningSteps.

        Returns an empty tuple. Column classifications are data
        characteristics, not reasoning. Higher-level engines may
        later use these classifications as inputs to produce
        explicit reasoning.
        """
        _ = engine_output
        return ()