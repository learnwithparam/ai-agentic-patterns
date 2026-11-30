"""The promise: a letter that misses a required line is not sent."""

from agentic_patterns.patterns import p47_agent_skills as clinic
from agentic_patterns.testing import fake_model, says


def test_missing_line_stops_the_letter():
    pick = says(data=clinic.Pick(skill="referral"))
    with fake_model(clinic, pick, says("Hello Sam."), says("Hello again.")):
        try:
            clinic.pattern({"request": "Refer Sam."})
        except RuntimeError:
            return
    raise AssertionError("a letter without its required line was sent")


def test_only_the_picked_skill_is_loaded():
    pick = says(data=clinic.Pick(skill="referral"))
    line = clinic.SKILLS["referral"]["must"][0]
    with fake_model(clinic, pick, says(line)) as requests:
        clinic.pattern({"request": "Refer Sam."})
    assert line in requests[1]["prompt"]
    assert clinic.SKILLS["recall"]["must"][0] not in requests[1]["prompt"]
