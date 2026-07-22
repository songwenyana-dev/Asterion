from __future__ import annotations

from typing import Any

import numpy as np
from scipy.optimize import linprog


class OptimizationSolver:
    """
    Solves linear optimization problems using SciPy.

    The solver receives outputs from the ObjectiveDetector,
    VariableSelector and ConstraintDetector.
    """

    def solve(
        self,
        objective: dict,
        variables: list[dict],
        constraints: list[dict],
    ) -> dict[str, Any]:

        if not variables:

            return {
                "success": False,
                "status": "No decision variables detected.",
                "objective_value": None,
                "decision_variables": {},
                "slack": [],
                "message": "Optimization could not be performed.",
            }

        n = len(variables)

        # Default objective coefficients.
        #
        # In v1 every decision variable contributes equally.
        # In v2 these coefficients will be inferred from the
        # dataset using correlation, regression and business
        # heuristics.

        c = np.ones(n, dtype=float)

        if objective["direction"] == "maximize":
            c = -c

        A = []
        b = []

        for constraint in constraints:

            coeffs = constraint["coefficients"]

            if len(coeffs) != n:
                continue

            A.append(coeffs)
            b.append(constraint["bound"])

        bounds = []

        for variable in variables:

            bounds.append(
                (
                    variable.get("lower_bound", 0.0),
                    variable.get("upper_bound"),
                )
            )

        result = linprog(
            c=c,
            A_ub=A if A else None,
            b_ub=b if b else None,
            bounds=bounds,
            method="highs",
        )

        if not result.success:

            return {
                "success": False,
                "status": result.status,
                "objective_value": None,
                "decision_variables": {},
                "slack": [],
                "message": result.message,
            }

        objective_value = float(result.fun)

        if objective["direction"] == "maximize":
            objective_value *= -1

        decision_variables = {
            variables[i]["name"]: round(float(result.x[i]), 4)
            for i in range(n)
        }

        slack = (
            result.slack.tolist()
            if hasattr(result, "slack")
            else []
        )

        return {
            "success": True,
            "status": "Optimal",
            "objective_value": round(objective_value, 4),
            "decision_variables": decision_variables,
            "slack": [
                round(float(value), 4)
                for value in slack
            ],
            "message": "Optimization completed successfully.",
        }