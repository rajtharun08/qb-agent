from pydantic import BaseModel
from typing import List, Optional,Literal

class QuestionOutput(BaseModel):
    question: str
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    passage: Optional[str] = None
    topic: Optional[str] = None       # injected after agent call
    difficulty: Optional[str] = None  # injected after agent call


class QuestionBankOutput(BaseModel):
    questions: List[QuestionOutput]

class GenerateQuestionRequest(BaseModel):
    type: Literal["grammar", "comprehension"]
    topic: str
    difficulty: Literal["beginner", "intermediate", "advanced"]
    count: str

