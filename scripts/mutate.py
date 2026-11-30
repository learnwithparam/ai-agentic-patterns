"""Break each pattern's guard and require its promise test to fail.

A pattern names its guard (GUARD = "function_name") and what a broken one does
(BROKEN = "return []"). The broken copy lives in memory only; no file is changed.
"""

import ast
import contextlib
import importlib.util
import os
import sys
import types

from common import code_path, name, test_path
from page_shape import constant

from agentic_patterns import patterns as package


@contextlib.contextmanager
def silenced():
    """A broken guard prints errors on purpose, also from child processes, so hide them."""
    sys.stdout.flush()
    sys.stderr.flush()
    kept = os.dup(1), os.dup(2)
    with open(os.devnull, "w") as nowhere:
        os.dup2(nowhere.fileno(), 1)
        os.dup2(nowhere.fileno(), 2)
        try:
            yield
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(kept[0], 1)
            os.dup2(kept[1], 2)
            os.close(kept[0])
            os.close(kept[1])


def broken_module(entry, guard: str, body: str) -> types.ModuleType:
    tree = ast.parse(code_path(entry).read_text())
    target = next(
        (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == guard), None
    )
    if target is None:
        raise ValueError(f"GUARD names {guard!r}, which is not a function in the file")
    target.body = ast.parse(f"def broken():\n    {body}").body[0].body
    module = types.ModuleType(f"{package.__name__}.{entry.module}")
    module.__file__ = str(code_path(entry))
    sys.modules[module.__name__] = module
    setattr(package, entry.module, module)
    exec(compile(ast.fix_missing_locations(tree), module.__file__, "exec"), module.__dict__)
    return module


def run_tests(entry) -> list[str]:
    """Run the promise tests as plain functions. Returns the names that failed."""
    spec = importlib.util.spec_from_file_location(f"broken_{entry.module}", test_path(entry))
    tests = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tests)
    failed = []
    for label in dir(tests):
        if label.startswith("test_"):
            try:
                getattr(tests, label)()
            except Exception:
                failed.append(label)
    return failed


def entry_problem(entry) -> str | None:
    guard, body = constant(entry, "GUARD"), constant(entry, "BROKEN")
    if not guard or not body:
        return "set GUARD and BROKEN so the promise can be proven"
    real = sys.modules.pop(f"{package.__name__}.{entry.module}", None)
    try:
        with silenced():
            broken_module(entry, guard, body)
            failed = run_tests(entry)
        if not failed:
            return f"no promise test fails when `{guard}` is broken"
    except Exception as error:
        return f"{type(error).__name__}: {error}"
    finally:
        sys.modules.pop(f"{package.__name__}.{entry.module}", None)
        if hasattr(package, entry.module):
            delattr(package, entry.module)
        if real:
            sys.modules[real.__name__] = real
            setattr(package, entry.module, real)
    return None


def problems(entries) -> list[str]:
    return [
        f"{name(code_path(e))}: {problem}"
        for e in entries
        if code_path(e).exists() and test_path(e).exists() and (problem := entry_problem(e))
    ]
