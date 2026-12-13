from __future__ import annotations

import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient


from backend.app.main import app
from backend.app.routes.interview import get_question_bank
from backend.app.schemas.interview import StartInterviewRequest
from backend.app.services.interview_service import GuestInterview, InterviewService
from evaluator import normalize_ai_evaluation
from models import EngineResponse, Evaluation, InterviewSession, InterviewTurn, Question
from question_bank import QUESTION_BANK


class QuestionBankTests(unittest.TestCase):
    def test_each_supported_track_has_at_least_fifty_questions(self):
        for category, levels in QUESTION_BANK.items():
            count = sum(map(len, levels.values()))
            self.assertGreaterEqual(count, 50, category)

    def test_ids_and_text_are_unique_within_categories(self):
        for category, levels in QUESTION_BANK.items():
            questions = [question for values in levels.values() for question in values]
            self.assertEqual(len({question.question_id for question in questions}), len(questions), category)
            normalized = [" ".join(question.text.lower().split()) for question in questions]
            self.assertEqual(len(set(normalized)), len(normalized), category)

    def test_endpoint_filters_difficulty_and_type_and_paginates(self):
        response = get_question_bank(search="  ", interview_type="Python", difficulty="Easy", question_type="practical", offset=0, limit=3)
        self.assertLessEqual(len(response["items"]), 3)
        self.assertTrue(all(item["interview_type"] == "Python" and item["difficulty"] == "Easy" and item["question_type"] == "practical" for item in response["items"]))
        self.assertGreaterEqual(response["total"], len(response["items"]))
        self.assertGreaterEqual(response["total_available"], 50)


class InterviewConfigurationTests(unittest.TestCase):
    def test_supported_new_categories_and_count_limits(self):
        for category in ("JavaScript", "Technical Web Development", "Data Analytics", "General Software Engineering"):
            self.assertEqual(StartInterviewRequest(interview_type=category, difficulty="Hard", max_questions=20).max_questions, 20)
        for count in (0, 101):
            with self.assertRaises(Exception):
                StartInterviewRequest(interview_type="Python", difficulty="Easy", max_questions=count)

    def test_invalid_category_is_rejected(self):
        with self.assertRaises(Exception):
            StartInterviewRequest(interview_type="Custom Interview", difficulty="Easy", max_questions=5)


class EvaluationTests(unittest.TestCase):
    def test_provider_errors_do_not_consume_the_turn(self):
        from interview_engine import InterviewEngine
        from models import InterviewSession
        engine = object.__new__(InterviewEngine)
        engine.session = InterviewSession("Python", "Easy", 5, current_question=Question("q", "Explain lists", "Data", "Easy"))
        engine.question_bank = None
        engine.ai = type("BrokenAI", (), {"evaluate_answer": lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("timeout"))})()
        with self.assertRaises(RuntimeError):
            engine.submit_answer("A list is an ordered collection.")
        self.assertEqual(engine.session.answered_count(), 0)
        self.assertEqual(engine.session.current_question.text, "Explain lists")

    def test_unknown_answer_dimension_scores_are_capped(self):
        question = Question("q", "Explain recursion", "Algorithms", "Easy")
        data = {"score": 10, "accuracy": 10, "relevance": 10, "clarity": 10, "completeness": 10, "technical_understanding": 10, "communication": 10, "confidence": 10, "structure": 10, "ideal_answer": "A sufficiently long answer that gives a detailed and accurate explanation, a careful example, and useful context for the concept being asked about here.", "what_was_good": "Some effort", "what_could_improve": "Explain a concept", "learning_tip": "Review recursion", "next_question": "How does iteration compare with recursion?"}
        evaluation = normalize_ai_evaluation(data, question, "I don't know")
        self.assertLessEqual(evaluation.score, 2)
        for name in ("accuracy", "relevance", "clarity", "completeness", "technical_understanding", "communication", "confidence", "structure"):
            self.assertLessEqual(getattr(evaluation, name), 2, name)

    def test_duplicate_request_id_returns_cached_result(self):
        from uuid import uuid4
        service = InterviewService(); session_id = uuid4(); request_id = uuid4()
        class FakeEngine:
            session = None
            calls = 0
            def submit_answer(self, answer):
                self.calls += 1
                return EngineResponse(success=True, error="")
        engine = FakeEngine()
        service._sessions[str(session_id)] = GuestInterview(engine=engine)
        first = service.submit_answer(session_id, "My answer", request_id)
        second = service.submit_answer(session_id, "My answer", request_id)
        self.assertEqual(first, second)
        self.assertEqual(engine.calls, 1)
        with self.assertRaises(ValueError):
            service.submit_answer(session_id, "Different answer", request_id)

    def test_failed_submission_can_retry_with_the_same_request_id(self):
        service = InterviewService(); session_id = uuid4(); request_id = uuid4()
        class RetriableEngine:
            session = None
            calls = 0
            def submit_answer(self, answer):
                self.calls += 1
                if self.calls == 1:
                    raise RuntimeError("provider timeout")
                return EngineResponse(success=True, error="")
        engine = RetriableEngine()
        service._sessions[str(session_id)] = GuestInterview(engine=engine)
        with self.assertRaises(RuntimeError):
            service.submit_answer(session_id, "Same preserved answer", request_id)
        result = service.submit_answer(session_id, "Same preserved answer", request_id)
        self.assertTrue(result["success"])
        self.assertEqual(engine.calls, 2)
        self.assertEqual(service.submit_answer(session_id, "Same preserved answer", request_id), result)
        self.assertEqual(engine.calls, 2)

    def test_final_answer_is_saved_without_followup_get(self):
        from uuid import uuid4
        service = InterviewService(); session_id = uuid4(); request_id = uuid4()
        question = Question("q", "Explain list comprehensions", "Python", "Easy")
        evaluation = Evaluation(7, 7, 7, 7, 7, 7, 7, 7, 7, "Good example", "Add edge cases", "Practice", "A complete sample answer that explains the concept, its evaluation context, tradeoffs and a concrete example to answer the question accurately.", False, "", "", ai_used=True)
        session = InterviewSession("Python", "Easy", 1, session_id=str(session_id))
        session.add_turn(InterviewTurn(question, "They build lists.", evaluation)); session.finish()
        class FakeEngine:
            def __init__(self): self.session = session
            def submit_answer(self, answer): return EngineResponse(True, evaluation, None, True, report={"overall_score": 7})
        service._sessions[str(session_id)] = GuestInterview(engine=FakeEngine())
        with patch("backend.app.services.interview_service.save_interview") as save:
            result = service.submit_answer(session_id, "They build lists.", request_id)
        self.assertTrue(result["finished"])
        save.assert_called_once()


