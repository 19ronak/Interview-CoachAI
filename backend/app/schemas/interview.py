import os
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


InterviewType = Literal[
    "HR",
    "Technical",
    "Python",
    "Java",
    "JavaScript",
    "SQL",
    "Web Development",
    "Technical Web Development",
    "Cybersecurity",
    "Fresher",
    "Data Analytics",
    "General Software Engineering",
]
Difficulty = Literal["Easy", "Medium", "Hard"]


def _configured_limit(name: str, default: int, minimum: int) -> int:
    try:
        return max(minimum, int(os.getenv(name, str(default))))
    except (TypeError, ValueError):
        return default


MAX_INTERVIEW_QUESTIONS = _configured_limit("INTERVIEW_MAX_QUESTIONS", 100, 20)
MAX_ANSWER_CHARS = _configured_limit("INTERVIEW_MAX_ANSWER_CHARS", 100_000, 12_000)


class StartInterviewRequest(BaseModel):
    interview_type: InterviewType
    difficulty: Difficulty
    max_questions: int = Field(default=5, ge=1, le=MAX_INTERVIEW_QUESTIONS)


class AnswerInterviewRequest(BaseModel):
    answer: str = Field(min_length=1, max_length=MAX_ANSWER_CHARS)
    request_id: UUID | None = None

    @field_validator("answer")
    @classmethod
    def answer_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Write an answer before submitting.")
        return value


class QuestionResponse(BaseModel):
    question_id: str
    text: str
    category: str
    difficulty: str
    tags: list[str] = Field(default_factory=list)
    question_type: str = "theoretical"
    evaluation_criteria: list[str] = Field(default_factory=list)


class EvaluationResponse(BaseModel):
    score: float
    accuracy: float
    relevance: float
    clarity: float
    completeness: float
    technical_understanding: float
    communication: float
    confidence: float
    structure: float
    dimension_feedback: dict[str, str] = Field(default_factory=dict)
    sample_answer_available: bool = False
    what_was_good: str
    what_could_improve: str
    learning_tip: str
    ideal_answer: str
    follow_up: bool
    follow_up_question: str
    next_question: str
    ai_used: bool


class DimensionScores(BaseModel):
    accuracy: float
    relevance: float
    clarity: float
    completeness: float
    technical_understanding: float
    communication: float
    confidence: float
    structure: float


class FinalReportResponse(BaseModel):
    overall_score: float
    questions_answered: int
    interview_type: str
    difficulty: str
    strong_areas: list[str]
    areas_for_improvement: list[str]
    technical_performance: float
    communication_performance: float
    dimension_scores: DimensionScores
    recommended_preparation: list[str]
    follow_ups: int


class StartInterviewResponse(BaseModel):
    session_id: str
    question: QuestionResponse


class SubmitAnswerResponse(BaseModel):
    success: bool
    evaluation: EvaluationResponse | None = None
    next_question: QuestionResponse | None = None
    finished: bool = False
    error: str = ""
    report: FinalReportResponse | None = None


class HistoryItem(BaseModel):
    id: str
    interview_type: str
    difficulty: str
    status: str
    overall_score: float | None = None
    questions_answered: int
    max_questions: int
    started_at: str | None = None
    ended_at: str | None = None


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
