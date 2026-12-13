import re
from typing import Dict

from models import Evaluation, InterviewSession, Question


UNKNOWN_PATTERNS = [
    r"^\s*i\s*d\s*k\s*$",
    r"^\s*i\s*don't\s*know\s*$",
    r"^\s*i\s*do\s*not\s*know\s*$",
    r"^\s*don't\s*know\s*$",
    r"^\s*do\s*not\s*know\s*$",
    r"^\s*no\s*idea\s*$",
    r"^\s*not\s*sure\s*$",
    r"^\s*i\s*don't\s*remember\s*$",
    r"^\s*i\s*do\s*not\s*remember\s*$",
    r"^\s*skip\s*$",
    r"^\s*pass\s*$",
]


def is_unknown_answer(answer: str) -> bool:
    normalized = answer.strip().lower()

    for pattern in UNKNOWN_PATTERNS:
        if re.match(pattern, normalized):
            return True

    return False


def clamp_score(value, default=5.0) -> float:
    try:
        value = float(value)
    except (ValueError, TypeError):
        value = default

    return max(
        0.0,
        min(10.0, value)
    )


def clean_question(text: str) -> str:
    if not text:
        return ""

    text = str(text).strip()

    # Remove numbering such as:
    # 1.
    # 2)
    # Question 3:
    text = re.sub(
        r"^\s*(?:question\s*)?\d+\s*[\.\):\-]\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    # Remove markdown bullets.
    text = re.sub(
        r"^\s*[-*•]\s*",
        "",
        text
    )

    # If AI accidentally gives multiple questions,
    # keep only the first complete question.
    question_marks = [
        match.start()
        for match in re.finditer(r"\?", text)
    ]

    if len(question_marks) > 1:
        text = text[
            :question_marks[0] + 1
        ]

    return text.strip()


def default_learning_tip(question: Question) -> str:
    return (
        f"Review the core concept behind "
        f"'{question.category}' and practice "
        "explaining it with a simple example."
    )


DIMENSION_GUIDANCE = {
    "accuracy": ("The key facts or claims in your answer are correct and precise.", "Check the core facts and correct any inaccurate claims before adding detail."),
    "relevance": ("Your points stay focused on what the question asks.", "Answer the exact question first, then remove details that do not support it."),
    "clarity": ("Your explanation is easy to follow and the main point is clear.", "State your main point first and explain it in shorter, clearer steps."),
    "completeness": ("You cover the important parts needed for a complete response.", "Develop the answer with the missing reasoning, outcome, or example."),
    "technical_understanding": ("You show a sound grasp of the technical concept and how it works.", "Review the concept, then explain both how it works and why it is used."),
    "communication": ("Your wording communicates the idea effectively to an interviewer.", "Use direct wording and connect each point so the interviewer can follow your thinking."),
    "confidence": ("Your answer is delivered directly without unnecessary self-doubt.", "Lead with your answer, avoid apologetic phrasing, and support your point with evidence."),
    "structure": ("Your points follow a logical order from the main idea to supporting detail.", "Organize the response as point → explanation → specific example → result."),
}


def dimension_feedback_for_score(dimension: str, score: float) -> str:
    positive, improve = DIMENSION_GUIDANCE[dimension]
    if score >= 7.0:
        return positive
    if score >= 5.0:
        return f"Some parts are working, but there is room to strengthen this: {improve}"
    return improve


def unavailable_sample_answer(question: Question) -> str:
    return (
        f"A question-specific sample answer was not returned for: “{question.text}”\n\n"
        "The AI provider did not produce a complete evaluation, so the app will not invent a potentially incorrect model answer. "
        "Check the backend terminal for the provider error, verify GEMINI_API_KEY and GEMINI_MODEL in the project-root .env, and restart the backend."
    )


def normalize_ai_evaluation(
    data: Dict,
    question: Question,
    answer: str
) -> Evaluation:

    if not isinstance(data, dict) or not data:
        raise ValueError("The AI provider returned no evaluation data.")

    if is_unknown_answer(answer):

        data = dict(data)

        data["score"] = min(
            clamp_score(
                data.get("score", 0)
            ),
            2.0
        )
        for dimension in DIMENSION_GUIDANCE:
            data[dimension] = min(clamp_score(data.get(dimension, 0), 0), 2.0)

    score = clamp_score(
        data.get("score"),
        default=5.0
    )

    accuracy = clamp_score(
        data.get("accuracy"),
        score
    )

    relevance = clamp_score(
        data.get("relevance"),
        score
    )

    clarity = clamp_score(
        data.get("clarity"),
        score
    )

    completeness = clamp_score(
        data.get("completeness"),
        score
    )

    technical = clamp_score(
        data.get("technical_understanding"),
        score
    )

    communication = clamp_score(
        data.get("communication"),
        score
    )

    confidence = clamp_score(
        data.get("confidence"),
        score
    )

    structure = clamp_score(
        data.get("structure"),
        score
    )

    what_good = str(
        data.get(
            "what_was_good",
            "The answer showed an attempt to address the question."
        )
    ).strip()

    improvement = str(
        data.get(
            "what_could_improve",
            "Add more precise explanation and a practical example."
        )
    ).strip()

    tip = str(
        data.get(
            "learning_tip",
            default_learning_tip(question)
        )
    ).strip()

    ideal = str(data.get("ideal_answer", "")).strip()
    sample_answer_available = True
    generic_answer_phrases = (
        "a stronger answer should",
        "explain the concept clearly",
        "provide a practical example",
        "define the concept, explain",
        "use this question as a learning target",
    )
    if (
        len(ideal.split()) < 28
        or any(phrase in ideal.lower() for phrase in generic_answer_phrases)
        or "[" in ideal
    ):
        ideal = unavailable_sample_answer(question)
        sample_answer_available = False

    raw_dimension_feedback = data.get("dimension_feedback", {})
    if not isinstance(raw_dimension_feedback, dict):
        raw_dimension_feedback = {}
    scored_dimensions = {
        "accuracy": accuracy,
        "relevance": relevance,
        "clarity": clarity,
        "completeness": completeness,
        "technical_understanding": technical,
        "communication": communication,
        "confidence": confidence,
        "structure": structure,
    }
    dimension_feedback = {
        dimension: str(raw_dimension_feedback.get(dimension, "")).strip()
        or dimension_feedback_for_score(dimension, scored_dimensions[dimension])
        for dimension in DIMENSION_GUIDANCE
    }

    follow_up = bool(
        data.get(
            "follow_up",
            False
        )
    )

    follow_up_question = clean_question(
        str(
            data.get(
                "follow_up_question",
                ""
            )
        )
    )

    next_question = clean_question(
        str(
            data.get(
                "next_question",
                ""
            )
        )
    )

    if follow_up and not follow_up_question:
        follow_up = False

    return Evaluation(
        score=score,

        accuracy=accuracy,
        relevance=relevance,
        clarity=clarity,
        completeness=completeness,
        technical_understanding=technical,
        communication=communication,
        confidence=confidence,
        structure=structure,

        what_was_good=what_good,
        what_could_improve=improvement,
        learning_tip=tip,
        ideal_answer=ideal,

        follow_up=follow_up,
        follow_up_question=follow_up_question,
        next_question=next_question,

        ai_used=True,
        dimension_feedback=dimension_feedback,
        sample_answer_available=sample_answer_available,
    )


def average_dimension(
    session: InterviewSession,
    dimension: str
) -> float:

    if not session.turns:
        return 0.0

    values = [
        getattr(
            turn.evaluation,
            dimension
        )
        for turn in session.turns
    ]

    return sum(values) / len(values)


def build_final_report(
    session: InterviewSession
) -> Dict:

    dimensions = [
        "accuracy",
        "relevance",
        "clarity",
        "completeness",
        "technical_understanding",
        "communication",
        "confidence",
        "structure",
    ]

    dimension_scores = {
        dimension: round(
            average_dimension(
                session,
                dimension
            ),
            2
        )
        for dimension in dimensions
    }

    strong_areas = []
    improvement_areas = []

    display_names = {
        "accuracy": "Accuracy",
        "relevance": "Relevance",
        "clarity": "Clarity",
        "completeness": "Completeness",
        "technical_understanding": "Technical Understanding",
        "communication": "Communication",
        "confidence": "Confidence",
        "structure": "Answer Structure",
    }

    for dimension, score in dimension_scores.items():

        name = display_names[dimension]

        if score >= 7.5:
            strong_areas.append(
                f"{name} ({score}/10)"
            )

        if score < 6.0:
            improvement_areas.append(
                f"{name} ({score}/10)"
            )

    if not strong_areas:
        strong_areas.append(
            "Continue developing consistency across answer dimensions."
        )

    if not improvement_areas:
        improvement_areas.append(
            "Focus on deeper explanations and increasingly difficult questions."
        )

    technical_score = (
        dimension_scores["accuracy"] * 0.35
        + dimension_scores["technical_understanding"] * 0.40
        + dimension_scores["completeness"] * 0.25
    )

    communication_score = (
        dimension_scores["clarity"] * 0.35
        + dimension_scores["communication"] * 0.35
        + dimension_scores["confidence"] * 0.30
    )

    recommendations = []

    if dimension_scores["accuracy"] < 7:
        recommendations.append(
            "Revise core technical concepts and practice explaining them."
        )

    if dimension_scores["technical_understanding"] < 7:
        recommendations.append(
            "Practice concept + example + real-world use-case questions."
        )

    if dimension_scores["clarity"] < 7:
        recommendations.append(
            "Practice answering in short, structured sentences."
        )

    if dimension_scores["completeness"] < 7:
        recommendations.append(
            "Avoid stopping after the definition; add explanation and example."
        )

    if dimension_scores["confidence"] < 7:
        recommendations.append(
            "Practice speaking answers aloud before interviews."
        )

    if dimension_scores["structure"] < 7:
        recommendations.append(
            "Use a consistent answer structure: point → explanation → example."
        )

    if not recommendations:
        recommendations.append(
            "Continue with harder interview questions and timed practice."
        )

    return {
        "overall_score": round(
            session.average_score(),
            2
        ),

        "questions_answered": session.answered_count(),

        "interview_type": session.interview_type,

        "difficulty": session.difficulty,

        "strong_areas": strong_areas,

        "areas_for_improvement": improvement_areas,

        "technical_performance": round(
            technical_score,
            2
        ),

        "communication_performance": round(
            communication_score,
            2
        ),

        "dimension_scores": dimension_scores,

        "recommended_preparation": recommendations,

        "follow_ups": session.total_follow_ups,
    }
