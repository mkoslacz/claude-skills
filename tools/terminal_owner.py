"""Drive the existing protected runtime from terminal admission to its native result.

The context is a retained launch input, not lifecycle state. Every invocation replays
committed Markdown; only the independently returned, immutable ledger is authoritative.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import threading
import uuid
from pathlib import Path
from typing import Any

from tools import context_packet, report_preflight, round_close, round_evidence
from tools.launch_preconditions import (
    RUNTIME_EXECUTION_CONTRACT,
    require_protected_launch_context,
    resolve_codex_pair,
)
from tools.protected_runtime_record import (
    ADAPTERS,
    produce_record,
    validate_record_bytes,
)

ROLE = "review-cycle-terminal-owner-v1"
RESULT = "review-cycle-terminal-result-v1"


def _digest(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()


def _subject(metadata: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
    """Reconstruct only a proven bound stop or fully measured closing outcome."""
    spec = metadata["terminal_owner"]
    if spec.get("schema") != ROLE:
        raise ValueError("terminal owner: unsupported role")
    root = Path(spec["root"]).resolve()
    machine, summary = round_close.resume_machine(
        root=root,
        guide=spec["guide"],
        verification=spec["verification"],
        ledger=root / spec["ledger"],
    )
    contract = round_close._phase_contract()
    if summary["spent_rounds"] >= summary["round_bound"] and (
        summary["dirty"] or machine.pointers.target_open_refs
    ):
        if spec.get("outcomes"):
            raise ValueError("terminal owner: BOUND cannot consume closing outcomes")
        machine.stop(
            contract.StopReason.BOUND,
            triggering_evidence=f"{spec['ledger']}: {summary['spent_rounds']}/{summary['round_bound']} spent",
            next_action="Operator-approved continuation required; no implementation attempt admitted.",
        )
    else:
        machine.enter_outcome()
        _, verification_text = round_close._committed_text(root, spec["verification"])
        verification_payload, _ = report_preflight.admission_payload(verification_text)
        if verification_payload is None:
            raise ValueError(
                "terminal owner: current verification has no independent admission"
            )
        used_owners = {
            json.loads(verification_payload)["direct_launch_receipt"][
                "no_history_run_id"
            ]
        }
        for path in spec.get("outcomes", []):
            physical, text = round_close._committed_text(root, path)
            source = machine.begin_next_outcome(
                machine.pointers.verification_chain_head
            )
            guard = report_preflight._guard()
            artifact, _ = guard._artifact_from_text(physical, text)
            fields = {
                key: round_close._unquoted(round_close._field(text, key))
                for key in ("Source report", "Closing report", "Mode")
            }
            section = report_preflight._section(
                report_preflight._visible(text), "## Measurements"
            )
            _, _, measurements = round_close._register_rows(
                section, "| Finding |", step="terminal/outcome"
            )
            rows = [row for _, row in measurements]
            required = {
                ref
                for ref in machine.terminal_target_lineage
                if ref.rpartition("#")[0] == source
            }
            achieved = {
                round_close.canonical_ref(row[0].strip("`"))
                for row in rows
                if len(row) >= 6 and row[1] == "achieved" and all(row[2:6])
            }
            if (
                fields["Mode"] != "closing"
                or round_close.canonical_ref(fields["Source report"] or "") != source
                or round_close.canonical_ref(fields["Closing report"] or "")
                != machine.pointers.verification_chain_head
                or artifact.errors
                or artifact.findings
                or achieved != required
                or len(rows) != len(required)
            ):
                raise ValueError(
                    "terminal owner: closing outcome must independently measure every source finding as achieved"
                )
            payload, errors = report_preflight.admission_payload(text)
            if payload is None or errors:
                raise ValueError(
                    "terminal owner: closing outcome has no protected independent admission"
                )
            if validate_record_bytes(payload, root=root):
                raise ValueError("terminal owner: closing outcome admission is invalid")
            outcome_owner = json.loads(payload)["direct_launch_receipt"][
                "no_history_run_id"
            ]
            if outcome_owner in used_owners:
                raise ValueError(
                    "terminal owner: closing outcome must have its own fresh independent owner"
                )
            used_owners.add(outcome_owner)
            machine.finish_outcome(
                outcome_report=round_close.canonical_ref(path), emitted_effect_refs=()
            )
        machine.declare_success()
    return machine, summary


def validate_context(metadata: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
    """Called at the protected transport boundary before log or socket access."""
    machine, summary = _subject(metadata)
    spec, request = metadata["terminal_owner"], metadata["protected_dispatch"]
    root = Path(spec["root"]).resolve()
    expected = {
        round_close.artifact_file(root, path).relative_to(root).as_posix()
        for path in machine.terminal_report_inventory
        | {
            machine.terminal_package_context.goal_doc,
            machine.pointers.current_guide,
            spec["ledger"],
        }
    }
    if (
        set(request["source_paths"]) != expected
        or Path(request["root"]).resolve() != root
    ):
        raise ValueError(
            "terminal owner: protected source inventory differs from replay"
        )
    if request["instruction"] != instruction(machine):
        raise ValueError(
            "terminal owner: instruction differs from the driver-owned task"
        )
    if request["expected_base"] != spec["expected_base"]:
        raise ValueError("terminal owner: admission HEAD differs from dispatch")
    round_evidence.admit_capability(
        metadata.get("execution_runtime"),
        "verification",
        orchestrator_runtime=metadata.get("orchestrator_runtime"),
    )
    if not metadata.get("orchestrator_runtime"):
        raise ValueError("terminal owner: actual orchestrator runtime is required")
    return machine, summary


def _recover_native(context: Path, metadata: dict[str, Any]) -> None:
    """Recover a timed-out transport's exact completed thread; never launch again."""
    from tools.codex_thread import bind_verifier_native

    record = Path(metadata["record"])
    if record.exists():
        return
    log = context.with_suffix(".log.jsonl")
    rows = [json.loads(line) for line in log.read_text().splitlines() if line.strip()]
    threads = {}
    for row in rows:
        thread = row.get("result", {}).get("thread")
        if isinstance(thread, dict) and thread.get("id") and thread.get("path"):
            threads[thread["id"]] = thread["path"]
        if row.get("method") == "thread/started":
            thread = row.get("params", {}).get("thread", {})
            if thread.get("id") and thread.get("path"):
                threads[thread["id"]] = thread["path"]
    if len(threads) != 1:
        raise ValueError(
            "terminal owner: retained transport has no unique native thread"
        )
    owner, path = next(iter(threads.items()))
    terminal = ADAPTERS["codex"].read_writers(Path(path))["writers"]
    if (
        len(terminal) != 1
        or terminal[0]["owner"] != owner
        or terminal[0]["terminal_state"] != "complete"
    ):
        raise ValueError("terminal owner: retained native thread has not completed")
    bind_verifier_native(
        context,
        {"threadId": owner, "path": path, "status": "completed", "children": []},
    )


