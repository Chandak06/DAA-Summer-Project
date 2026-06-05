import unittest

from analytics import build_progress_report
from engine.mastery import create_mastery_state, update_mastery


class AnalyticsTests(unittest.TestCase):
    def test_build_progress_report(self):
        history = [
            {"subject": "DSA", "topic": "Arrays", "correct": True, "time_taken": 90, "confidence_score": 85, "difficulty": "easy"},
            {"subject": "DSA", "topic": "Stack", "correct": False, "time_taken": 300, "confidence_score": 30, "difficulty": "medium"},
        ]
        mastery_state = create_mastery_state()
        update_mastery(mastery_state, {"subject": "DSA", "topic": "Arrays", "subtopic": "Basics", "difficulty": "easy"}, True, 85, 90)
        report = build_progress_report(history, mastery_state)
        self.assertEqual(report["total_attempts"], 2)
        self.assertIn("weak_topics", report)
        self.assertIn("confidence_calibration", report)


if __name__ == "__main__":
    unittest.main()