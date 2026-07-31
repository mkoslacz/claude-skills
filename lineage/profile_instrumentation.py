"""Opt-in, process-local timing hooks for the diagnostic profile harness.

Normal lineage commands must not gain a profiling flag, an output field, or a
write side effect.  The small context-local collector in this module gives the
diagnostic harness a way to attribute work at existing seams while making an
ordinary call a single ``ContextVar.get`` and a no-op context manager.
"""

from __future__ import annotations

import contextvars
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field


@dataclass
class StageCollector:
    """Accumulate inclusive wall/CPU time and call counts by named stage."""

    values: dict[str, dict[str, int]] = field(default_factory=dict)

    def add(self, name: str, wall_ns: int, cpu_ns: int) -> None:
        row = self.values.setdefault(name, {"calls": 0, "wall_ns": 0, "cpu_ns": 0})
        row["calls"] += 1
        row["wall_ns"] += wall_ns
        row["cpu_ns"] += cpu_ns

    def count(self, name: str, amount: int = 1) -> None:
        row = self.values.setdefault(name, {"calls": 0, "wall_ns": 0, "cpu_ns": 0})
        row["calls"] += amount

    def report(self) -> list[dict[str, int | str]]:
        return [
            {"stage": name, **values} for name, values in sorted(self.values.items())
        ]


_ACTIVE: contextvars.ContextVar[StageCollector | None] = contextvars.ContextVar(
    "lineage_profile_collector", default=None
)


@contextmanager
def collecting(collector: StageCollector) -> Iterator[None]:
    """Make ``collector`` visible to instrumentation for one diagnostic call."""

    token = _ACTIVE.set(collector)
    try:
        yield
    finally:
        _ACTIVE.reset(token)


@contextmanager
def stage(name: str) -> Iterator[None]:
    """Record one named stage only while the profiler explicitly enabled it."""

    collector = _ACTIVE.get()
    if collector is None:
        yield
        return
    wall_start = time.perf_counter_ns()
    cpu_start = time.process_time_ns()
    try:
        yield
    finally:
        collector.add(
            name,
            time.perf_counter_ns() - wall_start,
            time.process_time_ns() - cpu_start,
        )


def increment(name: str, amount: int = 1) -> None:
    """Add a structural counter only while a diagnostic collection is active."""

    collector = _ACTIVE.get()
    if collector is not None:
        collector.count(name, amount)


def is_collecting() -> bool:
    """Whether the current call path is inside an opt-in profile collection."""

    return _ACTIVE.get() is not None