def _native_result(record: Path) -> tuple[dict[str, Any], dict[str, Any]]:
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
    rows = [
        json.loads(line)
        for line in Path(wrapper["path"]).read_text().splitlines()
        if line.strip()
    ]
    completions = [
        row["payload"]
        for row in rows
        if row.get("type") == "event_msg"
        and row.get("payload", {}).get("type") in {"task_complete", "turn_aborted"}
    ]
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
    result = json.loads(last)
    return native, _validated_result(result)


def _validated_result(result: Any) -> dict[str, Any]:
    if (
        not isinstance(result, dict)
        or set(result)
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
        raise ValueError("terminal owner: independent assessment is missing")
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


def instruction(machine: Any) -> str:
    return (
        "Act as the independent final review-cycle terminal owner. Read all bound originals; "
        "check the phase snapshot, report provenance, every business criterion, global gates, "
        "remaining target refs and costs. No product edits, report edits, new attempt, approvals, "
        "or lifecycle closure. BOUND is blocked, never product success. Return only JSON with "
        f"schema={RESULT!r}, state={machine.phase.value!r}, assessment (reasoned evidence and limitations), "
        "business_criteria and global_gates arrays of {id, passed: boolean, evidence: exact report/reading}. "
        "Use these exact ordered identities: "
        + json.dumps(
            {
                "business_criteria": machine.terminal_package_context.business_criterion_ids,
                "global_gates": round_close._phase_contract().TERMINAL_GLOBAL_GATE_NAMES,
            }
        )
        + ". costs must contain tokens, money, wall clock, coordination with evidence; unavailable telemetry stays unavailable. "
        "If the reconstructed terminal state is unsound, return an explanatory refusal instead of a result. "
        "Never author an attestation marker or Goal handoff. Derived phase snapshot follows:\n"
        + str(machine.pointers.render())
        + (
            "\n" + str(machine.blocked_handover.render())
            if machine.blocked_handover
            else ""
        )
    )


def _resolved_pair(metadata: dict[str, Any], machine: Any) -> tuple[str, str]:
    profile = machine.terminal_package_context.start_profile
    tier = "standard" if profile == "promoted" else "high"
    runtime = round_evidence.registered_runtime(metadata["execution_runtime"])
    if runtime.runtime_family == "codex":
        return resolve_codex_pair(
            tier, profile, json.loads(Path(metadata["catalogue"]).read_text())
        )
    # Only the two terminal floors are needed. Read their existing advisory
    # cells, including the explicit canonical ID; never maintain an alias map.
    contract = RUNTIME_EXECUTION_CONTRACT.read_text()
    cells = {}
    for line in contract.splitlines():
        match = re.match(r"^\| `(high|standard)` \| (.*?) \|", line)
        if match:
            if match[1] in cells:
                raise ValueError("terminal owner: ambiguous Claude advisory floor")
            cells[match[1]] = match[2]
    high = re.fullmatch(
        r"(.+?) at `([^`]+)` .*?`(claude-[a-z]+-\d+(?:-\d+)*)`.*",
        cells.get("high", "").split(" or ")[0],
    )
    if high is None:
        raise ValueError("terminal owner: unreadable Claude advisory floor")
    if profile == "default":
        return high[3], high[2]
    arms = cells.get("standard", "").split("→")
    promoted = re.match(r"\s*(.+?) at `([^`]+)`", arms[-1])
    if len(arms) != 2 or promoted is None or promoted[1] != high[1]:
        raise ValueError("terminal owner: unreadable promoted Claude floor")
    return high[3], promoted[2]


def _claude_argv(binary: str, session: str, model: str, effort: str) -> list[str]:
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
        "Read,Glob,Grep",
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
    version = subprocess.run(
        [binary, "--version"], capture_output=True, text=True, check=True, timeout=10
    ).stdout.strip()
    root = Path(metadata["terminal_owner"]["root"]).resolve()
    session = str(uuid.uuid4())
    native = _claude_native_path(root, session)
    if native.exists():
        raise ValueError("terminal owner: fresh Claude session already exists")
    envelope = metadata["protected_dispatch"]["envelope"]
    argv = _claude_argv(
        str(Path(binary).absolute()), session, envelope["model"], envelope["effort"]
    )
    call = {
        "runtime": metadata["execution_runtime"],
        "orchestrator_runtime": metadata["orchestrator_runtime"],
        "execution_runtime": metadata["execution_runtime"],
        "provenance": "verification",
        "record": metadata["record"],
        "arguments": {"model": envelope["model"], "effort": envelope["effort"]},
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
    environment = dict(os.environ)
    environment.pop("CLAUDECODE", None)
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
) -> tuple[dict[str, Any], dict[str, Any]]:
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
        or Path(call.get("record", "")).resolve() != Path(metadata["record"]).resolve()
        or not session
        or native_path != _claude_native_path(root, session)
        or native_path.is_symlink()
        or argv != _claude_argv(launcher.get("binary"), session, model, effort)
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
            and block.get("name") not in {"Read", "Glob", "Grep"}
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
    return native, _validated_result(json.loads(text))


def launch(
    context: Path, *, socket: str | None = None, timeout: float = 3600
) -> dict[str, Any]:
    """Launch a fresh protected owner through its same-family native transport."""
    metadata = json.loads(context.read_text())
    spec = metadata["terminal_owner"]
    root = Path(spec["root"]).resolve()
    if round_close.git(root, "terminal/clean", "status", "--porcelain"):
        raise ValueError("terminal owner: source tree must be clean before launch")
    machine, _ = _subject(metadata)
    head = round_close.git(root, "terminal/head", "rev-parse", "HEAD")
    if spec["expected_base"] != head:
        raise ValueError("terminal owner: expected base is stale")
    collected = [json.loads(Path(path).read_text()) for path in spec["collected"]]
    round_evidence.admitted_probe(root, collected, head)
    tier = (
        "standard"
        if machine.terminal_package_context.start_profile == "promoted"
        else "high"
    )
    model, effort = _resolved_pair(metadata, machine)
    source_paths = sorted(
        {
            round_close.artifact_file(root, path).relative_to(root).as_posix()
            for path in machine.terminal_report_inventory
            | {
                machine.terminal_package_context.goal_doc,
                machine.pointers.current_guide,
                spec["ledger"],
            }
        }
    )
    metadata["protected_dispatch"] = {
        "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
        "root": str(root),
        "toolkit_root": str(round_close.TOOLKIT_ROOT),
        "expected_base": head,
        "source_paths": source_paths,
        "instruction": instruction(machine),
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
    if (
        round_evidence.registered_runtime(metadata["execution_runtime"]).runtime_family
        == "claude"
    ):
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


def collect(context: Path) -> dict[str, Any]:
    """Receive only the native owner's output, commit it, then mint and hand off."""
    metadata = json.loads(context.read_text())
    machine, summary = validate_context(metadata)
    spec, request = metadata["terminal_owner"], metadata["protected_dispatch"]
    root, contract = Path(spec["root"]).resolve(), round_close._phase_contract()
    head = spec["expected_base"]
    output = round_close.canonical_ref(spec["output"])
    output_path = root / spec["output"]
    # Git path validation happens before output access or mutation.
    contract.TerminalArtifactDigest(path=output, sha256="0" * 64)
    output_path.resolve().relative_to(root)
    if output_path.is_symlink() or not output_path.parent.is_dir():
        raise ValueError("terminal owner: output must be a new local ledger")
    current = round_close.git(root, "terminal/head", "rev-parse", "HEAD")
    if current != head:
        changed = round_close.git(
            root, "terminal/changed", "diff", "--name-only", head, current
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
                root, "terminal/dirty", "diff", "HEAD", "--name-only", "-z"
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
    if round_evidence.registered_runtime(runtime).runtime_family == "claude":
        native, result = _claude_native_result(context, metadata)
    else:
        _recover_native(context, metadata)
        native, result = _native_result(Path(metadata["record"]))
    owner_id = native["no_history_run_id"]
    if owner_id == spec["orchestrator_owner"] or result["state"] != machine.phase.value:
        raise ValueError("terminal owner: self-issued or contradictory verdict")
    envelope = request["envelope"]
    tier = (
        "standard"
        if machine.terminal_package_context.start_profile == "promoted"
        else "high"
    )
    pair = _resolved_pair(metadata, machine)
    if (native["accepted_model"], native["accepted_effort"]) != pair or (
        envelope["model"],
        envelope["effort"],
    ) != pair:
        raise ValueError(
            "terminal owner: native owner does not meet the protected reasoning floor"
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
        + "\n\n## Report inventory\n\n| Report | SHA-256 |\n|---|---|\n"
        + inventory
        + "\n\n## Independent terminal assessment\n\n"
        + result["assessment"]
        + "\n\n## Native terminal result\n\n```json\n"
        + round_close.canonical_json(result)
        + "```\n\n## Protected independent admission\n\n```json\n"
        + record
        + "```\n"
    )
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
        "spent_rounds": summary["spent_rounds"],
        "round_bound": summary["round_bound"],
        "launch_admitted": False,
    }
