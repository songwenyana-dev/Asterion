from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.database import Base
from app.database.database import engine

# Import models
from app.models.dataset import Dataset

from app.api.router import router


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Asterion",
    description="Decision Intelligence Platform",
    version="0.4.0"
)


# ==========================================
# CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# Routes
# ==========================================

app.include_router(router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Asterion",
        "status": "running"
    }