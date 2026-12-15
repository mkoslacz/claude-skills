#!/usr/bin/env python3
"""Count the git processes a test module spawns, and refuse to call a non-measurement zero.

The executable form of the git-process observable emitted with
`docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03`: a future
`outcome-review` runs this module and gets a number in the same units as the emission, or an
error, never a silent `0`.

**Why the recorded recipe was replaced.** It said to put a counting `git` first on `PATH`; a
sibling card then made `tests/__init__.py` prepend its own shim unless the leading entry satisfies
`inherited_git_shim()` (a basename starting `plumbrule-suite-git-`, and `git` an executable
*symlink*). A plain counting directory fails both and the log stays empty: the recipe reported
**0** against an emission of **2,950**, the reading a total elimination would produce (the adapted
`PATH` recipe reports **672**). A reading whose failure is indistinguishable from a perfect fix is
a defect of the finding.

**Why this counts in-process.** A `PATH` shim measures whatever resolves `git` first. This module
counts at the `subprocess.Popen` construction seam inside the interpreter running the tests, which
no entry-point change moves and no other process affects.

**Why it cannot report a zero it did not measure.** Before the tests run it spawns its own `git
--version` canary through the ordinary call path and requires the counter to observe it. It then
requires the loaded modules to collect at least one test, to pass, and to be observed spawning
*something* in the window: a module that replaces `subprocess.Popen` without restoring it leaves a
live canary and a dead window, and a module spawning no process is no subject of a process-count
observable. The guard refuses both rather than report the `0` they share. Any of these raises
`CensusError` and exits `2`; exceeding the target exits `1`; only a proven-live count exits `0`.

**Boundary**: a git process spawned by `os.posix_spawn`, `os.execv` or `os.system` directly, or by
a *child* of this interpreter, is not counted. For the module this observable names every git call
is an in-process `subprocess.run`, and the count is cross-checked against the adapted `PATH`
recipe, which has no such boundary.

The test count travels beside the process count because the two move independently (the same
package cut `tests/test_context_packet.py` from 56 tests to 38).

Usage::

    python3 tools/git_spawn_census.py
    python3 tools/git_spawn_census.py --module tests.test_context_packet --max-processes 1000
    python3 tools/git_spawn_census.py --json
"""

from __future__ import annotations

import argparse
import io
import json
import os
import shlex
import subprocess
import sys
import unittest
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import IO, Any

#: The repository root, derived from this file so the tool runs from any directory.
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

#: The module the observable names. A different module is an argument, not an edit.
DEFAULT_MODULES: tuple[str, ...] = ("tests.test_context_packet",)

#: The target recorded with the finding: at most this many git processes.
DEFAULT_MAX_PROCESSES = 1000

#: The self-proof spawn. `--version` touches no repository and no network.
CANARY_COMMAND: tuple[str, ...] = ("git", "--version")

#: Seconds the canary may take before the census refuses rather than hangs.
CANARY_TIMEOUT_SECONDS = 30.0

EXIT_MEASURED = 0
EXIT_OVER_TARGET = 1
EXIT_NOT_MEASURED = 2


class CensusError(RuntimeError):
    """A run that measured nothing.

    Raised instead of returning a count, because the whole point of this module
    is that an uncounted run must never be reported as `0`.
    """


def _basename_of(candidate: Any) -> str | None:
    """Return the basename of one argv element, or `None` when it is not a path."""

    if isinstance(candidate, bytes):
        candidate = candidate.decode("utf-8", "replace")
    if isinstance(candidate, (str, os.PathLike)):
        return os.path.basename(os.fspath(candidate))
    return None


