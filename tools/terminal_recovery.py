"""One evidence-preserving replacement for a proven aborted Codex terminal owner.

The exclusive claim belongs to the original admission directory, not a new context
name. It is transport accounting, never another lifecycle or delivery attempt.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from tools import context_packet, round_close, round_evidence
from tools.codex_thread import _hash, _json, _rows, native_status as native_status
from tools.protected_runtime_record import ADAPTERS, _instant, produce_record

SCHEMA = "terminal-abort-recovery-v1"


def require_completed(context: Path, metadata: dict[str, Any]) -> dict[str, Any]:
    status = native_status(context, metadata)
    if status["status"] != "completed":
        tag = str(status["status"]).upper()
        raise ValueError(
            f"TERMINAL_OWNER_{tag}: {round_close.canonical_json(status).strip()}"
        )
    return status


def _aborted(
    context: Path,
) -> tuple[dict[str, Any], dict[str, Any], Path, dict[str, str]]:
    """Authenticate the aborted identity against its original protected admission."""
    old = _json(context)
    if old.get("terminal_recovery"):
        raise ValueError("terminal recovery: replacement cannot itself be replaced")
    status = native_status(context, old)
    if status["status"] != "aborted":
        raise ValueError(
            f"terminal recovery: requires proven aborted owner, got {status['status']}"
        )
    rows = _rows(Path(status["path"]))
    sessions = [r["payload"] for r in rows if r.get("type") == "session_meta"]
    turns = [
        r.get("payload", {})
        for r in rows
        if r.get("type") == "turn_context"
        and not str((r.get("payload") or {}).get("turn_id") or "").startswith(
            "auto-compact-"
        )
    ]
    if (
        len(turns) != 1
        or turns[0].get("turn_id") != status["turn_id"]
        or any(
            sessions[0].get(k)
            for k in ("forked_from_id", "parent_thread_id", "parent_id")
        )
        or any(
            r.get("method") in {"thread/fork", "thread/resume"}
            for r in _rows(context.with_suffix(".log.jsonl"))
        )
    ):
        raise ValueError(
            "terminal recovery: continued, forked or unidentified native turn"
        )
    request, spec = old["protected_dispatch"], old["terminal_owner"]
    if (
        request["envelope"].get("terminal_recovery")
        or Path(request["root"]).resolve() != Path(spec["root"]).resolve()
        or spec.get("schema") != "review-cycle-terminal-owner-v1"
        or old.get("task_class") != "verification"
    ):
        raise ValueError(
            "terminal recovery: replacement or substituted original context"
        )
    execution = request["envelope"].get("protected_execution", {})
    if execution.get("route") != "fresh-app-server-stdio":
        raise ValueError("terminal recovery: original protected execution missing")
    evidence = Path(execution["evidence_directory"])
    if evidence.is_symlink() or evidence.resolve() != evidence:
        raise ValueError("terminal recovery: original evidence directory is redirected")
    admission_path = evidence / "admission.json"
    admission = _json(admission_path)
    receipt = admission["direct_launch_receipt"]
    owner = status["owner"]
    native = dict(ADAPTERS["codex"].read_verifier(Path(status["path"])))
    if (
        any(
            receipt.get(k) != owner
            for k in ("execution_owner", "verdict_owner", "no_history_run_id")
        )
        or owner == spec["orchestrator_owner"]
        or native["no_history_run_id"] != owner
    ):
        raise ValueError("terminal recovery: aborted owner differs from admission")
    admitted, ended = (
        _instant(admission["admission_started_at"]),
        _instant(status["aborted_at"]),
    )
    if admitted is None or ended is None or admitted > ended:
        raise ValueError("terminal recovery: abort precedes admission")
    calls = round_evidence.read_calls(
        Path(old["calls"]), retained_toolkit=Path(request["toolkit_root"])
    )
    if len(calls) != 1 or calls[0].get("record") != old["record"]:
        raise ValueError("terminal recovery: original dispatch differs")
    argv = calls[0]["argv"]
    if (
        "--launch-context" not in argv
        or Path(argv[argv.index("--launch-context") + 1]).resolve() != context.resolve()
    ):
        raise ValueError("terminal recovery: original context differs from launch")
    state = {
        "canonical_cwd": request["root"],
        "expected_base": spec["expected_base"],
        "admission_started_at": admission["admission_started_at"],
        "no_history_run_id": owner,
        "execution_owner": owner,
        "verdict_owner": owner,
        "verifier_resolved_model": native["accepted_model"],
        "verifier_resolved_effort": native["accepted_effort"],
        "writers": admission["admitted_writer_rows"],
        "dispatch_payload_binding": calls[0]["dispatch_payload_binding"],
    }
    if json.loads(produce_record("codex", Path(status["path"]), state)) != admission:
        raise ValueError(
            "terminal recovery: native evidence does not reproduce admission"
        )
    if (
        request["expected_base"] != spec["expected_base"]
        or request["expected_base"] != receipt["expected_base"]
    ):
        raise ValueError("terminal recovery: original head differs from admission")
    binding = admission["dispatch_payload_binding"]
    payload = (evidence / "prompt.txt").read_bytes()
    # Authenticate the historical payload without moving the current checkout.
    # produce_record above checks the original source tuple at the admitted SHA.
    envelope = json.dumps(
        {
            "envelope": request["envelope"],
            "expected_base": request["expected_base"],
            "schema": request["schema"],
            "source_tuple": binding["source_tuple"],
        },
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    )
    if (
        hashlib.sha256(payload).hexdigest() != binding["payload_sha256"]
        or len(payload) != binding["payload_bytes"]
        or hashlib.sha256(envelope.encode()).hexdigest() != binding["envelope_sha256"]
        or hashlib.sha256(request["instruction"].encode()).hexdigest()
        != binding["instruction_sha256"]
        or hashlib.sha256(
            context_packet.protocol_bytes(Path(request["toolkit_root"]))
        ).hexdigest()
        != binding["protocol_sha256"]
        or request["source_paths"] != [r["path"] for r in binding["source_tuple"]]
    ):
        raise ValueError("terminal recovery: original protected payload changed")
    if Path(old["record"]).exists():
        raise ValueError("terminal recovery: native result wrapper already exists")
    files = [
        context,
        context.with_suffix(".log.jsonl"),
        Path(status["path"]),
        Path(old["calls"]),
        admission_path,
        evidence / "prompt.txt",
        evidence / "binding.json",
        Path(calls[0]["catalogue"]),
    ]
    files.extend(Path(p) for p in spec["collected"])
    return (
        old,
        status,
        evidence / "terminal-recovery.json",
        {str(p.resolve()): _hash(p) for p in files},
    )


def _identity(metadata: dict[str, Any]) -> str:
    return hashlib.sha256(
        round_close.canonical_json(
            {
                k: metadata[k]
                for k in (
                    "task_class",
                    "execution_runtime",
                    "orchestrator_runtime",
                    "record",
                    "calls",
                    "terminal_owner",
                )
            }
        ).encode()
    ).hexdigest()


def _same_subject(old: dict[str, Any], new: dict[str, Any]) -> None:
    from tools import terminal_owner
    from tools.lifecycle_paths import blob_at, committed_physical_path

    spec, prior = new["terminal_owner"], old["terminal_owner"]
    root = Path(spec["root"]).resolve()
    if (
        root != Path(prior["root"]).resolve()
        or new["execution_runtime"] != "codex"
        or new["orchestrator_runtime"] != old["orchestrator_runtime"]
    ):
        raise ValueError("terminal recovery: root or runtime changed")
    for field in ("guide", "verification", "ledger", "outcomes", "budget_amendments"):
        if spec.get(field) != prior.get(field):
            raise ValueError(f"terminal recovery: {field} changed")
    if not round_close._is_ancestor(
        root, prior["expected_base"], spec["expected_base"]
    ):
        raise ValueError("terminal recovery: current head is not a descendant")
    machine, summary = terminal_owner._subject(new)
    request = old["protected_dispatch"]
    if (
        terminal_owner.instruction(
            machine, closed_after_stop=summary.get("closed_after_stop")
        )
        != request["instruction"]
        or terminal_owner._source_paths(root, machine, summary, spec)
        != request["source_paths"]
    ):
        raise ValueError("terminal recovery: semantic terminal subject changed")
    binding = _json(
        Path(request["envelope"]["protected_execution"]["evidence_directory"])
        / "admission.json"
    )["dispatch_payload_binding"]
    for row in binding["source_tuple"]:
        # Hash exact committed bytes, including the final newline.
        raw = blob_at(
            root,
            spec["expected_base"],
            committed_physical_path(root, spec["expected_base"], row["path"]),
        )
        if hashlib.sha256(raw).hexdigest() != row["sha256"] or len(raw) != row["bytes"]:
            raise ValueError("terminal recovery: bound original changed")
    changed = round_close.git(
        root,
        "terminal/recovery-diff",
        "diff",
        "--name-only",
        "--no-renames",
        prior["expected_base"],
        spec["expected_base"],
    ).splitlines()
    if any(
        path in request["source_paths"]
        or not (
            path == "CLAUDE.md"
            or (
                path.startswith(("docs/context/", "docs/handover/"))
                and path.endswith(".md")
            )
        )
        for path in changed
    ):
        raise ValueError(
            "terminal recovery: changes outside unbound continuation documentation"
        )


def validate_replacement(
    context: Path, metadata: dict[str, Any]
) -> dict[str, Any] | None:
    recovery = metadata.get("terminal_recovery")
    if recovery is None:
        return None
    if not isinstance(recovery, dict):
        raise ValueError("terminal recovery: malformed replacement reservation")
    old, status, claim_path, hashes = _aborted(Path(recovery["previous_context"]))
    claim = _json(claim_path)
    if (
        claim != recovery
        or claim.get("schema") != SCHEMA
        or claim.get("replacement_context") != str(context.resolve())
        or claim.get("replacement_identity") != _identity(metadata)
        or claim.get("evidence") != hashes
        or claim.get("aborted") != status
    ):
        raise ValueError("terminal recovery: reservation or retained evidence changed")
    for path, digest in claim["replacement_inputs"].items():
        if _hash(Path(path)) != digest:
            raise ValueError("terminal recovery: replacement input changed")
    _same_subject(old, metadata)
    return recovery


def recover(
    previous: Path, context: Path, *, socket: str | None = None, timeout: float = 3600
) -> dict[str, Any]:
    from tools import terminal_owner

    if socket is not None or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError(
            "terminal recovery: fresh transport and positive execution timeout required"
        )
    old, status, claim_path, hashes = _aborted(previous)
    new = _json(context)
    if (
        new.get("terminal_recovery")
        or new.get("protected_dispatch")
        or claim_path.exists()
    ):
        raise ValueError(
            "terminal recovery: already reserved or replacement already prepared"
        )
    terminal_owner.require_external_terminal_outputs(context, new)
    spec, root = new["terminal_owner"], Path(new["terminal_owner"]["root"]).resolve()
    if (
        not spec.get("orchestrator_owner")
        or spec["orchestrator_owner"] == status["owner"]
    ):
        raise ValueError(
            "terminal recovery: orchestrator owner must differ from aborted owner"
        )
    if (
        round_close.git(
            root,
            "terminal/recovery-clean",
            "status",
            "--porcelain",
            "--untracked-files=all",
        )
        or round_close.git(root, "terminal/recovery-head", "rev-parse", "HEAD")
        != spec["expected_base"]
    ):
        raise ValueError("terminal recovery: requires clean current head")
    _same_subject(old, new)
    machine, _ = terminal_owner._subject(new)
    terminal_owner._terminal_output(old, machine, fresh=True)
    terminal_owner._terminal_output(new, machine, fresh=True)
    for path in (
        Path(new["record"]),
        Path(new["calls"]),
        context.with_suffix(".prompt.txt"),
        context.with_suffix(".log.jsonl"),
    ):
        old_outputs = {
            Path(old["record"]).resolve(),
            Path(old["calls"]).resolve(),
            previous.resolve(),
        }
        if path.exists() or path.resolve() in old_outputs | {
            Path(p).resolve() for p in hashes
        }:
            raise ValueError("terminal recovery: replacement output is not fresh")
    round_evidence.admitted_probe(
        root, [_json(Path(p)) for p in spec["collected"]], spec["expected_base"]
    )
    claim = {
        "schema": SCHEMA,
        "previous_context": str(previous.resolve()),
        "replacement_context": str(context.resolve()),
        "replacement_identity": _identity(new),
        "evidence": hashes,
        "aborted": status,
        "replacement_inputs": {
            str(Path(p).resolve()): _hash(Path(p))
            for p in [*spec["collected"], spec["message_file"]]
        },
    }
    # One atomic claim keyed by the original admitted owner survives a new path,
    # failed replacement, crash, or duplicate caller. Never delete it for retry.
    round_close._write_exclusive(
        claim_path, round_close.canonical_json(claim), step="terminal/recovery-claim"
    )
    new["terminal_recovery"] = claim
    context.write_text(round_close.canonical_json(new))
    return terminal_owner.launch(context, socket=socket, timeout=timeout)
