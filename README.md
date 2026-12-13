# Interview Coach AI

Interview Coach AI is a local guest application for interview preparation. The recommended web edition uses a Next.js 15 frontend and a FastAPI backend. It includes configurable text-based mock interviews, AI feedback, saved reports, a curated question bank, static code review, analytics, a learning roadmap, and profile preferences.

## Run locally

See [WEB_SETUP.md](WEB_SETUP.md) for Windows, macOS, and Linux instructions. The short version is:

1. Create a project-root `.env` with `GEMINI_API_KEY` and optionally `GEMINI_MODEL`.
2. Install `backend/requirements.txt` and start FastAPI on port 8000.
3. In `frontend/`, run `npm ci` and `npm run dev`.
4. Open <http://localhost:3000>.

The browser uses `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000` by default. Never expose the provider key through a `NEXT_PUBLIC_*` variable.

## Web features

- **Mock interviews:** select a category, difficulty, and question count; review the setup; explicitly start a text-based session. The application does not claim voice practice.
- **AI feedback and reports:** provider-backed answer evaluation, next-question progression, session reports, and saved completed transcripts.
- **Question bank:** curated questions across 12 tracks with search, category, difficulty, and type filters, pagination, bookmarks, and completion tracking.
- **Static solution review:** structured feedback for Python, JavaScript, Java, SQL, and C++. Submitted code is not executed.
- **Overview and analytics:** recent activity and performance metrics derived from completed interview records, with an empty state before the first saved interview.
- **Learning roadmap and settings:** practice recommendations from recorded performance, profile preferences, and light/dark appearance.

The public landing page and Overview illustration are product artwork, not screenshots or evidence of live metrics. Performance values come from saved application data.

## Data and privacy

The web app has no sign-in or per-user data isolation. Active sessions are held in backend memory and can be lost after a backend restart or session expiry. Completed interview reports, transcripts, and profile preferences are stored in SQLite at `data/interviews.sqlite3` by default. Set `INTERVIEW_DB_PATH` to change the database location.

Resume and job-description features and endpoints have been removed. Existing historical resume and job-analysis tables and rows are left untouched in SQLite; the application no longer reads or manages them. Interview answers and code submitted for review are sent to the configured AI provider. Do not expose this guest installation publicly without authentication, per-user authorization, abuse controls, and a security review.

## Q&A and provider settings

The default provider timeout is 120 seconds per request, with two SDK retries. Question, answer, session, and follow-up settings are configurable in the backend environment:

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

The frontend interview and code-review request deadlines default to 420 seconds. If a complete review remains unusable after one bounded retry, the backend performs a fixed three-stage section-based fallback (correctness, quality, improvement) and validates the combined schema before returning it. There are no unbounded retries or fabricated sections. Set `NEXT_PUBLIC_INTERVIEW_REQUEST_TIMEOUT_MS` and `NEXT_PUBLIC_AI_REQUEST_TIMEOUT_MS` to change them independently. Set proxy and hosting request limits to at least the frontend deadline and provider retry window. Higher timeouts or retries can increase latency and provider charges. Tests use mocked provider responses; no live calls are made.

Code review requests 8,192 completion tokens by default and makes at most one incomplete-response retry, raising the request cap to 16,384 tokens. Set `AI_CODE_REVIEW_MAX_TOKENS` and `AI_CODE_REVIEW_RETRY_MAX_TOKENS` to adjust those caps; each is bounded to 1,024–32,768. Gemini's `gemini-3.5-flash-lite` is a fixed model selected directly by the application. The backend logs the routed model, provider, finish reason, token usage, reasoning-token usage when supplied, and requested cap without logging submitted problem or code text. A review is returned only when the provider reports `finish_reason=stop` and the complete JSON schema validates.

The API validates requests and applies configurable input ceilings. Defaults allow up to 100 questions per session and 100,000 answer characters per submission. The effective minimum ceilings are 20 questions and 12,000 answer characters. Session expiry has a one-hour minimum; follow-ups can be disabled by setting their limit to zero. Adjust the limits for available infrastructure and provider capacity. Temporary active interview state remains volatile; completed reports are persisted.

## Render deployment

`render.yaml` describes the Next.js and FastAPI services. `render-backend.yaml` describes an optional API-only service. Configure the provider key as a host secret, set `FRONTEND_ORIGINS` to the deployed web origin, and keep the SQLite file on persistent storage. The blueprints specify configurable Q&A defaults. This installation lacks user authentication and tenant isolation, so the guest API is not suitable for public multi-user use without additional controls.

## Verification

From the project root:

```bash
python3 -m compileall -q -f ai.py app.py evaluator.py interview_engine.py models.py prompts.py question_bank.py webapp.py backend
python3 -m unittest discover -s tests -v
```

From `frontend/`:

```bash
npm ci
npm run typecheck
npm run lint
npm run build
```

The health check is available at <http://127.0.0.1:8000/health>. It reports whether a provider key is configured and the active session timeout in minutes, but never returns credentials.
