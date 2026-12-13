from __future__ import annotations

import logging
import math
import os
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from ai import AIProviderError
from backend.app.advanced_store import get_profile, save_profile

router = APIRouter(prefix="/api", tags=["Code review and profile"])
logger = logging.getLogger(__name__)


class CodeReviewRequest(BaseModel):
    problem: str = Field(min_length=10, max_length=20_000)
    language: str = Field(min_length=1, max_length=40)
    code: str = Field(min_length=1, max_length=30_000)

    @field_validator("language")
    @classmethod
    def supported_language(cls, value: str) -> str:
        if value not in {"Python", "JavaScript", "Java", "SQL", "C++"}:
            raise ValueError("Choose Python, JavaScript, Java, SQL, or C++.")
        return value

    @field_validator("problem", "code")
    @classmethod
    def non_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("This field must not be blank.")
        return value


class ProfileRequest(BaseModel):
    display_name: str = Field(default="", max_length=200)
    target_role: str = Field(default="", max_length=200)
    experience_level: str = Field(default="", max_length=100)
    preferred_language: str = Field(default="English", max_length=80)
    theme: str = Field(default="light", max_length=20)


def _ai_service():
    if not os.getenv("GEMINI_API_KEY", "").strip():
        raise HTTPException(status_code=503, detail="AI analysis is not configured on the server.")
    from ai import AIService
    return AIService()


@router.post("/coding/review")
def review_code(request: CodeReviewRequest):
    try:
        logger.info("code_review_started language=%s problem_chars=%d code_chars=%d", request.language, len(request.problem), len(request.code))
        review = _ai_service().review_code(request.problem, request.language, request.code)
        required = {"overall_verdict", "correctness_assessment", "correctness_risks", "strengths", "edge_cases", "time_complexity", "space_complexity", "code_quality", "readability", "complexity", "optimization_suggestions", "alternative_approaches", "corrected_implementation", "revised_explanation", "score"}
        strings = required - {"correctness_risks", "strengths", "edge_cases", "optimization_suggestions", "alternative_approaches", "score"}
        lists = {"correctness_risks", "strengths", "edge_cases", "optimization_suggestions", "alternative_approaches"}
        valid = (
            isinstance(review, dict) and required.issubset(review)
            and all(isinstance(review.get(key), str) for key in strings)
            and all(isinstance(review.get(key), list) and all(isinstance(item, str) for item in review[key]) for key in lists)
            and isinstance(review.get("score"), (int, float)) and not isinstance(review.get("score"), bool)
            and 0 <= review["score"] <= 10 and math.isfinite(review["score"])
        )
        if not valid:
            raise HTTPException(status_code=502, detail="The AI returned an incomplete code review. Your solution remains in this tab; retry after checking provider configuration.")
        logger.info("code_review_complete language=%s fields=%d", request.language, len(review))
        return {"review": review, "execution_available": False, "notice": "This is static AI feedback. The server does not execute submitted code."}
    except HTTPException:
        raise
    except AIProviderError as exc:
        provider_status = {
            "configuration": 503,
            "rate_limit": 429,
            "insufficient_credits": 402,
            "context_window": 413,
            "timeout": 504,
            "model_unavailable": 503,
            "authentication": 502,
        }.get(exc.category, 502)
        raise HTTPException(status_code=provider_status, detail=exc.user_message) from exc
    except Exception as exc:
        logger.exception("code_review_failed language=%s reason=%s", request.language, type(exc).__name__)
        raise HTTPException(status_code=502, detail="Code review could not be completed. Your problem and code remain in the form; check provider configuration and retry.") from exc


@router.get("/profile")
def profile():
    return get_profile()


@router.put("/profile")
def update_profile(request: ProfileRequest):
    return save_profile(request.model_dump())


@router.get("/learning/roadmap")
def roadmap():
    from backend.app.services.interview_service import interview_service
    dashboard = interview_service.get_dashboard()
    weak_areas = dashboard.get("weakest_areas", [])
    completed_sessions = int(dashboard.get("completed_interviews", 0) or 0)
    steps = [
        {
            "title": f"Practice {area.get('skill', 'this area') if isinstance(area, dict) else area}",
            "reason": (
                f"Recorded average: {float(area.get('score', 0)):.1f}/10 across completed practice."
                if isinstance(area, dict) and area.get("score") is not None
                else "This is one of your lowest recorded areas."
            ),
            "status": "recommended",
        }
        for area in weak_areas
    ]
    if not steps:
        steps = [{"title": "Complete your first interview", "reason": "Your roadmap will use completed reports after you finish an interview.", "status": "start_here"}]
    return {"steps": steps, "based_on_sessions": completed_sessions, "honest_empty_state": completed_sessions == 0}
