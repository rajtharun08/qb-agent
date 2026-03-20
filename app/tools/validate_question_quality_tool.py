"""
Validate question quality
this tool will check the quality of the generated questions based on certain criteria 
such as relevance, clarity, difficulty level, and correctness.
it will take the generated questions as input and evaluate them against these criteria, 
providing feedback on how well the questions meet the desired standards and where they can be improved.
if the questions do not meet the quality standards, the tool itself will rewrite 
the questions to improve their quality and ensure they are suitable for use in the question bank."""

from pydantic import BaseModel
from typing import List, Optional
from langchain_openai import ChatOpenAI
from ..agents.prompts import VALIDATE_QUESTION_QUALITY_PROMPT_TEMPLATE
from ..schemas.tool_schemas import ValidationResult
import os
from dotenv import load_dotenv

load_dotenv()



def validate_question_quality(questions: List[str], type: str, topic: str, difficulty: str, count: int = 5, passage: Optional[str] = None) -> ValidationResult:
  """Validate the quality of the generated questions (and optional passage) based on relevance, clarity, difficulty level, and correctness."""

  print(f"TOOL: Validating quality of {len(questions)} questions (Target: {count}) for topic: {topic} with difficulty: {difficulty} and type: {type}")
  if passage:
      print("TOOL: Passage provided for validation.")
      
  max_tokens = int(os.getenv("MAX_TOKENS_FROM_TOOLS", 1500))
  llm = ChatOpenAI(model="gpt-4o-mini", max_tokens=max_tokens, temperature=0.5)
  structured_llm = llm.with_structured_output(ValidationResult)

  prompt_base = VALIDATE_QUESTION_QUALITY_PROMPT_TEMPLATE.format(count=count)
  
  if passage:
      prompt_base += f"\n\nPassage to evaluate:\n{passage}"

  full_prompt = (
      prompt_base + 
      "\n\nQuestions to evaluate:\n" + 
      "\n".join(questions)
  )
  result: ValidationResult = structured_llm.invoke(full_prompt)
  return result.json()