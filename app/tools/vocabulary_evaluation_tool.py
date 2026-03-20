
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
from ..schemas.tool_schemas import VocabularyAnalysisResult, VocabularyAnalysisOutput
load_dotenv()



def analyze_vocabulary(passage: str) -> str:
    """
    Analyse vocabulary richness of a passage using Type-Token Ratio (TTR).

    TTR = unique_words / total_words
    Richness levels:
        Excellent → TTR >= 0.80
        Rich      → TTR 0.60 - 0.79
        Moderate  → TTR 0.40 - 0.59
        Poor      → TTR < 0.40

    Args:
        passage (str): The text passage to analyse.

    Returns:
        str: JSON string with vocabulary analysis results.
    """
    print("TOOL: Analysing vocabulary richness via TTR")

    # Deterministic TTR calculation
    words = passage.lower().split()
    total_words = len(words)
    clean_words = [w.strip(".,!?;:\"'()-") for w in words]
    unique_words = len(set(w for w in clean_words if w))
    ttr = round(unique_words / total_words, 4) if total_words > 0 else 0.0

    max_tokens = int(os.getenv("MAX_TOKENS_FROM_TOOLS", 1500))
    llm = ChatOpenAI(model="gpt-4o-mini", max_tokens=max_tokens, temperature=0.3)
    structured_llm = llm.with_structured_output(VocabularyAnalysisOutput, method="function_calling")

    prompt = f"""You are an expert English vocabulary analyst.
Analyse the vocabulary richness of the following passage.

PASSAGE:
{passage}

PRE-COMPUTED METRICS:
- Total words      : {total_words}
- Unique words     : {unique_words}
- Type-Token Ratio : {ttr}  (higher = richer vocabulary)

Richness level thresholds (apply strictly):
    "Excellent" → TTR >= 0.80
    "Rich"      → TTR 0.60 - 0.79
    "Moderate"  → TTR 0.40 - 0.59
    "Poor"      → TTR < 0.40

Provide evaluation with:
1. score (0-100): vocabulary quality considering TTR and word sophistication
2. unique_words: use pre-computed value {unique_words}
3. total_words: use pre-computed value {total_words}
4. type_token_ratio: use pre-computed value {ttr}
5. richness_level: one of "Poor", "Moderate", "Rich", "Excellent"
6. feedback: observations on word choice, variety, and sophistication
7. recommendations: concrete suggestions to enrich vocabulary"""

    result: VocabularyAnalysisOutput = structured_llm.invoke(prompt)
    # Always override with deterministic values
    result.evaluation.unique_words = unique_words
    result.evaluation.total_words = total_words
    result.evaluation.type_token_ratio = ttr
    return result.model_dump_json()