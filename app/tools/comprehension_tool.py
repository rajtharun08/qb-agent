from langchain_openai import ChatOpenAI
from ..agents.prompts import COMPREHENSION_PASSAGE_TOOL_PROMPT_TEMPLATE
import os
from dotenv import load_dotenv
from ..schemas.tool_schemas import ComprehensionPassage
load_dotenv()


def generate_comprehension_passages(topic: str, difficulty: str, question_count: int = 1) -> str:
    """
    Generate comprehension passages based on the given topic and difficulty level. 
    Each passage should be followed by 3-5 questions that test the reader's understanding of the passage.
    
    Args:
        topic (str): The topic for which to generate a comprehension passage.
        difficulty (str): The difficulty level of the passage (e.g., "beginner", "intermediate", "advanced").
        question_count (int): The number of questions to generate for the passage. Default is 5.
    Returns:
        str: A string containing the generated comprehension passages and their associated questions in a structured format.
    """

    print(f"TOOL: Generating 1 {difficulty} comprehension passage with {question_count} questions for topic: {topic}")

    # let's connect to LLM and generate questions based on the topic and difficulty
    max_tokens = int(os.getenv("MAX_TOKENS_FROM_TOOLS", 1500))
    llm = ChatOpenAI(model="gpt-4o-mini", max_tokens=max_tokens, temperature=0.5)
    # telling llm to produce output in a structured format that matches our Passage model
    structured_llm = llm.with_structured_output(ComprehensionPassage)

    # Let's invoke with a prompt
    result:ComprehensionPassage = structured_llm.invoke(COMPREHENSION_PASSAGE_TOOL_PROMPT_TEMPLATE.format(topic=topic, difficulty=difficulty, count=question_count))

    return result.json()