#!/usr/bin/env python3
"""Bound extra dispatch passes in the existing execution ledger, before launch.

The ledger remains the only durable state. A reservation is a cost event even
when its launch aborts; new session IDs and scratch directories buy no budget.
An unlaunched planned reservation may be replaced through ``abandons``.
A confirmed sandbox read denial keeps both launches visible at planned cost.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import attempt_identity
from tools.refusal_route import next_step, untail

DEFAULT_LIMIT = 1
HEADING = "## Internal dispatch cost"
AMENDMENT_HEADING = "## Operator budget amendments"
ABANDONMENT_HEADING = "## Planned dispatch abandonments"
ABANDONMENT_COLUMNS = (
    "Abandoned dispatch",
    "Relaunch dispatch",
    "Abandoned run",
    "Reason",
    "Abandonment event",
)
#: A planned relaunch request's optional ``abandons``: the reservation it
#: replaces, that reservation's prepared run directory, and the caller's reason.
ABANDON_FIELDS = frozenset({"dispatch", "run", "reason"})
#: What `workflow_codex.sh` and `workflow_codex.py run` write beside an executor
#: input once its wrapper starts.
EXECUTOR_LAUNCH_SUFFIXES = (
    ".started",
    ".wrapper.log",
    ".events.jsonl",
    ".stderr",
    ".last.md",
    ".out",
    ".done",
)
AMENDMENT_COLUMNS = (
    "Guide",
    "Feedback",
    "Previous limit",
    "Additional",
    "Effective limit",
    "Prior cost rows",
    "Prior cost SHA-256",
    "Pending report",
    "Native record",
    "User message",
    "Message SHA-256",
    "Quote",
    "Amendment event",
)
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
OPTIONAL_REQUEST_FIELDS = frozenset({"abandons", "recovery", "budget_amendments"})
EXECUTION_BUDGET_ERROR_SUFFIX = (
    "; see references/execution-cost-controls.md ### Internal redispatch bound "
    "for the request (the ledger round_close.py ledger-init created; feedback "
    "initial on a wave's first attempt)"
)
#: The lawful routes a refusal's `Next:` names (`tools/refusal_route.py`).
RESERVE_COMMAND = (
    "python3 <resolved-toolkit>/tools/inner_redispatch.py --guide "
    "<guide> --wave <wave> "
    "--agent <agent> --request <request> --reserve"
)
AMEND_COMMAND = (
    "python3 <resolved-toolkit>/tools/inner_redispatch.py --guide "
    "<guide> --amend-request <amend-request>"
)
HUNT_COMMAND = (
    "python3 <resolved-toolkit>/tools/inner_redispatch.py --guide "
    "<guide> --wave 1 --agent "
    f"{HUNT_OWNER} --request <request> --hunt-brief <hunt-brief> --reserve"
)
#: A replan's first pass is fed by its Source verification (v144, v153).
REPLAN_COMMAND = (
    "python3 <resolved-toolkit>/tools/wave_driver.py prepare "
    "<replan guide> <wave> <base> "
    "--execution-budget <request> --verification <verification report> "
    "--cards <cards>"
)
#: A reserved dispatch is closed by the run that reserved it.
RESERVED_CLOSE_COMMAND = (
    "python3 <resolved-toolkit>/tools/wave_driver.py close-round <wave> "
    "<the run id that reserved it> --workflow-dir <its Workflow directory>"
)
LEDGER_INIT_COMMAND = (
    "python3 <resolved-toolkit>/tools/round_close.py ledger-init "
    "--root <root> --facts <facts>"
)
#: Persists an in-flight initial attempt as the ledger's pending implementation.
OBSERVE_COMMAND = (
    "python3 <resolved-toolkit>/tools/round_close.py observe "
    "--ledger <ledger> --iter <iter> "
    "--delivery-round <delivery-round> --phase implement --guide <guide> "
    "--round-cost <round-cost> --gate <gate> --terminator <terminator>"
)
OUTCOME_COMMAND = "/outcome-review <source report> <verification report>"
COMMIT_RECORD_COMMAND = "git commit -m <message> -- <record>"
INDEX_RECORD_COMMAND = "git restore --staged -- <record>"
UNSTAGE_COMMAND = "git restore --staged -- <staged path>"
RESTORE_RECORD_COMMAND = "git restore --source=HEAD --staged --worktree -- <record>"
RESTORE_GUIDE_COMMAND = "git restore --source=HEAD --staged --worktree -- <guide>"


#: `wave_driver.py prepare`, the route that reserves a writer batch, for a request.
prepare_command = attempt_identity.prepare_command


#: `Parent cycle` values (casefolded) that mean a standalone Goal: no cycle ledger.
STANDALONE_PARENTS = frozenset({"none", "none — standalone goal"})
#: Where `cycle_ledgers` looks: the committed tree, the index, the working files.
LEDGER_TREES = ("HEAD", "index", "worktree")
TERMINAL_MARKER = re.compile(
    r"^(?:# Terminal\b|\*\*Live register:\*\*)", re.MULTILINE | re.IGNORECASE
)


class InnerRedispatchError(ValueError):
    """A launch cannot establish remaining internal work budget."""


def _git(root: Path, *args: str, optional: bool = False) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, check=False
    )
    if result.returncode and not optional:
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: cannot read committed execution evidence; {next_step()}"
        )
    return result.stdout if result.returncode == 0 else ""


def _committed_lifecycle_text(
    root: Path, commit: str, path: str, *, optional: bool = False
) -> str:
    from tools import lifecycle_paths

    try:
        try:
            physical = lifecycle_paths.committed_physical_path(root, commit, path)
        except lifecycle_paths.AmbiguousArtifact as refusal:
            physical = refusal.present[0]
        return lifecycle_paths.blob_at(root, commit, physical).decode()
    except (lifecycle_paths.AbsentArtifact, lifecycle_paths.GitReadFailed) as error:
        if optional:
            return ""
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: cannot read committed execution evidence; {next_step()}"
        ) from error


def _field_values(text: str, label: str) -> list[str]:
    return [
        value.strip()
        for value in re.findall(
            r"^\*\*" + re.escape(label) + r":\*\*\s*`?([^`\n]+)`?\s*$",
            text,
            re.MULTILINE,
        )
    ]


def _field(text: str, label: str) -> str | None:
    values = _field_values(text, label)
    if len(values) > 1:
        raise InnerRedispatchError(f"INNER_REDISPATCH: repeated {label}; {next_step()}")
    return values[0] if values else None


def limit_from_plan(guide: str) -> int:
    marker = "\n## Execution plan"
    plan = ("\n" + guide).rsplit(marker, 1)[-1]
    value = _field(plan, "Internal redispatch limit")
    if value is None:
        return DEFAULT_LIMIT
    if not re.fullmatch(r"[0-9]", value):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: plan limit must be an integer from 0 through 9"
            f"; {next_step()}"
        )
    return int(value)


def _relative(root: Path, value: object) -> str:
    if (
        not isinstance(value, str)
        or not value
        or any(char in value for char in "|\n\r`\\")
    ):
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: unsafe artifact path; {next_step(RESERVE_COMMAND)}"
        )
    path = Path(value)
    if (
        path.is_absolute()
        or any(part in {".", ".."} for part in value.split("/"))
        or path.suffix != ".md"
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: artifact path must be exact repository-relative Markdown"
            f"; {next_step(RESERVE_COMMAND)}"
        )
    target = root / path
    if target.is_symlink() or not target.resolve().is_relative_to(root.resolve()):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: artifact escapes the target worktree"
            f"; {next_step(RESERVE_COMMAND)}"
        )
    return value


def _rows(text: str) -> list[tuple[str, ...]]:
    if HEADING not in text:
        return []
    if text.count(HEADING) != 1:
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: repeated cost section; {next_step()}"
        )
    section = text.split(HEADING, 1)[1].split("\n## ", 1)[0].strip().splitlines()
    if (
        len(section) < 2
        or section[0] != HEADER
        or section[1] != "| " + " | ".join("---" for _ in COLUMNS) + " |"
    ):
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: malformed execution cost table; {next_step()}"
        )
    rows = []
    for line in section[2:]:
        if not line.strip():
            continue
        cells = tuple(cell.strip() for cell in line.strip().strip("|").split("|"))
        if len(cells) != len(COLUMNS) or any(not cell for cell in cells):
            raise InnerRedispatchError(
                f"INNER_REDISPATCH: malformed execution cost row; {next_step()}"
            )
        if (
            cells[4] not in KINDS
            or not all(value.isdigit() for value in cells[2:4])
            or not cells[5].isdigit()
        ):
            raise InnerRedispatchError(
                f"INNER_REDISPATCH: malformed execution cost coordinates; {next_step()}"
            )
        expected = hashlib.sha256(
            json.dumps(cells[:-1], separators=(",", ":")).encode()
        ).hexdigest()
        if cells[-1] != "launch:" + expected:
            raise InnerRedispatchError(
                f"INNER_REDISPATCH: changed execution cost event; {next_step()}"
            )
        rows.append(cells)
    if len({row[7] for row in rows}) != len(rows):
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: repeated dispatch identity; {next_step()}"
        )
    return rows


def _abandonments(text: str) -> list[tuple[str, ...]]:
    if ABANDONMENT_HEADING not in text:
        return []
    if text.count(ABANDONMENT_HEADING) != 1:
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: repeated abandonment section; {next_step()}"
        )
    section = text.split(ABANDONMENT_HEADING, 1)[1].split("\n## ", 1)[0]
    lines = section.strip().splitlines()
    if lines[:2] != [
        "| " + " | ".join(ABANDONMENT_COLUMNS) + " |",
        "| " + " | ".join("---" for _ in ABANDONMENT_COLUMNS) + " |",
    ]:
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: malformed abandonment table; {next_step()}"
        )
    rows = []
    for line in lines[2:]:
        if not line.strip():
            continue
        cells = tuple(cell.strip() for cell in line.strip().strip("|").split("|"))
        if (
            len(cells) != len(ABANDONMENT_COLUMNS)
            or any(not cell for cell in cells)
            or cells[0] == cells[1]
            or cells[-1]
            != "abandon:"
            + hashlib.sha256(
                json.dumps(cells[:-1], separators=(",", ":")).encode()
            ).hexdigest()
        ):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: malformed or changed abandonment event"
                f"; {next_step()}"
            )
        rows.append(cells)
    if len({row[0] for row in rows}) != len(rows):
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: repeated abandoned dispatch; {next_step()}"
        )
    return rows


def _validate_abandonments(
    costs: Sequence[tuple[str, ...]], abandonments: Sequence[tuple[str, ...]]
) -> None:
    """Each row replaces one earlier planned reservation by one later relaunch."""
    position = {row[7]: index for index, row in enumerate(costs)}
    for entry in abandonments:
        old, new = position.get(entry[0]), position.get(entry[1])
        if (
            old is None
            or new is None
            or old >= new
            or costs[old][4] != "planned"
            or costs[new][4] != "planned"
            or (*costs[old][:2], costs[old][5], _batch(costs[old][6])[0])
            != (*costs[new][:2], costs[new][5], _batch(costs[new][6])[0])
        ):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: abandonment does not bind an earlier planned reservation to its relaunch"
                f"; {next_step()}"
            )
    if len({entry[1] for entry in abandonments}) != len(abandonments):
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: one relaunch abandons one reservation; {next_step()}"
        )


def _cost_tail(text: str) -> str:
    """The bytes after the cost table: only code-owned append-only appendices."""
    if HEADING not in text:
        return ""
    body = text.split(HEADING, 1)[1]
    start = body.find("\n## ")
    if start == -1:
        return ""
    tail = body[start:]
    if any(
        line.startswith("## ") and line != ABANDONMENT_HEADING
        for line in tail.splitlines()
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: cost section must end the execution record"
            f"; {next_step()}"
        )
    return tail


def _append_abandonment(text: str, values: Sequence[str]) -> str:
    event = (
        "abandon:"
        + hashlib.sha256(json.dumps(values, separators=(",", ":")).encode()).hexdigest()
    )
    row = "| " + " | ".join((*values, event)) + " |"
    if ABANDONMENT_HEADING not in text:
        return (
            text.rstrip()
            + "\n\n"
            + ABANDONMENT_HEADING
            + "\n\n| "
            + " | ".join(ABANDONMENT_COLUMNS)
            + " |\n| "
            + " | ".join("---" for _ in ABANDONMENT_COLUMNS)
            + " |\n"
            + row
            + "\n"
        )
    start = text.index(ABANDONMENT_HEADING) + len(ABANDONMENT_HEADING)
    end = text.find("\n## ", start)
    if end == -1:
        end = len(text)
    section = text[start:end].strip().splitlines()
    expected = [
        "| " + " | ".join(ABANDONMENT_COLUMNS) + " |",
        "| " + " | ".join("---" for _ in ABANDONMENT_COLUMNS) + " |",
    ]
    if section[:2] != expected:
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: malformed abandonment table; {next_step()}"
        )
    prefix = text[:end].rstrip()
    suffix = text[end:].lstrip("\n")
    return prefix + "\n" + row + "\n" + ("\n" + suffix if suffix else "")


def _safe_cell(value: object) -> bool:
    return (
        isinstance(value, str)
        and bool(value)
        and value == value.strip()
        and not any(char in value for char in "|\n\r`")
    )


def _workflow_launches(
    prompts: Sequence[str],
    since: float,
    matcher: Callable[[str], bool] | None = None,
    directories: Iterable[Path] | None = None,
) -> Iterator[Path]:
    """Every Claude Workflow transcript written since *since* whose task is a prompt.

    *directories* reads those Workflow directories instead of every session's.
    """
    if not prompts and matcher is None:
        return
    from tools import wave_driver

    home = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    for path in (
        home.glob("projects/*/*/subagents/**/agent-*.jsonl")
        if directories is None
        else (
            path
            for directory in directories
            for path in directory.glob("agent-*.jsonl")
        )
    ):
        # A minute absorbs timestamp granularity; it only adds candidates.
        if path.stat().st_mtime < since - 60:
            continue
        with path.open(encoding="utf-8") as stream:
            # The harness writes the computed task before the agent's first turn.
            for line in stream:
                row = json.loads(line) if line.strip() else None
                if not isinstance(row, dict):
                    continue
                if row.get("type") == "assistant":
                    break
                message = row.get("message")
                if row.get("type") != "user" or not isinstance(message, dict):
                    continue
                text = wave_driver._workflow_text(message.get("content"))
                launched = (
                    matcher(text)
                    if matcher is not None
                    else any(
                        wave_driver._launched_with(text, prompt) for prompt in prompts
                    )
                )
                if launched:
                    yield path
                    break


def _calls_carry_dispatch(calls_path: Path, dispatch: str) -> bool:
    """Unreadable run calls conservatively count as carrying *dispatch*."""
    try:
        calls = json.loads(calls_path.read_text(encoding="utf-8"))
        dispatches = {
            (call.get("execution_budget") or {}).get("dispatch") for call in calls
        }
    except (OSError, ValueError, AttributeError, TypeError):
        return True
    return dispatch in dispatches


def _workflow_brief_run(text: str) -> Path | None:
    """Return the run named by a generated writer or delegated-stage brief task."""
    from tools import wave_driver

    task = wave_driver._computed_task_text(text)
    writer = re.match(
        r"Read ([^\n]+?) in full(?: with the Read tool)? before anything else\. "
        r"Verify its SHA-256 is [0-9a-f]{64}; block on mismatch\. "
        r"That file is your complete brief, including its sole Test scope\.",
        task,
    )
    if writer is not None:
        brief = Path(writer.group(1))
        return (
            brief.parent.parent
            if brief.is_absolute() and brief.parent.name == "briefs"
            else None
        )
    stage = re.match(
        r"Read ([^\n]+?) in full with the Read tool\. "
        r"Verify SHA-256 [0-9a-f]{64}; stop on mismatch\. "
        r"That generated file is your complete stage brief\.",
        task,
    )
    if stage is not None:
        brief = Path(stage.group(1))
        return brief.parent if brief.is_absolute() and brief.suffix == ".md" else None
    return None


def _refused_prepare_evidence(run: Path, dispatch: str, since: float) -> str | None:
    """Read evidence a removed prepare left; native Codex launches write no Workflow transcript."""
    if not run.parent.is_dir():
        return f"{run} is not a prepared run directory, and {run.parent} holds no runs"
    for calls_path in sorted(run.parent.glob("*/calls.json")):
        if _calls_carry_dispatch(calls_path, dispatch):
            return f"{calls_path.parent} prepared {dispatch}; abandon that run"

    def workflow_may_carry_dispatch(text: str) -> bool:
        brief_run = _workflow_brief_run(text)
        return brief_run is not None and (
            not brief_run.is_dir()
            or _calls_carry_dispatch(brief_run / "calls.json", dispatch)
        )

    transcript = next(
        _workflow_launches((), since, matcher=workflow_may_carry_dispatch), None
    )
    if transcript is not None:
        return (
            f"Workflow transcript {transcript} launched a run that is gone or carries "
            f"{dispatch}"
        )
    return None


def _launch_evidence(
    run: Path, reservation: Sequence[str], ledger: str, since: float | None = None
) -> str | None:
    """Why *run* is not *reservation*'s never-launched prepared run, or ``None``.

    The run's calls and declaration must reserve exactly this dispatch and
    writer batch. Any launch evidence keeps the reservation spent: a native or
    retained record, an executor's start files, an app-server event log, or a
    Claude Workflow transcript launched with one of the run's prompts.
    """
    if since is not None and not run.exists() and not run.is_symlink():
        return _refused_prepare_evidence(run, reservation[7], since)
    from tools import tier_honouring

    expected = {
        "record": ledger,
        "feedback": reservation[1],
        "kind": reservation[4],
        "cycle": int(reservation[3]),
        "dispatch": reservation[7],
    }
    agents = _batch(reservation[6])[0]
    try:
        if run.is_symlink() or not run.is_dir():
            return f"{run} is not a prepared run directory"
        run = run.resolve()
        calls_path = run / "calls.json"
        declared_path = run / tier_honouring.RESOLUTION_FILENAME
        if any(
            path.is_symlink() or not path.is_file()
            for path in (calls_path, declared_path)
        ):
            return "its run holds no calls and declaration"
        calls = json.loads(calls_path.read_text(encoding="utf-8"))
        declaration = json.loads(declared_path.read_text(encoding="utf-8"))
        declared = datetime.fromisoformat(declaration["declared_at"]).timestamp()
        if (
            not isinstance(calls, list)
            or len(calls) != len(agents)
            or any(
                not REQUEST_FIELDS
                <= set(call["execution_budget"])
                <= REQUEST_FIELDS | {"abandons", "budget_amendments"}
                or {key: call["execution_budget"][key] for key in REQUEST_FIELDS}
                != expected
                for call in calls
            )
            or {call["agent"] for call in calls} != agents
            or {entry["agent"] for entry in declaration["agents"]} != agents
        ):
            return (
                f"its run's calls do not reserve {reservation[7]} for this writer "
                "batch; a prepare retried under the same run id overwrites them"
            )
        records = run / "records"
        if records.is_symlink() or records.is_dir() and any(records.iterdir()):
            return "its run holds native records"
        prompts: list[str] = []
        for call in calls:
            if call.get("transport") == "native":
                return "a native Codex launch leaves no record before collection"
            evidence = [Path(call["record"])]
            executor = call.get("workflow_executor")
            if executor is not None:
                if not str(executor).endswith(".launch.json"):
                    return "its run names a malformed executor input"
                prefix = str(executor).removesuffix(".launch.json")
                evidence += [Path(prefix + end) for end in EXECUTOR_LAUNCH_SUFFIXES]
                prompts += [str(stage["prompt"]) for stage in call["workflow_stages"]]
            argv = call.get("argv")
            if isinstance(argv, list) and "--log" in argv[:-1]:
                evidence.append(Path(str(argv[argv.index("--log") + 1])))
            arguments = call.get("arguments")
            if isinstance(arguments, dict) and isinstance(arguments.get("prompt"), str):
                prompts.append(arguments["prompt"])
            for path in evidence:
                if not path.is_absolute() or not path.resolve().is_relative_to(run):
                    return f"its run's calls name {path} outside the run"
                if path.exists() or path.is_symlink():
                    return f"its run holds launch evidence {path.name}"
        transcript = next(_workflow_launches(prompts, declared), None)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        return f"its launch evidence cannot be read: {error}"
    if transcript is not None:
        return f"Workflow transcript {transcript} was launched with its prompt"
    return None


def _with_rows(head: str, rows: str, original: str) -> str:
    """`head` (through the table) plus new rows, then `original`'s tail and its gap unchanged."""
    tail = _cost_tail(original)
    text = head.rstrip() + "\n" + rows
    if not tail:
        return text
    table = original[: len(original) - len(tail)]
    return text + table[len(table.rstrip()) + 1 :] + tail


