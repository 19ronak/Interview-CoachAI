from __future__ import annotations

import logging
from dataclasses import asdict
from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.interview import (
    AnswerInterviewRequest,
    HistoryResponse,
    StartInterviewRequest,
    StartInterviewResponse,
    SubmitAnswerResponse,
)
from backend.app.services.interview_service import (
    InterviewConfigurationError,
    InterviewNotFoundError,
    interview_service,
)
from ai import AIProviderError
from question_bank import QUESTION_BANK


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/interviews", tags=["Guest practice"])


@router.post("/start", response_model=StartInterviewResponse, status_code=status.HTTP_201_CREATED)
def start_interview(request: StartInterviewRequest):
    try:
        return interview_service.start_interview(
            interview_type=request.interview_type,
            difficulty=request.difficulty,
            max_questions=request.max_questions,
        )
    except InterviewConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Unable to start guest interview (%s).", type(exc).__name__)
        raise HTTPException(status_code=500, detail="Unable to start the interview.") from exc


@router.get("/history", response_model=HistoryResponse)
def get_interview_history():
    return interview_service.get_history()


@router.get("/dashboard")
def get_dashboard():
    return interview_service.get_dashboard()


@router.get("/question-bank")
def get_question_bank(
    search: str = "",
    interview_type: str | None = None,
    difficulty: str | None = None,
    question_type: str | None = None,
    offset: int = 0,
    limit: int = 50,
):
    normalized = search.strip().lower()
    offset = max(0, offset)
    limit = max(1, min(limit, 100))
    results = []
    category_counts = {}
    for category, levels in QUESTION_BANK.items():
        category_counts[category] = sum(len(questions) for questions in levels.values())
        if interview_type and category != interview_type:
            continue
        for level, questions in levels.items():
            if difficulty and level != difficulty:
                continue
            for question in questions:
                if question_type and question.question_type != question_type:
                    continue
                haystack = " ".join([question.text, question.category, *question.tags]).lower()
                if normalized and normalized not in haystack:
                    continue
                results.append(asdict(question) | {"interview_type": category})
    total = len(results)
    return {"items": results[offset:offset + limit], "total": total, "offset": offset, "limit": limit, "counts_by_category": category_counts, "total_available": sum(category_counts.values())}


@router.get("/{session_id}")
def get_interview(session_id: UUID):
    try:
        return interview_service.get_session_payload(session_id)
    except InterviewNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{session_id}/report")
def get_interview_report(session_id: UUID):
    try:
        return interview_service.get_report(session_id)
    except InterviewNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{session_id}/answer", response_model=SubmitAnswerResponse)
def submit_answer(session_id: UUID, request: AnswerInterviewRequest):
    try:
        response = interview_service.submit_answer(
            session_id=session_id,
            answer=request.answer,
            request_id=request.request_id,
        )
        if not response["success"]:
            raise HTTPException(
                status_code=409,
                detail=response["error"] or "Unable to process that answer.",
            )
        return response
    except InterviewNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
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
        logger.error("Unable to evaluate guest interview answer (%s).", type(exc).__name__)
        raise HTTPException(
            status_code=502,
            detail="The answer could not be evaluated. Check the backend AI configuration and try again.",
        ) from exc


@router.post("/{session_id}/end")
def end_interview(session_id: UUID):
    try:
        return interview_service.end_interview(session_id)
    except InterviewNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
