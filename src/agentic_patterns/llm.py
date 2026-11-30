"""The only place that calls a model. Model names and prices live here too."""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import litellm
from dotenv import load_dotenv
from pydantic import BaseModel

# Only this folder's settings. A search up the tree could pick up another project's model.
SETTINGS = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(SETTINGS)

HAIKU = "anthropic/claude-haiku-5-5"
SONNET = "anthropic/claude-sonnet-5-5"
# The same two models, bought through OpenRouter.
ROUTED_HAIKU = "openrouter/anthropic/claude-haiku-5.5"
ROUTED_SONNET = "openrouter/anthropic/claude-sonnet-5.5"


def default_model() -> str:
    """Haiku, from whichever of the two keys is set."""
    routed = os.getenv("OPENROUTER_API_KEY") and not os.getenv("ANTHROPIC_API_KEY")
    return ROUTED_HAIKU if routed else HAIKU


FAST = os.getenv("LITELLM_MODEL") or default_model()
STRONG = ROUTED_SONNET if FAST.startswith("openrouter/") else SONNET

# US dollars per million tokens (input, output). Used for an estimate, not a bill.
PRICES = {
    HAIKU: (0.10, 0.50),
    ROUTED_HAIKU: (0.10, 0.50),
    SONNET: (2.00, 10.00),
    ROUTED_SONNET: (2.00, 10.00),
}

DEFAULT_CAP_USD = 1.00


class SpendCapReached(RuntimeError):
    pass


class SetupError(RuntimeError):
    pass


@dataclass
class Usage:
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0

    def minus(self, earlier: "Usage") -> "Usage":
        return Usage(
            self.calls - earlier.calls,
            self.input_tokens - earlier.input_tokens,
            self.output_tokens - earlier.output_tokens,
            self.cost_usd - earlier.cost_usd,
        )

    def copy(self) -> "Usage":
        return Usage(self.calls, self.input_tokens, self.output_tokens, self.cost_usd)


METER = Usage()


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class Reply:
    text: str
    tool_calls: list[ToolCall]
    message: dict  # append this to your messages before you send tool results
    data: Any = None  # the parsed object when you pass schema=
    cached_tokens: int = 0


def chat(
    prompt: str | None = None,
    *,
    system: str | None = None,
    messages: list[dict] | None = None,
    tools: list[dict] | None = None,
    schema: type[BaseModel] | None = None,
    model: str = FAST,
    max_tokens: int = 2000,
) -> Reply:
    """Send one request. Pass a prompt, or a full list of messages."""
    cap = float(os.getenv("SPEND_CAP_USD") or DEFAULT_CAP_USD)
    if METER.cost_usd >= cap:
        raise SpendCapReached(f"Spent ${METER.cost_usd:.4f}, the cap is ${cap:.2f}.")
    sent = list(messages) if messages is not None else [{"role": "user", "content": prompt}]
    if system:
        sent.insert(0, {"role": "system", "content": system})
    request: dict[str, Any] = {"model": model, "messages": sent, "max_tokens": max_tokens}
    if model == HAIKU:
        # Short answers, low cost. The other Claude models reject this setting.
        request["thinking"] = {"type": "disabled"}
    if model == ROUTED_HAIKU:
        request["extra_body"] = {"reasoning": {"enabled": False}}
    if tools:
        request["tools"] = tools
    if schema:
        request["response_format"] = schema
    _require_key(model)
    try:
        response = litellm.completion(num_retries=2, timeout=90, **request)
    except (litellm.NotFoundError, litellm.AuthenticationError) as error:
        raise SetupError(
            f"The provider refused the model '{model}' or your key. "
            "Check LITELLM_MODEL and the key in your settings file."
        ) from error
    return _read(response, model, schema)


def tool(name: str, description: str, **parameters: dict) -> dict:
    """Describe one tool. Every parameter is required."""
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": parameters,
                "required": list(parameters),
                "additionalProperties": False,
            },
        },
    }


def tool_result(call: ToolCall, content: Any) -> dict:
    """The message that answers one tool call."""
    text = content if isinstance(content, str) else json.dumps(content)
    return {"role": "tool", "tool_call_id": call.id, "content": text}


def _require_key(model: str) -> None:
    needed = {"anthropic": "ANTHROPIC_API_KEY", "openrouter": "OPENROUTER_API_KEY"}
    name = needed.get(model.split("/")[0])
    if name and not os.getenv(name):
        raise SetupError("No key found. Run: cp env.example .env  then paste your key into it.")


def _read(response: Any, model: str, schema: type[BaseModel] | None) -> Reply:
    message = response.choices[0].message
    cached = _count(response.usage, model)
    calls = [
        ToolCall(call.id, call.function.name, json.loads(call.function.arguments or "{}"))
        for call in message.tool_calls or []
    ]
    text = message.content or ""
    data = schema.model_validate_json(text) if schema else None
    return Reply(text, calls, message.model_dump(exclude_none=True), data, cached)


def _count(usage: Any, model: str) -> int:
    """Add one response to the meter. Returns the tokens read from the cache."""
    details = getattr(usage, "prompt_tokens_details", None)
    cached = getattr(details, "cached_tokens", 0) or 0
    input_price, output_price = PRICES.get(model, (0.0, 0.0))
    paid_input = usage.prompt_tokens - cached + cached * 0.1
    METER.calls += 1
    METER.input_tokens += usage.prompt_tokens
    METER.output_tokens += usage.completion_tokens
    METER.cost_usd += (paid_input * input_price + usage.completion_tokens * output_price) / 1e6
    return cached
