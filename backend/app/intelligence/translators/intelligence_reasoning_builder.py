"""
Intelligence Reasoning Builder — Translates Intelligence Engine output
into canonical ReasoningSteps.

This module defines IntelligenceReasoningBuilder, a deterministic
adapter that converts the Intelligence Engine's output into
ReasoningSteps without invention, reinterpretation, or authoring.

Translation Principles (FROZEN):
    1. Translator preserves engine output. Never invents.
    2. Translator never reasons. Intelligence reasoned already.
    3. Translator never interprets. Engine intent is preserved.
    4. Translator ignores computed metrics (health_score,
       completeness_percent, ready_for_machine_learning).
    5. Translator ignores presentation artifacts.
    6. Confidence comes from the engine or is 0.0.
    7. Every step records its producer.
    8. IDs are deterministic and traceable.
    9. Titles and messages preserve engine wording. The translator
       may concatenate engine fields; it may not narrate them.

Mapping Specification (FROZEN):
    overall_assessment         → Not translated (computed label)
    recommendations[]          → DECISION / RECOMMENDATION
    dataset_health_score       → Not translated (computed metric)
    completeness_percent       → Not translated (computed metric)
    ready_for_machine_learning → Not translated (computed metric)
"""

from collections.abc import Mapping, Sequence
from typing import Any

from app.reasoning.model.reasoning_stage import ReasoningStage
from app.reasoning.model.reasoning_step import ReasoningStep
from app.reasoning.model.reasoning_step_type import ReasoningStepType
from .reasoning_builder import ReasoningBuilder


class IntelligenceReasoningBuilder(ReasoningBuilder):
    """Translates Intelligence Engine output into ReasoningSteps."""

    ENGINE_NAME = "IntelligenceEngine"

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build(
        self,
        engine_output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Convert intelligence output into ReasoningSteps.

        Args:
            engine_output: The Intelligence Engine's raw output.

        Returns:
            ReasoningSteps in canonical stage order.
        """
        steps: list[ReasoningStep] = []

        steps.extend(self._translate_recommendations(engine_output))

        return tuple(steps)

    # ------------------------------------------------------------------
    # Translation helpers
    # ------------------------------------------------------------------

    def _translate_recommendations(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate recommendations into recommendation steps."""
        steps: list[ReasoningStep] = []
        recommendations = output.get("recommendations", [])

        if isinstance(recommendations, Sequence) and not isinstance(
            recommendations, (str, bytes)
        ):
            for i, rec in enumerate(recommendations):
                if isinstance(rec, str) and rec:
                    steps.append(
                        self._create_step(
                            step_id=f"intelligence_recommendation_{i}",
                            stage=ReasoningStage.DECISION,
                            step_type=ReasoningStepType.RECOMMENDATION,
                            title=rec,
                            message=rec,
                            confidence=0.0,
                        )
                    )

        return tuple(steps)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _create_step(
        self,
        step_id: str,
        stage: ReasoningStage,
        step_type: ReasoningStepType,
        title: str,
        message: str,
        confidence: float,
    ) -> ReasoningStep:
        """Create a ReasoningStep with the engine's producer constant."""
        return ReasoningStep(
            id=step_id,
            stage=stage,
            type=step_type,
            title=title,
            message=message,
            confidence=confidence,
            producer=self.ENGINE_NAME,
        )