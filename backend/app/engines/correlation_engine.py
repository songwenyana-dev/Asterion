import pandas as pd


class CorrelationEngine:
    """
    Performs correlation analysis on numeric variables and
    identifies statistically meaningful relationships.
    """

    def analyze(self, df: pd.DataFrame) -> dict:

        numeric_df = df.select_dtypes(include="number")

        if numeric_df.shape[1] < 2:

            return {
                "correlation_matrix": {},
                "strong_positive": [],
                "strong_negative": [],
                "notable_relationships": [
                    "Correlation analysis requires at least two numeric columns."
                ]
            }

        correlation_matrix = numeric_df.corr().round(4)

        strong_positive = []
        strong_negative = []
        notable_relationships = []

        columns = correlation_matrix.columns.tolist()

        for i in range(len(columns)):

            for j in range(i + 1, len(columns)):

                column_1 = columns[i]
                column_2 = columns[j]

                correlation = float(
                    correlation_matrix.loc[column_1, column_2]
                )

                relationship = {
                    "feature_1": column_1,
                    "feature_2": column_2,
                    "correlation": correlation
                }

                if correlation >= 0.70:

                    strong_positive.append(relationship)

                    notable_relationships.append(
                        f"{column_1} and {column_2} have a strong positive correlation ({correlation:.2f})."
                    )

                elif correlation <= -0.70:

                    strong_negative.append(relationship)

                    notable_relationships.append(
                        f"{column_1} and {column_2} have a strong negative correlation ({correlation:.2f})."
                    )

        return {

            "correlation_matrix":
                correlation_matrix.to_dict(),

            "strong_positive":
                strong_positive,

            "strong_negative":
                strong_negative,

            "notable_relationships":
                notable_relationships
        }