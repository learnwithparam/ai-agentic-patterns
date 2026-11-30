"""The promise: a memory write stays in the folder, stays small and loses nothing unread."""

import tempfile
from pathlib import Path

from agentic_patterns.patterns import p54_file_memory as memory
from agentic_patterns.testing import calls, fake_model, says


def write(filename: str, text: str):
    return calls("write_file", filename=filename, about="notes", text=text)


def run_session(folder: Path, *replies):
    with fake_model(memory, *replies, says("done")):
        memory.session(folder, "save this", memory.TOOLS)


def test_a_note_cannot_be_written_outside_the_folder():
    folder = Path(tempfile.mkdtemp()) / "memory"
    folder.mkdir()
    run_session(folder, write("../outside.md", "hello"))
    assert not (folder.parent / "outside.md").exists()


def test_a_note_that_is_too_big_is_not_saved():
    folder = Path(tempfile.mkdtemp())
    run_session(folder, write("kitchen.md", "x" * (memory.LIMIT + 1)))
    assert not (folder / "kitchen.md").exists()


def test_a_note_is_not_replaced_before_it_is_read():
    folder = Path(tempfile.mkdtemp())
    run_session(folder, write("kitchen.md", "cabinets are green"))
    run_session(folder, write("kitchen.md", "worktop is quartz"))
    assert "green" in (folder / "kitchen.md").read_text()
    read = calls("read_file", filename="kitchen.md")
    run_session(folder, read, write("kitchen.md", "cabinets green, worktop quartz"))
    assert "quartz" in (folder / "kitchen.md").read_text()


def add(filename: str, text: str):
    return calls("add_notes", filename=filename, about="notes", text=text)


def test_adding_keeps_old_lines_and_does_not_count_as_reading():
    folder = Path(tempfile.mkdtemp())
    run_session(folder, add("kitchen.md", "cabinets are green"))
    run_session(folder, add("kitchen.md", "sink is white"), write("kitchen.md", "worktop"))
    kept = (folder / "kitchen.md").read_text()
    assert "green" in kept and "white" in kept and "worktop" not in kept


def test_adding_cannot_push_a_file_over_the_limit():
    folder = Path(tempfile.mkdtemp())
    run_session(folder, add("kitchen.md", "x" * 500))
    run_session(folder, add("kitchen.md", "y" * 500))
    assert "y" not in (folder / "kitchen.md").read_text()
