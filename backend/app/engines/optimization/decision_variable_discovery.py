from __future__ import annotations

import pandas as pd


class DecisionVariableDiscovery:
    """
    Discovers variables that management can directly control.

    This component replaces the old VariableSelector over time.

    Behavioral contract preserved from VariableSelector: a column
    already selected as the optimization objective can never also
    be selected as a decision variable. A quantity cannot
    simultaneously be the thing being optimized and something the
    solver is free to change.
    """

    OBJECTIVE_PENALTY = -100.0

    CONTROL_KEYWORDS = {
        "price",
        "pricing",
        "budget",
        "inventory",
        "stock",
        "production",
        "quantity",
        "allocation",
        "investment",
        "marketing",
        "advertising",
        "staff",
        "employees",
        "headcount",
        "hours",
        "capacity",
        "resource",
        "resources",
        "machine",
        "equipment",
    }

    def discover(
        self,
        dataframe: pd.DataFrame,
        objective: str | None = None,
    ) -> dict:

        numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()

        variables = []

        ranking = []

        for column in numeric_columns:

            result = self._score_column(
                dataframe=dataframe,
                column=column,
                objective=objective,
            )

            if result["score"] > 0:

                variables.append(
                    {
                        "name": column,
                        "lower_bound": 0.0,
                        "upper_bound": None,
                        "score": result["score"],
                    }
                )

            ranking.append(
                {
                    "column": column,
                    "score": result["score"],
                    "reasons": result["reasons"],
                }
            )

        ranking.sort(
            key=lambda x: x["score"],
            reverse=True,
        )

        variables.sort(
            key=lambda x: x["score"],
            reverse=True,
        )

        return {
            "variables": variables,
            "count": len(variables),
            "ranking": ranking,
        }

    def _score_column(
        self,
        dataframe: pd.DataFrame,
        column: str,
        objective: str | None,
    ) -> dict[str, object]:

        if objective and column == objective:

            return {
                "score": self.OBJECTIVE_PENALTY,
                "reasons": ["objective column"],
            }

        identifier_keywords = {
            "id",
            "identifier",
            "index",
            "key",
        }

        column_lower = column.lower()

        for keyword in identifier_keywords:

            if keyword in column_lower:

                return {
                    "score": -100.0,
                    "reasons": ["identifier detected"],
                }

        datetime_keywords = {
            "date",
            "time",
            "timestamp",
            "year",
            "month",
            "day",
        }

        for keyword in datetime_keywords:

            if keyword in column_lower:

                return {
                    "score": -50.0,
                    "reasons": ["time attribute"],
                }

        score = 0.0

        reasons = []

        column_lower = column.lower()

        for keyword in self.CONTROL_KEYWORDS:

            if keyword in column_lower:

                score += 30

                reasons.append("controllable business variable")

        series = dataframe[column]

        if pd.api.types.is_numeric_dtype(series):

            score += 20

            reasons.append("numeric")

        if series.isna().mean() == 0:

            score += 10

            reasons.append("no missing values")

        if series.nunique(dropna=True) > 1:

            score += 10

            reasons.append("has variance")

        unique_ratio = (
            series.nunique(dropna=True)
            / max(len(series), 1)
        )

        if unique_ratio > 0.5:

            score += 10

            reasons.append("good cardinality")

        return {
            "score": score,
            "reasons": reasons,
        }