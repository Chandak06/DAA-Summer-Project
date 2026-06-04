from __future__ import annotations

from collections import Counter

from engine.mastery import detect_weak_topics


def build_progress_report(history, mastery_state):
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
    }