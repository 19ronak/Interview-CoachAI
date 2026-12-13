from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routes.interview import router as interview_router
from backend.app.routes.advanced import router as advanced_router
from backend.app.settings import PROJECT_ROOT  # Load root .env before checking AI configuration.
from backend.app.services.interview_service import SESSION_TTL_SECONDS


app = FastAPI(
    title="Interview Coach AI",
    description=(
        "Login-free interview practice. Active sessions are held temporarily in memory; "
        "completed reports and preparation records are stored in the local SQLite database."
    ),
    version="2.0.0",
)

_configured_origins = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000",
)
_origins = [origin.strip().rstrip("/") for origin in _configured_origins.split(",") if origin.strip()]
if not _origins:
    _origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    # Next dev may choose 3001 (or another port) when 3000 is busy.
    # Limit this wildcard to loopback hostnames; hosted origins remain explicit above.
    allow_origin_regex=r"^https?://(?:localhost|127(?:\.\d{1,3}){3}|\[::1\])(?::\d+)?$",
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    # Fetch may add cache-related headers because the client uses cache: no-store.
    # Accept requested headers from the allowed local origins during preflight.
    allow_headers=["*"],
    max_age=600,
)


@app.middleware("http")
async def disable_guest_session_caching(request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/api/interviews/"):
        response.headers["Cache-Control"] = "no-store, private"
    return response


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "Interview Coach AI API", "status": "running", "mode": "guest"}


@app.get("/health")
def health_check() -> dict[str, object]:
    # Liveness only; do not expose URLs, credentials, or provider details.
    return {
        "status": "healthy",
        "application": "Interview Coach AI",
        "backend": "FastAPI",
        "mode": "guest",
        "session_storage": "temporary-memory",
        "session_ttl_minutes": max(1, SESSION_TTL_SECONDS // 60),
        "ai_configured": bool(os.getenv("GEMINI_API_KEY", "").strip()),
    }


app.include_router(interview_router)
app.include_router(advanced_router)
