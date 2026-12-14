"""Bind delegated requests to the runtime contract and recorded operator acts.

The decision lives in an existing Markdown guide/report/decision register. JSON
launch evidence only references and fingerprints that row; it owns no decisions.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from markdown_it import MarkdownIt

from tools.launch_preconditions import (
    advisory_claude_column,
    model_at_or_above,
    resolve_judgment_route,
)


class RoutingRefusal(ValueError):
    """A launch lacks the binding required by Delegated routing authority."""


#: Where an act or override row is authority: a lifecycle decision register,
#: guide or report. `CLAUDE.md`, `AGENTS.md` and handovers are instructions or
#: notes, never a recorded operator decision.
_DECISION_LOCATION = re.compile(
    r"docs/(?:plumbrule/)?(?:audits|impl-guides|cycle-state)/.+"
)


def _repository_root(anchor: Path) -> Path:
    """The nearest directory at or above *anchor* holding `.git`, else its own."""
    start = anchor.resolve()
    if not start.is_dir():
        start = start.parent
    return next((p for p in (start, *start.parents) if (p / ".git").exists()), start)


def _decision_row(anchor: Path, reference: str, fields: set[str]) -> dict[str, str]:
    """Read one approved operator act from the existing Markdown authority.

    *anchor* is the guide, or a directory, inside the repository *reference* names.
    """
    path_text, separator, identifier = reference.partition("#")
    root = _repository_root(anchor)
    path = (root / path_text).resolve()
    if not separator or not identifier or not path.is_relative_to(root.resolve()):
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_INVALID: expected repository path#decision-id"
        )
    relative = path.relative_to(root.resolve()).as_posix()
    if _DECISION_LOCATION.fullmatch(relative) is None:
        raise RoutingRefusal(
            f"ROUTING_OVERRIDE_INVALID: {relative} is no decision register, guide or "
            "report under the audit, implementation-guide or cycle-state directory"
        )
    try:
        raw = path.read_bytes()
        tokens = MarkdownIt("commonmark").enable("table").parse(raw.decode())
    except (OSError, UnicodeError) as error:
        raise RoutingRefusal(f"ROUTING_OVERRIDE_INVALID: {error}") from error
    headers: list[str] = []
    cells: list[str] = []
    rows: list[dict[str, str]] = []
    header = False
    for token in tokens:
        if token.type == "table_open":
            headers = []
        elif token.type == "thead_open":
            header = True
        elif token.type == "thead_close":
            header = False
        elif token.type == "tr_open":
            cells = []
        elif token.type == "inline":
            cells.append(token.content.strip().strip("`"))
        elif token.type == "tr_close":
            if header:
                headers = cells
            elif len(headers) == len(cells) and len(set(headers)) == len(headers):
                row = dict(zip(headers, cells, strict=True))
                if row.get("Decision") == identifier:
                    rows.append(row)
    fields = fields | {"Decision", "Reason", "Operator", "Status"}
    if len(rows) != 1 or any(not rows[0].get(key) for key in fields):
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_INVALID: one complete structured decision row required"
        )
    row = rows[0]
    if row["Status"] != "approved":
        raise RoutingRefusal("ROUTING_OVERRIDE_INVALID: operator approval required")
    return {
        **row,
        "reference": reference,
        "sha256": hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest(),
    }


def decision(guide: Path, reference: str) -> dict[str, str]:
    """Read exactly one approved model/effort exception for this guide."""
    row = _decision_row(
        guide, reference, {"Guide", "Cards", "Roles", "Model", "Effort"}
    )
    if (_repository_root(guide) / row["Guide"]).resolve() != guide.resolve():
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_INVALID: approval or exact guide differs"
        )
    if not re.fullmatch(r"IMPL-\d+(?:,\s*IMPL-\d+)*", row["Cards"]):
        raise RoutingRefusal("ROUTING_OVERRIDE_INVALID: exact card ids required")
    return row


#: The Claude Workflow stage that starts a delegated executor; its own record is
#: the dispatching session's proof for a top-level Codex thread.
LAUNCHER_ROLE = "launcher"


def stage_record(record: Path, role: str) -> Path:
    """A delegated stage's own Workflow record, kept beside the executor *record*.

    It sits in the same records directory as `<record stem>.<role>.jsonl`.
    """
    return record.with_name(f"{record.stem}.{role}.jsonl")


def stage_return(run: object, role: str) -> Path:
    """Where a delegated *role* stage saves its complete return in its pipeline's run.

    *run* is the `<prefix>.launch.json` a declaration names as `workflow_executor`;
    the stage saves `<prefix>.<role>-return.txt` beside it, the return
    `workflow_codex.py resume` reads. A run that is not kept raises.
    """
    from tools.workflow_codex import completion_prefix

    if not isinstance(run, str) or not Path(run).is_file():
        raise ValueError(f"no pipeline run is kept at {run}")
    return Path(f"{completion_prefix(Path(run))}.{role}-return.txt")


#: Where JavaScript's multiline `^` and `$` match and its `.` stops: the lines
#: `workflow_codex.render_workflow` reads a launcher return's header by.
_JS_LINE_TERMINATOR = re.compile("[\n\r\u2028\u2029]")


def _launcher_header(returned: str) -> dict[str, list[str]]:
    """Each `KEY=value` line of a launcher return's header, read as the pipeline does."""
    header: dict[str, list[str]] = {}
    head = returned.split("CODEX-FINAL-BEGIN\n", 1)[0]
    for line in _JS_LINE_TERMINATOR.split(head):
        key, separator, value = line.partition("=")
        if separator and (key != "CODEX-EXIT" or re.fullmatch(r"\S+", value)):
            header.setdefault(key, []).append(value)
    return header


