"""Ask the person at the keyboard. Take the default when nobody is there."""

import os
import sys


def ask(question: str, default: str) -> str:
    if os.getenv("AUTO") == "1" or not sys.stdin.isatty():
        print(f"{question} [auto: {default}]")
        return default
    return input(f"{question} [{default}] ").strip() or default
