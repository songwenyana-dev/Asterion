import pandas as pd


class TargetSelectionEngine:
    """
    Enterprise Target Selection Engine

    Automatically scores every column and selects the
    most suitable prediction target.
    """

    BUSINESS_KEYWORDS = {

        "salary",
        "price",
        "sales",
        "revenue",
        "income",
        "profit",
        "cost",
        "amount",
        "value",
        "score",
        "rating",
        "risk",
        "default",
        "fraud",
        "churn",
        "purchase",
        "target",
        "class",
        "label",
        "status"

    }

    IDENTIFIER_KEYWORDS = {

        "id",
        "uuid",
        "code",
        "number",
        "index"

    }

    def select_target(
        self,
        dataframe: pd.DataFrame
    ) -> dict:

        candidates = []

        for column in dataframe.columns:

            score = 0

            reasons = []

            column_name = column.lower()

            unique = dataframe[column].nunique()

            total = len(dataframe)

            missing = dataframe[column].isna().sum()

            numeric = pd.api.types.is_numeric_dtype(
                dataframe[column]
            )

            # ----------------------------
            # Business Keywords
            # ----------------------------

            if any(
                word in column_name
                for word in self.BUSINESS_KEYWORDS
            ):

                score += 50

                reasons.append(
                    "Business outcome detected"
                )

            # ----------------------------
            # Identifier Detection
            # ----------------------------

            if any(
                word in column_name
                for word in self.IDENTIFIER_KEYWORDS
            ):

                score -= 100

                reasons.append(
                    "Identifier column"
                )

            # ----------------------------
            # Numeric Columns
            # ----------------------------

            if numeric:

                score += 20

                reasons.append(
                    "Numeric variable"
                )

            # ----------------------------
            # Missing Values
            # ----------------------------

            if missing == 0:

                score += 10

                reasons.append(
                    "No missing values"
                )

            # ----------------------------
            # High Cardinality
            # ----------------------------

            ratio = unique / total

            if ratio > 0.90:

                score -= 30

                reasons.append(
                    "High cardinality"
                )

            elif ratio < 0.05:

                score -= 20

                reasons.append(
                    "Low information content"
                )

            # ----------------------------
            # Classification Candidate
            # ----------------------------

            if unique <= 20:

                score += 10

                reasons.append(
                    "Classification candidate"
                )

            # ----------------------------
            # Regression Candidate
            # ----------------------------

            if numeric and unique > 20:

                score += 15

                reasons.append(
                    "Regression candidate"
                )

            candidates.append(

                {

                    "column": column,

                    "score": score,

                    "reasons": reasons,

                    "numeric": numeric,

                    "unique_values": int(unique)

                }

            )

        candidates = sorted(

            candidates,

            key=lambda x: x["score"],

            reverse=True

        )

        winner = candidates[0]

        confidence = min(

            100,

            max(

                50,

                winner["score"]

            )

        )

        return {

            "target": winner["column"],

            "problem_type":
                "Regression"
                if winner["numeric"]
                else "Classification",

            "confidence": confidence,

            "reasoning": winner["reasons"],

            "rankings": candidates

        }