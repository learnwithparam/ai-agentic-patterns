"""The promise: a memory write stays in the folder, stays small and loses nothing unread."""

import tempfile
from pathlib import Path

from agentic_patterns.patterns import p54_file_memory as memory
from agentic_patterns.testing import calls, fake_model, says


def write(filename: str, text: str):
    return calls("write_file", filename=filename, about="notes", text=text)


def run_session(folder: Path, *replies):
    with fake_model(memory, *replies, says("done")):
        memory.session(folder, "save this")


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
