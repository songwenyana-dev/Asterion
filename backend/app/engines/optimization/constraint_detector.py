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

    IDENTIFIER_KEYWORDS = {
        "id",
        "employeeid",
        "customerid",
        "userid",
        "orderid",
        "invoiceid",
        "index",
    }

    TIME_KEYWORDS = {
        "date",
        "time",
        "timestamp",
        "year",
        "month",
        "day",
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

            result = self._score(
                dataframe,
                column,
            )

            rankings.append(
                {
                    "column": column,
                    "score": result["score"],
                    "type": result["type"],
                    "reasons": result["reasons"],
                }
            )

            if result["score"] <= 0:
                continue

            constraints.append(
                {
                    "name": column,
                    "type": result["type"],
                    "relation": "<=",
                    "bound": float(dataframe[column].max()),
                    "coefficients": [1.0] * variable_count,
                    "confidence": result["score"] / 100,
                    "reason": ", ".join(result["reasons"]),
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
        dataframe: pd.DataFrame,
        column: str,
    ) -> dict[str, object]:

        score = 0.0

        constraint_type = "generic"

        reasons = []

        series = dataframe[column]

        column_lower = column.lower()

        #
        # Hard exclusions
        #

        for keyword in self.IDENTIFIER_KEYWORDS:

            if keyword in column_lower:

                return {
                    "score": -100,
                    "type": "identifier",
                    "reasons": ["identifier detected"],
                }

        for keyword in self.TIME_KEYWORDS:

            if keyword in column_lower:

                return {
                    "score": -50,
                    "type": "time",
                    "reasons": ["time column"],
                }

        #
        # Business semantics
        #

        tokens = re.findall(
            r"[A-Za-z]+",
            column_lower,
        )

        matched = False

        for token in tokens:

            if token in self.CONSTRAINT_KEYWORDS:

                matched = True

                score += 40

                constraint_type = self.CONSTRAINT_KEYWORDS[token]

                reasons.append(f"{constraint_type} keyword")

        #
        # Infer business meaning even when no keyword exists
        #

        if not matched:

            if any(word in column_lower for word in ["salary", "wage", "pay"]):

                constraint_type = "financial"

                score += 30

                reasons.append("financial metric")

            elif any(word in column_lower for word in ["age", "experience", "skill"]):

                constraint_type = "workforce"

                score += 15

                reasons.append("workforce attribute")

        #
        # Numeric columns are more likely to define constraints
        #

        if pd.api.types.is_numeric_dtype(series):

            score += 20

            reasons.append("numeric")

        #
        # Low missing values improve confidence
        #

        missing_ratio = series.isna().mean()

        if missing_ratio == 0:

            score += 10

            reasons.append("no missing values")

        elif missing_ratio < 0.10:

            score += 5

            reasons.append("few missing values")

        #
        # Variable contains useful information
        #

        if series.nunique(dropna=True) > 1:

            score += 10

            reasons.append("has variance")

        #
        # Penalize constant columns
        #

        if series.nunique(dropna=True) <= 1:

            score -= 20

            reasons.append("constant values")

        #
        # Remove duplicate explanations
        #

        reasons = list(dict.fromkeys(reasons))

        return {
            "score": round(score, 3),
            "type": constraint_type,
            "reasons": reasons,
        }