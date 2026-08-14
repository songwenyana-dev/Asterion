from __future__ import annotations

import pandas as pd

from .business_problem_discovery import BusinessProblemDiscovery
from .model_builder import OptimizationModelBuilder
from .objective_function_builder import ObjectiveFunctionBuilder
from .objective_weight_estimator import ObjectiveWeightEstimator
from .constraint_coefficient_estimator import ConstraintCoefficientEstimator
from .constraint_matrix_builder import ConstraintMatrixBuilder
from .recommendation_generator import RecommendationGenerator
from .summary_generator import SummaryGenerator
from .variable_selector import VariableSelector
from .optimization_solver import OptimizationSolver
from .readiness_engine import OptimizationReadinessEngine


class OptimizationEngine:
    """
    Enterprise Optimization Engine

    Pipeline

    Objective Detection
            |
    Variable Selection
            |
    Constraint Detection
            |
    Objective Weight Estimation   -> Objective Function Builder
            |
    Constraint Coefficient Estimation -> Constraint Matrix Builder
            |
    Model Builder
            |
    Linear Programming
            |
    Recommendations
            |
    Executive Summary

    The solver is gated on model["model_ready"], not
    readiness["ready"]. Readiness scores structural detection (did
    this dataset LOOK like it has an objective/variables/constraints).
    model_ready reflects what actually survived into a solvable model
    (e.g. a detected constraint can still be excluded by
    ConstraintMatrixBuilder for lacking structural evidence tying it
    to any decision variable). These two signals can legitimately
    diverge, and the solver must never run on a model that isn't
    actually ready just because the dataset structurally looked
    promising.
    """

    def __init__(self):

        self.variable_selector = VariableSelector()

        self.model_builder = OptimizationModelBuilder()
        self.objective_function_builder = ObjectiveFunctionBuilder()
        self.objective_weight_estimator = ObjectiveWeightEstimator()
        self.constraint_coefficient_estimator = ConstraintCoefficientEstimator()
        self.constraint_matrix_builder = ConstraintMatrixBuilder()
        self.business_problem_discovery = BusinessProblemDiscovery()

        self.optimization_solver = OptimizationSolver()

        self.recommendation_generator = RecommendationGenerator()

        self.summary_generator = SummaryGenerator()

        self.readiness_engine = OptimizationReadinessEngine()

    def optimize(
        self,
        dataframe: pd.DataFrame,
        weight_estimation: dict | None = None,
        coefficient_estimation: dict | None = None,
    ) -> dict:
        """
        Run the full optimization pipeline on a dataset.

        Args:
            dataframe: The source dataset to optimize over.
            weight_estimation: Optional pre-computed objective weight
                estimation. When omitted, ObjectiveWeightEstimator
                runs automatically.
            coefficient_estimation: Optional pre-computed constraint
                coefficient estimation. When omitted,
                ConstraintCoefficientEstimator runs automatically.

        Returns:
            A dictionary containing the objective, variables,
            constraints, constraint_matrix, solved model, readiness
            assessment, solution, recommendations, and executive
            summary.
        """

        problem = self.business_problem_discovery.discover(
            dataframe=dataframe,
        )

        objective = problem["objective"]
        variables_result = problem["variables"]
        constraints_result = problem["constraints"]

        if weight_estimation is None:

            weight_estimation = self.objective_weight_estimator.estimate(
                dataframe=dataframe,
                objective=objective,
                variables=variables_result,
            )

        objective_function = self.objective_function_builder.build(
            objective=objective,
            variables=variables_result,
            weight_estimation=weight_estimation,
        )

        if coefficient_estimation is None:

            coefficient_estimation = self.constraint_coefficient_estimator.estimate(
                dataframe=dataframe,
                constraints=constraints_result,
                variables=variables_result,
            )

        constraint_matrix_result = self.constraint_matrix_builder.build(
            constraints=constraints_result,
            variables=variables_result,
            coefficient_estimation=coefficient_estimation,
        )

        model = self.model_builder.build(
            dataframe=dataframe,
            objective_function=objective_function,
            variables=variables_result,
            constraint_matrix=constraint_matrix_result,
        )

        readiness = self.readiness_engine.evaluate(
            objective=objective,
            variables=variables_result,
            constraints=constraints_result,
        )

        solution = self._solve_or_degrade(
            model=model,
            readiness=readiness,
        )

        recommendations = self.recommendation_generator.generate(
            objective=objective,
            solution=solution,
        )

        executive_summary = self.summary_generator.generate(
            objective=objective,
            solution=solution,
            constraints=constraints_result["constraints"],
        )

        return {

            "objective": objective,

            "variables": variables_result,

            "constraints": constraints_result,
            "model": model,

            "readiness": readiness,

            "solution": solution,

            "recommendations": recommendations,

            "executive_summary": executive_summary,
            "objective_function": objective_function,
            "constraint_matrix": constraint_matrix_result,
            "problem": problem,
        }

    def _solve_or_degrade(
        self,
        model: dict,
        readiness: dict,
    ) -> dict:
        """
        Solve only when the optimization problem is genuinely ready.

        The solver must not run merely because the model is structurally
        valid. Readiness reflects whether the dataset contains enough
        business structure to produce a meaningful optimization. A
        mathematically valid but semantically meaningless optimization
        (e.g., maximizing Age under an Age constraint) is worse than
        no optimization at all.

        Args:
            model: Solver-ready model from ModelBuilder.
            readiness: Readiness assessment from OptimizationReadinessEngine.

        Returns:
            A solution dict. If not ready, the solution indicates failure
            with an honest message explaining why.
        """
        if not readiness.get("ready"):
            return {
                "success": False,
                "status": "Not Ready",
                "objective_value": None,
                "decision_variables": {},
                "slack": [],
                "message": readiness.get(
                    "summary",
                    "Dataset is not suitable for optimization.",
                ),
                "readiness_score": readiness.get("score"),
                "readiness_reasons": readiness.get("reasons", []),
            }

        if not model.get("model_ready"):
            return {
                "success": False,
                "status": "Model Not Ready",
                "objective_value": None,
                "decision_variables": {},
                "slack": [],
                "message": (
                    "Dataset appeared structurally ready, but no detected "
                    "constraint could be tied to a decision variable with "
                    "sufficient evidence. See constraint_matrix."
                    "excluded_constraints for detail."
                ),
                "readiness_score": readiness.get("score"),
                "readiness_reasons": readiness.get("reasons", []),
            }

        solution = self.optimization_solver.solve(model=model)

        solution["readiness_score"] = readiness.get("score")
        solution["readiness_reasons"] = readiness.get("reasons", [])

        return solution