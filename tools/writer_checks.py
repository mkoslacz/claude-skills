#!/usr/bin/env python3
"""Run a writer's targeted checks against what its own sandbox can do.

`references/execution-cost-controls.md` → `Writer test scope` gives a writer the
targeted checks its change reaches and gives `final-integration` what the
writer's environment cannot execute. This module is how a writer keeps that
split: it measures a small closed set of capabilities inside the sandbox it runs
in, never starts a check that declares one the sandbox denies, and after the
first environment refusal of a family starts no further check of that family —
repetitions included — while every other family keeps running.

A capability is known only from a measurement taken here, or from a refusal a
check actually met; a sandbox setting such as ``network_access`` is never read
as one. A check that did not run is pending for ``final-integration``: this
module never reports it as passed and never as a product failure, and it never
executes a pending check outside the sandbox — the integrator reads the list and
runs what it admits. The ledger is one launch's scratch record under ``/tmp``,
never lifecycle state and never evidence of a verdict.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import re
import shlex
import socket
import subprocess
import sys
from collections.abc import Callable, Iterator, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

#: Where `tools/wave_driver.py` places each writer launch's ledger: writable in
#: the delegated `workspace-write` sandbox and readable by the orchestrator.
LEDGER_ROOT = Path("/tmp/plumbrule-writer-checks")
PENDING_OWNER = "final-integration"
#: EPERM as the failing process itself reports it — Python's `[Errno 1]`
#: rendering or libuv's `EPERM: operation not permitted` — which is what a
#: sandbox's refusal looks like. The bare English phrase is not enough: an
#: assertion message can quote it. A failure without this form is the check's
#: own result; a refusal only the writer can recognise is recorded by `refused`.
REFUSAL_PATTERN = re.compile(
    r"\[Errno 1\] Operation not permitted|\bEPERM: operation not permitted",
    re.IGNORECASE,
)
#: `EX_TEMPFAIL`: the check did not run here, so it has no result to give.
PENDING_EXIT = 75
PROBE_TIMEOUT_SECONDS = 10.0


class WriterChecksError(RuntimeError):
    """The ledger cannot be used; no check ran."""


def _probe_loopback_listen() -> tuple[str, str]:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
    except PermissionError as error:
        return "denied", f"{type(error).__name__}: {error}"
    except OSError as error:
        return "unknown", f"{type(error).__name__}: {error}"
    return "available", "bound and listened on 127.0.0.1"


def _probe_process_inspection() -> tuple[str, str]:
    try:
        completed = subprocess.run(
            ["ps", "-p", str(os.getpid())],
            capture_output=True,
            text=True,
            timeout=PROBE_TIMEOUT_SECONDS,
            check=False,
        )
    except PermissionError as error:
        return "denied", f"{type(error).__name__}: {error}"
    except (OSError, subprocess.SubprocessError) as error:
        return "unknown", f"{type(error).__name__}: {error}"
    if completed.returncode == 0:
        return "available", "ps -p <own pid> exited 0"
    detail = (completed.stderr or completed.stdout).strip()[:300]
    status = "denied" if REFUSAL_PATTERN.search(detail) else "unknown"
    return status, f"ps exited {completed.returncode}: {detail}"


#: The closed set a check may declare with ``--requires``.
CAPABILITIES: dict[str, Callable[[], tuple[str, str]]] = {
    "loopback-listen": _probe_loopback_listen,
    "process-inspection": _probe_process_inspection,
}


def ledger_path(brief: Path, agent: str) -> Path:
    """One writer launch's ledger, named for the brief that launch was handed.

    Every prepared run writes its briefs into a directory of its own, so two
    guides, two waves or a relaunch on one base never share a ledger, and a
    fresh launch re-measures its sandbox instead of inheriting old refusals.
    """

    digest = hashlib.sha256(str(brief).encode("utf-8")).hexdigest()[:16]
    slug = "".join(char if char.isalnum() else "-" for char in agent.lower())
    return LEDGER_ROOT / f"{digest}-{slug.strip('-') or 'agent'}.jsonl"


def _now() -> str:
    # `timezone.utc`, not 3.11's `UTC`: this runs under whatever `python3` the
    # writer's sandbox resolves, which the toolkit's own floor does not bind.
    return datetime.now(timezone.utc).isoformat(timespec="seconds")  # noqa: UP017


@contextlib.contextmanager
def _locked(path: Path) -> Iterator[int]:
    import fcntl

    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        owner = Path(os.path.realpath(path.parent)).stat().st_uid
        if path.parent.is_symlink() or owner != os.getuid():
            raise WriterChecksError(
                f"ledger directory {path.parent} is not this user's own directory"
            )
        descriptor = os.open(
            path,
            os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_CLOEXEC | os.O_NOFOLLOW,
            0o600,
        )
    except OSError as error:
        raise WriterChecksError(f"cannot open the ledger {path}: {error}") from error
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield descriptor
    finally:
        os.close(descriptor)


def _events(descriptor: int) -> list[dict[str, Any]]:
    chunks: list[bytes] = []
    offset = 0
    while chunk := os.pread(descriptor, 65536, offset):
        chunks.append(chunk)
        offset += len(chunk)
    events: list[dict[str, Any]] = []
    for line in b"".join(chunks).decode("utf-8", "replace").splitlines():
        with contextlib.suppress(ValueError):
            event = json.loads(line)
            if isinstance(event, dict):
                events.append(event)
    return events


def _append(descriptor: int, event: dict[str, Any]) -> None:
    os.write(descriptor, (json.dumps(event, sort_keys=True) + "\n").encode("utf-8"))


def _capability(
    descriptor: int, events: list[dict[str, Any]], name: str
) -> dict[str, Any]:
    """This sandbox's reading of ``name``: a refusal met, a probe, or a new probe."""

    for event in reversed(events):
        if event.get("event") == "refusal" and name in event.get("requires", ()):
            return {"status": "denied", "detail": event.get("refusal")}
        if event.get("event") == "probe" and event.get("capability") == name:
            return event
    status, detail = CAPABILITIES[name]()
    probe = {
        "event": "probe",
        "capability": name,
        "status": status,
        "detail": detail,
        "at": _now(),
    }
    _append(descriptor, probe)
    events.append(probe)
    return probe


