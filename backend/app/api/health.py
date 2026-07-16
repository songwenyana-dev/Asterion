from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def root():
    return {
        "application": "Asterion",
        "status": "running",
        "version": "0.1.0"
    }


@router.get("/health")
def health():
    return {
        "status": "healthy"
    }