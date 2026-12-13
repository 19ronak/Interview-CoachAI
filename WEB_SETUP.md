# Interview Coach AI web app setup

The recommended web edition is a Next.js frontend in `frontend/` backed by FastAPI in `backend/`. The older Flask and desktop entry points remain in the repository for compatibility; these instructions run the web edition.

## Requirements

- Python 3.10 or newer (Python 3.11 recommended)
- Node.js 20 LTS (Next.js 15 also supports Node.js 18.18 or newer)
- npm
- An Gemini API key for AI interview evaluation and static code review

No OCR or document-processing native binaries are required.

## 1. Configure and start the backend

From the repository root, create a `.env` file:

```dotenv
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-3.5-flash-lite
AI_REQUEST_TIMEOUT_SECONDS=120
AI_MAX_RETRIES=2
AI_CODE_REVIEW_MAX_TOKENS=8192
AI_CODE_REVIEW_RETRY_MAX_TOKENS=16384
AI_MODEL_MAX_OUTPUT_TOKENS=32768
INTERVIEW_MAX_QUESTIONS=100
INTERVIEW_MAX_ANSWER_CHARS=100000
INTERVIEW_SESSION_TTL_HOURS=24
INTERVIEW_MAX_FOLLOWUPS_PER_QUESTION=2
INTERVIEW_DB_PATH=data/interviews.sqlite3
FRONTEND_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

Keep the provider key on the server. Never put it in frontend variables or browser code. The model defaults to `gemini-3.5-flash-lite` when `GEMINI_MODEL` is omitted. Provider access, model availability, and billing or quota conditions depend on your Gemini API account.

Create a virtual environment, install backend packages, and start FastAPI from the repository root.

### Windows PowerShell

```powershell
py -3 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
backend\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

### macOS or Linux

```bash
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
backend/.venv/bin/python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

The health endpoint is <http://127.0.0.1:8000/health>. It does not reveal the provider key. If the key is missing, non-AI API routes can still run, while interview start and AI review report a configuration error.

## 2. Configure and start the frontend

In a second terminal, create `frontend/.env.local`:

```dotenv
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
NEXT_PUBLIC_INTERVIEW_REQUEST_TIMEOUT_MS=420000
NEXT_PUBLIC_AI_REQUEST_TIMEOUT_MS=420000
```

Install dependencies from the lockfile and start Next.js.

### Windows PowerShell

```powershell
cd frontend
npm ci
npm run dev
```

### macOS or Linux

```bash
cd frontend
npm ci
npm run dev
```

Open <http://localhost:3000>. Keep both terminals running. If Next.js chooses another port, add its origin to `FRONTEND_ORIGINS` and restart the backend.

## Interview configuration and request limits

The web setup collects category, difficulty, and question count, then shows a review screen and requires an explicit start. Voice mode is not offered because it is not implemented as a working feature.

Backend defaults allow at most 100 questions per session and 100,000 characters per answer. These ceilings are configurable with `INTERVIEW_MAX_QUESTIONS` and `INTERVIEW_MAX_ANSWER_CHARS`. Their effective minimums are 20 questions and 12,000 answer characters. Set values that fit the chosen host's body-size and request-duration limits.

The provider timeout defaults to 120 seconds per attempt and the SDK retries twice. The frontend allows 420 seconds by default. If a complete review remains unusable after one bounded retry, the backend performs a fixed three-stage section-based fallback (correctness, quality, improvement) and validates the combined schema before returning it. There are no unbounded retries or fabricated sections. Configure any reverse proxy, platform, or load balancer timeout to match. Session memory expires after 24 inactive hours by default; `INTERVIEW_SESSION_TTL_HOURS` can change it, with a one-hour minimum. `INTERVIEW_MAX_FOLLOWUPS_PER_QUESTION` defaults to two and can be set to zero. Active sessions are lost if the backend restarts. Completed interviews are saved in SQLite.

Solution Review requests up to 8,192 completion tokens by default. If Gemini reports `finish_reason=length`, the backend retries once with a cap of 16,384 tokens. Set `AI_CODE_REVIEW_MAX_TOKENS` and `AI_CODE_REVIEW_RETRY_MAX_TOKENS` to tune the request caps for the chosen model; valid values are bounded to 1,024–32,768. Backend logs record the routed model, provider, finish reason, token usage, reasoning-token usage when supplied, and request cap. They do not record submitted code or problem text. A partial or malformed review is never returned as successful.

The question bank is bundled with the application. Search, category/difficulty/type filters, bookmarks, completion progress, and question counts are available in the web interface.

## Data retention and removed features

This guest installation has no login or per-user data separation. Completed interviews, transcripts, and profile settings are stored in the SQLite database at `data/interviews.sqlite3`, unless `INTERVIEW_DB_PATH` is set. Back up the database before replacing or moving it.

Resume and job-description analysis pages and API endpoints have been removed. The application does not open, update, migrate, or delete historical resume/job-analysis tables or records; they remain in the existing database unless you separately manage that database. Do not copy a live user database into a test run.

Answers and submitted code are sent to the configured AI provider for the requested analysis. The solution reviewer is static and does not execute submitted code. Review the provider's data handling terms before using sensitive material.

## Render deployment

`render.yaml` describes the combined Next.js and FastAPI deployment. `render-backend.yaml` describes an API-only deployment. Set `GEMINI_API_KEY` as a host secret, set `FRONTEND_ORIGINS` to the exact deployed frontend origin, and point `INTERVIEW_DB_PATH` at persistent storage. Ensure the frontend URL and API URL in the blueprint match the actual service URLs.

Persistent storage protects the SQLite file from ephemeral deployment replacement. It does not provide authentication or user isolation. Do not expose this guest API publicly until authentication, authorization, user-scoped data access, rate limits, and production security controls are added and reviewed.

## Development checks

From the repository root:

```bash
python3 -m compileall -q -f ai.py app.py evaluator.py interview_engine.py models.py prompts.py question_bank.py webapp.py backend
python3 -m unittest discover -s tests -v
```

From `frontend/`:

```bash
npm run typecheck
npm run lint
npm run build
```