def _launcher_all_measure_only(returned: str, spec_path: str) -> bool:
    """Whether the pipeline ran past an empty delivery because every card is measure-only.

    `workflow_codex.render_workflow` returns `DELEGATED_NO_DELIVERY` on an empty
    `CODEX-DELIVERY` list only when the relayed final block does not mark every
    expected card `OK — measure-only` in a complete report; otherwise its later
    stages run. *spec_path* is the run's executor spec, whose `cards` it reads.
    """
    from tools import workflow_codex

    try:
        spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    cards = spec.get("cards") if isinstance(spec, Mapping) else None
    if not isinstance(cards, list) or not cards:
        return False
    lines = [line.rstrip(" \t") for line in _JS_LINE_TERMINATOR.split(returned)]
    if lines.count("CODEX-FINAL-BEGIN") != 1 or lines.count("CODEX-FINAL-END") != 1:
        return False
    begin, end = lines.index("CODEX-FINAL-BEGIN"), lines.index("CODEX-FINAL-END")
    if end < begin:
        return False
    block = "\n".join(lines[begin + 1 : end])
    return workflow_codex._all_measure_only(
        f"CODEX-FINAL-BEGIN\n{block}\nCODEX-FINAL-END\n", [str(card) for card in cards]
    )


def _launcher_end(header: Mapping[str, list[str]], source: str) -> str | None:
    """The code the generated pipeline ended at its launcher with, else ``None``.

    `workflow_codex.render_workflow` checks a launcher return's *header*, in this
    order: a `CODEX-EXIT` other than `0` (`NOT-COMPLETED` included), or no
    `WRAPPER-EXIT=0` line, ends the pipeline with `DELEGATED_EXECUTOR_FAILED`,
    and an empty `CODEX-DELIVERY` list with `DELEGATED_NO_DELIVERY`; a non-empty
    list runs the later stages. A return it throws `DELEGATED_RETURN_INCOMPLETE`
    on, read from *source*, raises ``ValueError``.
    """
    incomplete = f"the launcher return in {source} is incomplete"
    exits = [value for value in header.get("CODEX-EXIT", []) if value]
    if len(exits) != 1:
        raise ValueError(f"{incomplete}: it holds {len(exits)} CODEX-EXIT lines")
    if exits != ["0"] or "0" not in header.get("WRAPPER-EXIT", []):
        return "DELEGATED_EXECUTOR_FAILED"
    digests = [
        value
        for value in header.get("CODEX-OUT-SHA256", [])
        if re.fullmatch("[0-9a-f]{64}", value)
    ]
    deliveries = header.get("CODEX-DELIVERY", [])
    if len(digests) != 1 or len(deliveries) != 1:
        raise ValueError(
            f"{incomplete}: it holds {len(digests)} CODEX-OUT-SHA256 and "
            f"{len(deliveries)} CODEX-DELIVERY lines"
        )
    try:
        delivery = json.loads(deliveries[0])
    except (RecursionError, ValueError):
        delivery = None
    if not isinstance(delivery, list) or not all(
        isinstance(path, str) for path in delivery
    ):
        raise ValueError(f"{incomplete}: its CODEX-DELIVERY is no list of paths")
    return None if delivery else "DELEGATED_NO_DELIVERY"


def _reattached_return(run: object) -> tuple[str, str] | None:
    """Read the launched wrapper's deciding return, or the saved launcher return.

    The launcher transcript can end without a parsable receipt after its wrapper
    died. In that case `.out` and `.done` preserve the executor result for
    `workflow_codex._published`; a saved launcher return is only available when
    the wrapper has no published files.
    """
    from tools.workflow_codex import _published, completion_prefix

    prefix = completion_prefix(Path(str(run)))
    out = Path(prefix + ".out")
    if not out.exists() and not Path(prefix + ".done").exists():
        saved = stage_return(run, LAUNCHER_ROLE)
        if not saved.is_file():
            return None
        try:
            return saved.name, saved.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise ValueError(
                f"the saved launcher return {saved.name} is unreadable"
            ) from error
    try:
        return out.name, _published(prefix)
    except (OSError, ValueError) as error:
        raise ValueError(
            f"the wrapper receipt {out.name} is unreadable: {error}"
        ) from error


def remeasured(run: object) -> tuple[str | None, list[dict[str, Any]] | None]:
    """The integrator's saved `REMEASUREMENT=` value (`FAIL` wins) and table rows, or ``None``."""
    from tools import workflow_codex as wc

    saved = stage_return(run, "integrator")
    table = Path(f"{wc.completion_prefix(Path(str(run)))}.integration.md")
    try:
        text = saved.read_text(encoding="utf-8") if saved.is_file() else ""
    except (OSError, UnicodeError) as error:
        raise ValueError(
            f"the saved integrator return {saved.name} is unreadable"
        ) from error
    lines = _JS_LINE_TERMINATOR.split(text)
    state = next((s for s in ("FAIL", "PASS") if f"REMEASUREMENT={s}" in lines), None)
    return state, [
        {
            "card": wc._normalise_card_cell(c) or c,
            "kind": k,
            "exit": int(x) if re.fullmatch(r"-?\d+", x) else None,
        }
        for c, k, _, x, *_ in wc._table_rows(table.read_text(encoding="utf-8"))
        if (c, k) != ("Card", "Kind") and k.strip("-: ")
    ] if table.is_file() else None


