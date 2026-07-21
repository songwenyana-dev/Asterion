import pandas as pd


class StatisticalEngine:
    """
    Generates enterprise statistical profiles
    for every column in a dataset.
    """

    def generate(self, df: pd.DataFrame) -> dict:

        result = {
            "numeric_columns": {},
            "categorical_columns": {}
        }

        # -------------------------------------------------
        # Numeric Statistics
        # -------------------------------------------------

        numeric_df = df.select_dtypes(include="number")

        for column in numeric_df.columns:

            series = numeric_df[column].dropna()

            if len(series) == 0:
                continue

            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)

            iqr = q3 - q1

            lower = q1 - (1.5 * iqr)
            upper = q3 + (1.5 * iqr)

            outliers = series[
                (series < lower) |
                (series > upper)
            ]

            result["numeric_columns"][column] = {

                "count": int(series.count()),

                "missing":
                int(df[column].isna().sum()),

                "missing_percentage":
                round(
                    (df[column].isna().sum() / len(df)) * 100,
                    2
                ),

                "mean":
                float(series.mean()),

                "median":
                float(series.median()),

                "mode":
                float(series.mode().iloc[0])
                if not series.mode().empty
                else None,

                "minimum":
                float(series.min()),

                "maximum":
                float(series.max()),

                "variance":
                float(series.var())
                if len(series) > 1
                else 0,

                "standard_deviation":
                float(series.std())
                if len(series) > 1
                else 0,

                "q1":
                float(q1),

                "q3":
                float(q3),

                "iqr":
                float(iqr),

                "skewness":
                float(series.skew())
                if len(series) > 2
                else 0,

                "kurtosis":
                float(series.kurtosis())
                if len(series) > 3
                else 0,

                "outlier_count":
                int(len(outliers))
            }

        # -------------------------------------------------
        # Categorical Statistics
        # -------------------------------------------------

        categorical_df = df.select_dtypes(exclude="number")

        for column in categorical_df.columns:

            series = categorical_df[column].dropna()

            value_counts = series.value_counts()

            result["categorical_columns"][column] = {

                "count":
                int(series.count()),

                "missing":
                int(df[column].isna().sum()),

                "missing_percentage":
                round(
                    (df[column].isna().sum() / len(df)) * 100,
                    2
                ),

                "unique_values":
                int(series.nunique()),

                "cardinality":
                int(series.nunique()),

                "most_common":
                str(value_counts.index[0])
                if len(value_counts)
                else None,

                "least_common":
                str(value_counts.index[-1])
                if len(value_counts)
                else None,

                "frequency_distribution":
                value_counts.to_dict()

            }

        return result