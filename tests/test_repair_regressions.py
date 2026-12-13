from __future__ import annotations

import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient


from backend.app.main import app
from backend.app.schemas.interview import AnswerInterviewRequest, MAX_ANSWER_CHARS
from backend.app.services.interview_service import _session_ttl_seconds
from evaluator import normalize_ai_evaluation
from interview_engine import InterviewEngine
from models import Question


def complete_code_review():
    return {
        "overall_verdict": "Correct for the stated constraints.",
        "correctness_assessment": "The loop visits each input once and preserves the required order.",
        "correctness_risks": [],
        "strengths": ["The algorithm is linear."],
        "edge_cases": ["Empty input returns an empty result."],
        "time_complexity": "O(n)",
        "space_complexity": "O(n)",
        "code_quality": "The control flow is straightforward.",
        "readability": "Names and branching are easy to follow.",
        "complexity": "O(n) time and O(n) auxiliary space.",
        "optimization_suggestions": [],
        "alternative_approaches": [],
        "corrected_implementation": "",
        "revised_explanation": "The solution processes each value once.",
        "score": 8,
    }


def completion_response(content, finish_reason="stop", completion_tokens=500, reasoning_tokens=0):
    from types import SimpleNamespace
    usage = SimpleNamespace(
        prompt_tokens=1200,
        completion_tokens=completion_tokens,
        total_tokens=1200 + completion_tokens,
        completion_tokens_details=SimpleNamespace(reasoning_tokens=reasoning_tokens),
    )
    choice = SimpleNamespace(
        finish_reason=finish_reason,
        message=SimpleNamespace(content=content),
    )
    return SimpleNamespace(
        id="test-response-id",
        model="example/routed-model",
        provider="example-provider",
        usage=usage,
        choices=[choice],
    )