def _pending(
    descriptor: int, check: dict[str, Any], reason: str, not_started: int
) -> int:
    _append(descriptor, {**check, "event": "pending", "reason": reason})
    print(
        f"writer-check pending for {PENDING_OWNER}: family {check['family']}: "
        f"{reason}; {not_started} of {check['repeat']} run(s) not started: "
        f"{shlex.join(check['command'])}"
    )
    return PENDING_EXIT


def run_check(
    ledger: Path,
    *,
    family: str,
    command: Sequence[str],
    requires: Sequence[str] = (),
    repeat: int = 1,
) -> int:
    """Run one targeted check here, or record it as pending; return its status."""

    needs = sorted(set(requires))
    check: dict[str, Any] = {
        "family": family,
        "command": list(command),
        "cwd": os.getcwd(),
        "requires": needs,
        "repeat": repeat,
        "at": _now(),
    }
    with _locked(ledger) as descriptor:
        events = _events(descriptor)
        for name in needs:
            reading = _capability(descriptor, events, name)
            if reading["status"] == "denied":
                return _pending(
                    descriptor,
                    check,
                    f"needs {name}, which this sandbox denies ({reading['detail']})",
                    repeat,
                )
        refused = next(
            (
                event
                for event in reversed(events)
                if event.get("event") == "refusal" and event.get("family") == family
            ),
            None,
        )
        if refused is not None:
            return _pending(
                descriptor,
                check,
                f"its family was refused at {refused.get('at')}: "
                f"{refused.get('refusal')}",
                repeat,
            )
    for run in range(1, repeat + 1):
        try:
            completed = subprocess.run(
                list(command),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
                check=False,
            )
        except OSError as error:
            output, returncode = f"{type(error).__name__}: {error}\n", 127
        else:
            output, returncode = completed.stdout, completed.returncode
        sys.stdout.write(output)
        if returncode == 0:
            continue
        refusal = next(
            (
                line.strip()
                for line in output.splitlines()
                if REFUSAL_PATTERN.search(line)
            ),
            None,
        )
        with _locked(ledger) as descriptor:
            if refusal is None:
                _append(
                    descriptor,
                    {**check, "event": "ran", "runs": run, "exit": returncode},
                )
                print(
                    f"writer-check failed: family {family} exited {returncode} on run "
                    f"{run} of {repeat}: {shlex.join(command)}"
                )
                return returncode
            _append(
                descriptor,
                {
                    **check,
                    "event": "refusal",
                    "refusal": refusal[:500],
                    "cause": "the environment refused an operation this check needs",
                },
            )
            return _pending(
                descriptor,
                check,
                f"the environment refused it on run {run}: {refusal[:500]}",
                repeat - run,
            )
    with _locked(ledger) as descriptor:
        _append(descriptor, {**check, "event": "ran", "runs": repeat, "exit": 0})
    print(f"writer-check ran: family {family}, {repeat} of {repeat} run(s) exited 0")
    return 0


