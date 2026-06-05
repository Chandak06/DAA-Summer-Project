from modules.adaptive_explanation_generator import get_adaptive_explanation
from modules.example_generator import get_example
from modules.explanation_generator import get_explanation
from modules.hint_generator import get_hint
from modules.wrong_answer_explainer import explain_wrong_answer


def _print_section(title, content):
    print()
    print("=" * 50)
    print(title)
    print("=" * 50)
    print(content)


def run_response_toolkit():
    while True:
        print()
        print("Educational Response Toolkit")
        print("1. Explanation")
        print("2. Hint")
        print("3. Example")
        print("4. Wrong answer explainer")
        print("5. Adaptive explanation")
        print("0. Back")

        choice = input("Choose an option: ").strip()

        if choice == "0":
            return

        if choice == "1":
            topic = input("Topic: ").strip()
            _print_section("EXPLANATION", get_explanation(topic))
        elif choice == "2":
            question = input("Question: ").strip()
            _print_section("HINT", get_hint(question))
        elif choice == "3":
            topic = input("Topic: ").strip()
            _print_section("EXAMPLE", get_example(topic))
        elif choice == "4":
            question = input("Question: ").strip()
            student_answer = input("Student answer: ").strip()
            correct_answer = input("Correct answer: ").strip()
            _print_section(
                "WRONG ANSWER EXPLAINER",
                explain_wrong_answer(question, student_answer, correct_answer),
            )
        elif choice == "5":
            topic = input("Topic: ").strip()
            confidence = input("Confidence level (Low/Medium/High): ").strip()
            _print_section("ADAPTIVE EXPLANATION", get_adaptive_explanation(topic, confidence))
        else:
            print("Invalid option. Try again.")