def _digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _amendments(text: str) -> list[tuple[str, ...]]:
    if AMENDMENT_HEADING not in text:
        return []
    if text.count(AMENDMENT_HEADING) != 1:
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: repeated operator amendment section; {next_step()}"
        )
    lines = (
        text.split(AMENDMENT_HEADING, 1)[1].split("\n## ", 1)[0].strip().splitlines()
    )
    if lines[:2] != [
        "| " + " | ".join(AMENDMENT_COLUMNS) + " |",
        "| " + " | ".join("---" for _ in AMENDMENT_COLUMNS) + " |",
    ]:
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: malformed operator amendment table; {next_step()}"
        )
    result = []
    for line in lines[2:]:
        if not line.strip():
            continue
        cells = tuple(cell.strip() for cell in line.strip().strip("|").split("|"))
        if (
            len(cells) != len(AMENDMENT_COLUMNS)
            or any(not cell for cell in cells)
            or not all(cell.isdigit() for cell in cells[2:6])
            or cells[-1] != "operator:" + _digest(cells[:-1])
        ):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: malformed or changed operator amendment"
                f"; {next_step()}"
            )
        result.append(cells)
    if len({row[10] for row in result}) != len(result):
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: operator authorization was already used; {next_step()}"
        )
    return result


def _effective_limit_as_of(
    rows: Sequence[tuple[str, ...]],
    amendments: Sequence[tuple[str, ...]],
    guide: str,
    feedback: str,
    bound: int,
    row_count: int,
) -> int:
    effective = bound
    attempt = _pair_identity(guide, feedback)
    for amendment in amendments:
        if attempt_identity.compare(_pair_identity(*amendment[:2]), attempt):
            continue
        previous, extra, resulting, count = map(int, amendment[2:6])
        if count > row_count:
            continue
        spent = [
            row
            for row in rows[:count]
            if not attempt_identity.compare(_pair_identity(*row[:2]), attempt)
        ]
        if (
            previous != effective
            or not 1 <= extra <= 9
            or resulting != previous + extra
            or resulting > 9
            or count > len(rows)
            or _digest(rows[:count]) != amendment[6]
            or not spent
            or max(int(row[3]) for row in spent) != previous
            or any(int(row[2]) != bound for row in spent)
        ):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: operator amendment does not extend retained cost history"
                f"; {next_step()}"
            )
        effective = resulting
    return effective


