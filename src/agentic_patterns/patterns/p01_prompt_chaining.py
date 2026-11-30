"""Split one hard prompt into steps, with plain code between them."""

from decimal import ROUND_HALF_UP, Decimal

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "correct money figures"
BETTER = "higher"
NO_WIN = "one big prompt got every figure, so the page says it did not win"
GUARD = "missing_figures"
BROKEN = "return []"
FIGURES = ("rental", "discount", "tax", "total")


class Line(BaseModel):
    item: str
    quantity: int


class Order(BaseModel):
    lines: list[Line]
    days: int


def naive(case: dict) -> str:
    """One prompt reads the brief, does the sums and writes the letter."""
    return chat(
        f"{RULES}\n\nClient brief:\n{case['brief']}\n\nWrite a short quote letter. "
        "Show these four figures: rental, discount, tax, total.",
    ).text


def pattern(case: dict) -> str:
    order = read_order(case["brief"])
    show.step("step 1, order", order.model_dump())
    quote = price(order)
    show.step("step 2, priced by code", {name: money(quote[name]) for name in FIGURES})
    return write_letter(quote)


def read_order(brief: str) -> Order:
    """Step 1: the model reads. It does no sums."""
    return chat(
        f"{brief}\n\nList what the client wants to rent now, and for how many days. "
        f"Use only these item names: {', '.join(PRICES)}. Leave out anything they cancel.",
        schema=Order,
    ).data


def price(order: Order) -> dict[str, Decimal]:
    """Step 2: code does the sums, so they cannot drift."""
    unknown = [line.item for line in order.lines if line.item not in PRICES]
    if unknown:
        raise ValueError(f"not in the price list: {unknown}")
    one_day = sum(PRICES[line.item] * line.quantity for line in order.lines)
    rental = one_day + one_day / 2 * (order.days - 1)
    discount = rental * Decimal("0.08") if rental > 1000 else Decimal(0)
    tax = (rental - discount + DELIVERY) * Decimal("0.09")
    return {
        "rental": cents(rental),
        "discount": cents(discount),
        "delivery": DELIVERY,
        "tax": cents(tax),
        "total": cents(rental - discount + DELIVERY + cents(tax)),
    }


def write_letter(quote: dict[str, Decimal]) -> str:
    """Step 3: the model writes. A check reads the letter before it leaves."""
    figures = "\n".join(f"{name}: {money(value)}" for name, value in quote.items())
    prompt = f"Write a short, friendly quote letter. Copy these figures exactly:\n{figures}"
    for _ in range(2):
        letter = chat(prompt).text
        missing = missing_figures(letter, quote)
        if not missing:
            return letter
        show.step("check failed, writing again", missing)
        prompt += f"\nYour last letter left out or changed: {', '.join(missing)}."
    raise RuntimeError("the letter never matched the priced figures, so nothing is sent")


def missing_figures(letter: str, quote: dict[str, Decimal]) -> list[str]:
    """The guard: every figure must appear in the letter, to the cent."""
    plain = letter.replace(",", "")
    return [name for name in FIGURES if f"{quote[name]:.2f}" not in plain]


def cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def money(value: Decimal) -> str:
    return f"${value:,.2f}"


def measure(case: dict, letter: str) -> int:
    """How many of the four figures in the letter match the true order."""
    truth = price(Order(lines=[Line(item=i, quantity=q) for i, q in case["wants"]],
                        days=case["days"]))
    return len(FIGURES) - len(missing_figures(letter, truth))


# PART 2: the price list and the client briefs

PRICES = {
    "folding chair": Decimal("2.75"),
    "round table": Decimal("11.40"),
    "large tent": Decimal("385.00"),
    "string lights": Decimal("42.50"),
    "dance floor": Decimal("260.00"),
    "patio heater": Decimal("64.00"),
}
DELIVERY = Decimal("85.00")

RULES = (
    "You work for a party hire shop. Prices for one day: "
    + ", ".join(f"{item} ${value}" for item, value in PRICES.items())
    + ". Each extra day costs half the one day price. Take 8% off rental over $1000. "
    "Delivery is $85. Add 9% tax on rental less discount plus delivery."
)

CASES = [
    {
        "brief": "Hi! Our company picnic runs two days. We first said 150 folding chairs, but "
        "make that 137. We also need 17 round tables, 1 large tent and 3 string lights. "
        "We have our own dance floor, so skip that.",
        "wants": [("folding chair", 137), ("round table", 17), ("large tent", 1),
                  ("string lights", 3)],
        "days": 2,
    },
    {
        "brief": "A garden wedding, one day only. 86 folding chairs, 11 round tables, "
        "a dance floor and 7 patio heaters please. No tent, the venue has a roof.",
        "wants": [("folding chair", 86), ("round table", 11), ("dance floor", 1),
                  ("patio heater", 7)],
        "days": 1,
    },
    {
        "brief": "School fair across three days: 2 large tents, 64 folding chairs and 9 round "
        "tables. The lights are cancelled since we close before dark.",
        "wants": [("large tent", 2), ("folding chair", 64), ("round table", 9)],
        "days": 3,
    },
]
