from __future__ import annotations

from engine.mastery import detect_weak_topics


def detect_weak_topic_list(mastery_state, threshold=50, min_attempts=2):
    return detect_weak_topics(mastery_state, threshold=threshold, min_attempts=min_attempts)