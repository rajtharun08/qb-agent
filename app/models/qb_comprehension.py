# app/models/qb_comprehension.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class ComprehensionPassage(Base):
    __tablename__ = "comprehension_passages"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String, index=True)
    passage_text = Column(String, nullable=False)
    difficulty = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    questions = relationship("ComprehensionQuestion", back_populates="passage")

class ComprehensionQuestion(Base):
    __tablename__ = "comprehension_questions"

    id = Column(Integer, primary_key=True, index=True)
    passage_id = Column(Integer, ForeignKey("comprehension_passages.id"))
    question = Column(String, nullable=False)
    options = Column(JSON, nullable=True)
    correct_answer = Column(String, nullable=True)
    explanation = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    passage = relationship("ComprehensionPassage", back_populates="questions")