def _effective_limit(text: str, guide: str, feedback: str, bound: int) -> int:
    """Read extensions of one attempt without changing any original cost row."""
    # No as-of cutoff: a grant naming more rows than the ledger holds is removed
    # cost, which the check inside refuses, never a grant to skip.
    return _effective_limit_as_of(
        _rows(text), _amendments(text), guide, feedback, bound, 2**31
    )


def _batch_cell(agents: Sequence[str], cards: Sequence[str] = ()) -> str:
    """The `Agents` cell: the writers, then a repair attempt's cards in brackets."""
    writers = ",".join(sorted(agents))
    return f"{writers} [{' '.join(cards)}]" if cards else writers


def _batch(cell: str) -> tuple[set[str], set[str]]:
    """The writers and cards an `Agents` cell names; an older row names no card."""
    writers, _, cards = cell.partition(" [")
    return set(writers.split(",")), set(cards.rstrip("]").split())


def _repeated_batch(
    rows: Sequence[tuple[str, ...]],
    wave: int,
    agents: Sequence[str],
    cards: Sequence[str] = (),
) -> list[tuple[str, ...]]:
    """The planned and repair reservations that dispatched ``wave`` for one of ``agents``.

    Both kinds share the same owner boundary. Continuation eligibility is
    checked separately against the original dispatch and retained evidence.
    A row that names one of ``cards`` repeats it under any wave and writer: one
    repair wave joins agents, so a narrower one gives the same card another writer.
    """
    return [
        row
        for row in rows
        if row[4] in {"planned", "repair"}
        and (
            (row[5] == str(wave) and _batch(row[6])[0] & set(agents))
            or _batch(row[6])[1] & set(cards)
        )
    ]


def _pair_identity(guide: str, feedback: object) -> attempt_identity.AttemptIdentity:
    """A cost row's attempt: its guide and execution feedback, by artifact identity.

    A row names no supplement, context or cards, so the owner compares the pair
    alone, and either spelling of one artifact is one attempt (`canonical_ref`).
    """
    from tools.lifecycle_paths import canonical_ref

    return attempt_identity.AttemptIdentity(
        guide=canonical_ref(guide),
        feedback=canonical_ref(str(feedback)),
        supplement=None,
        context=None,
        cards=(),
    )


def cycle_identity_error(
    kind: str, cycle: int, used: int, effective: int
) -> str | None:
    """The per-row cycle identity rules shared by admission and replay.

    Exactly the owner's value (`attempt_identity.cycle_identity_error`): a refusal
    names the requested, used and lawful cycles and ends with the reservation
    command at the lawful cycle; the BLOCKED refusal keeps its own `Next:`.
    """
    return attempt_identity.cycle_identity_error(kind, cycle, used, effective)


def replay_cycle_identities(
    text: str, guide: str, feedback: str, bound: int
) -> str | None:
    """Check one attempt's reservations in ledger order at each row's grant limit."""
    rows = _rows(text)
    amendments = _amendments(text)
    attempt = _pair_identity(guide, feedback)
    # The owner reads a row's pair as written; a row of this attempt spelled at
    # its artifacts' other path is read under the caller's spelling.
    spelled = [
        row
        if attempt_identity.compare(_pair_identity(*row[:2]), attempt)
        else (guide, feedback, *row[2:])
        for row in rows
    ]
    return attempt_identity.replay_cycle_identities(
        spelled,
        guide,
        feedback,
        bound,
        lambda index: _effective_limit_as_of(
            rows, amendments, guide, feedback, bound, index
        ),
    )


def _pending_implementation(text: str, guide: str) -> bool:
    """The last observation must still be this guide's unfinished implementation."""
    from tools.lifecycle_paths import canonical_ref

    latest = _latest_ledger_row(text)
    return bool(
        latest is not None
        and latest.get("Phase") in {"implement", "implementation"}
        and canonical_ref(latest.get("Current guide", "")) == canonical_ref(guide)
    )


def _latest_ledger_row(text: str) -> dict[str, str] | None:
    """Read the final row under the ledger's iteration table header."""
    columns: list[str] = []
    latest: list[str] | None = None
    for line in text.splitlines():
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if cells and cells[0] == "Iter":
            columns = cells
        elif columns and len(cells) == len(columns) and cells[0].isdigit():
            latest = cells
    return dict(zip(columns, latest, strict=True)) if latest is not None else None


def _pending_attempt(
    root: Path, text: str, guide: str, feedback: str, own_head: bool
) -> str | None:
    """Why one attempt is no longer pending, or ``None`` while it is.

    The one reading of a continued attempt for its grant (`amend`) and for every
    dispatch under it (`admit`; pragmatic v162 CR-01). The initial attempt is
    pending while the ledger's latest row is this guide's `implement`
    observation. A later attempt, whose admitted feedback has no verification
    successor, is pending while no committed implementation report names it
    (`Source:` this guide and its previous head).
    """
    if feedback == "initial":
        if _pending_implementation(text, guide):
            return None
        latest = _latest_ledger_row(text) or {}
        return (
            "INNER_REDISPATCH: latest ledger row Iter "
            f"{latest.get('Iter', '<missing>')}, phase "
            f"{latest.get('Phase', '<missing>')!r}, guide "
            f"{latest.get('Current guide', '<missing>')!r} is not this guide's "
            "pending implementation. Persist the in-flight attempt with "
            "round_close.py observe as the exact O(n) predecessor in the same "
            "delivery round (costs unchanged), commit, then amend; never re-run replay"
            f"; {next_step(OBSERVE_COMMAND)}"
        )
    from tools import round_close

    def ref(value: str) -> str:
        return "none" if value.lower() == "none" else round_close.canonical_ref(value)

    attempt = attempt_identity.report_identity(
        (ref(guide), ref(feedback) if own_head else "none"), None, ()
    )
    for path, report in sorted(
        round_close._head_texts(
            root, round_close.IMPLEMENTATION_REPORT_PATTERNS, implementation_only=True
        ).items()
    ):
        sources = round_close.source_field(report)
        if len(sources) == 2 and not attempt_identity.compare(
            attempt_identity.report_identity([ref(s) for s in sources], None, ()),
            attempt,
        ):
            return (
                f"INNER_REDISPATCH: {path} already reports the attempt fed by "
                f"{feedback}; an operator grant ends at its implementation report. "
                f"Verify it (/impl-verify {guide} {path}); its verification feeds "
                "the next attempt under a fresh limit"
                f"; {next_step(f'/impl-verify {guide} {path}')}"
            )
    return None


def resumed_act(root: Path, guide: str, feedback: object) -> dict[str, Any] | None:
    """The committed pre-verify act *feedback* names for *guide*; None for other feedback.

    The round that act resumes is a fresh attempt keyed by it, under the guide's
    own limit, never the stopped attempt's extra cycle.
    """
    if not isinstance(feedback, str) or "#RESUME-" not in feedback:
        return None
    from tools import global_gate_resumption, round_close

    _relative(root, feedback.partition("#")[0])
    try:
        act = global_gate_resumption.read(root, feedback)
    except round_close.RoundCloseError as error:
        detail, route = untail(error, RESERVE_COMMAND)
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: {detail}; {next_step(route)}"
        ) from error
    if act["report"] is not None or act["guide"] != round_close.canonical_ref(guide):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: feedback names no pre-verify Global-gate resumption "
            f"of this guide; {next_step(RESERVE_COMMAND)}"
        )
    return act


def _attempt_feedback(
    root: Path, guide_path: str, guide_text: str, feedback: object
) -> tuple[str, bool, str | None]:
    """One reading of an attempt's execution feedback, for its dispatch and its grant.

    Returns the feedback, whether it is this guide's own verification head, and
    and the predecessor verification for a replan's first pass. An EFF replan
    uses its closing outcome as feedback and that outcome's Closing report
    as the verification. A round a pre-verify act resumes is
    fed by that act, read as this guide's own head.
    """
    if feedback == "initial":
        return "initial", False, None
    if resumed_act(root, guide_path, feedback) is not None:
        return str(feedback), True, None
    feedback = _relative(root, feedback)
    if not _committed_lifecycle_text(root, "HEAD", feedback, optional=True):
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: feedback is not committed; {next_step(RESERVE_COMMAND)}"
        )
    from tools import round_close

    if eff_replan_feedback(root, guide_path, guide_text, feedback):
        report = _committed_lifecycle_text(root, "HEAD", feedback)
        return (
            feedback,
            False,
            round_close._unquoted(round_close._package_field(report, "Closing report"))
            or "none",
        )
    from tools.report_preflight import _guard

    feedback_text = _committed_lifecycle_text(root, "HEAD", feedback)
    source = round_close.source_field(feedback_text)
    # The verification is this guide's own head when it verified this guide.
    own_head = len(source) == 3 and "guide" not in attempt_identity.compare(
        _pair_identity(source[0], feedback), _pair_identity(guide_path, feedback)
    )
    if len(source) != 3 or (
        not own_head
        and not _feedback_source(round_close.source_field(guide_text), feedback)
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: feedback is not this guide's exact verification head"
            "; the reader accepts a verification with a three-member `**Source:**` "
            "naming this guide first, or one this guide's single `**Source:**` "
            "member names"
            f"; {next_step(REPLAN_COMMAND)}"
        )
    report, _ = _guard()._artifact_from_text(feedback, feedback_text)
    if not report.verifications or report.errors:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: feedback lacks valid card verification evidence"
            f"; {next_step()}"
        )
    try:
        round_close._refuse_verification_successor(root, feedback)
    except ValueError as error:
        raise InnerRedispatchError(str(error)) from error
    return feedback, own_head, None if own_head else feedback


