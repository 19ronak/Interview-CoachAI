from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

from backend.app.settings import PROJECT_ROOT


DB_PATH = Path(os.getenv("INTERVIEW_DB_PATH", str(PROJECT_ROOT / "data" / "interviews.sqlite3")))


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with _connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS interviews (
                id TEXT PRIMARY KEY,
                interview_type TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                status TEXT NOT NULL,
                max_questions INTEGER NOT NULL,
                questions_answered INTEGER NOT NULL,
                overall_score REAL,
                technical_performance REAL,
                communication_performance REAL,
                dimension_scores TEXT NOT NULL DEFAULT '{}',
                report TEXT NOT NULL DEFAULT '{}',
                transcript TEXT NOT NULL DEFAULT '[]',
                started_at TEXT,
                ended_at TEXT
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_interviews_ended_at ON interviews(ended_at DESC)"
        )


def save_interview(payload: dict[str, Any]) -> None:
    init_db()
    report = payload.get("report") or {}
    with _connect() as connection:
        connection.execute(
            """
            INSERT INTO interviews (
                id, interview_type, difficulty, status, max_questions,
                questions_answered, overall_score, technical_performance,
                communication_performance, dimension_scores, report,
                transcript, started_at, ended_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                status=excluded.status,
                questions_answered=excluded.questions_answered,
                overall_score=excluded.overall_score,
                technical_performance=excluded.technical_performance,
                communication_performance=excluded.communication_performance,
                dimension_scores=excluded.dimension_scores,
                report=excluded.report,
                transcript=excluded.transcript,
                ended_at=excluded.ended_at
            """,
            (
                str(payload["id"]),
                payload["interview_type"],
                payload["difficulty"],
                payload.get("status", "completed"),
                int(payload["max_questions"]),
                int(payload["questions_answered"]),
                report.get("overall_score"),
                report.get("technical_performance"),
                report.get("communication_performance"),
                json.dumps(report.get("dimension_scores", {})),
                json.dumps(report),
                json.dumps(payload.get("turns", [])),
                payload.get("started_at"),
                payload.get("ended_at"),
            ),
        )


def list_interviews(limit: int = 20) -> list[dict[str, Any]]:
    init_db()
    with _connect() as connection:
        rows = connection.execute(
            "SELECT * FROM interviews ORDER BY COALESCE(ended_at, started_at) DESC LIMIT ?",
            (max(1, min(limit, 100)),),
        ).fetchall()
    return [
        {
            "id": row["id"],
            "interview_type": row["interview_type"],
            "difficulty": row["difficulty"],
            "status": row["status"],
            "overall_score": row["overall_score"],
            "questions_answered": row["questions_answered"],
            "max_questions": row["max_questions"],
            "started_at": row["started_at"],
            "ended_at": row["ended_at"],
        }
        for row in rows
    ]


def get_interview(interview_id: str) -> dict[str, Any] | None:
    init_db()
    with _connect() as connection:
        row = connection.execute(
            "SELECT * FROM interviews WHERE id = ?",
            (str(interview_id),),
        ).fetchone()
    if row is None:
        return None
    return {
        "id": row["id"],
        "interview_type": row["interview_type"],
        "difficulty": row["difficulty"],
        "status": row["status"],
        "max_questions": row["max_questions"],
        "questions_answered": row["questions_answered"],
        "turns": json.loads(row["transcript"] or "[]"),
        "report": json.loads(row["report"] or "{}"),
        "started_at": row["started_at"],
        "ended_at": row["ended_at"],
        "current_question": None,
    }


def dashboard_summary() -> dict[str, Any]:
    init_db()
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT overall_score, technical_performance, communication_performance,
                   dimension_scores, interview_type, difficulty, ended_at
            FROM interviews WHERE status = 'completed'
            ORDER BY COALESCE(ended_at, started_at) ASC
            """
        ).fetchall()
    if not rows:
        return {
            "has_data": False,
            "completed_interviews": 0,
            "average_score": None,
            "readiness_score": None,
            "technical_performance": None,
            "communication_performance": None,
            "weakest_areas": [],
            "trend": [],
            "recent_sessions": [],
        }

    scores = [float(row["overall_score"] or 0) for row in rows]
    technical = [float(row["technical_performance"] or 0) for row in rows]
    communication = [float(row["communication_performance"] or 0) for row in rows]
    dimensions: dict[str, list[float]] = {}
    for row in rows:
        for key, value in json.loads(row["dimension_scores"] or "{}").items():
            dimensions.setdefault(key, []).append(float(value))
    weakest = sorted(
        ({"skill": key.replace("_", " ").title(), "score": round(sum(values) / len(values), 2)} for key, values in dimensions.items()),
        key=lambda item: item["score"],
    )[:3]
    trend = [
        {"date": row["ended_at"], "score": row["overall_score"], "interview_type": row["interview_type"]}
        for row in rows[-12:]
    ]
    return {
        "has_data": True,
        "completed_interviews": len(rows),
        "average_score": round(sum(scores) / len(scores), 2),
        "readiness_score": round(sum(scores) / len(scores) * 10, 1),
        "technical_performance": round(sum(technical) / len(technical), 2),
        "communication_performance": round(sum(communication) / len(communication), 2),
        "weakest_areas": weakest,
        "trend": trend,
        "recent_sessions": list_interviews(6),
    }


init_db()
