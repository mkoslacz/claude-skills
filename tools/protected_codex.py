"""Generated protected Codex dispatch using one owned runtime and a narrow host broker."""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping
from contextlib import closing
from pathlib import Path
from typing import Any

from tools import context_packet, round_evidence
from tools.codex_runtime import FreshAppServer, require_catalogue_runtime
from tools.codex_thread import AppServer, bind_verifier_native, probe_argv, run_thread
from tools.launch_preconditions import (
    JUDGMENT_PROFILES,
    JUDGMENT_TIERS,
    assert_verifier_readiness,
    codex_preflight,
    judgment_pairs_at_or_above,
    judgment_strength,
    judgment_tiers,
    read_runtime_contract,
    record_launch,
    require_protected_launch_context,
    resolve_codex_pair,
    resolve_judgment_route,
)
from tools.lifecycle_paths import canonical_ref
from tools.protected_runtime_record import produce_record


class FreshThreadServer(FreshAppServer, AppServer):
    """Use the owned stdio transport with the existing thread/native reader."""


def _capacity_limits(envelope: Mapping[str, Any]) -> Any:
    from tools.protected_workspace import DEFAULT_CAPACITY_LIMITS, scratch

    values = envelope.get("capacity_limits")
    if values is None:
        return DEFAULT_CAPACITY_LIMITS
    if not isinstance(values, Mapping):
        raise ValueError("PROTECTED_CAPACITY_LIMITS_INVALID")
    try:
        return scratch.CapacityLimits(**values)
    except (TypeError, scratch.ScratchWorkspaceSafetyError) as error:
        raise ValueError(f"PROTECTED_CAPACITY_LIMITS_INVALID: {error}") from error


def _write(path: Path, value: Any) -> None:
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")


def require_external_outputs(
    metadata: Mapping[str, Any], context: Path, log: Path
) -> None:
    """Host publication cannot turn the source's read-only policy into a bypass."""
    from tools.protected_workspace import assert_external_paths

    request = metadata["protected_dispatch"]
    root = Path(request["root"]).resolve()
    paths = {
        "context": context,
        "log": log,
        "calls": Path(metadata["calls"]),
        "native": Path(metadata["record"]),
    }
    assert_external_paths(root, paths)
    if any(path.is_symlink() for path in paths.values()):
        raise ValueError("PROTECTED_OUTPUT_SCOPE: symlink output refused")
    outputs = [
        path.resolve()
        for path in (context, log, Path(metadata["calls"]), Path(metadata["record"]))
    ]
    if len(set(outputs)) != len(outputs):
        raise ValueError("PROTECTED_OUTPUT_SCOPE: host output paths must be distinct")


def _collections(metadata: Mapping[str, Any]) -> list[dict[str, Any]]:
    if "terminal_owner" in metadata:
        return [
            json.loads(Path(p).read_text())
            for p in metadata["terminal_owner"]["collected"]
        ]
    if metadata.get("before_verifier"):
        ready = json.loads(Path(metadata["before_verifier"]).read_text())
        if isinstance(ready.get("collection"), dict):
            return [ready["collection"]]
    envelope = metadata["protected_dispatch"]["envelope"]
    paths = envelope.get("collections", [envelope.get("collection")])
    if (
        not isinstance(paths, list)
        or not paths
        or any(not isinstance(p, str) for p in paths)
    ):
        raise ValueError(
            "PROTECTED_COLLECTION_REQUIRED: exact collected writer evidence is missing"
        )
    return [json.loads(Path(p).read_text()) for p in paths]


