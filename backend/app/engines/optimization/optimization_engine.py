from __future__ import annotations

import pandas as pd

from .business_problem_discovery import BusinessProblemDiscovery
from .constraint_detector import ConstraintDetector
from .decision_variable_discovery import DecisionVariableDiscovery
from .model_builder import OptimizationModelBuilder
from .objective_detector import ObjectiveDetector
from .objective_function_builder import ObjectiveFunctionBuilder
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
            ↓
    Variable Selection
            ↓
    Constraint Detection
            ↓
    Linear Programming
            ↓
    Recommendations
            ↓
    Executive Summary
    """

    def __init__(self):

        self.objective_detector = ObjectiveDetector()

        self.variable_selector = VariableSelector()

        self.constraint_detector = ConstraintDetector()
        self.model_builder = OptimizationModelBuilder()
        self.decision_variable_discovery = DecisionVariableDiscovery()
        self.objective_function_builder = ObjectiveFunctionBuilder()
        self.business_problem_discovery = BusinessProblemDiscovery()

        self.optimization_solver = OptimizationSolver()

        self.recommendation_generator = RecommendationGenerator()

        self.summary_generator = SummaryGenerator()

        self.readiness_engine = OptimizationReadinessEngine()

    def optimize(
        self,
        dataframe: pd.DataFrame,
    ) -> dict:

        problem = self.business_problem_discovery.discover(
            dataframe=dataframe,
        )

        objective = self.objective_detector.detect(
            dataframe
        )

        variables_result = self.decision_variable_discovery.discover(
            dataframe=dataframe,
        )

        objective_function = self.objective_function_builder.build(
            dataframe=dataframe,
            variables=variables_result,
        )

        constraints_result = self.constraint_detector.detect(
            dataframe=dataframe,
            decision_variables=variables_result["variables"],
        )
        model = self.model_builder.build(
            dataframe=dataframe,
            objective=objective,
            variables=variables_result,
            constraints=constraints_result,
        )

        readiness = self.readiness_engine.evaluate(
            objective=objective,
            variables=variables_result,
            constraints=constraints_result,
        )

        if readiness["ready"]:

            solution = self.optimization_solver.solve(
                model=model,
            )

        else:

            solution = {
                "success": False,
                "status": "Not Applicable",
                "objective_value": None,
                "decision_variables": {},
                "slack": [],
                "message": readiness["summary"],
            }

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
            "problem": problem,
        }