def direct_run(run: object) -> bool:
    """Whether the spec at *run* declares `"runner": "direct"`; an unreadable one does not."""
    try:
        spec = json.loads(Path(str(run)).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(spec, Mapping) and spec.get("runner") == "direct"


def direct_end(run: object) -> tuple[str, str | None]:
    """A direct run's receipt name and the code it ended the pipeline with, else ``None``.

    The `.out` its `.done` binds is read as a launcher return is (:func:`_launcher_end`);
    an empty delivery whose report marks every card measure-only ends nothing. A missing
    or unreadable receipt raises ``ValueError``.
    """
    from tools.workflow_codex import _published, completion_prefix

    prefix = completion_prefix(Path(str(run)))
    source = Path(prefix + ".out").name
    try:
        returned = _published(prefix)
    except (OSError, ValueError) as error:
        raise ValueError(
            f"the direct receipt {source} is unreadable: {error}"
        ) from error
    ended = _launcher_end(_launcher_header(returned), source)
    if ended == "DELEGATED_NO_DELIVERY" and _launcher_all_measure_only(
        returned, str(run)
    ):
        ended = None
    return source, ended


def stage_due(record: Path, run: object, role: str) -> str | None:
    """Why the delegated pipeline owed its *role* stage, or ``None`` if it never ran it.

    The launcher return that ended the generated pipeline decides
    (:func:`_launcher_end`). The launcher stage's record beside the executor
    *record* holds its first attempt; one without a `CODEX-EXIT` line was
    reattached, and a later attempt's return decided (:func:`_reattached_return`).
    `DELEGATED_NO_DELIVERY` owes no later stage. A delivering return owes every
    later stage up to the run's `--through-role`: the furthest stage a
    `workflow_codex.py resume` of *run* was rendered through, else the last. A
    pipeline ended otherwise owes only the stages such a resume was rendered
    through, as after `rebind`. The `fix` stage is owed when the retained executor
    result declares a blocked terminal state, when the integrator's saved return
    carries the `REMEASUREMENT=FAIL` line, or when a failed card lacks
    `workflow_codex.cleared` clearance (:func:`remeasured`). A run whose spec declares
    `"runner": "direct"` has no launcher: its published receipt decides
    (:func:`direct_end`). A return that cannot be read raises ``ValueError``.
    """
    from tools.wave_driver import (
        _jsonl_rows,
        _workflow_final_text,
        _workflow_transcript_complete,
    )
    from tools.workflow_codex import (
        STAGE_ROLES,
        _executor_result,
        cleared,
        final_block_lines,
        _published,
        completion_prefix,
    )

    if role not in STAGE_ROLES:
        raise ValueError(f"{role} is no delegated pipeline stage")
    if direct_run(run):
        if role == LAUNCHER_ROLE:
            raise ValueError(f"{role} is no stage of a direct run")
        source, ended = direct_end(run)
        returned = ""
    else:
        launcher = stage_record(record, LAUNCHER_ROLE)
        if not launcher.is_file():
            raise ValueError(f"the launcher record {launcher.name} is absent")
        try:
            rows = _jsonl_rows(launcher)
        except ValueError as error:
            raise ValueError(
                f"the launcher record {launcher.name} is unreadable"
            ) from error
        if not _workflow_transcript_complete(rows):
            raise ValueError(
                f"the launcher record {launcher.name} holds no completed return"
            )
        source = launcher.name
        returned = _workflow_final_text(rows)
        header = _launcher_header(returned)
        if not any(header.get("CODEX-EXIT", [])):
            reattached = _reattached_return(run)
            if reattached is None:
                return None
            source, returned = reattached
            header = _launcher_header(returned)
        ended = _launcher_end(header, source)
    if ended == "DELEGATED_NO_DELIVERY":
        return None
    if not isinstance(run, str) or not Path(run).is_file():
        raise ValueError(f"no pipeline run is kept at {run}")
    resumed = re.compile(
        rf"{re.escape(Path(completion_prefix(Path(run))).name)}"
        r"\.resume-[a-z]+-through-([a-z]+)\.workflow\.js"
    )
    through = max(
        (
            match.group(1)
            for path in Path(run).parent.iterdir()
            if (match := resumed.fullmatch(path.name)) and match.group(1) in STAGE_ROLES
        ),
        key=STAGE_ROLES.index,
        default=None if ended else STAGE_ROLES[-1],
    )
    if through is None or STAGE_ROLES.index(role) > STAGE_ROLES.index(through):
        return None
    if role == "fix":
        failed: list[str] = []
        blocked = False
        if ended is None:
            try:
                executor_spec = json.loads(Path(run).read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError) as error:
                raise ValueError(
                    f"the executor input {Path(run).name} is unreadable"
                ) from error
            cards = (
                executor_spec.get("cards", [])
                if isinstance(executor_spec, dict)
                else []
            )
            # The wrapper's digest-bound output is the executor record. A launcher's
            # relay may trail it: a reattached launcher saves `wait`'s `WAIT-RC=` line.
            prefix = completion_prefix(Path(run))
            if Path(prefix + ".out").exists():
                try:
                    executed = _published(prefix)
                except (OSError, ValueError) as error:
                    raise ValueError(
                        f"the executor output {Path(prefix).name}.out is unreadable: {error}"
                    ) from error
            else:
                # Without the wrapper's output beside the run the relay is the only
                # copy: use the same final-block framing as the generated pipeline.
                report = final_block_lines(
                    returned,
                    cards if isinstance(cards, list) else [],
                    require_complete=isinstance(cards, list) and bool(cards),
                )
                blocked = report is None or report[1] == "blocked"
                failed = [c for c, s in (report or ({},))[0].items() if s == "FAILED"]
            if Path(prefix + ".out").exists():
                failed, terminal_state = _executor_result(
                    executed,
                    cards if isinstance(cards, list) else [],
                    require_complete=isinstance(cards, list) and bool(cards),
                )
                blocked = terminal_state == "blocked"
        state, table = remeasured(run)
        if (
            not blocked
            and state != "FAIL"
            and (not failed or cleared(state, table, failed))
        ):
            return None
    if ended:
        return (
            f"the launcher return in {source} ended the pipeline with {ended}, but a "
            f"resume of its run was rendered through {through}, so the stage was due"
        )
    return (
        f"the launcher return in {source} did not end the pipeline with "
        f"DELEGATED_NO_DELIVERY, so the stage was due through {through}"
    )


def launch_session(record: Path) -> tuple[str, str] | None:
    """The `(runtime family, session)` a native launch record names, or ``None``.

    A Claude Workflow record carries its parent conversation's `sessionId`; a
    Codex child rollout names its parent thread. The dispatch passes neither, and
    a record naming neither (a top-level Codex thread) proves no session.
    """
    from tools import protected_runtime_record as native

    try:
        records = native._records(record)
        sessions = {row.get("sessionId") for row in records if "sessionId" in row}
        if sessions:
            (session,) = sessions
            if not isinstance(session, str) or not session:
                raise ValueError("sessionId is empty")
            return "claude", session
        parent, _ = native._codex_child_lineage(
            native._codex_bound_rollouts(records)[0]
        )
    except ValueError as error:
        raise RoutingRefusal(
            f"EXECUTOR_SESSION_UNREADABLE: {record.name} names no single session: {error}"
        ) from error
    return ("codex", parent) if parent else None


def _act_session(cell: str, host: str) -> tuple[str, str]:
    """The act's `<runtime>:<session id>`, whose runtime is the host's family."""
    from tools.round_evidence import registered_runtime

    runtime, separator, session = cell.partition(":")
    try:
        family = registered_runtime(runtime).runtime_family
    except ValueError:
        family = None
    if (
        not separator
        or not session
        or family != registered_runtime(host).runtime_family
    ):
        raise RoutingRefusal(
            "EXECUTOR_INVOCATION_INVALID: Cycle invocation must name the host runtime "
            f"and its session as <runtime>:<session id>, not {cell!r}"
        )
    return family, session


def _claude_session_descends(descendant: str, ancestor: str) -> bool:
    """Prove a Claude continuation chain from native transcript boundaries."""
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    try:
        projects = list((config / "projects").iterdir())

        def locate(session: str) -> Path | None:
            paths = [
                project / f"{session}.jsonl"
                for project in projects
                if (project / f"{session}.jsonl").is_file()
            ]
            return paths[0] if len(paths) == 1 else None

        descendant_path = locate(descendant)
        ancestor_path = locate(ancestor)
    except OSError:
        return False
    if (
        descendant_path is None
        or ancestor_path is None
        or descendant_path.parent != ancestor_path.parent
    ):
        return False

    transcripts: dict[Path, list[dict[str, Any]] | None] = {}

    def read(path: Path) -> list[dict[str, Any]] | None:
        if path not in transcripts:
            try:
                rows = [
                    json.loads(line)
                    for line in path.read_text(encoding="utf-8").split("\n")
                    if line.strip()
                ]
                if not rows or any(not isinstance(row, dict) for row in rows):
                    raise ValueError("transcript rows must be objects")
                if any(
                    "uuid" in row
                    and (not isinstance(row["uuid"], str) or not row["uuid"])
                    for row in rows
                ):
                    raise ValueError("transcript row UUID is invalid")
                transcripts[path] = rows
            except (OSError, UnicodeError, ValueError, TypeError):
                transcripts[path] = None
        return transcripts[path]

    if read(ancestor_path) is None:
        return False
    project = descendant_path.parent
    current = descendant_path
    visited: set[Path] = set()
    while current != ancestor_path:
        if current in visited:
            return False
        visited.add(current)
        rows = read(current)
        if rows is None:
            return False
        boundary_index = next(
            (index for index, row in enumerate(rows) if row.get("uuid")), None
        )
        if boundary_index is None:
            return False
        boundary = rows[boundary_index]
        boundary_uuid = boundary["uuid"]
        if (
            boundary.get("type") != "system"
            or boundary.get("subtype") != "compact_boundary"
        ):
            return False
        summary = next(
            (
                (index, row)
                for index, row in enumerate(rows)
                if row.get("isCompactSummary") is True
            ),
            None,
        )
        if (
            summary is None
            or summary[0] <= boundary_index
            or summary[1].get("parentUuid") != boundary_uuid
        ):
            return False
        try:
            candidates = list(project.glob("*.jsonl"))
        except OSError:
            return False
        parents = []
        for candidate in candidates:
            candidate_rows = read(candidate)
            if candidate_rows is None:
                return False
            first_uuid = next(
                (index for index, row in enumerate(candidate_rows) if row.get("uuid")),
                None,
            )
            matches = [
                index
                for index, row in enumerate(candidate_rows)
                if row.get("uuid") == boundary_uuid
            ]
            if len(matches) > 1:
                return False
            if matches and matches[0] != first_uuid:
                parents.append(candidate)
        if len(parents) != 1:
            return False
        current = parents[0]
    return True


def executor_choice_proof(
    *,
    guide: Path,
    tier: str,
    call: Mapping[str, Any],
    record: Path | None = None,
) -> dict[str, str] | None:
    """Bind a cross-runtime writer to the operator's active cycle invocation.

    Invocation identity comes from dispatch input, never from the row or package,
    and *record*, the launch's native record once it exists, decides the session
    whatever invocation the dispatch passes. A cross-runtime record naming no
    session (a top-level Codex thread) is read through its launcher stage's own
    record, or a direct run's through its integrator's; one whose session cannot be
    read is refused, never bound by the invocation string. Legacy calls without a host declaration retain their
    native-runtime semantics.
    """
    from tools.round_evidence import registered_runtime

    reference = call.get("executor_choice")
    invocation = call.get("cycle_invocation")
    host = call.get("orchestrator_runtime")
    runtime = registered_runtime(call.get("runtime"))
    cross_runtime = (
        host is not None
        and registered_runtime(host).runtime_family != runtime.runtime_family
    )
    if reference is None and invocation is None and not cross_runtime:
        return None
    if not isinstance(reference, str) or not reference:
        raise RoutingRefusal(
            "EXECUTOR_CHOICE_REQUIRED: cross-runtime dispatch needs a recorded operator act"
        )
    if not isinstance(invocation, str) or not invocation.strip() or host is None:
        raise RoutingRefusal(
            "EXECUTOR_INVOCATION_REQUIRED: active invocation and orchestrator runtime required"
        )
    row = _decision_row(
        guide, reference, {"Cycle invocation", "Execution runtime", "Delegation scope"}
    )
    act = _act_session(row["Cycle invocation"], str(host))
    if row["Cycle invocation"] != invocation:
        raise RoutingRefusal(
            "EXECUTOR_INVOCATION_MISMATCH: a new cycle invocation needs a new operator act"
        )
    stages = call.get("workflow_stages")
    if (
        record is not None
        and cross_runtime
        and isinstance(stages, list)
        and all(
            not isinstance(stage, Mapping) or stage.get("role") != LAUNCHER_ROLE
            for stage in stages
        )
    ):
        # A direct run has no launcher: its integrator ran in the dispatching session.
        integrator = stage_record(record, "integrator")
        launched = None
        if integrator.is_file():
            launched = launch_session(integrator)
            if launched is None:
                raise RoutingRefusal(
                    f"EXECUTOR_SESSION_UNREADABLE: integrator record {integrator.name} "
                    "names no session"
                )
        else:
            try:
                due = stage_due(record, call.get("workflow_executor"), "integrator")
            except ValueError as error:
                raise RoutingRefusal(
                    f"EXECUTOR_SESSION_UNREADABLE: {record.name}'s run cannot show "
                    f"whether its integrator ran: {error}"
                ) from error
            if due is not None:
                raise RoutingRefusal(
                    f"EXECUTOR_SESSION_UNREADABLE: {record.name} names no session and its "
                    f"integrator record {integrator.name} is absent"
                )
    elif record is not None and cross_runtime:
        launcher = stage_record(record, LAUNCHER_ROLE)
        if not launcher.is_file():
            raise RoutingRefusal(
                f"EXECUTOR_SESSION_UNREADABLE: {record.name} names no session and its "
                f"launcher record {launcher.name} is absent"
            )
        launched = launch_session(launcher)
        if launched is None:
            raise RoutingRefusal(
                f"EXECUTOR_SESSION_UNREADABLE: launcher record {launcher.name} names no session"
            )
    else:
        launched = launch_session(record) if record is not None else None
    if (
        launched is not None
        and launched != act
        and not (
            launched[0] == act[0] == "claude"
            and _claude_session_descends(launched[1], act[1])
        )
    ):
        raise RoutingRefusal(
            f"EXECUTOR_INVOCATION_MISMATCH: the launch record belongs to session "
            f"{':'.join(launched)}, not the act's {row['Cycle invocation']}; a new "
            "cycle invocation needs a new operator act"
        )
    if registered_runtime(row["Execution runtime"]).name != runtime.name:
        raise RoutingRefusal("EXECUTOR_CHOICE_SCOPE: execution runtime differs")
    scope = row["Delegation scope"]
    if scope not in {"economy+standard", "all"}:
        raise RoutingRefusal(
            "EXECUTOR_CHOICE_SCOPE: Delegation scope cell must be exactly "
            f"economy+standard or all; read '{scope}'"
        )
    if scope == "economy+standard" and tier not in {"economy", "standard"}:
        raise RoutingRefusal(
            "EXECUTOR_CHOICE_SCOPE: card tier is outside delegation scope"
        )
    role = call.get("task_class", "implementation")
    if role != "implementation":
        # Even an approved act cannot export independent judgment or authoring.
        raise RoutingRefusal(
            "CAPABILITY_NOT_DELEGABLE: executor choice covers implementation only"
        )
    return {
        "reference": reference,
        "sha256": row["sha256"],
        "cycle_invocation": invocation,
        "orchestrator_runtime": str(host),
        "execution_runtime": runtime.name,
        "delegation_scope": scope,
    }


def override_proof(
    *,
    guide: Path,
    cards: Sequence[str],
    role: str,
    model: str,
    effort: str | None,
    reference: object,
) -> dict[str, str]:
    """Bind an explicitly requested exception to the operator's exact Markdown row."""
    from tools import tier_honouring as tiers

    if reference is None:
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_REQUIRED: off-route launch needs a recorded operator decision"
        )
    if not isinstance(reference, str):
        raise RoutingRefusal("ROUTING_OVERRIDE_INVALID: expected path#decision-id")
    row = decision(guide, reference)
    selected = {tiers.normalise_card(c.strip()) for c in row["Cards"].split(",")}
    guide_cards = {c for a in tiers.read_plan(guide.read_text()) for c in a.cards}
    if (
        not set(cards) <= selected <= guide_cards
        or role not in [r.strip() for r in row["Roles"].split(",")]
        or (row["Model"], row["Effort"]) != (model, effort or "none")
    ):
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_SCOPE: cards, role or requested pair differs"
        )
    return {"reference": reference, "sha256": row["sha256"]}


def cardless_override_proof(
    *, anchor: Path, task_class: str, model: str, effort: str | None, reference: object
) -> dict[str, str]:
    """Bind a cardless agent's operator pair to an approved row whose Cards is `none`."""
    if reference is None:
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_REQUIRED: --operator-pair needs --routing-override "
            "path#decision-id; a reason is not a decision"
        )
    if not isinstance(reference, str):
        raise RoutingRefusal("ROUTING_OVERRIDE_INVALID: expected path#decision-id")
    row = _decision_row(anchor, reference, {"Cards", "Roles", "Model", "Effort"})
    if (
        row["Cards"] != "none"
        or task_class not in [r.strip() for r in row["Roles"].split(",")]
        or (row["Model"], row["Effort"]) != (model, effort or "none")
    ):
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_SCOPE: cardless act, task class or requested pair differs"
        )
    return {"reference": reference, "sha256": row["sha256"]}


def read_routing_retries(path: Path) -> dict[str, dict[str, str]]:
    """`--routing-retries`: a JSON object of agent name to `{record, reason}`."""
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise RoutingRefusal(f"ROUTING_RETRY_INVALID: {error}") from error
    if not isinstance(payload, dict) or not all(
        isinstance(retry, dict) for retry in payload.values()
    ):
        raise RoutingRefusal(
            "ROUTING_RETRY_INVALID: expected an object of agent name to {record, reason}"
        )
    return payload


