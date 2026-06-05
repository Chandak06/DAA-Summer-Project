from __future__ import annotations

from collections import Counter

from engine.mastery import detect_weak_topics


def _safe_mean(values):
    values = [float(value) for value in values if value is not None]
    return round(sum(values) / len(values), 2) if values else 0.0


def _difficulty_distribution(history):
    counter = Counter()
    for attempt in history:
        counter[attempt.get("difficulty", "easy")] += 1
    return dict(counter)


def _window_accuracy(history, window=5):
    if not history:
        return 0.0

    recent = history[-window:]
    correct = sum(1 for attempt in recent if attempt.get("correct"))
    return round((correct / len(recent)) * 100, 2)


def _confidence_calibration(history):
    if not history:
        return 0.0

    gaps = []
    for attempt in history:
        confidence_score = float(attempt.get("confidence_score", 50))
        target = 100.0 if attempt.get("correct") else 0.0
        gaps.append(abs(confidence_score - target))
    return round(max(0.0, 100.0 - (sum(gaps) / len(gaps))), 2)


def _learning_velocity(history):
    if len(history) < 2:
        return 0.0

    half = max(len(history) // 2, 1)
    older = history[:-half]
    recent = history[-half:]
    older_accuracy = _window_accuracy(older, window=len(older)) if older else 0.0
    recent_accuracy = _window_accuracy(recent, window=len(recent)) if recent else 0.0
    return round(recent_accuracy - older_accuracy, 2)


def build_progress_report(history, mastery_state, profile=None):
    total_attempts = len(history)
    correct_attempts = sum(1 for attempt in history if attempt.get("correct"))
    total_time = sum(float(attempt.get("time_taken", 0)) for attempt in history)
    total_confidence = sum(float(attempt.get("confidence_score", 0)) for attempt in history)

    subject_counter = Counter()
    for attempt in history:
        subject_counter[attempt.get("subject", "General")] += 1

    average_accuracy = round((correct_attempts / total_attempts) * 100, 2) if total_attempts else 0.0
    average_time = round(total_time / total_attempts, 2) if total_attempts else 0.0
    average_confidence = round(total_confidence / total_attempts, 2) if total_attempts else 0.0

    return {
        "total_attempts": total_attempts,
        "correct_attempts": correct_attempts,
        "accuracy": average_accuracy,
        "average_time": average_time,
        "average_confidence": average_confidence,
        "subject_distribution": dict(subject_counter),
        "weak_topics": detect_weak_topics(mastery_state),
        "difficulty_distribution": _difficulty_distribution(history),
        "recent_accuracy": _window_accuracy(history),
        "learning_velocity": _learning_velocity(history),
        "confidence_calibration": _confidence_calibration(history),
        "average_time_for_attempts": _safe_mean([attempt.get("time_taken") for attempt in history]),
        "profile": profile.summary() if profile else None,
    }