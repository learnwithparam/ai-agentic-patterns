"""The promise: the listing goes to the agent that can fix what is wrong with it."""

from agentic_patterns.patterns import p40_meta_controller as agency
from agentic_patterns.testing import fake_model, says


def draft(case, extra="") -> str:
    base = " ".join(f"{line}." for line in case["required"]) + " " + extra
    padding = ["room"] * (agency.LONGEST - len(base.split()))
    return base + " " + " ".join(padding)


def test_a_missing_statement_goes_to_legal():
    case = agency.CASES[0]
    assert agency.choose("A flat to let.", case) is agency.legal


def test_a_finished_listing_goes_to_nobody():
    case = agency.CASES[0]
    assert agency.choose(draft(case), case) is None


def test_a_listing_that_never_passes_is_not_published():
    case = agency.CASES[0]
    with fake_model(agency, *[says("A flat to let.")] * (agency.TURNS + 1)):
        assert agency.pattern(case) == ""
