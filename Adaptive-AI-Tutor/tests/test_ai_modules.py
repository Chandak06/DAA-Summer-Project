import unittest
from unittest.mock import patch

from modules.adaptive_explanation_generator import get_adaptive_explanation
from modules.example_generator import get_example
from modules.explanation_generator import get_explanation
from modules.hint_generator import get_hint
from modules.question_generator import generate_question
from modules.wrong_answer_explainer import explain_wrong_answer


class AIModuleTests(unittest.TestCase):
    def test_fallback_explanation(self):
        with patch("modules.explanation_generator.ask_llm", side_effect=Exception("no model")):
            text = get_explanation("Stack")
            self.assertTrue(len(text) > 0)

    def test_fallback_hint(self):
        with patch("modules.hint_generator.ask_llm", side_effect=Exception("no model")):
            text = get_hint("What is LIFO?")
            self.assertTrue(len(text) > 0)

    def test_fallback_example(self):
        with patch("modules.example_generator.ask_llm", side_effect=Exception("no model")):
            text = get_example("Queue")
            self.assertTrue(len(text) > 0)

    def test_fallback_wrong_answer(self):
        with patch("modules.wrong_answer_explainer.ask_llm", side_effect=Exception("no model")):
            text = explain_wrong_answer("What is LIFO?", "Last In Last Out", "Last In First Out")
            self.assertTrue(len(text) > 0)

    def test_fallback_adaptive_explanation(self):
        with patch("modules.adaptive_explanation_generator.ask_llm", side_effect=Exception("no model")):
            text = get_adaptive_explanation("Stack", "Low")
            self.assertTrue(len(text) > 0)

    def test_question_generator_structure(self):
        with patch("modules.question_generator.ask_llm", side_effect=Exception("no model")):
            question = generate_question("Arrays", "recognition", "easy")
            self.assertIn("question", question)
            self.assertIn("answer", question)


if __name__ == "__main__":
    unittest.main()