class AdmissionBroker:
    """Bind admission to the actual fresh thread; never accept a receipt from the model."""

    def __init__(self, metadata: dict[str, Any], workspace: Any) -> None:
        self.metadata = metadata
        self.workspace = workspace
        self.thread_id: str | None = None
        self.native: Path | None = None
        self.admission: dict[str, Any] | None = None
        self.recovery = None
        if "outcome_measurement_recovery" in metadata:
            from tools.outcome_measurement_recovery import RecoveryPolicy

            self.recovery = RecoveryPolicy(metadata)
        self.collected = _collections(metadata)
        request = metadata["protected_dispatch"]
        self.cards = None
        invocation = request["instruction"].split()
        if invocation[:1] == ["/impl-verify"] and len(invocation) == 3:
            from tools import report_preflight
            from tools.lifecycle_paths import (
                blob_at,
                committed_physical_path,
                physical_path,
                read_artifact,
            )

            guide_path, report_path = invocation[1:]
            source_paths = request.get("source_paths")
            if source_paths is not None and not {guide_path, report_path}.issubset(
                source_paths
            ):
                raise ValueError("PROTECTED_VERIFY_SOURCE_UNBOUND")
            root = Path(request["root"])
            head = request["expected_base"]
            guide_text = blob_at(
                root, head, committed_physical_path(root, head, guide_path)
            ).decode("utf-8")
            report_text = read_artifact(
                root, physical_path(root, report_path), encoding="utf-8"
            )
            guard = report_preflight._guard()
            artifact, _ = guard._artifact_from_text(report_path, report_text)
            attempted_refs = guard.effective_attempted_cards(artifact, committed=True)
            self.cards = sorted(ref.rsplit("#", 1)[-1] for ref in attempted_refs)
            if not self.cards:
                raise ValueError("PROTECTED_CARD_EVIDENCE_REQUIRED")
            canonical = canonical_ref
            if {canonical(ref.rpartition("#")[0]) for ref in attempted_refs} != {
                canonical(guide_path)
            }:
                raise ValueError("PROTECTED_VERIFY_GUIDE_MISMATCH")
            named = request["envelope"].get("attempted_cards")
            if named is not None and sorted(named) != self.cards:
                raise ValueError("PROTECTED_CARD_SUBSET_DISAGREES")
            envelope = request["envelope"]
            if envelope.get("task_class") == "independent verification":
                from tools.wave_driver import judgment_tier_fields

                derived = judgment_tier_fields(guide_text, self.cards)
                missing = [field for field in derived if envelope.get(field) is None]
                if missing:
                    values = ", ".join(
                        f"{field}={value!r}" for field, value in derived.items()
                    )
                    raise ValueError(f"PROTECTED_REASONING_TIER_REQUIRED: add {values}")
                supplied = {field: envelope[field] for field in derived}
                if supplied != derived:
                    expected = ", ".join(
                        f"{field}={value!r}" for field, value in derived.items()
                    )
                    actual = ", ".join(
                        f"{field}={value!r}" for field, value in supplied.items()
                    )
                    raise ValueError(
                        "PROTECTED_REASONING_TIER_MISMATCH: "
                        f"expected {expected}; supplied {actual}"
                    )
        # Check the complete union before a paid thread exists.
        round_evidence.admitted_probe(
            Path(request["root"]),
            self.collected,
            request["expected_base"],
            required_cards=self.cards,
        )

    def started(self, identity: str, native: str) -> None:
        self.thread_id, self.native = identity, Path(native)

    def admit(self) -> dict[str, Any]:
        if self.admission is not None:
            return self.admission
        if self.native is None or self.thread_id is None:
            raise ValueError("PROTECTED_NATIVE_THREAD_MISSING")
        request = self.metadata["protected_dispatch"]
        root = Path(request["root"])
        state = round_evidence.admitted_state(
            root,
            self.collected,
            "codex",
            self.native,
            self.thread_id,
            self.thread_id,
            self.metadata["orchestrator_runtime"],
            required_cards=self.cards,
        )
        if state["no_history_run_id"] != self.thread_id:
            raise ValueError("PROTECTED_NATIVE_THREAD_MISMATCH")
        if state["expected_base"] != request["expected_base"]:
            raise ValueError("PROTECTED_NATIVE_HEAD_MISMATCH")
        envelope = request["envelope"]
        if (state["verifier_resolved_model"], state["verifier_resolved_effort"]) != (
            envelope["model"],
            envelope["effort"],
        ):
            raise ValueError("PROTECTED_NATIVE_PAIR_MISMATCH")
        record = produce_record(
            "codex",
            self.native,
            state,
            dispatch_calls_path=Path(self.metadata["calls"]),
            judgment_context=self.metadata,
        )
        self.workspace.mark_admitted(execution_owner=self.thread_id)
        self.workspace.save_evidence("admission.json", json.loads(record))
        from tools.report_preflight import protected_envelope_value

        self.admission = {
            "state": state,
            "record": json.loads(record),
            "report_envelope": protected_envelope_value(json.loads(record), root=root),
        }
        return self.admission

    def request(self, method: str, params: Mapping[str, Any]) -> dict[str, Any]:
        if method != "item/tool/call" or params.get("threadId") != self.thread_id:
            raise ValueError("PROTECTED_TOOL_THREAD_MISMATCH")
        arguments = params.get("arguments")
        if not isinstance(arguments, dict):
            raise ValueError("PROTECTED_TOOL_ARGUMENTS_INVALID")
        try:
            if params.get("tool") == "plumbrule_admission":
                if arguments:
                    raise ValueError("PROTECTED_ADMISSION_TAKES_NO_ARGUMENTS")
                result = self.admit()
            elif (
                self.recovery is not None
                and params.get("tool") == "plumbrule_recovery_authorize"
            ):
                if (
                    self.admission is None
                    or self.native is None
                    or self.thread_id is None
                ):
                    raise ValueError("PROTECTED_ADMISSION_REQUIRED")
                call_id = params.get("callId")
                if not isinstance(call_id, str) or not call_id:
                    raise ValueError("PROTECTED_NATIVE_CALL_ID_REQUIRED")
                result = self.recovery.authorize(
                    self.thread_id, self.native, arguments, call_id
                )
            else:
                if self.admission is None and arguments.get("action") != "save-report":
                    raise ValueError("PROTECTED_ADMISSION_REQUIRED")
                if self.recovery is not None:
                    action = arguments.get("action")
                    if action == "run-measurement":
                        assert self.thread_id is not None
                        self.recovery.before_measurement(self.thread_id, arguments)
                    elif action not in {"save-report", "audit"}:
                        raise ValueError(
                            "OUTCOME_RECOVERY_REQUIRES_EXACT_SINGLE_READING"
                        )
                result = self.workspace.handle(str(params.get("tool")), arguments)
            success = True
        except (ValueError, OSError, KeyError, TypeError) as error:
            result, success = {"error": str(error)}, False
        return {
            "contentItems": [{"type": "inputText", "text": json.dumps(result)}],
            "success": success,
        }


