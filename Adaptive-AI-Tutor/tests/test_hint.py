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

from modules.hint_generator import get_hint

print(
    get_hint("What is LIFO?")
)