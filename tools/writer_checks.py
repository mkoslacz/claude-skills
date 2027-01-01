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
runs what it admits. The ledger is one launch's scratch record, under ``/tmp`` by
default, never lifecycle state and never evidence of a verdict.
"""

from __future__ import annotations

import argparse
import contextlib
import errno
import hashlib
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

#: The default location for each writer launch's ledger: writable in
#: the delegated `workspace-write` sandbox and readable by the orchestrator.
LEDGER_ROOT = Path("/tmp/plumbrule-writer-checks")
PENDING_OWNER = "final-integration"
#: EPERM as the failing process itself reports it — Python's `[Errno 1]`
#: rendering or libuv's `EPERM: operation not permitted` — which is what a
#: sandbox's refusal looks like, read in the capability probe's own `ps`
#: output. The bare English phrase is not enough: an assertion message can
#: quote it.
REFUSAL_PATTERN = re.compile(
    r"\[Errno 1\] Operation not permitted|\bEPERM: operation not permitted",
    re.IGNORECASE,
)
#: A check's output can quote even the whole signature — an assertion that
#: expected the refusal, the source line a traceback prints, a doctest's expected
#: output, a runner's diff — so a check's refusal is read from the structure its
#: runtime prints an error record in, never from where the words appear:
#:
#: - CPython: the record ending a traceback printed from column 0 (inside an
#:   exception group, behind its `| ` gutter), right after its deeper-indented
#:   frames, when it is an `OSError` whose errno slot reads `[Errno 1]` and whose
#:   words are the kernel's `operation not permitted` (asyncio puts its own
#:   before them); pytest: the line that opens an `E` group, when it is that
#:   record.
#: - Node: only the runtime's own print of an error object — the uncaught print
#:   (its header follows the source excerpt's caret and `Node.js v…` ends it),
#:   an entry of `node --test`'s failing-tests summary (`test at …` then `✖ …`),
#:   or a failing TAP point that is neither TODO nor SKIP (`node --test` piped on
#:   Node 22) — and only an object the runtime raised: no JavaScript stack, or a
#:   first frame in Node's core. It counts when its own top-level `code` is
#:   `'EPERM'`, or, printing no `code`, when its message is libuv's (`listen
#:   EPERM: …`, `EPERM: …, chown …`, `kill EPERM`, `connect EPERM <address>`,
#:   `spawn <file> EPERM`). Its own `[cause]:` is read the same way.
#:
#: Every record read at those places must be a refusal. One other failure record
#: in the same output — an assertion after a handled, logged refusal, the
#: exception whose message quotes a whole refusal traceback, another test's
#: failure — keeps the check's own result: a refusal never excuses a failure
#: beside it. So a group member CPython prints without a traceback (never
#: raised) is read at its own record, and every failing-tests entry is read
#: through its body. Not a record of its own: a TODO or SKIP point or entry (a
#: `# …` after Node's own duration that is not `EXPECTED FAILURE`); a progress
#: row (unittest's bare `E`, pytest's `E  [100%]`); a `node --test` point
#: derived from others — TAP's `subtestsFailed`, and a `cancelledByParent` test
#: that never started (`duration_ms: 0`; Node's cancellation under an entry with
#: no duration of its own); a nested group's own record; a chain's root.
#:
#: Anything else stays the check's own result: a runner that prints the error
#: its own way (mocha, vitest, jest) cannot be told apart from its diffs, and a
#: test that throws its own EPERM object is the test's failure. A refusal only
#: the writer can recognise is recorded by `refused`.
_TRACEBACK_HEADER = "Traceback (most recent call last):"
_GROUP_TRACEBACK = "Exception Group Traceback (most recent call last):"
_GROUP_HEADER = f"+ {_GROUP_TRACEBACK}"
_PYTHON_REFUSAL = re.compile(
    r"(?:PermissionError|OSError): \[Errno 1\] .*operation not permitted", re.IGNORECASE
)
_GUTTER = re.compile(r"^\s*(?:\|(?: |$))+")
_GROUP_MEMBER = re.compile(r"\+(-\+)?-+ (?:\d+|\.\.\.) -+")
_GROUP_RECORD = re.compile(r".* \(\d+ sub-exceptions?\)")
_CHAINED = frozenset(
    {
        "The above exception was the direct cause of the following exception:",
        "During handling of the above exception, another exception occurred:",
    }
)
_PYTEST_LINE = re.compile(r"E(?:\s|$)")
_UNITTEST_RULE = re.compile(r"-{70}")
_UNITTEST_BLOCK = re.compile(r"={70}")
_PYTEST_BANNER = re.compile(r"=+ (?:FAILURES|ERRORS) =+")
_PYTEST_SECTION = re.compile(r"_+ .+ _+")
_SEPARATOR = re.compile(r"[=-]{3,}(?: .+ [=-]{3,})?")
#: CPython's own words for an exception it reported and did not die of.
_NOT_FATAL = ("Exception ignored", "Exception in thread ")
#: A report the standard library prints and the process goes on past: a
#: finalizer `weakref` runs at exit, and asyncio's exception handler, whose
#: context lines (`future: <Task …>`, `handle: <Handle …>`) precede it.
_FINALIZER_FRAME = re.compile(r'\s+File ".*[/\\]weakref\.py", line \d+, in _exitfunc')
_ASYNCIO_CONTEXT = re.compile(
    r"(?:future|task|handle|protocol|transport|socket|asyncgen): <"
)
#: pytest's own progress counter (`[ 50%]`, `[1/2]`) or duration (`530.1us`).
_PROGRESS_ROW = re.compile(
    r"E(?:\s+(?:\[\s*\d+(?:%|/\d+)\]|[\d.]+(?:us|ms|s)|\d+m \d+s|\d+h \d+m))?"
)
_NODE_RECORD = re.compile(r"(?:\[cause\]: )?(\[?)Error: (.*?)(?:\] \{|\])?")
_NODE_CARET = re.compile(r"\^+")
_NODE_TRAILER = re.compile(r"Node\.js v\d")
_NODE_TEST_AT = re.compile(r"test at .+:\d+:\d+")
#: Node's own duration of an entry ends its line, `(<ms>.<fraction>ms)`, or
#: comes just before its directive: a todo or skip reason, or `EXPECTED
#: FAILURE` (an expected failure that passed, a real failure). A title can hold
#: the same text, so only the last duration on the line is Node's.
_NODE_DURATION = re.compile(r"\(\d+\.\d+ms\)(?: # .*)?$")
_NODE_REASON = re.compile(
    r"\(\d+\.\d+ms\) # (?!EXPECTED FAILURE$)(?!.*\(\d+\.\d+ms\)).+$"
)
_NODE_CANCELLED = "'test did not finish before its parent and was cancelled'"
_TAP_DIRECTIVE = re.compile(r"\s#\s*(?:TODO|SKIP)\b", re.IGNORECASE)
_LIBUV_EPERM = re.compile(r"(?:[a-z]+ (?:\S+ )?)?EPERM(?::|$| \S+$)")
_NODE_CORE_FRAME = re.compile(r"(?:at )?(?:async )?(?:.* \()?node:")
_NODE_REFUSAL_CODE = frozenset({"code: 'EPERM'", "code: 'EPERM',"})
_COLOUR = re.compile(r"\x1b\[[0-9;]*m")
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
    legacy = LEDGER_ROOT / f"{digest}-{slug.strip('-') or 'agent'}.jsonl"
    override = os.environ.get("PLUMBRULE_WRITER_CHECKS_DIR")
    if override is None:
        return legacy
    directory = Path(override)
    if not directory.is_absolute():
        raise ValueError("PLUMBRULE_WRITER_CHECKS_DIR must be an absolute path")
    if legacy.exists() or legacy.with_suffix(".start-native.jsonl").exists():
        return legacy
    return directory / legacy.name


def _now() -> str:
    # `timezone.utc`, not 3.11's `UTC`: this runs under whatever `python3` the
    # writer's sandbox resolves, which the toolkit's own floor does not bind.
    return datetime.now(timezone.utc).isoformat(timespec="seconds")  # noqa: UP017


def _head_commit() -> str:
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=os.getcwd(),
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except (OSError, subprocess.CalledProcessError) as error:
        raise WriterChecksError(
            "writer checks require a committed Git worktree"
        ) from error
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise WriterChecksError("writer checks could not resolve the worktree commit")
    return commit


def normalise_corpus_command(command: Sequence[str], expected: Sequence[str]) -> bool:
    words = list(command)
    while words:
        if words[0] == "timeout":
            if len(words) < 3 or not re.fullmatch(r"\d+(?:\.\d+)?", words[1]):
                return False
            del words[:2]
            continue
        if words[0] == "env":
            words.pop(0)
            if not words:
                return False
            if words and words[0].startswith("-"):
                return False
        assignment = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)=", words[0])
        if assignment is not None:
            if assignment.group(1).startswith("LIFECYCLE_GATE_"):
                return False
            words.pop(0)
            continue
        break
    return words == list(expected)


def ledger_rows(brief: Path) -> list[dict[str, Any]]:
    try:
        text = brief.read_text(encoding="utf-8")
    except OSError:
        return []
    match = re.search(r"(?ms)^## Test scope\s*\n```json\s*\n(.*?)\n```", text)
    if match is None:
        return []
    try:
        scope = json.loads(match.group(1))
        ledger = Path(scope["checks_ledger"])
    except (KeyError, TypeError, json.JSONDecodeError):
        return []
    if not ledger.is_file():
        return []
    with _locked(ledger) as descriptor:
        return _events(descriptor)


def corpus_check_record(
    brief: Path, worktree: Path, commit: str, expected: Sequence[str]
) -> bool:
    cwd = str(worktree.resolve())
    try:
        rows = ledger_rows(brief)
    except WriterChecksError:
        return False
    return any(
        row.get("event") == "ran"
        and row.get("exit") == 0
        and row.get("commit") == commit
        and isinstance(row.get("cwd"), str)
        and bool(row["cwd"])
        and str(Path(row["cwd"]).resolve()) == cwd
        and isinstance(row.get("command"), list)
        and all(isinstance(word, str) for word in row["command"])
        and normalise_corpus_command(row["command"], expected)
        for row in rows
    )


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
        "commit": _head_commit(),
        "at": _now(),
    }
    _append(descriptor, probe)
    events.append(probe)
    return probe


def _output_lines(output: str) -> tuple[list[str], list[bool]]:
    """Output lines without colour, an exception group's gutter lifted off.

    Beside them, which lines belong to an exception group's print.
    """

    lines: list[str] = []
    in_group: list[bool] = []
    grouped = False
    for raw in output.splitlines():
        line = _COLOUR.sub("", raw.rstrip())
        body = line.lstrip()
        if body == _GROUP_HEADER:
            grouped = True
        elif grouped and not body.startswith(("|", "+")):
            grouped = False
        lines.append(_GUTTER.sub("", line) if grouped else line)
        in_group.append(grouped)
    return lines, in_group


def environment_refusal(output: str, returncode: int = 1) -> str | None:
    """The first OS refusal a check's output records, when it records no other failure."""

    lines, in_group = _output_lines(output)
    depths = [len(line) - len(line.lstrip()) for line in lines]

    def block_end(number: int) -> int:
        """Where the lines indented under ``number`` end, blank lines included."""
        end = number + 1
        while end < len(lines) and (not lines[end] or depths[end] > depths[number]):
            end += 1
        return end

    def node_refusal(header: int, end: int) -> str | None:
        """The error object Node printed at ``header`` or its own cause, if EPERM."""
        node = _NODE_RECORD.fullmatch(lines[header].lstrip())
        if node is None:
            return None
        base = depths[header]
        frames = [
            index
            for index in range(header + 1, end)
            if depths[index] == base + 4 and lines[index].lstrip().startswith("at ")
        ]
        # The object's own properties open after its header (`[Error: …] {`) or
        # after its last stack frame, and close at its own depth.
        opener = (
            header
            if not frames and lines[header].endswith(" {")
            else next((i for i in frames if lines[i].endswith(" {")), None)
        )
        own: list[int] = []
        if opener is not None:
            for index in range(opener + 1, end):
                if lines[index] and depths[index] <= base:
                    break
                if depths[index] == base + 2:
                    own.append(index)
        first = lines[frames[0]].strip() if frames else ""
        if not ((node[1] and not frames) or _NODE_CORE_FRAME.match(first)):
            return None
        # An error's `[cause]` is never read: a wrapper, whoever raised it, is a
        # failure of its own, and the refusal it carries only its reason.
        codes = {
            lines[i].strip() for i in own if lines[i].lstrip().startswith("code: ")
        }
        # Its own `code`, when printed, decides; its message only when absent.
        refused = _NODE_REFUSAL_CODE & codes if codes else _LIBUV_EPERM.match(node[2])
        return lines[header].strip() if refused else None

    # A runner frames what follows as its own report of a failure: a unittest
    # `ERROR:`/`FAIL:` block (its header, a test's docstring line, its rule), a
    # section under pytest's FAILURES/ERRORS banner. Any other separator ends it.
    framed: list[bool] = []
    inside = pytest = False
    header: int | None = None
    for number, line in enumerate(lines):
        if _UNITTEST_BLOCK.fullmatch(line):
            header, inside = number + 1, False
        elif _UNITTEST_RULE.fullmatch(line):
            inside = (
                header is not None
                and header < number <= header + 2
                and lines[header].startswith(("ERROR: ", "FAIL: "))
            )
            header = None
        elif _PYTEST_BANNER.fullmatch(line):
            pytest, inside = True, False
        elif pytest and _PYTEST_SECTION.fullmatch(line):
            inside = True
        elif _SEPARATOR.fullmatch(line):
            # A `-` rule opens a section's captured output; a `=` one ends
            # pytest's FAILURES/ERRORS report, the sections under it with it.
            inside, pytest = False, pytest and line[0] == "-"
        framed.append(inside)
    # Lines of CPython's exception reports: tracebacks up to their records,
    # chain sentences, group prints. `closing[n]`: from `n` on there is nothing
    # else, so a report before `n` is what the process printed last.
    reported = [not line or group for line, group in zip(lines, in_group, strict=True)]
    for number, line in enumerate(lines):
        if line == _TRACEBACK_HEADER:
            for index in range(number, min(block_end(number) + 1, len(lines))):
                reported[index] = True
        elif line in _CHAINED:
            reported[number] = True
    closing = [True] * (len(lines) + 1)
    for number in range(len(lines) - 1, -1, -1):
        closing[number] = closing[number + 1] and reported[number]
    # A report CPython says it ignored, a thread died of, a finalizer raised at
    # exit or asyncio's handler logged, with every link of its chain and every
    # line of its group: the process went on, so its exit is not that report's.
    survived: set[int] = set()
    going_on = False
    for number, line in enumerate(lines):
        # A group print opens at its own header, even straight after another's.
        opens = line.lstrip() == _GROUP_HEADER or (
            line == _TRACEBACK_HEADER and not in_group[number]
        )
        if opens:
            before = next((lines[i] for i in range(number - 1, -1, -1) if lines[i]), "")
            if before not in _CHAINED:
                going_on = (
                    before.startswith(_NOT_FATAL)
                    or bool(_ASYNCIO_CONTEXT.match(before))
                    or bool(
                        number + 1 < len(lines)
                        and _FINALIZER_FRAME.fullmatch(lines[number + 1])
                    )
                )
            if going_on:
                survived.add(number)
        elif in_group[number] and going_on:
            survived.add(number)

    def attributed(record: int, report: int | None = None) -> bool:
        """A refusal a runtime or runner reports as the failure, not one printed.

        A program can print a refusal it handled (`traceback.print_exc()`, a
        logger) and fail for another reason it prints its own way; such a
        refusal is no evidence the environment refused the check. The report
        that ends the output is the process's death only when the process
        exited as one that died of it: status 1, never a signal.
        """
        return framed[record] or (
            returncode == 1 and closing[record + 1] and report not in survived
        )

    # The first refusal record; any other record read below returns None.
    first: str | None = None
    number, printed_from = 0, 0
    while number < len(lines):
        line = lines[number]
        record = line.lstrip()
        if line == _TRACEBACK_HEADER:
            # The record is the first line back at column 0 after the frames.
            end = block_end(number)
            if not (end < len(lines) and _PYTHON_REFUSAL.match(lines[end])):
                return None
            if attributed(end, number):
                first = first or lines[end]
        elif _GROUP_MEMBER.fullmatch(record) and number + 1 < len(lines):
            # CPython opens each member of an exception group here. One it raised
            # starts with its traceback, read above; one it never raised prints
            # none, so its own record is read here: its first line, or, in a
            # chain, its last link's (a chain's root is not read, as outside a
            # group). A nested group's own record, before its members, is not.
            closes = next(
                (
                    i
                    for i in range(number + 1, len(lines))
                    if lines[i].lstrip().startswith("+")
                ),
                len(lines),
            )
            inner = _GROUP_MEMBER.fullmatch(
                lines[closes].lstrip() if closes < len(lines) else ""
            )
            links = [i for i in range(number + 2, closes) if lines[i] in _CHAINED]
            own = number + 1
            if links:
                own = next(
                    (i for i in range(links[-1] + 1, closes) if lines[i]), closes
                )
            member = lines[own] if own < len(lines) else ""
            nested = member.endswith(_GROUP_TRACEBACK) or bool(
                not links and _GROUP_RECORD.fullmatch(member) and inner and inner[1]
            )
            if member != _TRACEBACK_HEADER and not nested:
                if not _PYTHON_REFUSAL.match(member):
                    return None
                if attributed(own, number):
                    first = first or member
        elif _PYTEST_LINE.match(line):
            # Only the line opening an `E` group is pytest's exception line; the
            # rest of the group is its message, where an assertion can quote it.
            # A progress row opens none: unittest's bare `E`, pytest's `E  [100%]`.
            opens_group = not (number and _PYTEST_LINE.match(lines[number - 1]))
            if opens_group and not _PROGRESS_ROW.fullmatch(line):
                if not _PYTHON_REFUSAL.match(line[1:].lstrip()):
                    return None
                first = first or line[1:].strip()
        elif _NODE_TRAILER.match(line):
            # Node's uncaught print: the error follows the source excerpt's caret.
            caret = next(
                (
                    index
                    for index in range(number - 1, printed_from - 1, -1)
                    if _NODE_CARET.fullmatch(lines[index].strip())
                ),
                None,
            )
            printed_from = number + 1
            header = next(
                (i for i in range((caret or 0) + 1, number) if lines[i]), None
            )
            if caret is not None and header is not None and not depths[header]:
                found = node_refusal(header, number)
                if not found:
                    return None
                if attributed(number):
                    first = first or found
        elif (
            _NODE_TEST_AT.fullmatch(line)
            and number + 1 < len(lines)
            and lines[number + 1][:1] in ("✖", "⚠")
        ):
            # Not a failure of its own: a todo, whose reason follows Node's own
            # duration, and a test its parent cancelled before it started, which
            # prints Node's cancellation and no duration. Any other entry is read.
            entry = lines[number + 1]
            below = block_end(number + 1)
            header = next((i for i in range(number + 2, below) if lines[i]), None)
            unstarted = (
                header is not None
                and lines[header].strip() == _NODE_CANCELLED
                and not _NODE_DURATION.search(entry)
            )
            if not (_NODE_REASON.search(entry) or unstarted):
                found = (
                    node_refusal(header, below)
                    if header is not None and depths[header] == 2
                    else None
                )
                if not found:
                    return None
                first = first or found
        elif record.startswith("not ok ") and not depths[number] % 4:
            end = block_end(number)
            body = [i for i in range(number + 1, end) if lines[i]]
            top: dict[str, str] = {}
            found = None
            if body and lines[body[0]].strip() == "---":
                keys = depths[body[0]]
                top = {
                    lines[i].split(":", 1)[0].strip(): lines[i].strip()
                    for i in body
                    if depths[i] == keys
                }
                stack = next(
                    (
                        i
                        for i in body
                        if depths[i] == keys and lines[i].strip() == "stack: |-"
                    ),
                    None,
                )
                frame = next(
                    (lines[i].strip() for i in body if stack and i > stack), ""
                )
                error = top.get("error", "").partition(": ")[2].strip("'\"")
                raised = (
                    _NODE_CORE_FRAME.match(frame)
                    if stack is not None
                    else _LIBUV_EPERM.match(error)
                )
                if raised and top.get("code") in _NODE_REFUSAL_CODE:
                    # A TAP point names only its test; its `error:` key is the record.
                    found = top.get("error", record)
            derived = top.get("failureType") == "failureType: 'subtestsFailed'" or (
                top.get("failureType") == "failureType: 'cancelledByParent'"
                and top.get("duration_ms") == "duration_ms: 0"
            )
            if not (_TAP_DIRECTIVE.search(record) or derived):
                if not found:
                    return None
                first = first or found
            # Its diagnostics are this point's own; no quote inside them is read.
            number = end
            continue
        number += 1
    return first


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


