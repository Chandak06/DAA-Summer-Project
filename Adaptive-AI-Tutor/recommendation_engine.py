from __future__ import annotations

from collections import Counter

from knowledge_graph import prerequisite_chain
from utils import clamp, normalize_text


def _topic_key(question):
    return "::".join(
        filter(
            None,
            [
                normalize_text(question.get("subject", "")),
                normalize_text(question.get("topic", "")),
                normalize_text(question.get("subtopic", "")),
            ],
        )
    )


def _most_common_topic(history):
    counter = Counter()
    for attempt in history or []:
        counter[(attempt.get("subject", "General"), attempt.get("topic", "General"))] += 1
    return counter.most_common(1)[0][0] if counter else None


def build_recommendation(question, mastery_update, profile, weak_topics=None, graph=None, decision=None, history=None):
    decision = decision or {}
    mastery_score = float(mastery_update.get("mastery_score", 50))
    confidence = float(profile.confidence_calibration if profile else 50)
    learning_speed = float(profile.learning_speed if profile else 50)
    weak_topics = weak_topics or []

    action = "continue"
    priority = "medium"
    reason = []
    next_topic = question.get("topic", "General")
    recommended_difficulty = decision.get("next_difficulty", question.get("difficulty", "easy"))

    if not decision.get("mode"):
        if mastery_score < 40:
            decision_mode = "bridge_prerequisite"
        elif mastery_score >= 80:
            decision_mode = "challenge"
        else:
            decision_mode = "practice"
    else:
        decision_mode = decision["mode"]

    if not profile or profile.total_attempts < 3:
        action = "diagnostic_practice"
        priority = "high"
        reason.append("building early baseline")
    elif not decision.get("correct", True) and confidence >= 60:
        action = "conceptual_hint"
        priority = "high"
        reason.append("overconfidence detected")
    elif mastery_score < 40:
        action = "bridge_prerequisite"
        priority = "high"
        reason.append("mastery below threshold")
    elif weak_topics:
        first_weak = weak_topics[0]
        if isinstance(first_weak, dict):
            next_topic = first_weak.get("topic", next_topic)
        action = "reinforce_weak_topic"
        priority = "high"
        reason.append("weak topic detected")
    elif learning_speed >= 70 and mastery_score >= 60:
        action = "advance_difficulty"
        priority = "medium"
        reason.append("good pace and mastery")
    elif learning_speed < 40:
        action = "slower_reinforcement"
        priority = "medium"
        reason.append("slow learning pace")
    else:
        action = "continue_practice"
        reason.append("steady progression")

    if graph:
        chain = prerequisite_chain(graph, _topic_key(question))
        if chain:
            reason.append(f"prerequisite chain length {len(chain)}")
            if action == "bridge_prerequisite":
                next_topic = chain[0].split("::")[-1].title()

    if history:
        common = _most_common_topic(history)
        if common and action == "continue_practice":
            next_topic = common[1]

    return {
        "action": action,
        "priority": priority,
        "recommended_topic": next_topic,
        "recommended_difficulty": recommended_difficulty,
        "decision_mode": decision_mode,
        "reason": reason,
        "confidence_alignment": round(clamp(confidence, 0, 100), 2),
        "learning_speed": round(clamp(learning_speed, 0, 100), 2),
        "mastery_focus": round(clamp(mastery_score, 0, 100), 2),
    }