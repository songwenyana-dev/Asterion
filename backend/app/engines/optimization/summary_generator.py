from __future__ import annotations


class SummaryGenerator:
    """
    Produces an executive optimization summary.
    """

    def generate(
        self,
        objective: dict,
        solution: dict,
        constraints: list[dict],
    ) -> dict:

        if not solution["success"]:

            return {
                "objective": objective["objective"],
                "direction": objective["direction"],
                "business_summary": (
                    "Optimization could not identify a feasible solution."
                ),
                "expected_impact": (
                    "No measurable business impact can be estimated."
                ),
                "confidence": objective["confidence"],
            }

        direction = objective["direction"]

        direction_gerund = (
            direction[:-1] + "ing"
            if direction.endswith("e")
            else direction + "ing"
        )

        return {
            "objective": objective["objective"],
            "direction": objective["direction"],
            "business_summary": (
                f"Asterion successfully identified an optimal strategy for "
                f"{direction_gerund} "
                f"{objective['objective']}."
            ),
            "expected_impact": (
                f"The optimization satisfied "
                f"{len(constraints)} detected business constraint(s) while "
                f"producing an optimal objective value of "
                f"{solution['objective_value']}."
            ),
            "confidence": objective["confidence"],
        }