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
nothing, and decides no result from a previous run: the timing log it appends
only orders submission, longest recorded module first, so the long pole starts
first. It is the serial command's replacement and nothing else.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib
import importlib.util
import json
import math
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# `python tools/concurrent_test_run.py` puts only `tools/` on `sys.path`; make
# the repository package importable for the same direct CLI and module routes.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import host_gate_lock
from tools.gate_depth import GateDepthRefused, modules_for_depth
from tools.lifecycle_gate_dispatch import GATE_SCOPE_ENVIRONMENT
from tools.refusal_route import advisory_warning

#: `tests/gate_scope.py`'s own module name — resolved dynamically (see
#: `_gate_scope_module`), never with a static `from tests import gate_scope`.
#: This module is in mypy's `files` root alongside `references`, and a static
#: import of the `tests` package pulls `tests/__init__.py` into the same
#: checked graph as that root's own `references.scratch_workspace` — which
#: `tests/__init__.py` also imports — producing "Source file found twice under
#: different module names" for one file resolved two ways. `_module_level_census`
#: already resolves other suite modules dynamically for the same reason this
#: one does.
_GATE_SCOPE_MODULE_NAME = "tests.gate_scope"

_ARTIFACT_LAYOUT_SELECTOR = "PLUMBRULE_TEST_ARTIFACT_LAYOUT"
_ARTIFACT_LAYOUT_MODULE = "tests.artifact_layout"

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
#: Module children still running, so a stop can end them before the hold ends.
_LIVE_CHILDREN: set[subprocess.Popen[str]] = set()
#: Set once a run is stopping: a worker starts no child, and ends one it just started.
_STOPPING = threading.Event()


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
    layout: str | None = None
    finished_at: float = 0.0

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
    environment.pop(_ARTIFACT_LAYOUT_SELECTOR, None)
    environment["COVERAGE_FILE"] = str(shard_file(root, module))
    environment["TMPDIR"] = tempfile.mkdtemp(prefix="pm-", dir=tempfile.gettempdir())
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


