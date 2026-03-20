from pydantic import BaseModel, Field
from typing import Optional

class EvaluationOutput(BaseModel):
    evaluation_type: str
    score: Optional[float] = None
    feedback: str
    detailed_results: dict = Field(default_factory=dict)

    
class PassageRequest(BaseModel):
    """Used for grammar, pronunciation, vocabulary, and structure evaluation."""
    passage: str


class ReadingEvaluationRequest(BaseModel):
    """Used for reading evaluation — needs transcription and audio duration."""
    passage: str
    transcribed_text: str
    audio_duration_seconds: float
    min_wpm: Optional[int] = 140
    max_wpm: Optional[int] = 170