from fastapi import APIRouter, Form, HTTPException
import pandas as pd

from app.services.dataset_reader import DatasetReader
from app.intelligence.question_answering import QuestionAnswerer

router = APIRouter(
    prefix="/questions",
    tags=["Questions"]
)

question_answerer = QuestionAnswerer()
dataset_reader = DatasetReader()


@router.post("/")
async def ask_question(
    dataset_filename: str = Form(...),
    question: str = Form(...)
):
    """
    Ask a natural-language question about an uploaded dataset.

    The answer is derived from actual data and analytical results,
    not from fabricating responses. If the system cannot determine
    the answer reliably, it will say so.
    """

    try:
        dataframe = dataset_reader.read_from_disk(dataset_filename)
    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    if not question or not question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question is required."
        )

    result = question_answerer.answer(
        question=question,
        dataframe=dataframe,
    )

    return result
