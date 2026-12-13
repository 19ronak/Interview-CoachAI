# Interview Coach AI — final implementation audit

**Audit date:** 12 December 2026  
**Result:** The existing web application was repaired and builds successfully. This is not a production-readiness certification.

## Prior implementation investigation

The project directory and supplied archive did not contain usable Git history, branches, or commits. I could not identify a last-known-good Q&A revision or make a history-based comparison. I therefore retained the existing interview engine, FastAPI routes, guest-session storage, and report pipeline rather than reverting the project.

The reported live provider failure could not be reproduced because this environment has no configured Gemini API key. Code inspection did reveal a dangerous empty-response path: malformed or missing AI evaluation data could be normalized into heuristic scores. That path has been removed. Empty, truncated, malformed, and incomplete provider results now fail instead of advancing the interview with invented scores. Provider exceptions retain traceback details in server logs.

## Q&A and provider changes

The FastAPI interview flow continues to use the existing engine and persisted report pipeline. Regression tests cover starting a session, submitting answers, progressing to a next question, completing a session, and producing a final report. Provider failures leave the turn unanswered so the same draft can be retried. Request IDs protect retries from duplicate evaluation, and a repeated ID with different answer text is rejected.

The provider client now defaults to a 120-second timeout and two SDK retries. Evaluation output checks for empty choices, truncated responses, invalid JSON, required score dimensions, feedback strings, and valid score ranges. The frontend allows 420 seconds for interview and code-review requests by default. These settings can be configured; the provider was not called during tests.

The retained Flask interface was also repaired. It accepts custom question counts up to the configured maximum, supports the expanded categories, no longer truncates answers at 12,000 characters, and derives its request-body ceiling from the configured answer length. It now uses request IDs and per-session locking to return a cached evaluation on a safe retry. Browser storage failures no longer block the Next.js setup or answer flow; drafts remain available in component state while the page remains open.

## Removed document-analysis features and data handling

The web UI and API no longer provide resume upload, OCR, document extraction, resume analysis, resume-based question generation, or saved job-description analysis. The protected resume and job-description pages, their API handlers, the document extraction module, and the unused upload client helper were removed. OCR/PDF/DOCX dependencies and OCR system packages were removed from the Python requirements and Render build commands.

No destructive database migration was added. The profile store now creates or updates only profile data. Historical resume and job-analysis tables and records remain untouched and are not read or managed by the application. A temporary-database regression test confirms stored sample rows survive profile-storage initialization. The actual local SQLite file was not included in the delivery archive.

## Interview setup and configurable limits

The web setup keeps category, difficulty, count, review, and explicit start as separate decisions. It offers common counts and a custom count. Text is the only mode because voice practice is not implemented. Selections are retained while moving backward and forward. The legacy Flask interface also has a positive integer count input instead of the old fixed menu.

| Setting | Default | Effective lower bound / behavior |
|---|---:|---|
| `INTERVIEW_MAX_QUESTIONS` | 100 | At least 20 allowed as the configured maximum |
| `INTERVIEW_MAX_ANSWER_CHARS` | 100,000 | At least 12,000 characters |
| `AI_REQUEST_TIMEOUT_SECONDS` | 120 | Invalid or sub-second values revert to the default |
| `AI_MAX_RETRIES` | 2 | Zero is allowed; malformed values revert to the default |
| `INTERVIEW_SESSION_TTL_HOURS` | 24 | One-hour minimum idle expiry |
| `INTERVIEW_MAX_FOLLOWUPS_PER_QUESTION` | 2 | Zero disables follow-ups |
| Frontend interview/code-review timeout | 420,000 ms | Independently configurable per request |

Active sessions remain in backend memory. A backend restart loses unfinished sessions. Completed reports and transcripts are saved in SQLite.

## Static code review and question bank

Static AI review remains available for Python, JavaScript, Java, SQL, and C++. The endpoint validates structured feedback fields and score ranges. It explicitly reports that submitted code was not executed. The form retains problem text and code when a request fails. The frontend deadline was raised from 60 seconds to the configurable 420-second default so it is not shorter than the backend provider retry window.

