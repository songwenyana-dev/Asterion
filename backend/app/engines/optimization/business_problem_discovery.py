from __future__ import annotations

import pandas as pd


class BusinessProblemDiscovery:
    """
    Determines what business optimization problem
    is represented by a dataset.
    """

    def discover(
        self,
        dataframe: pd.DataFrame,
    ) -> dict:

        return {
            "problem_type": "Unknown",
            "confidence": 0.0,
            "reasons": [],
            "candidate_objectives": [],
            "candidate_decision_variables": [],
            "candidate_constraints": [],
        }