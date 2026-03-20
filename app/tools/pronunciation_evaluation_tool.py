from pydantic import BaseModel
from typing import List
from langchain_openai import ChatOpenAI
from difflib import SequenceMatcher
import os
from dotenv import load_dotenv

load_dotenv()


class PronunciationEvaluationResult(BaseModel):
    score: float                  # 0-100
    clarity_score: float          # 0-100
    difficult_sounds: List[str]   # words the candidate mispronounced
    feedback: str
    recommendations: str


class PronunciationEvaluationOutput(BaseModel):
    evaluation: PronunciationEvaluationResult


def evaluate_pronunciation(original_passage: str, transcribed_text: str) -> str:
    """
    Evaluate how well the candidate pronounced the passage.

    Compares the original passage against the Whisper transcription to
    identify mispronounced or skipped words.

    Args:
        original_passage (str): The passage the candidate was supposed to read.
        transcribed_text (str): Whisper transcription of the candidate's audio.

    Returns:
        str: JSON string with pronunciation evaluation results.
    """
    print("TOOL: Evaluating candidate pronunciation via transcription comparison")

    # Deterministic similarity score
    similarity = SequenceMatcher(None, original_passage.lower(), transcribed_text.lower()).ratio()
    pronunciation_score = round(similarity * 100, 2)

    max_tokens = int(os.getenv("MAX_TOKENS_FROM_TOOLS", 1500))
    llm = ChatOpenAI(model="gpt-4o-mini", max_tokens=max_tokens, temperature=0.3)
    structured_llm = llm.with_structured_output(PronunciationEvaluationOutput, method="function_calling")

    prompt = f"""You are an expert English pronunciation coach.
Evaluate how well the candidate pronounced the passage based on the difference
between the original passage and the Whisper transcription of their speech.

ORIGINAL PASSAGE:
{original_passage}

CANDIDATE'S TRANSCRIBED SPEECH:
{transcribed_text}

PRE-COMPUTED SIMILARITY: {pronunciation_score}%

Words that appear in the original but are missing or different in the transcription
indicate pronunciation errors that Whisper could not recognise.

Provide evaluation with:
1. score (0-100): use pre-computed similarity of {pronunciation_score}% as base
2. clarity_score (0-100): how clearly words were articulated
3. difficult_sounds: list of specific words the candidate mispronounced or skipped
4. feedback: specific observations about the candidate's pronunciation
5. recommendations: actionable tips to improve pronunciation"""

    result: PronunciationEvaluationOutput = structured_llm.invoke(prompt)
    return result.model_dump_json()