def _run_child(
    command: list[str], *, cwd: Path, env: dict[str, str], timeout: float
) -> tuple[int, str, float, bool]:
    """Launch `command` as this ONE child and read ITS OWN CPU time from `os.wait4`.

    `run_module` once bracketed `subprocess.run()` with `time.process_time()`, which reports the
    **orchestrator's** CPU time and undercounts a child's work by roughly 4,000x
    (`docs/audits/tests-review-report-v1.md#CR-01`). A process-wide `RUSAGE_CHILDREN` delta would
    not fix it: this runner reaps several module children **concurrently** from different
    `ThreadPoolExecutor` threads, so a sibling reaped in the same window would corrupt the delta.
    `os.wait4` on this one pid returns only what this pid, and any child it reaped before exiting,
    used. A grandchild it forks and does not reap (an orphan reparented elsewhere) is outside that
    rusage, the same bound `RUSAGE_CHILDREN` carried.

    Returns `(returncode, output, cpu_seconds, timed_out)`; `output` is stdout and stderr
    combined, in the order the child produced it. POSIX only, like this module's `_load_average`.
    """

    if _STOPPING.is_set():
        return -1, "STOPPED: the run was stopped before this module started", 0.0, False
    process = subprocess.Popen(
        command,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    with _INFLIGHT_LOCK:
        _LIVE_CHILDREN.add(process)
        if _STOPPING.is_set():
            process.terminate()
    try:
        return _collect_child(process, timeout)
    finally:
        with _INFLIGHT_LOCK:
            _LIVE_CHILDREN.discard(process)


def _collect_child(
    process: subprocess.Popen[str], timeout: float
) -> tuple[int, str, float, bool]:
    stream = process.stdout
    assert stream is not None  # always set: stdout=PIPE above

    chunks: list[str] = []

    def _drain() -> None:
        chunks.extend(iter(lambda: stream.read(65536), ""))

    # Drained on a separate thread so a chatty child cannot deadlock this one
    # on a full pipe while we are polling `os.wait4` rather than reading.
    drain_thread = threading.Thread(target=_drain)
    drain_thread.start()

    deadline = time.monotonic() + timeout
    timed_out = False
    status = 0
    rusage: resource.struct_rusage | None = None
    while True:
        reaped_pid, status, rusage = os.wait4(process.pid, os.WNOHANG)
        if reaped_pid == process.pid:
            break
        if time.monotonic() >= deadline:
            timed_out = True
            process.kill()
            _, status, rusage = os.wait4(process.pid, 0)
            break
        time.sleep(0.02)

    drain_thread.join()
    stream.close()
    assert rusage is not None  # the loop above always assigns it before exit
    cpu_seconds = rusage.ru_utime + rusage.ru_stime
    returncode = -1 if timed_out else os.waitstatus_to_exitcode(status)
    # `os.wait4` above already reaped the child directly; tell `Popen` so its
    # own `__del__` does not also try to poll or kill an already-gone pid and
    # warn that "subprocess is still running" for one that is not.
    process.returncode = returncode
    return returncode, "".join(chunks), cpu_seconds, timed_out


def run_module(
    root: Path,
    module: str,
    *,
    timeout: float,
    layout: str | None = None,
    test_id: str | None = None,
    measure_coverage: bool = True,
) -> ModuleResult:
    """Run one module or one plain-unittest layout child and return what it did."""

    global _INFLIGHT_COUNT
    with _INFLIGHT_LOCK:
        inflight_at_start = _INFLIGHT_COUNT
        _INFLIGHT_COUNT += 1

    load_before = _load_average()
    started = time.monotonic()
    environment: dict[str, str] | None = None
    try:
        environment = child_environment(root, module)
        if layout is None and measure_coverage:
            command = child_command(module)
        else:
            environment.pop("COVERAGE_FILE", None)
            if layout == "new":
                environment[_ARTIFACT_LAYOUT_SELECTOR] = "new"
            command = [sys.executable, "-m", "unittest", test_id or module]
        returncode, output, cpu_seconds, timed_out = _run_child(
            command, cwd=root, env=environment, timeout=timeout
        )
        elapsed = time.monotonic() - started
        if timed_out:
            output = f"{output}\nTIMEOUT: killed after {timeout:g}s"
        return ModuleResult(
            module=module,
            returncode=returncode,
            seconds=elapsed,
            output=output,
            load_before=load_before,
            load_after=_load_average(),
            cpu_seconds=cpu_seconds,
            cpu_count=os.cpu_count(),
            inflight_at_start=inflight_at_start,
            layout=layout,
            finished_at=time.monotonic(),
        )
    finally:
        if environment is not None:
            shutil.rmtree(environment["TMPDIR"], ignore_errors=True)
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
            f"WARNING: could not write timing log to {path}: {error}", file=sys.stderr
        )


