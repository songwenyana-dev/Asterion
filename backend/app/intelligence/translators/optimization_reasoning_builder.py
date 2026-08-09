"""
Optimization Reasoning Builder — Translates Optimization Engine output
into canonical ReasoningSteps.

This module defines OptimizationReasoningBuilder, a deterministic
adapter that converts the Optimization Engine's output into
ReasoningSteps without invention, reinterpretation, or authoring.

Translation Principles (FROZEN):
    1. Translator preserves engine output. Never invents.
    2. Translator never reasons. Optimization reasoned already.
    3. Translator never interprets. Engine intent is preserved.
    4. Translator ignores presentation artifacts.
    5. Translator ignores engine internals.
    6. Confidence comes from the engine or is 0.0. 0.0 means
       "confidence unavailable," not "zero confidence."
    7. Duplicate warnings have precedence. solution.message wins.
    8. Every step records its producer.
    9. IDs are deterministic and traceable within a single translator
       invocation. They are not globally unique across reports.
    10. Titles and messages preserve engine wording. The translator
        may concatenate engine fields; it may not narrate them.

Mapping Specification (FROZEN):
    readiness.ready == False      → UNDERSTANDING / OBSERVATION
    readiness.reasons[]           → UNDERSTANDING / OBSERVATION
    readiness.recommendations[]   → DECISION / RECOMMENDATION
    objective.objective (if any)  → ANALYSIS / OBSERVATION
    objective.reason              → Postponed (engine doesn't separate
                                    business from diagnostic yet)
    solution.success == True      → DECISION / RECOMMENDATION
    solution.success == False     → EXPLANATION / WARNING
    model.model_ready == False    → Only if solution didn't explain
    recommendations[]             → DECISION / RECOMMENDATION
    executive_summary             → Not translated
    Rankings, matrices            → Not translated
"""

from collections.abc import Mapping, Sequence
from typing import Any

from app.reasoning.model.reasoning_stage import ReasoningStage
from app.reasoning.model.reasoning_step import ReasoningStep
from app.reasoning.model.reasoning_step_type import ReasoningStepType
from .reasoning_builder import ReasoningBuilder


