from __future__ import annotations

import pandas as pd

from .constraint_detector import ConstraintDetector
from .decision_variable_discovery import DecisionVariableDiscovery
from .objective_detector import ObjectiveDetector


class BusinessProblemDiscovery:
    """
    Enterprise Business Problem Discovery

    Responsible for understanding the optimization
    problem represented by a dataset.

    This component orchestrates business reasoning by
    identifying:

    - optimization objective
    - decision variables
    - business constraints

    It does NOT build mathematical models or solve them.
    """

    def __init__(self) -> None:
        self.objective_detector = ObjectiveDetector()
        self.variable_discovery = DecisionVariableDiscovery()
        self.constraint_detector = ConstraintDetector()

    def discover(
        self,
        dataframe: pd.DataFrame,
    ) -> dict:

        objective = self.objective_detector.detect(dataframe)

        variables = self.variable_discovery.discover(
            dataframe=dataframe,
            objective=objective.get("objective"),
        )

        constraints = self.constraint_detector.detect(
            dataframe=dataframe,
            objective=objective.get("objective"),
        )

        problem_type = self._infer_problem_type(
            objective=objective,
            variables=variables,
            constraints=constraints,
        )

        reasons = [
            "Objective successfully identified."
            if objective.get("objective")
            else "No optimization objective could be identified.",

            "Decision variables discovered."
            if variables.get("count", 0) > 0
            else "No decision variables discovered.",

            "Constraints detected."
            if constraints.get("count", 0) > 0
            else "No constraints detected.",
        ]

        return {
            "objective": objective,
            "variables": variables,
            "constraints": constraints,
            "problem_type": problem_type,
            "confidence": objective.get("confidence", 0.0),
            "reasons": reasons,
        }

    def _infer_problem_type(
        self,
        objective: dict,
        variables: dict,
        constraints: dict,
    ) -> str:

        if objective.get("objective") is None:
            return "No Optimization Problem"

        if constraints.get("count", 0) == 0:
            return "Unconstrained Optimization"

        if variables.get("count", 0) > 0:
            return "Constrained Optimization"

        return "General Optimization"