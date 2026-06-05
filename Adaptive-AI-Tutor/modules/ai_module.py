from .adaptive_explanation_generator import get_adaptive_explanation
from .example_generator import get_example
from .explanation_generator import get_explanation
from .hint_generator import get_hint
from .wrong_answer_explainer import explain_wrong_answer


def get_ai_tools():
    return {
        "get_explanation": get_explanation,
        "get_hint": get_hint,
        "get_example": get_example,
        "explain_wrong_answer": explain_wrong_answer,
        "get_adaptive_explanation": get_adaptive_explanation,
    }