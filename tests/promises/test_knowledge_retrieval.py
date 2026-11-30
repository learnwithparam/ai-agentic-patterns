"""The promise: an answer from a section that was never sent is not shown."""

from agentic_patterns.patterns import p14_knowledge_retrieval as policy
from agentic_patterns.testing import fake_model, says


def test_made_up_section_is_refused():
    made_up = says(data=policy.Answer(section="Pets at work", value="3"))
    with fake_model(policy, made_up):
        reply = policy.ask_with("Can I bring a dog?", policy.retrieve("carry over days"))
    assert reply == policy.UNSURE


def test_sent_section_is_shown():
    good = says(data=policy.Answer(section="Carry over", value="6"))
    with fake_model(policy, good):
        reply = policy.ask_with("carry over?", policy.retrieve("carry over days"))
    assert reply.startswith("6")
