from __future__ import annotations

import pandas as pd


class OptimizationModelBuilder:
    """
    Assembles the final solver-ready model from an already-built
    objective function and an already-built constraint matrix.

    This class does not build the objective vector's coefficients
    (owned by ObjectiveFunctionBuilder, sourced from
    ObjectiveWeightEstimator) and does not build the constraint
    matrix's coefficients (owned by ConstraintMatrixBuilder, sourced
    from ConstraintCoefficientEstimator). Its own responsibilities:

    - Build decision variable bounds.
    - Encode the compiled objective function into a solver-ready
      objective vector, including sign flipping for maximize
      problems -- solver-specific translation, not business math.
    - Infer optimization family and select a solver, based on the
      ACTIVE constraint count (constraints that actually reached the
      solver-ready matrix), not the raw detected count, since a
      detected-but-unmodelable constraint has no effect on solvability.
    - Produce the final model dict.
    """

    def build(
        self,
        dataframe: pd.DataFrame,
        objective_function: dict,
        variables: dict,
        constraint_matrix: dict,
    ) -> dict:

        optimization_type = self._infer_problem_type(
            objective_function,
            variables,
            constraint_matrix,
        )

        solver = self._select_solver(
            optimization_type,
        )

        model_ready = self._validate_model(
            objective_function=objective_function,
            variables=variables,
            constraint_matrix=constraint_matrix,
        )

        variable_bounds = self._build_variable_bounds(
            variables,
        )

        objective_vector = self._build_objective_vector(
            objective_function=objective_function,
            variables=variables,
        )

        variable_names = self._build_variable_names(
            variables,
        )

        return {
            "objective_function": objective_function,
            "variables": variables,
            "constraint_matrix_result": constraint_matrix,
            "optimization_type": optimization_type,
            "solver": solver,
            "model_ready": model_ready,
            "variable_names": variable_names,
            "variable_bounds": variable_bounds,
            "objective_vector": objective_vector,
            "constraint_matrix": constraint_matrix["constraint_matrix"],
            "constraint_bounds": constraint_matrix["constraint_bounds"],
        }

    def _infer_problem_type(
        self,
        objective_function: dict,
        variables: dict,
        constraint_matrix: dict,
    ) -> str:

        variable_count = variables.get("count", 0)

        active_constraint_count = len(constraint_matrix.get("active_constraints", []))

        direction = objective_function.get("direction")

        if variable_count == 0:

            return "No Optimization Problem"

        if active_constraint_count == 0:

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
        objective_function: dict,
        variables: dict,
    ) -> list[float]:
        """
        Encode the compiled objective function's coefficients into a
        solver-ready vector. Sign flipping for maximize problems is
        solver-specific translation, not business math -- the
        coefficients themselves are never re-derived here.

        Raises:
            ValueError: If the objective function's variable order
                does not match the variable selector's output.
        """

        direction = objective_function["direction"]

        coefficients = objective_function["coefficients"]

        expected_variable_names = [
            variable["name"]
            for variable in variables["variables"]
        ]

        if objective_function["variable_names"] != expected_variable_names:

            raise ValueError(
                "Objective function variable order does not match "
                "the variable selector output. Coefficients cannot "
                "be safely aligned to decision variables."
            )

        if direction == "maximize":

            return [coefficient * -1 for coefficient in coefficients]

        return list(coefficients)

    def _validate_model(
        self,
        objective_function: dict,
        variables: dict,
        constraint_matrix: dict,
    ) -> bool:

        if objective_function.get("objective_name") is None:
            return False

        if variables.get("count", 0) == 0:
            return False

        if len(constraint_matrix.get("active_constraints", [])) == 0:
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