class ProviderContractTests(unittest.TestCase):
    def test_empty_provider_evaluation_is_not_a_fake_success(self):
        with self.assertRaisesRegex(ValueError, "no evaluation data"):
            normalize_ai_evaluation({}, Question("q", "Explain stacks", "Python", "Easy"), "A stack is last in, first out.")

    def test_provider_contract_rejects_empty_choices_truncated_and_invalid_json(self):
        from ai import AIProviderError, AIService
        service = AIService()
        cases = [
            (SimpleNamespace(choices=[]), "no evaluation choices"),
            (SimpleNamespace(choices=[SimpleNamespace(finish_reason="length", message=SimpleNamespace(content='{"score":'))]), "truncated"),
            (SimpleNamespace(choices=[SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content="not json"))]), "malformed or incomplete"),
        ]
        for response, message in cases:
            with self.subTest(message=message), patch("ai.API_KEY", "configured"), patch("ai.client.chat.completions.create", return_value=response):
                with self.assertRaises(AIProviderError) as caught:
                    service._request_json([{"role": "user", "content": "test"}])
                self.assertIn(message, caught.exception.user_message.lower())

    def test_valid_provider_json_is_returned_without_fallback(self):
        from ai import AIService
        response = SimpleNamespace(choices=[SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content='{"ok": true}'))])
        with patch("ai.API_KEY", "configured"), patch("ai.client.chat.completions.create", return_value=response):
            self.assertEqual(AIService()._request_json([]), {"ok": True})

    def test_complete_code_review_uses_larger_configured_output_budget(self):
        import json
        from ai import AIService, CODE_REVIEW_FIELDS
        response = completion_response(json.dumps(complete_code_review()))
        with patch("ai.API_KEY", "configured"), patch("ai.client.chat.completions.create", return_value=response) as create:
            result = AIService().review_code("Return each value once", "Python", "def solve(values): return values")
        self.assertTrue(CODE_REVIEW_FIELDS.issubset(result))
        self.assertEqual(result["score"], 8)
        self.assertEqual(create.call_args.kwargs["max_tokens"], 8192)
        self.assertEqual(create.call_args.kwargs["model"], "gemini-3.5-flash-lite")

    def test_truncated_code_review_logs_usage_and_retries_once_with_more_tokens(self):
        import json
        from ai import AIService
        partial = completion_response('{"overall_verdict":', "length", completion_tokens=8192, reasoning_tokens=0)
        complete = completion_response(json.dumps(complete_code_review()))
        with patch("ai.API_KEY", "configured"), patch("ai.client.chat.completions.create", side_effect=[partial, complete]) as create:
            with self.assertLogs("ai", level="WARNING") as logs:
                result = AIService().review_code("Return each value once", "Python", "def solve(values): return values")
        self.assertEqual(result["overall_verdict"], "Correct for the stated constraints.")
        self.assertEqual(create.call_count, 2)
        self.assertEqual([call.kwargs["max_tokens"] for call in create.call_args_list], [8192, 16384])
        log_text = "\n".join(logs.output)
        self.assertIn("finish_reason=length", log_text)
        self.assertIn("routed_model=example/routed-model", log_text)
        self.assertIn("completion_tokens=8192", log_text)
        self.assertIn("reasoning_tokens=0", log_text)

    def test_repeated_truncation_never_returns_partial_review(self):
        from ai import AIProviderError, AIService
        partial = completion_response('{"overall_verdict":"looks good"', "length", completion_tokens=16384)
        with patch("ai.API_KEY", "configured"), patch("ai.AI_ENABLE_SECTION_FALLBACK", False), patch("ai.client.chat.completions.create", side_effect=[partial, partial]) as create:
            with self.assertRaises(AIProviderError) as caught:
                AIService().review_code("Return each value once", "Python", "def solve(values): return values")
        self.assertEqual(caught.exception.category, "truncated")
        self.assertIn("No partial review was returned", caught.exception.user_message)
        self.assertEqual(create.call_count, 2)


    def test_section_fallback_combines_three_validated_stages_after_truncation(self):
        import json
        from ai import AIService
        stage_one = {
            "overall_verdict": "Needs an edge-case fix",
            "correctness_assessment": "The loop is mostly correct.",
            "correctness_risks": ["Empty input is not handled."],
            "strengths": ["The intent is clear."],
            "edge_cases": ["Empty input", "Duplicate values"],
        }
        stage_two = {
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
            "code_quality": "Readable.",
            "readability": "Names are understandable.",
            "complexity": "O(n) time and O(1) space.",
        }
        stage_three = {
            "optimization_suggestions": ["Guard the empty input."],
            "alternative_approaches": ["Use a set when order is irrelevant."],
            "corrected_implementation": "return [] if not values else values",
            "revised_explanation": "The implementation scans values once after handling the empty case.",
            "score": 7,
        }
        partial = completion_response('{"overall_verdict":', "length", completion_tokens=8192)
        responses = [partial, partial] + [
            completion_response(json.dumps(stage_one)),
            completion_response(json.dumps(stage_two)),
            completion_response(json.dumps(stage_three)),
        ]
        with patch("ai.API_KEY", "configured"), patch("ai.AI_ENABLE_SECTION_FALLBACK", True), patch(
            "ai.client.chat.completions.create", side_effect=responses
        ) as create:
            result = AIService().review_code("Return each value once", "Python", "def solve(values): return values")
        self.assertEqual(result["score"], 7)
        self.assertEqual(result["time_complexity"], "O(n)")
        self.assertEqual(result["correctness_risks"], ["Empty input is not handled."])
        self.assertEqual(create.call_count, 5)
        self.assertEqual([call.kwargs["max_tokens"] for call in create.call_args_list], [8192, 16384, 2400, 1800, 3000])

    def test_configured_output_budget_caps_gemini_requests(self):
        from ai import AIService
        with patch("ai.API_KEY", "configured"), patch("ai.AI_MODEL_MAX_OUTPUT_TOKENS", 4096):
            service = AIService()
        self.assertEqual(service.model_max_output_tokens, 4096)
        self.assertEqual(service._bounded_output_budget(8192), 4096)

    def test_credit_and_context_errors_are_classified(self):
        import httpx
        from openai import APIStatusError
        from ai import AIProviderError, AIService
        for status, category in ((402, "insufficient_credits"), (413, "context_window")):
            error = APIStatusError("provider error", response=httpx.Response(status, request=httpx.Request("POST", "https://generativelanguage.googleapis.com/v1beta/openai//chat/completions")), body={})
            with self.subTest(status=status), patch("ai.API_KEY", "configured"), patch("ai.client.chat.completions.create", side_effect=error):
                with self.assertRaises(AIProviderError) as caught:
                    AIService()._request_json([])
                self.assertEqual(caught.exception.category, category)

    def test_review_without_normal_finish_reason_is_not_accepted(self):
        import json
        from ai import AIProviderError, AIService
        response = completion_response(json.dumps(complete_code_review()), finish_reason=None)
        with patch("ai.API_KEY", "configured"), patch("ai.client.chat.completions.create", return_value=response):
            with self.assertRaises(AIProviderError) as caught:
                AIService()._request_json(
                    [{"role": "user", "content": "review"}],
                    max_tokens=8192,
                    retry_incomplete=True,
                    retry_max_tokens=8192,
                    validator=AIService._valid_code_review,
                )
        self.assertEqual(caught.exception.category, "incomplete_response")

    def test_malformed_json_is_retried_once_then_complete_review_is_validated(self):
        import json
        from ai import AIService
        malformed = completion_response('{"overall_verdict": "almost JSON"')
        complete = completion_response(json.dumps(complete_code_review()))
        with patch("ai.API_KEY", "configured"), patch("ai.client.chat.completions.create", side_effect=[malformed, complete]) as create:
            result = AIService().review_code("Return each value once", "Python", "def solve(values): return values")
        self.assertEqual(result["overall_verdict"], "Correct for the stated constraints.")
        self.assertEqual(create.call_count, 2)
        self.assertIn("previous response was not usable", create.call_args_list[1].kwargs["messages"][1]["content"].lower())

    def test_missing_review_fields_are_retried_and_never_accepted_as_success(self):
        import json
        from ai import AIProviderError, AIService
        incomplete = {"overall_verdict": "Looks fine", "score": 8}
        with patch("ai.API_KEY", "configured"), patch("ai.AI_ENABLE_SECTION_FALLBACK", False), patch(
            "ai.client.chat.completions.create",
            side_effect=[completion_response(json.dumps(incomplete)), completion_response(json.dumps(incomplete))],
        ) as create:
            with self.assertRaises(AIProviderError) as caught:
                AIService().review_code("Return each value once", "Python", "def solve(values): return values")
        self.assertEqual(caught.exception.category, "invalid_response")
        self.assertIn("No partial review was accepted", caught.exception.user_message)
        self.assertEqual(create.call_count, 2)

    def test_provider_rate_limit_is_meaningful_and_not_retried_as_truncation(self):
        import httpx
        from openai import RateLimitError
        from ai import AIProviderError, AIService
        response = httpx.Response(429, request=httpx.Request("POST", "https://generativelanguage.googleapis.com/v1beta/openai//chat/completions"))
        error = RateLimitError("rate limited", response=response, body={"error": {"message": "rate limited"}})
        with patch("ai.API_KEY", "configured"), patch("ai.client.chat.completions.create", side_effect=error) as create:
            with self.assertRaises(AIProviderError) as caught:
                AIService().review_code("Return each value once", "Python", "def solve(values): return values")
        self.assertEqual(caught.exception.category, "rate_limit")
        self.assertIn("rate-limiting", caught.exception.user_message)
        create.assert_called_once()

    def test_json_parser_rejects_partial_prefix_trailing_text_and_nonstandard_numbers(self):
        from ai import AIService
        for content in ('{"ok": true} trailing', 'prefix {"ok": true}', '{"score": NaN}'):
            with self.subTest(content=content), self.assertRaises(ValueError):
                AIService._extract_json(content)

    def test_long_answer_is_preserved_by_request_schema(self):
        answer = "A" * min(20_000, MAX_ANSWER_CHARS)
        request = AnswerInterviewRequest(answer=answer)
        self.assertEqual(request.answer, answer)

    def test_malformed_session_ttl_falls_back(self):
        with patch.dict("os.environ", {"INTERVIEW_SESSION_TTL_HOURS": "oops"}):
            self.assertEqual(_session_ttl_seconds(), 86_400)

    def test_malformed_provider_and_interview_limits_fall_back_safely(self):
        from ai import _configured_float, _configured_retries
        from backend.app.schemas.interview import _configured_limit
        from interview_engine import _configured_follow_up_limit
        with patch.dict("os.environ", {"AI_REQUEST_TIMEOUT_SECONDS": "bad", "AI_MAX_RETRIES": "-4", "INTERVIEW_MAX_QUESTIONS": "bad", "INTERVIEW_MAX_FOLLOWUPS_PER_QUESTION": "bad"}):
            self.assertEqual(_configured_float("AI_REQUEST_TIMEOUT_SECONDS", 120.0, 1.0), 120.0)
            self.assertEqual(_configured_retries("AI_MAX_RETRIES", 2), 0)
            self.assertEqual(_configured_limit("INTERVIEW_MAX_QUESTIONS", 100, 20), 100)
            self.assertEqual(_configured_follow_up_limit(), 2)


