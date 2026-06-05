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

from modules.ollama_client import ask_llm

print(
    ask_llm(
        "Explain Stack in one sentence."
    )
)