from typing import List, Optional
from dotenv import load_dotenv
from langchain.agents import create_agent
from .prompts import SYSTEM_PROMPT
from ..tools.grammar_tool import generate_grammar_mcqs
from ..tools.comprehension_tool import generate_comprehension_passages
from ..tools.validate_question_quality_tool import validate_question_quality
from langchain.agents.middleware import ToolCallLimitMiddleware
from ..schemas.admin_schemas import QuestionBankOutput, QuestionOutput
load_dotenv()

# Limit each tool to run only the required number of times per request
generate_grammar_mcqs_limiter = ToolCallLimitMiddleware(tool_name="generate_grammar_mcqs", run_limit=4, exit_behavior="error")
generate_comprehension_passages_limiter = ToolCallLimitMiddleware(tool_name="generate_comprehension_passages", run_limit=1, exit_behavior="error")
validate_question_quality_limiter = ToolCallLimitMiddleware(tool_name="validate_question_quality", run_limit=1, exit_behavior="error")


def build_admin_agent():
    return create_agent(
        model="gpt-4o-mini",
        tools=[generate_grammar_mcqs, generate_comprehension_passages, validate_question_quality],
        middleware=[
            generate_grammar_mcqs_limiter,
            generate_comprehension_passages_limiter,
            validate_question_quality_limiter,
        ],
        system_prompt=SYSTEM_PROMPT,
        response_format=QuestionBankOutput,
    )


async def run_admin_agent(type: str, topic: str, difficulty: str, count: str):
    """
    Run the admin agent to generate grammar or comprehension questions.

    Args:
        type       : "grammar" or "comprehension"
        topic      : Subject topic for generation
        difficulty : "beginner" | "intermediate" | "advanced"
        count      : Number of questions to generate (as string)

    Returns:
        dict with keys: message, questions, type, topic, difficulty, count
    """
    print(f"ADMIN_AGENT: Running for type={type}, topic={topic}, difficulty={difficulty}, count={count}")

    agent = build_admin_agent()
    print("ADMIN_AGENT: Agent built successfully, invoking now...")

    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": f"Generate {count} {type} questions for the topic: {topic} with difficulty: {difficulty}"
            }
        ]
    })

    structured: QuestionBankOutput = result["structured_response"]
    print(f"ADMIN_AGENT: Structured output received: {structured}")

    # Inject topic + difficulty into each question for DB storage
    questions = [
        {**q.model_dump(), "topic": topic, "difficulty": difficulty}
        for q in structured.questions
    ]

    return {
        "message": "Admin agent execution complete",
        "questions": questions,
        "type": type,
        "topic": topic,
        "difficulty": difficulty,
        "count": count,
    }