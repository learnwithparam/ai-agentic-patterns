"""The promise: a row whose sums do not agree is sent back."""

from agentic_patterns.patterns import p17b_self_correction as prices
from agentic_patterns.testing import fake_model, says

LINE = "FLOUR T55 16 kg sack - 13.75"


def rows(pack_size: float):
    row = prices.Row(
        line=1, packs=1, pack_size=pack_size, unit="kg", case_price=13.75, price_per_unit=0.859
    )
    return says(data=prices.Rows(rows=[row]))


def test_wrong_amount_is_worked_out_again():
    with fake_model(prices, rows(1.6), rows(16)) as requests:
        made = prices.pattern({"lines": [LINE]})
    assert made[1]["pack_size"] == 16
    assert "failed these checks" in requests[1]["prompt"]


def test_price_that_is_not_on_the_line_is_refused():
    row = {"unit": "kg", "case_price": 14.75, "packs": 1, "pack_size": 16,
           "price_per_unit": 0.92}
    assert "not a price written" in prices.row_error(row, LINE)


def test_a_row_that_never_passes_is_not_returned():
    with fake_model(prices, *[rows(1.6)] * (prices.ROUNDS + 1)):
        made = prices.pattern({"lines": [LINE]})
    assert made == {}
