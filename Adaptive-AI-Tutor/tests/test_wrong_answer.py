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

from modules.wrong_answer_explainer import explain_wrong_answer

print(
    explain_wrong_answer(
        "What is LIFO?",
        "Last In Last Out",
        "Last In First Out"
    )
)