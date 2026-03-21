from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from ..services.evaluation_service import EvaluationService

router = APIRouter()
evaluation_service = EvaluationService()

class PassageRequest(BaseModel):
    """Used for vocabulary and structure evaluation — passage only."""
    passage: str


class PassageWithTranscriptRequest(BaseModel):
    """Used for grammar, pronunciation and reading — needs transcribed text."""
    passage: str
    transcribed_text: str


class ReadingEvaluationRequest(BaseModel):
    """Used for reading evaluation — needs transcribed text + audio duration."""
    passage: str
    transcribed_text: str
    audio_duration_seconds: float
    min_wpm: Optional[int] = 140
    max_wpm: Optional[int] = 170

@router.post("/grammar")
async def evaluate_grammar(request: PassageWithTranscriptRequest):
    """
    Tool 1 – Grammar Evaluation.

    Compares candidate's transcribed speech against original passage.
    Use POST /api/v1/audio/transcribe first to get the transcribed_text.

    Body:
    {
        "passage"         : "original passage text",
        "transcribed_text": "transcript from /audio/transcribe"
    }
    """
    print("EVAL_ROUTES: POST /grammar")
    return await evaluation_service.execute_evaluation(
        "grammar",
        passage=request.passage,
        transcribed_text=request.transcribed_text,
    )


@router.post("/pronunciation")
async def evaluate_pronunciation(request: PassageWithTranscriptRequest):
    """
    Tool 2 – Pronunciation Evaluation.

    Evaluates how well the candidate pronounced the passage.
    Use POST /api/v1/audio/transcribe first to get the transcribed_text.

    Body:
    {
        "passage"         : "original passage text",
        "transcribed_text": "transcript from /audio/transcribe"
    }
    """
    print("EVAL_ROUTES: POST /pronunciation")
    return await evaluation_service.execute_evaluation(
        "pronunciation",
        passage=request.passage,
        transcribed_text=request.transcribed_text,
    )


@router.post("/reading")
async def evaluate_reading(request: ReadingEvaluationRequest):
    """
    Tool 3 – Reading Evaluation.

    Evaluates reading speed, fluency and classifies candidate as
    Good Reader / Average Reader / Bad Reader.
    Use POST /api/v1/audio/transcribe first to get transcribed_text and duration.

    Body:
    {
        "passage"               : "original passage text",
        "transcribed_text"      : "transcript from /audio/transcribe",
        "audio_duration_seconds": 45.0,
        "min_wpm"               : 140,
        "max_wpm"               : 170
    }
    """
    print("EVAL_ROUTES: POST /reading")
    return await evaluation_service.execute_evaluation(
        "reading",
        passage=request.passage,
        transcribed_text=request.transcribed_text,
        audio_duration_seconds=request.audio_duration_seconds,
        min_wpm=request.min_wpm,
        max_wpm=request.max_wpm,
    )


@router.post("/vocabulary")
async def evaluate_vocabulary(request: PassageRequest):
    """
    Tool 4 – Vocabulary Richness Analyzer.

    Analyses vocabulary diversity of the passage using Type-Token Ratio (TTR).
    No transcription needed — passage text only.

    Body: { "passage": "original passage text" }
    """
    print("EVAL_ROUTES: POST /vocabulary")
    return await evaluation_service.execute_evaluation(
        "vocabulary",
        passage=request.passage,
    )


@router.post("/structure")
async def evaluate_structure(request: PassageRequest):
    """
    Tool 5 – Structure Validator.

    Validates sentence and paragraph structure of the passage.
    No transcription needed — passage text only.

    Body: { "passage": "original passage text" }
    """
    print("EVAL_ROUTES: POST /structure")
    return await evaluation_service.execute_evaluation(
        "structure",
        passage=request.passage,
    )