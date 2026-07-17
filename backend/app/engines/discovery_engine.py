import pandas as pd


class DiscoveryEngine:
    """
    Discovers important characteristics of a dataset that can
    drive analytics, machine learning and recommendations.
    """

    def discover(self, df: pd.DataFrame) -> dict:

        discoveries = {
            "potential_primary_keys": [],
            "datetime_columns": [],
            "high_cardinality_columns": [],
            "constant_columns": [],
            "target_candidates": []
        }

        total_rows = len(df)

        for column in df.columns:

            # Potential Primary Key
            if df[column].nunique() == total_rows:
                discoveries["potential_primary_keys"].append(column)

            # Constant Column
            if df[column].nunique() == 1:
                discoveries["constant_columns"].append(column)

            # High Cardinality
            if df[column].nunique() > 0.7 * total_rows:
                discoveries["high_cardinality_columns"].append(column)

            # Datetime Detection
            if pd.api.types.is_datetime64_any_dtype(df[column]):
                discoveries["datetime_columns"].append(column)

            # Target Candidates
            column_name = column.lower()

            if any(keyword in column_name for keyword in [
                "target",
                "label",
                "class",
                "outcome",
                "salary",
                "price",
                "sales",
                "revenue",
                "profit"
            ]):
                discoveries["target_candidates"].append(column)

        return discoveries