def amend(*, root: Path, guide: Path, request: object) -> dict[str, Any]:
    """Record an explicit operator grant in the existing ledger, never a new attempt.

    Code proves the quoted item came from the supplied native user record; the
    operator and caller own the semantic interpretation of its bounded grant.
    """
    required_fields = {"record", "feedback", "additional", "native", "message"}
    if not isinstance(request, Mapping) or set(request) not in (
        required_fields,
        required_fields | {"report"},
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: amendment needs record, feedback, additional, optional report, native, message"
            f"; {next_step(AMEND_COMMAND)}"
        )
    root = root.resolve()
    guide_path = guide.resolve().relative_to(root).as_posix()
    guide_text = read_guide_identity(guide)
    if guide_text != _committed_lifecycle_text(root, "HEAD", guide_path):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: amendment guide must be committed"
            f"; {next_step(AMEND_COMMAND)}"
        )
    if type(request["additional"]) is not int:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: operator extension must remain within 0 through 9"
            f"; {next_step(AMEND_COMMAND)}"
        )
    # Any attempt whose recorded cap is spent: the initial one, or a later one
    # keyed by its exact (guide, feedback) pair, read as its dispatch reads it.
    feedback, own_head, _first_pass = _attempt_feedback(
        root, guide_path, guide_text, attempt_identity.record_value(request, "feedback")
    )
    record = _relative(root, request["record"])
    committed = _git(root, "show", f"HEAD:{record}")
    if not _is_ledger(committed):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: amendment record is not an execution ledger"
            f"; {next_step(AMEND_COMMAND)}"
        )
    if ledger_parent(committed) != _parent_cycle(guide_text):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: amendment ledger parent does not match this guide's cycle"
            f"; {next_step(AMEND_COMMAND)}"
        )
    if cycle_ledgers(root, str(_parent_cycle(guide_text))) != (record,):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: amendment cycle has another execution ledger; retain its single ledger"
            f"; {next_step(AMEND_COMMAND)}"
        )
    bound = limit_from_plan(guide_text)
    prior = _rows(committed)
    effective = _effective_limit(committed, guide_path, feedback, bound)
    attempt = _pair_identity(guide_path, feedback)
    same = [
        row
        for row in prior
        if not attempt_identity.compare(_pair_identity(*row[:2]), attempt)
    ]
    used = max((int(row[3]) for row in same), default=0)
    if not same or used != effective:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: operator recovery requires the recorded cap to be spent; "
            f"{used} of {effective} cycles are reserved, so reserve repair cycle "
            f"{used + 1} first; no observation or amendment is owed"
            f"; {next_step(prepare_command(f'<request with kind repair and cycle {used + 1}>'))}"
        )
    stopped = _pending_attempt(root, committed, guide_path, feedback, own_head)
    if stopped is not None:
        raise InnerRedispatchError(stopped)
    report_ref = request.get("report", "none")
    if not isinstance(report_ref, str) or (
        report_ref != "none" and re.fullmatch(r".+@[0-9a-f]{40}", report_ref) is None
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: report provenance must be path@commit or none"
            f"; {next_step(AMEND_COMMAND)}"
        )
    if feedback != "initial" and report_ref != "none":
        raise InnerRedispatchError(
            "INNER_REDISPATCH: a later attempt's grant precedes its implementation "
            "report; its report provenance is none"
            f"; {next_step(AMEND_COMMAND)}"
        )
    from tools import round_close

    # A later attempt's verification follows its report, refused above.
    verifications = (
        round_close._head_texts(root, round_close.VERIFICATION_REPORT_PATTERNS)
        if feedback == "initial"
        else {}
    )
    for candidate in verifications.values():
        sources = round_close.source_field(candidate)
        if sources and round_close.canonical_ref(
            sources[0]
        ) == round_close.canonical_ref(guide_path):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: initial attempt already has a verification; use its exact feedback"
                f"; {next_step(AMEND_COMMAND)}"
            )
    from tools import codex_native

    native = Path(str(request["native"]))
    if not native.is_absolute():
        raise InnerRedispatchError(
            "INNER_REDISPATCH: native authorization path must be absolute"
            f"; {next_step(AMEND_COMMAND)}"
        )
    records = codex_native.rows(native)
    if any(row.get("type") == "session_meta" for row in records):
        codex_native.meta(records)
        items = [
            row
            for row in records
            if row.get("type") == "response_item"
            and isinstance(row.get("payload"), dict)
            and row["payload"].get("id") == request["message"]
        ]
        if len(items) != 1 or items[0]["payload"].get("role") != "user":
            raise InnerRedispatchError(
                "INNER_REDISPATCH: amendment must quote one original native user message"
                f"; {next_step(AMEND_COMMAND)}"
            )
        message_record = items[0]
        content = message_record["payload"].get("content")
        content_type = "input_text"
    else:
        # A Claude Code transcript of the session running this command. Harness
        # rows (meta injections, task notifications, compaction summaries,
        # interruption markers) and subagent sidechains share its sessionId, but
        # only an operator-typed message carries the `human` origin.
        session_id = os.environ.get("CLAUDE_CODE_SESSION_ID")
        if not session_id:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: a Claude Code authorization needs this session's CLAUDE_CODE_SESSION_ID"
                f"; {next_step(AMEND_COMMAND)}"
            )
        if any(
            row.get(key, session_id) != session_id
            for row in records
            for key in ("sessionId", "session_id")
        ):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: Claude Code user message belongs to another session"
                f"; {next_step(AMEND_COMMAND)}"
            )
        items = [
            row
            for row in records
            if row.get("type") == "user" and row.get("uuid") == request["message"]
        ]
        message = items[0].get("message") if len(items) == 1 else None
        if (
            not isinstance(message, dict)
            or message.get("role") != "user"
            or items[0].get("sessionId") != session_id
            or items[0].get("origin") != {"kind": "human"}
            or items[0].get("userType") != "external"
            or items[0].get("isSidechain") is not False
            or any(items[0].get(flag) for flag in ("isMeta", "isCompactSummary"))
            or {"agentId", "toolUseResult"} & set(items[0])
        ):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: amendment must quote one operator-typed message from this session"
                f"; {next_step(AMEND_COMMAND)}"
            )
        message_record = items[0]
        content = message.get("content")
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]
        content_type = "text"
    if not isinstance(content, list) or any(
        not isinstance(part, dict)
        or part.get("type") != content_type
        or not isinstance(part.get("text"), str)
        for part in content
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: operator message must contain text only"
            f"; {next_step(AMEND_COMMAND)}"
        )
    quote = " ".join(part["text"] for part in content)
    quote = " ".join(quote.split())
    if not quote or any(char in quote for char in "|`"):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: operator quote is not safe visible Markdown"
            f"; {next_step(AMEND_COMMAND)}"
        )
    extra = request["additional"]
    if not 1 <= extra <= 9 or effective + extra > 9:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: operator extension must remain within 0 through 9"
            f"; {next_step(AMEND_COMMAND)}"
        )
    message_hash = _digest(message_record)
    if any(row[10] == message_hash for row in _amendments(committed)):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: operator authorization was already used"
            f"; {next_step(AMEND_COMMAND)}"
        )
    values = (
        guide_path,
        feedback,
        str(effective),
        str(extra),
        str(effective + extra),
        str(len(prior)),
        _digest(prior),
        report_ref,
        str(native.resolve()),
        str(request["message"]),
        message_hash,
        quote,
    )
    if any(any(char in value for char in "|\n\r`") for value in values):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: unsafe operator amendment field"
            f"; {next_step(AMEND_COMMAND)}"
        )
    event = "operator:" + _digest(values)
    row = "| " + " | ".join((*values, event)) + " |\n"
    with (root / record).open("r+", encoding="utf-8") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        text = stream.read()
        if text != committed or _git(root, "show", f":{record}") != committed:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: commit pending ledger edits before operator amendment"
                f"; {next_step(COMMIT_RECORD_COMMAND)}"
            )
        prefix, cost = text.split(HEADING, 1)
        if AMENDMENT_HEADING not in prefix:
            prefix = prefix.rstrip() + "\n\n" + AMENDMENT_HEADING + "\n\n"
            prefix += "| " + " | ".join(AMENDMENT_COLUMNS) + " |\n"
            prefix += "| " + " | ".join("---" for _ in AMENDMENT_COLUMNS) + " |\n"
        elif "\n## " in prefix.split(AMENDMENT_HEADING, 1)[1]:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: amendment table must immediately precede cost section"
                f"; {next_step()}"
            )
        updated = prefix.rstrip() + "\n" + row + "\n" + HEADING + cost
        # The committing step runs the readers that refuse these committed bytes.
        _effective_limit(updated, guide_path, feedback, bound)
        _cost_tail(updated)
        stream.seek(0)
        stream.write(updated)
        stream.truncate()
        stream.flush()
        _git(root, "add", "--", record)
        if _git(root, "show", f":{record}") != updated:
            raise InnerRedispatchError(
                f"INNER_REDISPATCH: amendment changed while staging; {next_step()}"
            )
    return {
        "record": record,
        "effective_limit": effective + extra,
        "event": event,
        "message_sha256": message_hash,
        "reserved": False,
        "next": "commit the amendment, then reserve the next consecutive repair",
    }


def _feedback_source(sources: Sequence[str], feedback: object) -> bool:
    """Whether a guide's sole Source is *feedback*, the report feeding its first pass."""
    # One guide on both sides: only the feedback component is compared.
    return len(sources) == 1 and not attempt_identity.compare(
        _pair_identity("", sources[0]), _pair_identity("", feedback)
    )


def eff_replan_feedback(root: Path, guide: str, guide_text: str, feedback: str) -> bool:
    """Whether *feedback* is the committed closing outcome that feeds an EFF replan guide.

    That guide's sole Source is a closing outcome report, not a verification
    report, and every card sources an `EFF-nn` finding the report emits. The
    report is never the guide's own head: a later pass is fed by the guide's own
    verification, exactly as for any guide.
    """
    from tools import round_close
    from tools.report_preflight import _guard

    if not _feedback_source(round_close.source_field(guide_text), feedback):
        return False
    text = _committed_lifecycle_text(root, "HEAD", feedback, optional=True)
    try:
        if round_close._unquoted(round_close._package_field(text, "Mode")) != "closing":
            return False
    except round_close.RoundCloseError:
        return False
    guard = _guard()
    report, _ = guard._artifact_from_text(feedback, text)
    planned_guide, _ = guard._artifact_from_text(guide, guide_text)
    emitted = {
        f"{report.ref_path}#{finding}"
        for finding in report.findings
        if re.fullmatch(r"EFF-\d+", finding)
    }
    planned = {
        round_close.canonical_ref(source)
        for card in planned_guide.cards
        for source in card.sources
    }
    return not report.errors and bool(planned) and planned <= emitted


def ledger_parent(text: str) -> str | None:
    """Return one live ledger's parent from its reader-visible header only."""

    from tools.report_preflight import _guard

    _source, visible, quoted = _guard()._reader_visible(text)
    header: list[str] = []
    for index, line in enumerate(visible):
        if index in quoted:
            continue
        if line.startswith("## "):
            break
        header.append(line)
    content = "\n".join(header)
    if re.search(r"^# [^\n]*\bledger\b", content, re.MULTILINE | re.IGNORECASE) is None:
        return None
    if TERMINAL_MARKER.search(content):
        return None  # a closing copy may follow its register with prose
    plans = _field_values(content, "Cycle plan")
    return plans[0] if len(plans) == 1 else None


