#!/usr/bin/env python3
"""Run the published Python gate's test suite as one OS process per test module.

`unittest discover -s tests -t .` runs 1,750 tests in a single process, and the
measurement that produced this module put that at 2,162 s wall clock
(`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-01`).
Almost none of that is Python: this suite's tests spawn `git`, `node`, `npm` and
whole nested `unittest` runs, so the single process spends its time waiting on
children it launched one at a time while every other core idles.

The cutover is deliberately narrow. Discovery is the same set `unittest discover`
collects, each module runs in its own interpreter under `coverage run --branch`,
and the four published floors are still reported from **one** dataset — every
child writes a shard named after its own module and `coverage combine` unions
them. Naming the shards is what makes a lost worker a refusal rather than a
quiet floor drop: a run that silently dropped one module's data would report a
lower coverage percentage for exactly the modules that module covers, which is
indistinguishable from a real regression. `missing_shards` names the module
instead.

What this module does not do: it selects no tests, skips nothing, retries
nothing, and keeps no state between runs. It is the serial command's replacement
and nothing else.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

# `python tools/concurrent_test_run.py` puts only `tools/` on `sys.path`; make
# the repository package importable for the same direct CLI and module routes.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.gate_depth import GateDepthRefused, modules_for_depth
from tools.lifecycle_gate_dispatch import GATE_SCOPE_ENVIRONMENT

#: `unittest discover`'s own default pattern. Discovery here must collect the
#: same set the serial command did, so the pattern is the loader's, not a
#: narrower `test_*.py` that would silently drop a differently named module.
DISCOVER_PATTERN = "test*.py"

#: Seconds one module may run before it is killed and the run fails naming it.
#: The serial command had no bound at all; this is the weaker half of a bound
#: (it reaps the module's own process, not a grandchild it orphaned) and still
#: strictly more than none.
MODULE_TIMEOUT_SECONDS = 1800.0

#: Default location for the persisted per-module timing log, kept outside the
#: repository per this project's own rule on generated caches.
DEFAULT_TIMING_LOG = (
    Path(os.environ.get("XDG_STATE_HOME") or (Path.home() / ".local" / "state"))
    / "plumbrule"
    / "gate-timings.jsonl"
)

_RAN_TESTS = re.compile(r"^Ran (\d+) tests? in ", re.MULTILINE)

#: `unittest`'s own per-failure summary line, printed once per failing test —
#: never a traceback line, never a timing line, so this is exactly the part
#: of a module's output that names *which* test broke rather than *how long*
#: it took.
_RECORD_LINE = re.compile(r"^(?:FAIL|ERROR): .+$", re.MULTILINE)

#: Tracks how many module children are currently running, so each module can
#: record how many siblings it started alongside.
_INFLIGHT_LOCK = threading.Lock()
_INFLIGHT_COUNT = 0


def _load_average() -> float | None:
    """The one-minute load average, or `None` on a platform without one."""

    try:
        return os.getloadavg()[0]
    except (AttributeError, OSError):  # pragma: no cover - platform-dependent
        return None


@dataclass(frozen=True)
class ModuleResult:
    """One module's outcome: what it returned, how long it took, what it said."""

    module: str
    returncode: int
    seconds: float
    output: str
    load_before: float | None = None
    load_after: float | None = None
    cpu_seconds: float | None = None
    cpu_count: int | None = None
    inflight_at_start: int | None = None

    @property
    def ok(self) -> bool:
        return self.returncode == 0

    @property
    def tests(self) -> int:
        """Tests the child reported running, summed over its `Ran N tests` lines."""

        return sum(int(count) for count in _RAN_TESTS.findall(self.output))


def discover_modules(root: Path) -> list[str]:
    """Every test module `unittest discover -s tests -t .` would collect.

    Ordered largest source file first. No per-module timing is recorded anywhere
    in this repository, and a hand-maintained list of "the slow ones" is exactly
    the literal this project treats as a regression smell — file size is the one
    ordering signal derived from the tree itself, and putting the big modules in
    front is what keeps the tail from being one long module finishing alone.
    """

    package = root / "tests"
    paths = sorted(package.glob(DISCOVER_PATTERN))
    paths.sort(key=lambda path: path.stat().st_size, reverse=True)
    return [f"{package.name}.{path.stem}" for path in paths]


def data_file(root: Path) -> Path:
    """The dataset the four published floors are reported from.

    `COVERAGE_FILE` wins when it is set — the CI job points it at the runner's
    temporary directory, and shards written next to a different file would then
    never be combined into the one the floors read.
    """

    configured = os.environ.get("COVERAGE_FILE")
    return Path(configured).resolve() if configured else (root / ".coverage")


