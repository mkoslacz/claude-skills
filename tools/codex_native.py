"""Native Codex transport helpers for the existing wave/evidence pipeline.

Capabilities come from the host's exposed tool schema, never CLI model/list.
The binding is ephemeral input, re-read against parent and child runtime logs on
every use. It is not lifecycle state or an agent-authored execution receipt.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import re
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Any, cast

SCHEMA = "codex-native-capabilities-v1"
BINDING = "codex-native-binding-v1"
TOOL = "collaboration.spawn_agent"


def refuse(reason: str) -> ValueError:
    return ValueError(f"CODEX_NATIVE_EVIDENCE: {reason}")


class RolloutReadError(ValueError):
    pass


def rollout_source(path: Path) -> Path:
    try:
        path.lstat()
    except FileNotFoundError:
        if path.name.endswith(".jsonl"):
            sibling = path.with_name(path.name + ".zst")
            if sibling.is_file() and not sibling.is_symlink():
                return sibling
    return path


def read_rollout_bytes(path: Path, *, source: Path | None = None) -> bytes:
    source = rollout_source(path) if source is None else source
    data = source.read_bytes()
    if source == path:
        return data
    try:
        zstd = importlib.import_module("compression.zstd")
    except ImportError as error:
        raise RolloutReadError(
            f"compression.zstd is unavailable for compressed rollout sibling {source}"
        ) from error
    try:
        return cast(bytes, zstd.decompress(data))
    except Exception as error:
        raise RolloutReadError(
            f"corrupt compressed rollout sibling: {source}"
        ) from error


def rows(path: Path) -> list[dict[str, Any]]:
    try:
        text = read_rollout_bytes(path).decode()
        try:
            value = json.loads(text)
            data = value if isinstance(value, list) else [value]
        except json.JSONDecodeError:
            data = [json.loads(line) for line in text.splitlines() if line.strip()]
    except RolloutReadError as error:
        raise refuse(str(error)) from error
    except (OSError, ValueError) as error:
        raise refuse(f"cannot read runtime record {path}") from error
    if not data or any(not isinstance(row, dict) for row in data):
        raise refuse(f"invalid runtime record {path}")
    return data


def final_message(path: Path) -> str | None:
    """Return the last assistant message recorded in a native child rollout."""
    messages: list[str] = []
    for row in rows(path):
        payload = row.get("payload")
        if not isinstance(payload, Mapping):
            continue
        if row.get("type") == "event_msg":
            value = payload.get("last_agent_message")
            if isinstance(value, str) and value:
                messages.append(value)
        if row.get("type") != "response_item":
            continue
        if payload.get("role") != "assistant" or payload.get("type") not in {
            "message",
            "agent_message",
        }:
            continue
        content = payload.get("content")
        if isinstance(content, str) and content:
            messages.append(content)
        elif isinstance(content, list):
            text = "\n".join(
                str(part["text"])
                for part in content
                if isinstance(part, Mapping)
                and part.get("type") in {"output_text", "text"}
                and isinstance(part.get("text"), str)
            )
            if text:
                messages.append(text)
    return messages[-1] if messages else None


def meta(records: list[dict[str, Any]]) -> dict[str, Any]:
    found = [r.get("payload") for r in records if r.get("type") == "session_meta"]
    if len(found) != 1 or not isinstance(found[0], dict) or not found[0].get("id"):
        raise refuse("runtime record has no unique session identity")
    return found[0]


_SPAWN_AGENT_MODEL_LINE = re.compile(
    r"^\s*-\s+`([^`]+)`\s*:.*?Reasoning efforts:\s*([^.\n]+)",
    re.MULTILINE,
)


def _spawn_agent_descriptions(records: list[dict[str, Any]]) -> list[str]:
    descriptions: list[str] = []
    for row in records:
        if row.get("type") != "response_item":
            continue
        payload = row.get("payload")
        if not isinstance(payload, Mapping):
            continue
        tools_list = payload.get("tools")
        if not isinstance(tools_list, list):
            continue
        for item in tools_list:
            if not isinstance(item, Mapping):
                continue
            name = item.get("name")
            if name in {"spawn_agent", TOOL}:
                desc = item.get("description")
                if isinstance(desc, str) and desc:
                    descriptions.append(desc)
            if item.get("type") == "namespace" and name == "collaboration":
                nested = item.get("tools")
                if isinstance(nested, list):
                    for sub in nested:
                        if (
                            isinstance(sub, Mapping)
                            and sub.get("name") == "spawn_agent"
                        ):
                            desc = sub.get("description")
                            if isinstance(desc, str) and desc:
                                descriptions.append(desc)
    return descriptions


def exposed_spawn_agent_models(records: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Parse exact per-model reasoning efforts exposed by host `collaboration.spawn_agent`."""

    models: dict[str, list[str]] = {}
    for description in _spawn_agent_descriptions(records):
        for match in _SPAWN_AGENT_MODEL_LINE.finditer(description):
            model = match.group(1).strip()
            efforts = [
                re.sub(r"\s*\([^)]*\)\s*$", "", part.strip()).strip()
                for part in match.group(2).split(",")
                if part.strip()
            ]
            efforts = [effort for effort in efforts if effort]
            if model and efforts:
                models[model] = efforts
    return models


