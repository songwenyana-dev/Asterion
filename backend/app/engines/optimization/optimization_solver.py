from __future__ import annotations

from typing import Any

import numpy as np
from scipy.optimize import linprog


class OptimizationSolver:
    """
    Solves linear optimization problems using SciPy.

    The solver receives a solver-ready model produced by
    ModelBuilder, which itself consumes the compiled objective
    function from ObjectiveFunctionBuilder and the compiled
    constraint matrix from ConstraintMatrixBuilder.
    """

    def solve(
        self,
        model: dict,
    ) -> dict:

        objective_function = model["objective_function"]

        variables = model["variables"]["variables"]

        objective_vector = model["objective_vector"]

        constraint_matrix = model["constraint_matrix"]

        constraint_bounds = model["constraint_bounds"]

        variable_bounds = model["variable_bounds"]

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

        result = linprog(
            c=objective_vector,
            A_ub=constraint_matrix,
            b_ub=constraint_bounds,
            bounds=variable_bounds,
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

        objective_value = (
            -result.fun
            if objective_function["direction"] == "maximize"
            else result.fun
        )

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