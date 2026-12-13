from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional


@dataclass
class Question:
    question_id: str
    text: str
    category: str
    difficulty: str
    tags: List[str] = field(default_factory=list)
    question_type: str = "theoretical"
    evaluation_criteria: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        lowered = self.text.lower()
        if self.question_type == "theoretical":
            if any(word in lowered for word in ("write a program", "implement ", "code a ", "solve the following")):
                self.question_type = "problem-solving"
            elif any(phrase in lowered for phrase in ("how would you", "suppose", "describe a situation", "a company", "a team")):
                self.question_type = "scenario"
            elif any(phrase in lowered for phrase in ("give an example", "with an example", "practical use case")):
                self.question_type = "practical"
        if not self.evaluation_criteria:
            self.evaluation_criteria = {
                "theoretical": ["Conceptual accuracy", "Clear explanation", "Relevant terminology"],
                "practical": ["Applicable example", "Sound implementation", "Expected outcome"],
                "scenario": ["Problem framing", "Reasoned decisions", "Trade-offs and outcome"],
                "problem-solving": ["Correctness", "Step-by-step reasoning", "Edge cases", "Complexity where applicable"],
            }.get(self.question_type, ["Relevance", "Accuracy", "Completeness"])


@dataclass
class Evaluation:
    score: float

    accuracy: float
    relevance: float
    clarity: float
    completeness: float
    technical_understanding: float
    communication: float
    confidence: float
    structure: float

    what_was_good: str
    what_could_improve: str
    learning_tip: str
    ideal_answer: str

    follow_up: bool
    follow_up_question: str
    next_question: str

    ai_used: bool = True
    dimension_feedback: Dict[str, str] = field(default_factory=dict)
    sample_answer_available: bool = False


@dataclass
class InterviewTurn:
    question: Question
    answer: str
    evaluation: Evaluation

    timestamp: str = field(
        default_factory=lambda: datetime.now().isoformat()
    )


@dataclass
class InterviewSession:
    interview_type: str
    difficulty: str
    max_questions: int

    session_id: str = ""

    started_at: str = field(
        default_factory=lambda: datetime.now().isoformat()
    )

    ended_at: Optional[str] = None
    status: str = "running"

    current_question: Optional[Question] = None

    turns: List[InterviewTurn] = field(
        default_factory=list
    )

    # IDs of questions that have already been used.
    used_question_ids: List[str] = field(
        default_factory=list
    )

    # Actual question texts that have already been shown.
    # This is important for detecting AI-generated duplicates.
    asked_questions: List[str] = field(
        default_factory=list
    )

    follow_up_count: int = 0
    total_follow_ups: int = 0

    def answered_count(self) -> int:
        return len(self.turns)

    def average_score(self) -> float:
        if not self.turns:
            return 0.0

        return (
            sum(
                turn.evaluation.score
                for turn in self.turns
            )
            / len(self.turns)
        )

    def is_finished(self) -> bool:
        return (
            self.status == "completed"
            or self.answered_count() >= self.max_questions
        )

    def add_question(self, question: Question) -> None:
        """
        Register a question as shown to the candidate.
        """

        if question.question_id not in self.used_question_ids:
            self.used_question_ids.append(
                question.question_id
            )

        question_text = question.text.strip()

        if question_text and question_text not in self.asked_questions:
            self.asked_questions.append(
                question_text
            )

    def add_turn(self, turn: InterviewTurn):
        self.turns.append(turn)

        self.add_question(turn.question)

    def finish(self):
        self.status = "completed"
        self.ended_at = datetime.now().isoformat()


@dataclass
class EngineResponse:
    success: bool

    evaluation: Optional[Evaluation] = None

    next_question: Optional[Question] = None

    finished: bool = False

    error: str = ""

    report: Optional[Dict] = None