def _validate_models_against_parent(
    declared: Mapping[str, Any], exposed: Mapping[str, list[str]]
) -> None:
    """Refuse native capabilities that contradict parent `collaboration.spawn_agent`."""

    from tools.launch_preconditions import codex_line_version

    newest_by_line: dict[str, tuple[tuple[int, ...], str]] = {}
    for model in exposed:
        parsed = codex_line_version(model)
        if parsed is None:
            continue
        line, version = parsed
        current = newest_by_line.get(line)
        if current is None or version > current[0]:
            newest_by_line[line] = (version, model)

    for model, declared_efforts in declared.items():
        if not isinstance(model, str) or model not in exposed:
            raise refuse(
                f"native capabilities declare model {model!r} not exposed by parent {TOOL}"
            )
        if not isinstance(declared_efforts, list) or declared_efforts != exposed[model]:
            raise refuse(
                f"native capabilities declare reasoning efforts {declared_efforts!r} "
                f"for {model!r}; parent {TOOL} exposes {exposed[model]!r}"
            )
        parsed = codex_line_version(model)
        if parsed is not None:
            line, version = parsed
            newest = newest_by_line.get(line)
            if newest is not None and newest[0] > version and newest[1] not in declared:
                raise refuse(
                    f"native capabilities omit newer {line!r} release {newest[1]!r} "
                    f"exposed by parent {TOOL}"
                )


def capabilities(path: Path, root: Path | None = None) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        raise refuse("native capabilities are unreadable") from error
    if (
        not isinstance(data, dict)
        or data.get("schema") != SCHEMA
        or data.get("tool") != TOOL
    ):
        raise refuse(
            "requires this host's native collaboration.spawn_agent schema, not model/list"
        )
    if (
        data.get("selectors") != ["model", "reasoning_effort"]
        or data.get("fork_turns") != "none"
    ):
        raise refuse(
            "native transport must support explicit model, reasoning_effort and fork_turns=none"
        )
    if data.get("evidence") != "parent-call-and-child-rollout":
        raise refuse(
            "parent call and child rollout evidence are required before dispatch"
        )
    for key in ("parent_record", "child_records"):
        if not isinstance(data.get(key), str) or not Path(data[key]).is_absolute():
            raise refuse(f"missing absolute {key}")
    parent_records = rows(Path(data["parent_record"]))
    parent = meta(parent_records)
    if root is not None and Path(parent.get("cwd", "")).resolve() != root.resolve():
        raise refuse("native shared workspace differs from parent cwd")
    if not Path(data["child_records"]).is_dir():
        raise refuse("child rollout directory is unavailable")
    if not isinstance(data.get("models"), dict) or not data["models"]:
        raise refuse("native accepted model/effort enumeration is missing")
    exposed = exposed_spawn_agent_models(parent_records)
    if exposed:
        _validate_models_against_parent(data["models"], exposed)
    return data


