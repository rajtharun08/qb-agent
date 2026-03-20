from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
from ..schemas.tool_schemas import ReadingEvaluationResult, ReadingEvaluationOutput
load_dotenv()



def evaluate_reading(
    original_passage: str,
    transcribed_text: str,
    audio_duration_seconds: float,
    min_wpm: int = 140,
    max_wpm: int = 170,
) -> str:
    """
    Evaluate reading skills based on speed, fluency, and pronunciation accuracy.
    Classifies the candidate as Good Reader / Average Reader / Bad Reader.

    Classification:
        Good Reader    → overall_score >= 75
        Average Reader → overall_score 50 - 74
        Bad Reader     → overall_score < 50

    Args:
        original_passage (str): The original passage to be read.
        transcribed_text (str): The candidate's transcribed speech.
        audio_duration_seconds (float): Duration of the audio in seconds.
        min_wpm (int): Minimum acceptable words per minute (default 140).
        max_wpm (int): Maximum acceptable words per minute (default 170).

    Returns:
        str: JSON string with reading evaluation results.
    """
    print("TOOL: Evaluating reading - speed, fluency, pronunciation, and classification")

    # Deterministic WPM calculation
    transcribed_words = len(transcribed_text.split())
    audio_duration_minutes = audio_duration_seconds / 60
    reading_speed_wpm = round(transcribed_words / audio_duration_minutes, 2) if audio_duration_minutes > 0 else 0

    if reading_speed_wpm < min_wpm:
        speed_assessment = "below_average"
    elif reading_speed_wpm > max_wpm:
        speed_assessment = "above_average"
    else:
        speed_assessment = "average"

    max_tokens = int(os.getenv("MAX_TOKENS_FROM_TOOLS", 1500))
    llm = ChatOpenAI(model="gpt-4o-mini", max_tokens=max_tokens, temperature=0.3)
    structured_llm = llm.with_structured_output(ReadingEvaluationOutput, method="function_calling")

    prompt = f"""You are an expert English reading and pronunciation evaluator.

Evaluate the candidate's reading performance based on the provided metrics and transcription quality.

ORIGINAL PASSAGE:
{original_passage}

CANDIDATE'S TRANSCRIBED TEXT:
{transcribed_text}

READING METRICS:
- Words Per Minute (WPM): {reading_speed_wpm}
- Expected Range: {min_wpm}-{max_wpm} WPM
- Reading Speed Assessment: {speed_assessment}
- Total words spoken: {transcribed_words}
- Audio duration: {audio_duration_seconds} seconds

Provide evaluation with:
1. reader_classification: classify strictly as one of:
   "Good Reader"    → overall_score >= 75
   "Average Reader" → overall_score 50-74
   "Bad Reader"     → overall_score < 50
2. reading_speed_wpm: use pre-computed value {reading_speed_wpm}
3. reading_speed_assessment: use pre-computed value "{speed_assessment}"
4. fluency_score (0-100): based on smooth delivery and appropriate pausing
5. pronunciation_accuracy (0-100): based on transcription accuracy vs original
6. overall_score (0-100): weighted average of all metrics
7. feedback: specific observations about the reading performance
8. recommendations: actionable improvement suggestions

Ensure reader_classification matches the overall_score threshold strictly."""

    result: ReadingEvaluationOutput = structured_llm.invoke(prompt)
    result.evaluation.reading_speed_wpm = reading_speed_wpm
    result.evaluation.reading_speed_assessment = speed_assessment
    return result.model_dump_json()