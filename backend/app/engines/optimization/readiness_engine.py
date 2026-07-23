from __future__ import annotations

from typing import Any


class OptimizationReadinessEngine:
    """
    Determines whether a dataset contains a meaningful
    optimization problem before invoking the solver.
    """

    MINIMUM_SCORE = 3.0

    MAXIMUM_SCORE = 100.0

    def evaluate(
        self,
        objective: dict,
        variables: dict,
        constraints: dict,
    ) -> dict:

        score = 0.0

        reasons = []

        strengths = []

        recommendations = []

        applicable_methods = []

        if objective.get("objective"):

            score += 30

            strengths.append(
                "Optimization objective detected."
            )

        else:

            reasons.append(
                "No optimization objective detected."
            )

            recommendations.append(
                "Provide a measurable business objective such as Profit, Cost, Revenue or Production."
            )

        variable_count = variables.get("count", 0)

        if variable_count >= 2:

            score += 30

            strengths.append(
                f"{variable_count} decision variables detected."
            )

        elif variable_count == 1:

            score += 15

            reasons.append(
                "Only one decision variable detected."
            )

            recommendations.append(
                "Introduce additional controllable decision variables."
            )

        else:

            reasons.append(
                "No decision variables detected."
            )

            recommendations.append(
                "Identify variables the business can actively optimize."
            )

        constraint_count = constraints.get("count", 0)

        if constraint_count >= 2:

            score += 40

            strengths.append(
                f"{constraint_count} optimization constraints detected."
            )

        elif constraint_count == 1:

            score += 20

            reasons.append(
                "Only one optimization constraint detected."
            )

            recommendations.append(
                "Model additional business constraints to improve optimization quality."
            )

        else:

            reasons.append(
                "No optimization constraints detected."
            )

            recommendations.append(
                "Add operational, financial or resource constraints."
            )

        normalized_score = min(
            100.0,
            max(0.0, score)
        )

        ready = normalized_score >= 80.0

        if ready:

            summary = (
                "Dataset is suitable for optimization."
            )

        else:

            summary = (
                "Dataset requires additional business structure before optimization."
            )

        if variable_count >= 2 and constraint_count >= 2:

            applicable_methods.extend(
                [
                    "Linear Programming",
                    "Mixed Integer Programming",
                ]
            )

        elif variable_count >= 1:

            applicable_methods.append(
                "Scenario Analysis"
            )

        return {
            "ready": ready,
            "score": round(normalized_score / 100, 2),
            "summary": summary,
            "strengths": strengths,
            "reasons": reasons,
            "recommendations": recommendations,
            "applicable_methods": applicable_methods,
        }