def codex_retry(
    *,
    tier: str,
    profile: str,
    cards: Sequence[str],
    retry: object,
    catalogue: Mapping[str, Any],
    contract: str | None = None,
) -> tuple[str, str, str, str]:
    """Resolve the next calibrated pair for the failed card scope.

    The retry-only `max` pair retains the predecessor's high/promoted metadata.
    """
    from tools import tier_honouring as tiers
    from tools.launch_preconditions import (
        _advisory_codex_routes,
        read_runtime_contract,
        resolve_codex_pair,
    )

    if (
        not isinstance(retry, Mapping)
        or not retry.get("reason")
        or not retry.get("record")
    ):
        raise RoutingRefusal("ROUTING_RETRY_INVALID: failed record and reason required")

    transport = (
        "native" if catalogue.get("schema") == "codex-native-capabilities-v1" else "cli"
    )

    contract = contract if contract is not None else read_runtime_contract()

    def pair(rung_tier: str, rung_profile: str) -> tuple[str, str] | None:
        try:
            return resolve_codex_pair(
                rung_tier,
                rung_profile,
                catalogue,
                transport=transport,
                contract=contract,
            )
        except ValueError:
            return None

    start = pair(tier, profile)
    try:
        previous = tiers.read_record(Path(str(retry["record"])), "codex")
    except ValueError as error:
        raise RoutingRefusal(f"ROUTING_RETRY_INVALID: {error}") from error
    if start is None or (previous.model, previous.effort) != start:
        raise RoutingRefusal(
            "ROUTING_RETRY_INVALID: prior launch is not this card's starting rung"
        )
    if previous.cards:
        _validate_retry_cards(previous, cards)
    if (tier, profile) == ("high", "promoted") and start[1] == "xhigh":
        statuses = previous.card_statuses
        if statuses is None and transport == "cli":
            from tools import codex_native, workflow_codex

            try:
                row = codex_native.rows(previous.path)[0]
                source = Path(row["path"]) if "threadId" in row else previous.path
                statuses, _ = workflow_codex._executor_report_lines(
                    codex_native.final_message(source) or "", previous.cards
                )
            except (KeyError, TypeError, ValueError):
                statuses = None
        if (
            not statuses
            or not cards
            or (not previous.cards and set(cards) != set(statuses))
            or any(statuses.get(card) != "FAILED" for card in cards)
        ):
            raise RoutingRefusal(
                "ROUTING_RETRY_INVALID: failed predecessor cards required"
            )
        try:
            model, effort = resolve_codex_pair(
                tier,
                profile,
                catalogue,
                transport=transport,
                contract=contract,
                _retry_top=True,
            )
        except ValueError as error:
            raise RoutingRefusal(f"ROUTING_RETRY_INVALID: {error}") from error
        return tier, profile, model, effort
    routes = _advisory_codex_routes(contract)
    ladder = [
        (rung_tier, rung_profile)
        for rung_tier in tiers.TIER_WORDS
        for rung_profile in tiers.PROFILE_WORDS
        if rung_profile == "default" or len(routes.get(rung_tier, ())) == 2
    ]
    for rung in ladder[ladder.index((tier, profile)) + 1 :]:
        following = pair(*rung)
        if following is None:
            raise RoutingRefusal(
                f"ROUTING_RETRY_INVALID: next Codex rung {rung[0]}/{rung[1]} "
                f"is unavailable on {transport} transport"
            )
        if following != start:
            return (*rung, *following)
    raise RoutingRefusal(
        f"ROUTING_RETRY_INVALID: {tier}/{profile} is the top Codex rung; its failure stays failed"
    )