def shard_file(root: Path, module: str) -> Path:
    """Where one module's coverage data lands, named after the module.

    The suffix keeps `coverage combine`'s own `<data file>.*` glob, so combining
    needs no arguments, while the name keeps the module identifiable — that is
    the whole reason a lost shard can be reported by name.
    """

    base = data_file(root)
    return base.with_name(f"{base.name}.{module.replace('.', '_')}")


def child_command(module: str, *, python: str = sys.executable) -> list[str]:
    """The exact argv one module's process runs."""

    return [python, "-m", "coverage", "run", "--branch", "-m", "unittest", module]


def child_environment(root: Path, module: str) -> dict[str, str]:
    """This process's environment with the module's own shard selected.

    `GATE_SCOPE_ENVIRONMENT` is dropped before the shard override below: this
    is the whole-tree run, the one selection that must never be narrowed by
    ambient state, and this variable narrows by design when the dispatcher
    sets it for one child — so an operator who exported it in the parent
    shell must not have it silently inherited here.
    """

    environment = dict(os.environ)
    environment.pop(GATE_SCOPE_ENVIRONMENT, None)
    environment["COVERAGE_FILE"] = str(shard_file(root, module))
    return environment


def clear_shards(root: Path) -> None:
    """Delete every shard left behind by an earlier run.

    Without this a stale shard from a previous run satisfies the missing-shard
    check for a module that failed to write one this time, which is precisely
    the silent floor drop the check exists to catch.
    """

    base = data_file(root)
    for stale in sorted(base.parent.glob(f"{base.name}.*")):
        stale.unlink()


def run_module(root: Path, module: str, *, timeout: float) -> ModuleResult:
    """Run one module in its own interpreter and return what it did."""

    global _INFLIGHT_COUNT
    with _INFLIGHT_LOCK:
        inflight_at_start = _INFLIGHT_COUNT
        _INFLIGHT_COUNT += 1

    load_before = _load_average()
    cpu_before = time.process_time()
    started = time.monotonic()
    try:
        try:
            completed = subprocess.run(
                child_command(module),
                cwd=root,
                env=child_environment(root, module),
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as expired:
            elapsed = time.monotonic() - started
            partial = expired.output or ""
            if isinstance(partial, bytes):  # pragma: no cover - text=True keeps str
                partial = partial.decode("utf-8", "replace")
            return ModuleResult(
                module=module,
                returncode=-1,
                seconds=elapsed,
                output=f"{partial}\nTIMEOUT: killed after {timeout:g}s",
                load_before=load_before,
                load_after=_load_average(),
                cpu_seconds=time.process_time() - cpu_before,
                cpu_count=os.cpu_count(),
                inflight_at_start=inflight_at_start,
            )
        return ModuleResult(
            module=module,
            returncode=completed.returncode,
            seconds=time.monotonic() - started,
            output=(completed.stdout or "") + (completed.stderr or ""),
            load_before=load_before,
            load_after=_load_average(),
            cpu_seconds=time.process_time() - cpu_before,
            cpu_count=os.cpu_count(),
            inflight_at_start=inflight_at_start,
        )
    finally:
        with _INFLIGHT_LOCK:
            _INFLIGHT_COUNT -= 1


def repository_commit(root: Path) -> str:
    """The repository's own commit, `unknown` when it cannot be read, never guessed."""

    try:
        completed = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):  # pragma: no cover - environment
        return "unknown"
    if completed.returncode != 0:
        return "unknown"
    commit = completed.stdout.strip()
    return commit or "unknown"


def timing_record(
    result: ModuleResult, *, commit: str, depth: str, jobs: int
) -> dict[str, object]:
    """The exact fields persisted for one module — data, never a gate."""

    return {
        "timestamp": datetime.now(UTC).isoformat(),
        "commit": commit,
        "depth": depth,
        "jobs": jobs,
        "module": result.module,
        "seconds": result.seconds,
        "tests": result.tests,
        "returncode": result.returncode,
        "load_before": result.load_before,
        "load_after": result.load_after,
        "cpu_seconds": result.cpu_seconds,
        "cpu_count": result.cpu_count,
        "inflight_at_start": result.inflight_at_start,
    }


def write_timing_log(
    path: Path, results: list[ModuleResult], *, commit: str, depth: str, jobs: int
) -> None:
    """Append one JSON Lines record per module. Never truncates.

    A log that cannot be written warns on stderr; the caller's exit status stays
    a function of the test results alone.
    """

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            for result in results:
                record = timing_record(result, commit=commit, depth=depth, jobs=jobs)
                handle.write(json.dumps(record, sort_keys=True))
                handle.write("\n")
    except OSError as error:
        print(
            f"WARNING: could not write timing log to {path}: {error}",
            file=sys.stderr,
        )


def run_modules(
    root: Path, modules: list[str], *, jobs: int, timeout: float
) -> list[ModuleResult]:
    """Run every module, at most `jobs` at a time, and return results in order."""

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        return list(
            pool.map(lambda module: run_module(root, module, timeout=timeout), modules)
        )


