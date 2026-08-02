from __future__ import annotations


class RecommendationGenerator:
    """
    Converts optimization results into business recommendations.
    """

    def generate(
        self,
        objective: dict,
        solution: dict,
    ) -> list[dict]:

        if not solution["success"]:

            return [
                {
                    "title": "Optimization Failed",
                    "description": (
                        "No feasible optimization solution could be found. "
                        "Review the detected constraints and decision variables."
                    ),
                    "priority": "High",
                }
            ]

        recommendations = []

        direction = objective["direction"]

        direction_gerund = (
            direction[:-1] + "ing"
            if direction.endswith("e")
            else direction + "ing"
        )

        recommendations.append(
            {
                "title": f"{direction.title()} {objective['objective']}",
                "description": (
                    f"The optimization engine recommends "
                    f"{direction_gerund} "
                    f"'{objective['objective']}' "
                    f"using the computed decision variables."
                ),
                "priority": "High",
            }
        )

        for variable, value in solution["decision_variables"].items():

            recommendations.append(
                {
                    "title": variable,
                    "description": (
                        f"Recommended allocation for '{variable}' "
                        f"is {value:.2f}."
                    ),
                    "priority": "Medium",
                }
            )

        recommendations.append(
            {
                "title": "Implementation",
                "description": (
                    "Validate the optimization outcome with operational "
                    "stakeholders before deployment."
                ),
                "priority": "Low",
            }
        )

        return recommendations