def ask_llm(prompt):
    try:
        from ollama import chat
    except ImportError as error:
        raise RuntimeError("ollama package is not installed") from error

    response = chat(
        model="gemma3:1b-it-qat",
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    return response["message"]["content"]