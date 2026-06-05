import sys
import os

sys.path.append(
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            ".."
        )
    )
)

from modules.explanation_generator import get_explanation
from modules.hint_generator import get_hint
from modules.example_generator import get_example
from modules.wrong_answer_explainer import explain_wrong_answer
from modules.adaptive_explanation_generator import get_adaptive_explanation


print("=" * 50)
print("EXPLANATION GENERATOR")
print("=" * 50)

print(
    get_explanation("Stack")
)

print("\n")

print("=" * 50)
print("HINT GENERATOR")
print("=" * 50)

print(
    get_hint("What is LIFO?")
)

print("\n")

print("=" * 50)
print("EXAMPLE GENERATOR")
print("=" * 50)

print(
    get_example("Stack")
)

print("\n")

print("=" * 50)
print("WRONG ANSWER EXPLAINER")
print("=" * 50)

print(
    explain_wrong_answer(
        "What is LIFO?",
        "Last In Last Out",
        "Last In First Out"
    )
)

print("\n")

print("=" * 50)
print("ADAPTIVE EXPLANATION")
print("=" * 50)

print(
    get_adaptive_explanation(
        "Stack",
        "Low"
    )
)