def _is_ledger(text: str) -> bool:
    return ledger_parent(text) is not None


def cycle_ledgers(root: Path, parent: str, *, tree: str = "HEAD") -> tuple[str, ...]:
    """Paths whose bytes in one tree are an execution ledger for ``parent``.

    ``tree`` is ``HEAD``, ``index``, ``worktree`` (tracked and untracked working
    files), or one exact full commit SHA. Admission reads HEAD; continuation
    replay can pin the scan to the successor's first write.
    """
    commit_tree: str | None = None
    if tree not in LEDGER_TREES:
        if re.fullmatch(r"[0-9a-f]{40}", tree) is None:
            raise InnerRedispatchError(
                f"INNER_REDISPATCH: unknown ledger tree {tree}; {next_step()}"
            )
        resolved = _git(root, "rev-parse", f"{tree}^{{commit}}", optional=True).strip()
        if resolved != tree:
            raise InnerRedispatchError(
                f"INNER_REDISPATCH: unknown ledger tree {tree}; {next_step()}"
            )
        commit_tree = tree
    options = {"HEAD": (), "index": ("--cached",), "worktree": ("--untracked",)}
    if tree in LEDGER_TREES:
        grep_tree = ("HEAD",) if tree == "HEAD" else ()
    else:
        grep_tree = (commit_tree or tree,)
    listed = _git(
        root,
        "grep",
        *options.get(tree, ()),
        "-l",
        "-F",
        "**Cycle plan:**",
        *grep_tree,
        "--",
        "*.md",
        optional=True,
    ).splitlines()
    from tools.lifecycle_paths import canonical_ref
    from tools import lifecycle_paths

    found = []
    for entry in listed:
        if tree in {"HEAD"} or commit_tree is not None:
            path = entry.partition(":")[2]
            text = _committed_lifecycle_text(
                root, commit_tree or "HEAD", path, optional=True
            )
        elif tree == "index":
            path = entry
            try:
                physical = lifecycle_paths.physical_path(root, path)
            except lifecycle_paths.AmbiguousArtifact as refusal:
                physical = refusal.present[0]
            except lifecycle_paths.AbsentArtifact:
                physical = lifecycle_paths.committed_physical_path(root, "HEAD", path)
            text = lifecycle_paths.blob_at(root, "", physical).decode()
        else:
            path = entry
            physical = lifecycle_paths.physical_path(root, path)
            text = lifecycle_paths.read_artifact(
                root, physical, encoding="utf-8", errors="replace"
            )
        ledger = ledger_parent(text)
        # An identity comparison: callers pass the written or the folded plan path.
        if ledger is not None and canonical_ref(ledger) == canonical_ref(parent):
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
            f"; {next_step(RESTORE_GUIDE_COMMAND)}"
        )
    return committed or text


def _mutable_standalone_record(path: str, text: str) -> bool:
    from tools.report_preflight import _guard

    guard = _guard()
    try:
        role, _shape, _reason = guard._classify_lifecycle(path, text, committed=True)
    except ValueError:
        return False
    return role == guard.StagedRole.UNKNOWN and TERMINAL_MARKER.search(text) is None


def _require_worker_recovery(
    root: Path,
    request: Mapping[str, Any],
    conflicts: Sequence[tuple[str, ...]],
    agents: Sequence[str],
) -> None:
    """One retained read denial can fund one continuation for each affected owner."""
    from tools import wave_driver

    proof = request["recovery"]
    if (
        "abandons" in request
        or request["kind"] != "planned"
        or not isinstance(proof, Mapping)
        or set(proof) != {"dispatch", "run"}
        or len(conflicts) != 1
        or proof["dispatch"] != conflicts[0][7]
        or not set(agents) <= _batch(conflicts[0][6])[0]
        or not isinstance(proof["run"], str)
        or not _safe_cell(proof["run"])
        or not Path(proof["run"]).is_absolute()
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: recovery needs one prior planned dispatch and its absolute run path"
            f"; {next_step(prepare_command())}"
        )
    guide, feedback, _, _, _, wave, _, dispatch, _ = conflicts[0]
    try:
        eligible = wave_driver.validate_worker_recovery(
            root=root,
            run=Path(proof["run"]),
            dispatch=dispatch,
            record=request["record"],
            guide=guide,
            feedback=feedback,
            wave=int(wave),
            agents=agents,
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        detail, route = untail(error, prepare_command())
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: worker recovery refused: {detail}; {next_step(route)}"
        ) from error
    if not eligible:
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: no eligible cards for recovery; {next_step(prepare_command())}"
        )


def _exact_request(request: object) -> Mapping[str, Any]:
    """The execution-budget request, once its field set is exactly the admitted one."""
    if (
        not isinstance(request, Mapping)
        or set(request) - OPTIONAL_REQUEST_FIELDS != REQUEST_FIELDS
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: launch needs exact execution_budget {record, feedback, kind, cycle, dispatch}"
            + EXECUTION_BUDGET_ERROR_SUFFIX
            + f"; {next_step(prepare_command())}"
        )
    budget_amendments(request)
    return request


def budget_amendments(request: object) -> list[str]:
    """The committed operator approvals a request replays under, in approval order."""
    if not isinstance(request, Mapping) or "budget_amendments" not in request:
        return []
    value = request["budget_amendments"]
    if not isinstance(value, list) or any(
        not isinstance(path, str) or not path for path in value
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: budget_amendments must be a list of non-empty strings"
            f"; {next_step(prepare_command())}"
        )
    return list(value)


def next_repair_cycle(ledger: Path, guide: str, feedback: str, dispatch: str) -> int:
    attempt = _pair_identity(guide, feedback)
    rows = [
        row
        for row in _rows(ledger.read_text())
        if not attempt_identity.compare(_pair_identity(*row[:2]), attempt)
    ]
    for row in rows:
        if row[7] == dispatch:
            return int(row[3])
    used = max((int(row[3]) for row in rows), default=0)
    return used + int(
        used == 0 or any(row[4] == "repair" and int(row[3]) == used for row in rows)
    )


def batch_repair_cycle(
    root: Path,
    guide: str,
    guide_text: str,
    request: Mapping[str, Any],
    wave: int,
    agents: Sequence[str],
    cards: Sequence[str] = (),
) -> int | None:
    """The cycle the next repair of this writer batch takes, or None at the limit.

    Read from the ledger at HEAD with the rules `admit` applies to a repair: the
    current cycle until this batch had its repair in it, then the next one.
    """
    text = _git(root, "show", f"HEAD:{request['record']}")
    feedback = str(attempt_identity.record_value(request, "feedback"))
    attempt = _pair_identity(guide, feedback)
    same = [
        row
        for row in _rows(text)
        if not attempt_identity.compare(_pair_identity(*row[:2]), attempt)
    ]
    used = max((int(row[3]) for row in same), default=0)
    repaired = any(
        row[4] == "repair" and int(row[3]) == used
        for row in _repeated_batch(same, wave, agents, cards)
    )
    cycle = used + int(used == 0 or repaired)
    effective = _effective_limit(text, guide, feedback, limit_from_plan(guide_text))
    return cycle if cycle <= effective else None


