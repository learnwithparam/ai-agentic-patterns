"""The promise: the shop's rules set the order, not the loudest message."""

from agentic_patterns.patterns import p20_prioritization as plumber
from agentic_patterns.testing import fake_model, says


def facts(job_id, **flags):
    plain = dict.fromkeys(list(plumber.Facts.model_fields)[1:], False)
    return plumber.Facts(job_id=job_id, **(plain | {"days_waiting": 0} | flags))


def test_leak_comes_before_an_older_small_job():
    sheet = plumber.Sheet(
        jobs=[facts("J01", days_waiting=12), facts("J02", water_leaking_now=True)]
    )
    case = {"jobs": [("J01", "Tap drips.", ()), ("J02", "Ceiling pouring.", ())]}
    with fake_model(plumber, says(data=sheet)):
        order = plumber.pattern(case)
    assert order == ["J02", "J01"]


def test_equal_points_keep_arrival_order():
    ranked = plumber.rank([facts("J09"), facts("J03")])
    assert [job.job_id for job in ranked] == ["J03", "J09"]
