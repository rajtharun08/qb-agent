from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Literal
from sqlalchemy.orm import Session
from ..services.admin_service import AdminService
from ..db.database import get_db

router = APIRouter()
admin_service = AdminService()


class GenerateQuestionRequest(BaseModel):
    type: Literal["grammar", "comprehension"]
    topic: str
    difficulty: Literal["beginner", "intermediate", "advanced"]
    count: str


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.post("/generate")
async def generate_question(request: GenerateQuestionRequest):
    """
    Generate grammar MCQs or comprehension passages.

    Body:
    {
        "type"       : "grammar" | "comprehension",
        "topic"      : "tenses",
        "difficulty" : "beginner" | "intermediate" | "advanced",
        "count"      : "5"
    }
    """
    print(f"ADMIN_ROUTES: POST /generate — type={request.type}, topic={request.topic}")
    return await admin_service.execute_agent(
        request.type,
        request.topic,
        request.difficulty,
        request.count,
    )



@router.get("/questions")
def get_all_questions(db: Session = Depends(get_db)):
    """
    Fetch all grammar questions from DB.

    Returns list of all grammar questions with their options and answers.
    """
    print("ADMIN_ROUTES: GET /questions")
    return admin_service.get_all_questions(db)


@router.get("/questions/{question_id}")
def get_question_by_id(question_id: int, db: Session = Depends(get_db)):
    """
    Fetch a single grammar question by ID.

    Path param: question_id (int)
    """
    print(f"ADMIN_ROUTES: GET /questions/{question_id}")
    return admin_service.get_question_by_id(db, question_id)


@router.get("/passages")
def get_all_passages(db: Session = Depends(get_db)):
    """
    Fetch all comprehension passages from DB with their questions.

    Returns list of all passages — use passage_text when sending
    to the reading evaluation endpoint.
    """
    print("ADMIN_ROUTES: GET /passages")
    return admin_service.get_all_passages(db)


@router.get("/passages/{passage_id}")
def get_passage_by_id(passage_id: int, db: Session = Depends(get_db)):
    """
    Fetch a single comprehension passage by ID with its questions.

    Path param: passage_id (int)
    """
    print(f"ADMIN_ROUTES: GET /passages/{passage_id}")
    return admin_service.get_passage_by_id(db, passage_id)