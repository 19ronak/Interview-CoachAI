import os
import re
import uuid
from difflib import SequenceMatcher
from typing import List, Optional

from ai import AIService

from evaluator import (
    build_final_report,
    normalize_ai_evaluation,
)

from models import (
    EngineResponse,
    InterviewSession,
    InterviewTurn,
    Question,
)

from question_bank import QuestionBank


def _configured_follow_up_limit() -> int:
    try:
        return max(0, int(os.getenv("INTERVIEW_MAX_FOLLOWUPS_PER_QUESTION", "2")))
    except (TypeError, ValueError):
        return 2


MAX_FOLLOWUPS_PER_QUESTION = _configured_follow_up_limit()


END_COMMANDS = {
    "end",
    "end interview",
    "finish",
    "finish interview",
    "stop",
    "stop interview",
    "quit",
    "exit",
    "done",
}


class InterviewEngine:

    def __init__(self):

        self.question_bank = QuestionBank()

        self.ai = AIService()

        self.session: Optional[
            InterviewSession
        ] = None

    # =========================================================
    # QUESTION NORMALIZATION
    # =========================================================

    @staticmethod
    def _normalize_question(
        text: str
    ) -> str:

        if not text:
            return ""

        text = str(text).lower().strip()

        # Remove question numbering.
        text = re.sub(
            r"^\s*(?:question\s*)?\d+\s*[\.\):\-]\s*",
            "",
            text
        )

        # Normalize apostrophes.
        text = text.replace(
            "’",
            "'"
        )

        # Remove punctuation.
        text = re.sub(
            r"[^a-z0-9\s]",
            " ",
            text
        )

        # Normalize whitespace.
        text = re.sub(
            r"\s+",
            " ",
            text
        ).strip()

        # Remove common question filler words.
        stop_words = {
            "what",
            "is",
            "are",
            "was",
            "were",
            "the",
            "a",
            "an",
            "do",
            "does",
            "did",
            "can",
            "could",
            "would",
            "you",
            "your",
            "please",
            "explain",
            "tell",
            "me",
            "about",
            "describe",
            "define",
            "give",
            "example",
            "of",
            "in",
            "on",
            "to",
            "for",
            "how",
            "why",
            "does",
        }

        words = [
            word
            for word in text.split()
            if word not in stop_words
        ]

        return " ".join(words)

    # =========================================================
    # QUESTION SIMILARITY
    # =========================================================

    @classmethod
    def _question_similarity(
        cls,
        question_a: str,
        question_b: str
    ) -> float:

        normalized_a = cls._normalize_question(
            question_a
        )

        normalized_b = cls._normalize_question(
            question_b
        )

        if not normalized_a or not normalized_b:
            return 0.0

        if normalized_a == normalized_b:
            return 1.0

        sequence_score = SequenceMatcher(
            None,
            normalized_a,
            normalized_b
        ).ratio()

        words_a = set(
            normalized_a.split()
        )

        words_b = set(
            normalized_b.split()
        )

        if not words_a or not words_b:
            return sequence_score

        intersection = words_a & words_b

        union = words_a | words_b

        jaccard_score = (
            len(intersection)
            / len(union)
        )

        return max(
            sequence_score,
            jaccard_score
        )

    # =========================================================
    # DUPLICATE QUESTION CHECK
    # =========================================================

    @classmethod
    def _is_duplicate_question(
        cls,
        candidate: str,
        previous_questions: List[str]
    ) -> bool:

        if not candidate.strip():
            return True

        normalized_candidate = (
            cls._normalize_question(
                candidate
            )
        )

        if not normalized_candidate:
            return True

        for previous in previous_questions:

            normalized_previous = (
                cls._normalize_question(
                    previous
                )
            )

            # Exact normalized duplicate.
            if (
                normalized_candidate
                == normalized_previous
            ):
                return True

            similarity = cls._question_similarity(
                candidate,
                previous
            )

            # Very high similarity means the
            # question is almost certainly a
            # reworded duplicate.
            if similarity >= 0.88:
                return True

            # For shorter questions, use a slightly
            # stricter rule to avoid false positives.
            candidate_words = set(
                normalized_candidate.split()
            )

            previous_words = set(
                normalized_previous.split()
            )

            if (
                len(candidate_words) >= 2
                and len(previous_words) >= 2
            ):

                shared = (
                    candidate_words
                    & previous_words
                )

                smaller_size = min(
                    len(candidate_words),
                    len(previous_words)
                )

                if (
                    smaller_size > 0
                    and len(shared)
                    / smaller_size
                    >= 0.90
                ):
                    return True

        return False

    # =========================================================
    # ALL QUESTIONS ASKED
    # =========================================================

    def _get_all_asked_questions(self) -> List[str]:

        if not self.session:
            return []

        questions = list(
            self.session.asked_questions
        )

        current = (
            self.session.current_question
        )

        if current and current.text:
            if current.text not in questions:
                questions.append(
                    current.text
                )

        return questions

    # =========================================================
    # REGISTER QUESTION
    # =========================================================

    def _register_question(
        self,
        question: Question
    ) -> None:

        if not self.session:
            return

        self.session.add_question(
            question
        )

    # =========================================================
    # START
    # =========================================================

    def start(
        self,
        interview_type: str,
        difficulty: str,
        max_questions: int
    ):

        self.session = InterviewSession(
            interview_type=interview_type,
            difficulty=difficulty,
            max_questions=max_questions,
            session_id=str(
                uuid.uuid4()
            )
        )

        first_question = (
            self.question_bank
            .get_first_question(
                interview_type,
                difficulty
            )
        )

        if not first_question:

            self.session.finish()

            return None

        self.session.current_question = (
            first_question
        )

        self._register_question(
            first_question
        )

        return first_question

    # =========================================================
    # CURRENT STATE
    # =========================================================

    def current_question(self):

        if not self.session:
            return None

        return self.session.current_question

    def question_number(self):

        if not self.session:
            return 0

        return (
            self.session.answered_count()
            + 1
        )

    # =========================================================
    # END COMMAND
    # =========================================================

    @staticmethod
    def is_end_command(
        text: str
    ) -> bool:

        normalized = (
            text.strip()
            .lower()
        )

        return normalized in END_COMMANDS

    # =========================================================
    # BUILD AI QUESTION
    # =========================================================

    def _build_ai_question(
        self,
        text: str,
        current_question: Question,
        question_id: str,
        tags: List[str]
    ) -> Optional[Question]:

        cleaned = str(
            text or ""
        ).strip()

        if not cleaned:
            return None

        candidate = Question(
            question_id=question_id,
            text=cleaned,
            category=current_question.category,
            difficulty=self.session.difficulty,
            tags=tags,
        )

        asked_questions = (
            self._get_all_asked_questions()
        )

        if self._is_duplicate_question(
            candidate.text,
            asked_questions
        ):
            return None

        return candidate

    # =========================================================
    # FIND LOCAL FALLBACK
    # =========================================================

    def _get_safe_fallback_question(
        self
    ) -> Optional[Question]:

        if not self.session:
            return None

        asked_questions = (
            self._get_all_asked_questions()
        )

        used_ids = (
            self.session.used_question_ids
        )

        # Try unused local questions.
        for _ in range(10):

            candidate = (
                self.question_bank
                .get_fallback_question(
                    self.session.interview_type,
                    self.session.difficulty,
                    used_ids,
                )
            )

            if not candidate:
                return None

            if not self._is_duplicate_question(
                candidate.text,
                asked_questions
            ):
                return candidate

            # Mark it used so that it is not
            # selected repeatedly in this search.
            if (
                candidate.question_id
                not in used_ids
            ):
                used_ids.append(
                    candidate.question_id
                )

        return None

    # =========================================================
    # SUBMIT ANSWER
    # =========================================================

    def submit_answer(
        self,
        answer: str
    ) -> EngineResponse:

        if not self.session:

            return EngineResponse(
                success=False,
                error="No interview session is active."
            )

        if self.session.status == "completed":

            return EngineResponse(
                success=False,
                error="This interview has already ended."
            )

        if not answer.strip():

            return EngineResponse(
                success=False,
                error="Please enter an answer."
            )

        question = (
            self.session.current_question
        )

        if not question:

            return EngineResponse(
                success=False,
                error="No current interview question."
            )

        number = (
            self.question_number()
        )

        previous_questions = (
            self._get_all_asked_questions()
        )

        # =====================================================
        # AI EVALUATION
        # =====================================================

        ai_data = self.ai.evaluate_answer(
            question=question,
            answer=answer,
            interview_type=self.session.interview_type,
            difficulty=self.session.difficulty,
            question_number=number,
            previous_questions=previous_questions,
        )

        evaluation = normalize_ai_evaluation(
            data=ai_data,
            question=question,
            answer=answer,
        )

        # =====================================================
        # SAVE TURN
        # =====================================================

        turn = InterviewTurn(
            question=question,
            answer=answer,
            evaluation=evaluation,
        )

        self.session.add_turn(
            turn
        )

        # =====================================================
        # CHECK MAX QUESTIONS
        # =====================================================

        if (
            self.session.answered_count()
            >= self.session.max_questions
        ):

            self.session.finish()

            report = build_final_report(
                self.session
            )

            return EngineResponse(
                success=True,
                evaluation=evaluation,
                next_question=None,
                finished=True,
                report=report,
            )

        # =====================================================
        # CHOOSE NEXT QUESTION
        # =====================================================

        next_question = None

        asked_questions = (
            self._get_all_asked_questions()
        )

        # =====================================================
        # FOLLOW-UP FIRST
        # =====================================================

        if (
            evaluation.follow_up
            and evaluation.follow_up_question
            and self.session.follow_up_count < MAX_FOLLOWUPS_PER_QUESTION
        ):

            next_question = (
                self._build_ai_question(
                    text=evaluation.follow_up_question,
                    current_question=question,
                    question_id=(
                        f"ai_followup_"
                        f"{self.session.answered_count()}_"
                        f"{self.session.follow_up_count}"
                    ),
                    tags=[
                        "ai-generated",
                        "follow-up"
                    ],
                )
            )

            if next_question:

                self.session.follow_up_count += 1

                self.session.total_follow_ups += 1

        # =====================================================
        # NORMAL AI NEXT QUESTION
        # =====================================================

        if not next_question:

            candidate_text = (
                evaluation.next_question
            )

            next_question = (
                self._build_ai_question(
                    text=candidate_text,
                    current_question=question,
                    question_id=(
                        f"ai_question_"
                        f"{self.session.answered_count()}"
                    ),
                    tags=[
                        "ai-generated"
                    ],
                )
            )

            if next_question:

                self.session.follow_up_count = 0

        # =====================================================
        # LOCAL FALLBACK
        # =====================================================

        if not next_question:

            next_question = (
                self._get_safe_fallback_question()
            )

            self.session.follow_up_count = 0

        # =====================================================
        # NO SAFE QUESTION AVAILABLE
        # =====================================================

        if not next_question:

            self.session.finish()

            report = build_final_report(
                self.session
            )

            return EngineResponse(
                success=True,
                evaluation=evaluation,
                next_question=None,
                finished=True,
                report=report,
            )

        # =====================================================
        # ACCEPT QUESTION
        # =====================================================

        self.session.current_question = (
            next_question
        )

        # IMPORTANT:
        # Register the question immediately.
        # This prevents the next AI response from
        # generating the same question again.
        self._register_question(
            next_question
        )

        return EngineResponse(
            success=True,
            evaluation=evaluation,
            next_question=next_question,
            finished=False,
        )

    # =========================================================
    # MANUAL END
    # =========================================================

    def end_interview(self):

        if not self.session:
            return None

        self.session.finish()

        return build_final_report(
            self.session
        )

    # =========================================================
    # REPORT
    # =========================================================

    def get_report(self):

        if not self.session:
            return None

        return build_final_report(
            self.session
        )
