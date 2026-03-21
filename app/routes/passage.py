from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..db.database import get_db
from ..models.qb_comprehension import ComprehensionPassage
from ..services.tts_service import generate_speech

router = APIRouter()


class PlayPassageRequest(BaseModel):
    passage_id: int


@router.post("/play")
async def play_passage(request: PlayPassageRequest, db: Session = Depends(get_db)):
    """
    Convert a saved comprehension passage to audio using TTS.

    Fetches the passage from DB by ID, converts to speech using
    OpenAI TTS, saves audio to audios/output/ and returns the URL.

    Body: { "passage_id": 1 }

    Response:
    {
        "message"     : "Passage audio generated successfully",
        "passage_id"  : 1,
        "passage_text": "...",
        "audio_url"   : "audios/output/passage_1.mp3"
    }
    """
    print(f"PASSAGE_ROUTES: POST /play — passage_id={request.passage_id}")

    # Step 1: Fetch passage from DB
    passage = db.query(ComprehensionPassage).filter(
        ComprehensionPassage.id == request.passage_id
    ).first()

    if not passage:
        return {
            "success": False,
            "error": f"Passage with id {request.passage_id} not found"
        }

    # Step 2: Generate audio using TTS
    output_filename = f"passage_{request.passage_id}.mp3"
    audio_response = await generate_speech(
        text=passage.passage_text,
        output_filename=output_filename
    )

    print(f"PASSAGE_ROUTES: Audio generated — {audio_response['audio_url']}")

    return {
        "message": "Passage audio generated successfully",
        "passage_id": passage.id,
        "passage_text": passage.passage_text,
        "audio_url": audio_response["audio_url"],
    }