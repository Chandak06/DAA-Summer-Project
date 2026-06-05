from __future__ import annotations

import json
import re
from pathlib import Path


DEFAULT_QUESTION = {
    "id": None,
    "subject": "General",
    "topic": "General",
    "subtopic": "",
    "difficulty": "easy",
    "question_type": "concept",
    "learning_objective": "",
    "expected_time": None,
    "question": "",
    "answer": "",
    "hint": "",
    "explanation": "",
    "misconceptions": [],
    "difficulty_reason": "",
    "tags": [],
    "prerequisites": [],
    "answer_keywords": [],
    "source": "",
}


def clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def normalize_text(value):
    text = str(value or "").lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def tokenize_text(value):
    return [token for token in normalize_text(value).split() if len(token) > 2]


def to_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def normalize_question(question):
    normalized = dict(DEFAULT_QUESTION)
    normalized.update(question or {})
    normalized["subject"] = str(normalized.get("subject") or "General").strip()
    normalized["topic"] = str(normalized.get("topic") or "General").strip()
    normalized["subtopic"] = str(normalized.get("subtopic") or "").strip()
    normalized["difficulty"] = str(normalized.get("difficulty") or "easy").lower().strip()
    normalized["question_type"] = str(normalized.get("question_type") or "concept").lower().strip()
    normalized["learning_objective"] = str(normalized.get("learning_objective") or "").strip()
    normalized["expected_time"] = normalized.get("expected_time")
    normalized["question"] = str(normalized.get("question") or "").strip()
    normalized["answer"] = str(normalized.get("answer") or "").strip()
    normalized["hint"] = str(normalized.get("hint") or "").strip()
    normalized["explanation"] = str(normalized.get("explanation") or "").strip()
    normalized["difficulty_reason"] = str(normalized.get("difficulty_reason") or "").strip()
    normalized["misconceptions"] = [
        str(item).strip() for item in to_list(normalized.get("misconceptions")) if str(item).strip()
    ]
    normalized["tags"] = [str(tag).strip() for tag in to_list(normalized.get("tags")) if str(tag).strip()]
    normalized["prerequisites"] = [
        str(item).strip() for item in to_list(normalized.get("prerequisites")) if str(item).strip()
    ]
    normalized["answer_keywords"] = [
        str(item).strip() for item in to_list(normalized.get("answer_keywords")) if str(item).strip()
    ]
    normalized["source"] = str(normalized.get("source") or "").strip()
    return normalized


def question_signature(question):
    normalized = normalize_question(question)
    return "::".join(
        [
            normalize_text(normalized.get("subject", "General")),
            normalize_text(normalized.get("topic", "General")),
            normalize_text(normalized.get("subtopic", "")),
            normalize_text(normalized.get("difficulty", "easy")),
            normalize_text(normalized.get("question", "")),
        ]
    )


def estimate_expected_time(question):
    normalized = normalize_question(question)
    expected_time = normalized.get("expected_time")
    if isinstance(expected_time, (int, float)) and expected_time > 0:
        return float(expected_time)

    difficulty = normalized.get("difficulty", "easy")
    base_time = {"easy": 25.0, "medium": 45.0, "hard": 70.0}.get(difficulty, 40.0)
    if normalized.get("question_type") == "definition":
        base_time *= 0.85
    elif normalized.get("question_type") == "scenario":
        base_time *= 1.1
    return round(base_time, 2)


def extract_answer_keywords(question):
    normalized = normalize_question(question)
    keywords = list(normalized.get("answer_keywords") or [])
    if keywords:
        return sorted({normalize_text(keyword) for keyword in keywords if normalize_text(keyword)})

    return sorted({token for token in tokenize_text(normalized.get("answer", "")) if len(token) > 2})


def _load_json_file(path):
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if isinstance(data, dict):
        if "questions" in data and isinstance(data["questions"], list):
            return data["questions"]
        if "question" in data:
            return [data]
        return []

    if isinstance(data, list):
        return data

    return []


def load_questions(data_dir="data", legacy_file="questions.json"):
    workspace_root = Path(__file__).resolve().parent
    questions = []

    data_path = workspace_root / data_dir
    if data_path.exists():
        for json_file in sorted(data_path.glob("*.json")):
            questions.extend(_load_json_file(json_file))

    if not questions:
        legacy_path = workspace_root / legacy_file
        if legacy_path.exists():
            questions.extend(_load_json_file(legacy_path))

    return [normalize_question(question) for question in questions if isinstance(question, dict)]


def load_topic_hierarchy(file_name="data/topic_hierarchy.json"):
    workspace_root = Path(__file__).resolve().parent
    hierarchy_path = workspace_root / file_name
    if not hierarchy_path.exists():
        return {}

    with hierarchy_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    return data if isinstance(data, dict) else {}


def build_topic_catalog(questions):
    catalog = {
        "subjects": {},
        "topics": {},
        "subtopics": {},
    }

    for question in questions:
        subject = str(question.get("subject", "General")).strip()
        topic = str(question.get("topic", "General")).strip()
        subtopic = str(question.get("subtopic", "")).strip()

        catalog["subjects"].setdefault(subject, []).append(question)
        catalog["topics"].setdefault(f"{subject}::{topic}", []).append(question)
        if subtopic:
            catalog["subtopics"].setdefault(f"{subject}::{topic}::{subtopic}", []).append(question)

    return catalog


def evaluate_keyword_answer(question, user_answer):
    expected_answer = normalize_text(question.get("answer", ""))
    user_answer_normalized = normalize_text(user_answer)

    expected_tokens = tokenize_text(expected_answer)
    user_tokens = tokenize_text(user_answer_normalized)

    if not expected_tokens:
        return {
            "correct": False,
            "match_ratio": 0.0,
            "matched_keywords": [],
        }

    matched_keywords = sorted(set(expected_tokens).intersection(user_tokens))
    match_ratio = len(matched_keywords) / len(set(expected_tokens))
    contains_answer_phrase = expected_answer and expected_answer in user_answer_normalized

    correct = contains_answer_phrase or match_ratio >= 0.5 or (match_ratio >= 0.33 and len(matched_keywords) >= 2)

    return {
        "correct": correct,
        "match_ratio": round(match_ratio, 2),
        "matched_keywords": matched_keywords,
    }