def admit(
    *,
    root: Path,
    guide: Path,
    wave: int,
    agents: Sequence[str],
    request: object,
    reserve: bool = True,
    required: bool = False,
    stage_start: str | None = None,
    cards: Sequence[str] | None = None,
    verification: str | None = None,
    measurement_repairs: str | None = None,
) -> dict[str, Any]:
    """Check/claim one batch. Writes only a row in an existing tracked ledger.

    ``reserve=False`` is pure preflight. ``reserve=True`` consumes before launch;
    a refused/aborted transport keeps its cost. Local worker tests call neither.
    ``stage_start`` is the rendered launched cell only `prepare` passes: with a
    clean paired stage table the one reservation commit also holds that table's
    new row, otherwise the commit holds the ledger alone and the result's
    ``stage_row`` names the skip and its reason.
    """
    root = root.resolve()
    guide_path = guide.resolve().relative_to(root).as_posix()
    guide_text = read_guide_identity(guide)
    if request is None and not required and not requires_budget(guide_text):
        return {"required": False}
    request = _exact_request(request)
    record = _relative(root, request["record"])
    feedback, own_head, replan_head = _attempt_feedback(
        root, guide_path, guide_text, attempt_identity.record_value(request, "feedback")
    )
    from tools import round_close

    kind, cycle = request["kind"], request["cycle"]
    dispatch = attempt_identity.record_value(request, "dispatch")
    if "recovery" in request and kind != "planned":
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: recovery requires a planned dispatch; {next_step(prepare_command())}"
        )
    if kind not in KINDS or type(cycle) is not int or cycle < 0:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: invalid dispatch kind or cycle"
            f"; {next_step(prepare_command())}"
        )
    if (
        not isinstance(dispatch, str)
        or re.fullmatch(r"[A-Za-z0-9_.:-]+", dispatch) is None
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: invalid dispatch identity"
            f"; {next_step(prepare_command())}"
        )
    claim = request.get("abandons")
    claim_dispatch = (
        attempt_identity.record_value(claim, "dispatch")
        if isinstance(claim, Mapping)
        else None
    )
    if "abandons" in request and (
        kind != "planned"
        or not isinstance(claim, Mapping)
        or set(claim) != ABANDON_FIELDS
        or not isinstance(claim_dispatch, str)
        or re.fullmatch(r"[A-Za-z0-9_.:-]+", claim_dispatch) is None
        or not isinstance(claim["run"], str)
        or not Path(claim["run"]).is_absolute()
        # The resolved path is the recorded cell.
        or not _safe_cell(str(Path(claim["run"]).resolve()))
        or not _safe_cell(claim["reason"])
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: a planned relaunch's abandons needs exactly {dispatch, run, "
            "reason}: the reservation it replaces, that reservation's absolute prepared "
            "run directory and a one-line reason"
            f"; {next_step(prepare_command())}"
        )
    if claim is not None and attempt_identity.same_dispatch_label(claim, request):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: a relaunch takes a new dispatch identity; abandons names "
            "the reservation it replaces"
            f"; {next_step(prepare_command())}"
        )
    if (
        type(wave) is not int
        or wave < 1
        or not agents
        or any(
            not isinstance(agent, str) or any(c in agent for c in "|,\n\r")
            for agent in agents
        )
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: wave/agents are not exact"
            f"; {next_step(prepare_command())}"
        )
    committed = _git(root, "show", f"HEAD:{record}", optional=True)
    if not committed:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: use an existing committed ledger or mutable execution record"
            f"; {next_step(LEDGER_INIT_COMMAND)}"
        )
    indexed = _git(root, "show", f":{record}", optional=True)
    if not indexed:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: execution record is missing from the Git index"
            f"; {next_step(INDEX_RECORD_COMMAND)}"
        )
    parent = _parent_cycle(guide_text)
    if parent is not None:
        parent_text = _committed_lifecycle_text(
            root, "HEAD", _relative(root, parent), optional=True
        )
        first = _field(parent_text, "First guide")
        if first is not None and round_close.canonical_ref(
            first
        ) != round_close.canonical_ref(guide_path):
            sources = round_close.source_field(guide_text)
            if feedback == "initial" or not (
                own_head or _feedback_source(sources, feedback)
            ):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: another guide cannot restart this cycle; require the admitted verification replan"
                    f"; {next_step(REPLAN_COMMAND)}"
                )
        if ledger_parent(committed) != parent:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: ledger belongs to another cycle"
                f"; {next_step(prepare_command())}"
            )
        if any(candidate != record for candidate in cycle_ledgers(root, parent)):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: cycle has another execution ledger; retain its original record identity"
                f"; {next_step(prepare_command())}"
            )
    else:
        if not _mutable_standalone_record(record, committed):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: immutable lifecycle artifact cannot be an execution cost record"
                f"; {next_step(prepare_command())}"
            )
        if guide_path not in committed:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: execution record names another guide"
                f"; {next_step(prepare_command())}"
            )
    from tools import round_evidence, tier_honouring

    plan_text = (
        round_evidence.repair_guide_text(
            root,
            guide,
            measurement_repairs,
            verification,
            wave=wave,
            cards=cards,
            recheck_readers=False,
        )
        if verification and cards
        else guide_text
    )
    planned = [
        agent for agent in tier_honouring.read_plan(plan_text) if agent.wave == wave
    ]
    owners = {agent.name for agent in planned}
    # A row names the cards of a repair fed by a verification, which joins agents, and
    # of a first pass that leaves some out; without cards it takes all of its writers'.
    held = [
        tier_honouring.normalise_card(card)
        for agent in planned
        if agent.name in agents
        for card in agent.cards
    ]
    selected = set(map(tier_honouring.normalise_card, cards or held))
    joined = feedback != "initial" and round_evidence.is_repair_feedback(
        guide_text, str(feedback)
    )
    batch_cards = (
        [card for card in held if card in selected]
        if kind in {"planned", "repair"} and (joined or not set(held) <= selected)
        else []
    )
    if kind in {"planned", "repair"} and not set(agents) <= owners:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: writer identities escape the planned wave"
            f"; {next_step(prepare_command())}"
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
            f"; {next_step(prepare_command())}"
        )
    bound = limit_from_plan(guide_text)
    committed_guide = _committed_lifecycle_text(root, "HEAD", guide_path, optional=True)
    if not committed_guide or guide_text != committed_guide:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: guide differs from the committed plan"
            f"; {next_step(RESTORE_GUIDE_COMMAND)}"
        )
    with (root / record).open("r+", encoding="utf-8") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        text = stream.read()
        # A reservation is its own commit, never a staged row: the record holds
        # exactly its committed bytes, in the working tree and in the index.
        if text != committed or indexed != committed:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: the execution record has uncommitted bytes; a "
                "reservation is its own commit, so commit or restore them first"
                f"; {next_step(COMMIT_RECORD_COMMAND)}"
            )
        rows = _rows(committed)
        abandonments = _abandonments(committed)
        _validate_abandonments(rows, abandonments)
        if (
            parent is not None
            and (
                replan_head == feedback
                or (own_head or replan_head is not None)
                and kind in {"planned", "repair"}
            )
            and _field(guide_text, "Goal doc")
        ):
            act = resumed_act(root, guide_path, feedback)
            admission_feedback = (
                attempt_identity.record_value(act, "feedback")
                if act
                else replan_head or feedback
            )
            admission = round_evidence.repair_preflight(
                root,
                guide_path,
                str(admission_feedback),
                root / record,
                None,
                None,
                recheck_readers=False,
                wave=True,
                global_gate_resumption=str(feedback) if act else None,
                budget_amendments=budget_amendments(request),
            )
            if not admission["launch_admitted"]:
                raise InnerRedispatchError(
                    f"INNER_REDISPATCH: {admission['reason']}; {next_step(prepare_command())}"
                )
            admitted_cards = {
                tier_honouring.normalise_card(card.rpartition("#")[2])
                for card in admission["attempted_cards"]
            }
            if any(
                not admitted_cards.intersection(
                    map(tier_honouring.normalise_card, agent.cards)
                )
                for agent in planned
                if agent.name in agents
            ):
                raise InnerRedispatchError(
                    f"INNER_REDISPATCH: writer batch is outside the repair selection; {next_step(prepare_command())}"
                )
        attempt = _pair_identity(guide_path, feedback)
        # Each row's components that differ from this attempt's (guide, feedback).
        differs = [
            attempt_identity.compare(_pair_identity(*row[:2]), attempt) for row in rows
        ]
        same = [row for row, delta in zip(rows, differs, strict=True) if not delta]
        effective = _effective_limit(committed, guide_path, str(feedback), bound)
        continued = (
            effective > bound
            and _pending_attempt(root, committed, guide_path, feedback, own_head)
            is None
        )
        if effective > bound and not continued:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: operator recovery continues the pending attempt; it cannot restart planned work"
                f"; {next_step(prepare_command('<request with kind repair>'))}"
            )
        planned_after_repair = kind == "planned" and any(
            row[4] == "repair" for row in same
        )
        if parent is not None and rows and all("guide" in delta for delta in differs):
            sources = round_close.source_field(guide_text)
            if feedback == "initial" or not _feedback_source(sources, feedback):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: another guide cannot restart this cycle; require the admitted verification replan"
                    f"; {next_step(REPLAN_COMMAND)}"
                )
        if feedback == "initial":
            if any(set(delta) == {"feedback"} for delta in differs):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: cannot return to initial after a repair attempt"
                    f"; {next_step(prepare_command('<request with kind repair>'))}"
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
                            phase = dict(zip(columns, cells, strict=True)).get("Phase")
                            if baseline is None:
                                baseline = spent
                                if proven is not None and spent != str(inherited):
                                    raise InnerRedispatchError(
                                        f"INNER_REDISPATCH: the ledger's O(0) records "
                                        f"{spent} delivery rounds, not the {inherited} "
                                        "its Cost predecessor spent"
                                        f"; {next_step()}"
                                    )
                            if spent.isdigit() and int(spent) < inherited:
                                raise InnerRedispatchError(
                                    f"INNER_REDISPATCH: ledger drops the {inherited} "
                                    "delivery rounds its Cost predecessor spent; "
                                    "successor cost cannot decrease"
                                    f"; {next_step()}"
                                )
                            if (
                                spent.isdigit()
                                and int(spent) > inherited
                                and round_close.canonical_ref(current)
                                == round_close.canonical_ref(guide_path)
                                and not continued
                                and not planned_after_repair
                                and phase not in {"implement", "implementation"}
                            ):
                                raise InnerRedispatchError(
                                    "INNER_REDISPATCH: ledger already spent this guide's initial attempt; supply its exact verification"
                                    f"; {next_step(REPLAN_COMMAND)}"
                                )
        if any(int(row[2]) != bound for row in same):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: attempt limit changed; budget cannot be raised mid-attempt"
                f"; {next_step(AMEND_COMMAND)}"
            )
        if any(row[7] == dispatch for row in rows):
            raise InnerRedispatchError(
                "INNER_REDISPATCH: dispatch already reserved; use its existing execution, do not relaunch"
                f"; {next_step(RESERVED_CLOSE_COMMAND)}"
            )
        used = max((int(row[3]) for row in same), default=0)
        identity_error = cycle_identity_error(str(kind), cycle, used, effective)
        if identity_error is not None:
            raise InnerRedispatchError(identity_error)
        abandonment_values: list[tuple[str, ...]] = []
        if kind == "planned":
            abandoned = {row[0] for row in abandonments}
            repeated = _repeated_batch(same, wave, agents, batch_cards)
            repaired = [row for row in repeated if row[4] == "repair"]
            if repaired:
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: repeated planned work must be an explicit repair "
                    f"cycle: {repaired[-1][7]} already dispatched wave {wave} as repair | "
                    f"{repaired[-1][3]}; the next is repair | {used + 1}"
                    f"; {next_step(prepare_command(f'<request with kind repair and cycle {used + 1}>'))}"
                )
            conflicts = [
                row
                for row in repeated
                if row[4] == "planned" and row[7] not in abandoned
            ]
            if "recovery" in request:
                _require_worker_recovery(root, request, conflicts, agents)
            elif conflicts and claim is None:
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: repeated planned work must be an explicit repair cycle, "
                    f"or a relaunch whose abandons names {conflicts[0][7]} if it never launched"
                    f"; {next_step(prepare_command())}"
                )
            if claim is not None:
                if [row[7] for row in conflicts] != [claim_dispatch]:
                    raise InnerRedispatchError(
                        "INNER_REDISPATCH: abandons must name the one live planned "
                        "reservation of this writer batch"
                        f"; {next_step(prepare_command())}"
                    )
                if _batch(conflicts[0][6])[0] != set(agents):
                    raise InnerRedispatchError(
                        "INNER_REDISPATCH: repeated planned work must retain its exact writer batch"
                        f"; {next_step(prepare_command())}"
                    )
                run = Path(claim["run"])
                reservation_times = _git(
                    root,
                    "log",
                    "--format=%ct",
                    f"-S{conflicts[0][-1]}",
                    "--",
                    record,
                    optional=True,
                ).splitlines()
                since = min((int(value) for value in reservation_times), default=0)
                refusal = _launch_evidence(run, conflicts[0], record, since=since)
                if refusal is not None:
                    raise InnerRedispatchError(
                        f"INNER_REDISPATCH: {claim_dispatch} stays spent: {refusal}"
                        f"; {next_step(prepare_command('<request with kind repair>'))}"
                    )
                # The guard above proved conflicts[0][7] is claim_dispatch, as a string.
                abandonment_values.append(
                    (conflicts[0][7], dispatch, str(run.resolve()), claim["reason"])
                )
        elif kind == "integration":
            if any(row[4] == "integration" and int(row[3]) == cycle for row in same):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: repeated integration needs a new admitted repair cycle"
                    f"; {next_step(prepare_command('<request with kind repair>'))}"
                )
        else:
            batch = (
                same
                if kind == "hunt"
                else _repeated_batch(same, wave, agents, batch_cards)
            )
            if any(int(row[3]) == cycle and row[4] == kind for row in batch):
                route = (
                    prepare_command(f"<request with cycle {used + 1}>")
                    if used < effective
                    else AMEND_COMMAND
                )
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: repeated hunt/repair needs the next cycle; no extra launch in a spent pass"
                    f"; {next_step(route)}"
                )
            if kind == "hunt" and any(
                int(row[3]) == cycle and row[4] == "repair" for row in same
            ):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: hunt after repair starts the next cycle"
                    f"; {next_step(prepare_command(f'<request with cycle {used + 1}>'))}"
                )
        values = (
            guide_path,
            str(feedback),
            str(bound),
            str(cycle),
            kind,
            str(wave),
            _batch_cell(agents, batch_cards),
            dispatch,
        )
        event = (
            "launch:"
            + hashlib.sha256(
                json.dumps(values, separators=(",", ":")).encode()
            ).hexdigest()
        )
        row = "| " + " | ".join((*values, event)) + " |\n"
        reservation = None
        stage_result: dict[str, Any] | None = None
        stage_table: tuple[str, str] | None = None
        stage_status: tuple[str, str, str] = ("", "", "")
        if reserve:
            if _git(root, "diff", "--cached", "--name-only").strip():
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: the index holds staged paths; a reservation "
                    "commits its execution record alone"
                    f"; {next_step(UNSTAGE_COMMAND)}"
                )
            if stage_start is not None:
                target = round_close.stage_row_target(root, root / record, guide_path)
                if isinstance(target, str):
                    stage_result = {"state": "skipped", "reason": target}
                else:
                    stage_table = (target[0].relative_to(root).as_posix(), "")
                    stage_status = target[1]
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
            # The row is appended inside the table; code-owned appendices follow it.
            updated = _with_rows(text[: len(text) - len(_cost_tail(text))], row, text)
            for abandonment in abandonment_values:
                updated = _append_abandonment(updated, abandonment)
            # The committing step runs the readers that refuse these committed bytes.
            _validate_abandonments(_rows(updated), _abandonments(updated))
            _cost_tail(updated)
            stream.seek(0)
            stream.write(updated)
            stream.truncate()
            stream.flush()
            staged_paths = [record]
            table_before = ""
            if stage_table is not None and stage_start is not None:
                table_path = root / stage_table[0]
                table_before = table_path.read_text(encoding="utf-8")
                try:
                    round_close.stage_row(
                        stages=table_path,
                        guide=guide_path,
                        implementation=stage_start,
                        verification=stage_status[1],
                        outcome=stage_status[2],
                    )
                except round_close.RoundCloseError as error:
                    # The row is refused before it writes: the table keeps its bytes.
                    stage_result = {"state": "skipped", "reason": untail(error)[0]}
                    stage_table = None
                else:
                    staged_paths.append(stage_table[0])
                    stage_table = (
                        stage_table[0],
                        table_path.read_text(encoding="utf-8"),
                    )
                    stage_result = {
                        "state": "written",
                        "table": stage_table[0],
                        "cell": stage_start,
                    }
            try:
                reservation = _commit_reservation(
                    root,
                    record,
                    updated,
                    f"docs: reserve {kind} dispatch {dispatch} "
                    f"for wave {wave} of {guide_path}",
                    table=stage_table,
                )
            except InnerRedispatchError:
                # Nothing was reserved: the record and the table return to their
                # committed bytes.
                stream.seek(0)
                stream.write(committed)
                stream.truncate()
                stream.flush()
                if stage_table is not None:
                    (root / stage_table[0]).write_text(table_before, encoding="utf-8")
                _git(root, "reset", "-q", "--", *staged_paths, optional=True)
                raise

        return {
            "required": True,
            "limit": effective,
            "used": max(used, cycle),
            "reserved": reserve,
            "commit": reservation,
            "event": {"id": event, "kind": "launch"},
            "record": record,
            "abandoned": [
                {"dispatch": item[0], "run": item[2], "reason": item[3]}
                for item in abandonment_values
            ],
            "next_at_limit": "formal verification after readiness; otherwise BLOCKED",
            **({"stage_row": stage_result} if stage_result is not None else {}),
        }


