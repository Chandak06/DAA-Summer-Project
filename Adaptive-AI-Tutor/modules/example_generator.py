from .fallback_library import FALLBACK_EXAMPLES
from .ollama_client import ask_llm


def get_example(topic):
    prompt = f"""
You are a Data Structures tutor.

Topic:
{topic}

Rules:
1. Give one real-world example.
2. Explain why it matches the topic.
3. Maximum 30 words.
4. Output only the example.
"""

    try:
        return ask_llm(prompt)
    except Exception:
        return FALLBACK_EXAMPLES.get(topic, "Example not available.")