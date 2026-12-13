#!/usr/bin/env python3
"""Serialize gate blocks within each host workload class.

`references/runtime-execution.md` `## Cross-invocation concurrency` rules that
two full gate blocks never run at once, whatever checkout each sits in, because
the cause is the host and not the tree. This module is how that serialization
executes: one advisory `flock` on a host-wide file, held by the process that
runs a whole block for exactly as long as that process lives.

The kernel owns the lock, so a normal exit, an exception, SIGINT, SIGTERM and
SIGKILL all release it with the process; nothing here can be left behind as a
durable lock, and the holder record written into the file is diagnostic text
for a waiter, never state anything reads back to decide a lifecycle question.
A holder exports `HOLDER_ENVIRONMENT`; a gate the holder starts inherits it and
passes through instead of waiting for its own ancestor, even from a sandbox
that may only read the lock file. A waiter polls the lock itself, never a
model, and gives up after a bound with a named refusal that says the gate did
not run — a busy host is never a gate result.

A gate stays in its holder's process group, so a terminal's Ctrl-C, Ctrl-Backslash and
Ctrl-Z reach it exactly as before, and a pager still works. A stop that reaches
the holder ends the gate it started before the lock goes (`spawn`): the gate
first gets half of `STOP_GRACE_SECONDS` to end on a stop it received itself,
then one SIGTERM, then SIGKILL — a stopped holder never keeps the lock without
a bound — and the stop then ends the holder too. Processes that gate started
itself, and a gate whose holder got SIGKILL, can outlive the lock.

Heavy and light gates queue independently. A targeted module run outside
these launchers takes no lock.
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
from typing import Any, Literal, TextIO

#: Overrides the lock file. Two gates serialize only when they name one file.
LOCK_ENVIRONMENT = "PLUMBRULE_HOST_GATE_LOCK"
#: The holder's token, inherited by every gate it starts.
HOLDER_ENVIRONMENT = "PLUMBRULE_HOST_GATE_HOLDER"
#: Overrides how long a waiter waits before refusing.
WAIT_ENVIRONMENT = "PLUMBRULE_HOST_GATE_WAIT_SECONDS"
CLASS_ENVIRONMENT = "PLUMBRULE_HOST_GATE_CLASS"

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
_RECORD_LIMIT = 1024 * 1024
_PURPOSE_LIMIT = 512


class HostGateBusy(RuntimeError):
    """The lock stayed held past the bound; the gate did not run."""


class HostGateInterrupted(HostGateBusy):
    """A stop arrived while waiting for the lock; the gate did not run."""


class HostGateUnavailable(RuntimeError):
    """The lock cannot be taken on this host; the gate did not run."""


def lock_path() -> Path:
    """The host-wide lock file, beside the runner's own timing log."""

    configured = os.environ.get(LOCK_ENVIRONMENT)
    if configured:
        return Path(configured).absolute()
    state = os.environ.get("XDG_STATE_HOME") or (Path.home() / ".local" / "state")
    return (Path(state) / "plumbrule" / "host-gate.lock").absolute()


def _python_test_runner(args: list[str]) -> tuple[str, list[str]]:
    """Stop at Python's entry point. Never reinterpret script arguments as options."""
    i = 0
    while i < len(args):
        arg = args[i]
        i += 1
        if not arg.startswith("-"):
            return Path(arg).name, args[i:]
        if arg == "--check-hash-based-pycs" and args[i : i + 1] in (
            ["default"],
            ["always"],
            ["never"],
        ):
            i += 1
            continue
        option = re.fullmatch(r"-[bBdEIOPqRsSuv]*(?:([mWX])(.*))?", arg)
        if not option or arg == "-":
            break
        flag, value = option.groups()
        if not flag:
            continue
        if not value:
            if i == len(args) or args[i].startswith("-"):
                break
            value = args[i]
            i += 1
        if flag == "m":
            return value, args[i:]
    return "", []


_NODE_FLAGS = {
    "--no-warnings",
    "--trace-warnings",
    "--trace-uncaught",
    "--no-deprecation",
    "--trace-deprecation",
    "--throw-deprecation",
    "--enable-source-maps",
    "--experimental-strip-types",
    "--experimental-vm-modules",
    "--experimental-test-coverage",
    "--experimental-test-module-mocks",
    "--test-only",
    "--test-forbid-only",
    "--test-force-exit",
    "--test-randomize",
    "--test-update-snapshots",
    "--test-coverage-include-all",
}
_NODE_VALUE_OPTIONS = {
    "--test-reporter",
    "--test-reporter-destination",
    "--test-concurrency",
    "--test-name-pattern",
    "--test-skip-pattern",
    "--test-timeout",
    "--test-shard",
    "--test-global-setup",
    "--test-isolation",
    "--experimental-test-isolation",
    "--test-random-seed",
    "--test-rerun-failures",
    "--experimental-test-tag-filter",
    "--test-coverage-branches",
    "--test-coverage-functions",
    "--test-coverage-lines",
    "--test-coverage-include",
    "--test-coverage-exclude",
}


