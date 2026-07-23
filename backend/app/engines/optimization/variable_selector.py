from __future__ import annotations

import re

import pandas as pd


class VariableSelector:
    """
    Identifies candidate decision variables for optimization.

    Decision variables are numeric columns that are not
    obvious identifiers, timestamps, targets, or metadata.
    """

    EXCLUDED_KEYWORDS = {
        "id",
        "index",
        "key",
        "date",
        "time",
        "timestamp",
        "year",
        "month",
        "day",
        "target",
        "label",
        "class",
    }

    OBJECTIVE_KEYWORDS = {
        "profit",
        "revenue",
        "sales",
        "income",
        "cost",
        "expense",
        "loss",
        "risk",
        "yield",
        "output",
        "return",
        "roi",
    }

    NUMERIC_WEIGHT = 20
    VARIANCE_WEIGHT = 10
    CARDINALITY_WEIGHT = 10
    MISSING_VALUE_PENALTY = -10
    BUSINESS_WEIGHT = 25
    IDENTIFIER_PENALTY = -100
    OBJECTIVE_PENALTY = -100

    BUSINESS_VARIABLE_KEYWORDS = {
        "budget",
        "capacity",
        "production",
        "inventory",
        "employees",
        "employee",
        "staff",
        "hours",
        "quantity",
        "units",
        "demand",
        "supply",
        "allocation",
        "resource",
        "resources",
        "machine",
        "machines",
        "vehicle",
        "vehicles",
        "price",
        "salary",
        "cost",
        "marketing",
        "sales",
    }

    def select(
        self,
        dataframe: pd.DataFrame,
        objective: str | None,
    ) -> dict:

        numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()

        candidates = []
        rankings = []

        for column in numeric_columns:

            score = self._score_column(
                dataframe=dataframe,
                column=column,
                objective=objective,
            )

            rankings.append(
                {
                    "column": column,
                    "score": round(score["score"], 3),
                    "reasons": score["reasons"],
                }
            )

            if score["score"] > 0:
                candidates.append(
                    {
                        "name": column,
                        "lower_bound": 0.0,
                        "upper_bound": None,
                        "score": score["score"],
                    }
                )

        candidates.sort(key=lambda x: x["score"], reverse=True)
        rankings.sort(key=lambda x: x["score"], reverse=True)

        return {
            "variables": [
                {
                    "name": variable["name"],
                    "lower_bound": variable["lower_bound"],
                    "upper_bound": variable["upper_bound"],
                }
                for variable in candidates
            ],
            "ranking": rankings,
            "count": len(candidates),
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

        column_lower = column.lower()

        #
        # Hard exclusions
        #

        identifier_patterns = [
            "id",
            "identifier",
            "key",
            "index",
        ]

        for pattern in identifier_patterns:

            if pattern in column_lower:
                return {
                    "score": self.IDENTIFIER_PENALTY,
                    "reasons": ["identifier detected"],
                }

        datetime_patterns = [
            "date",
            "time",
            "timestamp",
            "year",
            "month",
            "day",
        ]

        for pattern in datetime_patterns:

            if pattern in column_lower:
                return {
                    "score": -50.0,
                    "reasons": ["datetime column"],
                }

        score = 0.0
        reasons = []

        tokens = re.findall(r"[A-Za-z]+", column_lower)

        series = dataframe[column]

        missing_ratio = series.isna().mean()

        variance = (
            series.var()
            if series.nunique(dropna=True) > 1
            else 0
        )

        cardinality = (
            series.nunique(dropna=True)
            / max(len(series), 1)
        )

        for token in tokens:

            if token in self.OBJECTIVE_KEYWORDS:
                score -= 10
                reasons.append("objective column")

            if token in self.BUSINESS_VARIABLE_KEYWORDS:
                score += self.BUSINESS_WEIGHT
                reasons.append("business variable")

        #
        # Numeric suitability
        #

        if pd.api.types.is_numeric_dtype(series):
            score += self.NUMERIC_WEIGHT
            reasons.append("numeric")

        #
        # Variance
        #

        if variance > 0:
            score += self.VARIANCE_WEIGHT
            reasons.append("has variance")

        #
        # Missing values
        #

        if missing_ratio == 0:
            score += abs(self.MISSING_VALUE_PENALTY)
            reasons.append("no missing values")
        else:
            score += self.MISSING_VALUE_PENALTY

        #
        # Cardinality
        #

        if cardinality > 0.30:
            score += self.CARDINALITY_WEIGHT
            reasons.append("good cardinality")

        #
        # Constant columns
        #

        if series.nunique(dropna=True) <= 1:
            score -= 50
            reasons.append("constant value")

        return {
            "score": score,
            "reasons": list(dict.fromkeys(reasons)),
        }