from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from utils import clamp


def _confidence_target(correct):
    return 100.0 if correct else 0.0


@dataclass
class StudentProfile:
    student_id: str | None = None
    name: str = "Learner"
    total_attempts: int = 0
    correct_attempts: int = 0
    wrong_attempts: int = 0
    total_time: float = 0.0
    total_confidence: float = 0.0
    confidence_calibration: float = 100.0
    learning_speed: float = 50.0
    accuracy: float = 0.0
    hint_usage_rate: float = 0.0
    preferred_difficulty: str = "easy"
    current_streak: int = 0
    weak_topics: list = field(default_factory=list)
    recent_attempts: deque = field(default_factory=lambda: deque(maxlen=20))

    def update_attempt(self, question, correct, confidence_score, time_taken, used_hint=False):
        self.total_attempts += 1
        self.correct_attempts += int(bool(correct))
        self.wrong_attempts += int(not bool(correct))
        self.total_time += float(time_taken)
        self.total_confidence += float(confidence_score)
        self.recent_attempts.append(
            {
                "subject": question.get("subject", "General"),
                "topic": question.get("topic", "General"),
                "subtopic": question.get("subtopic", ""),
                "difficulty": question.get("difficulty", "easy"),
                "correct": bool(correct),
                "confidence_score": float(confidence_score),
                "time_taken": float(time_taken),
                "used_hint": bool(used_hint),
            }
        )

        self.accuracy = round((self.correct_attempts / self.total_attempts) * 100, 2)
        self.hint_usage_rate = round(
            (sum(1 for attempt in self.recent_attempts if attempt["used_hint"]) / max(len(self.recent_attempts), 1)) * 100,
            2,
        )

        target = _confidence_target(correct)
        calibration_gaps = [abs(attempt["confidence_score"] - _confidence_target(attempt["correct"])) for attempt in self.recent_attempts]
        average_gap = sum(calibration_gaps) / len(calibration_gaps) if calibration_gaps else 0.0
        self.confidence_calibration = round(clamp(100 - average_gap, 0, 100), 2)

        pace_score = 100 - clamp(float(time_taken) * 2, 0, 100)
        correctness_score = 100 if correct else 0
        self.learning_speed = round(clamp((0.6 * correctness_score) + (0.4 * pace_score), 0, 100), 2)

        if correct and not used_hint:
            self.current_streak = max(self.current_streak + 1, 1)
        else:
            self.current_streak = 0 if not correct else self.current_streak

        difficulty_order = ["easy", "medium", "hard"]
        difficulty = str(question.get("difficulty", "easy")).lower()
        if self.accuracy >= 75 and self.learning_speed >= 65:
            self.preferred_difficulty = "hard"
        elif self.accuracy >= 50 or difficulty == "medium":
            self.preferred_difficulty = "medium"
        else:
            self.preferred_difficulty = "easy"

        return self.summary(question)

    def summary(self, question=None):
        return {
            "student_id": self.student_id,
            "name": self.name,
            "total_attempts": self.total_attempts,
            "correct_attempts": self.correct_attempts,
            "wrong_attempts": self.wrong_attempts,
            "accuracy": self.accuracy,
            "average_time": round(self.total_time / self.total_attempts, 2) if self.total_attempts else 0.0,
            "average_confidence": round(self.total_confidence / self.total_attempts, 2) if self.total_attempts else 0.0,
            "confidence_calibration": self.confidence_calibration,
            "learning_speed": self.learning_speed,
            "hint_usage_rate": self.hint_usage_rate,
            "preferred_difficulty": self.preferred_difficulty,
            "current_streak": self.current_streak,
            "weak_topics": list(self.weak_topics),
            "last_topic": question.get("topic", "") if question else "",
        }