def task_name(call: Mapping[str, Any]) -> str:
    # Bind a unique runtime-visible task name to the complete generated brief,
    # coordinates, cards, base and output. No task name is reused across attempts.
    body = {key: call[key] for key in ("agent", "record", "writer_dispatch")}
    body["arguments"] = {k: v for k, v in call["arguments"].items() if k != "task_name"}
    return (
        "writer_"
        + hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:24]
    )


def _first_start_admission(
    call: Mapping[str, Any], declaration: Path, agent: str
) -> Mapping[str, Any]:
    from tools import writer_checks

    dispatch = call["writer_dispatch"]
    arguments = call["arguments"]
    path = writer_checks.ledger_path(Path(dispatch["brief"]), agent).with_suffix(
        ".start-native.jsonl"
    )
    try:
        rows = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    except (OSError, json.JSONDecodeError) as error:
        raise refuse("first start-native admission is missing or unreadable") from error
    digest = hashlib.sha256(declaration.read_bytes()).hexdigest()
    matching = [
        row
        for row in rows
        if row.get("mode") == "first"
        and row.get("decision") == "proceed"
        and row.get("declaration_sha256") == digest
        and row.get("agent") == agent
        and row.get("task_name") == arguments.get("task_name")
        and row.get("dispatch") == dispatch
        and row.get("base") == dispatch.get("base")
    ]
    if len(matching) != 1:
        raise refuse("no unique matching first start-native admission")
    return cast(Mapping[str, Any], matching[0])


def admit_workspace(
    root: Path,
    base: str,
    ownership: Mapping[str, list[str]],
    *,
    starting_agent: str | None = None,
    continuing_agent: str | None = None,
    cost_records: Mapping[str, Any] | None = None,
) -> tuple[str, ...]:
    """Admit a clean shared checkout at its base, plus declared siblings at writer start.

    The wave's cost reservation is a commit the base contains, never a pending
    path: at writer start each declared *cost_records* entry (record → event) is
    re-read from the record committed at *base*.
    """
    from tools import inner_redispatch
    from tools.launch_preconditions import ownership_errors
    from tools.round_evidence import outside_ownership
    from tools.worker_terminal_record import git_changed_paths

    if inner_redispatch._git(root, "rev-parse", "HEAD").strip() != base:
        raise ValueError(
            "CODEX_NATIVE_HEAD: shared checkout differs from expected base"
        )
    errors = ownership_errors(
        {
            f"agent-{i}": [p.rstrip("/") for p in paths]
            for i, paths in enumerate(ownership.values())
        }
    )
    scopes = list(ownership.items())
    for i, (owner, paths) in enumerate(scopes):
        for other, boundaries in scopes[i + 1 :]:
            if set(paths) - set(outside_ownership(boundaries, paths)) or set(
                boundaries
            ) - set(outside_ownership(paths, boundaries)):
                errors.append(f"overlapping ownership: {owner} and {other}")
    if errors:
        raise ValueError("CODEX_NATIVE_OWNERSHIP: " + "; ".join(errors))
    dirty = git_changed_paths(root, base)
    allowed: set[str] = set()
    if starting_agent is not None or continuing_agent is not None:
        owner = cast(
            str, starting_agent if starting_agent is not None else continuing_agent
        )
        if owner not in ownership or cost_records is None:
            raise refuse("startup requires a declared agent and cost-record baseline")
        siblings = [p for sibling, paths in scopes if sibling != owner for p in paths]
        allowed_paths = siblings
        if continuing_agent is not None:
            allowed_paths = [*ownership[owner], *siblings]
        allowed = dirty - set(outside_ownership(allowed_paths, sorted(dirty)))
    if not dirty <= allowed:
        raise refuse(
            "the shared checkout carries unrelated or altered paths: "
            + ", ".join(sorted(dirty - allowed))
        )
    for record, event in (cost_records or {}).items():
        committed = inner_redispatch._git(
            root, "show", f"{base}:{record}", optional=True
        )
        if event not in {row[8] for row in inner_redispatch._rows(committed)}:
            raise refuse("declared cost reservation is not committed at the base")
    return tuple(sorted(cost_records or {}))