def _node_test_runner(args: list[str]) -> bool:
    options = iter(args)
    test = False
    for arg in options:
        if arg == "--" or not arg.startswith("-") or arg == "-":
            break
        if arg == "--test":
            test = True
            continue
        if (
            arg in _NODE_FLAGS
            or arg == "--unhandled-rejections=strict"
            or re.fullmatch(r"--max-old-space-size=\d+", arg)
        ):
            continue
        name, joined, value = arg.partition("=")
        if name not in _NODE_VALUE_OPTIONS:
            return False
        if not joined:
            value = next(options, "")
            if value.startswith("-"):
                return False
        if not value:
            return False
    return test


def _shell_gate(args: list[str]) -> Literal["heavy", "light"]:
    """Only non-interactive noexec mode can admit an opaque script."""
    noexec = False
    options = iter(args)
    for arg in options:
        if arg == "--" or not arg.startswith(("-", "+")) or arg == "-":
            break
        if not re.fullmatch(r"-[aeflnuvxc]*o?", arg):
            return "heavy"
        noexec |= "n" in arg
        if arg.endswith("o"):
            option = next(options, "")
            if option == "noexec":
                noexec = True
            elif option not in {"errexit", "nounset", "pipefail", "xtrace"}:
                return "heavy"
        if "c" in arg:
            script = next(options, "")
            if not script or script.startswith(("-", "+")):
                return "heavy"
            if not noexec:
                return classify_gate_command(script)
            break
    return "light" if noexec else "heavy"


