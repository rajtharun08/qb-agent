from fastapi import APIRouter, File, Form, UploadFile
from pydantic import BaseModel
from typing import Optional
from app.services.evaluation_service import EvaluationService
from app.services.audio_service import AudioService

router = APIRouter()
evaluation_service = EvaluationService()
audio_service = AudioService()


# ── Request models ─────────────────────────────────────────────────────────────

class PassageRequest(BaseModel):
    """Used for grammar, vocabulary, and structure evaluation."""
    passage: str


# ── Endpoints ──────────────────────────────────────────────────────────────────

@router.post("/grammar")
async def evaluate_grammar(request: PassageRequest):
    """
    Tool 1 – Grammar Evaluation.

    Evaluates grammar quality of the passage.

    Body: { "passage": "string" }
    """
    print("EVAL_ROUTES: POST /grammar")
    return await evaluation_service.execute_evaluation(
        "grammar",
        passage=request.passage,
    )


@router.post("/pronunciation")
async def evaluate_pronunciation(
    passage: str = Form(...),
    audio_file: UploadFile = File(...),
):
    """
    Tool 2 – Pronunciation Evaluation.

    Accepts audio file + original passage.
    Transcribes audio using Whisper, then evaluates how well
    the candidate pronounced the passage.

    Form fields:
        - passage    : original passage text
        - audio_file : audio file upload (.mp3, .wav etc.)
    """
    print("EVAL_ROUTES: POST /pronunciation — transcribing audio first...")

    # Step 1: Transcribe audio using Whisper
    transcript_data = await audio_service.transcribe_audio(audio_file)
    transcribed_text = transcript_data.get("transcript", "")

    print(f"EVAL_ROUTES: Transcription done — {len(transcribed_text.split())} words")

    # Step 2: Evaluate pronunciation
    return await evaluation_service.execute_evaluation(
        "pronunciation",
        passage=passage,
        transcribed_text=transcribed_text,
    )


@router.post("/reading")
async def evaluate_reading(
    passage: str = Form(...),
    audio_file: UploadFile = File(...),
    min_wpm: int = Form(140),
    max_wpm: int = Form(170),
):
    """
    Tool 3 – Reading Evaluation.

    Accepts audio file + original passage.
    Transcribes audio using Whisper, then evaluates reading quality.
    Classifies candidate as Good Reader / Average Reader / Bad Reader.

    Form fields:
        - passage    : original passage text
        - audio_file : audio file upload (.mp3, .wav etc.)
        - min_wpm    : minimum WPM (default 140)
        - max_wpm    : maximum WPM (default 170)
    """
    print("EVAL_ROUTES: POST /reading — transcribing audio first...")

    # Step 1: Transcribe audio using Whisper
    transcript_data = await audio_service.transcribe_audio(audio_file)
    transcribed_text = transcript_data.get("transcript", "")
    audio_duration_seconds = transcript_data.get("duration", 0.0)

    print(f"EVAL_ROUTES: Transcription done — {len(transcribed_text.split())} words, {audio_duration_seconds}s")

    # Step 2: Evaluate reading
    return await evaluation_service.execute_evaluation(
        "reading",
        passage=passage,
        transcribed_text=transcribed_text,
        audio_duration_seconds=audio_duration_seconds,
        min_wpm=min_wpm,
        max_wpm=max_wpm,
    )


@router.post("/vocabulary")
async def evaluate_vocabulary(request: PassageRequest):
    """
    Tool 4 – Vocabulary Richness Analyzer.

    Measures vocabulary diversity and richness using Type-Token Ratio (TTR).

    Body: { "passage": "string" }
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

    Body: { "passage": "string" }
    """
    print("EVAL_ROUTES: POST /structure")
    return await evaluation_service.execute_evaluation(
        "structure",
        passage=request.passage,
    )