def validate_call(call: Mapping[str, Any], root: Path | None = None) -> dict[str, Any]:
    if call.get("runtime") != "codex" or call.get("transport") != "native":
        raise refuse("native call must name codex/native")
    data = capabilities(Path(call["catalogue"]), root)
    args = call.get("arguments")
    if not isinstance(args, dict) or set(args) != {
        "task_name",
        "fork_turns",
        "model",
        "reasoning_effort",
        "message",
    }:
        raise refuse("native call requires exact spawn arguments")
    if args["fork_turns"] != "none" or args["task_name"] != task_name(call):
        raise refuse(
            "native task identity or fork mode differs from generated dispatch"
        )
    if call.get("launcher") != {"tool": TOOL, "parent_record": data["parent_record"]}:
        raise refuse("native launcher differs from capability evidence")
    if "argv" in call:
        raise refuse("native transport cannot carry CLI argv")
    return data


def native_launch_contract(entry: Mapping[str, Any], declared_at: str) -> str | None:
    from tools import launch_preconditions as pre

    dispatch = entry["native_call"].get("writer_dispatch", {})
    digest = entry.get("native_contract_sha256")
    if "brief" not in dispatch and digest is None:
        return None
    brief = Path(dispatch["brief"]).read_text(encoding="utf-8")
    protocol = pre._PROMPT_PROTOCOL_DIGEST.match(brief)
    if protocol is None:
        raise refuse("native brief has no bound toolkit protocol")
    toolkit = Path(brief.splitlines()[1].removeprefix("Resolved toolkit: "))
    current = pre.read_runtime_contract(toolkit)
    if digest is not None and hashlib.sha256(current.encode()).hexdigest() == digest:
        return current
    commits, contracts = pre.contract_candidates(
        toolkit, protocol[1], datetime.fromisoformat(declared_at)
    )
    if digest is None:
        if (base := dispatch.get("base")) in commits:
            return pre._toolkit_git(
                toolkit, "show", f"{base}:{pre.RUNTIME_CONTRACT_PATH}"
            ).decode()
        if len(contracts) == 1:
            return next(iter(contracts.values()))
    for text in contracts.values():
        if hashlib.sha256(text.encode()).hexdigest() == digest:
            return text
    raise refuse("no unambiguous toolkit calibration for the native launch")


