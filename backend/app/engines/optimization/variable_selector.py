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
                    "score": round(score, 3),
                }
            )

            if score > 0:
                candidates.append(
                    {
                        "name": column,
                        "lower_bound": 0.0,
                        "upper_bound": None,
                        "score": score,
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
    ) -> float:

        if objective and column == objective:
            return -100.0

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
                return -100.0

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
                return -50.0

        score = 0.0

        tokens = re.findall(r"[A-Za-z]+", column_lower)

        for token in tokens:

            if token in self.OBJECTIVE_KEYWORDS:
                score -= 2

        series = dataframe[column]

        #
        # Prefer continuous numeric variables
        #

        if pd.api.types.is_numeric_dtype(series):
            score += 2

        unique_ratio = (
            series.nunique(dropna=True)
            / max(len(series), 1)
        )

        score += unique_ratio

        #
        # Penalize poor variables
        #

        if series.isna().mean() > 0.5:
            score -= 2

        if series.nunique(dropna=True) <= 1:
            score -= 3

        return score