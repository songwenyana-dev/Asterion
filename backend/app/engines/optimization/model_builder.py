from __future__ import annotations

import pandas as pd


class OptimizationModelBuilder:
    """
    Constructs an optimization model from the outputs of the
    detection engines.

    Responsibilities
    ----------------
    - Build the mathematical objective.
    - Build decision variables.
    - Build constraints.
    - Infer optimization family.
    - Produce a solver-ready model.
    """

    def build(
        self,
        dataframe: pd.DataFrame,
        objective: dict,
        variables: dict,
        constraints: dict,
    ) -> dict:

        optimization_type = self._infer_problem_type(
            objective,
            variables,
            constraints,
        )

        solver = self._select_solver(
            optimization_type,
        )

        model_ready = self._validate_model(
            objective=objective,
            variables=variables,
            constraints=constraints,
        )

        variable_bounds = self._build_variable_bounds(
            variables,
        )

        objective_vector = self._build_objective_vector(
            objective=objective,
            variables=variables,
        )

        constraint_matrix = self._build_constraint_matrix(
            constraints,
        )

        constraint_bounds = self._build_constraint_bounds(
            constraints,
        )

        variable_names = self._build_variable_names(
            variables,
        )

        return {
            "objective": objective,
            "variables": variables,
            "constraints": constraints,
            "optimization_type": optimization_type,
            "solver": solver,
            "model_ready": model_ready,
            "variable_names": variable_names,
            "variable_bounds": variable_bounds,
            "objective_vector": objective_vector,
            "constraint_matrix": constraint_matrix,
            "constraint_bounds": constraint_bounds,
        }

    def _infer_problem_type(
        self,
        objective: dict,
        variables: dict,
        constraints: dict,
    ) -> str:

        variable_count = variables.get("count", 0)

        constraint_count = constraints.get("count", 0)

        direction = objective.get("direction")

        if variable_count == 0:

            return "No Optimization Problem"

        if constraint_count == 0:

            return "Unconstrained Optimization"

        if direction in {"maximize", "minimize"}:

            return "Linear Programming"

        return "General Optimization"

    def _select_solver(
        self,
        optimization_type: str,
    ) -> str:

        solver_map = {

            "Linear Programming":
                "SciPy linprog",

            "Mixed Integer Programming":
                "SciPy milp",

            "Integer Programming":
                "SciPy milp",

            "Quadratic Programming":
                "OSQP",

            "Nonlinear Programming":
                "SciPy minimize",

            "Unconstrained Optimization":
                "SciPy minimize",

            "General Optimization":
                "SciPy optimize",

            "No Optimization Problem":
                "None",
        }

        return solver_map.get(
            optimization_type,
            "SciPy optimize",
        )

    def _build_variable_names(
        self,
        variables: dict,
    ) -> list[str]:

        return [
            variable["name"]
            for variable in variables["variables"]
        ]

    def _build_variable_bounds(
        self,
        variables: dict,
    ) -> list[tuple]:

        bounds = []

        for variable in variables["variables"]:

            bounds.append(
                (
                    variable["lower_bound"],
                    variable["upper_bound"],
                )
            )

        return bounds

    def _build_objective_vector(
        self,
        objective: dict,
        variables: dict,
    ) -> list[float]:

        direction = objective["direction"]
        objective_name = objective["objective"]

        vector = []

        for variable in variables["variables"]:

            if variable["name"] == objective_name:
                coefficient = 1.0
            else:
                coefficient = 0.0

            if direction == "maximize":
                coefficient *= -1

            vector.append(coefficient)

        return vector

    def _build_constraint_matrix(
        self,
        constraints: dict,
    ) -> list[list[float]]:

        return [
            constraint["coefficients"]
            for constraint in constraints["constraints"]
        ]

    def _build_constraint_bounds(
        self,
        constraints: dict,
    ) -> list[float]:

        return [
            constraint["bound"]
            for constraint in constraints["constraints"]
        ]

    def _validate_model(
        self,
        objective: dict,
        variables: dict,
        constraints: dict,
    ) -> bool:

        if objective.get("objective") is None:
            return False

        if variables.get("count", 0) == 0:
            return False

        if constraints.get("count", 0) == 0:
            return False

        return True

    def summary(
        self,
        model: dict,
    ) -> dict:

        return {
            "optimization_type": model["optimization_type"],
            "solver": model["solver"],
            "model_ready": model["model_ready"],
            "variables": len(model["variable_names"]),
            "constraints": len(model["constraint_matrix"]),
        }