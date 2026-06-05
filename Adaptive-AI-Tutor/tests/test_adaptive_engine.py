import unittest

from engine import AdaptiveLearningEngine


class AdaptiveEngineTests(unittest.TestCase):
    def setUp(self):
        self.questions = [
            {
                "id": 1,
                "subject": "DSA",
                "topic": "Arrays",
                "subtopic": "Basics",
                "difficulty": "easy",
                "question": "What is an array?",
                "answer": "collection elements fixed datatype",
                "hint": "Think contiguous memory.",
                "explanation": "Arrays store multiple elements of the same data type in contiguous memory locations.",
                "tags": ["arrays", "basics"],
                "prerequisites": ["variables"],
            },
            {
                "id": 2,
                "subject": "DSA",
                "topic": "Stack",
                "subtopic": "LIFO",
                "difficulty": "medium",
                "question": "What principle does a stack follow?",
                "answer": "last in first out",
                "hint": "Think of plates.",
                "explanation": "A stack follows LIFO.",
                "tags": ["stack"],
                "prerequisites": ["arrays"],
            },
        ]

    def test_evaluate_answer(self):
        engine = AdaptiveLearningEngine(self.questions)
        result = engine.evaluate_attempt(self.questions[0], "fixed datatype collection elements")
        self.assertIn("correct", result)

    def test_process_attempt_returns_adaptive_payload(self):
        engine = AdaptiveLearningEngine(self.questions)
        result = engine.process_attempt(self.questions[0], True, 90, used_hint=False)
        self.assertIn("decision", result)
        self.assertIn("mastery", result)
        self.assertIn("recommendation", result)
        self.assertIn("difficulty", result)


if __name__ == "__main__":
    unittest.main()