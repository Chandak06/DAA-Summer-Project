from __future__ import annotations

from utils import clamp, evaluate_keyword_answer, normalize_question, normalize_text

from .confidence import ConfidenceEstimator
from .mastery import MasteryTracker, classify_mastery_level
from .question_selector import DIFFICULTY_ORDER, QuestionSelector
from .student_state import StudentState


def _difficulty_index(difficulty):
    try:
        return DIFFICULTY_ORDER.index(str(difficulty).lower())
    except ValueError:
        return 0


def _difficulty_name(index):
    index = clamp(index, 0, len(DIFFICULTY_ORDER) - 1)
    return DIFFICULTY_ORDER[int(index)]


def build_adaptive_decision(correct, confidence_level, mastery_score=50, current_difficulty="easy", correct_streak=0, wrong_streak=0):
    confidence_level = str(confidence_level).lower()
    current_index = _difficulty_index(current_difficulty)
    mastery_score = clamp(mastery_score, 0, 100)

    next_index = current_index
    mode = "new_question"
    feedback = "keep_practicing"
    reason = []

    if correct:
        if confidence_level == "high":
            next_index = min(current_index + 1, len(DIFFICULTY_ORDER) - 1)
            mode = "hard_question"
            feedback = "progress_to_harder_content"
            reason.append("correct answer with high confidence")
        elif confidence_level == "medium":
            next_index = current_index
            mode = "same_difficulty"
            feedback = "continue_at_same_level"
            reason.append("correct answer with medium confidence")
        else:
            next_index = current_index
            mode = "reinforcement"
            feedback = "reinforce_before_advancing"
            reason.append("correct answer with low confidence")
    else:
        if confidence_level == "high":
            next_index = current_index
            mode = "retry_similar_concept"
            feedback = "retry_same_concept_with_support"
            reason.append("wrong answer with high confidence")
        else:
            next_index = max(current_index - 1, 0)
            mode = "easier_question"
            feedback = "step_back_for_support"
            reason.append("wrong answer with low or medium confidence")

    if mastery_score >= 80 and correct:
        next_index = min(next_index + 1, len(DIFFICULTY_ORDER) - 1)
        reason.append("strong mastery trend detected")
    elif mastery_score <= 35 and not correct:
        next_index = max(next_index - 1, 0)
        reason.append("weak mastery detected")

    if correct_streak >= 3 and correct:
        next_index = min(next_index + 1, len(DIFFICULTY_ORDER) - 1)
        reason.append("correct streak supports acceleration")
    if wrong_streak >= 2 and not correct:
        next_index = max(next_index - 1, 0)
        reason.append("wrong streak requires reinforcement")

    next_difficulty = _difficulty_name(next_index)

    return {
        "next_difficulty": next_difficulty,
        "mode": mode,
        "feedback": feedback,
        "reason": reason,
    }


def next_difficulty(correct, confidence):
    confidence_level = confidence.get("level") if isinstance(confidence, dict) else confidence
    return build_adaptive_decision(correct, confidence_level)["next_difficulty"]


class AdaptiveLearningEngine:
    def __init__(self, questions, subject=None):
        self.questions = [normalize_question(question) for question in questions if isinstance(question, dict)]
        self.student_state = StudentState(subject_filter=subject)
        self.confidence_estimator = ConfidenceEstimator()
        self.mastery_tracker = MasteryTracker()
        self.question_selector = QuestionSelector()
        self.history = []

    def available_subjects(self):
        return sorted({question.get("subject", "General") for question in self.questions})

    def set_subject(self, subject=None):
        self.student_state.subject_filter = subject or None
        self.student_state.used_question_ids.clear()
        self.student_state.reinforcement_topic = None
        self.student_state.reinforcement_subtopic = None
        self.student_state.current_difficulty = "easy"
        self.student_state.correct_streak = 0
        self.student_state.wrong_streak = 0

    def select_next_question(self, reference_question=None, weak_topics=None):
        return self.question_selector.select(self.questions, self.student_state, reference_question, weak_topics)

    def evaluate_attempt(self, question, user_answer):
        return evaluate_keyword_answer(question, user_answer)

    def process_attempt(self, question, correct, time_taken, used_hint=False):
        confidence = self.confidence_estimator.estimate(correct, time_taken, used_hint, question.get("difficulty", "medium"))
        mastery_update = self.mastery_tracker.update(
            question,
            correct,
            confidence["score"],
            confidence["level"],
            time_taken,
            used_hint,
        )

        next_correct_streak = self.student_state.correct_streak + 1 if correct else 0
        next_wrong_streak = self.student_state.wrong_streak + 1 if not correct else 0

        decision = build_adaptive_decision(
            correct,
            confidence["level"],
            mastery_score=mastery_update["mastery_score"],
            current_difficulty=self.student_state.current_difficulty,
            correct_streak=next_correct_streak,
            wrong_streak=next_wrong_streak,
        )

        self.student_state.mastery_score = mastery_update["mastery_score"]
        self.student_state.register_attempt(question, correct, decision["next_difficulty"], decision["mode"])

        if decision["mode"] not in {"reinforcement", "retry_similar_concept", "easier_question"}:
            self.student_state.clear_reinforcement()

        result = {
            "correct": correct,
            "confidence": confidence,
            "mastery": mastery_update,
            "decision": decision,
            "mastery_level": classify_mastery_level(self.student_state.mastery_score),
        }

        self.history.append(
            {
                "subject": question.get("subject", "General"),
                "topic": question.get("topic", "General"),
                "subtopic": question.get("subtopic", ""),
                "difficulty": question.get("difficulty", "easy"),
                "correct": correct,
                "time_taken": round(float(time_taken), 2),
                "confidence_score": confidence["score"],
                "confidence_level": confidence["level"],
                "used_hint": used_hint,
            }
        )

        return result
