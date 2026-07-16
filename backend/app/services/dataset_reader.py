from pathlib import Path

import pandas as pd
from fastapi import UploadFile


class DatasetReader:
    """
    Responsible for reading uploaded datasets into pandas DataFrames.
    """

    async def read(self, file: UploadFile) -> pd.DataFrame:
        """
        Read a CSV or Excel file into a pandas DataFrame.
        """

        extension = Path(file.filename).suffix.lower()

        if extension == ".csv":
            return pd.read_csv(file.file)

        if extension == ".xlsx":
            return pd.read_excel(file.file)

        raise ValueError("Unsupported file type.")