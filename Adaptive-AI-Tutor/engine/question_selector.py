from __future__ import annotations

import random

from knowledge_graph import relationship_score
from utils import normalize_text
from engine.difficulty_classifier import (
    QuestionMetrics,
    evaluate_question
)

DIFFICULTY_ORDER = ["easy", "medium", "hard"]

def _difficulty_index(difficulty):
    try:
        return DIFFICULTY_ORDER.index(str(difficulty).lower())
    except ValueError:
        return 0


def _topic_key(question):
    return normalize_text(question.get("topic", ""))


def _subtopic_key(question):
    return normalize_text(question.get("subtopic", ""))


def _difficulty_distance(left, right):
    try:
        return abs(_difficulty_index(left) - _difficulty_index(right))
    except ValueError:
        return 0


def _question_matches_subject(question, subject_filter):
    if not subject_filter:
        return True
    return normalize_text(question.get("subject", "")) == normalize_text(subject_filter)


def _question_matches_reinforcement(question, reinforcement_topic, reinforcement_subtopic):
    if reinforcement_subtopic and _subtopic_key(question) == normalize_text(reinforcement_subtopic):
        return True
    if reinforcement_topic and _topic_key(question) == normalize_text(reinforcement_topic):
        return True
    return False


def _weak_topic_keys(weak_topics):
    topic_keys = set()
    scoped_keys = set()

    for item in weak_topics or []:
        if isinstance(item, dict):
            subject = normalize_text(item.get("subject", ""))
            topic = normalize_text(item.get("topic", ""))
            if subject and topic:
                scoped_keys.add(f"{subject}::{topic}")
            if topic:
                topic_keys.add(topic)
            subtopic = normalize_text(item.get("subtopic", ""))
            if subtopic:
                topic_keys.add(subtopic)
        else:
            token = normalize_text(item)
            if token:
                topic_keys.add(token)

    return topic_keys, scoped_keys


def _sort_candidates(candidates, target_difficulty, subject_filter, reinforcement_topic, reinforcement_subtopic, reference_question, used_ids, knowledge_graph=None):
    scored_candidates = []
    reference_topic = _topic_key(reference_question or {})
    reference_subtopic = _subtopic_key(reference_question or {})

    for question in candidates:
        score = 0.0
        question_difficulty = normalize_text(question.get("difficulty", ""))

        if question_difficulty == normalize_text(target_difficulty):
            score += 40
        else:
            score += max(0, 20 - 10 * _difficulty_distance(question.get("difficulty", "easy"), target_difficulty))

        if subject_filter and normalize_text(question.get("subject", "")) == normalize_text(subject_filter):
            score += 15

        if _question_matches_reinforcement(question, reinforcement_topic, reinforcement_subtopic):
            score += 30

        if reference_topic and _topic_key(question) == reference_topic:
            score += 15

        if reference_subtopic and _subtopic_key(question) == reference_subtopic:
            score += 10

        if knowledge_graph:
            score += relationship_score(question, reference_question or {}, knowledge_graph)

        difficulty_metrics = question.get("difficulty_metrics") or question.get("analytics")
        if isinstance(difficulty_metrics, dict):
            dynamic_metrics = QuestionMetrics(
                accuracy_rate=float(difficulty_metrics.get("accuracy_rate", 50.0)) * 100 if difficulty_metrics.get("accuracy_rate", 1) <= 1 else float(difficulty_metrics.get("accuracy_rate", 50.0)),
                avg_solve_time=float(difficulty_metrics.get("avg_solve_time_seconds", difficulty_metrics.get("avg_solve_time", 0.0))),
                max_expected_time=float(difficulty_metrics.get("expected_solve_time_seconds", difficulty_metrics.get("max_expected_time", 300.0))),
                hint_usage_rate=float(difficulty_metrics.get("hint_usage_rate", 0.0)) * 100 if difficulty_metrics.get("hint_usage_rate", 1) <= 1 else float(difficulty_metrics.get("hint_usage_rate", 0.0)),
                avg_attempts=float(difficulty_metrics.get("avg_attempts", 1.0)),
                topic_complexity=float(difficulty_metrics.get("topic_complexity", 1.0)),
                code_complexity=float(difficulty_metrics.get("code_complexity", 1.0)),
                confidence_trend=float(difficulty_metrics.get("confidence_trend", 50.0)),
                sample_size=int(difficulty_metrics.get("sample_size", 0)),
                topic=str(question.get("topic", "")),
                tags=list(question.get("tags", [])),    
                prerequisites=list(question.get("prerequisites", [])),
                code_features=list(difficulty_metrics.get("code_features", question.get("code_features", []))),
            )
            evaluated = evaluate_question(dynamic_metrics)
            if evaluated["difficulty_label"] == "Hard":
                score += 10
            elif evaluated["difficulty_label"] == "Easy":
                score -= 4
            score += max(0, 8 - abs(evaluated["difficulty_score"] - 50) / 10)

        if question.get("id") not in used_ids:
            score += 8

        score += random.uniform(0, 4)
        scored_candidates.append((score, question))

    scored_candidates.sort(key=lambda item: item[0], reverse=True)
    return scored_candidates


def select_next_question(
    questions,
    difficulty="easy",
    subject=None,
    weak_topics=None,
    used_ids=None,
    reference_question=None,
    allow_repeats=False,
    reinforcement_topic=None,
    reinforcement_subtopic=None,
    knowledge_graph=None,
):
    weak_topics, weak_scoped_topics = _weak_topic_keys(weak_topics)
    used_ids = set(used_ids or [])
    subject_filter = subject

    candidates = []
    for question in questions:
        if not allow_repeats and question.get("id") in used_ids:
            continue
        if not _question_matches_subject(question, subject_filter):
            continue
        candidates.append(question)

    if not candidates:
        candidates = [question for question in questions if allow_repeats or question.get("id") not in used_ids]

    if not candidates:
        return None

    if reinforcement_topic or reinforcement_subtopic:
        reinforced_candidates = [
            question
            for question in candidates
            if _question_matches_reinforcement(question, reinforcement_topic, reinforcement_subtopic)
        ]
        if reinforced_candidates:
            candidates = reinforced_candidates

    if weak_topics:
        weak_candidates = [
            question
            for question in candidates
            if _topic_key(question) in weak_topics
            or _subtopic_key(question) in weak_topics
            or f"{normalize_text(question.get('subject', ''))}::{_topic_key(question)}" in weak_scoped_topics
        ]
        if weak_candidates:
            candidates = weak_candidates

    scored_candidates = _sort_candidates(
        candidates,
        difficulty,
        subject_filter,
        reinforcement_topic,
        reinforcement_subtopic,
        reference_question,
        used_ids,
        knowledge_graph=knowledge_graph,
    )
    return scored_candidates[0][1] if scored_candidates else None


def get_question(questions, difficulty):
    return select_next_question(questions, difficulty=difficulty)


class QuestionSelector:
    def select(self, questions, state, reference_question=None, weak_topics=None, knowledge_graph=None):
        return select_next_question(
            questions,
            difficulty=state.current_difficulty,
            subject=state.subject_filter,
            weak_topics=weak_topics,
            used_ids=state.used_question_ids,
            reference_question=reference_question,
            reinforcement_topic=state.reinforcement_topic,
            reinforcement_subtopic=state.reinforcement_subtopic,
            knowledge_graph=knowledge_graph,
        )
