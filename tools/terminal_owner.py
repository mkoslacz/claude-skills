"""Drive the existing protected runtime from terminal admission to its native result.

The context is a retained launch input, not lifecycle state. Every invocation replays
committed Markdown; only the independently returned, immutable ledger is authoritative.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from collections.abc import Mapping
from contextlib import closing
from pathlib import Path
from typing import Any

import markdown_it

from tools import (
    agy_models,
    claude_models,
    context_packet,
    report_preflight,
    round_close,
    round_evidence,
)
from tools.launch_preconditions import (
    RUNTIME_EXECUTION_CONTRACT,
    CodexArm,
    advisory_claude_column,
    judgment_pairs_at_or_above,
    require_protected_launch_context,
    resolve_codex_pair,
    resolve_judgment_route,
)
from tools.protected_runtime_record import (
    ADAPTERS,
    _instant,
    agy_member_return,
    floor_efforts,
    produce_record,
    produce_runtime_cost_receipt,
)

ROLE = "review-cycle-terminal-owner-v1"
RESULT = "review-cycle-terminal-result-v1"
BOOTSTRAP_GUIDANCE = (
    "Before semantic review, use Bash to execute each read_only_bootstrap command "
    "exactly and separately. Compare every SHA256 with the protocol/source binding, "
    "HEAD with expected_base, and require empty clean output. Read the canonical "
    "protocol and originals in full with Read. No other shell commands, compound "
    "commands, background execution or unsandboxed fallback are admitted. A missing "
    "capability, tool error or mismatch requires an explanatory refusal. A tool_result "
    "marked is_error is a failed check even when stdout contains the expected hashes: "
    "a runtime bookkeeping failure is an environment refusal, not a product verdict."
)
# The on-demand dispatch swaps only the originals clause: a long cycle's bound
# originals do not fit one native session when each is read in full.
ON_DEMAND_BOOTSTRAP_GUIDANCE = BOOTSTRAP_GUIDANCE.replace(
    "Read the canonical protocol and originals in full with Read. ",
    "Read the canonical protocol in full with Read. Read each bound original you need "
    "through the recorded read_source_command, as one separate Bash call that appends "
    "--source <bound path> and, for one section, --selector <finding or card ID, or "
    "the exact heading line in single quotes>; omit --selector for the whole original, "
    "and use Read for an original whose Bash output is truncated. ",
)

# The first exec of a newly written `claude` binary waits for macOS's first-launch
# security scan before the CLI starts; a same-version npm reinstall rewrites it.
# Measured 2026-09-25: 29 scans, median 3.05 s, max 11.92 s (the two gate failures
# were scans of 10.45 s and 11.92 s); at load ~320 the empty-input refusal took
# 31.9 s on a fresh binary and 10.7 s on a scanned one. A start that must return
# is bounded above that, never retried; a hang still fails.
CLAUDE_START_BOUND_SECONDS = 60
#: The runtime families a terminal owner launches on; any other is refused by name.
TERMINAL_FAMILIES = ("claude", "codex", "antigravity")
#: What an Antigravity terminal launch returns: its plan, never a collected verdict.
AGY_LAUNCH_SCHEMA = "terminal-agy-launch-v1"
AGY_MEMBER = "terminal-owner"


def _runtime_family(metadata: Mapping[str, Any]) -> str:
    """The execution runtime's family, refused by name unless a terminal route has it."""
    family = round_evidence.registered_runtime(
        metadata["execution_runtime"]
    ).runtime_family
    if family not in TERMINAL_FAMILIES:
        raise ValueError(
            f"terminal owner: runtime family {family!r} has no terminal route"
        )
    return family