def pool_share(jobs: int | None, children: int) -> tuple[int, str | None]:
    """How many of ``children`` run at once, and the host-gate class that many take.

    A slot stands for its share of `default_jobs()`; a pool no wider than one slot
    takes none, so a short check never waits behind a whole gate. An explicit ``jobs``
    stays. By default a set too small to fill the host runs on a medium gate's share
    instead of waiting for the whole host, and any set under a holder on what that
    holder has: the same children, fewer at a time.
    """

    every, slots = default_jobs(), host_gate_lock.slot_count()
    if jobs is None:
        fit = slots if children >= every else min(2, slots)
        fit = len(host_gate_lock.inherited_slots()) or fit
        jobs = max(1, every * fit // slots)
    taken = math.ceil(min(jobs, children) * slots / every)
    return jobs, None if taken <= 1 else "medium" if taken == 2 else "heavy"


def run_modules(
    root: Path,
    modules: list[str],
    *,
    timeout: float,
    jobs: int | None = None,
    layout_jobs: list[tuple[str, str, str | None]] | None = None,
    measure_coverage: bool = True,
) -> list[ModuleResult]:
    """Run coverage modules and optional plain-unittest layout children in one pool.

    The pool is what loads the host, so it holds the host's slots, whoever starts it.
    A sandbox that cannot open the lock files still runs its check, and says so in a
    `HOST_GATE_UNHELD` line.
    """

    _STOPPING.clear()
    children = len(modules) + len(layout_jobs or [])
    jobs, lock_class = pool_share(jobs, children)
    purpose = f"{children} test module run(s) in {root}, {jobs} at once"
    with contextlib.ExitStack() as host:
        try:
            if lock_class:
                host.enter_context(host_gate_lock.hold(purpose, lock_class=lock_class))
        except host_gate_lock.HostGateUnavailable as error:
            print(
                f"HOST_GATE_UNHELD: {purpose}, without a slot: {error}", file=sys.stderr
            )
        pool = host.enter_context(ThreadPoolExecutor(max_workers=jobs))
        futures = [
            pool.submit(
                run_module,
                root,
                module,
                timeout=timeout,
                measure_coverage=measure_coverage,
            )
            for module in modules
        ]
        layout_futures = [
            pool.submit(
                run_module,
                root,
                module,
                timeout=timeout,
                layout=layout,
                test_id=test_id,
            )
            for module, layout, test_id in layout_jobs or []
        ]
        try:
            results = [future.result() for future in futures]
            results.extend(future.result() for future in layout_futures)
            return results
        except BaseException:
            # A stop starts no further module and ends the running ones, so the
            # host gate lock is released only after every module child is gone.
            pool.shutdown(wait=False, cancel_futures=True)
            with _INFLIGHT_LOCK:
                _STOPPING.set()
                running = list(_LIVE_CHILDREN)
            for process in running:
                with contextlib.suppress(ProcessLookupError):
                    process.terminate()
            raise


def recorded_seconds(path: Path) -> dict[str, float]:
    """Each module's last logged duration: submission order only, never a result."""

    seconds: dict[str, float] = {}
    with contextlib.suppress(OSError, ValueError, KeyError, TypeError):
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            seconds[record["module"]] = float(record["seconds"])
    return seconds


def missing_shards(root: Path, modules: list[str]) -> list[str]:
    """Modules that produced no coverage data — the lost-worker check."""

    return [module for module in modules if not shard_file(root, module).exists()]


def run_coverage(root: Path, *arguments: str) -> int:
    """Run one `coverage` subcommand against the combined dataset."""

    return subprocess.run(
        [sys.executable, "-m", "coverage", *arguments], cwd=root, check=False
    ).returncode


def physical_cores() -> int | None:
    """The host's physical core count, or `None` when this host cannot report it.

    A module child is CPU-heavy (it forks `git`, `node` and nested test runs), so
    one per *logical* core runs twice as many on a hyperthreaded host as the
    host has cores for, and the wall clock each is measured against then moves
    with load (`docs/audits/tests-review-report-v2.md#CR-02`).
    """

    if sys.platform == "darwin":
        try:
            completed = subprocess.run(
                ["sysctl", "-n", "hw.physicalcpu"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            return int(completed.stdout.strip()) if completed.returncode == 0 else None
        except (OSError, ValueError, subprocess.SubprocessError):
            return None
    if sys.platform.startswith("linux"):
        try:
            text = Path("/proc/cpuinfo").read_text(encoding="utf-8")
        except OSError:
            return None
        # One (physical id, core id) pair per core; a processor block without
        # both fields (some ARM kernels) adds none, so the count stays unread.
        cores: set[tuple[str, str]] = set()
        for block in text.split("\n\n"):
            fields = {
                key.strip(): value.strip()
                for key, _, value in (
                    line.partition(":") for line in block.splitlines()
                )
            }
            if "physical id" in fields and "core id" in fields:
                cores.add((fields["physical id"], fields["core id"]))
        return len(cores) or None
    return None


def default_jobs() -> int:
    """One process per physical core, never more than the logical count.

    A host whose physical count cannot be read gets half its logical count
    (the usual two hardware threads per core): that stays at or under the
    physical count on such a host, and never above the logical count anywhere.
    `--jobs N` overrides this default; `--jobs 0` is still refused.
    """

    logical = os.cpu_count() or 1
    physical = physical_cores()
    if physical is None:
        return max(1, logical // 2)
    return max(1, min(physical, logical))


def elapsed_seconds(results: list[ModuleResult]) -> float:
    """From the first module's start to the last one's end; never the wait for the host."""

    started = min((r.finished_at - r.seconds for r in results), default=0.0)
    return max((r.finished_at for r in results), default=0.0) - started


def failing_records(output: str) -> list[str]:
    """The sorted `FAIL:`/`ERROR:` record names one module's own output reported.

    Stable and diffable across runs: no timing, no traceback body — just the
    exact summary line `unittest` prints once per failing test, sorted so the
    same failure set always renders in the same order regardless of run order
    or discovery order.
    """

    return sorted(_RECORD_LINE.findall(output))


def _failure_outcomes(output: str) -> dict[str, str]:
    """Map unittest failure records to their test or failed-module identifiers."""

    outcomes: dict[str, str] = {}
    for record in failing_records(output):
        match = re.search(r"\(([^()]*)\)", record)
        if match is None:
            continue
        test_id = match.group(1)
        if "._FailedTest." in test_id:
            test_id = test_id.split("._FailedTest.", 1)[1]
        outcome = record.split(":", 1)[0]
        if outcomes.get(test_id) != "ERROR":
            outcomes[test_id] = "ERROR" if outcome == "ERROR" else "FAIL"
    return outcomes


def _module_failure_outcomes(result: ModuleResult) -> dict[str, str]:
    """Keep a failed import or child launch visible when unittest prints no record."""

    outcomes = _failure_outcomes(result.output)
    if not outcomes and not result.ok:
        outcomes[result.module] = "ERROR"
    return outcomes


def _artifact_layout_module(root: Path) -> Any | None:
    """Load the root's layout census dynamically, without importing `tests`."""

    path = root / "tests" / "artifact_layout.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location(_ARTIFACT_LAYOUT_MODULE, path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _layout_configuration(root: Path) -> tuple[list[str], dict[str, str]]:
    """Return the root's lane and held product differentials, if its seam exists."""

    module = _artifact_layout_module(root)
    if module is None:
        return [], {}
    lane = sorted(f"tests.{stem}" for stem in getattr(module, "LANE", ()))
    known = dict(getattr(module, "KNOWN_DIFFERENTIAL", {}))
    return lane, known


def _test_module(test_id: str) -> str:
    """The lane module that owns a unittest method or failed-import identifier."""

    parts = test_id.split(".")
    return ".".join(parts[:2]) if len(parts) > 1 else test_id


def _layout_lane_report(
    root: Path,
    modules: list[str],
    known: dict[str, str],
    initial_results: list[ModuleResult],
    *,
    jobs: int,
    timeout: float,
) -> tuple[list[str], str, int]:
    """Adjudicate different outcomes with one isolated re-run in each layout."""

    by_layout: dict[str, dict[str, ModuleResult]] = {"legacy": {}, "new": {}}
    for result in initial_results:
        layout = result.layout or "legacy"
        if layout in by_layout and result.module in modules:
            by_layout[layout][result.module] = result

    legacy_outcomes: dict[str, str] = {}
    new_outcomes: dict[str, str] = {}
    for module in modules:
        legacy = by_layout["legacy"].get(module)
        new = by_layout["new"].get(module)
        if legacy is not None:
            legacy_outcomes.update(_module_failure_outcomes(legacy))
        if new is not None:
            new_outcomes.update(_module_failure_outcomes(new))

    known_for_lane = {
        test_id: ref
        for test_id, ref in known.items()
        if _test_module(test_id) in modules
    }
    differing = {
        test_id
        for test_id in legacy_outcomes.keys() | new_outcomes.keys()
        if legacy_outcomes.get(test_id, "ok") != new_outcomes.get(test_id, "ok")
    }
    records = [
        f"STALE {test_id} {known_for_lane[test_id]}"
        for test_id in sorted(known_for_lane.keys() - differing)
    ]

    for test_id in sorted(differing):
        module = _test_module(test_id)
        reruns = run_modules(
            root,
            [],
            jobs=max(1, min(2, jobs)),
            timeout=timeout,
            layout_jobs=[(module, "legacy", test_id), (module, "new", test_id)],
        )
        outcomes = {
            result.layout: _module_failure_outcomes(result).get(test_id, "ok")
            for result in reruns
        }
        legacy_outcome = outcomes.get("legacy", "ok")
        new_outcome = outcomes.get("new", "ok")
        ref = known_for_lane.get(test_id)
        if legacy_outcome == new_outcome:
            if ref is not None:
                records.append(f"STALE {test_id} {ref}")
            else:
                records.append(
                    f"FLAKE {test_id} legacy={legacy_outcome} new={new_outcome}"
                )
        elif ref is not None:
            records.append(f"HELD {test_id} {ref}")
        else:
            records.append(
                f"DIFFERENTIAL {test_id} legacy={legacy_outcome} new={new_outcome}"
            )

    differential = sum(record.startswith("DIFFERENTIAL ") for record in records)
    held = sum(record.startswith("HELD ") for record in records)
    stale = sum(record.startswith("STALE ") for record in records)
    flaky = sum(record.startswith("FLAKE ") for record in records)
    summary = (
        f"LANE modules={len(modules)} differential={differential} held={held} "
        f"stale={stale} flaky={flaky}"
    )
    return records, summary, int(differential > 0 or stale > 0)


def _print_layout_lane(
    root: Path,
    modules: list[str],
    known: dict[str, str],
    results: list[ModuleResult],
    *,
    jobs: int,
    timeout: float,
) -> int:
    records, summary, returncode = _layout_lane_report(
        root, modules, known, results, jobs=jobs, timeout=timeout
    )
    for record in records:
        print(record)
    print(summary)
    return returncode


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


def _gate_scope_module() -> Any:
    """`tests/gate_scope.py`, imported dynamically — see `_GATE_SCOPE_MODULE_NAME`."""

    if _GATE_SCOPE_MODULE_NAME not in sys.modules:
        path = os.environ.get("PATH")
        try:
            importlib.import_module(_GATE_SCOPE_MODULE_NAME)
        finally:
            if path is None:
                os.environ.pop("PATH", None)
            else:
                os.environ["PATH"] = path
    return sys.modules[_GATE_SCOPE_MODULE_NAME]


def _module_level_census(module: str) -> dict[str, int] | None:
    """`module`'s own tests, censused by declared architecture level (`CR-02`).

    Imported here for inspection only — never executed. `None` when the module
    cannot even be imported in this (the orchestrator's own) process; the real
    gate already ran it for real in its own subprocess, so a census failure
    here must never fail, or crash the printing of, the whole run's report.
    """

    try:
        if module not in sys.modules:
            importlib.import_module(module)
        cases = _gate_scope_module().module_test_cases(module)
    except Exception:  # noqa: BLE001 - inspection only, must never break the report
        return None
    result: dict[str, int] = _gate_scope_module().level_census(cases)
    return result


def _format_level_census(census: dict[str, int] | None) -> str:
    """The exact, pinned text `report()` prints beside a module's record line.

    Every declared level is always named, even at zero, so a module with no
    `e2e` tests reads `e2e=0` rather than a silently missing key.
    """

    if census is None:
        return "unavailable"
    levels: frozenset[str] = _gate_scope_module().TEST_LEVELS
    return " ".join(f"{level}={census[level]}" for level in sorted(levels))


def report(results: list[ModuleResult], elapsed: float) -> None:
    """Print the slowest-first module table, the failures, then the failing-record block."""

    for result in sorted(results, key=lambda item: item.seconds, reverse=True):
        status = "ok" if result.ok else f"FAILED ({result.returncode})"
        levels = _format_level_census(_module_level_census(result.module))
        reading = (
            f"tests could not be run ({result.returncode})"
            if not result.ok and result.tests == 0
            else f"{result.tests} tests  {status}"
        )
        print(f"{result.seconds:8.1f}s  {result.module}  {reading}  levels: {levels}")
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
    parser.add_argument(
        "--jobs",
        type=int,
        default=None,
        help="Modules run at once; defaults to `default_jobs()` (physical cores).",
    )
    parser.add_argument("--timeout", type=float, default=MODULE_TIMEOUT_SECONDS)
    parser.add_argument("--depth", default="full")
    parser.add_argument(
        "--layout-differential",
        action="store_true",
        help="Run only the lifecycle lane in legacy and new artifact layouts.",
    )
    parser.add_argument(
        "--module",
        action="append",
        dest="selected_modules",
        help="Run this exact discovered test module; may be repeated.",
    )
    parser.add_argument(
        "--timing-log",
        type=str,
        default=str(DEFAULT_TIMING_LOG),
        help=(
            "Where to append one JSON Lines timing record per module. Pass an "
            "empty string to turn logging off. Read back only to submit the "
            "longest recorded module first; never to decide a result."
        ),
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if args.jobs is not None and args.jobs < 1:
        print(f"ERROR: --jobs {args.jobs} must be at least 1", file=sys.stderr)
        return 2
    if args.timeout <= 0:
        print(
            f"ERROR: --timeout {args.timeout:g} must be a positive number of seconds",
            file=sys.stderr,
        )
        return 2

    if args.layout_differential:
        lane, known = _layout_configuration(root)
        if not lane:
            print("LANE modules=0 differential=0 held=0 stale=0 flaky=0")
            return 0
        layout_jobs: list[tuple[str, str, str | None]] = [
            (module, layout, None) for layout in ("legacy", "new") for module in lane
        ]
        args.jobs = pool_share(args.jobs, len(layout_jobs))[0]
        results = run_modules(
            root, [], jobs=args.jobs, timeout=args.timeout, layout_jobs=layout_jobs
        )
        return _print_layout_lane(
            root, lane, known, results, jobs=args.jobs, timeout=args.timeout
        )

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

    if args.selected_modules is not None:
        discovered = set(discover_modules(root))
        unknown = [name for name in args.selected_modules if name not in discovered]
        if unknown:
            print(
                "ERROR: not a discovered test module: " + ", ".join(unknown),
                file=sys.stderr,
            )
            return 2
        measure_coverage = importlib.util.find_spec("coverage") is not None
        if not measure_coverage:
            warning = advisory_warning(
                "TARGETED_GATE_NO_COVERAGE",
                "coverage is unavailable in this Python; selected tests run without measurement",
            )
            print(json.dumps(warning), file=sys.stderr)
        results = run_modules(
            root,
            args.selected_modules,
            jobs=args.jobs,
            timeout=args.timeout,
            measure_coverage=measure_coverage,
        )
        report(results, elapsed_seconds(results))
        return 1 if any(not result.ok for result in results) else 0

    if args.depth != "full":
        return run_gate(root, modules, args)
    # A full block takes the whole host whatever its job count, and never runs unheld.
    return host_gate_lock.call(
        f"tools/concurrent_test_run.py --depth {args.depth} in {root}",
        lambda: run_gate(root, modules, args),
    )


def run_gate(root: Path, modules: list[str], args: argparse.Namespace) -> int:
    """Run every module into one dataset and report it; a full one's caller holds the host."""

    args.jobs = pool_share(args.jobs, len(modules))[0]
    clear_shards(root)
    run_coverage(root, "erase")
    # Longest recorded module first; an unrecorded one counts as longest.
    recorded = recorded_seconds(Path(args.timing_log)) if args.timing_log else {}
    modules = sorted(modules, key=lambda module: -recorded.get(module, math.inf))

    lane, known = _layout_configuration(root) if args.depth == "full" else ([], {})
    lane_modules = [module for module in lane if module in modules]
    layout_jobs: list[tuple[str, str, str | None]] = [
        (module, "new", None) for module in lane_modules
    ]

    all_results = run_modules(
        root, modules, jobs=args.jobs, timeout=args.timeout, layout_jobs=layout_jobs
    )
    results = [result for result in all_results if result.layout is None]
    layout_results = [result for result in all_results if result.layout == "new"]

    if args.timing_log:
        write_timing_log(
            Path(args.timing_log),
            results,
            commit=repository_commit(root),
            depth=args.depth,
            jobs=args.jobs,
        )

    lost = missing_shards(root, modules)
    report(results, elapsed_seconds(results))
    lane_exit = 0
    if args.depth == "full" and lane_modules:
        lane_exit = _print_layout_lane(
            root,
            lane_modules,
            known,
            [*results, *layout_results],
            jobs=args.jobs,
            timeout=args.timeout,
        )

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

    return 1 if any(not result.ok for result in results) or lane_exit else 0


if __name__ == "__main__":  # pragma: no cover - exercised as a subprocess
    raise SystemExit(host_gate_lock.refusals(main))