def record_refusal(
    ledger: Path,
    *,
    family: str,
    command: str,
    refusal: str,
    cause: str,
    requires: Sequence[str] = (),
) -> None:
    """Record a refusal the signature cannot see, and the check it left pending."""

    check: dict[str, Any] = {
        "family": family,
        "command": shlex.split(command),
        "cwd": os.getcwd(),
        "requires": sorted(set(requires)),
        "repeat": 1,
        "at": _now(),
    }
    with _locked(ledger) as descriptor:
        _append(
            descriptor,
            {**check, "event": "refusal", "refusal": refusal, "cause": cause},
        )
        _append(
            descriptor, {**check, "event": "pending", "reason": f"refused: {refusal}"}
        )


def pending_checks(ledger: Path) -> list[dict[str, Any]]:
    """Every distinct check this launch left for integration, oldest first."""

    with _locked(ledger) as descriptor:
        events = _events(descriptor)
    seen: dict[tuple[str, str, str], dict[str, Any]] = {}
    for event in events:
        argv = event.get("command")
        if event.get("event") != "pending" or not (
            isinstance(argv, list) and all(isinstance(word, str) for word in argv)
        ):
            continue
        command = shlex.join(argv)
        seen.setdefault(
            (str(event.get("family")), command, str(event.get("cwd"))),
            {
                "owner": PENDING_OWNER,
                "status": "not run in the writer's sandbox; pending, never a pass",
                "family": event.get("family"),
                "command": command,
                "cwd": event.get("cwd"),
                "repeat": event.get("repeat"),
                "requires": event.get("requires"),
                "reason": event.get("reason"),
            },
        )
    return list(seen.values())


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--ledger", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    runner = commands.add_parser("run", help="run one targeted check, or pend it")
    runner.add_argument("--family", required=True)
    runner.add_argument(
        "--requires", action="append", default=[], choices=sorted(CAPABILITIES)
    )
    runner.add_argument("--repeat", type=int, default=1)
    runner.add_argument("check", nargs=argparse.REMAINDER)
    refused = commands.add_parser(
        "refused", help="record a refusal the runner could not see"
    )
    refused.add_argument("--family", required=True)
    refused.add_argument("--command", dest="check", required=True)
    refused.add_argument("--refusal", required=True)
    refused.add_argument("--cause", required=True)
    refused.add_argument(
        "--requires", action="append", default=[], choices=sorted(CAPABILITIES)
    )
    commands.add_parser("pending", help="print the checks left for integration")
    args = parser.parse_args(argv)
    try:
        if args.command == "run":
            check = list(args.check)
            if check[:1] == ["--"]:
                check = check[1:]
            if not check:
                parser.error("run needs the check argv after --")
            if args.repeat < 1:
                parser.error("--repeat must be at least 1")
            return run_check(
                args.ledger,
                family=args.family,
                command=check,
                requires=args.requires,
                repeat=args.repeat,
            )
        if args.command == "refused":
            try:
                words = shlex.split(args.check)
            except ValueError as error:
                parser.error(f"--command is not one shell command: {error}")
            if not (words and args.family.strip() and args.refusal.strip()):
                parser.error("refused needs a family, a command and the refusal")
            record_refusal(
                args.ledger,
                family=args.family,
                command=args.check,
                refusal=args.refusal,
                cause=args.cause,
                requires=args.requires,
            )
            return 0
        pending = pending_checks(args.ledger)
    except WriterChecksError as error:
        print(f"WRITER_CHECKS: {error}", file=sys.stderr)
        return 2
    for item in pending:
        print(json.dumps(item, sort_keys=True))
    if not pending:
        print("none")
    return 0


if __name__ == "__main__":  # pragma: no cover - exercised as a subprocess
    raise SystemExit(main())
