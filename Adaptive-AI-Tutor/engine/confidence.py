from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from utils import clamp


EXPECTED_TIME_BY_DIFFICULTY_SECONDS = {
    "easy": 120.0,
    "medium": 300.0,
    "hard": 600.0,
}


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _difficulty_expected_seconds(difficulty: str) -> float:
    return EXPECTED_TIME_BY_DIFFICULTY_SECONDS.get(str(difficulty).lower(), 300.0)


def _confidence_level(score: float) -> str:
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def _personalization_factor(student_speed_factor: Optional[float] = None, history_factor: Optional[float] = None) -> float:
    factors = [factor for factor in (_safe_float(student_speed_factor, 1.0), _safe_float(history_factor, 1.0)) if factor > 0]
    if not factors:
        return 1.0
    return clamp(sum(factors) / len(factors), 0.5, 2.5)


def estimate_confidence_level_from_time(time_taken: float, expected_time: float) -> str:
    time_taken = max(_safe_float(time_taken, 0.0), 0.0)
    expected_time = max(_safe_float(expected_time, 1.0), 1.0)
    if time_taken <= expected_time:
        return "high"
    if time_taken <= expected_time * 2:
        return "medium"
    return "low"


def estimate_confidence_score(
    correct,
    time_taken,
    used_hint,
    difficulty="medium",
    expected_time: Optional[float] = None,
    student_speed_factor: Optional[float] = None,
    history_factor: Optional[float] = None,
):
    base_expected = _difficulty_expected_seconds(difficulty)
    personalization = _personalization_factor(student_speed_factor, history_factor)
    resolved_expected_time = (
        _safe_float(expected_time, base_expected * personalization)
        if expected_time is not None
        else base_expected * personalization
    )
    time_taken = max(_safe_float(time_taken, 0.0), 0.1)

    score = 50.0

    if correct:
        score += 24
    else:
        score -= 24

    if time_taken <= resolved_expected_time * 0.7:
        score += 12
    elif time_taken <= resolved_expected_time * 1.1:
        score += 6
    elif time_taken <= resolved_expected_time * 1.4:
        score -= 2
    else:
        score -= 10

    if used_hint:
        score -= 14
    elif correct:
        score += 4

    if not correct and used_hint:
        score -= 4

    score = clamp(score, 0, 100)

    return {
        "score": round(score, 2),
        "level": _confidence_level(score),
        "expected_time": round(resolved_expected_time, 2),
        "personalization_factor": round(personalization, 2),
        "time_alignment": estimate_confidence_level_from_time(time_taken, resolved_expected_time),
    }


def estimate_confidence(correct, time_taken, used_hint, difficulty="medium", expected_time: Optional[float] = None):
    return estimate_confidence_score(
        correct,
        time_taken,
        used_hint,
        difficulty,
        expected_time=expected_time,
    )["level"]


@dataclass
class ConfidenceProfile:
    expected_time_seconds: float = 300.0
    speed_factor: float = 1.0
    history_factor: float = 1.0

    def estimate(self, correct, time_taken, used_hint, difficulty="medium") -> Dict[str, Any]:
        return estimate_confidence_score(
            correct,
            time_taken,
            used_hint,
            difficulty,
            expected_time=self.expected_time_seconds,
            student_speed_factor=self.speed_factor,
            history_factor=self.history_factor,
        )


class ConfidenceEstimator:
    def __init__(self, speed_factor: float = 1.0):
        self.speed_factor = clamp(_safe_float(speed_factor, 1.0), 0.5, 2.5)

    def estimate(self, correct, time_taken, used_hint, difficulty="medium", expected_time: Optional[float] = None):
        return estimate_confidence_score(
            correct,
            time_taken,
            used_hint,
            difficulty,
            expected_time=expected_time,
            student_speed_factor=self.speed_factor,
        )

    def classify_by_time(self, time_taken, difficulty="medium", personal_expected_time: Optional[float] = None) -> str:
        expected_time = (
            personal_expected_time
            if personal_expected_time is not None
            else _difficulty_expected_seconds(difficulty) * self.speed_factor
        )
        return estimate_confidence_level_from_time(time_taken, expected_time)