class InterviewProgressionTests(unittest.TestCase):
    @staticmethod
    def result(next_question: str):
        data = {
            "score": 7, "accuracy": 7, "relevance": 7, "clarity": 7,
            "completeness": 7, "technical_understanding": 7, "communication": 7,
            "confidence": 7, "structure": 7,
            "dimension_feedback": {key: "Specific feedback." for key in (
                "accuracy", "relevance", "clarity", "completeness",
                "technical_understanding", "communication", "confidence", "structure")},
            "what_was_good": "The explanation is relevant and well structured.",
            "what_could_improve": "Add a concrete example and discuss tradeoffs.",
            "learning_tip": "Explain the underlying mechanism.",
            "ideal_answer": "A detailed answer with enough meaningful words to explain the concept clearly, give an accurate example, discuss common tradeoffs, and connect the idea to a practical engineering use case.",
            "next_question": next_question,
            "follow_up": False,
            "follow_up_question": "",
        }
        return data

    def test_start_submit_progression_completion_and_report(self):
        engine = InterviewEngine()
        first = engine.start("Python", "Easy", 2)
        self.assertIsNotNone(first)
        first_question_text = first.text
        engine.ai.evaluate_answer = unittest.mock.Mock(side_effect=[
            self.result("How do Python generators differ from ordinary iterators?"),
            self.result("How would you test a generator that reads a very large file?")
        ])
        one = engine.submit_answer("A detailed explanation with an example and relevant practical context.")
        self.assertTrue(one.success)
        self.assertFalse(one.finished)
        self.assertEqual(engine.session.answered_count(), 1)
        self.assertNotEqual(engine.current_question().text, first_question_text)
        two = engine.submit_answer("I would use a focused test and verify values incrementally.")
        self.assertTrue(two.success)
        self.assertTrue(two.finished)
        self.assertEqual(two.report["questions_answered"], 2)
        self.assertEqual(engine.session.status, "completed")
        self.assertEqual(engine.ai.evaluate_answer.call_count, 2)


