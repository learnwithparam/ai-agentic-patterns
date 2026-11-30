"""Check every row with plain sums, and send only the failing rows back."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.llm import chat

MEASURE = "price rows fully correct"
BETTER = "higher"
GUARD = "row_error"
BROKEN = "return ''"
ROUNDS = 3


class Row(BaseModel):
    line: int
    packs: int
    pack_size: float
    unit: str
    case_price: float
    price_per_unit: float


class Rows(BaseModel):
    rows: list[Row]


def naive(case: dict) -> dict[int, dict]:
    """Clean the whole list in one go and trust it."""
    return clean(case["lines"], dict(enumerate(case["lines"], 1)))


def pattern(case: dict) -> dict[int, dict]:
    lines = dict(enumerate(case["lines"], 1))
    rows = clean(case["lines"], lines)
    errors = failing(lines, rows)
    for round_number in range(1, ROUNDS + 1):
        show.step(f"check {round_number}, rows with errors", errors or "none")
        if not errors:
            break
        rows.update(clean(case["lines"], {n: lines[n] for n in errors}, errors))
        errors = failing(lines, rows)
    show.step("rows held for a person", sorted(errors) or "none")
    return {n: rows[n] for n in lines if n not in errors}


def failing(lines: dict[int, str], rows: dict) -> dict[int, str]:
    return {n: why for n, text in lines.items() if (why := row_error(rows.get(n), text))}


def clean(all_lines: list[str], wanted: dict[int, str], errors: dict | None = None) -> dict:
    listed = "\n".join(f"{n}: {text}" for n, text in wanted.items())
    prompt = f"{RULES}\n\nSupplier lines:\n{listed}"
    if errors:
        notes = "\n".join(f"line {n}: {why}" for n, why in errors.items())
        prompt += f"\n\nYour last rows failed these checks. Work them out again:\n{notes}"
    return {row.line: row.model_dump() for row in chat(prompt, schema=Rows).data.rows}


def row_error(row: dict | None, text: str) -> str:
    """The guard: sums that must agree, checked without knowing the answer."""
    if row is None:
        return "this line is missing"
    if row["unit"] not in ("kg", "l"):
        return "unit must be kg or l"
    if f"{row['case_price']:.2f}" not in text:
        return "case_price is not a price written on the line"
    amount = row["packs"] * row["pack_size"]
    if amount <= 0 or abs(row["case_price"] / amount - row["price_per_unit"]) > 0.00051:
        return (f"packs x pack_size = {amount:g} {row['unit']}, but case_price / that amount "
                f"is not price_per_unit {row['price_per_unit']}")
    return ""


def measure(case: dict, rows: dict) -> int:
    """A row counts when amount, unit, price and unit price all match the truth."""
    right = 0
    for number, (amount, unit, case_price) in enumerate(case["truth"], 1):
        row = rows.get(number)
        right += bool(
            row
            and row["unit"] == unit
            and abs(row["packs"] * row["pack_size"] - amount) < 0.001
            and abs(row["case_price"] - case_price) < 0.001
            and abs(row["price_per_unit"] - case_price / amount) <= 0.00051
        )
    return right


# PART 2: the rules and the supplier price lists

RULES = (
    "Clean a supplier price list. For each line give: line (its number), packs (how many packs "
    "in a case), pack_size (size of one pack in kg or litres), unit (kg or l), case_price (the "
    "price for one case today) and price_per_unit (case_price divided by the total kg or "
    "litres in the case, rounded to 3 decimals). Convert grams to kg, and ml or cl to litres."
)

CASES = [
    {
        "lines": [
            "BASMATI RICE 4x2.5kg ...... 31.80",
            "Passata, 12 btls @ 680g, ctn 17.45",
            "olive oil XV 6 x 750ml  was 52.00 now 47.60",
            "Chickpeas tinned (24/400g) 19.90 per tray",
            "Soda 3 outers x 8 x 330ml ........ 22.15",
            "Coconut milk 400 ml x 12 = 21.35",
            "Oat drink, case of 8, 1.5 L each, 23.95",
            "Sea salt flakes 6/1.4kg 38.70",
            "Stock pots 4 sleeves of 9 x 28g, 14.65",
            "Vinegar 7x75cl 13.10",
        ],
        "truth": [(10, "kg", 31.80), (8.16, "kg", 17.45), (4.5, "l", 47.60), (9.6, "kg", 19.90),
                  (7.92, "l", 22.15), (4.8, "l", 21.35), (12, "l", 23.95), (8.4, "kg", 38.70),
                  (1.008, "kg", 14.65), (5.25, "l", 13.10)],
    },
    {
        "lines": [
            "Butter unsalted 40x250g 87.40",
            "Cream 35% 12 x 1L, 44.15",
            "Yoghurt pots 125g, 2 trays of 24 .. 26.30",
            "Mozzarella balls 8 x 125 g (drained) 11.85",
            "Eggs liquid 5 x 970g pouches 22.70",
            "Milk whole 2 x 11.4 l bag in box 19.30",
            "Parmesan wedge 14 x 180g 61.25",
            "Creme fraiche 6x50cl  now 18.65 (was 20.10)",
            "Feta 3 tubs @ 4 x 365g 41.95",
            "Ice cream 5 x 2.4L napoli 33.35",
        ],
        "truth": [(10, "kg", 87.40), (12, "l", 44.15), (6, "kg", 26.30), (1, "kg", 11.85),
                  (4.85, "kg", 22.70), (22.8, "l", 19.30), (2.52, "kg", 61.25), (3, "l", 18.65),
                  (4.38, "kg", 41.95), (12, "l", 33.35)],
    },
]
