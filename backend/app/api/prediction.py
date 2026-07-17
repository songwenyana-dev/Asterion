from fastapi import APIRouter, HTTPException

from app.engines.prediction_engine import PredictionEngine
from app.services.dataset_reader import DatasetReader

router = APIRouter(
    prefix="/predict",
    tags=["Prediction"]
)

prediction_engine = PredictionEngine()
dataset_reader = DatasetReader()


@router.post("/")
async def train_model(
    filename: str,
    target: str
):
    """
    Train a machine learning model using an uploaded dataset.
    """

    try:

        dataframe = dataset_reader.read_from_disk(filename)

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    result = prediction_engine.train(
        dataframe,
        target
    )

    return result