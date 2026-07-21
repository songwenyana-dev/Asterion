from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.dataset import Dataset
from app.schemas.dataset_preview import DatasetPreviewSchema
from app.services.dataset_service import DatasetService

router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"]
)

dataset_service = DatasetService()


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


@router.get(
    "/{dataset_id}/preview",
    response_model=DatasetPreviewSchema
)
def dataset_preview(
    dataset_id: str,
    db: Session = Depends(get_db)
):
    """
    Returns a preview of a dataset for the Dataset Explorer.
    """

    try:
        preview = dataset_service.get_dataset_preview(
            db=db,
            dataset_id=dataset_id
        )

        return DatasetPreviewSchema.model_validate(preview)

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )