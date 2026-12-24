#!/usr/bin/env python3
"""Share the host's cores between gate blocks through a pool of slots.

`references/runtime-execution.md` `## Cross-invocation concurrency` owns the rule that two
`heavy` gate blocks never run at once, whatever checkout each sits in. A pool of `slot_count()`
advisory `flock` slot files beside `lock_path()` is held by the process that runs a block, for
as long as that process lives: a `light` gate takes 1 slot, a `medium` gate 2 and a `heavy`
gate all of them. Waiters queue in arrival order across classes.

The kernel releases a slot on any exit, so no durable lock is left behind; the holder record
in a slot is diagnostic text for a waiter, never lifecycle state. A gate a holder starts
inherits `HOLDER_ENVIRONMENT` and counts the holder's slots as its own, even from a sandbox
that may only read the slot files. A waiter polls the slots itself and gives up after a bound
with a refusal saying the gate did not run: a busy host is never a gate result.

A gate without a limit stays in its holder's process group, so a terminal's Ctrl-C and Ctrl-Z
reach it. A stop reaching the holder ends the gate first (`spawn`): half of
`STOP_GRACE_SECONDS` to end itself, then SIGTERM, then SIGKILL, so a stopped holder never
keeps a slot without a bound. A gate with a limit gets a session of its own, to whose first
group the holder passes Ctrl-C, Ctrl-Z (as SIGSTOP) and the continue; a stop, or the limit,
ends every process of that session, orphans included. Processes an unlimited gate started
itself, a process that detached into its own session, and the gate of a holder that got SIGKILL
can outlive the slots. `concurrent_test_run.pool_share` says what a pool of test modules takes;
a module started without the runner takes no slot.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import re
import secrets
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Iterator, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TextIO

#: Overrides the lock file. Two gates serialize only when they name one file.
LOCK_ENVIRONMENT = "PLUMBRULE_HOST_GATE_LOCK"
#: The holder's token, inherited by every gate it starts.
HOLDER_ENVIRONMENT = "PLUMBRULE_HOST_GATE_HOLDER"
#: Overrides how long a waiter waits before refusing.
WAIT_ENVIRONMENT = "PLUMBRULE_HOST_GATE_WAIT_SECONDS"
#: Names a gate's class when no `--lock-class` does: light, medium or heavy.
CLASS_ENVIRONMENT = "PLUMBRULE_HOST_GATE_CLASS"
#: Overrides the pool size; a holder exports it so its gates share one pool.
SLOTS_ENVIRONMENT = "PLUMBRULE_HOST_GATE_SLOTS"

#: One hour: longer than the toolkit's own whole block measured on a quiet host
#: (1,116 s in a fresh clone), shorter than a consumer's whole-set acceptance
#: sweep under contention (3,504 s). A bound, not a forecast.
DEFAULT_WAIT_SECONDS = 3600.0
POLL_SECONDS = 1.0
PROGRESS_SECONDS = 300.0
#: How long a stopped gate may take to end before the holder kills it.
STOP_GRACE_SECONDS = 10.0
#: A launcher that holds no lock but waits on a holder allows this much longer,
#: so the holder can end its own gate before the launcher kills the holder.
LAUNCHER_GRACE_SECONDS = 3 * STOP_GRACE_SECONDS
#: `EX_TEMPFAIL`: the lock stayed busy, so the gate did not run.
BUSY_EXIT = 75
#: `EX_CONFIG`: the lock could not be taken at all, so the gate did not run.
UNAVAILABLE_EXIT = 78
#: As `timeout(1)`: the gate ran past its declared limit and was ended.
LIMIT_EXIT = 124
_RECORD_LIMIT = 1024 * 1024
_PURPOSE_LIMIT = 512


class HostGateBusy(RuntimeError):
    """The lock stayed held past the bound; the gate did not run."""


class HostGateInterrupted(HostGateBusy):
    """A stop arrived while waiting for the lock; the gate did not run."""


class HostGateUnavailable(RuntimeError):
    """The lock cannot be taken on this host; the gate did not run."""


class HostGateLimit(RuntimeError):
    """The gate ran past its limit and was ended: neither a pass nor a gate that did not run."""


def lock_path() -> Path:
    """The host-wide lock file, beside the runner's own timing log."""

    configured = os.environ.get(LOCK_ENVIRONMENT)
    if configured:
        return Path(configured).absolute()
    state = os.environ.get("XDG_STATE_HOME") or (Path.home() / ".local" / "state")
    return (Path(state) / "plumbrule" / "host-gate.lock").absolute()


