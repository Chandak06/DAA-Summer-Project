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

from modules.adaptive_explanation_generator import get_adaptive_explanation

print("\nLOW CONFIDENCE\n")
print(
    get_adaptive_explanation(
        "Stack",
        "Low"
    )
)

print("\nMEDIUM CONFIDENCE\n")
print(
    get_adaptive_explanation(
        "Stack",
        "Medium"
    )
)

print("\nHIGH CONFIDENCE\n")
print(
    get_adaptive_explanation(
        "Stack",
        "High"
    )
)