class OptimizationReasoningBuilder(ReasoningBuilder):
    """Translates Optimization Engine output into ReasoningSteps.

    Reference implementation for all Intelligence translators.
    """

    ENGINE_NAME = "OptimizationEngine"

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build(
        self,
        engine_output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Convert optimization output into ReasoningSteps.

        Args:
            engine_output: The Optimization Engine's raw output.

        Returns:
            ReasoningSteps in canonical stage order.
        """
        steps: list[ReasoningStep] = []

        steps.extend(self._translate_readiness(engine_output))
        steps.extend(self._translate_objective(engine_output))
        steps.extend(self._translate_solution(engine_output))
        steps.extend(self._translate_recommendations(engine_output))
        steps.extend(self._translate_warnings(engine_output))

        return tuple(steps)

    # ------------------------------------------------------------------
    # Translation helpers
    # ------------------------------------------------------------------

    def _translate_readiness(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate readiness assessment."""
        steps: list[ReasoningStep] = []
        readiness = output.get("readiness", {})

        if readiness.get("ready", True):
            return ()

        summary = readiness.get("summary")
        if isinstance(summary, str) and summary:
            steps.append(
                self._create_step(
                    step_id="optimization_readiness_0",
                    stage=ReasoningStage.UNDERSTANDING,
                    step_type=ReasoningStepType.OBSERVATION,
                    title=summary,
                    message=summary,
                    confidence=0.0,
                )
            )

        reasons = readiness.get("reasons")
        if isinstance(reasons, Sequence) and not isinstance(reasons, (str, bytes)):
            for i, reason in enumerate(reasons):
                if isinstance(reason, str) and reason:
                    steps.append(
                        self._create_step(
                            step_id=f"optimization_readiness_reason_{i}",
                            stage=ReasoningStage.UNDERSTANDING,
                            step_type=ReasoningStepType.OBSERVATION,
                            title=reason,
                            message=reason,
                            confidence=0.0,
                        )
                    )

        recs = readiness.get("recommendations")
        if isinstance(recs, Sequence) and not isinstance(recs, (str, bytes)):
            for i, rec in enumerate(recs):
                if isinstance(rec, str) and rec:
                    steps.append(
                        self._create_step(
                            step_id=f"optimization_readiness_rec_{i}",
                            stage=ReasoningStage.DECISION,
                            step_type=ReasoningStepType.RECOMMENDATION,
                            title=rec,
                            message=rec,
                            confidence=0.0,
                        )
                    )

        return tuple(steps)

    def _translate_objective(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate detected optimization objective."""
        objective = output.get("objective", {})
        obj_name = objective.get("objective")

        if not isinstance(obj_name, str) or not obj_name:
            return ()

        confidence = objective.get("confidence", 0.0)

        return (
            self._create_step(
                step_id="optimization_objective_0",
                stage=ReasoningStage.ANALYSIS,
                step_type=ReasoningStepType.OBSERVATION,
                title=obj_name,
                message=obj_name,
                confidence=confidence,
            ),
        )

    def _translate_solution(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate solution outcome."""
        solution = output.get("solution", {})

        if not solution.get("success", False):
            return ()

        status = solution.get("status", "")
        sol_message = solution.get("message", "")

        if not status and not sol_message:
            return ()

        if isinstance(status, str) and isinstance(sol_message, str):
            if status and sol_message:
                title = f"Optimization solution: {status}"
                message = sol_message
            else:
                text = status or sol_message
                title = text
                message = text
        else:
            return ()

        return (
            self._create_step(
                step_id="optimization_solution_0",
                stage=ReasoningStage.DECISION,
                step_type=ReasoningStepType.RECOMMENDATION,
                title=title,
                message=message,
                confidence=0.0,
            ),
        )

    def _translate_recommendations(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate explicit recommendations from engine output."""
        steps: list[ReasoningStep] = []
        recommendations = output.get("recommendations", [])

        if isinstance(recommendations, Sequence) and not isinstance(
            recommendations, (str, bytes)
        ):
            for i, rec in enumerate(recommendations):
                if isinstance(rec, Mapping):
                    title = rec.get("title", "")
                    description = rec.get("description", "")
                    priority = rec.get("priority", "")

                    # Skip low-priority implementation notes
                    if priority == "Low" and "Implementation" in title:
                        continue

                    # Skip raw variable name entries
                    if title in ("Marketing_Spend", "Profit", "Units_Sold", "Cost"):
                        continue

                    # Use description as title when available
                    display_title = description if description else title

                    if display_title:
                        steps.append(
                            self._create_step(
                                step_id=f"optimization_recommendation_{i}",
                                stage=ReasoningStage.DECISION,
                                step_type=ReasoningStepType.RECOMMENDATION,
                                title=display_title,
                                message=description or title,
                                confidence=0.0,
                            )
                        )

        return tuple(steps)

    def _translate_warnings(
        self,
        output: Mapping[str, Any],
    ) -> tuple[ReasoningStep, ...]:
        """Translate optimization failure into a warning."""
        solution = output.get("solution", {})
    
        # Only warn on failure
        if solution.get("success", False):
            return ()

        message = solution.get("message")
        if isinstance(message, str) and message:
            return (
                self._create_step(
                    step_id="optimization_warning_0",
                    stage=ReasoningStage.EXPLANATION,
                    step_type=ReasoningStepType.WARNING,
                    title=message,
                    message=message,
                    confidence=0.0,
                ),
            
            )

        model = output.get("model", {})
        if model.get("model_ready") is False:
            model_msg = model.get("optimization_type")
            if isinstance(model_msg, str) and model_msg:
                return (
                    self._create_step(
                        step_id="optimization_warning_0",
                        stage=ReasoningStage.EXPLANATION,
                        step_type=ReasoningStepType.WARNING,
                        title=model_msg,
                        message=model_msg,
                        confidence=0.0,
                    ),

                )

        return ()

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
        """Create a ReasoningStep with the engine's producer constant.

        confidence must be explicitly provided by each translation
        helper. 0.0 means "confidence unavailable," not "zero confidence."
        """
        return ReasoningStep(
            id=step_id,
            stage=stage,
            type=step_type,
            title=title,
            message=message,
            confidence=confidence,
            producer=self.ENGINE_NAME,
        )