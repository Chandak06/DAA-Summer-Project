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
    "question": "",
    "answer": "",
    "hint": "",
    "explanation": "",
    "tags": [],
    "prerequisites": [],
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
    normalized["question"] = str(normalized.get("question") or "").strip()
    normalized["answer"] = str(normalized.get("answer") or "").strip()
    normalized["hint"] = str(normalized.get("hint") or "").strip()
    normalized["explanation"] = str(normalized.get("explanation") or "").strip()
    normalized["tags"] = [str(tag).strip() for tag in to_list(normalized.get("tags")) if str(tag).strip()]
    normalized["prerequisites"] = [
        str(item).strip() for item in to_list(normalized.get("prerequisites")) if str(item).strip()
    ]
    return normalized


def _load_json_file(path):
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if isinstance(data, dict):
        if "questions" in data and isinstance(data["questions"], list):
            return data["questions"]
        return [data]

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