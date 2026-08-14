"""
Forecasting Reasoning Builder — Translates Forecasting Engine output
into canonical ReasoningSteps.

This module defines ForecastingReasoningBuilder, a deterministic
adapter that converts the Forecasting Engine's output into
ReasoningSteps without invention, reinterpretation, or authoring.

Translation Principles (FROZEN):
    1. Translator preserves engine output. Never invents.
    2. Translator never reasons. Forecasting reasoned already.
    3. Translator never interprets. Engine intent is preserved.
    4. Translator ignores presentation artifacts.
    5. Translator ignores engine internals.
    6. Confidence comes from the engine or is 0.0.
    7. Every step records its producer.
    8. IDs are deterministic and traceable.
    9. Titles and messages preserve engine wording. The translator
       may concatenate engine fields; it may not narrate them.

Mapping Specification:
    FROZEN:
        available == False + reason     → EXPLANATION / WARNING
        target (when available)         → ANALYSIS / OBSERVATION
        selection_reasons[]             → EXPLANATION / JUSTIFICATION
        target_confidence               → ReasoningStep.confidence
        business_summary                → Not translated
        method                          → Not translated
        forecast_rmse                   → Not translated
        historical_observations         → Not translated
        forecast_periods                → Not translated

    PHASE 1 (provisional):
        forecast[] → DECISION
        All forecast periods aggregated into a single step.
        Raw engine fields concatenated with |. No labels invented.
        Exact granularity and semantic classification are provisional
        and may evolve after end-to-end pipeline validation.
"""

from collections.abc import Mapping
from typing import Any

from app.reasoning.model.reasoning_stage import ReasoningStage
from app.reasoning.model.reasoning_step import ReasoningStep
from app.reasoning.model.reasoning_step_type import ReasoningStepType
from .reasoning_builder import ReasoningBuilder


class ForecastingReasoningBuilder(ReasoningBuilder):
    """Translates Forecasting Engine output into ReasoningSteps."""

    ENGINE_NAME = "ForecastingEngine"

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build(
        self,
        engine_output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Convert forecasting output into ReasoningSteps.

        Args:
            engine_output: The Forecasting Engine's raw output.

        Returns:
            ReasoningSteps in canonical stage order.
        """
        steps: list[ReasoningStep] = []

        if not engine_output.get("available", False):
            steps.extend(self._translate_failure(engine_output))
            return tuple(steps)

        steps.extend(self._translate_target(engine_output))
        steps.extend(self._translate_selection_reasons(engine_output))
        steps.extend(self._translate_forecast(engine_output))

        return tuple(steps)

    # ------------------------------------------------------------------
    # Translation helpers
    # ------------------------------------------------------------------

    def _translate_target(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate the selected forecasting target into an observation."""
        # Skip if forecast data exists (avoids duplicate Revenue step)
        forecast = output.get("forecast")
        if forecast:
            return ()
    
        target = output.get("target")
        if not isinstance(target, str) or not target:
            return ()

        confidence = output.get("target_confidence", 0.0)
        # Normalize: engine returns percentage (0-100), model expects decimal (0-1)
        if confidence > 1.0:
            confidence = confidence / 100.0

        return (
            self._create_step(
                step_id="forecasting_target_0",
                stage=ReasoningStage.ANALYSIS,
                step_type=ReasoningStepType.OBSERVATION,
                title=target,
                message=target,
                confidence=confidence,
            ),
        )

    def _translate_failure(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate forecasting failure into a warning."""
        steps: list[ReasoningStep] = []

        reason = output.get("reason")
        if isinstance(reason, str) and reason:
            steps.append(
                self._create_step(
                    step_id="forecasting_failure_0",
                    stage=ReasoningStage.EXPLANATION,
                    step_type=ReasoningStepType.WARNING,
                    title="Forecasting unavailable",
                    message=reason,
                    confidence=0.0,
                )
            )

        return tuple(steps)

    def _translate_selection_reasons(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate target selection reasons into justifications."""
        steps: list[ReasoningStep] = []
        reasons = output.get("selection_reasons", [])

        if isinstance(reasons, list):
            for i, reason in enumerate(reasons):
                if isinstance(reason, str) and reason:
                    steps.append(
                        self._create_step(
                            step_id=f"forecasting_reason_{i}",
                            stage=ReasoningStage.EXPLANATION,
                            step_type=ReasoningStepType.JUSTIFICATION,
                            title=reason,
                            message=reason,
                            confidence=0.0,
                        )
                    )

        return tuple(steps)

    def _translate_forecast(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate forecast data into reasoning steps.

        PHASE 1 (provisional):
        All forecast periods aggregated into a single step.
        Raw engine fields concatenated with |. No labels invented.
        No formatting. No narration. Preserves what the engine produced.

        The forecast target serves as the title because it is the only
        engine-provided identifier for the aggregated forecast. No
        translator-authored label is introduced.

        This aggregation strategy is provisional and may change
        after end-to-end pipeline validation.
        """
        forecast = output.get("forecast")
        if not isinstance(forecast, list) or not forecast:
            return ()

        parts: list[str] = []
        for period in forecast:
            if isinstance(period, dict):
                fields = tuple(
                    str(value)
                    for value in (
                        period.get("period"),
                        period.get("prediction"),
                        period.get("lower_bound"),
                        period.get("upper_bound"),
                    )
                    if value is not None
                )
                if fields:
                    parts.append(" | ".join(fields))

        if not parts:
            return ()

        message = " | ".join(parts)
        target = output.get("target", "")

        return (
            self._create_step(
                step_id="forecasting_forecast_0",
                stage=ReasoningStage.DECISION,
                step_type=ReasoningStepType.RECOMMENDATION,
                title=str(target),
                message=message,
                confidence=0.0,
            ),
        )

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