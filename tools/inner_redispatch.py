#!/usr/bin/env python3
"""Bound extra dispatch passes in the existing execution ledger, before launch.

The ledger remains the only durable state. A reservation is a cost event even
when its launch aborts; new session IDs and scratch directories buy no budget.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import re
import subprocess
import sys
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

DEFAULT_LIMIT = 1
HEADING = "## Internal dispatch cost"
#: A hunt is one reservation under one owner however many agents run inside it;
#: `references/execution-cost-controls.md` → `Hunt dispatch` bounds its brief.
HUNT_OWNER = "whole-scope-hunt"
COLUMNS = (
    "Guide",
    "Feedback",
    "Limit",
    "Cycle",
    "Kind",
    "Wave",
    "Agents",
    "Dispatch",
    "Cost event",
)
HEADER = "| " + " | ".join(COLUMNS) + " |"
KINDS = frozenset({"planned", "hunt", "repair", "integration"})
REQUEST_FIELDS = frozenset({"record", "feedback", "kind", "cycle", "dispatch"})
#: `Parent cycle` values (casefolded) that mean a standalone Goal: no cycle ledger.
STANDALONE_PARENTS = frozenset({"none", "none — standalone goal"})
#: Where `cycle_ledgers` looks: the committed tree, the index, the working files.
LEDGER_TREES = ("HEAD", "index", "worktree")


class InnerRedispatchError(ValueError):
    """A launch cannot establish remaining internal work budget."""


def _git(root: Path, *args: str, optional: bool = False) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode and not optional:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: cannot read committed execution evidence"
        )
    return result.stdout if result.returncode == 0 else ""


def _field(text: str, label: str) -> str | None:
    values = re.findall(
        r"^\*\*" + re.escape(label) + r":\*\*\s*`?([^`\n]+)`?\s*$", text, re.MULTILINE
    )
    if len(values) > 1:
        raise InnerRedispatchError(f"INNER_REDISPATCH: repeated {label}")
    return values[0].strip() if values else None


def limit_from_plan(guide: str) -> int:
    marker = "\n## Execution plan"
    plan = ("\n" + guide).rsplit(marker, 1)[-1]
    value = _field(plan, "Internal redispatch limit")
    if value is None:
        return DEFAULT_LIMIT
    if not re.fullmatch(r"[0-9]", value):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: plan limit must be an integer from 0 through 9"
        )
    return int(value)


def _relative(root: Path, value: object) -> str:
    if (
        not isinstance(value, str)
        or not value
        or any(char in value for char in "|\n\r`\\")
    ):
        raise InnerRedispatchError("INNER_REDISPATCH: unsafe artifact path")
    path = Path(value)
    if (
        path.is_absolute()
        or any(part in {".", ".."} for part in value.split("/"))
        or path.suffix != ".md"
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: artifact path must be exact repository-relative Markdown"
        )
    target = root / path
    if target.is_symlink() or not target.resolve().is_relative_to(root.resolve()):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: artifact escapes the target worktree"
        )
    return value


def _rows(text: str) -> list[tuple[str, ...]]:
    if HEADING not in text:
        return []
    if text.count(HEADING) != 1:
        raise InnerRedispatchError("INNER_REDISPATCH: repeated cost section")
    section = text.split(HEADING, 1)[1].split("\n## ", 1)[0].strip().splitlines()
    if (
        len(section) < 2
        or section[0] != HEADER
        or section[1] != "| " + " | ".join("---" for _ in COLUMNS) + " |"
    ):
        raise InnerRedispatchError("INNER_REDISPATCH: malformed execution cost table")
    rows = []
    for line in section[2:]:
        if not line.strip():
            continue
        cells = tuple(cell.strip() for cell in line.strip().strip("|").split("|"))
        if len(cells) != len(COLUMNS) or any(not cell for cell in cells):
            raise InnerRedispatchError("INNER_REDISPATCH: malformed execution cost row")
        if (
            cells[4] not in KINDS
            or not all(value.isdigit() for value in cells[2:4])
            or not cells[5].isdigit()
        ):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: malformed execution cost coordinates"
            )
        expected = hashlib.sha256(
            json.dumps(cells[:-1], separators=(",", ":")).encode()
        ).hexdigest()
        if cells[-1] != "launch:" + expected:
            raise InnerRedispatchError("INNER_REDISPATCH: changed execution cost event")
        rows.append(cells)
    if len({row[7] for row in rows}) != len(rows):
        raise InnerRedispatchError("INNER_REDISPATCH: repeated dispatch identity")
    return rows


def _feedback_source(sources: Sequence[str], feedback: object) -> bool:
    from tools.round_close import canonical_ref

    return len(sources) == 1 and canonical_ref(sources[0]) == canonical_ref(
        str(feedback)
    )


def _is_ledger(text: str) -> bool:
    return (
        re.search(r"^# [^\n]*\bledger\b", text, re.MULTILINE | re.IGNORECASE)
        is not None
        and re.search(r"^\*\*Live register:\*\*\s*`[^`]+`", text, re.MULTILINE) is None
    )


def cycle_ledgers(root: Path, parent: str, *, tree: str = "HEAD") -> tuple[str, ...]:
    """Paths whose bytes in one tree are an execution ledger for ``parent``.

    ``tree`` is ``HEAD``, ``index`` or ``worktree`` (tracked and untracked
    working files). Admission reads HEAD; `round_close.py ledger-init` reads all
    three, so an interrupted, uncommitted creation is found rather than repeated.
    """
    if tree not in LEDGER_TREES:
        raise InnerRedispatchError(f"INNER_REDISPATCH: unknown ledger tree {tree}")
    options = {"HEAD": (), "index": ("--cached",), "worktree": ("--untracked",)}
    listed = _git(
        root,
        "grep",
        *options[tree],
        "-l",
        "-F",
        "**Cycle plan:**",
        *(("HEAD",) if tree == "HEAD" else ()),
        "--",
        "*.md",
        optional=True,
    ).splitlines()
    found = []
    for entry in listed:
        if tree == "HEAD":
            path = entry.partition(":")[2]
            text = _git(root, "show", f"HEAD:{path}", optional=True)
        elif tree == "index":
            path, text = entry, _git(root, "show", f":{entry}", optional=True)
        else:
            path = entry
            text = (root / entry).read_text(encoding="utf-8", errors="replace")
        if _is_ledger(text) and _field(text, "Cycle plan") == parent:
            found.append(path)
    return tuple(found)


def _parent_cycle(guide: str) -> str | None:
    value = _field(guide, "Parent cycle")
    if value is None or value.casefold() in STANDALONE_PARENTS:
        return None
    return value


def requires_budget(guide: str) -> bool:
    """Formal cycle launches bind cost even when the plan omits its limit field."""
    return _parent_cycle(guide) is not None


def read_guide_identity(guide: Path) -> str:
    """Validate committed identity before considering the standalone exception."""
    guide = guide.resolve()
    text = guide.read_text(encoding="utf-8")
    committed = _git(guide.parent, "show", f"HEAD:./{guide.name}", optional=True)
    if committed and text != committed:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: guide differs from the committed plan"
        )
    return committed or text


def _mutable_standalone_record(path: str, text: str) -> bool:
    from tools.report_preflight import _guard

    guard = _guard()
    try:
        role, _shape, _reason = guard._classify_lifecycle(path, text, committed=True)
    except ValueError:
        return False
    return (
        role == guard.StagedRole.UNKNOWN
        and re.search(
            r"^(?:# Terminal\b|\*\*Live register:\*\*)",
            text,
            re.MULTILINE | re.IGNORECASE,
        )
        is None
    )


def admit(
    *,
    root: Path,
    guide: Path,
    wave: int,
    agents: Sequence[str],
    request: object,
    reserve: bool = True,
    required: bool = False,
) -> dict[str, Any]:
    """Check/claim one batch. Writes only a row in an existing tracked ledger.

    ``reserve=False`` is pure preflight. ``reserve=True`` consumes before launch;
    a refused/aborted transport keeps its cost. Local worker tests call neither.
    """
    root = root.resolve()
    guide_path = guide.resolve().relative_to(root).as_posix()
    guide_text = read_guide_identity(guide)
    if request is None and not required and not requires_budget(guide_text):
        return {"required": False}
    if not isinstance(request, Mapping) or set(request) != REQUEST_FIELDS:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: launch needs exact execution_budget {record, feedback, kind, cycle, dispatch}"
        )
    record = _relative(root, request["record"])
    feedback = request["feedback"]
    if feedback != "initial":
        feedback = _relative(root, feedback)
        if not _git(root, "show", f"HEAD:{feedback}", optional=True):
            raise InnerRedispatchError("INNER_REDISPATCH: feedback is not committed")
    from tools import round_close

    if feedback != "initial":
        feedback_text = _git(root, "show", f"HEAD:{feedback}")
        source = round_close.BACKTICKED.findall(
            round_close._field(feedback_text, "Source") or ""
        )
        replan_source = round_close.BACKTICKED.findall(
            round_close._field(guide_text, "Source") or ""
        )
        if len(source) != 3 or (
            round_close.canonical_ref(source[0])
            != round_close.canonical_ref(guide_path)
            and not _feedback_source(replan_source, feedback)
        ):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: feedback is not this guide's exact verification head"
            )
        from tools.report_preflight import _guard

        report, _ = _guard()._artifact_from_text(str(feedback), feedback_text)
        if not report.verifications or report.errors:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: feedback lacks valid card verification evidence"
            )
        try:
            round_close._refuse_verification_successor(root, str(feedback))
        except ValueError as error:
            raise InnerRedispatchError(str(error)) from error
    kind, cycle, dispatch = request["kind"], request["cycle"], request["dispatch"]
    if kind not in KINDS or type(cycle) is not int or cycle < 0:
        raise InnerRedispatchError("INNER_REDISPATCH: invalid dispatch kind or cycle")
    if (
        not isinstance(dispatch, str)
        or re.fullmatch(r"[A-Za-z0-9_.:-]+", dispatch) is None
    ):
        raise InnerRedispatchError("INNER_REDISPATCH: invalid dispatch identity")
    if (
        type(wave) is not int
        or wave < 1
        or not agents
        or any(
            not isinstance(agent, str) or any(c in agent for c in "|,\n\r")
            for agent in agents
        )
    ):
        raise InnerRedispatchError("INNER_REDISPATCH: wave/agents are not exact")
    committed = _git(root, "show", f"HEAD:{record}", optional=True)
    if not committed:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: use an existing committed ledger or mutable execution record"
        )
    indexed = _git(root, "show", f":{record}", optional=True)
    if not indexed:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: execution record is missing from the Git index"
        )
    parent = _parent_cycle(guide_text)
    if parent is not None:
        parent_text = _git(
            root, "show", f"HEAD:{_relative(root, parent)}", optional=True
        )
        first = _field(parent_text, "First guide")
        if first is not None and round_close.canonical_ref(
            first
        ) != round_close.canonical_ref(guide_path):
            sources = round_close.BACKTICKED.findall(
                round_close._field(guide_text, "Source") or ""
            )
            if feedback == "initial" or not _feedback_source(sources, feedback):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: another guide cannot restart this cycle; require the admitted verification replan"
                )
        if not _is_ledger(committed) or _field(committed, "Cycle plan") != parent:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: ledger belongs to another cycle"
            )
        if any(candidate != record for candidate in cycle_ledgers(root, parent)):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: cycle has another execution ledger; retain its original record identity"
            )
    else:
        if not _mutable_standalone_record(record, committed):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: immutable lifecycle artifact cannot be an execution cost record"
            )
        if guide_path not in committed:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: execution record names another guide"
            )
    from tools import tier_honouring

    owners = {
        agent.name
        for agent in tier_honouring.read_plan(guide_text)
        if agent.wave == wave
    }
    if kind in {"planned", "repair"} and not set(agents) <= owners:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: writer identities escape the planned wave"
        )
    if kind == "integration" and (
        list(agents) != ["integration"]
        or re.search(
            rf"^### Guide execution wave {wave}\b[^\n]*Integration",
            guide_text,
            re.MULTILINE,
        )
        is None
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: integration must name its planned checkpoint"
        )
    bound = limit_from_plan(guide_text)
    committed_guide = _git(root, "show", f"HEAD:{guide_path}", optional=True)
    if not committed_guide or guide_text != committed_guide:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: guide differs from the committed plan"
        )
    with (root / record).open("r+", encoding="utf-8") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        text = stream.read()
        rows, prior, pending = _rows(text), _rows(committed), _rows(indexed)
        if rows[: len(pending)] != pending:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: indexed cost reservation was removed or changed"
            )
        if rows[: len(prior)] != prior:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: committed cost history was removed or changed"
            )
        if parent is not None and rows and guide_path not in {row[0] for row in rows}:
            sources = round_close.BACKTICKED.findall(
                round_close._field(guide_text, "Source") or ""
            )
            if feedback == "initial" or not _feedback_source(sources, feedback):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: another guide cannot restart this cycle; require the admitted verification replan"
                )
        if feedback == "initial":
            if any(row[0] == guide_path and row[1] != "initial" for row in rows):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: cannot return to initial after a repair attempt"
                )
            # The existing open-set ledger also binds legacy attempts that predate
            # structured dispatch cost rows. Reading its coordinates is enough.
            # A metadata successor's ledger opens at its predecessor's proven
            # spent rounds: those were spent by earlier guides, never this one,
            # and no row may fall below them.
            try:
                proven = round_close.cost_predecessor(root, committed)
            except round_close.RoundCloseError as error:
                raise InnerRedispatchError(f"INNER_REDISPATCH: {error}") from error
            inherited = 0 if proven is None else proven[4]
            table_lines = [
                line for line in text.splitlines() if line.startswith("| Iter |")
            ]
            if table_lines:
                columns = [
                    cell.strip() for cell in table_lines[0].strip("|").split("|")
                ]
                if "Delivery round" in columns and "Current guide" in columns:
                    baseline: str | None = None
                    for line in text.splitlines():
                        cells = [cell.strip() for cell in line.strip("|").split("|")]
                        if len(cells) == len(columns) and cells[0].isdigit():
                            spent = cells[columns.index("Delivery round")]
                            current = cells[columns.index("Current guide")].strip("`")
                            if baseline is None:
                                baseline = spent
                                if proven is not None and spent != str(inherited):
                                    raise InnerRedispatchError(
                                        f"INNER_REDISPATCH: the ledger's O(0) records "
                                        f"{spent} delivery rounds, not the {inherited} "
                                        "its Cost predecessor spent"
                                    )
                            if spent.isdigit() and int(spent) < inherited:
                                raise InnerRedispatchError(
                                    f"INNER_REDISPATCH: ledger drops the {inherited} "
                                    "delivery rounds its Cost predecessor spent; "
                                    "successor cost cannot decrease"
                                )
                            if (
                                spent.isdigit()
                                and int(spent) > inherited
                                and round_close.canonical_ref(current)
                                == round_close.canonical_ref(guide_path)
                            ):
                                raise InnerRedispatchError(
                                    "INNER_REDISPATCH: ledger already spent this guide's initial attempt; supply its exact verification"
                                )
        same = [row for row in rows if row[:2] == (guide_path, feedback)]
        if any(int(row[2]) != bound for row in same):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: attempt limit changed; budget cannot be raised mid-attempt"
            )
        if any(row[7] == dispatch for row in rows):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: dispatch already reserved; use its existing execution, do not relaunch"
            )
        used = max((int(row[3]) for row in same), default=0)
        if kind == "planned":
            if cycle != 0 or any(
                row[4] == "planned"
                and row[5] == str(wave)
                and set(row[6].split(",")) & set(agents)
                for row in same
            ):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: repeated planned work must be an explicit repair cycle"
                )
        elif kind == "integration":
            if any(row[4] == "integration" and int(row[3]) == cycle for row in same):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: repeated integration needs a new admitted repair cycle"
                )
            if cycle != used:
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: integration must retain the current cycle"
                )
        else:
            if cycle < 1 or cycle not in {used, used + 1}:
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: extra passes must retain consecutive cycle identities"
                )
            if cycle > bound:
                raise InnerRedispatchError(
                    f"INNER_REDISPATCH BLOCKED: extra cycle {cycle} exceeds {used}/{bound} spent; extra launch denied. Formal-verifier readiness is not established by this launch input. Next: existing draft report preflight and before-verifier readiness; only a passing result admits formal impl-verify"
                )
            if any(
                int(row[3]) == cycle
                and row[4] == kind
                and (
                    kind == "hunt"
                    or row[5] == str(wave)
                    and set(row[6].split(",")) & set(agents)
                )
                for row in same
            ):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: repeated hunt/repair needs the next cycle; no extra launch in a spent pass"
                )
            if kind == "hunt" and any(
                int(row[3]) == cycle and row[4] == "repair" for row in same
            ):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: hunt after repair starts the next cycle"
                )
        values = (
            guide_path,
            str(feedback),
            str(bound),
            str(cycle),
            kind,
            str(wave),
            ",".join(sorted(agents)),
            dispatch,
        )
        event = (
            "launch:"
            + hashlib.sha256(
                json.dumps(values, separators=(",", ":")).encode()
            ).hexdigest()
        )
        row = "| " + " | ".join((*values, event)) + " |\n"
        if reserve:
            if (
                text.split(HEADING, 1)[0].rstrip()
                != indexed.split(HEADING, 1)[0].rstrip()
                or indexed.split(HEADING, 1)[0].rstrip()
                != committed.split(HEADING, 1)[0].rstrip()
            ):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: commit other execution-record edits before reserving; no unrelated bytes are staged"
                )
            if HEADING not in text:
                text = (
                    text.rstrip()
                    + "\n\n"
                    + HEADING
                    + "\n\n"
                    + HEADER
                    + "\n| "
                    + " | ".join("---" for _ in COLUMNS)
                    + " |\n"
                )
            # The code-owned section is last so an append cannot escape its table.
            if "\n## " in text.split(HEADING, 1)[1]:
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: cost section must end the execution record"
                )
            stream.seek(0)
            stream.write(text.rstrip() + "\n" + row)
            stream.truncate()
            stream.flush()
            _git(root, "add", "--", record)
            if _git(root, "show", f":{record}") != text.rstrip() + "\n" + row:
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: reservation changed while staging; launch refused"
                )

        return {
            "required": True,
            "limit": bound,
            "used": max(used, cycle),
            "reserved": reserve,
            "event": {"id": event, "kind": "launch"},
            "record": record,
            "next_at_limit": "formal verification after readiness; otherwise BLOCKED",
        }


@contextmanager
def suspend_pending_records(root: Path, writers: Sequence[str]) -> Iterator[None]:
    """Keep exact cost bytes through unrelated cherry-picks, then restore their index proof."""
    records = pending_records(root)
    if not records:
        yield
        return
    for writer in writers:
        changed = set(
            _git(
                root, "diff-tree", "--no-commit-id", "--name-only", "-r", writer
            ).splitlines()
        )
        if changed & set(records):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: writer commit touches the reserved cost record"
            )
    snapshots = {path: (root / path).read_bytes() for path in records}
    _git(root, "restore", "--staged", "--", *records)
    try:
        yield
    finally:
        if any((root / path).read_bytes() != data for path, data in snapshots.items()):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: reserved cost bytes changed during integration"
            )
        _git(root, "add", "--", *records)


def calls_budget(calls: Sequence[Mapping[str, Any]]) -> object:
    requests = [call.get("execution_budget") for call in calls]
    if requests and any(request != requests[0] for request in requests):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: one batch needs one execution budget identity"
        )
    return requests[0] if requests else None


def _pending_row_owner(
    root: Path, record: str, original: str, row: tuple[str, ...]
) -> bool:
    from tools import tier_honouring

    guide = _relative(root, row[0])
    source = _git(root, "show", f"HEAD:{guide}", optional=True)
    if (
        not source
        or (root / guide).read_text(encoding="utf-8") != source
        or int(row[2]) != limit_from_plan(source)
    ):
        return False
    parent = _parent_cycle(source)
    if parent is not None:
        if not _is_ledger(original) or _field(original, "Cycle plan") != parent:
            return False
        if any(candidate != record for candidate in cycle_ledgers(root, parent)):
            return False
    elif guide not in original or not _mutable_standalone_record(record, original):
        return False
    if row[1] != "initial":
        from tools.report_preflight import _guard
        from tools import round_close

        feedback = _git(root, "show", f"HEAD:{_relative(root, row[1])}", optional=True)
        artifact, _ = _guard()._artifact_from_text(row[1], feedback)
        sources = round_close.BACKTICKED.findall(
            round_close._field(feedback, "Source") or ""
        )
        if (
            not artifact.verifications
            or artifact.errors
            or len(sources) != 3
            or (
                round_close.canonical_ref(sources[0])
                != round_close.canonical_ref(guide)
                and not _feedback_source(
                    round_close.BACKTICKED.findall(
                        round_close._field(source, "Source") or ""
                    ),
                    row[1],
                )
            )
        ):
            return False
    if int(row[3]) > int(row[2]):
        return False
    if row[4] in {"planned", "repair"}:
        owners = {
            agent.name
            for agent in tier_honouring.read_plan(source)
            if str(agent.wave) == row[5]
        }
        if not set(row[6].split(",")) <= owners:
            return False
    return not (
        row[4] == "integration"
        and (
            row[6] != "integration"
            or re.search(
                rf"^### Guide execution wave {row[5]}\b[^\n]*Integration",
                source,
                re.MULTILINE,
            )
            is None
        )
    )


def pending_records(root: Path, *, writer_paths: Sequence[str] = ()) -> tuple[str, ...]:
    """The only dirty paths a wave may carry: exact indexed cost appends.

    Closing may unstage these paths temporarily while preserving their working
    bytes, then restage them with integration evidence. Native startup may also
    name independently admitted sibling paths; cost records never get that exemption.
    """
    accepted = []
    for path in _git(root, "diff", "--name-only", "HEAD", "--").splitlines():
        if not path.endswith(".md"):
            continue
        try:
            _relative(root, path)
            original = _git(root, "show", f"HEAD:{path}", optional=True)
            indexed = _git(root, "show", f":{path}", optional=True)
            current = (root / path).read_text(encoding="utf-8")
            if not original or current != indexed or HEADING not in current:
                continue
            before, after = _rows(original), _rows(current)
            if after[: len(before)] != before or len(after) <= len(before):
                continue
            prefix = original.split(HEADING, 1)[0].rstrip()
            if current.split(HEADING, 1)[0].rstrip() != prefix:
                continue
            expected = (
                prefix
                + "\n\n"
                + HEADING
                + "\n\n"
                + HEADER
                + "\n| "
                + " | ".join("---" for _ in COLUMNS)
                + " |\n"
            )
            expected += "".join("| " + " | ".join(row) + " |\n" for row in after)
            if current != expected:
                continue
            staged = _git(root, "ls-files", "--stage", "--", path).split()
            if not staged or staged[0] != "100644":
                continue
            if not all(
                _pending_row_owner(root, path, original, row)
                for row in after[len(before) :]
            ):
                continue
            accepted.append(path)
        except (ValueError, OSError):
            continue
    from tools.worker_terminal_record import git_changed_paths

    dirty = git_changed_paths(root, "HEAD")
    allowed = set(writer_paths) & dirty
    for path in tuple(allowed):
        if not path.endswith(".md"):
            continue
        versions = [
            _git(root, "show", f"HEAD:{path}", optional=True),
            _git(root, "show", f":{path}", optional=True),
        ]
        if (root / path).is_file():
            versions.append((root / path).read_text(encoding="utf-8", errors="replace"))
        if any(HEADING in text or _is_ledger(text) for text in versions):
            allowed.remove(path)
    if not dirty <= set(accepted) | allowed:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: unrelated or altered pending paths: "
            + ", ".join(sorted(dirty - set(accepted) - allowed))
        )
    return tuple(sorted(accepted))


def protected_hunt(metadata: Mapping[str, Any], *, reserve: bool) -> None:
    """Keep a guide-based whole-scope review on the same inner budget.

    Formal verification and outcome keep their own existing protected admission.
    A hunt is a separate protected dispatch, never a writer or a local test.
    """
    dispatch = metadata.get("protected_dispatch")
    if not isinstance(dispatch, Mapping):
        return
    instruction = str(dispatch.get("instruction", "")).strip()
    root = Path(str(dispatch["root"]))
    from tools.report_preflight import _guard

    guides = []
    implementations = []
    verifications = []
    for source in dispatch.get("source_paths", []):
        text = _git(root, "show", f"HEAD:{source}", optional=True)
        artifact, _ = _guard()._artifact_from_text(str(source), text)
        if artifact.results:
            implementations.append(str(source))
        if artifact.verifications:
            verifications.append(str(source))
        if "\n## Execution plan" in text and (
            requires_budget(text) or metadata.get("execution_budget") is not None
        ):
            guides.append(source)
    tokens = instruction.split()
    if (
        len(tokens) == 3
        and tokens[0] == "/impl-verify"
        and tokens[1] in guides
        and tokens[2] in implementations
    ):
        return
    if (
        len(tokens) == 3
        and tokens[0] == "/outcome-review"
        and tokens[2] in verifications
    ):
        return
    if not guides:
        return
    if len(guides) != 1:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: protected hunt needs one exact current guide"
        )
    request = metadata.get("execution_budget")
    if isinstance(request, Mapping) and request.get("kind") != "hunt":
        raise InnerRedispatchError(
            "INNER_REDISPATCH: protected whole-scope review must use hunt scope"
        )
    admit(
        root=root,
        guide=root / guides[0],
        wave=1,
        agents=[HUNT_OWNER],
        request=request,
        reserve=reserve,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--guide", type=Path, required=True)
    parser.add_argument("--wave", type=int, required=True)
    parser.add_argument("--agent", action="append", required=True)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--reserve", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = admit(
            root=args.root,
            guide=args.guide,
            wave=args.wave,
            agents=args.agent,
            request=json.loads(args.request.read_text()),
            reserve=args.reserve,
        )
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
