from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from app.models.dataset import Dataset


class DatasetService:
    """
    Handles database operations for datasets.
    """

    def create_dataset(
        self,
        db: Session,
        dataset_id: str,
        original_filename: str,
        stored_filename: str,
        file_path: str,
        rows: int,
        columns: int,
    ) -> Dataset:

        dataset = Dataset(
            dataset_id=dataset_id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_path=file_path,
            rows=rows,
            columns=columns,
        )

        db.add(dataset)
        db.commit()
        db.refresh(dataset)

        return dataset

    def get_dataset_preview(
        self,
        db: Session,
        dataset_id: str,
        limit: int = 100,
    ) -> dict:

        dataset = (
            db.query(Dataset)
            .filter(Dataset.dataset_id == dataset_id)
            .first()
        )

        if dataset is None:
            raise ValueError("Dataset not found.")

        path = Path(dataset.file_path)

        if path.suffix.lower() == ".csv":
            dataframe = pd.read_csv(path)
        else:
            dataframe = pd.read_excel(path)

        return {
            "dataset_id": dataset.dataset_id,
            "columns": dataframe.columns.tolist(),
            "rows": dataframe.head(limit).to_dict(orient="records"),
            "total_rows": len(dataframe),
            "total_columns": len(dataframe.columns),
        }