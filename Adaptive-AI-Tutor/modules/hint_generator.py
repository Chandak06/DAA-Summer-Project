from .ollama_client import ask_llm


def get_hint(question):
    prompt = f"""
You are a Data Structures tutor.

Question:
{question}

Rules:
1. Never reveal the answer.
2. Never define the concept.
3. Do not use any technical terms from the answer.
4. Use only an analogy or guiding question.
5. Maximum 15 words.
6. Make the student think.
7. Output only the hint.
"""

    try:
        return ask_llm(prompt)
    except Exception:
        return "Think about how items are added and removed."