The retained question bank contains **701 unique questions across 12 tracks**. Each track has at least 50 questions. Tests check track coverage, unique IDs and text, search/filter behavior, pagination, and category counts. Existing bookmarking and completion progress remain client-side.

## Overview, landing, and other UI repairs

The landing page and Overview use the existing workspace illustration, converted to an approximately 176 KB WebP. The artwork is identified as an illustration, not a live screenshot. Overview activity and analytics use saved interview data, with honest empty and error states rather than sample metrics. The landing page explains actual features and links to practice and the question bank.

Resume and job-description links and stale copy were removed from navigation, settings, page metadata, and setup text. Settings now handles unavailable local storage. The practice and code-review screens retain submissions on failures and use longer configurable request deadlines. Existing responsive styles were retained and supplemented for the redesigned views; mobile browser testing was not available in this run.

## Other confirmed defects fixed

- Removed heuristic evaluation success on empty provider data.
- Removed the legacy Flask 64 KB request-body cap and 12,000-character answer truncation.
- Replaced the Flask fixed 5/8/10 question menu with a custom count input.
- Added retry idempotency and locking to the legacy Flask answer path.
- Removed stale generated Next.js route types after deleting pages; a clean typecheck then passed.
- Replaced deprecated `next lint` with `eslint src` and cleared an unused-import warning.
- Prevented blocked browser session storage from aborting interview setup or answer submission.
- Extended the code-review frontend deadline to match long provider retries.
- Removed the legacy Flask app's hardcoded session-signing key fallback; a configured `FLASK_SECRET_KEY` is used when provided, otherwise a per-process random key is generated.

## Changed and removed files

**Backend and provider:** `ai.py`, `evaluator.py`, `interview_engine.py`, `webapp.py`, `backend/app/advanced_store.py`, `backend/app/main.py`, `backend/app/routes/advanced.py`, `backend/app/schemas/interview.py`, `backend/app/services/interview_service.py`, `requirements.txt`, and `backend/requirements.txt`.

**Frontend and legacy interface:** `frontend/package.json`, `frontend/src/app/(protected)/coding/page.tsx`, `frontend/src/app/(protected)/interview/[id]/page.tsx`, `frontend/src/app/(protected)/practice/page.tsx`, `frontend/src/app/(protected)/settings/page.tsx`, `frontend/src/app/globals.css`, `frontend/src/app/layout.tsx`, `frontend/src/components/app-shell.tsx`, `frontend/src/components/dashboard-overview.tsx`, `frontend/src/components/landing-page.tsx`, `frontend/src/components/practice-start.tsx`, `frontend/src/lib/api.ts`, `frontend/public/images/interview-workspace.webp`, `static/app.js`, and `templates/index.html`.

**Deployment, tests, and documentation:** `.gitignore`, `render.yaml`, `render-backend.yaml`, `tests/test_core.py`, `tests/test_repair_regressions.py`, `README.md`, and `WEB_SETUP.md`.

**Removed:** `frontend/src/app/(protected)/resume/`, `frontend/src/app/(protected)/job-description/`, `backend/app/documents.py`, the unused browser `apiUpload` helper, and the larger unused PNG illustration. Existing SQLite data was not included in the archive.

## Verification performed

- `python3 -m compileall -q -f ai.py app.py evaluator.py interview_engine.py models.py prompts.py question_bank.py webapp.py backend tests` — passed.
- `python3 -m unittest discover -s tests -v` — **24 tests passed**. Coverage includes question-bank coverage and filters, configurable request validation, provider-response contracts and malformed configuration, mocked interview progression/completion, failed-answer retry and idempotency, code review forwarding for all five languages, removed routes, historical-table preservation, and legacy Flask long-answer/idempotency behavior.
- `npm run typecheck` — passed after clearing stale `.next` types generated for removed routes.
- `npm run lint` — passed with no warnings or errors.
- `npm run build` — passed. Next.js generated 15 routes; resume and job-description pages were absent.
- Production-server HTTP smoke test — `/`, `/dashboard`, `/practice`, `/question-bank`, and `/coding` returned 200; `/resume` and `/job-description` returned 404.
- Optimized WebP inspected at 2,816 × 1,584 pixels; the image displays correctly.