def _digest(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()


def _gate_blob(
    root: Path, path: str, head: str = "HEAD", *, suffix: str = ".json"
) -> bytes:
    candidate = Path(path)
    if (
        candidate.is_absolute()
        or ".." in candidate.parts
        or ".git" in candidate.parts
        or candidate.suffix != suffix
    ):
        raise ValueError(
            "terminal owner: gate evidence needs a repository-relative JSON path"
        )
    result = subprocess.run(
        ["git", "-C", str(root), "show", f"{head}:{path}"],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise ValueError(
            f"terminal owner: gate evidence {path} is unavailable at {head}"
        )
    return result.stdout


def _gate_json(root: Path, descriptor: Any) -> tuple[str, dict[str, Any]]:
    if (
        not isinstance(descriptor, dict)
        or set(descriptor) != {"path", "sha256"}
        or not isinstance(descriptor["path"], str)
        or Path(descriptor["path"]).is_absolute()
        or ".." in Path(descriptor["path"]).parts
    ):
        raise ValueError("terminal owner: gate evidence needs exact path and SHA256")
    file = round_close.artifact_file(root, descriptor["path"])
    path = file.relative_to(root).as_posix()
    blob = _gate_blob(root, path)
    if blob != file.read_bytes() or round_close.git(
        root, "terminal/gate-status", "status", "--porcelain", "--", path
    ):
        raise ValueError("terminal owner: gate evidence has uncommitted changes")
    if hashlib.sha256(blob).hexdigest() != descriptor["sha256"]:
        raise ValueError("terminal owner: committed gate evidence digest differs")
    value = json.loads(blob)
    if not isinstance(value, dict):
        raise ValueError("terminal owner: gate evidence must be an object")
    return path, value


def _operator_decision_gate(
    root: Path, machine: Any, summary: dict[str, Any], spec: dict[str, Any]
) -> dict[str, Any]:
    gate = spec.get("operator_gate")
    decision = gate.get("decision") if isinstance(gate, dict) else None
    if (
        not isinstance(gate, dict)
        or set(gate) != {"schema", "decision"}
        or gate.get("schema") != "committed-operator-decision-v1"
        or not isinstance(decision, dict)
        or set(decision) != {"path", "entry", "sha256"}
        or not all(isinstance(decision[key], str) and decision[key] for key in decision)
    ):
        raise ValueError("terminal owner: unsupported operator gate evidence")
    path = decision["path"]
    candidate = Path(path)
    entry = decision["entry"]
    reference = f"{path}#{entry}"
    if (
        candidate.is_absolute()
        or ".." in candidate.parts
        or ".git" in candidate.parts
        or candidate.suffix != ".md"
        or re.fullmatch(r"docs/(?:plumbrule/)?cycle-state/.+-decisions-.+\.md", path)
        is None
        or round_evidence.DECISION_ENTRY.fullmatch(entry) is None
        or re.fullmatch(r"[0-9a-f]{64}", decision["sha256"]) is None
    ):
        raise ValueError(
            "terminal owner: committed operator decision needs a decision-register path, entry and SHA256"
        )
    file = round_close.artifact_file(root, path)
    path = file.relative_to(root).as_posix()
    reference = f"{path}#{entry}"
    blob = _gate_blob(root, path, suffix=".md")
    if blob != file.read_bytes() or round_close.git(
        root, "terminal/decision-status", "status", "--porcelain", "--", path
    ):
        raise ValueError(
            f"terminal owner: transfer decision {reference} has uncommitted changes"
        )
    if hashlib.sha256(blob).hexdigest() != decision["sha256"]:
        raise ValueError(
            f"terminal owner: transfer decision {reference} digest differs"
        )
    expected_base = spec.get("expected_base")
    if (
        not isinstance(expected_base, str)
        or re.fullmatch(r"[0-9a-f]{40}", expected_base) is None
    ):
        raise ValueError(
            f"terminal owner: transfer decision {reference} has no exact expected_base"
        )
    try:
        base_blob = _gate_blob(root, path, expected_base, suffix=".md")
    except ValueError as error:
        raise ValueError(
            f"terminal owner: transfer decision {reference} was committed after expected_base"
        ) from error

    def parse_register(value: bytes) -> tuple[str, dict[str, Any], bytes] | None:
        try:
            text = value.decode("utf-8")
        except UnicodeDecodeError as error:
            raise ValueError(
                f"terminal owner: transfer decision register {path} is not UTF-8"
            ) from error
        rows = round_evidence._register_entries(text, entry)
        # The bound bytes are the checked row's own source line, never a raw-text
        # look-alike such as a fenced quotation of the row.
        if len(rows) != 1 or rows[0]["#"].map is None:
            return None
        return text, rows[0], value.splitlines(keepends=True)[rows[0]["#"].map[0]]

    current = parse_register(blob)
    if current is None:
        raise ValueError(
            f"terminal owner: transfer decision {reference} needs one exact register row"
        )
    text, row, row_bytes = current
    # Present and unchanged at expected_base is committed before the run it stops.
    based = parse_register(base_blob)
    if based is None or based[2] != row_bytes:
        raise ValueError(
            f"terminal owner: transfer decision {reference} was committed after expected_base"
        )
    base_text = based[0]
    package = machine.terminal_package_context
    for register_text in (text, base_text):
        fields = {
            "Goal doc": package.goal_doc,
            "First guide": package.first_guide,
        }
        for label, expected in fields.items():
            actual = round_close._unquoted(round_close._field(register_text, label))
            if actual is None or round_close.canonical_ref(
                actual
            ) != round_close.canonical_ref(expected):
                raise ValueError(
                    f"terminal owner: transfer decision {reference} is not in this Goal package"
                )
        actual_parent = round_close._unquoted(
            round_close._field(register_text, "Parent cycle")
        )
        if actual_parent != package.parent_cycle:
            raise ValueError(
                f"terminal owner: transfer decision {reference} is not in this Goal package"
            )
    if (
        not row.get("The exact question")
        or not row["The exact question"].content.strip()
        or not row.get("Status")
        or not row["Status"].content.strip().casefold().startswith("answered")
    ):
        raise ValueError(
            f"terminal owner: transfer decision {reference} is not an answered row"
        )

    def refs_for(label: str) -> list[str]:
        cell = row.get(label)
        if cell is None:
            raise ValueError(
                f"terminal owner: transfer decision {reference} lacks {label}"
            )
        values = round_evidence._code_spans(cell)
        if not values or cell.content.strip() != ", ".join(
            f"`{value}`" for value in values
        ):
            raise ValueError(
                f"terminal owner: transfer decision {reference} has malformed {label}"
            )
        normalized = [round_close.canonical_ref(value) for value in values]
        if normalized != values or len(normalized) != len(set(normalized)):
            raise ValueError(
                f"terminal owner: transfer decision {reference} has non-canonical {label}"
            )
        return sorted(normalized)

    dirty_cards = sorted(round_close.canonical_ref(value) for value in summary["dirty"])
    named_cards = refs_for("Transfer cards")
    if named_cards != dirty_cards:
        missing = sorted(set(dirty_cards) - set(named_cards))
        extra = sorted(set(named_cards) - set(dirty_cards))
        raise ValueError(
            f"terminal owner: transfer decision {reference} must name exactly replayed dirty cards; "
            f"missing {', '.join(missing) or 'none'}; extra {', '.join(extra) or 'none'}"
        )
    target_open_refs = sorted(
        round_close.canonical_ref(value) for value in machine.pointers.target_open_refs
    )
    named_refs = refs_for("Target-open refs")
    if named_refs != target_open_refs:
        missing = sorted(set(target_open_refs) - set(named_refs))
        extra = sorted(set(named_refs) - set(target_open_refs))
        raise ValueError(
            f"terminal owner: transfer decision {reference} must name exactly replayed open target refs; "
            f"missing {', '.join(missing) or 'none'}; extra {', '.join(extra) or 'none'}"
        )
    destination_cell = row.get("Destination")
    destinations = round_evidence._code_spans(destination_cell)
    if (
        destination_cell is None
        or len(destinations) != 1
        or destination_cell.content.strip() != f"`{destinations[0]}`"
        or Path(destinations[0]).is_absolute()
        or ".." in Path(destinations[0]).parts
        or ".git" in Path(destinations[0]).parts
        or Path(destinations[0]).suffix != ".md"
        or re.fullmatch(
            r"docs/(?:plumbrule/)?(?:audits|impl-guides|cycle-state)/.+",
            destinations[0],
        )
        is None
    ):
        raise ValueError(
            f"terminal owner: transfer decision {reference} needs one repository-relative destination"
        )
    destination = destinations[0]
    own_artifacts = {
        round_close.canonical_ref(value)
        for value in (
            *_source_paths(root, machine, summary, spec),
            path,
            package.parent_cycle,
        )
    }
    if round_close.canonical_ref(destination) in own_artifacts:
        raise ValueError(
            f"terminal owner: transfer decision {reference} must move the work to another cycle; "
            f"{destination} is this cycle's own artifact"
        )
    proof = {
        "schema": gate["schema"],
        "decision_register": {
            "path": path,
            "sha256": decision["sha256"],
        },
        "entry": entry,
        "decision_row": row_bytes.decode("utf-8"),
        "decision_row_sha256": hashlib.sha256(row_bytes).hexdigest(),
        "expected_base": expected_base,
        "goal_doc": package.goal_doc,
        "first_guide": package.first_guide,
        "parent_cycle": package.parent_cycle,
        "dirty_cards": dirty_cards,
        "target_open_refs": target_open_refs,
        "destination": destination,
    }
    contract = round_close._phase_contract()
    machine.stop(
        contract.StopReason.MATERIAL_DECISION,
        triggering_evidence=(
            f"{reference} transfers exactly {', '.join(dirty_cards)} and "
            f"{', '.join(target_open_refs)} to {destination}."
        ),
        next_action=(
            f"Continue the transferred cards and refs in {destination}; this cycle remains blocked."
        ),
    )
    return proof


def _operator_gate(
    root: Path, machine: Any, summary: dict[str, Any], spec: dict[str, Any]
) -> dict[str, Any]:
    gate = spec.get("operator_gate")
    if (
        isinstance(gate, dict)
        and gate.get("schema") == "committed-operator-decision-v1"
    ):
        return _operator_decision_gate(root, machine, summary, spec)
    from tools import codex_native

    gate = spec["operator_gate"]
    if (
        not isinstance(gate, dict)
        or set(gate)
        != {"schema", "authorization", "measurement", "outcome_report", "native"}
        or gate["schema"] != "consumed-measurement-authorization-v1"
        or any(
            not isinstance(gate[key], str) or not gate[key]
            for key in ("outcome_report", "native")
        )
    ):
        raise ValueError("terminal owner: unsupported operator gate evidence")
    outcome = round_close.canonical_ref(gate["outcome_report"])
    effect_refs = sorted(
        ref
        for ref in machine.pointers.target_open_refs
        if ref.rpartition("#")[0] == outcome and "#EFF-" in ref
    )
    if not effect_refs or outcome not in {
        round_close.canonical_ref(path) for path in summary.get("replayed_outcomes", [])
    }:
        raise ValueError("terminal owner: operator gate requires a replayed open EFF")
    authorization_path, authorization = _gate_json(root, gate["authorization"])
    measurement_path, measurement = _gate_json(root, gate["measurement"])
    _, outcome_text = round_close._committed_text(root, gate["outcome_report"])
    payload, errors = report_preflight.admission_payload(outcome_text)
    if payload is None or errors:
        raise ValueError("terminal owner: gate outcome has no protected admission")
    admission = json.loads(payload)["direct_launch_receipt"]
    source = round_close._unquoted(round_close._field(outcome_text, "Source report"))
    question, reply = authorization.get("question"), authorization.get("user_reply")
    if (
        authorization.get("schema") != "operator-authorization-evidence-v1"
        or not isinstance(question, dict)
        or not isinstance(reply, dict)
        or not isinstance(authorization.get("command"), str)
        or not authorization["command"].strip()
        or not isinstance(authorization.get("source_report"), str)
        or any(
            type(authorization.get(key)) is not int
            for key in ("spent_implementation_attempts", "implementation_attempt_bound")
        )
        or not isinstance(authorization.get("source_head_before_authorization"), str)
        or round_close.canonical_ref(authorization.get("source_report", ""))
        != round_close.canonical_ref(source or "")
        or authorization.get("spent_implementation_attempts") != summary["spent_rounds"]
        or authorization.get("implementation_attempt_bound") != summary["round_bound"]
        or not isinstance(question.get("text"), str)
        or not re.search(
            r"\b(exactly one additional|dokładnie jeden dodatkowy)\b",
            question["text"],
            re.IGNORECASE,
        )
        or str(reply.get("text", "")).strip().casefold()
        not in {"zezwalam", "i authorize", "i approve", "yes"}
    ):
        raise ValueError(
            "terminal owner: evidence does not authorize exactly one scoped measurement"
        )
    native_path = Path(gate["native"])
    if not native_path.is_absolute():
        raise ValueError(
            "terminal owner: operator authorization needs an absolute native record"
        )
    native_digest = hashlib.sha256(
        codex_native.read_rollout_bytes(native_path)
    ).hexdigest()
    records = codex_native.rows(native_path)
    if (
        hashlib.sha256(codex_native.read_rollout_bytes(native_path)).hexdigest()
        != native_digest
    ):
        raise ValueError(
            "terminal owner: native authorization changed while being read"
        )
    session = codex_native.meta(records)
    if session["id"] != authorization.get("chat"):
        raise ValueError(
            "terminal owner: operator authorization native session differs"
        )
    positions = []
    for claimed, role in ((question, "assistant"), (reply, "user")):
        matches = [
            (i, row)
            for i, row in enumerate(records)
            if row.get("type") == "response_item"
            and isinstance(row.get("payload"), dict)
            and row["payload"].get("id") == claimed.get("message_id")
        ]
        if len(matches) != 1:
            raise ValueError(
                "terminal owner: operator authorization needs unique native messages"
            )
        position, row = matches[0]
        body = row["payload"]
        parts = body.get("content", [])
        if (
            body.get("role") != role
            or not isinstance(parts, list)
            or not parts
            or any(
                not isinstance(part, dict)
                or part.get("type") not in {"input_text", "output_text"}
                or not isinstance(part.get("text"), str)
                for part in parts
            )
            or "\n".join(part["text"] for part in parts) != claimed.get("text")
            or row.get("timestamp") != claimed.get("timestamp")
        ):
            raise ValueError(
                "terminal owner: operator authorization differs from native message"
            )
        positions.append(position)
    if positions[0] >= positions[1] or any(
        row.get("type") == "response_item"
        and row.get("payload", {}).get("role") == "user"
        for row in records[positions[0] + 1 : positions[1]]
    ):
        raise ValueError(
            "terminal owner: intervening operator input breaks question/reply authorization"
        )
    authorized_blob = _gate_blob(root, authorization_path, admission["expected_base"])
    if hashlib.sha256(authorized_blob).hexdigest() != gate["authorization"]["sha256"]:
        raise ValueError(
            "terminal owner: authorization was not present unchanged before the measurement"
        )
    command = measurement.get("command")
    authorized_command = authorization["command"]
    exact_command = command == shlex.split(authorized_command) or (
        isinstance(command, list)
        and len(command) == 3
        and command[:2] == ["sh", "-c"]
        and isinstance(command[2], str)
        and command[2].splitlines()[-1:] == ["exec " + authorized_command]
    )
    if (
        measurement.get("schema") != "protected-measurement-v1"
        or type(measurement.get("child_start_count")) is not int
        or measurement.get("child_start_count") != 1
        or measurement.get("measurement_owner") != admission["no_history_run_id"]
        or measurement.get("expected_base") != admission["expected_base"]
        or not exact_command
        or gate["measurement"]["sha256"] not in outcome_text
        or not round_close._is_ancestor(
            root,
            authorization.get("source_head_before_authorization", ""),
            admission["expected_base"],
        )
    ):
        raise ValueError(
            "terminal owner: consumed measurement does not bind the authorization and outcome"
        )
    proof = {
        "schema": gate["schema"],
        "outcome_report": outcome,
        "effect_refs": effect_refs,
        "authorization": {
            "path": authorization_path,
            "sha256": gate["authorization"]["sha256"],
        },
        "measurement": {
            "path": measurement_path,
            "sha256": gate["measurement"]["sha256"],
        },
        "native_session": session["id"],
        "native_messages": [records[position] for position in positions],
        "native_sha256": native_digest,
        "subsequent_user_messages": [
            row
            for row in records[positions[1] + 1 :]
            if row.get("type") == "response_item"
            and row.get("payload", {}).get("role") == "user"
        ],
        "command": authorized_command,
    }
    machine.stop(
        round_close._phase_contract().StopReason.OPERATOR_GATE,
        triggering_evidence=(
            f"{outcome}: {', '.join(effect_refs)}; exactly one measurement authorized by {authorization_path} "
            f"was started in {measurement_path}; another execution requires a new operator decision."
        ),
        next_action="Obtain explicit operator authorization before another execution of: "
        + authorized_command,
    )
    return proof


def _subject(metadata: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
    """Replay committed history, then derive success or an evidenced operator stop."""
    spec = metadata["terminal_owner"]
    if spec.get("schema") != ROLE:
        raise ValueError("terminal owner: unsupported role")
    if "stop" in spec:
        raise ValueError("terminal owner: a context stop is not operator gate evidence")
    root = Path(spec["root"]).resolve()
    amendments = spec.get("budget_amendments", [])
    if not isinstance(amendments, list) or not all(
        isinstance(path, str) and path for path in amendments
    ):
        raise ValueError(
            "terminal owner: budget_amendments must be a list of non-empty strings"
        )
    machine, summary = round_close.resume_machine(
        root=root,
        guide=spec["guide"],
        verification=spec["verification"],
        ledger=root / spec["ledger"],
        outcomes=spec.get("outcomes", ()),
        outcome_accounting=spec.get("outcome_accounting"),
        budget_amendments=amendments,
    )
    contract = round_close._phase_contract()
    outcomes = spec.get("outcomes", ())
    outcomes_replayed = summary.get("replayed_outcomes", ()) == outcomes
    if machine.phase is contract.Phase.BLOCKED:
        if spec.get("operator_gate") is not None:
            raise ValueError(
                f"terminal owner: a {machine.terminal_reason} stop cannot consume "
                "operator gate evidence"
            )
        if outcomes and not outcomes_replayed:
            raise ValueError(
                f"terminal owner: a {machine.terminal_reason} stop cannot consume closing outcomes"
            )
    elif spec.get("operator_gate") is not None:
        summary["operator_gate_evidence"] = _operator_gate(root, machine, summary, spec)
    elif summary["spent_rounds"] >= summary["round_bound"] and (
        summary["dirty"] or machine.pointers.target_open_refs
    ):
        if outcomes and not outcomes_replayed:
            raise ValueError("terminal owner: BOUND cannot consume closing outcomes")
        machine.stop(
            contract.StopReason.BOUND,
            triggering_evidence=f"{spec['ledger']}: {summary['spent_rounds']}/{summary['round_bound']} spent",
            next_action="Operator-approved continuation required; no implementation attempt admitted.",
        )
    else:
        if machine.phase is contract.Phase.VERIFY_CLEAN:
            machine.enter_outcome()
        machine.declare_success()
    return machine, summary


def _source_paths(
    root: Path, machine: Any, summary: dict[str, Any], spec: dict[str, Any]
) -> list[str]:
    """Every bound original: reports, Goal, ledger and each guide of a replan chain."""
    guides = {segment["guide"] for segment in summary["guide_chain"]}
    gate = summary.get("operator_gate_evidence")
    decision_paths = (
        {gate["decision_register"]["path"]}
        if gate is not None and gate.get("schema") == "committed-operator-decision-v1"
        else set()
    )
    return sorted(
        {
            round_close.artifact_file(root, path).relative_to(root).as_posix()
            for path in machine.terminal_report_inventory
            | guides
            | set(summary.get("outcome_evidence_paths", ()))
            | decision_paths
            | set(summary.get("closed_after_stop", {}).values())
            | set(summary.get("budget_amendments", ()))
            | {
                machine.terminal_package_context.goal_doc,
                machine.pointers.current_guide,
                spec["ledger"],
            }
        }
    )


def validate_context(metadata: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
    """Called at the protected transport boundary before log or socket access."""
    machine, summary = _subject(metadata)
    spec, request = metadata["terminal_owner"], metadata["protected_dispatch"]
    root = Path(spec["root"]).resolve()
    if (
        request["source_paths"] != _source_paths(root, machine, summary, spec)
        or Path(request["root"]).resolve() != root
    ):
        raise ValueError(
            "terminal owner: protected source inventory differs from replay"
        )
    on_demand = (
        request.get("schema") == context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA
    )
    if request["instruction"] != instruction(
        machine,
        summary.get("operator_gate_evidence"),
        summary.get("outcome_accounting"),
        on_demand=on_demand,
        closed_after_stop=summary.get("closed_after_stop"),
    ):
        raise ValueError(
            "terminal owner: instruction differs from the driver-owned task"
        )
    if request["expected_base"] != spec["expected_base"]:
        raise ValueError("terminal owner: admission HEAD differs from dispatch")
    claude = _runtime_family(metadata) == "claude"
    if claude and (
        request["envelope"].get("read_only_bootstrap") != _bootstrap_commands(request)
        or request["envelope"].get("bootstrap_guidance")
        != (ON_DEMAND_BOOTSTRAP_GUIDANCE if on_demand else BOOTSTRAP_GUIDANCE)
    ):
        raise ValueError(
            "terminal owner: Claude bootstrap capabilities differ from dispatch"
        )
    if claude and (_read_source_grant(request) is not None) != on_demand:
        raise ValueError(
            "terminal owner: read-source grant differs from the dispatch schema"
        )
    round_evidence.admit_capability(
        metadata.get("execution_runtime"),
        "verification",
        orchestrator_runtime=metadata.get("orchestrator_runtime"),
    )
    if not metadata.get("orchestrator_runtime"):
        raise ValueError("terminal owner: actual orchestrator runtime is required")
    if request["envelope"].get("operator_gate_evidence") != summary.get(
        "operator_gate_evidence"
    ):
        raise ValueError(
            "terminal owner: dispatch differs from the operator gate evidence"
        )
    accounting = summary.get("outcome_accounting")
    expected_accounting = accounting if accounting and accounting["rows"] else None
    if request["envelope"].get("outcome_accounting") != expected_accounting:
        raise ValueError(
            "terminal owner: dispatch differs from cumulative outcome accounting"
        )
    recovery = metadata.get("terminal_recovery")
    if request["envelope"].get("terminal_recovery") != recovery:
        raise ValueError(
            "terminal recovery: dispatch does not bind the reserved recovery"
        )
    if recovery is not None:
        from tools.terminal_recovery import validate_replacement

        validate_replacement(Path(recovery["replacement_context"]), metadata)
    return machine, summary


def _recover_native(context: Path, metadata: dict[str, Any]) -> None:
    """Recover a timed-out transport's exact completed thread; never launch again."""
    from tools.codex_thread import bind_verifier_native

    from tools.terminal_recovery import require_completed

    record = Path(metadata["record"])
    if record.exists():
        return
    status = require_completed(context, metadata)
    bind_verifier_native(
        context,
        {
            "threadId": status["owner"],
            "path": status["path"],
            "status": "completed",
            "children": [],
        },
    )


def _native_result(
    record: Path,
) -> tuple[dict[str, Any], dict[str, Any], object]:
    """The native return, its result and the instant its task completed."""
    from tools import codex_native

    native = dict(ADAPTERS["codex"].read_verifier(record))
    wrapper = json.loads(record.read_text())
    if (
        wrapper.get("status") != "completed"
        or wrapper.get("threadId") != native["no_history_run_id"]
        or wrapper.get("children")
    ):
        raise ValueError(
            "terminal owner: requires one completed fresh owner without delegated verdicts"
        )
    rollout = codex_native.read_rollout_bytes(Path(wrapper["path"])).decode()
    rows = [json.loads(line) for line in rollout.splitlines() if line.strip()]
    terminal_rows = [
        row
        for row in rows
        if row.get("type") == "event_msg"
        and row.get("payload", {}).get("type") in {"task_complete", "turn_aborted"}
    ]
    completions = [row["payload"] for row in terminal_rows]
    starts = [
        row
        for row in rows
        if row.get("type") == "event_msg"
        and row.get("payload", {}).get("type") == "task_started"
    ]
    if len(completions) > 1 or len(starts) > 1:
        raise ValueError(
            "terminal owner: continued history cannot replace a fresh independent return"
        )
    if not completions or completions[-1].get("type") != "task_complete":
        raise ValueError("terminal owner: no native terminal completion")
    last = completions[-1].get("last_agent_message")
    if not isinstance(last, str):
        raise ValueError("terminal owner: native completion has no returned result")
    return native, _returned_result(last), terminal_rows[-1].get("timestamp")


def _returned_result(text: str) -> dict[str, Any]:
    tokens = markdown_it.MarkdownIt().parse(text)  # one ```json fence, nothing else
    if len(tokens) == 1 and tokens[0].type == "fence" and tokens[0].info == "json":
        text = tokens[0].content
    try:
        result = json.loads(text)
    except json.JSONDecodeError as error:
        # Preserve the owner's actual refusal as quoted data, never a driver
        # marker or an unhelpful JSON decoder exception.
        reason = json.dumps(
            text.strip()[:4000] or "empty native return", ensure_ascii=False
        )
        raise ValueError(
            "terminal owner: independent owner refused or returned non-JSON: " + reason
        ) from error
    return _validated_result(result)


def _validated_result(result: Any) -> dict[str, Any]:
    if (
        not isinstance(result, dict)
        or set(result) - {"operator_gate"}
        != {
            "schema",
            "state",
            "business_criteria",
            "global_gates",
            "costs",
            "assessment",
        }
        or result["schema"] != RESULT
    ):
        raise ValueError("terminal owner: malformed independent result")
    if not isinstance(result["assessment"], str) or not result["assessment"].strip():
        raise ValueError(
            "terminal owner: independent assessment must be a non-empty string; "
            f"received {type(result['assessment']).__name__}"
        )
    return result


def _rows(value: Any, identities: tuple[str, ...]) -> tuple[dict[str, Any], ...]:
    if not isinstance(value, list) or len(value) != len(identities):
        raise ValueError("terminal owner: incomplete result inventory")
    for identity, row in zip(identities, value, strict=True):
        if (
            not isinstance(row, dict)
            or set(row) != {"id", "passed", "evidence"}
            or row["id"] != identity
            or type(row["passed"]) is not bool
            or not isinstance(row["evidence"], str)
            or not row["evidence"].strip()
        ):
            raise ValueError("terminal owner: malformed result row")
    return tuple(value)


def instruction(
    machine: Any,
    gate: dict[str, Any] | None = None,
    accounting: dict[str, Any] | None = None,
    on_demand: bool = False,
    closed_after_stop: Mapping[str, str] | None = None,
) -> str:
    return (
        "Act as the independent final review-cycle terminal owner. Perform this assessment yourself; "
        "do not spawn, delegate to, or consult child agents. "
        + (
            "Read the bound originals you need through the recorded read_source_command, "
            "selecting sections or refs where they suffice and the whole original when "
            "context is uncertain; "
            if on_demand
            else "Read all bound originals; "
        )
        + "check the phase snapshot, report provenance, every business criterion, global gates, "
        "remaining target refs and costs. No product edits, report edits, new attempt, approvals, "
        "or lifecycle closure. BOUND is blocked, never product success. Return only JSON with "
        f"schema={RESULT!r}, state={machine.phase.value!r}, assessment as one non-empty STRING "
        "containing reasoned evidence and limitations (never an object or array), "
        "business_criteria and global_gates arrays of {id: string, passed: boolean, "
        "evidence: non-empty string with exact report/reading}. "
        "Use these exact ordered identities: "
        + json.dumps(
            {
                "business_criteria": machine.terminal_package_context.business_criterion_ids,
                "global_gates": round_close._phase_contract().TERMINAL_GLOBAL_GATE_NAMES,
            }
        )
        + ". costs must be an object with exactly four keys: tokens, money, wall clock, coordination. "
        "Each cost value must be a non-empty STRING combining the value and its evidence, "
        "never a nested object; unavailable telemetry stays unavailable. "
        "If the reconstructed terminal state is unsound, return an explanatory refusal instead of a result. "
        "Never author an attestation marker or Goal handoff. Derived phase snapshot follows:\n"
        + (
            "For the consumed measurement gate, read both exact committed JSON originals named below in full. "
            "Compare their SHA256s; independently adjudicate that the native question and affirmative reply "
            "authorize this exact source/command only once and that the recorded start consumed it. "
            "A wording match or driver proof alone is not semantic permission evidence; refuse unrelated "
            "or ambiguous scope or any evidence of later extension. Read every subsequent_user_messages item; "
            "the driver does not decide their semantic scope. Return an additional operator_gate object with "
            "exactly authorization_is_single_use=true, execution_consumed_authorization=true, "
            "later_input_extends_authorization=false, evidence_sha256="
            + repr(_digest(round_close.canonical_json(gate)))
            + ", and reason as a nonempty string justifying these conclusions against the native messages. "
            "Do not run the command. " + round_close.canonical_json(gate) + "\n"
            if gate is not None
            and gate.get("schema") == "consumed-measurement-authorization-v1"
            else ""
        )
        + (
            "For the committed operator transfer decision, read the complete bound decision register and "
            "compare its exact row with the row bytes and SHA256 in the protected evidence. Independently "
            "confirm that it is answered, transfers exactly every replayed dirty card and every open target "
            "ref, names one destination, and requires this cycle to stop as a material decision. This is "
            "BLOCKED, never SUCCESS, and grants no permission to resume work. Return an additional operator_gate "
            "object with exactly dirty_cards_match=true, target_open_refs_match=true, "
            "destination_is_explicit=true, material_decision_blocks=true, evidence_sha256="
            + repr(_digest(round_close.canonical_json(gate)))
            + ", and a nonempty reason. Do not act on the decision. "
            + round_close.canonical_json(gate)
            + "\n"
            if gate is not None
            and gate.get("schema") == "committed-operator-decision-v1"
            else ""
        )
        + (
            "Cumulative emitted-effect accounting follows independently of the last transition's "
            "entering_ref_accounting. Check each exact EFF subject and both cycle counts against every "
            "bound per-field provenance original and its stated reasoning. Byte/digest agreement "
            "proves identity, not that the stated subject or counts follow from those originals. "
            "Refuse unsupported or contradictory accounting.\n"
            + round_close.canonical_json(accounting)
            if accounting and accounting["rows"]
            else ""
        )
        + (
            "Each held target ref below was closed after the stop by the bound committed "
            "decision report it names. The snapshot is the state at the stop and stays the "
            "terminal truth, so the ref still appears in its target sets; no observation may "
            "follow a stop. Read the decision, and treat the ref as closed by it, not as open "
            "work that needs another observation.\n"
            + round_close.canonical_json(dict(closed_after_stop))
            if closed_after_stop
            else ""
        )
        + str(machine.pointers.render())
        + (
            "\n" + str(machine.blocked_handover.render())
            if machine.blocked_handover
            else ""
        )
    )


def _resolved_pair(metadata: dict[str, Any], machine: Any) -> tuple[str, str]:
    """Resolve a new launch at today's judgment floor."""
    from tools import agy_models

    profile = machine.terminal_package_context.start_profile
    tier = "standard" if profile == "promoted" else "high"
    runtime = round_evidence.registered_runtime(metadata["execution_runtime"])
    floor_runtime = _floor_runtime(metadata)
    contract = RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")
    tier, profile = resolve_judgment_route(
        floor_runtime, tier, profile, contract=contract
    )
    if floor_runtime == "antigravity":
        pairs = judgment_pairs_at_or_above(
            floor_runtime,
            (tier, profile),
            contract,
            catalogue=agy_models.listing_text(Path(metadata["catalogue"])),
        )
        if not pairs:
            raise ValueError(
                "terminal owner: no Antigravity judgment owner at the floor "
                f"{tier}/{profile} in the recorded `agy models` listing"
            )
        return pairs[0]
    if runtime.runtime_family == "codex":
        return resolve_codex_pair(
            tier,
            profile,
            json.loads(Path(metadata["catalogue"]).read_text()),
            contract=contract,
        )
    rungs = advisory_claude_column(contract).get(tier, ())
    index = 1 if profile == "promoted" else 0
    if len(rungs) <= index or not rungs[index]:
        raise ValueError("terminal owner: unreadable Claude advisory floor")
    arm = rungs[index][0]
    if arm is None or arm.effort is None:
        raise ValueError("terminal owner: unreadable Claude advisory floor")
    probes = metadata.get("claude_probes")
    evidence = claude_models.capture(
        probes=Path(probes) if isinstance(probes, str) and probes else None,
        now=time.time() * 1000,
    )
    model, _ = claude_models.resolve(arm.model, arm.effort, evidence)
    effort = arm.effort  # resolution selects the family's release, never the effort
    issued_at = time.time() * 1000
    claude_models.require_pair(model, effort, evidence, at=issued_at)
    metadata["model_evidence"] = evidence
    metadata["model_evidence_issued_at"] = issued_at
    metadata["model_evidence_required"] = True
    return model, effort


def _require_claude_model_evidence(
    metadata: dict[str, Any],
    envelope: dict[str, Any],
    call: Mapping[str, Any] | None = None,
) -> None:
    """Bind and recheck a new Claude launch; contexts predating this evidence remain readable."""
    required = (
        metadata.get("model_evidence_required") is True
        or envelope.get("model_evidence_required") is True
        or (call is not None and call.get("model_evidence_required") is True)
        or "model_evidence" in metadata
        or "model_evidence" in envelope
        or (call is not None and "model_evidence" in call)
    )
    if not required:
        return
    evidence = metadata.get("model_evidence")
    issued_at = metadata.get("model_evidence_issued_at")
    if (
        not isinstance(evidence, dict)
        or not isinstance(issued_at, (int, float))
        or isinstance(issued_at, bool)
        or envelope.get("model_evidence") != evidence
        or envelope.get("model_evidence_issued_at") != issued_at
        or envelope.get("model_evidence_required") is not True
        or (
            call is not None
            and (
                call.get("model_evidence") != evidence
                or call.get("model_evidence_issued_at") != issued_at
                or call.get("model_evidence_required") is not True
            )
        )
    ):
        raise claude_models.ModelRefusal(
            "CLAUDE_MODEL_EVIDENCE_REQUIRED: retained terminal launch evidence is missing or differs"
        )
    envelope_model, envelope_effort = envelope.get("model"), envelope.get("effort")
    if not isinstance(envelope_model, str) or not isinstance(envelope_effort, str):
        raise claude_models.ModelRefusal(
            "CLAUDE_MODEL_EVIDENCE_REQUIRED: retained terminal model pair is unreadable"
        )
    claude_models.require_pair(envelope_model, envelope_effort, evidence, at=issued_at)


def _floor_runtime(metadata: dict[str, Any]) -> str:
    """The judgment ladder's name for a retained owner's execution runtime."""
    family = round_evidence.registered_runtime(
        metadata["execution_runtime"]
    ).runtime_family
    ladders = {"claude": "claude-code", "codex": "codex", "antigravity": "antigravity"}
    if family not in ladders:
        raise ValueError(f"terminal owner: runtime family {family!r} has no ladder")
    return ladders[family]


#: Floor pairs of an owner record written before it carried `launch_floor_pairs`:
#: the runtime contract of its guide base, the intervening Opus `high` floor and the
#: contract this table was frozen from, as the earlier replay read them from Git.
#: A Claude pair is a family minimum and needs no catalogue; a Codex rung is judged
#: against the launch's live catalogue, so it is frozen as the arms those contracts
#: named (a `None` effort is the release's strongest accepted effort).
_LEGACY_CLAUDE_FLOOR_PAIRS: dict[str, tuple[tuple[str, str], ...]] = {
    "default": (
        ("claude-fable-5-2", "medium"),
        ("claude-fable-5-2", "high"),
        ("claude-opus-5-5", "max"),
        ("claude-fable-5-1", "xhigh"),
        ("claude-fable-5-1", "high"),
        ("claude-opus-5-5", "high"),
    ),
    "promoted": (
        ("claude-fable-5-2", "low"),
        ("claude-fable-5-2", "medium"),
        ("claude-fable-5-2", "high"),
        ("claude-opus-5-5", "xhigh"),
        ("claude-opus-5-5", "max"),
        ("claude-fable-5-1", "xhigh"),
        ("claude-fable-5-1", "high"),
        ("claude-opus-5-5", "high"),
    ),
}
_LEGACY_CODEX_FLOOR_ROUTES: tuple[dict[str, tuple[CodexArm, ...]], ...] = (
    {
        "high": (("gpt-6.3-astra", "high"), ("gpt-6.3-astra", "xhigh")),
        "standard": (("gpt-6.2-sol", "low"), ("gpt-6.2-sol", "medium")),
        "economy": (("gpt-6.1-terra", "low"),),
    },
    {
        "high": (("gpt-6.1-sol", None), ("gpt-6-astra", None)),
        "standard": (("gpt-6-luna", None), ("gpt-6.1-sol", None)),
        "economy": (("gpt-6-luna", None),),
    },
)


def _floor_minimum(machine: Any) -> tuple[str, str]:
    profile = machine.terminal_package_context.start_profile
    return ("standard", profile) if profile == "promoted" else ("high", profile)


def _floor_catalogue(
    metadata: dict[str, Any], runtime: str
) -> Mapping[str, Any] | str | None:
    if runtime == "codex":
        catalogue: Mapping[str, Any] = json.loads(
            Path(metadata["catalogue"]).read_text()
        )
        return catalogue
    if runtime == "antigravity":
        return agy_models.listing_text(Path(metadata["catalogue"]))
    return None


def _current_floor_pairs(
    metadata: dict[str, Any], machine: Any
) -> list[tuple[str, str]]:
    """Every pair today's contract allows at the owner's floor."""
    runtime = _floor_runtime(metadata)
    return judgment_pairs_at_or_above(
        runtime,
        _floor_minimum(machine),
        RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8"),
        catalogue=_floor_catalogue(metadata, runtime),
    )


def _legacy_floor_pairs(
    metadata: dict[str, Any], machine: Any
) -> list[tuple[str, str]]:
    """The frozen retained floors' pairs; the Codex arms resolve against the launch catalogue."""
    runtime = _floor_runtime(metadata)
    if runtime == "claude-code":
        return list(
            _LEGACY_CLAUDE_FLOOR_PAIRS[machine.terminal_package_context.start_profile]
        )
    catalogue = _floor_catalogue(metadata, runtime)
    return [
        pair
        for routes in _LEGACY_CODEX_FLOOR_ROUTES
        for pair in judgment_pairs_at_or_above(
            runtime, _floor_minimum(machine), "", catalogue=catalogue, routes=routes
        )
    ]


def _resolved_floor_pairs(
    metadata: dict[str, Any], machine: Any
) -> list[tuple[str, str]]:
    """Today's contract plus the frozen retained floors, for a launch to record.

    An unreadable catalogue propagates under its own name.
    """
    current = _current_floor_pairs(metadata, machine)
    if _floor_runtime(metadata) == "antigravity":
        # The retained floors predate the `antigravity` row: today's floor.
        return current
    return list(dict.fromkeys(current + _legacy_floor_pairs(metadata, machine)))


def _launch_floor_pairs(
    metadata: dict[str, Any], machine: Any
) -> list[tuple[str, str]]:
    """Every pair this retained owner's launch floor allows.

    A record written since `launch_floor_pairs` exists is read from those pairs
    alone; one that is present but malformed refuses by name and never falls back.
    An older record resolves as a launch would.
    """
    if "launch_floor_pairs" not in metadata:
        return _resolved_floor_pairs(metadata, machine)
    recorded = metadata["launch_floor_pairs"]
    if (
        not isinstance(recorded, list)
        or not recorded
        or any(
            not isinstance(pair, list)
            or len(pair) != 2
            or not all(isinstance(item, str) and item for item in pair)
            for pair in recorded
        )
    ):
        raise ValueError(
            "terminal owner: recorded launch floor pairs are missing or malformed"
        )
    return [(model, effort) for model, effort in recorded]


def _launched_pair_allowed(
    metadata: dict[str, Any], machine: Any, pair: tuple[str, str]
) -> bool:
    """Read retained owners at their guide-base and current launch floors.

    Membership is admission's own `floor_efforts`: a Claude pair is a family minimum.
    """
    return pair[1] in floor_efforts(
        _floor_runtime(metadata), pair[0], _launch_floor_pairs(metadata, machine)
    )


_RULE_METACHARACTERS = "\n\r*?[]()"
_GIT_ENVIRONMENT = (
    "GIT_CONFIG_NOSYSTEM=1",
    "GIT_ATTR_NOSYSTEM=1",
    "GIT_CONFIG_GLOBAL=/dev/null",
)


def _read_only_git() -> str:
    # The macOS /usr/bin/git shim can try to populate xcrun caches before Git
    # starts. Use the installed toolchain binary directly in the read-only child.
    direct_git = Path("/Library/Developer/CommandLineTools/usr/bin/git")
    return str(direct_git) if direct_git.is_file() else "/usr/bin/git"


def _bootstrap_commands(request: dict[str, Any]) -> dict[str, str]:
    root = Path(request["root"])
    protocol = Path(request["toolkit_root"]) / context_packet.PROTOCOL_PATH
    paths = [protocol, *(root / path for path in request["source_paths"])]
    gate = request["envelope"].get("operator_gate_evidence")
    if (
        gate is not None
        and gate.get("schema") == "consumed-measurement-authorization-v1"
    ):
        paths.extend(
            root / gate[key]["path"] for key in ("authorization", "measurement")
        )
    if any(any(char in str(path) for char in _RULE_METACHARACTERS) for path in paths):
        raise ValueError(
            "terminal owner: bootstrap path contains permission-rule metacharacters"
        )
    git_command = shlex.join(
        [
            "/usr/bin/env",
            *_GIT_ENVIRONMENT,
            _read_only_git(),
            "--no-optional-locks",
            "-c",
            "core.hooksPath=/dev/null",
            "-c",
            "core.fsmonitor=false",
            "-c",
            "core.excludesFile=/dev/null",
            "-c",
            "core.attributesFile=/dev/null",
        ]
    )
    return {
        "sha256": shlex.join(["/usr/bin/shasum", "-a", "256", "--", *map(str, paths)]),
        "head": git_command + " rev-parse HEAD",
        "clean": git_command + " status --porcelain --untracked-files=all",
    }


# A selector is a finding or card ID, or one exact heading line quoted so the shell
# expands nothing; `read_source` recomputes the selection and refuses any other.
_SELECTOR = re.compile(
    r"[A-Za-z0-9_.:-]+"
    r"|'[^'\n\r]*'"
    r'|"[^"$`\\!\n\r]*"'
)


def _read_source_tokens(
    python: str, site: str, git_dir: str, script: str, context: str, binding: str
) -> list[str]:
    return [
        "/usr/bin/env",
        f"PATH={git_dir}",
        f"PYTHONPATH={site}",
        "PYTHONDONTWRITEBYTECODE=1",
        *_GIT_ENVIRONMENT,
        python,
        script,
        "read-source",
        "--context",
        context,
        "--payload-binding",
        binding,
    ]


def _read_source_command(request: dict[str, Any], context: Path) -> str:
    """The one invocation a launch grants its owner for reading bound originals.

    It names this launch's own context and payload binding; the owner appends only
    a bound `--source` and an optional `--selector`.
    """
    command = shlex.join(
        _read_source_tokens(
            # The resolved interpreter: its own tree is the read grant, and a venv
            # link's target outside that tree is unreadable in the sandbox.
            str(Path(round_close._python()).resolve()),
            str(Path(markdown_it.__file__).resolve().parent.parent),
            str(Path(_read_only_git()).parent),
            str(Path(request["toolkit_root"]) / "tools/context_packet.py"),
            str(context.resolve()),
            str(context.with_suffix(".binding.json").resolve()),
        )
    )
    if any(char in command for char in _RULE_METACHARACTERS):
        raise ValueError(
            "terminal owner: read-source path contains permission-rule metacharacters"
        )
    return command


def _read_source_grant(request: dict[str, Any]) -> tuple[str, list[str]] | None:
    """The recorded read-source invocation and the host paths it reads, or None.

    The invocation is re-rendered from its own parts, so an added environment
    variable, a chained command or another script never validates.
    """
    grant = request["envelope"].get("read_source_command")
    if grant is None:
        return None
    try:
        tokens = shlex.split(grant) if isinstance(grant, str) else []
    except ValueError:
        tokens = []
    if len(tokens) == 14:
        python, script, context, binding = tokens[7], tokens[8], tokens[11], tokens[13]
        git_dir = tokens[1].removeprefix("PATH=")
        site = tokens[2].removeprefix("PYTHONPATH=")
        reads = [str(Path(python).parent.parent), site, script, context, binding]
        if (
            all(
                Path(path).is_absolute() and len(Path(path).parts) > 1
                for path in (python, git_dir, *reads)
            )
            and script == str(Path(request["toolkit_root"]) / "tools/context_packet.py")
            and shlex.join(
                _read_source_tokens(python, site, git_dir, script, context, binding)
            )
            == grant
            and not any(char in grant for char in _RULE_METACHARACTERS)
        ):
            return grant, reads
    raise ValueError("terminal owner: malformed read-source grant")


def _read_source_commands(request: dict[str, Any]) -> list[str]:
    """The granted read of each bound original in full, before any selector."""
    grant = _read_source_grant(request)
    if grant is None:
        return []
    return [
        f"{grant[0]} --source {shlex.quote(path)}" for path in request["source_paths"]
    ]


def _bound_read_source(command: Any, request: dict[str, Any]) -> bool:
    """Whether a native Bash command is a granted read, exactly and with no chaining."""
    return isinstance(command, str) and any(
        command == read
        or (
            command.startswith(f"{read} --selector ")
            and _SELECTOR.fullmatch(command.removeprefix(f"{read} --selector "))
            is not None
        )
        for read in _read_source_commands(request)
    )


def _check_claude_runtime_scratch(scratch: Path) -> None:
    # Claude 2.1.280 Wpe() falls back to the shared /tmp/claude-<uid> when
    # this *per-uid* path exceeds 44 bytes, regardless of CLAUDE_CODE_TMPDIR.
    native_tmp = scratch / f"claude-{getattr(os, 'getuid', lambda: 0)()}"
    if len(str(native_tmp).encode("utf-8")) > 44:
        raise ValueError(
            "terminal owner: private runtime scratch is too long; "
            "refusing Claude's shared temporary-directory fallback"
        )


def _new_claude_runtime_scratch() -> Path:
    scratch = Path(tempfile.mkdtemp(prefix="prt-", dir="/tmp")).resolve()
    try:
        _check_claude_runtime_scratch(scratch)
    except ValueError:
        scratch.rmdir()
        raise
    return scratch


def _claude_sandbox_settings(request: dict[str, Any]) -> dict[str, Any]:
    """Keep native shell bookkeeping writable, with source and host data read-only.

    Claude adds cwd, add-dir and device/default temp grants to allowWrite. Explicit
    denies remove the source and shared-temp grants; only this invocation's private
    runtime scratch and standard device I/O remain writable. Read grants deliberately
    exclude shell snapshots and the authentication/configuration directory.
    """
    root = Path(request["root"]).resolve()
    toolkit = Path(request["toolkit_root"]).resolve()
    scratch = Path(request["envelope"]["runtime_scratch"]).resolve()
    home = Path.home().resolve()
    if any(
        scratch.is_relative_to(path) or path.is_relative_to(scratch)
        for path in (root, toolkit, home)
    ):
        raise ValueError("terminal owner: runtime scratch overlaps a protected root")
    administration = [
        str(
            (
                root / round_close.git(root, "terminal/git-scope", "rev-parse", option)
            ).resolve()
        )
        for option in ("--absolute-git-dir", "--git-common-dir")
    ]
    grant = _read_source_grant(request)
    return {
        # --restricted already fences Read/Glob/Grep. The redundant
        # blockReadsOutsideWorkingDirectories flag hangs CLI 2.1.280 startup
        # when combined with this explicit sandbox policy, before empty-input
        # validation. Keep the OS read boundary and write-tool denials instead.
        "permissions": {"deny": ["Edit", "Write", "NotebookEdit"]},
        "sandbox": {
            "enabled": True,
            "failIfUnavailable": True,
            "allowUnsandboxedCommands": False,
            "autoAllowBashIfSandboxed": False,
            "excludedCommands": [],
            "filesystem": {
                "disabled": False,
                "allowWrite": [str(scratch), "/dev/null"],
                "denyWrite": list(
                    dict.fromkeys(
                        [
                            str(root),
                            str(toolkit),
                            str(home),
                            *administration,
                            "/tmp/claude",
                            "/private/tmp/claude",
                        ]
                    )
                ),
                "denyRead": ["/"],
                "allowRead": list(
                    dict.fromkeys(
                        [
                            str(root),
                            str(toolkit / "references"),
                            str(scratch),
                            *administration,
                            "/bin",
                            "/usr/bin",
                            "/usr/lib",
                            "/usr/share",
                            "/System/Library",
                            "/Library/Perl",
                            "/Library/Developer/CommandLineTools",
                            "/dev/null",
                            "/dev/fd",
                            "/dev/zero",
                            "/dev/random",
                            "/dev/urandom",
                            "/dev/dtracehelper",
                            "/dev/stdin",
                            "/dev/stdout",
                            "/dev/stderr",
                            *(grant[1] if grant else []),
                        ]
                    )
                ),
            },
            "network": {
                "allowedDomains": [],
                "deniedDomains": ["*"],
                "strictAllowlist": True,
                "allowAllUnixSockets": False,
                "allowLocalBinding": False,
            },
        },
    }


def _claude_argv(
    binary: str, session: str, model: str, effort: str, request: dict[str, Any]
) -> list[str]:
    commands = _bootstrap_commands(request)
    return [
        binary,
        "--print",
        "--verbose",
        "--output-format",
        "stream-json",
        "--session-id",
        session,
        "--model",
        model,
        "--effort",
        effort,
        "--restricted",
        "--safe-mode",
        "--tools",
        "Read,Glob,Grep,Bash",
        "--add-dir",
        str(Path(request["toolkit_root"]) / "references"),
        "--allowedTools",
        *[f"Bash({command})" for command in commands.values()],
        *[
            f"Bash({read}{selector})"
            for read in _read_source_commands(request)
            for selector in ("", " --selector *")
        ],
        "--settings",
        json.dumps(_claude_sandbox_settings(request), sort_keys=True),
        "--permission-mode",
        "dontAsk",
        "--permission-prompts",
        "none",
        "--strict-mcp-config",
        "--mcp-config",
        '{"mcpServers":{}}',
        "--setting-sources",
        "",
        "--disable-slash-commands",
    ]


def _claude_native_path(root: Path, session: str) -> Path:
    home = Path(os.environ.get("CLAUDE_CONFIG_DIR", str(Path.home() / ".claude")))
    return (
        home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root)) / f"{session}.jsonl"
    )


def _validate_bootstrap(
    rows: list[dict[str, Any]], metadata: dict[str, Any], binding: dict[str, Any]
) -> None:
    """A native tool return, not the owner's assertion, proves each hash check ran."""
    request = metadata["protected_dispatch"]
    commands = _bootstrap_commands(request)
    expected_hashes = {
        str(Path(request["toolkit_root"]) / context_packet.PROTOCOL_PATH): binding[
            "protocol_sha256"
        ],
        **{
            str(Path(request["root"]) / source["path"]): source["sha256"]
            for source in binding["source_tuple"]
        },
    }
    uses = {}
    for row in rows:
        if row.get("type") != "assistant":
            continue
        for block in row["message"]["content"]:
            if block.get("type") != "tool_use" or block.get("name") != "Bash":
                continue
            arguments = block.get("input", {})
            command = arguments.get("command")
            bootstrap = command in commands.values()
            if (
                not (bootstrap or _bound_read_source(command, request))
                or arguments.get("dangerouslyDisableSandbox")
                or arguments.get("run_in_background")
            ):
                raise ValueError(
                    "terminal owner: native Bash exceeded the read-only bootstrap grant"
                )
            if bootstrap:
                uses[block["id"]] = command
    completed = set()
    for row in rows:
        if row.get("type") != "user" or not isinstance(
            row.get("message", {}).get("content"), list
        ):
            continue
        for block in row["message"]["content"]:
            command = uses.get(block.get("tool_use_id"))
            if (
                block.get("type") != "tool_result"
                or command is None
                or block.get("is_error")
            ):
                continue
            result = row.get("toolUseResult", row.get("tool_use_result", {}))
            if (
                not isinstance(result, dict)
                or result.get("interrupted")
                or result.get("stderr")
            ):
                continue
            stdout = result.get("stdout")
            if not isinstance(stdout, str):
                continue
            if command == commands["sha256"]:
                hashes = {}
                for line in stdout.strip().splitlines():
                    match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
                    if match is None or match[2] in hashes:
                        raise ValueError(
                            "terminal owner: malformed native bootstrap hashes"
                        )
                    hashes[match[2]] = match[1]
                if hashes != expected_hashes:
                    raise ValueError(
                        "terminal owner: native bootstrap hashes differ from bound originals"
                    )
            elif (
                command == commands["head"]
                and stdout.strip() != request["expected_base"]
            ):
                raise ValueError(
                    "terminal owner: native bootstrap HEAD differs from admission"
                )
            elif command == commands["clean"] and stdout.strip():
                raise ValueError("terminal owner: native bootstrap checkout is dirty")
            completed.add(command)
    if completed != set(commands.values()):
        raise ValueError(
            "terminal owner: native return lacks successful protocol/source hash, HEAD or clean bootstrap checks"
        )


def _launch_claude(
    context: Path,
    metadata: dict[str, Any],
    payload: bytes,
    binding: dict[str, Any],
    timeout: float,
) -> None:
    """One fresh native CLI session, retained after a caller wait timeout."""
    require_protected_launch_context(
        context,
        metadata["orchestrator_runtime"],
        execution_runtime=metadata["execution_runtime"],
    )
    context_packet.validate_protected_payload(
        metadata["protected_dispatch"], payload, binding
    )
    binary = shutil.which("claude")
    if binary is None:
        raise ValueError("terminal owner: Claude Code runtime is unavailable")
    # Every claude child starts without the session's effort overrides.
    environment = dict(os.environ)
    environment.pop("CLAUDECODE", None)
    environment.pop("CLAUDE_CODE_EFFORT_LEVEL", None)
    environment.pop("CLAUDE_EFFORT", None)
    version = subprocess.run(
        [binary, "--version"],
        capture_output=True,
        text=True,
        check=True,
        timeout=CLAUDE_START_BOUND_SECONDS,
        env=environment,
    ).stdout.strip()
    root = Path(metadata["terminal_owner"]["root"]).resolve()
    session = str(uuid.uuid4())
    native = _claude_native_path(root, session)
    if native.exists():
        raise ValueError("terminal owner: fresh Claude session already exists")
    envelope = metadata["protected_dispatch"]["envelope"]
    _require_claude_model_evidence(metadata, envelope)
    argv = _claude_argv(
        str(Path(binary).absolute()),
        session,
        envelope["model"],
        envelope["effort"],
        metadata["protected_dispatch"],
    )
    call = {
        "runtime": metadata["execution_runtime"],
        "orchestrator_runtime": metadata["orchestrator_runtime"],
        "execution_runtime": metadata["execution_runtime"],
        "provenance": "verification",
        "record": metadata["record"],
        "arguments": {"model": envelope["model"], "effort": envelope["effort"]},
        **(
            {
                "model_evidence": metadata["model_evidence"],
                "model_evidence_issued_at": metadata["model_evidence_issued_at"],
                "model_evidence_required": True,
            }
            if metadata.get("model_evidence_required") is True
            else {}
        ),
        "launcher": {
            "route": "claude-print",
            "binary": argv[0],
            "version": version,
            "argv": argv,
            "session_id": session,
            "native_path": str(native),
        },
        "dispatch_payload_binding": binding,
    }
    round_evidence.launch_pair(call)
    round_close._write_exclusive(
        Path(metadata["calls"]),
        round_close.canonical_json([call]),
        step="terminal/calls",
    )
    # stdin is a retained file, stdout/stderr are retained files, and the child
    # has its own process session: an expired wait never kills/relaunches it.
    environment["CLAUDE_CODE_SHELL"] = "/bin/bash"
    environment["CLAUDE_CODE_TMPDIR"] = envelope["runtime_scratch"]
    environment["TMPDIR"] = envelope["runtime_scratch"]
    with (
        context.with_suffix(".prompt.txt").open("rb") as prompt,
        context.with_suffix(".log.jsonl").open("xb") as log,
        context.with_suffix(".stderr.txt").open("xb") as errors,
    ):
        child = subprocess.Popen(
            argv,
            cwd=root,
            stdin=prompt,
            stdout=log,
            stderr=errors,
            env=environment,
            start_new_session=True,
        )
        try:
            status = child.wait(timeout=timeout)
        except subprocess.TimeoutExpired as error:
            threading.Thread(target=child.wait, daemon=True).start()
            raise ValueError(
                "terminal owner: Claude wait timed out; use terminal --collect with "
                "the same context to receive this session; no owner was relaunched"
            ) from error
    if status:
        raise ValueError(
            f"terminal owner: Claude runtime exited {status}; native result unconfirmed; "
            f"inspect {context.with_suffix('.stderr.txt')} and {context.with_suffix('.log.jsonl')}"
        )


def _claude_native_result(
    context: Path, metadata: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any], object]:
    calls = round_evidence.read_calls(Path(metadata["calls"]))
    if len(calls) != 1:
        raise ValueError("terminal owner: Claude requires one recorded native launch")
    call = calls[0]
    root = Path(metadata["terminal_owner"]["root"]).resolve()
    launcher = call.get("launcher", {})
    session = launcher.get("session_id")
    native_path = Path(launcher.get("native_path", ""))
    argv = launcher.get("argv", [])
    model, effort = round_evidence.launch_pair(call)
    _require_claude_model_evidence(
        metadata, metadata["protected_dispatch"]["envelope"], call
    )
    if (
        launcher.get("route") != "claude-print"
        or not isinstance(launcher.get("binary"), str)
        or not Path(launcher["binary"]).is_absolute()
        or Path(launcher["binary"]).name != "claude"
        or not launcher.get("version")
        or call.get("runtime") != metadata["execution_runtime"]
        or call.get("orchestrator_runtime") != metadata["orchestrator_runtime"]
        or call.get("execution_runtime") != metadata["execution_runtime"]
        or call.get("provenance") != "verification"
        or (model, effort)
        != (
            metadata["protected_dispatch"]["envelope"].get("model"),
            metadata["protected_dispatch"]["envelope"].get("effort"),
        )
        or Path(call.get("record", "")).resolve() != Path(metadata["record"]).resolve()
        or not session
        or native_path != _claude_native_path(root, session)
        or native_path.is_symlink()
        or argv
        != _claude_argv(
            launcher.get("binary"),
            session,
            model,
            effort,
            metadata["protected_dispatch"],
        )
    ):
        raise ValueError("terminal owner: altered Claude native launch coordinates")
    if _digest(context.with_suffix(".prompt.txt").read_text()) != call[
        "dispatch_payload_binding"
    ].get("payload_sha256"):
        raise ValueError(
            "terminal owner: retained Claude payload differs from native launch"
        )
    # A still-written final JSONL line is unavailable, never a success or a
    # reason to start another owner. The next collect can read the same file.
    try:
        stream = [
            json.loads(line)
            for line in context.with_suffix(".log.jsonl").read_text().splitlines()
            if line.strip()
        ]
        results = [row for row in stream if row.get("type") == "result"]
        if len(results) != 1 or results[0].get("session_id") != session:
            raise ValueError(
                "terminal owner: exact Claude session has not returned once"
            )
        returned = results[0]
        if returned.get("is_error") or returned.get("subtype") != "success":
            raise ValueError(
                "terminal owner: Claude runtime did not return a successful native completion"
            )
        data = native_path.read_bytes()
        rows = [json.loads(line) for line in data.decode().splitlines() if line.strip()]
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(
            "terminal owner: Claude native completion is not yet readable"
        ) from error
    prompts = []
    for row in rows:
        if row.get("type") != "user":
            continue
        content = row.get("message", {}).get("content")
        text = (
            content
            if isinstance(content, str)
            else "".join(
                block.get("text", "")
                for block in content or []
                if isinstance(block, dict) and block.get("type") == "text"
            )
        )
        if text:
            prompts.append((row, text))
    assistants = [row for row in rows if row.get("type") == "assistant"]
    if (
        len(prompts) != 1
        or not assistants
        or prompts[0][1].strip()
        != context.with_suffix(".prompt.txt").read_text().strip()
        or any(
            row.get("sessionId") != session
            or row.get("agentId")
            or Path(row.get("cwd", "")).resolve() != root
            for row in [prompt[0] for prompt in prompts] + assistants
        )
        or any(
            block.get("type") == "tool_use"
            and block.get("name") not in {"Read", "Glob", "Grep", "Bash"}
            for row in assistants
            for block in row["message"]["content"]
        )
        or assistants[-1]["message"].get("stop_reason") == "tool_use"
    ):
        raise ValueError(
            "terminal owner: continued, delegated or substituted Claude native return"
        )
    text = "".join(
        block["text"]
        for block in assistants[-1]["message"]["content"]
        if block.get("type") == "text"
    )
    if text != returned.get("result"):
        raise ValueError("terminal owner: Claude result differs from native transcript")
    native = dict(ADAPTERS[metadata["execution_runtime"]].read_verifier(native_path))
    if native["no_history_run_id"] != session or any(
        row["message"].get("model") != native["accepted_model"]
        or row.get("effort") != native["accepted_effort"]
        for row in assistants
    ):
        raise ValueError("terminal owner: Claude native identity differs from launch")
    record = Path(metadata["record"])
    if record.exists():
        if record.read_bytes() != data:
            raise ValueError(
                "terminal owner: Claude native evidence changed after collection"
            )
    else:
        with record.open("xb") as destination:
            destination.write(data)
    result = _returned_result(text)
    _validate_bootstrap(rows, metadata, call["dispatch_payload_binding"])
    # The row whose text is the returned result carries the completion instant.
    return native, result, assistants[-1].get("timestamp")


def require_external_terminal_outputs(context: Path, metadata: dict[str, Any]) -> None:
    """Check every host-written launch path before creating even a catalogue."""
    from tools.protected_workspace import assert_external_paths

    paths = {
        "context": context,
        "calls": Path(metadata["calls"]),
        "native": Path(metadata["record"]),
        **{
            suffix: context.with_suffix(suffix)
            for suffix in (
                ".catalogue.json",
                ".prompt.txt",
                ".binding.json",
                ".log.jsonl",
                ".stderr.txt",
                ".agy-plan.json",
            )
        },
    }
    assert_external_paths(Path(metadata["terminal_owner"]["root"]), paths)
    if any(path.is_symlink() for path in paths.values()):
        raise ValueError("PROTECTED_OUTPUT_SCOPE: terminal symlink output refused")
    if len({path.resolve() for path in paths.values()}) != len(paths):
        raise ValueError(
            "PROTECTED_OUTPUT_SCOPE: terminal output paths must be distinct"
        )


def _terminal_output(
    metadata: dict[str, Any], machine: Any, *, fresh: bool
) -> tuple[str, Path]:
    """Validate the known publication destination before paying for its owner."""
    spec = metadata["terminal_owner"]
    root, contract = Path(spec["root"]).resolve(), round_close._phase_contract()
    output = round_close.canonical_ref(spec["output"])
    output_path = root / spec["output"]
    contract.TerminalArtifactDigest(path=output, sha256="0" * 64)
    contract.validate_terminal_ledger_path(machine.terminal_package_context, output)
    output_path.resolve().relative_to(root)
    if (
        output_path.is_symlink()
        or not output_path.parent.is_dir()
        or output_path.parent.resolve() != output_path.parent
    ):
        raise ValueError("terminal owner: output must be a new local ledger")
    if fresh and output_path.exists():
        raise ValueError("terminal owner: output already exists before launch")
    return output, output_path


def launch(
    context: Path, *, socket: str | None = None, timeout: float = 3600
) -> dict[str, Any]:
    """Launch a fresh protected owner through its same-family native transport."""
    try:
        return _launch(context, socket=socket, timeout=timeout)
    except BaseException:
        # A refusal leaves no gap collection behind unless the context it wrote
        # already binds them for collect and recovery.
        try:
            bound = json.loads(context.read_text())["terminal_owner"]
            keep = bool(bound.get("gap_collections"))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            keep = False
        if not keep:
            shutil.rmtree(
                context.with_name(f"{context.stem}.gap-collections"),
                ignore_errors=True,
            )
        raise


def _launch(
    context: Path, *, socket: str | None = None, timeout: float = 3600
) -> dict[str, Any]:
    from tools.terminal_recovery import validate_replacement

    metadata = json.loads(context.read_text())
    recovery = validate_replacement(context, metadata)
    spec = metadata["terminal_owner"]
    root = Path(spec["root"]).resolve()
    require_external_terminal_outputs(context, metadata)
    if Path(metadata["calls"]).exists() or context.with_suffix(".prompt.txt").exists():
        raise ValueError(
            "terminal owner: context already launched; use terminal --collect"
        )
    if round_close.git(root, "terminal/clean", "status", "--porcelain"):
        raise ValueError("terminal owner: source tree must be clean before launch")
    machine, summary = _subject(metadata)
    _terminal_output(metadata, machine, fresh=True)
    head = round_close.git(root, "terminal/head", "rev-parse", "HEAD")
    if spec["expected_base"] != head:
        raise ValueError("terminal owner: expected base is stale")
    # Unbound gaps (a killed launch's, or a 16.12.38 refusal's) are derived
    # again from Git, never reused.
    gap_dir = context.with_name(f"{context.stem}.gap-collections")
    if not spec.get("gap_collections"):
        shutil.rmtree(gap_dir, ignore_errors=True)
    collected = [json.loads(Path(path).read_text()) for path in spec["collected"]]
    try:
        round_evidence.admitted_probe(root, collected, head)
    except ValueError:
        # launch-outcome's deriver fills each lifecycle-only (or landed) range
        # between and after the given collections, and names any other range.
        from tools import wave_driver

        given = [str(Path(path)) for path in spec["collected"]]
        headed = [  # as before, a collection with no integration receipt is skipped
            Path(path)
            for path in given
            if wave_driver._collection_reached_head(root, (Path(path),)) is not None
        ]
        gaps = [
            str(path)
            # No guide: a cycle's ranges span its guides, and a target-IV replan
            # guide is absent at every range before it (v132 CR-01).
            for path in wave_driver._outcome_collections_with_gaps(
                root, headed, head, "", 0, gap_dir
            )
            if str(path) not in given
        ]
        if not gaps:
            raise
        spec["collected"] = [*given, *gaps]
        spec["gap_collections"] = [
            {"path": path, "sha256": _digest(Path(path).read_text("utf-8"))}
            for path in gaps
        ]
        collected.extend(json.loads(Path(path).read_text()) for path in gaps)
        round_evidence.admitted_probe(root, collected, head)
    tier = (
        "standard"
        if machine.terminal_package_context.start_profile == "promoted"
        else "high"
    )
    # A cross-family owner is refused before any foreign runtime process starts;
    # validate_context repeats this admission at the transport boundary.
    round_evidence.admit_capability(
        metadata.get("execution_runtime"),
        "verification",
        orchestrator_runtime=metadata.get("orchestrator_runtime"),
    )
    family = _runtime_family(metadata)
    if family == "antigravity":
        _agy_record_path(metadata)
    if family == "codex":
        from tools.codex_runtime import FreshAppServer

        if socket is not None:
            raise ValueError(
                "CODEX_RUNTIME_IDENTITY_UNAVAILABLE: terminal owner uses a fresh app-server"
            )
        # Resolve the unchanged policy against the selected installation now.
        # The dispatcher repeats availability on its own process before turn/start.
        with closing(FreshAppServer(None, min(timeout, 30))) as client:
            client.initialize()
            catalogue = client.collect_catalogue()
        catalogue_path = context.with_suffix(".catalogue.json")
        round_close._write_exclusive(
            catalogue_path,
            round_close.canonical_json(catalogue),
            step="terminal/catalogue",
        )
        metadata["catalogue"] = str(catalogue_path)
    elif family == "claude" and shutil.which("claude") is None:
        # Claude Code writes the model evidence: an absent runtime is refused by
        # name before any evidence is read, never reported as stale evidence.
        raise ValueError("terminal owner: Claude Code runtime is unavailable")
    model, effort = _resolved_pair(metadata, machine)
    metadata["launch_floor_pairs"] = [
        list(pair) for pair in _resolved_floor_pairs(metadata, machine)
    ]
    source_paths = _source_paths(root, machine, summary, spec)
    # A Claude owner reads its bound originals on demand: a long cycle's originals
    # do not fit one native session read in full. Codex and agy keep v1.
    claude = family == "claude"
    metadata["protected_dispatch"] = {
        "schema": (
            context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA
            if claude
            else context_packet.PROTECTED_REQUEST_SCHEMA
        ),
        "root": str(root),
        "toolkit_root": str(round_close.TOOLKIT_ROOT),
        "expected_base": head,
        "source_paths": source_paths,
        "instruction": instruction(
            machine,
            summary.get("operator_gate_evidence"),
            summary.get("outcome_accounting"),
            on_demand=claude,
            closed_after_stop=summary.get("closed_after_stop"),
        ),
        "envelope": {
            "task_class": "verification",
            "authority": "final",
            "capability": round_close._phase_contract().TERMINAL_ATTESTATION_CAPABILITY,
            "reasoning_tier": tier,
            "start_profile": machine.terminal_package_context.start_profile,
            "model": model,
            "effort": effort,
            "sandbox": "read-only",
        },
    }
    if metadata.get("model_evidence_required") is True:
        metadata["protected_dispatch"]["envelope"].update(
            model_evidence=metadata["model_evidence"],
            model_evidence_issued_at=metadata["model_evidence_issued_at"],
            model_evidence_required=True,
        )
    accounting = summary.get("outcome_accounting")
    if accounting and accounting["rows"]:
        metadata["protected_dispatch"]["envelope"]["outcome_accounting"] = accounting
    if "operator_gate_evidence" in summary:
        metadata["protected_dispatch"]["envelope"]["operator_gate_evidence"] = summary[
            "operator_gate_evidence"
        ]
    if recovery is not None:
        metadata["protected_dispatch"]["envelope"]["terminal_recovery"] = recovery
    if claude:
        metadata["protected_dispatch"]["envelope"]["runtime_scratch"] = str(
            _new_claude_runtime_scratch()
        )
        metadata["protected_dispatch"]["envelope"]["read_only_bootstrap"] = (
            _bootstrap_commands(metadata["protected_dispatch"])
        )
        metadata["protected_dispatch"]["envelope"]["bootstrap_guidance"] = (
            ON_DEMAND_BOOTSTRAP_GUIDANCE
        )
        metadata["protected_dispatch"]["envelope"]["read_source_command"] = (
            _read_source_command(metadata["protected_dispatch"], context)
        )
    validate_context(metadata)
    # This is the caller's retained launch context, never a second lifecycle store.
    context.write_text(round_close.canonical_json(metadata))
    payload, binding = context_packet.protected_payload(metadata["protected_dispatch"])
    prompt, binding_path = (
        context.with_suffix(".prompt.txt"),
        context.with_suffix(".binding.json"),
    )
    round_close._write_exclusive(prompt, payload.decode(), step="terminal/prompt")
    round_close._write_exclusive(
        binding_path, round_close.canonical_json(binding), step="terminal/binding"
    )
    if family == "antigravity":
        if socket is not None:
            raise ValueError("terminal owner: an agy swarm takes no Codex socket")
        return _launch_agy(context, metadata, binding, tier)
    if claude:
        if socket is not None:
            raise ValueError("terminal owner: Claude CLI takes no Codex socket")
        _launch_claude(context, metadata, payload, binding, timeout)
        return collect(context)
    argv = [
        round_close._python(),
        str(round_close.TOOLKIT_ROOT / "tools/codex_thread.py"),
        "--cd",
        str(root),
        "--model",
        model,
        "--effort",
        effort,
        "--sandbox",
        "read-only",
        "--task-class",
        "verification",
        "--orchestrator-runtime",
        metadata["orchestrator_runtime"],
        "--launch-context",
        str(context.resolve()),
        "--prompt-file",
        str(prompt.resolve()),
        "--payload-binding",
        str(binding_path.resolve()),
        "--log",
        str(context.with_suffix(".log.jsonl").resolve()),
        "--timeout",
        str(timeout),
    ]
    if socket is not None:
        argv += ["--socket", socket]
    round_close.run_step("terminal/launch", argv)
    return collect(context)


def _agy_record_path(metadata: Mapping[str, Any]) -> Path:
    """Where `agy_models.py retain` writes the terminal member's collection record.

    `retain` writes `<records-dir>/<member>/collection.json`; a context naming
    another path could never be collected, so it is refused before any launch.
    """
    record = Path(metadata["record"])
    if record.name != "collection.json" or record.parent.name != AGY_MEMBER:
        raise ValueError(
            f"terminal owner: an Antigravity record is <records-dir>/{AGY_MEMBER}/"
            f"collection.json, which `agy_models.py retain` writes; not {record}"
        )
    return record


def _launch_agy(
    context: Path, metadata: dict[str, Any], binding: dict[str, Any], tier: str
) -> dict[str, Any]:
    """Write the terminal owner's swarm plan and its one call; start no process.

    The agy coordinator runs the plan's `swarm add`; after `kill`,
    `agy_models.py retain` writes the member's collection record, and
    `terminal --collect` reads it.
    """
    request = metadata["protected_dispatch"]
    envelope = request["envelope"]
    plan = context.with_suffix(".agy-plan.json")
    fields = agy_models.judgment_launch(
        AGY_MEMBER,
        context.stem,
        request["expected_base"],
        agy_models.listing_text(Path(metadata["catalogue"])),
        context.with_suffix(".prompt.txt"),
        tier,
        plan,
    )
    swarm = fields["swarm"]
    if (swarm["model"], swarm["effort"]) != (envelope["model"], envelope["effort"]):
        raise ValueError(
            "terminal owner: the swarm plan member differs from the resolved floor pair"
        )
    call = {
        "runtime": metadata["execution_runtime"],
        "orchestrator_runtime": metadata["orchestrator_runtime"],
        "execution_runtime": metadata["execution_runtime"],
        "provenance": "verification",
        "record": metadata["record"],
        "catalogue": metadata["catalogue"],
        **fields,
        "dispatch_payload_binding": binding,
    }
    round_evidence.launch_pair(call)
    round_close._write_exclusive(
        Path(metadata["calls"]),
        round_close.canonical_json([call]),
        step="terminal/calls",
    )
    return {
        "schema": AGY_LAUNCH_SCHEMA,
        "state": "launched",
        "plan": str(plan),
        "member": AGY_MEMBER,
        "model": swarm["model"],
        "effort": swarm["effort"],
        "records_dir": str(Path(metadata["record"]).parent.parent),
        "record": metadata["record"],
        "launch_admitted": False,
    }


def _agy_native_result(
    metadata: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], object]:
    """The member's return, read only through the adapter's proven collection record."""
    record = _agy_record_path(metadata)
    calls = round_evidence.read_calls(Path(metadata["calls"]))
    if (
        len(calls) != 1
        or calls[0].get("runtime") != metadata["execution_runtime"]
        or Path(str(calls[0].get("record", ""))).resolve() != record.resolve()
    ):
        raise ValueError(
            "terminal owner: Antigravity requires one recorded swarm launch"
        )
    if not record.is_file():
        raise ValueError(
            f"terminal owner: no Antigravity collection record at {record}; kill the "
            "member, run `agy_models.py retain`, then collect"
        )
    native = dict(ADAPTERS[metadata["execution_runtime"]].read_verifier(record))
    returned = agy_member_return(record)
    if returned["terminal_state"] != "complete":
        raise ValueError(
            "terminal owner: the Antigravity owner posted [blocked]: "
            + json.dumps(returned["text"][:4000], ensure_ascii=False)
        )
    return native, _returned_result(returned["text"]), returned["joined_at"]