def _validate_retry_cards(previous: Any, cards: Sequence[str]) -> None:
    """Admit an equal retry scope or a readable subset of failed/unreported cards."""
    previous_cards = set(previous.cards)
    retry_cards = set(cards)
    if retry_cards == previous_cards:
        return
    unknown = sorted(retry_cards - previous_cards)
    if unknown:
        raise RoutingRefusal(
            "ROUTING_RETRY_INVALID: retry names cards outside the predecessor: "
            + ", ".join(unknown)
        )
    if not retry_cards or not retry_cards < previous_cards:
        raise RoutingRefusal(
            "ROUTING_RETRY_INVALID: retry must name a nonempty predecessor subset"
        )
    statuses = getattr(previous, "card_statuses", None)
    if not isinstance(statuses, Mapping):
        raise RoutingRefusal(
            "ROUTING_RETRY_INVALID: predecessor terminal report is unreadable for "
            + ", ".join(sorted(retry_cards))
        )
    reported_ok = sorted(card for card in retry_cards if statuses.get(card) == "OK")
    if reported_ok:
        raise RoutingRefusal(
            "ROUTING_RETRY_INVALID: reported OK cards cannot be retried: "
            + ", ".join(reported_ok)
        )


def recheck_retry(
    *,
    guide: Path,
    cards: Sequence[str],
    tier: str,
    profile: str,
    model: str,
    effort: str | None,
    call: Mapping[str, Any],
    contract: str,
) -> None:
    """Re-read a recorded `routing_retry` against its launch call's own runtime."""
    from tools.round_evidence import registered_runtime

    retry = call.get("routing_retry")
    entry = registered_runtime(call.get("runtime"))
    if entry.pair_source == "swarm":
        raise RoutingRefusal(
            f"ROUTING_RETRY_UNSUPPORTED: {entry.label} launches through the agy "
            "swarm launch plan, which has no retry rung"
        )
    if entry.catalogue_probe is None:
        proof = validate_request(
            guide=guide,
            cards=cards,
            tier=tier,
            profile=profile,
            model=model,
            effort=effort,
            call=call,
            contract=contract,
        )
        retried = proof.get("routing_retry") == retry
    else:
        *_, retried_model, retried_effort = codex_retry(
            tier=tier,
            profile=profile,
            cards=cards,
            retry=retry,
            catalogue=json.loads(Path(call["catalogue"]).read_text()),
            contract=contract,
        )
        retried = (retried_model, retried_effort) == (model, effort)
    if not retried:
        raise RoutingRefusal(
            "ROUTING_RETRY_INVALID: the declared pair is not the retry rung"
        )


