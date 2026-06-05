from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

from utils import clamp, normalize_text


DIFFICULTY_LABELS = ("Easy", "Medium", "Hard")

TOPIC_COMPLEXITY = {
    "arrays": 1.0,
    "strings": 1.0,
    "variables": 1.0,
    "lists": 1.1,
    "functions": 1.2,
    "stacks": 1.2,
    "queues": 1.2,
    "hashing": 1.3,
    "searching": 1.35,
    "sorting": 1.4,
    "linked list": 1.45,
    "trees": 1.7,
    "recursion": 1.6,
    "graphs": 1.8,
    "dynamic programming": 2.0,
    "dp": 2.0,
    "backtracking": 1.9,
    "concurrency": 1.75,
    "deadlocks": 1.8,
    "normalization": 1.6,
    "transactions": 1.55,
    "inheritance": 1.45,
    "decorators": 1.55,
}

CODE_COMPLEXITY_WEIGHTS = {
    "recursion": 0.35,
    "nested loops": 0.3,
    "conditionals": 0.15,
    "multiple pointers": 0.25,
    "graph traversal": 0.3,
    "dynamic programming": 0.4,
    "stateful logic": 0.2,
}


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _normalize_list(values: Optional[Iterable[Any]]) -> List[str]:
    if not values:
        return []
    return [normalize_text(item) for item in values if normalize_text(item)]


def _label_from_score(score: float) -> str:
    if score <= 35:
        return "Easy"
    if score <= 70:
        return "Medium"
    return "Hard"


def _confidence_from_score(score: float) -> str:
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def _base_expected_time_seconds(label: str) -> float:
    return {"easy": 120.0, "medium": 300.0, "hard": 600.0}.get(normalize_text(label), 300.0)


def _topic_complexity_multiplier(topic: str, tags: Optional[Iterable[Any]] = None) -> float:
    normalized_topic = normalize_text(topic)
    multiplier = TOPIC_COMPLEXITY.get(normalized_topic, 1.0)

    normalized_tags = _normalize_list(tags)
    for tag in normalized_tags:
        multiplier = max(multiplier, TOPIC_COMPLEXITY.get(tag, 1.0))

    return round(multiplier, 3)


def _code_complexity_multiplier(code_features: Optional[Iterable[Any]] = None) -> float:
    normalized_features = _normalize_list(code_features)
    if not normalized_features:
        return 1.0

    multiplier = 1.0
    for feature in normalized_features:
        multiplier += CODE_COMPLEXITY_WEIGHTS.get(feature, 0.05)
    return round(min(multiplier, 2.0), 3)


@dataclass
class QuestionMetrics:
    accuracy_rate: float
    avg_solve_time: float
    max_expected_time: float
    hint_usage_rate: float
    avg_attempts: float
    topic_complexity: float = 1.0
    code_complexity: float = 1.0
    confidence_trend: float = 50.0
    sample_size: int = 0
    topic: str = ""
    tags: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)
    code_features: List[str] = field(default_factory=list)


@dataclass
class DifficultyDecision:
    difficulty_score: float
    difficulty_label: str
    confidence_level: str
    expected_solve_time_seconds: float
    explanation: str
    components: Dict[str, float]


def expected_solve_time_seconds(
    difficulty_label: str,
    personal_speed_factor: float = 1.0,
    topic_multiplier: float = 1.0,
    code_multiplier: float = 1.0,
) -> float:
    base_time = _base_expected_time_seconds(difficulty_label)
    personal_speed_factor = clamp(_safe_float(personal_speed_factor, 1.0), 0.5, 2.5)
    topic_multiplier = clamp(_safe_float(topic_multiplier, 1.0), 0.7, 2.5)
    code_multiplier = clamp(_safe_float(code_multiplier, 1.0), 0.7, 2.5)
    expected_time = base_time * personal_speed_factor * topic_multiplier * code_multiplier
    return round(expected_time, 2)


