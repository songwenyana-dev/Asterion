from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.dataset_profiler import DatasetProfiler
from app.services.dataset_reader import DatasetReader
from app.services.upload_service import UploadService

router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)

upload_service = UploadService()
dataset_reader = DatasetReader()
dataset_profiler = DatasetProfiler()


@router.post("/")
async def upload_dataset(file: UploadFile = File(...)):
    """
    Upload a dataset and generate a profile.
    """

    if not await upload_service.validate_upload(file):
        raise HTTPException(
            status_code=400,
            detail="Only CSV and Excel files are supported."
        )

    dataframe = await dataset_reader.read(file)

    profile = dataset_profiler.profile(dataframe)

    return {
        "filename": file.filename,
        "status": "accepted",
        "profile": profile
    }