LOCK_CLASSES = ("light", "medium", "heavy")
#: Slots a class takes; ``heavy`` takes the whole pool.
_CLASS_WEIGHTS = {"light": 1, "medium": 2}
#: Runners that saturate the host, or use about a third of it, by token alone.
_HEAVY_RUNNER = "concurrent_test_run.py"
_PYTEST = ("pytest", "py.test")
_SHELLS = ("sh", "bash", "zsh", "dash")
_HEAVY_WORKERS = 8
_MEDIUM_TEST_RUNNERS = ("swift", "cargo", "go")
_MEDIUM_RUNNERS = ("xcodebuild", "mypy")


def slot_count() -> int:
    """The pool size: `SLOTS_ENVIRONMENT` clamped to 1..8, else a third of the cores."""
    try:
        return min(max(int(os.environ.get(SLOTS_ENVIRONMENT, "")), 1), 8)
    except ValueError:
        return min(max(2, (os.cpu_count() or 4) // 3), 6)


def slot_paths() -> list[Path]:
    """The pool's slot files beside `lock_path()`, slot 0 first."""
    base = lock_path()
    return [
        base.with_name(f"{base.stem}.slot-{index}{base.suffix}")
        for index in range(slot_count())
    ]


def _words(command: Sequence[str]) -> list[str]:
    """argv, with a string that a shell runs through `-c` read as its own words."""
    words: list[str] = []
    for at, token in enumerate(command):
        if (
            at > 1
            and re.fullmatch(r"-[a-z]*c", command[at - 1])
            and any(Path(word).name in _SHELLS for word in command[: at - 1])
        ):
            lexer = shlex.shlex(token, posix=True, punctuation_chars=True)
            lexer.whitespace_split, lexer.commenters = True, ""
            with contextlib.suppress(ValueError):  # unbalanced: no shell runs it
                words += _words(list(lexer))
                continue
        words.append(token)
    return words


def classify_gate_command(
    command: Sequence[str], explicit: str | None = None, unrecognised: str = "light"
) -> str:
    """An explicit class, then `CLASS_ENVIRONMENT`, then a closed word list.

    Reads argv and the string a shell runs: never a script or a flag table.
    """
    for chosen in (explicit, os.environ.get(CLASS_ENVIRONMENT)):
        if chosen in LOCK_CLASSES:
            return chosen
    tokens = _words(command)
    names = [Path(token).name for token in tokens]
    if _HEAVY_RUNNER in names:
        return "heavy"
    for at, name in enumerate(names):
        if name not in _PYTEST:
            continue
        for flag, value in zip(tokens[at + 1 :], tokens[at + 2 :], strict=False):
            if flag != "-n":
                continue
            if value in ("auto", "logical") or (
                value.isdecimal() and int(value) >= _HEAVY_WORKERS
            ):
                return "heavy"
            if value.isdecimal() and int(value) >= 2:
                return "medium"
    if names[:1] and (
        names[0] in _MEDIUM_RUNNERS
        or (names[0] in _MEDIUM_TEST_RUNNERS and tokens[1:2] == ["test"])
    ):
        return "medium"
    return unrecognised


def whole_gate_class(command: Sequence[str], explicit: str | None = None) -> str:
    """The class of a repository's whole gate: one nobody recognises takes medium."""
    return classify_gate_command(command, explicit, unrecognised="medium")


def wait_bound(explicit: float | None = None) -> float:
    """The waiter's bound in seconds: an explicit value, the environment, or the default."""

    if explicit is not None:
        value, source = explicit, "--wait-seconds"
    else:
        configured = os.environ.get(WAIT_ENVIRONMENT)
        if not configured:
            return DEFAULT_WAIT_SECONDS
        source = WAIT_ENVIRONMENT
        try:
            value = float(configured)
        except ValueError:
            value = math.nan
    if not math.isfinite(value) or value < 0:
        raise HostGateUnavailable(
            f"{source} must be a finite, non-negative number of seconds"
        )
    return value


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _try_lock(descriptor: int) -> bool:
    import fcntl

    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    return True


def _read_holder(descriptor: int) -> dict[str, Any] | None:
    try:
        size = min(os.fstat(descriptor).st_size, _RECORD_LIMIT)
        record = json.loads(os.pread(descriptor, size, 0).decode("utf-8"))
    except (OSError, UnicodeError, ValueError):
        return None
    return record if isinstance(record, dict) else None


def _alive(pid: object) -> bool:
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    return True


def describe(holder: dict[str, Any] | None) -> str:
    """One line naming who holds a slot, or an explicit non-claim."""

    if holder is None:
        return "an unrecorded holder"
    return (
        f"pid {holder.get('pid')} since {holder.get('started_at')} "
        f"({holder.get('purpose')}; cwd {holder.get('cwd')}; "
        f"{holder.get('class')} x{holder.get('slots')})"
    )


def _open(path: Path) -> int:
    try:
        import fcntl  # noqa: F401 - availability check only
    except ImportError as error:  # pragma: no cover - POSIX-only toolkit
        raise HostGateUnavailable(
            "this platform has no flock, so the host gate lock cannot be taken"
        ) from error
    flags = os.O_RDWR | os.O_CREAT | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        owned = Path(os.path.realpath(path.parent)).stat().st_uid == os.getuid()
        if path.parent.is_symlink() or not owned:
            raise HostGateUnavailable(
                f"the host gate lock directory {path.parent} is not this user's own "
                f"directory; point {LOCK_ENVIRONMENT} at a private path"
            )
        return os.open(path, flags, 0o600)
    except OSError as error:
        raise HostGateUnavailable(
            f"cannot open the host gate lock {path}: {error}; point "
            f"{LOCK_ENVIRONMENT} at a writable file shared by every gate on this host"
        ) from error


def _held_by_ancestor(path: Path, token: str) -> bool:
    """Whether the live holder of ``path`` issued ``token``, read without writing.

    A gate started under a holder may run where the lock file is read-only, such
    as a protected measurement's sandbox, so this probe never creates, writes or
    keeps the lock: a free lock, a stale token or a dead holder is not nesting.
    """

    try:
        descriptor = os.open(
            path, os.O_RDONLY | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0)
        )
    except OSError:
        return False
    try:
        if _try_lock(descriptor):
            return False
        holder = _read_holder(descriptor)
        return (
            holder is not None
            and holder.get("token") == token
            and _alive(holder.get("pid"))
        )
    finally:
        os.close(descriptor)


def inherited_slots() -> list[Path]:
    """The slots an ancestor of this process holds for it."""

    token = os.environ.get(HOLDER_ENVIRONMENT) or ""
    return [path for path in slot_paths() if token and _held_by_ancestor(path, token)]


def _in_main_thread() -> bool:
    return threading.current_thread() is threading.main_thread()


def _handled(signals: Sequence[int]) -> list[int]:
    """The stop signals this process acts on: never one it inherited as ignored.

    A holder started under `nohup` keeps ignoring a hangup, as it did before it
    held anything; handlers are installed only from the main thread.
    """

    if not _in_main_thread():
        return []
    return [
        signum for signum in signals if signal.getsignal(signum) is not signal.SIG_IGN
    ]


@contextlib.contextmanager
def _deferred(signals: Sequence[int]) -> Iterator[None]:
    """Hold ``signals`` pending across a handler swap, then deliver them."""

    if not signals:
        yield
        return
    signal.pthread_sigmask(signal.SIG_BLOCK, signals)
    try:
        yield
    finally:
        signal.pthread_sigmask(signal.SIG_UNBLOCK, signals)


@contextlib.contextmanager
def _stops_raise() -> Iterator[None]:
    """Turn SIGTERM and SIGHUP into `SystemExit(128 + signal)` while a block is held.

    Python's default action for either ends the holder at once, releasing the
    lock while the gate it started keeps running; exiting through an exception
    instead unwinds the holder through its own cleanup, which stops its gate
    first, and still ends the process with the shell's status for that signal.
    """

    signals = _handled((signal.SIGTERM, signal.SIGHUP))

    def stop(signum: int, _frame: object) -> None:
        raise SystemExit(128 + signum)

    previous: dict[int, Any] = {}
    try:
        with _deferred(signals):
            for signum in signals:
                previous[signum] = signal.signal(signum, stop)
        yield
    finally:
        with _deferred(signals):
            for signum, handler in previous.items():
                signal.signal(signum, handler)


def _unlink_ticket(ticket: Path, descriptor: int) -> None:
    with contextlib.suppress(FileNotFoundError):
        if os.path.samestat(ticket.lstat(), os.fstat(descriptor)):
            ticket.unlink()


@contextlib.contextmanager
def _queued(path: Path) -> Iterator[Callable[[], bool]]:
    """Publish a locked ticket. An unlocked earlier ticket belongs to a dead waiter."""
    prefix = f"{path.name}.wait-"
    try:
        descriptor, temporary = tempfile.mkstemp(dir=path.parent)
    except OSError as error:
        raise HostGateUnavailable(f"cannot queue for {path}: {error}") from error
    ticket = Path(temporary)
    try:
        try:
            if not _try_lock(descriptor):
                raise HostGateUnavailable(f"cannot lock ticket for {path}")
            published = path.with_name(
                f"{prefix}{time.monotonic_ns():020}-{ticket.name}"
            )
            os.write(descriptor, os.fsencode(published.name))
            os.link(ticket, published)
            ticket.unlink()
            ticket = published
        except OSError as error:
            raise HostGateUnavailable(f"cannot queue for {path}: {error}") from error

        def first() -> bool:
            try:
                for prior in path.parent.iterdir():
                    if prior.name >= ticket.name or not prior.name.startswith(prefix):
                        continue
                    if not re.fullmatch(r"\d{20}-tmp[\w-]+", prior.name[len(prefix) :]):
                        continue
                    try:
                        info = prior.lstat()
                        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
                            continue
                        other = os.open(
                            prior, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
                        )
                    except FileNotFoundError:
                        continue
                    try:
                        marker = os.fsencode(prior.name)
                        if (
                            not os.path.samestat(info, os.fstat(other))
                            or os.pread(other, len(marker) + 1, 0) != marker
                        ):
                            continue
                        if not _try_lock(other):
                            return False
                        _unlink_ticket(prior, other)
                    finally:
                        os.close(other)
            except OSError as error:
                raise HostGateUnavailable(
                    f"cannot inspect queue for {path}: {error}"
                ) from error
            return True

        yield first
    finally:
        try:
            _unlink_ticket(ticket, descriptor)
        finally:
            os.close(descriptor)


def _take(descriptors: Sequence[int], weight: int, held: list[int]) -> bool:
    """Lock the first ``weight`` free slots in ascending order, or none of them.

    Never keeping a part while waiting is what lets a gate started under a
    holder take the slots it still misses without deadlocking on a waiter.
    """
    import fcntl

    for index, descriptor in enumerate(descriptors):
        if len(held) == weight or len(held) + len(descriptors) - index < weight:
            break
        if _try_lock(descriptor):
            held.append(descriptor)
    if len(held) < weight:
        for descriptor in held:
            fcntl.flock(descriptor, fcntl.LOCK_UN)
        held.clear()
    return bool(held)


def _survey(paths: Sequence[Path]) -> tuple[int, list[dict[str, Any] | None]]:
    """How many of ``paths`` are held, and each distinct holder record."""
    used, holders = 0, []
    for path in paths:
        descriptor = _open(path)
        try:
            if _try_lock(descriptor):
                continue
            used += 1
            record = _read_holder(descriptor)
            if record not in holders:
                holders.append(record)
        finally:
            os.close(descriptor)
    return used, holders


def _describe_all(paths: Sequence[Path]) -> str:
    holders = _survey(paths)[1] or [None]
    return "; ".join(describe(holder) for holder in holders)


@contextlib.contextmanager
def hold(
    purpose: str,
    *,
    wait_seconds: float | None = None,
    stream: TextIO | None = None,
    lock_class: str = "heavy",
) -> Iterator[str]:
    """Hold ``lock_class``'s slots around one whole block; yield ``held`` or ``nested``.

    ``nested`` means an ancestor started this block while holding enough slots:
    its token is inherited and names the live holder, so waiting would be
    waiting for oneself. Under an ancestor holding fewer, the gate takes the
    missing slots at once or is refused: a wait outside the queue could cross
    another one. A stale token — a dead holder, or a slot now held by
    someone else — never counts.
    """

    out = sys.stderr if stream is None else stream
    bound = wait_bound(wait_seconds)
    if lock_class not in LOCK_CLASSES:
        raise HostGateUnavailable(f"unknown host gate class: {lock_class}")
    base = lock_path()
    paths = slot_paths()
    weight = min(_CLASS_WEIGHTS.get(lock_class, len(paths)), len(paths))
    token = os.environ.get(HOLDER_ENVIRONMENT) or ""
    inherited = inherited_slots()
    if len(inherited) >= weight:
        with _stops_raise():
            yield "nested"
        return
    if not inherited:
        token = secrets.token_hex(16)
    free = [path for path in paths if path not in inherited]
    missing = weight - len(inherited)
    descriptors: list[int] = []
    held: list[int] = []
    try:
        descriptors.extend(_open(path) for path in free)

        def take() -> bool:
            return _take(descriptors, missing, held)

        if inherited:
            if not take():
                raise HostGateBusy(
                    f"{_describe_all(free)} holds slots {purpose} misses; it did "
                    f"not run: start its outermost gate with --lock-class {lock_class}"
                )
        else:
            with _queued(base) as first:
                if not (first() and take()):
                    _wait(free, base, purpose, bound, lambda: first() and take(), out)
        record = {
            "pid": os.getpid(),
            "token": token,
            "purpose": purpose[:_PURPOSE_LIMIT],
            "cwd": os.getcwd(),
            "started_at": _now(),
            "class": lock_class,
            "slots": weight,
        }
        for descriptor in held:
            os.ftruncate(descriptor, 0)
            os.pwrite(descriptor, json.dumps(record, sort_keys=True).encode("utf-8"), 0)
        # Exported for every gate this holder starts: the token proves the hold,
        # and the path and size keep a child whose HOME was redirected on one pool.
        exported = {
            HOLDER_ENVIRONMENT: token,
            LOCK_ENVIRONMENT: str(base),
            SLOTS_ENVIRONMENT: str(len(paths)),
        }
        previous = {name: os.environ.get(name) for name in exported}
        os.environ.update(exported)
        try:
            with _stops_raise():
                yield "held"
        finally:
            for name, value in previous.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value
            for descriptor in held:
                with contextlib.suppress(OSError):
                    os.ftruncate(descriptor, 0)
    finally:
        # Closing the descriptors is what releases the slots, here and on any crash.
        for descriptor in descriptors:
            os.close(descriptor)


def _wait(
    paths: Sequence[Path],
    base: Path,
    purpose: str,
    bound: float,
    ready: Callable[[], bool],
    out: TextIO,
) -> None:
    started = time.monotonic()
    reported = started
    try:
        # Announced inside the `try`: a stop that lands while the line is still
        # being written, just after a watcher read it, is this wait's interrupt.
        print(
            f"host gate lock {base} is held by {_describe_all(paths)}; {purpose} waits "
            f"up to {bound:g}s",
            file=out,
            flush=True,
        )
        while True:
            waited = time.monotonic() - started
            if waited >= bound:
                raise HostGateBusy(
                    f"host gate lock {base} is still held after {waited:.0f}s by "
                    f"{_describe_all(paths)}; {purpose} did not run"
                )
            time.sleep(min(POLL_SECONDS, bound - waited))
            if ready():
                print(
                    f"host gate lock acquired after {time.monotonic() - started:.0f}s "
                    f"for {purpose}",
                    file=out,
                    flush=True,
                )
                return
            if time.monotonic() - reported >= PROGRESS_SECONDS:
                reported = time.monotonic()
                print(
                    "host gate lock still held by "
                    f"{_describe_all(paths)} after "
                    f"{reported - started:.0f}s",
                    file=out,
                    flush=True,
                )
    except KeyboardInterrupt as error:
        raise HostGateInterrupted(
            f"interrupted after {time.monotonic() - started:.0f}s waiting for the "
            f"host gate lock {base}; {purpose} did not run"
        ) from error


def status() -> str:
    """Used and total slots with each live holder; never waits or holds for long."""

    paths = slot_paths()
    used, holders = _survey(paths)
    return f"{used}/{len(paths)} slots used" + "".join(
        f"; held by {describe(holder)}" for holder in holders
    )


def call(
    purpose: str,
    block: Callable[[], int],
    *,
    wait_seconds: float | None = None,
    lock_class: str = "heavy",
) -> int:
    """Run ``block`` as the holder, or inside its own holder; return its status."""

    held = hold(purpose, wait_seconds=wait_seconds, lock_class=lock_class)
    return refusals(held(block))


def refusals(block: Callable[[], int]) -> int:
    """``block``'s status, or a named refusal's when the lock kept it from running.

    A lock that stays busy past the bound, a wait that is interrupted, or a lock
    that cannot be taken at all gives no status of the block's own.
    """

    try:
        return block()
    except HostGateInterrupted as error:
        print(f"HOST_GATE_INTERRUPTED: {error}", file=sys.stderr)
        return 128 + signal.SIGINT
    except HostGateBusy as error:
        print(f"HOST_GATE_BUSY: {error}", file=sys.stderr)
        return BUSY_EXIT
    except HostGateUnavailable as error:
        print(f"HOST_GATE_UNAVAILABLE: {error}", file=sys.stderr)
        return UNAVAILABLE_EXIT


def _end(child: subprocess.Popen[Any], grace: float) -> None:
    """End a gate its holder was told to stop, within ``grace`` seconds.

    The gate first gets half the grace to end on a stop it received itself, as a
    terminal's Ctrl-C reaches the whole group, so it is never signalled twice;
    then one SIGTERM, then SIGKILL. A further stop only hurries the next step.
    """

    for action in (None, signal.SIGTERM, signal.SIGKILL):
        if action is not None:
            with contextlib.suppress(ProcessLookupError):
                child.send_signal(action)
        try:
            child.wait(timeout=None if action == signal.SIGKILL else grace / 2)
            return
        except (subprocess.TimeoutExpired, KeyboardInterrupt, SystemExit):
            continue


def spawn(
    argv: Sequence[str],
    *,
    grace: float | None = None,
    limit: float | None = None,
    **popen: Any,
) -> int:
    """Run one gate argv to completion and return its own status (`Popen`'s).

    On a stop the gate is ended within ``grace`` (default `STOP_GRACE_SECONDS`)
    and the stop raised again, so no result is recorded. A gate running ``limit``
    seconds after its start is ended with every process of its session, and
    `HostGateLimit` raised. `OSError` means the gate did not start.
    """

    grace = STOP_GRACE_SECONDS if grace is None else grace
    if limit is not None:
        return _spawn_limited(list(argv), limit, grace, popen)
    child = subprocess.Popen(list(argv), **popen)
    try:
        return child.wait()
    except BaseException:
        _end(child, grace)
        raise


def _spawn_limited(
    argv: list[str], limit: float, grace: float, popen: dict[str, Any]
) -> int:
    # A session of its own has no terminal: reading the holder's would take its input.
    popen.setdefault("stdin", subprocess.DEVNULL if os.isatty(0) else None)
    started = time.monotonic()
    child = subprocess.Popen(argv, start_new_session=True, **popen)
    with _forwarded(child.pid):
        try:
            try:
                return child.wait(timeout=min(limit, threading.TIMEOUT_MAX))
            except subprocess.TimeoutExpired:
                # Ended in the same moment as the limit: its own status stands.
                if child.poll() is not None:
                    return child.returncode
        except BaseException as stop:
            # Ctrl-C was passed on already; any other stop never reached the gate.
            # A third of the grace a step ends it before an outer holder's kill.
            first = (None,) if isinstance(stop, KeyboardInterrupt) else ()
            _end_session(child, (*first, signal.SIGTERM, signal.SIGKILL), grace / 3)
            raise
        elapsed = time.monotonic() - started
        stopped = _end_session(child, (signal.SIGTERM, signal.SIGKILL), grace)
        if stopped is not None:
            raise stopped
    command = " ".join(shlex.join(argv).split())  # one line, whatever the argv
    raise HostGateLimit(
        f"{command} passed its limit of {limit} s and was ended after {elapsed:.1f} s"
    )


def _signal_group(group: int, action: int) -> None:
    # macOS answers EPERM for a group of zombies only.
    with contextlib.suppress(ProcessLookupError, PermissionError):
        os.killpg(group, action)


def _groups(session: int) -> set[int]:
    """The process groups with a live process of ``session``; a zombie counts in none."""

    pids: Sequence[int]
    try:
        pids = [int(name) for name in os.listdir("/proc") if name.isdecimal()]
    except FileNotFoundError:  # macOS: no /proc, and no pid above 99999
        pids = range(1, 100_000)
    groups = set()
    for pid in pids:
        with contextlib.suppress(OSError):
            if os.getsid(pid) == session:
                groups.add(os.getpgid(pid))
    return groups


def _end_session(
    child: subprocess.Popen[Any], steps: Sequence[int | None], wait: float
) -> BaseException | None:
    """Signal the gate's session step by step until no process of it is left.

    Return a stop that arrived meanwhile: it hurries the next step, and the
    caller raises it.
    """

    stopped: BaseException | None = None
    for action in steps:
        if action is not None:
            for group in _groups(child.pid):
                _signal_group(group, action)
                _signal_group(group, signal.SIGCONT)  # a stopped one cannot end
        deadline = time.monotonic() + wait
        try:
            while child.poll() is None or _groups(child.pid):
                if time.monotonic() >= deadline:
                    break
                time.sleep(0.02)
            else:
                return stopped
        except (KeyboardInterrupt, SystemExit) as error:
            stopped = error
    child.wait()
    return stopped


@contextlib.contextmanager
def _forwarded(group: int) -> Iterator[None]:
    """Pass the gate's ``group`` what a terminal sends its holder's alone."""

    signals = _handled((signal.SIGINT, signal.SIGTSTP))
    previous = {signum: signal.getsignal(signum) for signum in signals}

    def interrupt(signum: int, frame: Any) -> None:
        _signal_group(group, signum)
        handler = previous[signum]
        (handler if callable(handler) else signal.default_int_handler)(signum, frame)

    def suspend(signum: int, _frame: object) -> None:
        _signal_group(group, signal.SIGSTOP)  # an orphaned group discards SIGTSTP
        signal.signal(signum, signal.SIG_DFL)
        signal.raise_signal(signum)  # the holder stops here until it is continued
        signal.signal(signum, suspend)
        _signal_group(group, signal.SIGCONT)

    try:
        for signum in signals:
            signal.signal(signum, interrupt if signum == signal.SIGINT else suspend)
        yield
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="print used and total slots and the holders")
    runner = commands.add_parser(
        "run", help="run one whole gate block under the host gate lock"
    )
    runner.add_argument("--wait-seconds", type=float)
    runner.add_argument("--purpose")
    runner.add_argument("--lock-class", choices=LOCK_CLASSES)
    runner.add_argument("gate", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if args.command == "status":
        try:
            print(status())
        except HostGateUnavailable as error:
            print(f"HOST_GATE_UNAVAILABLE: {error}", file=sys.stderr)
            return UNAVAILABLE_EXIT
        return 0
    gate = list(args.gate)
    if gate[:1] == ["--"]:
        gate = gate[1:]
    if not gate:
        parser.error("run needs the gate argv after --")

    def block() -> int:
        try:
            returncode = spawn(gate)
        except OSError as error:
            print(
                f"HOST_GATE_UNAVAILABLE: gate {gate[0]!r} did not start: {error}",
                file=sys.stderr,
            )
            return UNAVAILABLE_EXIT
        return 128 - returncode if returncode < 0 else returncode

    purpose = args.purpose or shlex.join(gate)
    try:
        return call(
            purpose,
            block,
            wait_seconds=args.wait_seconds,
            lock_class=classify_gate_command(gate, args.lock_class),
        )
    except KeyboardInterrupt:
        print(f"host gate lock: {purpose} was interrupted", file=sys.stderr)
        return 128 + signal.SIGINT


if __name__ == "__main__":  # pragma: no cover - exercised as a subprocess
    raise SystemExit(main())
