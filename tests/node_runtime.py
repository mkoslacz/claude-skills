"""Shared Node-major resolver for Python tests that shell out to `node` (IMPL-10, CR-07).

CLAUDE.md makes Node 22 mandatory for the documented gate block, but before this module
existed four Python subprocess sites resolved whatever `node` happened to be ambient on
`PATH` — one of them by prepending a hardcoded `/opt/homebrew/opt/node@22/bin` that does
not exist on this machine, so the prepend was a silent no-op. This module makes the
precondition self-enforcing: every caller resolves through `resolve_node_22`, which fails
off major 22 and skips only when `node` is altogether absent — the legitimate off-platform
case — following `design-prototype/tools/quality/run-node-coverage.js`'s own
`REQUIRED_NODE_MAJOR` constant, its regex major parser returning `None` on garbage, and its
guard called before any side effect with a named-code message.

The module name is deliberately not `test_*`, so `unittest discover`'s default `test*.py`
pattern never collects it as a test module in its own right — it is a support helper
imported by tests, the same convention `tests/support.py` documents for itself.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import unittest


REQUIRED_NODE_MAJOR = 22

# Mirrors `nodeMajor` in `design-prototype/tools/quality/run-node-coverage.js`: digits at
# the start of the string (an optional leading `v` stripped first), followed by `.` or the
# end of the string. Garbage and an empty string both resolve to `None`, never a raise —
# the parser reports, it does not decide what to do about what it finds.
_MAJOR_RE = re.compile(r"^(\d+)(?:\.|$)")


def node_major(version: str) -> int | None:
    """The major version number from `node --version`-shaped text, or `None`.

    Accepts a leading `v` (`node --version`'s own output) and a bare number
    (`node -p process.versions.node.split('.')[0]`), so callers can inject either shape.
    """
    text = str(version).strip()
    if text.startswith("v"):
        text = text[1:]
    match = _MAJOR_RE.match(text)
    return int(match.group(1)) if match else None


def resolve_node_22(
    *, version_output: str | None = None, node_path: str | None = None
) -> str:
    """Return a `node` executable resolved to exactly `REQUIRED_NODE_MAJOR`.

    Skips only when no `node` is on `PATH` at all — the legitimate off-platform case this
    branch exists for. When `node` is present with the wrong major, this now **fails**
    rather than skips: the operator meant to run the suite, ambient `node` is what is wrong,
    and a silent skip on a wrong-major host let a suite with fewer collected tests still
    print `OK`. Each branch carries its own named code so the failure mode is greppable.

    `version_output` and `node_path` are the injection seam for testing both branches
    without depending on, or shelling out to, the host's actual Node installation.
    """
    executable = node_path if node_path is not None else shutil.which("node")
    if executable is None:
        raise unittest.SkipTest(
            "NODE_RUNTIME_ABSENT: no `node` executable found on PATH"
        )

    if version_output is None:
        completed = subprocess.run(
            [executable, "--version"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        version_output = completed.stdout

    major = node_major(version_output)
    if major != REQUIRED_NODE_MAJOR:
        raise AssertionError(
            f"NODE_RUNTIME_WRONG_MAJOR: resolved node major {major!r}; "
            f"the Python suite's Node shell-outs require exactly {REQUIRED_NODE_MAJOR}"
        )
    return executable
