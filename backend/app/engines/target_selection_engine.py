import pandas as pd


class TargetSelectionEngine:
    """
    Determines the most appropriate prediction target
    for a dataset using explainable heuristics.
    """

    BUSINESS_KEYWORDS = {
        "salary",
        "income",
        "revenue",
        "sales",
        "price",
        "amount",
        "cost",
        "profit",
        "score",
        "rating",
        "risk",
        "value",
        "target",
        "label",
        "class",
        "outcome",
    }

    IDENTIFIER_KEYWORDS = {
        "id",
        "uuid",
        "guid",
        "employeeid",
        "customerid",
        "orderid",
        "userid",
        "index",
    }

    def select_target(self, dataframe: pd.DataFrame):

        candidates = []

        total_rows = len(dataframe)

        for column in dataframe.columns:

            score = 0

            reasons = []

            lower = column.lower()

            # -------------------------
            # Ignore identifier names
            # -------------------------

            if lower in self.IDENTIFIER_KEYWORDS:

                score -= 100

                reasons.append("Identifier column")

            # -------------------------
            # Prefer business variables
            # -------------------------

            for keyword in self.BUSINESS_KEYWORDS:

                if keyword in lower:

                    score += 60

                    reasons.append(
                        f"Business keyword ({keyword})"
                    )

            unique_ratio = dataframe[column].nunique(dropna=False) / max(total_rows, 1)

            # -------------------------
            # Penalize high-cardinality identifiers
            # -------------------------

            if unique_ratio > 0.95:

                score -= 50

                reasons.append(
                    "Nearly unique values"
                )

            # -------------------------
            # Prefer numeric targets
            # -------------------------

            if pd.api.types.is_numeric_dtype(dataframe[column]):

                score += 20

                reasons.append("Numeric variable")

            else:

                score += 10

                reasons.append("Categorical variable")

            # -------------------------
            # Avoid constant columns
            # -------------------------

            if dataframe[column].nunique() <= 1:

                score -= 100

                reasons.append("Constant column")

            candidates.append({

                "column": column,

                "score": score,

                "reasons": reasons

            })

        candidates.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        selected = candidates[0]

        target = selected["column"]

        if pd.api.types.is_numeric_dtype(dataframe[target]):

            if dataframe[target].nunique() > 15:

                problem_type = "Regression"

            else:

                problem_type = "Classification"

        else:

            problem_type = "Classification"

        return {

            "target": target,

            "problem_type": problem_type,

            "ranking": candidates

        }