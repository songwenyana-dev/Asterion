import pandas as pd


class DatasetProfiler:
    """
    Responsible for generating a basic profile of a dataset.
    """

    def profile(self, df: pd.DataFrame) -> dict:
        """
        Generate summary information about a pandas DataFrame.
        """

        numeric_columns = df.select_dtypes(include="number").columns.tolist()
        categorical_columns = df.select_dtypes(exclude="number").columns.tolist()

        memory_usage = int(df.memory_usage(deep=True).sum())

        data_types = {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        }

        return {
            "rows": df.shape[0],
            "columns": df.shape[1],
            "column_names": df.columns.tolist(),
            "numeric_columns": numeric_columns,
            "categorical_columns": categorical_columns,
            "missing_values": int(df.isna().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "memory_usage_bytes": memory_usage,
            "memory_usage_kb": round(memory_usage / 1024, 2),
            "data_types": data_types
        }