def classify_time_confidence(time_taken_seconds: float, expected_time_seconds: float) -> str:
    time_taken_seconds = max(_safe_float(time_taken_seconds, 0.0), 0.0)
    expected_time_seconds = max(_safe_float(expected_time_seconds, 1.0), 1.0)

    if time_taken_seconds <= expected_time_seconds:
        return "high"
    if time_taken_seconds <= expected_time_seconds * 2:
        return "medium"
    return "low"


def calculate_difficulty_score(metrics: QuestionMetrics) -> float:
    accuracy_rate = clamp(_safe_float(metrics.accuracy_rate, 0.0), 0.0, 100.0)
    hint_usage_rate = clamp(_safe_float(metrics.hint_usage_rate, 0.0), 0.0, 100.0)
    avg_attempts = clamp(_safe_float(metrics.avg_attempts, 1.0), 0.0, 10.0)
    avg_solve_time = max(_safe_float(metrics.avg_solve_time, 0.0), 0.0)
    max_expected_time = max(_safe_float(metrics.max_expected_time, 1.0), 1.0)
    topic_complexity = clamp(_safe_float(metrics.topic_complexity, 1.0), 0.5, 2.5)
    code_complexity = clamp(_safe_float(metrics.code_complexity, 1.0), 0.5, 2.5)
    confidence_trend = clamp(_safe_float(metrics.confidence_trend, 50.0), 0.0, 100.0)

    accuracy_component = 100.0 - accuracy_rate
    time_ratio = avg_solve_time / max_expected_time
    time_score = clamp(time_ratio * 100.0, 0.0, 100.0)
    attempt_score = clamp((avg_attempts / 3.0) * 100.0, 0.0, 100.0)

    complexity_bonus = ((topic_complexity - 1.0) * 18.0) + ((code_complexity - 1.0) * 14.0)
    confidence_bonus = 0.3 * (100.0 - confidence_trend)

    difficulty_score = (
        0.4 * accuracy_component
        + 0.3 * time_score
        + 0.2 * hint_usage_rate
        + 0.1 * attempt_score
        + complexity_bonus
        + confidence_bonus
    )

    return round(clamp(difficulty_score, 0.0, 100.0), 2)


def classify_question(score: float) -> str:
    return _label_from_score(_safe_float(score, 0.0))


def classify_question_dynamic(metrics: QuestionMetrics, personal_speed_factor: float = 1.0) -> DifficultyDecision:
    topic_multiplier = metrics.topic_complexity or 1.0
    code_multiplier = metrics.code_complexity or 1.0
    expected_time = expected_solve_time_seconds(
        "medium",
        personal_speed_factor=personal_speed_factor,
        topic_multiplier=topic_multiplier,
        code_multiplier=code_multiplier,
    )

    score = calculate_difficulty_score(
        QuestionMetrics(
            accuracy_rate=metrics.accuracy_rate,
            avg_solve_time=metrics.avg_solve_time,
            max_expected_time=metrics.max_expected_time or expected_time,
            hint_usage_rate=metrics.hint_usage_rate,
            avg_attempts=metrics.avg_attempts,
            topic_complexity=topic_multiplier,
            code_complexity=code_multiplier,
            confidence_trend=metrics.confidence_trend,
            sample_size=metrics.sample_size,
            topic=metrics.topic,
            tags=list(metrics.tags),
            prerequisites=list(metrics.prerequisites),
            code_features=list(metrics.code_features),
        )
    )
    label = classify_question(score)
    confidence_level = classify_time_confidence(metrics.avg_solve_time, expected_time)

    explanation = (
        f"Classified as {label} because accuracy was {metrics.accuracy_rate:.1f}%, "
        f"average solve time was {metrics.avg_solve_time:.1f}s, hint usage was {metrics.hint_usage_rate:.1f}%, "
        f"and average attempts were {metrics.avg_attempts:.2f}."
    )

    components = {
        "accuracy_component": round(100.0 - clamp(_safe_float(metrics.accuracy_rate, 0.0), 0.0, 100.0), 2),
        "time_component": round(clamp((max(_safe_float(metrics.avg_solve_time, 0.0), 0.0) / max(_safe_float(metrics.max_expected_time, 1.0), 1.0)) * 100.0, 0.0, 100.0), 2),
        "hint_component": round(clamp(_safe_float(metrics.hint_usage_rate, 0.0), 0.0, 100.0), 2),
        "attempt_component": round(clamp((_safe_float(metrics.avg_attempts, 1.0) / 3.0) * 100.0, 0.0, 100.0), 2),
        "topic_complexity": round(topic_multiplier, 2),
        "code_complexity": round(code_multiplier, 2),
        "confidence_trend": round(clamp(_safe_float(metrics.confidence_trend, 50.0), 0.0, 100.0), 2),
    }

    return DifficultyDecision(
        difficulty_score=score,
        difficulty_label=label,
        confidence_level=confidence_level,
        expected_solve_time_seconds=round(expected_time, 2),
        explanation=explanation,
        components=components,
    )


