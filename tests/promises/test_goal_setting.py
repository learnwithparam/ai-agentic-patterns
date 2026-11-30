"""The promise: drafting goes on until every goal passes its check."""

from agentic_patterns.patterns import p11_goal_setting as study
from agentic_patterns.testing import fake_model, says

CASE = {"shifts": ["off"] * 14, "topics": {"mock exam": 2}}


def draft(*sessions):
    return says(data=study.StudyPlan(sessions=list(sessions)))


def test_plan_that_misses_a_goal_is_drafted_again():
    good = study.Session(day=12, topic="mock exam", hours=2)
    with fake_model(study, draft(), draft(good)) as requests:
        sessions = study.pattern(CASE)
    assert sessions == [good.model_dump()]
    assert "mock exam" in requests[1]["prompt"]
    assert len(requests) == 2


def test_night_shift_study_is_caught():
    case = {"shifts": ["night"] + ["off"] * 13, "topics": {}}
    unmet = study.unmet_goals(case, [{"day": 1, "topic": "ethics", "hours": 1}])
    assert "no study on night shift days" in unmet