def invoked_executable(args: Any, executable: Any = None) -> str | None:
    """Return the basename of the program a `Popen` construction will run.

    `executable` wins when given, because it overrides `args[0]`. A string `args`
    is a shell command line, so its first token is the program.
    """

    if executable is not None:
        return _basename_of(executable)
    if isinstance(args, (str, bytes)):
        text = args.decode("utf-8", "replace") if isinstance(args, bytes) else args
        try:
            tokens = shlex.split(text)
        except ValueError:
            return None
        return _basename_of(tokens[0]) if tokens else None
    if isinstance(args, os.PathLike):
        return _basename_of(args)
    try:
        first = next(iter(args))
    except (TypeError, StopIteration):
        return None
    return _basename_of(first)


def is_git_invocation(args: Any, executable: Any = None) -> bool:
    """Whether a `Popen` construction runs a program named `git`."""

    return invoked_executable(args, executable) == "git"


class GitSpawnCounter:
    """Count `git` spawns in this interpreter, at the `Popen` construction seam.

    `subprocess.run`, `check_output`, `check_call`, `call` and a direct `Popen(...)`
    all construct a `Popen`, whichever name they imported it under, so patching the
    constructor sees every one of them. `total` counts every spawn of any program;
    it is what tells a genuinely quiet window apart from a counter that went dead
    inside it.
    """

    def __init__(self) -> None:
        self.git = 0
        self.total = 0
        self._original: Any = None

    def reset(self) -> None:
        self.git = 0
        self.total = 0

    def __enter__(self) -> GitSpawnCounter:
        counter = self
        original = subprocess.Popen.__init__
        self._original = original

        def counting_init(popen_self: Any, args: Any, *rest: Any, **kwargs: Any) -> Any:
            counter.total += 1
            # `executable` is the third positional parameter of `Popen.__init__`
            # after `self`: (args, bufsize, executable).
            executable = kwargs.get("executable")
            if executable is None and len(rest) >= 2:
                executable = rest[1]
            if is_git_invocation(args, executable):
                counter.git += 1
            return original(popen_self, args, *rest, **kwargs)

        subprocess.Popen.__init__ = counting_init  # type: ignore[method-assign,assignment]
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        subprocess.Popen.__init__ = self._original  # type: ignore[method-assign]


@dataclass(frozen=True)
class CensusResult:
    """One proven-live measurement."""

    modules: tuple[str, ...]
    git_processes: int
    tests_run: int
    subprocess_spawns: int

    def as_dict(self) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "modules": list(self.modules),
            "git_processes": self.git_processes,
            "tests_run": self.tests_run,
            "subprocess_spawns": self.subprocess_spawns,
        }