def validate_request(
    *,
    guide: Path,
    cards: Sequence[str],
    tier: str,
    profile: str,
    model: str,
    effort: str | None,
    call: Mapping[str, Any],
    contract: str,
) -> dict[str, Any]:
    """Validate a Claude request against the one table, floor and failure ladder."""
    from tools import tier_honouring as tiers

    role = call.get("task_class", "implementation")
    protected = role in {
        "independent verification",
        "outcome measurement",
        "semantic review",
    }
    if role != "implementation" and not protected:
        raise RoutingRefusal(f"ROUTING_ROLE_INVALID: unsupported card role {role!r}")
    column = advisory_claude_column(contract)
    route_tier, route_profile = (
        resolve_judgment_route(
            "claude-code",
            "standard" if tier == "economy" else tier,
            "promoted" if tier == "economy" else profile,
            contract,
        )
        if protected
        else (tier, profile)
    )
    position = tiers.PROFILE_WORDS.index(route_profile)
    arms = column[route_tier][position]

    def matches(
        arm: Any, selected_model: str = model, selected_effort: str | None = effort
    ) -> bool:
        return (
            arm is not None
            and model_at_or_above(selected_model, arm.model)
            and (
                selected_effort in arm.efforts
                if selected_effort is not None
                else not arm.efforts
            )
        )

    placed = [
        (tiers.TIER_WORDS.index(name), p)
        for name, rungs in column.items()
        for p, alternatives in enumerate(rungs)
        if any(matches(arm) for arm in alternatives)
    ]
    floor = (tiers.TIER_WORDS.index(route_tier), position)
    if protected and (not placed or max(placed) < floor):
        raise RoutingRefusal(
            f"ROUTING_VERIFICATION_FLOOR: {role} requires {route_tier}/{route_profile}"
        )
    proof: dict[str, Any] = {
        "requested_model": model,
        "requested_effort": effort,
        "task_class": role,
    }
    override = call.get("routing_override")
    if override is not None:
        proof["routing_override"] = override_proof(
            guide=guide,
            cards=cards,
            role=role,
            model=model,
            effort=effort,
            reference=override,
        )
        return proof
    reason = call.get("resolution_reason", "")
    if isinstance(reason, str) and reason.startswith(tiers.OPERATOR_PAIR_REASON):
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_REQUIRED: an operator-pair reason is not a decision"
        )
    retry = call.get("routing_retry")
    if retry is not None:
        if (
            not isinstance(retry, Mapping)
            or not retry.get("reason")
            or not retry.get("record")
        ):
            raise RoutingRefusal(
                "ROUTING_RETRY_INVALID: failed record and reason required"
            )
        previous = tiers.read_record(Path(retry["record"]), str(call["runtime"]))
        if previous.model is None or not any(
            matches(arm, previous.model, previous.effort) for arm in arms
        ):
            raise RoutingRefusal(
                "ROUTING_RETRY_INVALID: prior launch is not this card's starting rung"
            )
        _validate_retry_cards(previous, cards)
        rungs = column[route_tier]
        if position + 1 < len(rungs):
            arms = rungs[position + 1][:1]
        elif route_tier != "high":
            next_tier = tiers.TIER_WORDS[tiers.TIER_WORDS.index(route_tier) + 1]
            following = column[next_tier]
            arms = following[0][:1]
            if arms and matches(arms[0], previous.model, previous.effort):
                # A next-tier default equal to the failed pair is no retry: take its
                # listed alternative, else that tier's promoted rung.
                arms = following[0][1:2] or (
                    following[1][:1] if len(following) > 1 else ()
                )
        else:
            arms = tuple(
                arm
                for arm in arms[1:2]
                if not matches(arm, previous.model, previous.effort)
            )
        proof["routing_retry"] = dict(retry)
    elif (
        isinstance(reason, str)
        and reason.startswith("within-row alternative: ")
        and reason.partition(":")[2].strip()
    ):
        arms = arms[1:2]
    else:
        arms = arms[:1]
    if not any(matches(arm) for arm in arms):
        raise RoutingRefusal(
            f"ROUTING_RUNG_MISMATCH: {role} {tier}/{profile} does not route to {model}/{effort}; "
            "session pins and artifact prose grant no override"
        )
    return proof


