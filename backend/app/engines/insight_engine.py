import pandas as pd


class InsightEngine:
    """
    Generates business and statistical insights from a dataset.
    """

    def generate(self, df: pd.DataFrame, profile: dict, discoveries: dict) -> dict:

        insights = []

        # Missing values
        if profile["missing_values"] == 0:
            insights.append(
                "No missing values detected. Dataset is complete."
            )
        else:
            insights.append(
                f"The dataset contains {profile['missing_values']} missing values."
            )

        # Duplicate rows
        if profile["duplicate_rows"] == 0:
            insights.append(
                "No duplicate records detected."
            )
        else:
            insights.append(
                f"The dataset contains {profile['duplicate_rows']} duplicate rows."
            )

        # Potential primary keys
        for column in discoveries["potential_primary_keys"]:
            insights.append(
                f"'{column}' appears to be a unique identifier."
            )

        # Constant columns
        for column in discoveries["constant_columns"]:
            insights.append(
                f"'{column}' contains only one unique value and may not be useful for analysis."
            )

        # Target candidates
        for column in discoveries["target_candidates"]:
            insights.append(
                f"'{column}' is a potential prediction target."
            )

        # Correlation insights
        numeric_df = df.select_dtypes(include="number")

        if numeric_df.shape[1] >= 2:

            correlation = numeric_df.corr()

            reported = set()

            for col1 in correlation.columns:
                for col2 in correlation.columns:

                    if col1 == col2:
                        continue

                    pair = tuple(sorted((col1, col2)))

                    if pair in reported:
                        continue

                    value = correlation.loc[col1, col2]

                    if abs(value) >= 0.80:

                        direction = (
                            "positive"
                            if value > 0
                            else "negative"
                        )

                        insights.append(
                            f"Strong {direction} correlation detected between '{col1}' and '{col2}' ({value:.2f})."
                        )

                        reported.add(pair)

        return {
            "insights": insights
        }