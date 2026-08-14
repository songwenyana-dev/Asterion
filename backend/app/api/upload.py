from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.engines.orchestrator import AsterionOrchestrator
from app.schemas.dashboard import DashboardSchema
from app.services.dataset_reader import DatasetReader
from app.services.dataset_service import DatasetService
from app.services.upload_service import UploadService
from app.storage.dataset_storage import DatasetStorage

router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)

upload_service = UploadService()
dataset_reader = DatasetReader()
dataset_storage = DatasetStorage()
dataset_service = DatasetService()
orchestrator = AsterionOrchestrator()


@router.post(
    "/",
    response_model=DashboardSchema
)
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload a dataset, store it permanently,
    register it in the database,
    and generate the complete Asterion Dashboard.
    """

    if not await upload_service.validate_upload(file):
        raise HTTPException(
            status_code=400,
            detail="Only CSV and Excel files under 100MB are supported."
        )

    try:
        storage = await dataset_storage.save(file)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    try:
        dataframe = await dataset_reader.read(file)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to read dataset: {exc}"
        )

    dashboard = orchestrator.process(
        dataframe=dataframe,
        dataset_id=storage["dataset_id"],
        filename=file.filename
    )

    dataset_service.create_dataset(
        db=db,
        dataset_id=storage["dataset_id"],
        original_filename=file.filename,
        stored_filename=storage["filename"],
        file_path=storage["path"],
        rows=dashboard["overview"]["rows"],
        columns=dashboard["overview"]["columns"],
    )

    response = DashboardSchema.model_validate(dashboard)

    return response