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

        return {
            "rows": df.shape[0],
            "columns": df.shape[1],
            "column_names": df.columns.tolist(),
            "numeric_columns": numeric_columns,
            "categorical_columns": categorical_columns,
            "missing_values": int(df.isna().sum().sum())
        }