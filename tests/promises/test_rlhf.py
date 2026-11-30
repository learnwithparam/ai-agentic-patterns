"""The promise: a judge that cannot predict unseen picks does not steer the writing."""

from agentic_patterns.patterns import p44_rlhf as optician
from agentic_patterns.testing import fake_model, says

PATIENT = optician.PRACTICE[0]
GOOD = f"Joan, your eye test is Mon 1 April. Book: {optician.PHONE}. Reply STOP to opt out."
BAD = "Come in! " * 30


def pair():
    return (optician.features(GOOD, PATIENT), optician.features(BAD, PATIENT))


def test_the_judge_learns_which_draft_was_picked():
    judge = optician.train_judge([pair()])
    winner, loser = pair()
    assert optician.value(judge, winner) > optician.value(judge, loser)


def test_a_judge_that_gets_unseen_picks_wrong_is_refused():
    judge = optician.train_judge([pair()])
    winner, loser = pair()
    assert optician.usable(judge, [(winner, loser)])
    assert not optician.usable(judge, [(loser, winner)])
    assert not optician.usable(judge, [])


def test_the_policy_moves_to_the_style_the_judge_scores_well():
    drafts = [{style: GOOD if style == "short" else BAD for style in optician.STYLES}
              for _ in optician.PRACTICE]
    odds = optician.train_policy(optician.train_judge([pair()]), drafts)
    assert max(odds, key=odds.get) == "short"


def test_with_nothing_to_learn_from_the_plain_style_is_used():
    case = {"patients": [PATIENT]}
    count = len(optician.PRACTICE) * len(optician.STYLES) + 1
    with fake_model(optician, *[says(GOOD)] * count) as requests:
        sent = optician.pattern(case)
    assert sent == [GOOD]
    assert requests[-1]["prompt"].split("\n")[-2] == optician.STYLES["plain"]
