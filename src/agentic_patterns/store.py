"""State that survives a restart, in one SQLite file."""

import sqlite3
import tempfile
from pathlib import Path


def open_store(name: str, schema: str, folder: Path | None = None) -> sqlite3.Connection:
    """Open <folder>/<name>.sqlite and create its tables. No folder means a fresh temp one."""
    folder = folder or Path(tempfile.mkdtemp(prefix="patterns-"))
    folder.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(folder / f"{name}.sqlite")
    connection.row_factory = sqlite3.Row
    connection.executescript(schema)
    return connection
