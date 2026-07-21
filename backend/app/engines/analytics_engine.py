import numpy as np
import pandas as pd


class AnalyticsEngine:
    """
    Performs enterprise analytics on datasets.

    This engine produces numerical intelligence
    that powers forecasting, machine learning,
    optimization and executive dashboards.
    """

    def analyze(
        self,
        df: pd.DataFrame
    ) -> dict:

        numeric = df.select_dtypes(include="number")

        correlations = {}
        strongest = []

        if len(numeric.columns) >= 2:

            corr = numeric.corr().round(4)

            correlations = corr.fillna(0).to_dict()

            columns = corr.columns.tolist()

            for i in range(len(columns)):

                for j in range(i + 1, len(columns)):

                    value = corr.iloc[i, j]

                    strongest.append({
                        "column_1": columns[i],
                        "column_2": columns[j],
                        "correlation": float(value)
                    })

            strongest = sorted(
                strongest,
                key=lambda x: abs(x["correlation"]),
                reverse=True
            )

        descriptive = {}

        for column in numeric.columns:

            s = numeric[column]

            descriptive[column] = {

                "mean":
                    float(s.mean()),

                "median":
                    float(s.median()),

                "minimum":
                    float(s.min()),

                "maximum":
                    float(s.max()),

                "variance":
                    float(s.var()) if len(s) > 1 else 0,

                "standard_deviation":
                    float(s.std()) if len(s) > 1 else 0,

                "skewness":
                    float(s.skew()) if len(s) > 2 else 0,

                "kurtosis":
                    float(s.kurtosis()) if len(s) > 3 else 0
            }

        missing_patterns = {}

        for column in df.columns:

            missing_patterns[column] = {

                "missing":

                    int(df[column].isna().sum()),

                "percentage":

                    round(
                        (df[column].isna().sum() / len(df)) * 100,
                        2
                    )
            }

        outliers = {}

        for column in numeric.columns:

            s = numeric[column]

            q1 = s.quantile(0.25)
            q3 = s.quantile(0.75)

            iqr = q3 - q1

            lower = q1 - (1.5 * iqr)
            upper = q3 + (1.5 * iqr)

            count = len(
                s[
                    (s < lower) |
                    (s > upper)
                ]
            )

            outliers[column] = count

        quality = {

            "rows":

                len(df),

            "columns":

                len(df.columns),

            "numeric_columns":

                len(numeric.columns),

            "categorical_columns":

                len(df.select_dtypes(exclude="number").columns),

            "missing_values":

                int(df.isna().sum().sum()),

            "duplicate_rows":

                int(df.duplicated().sum())
        }

        ml_ready = {

            "ready":

                quality["missing_values"] == 0,

            "numeric_features":

                len(numeric.columns),

            "potential_targets":

                numeric.columns.tolist()
        }

        return {

            "descriptive_statistics":
                descriptive,

            "correlation_matrix":
                correlations,

            "strongest_correlations":
                strongest[:10],

            "missing_patterns":
                missing_patterns,

            "outliers":
                outliers,

            "quality_metrics":
                quality,

            "machine_learning_readiness":
                ml_ready
        }