from .fallback_library import FALLBACK_EXPLANATIONS
from .ollama_client import ask_llm


def get_adaptive_explanation(topic, confidence):
    if confidence == "Low":
        prompt = f"""
You are a Data Structures tutor.

Explain {topic} to a confused beginner.

Rules:
1. Use very simple language.
2. Give one analogy.
3. Keep under 100 words.
4. Explain step-by-step.
"""
    elif confidence == "Medium":
        prompt = f"""
You are a Data Structures tutor.

Explain {topic}.

Rules:
1. Give definition.
2. Mention key principle.
3. Give one example.
4. Keep under 100 words.
"""
    else:
        prompt = f"""
You are a Data Structures tutor.

Explain {topic} to a confident student.

Rules:
1. Give concise explanation.
2. Mention technical terms.
3. Keep under 80 words.
"""

    try:
        return ask_llm(prompt)
    except Exception:
        return FALLBACK_EXPLANATIONS.get(topic, "Explanation not available.")