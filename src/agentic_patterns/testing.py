"""A stand-in model for the promise tests, so they run with no key and no cost."""

from contextlib import contextmanager
from types import ModuleType

from agentic_patterns.llm import Reply, ToolCall


def says(text: str = "", data=None) -> Reply:
    return Reply(text, [], {"role": "assistant", "content": text}, data)


def calls(name: str, **args) -> Reply:
    call = ToolCall(f"call_{name}", name, args)
    return Reply("", [call], {"role": "assistant", "content": ""})


@contextmanager
def fake_model(module: ModuleType, *replies: Reply):
    """Replace `module.chat` with scripted replies. Yields the list of requests it received."""
    queue = list(replies)
    requests: list[dict] = []

    def chat(prompt=None, **options):
        requests.append({"prompt": prompt, **options})
        if not queue:
            raise AssertionError("the pattern made more model calls than the test scripted")
        return queue.pop(0)

    real = module.chat
    module.chat = chat
    try:
        yield requests
    finally:
        module.chat = real
