from pydantic import BaseModel
from typing import List, Literal, Optional
from typing_extensions import TypedDict

class VocabularyAnalysisResult(BaseModel):
    score: float                                                      # 0-100
    unique_words: int
    total_words: int
    type_token_ratio: float                                           # unique / total
    richness_level: Literal["Poor", "Moderate", "Rich", "Excellent"]
    feedback: str
    recommendations: str


class VocabularyAnalysisOutput(BaseModel):
    evaluation: VocabularyAnalysisResult

class ValidationResult(BaseModel):
    is_valid: bool
    feedback: str
    original_questions: List[str]
    improved_questions: List[str] = []
    passage: Optional[str] = None

class StructureValidationResult(BaseModel):
    is_valid: bool
    sentence_count: int
    avg_sentence_length: float
    structural_issues: List[str]
    coherence_score: float        # 0-100
    feedback: str
    recommendations: str


class StructureValidationOutput(BaseModel):
    evaluation: StructureValidationResult


class ReadingEvaluationResult(BaseModel):
    reader_classification: Literal["Good Reader", "Average Reader", "Bad Reader"]
    reading_speed_wpm: float
    reading_speed_assessment: Literal["below_average", "average", "above_average"]
    fluency_score: float          # 0-100
    pronunciation_accuracy: float # 0-100
    overall_score: float          # 0-100
    feedback: str
    recommendations: str


class ReadingEvaluationOutput(BaseModel):
    evaluation: ReadingEvaluationResult


class PronunciationEvaluationResult(BaseModel):
    score: float                  # 0-100
    clarity_score: float          # 0-100
    difficult_sounds: List[str]   # words/phonemes likely to cause difficulty
    feedback: str
    recommendations: str


class PronunciationEvaluationOutput(BaseModel):
    evaluation: PronunciationEvaluationResult


class QAPair(TypedDict):
    question: str
    candidate_answer: str
    correct_answer: str

class ListeningEvaluationResult(BaseModel):
    comprehension_score: float  # 0-100
    correct_answers: int
    total_questions: int
    accuracy_percentage: float
    understanding_level: str  # "poor", "fair", "good", "excellent"
    missed_key_points: List[str]
    feedback: str
    recommendations: str

class ListeningEvaluationOutput(BaseModel):
    evaluation: ListeningEvaluationResult



class GrammarMCQ(BaseModel):
    question: str
    options: List[str]
    correct_answer: str
    explanation: str
    difficulty: str
    topic: str

class GrammarMCQListOutput(BaseModel):
    questions: List[GrammarMCQ]


class GrammarEvaluationResult(BaseModel):
    accuracy_score: float  # 0-100
    error_count: int
    error_types: List[str]
    feedback: str
    overall_assessment: str

class GrammarEvaluationOutput(BaseModel):
    evaluation: GrammarEvaluationResult


class ComprehensionQuestion(BaseModel):
    question: str
    options: List[str]
    correct_answer: str
    explanation: str

class ComprehensionPassage(BaseModel):
    passage: str
    questions: List[ComprehensionQuestion]
