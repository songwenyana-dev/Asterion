from __future__ import annotations

import re

import pandas as pd


class ObjectiveDetector:
    """
    Detects the most likely optimization objective
    together with whether it should be maximized
    or minimized.
    """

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

            name = column.lower()

            tokens = re.findall(r"[a-zA-Z]+", name)

            for token in tokens:

                if token in self.MAXIMIZE_KEYWORDS:
                    score += 3

                if token in self.MINIMIZE_KEYWORDS:
                    score += 3

                if token in self.BUSINESS_KEYWORDS:
                    score += 2

                if token in self.IDENTIFIER_KEYWORDS:
                    score -= 100

            unique_ratio = dataframe[column].nunique() / max(len(dataframe), 1)

            score += unique_ratio

            ranked.append((column, score))

        ranked.sort(key=lambda x: x[1], reverse=True)

        objective = ranked[0][0]

        direction = self._infer_direction(objective)

        confidence = min(0.99, 0.55 + ranked[0][1] / 10)

        return {
            "objective": objective,
            "direction": direction,
            "confidence": round(confidence, 2),
            "reason": f"'{objective}' received the highest optimization score.",
            "ranking": [
                {
                    "column": c,
                    "score": round(s, 3),
                }
                for c, s in ranked
            ],
        }

    def _infer_direction(
        self,
        column: str,
    ) -> str:

        tokens = re.findall(r"[a-zA-Z]+", column.lower())

        for token in tokens:

            if token in self.MINIMIZE_KEYWORDS:
                return "minimize"

        return "maximize"