def binding_records(binding: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Prove declaration → actual parent call → unique child → accepted pair/end."""
    from tools.protected_runtime_record import ADAPTERS
    from tools.launch_preconditions import resolve_codex_pair

    try:
        declaration_path = Path(binding["declaration"])
        declaration = json.loads(declaration_path.read_text())
        entries = [a for a in declaration["agents"] if a["agent"] == binding["agent"]]
        if len(entries) != 1:
            raise refuse("binding has no unique declared agent")
        entry = entries[0]
        call = entry["native_call"]
        data = validate_call(call)
        args = call["arguments"]
        contract = native_launch_contract(entry, declaration.get("declared_at", ""))
        retry = call.get("routing_retry")
        if retry is not None:
            from tools.delegated_routing import RoutingRefusal, codex_retry

            scope = call.get("writer_dispatch", {}).get("test_scope", {})
            cards = scope.get("cards", []) if isinstance(scope, Mapping) else []
            try:
                *_, retry_model, retry_effort = codex_retry(
                    tier=entry["assigned_tier"],
                    profile=entry["start_profile"],
                    cards=cards,
                    retry=retry,
                    catalogue=data,
                    contract=contract,
                )
            except RoutingRefusal as error:
                raise refuse(str(error)) from error
            resolved = (retry_model, retry_effort)
        else:
            resolved = resolve_codex_pair(
                entry["assigned_tier"],
                entry["start_profile"],
                data,
                transport="native",
                contract=contract,
            )
        if resolved != (
            entry["declared_model"],
            entry["declared_effort"],
        ) or resolved != (args["model"], args["reasoning_effort"]):
            raise refuse("declared pair differs from native tier/profile resolution")
        parent_rows = rows(Path(data["parent_record"]))
        parent = meta(parent_rows)
        matches = []
        for row in parent_rows:
            payload = row.get("payload", {})
            if (
                row.get("type") != "response_item"
                or payload.get("type") != "function_call"
                or payload.get("namespace") != "collaboration"
                or payload.get("name") != "spawn_agent"
            ):
                continue
            actual = json.loads(payload["arguments"])
            if actual.get("task_name") == args["task_name"]:
                matches.append((row, actual))
        if len(matches) != 1:
            raise refuse("no unique actual spawn_agent call for declared task")
        launch, actual = matches[0]
        for key in ("task_name", "fork_turns", "model", "reasoning_effort"):
            if actual.get(key) != args[key]:
                raise refuse(f"actual spawn {key} differs from declaration")
        # Desktop encrypts message bodies at rest. Do not claim to decrypt or
        # compare those bytes: the visible generated task identity binds the
        # admitted brief, while selectors are independently visible in both logs.
        message = actual.get("message")
        if message != args["message"] and not (
            isinstance(message, str) and message.startswith("gAAAAA")
        ):
            raise refuse(
                "actual spawn message differs from generated brief instruction"
            )
        issued = datetime.fromisoformat(launch["timestamp"].replace("Z", "+00:00"))
        declared = datetime.fromisoformat(declaration["declared_at"])
        if declared >= issued or declaration_path.stat().st_mtime > issued.timestamp():
            raise refuse("declaration was not written before native launch")
        outputs = [
            r["payload"]
            for r in parent_rows
            if r.get("type") == "response_item"
            and r.get("payload", {}).get("type") == "function_call_output"
            and r["payload"].get("call_id") == launch["payload"].get("call_id")
        ]
        if len(outputs) != 1:
            raise refuse("actual spawn has no unique runtime return")
        returned = json.loads(outputs[0]["output"])
        child_path = Path(binding["child_record"])
        if not child_path.resolve().is_relative_to(
            Path(data["child_records"]).resolve()
        ):
            raise refuse("child record is outside declared native evidence directory")
        child_rows = rows(child_path)
        child = meta(child_rows)
        child_git = child.get("git")
        if (
            not isinstance(child_git, Mapping)
            or child_git.get("commit_hash") != call["writer_dispatch"]["base"]
        ):
            raise refuse("child started HEAD differs from the declared writer base")
        if (
            child.get("parent_thread_id") != parent["id"]
            or child.get("agent_path") != returned.get("task_name")
            or not str(child.get("agent_path", "")).endswith("/" + args["task_name"])
        ):
            raise refuse("child does not prove parent and returned task identity")
        if child["id"] == parent["id"] or child.get("forked_from_id"):
            raise refuse("writer must be a fresh child with fork_turns=none")
        if Path(child.get("cwd", "")).resolve() != Path(parent["cwd"]).resolve():
            raise refuse("child workspace differs from the admitted shared workspace")
        contexts = [r["payload"] for r in child_rows if r.get("type") == "turn_context"]
        if not contexts or any(
            (c.get("model"), c.get("effort"))
            != (entry["declared_model"], entry["declared_effort"])
            for c in contexts
        ):
            raise refuse("child accepted model/effort differs from declaration")
        events = [
            r.get("payload", {}) for r in child_rows if r.get("type") == "event_msg"
        ]
        started_turns = [
            e.get("turn_id")
            for e in events
            if e.get("type") == "task_started" and isinstance(e.get("turn_id"), str)
        ]
        non_compact = [
            c.get("turn_id")
            for c in contexts
            if not str(c.get("turn_id") or "").startswith("auto-compact-")
        ]
        context_turns = list(dict.fromkeys(non_compact))
        if len(context_turns) != 1 or (
            started_turns and set(started_turns) != set(context_turns)
        ):
            raise refuse("native writer was resumed; a fresh declaration is required")
        turn = context_turns[0]
        terminals = [
            e
            for e in events
            if e.get("type") in {"task_complete", "turn_aborted"}
            and e.get("turn_id") == turn
        ]
        if (
            not turn
            or not terminals
            or events[-1].get("type") not in {"task_complete", "turn_aborted"}
        ):
            raise refuse("native writer has no terminal event for its accepted turn")
        if any(
            r.get("payload", {}).get("name") in {"spawn_agent", "followup_task"}
            for r in child_rows
        ):
            raise refuse("writer launched uncollected descendants")
        first_admission = _first_start_admission(
            call, declaration_path, str(binding["agent"])
        )
        terminal_rows = [
            row
            for row in child_rows
            if row.get("type") == "event_msg"
            and isinstance(row.get("payload"), Mapping)
            and row["payload"].get("type") in {"task_complete", "turn_aborted"}
            and row["payload"].get("turn_id") == turn
        ]
        try:
            admitted_at = datetime.fromisoformat(
                str(first_admission["time"]).replace("Z", "+00:00")
            )
            terminal_at = datetime.fromisoformat(
                str(terminal_rows[-1]["timestamp"]).replace("Z", "+00:00")
            )
        except (IndexError, KeyError, ValueError) as error:
            raise refuse("first start-native admission has no bounded time") from error
        if not issued <= admitted_at <= terminal_at:
            raise refuse(
                "first start-native admission time lies outside the native child's spawn-to-terminal window"
            )
        launch_values = ADAPTERS["codex"].launch_coordinates(child_path)
        if (
            datetime.fromisoformat(
                str(launch_values["issued_at"]).replace("Z", "+00:00")
            )
            < issued
        ):
            raise refuse("child record predates the actual launch")
        return child_rows
    except (KeyError, TypeError, OSError, json.JSONDecodeError) as error:
        raise refuse(f"incomplete native binding: {error}") from error


def bind(declaration: Path, agent: str, child: Path) -> dict[str, Any]:
    payload = {
        "schema": BINDING,
        "declaration": str(declaration.resolve()),
        "agent": agent,
        "child_record": str(child.resolve()),
    }
    binding_records(payload)
    declared = json.loads(declaration.read_text())
    call = next(a["native_call"] for a in declared["agents"] if a["agent"] == agent)
    dispatch = call.get("writer_dispatch")
    scope = dispatch.get("test_scope") if isinstance(dispatch, Mapping) else None
    cards = scope.get("cards") if isinstance(scope, Mapping) else None
    if (
        not isinstance(cards, list)
        or not cards
        or not all(isinstance(card, str) and card for card in cards)
    ):
        raise refuse("declared writer scope has no cards for record metadata")
    record = Path(call["record"])
    sidecar = record.with_suffix(".meta.json")
    created: list[Path] = []
    try:
        with record.open("x", encoding="utf-8") as stream:
            created.append(record)
            json.dump(payload, stream, sort_keys=True)
        with sidecar.open("x", encoding="utf-8") as stream:
            created.append(sidecar)
            json.dump(
                {
                    "description": ", ".join(cards),
                    "native_child_record": str(child.resolve()),
                },
                stream,
                sort_keys=True,
            )
    except BaseException:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return payload
