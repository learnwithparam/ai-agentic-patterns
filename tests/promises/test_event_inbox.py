"""The promise: an alert sent twice is handled once, and no stored alert is lost."""

from agentic_patterns.patterns import p56_event_inbox as inbox_pattern
from agentic_patterns.store import open_store
from agentic_patterns.testing import fake_model, says

FIRST = inbox_pattern.alert("a1", "21:15", "C02", "door opened")


def new_inbox():
    return open_store("inbox", inbox_pattern.SCHEMA)


def test_resent_alert_is_stored_once():
    inbox = new_inbox()
    inbox_pattern.accept(inbox, FIRST)
    inbox_pattern.accept(inbox, FIRST)
    assert len(inbox_pattern.next_batch(inbox)) == 1


def test_alert_stays_pending_when_its_run_fails():
    inbox = new_inbox()
    inbox_pattern.accept(inbox, FIRST)
    with fake_model(inbox_pattern):
        try:
            inbox_pattern.work(inbox, [])
        except AssertionError:
            pass
    action = inbox_pattern.Decision(action="call the manager")
    sent: list = []
    with fake_model(inbox_pattern, says(data=action)):
        inbox_pattern.work(inbox, sent)
    assert sent == [("C02", "call the manager")]
    assert inbox_pattern.next_batch(inbox) == []
