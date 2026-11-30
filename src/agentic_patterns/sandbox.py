"""Run model-written code in a child process with limits.

This stops accidents, not attackers. For hostile code use a container or a virtual machine.
"""

import ast
import subprocess
import sys
import tempfile
from dataclasses import dataclass

ALLOWED_IMPORTS = {
    "collections",
    "datetime",
    "decimal",
    "functools",
    "itertools",
    "json",
    "math",
    "re",
    "statistics",
    "string",
}
BANNED_NAMES = {
    "__builtins__",
    "__import__",
    "breakpoint",
    "compile",
    "eval",
    "exec",
    "getattr",
    "globals",
    "input",
    "open",
    "vars",
}


@dataclass
class Run:
    ok: bool
    output: str
    error: str = ""


def problems(code: str) -> list[str]:
    """Why this code may not run. An empty list means it may."""
    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return [f"syntax error: {error.msg}"]
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [a.name for a in node.names if a.name.split(".")[0] not in ALLOWED_IMPORTS]
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                found.append(node.module or "relative import")
        elif isinstance(node, ast.Name) and node.id in BANNED_NAMES:
            found.append(node.id)
        elif isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            found.append(node.attr)
    return [f"not allowed: {name}" for name in found]


def run(code: str, prelude: str = "", timeout: float = 5.0) -> Run:
    """Check the code, then run it. The prelude is trusted code, such as tool functions."""
    refused = problems(code)
    if refused:
        return Run(False, "", "; ".join(refused))
    with tempfile.TemporaryDirectory() as folder:
        try:
            done = subprocess.run(
                [sys.executable, "-I", "-c", f"{prelude}\n{code}"],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=folder,
                env={},
            )
        except subprocess.TimeoutExpired:
            return Run(False, "", f"timed out after {timeout} seconds")
    if done.returncode:
        return Run(False, done.stdout, done.stderr.strip().splitlines()[-1])
    return Run(True, done.stdout)
