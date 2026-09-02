"""Shared Node-major resolver for Python tests that shell out to `node` (IMPL-10, CR-07).

CLAUDE.md's gate block names a Node precondition, but before this module existed four
Python subprocess sites resolved whatever `node` happened to be ambient on `PATH` — one of
them by prepending a hardcoded `/opt/homebrew/opt/node@22/bin` that does not exist on this
machine, so the prepend was a silent no-op. This module makes the precondition
self-enforcing: every caller resolves through `resolve_supported_node`, which fails on a
present-but-unsupported major and skips only when `node` is altogether absent — the
legitimate off-platform case.

IMPL-29 splits the one constraint that used to serve two purposes. The native-coverage
ratchet still needs exactly one major, because V8 branch counters drift between majors and
this repository's recorded floors sit at zero margin; that single value now lives alone in
`design-prototype/tools/quality/run-node-coverage.js` as `COVERAGE_MEASUREMENT_MAJOR`.
Nothing this module gates measures a branch counter — it shells out to `node` to run
generators and parsers — so the Python suite resolves against a *set* of supported majors
instead, agreeing with what `design-prototype/tools/package.json` declares in `engines`.

The parser, the fail-closed order (parse, then decide, before any side effect) and the
named-code message shape are still borrowed from that runner.

The module name is deliberately not `test_*`, so `unittest discover`'s default `test*.py`
pattern never collects it as a test module in its own right — it is a support helper
imported by tests, the same convention `tests/support.py` documents for itself.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import unittest


# The supported set is enumerated, never derived from the `>=` floor `engines.node`
# declares. A floor admits a major purely for being numerically above it, which would
# admit the end-of-life 25 line; membership here is a claim that the major is one an
# operator can reasonably be holding, which is a support decision rather than arithmetic.
#
# Each member is its own named constant rather than a bare literal inside a set display,
# because the published observable for this constraint reads the majors this file admits
# out of its source. A set display it could not see would report the gate as still
# admitting a single major while the resolver admitted three. Building
# `SUPPORTED_NODE_MAJORS` from the constants is what keeps the two from ever disagreeing.
ENGINES_FLOOR_REQUIRED_NODE_MAJOR = 22
ACTIVE_LTS_REQUIRED_NODE_MAJOR = 24
CURRENT_RELEASE_REQUIRED_NODE_MAJOR = 26

SUPPORTED_NODE_MAJORS: frozenset[int] = frozenset(
    {
        ENGINES_FLOOR_REQUIRED_NODE_MAJOR,
        ACTIVE_LTS_REQUIRED_NODE_MAJOR,
        CURRENT_RELEASE_REQUIRED_NODE_MAJOR,
    }
)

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


def resolve_supported_node(
    *, version_output: str | None = None, node_path: str | None = None
) -> str:
    """Return a `node` executable whose major is in `SUPPORTED_NODE_MAJORS`.

    Skips only when no `node` is on `PATH` at all — the legitimate off-platform case this
    branch exists for. When `node` is present with an unsupported major, this **fails**
    rather than skips: the operator meant to run the suite, ambient `node` is what is
    wrong, and a silent skip on such a host let a suite with fewer collected tests still
    print `OK`. An unparseable version is unsupported, not supported-by-default, because
    `node_major` returns `None` and `None` is in no supported set. Each branch carries its
    own named code so the failure mode is greppable.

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
    if major not in SUPPORTED_NODE_MAJORS:
        raise AssertionError(
            f"NODE_RUNTIME_WRONG_MAJOR: resolved node major {major!r}; "
            f"the Python suite's Node shell-outs support "
            f"{sorted(SUPPORTED_NODE_MAJORS)}"
        )
    return executable


# Transitional alias, and the same object rather than a second resolver.
# `tests/test_design_prototype_product_contract.py` and
# `tests/test_prototype_delivery_handoff_contract.py` import this name, and IMPL-29's
# declared file scope covers neither module, so their two call sites are renamed by
# whoever next owns them. Dropping the alias here without that edit would break both
# modules at import.
resolve_node_22 = resolve_supported_node
