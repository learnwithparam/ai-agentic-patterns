"""Every flow diagram renders and shows what happens when something goes wrong."""

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from common import mermaid_blocks, name, page_path, section
from page_shape import PICTURE

CLI = "@mermaid-js/mermaid-cli@11.6.0"
FAILURE = re.compile(
    r"\b(refus\w*|den(y|ied)|block\w*|reject\w*|fail\w*|held|hold|stop\w*|withh\w*|403|401|"
    r"timeout|expired|not allowed|cannot)\b",
    re.I,
)


def has_failure_path(block: str) -> bool:
    if re.search(r"^\s*(alt|else|break)\b", block, re.M):
        return True
    arrows = (line for line in block.split("\n") if re.search(r"->>|-->>|-x|--x", line))
    return any(FAILURE.search(line) for line in arrows)


def renderer() -> list[str] | None:
    if shutil.which("mmdc"):
        return ["mmdc"]
    if shutil.which("npx"):
        return ["npx", "-y", "-p", CLI, "mmdc"]
    return None


def render_problems(blocks: list[tuple[str, str]]) -> list[str]:
    command = renderer()
    if command is None:
        return ["no diagram renderer: install Node so `npx` exists"] if os.getenv("CI") else []
    with tempfile.TemporaryDirectory() as folder:
        config = Path(folder) / "puppeteer.json"
        config.write_text(json.dumps({"args": ["--no-sandbox"]}))
        source = Path(folder) / "all.md"
        source.write_text("\n".join(f"```mermaid\n{block}```\n" for _, block in blocks))
        done = subprocess.run(
            [*command, "-q", "-p", str(config), "-i", str(source), "-o", f"{folder}/out.md"],
            capture_output=True, text=True, timeout=600,
        )
        if done.returncode == 0:
            return []
        pages = ", ".join(sorted({page for page, _ in blocks}))
        reason = " ".join(done.stderr.split())[:300]
        return [f"a diagram does not render (one of: {pages}): {reason}"]


def problems(entries) -> list[str]:
    found, blocks = [], []
    for entry in entries:
        path = page_path(entry)
        if not path.exists():
            continue
        flow = mermaid_blocks(section(path.read_text(), PICTURE))
        sequences = [b for b in flow if b.lstrip().startswith("sequenceDiagram")]
        if not sequences:
            found.append(f'{name(path)}: "Picture & Mental Model" needs a sequence diagram')
        elif not all(has_failure_path(b) for b in sequences):
            found.append(f"{name(path)}: the diagram shows only the happy path")
        blocks += [(name(path), b) for b in mermaid_blocks(path.read_text())]
    return found + (render_problems(blocks) if blocks else [])
