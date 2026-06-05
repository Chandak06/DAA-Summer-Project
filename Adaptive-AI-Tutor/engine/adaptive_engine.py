from __future__ import annotations

from utils import clamp, evaluate_keyword_answer, normalize_question, normalize_text

from knowledge_graph import build_topic_graph, summarize_graph
from recommendation_engine import build_recommendation
from student_profile import StudentProfile

from .confidence import ConfidenceEstimator
from .difficulty_classifier import DifficultyClassifier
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


def build_adaptive_decision(
    correct,
    confidence_level,
    mastery_score=50,
    current_difficulty="easy",
    correct_streak=0,
    wrong_streak=0,
    learning_speed=None,
    confidence_calibration=None,
    previous_accuracy=None,
):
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
            mode = "bridge_prerequisite" if mastery_score < 40 else "easier_question"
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

    if learning_speed is not None:
        if float(learning_speed) >= 70 and correct:
            next_index = min(next_index + 1, len(DIFFICULTY_ORDER) - 1)
            reason.append("fast learning pace supports acceleration")
        elif float(learning_speed) <= 35 and not correct:
            next_index = max(next_index - 1, 0)
            reason.append("slow learning pace needs smaller steps")

    if confidence_calibration is not None:
        if float(confidence_calibration) < 50 and not correct:
            mode = "conceptual_hint"
            feedback = "confidence_mismatch_requires_support"
            reason.append("low confidence calibration requires explanation")

    if previous_accuracy is not None:
        if float(previous_accuracy) < 40 and not correct:
            mode = "bridge_prerequisite"
            feedback = "remediate_foundations"
            reason.append("low accuracy suggests prerequisite gap")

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
        self.knowledge_graph = build_topic_graph(self.questions)
        self.student_profile = StudentProfile()
        self.history = []
        self.difficulty_classifier = DifficultyClassifier()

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
        return self.question_selector.select(
            self.questions,
            self.student_state,
            reference_question,
            weak_topics,
            knowledge_graph=self.knowledge_graph,
        )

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

        profile_summary = self.student_profile.update_attempt(question, correct, confidence["score"], time_taken, used_hint)

        decision = build_adaptive_decision(
            correct,
            confidence["level"],
            mastery_score=mastery_update["mastery_score"],
            current_difficulty=self.student_state.current_difficulty,
            correct_streak=next_correct_streak,
            wrong_streak=next_wrong_streak,
            learning_speed=self.student_profile.learning_speed,
            confidence_calibration=self.student_profile.confidence_calibration,
            previous_accuracy=self.student_profile.accuracy,
        )

        recommendation = build_recommendation(
            question,
            mastery_update,
            self.student_profile,
            weak_topics=None,
            graph=self.knowledge_graph,
            decision={**decision, "correct": correct},
            history=self.history,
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
            "profile": profile_summary,
            "recommendation": recommendation,
            "knowledge_graph": summarize_graph(self.knowledge_graph),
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
                "learning_speed": self.student_profile.learning_speed,
                "confidence_calibration": self.student_profile.confidence_calibration,
            }
        )

        difficulty_metrics = self.difficulty_classifier.build_metrics_from_history(question, self.history, self.student_profile.summary())
        difficulty_decision = self.difficulty_classifier.classify(difficulty_metrics)
        result["difficulty"] = self.difficulty_classifier.explain(difficulty_metrics, difficulty_decision)
        result["decision"]["difficulty_label"] = difficulty_decision.difficulty_label
        result["decision"]["difficulty_score"] = difficulty_decision.difficulty_score
        result["decision"]["difficulty_confidence"] = difficulty_decision.confidence_level
        result["decision"]["difficulty_reason"] = difficulty_decision.explanation

        return result
