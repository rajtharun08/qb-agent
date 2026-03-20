# insert logic only 
# for other actions such as get all questions, get question by id, update question, delete question -- you have to implement the logic without agent

from sqlalchemy.orm import Session
from ..models.qb_grammar import GrammarQuestion
from ..models.qb_comprehension import ComprehensionPassage, ComprehensionQuestion

# let's save the grammar questions to the database
def create_grammar_questions(db: Session, questions: list[dict]):
    print("IN REPOSITORY: Saving Grammar Questions")
    for q in questions:
        question = GrammarQuestion(
            topic=q.get("topic"),
            difficulty=q.get("difficulty"),
            question=q.get("question"),
            options=q.get("options"),
            correct_answer=q.get("correct_answer"),
            explanation=q.get("explanation")
        )
        db.add(question)
    db.commit()
    return {"message": "Grammar questions saved successfully"}

def create_comprehension_questions(db: Session, questions: list[dict]):
    print("IN REPOSITORY: Saving Comprehension Questions")
    if not questions:
        return {"message": "No questions to save"}
    
    # Extract passage from the first question (agent will provide it in each question object)
    first_q = questions[0]
    passage_text = first_q.get("passage")
    topic = first_q.get("topic")
    difficulty = first_q.get("difficulty")

    if not passage_text:
        # fallback if agent forgot passage field
        passage_text = "Passage not found"

    # Create the passage once
    passage = ComprehensionPassage(
        topic=topic,
        passage_text=passage_text,
        difficulty=difficulty
    )
    db.add(passage)
    db.flush() # get passage.id

    # Create all questions linked to this passage
    for q in questions:
        question = ComprehensionQuestion(
            passage_id=passage.id,
            question=q.get("question"),
            options=q.get("options"),
            correct_answer=q.get("correct_answer"),
            explanation=q.get("explanation")
        )
        db.add(question)
    
    db.commit()
    return {"message": "Comprehension passage and questions saved successfully"}