def prove_the_counter_is_live(counter: GitSpawnCounter) -> None:
    """Spawn a known git process and require the counter to have seen it.

    This is what separates "the observable really is zero" from "the counter was
    never invoked", which the recorded `PATH` recipe could not do.
    """

    before = counter.git
    try:
        subprocess.run(
            CANARY_COMMAND,
            capture_output=True,
            check=False,
            timeout=CANARY_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise CensusError(
            f"the census canary {' '.join(CANARY_COMMAND)!r} could not be spawned "
            f"({error}); nothing was measured, so there is no count to report"
        ) from error
    if counter.git <= before:
        raise CensusError(
            f"the census counter did not observe its own {' '.join(CANARY_COMMAND)!r} "
            "canary, so it would have reported 0 for a run it never watched; "
            "an uncounted run is an error, not a zero"
        )


def _load_suite(modules: Sequence[str]) -> unittest.TestSuite:
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for name in modules:
        suite.addTest(loader.loadTestsFromName(name))
    if loader.errors:
        joined = "; ".join(
            str(error).strip().splitlines()[-1] for error in loader.errors
        )
        raise CensusError(
            f"the census could not load {', '.join(modules)}: {joined}; "
            "nothing was measured, so there is no count to report"
        )
    return suite


def run_census(
    modules: Sequence[str] = DEFAULT_MODULES, stream: IO[str] | None = None
) -> CensusResult:
    """Measure the git processes `modules` spawn, or raise `CensusError`.

    Never returns a count it did not watch being produced.
    """

    if not modules:
        raise CensusError("the census was given no module to measure")
    if str(REPOSITORY_ROOT) not in sys.path:
        sys.path.insert(0, str(REPOSITORY_ROOT))
    sink = io.StringIO() if stream is None else stream
    with GitSpawnCounter() as counter:
        prove_the_counter_is_live(counter)
        counter.reset()
        suite = _load_suite(modules)
        result = unittest.TextTestRunner(stream=sink, verbosity=1).run(suite)
        git_processes = counter.git
        subprocess_spawns = counter.total
    if result.testsRun == 0:
        raise CensusError(
            f"{', '.join(modules)} collected no tests, so the run counted nothing; "
            "an uncounted run is an error, not a zero"
        )
    if not result.wasSuccessful():
        raise CensusError(
            f"{', '.join(modules)} did not pass "
            f"({len(result.failures)} failed, {len(result.errors)} errored); "
            "a run that stops early spawns an unrepresentative number of processes, "
            "so there is no comparable count to report"
        )
    if subprocess_spawns == 0:
        raise CensusError(
            f"the counter observed no spawn of any program while {', '.join(modules)} "
            f"ran {result.testsRun} tests, although its canary was seen; either the "
            "counter was displaced inside the measured window or the module spawns "
            "nothing at all, and neither is a measurement of a process count"
        )
    return CensusResult(
        modules=tuple(modules),
        git_processes=git_processes,
        tests_run=result.testsRun,
        subprocess_spawns=subprocess_spawns,
    )


def format_report(result: CensusResult, max_processes: int) -> str:
    """The human reading: both numbers, their units, and the verdict."""

    met = "met" if result.git_processes <= max_processes else "NOT met"
    return "\n".join(
        (
            f"module(s): {', '.join(result.modules)}",
            f"git processes: {result.git_processes}",
            f"tests run: {result.tests_run}",
            f"subprocess spawns observed: {result.subprocess_spawns}",
            f"target: at most {max_processes} git processes — {met}",
        )
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Count the git processes a test module spawns, in this process, and "
            "report the module's test count beside it. An uncounted run exits 2."
        )
    )
    parser.add_argument(
        "--module",
        dest="modules",
        action="append",
        default=None,
        help=(
            "dotted test module to measure; repeatable "
            f"(default {', '.join(DEFAULT_MODULES)})"
        ),
    )
    parser.add_argument(
        "--max-processes",
        type=int,
        default=DEFAULT_MAX_PROCESSES,
        help=(
            "the target recorded with the finding; exceeding it exits 1 "
            f"(default {DEFAULT_MAX_PROCESSES})"
        ),
    )
    parser.add_argument(
        "--json", action="store_true", help="emit one stdout-only JSON object"
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="discard the measured run's own unittest output",
    )
    args = parser.parse_args(argv)
    modules = tuple(args.modules) if args.modules else DEFAULT_MODULES
    # The measured run's own progress goes to stderr so stdout carries only the
    # reading; `--quiet` discards it entirely.
    stream: IO[str] = io.StringIO() if args.quiet else sys.stderr
    try:
        result = run_census(modules, stream)
    except CensusError as error:
        if args.json:
            print(
                json.dumps(
                    {"schema_version": 1, "measured": False, "error": str(error)},
                    sort_keys=True,
                )
            )
        else:
            print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_NOT_MEASURED
    if args.json:
        payload = result.as_dict()
        payload["measured"] = True
        payload["max_processes"] = args.max_processes
        payload["within_target"] = result.git_processes <= args.max_processes
        print(json.dumps(payload, sort_keys=True))
    else:
        print(format_report(result, args.max_processes))
    return (
        EXIT_MEASURED
        if result.git_processes <= args.max_processes
        else EXIT_OVER_TARGET
    )


if __name__ == "__main__":
    raise SystemExit(main())
