import pandas as pd


class InsightEngine:
    """
    Generates business-friendly insights from dataset profiling
    and discovery results.
    """

    def generate(self, df: pd.DataFrame, profile: dict, discoveries: dict) -> dict:

        insights = []

        # Dataset quality
        if profile["missing_values"] == 0:
            insights.append(
                "Dataset quality is excellent. No missing values were detected."
            )
        else:
            insights.append(
                f"{profile['missing_values']} missing values were detected and should be addressed before advanced analytics."
            )

        if profile["duplicate_rows"] == 0:
            insights.append(
                "No duplicate records were found."
            )
        else:
            insights.append(
                f"{profile['duplicate_rows']} duplicate records were detected."
            )

        # Primary keys
        if discoveries["potential_primary_keys"]:
            insights.append(
                "Potential unique identifiers detected: "
                + ", ".join(discoveries["potential_primary_keys"])
            )

        # Constant columns
        if discoveries["constant_columns"]:
            insights.append(
                "Columns with no variation: "
                + ", ".join(discoveries["constant_columns"])
            )

        # Binary columns
        if discoveries["binary_columns"]:
            insights.append(
                "Binary variables detected: "
                + ", ".join(discoveries["binary_columns"])
            )

        # Target candidates
        if discoveries["target_candidates"]:
            insights.append(
                "Potential prediction targets identified: "
                + ", ".join(discoveries["target_candidates"])
            )

        # Missing values by column
        for column, percent in discoveries["percentage_missing"].items():
            if percent >= 20:
                insights.append(
                    f"'{column}' has {percent}% missing values and requires attention."
                )

        # Correlation analysis
        numeric_df = df.select_dtypes(include="number")

        if numeric_df.shape[1] >= 2:

            correlation = numeric_df.corr(numeric_only=True)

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
                            f"Strong {direction} relationship detected between '{col1}' and '{col2}' ({value:.2f})."
                        )

                        reported.add(pair)

        return {
            "insights": insights
        }