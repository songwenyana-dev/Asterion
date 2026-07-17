import pandas as pd


class AnalyticsEngine:
    """
    Performs statistical analysis on datasets.
    """

    def analyze(self, df: pd.DataFrame) -> dict:

        numeric_df = df.select_dtypes(include="number")

        statistics = {}

        for column in numeric_df.columns:

            statistics[column] = {
                "mean": round(float(numeric_df[column].mean()), 2),
                "median": round(float(numeric_df[column].median()), 2),
                "minimum": round(float(numeric_df[column].min()), 2),
                "maximum": round(float(numeric_df[column].max()), 2),
                "standard_deviation": round(float(numeric_df[column].std()), 2),
            }

        correlations = {}

        if len(numeric_df.columns) >= 2:

            corr_matrix = numeric_df.corr()

            for col1 in corr_matrix.columns:
                correlations[col1] = {}

                for col2 in corr_matrix.columns:
                    correlations[col1][col2] = round(
                        float(corr_matrix.loc[col1, col2]),
                        3
                    )

        return {
            "statistics": statistics,
            "correlations": correlations
        }