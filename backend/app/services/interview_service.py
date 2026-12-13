from __future__ import annotations

import hashlib
import logging
import os
import threading
import time
from dataclasses import asdict, dataclass, field
from typing import Any
from uuid import UUID

from backend.app.settings import PROJECT_ROOT  # Load project-root .env before AI module import.
from backend.app.store import dashboard_summary, get_interview, list_interviews, save_interview
from evaluator import build_final_report

logger = logging.getLogger(__name__)


class InterviewNotFoundError(ValueError):
    pass


class InterviewConfigurationError(RuntimeError):
    pass


def _session_ttl_seconds() -> int:
    try:
        hours = float(os.getenv("INTERVIEW_SESSION_TTL_HOURS", "24"))
        return max(3600, int(hours * 60 * 60))
    except (TypeError, ValueError):
        return 24 * 60 * 60


SESSION_TTL_SECONDS = _session_ttl_seconds()


@dataclass
class GuestInterview:
    engine: Any
    last_activity: float = field(default_factory=time.monotonic)
    lock: threading.RLock = field(default_factory=threading.RLock)
    # Retain only the bounded number of answer results per temporary session.
    submissions: dict[str, tuple[str, dict[str, Any]]] = field(default_factory=dict)


class InterviewService:
    """Guest adapter: active sessions are volatile; completed reports use SQLite."""

    def __init__(self) -> None:
        self._sessions: dict[str, GuestInterview] = {}
        self._lock = threading.RLock()

    def _prune_expired(self) -> None:
        now = time.monotonic()
        with self._lock:
            expired = [key for key, entry in self._sessions.items() if now - entry.last_activity > SESSION_TTL_SECONDS]
            for key in expired:
                self._sessions.pop(key, None)

    def _get(self, session_id: UUID | str) -> GuestInterview:
        self._prune_expired()
        with self._lock:
            entry = self._sessions.get(str(session_id))
            if entry is None:
                raise InterviewNotFoundError("This temporary practice session has expired. Start a new interview.")
            entry.last_activity = time.monotonic()
            return entry

    @staticmethod
    def _engine_class():
        if not os.getenv("GEMINI_API_KEY", "").strip():
            raise InterviewConfigurationError("AI feedback is not configured yet. Add GEMINI_API_KEY to the backend .env file and restart the API.")
        try:
            from interview_engine import InterviewEngine
        except Exception as exc:
            raise InterviewConfigurationError("The interview engine could not start. Check the backend configuration and restart the API.") from exc
        return InterviewEngine

    @staticmethod
    def _question_to_dict(question: Any) -> dict[str, Any] | None:
        return asdict(question) if question is not None else None

    def start_interview(self, interview_type: str, difficulty: str, max_questions: int) -> dict[str, Any]:
        engine = self._engine_class()()
        question = engine.start(interview_type=interview_type, difficulty=difficulty, max_questions=max_questions)
        if question is None or engine.session is None:
            raise ValueError("No questions are available for those interview settings.")
        session_id = str(engine.session.session_id)
        with self._lock:
            self._sessions[session_id] = GuestInterview(engine=engine)
        return {"session_id": session_id, "question": self._question_to_dict(question)}

    def submit_answer(self, session_id: UUID, answer: str, request_id: UUID | None = None) -> dict[str, Any]:
        started = time.monotonic()
        entry = self._get(session_id)
        with entry.lock:
            request_key = str(request_id) if request_id else None
            answer_digest = hashlib.sha256(answer.encode("utf-8")).hexdigest()
            if request_key and request_key in entry.submissions:
                prior_digest, prior_response = entry.submissions[request_key]
                if prior_digest != answer_digest:
                    raise ValueError("This retry key was already used for a different answer.")
                if prior_response.get("finished"):
                    save_interview(self._session_payload(entry))
                return prior_response
            try:
                result = entry.engine.submit_answer(answer)
            except Exception as exc:
                logger.exception("answer_evaluation_failed total_ms=%d reason=%s", int((time.monotonic() - started) * 1000), type(exc).__name__)
                raise
            entry.last_activity = time.monotonic()
            response = {
                "success": bool(result.success),
                "evaluation": asdict(result.evaluation) if result.evaluation else None,
                "next_question": self._question_to_dict(result.next_question),
                "finished": bool(result.finished),
                "error": result.error or "",
                "report": result.report,
            }
            if request_key:
                entry.submissions[request_key] = (answer_digest, response)
            if result.finished:
                payload = self._session_payload(entry)
                db_started = time.monotonic()
                save_interview(payload)
                logger.info("interview_db_save_ms=%d", int((time.monotonic() - db_started) * 1000))
            logger.info("answer_evaluation_total_ms=%d", int((time.monotonic() - started) * 1000))
            return response

    def _session_payload(self, entry: GuestInterview) -> dict[str, Any]:
        session = entry.engine.session
        if session is None:
            raise InterviewNotFoundError("This temporary practice session is no longer available.")
        return {
            "id": str(session.session_id),
            "interview_type": session.interview_type,
            "difficulty": session.difficulty,
            "status": session.status,
            "max_questions": session.max_questions,
            "questions_answered": session.answered_count(),
            "current_question": self._question_to_dict(session.current_question),
            "turns": [
                {"question": asdict(turn.question), "answer": turn.answer, "evaluation": asdict(turn.evaluation)}
                for turn in session.turns
            ],
            "report": build_final_report(session) if session.status == "completed" else None,
            "started_at": session.started_at,
            "ended_at": session.ended_at,
        }

    def get_session_payload(self, session_id: UUID) -> dict[str, Any]:
        try:
            entry = self._get(session_id)
        except InterviewNotFoundError:
            saved = get_interview(str(session_id))
            if saved is not None:
                return saved
            raise
        with entry.lock:
            payload = self._session_payload(entry)
            if payload["status"] == "completed":
                save_interview(payload)
            return payload

    def end_interview(self, session_id: UUID) -> dict[str, Any]:
        entry = self._get(session_id)
        with entry.lock:
            session = entry.engine.session
            if session is None:
                raise InterviewNotFoundError("This temporary practice session is no longer available.")
            report = entry.engine.end_interview() if session.status != "completed" else build_final_report(session)
            entry.last_activity = time.monotonic()
            payload = self._session_payload(entry)
            payload["report"] = report
            save_interview(payload)
            return {"session_id": str(session.session_id), "finished": True, "report": report}

    def get_report(self, session_id: UUID) -> dict[str, Any]:
        payload = self.get_session_payload(session_id)
        if payload["status"] != "completed" or payload["report"] is None:
            raise ValueError("Finish the practice session to see your complete report.")
        return payload

    def get_history(self) -> dict[str, list[Any]]:
        return {"items": list_interviews()}

    def get_dashboard(self) -> dict[str, Any]:
        return dashboard_summary()


interview_service = InterviewService()
