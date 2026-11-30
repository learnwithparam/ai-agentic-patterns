"""The promise: a plan with a hole or a circle is never scheduled."""

from agentic_patterns.patterns import p06_planning as planning
from agentic_patterns.testing import fake_model, says


def plan(circle: bool = False):
    jobs = [
        planning.Job(task=task, who=who, after=list(after), only_on=only_on)
        for task, (who, after, only_on) in planning.TRUTH.items()
    ]
    if circle:
        gas = next(job for job in jobs if job.task == "gas check")
        gas.after = ["test oven"]
    return says(data=planning.Plan(jobs=jobs))


def test_plan_with_a_circle_is_sent_back():
    with fake_model(planning, plan(circle=True), plan()) as requests:
        week = planning.pattern(planning.CASES[0])
    assert planning.broken_rules(planning.TRUTH, week) == []
    assert len(requests) == 2


def test_plan_that_stays_broken_is_not_used():
    with fake_model(planning, *[plan(circle=True)] * 3):
        try:
            planning.pattern(planning.CASES[0])
        except RuntimeError:
            return
    raise AssertionError("a broken plan was scheduled")


def test_every_bakery_week_can_be_solved():
    for case in planning.CASES:
        jobs = [
            planning.Job(task=task, who=who, after=after, only_on=only_on)
            for task, (who, after, only_on) in case["truth"].items()
        ]
        assert planning.broken_rules(case["truth"], planning.schedule(jobs)) == []
