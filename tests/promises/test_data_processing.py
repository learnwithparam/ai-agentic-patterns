"""The promise: a made up value stops the report instead of giving zero."""

from agentic_patterns.patterns import p31_data_processing as sales
from agentic_patterns.testing import fake_model, says


def test_unknown_day_is_refused():
    query = sales.Query(measure="money", day="Monday", item=None, payment=None)
    with fake_model(sales, says(data=query)):
        try:
            sales.pattern({"questions": [("Monday takings?", {})]})
        except ValueError:
            return
    raise AssertionError("a day with no sales was reported as a real figure")


def test_code_does_the_sum():
    query = sales.Query(measure="units", day=None, item="jam", payment=None)
    rows = [row for row in sales.sales() if row["item"] == "jam"]
    assert sales.compute(query) == sum(row["units"] for row in rows)
