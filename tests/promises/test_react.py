"""The promise: the loop is told when it reads the same record again."""

from agentic_patterns.patterns import p34_react as pharmacy
from agentic_patterns.testing import calls, fake_model, says


def test_second_read_of_a_record_is_flagged():
    seen: set[str] = set()
    records = {"RUN-1": "Driver log is LOG-1."}
    assert pharmacy.observe(records, "RUN-1", seen) == "Driver log is LOG-1."
    assert "already read" in pharmacy.observe(records, "RUN-1", seen)


def test_loop_reads_each_result_before_the_next_lookup():
    case = {"start": "ORD-1", "records": {"ORD-1": "Run RUN-1.", "RUN-1": "In LOCKER-1."}}
    replies = calls("lookup", record_id="RUN-1"), says("ANSWER: LOCKER-1")
    with fake_model(pharmacy, *replies) as requests:
        answer = pharmacy.pattern(case)
    assert answer == "ANSWER: LOCKER-1"
    assert "In LOCKER-1." in str(requests[1]["messages"])