ADMISSION_TOOL = {
    "type": "function",
    "name": "plumbrule_admission",
    "description": "Establish protected admission from this fresh thread's native rollout and the bound terminal writer union. Call before semantic reading. No caller receipts accepted.",
    "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
}


def protected_pair(
    metadata: Mapping[str, Any],
    catalogue: Mapping[str, Any],
    model: str | None,
    effort: str | None,
) -> tuple[str, str]:
    """Preserve a supplied stronger owner; resolve missing coordinates as one pair."""
    envelope = metadata["protected_dispatch"]["envelope"]
    if envelope.get("task_class") == "independent verification" and any(
        envelope.get(field) is None
        for field in ("reasoning_tier", "required_reasoning_tier")
    ):
        raise ValueError(
            "PROTECTED_REASONING_TIER_REQUIRED: independent verification needs "
            "reasoning_tier and required_reasoning_tier"
        )
    if (model is None) != (effort is None):
        raise ValueError("PROTECTED_PAIR_INCOMPLETE: model and effort resolve together")
    named = (envelope.get("model"), envelope.get("effort"))
    if any(named) and not all(named):
        raise ValueError("PROTECTED_PAIR_INCOMPLETE: envelope names a partial pair")
    if model is not None and all(named) and (model, effort) != named:
        raise ValueError("PROTECTED_PAIR_DISAGREES: launch differs from required owner")
    supplied = (model, effort) if model is not None else named if all(named) else None
    tiers = judgment_tiers(envelope, "high")
    profile = envelope.get("start_profile", "default")
    if (
        any(tier not in JUDGMENT_TIERS for tier in tiers)
        or profile not in JUDGMENT_PROFILES
    ):
        raise ValueError("PROTECTED_REASONING_FLOOR_INVALID")
    floor = max(
        (resolve_judgment_route("codex", str(tier), str(profile)) for tier in tiers),
        key=judgment_strength,
    )
    if supplied is None:
        return resolve_codex_pair(*floor, catalogue)
    # Availability is checked for the requested pair itself, never replaced by
    # another model merely because another rung is reachable.
    codex_preflight(
        str(catalogue["runtime"]["version"]),
        catalogue,
        str(supplied[0]),
        str(supplied[1]),
    )
    allowed = judgment_pairs_at_or_above(
        "codex", floor, read_runtime_contract(), catalogue=catalogue
    )
    if supplied not in allowed:
        raise ValueError(
            "PROTECTED_REASONING_FLOOR: requested owner is below the required calibrated pair"
        )
    return str(supplied[0]), str(supplied[1])


