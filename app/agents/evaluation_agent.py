from pydantic import BaseModel, Field
from typing import Optional
from dotenv import load_dotenv
from langchain.agents import create_agent
from .prompts import EVALUATION_SYSTEM_PROMPT
from ..tools.grammar_evaluation_tool import evaluate_grammar
from ..tools.pronunciation_evaluation_tool import evaluate_pronunciation
from ..tools.reading_evaluation_tool import evaluate_reading
from ..tools.vocabulary_evaluation_tool import analyze_vocabulary
from ..tools.structure_evaluation_tool import validate_structure
from langchain.agents.middleware import ToolCallLimitMiddleware

load_dotenv()

# Each tool called exactly once per request
grammar_limiter       = ToolCallLimitMiddleware(tool_name="evaluate_grammar",       run_limit=1, exit_behavior="error")
pronunciation_limiter = ToolCallLimitMiddleware(tool_name="evaluate_pronunciation",  run_limit=1, exit_behavior="error")
reading_limiter       = ToolCallLimitMiddleware(tool_name="evaluate_reading",        run_limit=1, exit_behavior="error")
vocabulary_limiter    = ToolCallLimitMiddleware(tool_name="analyze_vocabulary",      run_limit=1, exit_behavior="error")
structure_limiter     = ToolCallLimitMiddleware(tool_name="validate_structure",      run_limit=1, exit_behavior="error")


class EvaluationOutput(BaseModel):
    evaluation_type: str
    score: Optional[float] = None
    feedback: str
    detailed_results: dict = Field(default_factory=dict)


def build_evaluation_agent():
    return create_agent(
        model="gpt-4o-mini",
        tools=[
            evaluate_grammar,
            evaluate_pronunciation,
            evaluate_reading,
            analyze_vocabulary,
            validate_structure,
        ],
        middleware=[
            grammar_limiter,
            pronunciation_limiter,
            reading_limiter,
            vocabulary_limiter,
            structure_limiter,
        ],
        system_prompt=EVALUATION_SYSTEM_PROMPT,
        response_format=EvaluationOutput,
    )


async def run_evaluation_agent(evaluation_type: str, **kwargs):
    """
    Run the evaluation agent for the specified evaluation type.

    Args:
        evaluation_type : "grammar" | "pronunciation" | "reading" | "vocabulary" | "structure"
        **kwargs:
            - grammar      : passage (str), transcribed_text (str)
            - pronunciation: passage (str), transcribed_text (str)
            - reading      : passage (str), transcribed_text (str), audio_duration_seconds (float)
            - vocabulary   : passage (str)
            - structure    : passage (str)

    Returns:
        dict with keys: message, evaluation_type, evaluation, status
    """
    print(f"EVALUATION_AGENT: Running for evaluation_type={evaluation_type}")

    agent = build_evaluation_agent()
    print("EVALUATION_AGENT: Agent built successfully, invoking now...")

    if evaluation_type == "grammar":
        user_message = f"""Please evaluate the candidate's grammar.

Original Passage:
{kwargs.get('passage', '')}

Candidate's Transcribed Text:
{kwargs.get('transcribed_text', '')}

Use the evaluate_grammar tool to perform the assessment."""

    elif evaluation_type == "pronunciation":
        user_message = f"""Please evaluate the candidate's pronunciation.

Original Passage:
{kwargs.get('passage', '')}

Candidate's Transcribed Speech:
{kwargs.get('transcribed_text', '')}

Use the evaluate_pronunciation tool to assess how well the candidate pronounced the passage."""

    elif evaluation_type == "reading":
        user_message = f"""Please evaluate the candidate's reading performance.

Original Passage:
{kwargs.get('passage', '')}

Candidate's Transcribed Text:
{kwargs.get('transcribed_text', '')}

Audio Duration: {kwargs.get('audio_duration_seconds', 0)} seconds

Use the evaluate_reading tool to assess reading speed, fluency, pronunciation,
and classify as Good Reader / Average Reader / Bad Reader."""

    elif evaluation_type == "vocabulary":
        user_message = f"""Please analyse the vocabulary richness of the following passage.

Passage:
{kwargs.get('passage', '')}

Use the analyze_vocabulary tool to perform the assessment."""

    elif evaluation_type == "structure":
        user_message = f"""Please validate the sentence and paragraph structure of the following passage.

Passage:
{kwargs.get('passage', '')}

Use the validate_structure tool to perform the assessment."""

    else:
        raise ValueError(f"Unknown evaluation_type: {evaluation_type}")

    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": user_message
            }
        ]
    })

    structured: EvaluationOutput = result.get("structured_response") or result
    print(f"EVALUATION_AGENT: Structured output received: {structured}")

    return {
        "message": f"{evaluation_type} evaluation completed",
        "evaluation_type": evaluation_type,
        "evaluation": structured.model_dump() if hasattr(structured, "model_dump") else structured,
        "status": "success",
    }