class ApiValidationTests(unittest.TestCase):
    def test_blank_answer_and_invalid_start_count_are_rejected(self):
        client = TestClient(app)
        response = client.post(f"/api/interviews/{uuid4()}/answer", json={"answer": "   "})
        self.assertEqual(response.status_code, 422)
        response = client.post("/api/interviews/start", json={"interview_type": "Python", "difficulty": "Easy", "max_questions": 101})
        self.assertEqual(response.status_code, 422)

    def test_code_review_requires_supported_language_and_nonblank_inputs(self):
        from pydantic import ValidationError
        from backend.app.routes.advanced import CodeReviewRequest
        for language in ("Python", "JavaScript", "Java", "SQL", "C++"):
            request = CodeReviewRequest(problem="Return sorted values", language=language, code="return sorted(values)")
            self.assertEqual(request.language, language)
        for payload in (
            {"problem": "Return sorted values", "language": "Ruby", "code": "puts 1"},
            {"problem": "          ", "language": "Python", "code": "print(1)"},
            {"problem": "Valid problem statement", "language": "Python", "code": "  "},
        ):
            with self.assertRaises(ValidationError):
                CodeReviewRequest(**payload)

    def test_code_review_endpoint_forwards_language_constraints_and_solution(self):
        from backend.app.routes import advanced
        review = {"overall_verdict": "Promising", "correctness_assessment": "Reasonable", "correctness_risks": [], "strengths": ["Clear intent"], "edge_cases": ["Empty input"], "time_complexity": "O(n)", "space_complexity": "O(1)", "code_quality": "Readable", "readability": "Clear naming", "complexity": "O(n) time and O(1) space", "optimization_suggestions": [], "alternative_approaches": [], "corrected_implementation": "", "revised_explanation": "The solution sorts the values.", "score": 8}
        class FakeAI:
            def review_code(self, problem, language, code):
                self.args = (problem, language, code)
                return review
        fake = FakeAI()
        client = TestClient(app)
        with patch.object(advanced, "_ai_service", return_value=fake):
            for language in ("Python", "JavaScript", "Java", "SQL", "C++"):
                response = client.post("/api/coding/review", json={"problem": "n <= 100000; values are sorted", "language": language, "code": "return sorted(values)"})
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(fake.args, ("n <= 100000; values are sorted", language, "return sorted(values)"))
                self.assertFalse(response.json()["execution_available"])
            response = client.post("/api/coding/review", json={"problem": "A valid problem statement", "language": "Ruby", "code": "puts 1"})
            self.assertEqual(response.status_code, 422)

    def test_code_review_endpoint_rejects_partial_result_and_surfaces_truncation(self):
        from ai import AIProviderError
        from backend.app.routes import advanced
        client = TestClient(app)

        class PartialAI:
            def review_code(self, *_args):
                return {"overall_verdict": "Looks fine", "score": 8}

        with patch.object(advanced, "_ai_service", return_value=PartialAI()):
            response = client.post("/api/coding/review", json={"problem": "Return each value once", "language": "Python", "code": "return values"})
        self.assertEqual(response.status_code, 502)
        self.assertIn("incomplete code review", response.json()["detail"].lower())

        class TruncatedAI:
            def review_code(self, *_args):
                raise AIProviderError("truncated", "The provider reached its output-token limit. No partial review was returned.")

        with patch.object(advanced, "_ai_service", return_value=TruncatedAI()):
            response = client.post("/api/coding/review", json={"problem": "Return each value once", "language": "Python", "code": "return values"})
        self.assertEqual(response.status_code, 502)
        self.assertIn("output-token limit", response.json()["detail"])
        self.assertIn("No partial review", response.json()["detail"])

    def test_code_review_prompt_includes_full_constraints_and_static_only_disclosure(self):
        from ai import AIService
        service = AIService()
        captured = {}
        def fake_request(messages, **_kwargs):
            captured["messages"] = messages
            return {"ok": True}
        with patch.object(service, "_request_json", side_effect=fake_request):
            self.assertEqual(service.review_code("n <= 100000; values are sorted", "C++", "int solve() { return 0; }"), {"ok": True})
        prompt = "\n".join(message["content"] for message in captured["messages"])
        self.assertIn("n <= 100000", prompt)
        self.assertIn("C++", prompt)
        self.assertIn("do not claim to execute code", prompt)


if __name__ == "__main__":
    unittest.main()
