from .ollama_client import ask_llm


def explain_wrong_answer(question, student_answer, correct_answer):
    prompt = f"""
You are a Data Structures tutor.

Question:
{question}

Student Answer:
{student_answer}

Correct Answer:
{correct_answer}

Rules:
1. Explain why the student's answer is incorrect.
2. Explain the correct concept.
3. Be supportive and educational.
4. Use simple language.
5. Keep the response between 40 and 70 words.
6. Do not criticize the student.
7. Focus on learning and understanding.
"""

    try:
        return ask_llm(prompt)
    except Exception:
        return "Your answer is close. Review the concept and compare it with the correct answer."