The tests use mocked provider responses. No live OpenRouter evaluation or code-review request was made. No browser console, accessibility, multi-device visual, or end-to-end interaction run was performed. The smoke test verifies route responses, not their complete browser behavior.

## Limitations and deployment

There is no account login or per-user authorization. Anyone who can reach this guest installation may be able to access guest records or initiate provider requests. Do not expose it to multiple users until authentication, user-scoped data access, rate limiting, retention controls, and security review are added. Active interview state is volatile. Hosting request and proxy timeouts must be configured to accommodate the selected provider timeout and retries. Gemini model availability and response behavior still need a live test with the operator's key.

For local setup, configure the provider key in the project-root `.env`, install backend packages, start FastAPI on port 8000, then run `npm ci` and `npm run dev` from `frontend/`. The detailed Windows, macOS, Linux, and Render instructions are in [WEB_SETUP.md](WEB_SETUP.md). The example deployment blueprints are `render.yaml` and `render-backend.yaml`. Do not commit environment files or user databases.

## Solution Review truncation correction — 13 December 2026

The Solution Review error is produced only when the OpenRouter chat response reports `finish_reason="length"`. The previous backend sent every AI request with `max_tokens=2400`, including code reviews that request a multi-field structured analysis and may include a corrected implementation. This is consistent with exhausting the completion budget. The old logs did not record the actual routed model, provider, token usage, or reasoning-token usage, so the precise token split for the user's earlier request cannot be recovered from that error message alone. No Gemini API key or live response was available in the audit sandbox.

The configured default `gemini-3.5-flash-lite` is selected directly. The backend requests 8,192 completion tokens for code review, with one retry at up to 16,384 tokens when the response is truncated. Both limits are configurable with `AI_CODE_REVIEW_MAX_TOKENS` and `AI_CODE_REVIEW_RETRY_MAX_TOKENS` and bounded to 1,024–32,768.

The review prompt requests concise, evidence-backed findings without dropping review fields, and asks for a targeted corrected implementation rather than an unnecessary full rewrite. Provider response logs now record requested and routed model, provider, finish reason, prompt/completion/total token usage, reasoning-token usage when supplied, and the requested cap; submitted code and problem text are not logged. JSON parsing no longer salvages a valid-looking object from a truncated prefix or ignores trailing text. A review is accepted only with `finish_reason="stop"` and a complete, type-checked schema. One bounded retry is allowed for truncation, malformed JSON, or a missing schema field. Repeatedly incomplete output returns a specific error, and the frontend retains the problem and code while displaying that message. Corrected code now renders in a scrollable code block, and list findings render as lists.

Verification after this change: Python compilation passed, **36 backend tests passed** with mocked OpenRouter responses, and frontend typecheck, lint, and production build passed. Tests cover complete review responses, token-budget escalation on `finish_reason="length"`, provider usage/routing metadata logging, repeated truncation rejection, malformed JSON retry, missing schema retry and rejection, provider rate-limit errors, credit/quota and context-window classification, model-catalog budget capping, bounded three-stage section fallback, and API-level rejection of partial reviews. These are deterministic mocked-provider tests; a live OpenRouter request is still required to observe a particular user's routed model and usage metadata.

Gemini API reference: https://aistudio.google.com/docs/openai

## Provider hardening update — 13 December 2026

The provider integration uses Gemini through Google’s OpenAI-compatible endpoint. A portable configured output ceiling prevents incompatible requests, while response metadata records the actual model and usage.

If a complete code review is still truncated, malformed, or schema-incomplete after the single bounded repair retry, a fixed three-stage fallback evaluates correctness, quality/complexity, and improvements separately. Each stage has its own strict schema and bounded token budget; the combined result is accepted only if all required fields validate. Stage failure returns the original provider error and never fabricates missing content. Provider status 402 (credits/quota) and 413 (context window) are now classified separately.

The fallback and catalog preflight are covered by regression tests. A live provider smoke test remains environment-dependent and requires an operator-supplied Gemini API key.

## Gemini model availability correction — 13 December 2026

The default model was changed from deprecated `gemini-2.5-flash` to Google’s current `gemini-3.5-flash-lite` replacement. Existing installations must update `GEMINI_MODEL` in the project-root `.env` and restart the backend.
