import hashlib
import os
import secrets
import uuid
from dataclasses import asdict, is_dataclass
from threading import RLock

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session

load_dotenv()


def _configured_limit(name, default, minimum):
    try:
        return max(minimum, int(os.getenv(name, str(default))))
    except (TypeError, ValueError):
        return default


ANSWER_CHAR_LIMIT = _configured_limit("INTERVIEW_MAX_ANSWER_CHARS", 100_000, 12_000)
QUESTION_COUNT_LIMIT = _configured_limit("INTERVIEW_MAX_QUESTIONS", 100, 20)
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
# JSON strings can use up to four UTF-8 bytes per character; include request metadata.
app.config["MAX_CONTENT_LENGTH"] = ANSWER_CHAR_LIMIT * 4 + 8_192

# In-memory sessions are suitable for a first single-instance deployment.
# Use a persistent session store before scaling to multiple server instances.
_engines = {}
_session_locks = {}
_submission_cache = {}
_lock = RLock()


def _engine_for_request():
    sid = session.get("interview_session_id")
    if not sid:
        return None
    with _lock:
        return _engines.get(sid)


def _jsonable(value):
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    return value


def _question(question):
    if not question:
        return None
    return {"text": question.text, "category": question.category,
            "difficulty": question.difficulty, "question_id": question.question_id}


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({"ok": True, "api_key_configured": bool(os.getenv("GEMINI_API_KEY"))})


@app.post("/api/start")
def start_interview():
    if not os.getenv("GEMINI_API_KEY"):
        return jsonify({"error": "The app owner needs to add GEMINI_API_KEY in the hosting service's environment variables."}), 503
    data = request.get_json(silent=True) or {}
    interview_type = str(data.get("interview_type", "HR"))
    difficulty = str(data.get("difficulty", "Easy"))
    try:
        max_questions = int(data.get("max_questions", 5))
    except (ValueError, TypeError):
        return jsonify({"error": "Question count must be a whole number."}), 400
    allowed_types = {"HR", "Technical", "Python", "Java", "JavaScript", "SQL", "Web Development", "Technical Web Development", "Cybersecurity", "Fresher", "Data Analytics", "General Software Engineering"}
    if interview_type not in allowed_types:
        return jsonify({"error": "Choose a valid interview type."}), 400
    if difficulty not in {"Easy", "Medium", "Hard"}:
        return jsonify({"error": "Choose a valid difficulty."}), 400
    try:
        max_questions = int(max_questions)
        configured_max = QUESTION_COUNT_LIMIT
    except (TypeError, ValueError):
        configured_max = QUESTION_COUNT_LIMIT
    if not 1 <= max_questions <= configured_max:
        return jsonify({"error": f"Choose between 1 and {configured_max} questions."}), 400

    # Import only after app setup; AI key is held on the server, never sent to browser.
    from interview_engine import InterviewEngine
    engine = InterviewEngine()
    question = engine.start(interview_type, difficulty, max_questions)
    if not question:
        return jsonify({"error": "No starting question was found for these settings."}), 500
    sid = str(uuid.uuid4())
    with _lock:
        _engines[sid] = engine
        _session_locks[sid] = RLock()
        _submission_cache[sid] = {}
    session["interview_session_id"] = sid
    return jsonify({"question": _question(question), "number": 1, "total": max_questions})


@app.post("/api/answer")
def submit_answer():
    sid = session.get("interview_session_id")
    engine = _engine_for_request()
    if not engine or not engine.session:
        return jsonify({"error": "No active interview. Start a new interview first."}), 400
    data = request.get_json(silent=True) or {}
    answer = str(data.get("answer", ""))
    if not answer.strip():
        return jsonify({"error": "Write an answer before submitting."}), 400
    if len(answer) > ANSWER_CHAR_LIMIT:
        return jsonify({"error": f"Answer exceeds the configured {ANSWER_CHAR_LIMIT}-character limit. Your text remains available in the form."}), 413
    raw_request_id = str(data.get("request_id", "")).strip()
    try:
        request_id = str(uuid.UUID(raw_request_id)) if raw_request_id else ""
    except ValueError:
        return jsonify({"error": "Retry request ID must be a valid UUID."}), 400
    answer_digest = hashlib.sha256(answer.encode("utf-8")).hexdigest()
    with _lock:
        session_lock = _session_locks.get(sid)
        cache = _submission_cache.setdefault(sid, {})
    if session_lock is None:
        return jsonify({"error": "This temporary interview session is no longer available."}), 404
    with session_lock:
        if request_id and request_id in cache:
            prior_digest, prior_payload = cache[request_id]
            if prior_digest != answer_digest:
                return jsonify({"error": "This retry ID was already used for a different answer."}), 409
            return jsonify(prior_payload)
        try:
            result = engine.submit_answer(answer)
        except Exception:
            app.logger.exception("Interview answer processing failed")
            return jsonify({"error": "The AI could not evaluate that answer. Check the server API key/model configuration and try again."}), 502
        if not result.success:
            return jsonify({"error": result.error or "Could not process the answer."}), 400
        payload = {
            "evaluation": _jsonable(result.evaluation),
            "finished": bool(result.finished),
            "question": _question(result.next_question),
            "number": engine.session.answered_count() + 1,
            "total": engine.session.max_questions,
            "report": _jsonable(result.report),
        }
        if request_id:
            cache[request_id] = (answer_digest, payload)
        return jsonify(payload)


@app.post("/api/end")
def end_interview():
    engine = _engine_for_request()
    if not engine or not engine.session:
        return jsonify({"error": "No active interview."}), 400
    report = engine.end_interview()
    return jsonify({"report": _jsonable(report), "finished": True})


@app.post("/api/reset")
def reset_interview():
    sid = session.pop("interview_session_id", None)
    if sid:
        with _lock:
            _engines.pop(sid, None)
            _session_locks.pop(sid, None)
            _submission_cache.pop(sid, None)
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