def missing_shards(root: Path, modules: list[str]) -> list[str]:
    """Modules that produced no coverage data — the lost-worker check."""

    return [module for module in modules if not shard_file(root, module).exists()]


def run_coverage(root: Path, *arguments: str) -> int:
    """Run one `coverage` subcommand against the combined dataset."""

    return subprocess.run(
        [sys.executable, "-m", "coverage", *arguments],
        cwd=root,
        check=False,
    ).returncode


def default_jobs() -> int:
    """One process per available core."""

    return os.cpu_count() or 1


def failing_records(output: str) -> list[str]:
    """The sorted `FAIL:`/`ERROR:` record names one module's own output reported.

    Stable and diffable across runs: no timing, no traceback body — just the
    exact summary line `unittest` prints once per failing test, sorted so the
    same failure set always renders in the same order regardless of run order
    or discovery order.
    """

    return sorted(_RECORD_LINE.findall(output))


def failing_record_block(results: list[ModuleResult]) -> str:
    """The diffable block: this run's failing records, keyed by module.

    A regression inside an already-red module changes this block even when
    the module's own return code and test count do not
    (`docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-03`).
    The header is fixed and always printed, so a green run's empty block is
    still there to diff against — its absence is never what "nothing failed"
    looks like. Modules are ordered by name, not by run order, so the block
    does not reshuffle when discovery order changes.
    """

    lines = ["Failing records:"]
    for result in sorted(results, key=lambda item: item.module):
        if result.ok:
            continue
        records = failing_records(result.output)
        if not records:
            continue
        lines.append(f"{result.module}:")
        lines.extend(f"  {record}" for record in records)
    return "\n".join(lines)


def report(results: list[ModuleResult], elapsed: float) -> None:
    """Print the slowest-first module table, the failures, then the failing-record block."""

    for result in sorted(results, key=lambda item: item.seconds, reverse=True):
        status = "ok" if result.ok else f"FAILED ({result.returncode})"
        print(
            f"{result.seconds:8.1f}s  {result.module}  {result.tests} tests  {status}"
        )
    failures = [result for result in results if not result.ok]
    for failure in failures:
        print(f"\n=== {failure.module} ===\n{failure.output}", file=sys.stderr)
    total = sum(result.tests for result in results)
    print(
        f"\nRan {total} tests in {elapsed:.1f}s across {len(results)} modules "
        f"({len(failures)} failed)"
    )
    print(f"\n{failing_record_block(results)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Run the test suite concurrently, one process per module, into one "
            "combined coverage dataset."
        )
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--jobs", type=int, default=default_jobs())
    parser.add_argument("--timeout", type=float, default=MODULE_TIMEOUT_SECONDS)
    parser.add_argument("--depth", default="full")
    parser.add_argument(
        "--timing-log",
        type=str,
        default=str(DEFAULT_TIMING_LOG),
        help=(
            "Where to append one JSON Lines timing record per module. Pass an "
            "empty string to turn logging off. Data only — never read back to "
            "decide anything."
        ),
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if args.jobs < 1:
        print(f"ERROR: --jobs {args.jobs} must be at least 1", file=sys.stderr)
        return 2
    if args.timeout <= 0:
        print(
            f"ERROR: --timeout {args.timeout:g} must be a positive number of seconds",
            file=sys.stderr,
        )
        return 2

    try:
        modules = modules_for_depth(args.depth, root)
    except GateDepthRefused as error:
        print(f"ERROR: gate depth refused: {error}", file=sys.stderr)
        return 2
    if not modules:
        print(
            f"ERROR: no test module matching {DISCOVER_PATTERN} under {root / 'tests'}",
            file=sys.stderr,
        )
        return 2

    clear_shards(root)
    run_coverage(root, "erase")

    started = time.monotonic()
    results = run_modules(root, modules, jobs=args.jobs, timeout=args.timeout)
    elapsed = time.monotonic() - started

    if args.timing_log:
        write_timing_log(
            Path(args.timing_log),
            results,
            commit=repository_commit(root),
            depth=args.depth,
            jobs=args.jobs,
        )

    lost = missing_shards(root, modules)
    report(results, elapsed)

    if lost:
        print(
            "ERROR: no coverage data from "
            + ", ".join(lost)
            + " — the combined dataset would under-report every module they "
            "cover, so the floors are not measured from it",
            file=sys.stderr,
        )
        return 1

    if run_coverage(root, "combine") != 0:
        print("ERROR: coverage combine failed", file=sys.stderr)
        return 1

    return 1 if any(not result.ok for result in results) else 0


if __name__ == "__main__":  # pragma: no cover - exercised as a subprocess
    raise SystemExit(main())