WRITER_SCRATCH_REL = Path(".plumbrule") / "tmp.noindex" / "scratch" / "writer"


def _git_toplevel(cwd: Path | None = None) -> Path | None:
    base = Path.cwd() if cwd is None else cwd
    try:
        top = subprocess.run(
            [
                "git",
                "--no-optional-locks",
                "-C",
                str(base),
                "rev-parse",
                "--show-toplevel",
            ],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if top.returncode != 0 or not top.stdout.strip():
        return None
    return Path(top.stdout.strip()).resolve()


def _writer_scratch_dir(toplevel: Path | None) -> Path | None:
    if toplevel is None:
        return None
    try:
        ignored = subprocess.run(
            [
                "git",
                "--no-optional-locks",
                "-C",
                str(toplevel),
                "check-ignore",
                "-q",
                WRITER_SCRATCH_REL.as_posix(),
            ],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if ignored.returncode != 0:
        return None
    scratch = toplevel / WRITER_SCRATCH_REL
    try:
        scratch.mkdir(parents=True, exist_ok=True)
    except OSError:
        return None
    return scratch


def _external_writer_tmpdir(toplevel: Path | None) -> Path | None:
    if toplevel is None:
        return None
    scratch = (
        Path(tempfile.gettempdir())
        / "plumbrule-writer"
        / hashlib.sha256(str(toplevel).encode()).hexdigest()[:16]
    )
    try:
        scratch.mkdir(parents=True, exist_ok=True)
        scratch = scratch.resolve()
        if scratch.is_relative_to(toplevel):
            return None
        tempfile.NamedTemporaryFile(dir=scratch).close()
    except OSError:
        return None
    return scratch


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
        "commit": _head_commit(),
        "requires": needs,
        "repeat": repeat,
        "at": _now(),
    }
    check_path = os.pathsep.join(
        filter(None, [os.path.dirname(sys.executable), os.environ.get("PATH")])
    )
    check_env = {**os.environ, "PATH": check_path}
    toplevel = _git_toplevel()
    scratch = _external_writer_tmpdir(toplevel) or _writer_scratch_dir(toplevel)
    if scratch is not None:
        check_env["TMPDIR"] = str(scratch)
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
                env=check_env,
            )
        except OSError as error:
            output, returncode = f"{type(error).__name__}: {error}\n", 127
            # Starting the check was refused: the error itself is the record.
            refusal = output.strip() if error.errno == errno.EPERM else None
        else:
            output, returncode = completed.stdout, completed.returncode
            refusal = environment_refusal(output, returncode) if returncode else None
        sys.stdout.write(output)
        if returncode == 0:
            continue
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
        "commit": _head_commit(),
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
