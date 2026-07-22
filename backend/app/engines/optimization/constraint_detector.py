from __future__ import annotations

import re

import pandas as pd


class ConstraintDetector:
    """
    Detects potential optimization constraints directly from a dataset.

    The detector infers business constraints from column names and
    observed values. It returns constraints that can later be translated
    into matrices for SciPy's linear programming solver.
    """

    CONSTRAINT_KEYWORDS = {
        "capacity": "capacity",
        "budget": "budget",
        "inventory": "inventory",
        "stock": "inventory",
        "resource": "resource",
        "resources": "resource",
        "hours": "hours",
        "hour": "hours",
        "labour": "labour",
        "labor": "labour",
        "demand": "demand",
        "supply": "supply",
        "limit": "limit",
        "maximum": "limit",
        "minimum": "limit",
        "machine": "machine",
        "material": "material",
        "cash": "budget",
        "cost": "budget",
    }

    def detect(
        self,
        dataframe: pd.DataFrame,
        decision_variables: list[dict],
    ) -> dict:

        numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()

        constraints = []

        rankings = []

        variable_count = len(decision_variables)

        for column in numeric_columns:

            score, constraint_type = self._score(column)

            rankings.append(
                {
                    "column": column,
                    "score": round(score, 3),
                    "type": constraint_type,
                }
            )

            if score <= 0:
                continue

            constraints.append(
                {
                    "name": column,
                    "type": constraint_type,
                    "relation": "<=",
                    "bound": float(dataframe[column].max()),
                    "coefficients": [1.0] * variable_count,
                }
            )

        rankings.sort(
            key=lambda x: x["score"],
            reverse=True,
        )

        return {
            "constraints": constraints,
            "ranking": rankings,
            "count": len(constraints),
        }

    def _score(
        self,
        column: str,
    ) -> tuple[float, str]:

        tokens = re.findall(
            r"[A-Za-z]+",
            column.lower(),
        )

        score = 0.0

        constraint_type = "generic"

        for token in tokens:

            if token in self.CONSTRAINT_KEYWORDS:

                score += 5

                constraint_type = self.CONSTRAINT_KEYWORDS[token]

        return score, constraint_type