def _owner_cost_receipt(
    output: str,
    head: str,
    owner_id: str,
    native: dict[str, Any],
    completed_at: object,
    binding: dict[str, Any],
    recovery: dict[str, Any] | None = None,
) -> str:
    """The owner's own runtime-cost-receipt-v1, from retained evidence only.

    No clock is read: a repeated collect must re-render the committed bytes.
    Tokens and money are never estimated, so the native dimensions stay empty.
    """
    started, completed = _instant(native["issued_at"]), _instant(completed_at)
    if started is None or completed is None or completed < started:
        raise ValueError(
            "terminal owner: native completion instant is missing, unreadable "
            "or precedes the admission start"
        )
    context_bytes = binding["payload_bytes"] + sum(
        row["bytes"] for row in binding["source_tuple"]
    )
    return produce_runtime_cost_receipt(
        artifact_path=output,
        artifact_commit=head,
        artifact_sha256="0" * 64,
        events=(
            [
                {"id": f"launch:{recovery['aborted']['owner']}", "kind": "launch"},
                {"id": f"retry:{recovery['aborted']['owner']}", "kind": "retry"},
            ]
            if recovery is not None
            else []
        )
        + [{"id": f"launch:{owner_id}", "kind": "launch"}],
        local={
            "prompt_bytes": {
                "provenance": "protected-payload-binding-v1 payload_bytes",
                "value": binding["payload_bytes"],
            },
            "context_bytes": {
                "provenance": "protected-payload-binding-v1 payload_bytes "
                "+ sum of source_tuple bytes",
                "value": context_bytes,
            },
            "wall_clock_seconds": {
                "provenance": f"native admission start {native['issued_at']} "
                f"to native terminal completion {completed_at}",
                "value": round((completed - started).total_seconds(), 3),
            },
        },
        native={},
    ).rstrip("\n")


