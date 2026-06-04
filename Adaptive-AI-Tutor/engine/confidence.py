from __future__ import annotations

from utils import clamp


EXPECTED_TIME_BY_DIFFICULTY = {
    "easy": 25,
    "medium": 45,
    "hard": 70,
}


def _confidence_level(score):
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def estimate_confidence_score(correct, time_taken, used_hint, difficulty="medium"):
    expected_time = EXPECTED_TIME_BY_DIFFICULTY.get(str(difficulty).lower(), 45)
    time_taken = max(float(time_taken), 0.1)

    score = 50.0

    if correct:
        score += 24
    else:
        score -= 24

    if time_taken <= expected_time * 0.7:
        score += 12
    elif time_taken <= expected_time * 1.1:
        score += 6
    elif time_taken <= expected_time * 1.4:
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
        "expected_time": expected_time,
    }


def estimate_confidence(correct, time_taken, used_hint, difficulty="medium"):
    return estimate_confidence_score(correct, time_taken, used_hint, difficulty)["level"]


class ConfidenceEstimator:
    def estimate(self, correct, time_taken, used_hint, difficulty="medium"):
        return estimate_confidence_score(correct, time_taken, used_hint, difficulty)
