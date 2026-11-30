"""The promise: copy with a missing part is never published."""

from agentic_patterns.patterns import p03_parallelization as parallel
from agentic_patterns.testing import fake_model, says


def test_empty_part_is_written_again():
    replies = [says("")] + [says("copy")] * 5 + [says("second try")]
    with fake_model(parallel, *replies) as requests:
        made = parallel.pattern({"dish": "soup"})
    assert all(made["copy"].values())
    assert len(requests) == 7


def test_part_that_stays_empty_stops_the_publish():
    with fake_model(parallel, *[says("")] * 12):
        try:
            parallel.pattern({"dish": "soup"})
        except RuntimeError:
            return
    raise AssertionError("empty copy was published")
