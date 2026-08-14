import pandas as pd
from pandas.api.types import (
    is_datetime64_any_dtype,
    is_numeric_dtype,
    is_string_dtype,
)


class DiscoveryEngine:
    """
    Automatically discovers meaningful characteristics within a dataset.
    """

    HIGH_CARDINALITY_THRESHOLD = 0.70
    LOW_CARDINALITY_THRESHOLD = 20

    def discover(self, df: pd.DataFrame) -> dict:

        discoveries = {
            "potential_primary_keys": [],
            "datetime_columns": [],
            "high_cardinality_columns": [],
            "constant_columns": [],
            "categorical_columns": [],
            "numeric_columns": [],
            "binary_columns": [],
            "target_candidates": [],
            "identifier_columns": [],
            "percentage_missing": {},
        }

        total_rows = len(df)

        for column in df.columns:

            series = df[column]

            unique = series.nunique(dropna=True)

            missing_percentage = round(
                (series.isna().sum() / total_rows) * 100,
                2
            )

            discoveries["percentage_missing"][column] = missing_percentage

            if unique == total_rows:
                discoveries["potential_primary_keys"].append(column)

            if unique == 1:
                discoveries["constant_columns"].append(column)

            if unique >= total_rows * self.HIGH_CARDINALITY_THRESHOLD:
                discoveries["high_cardinality_columns"].append(column)

            if is_datetime64_any_dtype(series):
                discoveries["datetime_columns"].append(column)

            if is_numeric_dtype(series):
                discoveries["numeric_columns"].append(column)

            if is_string_dtype(series):
                discoveries["categorical_columns"].append(column)

            if unique == 2:
                discoveries["binary_columns"].append(column)

            column_name = column.lower()

            if column_name.endswith("id") or column_name == "id":
                discoveries["identifier_columns"].append(column)

            if any(
                keyword in column_name
                for keyword in (
                    "target",
                    "label",
                    "class",
                    "outcome",
                    "salary",
                    "price",
                    "sales",
                    "revenue",
                    "profit",
                    "churn",
                    "default",
                )
            ):
                discoveries["target_candidates"].append(column)

        return discoveries