def _commit_reservation(
    root: Path,
    record: str,
    updated: str,
    message: str,
    *,
    table: tuple[str, str] | None = None,
) -> str:
    """Commit the appended reservation through the dispatcher's checked route.

    `lifecycle_gate_dispatch.py --commit-index` commits exactly the declared paths
    with hooks disabled; the committed bytes are read back before the reservation
    counts. The new HEAD is the base every writer of the wave starts from. ``table``,
    the paired stage table's path and its new bytes, joins the record in the one
    commit and is read back like it.
    """
    from tools import lifecycle_gate_dispatch

    declared = (record,) if table is None else (record, table[0])
    _git(root, "add", "--", *declared)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", suffix=".txt", delete=False
    ) as handle:
        handle.write(message + "\n")
    try:
        head = lifecycle_gate_dispatch.admitted_commit(
            root, Path(handle.name), declared_paths=declared
        )
    except lifecycle_gate_dispatch.DispatchRefused as error:
        detail, route = untail(error)
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: the reservation commit was refused: {detail}"
            f"; {next_step(route)}"
        ) from error
    finally:
        Path(handle.name).unlink(missing_ok=True)
    if (
        _git(root, "show", f"{head}:{record}") != updated
        or (table is not None and _git(root, "show", f"{head}:{table[0]}") != table[1])
        or _git(root, "diff", "--cached", "--name-only").strip()
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: the reservation commit does not hold exactly the reserved record"
            f"; {next_step()}"
        )
    return head


def _reservation_row(
    root: Path,
    base: str,
    record: str,
    request: Mapping[str, Any],
    guide: str,
    wave: int,
    agents: Sequence[str],
) -> tuple[str, ...]:
    """Bind the launch to the single appended reservation at this commit."""
    if (
        not re.fullmatch(r"[a-f0-9]{40}", base)
        or _relative(root, request["record"]) != record
    ):
        raise InnerRedispatchError(
            f"INNER_REDISPATCH: invalid reservation identity; {next_step(prepare_command())}"
        )
    committed = _git(root, "show", f"{base}:{record}", optional=True)
    before = _rows(_git(root, "show", f"{base}^:{record}", optional=True))
    after = _rows(committed)
    if after[: len(before)] != before or len(after) != len(before) + 1:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: the wave base is not this dispatch's reservation commit; "
            "reserve first (prepare, or inner_redispatch.py --reserve), then start "
            "every writer at the commit it makes"
            f"; {next_step(prepare_command())}"
        )
    expected = (
        str(request["cycle"]),
        str(request["kind"]),
        str(wave),
        set(agents),
        str(attempt_identity.record_value(request, "dispatch")),
    )
    row = after[-1]
    if (
        attempt_identity.compare(
            _pair_identity(*row[:2]),
            _pair_identity(
                _relative(root, guide),
                attempt_identity.record_value(request, "feedback"),
            ),
        )
        or (row[3], row[4], row[5], _batch(row[6])[0], row[7]) != expected
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: the wave base reserved another dispatch"
            f"; {next_step(prepare_command())}"
        )
    return row


def reserved_at(
    root: Path,
    base: str,
    request: object,
    *,
    guide: str,
    wave: int,
    agents: Sequence[str],
    cards: Sequence[str] = (),
) -> tuple[str, str]:
    """``(record, event)`` of *request*'s reservation, which *base* itself committed.

    A wave's base is its reservation commit: HEAD is *base*, the record holds no
    uncommitted bytes, and *base* appended exactly one cost row to the record:
    this guide, wave and writer batch under *request*'s dispatch, kind and cycle.
    Anything else refuses; nothing is written. *cards* are the ones about to launch:
    a reservation that names its cards launches no other.
    """
    root = root.resolve()
    request = _exact_request(request)
    record = _relative(root, request["record"])
    if _git(root, "rev-parse", "HEAD").strip() != base:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: the wave base is not HEAD; a wave starts at its own "
            "reservation commit"
            f"; {next_step(prepare_command())}"
        )
    committed = _git(root, "show", f"{base}:{record}", optional=True)
    if (
        not committed
        or _git(root, "show", f":{record}", optional=True) != committed
        or (root / record).read_text(encoding="utf-8") != committed
    ):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: the execution record differs from its committed reservation"
            f"; {next_step(RESTORE_RECORD_COMMAND)}"
        )
    row = _reservation_row(root, base, record, request, guide, wave, agents)
    if (reserved := _batch(row[6])[1]) and not set(cards) <= reserved:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: the reservation holds other cards"
            f"; {next_step(prepare_command())}"
        )
    # An unspent reservation may be prepared again. Dropping its proof must
    # never turn that retry into an unrestricted second planned launch.
    if row[4] == "planned" or "recovery" in request:
        abandoned = {entry[0] for entry in _abandonments(committed)}
        conflicts = [
            old
            for old in _repeated_batch(_rows(committed)[:-1], wave, agents)
            if old[4] == "planned"
            and old[7] not in abandoned
            and not attempt_identity.compare(
                _pair_identity(*old[:2]), _pair_identity(*row[:2])
            )
        ]
        if "recovery" in request:
            _require_worker_recovery(root, request, conflicts, agents)
        elif conflicts:
            raise InnerRedispatchError(
                f"INNER_REDISPATCH: missing recovery proof for repeated dispatch; {next_step(prepare_command())}"
            )
    return record, row[8]


def calls_budget(calls: Sequence[Mapping[str, Any]]) -> object:
    requests = [call.get("execution_budget") for call in calls]
    if requests and any(request != requests[0] for request in requests):
        raise InnerRedispatchError(
            "INNER_REDISPATCH: one batch needs one execution budget identity"
            f"; {next_step(prepare_command())}"
        )
    return requests[0] if requests else None


HUNT_BRIEF_SCHEMA = "hunt-brief-v1"
HUNT_BRIEF_FIELDS = frozenset(
    {"schema", "agents", "prior_evidence", "stop_rule", "remeasure_rule", "cost"}
)
_EVIDENCE_REF = re.compile(r"[^@\s/][^@\s]*@[0-9a-f]{40}")
#: `references/execution-cost-controls.md` → `Hunt dispatch`, in the words every
#: hunt agent receives. The code checks a brief's structure; these obligations
#: are the agents' own, and nothing here judges whether a repro is sufficient.
HUNT_RULES = (
    (
        "Disjoint responsibility",
        "hunt only the surfaces this brief gives you; report an overlap you find "
        "instead of hunting another agent's surface.",
    ),
    (
        "Prior evidence reused",
        "the listed evidence is context to re-measure, not proof, unless it is "
        "a block references/protected-delivery-evidence.md admits for reuse; "
        "semantic judgment never is.",
    ),
    (
        "Stopping condition per class",
        "a defect class is done once you hold one minimal failing case (exact "
        "input, command, observed and expected result) and the nearest passing "
        "neighbour that bounds it; explore further cases only to separate a "
        "different root cause.",
    ),
    (
        "Re-measuring an unchanged case",
        "record its reason with the result: a change since the earlier "
        "measurement (name the commit), nondeterminism that reading could not "
        "rule out, or evidence the reuse rules refuse. A regression check after "
        "a change is required work, not a repeat.",
    ),
    (
        "Interrupted and retried work stays accounted",
        "this hunt's reservation stays spent; report retries, aborted actions and "
        "reruns in the runtime cost receipt's coordination dimension.",
    ),
)


def _refuse_brief(detail: str) -> InnerRedispatchError:
    return InnerRedispatchError(f"INNER_REDISPATCH: hunt brief {detail}")


