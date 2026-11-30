"""The promise: the inner workflow hands back its totals and nothing else."""

from agentic_patterns.patterns import p25_subgraphs as loans


def test_working_notes_stay_inside_the_inner_workflow():
    state = {"name": "Ana", "papers": "private", "monthly_income": 100.0, "monthly_debt": 5.0}
    out = loans.outputs_only(state)
    assert out == {"name": "Ana", "monthly_income": 100.0, "monthly_debt": 5.0}


def test_code_turns_weekly_and_yearly_money_into_monthly():
    rows = [loans.Money(amount=120, every="week"), loans.Money(amount=1200, every="year")]
    assert round(loans.monthly(rows), 2) == 620.0
