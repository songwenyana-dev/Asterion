from __future__ import annotations

from typing import Any


class OptimizationReadinessEngine:
    """
    Determines whether a dataset contains a meaningful
    optimization problem before invoking the solver.
    """

    MINIMUM_SCORE = 3.0

    def evaluate(
        self,
        objective: dict,
        variables: dict,
        constraints: dict,
    ) -> dict:

        score = 0.0
        reasons = []

        if objective.get("objective"):
            score += 1.0
        else:
            reasons.append("No optimization objective detected.")

        variable_count = variables.get("count", 0)

        if variable_count >= 2:
            score += 1.0
        elif variable_count == 1:
            score += 0.5
            reasons.append("Only one decision variable detected.")
        else:
            reasons.append("No decision variables detected.")

        constraint_count = constraints.get("count", 0)

        if constraint_count > 0:
            score += 1.0
        else:
            reasons.append("No optimization constraints detected.")
            score -= 1.0

        ready = score >= self.MINIMUM_SCORE

        if ready:
            summary = "Dataset is suitable for optimization."
        else:
            summary = "Dataset is not suitable for optimization."

        return {
            "ready": ready,
            "score": round(score / 3, 2),
            "summary": summary,
            "reasons": reasons,
        }