def _unadmitted_writer_section(summary: Mapping[str, Any]) -> str:
    """Render the deviations resume derived for committed implementation reports."""
    records = summary.get("unadmitted_writer", [])
    if not records:
        return ""
    return "\n\n## Unadmitted writer\n\n" + "\n".join(
        f"- {record['deviation']}" for record in records
    )


def collect(context: Path) -> dict[str, Any]:
    """Receive only the native owner's output, commit it, then mint and hand off."""
    from tools.terminal_recovery import require_completed, validate_replacement

    metadata = json.loads(context.read_text())
    require_external_terminal_outputs(context, metadata)
    # A 16.12.37 context binds one trailing gap under the singular key.
    spec = metadata["terminal_owner"]
    gaps = [
        *spec.get("gap_collections", ()),
        *filter(None, [spec.get("gap_collection")]),
    ]
    for gap in gaps:
        path = Path(gap.get("path", ""))
        if (
            not path.is_file()
            or _digest(path.read_text(encoding="utf-8")) != gap.get("sha256")
            or str(path) not in metadata["terminal_owner"].get("collected", ())
        ):
            raise ValueError(
                "terminal owner: launch-bound gap collection is absent or changed"
            )
    # An aborted transport is a distinct fact even if later documentation moved
    # HEAD. No publication admission is relaxed by this earlier diagnosis.
    if (
        metadata["execution_runtime"] == "codex"
        and not Path(metadata["record"]).exists()
    ):
        require_completed(context, metadata)
    recovery = validate_replacement(context, metadata)
    machine, summary = validate_context(metadata)
    spec, request = metadata["terminal_owner"], metadata["protected_dispatch"]
    root, contract = Path(spec["root"]).resolve(), round_close._phase_contract()
    head = spec["expected_base"]
    output, output_path = _terminal_output(metadata, machine, fresh=False)
    current = round_close.git(root, "terminal/head", "rev-parse", "HEAD")
    if current != head:
        changed = round_close.git(
            root,
            "terminal/changed",
            "diff",
            "--name-only",
            "--no-renames",
            head,
            current,
        ).splitlines()
        if changed != [spec["output"]] or not round_close._is_ancestor(
            root, head, current
        ):
            raise ValueError("terminal owner: source changed after admission")
    dirty = round_close.git(
        root, "terminal/clean", "status", "--porcelain", "--untracked-files=all"
    )
    if dirty:
        changed_paths = set(
            round_close.git(
                root,
                "terminal/dirty",
                "diff",
                "HEAD",
                "--name-only",
                "--no-renames",
                "-z",
            ).split("\0")
        )
        changed_paths.update(
            round_close.git(
                root,
                "terminal/untracked",
                "ls-files",
                "--others",
                "--exclude-standard",
                "-z",
            ).split("\0")
        )
        changed_paths.discard("")
        if current != head or changed_paths != {spec["output"]}:
            raise ValueError("terminal owner: source tree changed after admission")
    runtime = metadata["execution_runtime"]
    family = _runtime_family(metadata)
    if family == "claude":
        native, result, completed_at = _claude_native_result(context, metadata)
    elif family == "antigravity":
        native, result, completed_at = _agy_native_result(metadata)
    else:
        _recover_native(context, metadata)
        native, result, completed_at = _native_result(Path(metadata["record"]))
    owner_id = native["no_history_run_id"]
    if recovery is not None and owner_id == recovery["aborted"]["owner"]:
        raise ValueError("terminal recovery: replacement reused the aborted owner")
    if owner_id == spec["orchestrator_owner"] or result["state"] != machine.phase.value:
        raise ValueError("terminal owner: self-issued or contradictory verdict")
    gate = summary.get("operator_gate_evidence")
    adjudication = result.get("operator_gate")
    if gate is not None:
        if not isinstance(adjudication, dict):
            valid_adjudication = False
        elif gate.get("schema") == "consumed-measurement-authorization-v1":
            valid_adjudication = bool(
                set(adjudication)
                == {
                    "authorization_is_single_use",
                    "execution_consumed_authorization",
                    "later_input_extends_authorization",
                    "evidence_sha256",
                    "reason",
                }
                and adjudication["authorization_is_single_use"] is True
                and adjudication["execution_consumed_authorization"] is True
                and adjudication["later_input_extends_authorization"] is False
                and adjudication["evidence_sha256"]
                == _digest(round_close.canonical_json(gate))
                and isinstance(adjudication["reason"], str)
                and adjudication["reason"].strip()
            )
        elif gate.get("schema") == "committed-operator-decision-v1":
            valid_adjudication = bool(
                set(adjudication)
                == {
                    "dirty_cards_match",
                    "target_open_refs_match",
                    "destination_is_explicit",
                    "material_decision_blocks",
                    "evidence_sha256",
                    "reason",
                }
                and adjudication["dirty_cards_match"] is True
                and adjudication["target_open_refs_match"] is True
                and adjudication["destination_is_explicit"] is True
                and adjudication["material_decision_blocks"] is True
                and adjudication["evidence_sha256"]
                == _digest(round_close.canonical_json(gate))
                and isinstance(adjudication["reason"], str)
                and adjudication["reason"].strip()
            )
        else:
            valid_adjudication = False
        if not valid_adjudication:
            raise ValueError(
                "terminal owner: missing or contradictory independent operator gate adjudication"
            )
    elif adjudication is not None:
        raise ValueError(
            "terminal owner: operator gate adjudication has no evidenced gate"
        )
    envelope = request["envelope"]
    tier = (
        "standard"
        if machine.terminal_package_context.start_profile == "promoted"
        else "high"
    )
    pair = (envelope["model"], envelope["effort"])
    native_pair = (native["accepted_model"], native["accepted_effort"])
    if native_pair != pair or not _launched_pair_allowed(metadata, machine, pair):
        allowed = ", ".join(
            f"{model}/{effort}"
            for model, effort in _launch_floor_pairs(metadata, machine)
        )
        raise ValueError(
            "terminal owner: native owner does not meet the protected reasoning floor: "
            f"launched {pair[0]}/{pair[1]}, native {native_pair[0]}/{native_pair[1]}, "
            f"allowed {allowed or 'none'}"
        )
    collected = [json.loads(Path(path).read_text()) for path in spec["collected"]]
    writers = round_evidence.collection_reaches(
        root, round_evidence.merge_collections(collected), head
    )
    state = {
        "canonical_cwd": str(root),
        "expected_base": head,
        "admission_started_at": native["issued_at"],
        "no_history_run_id": owner_id,
        "verifier_resolved_model": native["accepted_model"],
        "verifier_resolved_effort": native["accepted_effort"],
        "execution_owner": owner_id,
        "verdict_owner": owner_id,
        "writers": writers,
    }
    calls = round_evidence.read_calls(Path(metadata["calls"]))
    if (
        len(calls) != 1
        or Path(calls[0]["record"]).resolve() != Path(metadata["record"]).resolve()
    ):
        raise ValueError(
            "terminal owner: native return differs from the launched owner"
        )
    record = produce_record(
        runtime,
        Path(metadata["record"]),
        state,
        dispatch_calls_path=Path(metadata["calls"]),
    )
    if family == "codex":
        execution = envelope.get("protected_execution", {})
        if execution.get("route") != "fresh-app-server-stdio":
            raise ValueError(
                "terminal owner: fresh protected execution evidence is missing"
            )
        admitted = Path(execution["evidence_directory"]) / "admission.json"
        if not admitted.is_file() or json.loads(admitted.read_text()) != json.loads(
            record
        ):
            raise ValueError(
                "terminal owner: native admission before judgment is missing or differs"
            )
    binding = json.loads(record)["dispatch_payload_binding"]
    bound_envelope = json.dumps(
        {
            "envelope": envelope,
            "expected_base": head,
            "schema": request["schema"],
            "source_tuple": binding["source_tuple"],
        },
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    )
    if (
        binding["instruction_sha256"] != _digest(request["instruction"])
        or binding["envelope_sha256"] != _digest(bound_envelope)
        or [row["path"] for row in binding["source_tuple"]] != request["source_paths"]
    ):
        raise ValueError(
            "terminal owner: native dispatch does not bind the reconstructed task"
        )
    cost_payload = _owner_cost_receipt(
        spec["output"], head, owner_id, native, completed_at, binding, recovery
    )
    criteria = _rows(
        result["business_criteria"],
        machine.terminal_package_context.business_criterion_ids,
    )
    gates = _rows(result["global_gates"], contract.TERMINAL_GLOBAL_GATE_NAMES)
    costs = result["costs"]
    if (
        not isinstance(costs, dict)
        or set(costs) != {"tokens", "money", "wall clock", "coordination"}
        or any(
            not isinstance(value, str) or not value.strip() for value in costs.values()
        )
    ):
        raise ValueError("terminal owner: incomplete four-dimension cost evidence")
    owner = contract.ProtectedPhaseOwner(
        owner_id=owner_id,
        authority="final",
        capability=contract.TERMINAL_ATTESTATION_CAPABILITY,
        reasoning_tier=tier,
        start_profile=machine.terminal_package_context.start_profile,
        admitted_head_commit=head,
        goal_doc=machine.terminal_package_context.goal_doc,
    )
    machine.admit_terminal_owner(owner)
    reports = tuple(
        contract.TerminalArtifactDigest(
            path=path, sha256=_digest(round_close._committed_text(root, path)[1])
        )
        for path in sorted(machine.terminal_report_inventory)
    )
    inventory = "\n".join(
        f"| `{report.path}` | `{report.sha256}` |" for report in reports
    )
    rendered = (
        f"# Terminal ledger\n\n**State:** {machine.phase.value}\n**Admission HEAD:** `{head}`\n\n"
        + (
            machine.blocked_handover.render()
            if machine.blocked_handover
            else machine.pointers.render()
        )
        # The target proof the frozen attestation binds; a SUCCESS snapshot
        # carries no lineage, so the ledger states both sets itself.
        + "\n\n## Target proof\n\ntarget_refs: ["
        + ", ".join(sorted(machine.terminal_target_lineage))
        + "]\ntarget_open_refs: ["
        + ", ".join(sorted(machine.pointers.target_open_refs))
        + "]\n\n## Report inventory\n\n| Report | SHA-256 |\n|---|---|\n"
        + inventory
        + (
            "\n\n## Closed after the stop\n\n```json\n"
            + round_close.canonical_json(summary["closed_after_stop"])
            + "```\n"
            if summary.get("closed_after_stop")
            else ""
        )
        + (
            "\n\n## Operator gate evidence\n\n```json\n"
            + round_close.canonical_json(summary["operator_gate_evidence"])
            + "```\n"
            if "operator_gate_evidence" in summary
            else ""
        )
        + _unadmitted_writer_section(summary)
        + (
            "\n\n## Cumulative outcome accounting\n\n```json\n"
            + round_close.canonical_json(summary["outcome_accounting"])
            + "```\n"
            if summary.get("outcome_accounting", {}).get("rows")
            else ""
        )
        + "\n\n## Independent terminal assessment\n\n"
        + result["assessment"]
        + "\n\n## Native terminal result\n\n```json\n"
        + round_close.canonical_json(result)
        + "```\n\n## Protected independent admission\n\n```json\n"
        + record
        + "```\n\n"
        + (
            "## Prior aborted terminal execution\n\n```json\n"
            + round_close.canonical_json(json.loads(bound_envelope))
            + "```\n\n"
            if recovery is not None
            else ""
        )
        + f"## {report_preflight.COST_HEADING}\n\n```json\n"
        + cost_payload
        + "\n```\n"
    )
    # Bound before the attestation digests the ledger, so it binds these bytes.
    rendered = report_preflight._bind_cost_digest(rendered, cost_payload)
    evidence = contract.TerminalAttestationEvidence(
        owner=owner,
        package_context=machine.terminal_package_context,
        head_commit=head,
        business_criteria_source=contract.TerminalArtifactDigest(
            path=owner.goal_doc, sha256=machine.terminal_package_context.goal_sha256
        ),
        ledger=contract.TerminalArtifactDigest(path=output, sha256=_digest(rendered)),
        reports=reports,
        business_criterion_ids=frozenset(
            machine.terminal_package_context.business_criterion_ids
        ),
        business_criteria=tuple(
            contract.TerminalCriterionResult(
                identifier=row["id"],
                passed=row["passed"],
                evidence_sha256=_digest(rendered),
            )
            for row in criteria
        ),
        global_gates=tuple(
            contract.TerminalGateResult(
                name=row["id"], passed=row["passed"], evidence_sha256=_digest(rendered)
            )
            for row in gates
        ),
        target_refs=machine.terminal_target_lineage,
        target_open_refs=machine.pointers.target_open_refs,
    )
    if machine.phase is contract.Phase.SUCCESS and (
        not all(row["passed"] for row in criteria) or machine.pointers.target_open_refs
    ):
        raise ValueError(
            "terminal owner: SUCCESS needs all business criteria and no open targets"
        )
    observed_gates = {row["id"]: row["passed"] for row in gates}
    last = machine._last_global_checks
    if last is not None and observed_gates != {
        "full regression": last.full_regression,
        "quality gates": last.quality_gates,
        "holistic audit": last.holistic_audit,
    }:
        raise ValueError(
            "terminal owner: global gate results contradict the phase machine"
        )
    if current == head:
        if output_path.exists():
            if output_path.read_text() != rendered:
                raise ValueError(
                    "terminal owner: pending ledger differs from the independent return"
                )
        else:
            round_close._write_exclusive(output_path, rendered, step="terminal/write")
        round_close.git(root, "terminal/stage", "add", "--", spec["output"])
        round_close.run_step(
            "terminal/gate",
            [
                round_close._python(),
                str(round_close.TOOLKIT_ROOT / "tools/lifecycle_gate_dispatch.py"),
                "--root",
                str(root),
                "--path",
                spec["output"],
                "--execute",
            ],
        )
        round_close.run_step(
            "terminal/commit",
            [
                round_close._python(),
                str(round_close.TOOLKIT_ROOT / "tools/lifecycle_gate_dispatch.py"),
                "--root",
                str(root),
                "--path",
                spec["output"],
                "--commit-index",
                "--message-file",
                spec["message_file"],
            ],
        )
    _, committed = round_close._committed_text(root, spec["output"])
    if committed != rendered:
        raise ValueError(
            "terminal owner: committed ledger differs from the independent return"
        )
    attestation = machine.mint_terminal_attestation(evidence)
    handoff = contract.terminal_goal_handoff(
        attestation, attestation.render(), required_state=machine.phase
    )
    return {
        "schema": "round-close-terminal-v1",
        "state": machine.phase.value,
        "ledger": spec["output"],
        "ledger_commit": round_close.git(
            root, "terminal/commit-head", "rev-parse", "HEAD"
        ),
        "owner": owner_id,
        "marker": attestation.render(),
        "goal_handoff": handoff,
        "product_success": machine.phase is contract.Phase.SUCCESS,
        "stop_reason": None
        if machine.terminal_reason is None
        else str(machine.terminal_reason),
        "spent_rounds": summary["spent_rounds"],
        "round_bound": summary["round_bound"],
        "launch_admitted": False,
    }