class DifficultyClassifier:
    """Adaptive question difficulty model with explainable scoring."""

    def __init__(self, personal_speed_factor: float = 1.0):
        self.personal_speed_factor = clamp(_safe_float(personal_speed_factor, 1.0), 0.5, 2.5)

    def estimate_topic_complexity(self, topic: str, tags: Optional[Iterable[Any]] = None) -> float:
        return _topic_complexity_multiplier(topic, tags)

    def estimate_code_complexity(self, code_features: Optional[Iterable[Any]] = None) -> float:
        return _code_complexity_multiplier(code_features)

    def expected_time_for_question(self, difficulty_label: str, topic_complexity: float = 1.0, code_complexity: float = 1.0) -> float:
        return expected_solve_time_seconds(
            difficulty_label,
            personal_speed_factor=self.personal_speed_factor,
            topic_multiplier=topic_complexity,
            code_multiplier=code_complexity,
        )

    def classify(self, metrics: QuestionMetrics) -> DifficultyDecision:
        return classify_question_dynamic(metrics, personal_speed_factor=self.personal_speed_factor)

    def update_difficulty_label(self, current_label: str, recent_accuracy: float, recent_time_ratio: float, recent_hint_rate: float, recent_attempts: float) -> str:
        score = calculate_difficulty_score(
            QuestionMetrics(
                accuracy_rate=clamp(_safe_float(recent_accuracy, 50.0), 0.0, 100.0),
                avg_solve_time=max(_safe_float(recent_time_ratio, 1.0), 0.0),
                max_expected_time=1.0,
                hint_usage_rate=clamp(_safe_float(recent_hint_rate, 0.0), 0.0, 100.0),
                avg_attempts=max(_safe_float(recent_attempts, 1.0), 0.0),
            )
        )

        label = classify_question(score)
        if current_label in DIFFICULTY_LABELS:
            current_index = DIFFICULTY_LABELS.index(current_label)
            proposed_index = DIFFICULTY_LABELS.index(label)
            if proposed_index > current_index and recent_accuracy < 45:
                return current_label
            if proposed_index < current_index and recent_accuracy > 80 and recent_time_ratio < 0.8:
                return current_label
        return label

    def build_metrics_from_history(
        self,
        question: Dict[str, Any],
        history: Iterable[Dict[str, Any]],
        student_profile: Optional[Dict[str, Any]] = None,
    ) -> QuestionMetrics:
        attempts = [attempt for attempt in history if attempt.get("question_id") == question.get("id") or attempt.get("topic") == question.get("topic")]
        if not attempts:
            attempts = list(history)

        sample_size = len(attempts)
        if sample_size == 0:
            topic_complexity = self.estimate_topic_complexity(question.get("topic", ""), question.get("tags", []))
            code_complexity = self.estimate_code_complexity(question.get("code_features", []))
            return QuestionMetrics(
                accuracy_rate=50.0,
                avg_solve_time=self.expected_time_for_question(question.get("difficulty", "medium"), topic_complexity, code_complexity),
                max_expected_time=self.expected_time_for_question(question.get("difficulty", "medium"), topic_complexity, code_complexity),
                hint_usage_rate=0.0,
                avg_attempts=1.0,
                topic_complexity=topic_complexity,
                code_complexity=code_complexity,
                confidence_trend=50.0,
                sample_size=0,
                topic=str(question.get("topic", "")),
                tags=list(question.get("tags", [])),
                prerequisites=list(question.get("prerequisites", [])),
                code_features=list(question.get("code_features", [])),
            )

        correct_count = sum(1 for attempt in attempts if attempt.get("correct"))
        accuracy_rate = (correct_count / sample_size) * 100.0
        solve_times = [_safe_float(attempt.get("time_taken", 0.0), 0.0) for attempt in attempts]
        hint_usage_rate = (sum(1 for attempt in attempts if attempt.get("used_hint")) / sample_size) * 100.0

        attempts_per_item = []
        if any("attempts" in attempt for attempt in attempts):
            attempts_per_item = [_safe_float(attempt.get("attempts", 1.0), 1.0) for attempt in attempts]
        else:
            attempts_per_item = [1.0 + (0 if attempt.get("correct") else 1.0) for attempt in attempts]

        topic_complexity = self.estimate_topic_complexity(question.get("topic", ""), question.get("tags", []))
        code_complexity = self.estimate_code_complexity(question.get("code_features", []))
        confidence_values = [_safe_float(attempt.get("confidence_score", 50.0), 50.0) for attempt in attempts]
        confidence_trend = sum(confidence_values) / sample_size if confidence_values else 50.0
        expected_time = self.expected_time_for_question(question.get("difficulty", "medium"), topic_complexity, code_complexity)

        if student_profile and student_profile.get("average_speed_factor"):
            expected_time = self.expected_time_for_question(
                question.get("difficulty", "medium"),
                topic_complexity,
                code_complexity,
            ) * clamp(_safe_float(student_profile.get("average_speed_factor"), 1.0), 0.5, 2.5)

        return QuestionMetrics(
            accuracy_rate=round(accuracy_rate, 2),
            avg_solve_time=round(sum(solve_times) / sample_size, 2),
            max_expected_time=round(expected_time, 2),
            hint_usage_rate=round(hint_usage_rate, 2),
            avg_attempts=round(sum(attempts_per_item) / sample_size, 2),
            topic_complexity=round(topic_complexity, 2),
            code_complexity=round(code_complexity, 2),
            confidence_trend=round(confidence_trend, 2),
            sample_size=sample_size,
            topic=str(question.get("topic", "")),
            tags=list(question.get("tags", [])),
            prerequisites=list(question.get("prerequisites", [])),
            code_features=list(question.get("code_features", [])),
        )

    def explain(self, metrics: QuestionMetrics, decision: DifficultyDecision) -> Dict[str, Any]:
        return {
            "difficulty_score": decision.difficulty_score,
            "difficulty_label": decision.difficulty_label,
            "confidence_level": decision.confidence_level,
            "expected_solve_time_seconds": decision.expected_solve_time_seconds,
            "explanation": decision.explanation,
            "components": decision.components,
            "topic": metrics.topic,
            "sample_size": metrics.sample_size,
        }


def evaluate_question(metrics: QuestionMetrics) -> Dict[str, Any]:
    decision = classify_question_dynamic(metrics)
    return {
        "difficulty_score": decision.difficulty_score,
        "difficulty_label": decision.difficulty_label,
        "confidence_level": decision.confidence_level,
        "expected_solve_time_seconds": decision.expected_solve_time_seconds,
        "explanation": decision.explanation,
        "components": decision.components,
    }
