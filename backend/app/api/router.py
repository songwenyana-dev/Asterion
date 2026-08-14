from fastapi import APIRouter

from app.api.health import router as health_router
from app.api.upload import router as upload_router
from app.api.prediction import router as prediction_router
from app.api.datasets import router as datasets_router
from app.api.questions import router as questions_router

router = APIRouter()

router.include_router(health_router)

router.include_router(upload_router)

router.include_router(prediction_router)

router.include_router(datasets_router)

router.include_router(questions_router)