from __future__ import annotations

import json
from typing import Dict, List, Optional

from .ollama_client import ask_llm


QUESTION_LEVEL_GUIDES = {
    "recognition": "Ask an MCQ or true/false question.",
    "understanding": "Ask a short answer question.",
    "application": "Ask a scenario-based question.",
    "debugging": "Ask a code analysis or bug-finding question.",
}


def _build_prompt(topic: str, level: str, difficulty: str, prerequisites: Optional[List[str]] = None) -> str:
    prerequisites = prerequisites or []
    guide = QUESTION_LEVEL_GUIDES.get(level.lower(), QUESTION_LEVEL_GUIDES["understanding"])
    prerequisite_text = ", ".join(prerequisites) if prerequisites else "basic prerequisite concepts"

    return f"""
You are a programming education tutor.

Topic: {topic}
Difficulty: {difficulty}
Question level: {level}

Create ONE question only.
{guide}

Rules:
1. Keep the question clear and exam-friendly.
2. Make it suitable for a semester project demo.
3. Respect the topic hierarchy and prerequisite concepts.
4. Use {prerequisite_text} as context.
5. Return a JSON object with keys: question, answer, hint, explanation, option_a, option_b, option_c, option_d, correct_option, level, difficulty, topic.
6. If the level is recognition, include MCQ or true-false options.
7. If the level is understanding, application, or debugging, generate a short-answer style question.
"""


def _fallback_question(topic: str, level: str, difficulty: str = "medium") -> Dict[str, str]:
    return {
        "topic": topic,
        "level": level,
        "difficulty": difficulty,
        "question": f"Explain the key idea behind {topic}.",
        "answer": f"Core concept of {topic}",
        "hint": f"Think about how {topic.lower()} is used in practice.",
        "explanation": f"{topic} is taught by moving from basic recall to deeper application.",
        "option_a": "",
        "option_b": "",
        "option_c": "",
        "option_d": "",
        "correct_option": "",
    }


    def _parse_generated_question(response_text: str, topic: str, level: str, difficulty: str) -> Dict[str, str]:
        cleaned = response_text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            cleaned = cleaned.replace("json\n", "", 1)

        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                parsed.setdefault("topic", topic)
                parsed.setdefault("level", level)
                parsed.setdefault("difficulty", difficulty)
                parsed.setdefault("question", "")
                parsed.setdefault("answer", "")
                parsed.setdefault("hint", "")
                parsed.setdefault("explanation", "")
                return parsed
        except json.JSONDecodeError:
            pass

        return {
            "topic": topic,
            "level": level,
            "difficulty": difficulty,
            "raw_response": response_text,
        }


def generate_question(topic: str, level: str = "understanding", difficulty: str = "medium", prerequisites: Optional[List[str]] = None) -> Dict[str, str]:
    prompt = _build_prompt(topic, level, difficulty, prerequisites)

    try:
        response = ask_llm(prompt)
        parsed = _parse_generated_question(response, topic, level, difficulty)
        if "question" in parsed and parsed.get("question"):
            return parsed
        return _fallback_question(topic, level, difficulty)
    except Exception:
        return _fallback_question(topic, level, difficulty)


def generate_question_pack(topic: str, difficulty: str = "medium") -> List[Dict[str, str]]:
    return [
        generate_question(topic, "recognition", difficulty),
        generate_question(topic, "understanding", difficulty),
        generate_question(topic, "application", difficulty),
        generate_question(topic, "debugging", difficulty),
    ]