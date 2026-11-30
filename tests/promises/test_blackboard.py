"""The promise: only a post that quotes a log line reaches the board."""

from agentic_patterns.patterns import p36_blackboard as farm
from agentic_patterns.testing import fake_model, says

LOGS = "06:10 pump started\n06:12 pressure zero"


def finding(part, status, evidence):
    return farm.Finding(part=part, status=status, evidence=evidence)


def test_a_claim_with_no_log_line_is_not_posted():
    board = []
    new = farm.accept(board, [finding("pump", "broken", "it feels broken")], LOGS)
    assert new == []
    assert board == []


def test_a_claim_that_quotes_a_time_is_posted_once():
    board = []
    post = finding("pump", "broken", "06:12 pressure zero")
    assert farm.accept(board, [post], LOGS) == [post]
    assert farm.accept(board, [post], LOGS) == []
    assert board == [post]


def test_an_expert_reads_the_board():
    board = [finding("pump", "broken", "06:12 pressure zero")]
    with fake_model(farm, says(data=farm.Report(findings=[]))) as requests:
        farm.ask_expert("water", LOGS, board)
    assert "06:12" in str(requests[0])
