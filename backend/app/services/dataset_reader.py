from pathlib import Path

import pandas as pd
from fastapi import UploadFile


class DatasetReader:
    """
    Responsible for reading uploaded datasets into pandas DataFrames.

    Security:
        - read_from_disk() validates filenames to prevent path traversal.
        - Only allows reading from the datasets directory.
    """

    MAX_FILE_SIZE = 100 * 1024 * 1024

    async def read(self, file: UploadFile) -> pd.DataFrame:
        """
        Read a CSV or Excel file into a pandas DataFrame.
        """

        extension = Path(file.filename).suffix.lower()

        if extension == ".csv":
            try:
                return pd.read_csv(file.file)
            except pd.errors.EmptyDataError:
                return pd.DataFrame()

        if extension == ".xlsx":
            try:
                return pd.read_excel(file.file)
            except Exception:
                return pd.DataFrame()

        raise ValueError("Unsupported file type.")

    def read_from_disk(self, filename: str) -> pd.DataFrame:
        """
        Read a stored dataset from the datasets directory.

        Security:
            - Validates that the resolved path is within the datasets directory.
            - Rejects path traversal attempts.
        """

        datasets_dir = Path("datasets").resolve()
        path = (datasets_dir / filename).resolve()

        if not path.is_relative_to(datasets_dir):
            raise ValueError(
                f"Invalid filename: path traversal detected."
            )

        if not path.exists():
            raise FileNotFoundError(
                f"Dataset file not found: {path}"
            )

        if path.stat().st_size > self.MAX_FILE_SIZE:
            raise ValueError(
                f"File too large: {path.stat().st_size} bytes "
                f"(max {self.MAX_FILE_SIZE})"
            )

        extension = path.suffix.lower()

        if extension == ".csv":
            try:
                return pd.read_csv(path)
            except pd.errors.EmptyDataError:
                return pd.DataFrame()

        if extension == ".xlsx":
            try:
                return pd.read_excel(path)
            except Exception:
                return pd.DataFrame()

        raise ValueError(
            f"Unsupported file type: {extension}"
        )