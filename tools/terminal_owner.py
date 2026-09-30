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
import uuid
from contextlib import closing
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
    _instant,
    produce_record,
    produce_runtime_cost_receipt,
    validate_record_bytes,
)
from tools.worker_terminal_record import CommittedReport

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

# The first exec of a newly written `claude` binary waits for macOS's first-launch
# security scan before the CLI starts; a same-version npm reinstall rewrites it.
# Measured 2026-09-25: 29 scans, median 3.05 s, max 11.92 s (the two gate failures
# were scans of 10.45 s and 11.92 s); at load ~320 the empty-input refusal took
# 31.9 s on a fresh binary and 10.7 s on a scanned one. A start that must return
# is bounded above that, never retried; a hang still fails.
CLAUDE_START_BOUND_SECONDS = 60


def _digest(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()


def _subject(metadata: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
    """Reconstruct only a replayed or proven bound stop, or a fully measured closing outcome."""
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
    if machine.phase is contract.Phase.BLOCKED:
        # The replay's own terminator (a stall) is the terminal truth: attested
        # with its real reason, never re-derived as BOUND or SUCCESS.
        if spec.get("outcomes"):
            raise ValueError(
                f"terminal owner: a {machine.terminal_reason} stop cannot consume closing outcomes"
            )
    elif summary["spent_rounds"] >= summary["round_bound"] and (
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
            # A closing outcome is committed history (``_committed_text``): its
            # admission is read in the committed-report context.
            if validate_record_bytes(
                payload,
                root=root,
                committed=CommittedReport(path=physical, data=text.encode("utf-8")),
            ):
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


def _source_paths(
    root: Path, machine: Any, summary: dict[str, Any], spec: dict[str, Any]
) -> list[str]:
    """Every bound original: reports, Goal, ledger and each guide of a replan chain."""
    guides = {segment["guide"] for segment in summary["guide_chain"]}
    return sorted(
        {
            round_close.artifact_file(root, path).relative_to(root).as_posix()
            for path in machine.terminal_report_inventory
            | guides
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
    if request["instruction"] != instruction(machine):
        raise ValueError(
            "terminal owner: instruction differs from the driver-owned task"
        )
    if request["expected_base"] != spec["expected_base"]:
        raise ValueError("terminal owner: admission HEAD differs from dispatch")
    if round_evidence.registered_runtime(
        metadata["execution_runtime"]
    ).runtime_family == "claude" and (
        request["envelope"].get("read_only_bootstrap") != _bootstrap_commands(request)
        or request["envelope"].get("bootstrap_guidance") != BOOTSTRAP_GUIDANCE
    ):
        raise ValueError(
            "terminal owner: Claude bootstrap capabilities differ from dispatch"
        )
    round_evidence.admit_capability(
        metadata.get("execution_runtime"),
        "verification",
        orchestrator_runtime=metadata.get("orchestrator_runtime"),
    )
    if not metadata.get("orchestrator_runtime"):
        raise ValueError("terminal owner: actual orchestrator runtime is required")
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


def instruction(machine: Any) -> str:
    return (
        "Act as the independent final review-cycle terminal owner. Perform this assessment yourself; "
        "do not spawn, delegate to, or consult child agents. Read all bound originals; "
        "check the phase snapshot, report provenance, every business criterion, global gates, "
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


def _bootstrap_commands(request: dict[str, Any]) -> dict[str, str]:
    root = Path(request["root"])
    protocol = Path(request["toolkit_root"]) / context_packet.PROTOCOL_PATH
    paths = [protocol, *(root / path for path in request["source_paths"])]
    if any(any(char in str(path) for char in "\n\r*?[]()") for path in paths):
        raise ValueError(
            "terminal owner: bootstrap path contains permission-rule metacharacters"
        )
    # The macOS /usr/bin/git shim can try to populate xcrun caches before Git
    # starts. Use the installed toolchain binary directly in the read-only child.
    direct_git = Path("/Library/Developer/CommandLineTools/usr/bin/git")
    git_command = shlex.join(
        [
            "/usr/bin/env",
            "GIT_CONFIG_NOSYSTEM=1",
            "GIT_ATTR_NOSYSTEM=1",
            "GIT_CONFIG_GLOBAL=/dev/null",
            str(direct_git) if direct_git.is_file() else "/usr/bin/git",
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
            if (
                command not in commands.values()
                or arguments.get("dangerouslyDisableSandbox")
                or arguments.get("run_in_background")
            ):
                raise ValueError(
                    "terminal owner: native Bash exceeded the read-only bootstrap grant"
                )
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
    version = subprocess.run(
        [binary, "--version"],
        capture_output=True,
        text=True,
        check=True,
        timeout=CLAUDE_START_BOUND_SECONDS,
    ).stdout.strip()
    root = Path(metadata["terminal_owner"]["root"]).resolve()
    session = str(uuid.uuid4())
    native = _claude_native_path(root, session)
    if native.exists():
        raise ValueError("terminal owner: fresh Claude session already exists")
    envelope = metadata["protected_dispatch"]["envelope"]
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
    collected = [json.loads(Path(path).read_text()) for path in spec["collected"]]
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
    if (
        round_evidence.registered_runtime(metadata["execution_runtime"]).runtime_family
        == "codex"
    ):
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
    model, effort = _resolved_pair(metadata, machine)
    source_paths = _source_paths(root, machine, summary, spec)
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
    if recovery is not None:
        metadata["protected_dispatch"]["envelope"]["terminal_recovery"] = recovery
    if (
        round_evidence.registered_runtime(metadata["execution_runtime"]).runtime_family
        == "claude"
    ):
        metadata["protected_dispatch"]["envelope"]["runtime_scratch"] = str(
            _new_claude_runtime_scratch()
        )
        metadata["protected_dispatch"]["envelope"]["read_only_bootstrap"] = (
            _bootstrap_commands(metadata["protected_dispatch"])
        )
        metadata["protected_dispatch"]["envelope"]["bootstrap_guidance"] = (
            BOOTSTRAP_GUIDANCE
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


def collect(context: Path) -> dict[str, Any]:
    """Receive only the native owner's output, commit it, then mint and hand off."""
    from tools.terminal_recovery import require_completed, validate_replacement

    metadata = json.loads(context.read_text())
    require_external_terminal_outputs(context, metadata)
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
        native, result, completed_at = _claude_native_result(context, metadata)
    else:
        _recover_native(context, metadata)
        native, result, completed_at = _native_result(Path(metadata["record"]))
    owner_id = native["no_history_run_id"]
    if recovery is not None and owner_id == recovery["aborted"]["owner"]:
        raise ValueError("terminal recovery: replacement reused the aborted owner")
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
    if round_evidence.registered_runtime(runtime).runtime_family == "codex":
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