def classify_gate_command(command: Sequence[str] | str) -> Literal["heavy", "light"]:
    """Only identified serial checks leave the heavy lane. Never evaluate shell text."""
    if os.environ.get(CLASS_ENVIRONMENT) == "heavy":
        return "heavy"
    if isinstance(command, str):
        if not re.fullmatch(
            r"""(?:[^'";&|\n`$()\\]|'[^']*'|"(?:[^"\\`$]|\$(?=")|\\.)*"|\\.)*""",
            command,
        ):
            return "heavy"
        try:
            command = shlex.split(command)
        except ValueError:
            return "heavy"
    if not command:
        return "heavy"
    name, args = Path(command[0]).name, list(command[1:])
    if name in {"sh", "bash", "zsh", "dash"}:
        return _shell_gate(args)
    if re.fullmatch(r"python(?:\d+(?:\.\d+)?)?", name):
        name, args = _python_test_runner(args)
        if name not in {"pytest", "py.test", "unittest"}:
            return "heavy"
    if name in {"pytest", "py.test"}:
        for arg in args:
            if arg == "--":
                break
            if re.fullmatch(
                r"-[qvsxlf]*n(?:=?(?:auto|logical|\d+))?|--numprocesses(?:=.*)?", arg
            ):
                return "heavy"
        return "light"
    if name == "node":
        return "light" if _node_test_runner(args) else "heavy"
    if name in {
        "unittest",
        "test",
        "[",
        "true",
        "false",
        "echo",
        "printf",
        "shellcheck",
    }:
        return "light"
    return "heavy"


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
    """One line naming who holds the lock, or an explicit non-claim."""

    if holder is None:
        return "an unrecorded holder"
    return (
        f"pid {holder.get('pid')} since {holder.get('started_at')} "
        f"({holder.get('purpose')}; cwd {holder.get('cwd')})"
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


@contextlib.contextmanager
def hold(
    purpose: str,
    *,
    wait_seconds: float | None = None,
    stream: TextIO | None = None,
    lock_class: str = "heavy",
) -> Iterator[str]:
    """Hold the host gate lock around one whole block; yield ``held`` or ``nested``.

    ``nested`` means an ancestor started this block while holding the lock:
    its token is inherited and names the live holder, so waiting would be
    waiting for oneself. A stale token — a dead holder, or a lock now held by
    someone else — never counts.
    """

    out = sys.stderr if stream is None else stream
    bound = wait_bound(wait_seconds)
    if lock_class not in ("heavy", "light"):
        raise HostGateUnavailable(f"unknown host gate class: {lock_class}")
    base = lock_path()
    path = base if lock_class == "heavy" else base.with_name(base.name + ".light")
    holder_key = (
        HOLDER_ENVIRONMENT if lock_class == "heavy" else HOLDER_ENVIRONMENT + "_LIGHT"
    )
    token = os.environ.get(holder_key)
    if token and _held_by_ancestor(path, token):
        with _stops_raise():
            yield "nested"
        return
    descriptor = _open(path)
    try:
        with _queued(path) as first:
            if not (first() and _try_lock(descriptor)):
                _wait(descriptor, path, purpose, bound, first, out)
        token = secrets.token_hex(16)
        record = {
            "pid": os.getpid(),
            "token": token,
            "purpose": purpose[:_PURPOSE_LIMIT],
            "cwd": os.getcwd(),
            "started_at": _now(),
        }
        os.ftruncate(descriptor, 0)
        os.pwrite(descriptor, json.dumps(record, sort_keys=True).encode("utf-8"), 0)
        # Exported for every gate this holder starts: the token proves the hold,
        # and the path keeps a child whose HOME was redirected on the same file.
        exported = {holder_key: token, LOCK_ENVIRONMENT: str(base)}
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
            with contextlib.suppress(OSError):
                os.ftruncate(descriptor, 0)
    finally:
        # Closing the descriptor is what releases the lock, here and on any crash.
        os.close(descriptor)


def _wait(
    descriptor: int,
    path: Path,
    purpose: str,
    bound: float,
    first: Callable[[], bool],
    out: TextIO,
) -> None:
    started = time.monotonic()
    reported = started
    try:
        # Announced inside the `try`: a stop that lands while the line is still
        # being written, just after a watcher read it, is this wait's interrupt.
        print(
            f"host gate lock {path} is held by {describe(_read_holder(descriptor))}; {purpose} waits "
            f"up to {bound:g}s",
            file=out,
            flush=True,
        )
        while True:
            waited = time.monotonic() - started
            if waited >= bound:
                raise HostGateBusy(
                    f"host gate lock {path} is still held after {waited:.0f}s by "
                    f"{describe(_read_holder(descriptor))}; {purpose} did not run"
                )
            time.sleep(min(POLL_SECONDS, bound - waited))
            if first() and _try_lock(descriptor):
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
                    f"{describe(_read_holder(descriptor))} after "
                    f"{reported - started:.0f}s",
                    file=out,
                    flush=True,
                )
    except KeyboardInterrupt as error:
        raise HostGateInterrupted(
            f"interrupted after {time.monotonic() - started:.0f}s waiting for the "
            f"host gate lock {path}; {purpose} did not run"
        ) from error


def status() -> str:
    """``free``, or the current holder; never waits and never takes the lock for long."""

    descriptor = _open(lock_path())
    try:
        if _try_lock(descriptor):
            return "free"
        return f"held by {describe(_read_holder(descriptor))}"
    finally:
        os.close(descriptor)


def call(
    purpose: str, block: Callable[[], int], *, wait_seconds: float | None = None
) -> int:
    """Run ``block`` as the holder, or inside its own holder; return its status.

    A lock that stays busy past the bound, a wait that is interrupted, or a lock
    that cannot be taken at all returns a named refusal instead: the block did
    not run, so it has no status to give.
    """

    try:
        with hold(purpose, wait_seconds=wait_seconds):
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


def spawn(argv: Sequence[str], *, grace: float | None = None, **popen: Any) -> int:
    """Run one gate argv to completion and return its own status (`Popen`'s).

    Installs no handler: a stop reaches the caller as its usual exception, the
    gate is ended within ``grace`` (default `STOP_GRACE_SECONDS`), and the stop
    is raised again, so a stopped caller neither goes on nor records a result.
    Raises `OSError` when the gate cannot start.
    """

    child = subprocess.Popen(list(argv), **popen)
    try:
        return child.wait()
    except BaseException:
        _end(child, STOP_GRACE_SECONDS if grace is None else grace)
        raise


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="print free or the current holder")
    runner = commands.add_parser(
        "run", help="run one whole gate block under the host gate lock"
    )
    runner.add_argument("--wait-seconds", type=float)
    runner.add_argument("--purpose")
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
        return call(purpose, block, wait_seconds=args.wait_seconds)
    except KeyboardInterrupt:
        print(f"host gate lock: {purpose} was interrupted", file=sys.stderr)
        return 128 + signal.SIGINT


if __name__ == "__main__":  # pragma: no cover - exercised as a subprocess
    raise SystemExit(main())
