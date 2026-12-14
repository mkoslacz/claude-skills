"""One evidence-preserving replacement for a proven aborted Codex terminal owner.

The exclusive claim belongs to the original admission directory, not a new context
name. It is transport accounting, never another lifecycle or delivery attempt.
"""

from __future__ import annotations

import hashlib
import json
import math
import shlex
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

from tools import codex_native, context_packet, round_close, round_evidence
from tools.protected_runtime_record import ADAPTERS, _instant, produce_record

SCHEMA = "terminal-abort-recovery-v1"


def _decode(text: str) -> Any:
    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("terminal recovery: duplicate evidence key")
            result[key] = value
        return result

    def invalid(value: str) -> None:
        raise ValueError(f"terminal recovery: non-JSON constant {value}")

    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)


def _pending_process(
    metadata: dict[str, Any], started_at: object
) -> dict[str, Any] | None:
    """Non-authorizing liveness observation; ambiguity stays unknown, never retryable."""
    try:
        started = _instant(started_at)
        calls = _decode(Path(metadata["calls"]).read_text())
        if started is None or not isinstance(calls, list) or len(calls) != 1:
            return None
        runtime = calls[0]["launcher"]["execution_runtime"]
        pid, binary = runtime["pid"], runtime["binary"]
        if type(pid) is not int or pid <= 0 or not isinstance(binary, str):
            return None
        reading = subprocess.run(
            ["ps", "-p", str(pid), "-o", "lstart=", "-o", "command="],
            capture_output=True,
            text=True,
            check=False,
            timeout=2,
        )
        parts = reading.stdout.strip().split(None, 5)
        if reading.returncode or len(parts) != 6:
            return None
        born = datetime.strptime(
            " ".join(parts[:5]), "%a %b %d %H:%M:%S %Y"
        ).astimezone()
        argv = shlex.split(parts[5])
        if (
            not 0 <= (started - born).total_seconds() <= 120
            or binary not in argv
            or "app-server" not in argv
        ):
            return None
        return {
            "pid": pid,
            "born_at": born.isoformat(),
            "evidence": "matching transport process observed; no terminal verdict; recovery forbidden",
        }
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        subprocess.TimeoutExpired,
    ):
        return None


def _hash(path: Path) -> str:
    source = codex_native.rollout_source(path)
    if source.is_symlink() or not source.is_file():
        raise ValueError(f"terminal recovery: missing or redirected evidence: {path}")
    return hashlib.sha256(
        codex_native.read_rollout_bytes(path, source=source)
    ).hexdigest()


def _json(path: Path) -> dict[str, Any]:
    _hash(path)
    value = _decode(path.read_text())
    if not isinstance(value, dict):
        raise ValueError("terminal recovery: expected an evidence object")
    return value


def _rows(path: Path) -> list[dict[str, Any]]:
    _hash(path)
    text = codex_native.read_rollout_bytes(path).decode()
    rows = [_decode(line) for line in text.splitlines() if line.strip()]
    if not rows or any(not isinstance(row, dict) for row in rows):
        raise ValueError("terminal recovery: malformed native evidence")
    return rows


def native_status(
    context: Path,
    metadata: dict[str, Any] | None = None,
    log_path: Path | None = None,
) -> dict[str, Any]:
    """Read transport facts without HEAD checks or writing a result wrapper."""
    try:
        metadata = metadata if metadata is not None else _json(context)
        if metadata["execution_runtime"] != "codex":
            raise ValueError("status requires a retained Codex terminal owner")
        threads: dict[str, str] = {}
        log = _rows(
            log_path if log_path is not None else context.with_suffix(".log.jsonl")
        )
        for row in log:
            thread = row.get("result", {}).get("thread")
            if row.get("method") == "thread/started":
                thread = row.get("params", {}).get("thread")
            if isinstance(thread, dict) and thread.get("id") and thread.get("path"):
                if thread["id"] in threads and threads[thread["id"]] != thread["path"]:
                    raise ValueError("native thread path changed")
                threads[thread["id"]] = thread["path"]
        if len(threads) != 1:
            raise ValueError("retained transport has no unique native thread")
        owner, path = next(iter(threads.items()))
        rows = _rows(Path(path))
        sessions = [r for r in rows if r.get("type") == "session_meta"]
        if len(sessions) != 1 or sessions[0].get("payload", {}).get("id") != owner:
            raise ValueError("native owner differs from retained transport")
        events = [r for r in rows if r.get("type") == "event_msg"]
        starts = [
            r for r in events if r.get("payload", {}).get("type") == "task_started"
        ]
        ends = [
            r
            for r in events
            if r.get("payload", {}).get("type") in {"task_complete", "turn_aborted"}
        ]
        if len(starts) > 1 or len(ends) > 1:
            raise ValueError("continued or contradictory native terminal history")
        result: dict[str, Any] = {"owner": owner, "path": path}
        if not ends:
            observed = (
                _pending_process(metadata, starts[0].get("timestamp"))
                if len(starts) == 1
                else None
            )
            if observed is not None:
                return {**result, "status": "pending", "liveness": observed}
            # A lost pipe and a task_started do not establish process liveness.
            return {
                **result,
                "status": "unknown",
                "reason": "no native terminal event; running or lost transport is unproven",
            }
        end = ends[0]
        if starts and rows.index(starts[0]) > rows.index(end):
            raise ValueError("native start follows its terminal event")
        if end["payload"]["type"] == "task_complete":
            return {**result, "status": "completed"}
        if (
            len(starts) != 1
            or not starts[0]["payload"].get("turn_id")
            or end["payload"].get("turn_id") != starts[0]["payload"]["turn_id"]
        ):
            raise ValueError("abort does not identify its sole started turn")
        started, ended = (
            _instant(starts[0].get("timestamp")),
            _instant(end.get("timestamp")),
        )
        if (
            started is None
            or ended is None
            or ended < started
            or not end["payload"].get("reason")
        ):
            raise ValueError("abort has invalid timing or reason")
        usage = [r for r in events if r.get("payload", {}).get("type") == "token_count"]
        tokens = (
            usage[-1].get("payload", {}).get("info", {}).get("total_token_usage")
            if usage
            else None
        )
        if tokens is not None and (
            not isinstance(tokens, dict)
            or any(type(v) is not int or v < 0 for v in tokens.values())
        ):
            raise ValueError("malformed native token snapshot")
        return {
            **result,
            "status": "aborted",
            "turn_id": starts[0]["payload"]["turn_id"],
            "reason": end["payload"]["reason"],
            "started_at": starts[0]["timestamp"],
            "aborted_at": end["timestamp"],
            "costs": {
                "tokens_last_snapshot": tokens,
                "tokens_complete": False,
                "money": "unavailable",
                "wall_clock_seconds": round((ended - started).total_seconds(), 3),
                "coordination_launches": 1,
            },
        }
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return {"status": "unknown", "reason": str(error)}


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