def effort_at_or_above(
    model: str, effort: object, minimum: object, evidence: object
) -> bool:
    """Whether *effort* is *minimum* or stronger on *model*'s retained effort scale.

    The scale is the order a retained catalogue cache lists *model*'s efforts in,
    weakest first. Probe evidence records no order, so it proves no strength;
    unreadable evidence or an effort the scale omits proves nothing either.
    """
    from tools import claude_models

    if not isinstance(evidence, Mapping) or evidence.get("kind") != "cache":
        return False
    try:
        scale = claude_models.models(evidence).get(model, ())
    except ValueError:
        return False
    return (
        effort in scale
        and minimum in scale
        and scale.index(effort) >= scale.index(minimum)
    )


def terminal_card_statuses(
    path: Path,
    runtime: str,
    metadata: Mapping[str, Any] | None,
    cards: Sequence[str],
) -> Mapping[str, str] | None:
    """Read statuses through the record's executor or native child report route."""
    if runtime != "codex" or metadata is None:
        return None
    executor = metadata.get("workflow_executor")
    child = metadata.get("native_child_record")
    try:
        from tools import workflow_codex

        if isinstance(executor, str) and executor:
            spec = workflow_codex.read_spec(Path(executor))
            result = workflow_codex.completed(
                spec, require_complete=False, bind_record=False
            )
            statuses = result.get("card_statuses")
            return statuses if isinstance(statuses, Mapping) else None
        if isinstance(child, str) and child:
            from tools import codex_native

            binding_rows = codex_native.rows(path)
            if (
                len(binding_rows) != 1
                or binding_rows[0].get("schema") != codex_native.BINDING
            ):
                return None
            binding = binding_rows[0]
            if (
                Path(str(binding.get("child_record", ""))).resolve()
                != Path(child).resolve()
            ):
                return None
            codex_native.binding_records(binding)
            message = codex_native.final_message(Path(child))
            if message is None:
                return None
            statuses, terminal_state = workflow_codex._executor_report_lines(
                message, cards, require_complete=False
            )
            return statuses if terminal_state is not None else None
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
        return None
    return None