def launch(args: argparse.Namespace, argv: list[str]) -> int:
    """One process supplies fresh catalogue, preflight, generated payload and dispatch."""
    from tools.protected_workspace import (
        DYNAMIC_TOOLS,
        PROMPT_BRIDGE,
        ProtectedWorkspace,
    )
    from tools.codex_runtime import require_turn_input

    if args.socket is not None:
        raise ValueError(
            "CODEX_RUNTIME_IDENTITY_UNAVAILABLE: protected dispatch owns a fresh app-server; an existing socket cannot attest its executable"
        )
    context = args.launch_context.resolve()
    metadata = dict(
        require_protected_launch_context(
            context, args.orchestrator_runtime, execution_runtime="codex"
        )
    )
    request = metadata["protected_dispatch"]
    root = Path(request["root"]).resolve()
    if args.cd.resolve() != root:
        raise ValueError("PROTECTED_CWD_MISMATCH")
    require_external_outputs(metadata, args.launch_context, args.log)
    if args.sandbox not in {None, "read-only"}:
        raise ValueError(
            "PROTECTED_SANDBOX_DISAGREES: verification pins --sandbox read-only"
        )
    if args.enable or args.config:
        raise ValueError(
            "PROTECTED_CHILDREN_REFUSED: operator child/config overrides are outside generated protected dispatch"
        )
    try:
        static_payload, _ = context_packet.protected_payload(request)
    except context_packet.PacketRefused as error:
        raise ValueError(str(error)) from error
    require_turn_input(static_payload.decode("utf-8"))
    # A supplied payload is still checked in full, before allocating runtime or evidence.
    if (
        args.prompt is not None
        or args.prompt_file is not None
        or args.payload_binding is not None
    ):
        from tools.codex_thread import protected_dispatch_prompt

        static_prompt, _ = protected_dispatch_prompt(
            launch_context=context,
            prompt=args.prompt,
            prompt_file=args.prompt_file,
            binding_file=args.payload_binding,
            reserve_hunt=False,
        )
        require_turn_input(static_prompt)
    else:
        assert_verifier_readiness(metadata)
    if args.log.exists() or Path(metadata["calls"]).exists():
        raise ValueError(
            "PROTECTED_LAUNCH_EXISTS: collect a completed launch with --collect-native; "
            "keep aborted, failed or unknown evidence and start a fresh protected "
            "verification on the same implementation report with a new launch context"
        )
    envelope = request["envelope"]
    limits = _capacity_limits(envelope)
    workspace = ProtectedWorkspace(
        root, request["expected_base"], capacity_limits=limits
    )
    capacity = workspace.capacity_readiness(limits)
    broker = AdmissionBroker(metadata, workspace)
    with (
        args.log.open("x", encoding="utf-8") as log,
        closing(FreshThreadServer(None, args.timeout, log)) as client,
    ):
        client.initialize()
        catalogue = client.collect_catalogue()
        runtime = client.runtime_identity()
        require_catalogue_runtime(catalogue, runtime)
        model, effort = protected_pair(metadata, catalogue, args.model, args.effort)
        codex_preflight(runtime["version"], catalogue, model, effort)
        envelope["model"], envelope["effort"] = model, effort
        readiness = workspace.readiness(Path(runtime["binary"]))
        readiness.update(
            capacity_limits=limits.as_dict(),
            estimate_bytes=capacity["estimate_bytes"],
            free_bytes=capacity["free_bytes"],
        )
        (workspace.evidence_dir / "readiness.json").write_text(
            json.dumps(readiness, indent=2) + "\n", encoding="utf-8"
        )
        assert_verifier_readiness(metadata, reserve_hunt=True)
        live_catalogue = workspace.evidence_dir / "catalogue.json"
        _write(live_catalogue, catalogue)
        metadata["catalogue"] = str(live_catalogue)
        envelope["protected_execution"] = {
            "route": "fresh-app-server-stdio",
            "evidence_directory": str(workspace.evidence_dir),
            "instructions": "First call plumbrule_admission with no arguments. Use its native record and state in the report. "
            + PROMPT_BRIDGE,
        }
        payload, binding = context_packet.protected_payload(request)
        require_turn_input(payload.decode("utf-8"))
        _write(workspace.evidence_dir / "binding.json", binding)
        (workspace.evidence_dir / "prompt.txt").write_bytes(payload)
        context.write_text(json.dumps(metadata, indent=2) + "\n")
        recorded = probe_argv(argv, model, effort, "read-only")
        import sys

        record_launch(
            context,
            [
                sys.executable,
                str(Path(__file__).with_name("codex_thread.py")),
                *recorded,
            ],
            route="app-server",
            task_class="verification",
            orchestrator_runtime=args.orchestrator_runtime,
            dispatch_payload_binding=binding,
            runtime_identity=runtime,
            catalogue=catalogue,
        )
        client.on_request = broker.request
        dynamic_tools = [ADMISSION_TOOL, *DYNAMIC_TOOLS]
        if broker.recovery is not None:
            from tools.outcome_measurement_recovery import AUTHORIZE_SCHEMA

            dynamic_tools.append(AUTHORIZE_SCHEMA)
        result, code = run_thread(
            client,
            cwd=root,
            model=model,
            effort=effort,
            sandbox="read-only",
            prompt=payload.decode(),
            dynamic_tools=dynamic_tools,
            on_started=broker.started,
        )
        bind_verifier_native(context, result)
        # A completed transport alone is not admission or successful verification.
        result["protected_evidence"] = str(workspace.evidence_dir)
        result["admission_established"] = broker.admission is not None
        print(json.dumps(result), flush=True)
        return code
