from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.dataset import Dataset

router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"]
)


@router.get("/")
def list_datasets(
    db: Session = Depends(get_db)
):
    """
    Returns every dataset registered in Asterion.
    """

    datasets = db.query(Dataset).all()

    return [
        {
            "dataset_id": dataset.dataset_id,
            "original_filename": dataset.original_filename,
            "rows": dataset.rows,
            "columns": dataset.columns,
            "created_at": dataset.created_at
        }
        for dataset in datasets
    ]