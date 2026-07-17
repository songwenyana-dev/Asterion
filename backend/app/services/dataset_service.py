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