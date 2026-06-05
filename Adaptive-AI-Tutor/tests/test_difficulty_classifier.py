from __future__ import annotations

import unittest

from engine.difficulty_classifier import (
    DifficultyClassifier,
    QuestionMetrics,
    calculate_difficulty_score,
    classify_question,
    classify_time_confidence,
    evaluate_question,
)


class DifficultyClassifierTests(unittest.TestCase):
    def test_easy_question_scores_low(self):
        metrics = QuestionMetrics(
            accuracy_rate=92,
            avg_solve_time=90,
            max_expected_time=120,
            hint_usage_rate=4,
            avg_attempts=1.0,
            topic_complexity=1.0,
            code_complexity=1.0,
            confidence_trend=82,
            sample_size=12,
            topic="arrays",
        )

        score = calculate_difficulty_score(metrics)
        self.assertLessEqual(score, 35)
        self.assertEqual(classify_question(score), "Easy")

    def test_hard_question_scores_high(self):
        metrics = QuestionMetrics(
            accuracy_rate=28,
            avg_solve_time=950,
            max_expected_time=600,
            hint_usage_rate=72,
            avg_attempts=3.4,
            topic_complexity=1.9,
            code_complexity=1.8,
            confidence_trend=28,
            sample_size=18,
            topic="dynamic programming",
            code_features=["recursion", "nested loops"],
        )

        result = evaluate_question(metrics)
        self.assertGreaterEqual(result["difficulty_score"], 71)
        self.assertEqual(result["difficulty_label"], "Hard")
        self.assertEqual(result["confidence_level"], "low")

    def test_time_confidence_levels(self):
        self.assertEqual(classify_time_confidence(110, 120), "high")
        self.assertEqual(classify_time_confidence(210, 120), "medium")
        self.assertEqual(classify_time_confidence(310, 120), "low")

    def test_personalized_expected_time(self):
        classifier = DifficultyClassifier(personal_speed_factor=0.8)
        expected = classifier.expected_time_for_question("medium", topic_complexity=1.2, code_complexity=1.1)
        self.assertGreater(expected, 0)
        self.assertLess(expected, 300)

    def test_dynamic_classification_with_history(self):
        classifier = DifficultyClassifier()
        question = {
            "id": 10,
            "topic": "Trees",
            "tags": ["trees", "recursion"],
            "difficulty": "medium",
            "code_features": ["recursion"],
        }
        history = [
            {"question_id": 10, "correct": False, "time_taken": 720, "used_hint": True, "confidence_score": 22},
            {"question_id": 10, "correct": False, "time_taken": 650, "used_hint": True, "confidence_score": 18},
            {"question_id": 10, "correct": True, "time_taken": 540, "used_hint": False, "confidence_score": 44},
        ]

        metrics = classifier.build_metrics_from_history(question, history)
        decision = classifier.classify(metrics)
        self.assertIn(decision.difficulty_label, {"Medium", "Hard"})
        self.assertGreater(decision.difficulty_score, 35)


if __name__ == "__main__":
    unittest.main()
