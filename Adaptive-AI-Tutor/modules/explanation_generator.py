from .fallback_library import FALLBACK_EXPLANATIONS
from .ollama_client import ask_llm


def get_explanation(topic):
    prompt = f"""
You are a Data Structures tutor.

Explain the topic: {topic}

Rules:
1. Start with a formal definition.
2. Mention important principle (LIFO/FIFO if applicable).
3. Give one real-world example.
4. Use simple language suitable for first-year engineering students.
5. Keep the answer between 60 and 120 words.
6. Do not skip important technical terms.
7. Explain technical terms briefly if used.
8. Format the response in 2-3 short paragraphs.
"""

    try:
        return ask_llm(prompt)
    except Exception:
        return FALLBACK_EXPLANATIONS.get(topic, "Explanation not available.")