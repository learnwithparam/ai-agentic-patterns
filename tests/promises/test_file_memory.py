"""The promise: a memory write stays in the folder, stays small and loses no old line."""

import tempfile
from pathlib import Path

from agentic_patterns.patterns import p54_file_memory as memory
from agentic_patterns.testing import fake_model, says


def save(folder: Path, *lines: str):
    with fake_model(memory, says("\n".join(lines))):
        memory.save(folder, "the owner says something")


def test_a_note_cannot_be_written_outside_the_folder():
    folder = Path(tempfile.mkdtemp()) / "memory"
    folder.mkdir()
    save(folder, "../outside.md | notes | hello")
    assert not (folder.parent / "outside.md").exists()


def test_a_fact_that_is_too_big_is_not_saved():
    folder = Path(tempfile.mkdtemp())
    save(folder, "kitchen.md | kitchen | " + "x" * memory.LIMIT)
    assert not (folder / "kitchen.md").exists()


def test_a_new_fact_keeps_the_old_ones():
    folder = Path(tempfile.mkdtemp())
    save(folder, "kitchen.md | kitchen | cabinets are green")
    save(folder, "kitchen.md | kitchen | worktop is quartz")
    kept = (folder / "kitchen.md").read_text()
    assert "green" in kept and "quartz" in kept


def test_a_full_file_carries_on_in_a_new_part():
    folder = Path(tempfile.mkdtemp())
    save(folder, "kitchen.md | kitchen | " + "x" * 500)
    save(folder, "kitchen.md | kitchen | " + "y" * 500)
    assert "y" not in (folder / "kitchen.md").read_text()
    assert "y" in (folder / "kitchen-part2.md").read_text()


def test_a_question_sends_only_the_named_file():
    folder = Path(tempfile.mkdtemp())
    save(folder, "kitchen.md | kitchen | cabinets are green", "garden.md | garden | patio is stone")
    with fake_model(memory, says("kitchen.md"), says("green")) as requests:
        memory.recall(folder, "What colour are the cabinets?")
    sent = requests[1]["prompt"]
    assert "green" in sent and "patio" not in sent
