from __future__ import annotations

import re

import pandas as pd

from .column_tokenizer import extract_keyword_tokens


class ObjectiveDetector:
    """
    Detects the most likely optimization objective
    together with whether it should be maximized
    or minimized.
    """

    BUSINESS_RELEVANCE_WEIGHT = 35
    IDENTIFIER_PENALTY = -100
    NUMERIC_WEIGHT = 20
    VARIANCE_WEIGHT = 10
    MISSING_VALUE_PENALTY = -10
    CARDINALITY_WEIGHT = 10
    KEYWORD_WEIGHT = 25

    MINIMUM_VIABLE_SCORE = 0.0

    MAXIMIZE_KEYWORDS = {
        "profit",
        "profits",
        "revenue",
        "sales",
        "income",
        "turnover",
        "production",
        "yield",
        "output",
        "growth",
        "return",
        "returns",
        "roi",
        "performance",
        "efficiency",
        "utilization",
    }

    MINIMIZE_KEYWORDS = {
        "cost",
        "costs",
        "expense",
        "expenses",
        "loss",
        "losses",
        "risk",
        "time",
        "delay",
        "waste",
        "inventory",
        "defect",
        "downtime",
        "emission",
        "emissions",
        "error",
        "errors",
    }

    IDENTIFIER_KEYWORDS = {
        "id",
        "employeeid",
        "customerid",
        "userid",
        "orderid",
        "invoiceid",
        "index",
        "recordid",
    }

    BUSINESS_KEYWORDS = {
        "salary",
        "budget",
        "cost",
        "profit",
        "revenue",
        "sales",
        "price",
        "income",
        "demand",
        "capacity",
        "production",
        "quantity",
        "units",
    }

    def detect(
        self,
        dataframe: pd.DataFrame,
    ) -> dict:

        numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()

        row_count = len(dataframe)

        if not numeric_columns:

            return {
                "objective": None,
                "direction": None,
                "confidence": 0.0,
                "reason": "Dataset contains no numeric columns.",
            }

        ranked = []

        for column in numeric_columns:

            score = 0.0
            reasons = []

            name = column.lower()

            tokens = extract_keyword_tokens(column)

            missing_ratio = dataframe[column].isna().mean()

            variance = (
                dataframe[column].var()
                if dataframe[column].nunique() > 1
                else 0
            )

            cardinality = (
                dataframe[column].nunique()
                / max(row_count, 1)
            )

            for token in tokens:

                if token in self.MAXIMIZE_KEYWORDS:
                    score += self.KEYWORD_WEIGHT
                    reasons.append("maximize keyword")

                if token in self.MINIMIZE_KEYWORDS:
                    score += self.KEYWORD_WEIGHT
                    reasons.append("minimize keyword")

                if token in self.BUSINESS_KEYWORDS:
                    score += self.BUSINESS_RELEVANCE_WEIGHT
                    reasons.append("business metric")

                if token in self.IDENTIFIER_KEYWORDS:
                    score += self.IDENTIFIER_PENALTY
                    reasons.append("identifier detected")

            score += self.NUMERIC_WEIGHT
            reasons.append("numeric variable")

            if variance > 0:
                score += self.VARIANCE_WEIGHT
                reasons.append("has variance")

            if missing_ratio == 0:
                score += abs(self.MISSING_VALUE_PENALTY)
                reasons.append("no missing values")
            else:
                score += self.MISSING_VALUE_PENALTY

            if cardinality > 0.30:
                score += self.CARDINALITY_WEIGHT
                reasons.append("good cardinality")

            ranked.append(
                (
                    column,
                    score,
                    reasons,
                )
            )

        ranked.sort(key=lambda x: x[1], reverse=True)

        best_score = ranked[0][1]

        ranking_payload = [
            {
                "column": column,
                "score": round(score, 2),
                "reasons": reasons,
            }
            for column, score, reasons in ranked
        ]

        if best_score <= self.MINIMUM_VIABLE_SCORE:

            return {
                "objective": None,
                "direction": None,
                "confidence": 0.0,
                "reason": (
                    "No suitable business objective could be identified. "
                    "All numeric columns were disqualified, most commonly "
                    "for being identifiers rather than business metrics."
                ),
                "ranking": ranking_payload,
            }

        objective = ranked[0][0]

        best_reasons = list(dict.fromkeys(ranked[0][2]))

        direction = self._infer_direction(objective)

        confidence = min(
            0.99,
            max(
                0.20,
                best_score / 100,
            ),
        )

        return {
            "objective": objective,
            "direction": direction,
            "confidence": round(confidence, 2),
            "reason": (
                f"'{objective}' was selected based on "
                f"{', '.join(best_reasons)}."
            ),
            "ranking": ranking_payload,
        }

    def _infer_direction(
        self,
        column: str,
    ) -> str:

        tokens = extract_keyword_tokens(column)

        for token in tokens:

            if token in self.MINIMIZE_KEYWORDS:
                return "minimize"

        return "maximize"