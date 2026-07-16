from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def root():
    return {
        "company": "Asterion",
        "product": "Decision Intelligence Platform",
        "version": "0.1.0",
        "status": "operational",
        "message": "Welcome to Asterion.",
    }


@router.get("/health")
def health():
    return {
        "status": "healthy"
    }