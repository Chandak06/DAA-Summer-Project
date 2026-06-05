import unittest

from modules.question_generator import generate_question, generate_question_pack


class QuestionGenerationTests(unittest.TestCase):
    def test_generate_question_returns_structure(self):
        question = generate_question("Arrays", "understanding", "easy")
        self.assertIn("topic", question)
        self.assertIn("question", question)
        self.assertIn("answer", question)

    def test_generate_question_pack_has_four_levels(self):
        pack = generate_question_pack("Stack")
        self.assertEqual(len(pack), 4)
        levels = [item["level"] for item in pack]
        self.assertEqual(levels, ["recognition", "understanding", "application", "debugging"])


if __name__ == "__main__":
    unittest.main()