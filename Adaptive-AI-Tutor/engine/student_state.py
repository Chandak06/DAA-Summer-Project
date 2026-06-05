from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Set


@dataclass
class StudentState:
    mastery_score: float = 50.0
    current_difficulty: str = "easy"
    correct_streak: int = 0
    wrong_streak: int = 0
    subject_filter: Optional[str] = None
    reinforcement_topic: Optional[str] = None
    reinforcement_subtopic: Optional[str] = None
    last_question_id: Optional[int] = None
    used_question_ids: Set[int] = field(default_factory=set)

    def register_attempt(self, question, correct, next_difficulty, mode):
        if correct:
            self.correct_streak += 1
            self.wrong_streak = 0
        else:
            self.wrong_streak += 1
            self.correct_streak = 0

        self.current_difficulty = next_difficulty
        self.last_question_id = question.get("id")
        self.used_question_ids.add(question.get("id"))

        if mode in {"reinforcement", "retry_similar_concept", "easier_question", "bridge_prerequisite"}:
            self.reinforcement_topic = str(question.get("topic", "")).strip() or None
            self.reinforcement_subtopic = str(question.get("subtopic", "")).strip() or None
        else:
            self.reinforcement_topic = None
            self.reinforcement_subtopic = None

    def clear_reinforcement(self):
        self.reinforcement_topic = None
        self.reinforcement_subtopic = None