def _text_field(value: object, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise _refuse_brief(f"needs a non-empty {name}")
    return value.strip()


def _surface(value: str, owner: str) -> str:
    """A repository-relative surface, normalised; `.` is the whole repository."""

    if (
        value.startswith("/")
        or any(character in value for character in "*?[]")
        or ".." in PurePosixPath(value).parts
    ):
        raise _refuse_brief(
            f"gives {owner} the surface {value!r}: use a repository-relative path "
            "without globs or `..`"
        )
    return posixpath.normpath(value)


def _overlaps(first: str, second: str) -> bool:
    if "." in (first, second):
        return True
    return (
        first == second
        or first.startswith(f"{second}/")
        or second.startswith(f"{first}/")
    )


def validate_hunt_brief(
    brief: object,
    request: Mapping[str, Any] | None,
    *,
    root: Path | None = None,
    check_cost: bool = True,
) -> dict[str, Any]:
    """A `hunt-brief-v1`'s structure, checked before any hunt is reserved.

    Structural only: named agents with non-empty responsibilities and declared surfaces
    no two share (equal, or one containing the other), prior evidence bound to exact
    commits, a stopping and re-measurement rule, and the cost record and dispatch of
    this very reservation. Whether surfaces are semantically disjoint or a repro
    sufficient stays the agents' obligation.
    """

    if not isinstance(brief, Mapping) or set(brief) != HUNT_BRIEF_FIELDS:
        raise _refuse_brief(
            f"must be exactly {{{', '.join(sorted(HUNT_BRIEF_FIELDS))}}}"
        )
    if brief["schema"] != HUNT_BRIEF_SCHEMA:
        raise _refuse_brief(f"schema is not {HUNT_BRIEF_SCHEMA}")
    agents = brief["agents"]
    if not isinstance(agents, list) or not agents:
        raise _refuse_brief("names no agent")
    owned: list[tuple[str, str]] = []
    names: list[str] = []
    for agent in agents:
        if not isinstance(agent, Mapping) or set(agent) != {
            "agent",
            "responsibility",
            "surfaces",
        }:
            raise _refuse_brief("agents need exactly agent, responsibility, surfaces")
        name = _text_field(agent["agent"], "agent name")
        _text_field(agent["responsibility"], f"responsibility for {name}")
        surfaces = agent["surfaces"]
        if (
            not isinstance(surfaces, list)
            or not surfaces
            or any(not isinstance(item, str) or not item.strip() for item in surfaces)
        ):
            raise _refuse_brief(f"gives {name} no surfaces")
        if name in names:
            raise _refuse_brief("names one agent twice")
        names.append(name)
        for item in surfaces:
            surface = _surface(item.strip(), name)
            # Only two agents can share a surface; one agent's nested or
            # repeated entries are redundant, not a conflict.
            for other, taken in owned:
                if other != name and _overlaps(surface, taken):
                    raise _refuse_brief(
                        f"gives {other} and {name} the same surface: "
                        f"{taken} / {surface}"
                    )
            owned.append((name, surface))
    evidence = brief["prior_evidence"]
    if not isinstance(evidence, list):
        raise _refuse_brief("prior_evidence must be a list (empty when none)")
    for item in evidence:
        if not isinstance(item, Mapping) or set(item) != {"ref", "established"}:
            raise _refuse_brief("prior evidence needs exactly ref and established")
        ref = _text_field(item["ref"], "evidence ref")
        path, _, commit = ref.rpartition("@")
        artifact = path.partition("#")[0]
        if (
            _EVIDENCE_REF.fullmatch(ref) is None
            or not artifact
            or any(part in {"", ".", ".."} for part in artifact.split("/"))
        ):
            raise _refuse_brief(
                f"evidence ref {ref!r} is not a repository path@full-commit"
            )
        if root is not None and (
            subprocess.run(
                ["git", "-C", str(root), "cat-file", "-e", f"{commit}:{artifact}"],
                capture_output=True,
                check=False,
            ).returncode
            != 0
        ):
            raise _refuse_brief(f"evidence ref {ref!r} names no file at that commit")
        _text_field(item["established"], f"statement of what {ref} established")
    _text_field(brief["stop_rule"], "stop_rule")
    _text_field(brief["remeasure_rule"], "remeasure_rule")
    cost = brief["cost"]
    if not isinstance(cost, Mapping) or set(cost) != {"record", "dispatch"}:
        raise _refuse_brief("cost must name exactly record and dispatch")
    if check_cost and (
        not isinstance(request, Mapping)
        or cost["record"] != request.get("record")
        or cost["dispatch"] != request.get("dispatch")
    ):
        raise _refuse_brief(
            "cost must name this reservation's execution_budget record and dispatch"
        )
    return dict(brief)


def render_hunt_brief(brief: Mapping[str, Any], agent: str | None = None) -> str:
    """The brief as the agents read it: the rules, then who owns what.

    ``agent`` renders one agent's copy (its own surfaces first, the others as
    boundaries); omitted, every agent is rendered for a single protected thread.
    """

    lines = [f"Hunt brief ({HUNT_BRIEF_SCHEMA}) — rules:"]
    lines += [f"- {label}: {text}" for label, text in HUNT_RULES]
    for entry in brief["agents"]:
        if agent is not None and entry["agent"] != agent:
            continue
        lines += [
            f"Agent {entry['agent']} — responsibility: {entry['responsibility']}",
            "  surfaces: " + ", ".join(entry["surfaces"]),
        ]
    if agent is not None:
        others = [
            surface
            for entry in brief["agents"]
            if entry["agent"] != agent
            for surface in entry["surfaces"]
        ]
        lines.append(
            "Other agents' surfaces (do not hunt): " + (", ".join(others) or "none")
        )
    lines.append("Prior evidence:")
    lines += [
        f"- {item['ref']}: {item['established']}" for item in brief["prior_evidence"]
    ] or ["- none"]
    lines += [
        f"Stop rule: {brief['stop_rule']}",
        f"Re-measurement rule: {brief['remeasure_rule']}",
        f"Cost: reservation {brief['cost']['dispatch']} in {brief['cost']['record']}",
    ]
    return "\n".join(lines) + "\n"


def protected_hunt(metadata: Mapping[str, Any], *, reserve: bool) -> None:
    """Keep a guide-based whole-scope review on the same inner budget.

    Formal verification and outcome keep their own existing protected admission.
    A hunt is a separate protected dispatch, never a writer or a local test.
    """
    dispatch = metadata.get("protected_dispatch")
    if not isinstance(dispatch, Mapping):
        return
    envelope = dispatch.get("envelope")
    brief = envelope.get("hunt_brief") if isinstance(envelope, Mapping) else None
    instruction = str(dispatch.get("instruction", "")).strip()
    root = Path(str(dispatch["root"]))

    def not_a_hunt() -> None:
        # A brief narrows its agents to surfaces; formal verification, outcome
        # measurement and any other protected read are never so narrowed.
        if brief is not None:
            raise _refuse_brief("belongs to a budgeted guide hunt only")

    from tools.report_preflight import _guard

    guides = []
    implementations = []
    verifications = []
    for source in dispatch.get("source_paths", []):
        # A tuple names canonical identities; a docs/plumbrule/ root commits there.
        text = _committed_lifecycle_text(root, "HEAD", str(source), optional=True)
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
        return not_a_hunt()
    if (
        len(tokens) == 3
        and tokens[0] == "/outcome-review"
        and tokens[2] in verifications
    ):
        return not_a_hunt()
    if tokens and tokens[0] == "/outcome-review":
        raise InnerRedispatchError(
            "INNER_REDISPATCH: protected outcome invocation is not the closing form"
            f"; {next_step(OUTCOME_COMMAND)}"
        )
    if not guides:
        return not_a_hunt()
    if len(guides) != 1:
        raise InnerRedispatchError(
            "INNER_REDISPATCH: protected hunt needs one exact current guide"
            f"; {next_step()}"
        )
    request = metadata.get("execution_budget")
    if isinstance(request, Mapping) and request.get("kind") != "hunt":
        raise InnerRedispatchError(
            "INNER_REDISPATCH: protected whole-scope review must use hunt scope"
            f"; {next_step(HUNT_COMMAND)}"
        )
    if isinstance(request, Mapping):
        # The brief travels in the dispatch envelope, which the generated
        # protected payload carries verbatim, and is checked before reserving.
        validate_hunt_brief(brief, request, root=root)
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
    parser.add_argument("--wave", type=int)
    parser.add_argument("--agent", action="append")
    requests = parser.add_mutually_exclusive_group(required=True)
    requests.add_argument("--request", type=Path)
    requests.add_argument("--amend-request", type=Path)
    parser.add_argument("--reserve", action="store_true")
    parser.add_argument(
        "--hunt-brief",
        type=Path,
        help="a hunt's hunt-brief-v1 JSON, required for kind hunt and checked first",
    )
    parser.add_argument(
        "--render-hunt-brief",
        action="store_true",
        help="check the brief and print each agent's copy again; reserves nothing",
    )
    args = parser.parse_args(argv)
    try:
        if args.amend_request is not None:
            if any(
                (
                    args.wave,
                    args.agent,
                    args.reserve,
                    args.hunt_brief,
                    args.render_hunt_brief,
                )
            ):
                raise InnerRedispatchError(
                    "INNER_REDISPATCH: amendment records no launch; omit dispatch arguments"
                    f"; {next_step(AMEND_COMMAND)}"
                )
            result = amend(
                root=args.root,
                guide=args.guide,
                request=json.loads(args.amend_request.read_text()),
            )
            print(json.dumps(result, sort_keys=True))
            return 0
        if args.wave is None or not args.agent:
            raise InnerRedispatchError(
                "INNER_REDISPATCH: dispatch requires --wave and --agent"
                f"; {next_step(RESERVE_COMMAND)}"
            )
        request = json.loads(args.request.read_text())
        brief: dict[str, Any] | None = None
        is_hunt = isinstance(request, Mapping) and request.get("kind") == "hunt"
        if is_hunt:
            if args.hunt_brief is None:
                raise _refuse_brief("is required for kind hunt: pass --hunt-brief")
            brief = validate_hunt_brief(
                json.loads(args.hunt_brief.read_text()), request, root=args.root
            )
        elif args.hunt_brief is not None:
            raise _refuse_brief("belongs to kind hunt only")
        if args.render_hunt_brief:
            if brief is None or args.reserve:
                raise _refuse_brief(
                    "rendering needs kind hunt with --hunt-brief and no --reserve"
                )
            print(json.dumps(_brief_output(brief, {"reserved": False}), sort_keys=True))
            return 0
        result = admit(
            root=args.root,
            guide=args.guide,
            wave=args.wave,
            agents=args.agent,
            request=request,
            reserve=args.reserve,
        )
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 2
    if brief is not None:
        result = _brief_output(brief, result)
    print(json.dumps(result, sort_keys=True))
    return 0


def _brief_output(brief: Mapping[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    """Each hunt agent's rendered copy, which its prompt carries verbatim."""

    return {
        **result,
        "hunt_briefs": {
            entry["agent"]: render_hunt_brief(brief, entry["agent"])
            for entry in brief["agents"]
        },
        "hunt_brief_sha256": hashlib.sha256(
            json.dumps(brief, sort_keys=True).encode("utf-8")
        ).hexdigest(),
    }


if __name__ == "__main__":
    raise SystemExit(main())
