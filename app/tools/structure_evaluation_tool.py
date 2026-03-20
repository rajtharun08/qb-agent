from langchain_openai import ChatOpenAI
import os
import re
from dotenv import load_dotenv
from ..schemas.tool_schemas import StructureValidationResult, StructureValidationOutput 
load_dotenv()




def validate_structure(passage: str) -> str:
    """
    Validate sentence and paragraph structure of a passage.

    Args:
        passage (str): The text passage to validate.

    Returns:
        str: JSON string with structure validation results.
    """
    print("TOOL: Validating sentence and paragraph structure")

    # Deterministic pre-computation
    sentences = [s.strip() for s in re.split(r"[.!?]+", passage) if s.strip()]
    sentence_count = len(sentences)
    total_words = len(passage.split())
    avg_sentence_length = round(total_words / sentence_count, 2) if sentence_count > 0 else 0.0

    max_tokens = int(os.getenv("MAX_TOKENS_FROM_TOOLS", 1500))
    llm = ChatOpenAI(model="gpt-4o-mini", max_tokens=max_tokens, temperature=0.3)
    structured_llm = llm.with_structured_output(StructureValidationOutput, method="function_calling")

    prompt = f"""You are an expert English writing structure analyst.
Validate the structural quality of the following passage.

PASSAGE:
{passage}

PRE-COMPUTED METRICS:
- Sentence count      : {sentence_count}
- Avg sentence length : {avg_sentence_length} words

Provide evaluation with:
1. is_valid (bool): True if the passage has acceptable structure overall
2. sentence_count: use pre-computed value {sentence_count}
3. avg_sentence_length: use pre-computed value {avg_sentence_length}
4. structural_issues: list of specific problems found
   e.g. ["run-on sentence", "sentence fragment", "abrupt ending"]
   Return [] if no issues found.
5. coherence_score (0-100): how logically organised and coherent the passage is
6. feedback: detailed observations on structure and organisation
7. recommendations: actionable improvements for structure and clarity"""

    result: StructureValidationOutput = structured_llm.invoke(prompt)
    result.evaluation.sentence_count = sentence_count
    result.evaluation.avg_sentence_length = avg_sentence_length
    return result.model_dump_json()