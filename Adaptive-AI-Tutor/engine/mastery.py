from __future__ import annotations

from collections import defaultdict

from utils import clamp, normalize_text


def create_mastery_state():
    return {
        "subjects": defaultdict(_new_entry),
        "topics": defaultdict(_new_entry),
        "subtopics": defaultdict(_new_entry),
    }


def _new_entry():
    return {
        "attempts": 0,
        "correct": 0,
        "hint_uses": 0,
        "total_time": 0.0,
        "total_confidence": 0.0,
        "mastery": 50.0,
    }


def _build_key(question, scope):
    subject = str(question.get("subject", "General")).strip()
    topic = str(question.get("topic", "General")).strip()
    subtopic = str(question.get("subtopic", "")).strip()

    if scope == "subject":
        return normalize_text(subject)
    if scope == "topic":
        return f"{normalize_text(subject)}::{normalize_text(topic)}"
    return f"{normalize_text(subject)}::{normalize_text(topic)}::{normalize_text(subtopic)}"


def _performance_delta(correct, confidence_level, time_taken, used_hint, difficulty):
    delta = {
        (True, "high"): 3,
        (True, "medium"): 2,
        (True, "low"): 1,
        (False, "high"): -2,
        (False, "medium"): -3,
        (False, "low"): -4,
    }.get((bool(correct), str(confidence_level).lower()), -2)

    expected_time = {
        "easy": 20,
        "medium": 40,
        "hard": 60,
    }.get(str(difficulty).lower(), 40)

    if correct and time_taken <= expected_time * 0.75:
        delta += 1
    elif not correct and time_taken > expected_time * 1.4:
        delta -= 1

    if used_hint:
        delta -= 1

    return delta


def _performance_score(question, correct, confidence_score, time_taken, used_hint):
    difficulty = str(question.get("difficulty", "easy")).lower()
    expected_time = {
        "easy": 20,
        "medium": 40,
        "hard": 60,
    }.get(difficulty, 40)

    score = 35.0
    if correct:
        score += 40
    else:
        score -= 20

    score += (float(confidence_score) - 50) * 0.3

    if time_taken <= expected_time:
        score += 10
    elif time_taken > expected_time * 1.5:
        score -= 10

    if used_hint:
        score -= 12

    return clamp(score, 0, 100)


def _update_entry(entry, question, correct, confidence_score, time_taken, used_hint):
    performance = _performance_score(question, correct, confidence_score, time_taken, used_hint)
    entry["attempts"] += 1
    entry["correct"] += int(bool(correct))
    entry["hint_uses"] += int(bool(used_hint))
    entry["total_time"] += float(time_taken)
    entry["total_confidence"] += float(confidence_score)
    entry["mastery"] = round((0.7 * entry["mastery"]) + (0.3 * performance), 2)


def update_mastery(mastery_state, question, correct, confidence_score, time_taken, used_hint=False, confidence_level=None):
    subject_key = _build_key(question, "subject")
    topic_key = _build_key(question, "topic")
    subtopic_key = _build_key(question, "subtopic")

    _update_entry(mastery_state["subjects"][subject_key], question, correct, confidence_score, time_taken, used_hint)
    _update_entry(mastery_state["topics"][topic_key], question, correct, confidence_score, time_taken, used_hint)
    _update_entry(mastery_state["subtopics"][subtopic_key], question, correct, confidence_score, time_taken, used_hint)


def get_mastery_score(mastery_state, question):
    topic_key = _build_key(question, "topic")
    subject_key = _build_key(question, "subject")

    if topic_key in mastery_state["topics"]:
        return mastery_state["topics"][topic_key]["mastery"]

    if subject_key in mastery_state["subjects"]:
        return mastery_state["subjects"][subject_key]["mastery"]

    return 50.0


def classify_mastery_level(score):
    score = float(score)
    if score < 40:
        return "Beginner"
    if score < 75:
        return "Intermediate"
    return "Advanced"


def detect_weak_topics(mastery_state, threshold=50, min_attempts=2):
    weak_topics = []

    for key, entry in mastery_state["topics"].items():
        if entry["attempts"] >= min_attempts and entry["mastery"] < threshold:
            subject, topic = key.split("::", 1) if "::" in key else (key, "")
            weak_topics.append(
                {
                    "subject": subject,
                    "topic": topic,
                    "mastery": entry["mastery"],
                    "attempts": entry["attempts"],
                }
            )

    weak_topics.sort(key=lambda item: item["mastery"])
    return weak_topics


def mastery_snapshot(mastery_state):
    return {
        "subjects": {key: dict(value) for key, value in mastery_state["subjects"].items()},
        "topics": {key: dict(value) for key, value in mastery_state["topics"].items()},
        "subtopics": {key: dict(value) for key, value in mastery_state["subtopics"].items()},
    }


class MasteryTracker:
    def __init__(self):
        self.mastery_state = create_mastery_state()
        self.overall_score = 50.0

    def update(self, question, correct, confidence_score, confidence_level, time_taken, used_hint=False):
        update_mastery(
            self.mastery_state,
            question,
            correct,
            confidence_score,
            time_taken,
            used_hint,
            confidence_level,
        )

        self.overall_score = clamp(
            self.overall_score + _performance_delta(correct, confidence_level, time_taken, used_hint, question.get("difficulty", "easy")),
            0,
            100,
        )

        return {
            "mastery_score": round(self.overall_score, 2),
            "mastery_level": classify_mastery_level(self.overall_score),
            "topic_mastery": round(get_mastery_score(self.mastery_state, question), 2),
        }
