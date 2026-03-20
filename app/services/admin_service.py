from app.agents.admin_agent import run_admin_agent
from app.db.database import SessionLocal
from app.db.repository import create_grammar_questions, create_comprehension_questions
from app.models.qb_grammar import GrammarQuestion
from app.models.qb_comprehension import ComprehensionPassage, ComprehensionQuestion
from sqlalchemy.orm import Session
from typing import Dict, Any


class AdminService:
    """
    Service for admin content generation and retrieval.

    Generate methods  → call Admin Agent → save to DB
    Get methods       → fetch from DB directly
    """
    async def execute_agent(self, type: str, topic: str, difficulty: str, count: str):
        """
        Generate questions or passages using the Admin Agent and save to DB.

        Args:
            type       : "grammar" or "comprehension"
            topic      : Subject topic
            difficulty : "beginner" | "intermediate" | "advanced"
            count      : Number of questions (as string)

        Returns:
            dict with: message, questions, type, topic, difficulty, count
                       (comprehension also includes passage)
        """
        print(f"ADMIN_SERVICE: execute_agent(type={type}, topic={topic}, difficulty={difficulty}, count={count})")

        # Step 1: Run agent (LLM call)
        result = await run_admin_agent(type, topic, difficulty, count)

        # Step 2: Save to DB
        db = SessionLocal()
        try:
            if type == "grammar":
                status = create_grammar_questions(db, result["questions"])
            elif type == "comprehension":
                status = create_comprehension_questions(db, result["questions"])
            else:
                print("ADMIN_SERVICE: Unknown type — skipping DB save")
                status = {"message": "unknown type, not saved"}

        except Exception as e:
            print(f"ADMIN_SERVICE ERROR saving to DB: {e}")
            status = {"message": f"error saving: {str(e)}"}
        finally:
            db.close()

        # Step 3: Clean up response
        if type == "comprehension" and result["questions"]:
            passage = result["questions"][0].get("passage")

            questions_cleaned = []
            for q in result["questions"]:
                q_copy = q.copy()
                q_copy.pop("passage", None)
                questions_cleaned.append(q_copy)

            return {
                "message": f"{count} {status['message']}",
                "passage": passage,
                "questions": questions_cleaned,
                "type": type,
                "topic": topic,
                "difficulty": difficulty,
                "count": count,
            }

        questions_cleaned = []
        for q in result["questions"]:
            q_copy = q.copy()
            q_copy.pop("passage", None)
            questions_cleaned.append(q_copy)

        return {
            "message": f"{count} {status['message']}",
            "questions": questions_cleaned,
            "type": type,
            "topic": topic,
            "difficulty": difficulty,
            "count": count,
        }

    def get_all_questions(self, db: Session):
        """
        Fetch all grammar questions from DB.

        Returns:
            dict with: success, count, questions
        """
        print("ADMIN_SERVICE: get_all_questions()")
        try:
            questions = db.query(GrammarQuestion).all()
            return {
                "success": True,
                "count": len(questions),
                "questions": [
                    {
                        "id": q.id,
                        "topic": q.topic,
                        "difficulty": q.difficulty,
                        "question": q.question,
                        "options": q.options,
                        "correct_answer": q.correct_answer,
                        "explanation": q.explanation,
                        "created_at": str(q.created_at),
                    }
                    for q in questions
                ],
            }
        except Exception as e:
            print(f"ADMIN_SERVICE ERROR: {e}")
            return {"success": False, "error": str(e)}

    def get_question_by_id(self, db: Session, question_id: int):
        """
        Fetch a single grammar question by ID.

        Returns:
            dict with question details or error
        """
        print(f"ADMIN_SERVICE: get_question_by_id(id={question_id})")
        try:
            q = db.query(GrammarQuestion).filter(GrammarQuestion.id == question_id).first()
            if not q:
                return {"success": False, "error": f"Question {question_id} not found"}
            return {
                "success": True,
                "question": {
                    "id": q.id,
                    "topic": q.topic,
                    "difficulty": q.difficulty,
                    "question": q.question,
                    "options": q.options,
                    "correct_answer": q.correct_answer,
                    "explanation": q.explanation,
                    "created_at": str(q.created_at),
                },
            }
        except Exception as e:
            print(f"ADMIN_SERVICE ERROR: {e}")
            return {"success": False, "error": str(e)}

    def get_all_passages(self, db: Session):
        """
        Fetch all comprehension passages from DB with their questions.

        Returns:
            dict with: success, count, passages
        """
        print("ADMIN_SERVICE: get_all_passages()")
        try:
            passages = db.query(ComprehensionPassage).all()
            return {
                "success": True,
                "count": len(passages),
                "passages": [
                    {
                        "id": p.id,
                        "topic": p.topic,
                        "difficulty": p.difficulty,
                        "passage_text": p.passage_text,
                        "created_at": str(p.created_at),
                        "questions": [
                            {
                                "id": q.id,
                                "question": q.question,
                                "options": q.options,
                                "correct_answer": q.correct_answer,
                                "explanation": q.explanation,
                            }
                            for q in p.questions
                        ],
                    }
                    for p in passages
                ],
            }
        except Exception as e:
            print(f"ADMIN_SERVICE ERROR: {e}")
            return {"success": False, "error": str(e)}

    def get_passage_by_id(self, db: Session, passage_id: int):
        """
        Fetch a single comprehension passage by ID with its questions.

        Returns:
            dict with passage details and questions or error
        """
        print(f"ADMIN_SERVICE: get_passage_by_id(id={passage_id})")
        try:
            p = db.query(ComprehensionPassage).filter(ComprehensionPassage.id == passage_id).first()
            if not p:
                return {"success": False, "error": f"Passage {passage_id} not found"}
            return {
                "success": True,
                "passage": {
                    "id": p.id,
                    "topic": p.topic,
                    "difficulty": p.difficulty,
                    "passage_text": p.passage_text,
                    "created_at": str(p.created_at),
                    "questions": [
                        {
                            "id": q.id,
                            "question": q.question,
                            "options": q.options,
                            "correct_answer": q.correct_answer,
                            "explanation": q.explanation,
                        }
                        for q in p.questions
                    ],
                },
            }
        except Exception as e:
            print(f"ADMIN_SERVICE ERROR: {e}")
            return {"success": False, "error": str(e)}