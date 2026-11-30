"""The promise: the same news reaches a farmer once, even after a lost reply."""

from agentic_patterns.patterns import p58_outbox as box


def frost(level="act now"):
    return box.Triage(level=level, text="Frost is coming.")


def test_repeated_forecast_makes_one_text():
    outbox, gateway = box.open_store("outbox", box.SCHEMA), box.Gateway(lost_replies=[])
    for hour in (23, 24):
        box.enqueue(outbox, hour, "North Valley", "frost", frost())
        box.flush(outbox, hour, gateway)
    assert gateway.delivered == [("North Valley", "frost", 23)]


def test_lost_reply_does_not_send_twice():
    outbox, gateway = box.open_store("outbox", box.SCHEMA), box.Gateway(lost_replies=[1])
    box.enqueue(outbox, 3, "East Orchard", "frost", frost())
    box.flush(outbox, 3, gateway)
    box.flush(outbox, 4, gateway)
    assert len(gateway.delivered) == 1
    assert gateway.calls == 2


def test_heads_up_at_night_waits_for_morning():
    assert box.send_time("heads up", 22) == 31
    assert box.send_time("act now", 22) == 22
    assert box.send_time("ignore", 9) is None