class RemovalAndPreservationTests(unittest.TestCase):
    def test_removed_resume_and_job_analysis_routes_return_404(self):
        client = TestClient(app)
        for method, url, body in (
            ("get", "/api/resumes/current", None),
            ("post", "/api/resumes/upload", {}),
            ("post", "/api/job-descriptions/analyze", {}),
        ):
            response = getattr(client, method)(url, json=body) if body is not None else getattr(client, method)(url)
            self.assertEqual(response.status_code, 404, (url, response.text))

    def test_profile_storage_initialization_preserves_legacy_analysis_tables_and_rows(self):
        from backend.app import store, advanced_store
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "legacy.sqlite3"
            with sqlite3.connect(path) as connection:
                connection.execute("CREATE TABLE resumes (id INTEGER PRIMARY KEY, extracted_text TEXT)")
                connection.execute("INSERT INTO resumes VALUES (1, 'historical private text')")
                connection.execute("CREATE TABLE job_analyses (id INTEGER PRIMARY KEY, title TEXT)")
                connection.execute("INSERT INTO job_analyses VALUES (1, 'historical role')")
            with patch.object(store, "DB_PATH", path):
                advanced_store.init_advanced_db()
            with sqlite3.connect(path) as connection:
                self.assertEqual(connection.execute("SELECT extracted_text FROM resumes WHERE id=1").fetchone()[0], "historical private text")
                self.assertEqual(connection.execute("SELECT title FROM job_analyses WHERE id=1").fetchone()[0], "historical role")


class LegacyFlaskRegressionTests(unittest.TestCase):
    def test_retry_id_is_idempotent_and_long_answers_are_not_truncated(self):
        from types import SimpleNamespace
        import webapp

        class FakeEngine:
            def __init__(self):
                self.calls = 0
                self.session = SimpleNamespace(answered_count=lambda: 1, max_questions=2)

            def submit_answer(self, answer):
                self.calls += 1
                self.last_answer = answer
                return SimpleNamespace(
                    success=True, evaluation=None, finished=False,
                    next_question=Question("q2", "What is a generator?", "Python", "Easy"), report=None,
                )

        engine = FakeEngine()
        sid = "regression-test-session"
        with webapp._lock:
            webapp._engines[sid] = engine
            webapp._session_locks[sid] = webapp.RLock()
            webapp._submission_cache[sid] = {}
        client = webapp.app.test_client()
        with client.session_transaction() as flask_session:
            flask_session["interview_session_id"] = sid
        request_id = str(uuid4())
        answer = "A useful detailed answer."
        first = client.post("/api/answer", json={"answer": answer, "request_id": request_id})
        retry = client.post("/api/answer", json={"answer": answer, "request_id": request_id})
        self.assertEqual(first.status_code, 200)
        self.assertEqual(retry.json, first.json)
        self.assertEqual(engine.calls, 1)
        mismatch = client.post("/api/answer", json={"answer": "different", "request_id": request_id})
        self.assertEqual(mismatch.status_code, 409)
        long_answer = "x" * 20_000
        long_result = client.post("/api/answer", json={"answer": long_answer, "request_id": str(uuid4())})
        self.assertEqual(long_result.status_code, 200)
        self.assertEqual(engine.last_answer, long_answer)
        with webapp._lock:
            webapp._engines.pop(sid, None)
            webapp._session_locks.pop(sid, None)
            webapp._submission_cache.pop(sid, None)


if __name__ == "__main__":
    unittest.main()
