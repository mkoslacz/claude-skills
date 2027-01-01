#!/usr/bin/env python3
"""Launch every delegated Codex agent in one guide wave, then close that wave.

The bare-flag invocation launches: it owns only ephemeral launch material and
detached worktrees, and re-measuring what an agent returned stays the
orchestrator's own work.  The ``close`` subcommand runs the closing half in one
ordered, fail-on-first-failure pass — producing commit, tree equality,
cherry-pick, and then, as a second ``close --integration`` invocation, the
integration capture, collection, wave gate and tier honouring.  It commits only
the producing commits it was given a message for and their cherry-picks, and it
keeps no state store: every invocation re-derives its facts from Git, the guide
and the launcher's own records.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Mapping, Sequence
from contextlib import closing, suppress
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol, TextIO

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import (
    agy_models,
    attempt_identity,
    context_packet,
    evidence_retention,
    inner_redispatch,
    lifecycle_gate_dispatch,
    round_close,
    round_evidence,
    wave_driver,
    tier_honouring as tier,
)
from tools.codex_thread import AppServer, DaemonError, control_socket, run_thread
from tools.launch_preconditions import (
    ADMISSION_MISSING,
    ADMISSION_STEP,
    admission_breaches,
    bind_launch_calibration,
    codex_launch_calibration,
    codex_preflight,
    installed_codex_version,
    installed_cli_observation,
    parse_skip_declarations,
    read_runtime_contract,
    resolve_codex_pair,
    resolved_codex_path,
)
from tools.protected_runtime_record import ADAPTERS
from tools.refusal_route import STRAY_FILE

FULL_SHA = re.compile(r"[0-9a-f]{40}\Z")
TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
CLIENT = Path(__file__).with_name("codex_thread.py").resolve()


class CodexWaveError(ValueError):
    """The guide, repository, or daemon cannot establish a launchable wave."""


class RequestClient(Protocol):
    """The one App Server operation model catalogue collection needs."""

    def request(self, method: str, params: Mapping[str, Any]) -> Mapping[str, Any]: ...


@dataclass(frozen=True)
class WaveAgent:
    """One shared-reader plan row, its plan bullet, and its place in the wave.

    ``position`` is 1-based and read from the *whole* wave, never from a narrowed
    ``--cards`` subset, so the worktree, record and log a repair of one agent
    uses are the ones the whole-wave launch gave that same agent.
    """

    plan: tier.PlanAgent
    entry: str
    position: int


@dataclass(frozen=True)
class PreparedAgent:
    """One agent after pair resolution and pre-dispatch materialization."""

    wave_agent: WaveAgent
    worktree: Path
    context: Path
    record: Path
    log: Path
    model: str
    effort: str
    sandbox: str
    prompt: str
    argv: tuple[str, ...]
    service_tier: str | None = None


@dataclass(frozen=True)
class PreparedWave:
    """The complete declared wave handed to the concurrent launch step."""

    guide: Path
    wave: int
    base: str
    catalogue: Path
    calls: Path
    declaration: Path
    agents: tuple[PreparedAgent, ...]


def read_wave_agents(
    guide: str, wave: int, cards: Sequence[str] | None = None
) -> tuple[WaveAgent, ...]:
    """Read one wave through ``tier_honouring``'s sole agent-line reader.

    *cards* narrows both agents and their assigned cards through the
    ``round_evidence.wave_card_subset`` selector a declaration and a collection
    already read, never a second selector here; a card no agent owns is refused
    there, by name. ``None`` keeps the whole wave, as does a subset naming every
    card of it. The completeness check below runs on the whole wave first: a repair
    narrows a wave that reads completely, it does not excuse one that does not.
    """

    if wave < 1:
        raise CodexWaveError("CODEX_WAVE_NUMBER: wave must be positive")
    plan = tier.plan_section(guide)
    entries = [
        entry for number, entry in tier._agent_entries_by_wave(plan) if number == wave
    ]
    agents = {
        agent.name: agent for agent in tier.read_plan(guide) if agent.wave == wave
    }
    result: list[WaveAgent] = []
    for position, entry in enumerate(entries, start=1):
        name = tier.AGENT_NAME.match(entry)
        if name is None:
            raise CodexWaveError(
                f"CODEX_WAVE_AGENT_UNREADABLE: wave {wave} has an unnamed agent"
            )
        normalized = " ".join(name.group(1).split())
        agent = agents.get(normalized)
        if agent is None:
            raise CodexWaveError(
                f"CODEX_WAVE_AGENT_UNREADABLE: {normalized} is absent from the shared plan reading"
            )
        if agent.assigned_tier is None or not agent.cards:
            raise CodexWaveError(
                f"CODEX_WAVE_AGENT_UNREADABLE: {normalized} has no tier or cards"
            )
        result.append(WaveAgent(agent, entry, position))
    if not result or len(result) != len(agents):
        raise CodexWaveError(
            f"CODEX_WAVE_EMPTY: guide has no complete agents in wave {wave}"
        )
    if cards is None:
        return tuple(result)
    try:
        selected = {
            agent.name: agent
            for agent in round_evidence.wave_card_subset(
                [wave_agent.plan for wave_agent in result], cards, wave
            )
        }
    except round_evidence.RoundEvidenceError as error:
        raise CodexWaveError(f"CODEX_WAVE_CARDS: {error}") from error
    return tuple(
        replace(agent, plan=selected[agent.plan.name])
        for agent in result
        if agent.plan.name in selected
    )


def parse_cards(value: str | None) -> tuple[str, ...] | None:
    """Read the comma-separated ``--cards`` value; absent stays the whole wave."""

    if value is None:
        return None
    cards = tuple(card.strip() for card in value.split(",") if card.strip())
    if not cards:
        raise CodexWaveError("CODEX_WAVE_CARDS: --cards names no card")
    return cards


def read_model_catalogue(client: RequestClient) -> dict[str, Any]:
    """Collect one live, fully paginated ``model/list`` catalogue."""

    rows: list[Mapping[str, Any]] = []
    first: dict[str, Any] | None = None
    cursor: str | None = None
    seen: set[str] = set()
    while True:
        params: dict[str, Any] = {} if cursor is None else {"cursor": cursor}
        page = client.request("model/list", params)
        if first is None:
            first = dict(page)
        data = page.get("data")
        if not isinstance(data, list) or any(
            not isinstance(row, Mapping) for row in data
        ):
            raise CodexWaveError("CODEX_WAVE_CATALOGUE: model/list data is unreadable")
        rows.extend(data)
        next_cursor = page.get("nextCursor")
        if next_cursor is None:
            break
        if not isinstance(next_cursor, str) or not next_cursor or next_cursor in seen:
            raise CodexWaveError(
                "CODEX_WAVE_CATALOGUE: model/list pagination is unreadable"
            )
        seen.add(next_cursor)
        cursor = next_cursor
    assert first is not None
    first["data"] = [dict(row) for row in rows]
    first["nextCursor"] = None
    return first


def read_live_catalogue(path: Path, timeout: float) -> dict[str, Any]:
    """Read the active account catalogue once for this invocation."""

    with closing(AppServer(path, timeout)) as client:
        client.initialize()
        return read_model_catalogue(client)


def _git(root: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", *arguments], cwd=root, capture_output=True, text=True, check=False
    )
    if result.returncode:
        raise CodexWaveError(
            f"CODEX_WAVE_GIT: git {arguments[0]} refused: {result.stderr.strip()}"
        )
    return result.stdout.strip()


def _validate_source(root: Path, base: str) -> None:
    if FULL_SHA.fullmatch(base) is None:
        raise CodexWaveError("CODEX_WAVE_BASE: base must be a full lowercase SHA")
    _git(root, "cat-file", "-e", f"{base}^{{commit}}")
    head = _git(root, "rev-parse", "HEAD")
    if head != base:
        raise CodexWaveError(f"CODEX_WAVE_BASE: expected {base}, HEAD is {head}")
    status = _git(root, "status", "--porcelain")
    if status:
        raise CodexWaveError(
            f"CODEX_WAVE_DIRTY: primary checkout is not clean: {status.splitlines()[0]}; "
            f"{STRAY_FILE}, commit the rest"
        )


def _require_reservation(
    root: Path,
    guide: Path,
    wave: int,
    agents: Sequence[WaveAgent],
    base: str,
    execution_budget: Mapping[str, Any] | None,
) -> None:
    """A budgeted wave launches only from its own committed reservation.

    The reservation is a commit before the wave base (`inner_redispatch.py
    --reserve`, or `wave_driver.py prepare`), and the briefs are rendered at it.
    """
    if execution_budget is not None or inner_redispatch.requires_budget(
        inner_redispatch.read_guide_identity(guide)
    ):
        names = [agent.plan.name for agent in agents]
        try:
            inner_redispatch.reserved_at(
                root,
                base,
                execution_budget,
                guide=guide.relative_to(root).as_posix(),
                wave=wave,
                agents=names,
            )
        except inner_redispatch.InnerRedispatchError:
            # A request the budget itself refuses is named by that refusal,
            # never by the reservation it could not have made.
            inner_redispatch.admit(
                root=root,
                guide=guide,
                wave=wave,
                agents=names,
                request=execution_budget,
                reserve=False,
            )
            raise


def _agent_label(index: int) -> str:
    """The one worktree/record naming convention both halves of a wave share."""

    return f"agent-{index}"


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")


def _cut_worktree(root: Path, destination: Path, base: str) -> None:
    if destination.exists():
        raise CodexWaveError(f"CODEX_WAVE_WORKTREE_EXISTS: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    _git(root, "worktree", "add", "--detach", str(destination), base)
    evidence_retention.provision_writer_scratch(destination)
    if _git(destination, "rev-parse", "HEAD") != base:
        raise CodexWaveError(
            f"CODEX_WAVE_WORKTREE_BASE: {destination} is not at {base}"
        )
    if _git(destination, "status", "--porcelain"):
        raise CodexWaveError(f"CODEX_WAVE_WORKTREE_DIRTY: {destination}")


def _read_decisions(
    decisions: Path | None, guide_text: str, wave: int, cards: Sequence[str] | None
) -> wave_driver.Decisions | None:
    """`wave_driver`'s one decisions reader, refusing before anything is written."""

    if decisions is None:
        return None
    try:
        return wave_driver.read_decisions(decisions, guide_text, wave, cards)
    except wave_driver.WaveDriverError as error:
        raise CodexWaveError(str(error)) from error


def _read_prompts(
    prompt_files: Sequence[Path],
    agents: Sequence[WaveAgent],
    *,
    guide: Path,
    guide_text: str,
    wave: int,
    base: str,
    cards: Sequence[str] | None = None,
    verification: Path | None = None,
    measurement_repairs: str | None = None,
    decisions: wave_driver.Decisions | None = None,
) -> tuple[str, ...]:
    if len(prompt_files) != len(agents):
        raise CodexWaveError(
            "CODEX_WAVE_PROMPTS: pass one --prompt-file per agent in plan order"
        )
    try:
        prefix = context_packet.full_worker_prefix(TOOLKIT_ROOT).decode("utf-8")
    except (UnicodeDecodeError, context_packet.PacketRefused) as error:
        raise CodexWaveError(f"CODEX_WAVE_PROMPT_PREFIX: {error}") from error
    prompts = tuple(path.read_text(encoding="utf-8") for path in prompt_files)
    if any(not prompt.startswith(prefix) for prompt in prompts):
        raise CodexWaveError(
            "CODEX_WAVE_PROMPT_PREFIX: every brief must begin with full-prefix"
        )
    rendered_agents = {
        agent.plan.name: agent
        for agent in wave_driver.read_wave_agents(guide_text, wave, cards)
    }
    for agent, path, prompt in zip(agents, prompt_files, prompts, strict=True):
        call = {
            "agent": agent.plan.name,
            "writer_dispatch": wave_driver.writer_dispatch(
                rendered_agents[agent.plan.name], path, base, decisions
            ),
            "argv": ["--prompt", prompt],
        }
        try:
            wave_driver.validate_writer_call(
                guide,
                guide_text,
                wave,
                call,
                cards=cards,
                verification=verification,
                measurement_repairs=measurement_repairs,
            )
        except wave_driver.WaveDriverError as error:
            raise CodexWaveError(str(error)) from error
    return prompts


def _repair_wave_guide(
    root: Path,
    guide: Path,
    cards: Sequence[str] | None,
    verification: str | None,
    measurement_repairs: str | None,
    attempt_context: Path | None = None,
    *,
    wave: int | None = None,
    recheck_readers: bool = True,
    execution_budget: Mapping[str, Any] | None = None,
) -> str:
    """Check the exact repair feedback before inventory, worktrees or dispatch."""
    text = guide.read_text(encoding="utf-8")
    if verification is None:
        if measurement_repairs is not None or attempt_context is not None:
            raise CodexWaveError(
                "CODEX_WAVE_REPAIR: reader supplement needs verification feedback"
            )
        return text
    corrections = round_evidence.repair_dispatch_context(
        root,
        guide.relative_to(root).as_posix(),
        verification,
        measurement_repairs,
        cards,
        attempt_context,
        recheck_readers=recheck_readers,
        budget_amendments=inner_redispatch.budget_amendments(execution_budget),
    )
    text = round_evidence.effective_repair_guide(text, corrections)
    return (
        round_evidence.repair_wave_plan(text, wave, cards, verification)
        if wave is not None
        else text
    )


def prepare_wave(
    *,
    root: Path,
    guide: Path,
    wave: int,
    base: str,
    catalogue: Mapping[str, Any],
    records: Path,
    worktrees: Path,
    sandbox: str = "workspace-write",
    prompt_files: Sequence[Path] = (),
    cards: Sequence[str] | None = None,
    verification: str | None = None,
    measurement_repairs: str | None = None,
    attempt_context: Path | None = None,
    execution_budget: Mapping[str, Any] | None = None,
    decisions: Path | None = None,
    executor_choice: str | None = None,
    cycle_invocation: str | None = None,
    orchestrator_runtime: str | None = None,
    routing_retries: Mapping[str, Mapping[str, Any]] | None = None,
    service_tier: str | None = None,
) -> PreparedWave:
    """Cut N worktrees and declare N exact app-server calls before dispatch."""

    root = root.resolve()
    guide = guide.resolve()
    _validate_source(root, base)
    if verification == "none":
        verification = None
    text = guide.read_text(encoding="utf-8")
    if round_evidence.effect_first_pass_admission(
        root,
        guide.relative_to(root).as_posix(),
        text,
        execution_budget,
        cards,
        attempt_context,
        verification,
    ):
        verification = attempt_context = None
    cards = round_evidence.prepare_attempt_cards(
        root,
        guide.relative_to(root).as_posix(),
        text,
        wave,
        cards,
        verification,
        execution_budget,
    )
    guide_text = _repair_wave_guide(
        root,
        guide,
        cards,
        verification,
        measurement_repairs,
        attempt_context,
        wave=wave,
        execution_budget=execution_budget,
    )
    wave_agents = read_wave_agents(guide_text, wave, cards)
    from tools.delegated_routing import executor_choice_proof

    executor_context = {
        key: value
        for key, value in {
            "executor_choice": executor_choice,
            "cycle_invocation": cycle_invocation,
            "orchestrator_runtime": orchestrator_runtime,
        }.items()
        if value is not None
    }
    for agent in wave_agents:
        assert agent.plan.assigned_tier is not None
        executor_choice_proof(
            guide=guide,
            tier=agent.plan.assigned_tier,
            call={"runtime": "codex", **executor_context},
        )
    decided = _read_decisions(decisions, guide_text, wave, cards)
    _require_reservation(root, guide, wave, wave_agents, base, execution_budget)
    prompts = _read_prompts(
        prompt_files,
        wave_agents,
        guide=guide,
        guide_text=guide_text,
        wave=wave,
        base=base,
        cards=cards,
        verification=root / verification if verification is not None else None,
        decisions=decided,
    )
    if sandbox not in {"read-only", "workspace-write"}:
        raise CodexWaveError(f"CODEX_WAVE_SANDBOX: unsupported sandbox {sandbox!r}")

    records = records.resolve()
    worktrees = worktrees.resolve()
    records.mkdir(parents=True, exist_ok=True)
    worktrees.mkdir(parents=True, exist_ok=True)
    catalogue_path = records / "model-list.json"
    calls_path = records / "calls.json"
    declaration_path = records / tier.RESOLUTION_FILENAME
    _write_json(catalogue_path, dict(catalogue))

    binary = resolved_codex_path()
    version = installed_codex_version(binary)
    # One read of the contract: the same text resolves every agent here and is
    # the text `declare` resolves again and records by Git blob id.
    contract = read_runtime_contract(TOOLKIT_ROOT)
    catalogue_bytes = catalogue_path.read_bytes()
    retries = dict(routing_retries or {})
    unknown = sorted(set(retries) - {agent.plan.name for agent in wave_agents})
    if unknown:
        raise CodexWaveError(
            f"CODEX_WAVE_RETRY: --routing-retries names no wave agent {', '.join(unknown)}"
        )
    resolved: list[tuple[str, str]] = []
    launched: list[str] = []
    for agent, brief in zip(wave_agents, prompts, strict=True):
        assert agent.plan.assigned_tier is not None
        rung_tier, rung_profile = agent.plan.assigned_tier, agent.plan.start_profile
        if agent.plan.name in retries:
            from tools.delegated_routing import codex_retry

            rung_tier, rung_profile, model, effort = codex_retry(
                tier=rung_tier,
                profile=rung_profile,
                cards=agent.plan.cards,
                retry=retries[agent.plan.name],
                catalogue=catalogue,
                contract=contract,
            )
        else:
            model, effort = resolve_codex_pair(
                rung_tier, rung_profile, catalogue, contract=contract
            )
        codex_preflight(version, catalogue, model, effort)
        resolved.append((model, effort))
        # The launched prompt ends with this agent's calibration digest, so the
        # rollout Codex writes binds the contract and catalogue `declare` records
        # below; the declaration alone, being editable, selects neither.
        launched.append(
            bind_launch_calibration(
                brief,
                codex_launch_calibration(
                    tier=rung_tier,
                    profile=rung_profile,
                    model=model,
                    effort=effort,
                    contract=contract,
                    catalogue=catalogue_bytes,
                    toolkit_root=TOOLKIT_ROOT,
                ),
            )
        )

    prepared: list[PreparedAgent] = []
    calls: list[dict[str, Any]] = []
    for agent, pair, prompt in zip(wave_agents, resolved, launched, strict=True):
        label = _agent_label(agent.position)
        worktree = worktrees / label
        _cut_worktree(root, worktree, base)
        context = records / f"{label}-launch-context.json"
        record = records / f"{label}-native.jsonl"
        log = records / f"{label}-events.jsonl"
        model, effort = pair
        from tools.workflow_codex import resolve_service_tier

        resolved_tier = resolve_service_tier(model, service_tier)
        argv = (
            sys.executable,
            str(CLIENT),
            "--cd",
            str(worktree),
            "--model",
            model,
            "--sandbox",
            sandbox,
            "--effort",
            effort,
            *(("--service-tier", resolved_tier) if resolved_tier is not None else ()),
            "--prompt",
            prompt,
            "--log",
            str(log),
            "--launch-context",
            str(context),
        )
        call = {
            **executor_context,
            "agent": agent.plan.name,
            "execution_budget": execution_budget,
            "writer_dispatch": wave_driver.writer_dispatch(
                next(
                    item
                    for item in wave_driver.read_wave_agents(guide_text, wave, cards)
                    if item.plan.name == agent.plan.name
                ),
                prompt_files[len(calls)],
                base,
                decided,
            ),
            "runtime": "codex",
            "record": str(record),
            "catalogue": str(catalogue_path),
            **(
                {"routing_retry": dict(retries[agent.plan.name])}
                if agent.plan.name in retries
                else {}
            ),
            "argv": list(argv),
            "launcher": {
                "argv": list(argv),
                "route": "app-server",
                "binary": str(binary),
                "version": version,
                "installed_cli": installed_cli_observation(binary, version),
                "execution_runtime": {"transport": "existing-daemon", "version": None},
                "fallback": None,
            },
        }
        calls.append(call)
        _write_json(
            context,
            {
                **executor_context,
                "agent": agent.plan.name,
                "execution_budget": execution_budget,
                "writer_dispatch": call["writer_dispatch"],
                "guide": str(guide),
                "wave": wave,
                "record": str(record),
                "catalogue": str(catalogue_path),
                "calls": str(calls_path),
                "output": str(declaration_path),
                **(
                    {
                        "verification": verification,
                        "measurement_repairs": measurement_repairs,
                        "attempt_context": str(attempt_context.resolve())
                        if attempt_context is not None
                        else None,
                        "cards": list(cards) if cards is not None else None,
                    }
                    if verification is not None
                    else {}
                ),
            },
        )
        prepared.append(
            PreparedAgent(
                wave_agent=agent,
                worktree=worktree,
                context=context,
                record=record,
                log=log,
                model=model,
                effort=effort,
                sandbox=sandbox,
                prompt=prompt,
                argv=argv,
                service_tier=resolved_tier,
            )
        )

    _write_json(calls_path, calls)
    round_evidence.declare(
        guide,
        wave,
        round_evidence.read_calls(calls_path),
        declaration_path,
        cards,
        verification=verification,
        measurement_repairs=measurement_repairs,
        attempt_context=attempt_context,
        contract=contract,
        budget_amendments=inner_redispatch.budget_amendments(execution_budget),
    )
    return PreparedWave(
        guide=guide,
        wave=wave,
        base=base,
        catalogue=catalogue_path,
        calls=calls_path,
        declaration=declaration_path,
        agents=tuple(prepared),
    )


class _WaveAppServer(AppServer):
    """An AppServer whose wait cannot begin until every agent has started."""

    def __init__(
        self, path: Path, timeout: float, barrier: threading.Barrier, log: TextIO
    ):
        self.start_barrier = barrier
        self.thread_id: str | None = None
        self.turn_id: str | None = None
        self.started_at: str | None = None
        self.completion_status: str | None = None
        self.crossed_start_barrier = False
        super().__init__(path, timeout, log)

    def request(self, method: str, params: Mapping[str, Any]) -> Mapping[str, Any]:
        result = super().request(method, params)
        if method == "thread/start":
            thread = result.get("thread")
            if isinstance(thread, Mapping) and isinstance(thread.get("id"), str):
                self.thread_id = str(thread["id"])
                self.started_at = datetime.now(UTC).isoformat()
        elif method == "turn/start":
            turn = result.get("turn")
            if isinstance(turn, Mapping) and isinstance(turn.get("id"), str):
                self.turn_id = str(turn["id"])
        return result

    def wait_turn(self, thread_id: str, turn_id: str) -> str:
        try:
            self.start_barrier.wait(timeout=max(0.0, self.deadline - time.monotonic()))
        except threading.BrokenBarrierError as error:
            raise DaemonError(
                "CODEX_WAVE_START_BARRIER: not every agent reached turn/start"
            ) from error
        self.crossed_start_barrier = True
        self.completion_status = super().wait_turn(thread_id, turn_id)
        return self.completion_status


def _record_outcome(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(dict(payload), sort_keys=True) + "\n")


def launch_wave(
    prepared: PreparedWave, *, socket_path: Path, timeout: float
) -> tuple[dict[str, Any], ...]:
    """Launch every prepared agent concurrently and retain every terminal result."""

    barrier = threading.Barrier(len(prepared.agents))
    outcomes: list[dict[str, Any] | None] = [None] * len(prepared.agents)

    def launch_one(index: int, agent: PreparedAgent) -> None:
        client: _WaveAppServer | None = None
        try:
            with (
                agent.log.open("x", encoding="utf-8") as log,
                closing(
                    _WaveAppServer(socket_path, timeout, barrier, log)
                ) as connected,
            ):
                client = connected
                client.initialize()
                result, code = run_thread(
                    client,
                    cwd=agent.worktree,
                    model=agent.model,
                    sandbox=agent.sandbox,
                    effort=agent.effort,
                    prompt=agent.prompt,
                    service_tier=agent.service_tier,
                )
            result["turnId"] = client.turn_id
            result.setdefault("children", [])
            result["agent"] = agent.wave_agent.plan.name
            result["completion"] = {
                "method": "turn/completed",
                "observed": True,
                "status": result["status"],
            }
            result["terminal_state"] = "complete" if code == 0 else "blocked"
            outcome = result
        except Exception as error:
            if client is None or not client.crossed_start_barrier:
                with suppress(threading.BrokenBarrierError):
                    barrier.wait(timeout=timeout)
            thread_id = client.thread_id if client is not None else None
            started_at = client.started_at if client is not None else None
            completion = client.completion_status if client is not None else None
            outcome = {
                "agent": agent.wave_agent.plan.name,
                "threadId": thread_id,
                "turnId": client.turn_id if client is not None else None,
                "path": None,
                "status": "blocked",
                "terminal_state": "blocked",
                "completion": {
                    "method": "turn/completed",
                    "observed": completion is not None,
                    **({"status": completion} if completion is not None else {}),
                },
                "error": str(error),
                **(
                    {"owner": thread_id, "joined_at": started_at}
                    if thread_id is not None and started_at is not None
                    else {}
                ),
                **(
                    {
                        "id": thread_id,
                        "model": agent.model,
                        "effort": agent.effort,
                        "issued_at": started_at,
                    }
                    if thread_id is not None
                    and started_at is not None
                    and client is not None
                    and client.turn_id is not None
                    else {}
                ),
            }
        _record_outcome(agent.record, outcome)
        outcomes[index] = outcome

    workers = [
        threading.Thread(
            target=launch_one, args=(index, agent), name=f"codex-wave-{index + 1}"
        )
        for index, agent in enumerate(prepared.agents)
    ]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()
    if any(outcome is None for outcome in outcomes):
        raise CodexWaveError("CODEX_WAVE_THREAD_LOST: an agent returned no record")
    return tuple(outcome for outcome in outcomes if outcome is not None)


def execute_wave(
    *,
    root: Path,
    guide: Path,
    wave: int,
    base: str,
    records: Path,
    worktrees: Path,
    socket_path: Path | None = None,
    timeout: float = 3600,
    sandbox: str = "workspace-write",
    prompt_files: Sequence[Path] = (),
    cards: Sequence[str] | None = None,
    verification: str | None = None,
    measurement_repairs: str | None = None,
    attempt_context: Path | None = None,
    execution_budget: Mapping[str, Any] | None = None,
    admission_collections: Sequence[Path] = (),
    skip_declarations: Sequence[str] = (),
    decisions: Path | None = None,
    executor_choice: str | None = None,
    cycle_invocation: str | None = None,
    orchestrator_runtime: str | None = None,
    routing_retries: Mapping[str, Mapping[str, Any]] | None = None,
    service_tier: str | None = None,
) -> dict[str, Any]:
    """Read one catalogue, prepare the whole wave, launch it, and summarize it."""

    # A Claude Code process is a Claude host whether or not it declares one.
    if orchestrator_runtime in {"claude", "claude-code"} or (
        orchestrator_runtime is None and "CLAUDECODE" in os.environ
    ):
        raise CodexWaveError(
            "CLAUDE_WORKFLOW_REQUIRED: delegate through wave_driver.py prepare and its tracked Workflow launcher"
        )

    try:
        skips = parse_skip_declarations(
            skip_declarations, allowed_steps=(ADMISSION_STEP,)
        )
    except ValueError as error:
        raise CodexWaveError(str(error)) from error

    root = root.resolve()
    guide = guide.resolve()
    _validate_source(root, base)
    if admission_collections:
        breaches = admission_breaches(root, admission_collections)
        if breaches:
            paths = ", ".join(str(path) for path in admission_collections)
            raise CodexWaveError(
                f"CODEX_WAVE_ADMISSION: collection {paths}: {'; '.join(breaches)}"
            )
        admission = {
            "status": "fresh",
            "collections": [str(path) for path in admission_collections],
        }
    elif ADMISSION_STEP in skips:
        admission = {
            "status": "skipped",
            "collections": [],
            "skip_reason": skips[ADMISSION_STEP],
        }
    else:
        raise CodexWaveError(f"CODEX_WAVE_ADMISSION_REQUIRED: {ADMISSION_MISSING}")
    guide_text = _repair_wave_guide(
        root,
        guide,
        cards,
        verification,
        measurement_repairs,
        attempt_context,
        wave=wave,
        execution_budget=execution_budget,
    )
    agents = read_wave_agents(guide_text, wave, cards)
    _read_prompts(
        prompt_files,
        agents,
        guide=guide,
        guide_text=guide_text,
        wave=wave,
        base=base,
        cards=cards,
        verification=root / verification if verification is not None else None,
        measurement_repairs=measurement_repairs,
        decisions=_read_decisions(decisions, guide_text, wave, cards),
    )
    _require_reservation(root, guide, wave, agents, base, execution_budget)
    path = control_socket() if socket_path is None else socket_path
    catalogue = read_live_catalogue(path, min(timeout, 30))
    prepared = prepare_wave(
        root=root,
        guide=guide,
        wave=wave,
        base=base,
        catalogue=catalogue,
        records=records,
        worktrees=worktrees,
        sandbox=sandbox,
        prompt_files=prompt_files,
        cards=cards,
        verification=verification,
        measurement_repairs=measurement_repairs,
        attempt_context=attempt_context,
        execution_budget=execution_budget,
        decisions=decisions,
        executor_choice=executor_choice,
        cycle_invocation=cycle_invocation,
        orchestrator_runtime=orchestrator_runtime,
        routing_retries=routing_retries,
        service_tier=service_tier,
    )
    outcomes = launch_wave(prepared, socket_path=path, timeout=timeout)
    return {
        "schema": "codex-wave-v1",
        "guide": str(prepared.guide),
        "wave": wave,
        "base": base,
        "catalogue": str(prepared.catalogue),
        "calls": str(prepared.calls),
        "declaration": str(prepared.declaration),
        "admission": admission,
        "agents": [
            {
                "agent": agent.wave_agent.plan.name,
                "cards": list(agent.wave_agent.plan.cards),
                "model": agent.model,
                "effort": agent.effort,
                "worktree": str(agent.worktree),
                "context": str(agent.context),
                "record": str(agent.record),
                "terminal_state": outcome["terminal_state"],
            }
            for agent, outcome in zip(prepared.agents, outcomes, strict=True)
        ],
    }


# ----------------------------------------------------------------------
# Closing one launched wave
# ----------------------------------------------------------------------


@dataclass(frozen=True)
class ClosedWriter:
    """One writer's producing commit, proven to deliver exactly its captured bytes."""

    agent: str
    owner: str
    worktree: Path
    producing_commit: str
    terminal_state: str
    changed_paths: tuple[str, ...]


CLOSE_JOURNAL_SCHEMA = "codex-wave-close-journal-v1"


def _close_journal_path(records: Path, wave: int) -> Path:
    return records / f"close-wave-{wave}.json"


def _close_journal_binding(
    guide: Path, wave: int, base: str, cards: Sequence[str] | None, runtime: str
) -> dict[str, Any]:
    return {
        "guide": str(guide.resolve()),
        "wave": wave,
        "base": base,
        "cards": list(cards) if cards is not None else None,
        "runtime": runtime,
    }


def _write_close_journal(path: Path, journal: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(journal, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        with suppress(FileNotFoundError):
            Path(temporary).unlink()


def _load_close_journal(
    records: Path,
    *,
    guide: Path,
    wave: int,
    base: str,
    cards: Sequence[str] | None,
    runtime: str,
) -> tuple[Path, dict[str, Any]]:
    path = _close_journal_path(records, wave)
    binding = _close_journal_binding(guide, wave, base, cards, runtime)
    if not path.exists():
        journal: dict[str, Any] = {
            "schema": CLOSE_JOURNAL_SCHEMA,
            **binding,
            "writers": {},
            "cherry_picks": [],
        }
        _write_close_journal(path, journal)
        return path, journal
    try:
        journal = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CodexWaveError(
            f"CODEX_WAVE_CLOSE_JOURNAL: corrupt close journal {path}: {error}"
        ) from error
    if (
        not isinstance(journal, dict)
        or journal.get("schema") != CLOSE_JOURNAL_SCHEMA
        or any(journal.get(key) != value for key, value in binding.items())
        or not isinstance(journal.get("writers"), dict)
        or not isinstance(journal.get("cherry_picks"), list)
    ):
        raise CodexWaveError(
            f"CODEX_WAVE_CLOSE_JOURNAL: close journal {path} is malformed or bound to another close"
        )
    for row in journal["cherry_picks"]:
        if (
            not isinstance(row, dict)
            or FULL_SHA.fullmatch(str(row.get("producing_commit", ""))) is None
            or FULL_SHA.fullmatch(str(row.get("resulting_commit", ""))) is None
        ):
            raise CodexWaveError(
                f"CODEX_WAVE_CLOSE_JOURNAL: close journal {path} has a malformed cherry-pick"
            )
    return path, journal


def _journal_capture(journal: Mapping[str, Any], agent: str) -> dict[str, Any] | None:
    row = journal.get("writers", {}).get(agent)
    if row is None:
        return None
    if not isinstance(row, dict) or not isinstance(row.get("capture"), dict):
        raise CodexWaveError(
            f"CODEX_WAVE_CLOSE_JOURNAL: retained capture for {agent} is malformed"
        )
    return dict(row["capture"])


def _validate_retained_capture(
    snapshot: Mapping[str, Any],
    agent: WaveAgent,
    base: str,
    producing_commit: str | None,
) -> None:
    valid_heads = {base}
    if isinstance(producing_commit, str) and FULL_SHA.fullmatch(producing_commit):
        valid_heads.add(producing_commit)
    if (
        snapshot.get("agent") != agent.plan.name
        or snapshot.get("expected_base") != base
        or snapshot.get("observed_head") not in valid_heads
        or not isinstance(snapshot.get("workspace"), str)
        or not snapshot["workspace"]
        or not isinstance(snapshot.get("owner"), str)
        or not snapshot["owner"].startswith("worker:")
        or not isinstance(snapshot.get("produced_entries"), dict)
        or snapshot.get("workspace_closeout") not in {"clean", "retained-clean"}
    ):
        raise CodexWaveError(
            f"CODEX_WAVE_CLOSE_JOURNAL: retained capture for {agent.plan.name} does not match its launch"
        )


def _require_journal_prefix(
    root: Path, base: str, journal: Mapping[str, Any]
) -> list[str]:
    try:
        actual = _git(root, "rev-list", "--reverse", f"{base}..HEAD").splitlines()
    except CodexWaveError as error:
        raise CodexWaveError(
            f"CODEX_WAVE_CLOSE_BASE: cannot inspect history after {base}: {error}"
        ) from error
    expected = [row["resulting_commit"] for row in journal["cherry_picks"]]
    if actual != expected[: len(actual)]:
        raise CodexWaveError(
            "CODEX_WAVE_CLOSE_BASE: commits after the wave base are not an exact "
            "prefix of this close journal; nothing may land on the primary checkout "
            "between cutting a writer's workspace and committing its bytes"
        )
    if len(actual) > len(expected):
        raise CodexWaveError(
            "CODEX_WAVE_CLOSE_BASE: primary checkout has unjournaled commits"
        )
    return actual


def _tree_change(root: Path, base: str, head: str) -> dict[str, str | None]:
    """The base-to-head tree difference in a capture's own entry vocabulary."""

    before = round_evidence.tree(root, base)
    after = round_evidence.tree(root, head)
    return {
        path: after.get(path)
        for path in before.keys() | after.keys()
        if before.get(path) != after.get(path)
    }


def _capture_writer(
    agent: WaveAgent,
    *,
    base: str,
    records: Path,
    worktrees: Path,
    runtime: str,
    retained_capture: Mapping[str, Any] | None = None,
    retained_producing_commit: str | None = None,
) -> tuple[Path, dict[str, Any]]:
    """Capture one launched agent's worktree at the launcher's own coordinates."""

    label = _agent_label(agent.position)
    worktree = (worktrees / label).resolve()
    if worktree.exists():
        snapshot = round_evidence.capture(
            worktree,
            base,
            agent=agent.plan.name,
            runtime=runtime,
            record=records / f"{label}-native.jsonl",
        )
    elif retained_capture is not None:
        snapshot = dict(retained_capture)
        _validate_retained_capture(snapshot, agent, base, retained_producing_commit)
    else:
        raise CodexWaveError(
            f"CODEX_WAVE_CLOSE_CAPTURE: {agent.plan.name}'s worktree is gone and no retained capture exists"
        )
    return worktree, snapshot


def _run_tool(
    module: str, arguments: Sequence[str], *, stdin: bytes | None = None
) -> subprocess.CompletedProcess[bytes]:
    """Run one shipped gate as its own command, so its exit status is the result."""

    return subprocess.run(
        [sys.executable, str(TOOLKIT_ROOT / "tools" / module), *arguments],
        input=stdin,
        capture_output=True,
        check=False,
    )


def close_wave(
    *,
    root: Path,
    guide: Path,
    wave: int,
    base: str,
    records: Path,
    worktrees: Path,
    message_files: Sequence[Path],
    runtime: str = "codex",
    cards: Sequence[str] | None = None,
    verification: str | None = None,
    measurement_repairs: str | None = None,
    attempt_context: Path | None = None,
) -> dict[str, Any]:
    """Commit each writer's captured bytes in its own worktree, then cherry-pick.

    In order, refusing on the first failure: the primary checkout is still at the
    wave base, each worktree is captured, its producing commit is made there from
    those bytes and proven equal to the capture, and only then is every producing
    commit cherry-picked onto the primary in plan order. A worktree already carrying
    its commit (a re-run, or a self-committing writer) is accepted when its tree
    equals the captured bytes; a writer that produced nothing is neither committed
    nor picked.
    """

    root, guide = root.resolve(), guide.resolve()
    guide_text = _repair_wave_guide(
        root,
        guide,
        cards,
        verification,
        measurement_repairs,
        attempt_context,
        wave=wave,
        recheck_readers=False,
    )
    agents = read_wave_agents(guide_text, wave, cards)
    if len(message_files) != len(agents):
        raise CodexWaveError(
            "CODEX_WAVE_CLOSE_MESSAGES: pass one --message-file per agent in plan order"
        )
    journal_path, journal = _load_close_journal(
        records, guide=guide, wave=wave, base=base, cards=cards, runtime=runtime
    )
    applied = _require_journal_prefix(root, base, journal)
    writers: list[ClosedWriter] = []
    for agent, message in zip(agents, message_files, strict=True):
        prior = journal["writers"].get(agent.plan.name, {})
        worktree, snapshot = _capture_writer(
            agent,
            base=base,
            records=records,
            worktrees=worktrees,
            runtime=runtime,
            retained_capture=_journal_capture(journal, agent.plan.name),
            retained_producing_commit=prior.get("producing_commit"),
        )
        entries = snapshot["produced_entries"]
        if not worktree.exists():
            producing = prior.get("producing_commit")
            if not isinstance(producing, str) or FULL_SHA.fullmatch(producing) is None:
                raise CodexWaveError(
                    f"CODEX_WAVE_CLOSE_JOURNAL: {agent.plan.name} has a retained capture but no producing commit"
                )
            if _tree_change(root, base, producing) != entries:
                raise CodexWaveError(
                    f"CODEX_WAVE_CLOSE_JOURNAL: {agent.plan.name}'s retained producing commit no longer matches its capture"
                )
        else:
            if entries and not snapshot["committed"]:
                _git(worktree, "add", "--all", "--")
                # The producing commit is verbatim by contract and the wave gate reads
                # it afterwards, so it takes the dispatcher's checked route rather than
                # an ordinary commit: the index must equal the captured entries, and
                # `hooks/pre-commit`, which refuses ordinary source commits, is never
                # reached — a declared route, not a bypass.
                try:
                    lifecycle_gate_dispatch.admitted_commit(
                        worktree, message, declared_paths=tuple(entries)
                    )
                except lifecycle_gate_dispatch.DispatchRefused as error:
                    raise CodexWaveError(
                        f"CODEX_WAVE_CLOSE_COMMIT: {agent.plan.name}: {error}"
                    ) from error
            if _git(worktree, "status", "--porcelain"):
                raise CodexWaveError(
                    f"CODEX_WAVE_CLOSE_DIRTY: {agent.plan.name} left {worktree} unclean"
                )
            snapshot["workspace_closeout"] = "retained-clean"
            producing = _git(worktree, "rev-parse", "HEAD")
            if _tree_change(worktree, base, producing) != entries:
                raise CodexWaveError(
                    f"CODEX_WAVE_CLOSE_TREE: {agent.plan.name}'s commit {producing} does "
                    "not deliver exactly the bytes captured from its worktree"
                )
        recorded_producing = prior.get("producing_commit")
        if recorded_producing is not None and recorded_producing != producing:
            raise CodexWaveError(
                f"CODEX_WAVE_CLOSE_JOURNAL: {agent.plan.name}'s producing commit changed after close began"
            )
        journal["writers"][agent.plan.name] = {
            "capture": snapshot,
            "producing_commit": producing,
        }
        _write_close_journal(journal_path, journal)
        writers.append(
            ClosedWriter(
                agent=agent.plan.name,
                owner=snapshot["owner"],
                worktree=worktree,
                producing_commit=producing,
                terminal_state=snapshot["terminal_state"],
                changed_paths=tuple(sorted(entries)),
            )
        )
    pending = [
        writer.producing_commit for writer in writers if writer.producing_commit != base
    ]
    if len(applied) > len(pending):
        raise CodexWaveError(
            "CODEX_WAVE_CLOSE_JOURNAL: recorded cherry-picks outnumber this wave's writers"
        )
    for index, _commit in enumerate(applied):
        if journal["cherry_picks"][index]["producing_commit"] != pending[index]:
            raise CodexWaveError(
                "CODEX_WAVE_CLOSE_BASE: applied cherry-picks are not the writer sequence in this invocation"
            )
    for producing_commit in pending[len(applied) :]:
        _require_journal_prefix(root, base, journal)
        _git(root, "cherry-pick", producing_commit)
        journal["cherry_picks"].append(
            {
                "producing_commit": producing_commit,
                "resulting_commit": _git(root, "rev-parse", "HEAD"),
            }
        )
        _write_close_journal(journal_path, journal)
    return {
        "schema": "codex-wave-close-v1",
        "guide": str(guide),
        "wave": wave,
        "base": base,
        "head": _git(root, "rev-parse", "HEAD"),
        "writers": [
            {
                "agent": writer.agent,
                "owner": writer.owner,
                "worktree": str(writer.worktree),
                "producing_commit": writer.producing_commit,
                "terminal_state": writer.terminal_state,
                "changed_paths": list(writer.changed_paths),
            }
            for writer in writers
        ],
    }


def _integration_checkout_needs_clone(root: Path, gate_overlays: Sequence[str]) -> bool:
    gitlinks = [
        path for path in gate_overlays if isinstance(path, wave_driver.GateGitlink)
    ]
    if not gitlinks:
        if _git(root, "status", "--porcelain"):
            raise CodexWaveError(
                f"CODEX_WAVE_DIRTY: primary checkout is not clean; {STRAY_FILE}, commit the rest"
            )
        return False
    nested_changes, other_changes = wave_driver.gate_gitlink_dirt(root, gitlinks)
    if other_changes:
        raise CodexWaveError(
            f"CODEX_WAVE_DIRTY: primary checkout is not clean; {STRAY_FILE}, commit the rest"
        )
    return nested_changes


def close_integration(
    *,
    root: Path,
    guide: Path,
    wave: int,
    base: str,
    records: Path,
    worktrees: Path,
    integration_base: str,
    integration_owner: str | None = None,
    runtime: str = "codex",
    cards: Sequence[str] | None = None,
    verification: str | None = None,
    measurement_repairs: str | None = None,
    attempt_context: Path | None = None,
    gate_overlays: Sequence[str] = (),
) -> dict[str, Any]:
    """Capture the integrator, collect the round, then run both wave gates.

    The second invocation, after the orchestrator's own integration commit. It
    re-captures every writer worktree (refreshed and clean, which is what the
    collection reads), captures the integrator against the last writer commit,
    collects N+1 captures, and runs the worker-terminal gate and the tier comparison
    as their own commands, each refusing the round on a non-zero exit. The gate's
    JSON inputs live in a per-invocation temporary directory: nothing this tool
    writes outlives the invocation unless the caller names ``--output``.
    """

    root, guide = root.resolve(), guide.resolve()
    text = _repair_wave_guide(
        root,
        guide,
        cards,
        verification,
        measurement_repairs,
        attempt_context,
        wave=wave,
        recheck_readers=False,
    )
    agents = read_wave_agents(text, wave, cards)
    gate_overlays = wave_driver.validate_gate_overlays(root, gate_overlays)
    needs_clone = _integration_checkout_needs_clone(root, gate_overlays)
    head = _git(root, "rev-parse", "HEAD")
    if integration_owner is None:
        integration_owner = round_close.integration_capture_owner_for_commit(
            head, wave=wave
        )
    journal_path, journal = _load_close_journal(
        records, guide=guide, wave=wave, base=base, cards=cards, runtime=runtime
    )
    try:
        actual_commits = _git(
            root, "rev-list", "--reverse", f"{base}..HEAD"
        ).splitlines()
    except CodexWaveError as error:
        raise CodexWaveError(
            f"CODEX_WAVE_CLOSE_BASE: cannot inspect integration history: {error}"
        ) from error
    recorded_picks = [row["resulting_commit"] for row in journal["cherry_picks"]]
    if (
        len(actual_commits) < len(recorded_picks)
        or actual_commits[: len(recorded_picks)] != recorded_picks
    ):
        raise CodexWaveError(
            "CODEX_WAVE_CLOSE_BASE: integration history does not start with the journaled writer commits"
        )
    for label, commit in (("base", base), ("integration base", integration_base)):
        if FULL_SHA.fullmatch(commit) is None:
            raise CodexWaveError(
                f"CODEX_WAVE_CLOSE_SHA: {label} must be a full lowercase SHA"
            )
        _git(root, "merge-base", "--is-ancestor", commit, head)
    snapshots = []
    for agent in agents:
        prior = journal["writers"].get(agent.plan.name, {})
        _worktree, snapshot = _capture_writer(
            agent,
            base=base,
            records=records,
            worktrees=worktrees,
            runtime=runtime,
            retained_capture=_journal_capture(journal, agent.plan.name),
            retained_producing_commit=prior.get("producing_commit"),
        )
        producing = prior.get("producing_commit")
        if (
            producing is not None
            and _tree_change(root, base, producing) != snapshot["produced_entries"]
        ):
            raise CodexWaveError(
                f"CODEX_WAVE_CLOSE_JOURNAL: refreshed capture for {agent.plan.name} differs from its producing commit"
            )
        journal["writers"][agent.plan.name] = {
            "capture": snapshot,
            **({"producing_commit": producing} if producing is not None else {}),
        }
        _write_close_journal(journal_path, journal)
        snapshots.append(snapshot)
    with tempfile.TemporaryDirectory(prefix=f"codex-wave-close-{wave}-") as directory:
        directory_path = Path(directory)
        capture_root = root
        if needs_clone:
            capture_root = directory_path / "checkout"
            _clone_integrated_checkout(root, capture_root, head)
        snapshots.append(
            round_evidence.capture(
                capture_root, integration_base, integration_owner=integration_owner
            )
        )
        collected = round_evidence.generate_round(
            root, text, wave, snapshots, head, cards
        )
        inventory = round_evidence.git(
            root, "diff", "--name-status", "--no-renames", "-z", base, head, "--"
        )
        manifest = directory_path / "manifest.json"
        terminal = directory_path / "terminal-records.json"
        manifest.write_text(json.dumps(collected["manifest"]), encoding="utf-8")
        terminal.write_text(json.dumps(collected["terminal_records"]), encoding="utf-8")
        gate = _run_tool(
            "worker_terminal_record.py",
            (
                "--manifest",
                str(manifest),
                "--terminal-records",
                str(terminal),
                "--changed-inventory",
                "-",
                "--expected-base",
                base,
                "--workspace-mode",
                "isolated",
                "--root",
                str(root),
            ),
            stdin=inventory,
        )
    if gate.returncode:
        raise CodexWaveError(
            f"CODEX_WAVE_WAVE_GATE: exit {gate.returncode}: "
            f"{gate.stderr.decode(errors='replace').strip()}"
        )
    honouring = _run_tool(
        "tier_honouring.py",
        (
            "report",
            "--guide",
            str(guide),
            "--records",
            str(records),
            "--wave",
            str(wave),
            # The comparison narrows with the launch: `tier_honouring` publishes
            # this flag, so a repair's declaration is not read against agents no
            # record of this invocation covers.
            *(("--cards", ",".join(cards)) if cards is not None else ()),
        ),
    )
    if honouring.returncode:
        raise CodexWaveError(
            f"CODEX_WAVE_TIER: exit {honouring.returncode}: "
            f"{(honouring.stderr or honouring.stdout).decode(errors='replace').strip()}"
        )
    remaining_admissions = round_evidence.remaining_wave_admissions(text, wave)
    return {
        "schema": "codex-wave-close-integration-v1",
        "guide": str(guide),
        "wave": wave,
        "base": base,
        "head": head,
        "integration_base": integration_base,
        "wave_gate_exit": gate.returncode,
        "tier_honouring_exit": honouring.returncode,
        "tier_honouring": honouring.stdout.decode(errors="replace"),
        "remaining_wave_admissions": remaining_admissions,
        "receipts": [
            {
                "owner": receipt["owner"],
                "final_head": receipt["final_head"],
                "terminal_state": receipt["terminal_state"],
            }
            for receipt in collected["receipts"]
        ],
        "collected": collected,
    }


@dataclass(frozen=True)
class PruneDisposition:
    """One writer worktree or harness branch's prune classification."""

    kind: str
    identity: str
    commit: str
    disposition: str
    reason: str | None = None


def _is_ancestor(root: Path, commit: str, upstream: str) -> bool:
    """True when ``commit`` is an ancestor of ``upstream``; false, not an error, on exit 1."""

    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", commit, upstream],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode not in (0, 1):
        raise CodexWaveError(
            "CODEX_WAVE_PRUNE_ANCESTOR: git merge-base refused: "
            f"{result.stderr.strip()}; pass --upstream <the branch this repository's work merges into>"
        )
    return result.returncode == 0


PARKED_BRANCH_PREFIXES = ("wip/", "codex/", "feat/")


def prune_writers(
    *,
    root: Path,
    upstream: str = "main",
    keep: Mapping[str, str] | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Remove writer-worktree residue equivalent to ``upstream``, by rule.

    Run after the round's verification commit
    (`references/runtime-execution.md` `### Generated round inputs`). A worktree beyond
    the primary checkout, or a ``worktree-wf_*`` branch, whose commit is an ancestor of
    ``upstream`` or patch-equivalent to a commit on it (``git cherry`` prints no ``+``)
    is removed; one whose commit is unique is kept and named, never removed by rule.
    A dirty worktree is reported and left alone, and one on a
    `PARKED_BRANCH_PREFIXES` branch (a parked delivery) is never removed. ``keep``
    maps protected worktree paths to their reasons; ``dry_run`` reports removals
    without applying them. Without either, the result shape is unchanged.
    """

    root = root.resolve()
    keep_reasons = {
        str(Path(path).expanduser().resolve()): reason
        for path, reason in (keep or {}).items()
    }
    dispositions: list[PruneDisposition] = []

    for entry in wave_driver._worktree_entries(root):
        raw_path = entry.get("worktree")
        if not raw_path:
            continue
        path = Path(raw_path)
        if not path.exists() or path.resolve() == root:
            continue
        branch = entry.get("branch", "").removeprefix("refs/heads/")
        if branch.startswith(PARKED_BRANCH_PREFIXES):
            if keep is not None:
                reason = keep_reasons.get(str(path.resolve()))
                reason = f"{reason}; parked" if reason else "parked"
                dispositions.append(
                    PruneDisposition(
                        "worktree", str(path), entry.get("HEAD", ""), "kept", reason
                    )
                )
            continue
        commit = entry.get("HEAD", "")
        keep_reason = keep_reasons.get(str(path.resolve()))
        if keep_reason is not None:
            dispositions.append(
                PruneDisposition("worktree", str(path), commit, "kept", keep_reason)
            )
            continue
        if _git(path, "status", "--porcelain"):
            dispositions.append(
                PruneDisposition(
                    "worktree",
                    str(path),
                    commit,
                    "dirty-skipped",
                    "dirty" if keep is not None else None,
                )
            )
            continue
        if _is_ancestor(root, commit, upstream) or wave_driver._is_patch_equivalent(
            root, commit, upstream
        ):
            if not dry_run:
                _git(root, "worktree", "remove", str(path))
            dispositions.append(
                PruneDisposition(
                    "worktree",
                    str(path),
                    commit,
                    "removed",
                    "merged or patch-equivalent" if keep is not None else None,
                )
            )
        else:
            dispositions.append(
                PruneDisposition(
                    "worktree",
                    str(path),
                    commit,
                    "kept",
                    "unique" if keep is not None else None,
                )
            )

    checked_out = {
        entry["branch"].removeprefix("refs/heads/")
        for entry in wave_driver._worktree_entries(root)
        if "branch" in entry
    }
    branch_list = _git(
        root,
        "for-each-ref",
        "--format=%(refname:short) %(objectname)",
        "refs/heads/worktree-wf_*",
    )
    for line in branch_list.splitlines():
        if not line.strip():
            continue
        name, commit = line.split(" ", 1)
        if name in checked_out:
            continue
        if _is_ancestor(root, commit, upstream) or wave_driver._is_patch_equivalent(
            root, commit, upstream
        ):
            if not dry_run:
                _git(root, "branch", "-D", name)
            dispositions.append(
                PruneDisposition(
                    "branch",
                    name,
                    commit,
                    "removed",
                    "merged or patch-equivalent" if keep is not None else None,
                )
            )
        else:
            dispositions.append(
                PruneDisposition(
                    "branch",
                    name,
                    commit,
                    "kept",
                    "unique" if keep is not None else None,
                )
            )

    rows: list[dict[str, Any]] = []
    for disposition in dispositions:
        row = {
            "kind": disposition.kind,
            "identity": disposition.identity,
            "commit": disposition.commit,
            "disposition": disposition.disposition,
        }
        if disposition.reason is not None:
            row["reason"] = disposition.reason
        rows.append(row)

    return {
        "schema": "codex-wave-prune-v1",
        "upstream": upstream,
        "dispositions": rows,
        "kept": [
            d.identity
            for d in dispositions
            if d.disposition == "kept"
            or (keep is not None and d.disposition == "dirty-skipped")
        ],
        "removed": [d.identity for d in dispositions if d.disposition == "removed"],
        "dirty_skipped": [
            d.identity for d in dispositions if d.disposition == "dirty-skipped"
        ],
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--guide", type=Path, required=True)
    parser.add_argument("--execution-budget", type=Path)
    parser.add_argument("--executor-choice", help="approved Markdown path#decision-id")
    parser.add_argument(
        "--cycle-invocation", help="identity of the active operator invocation"
    )
    parser.add_argument(
        "--orchestrator-runtime",
        help=(
            "runtime hosting this invocation; antigravity refuses, naming "
            "`wave_driver.py prepare --orchestrator-runtime antigravity`"
        ),
    )
    parser.add_argument(
        "--routing-retries",
        type=Path,
        help="JSON object of agent name to {record, reason}: a failed starting-rung retry",
    )
    parser.add_argument("--wave", type=int, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--records", type=Path)
    parser.add_argument("--worktrees", type=Path)
    parser.add_argument(
        "--prompt-file",
        type=Path,
        action="append",
        required=True,
        help="repeat once per plan-order agent; each brief must carry full-prefix",
    )
    parser.add_argument(
        "--sandbox", choices=("read-only", "workspace-write"), default="workspace-write"
    )
    parser.add_argument(
        "--service-tier",
        choices=("fast", "standard"),
        default=None,
        help="override writer service tier (Luna defaults to fast; pass standard to opt out)",
    )
    parser.add_argument("--timeout", type=float, default=3600)
    parser.add_argument(
        "--cards",
        help=(
            "comma-separated card ids: launch only the wave agents owning them "
            "(a repair); omitted launches the whole wave"
        ),
    )
    parser.add_argument(
        "--admission-collection",
        type=Path,
        action="append",
        default=[],
        metavar="PATH",
        help=(
            "a round-evidence collection this delegation requires; repeat for "
            "each collection"
        ),
    )
    parser.add_argument(
        "--skip",
        action="append",
        default=[],
        metavar="STEP=REASON",
        help="record why admission is intentionally omitted",
    )
    parser.add_argument(
        "--verification", help="exact committed repair verification head"
    )
    parser.add_argument(
        "--measurement-repairs", help="exact committed reader-correction supplement"
    )
    parser.add_argument(
        "--attempt-context",
        type=Path,
        help="whole repair-preflight result; --cards remain worker scope",
    )
    parser.add_argument(
        "--decisions",
        type=Path,
        help="the decisions input `wave_driver.py prepare --decisions` rendered",
    )
    parser.add_argument("--output", type=Path)
    return parser


def _close_parser() -> argparse.ArgumentParser:
    """The subcommand parser for closing a wave.

    ``close`` is dispatched on its own leading token rather than by turning the
    launch route into a subcommand too: `start-impl/SKILL.md` publishes the
    bare-flag launch invocation and a contract test pins those exact bytes, so
    the launcher's own command line cannot gain a subcommand word.
    """

    parser = argparse.ArgumentParser(prog=Path(__file__).name)
    commands = parser.add_subparsers(dest="command", required=True)
    close = commands.add_parser(
        "close",
        help="close one launched wave; repeat with --integration after the I commit",
    )
    close.add_argument("--guide", type=Path)
    close.add_argument("--wave", type=int)
    close.add_argument("--base", help="the wave base commit")
    close.add_argument("--root", type=Path, default=Path.cwd())
    close.add_argument("--records", type=Path, help="the launcher's records directory")
    close.add_argument(
        "--worktrees", type=Path, help="the launcher's worktrees directory"
    )
    close.add_argument(
        "--message-file",
        type=Path,
        action="append",
        default=[],
        help="repeat once per plan-order agent; the producing commit's message",
    )
    close.add_argument("--runtime", choices=tuple(ADAPTERS), default="codex")
    close.add_argument(
        "--attempt-context", type=Path, help="same repair-preflight result as launch"
    )
    close.add_argument("--verification", help="same exact repair head as launch")
    close.add_argument("--measurement-repairs", help="same reader supplement as launch")
    close.add_argument(
        "--cards",
        help=(
            "comma-separated card ids: close only the wave agents owning them; "
            "pass the same value the launch was given"
        ),
    )
    close.add_argument(
        "--integration",
        action="store_true",
        help="the second invocation, after the orchestrator's own integration commit",
    )
    close.add_argument(
        "--final",
        action="store_true",
        help="run the target gate and selected guide readings after integration",
    )
    close.add_argument(
        "--gate-overlay",
        action="append",
        default=[],
        help="ignored root path or tracked gitlink at its recorded commit for the final gate; repeatable",
    )
    close.add_argument(
        "--gate-command",
        nargs=argparse.REMAINDER,
        help="target gate argv for --final, run without a shell; place this option last and wrap a chain as sh -c '<command && command>'",
    )
    close.add_argument(
        "--integration-base", help="the HEAD recorded before the integrator's writes"
    )
    close.add_argument("--integration-owner")
    close.add_argument(
        "--prune",
        action="store_true",
        help=(
            "after the round's verification commit: remove a writer worktree or "
            "worktree-wf_* branch that is an ancestor of --upstream or "
            "patch-equivalent to one; keep and print a unique one; skip a dirty one"
        ),
    )
    close.add_argument(
        "--upstream",
        default="main",
        help="the branch --prune classifies commits against",
    )
    close.add_argument("--output", type=Path)
    return parser


def close_steps(
    *,
    integration: bool,
    final: bool,
    target_gate: Sequence[str] | None,
    gate_overlays: Sequence[str] = (),
) -> list[str]:
    """Return the ordered close phases selected by the command line."""

    if final and not integration:
        raise CodexWaveError("CODEX_WAVE_FINAL: --final requires --integration")
    if final and not target_gate:
        raise CodexWaveError("CODEX_WAVE_FINAL: --final requires --gate-command")
    if target_gate and not final:
        raise CodexWaveError("CODEX_WAVE_FINAL: --gate-command requires --final")
    if not final and gate_overlays:
        raise CodexWaveError("CODEX_WAVE_FINAL: --gate-overlay requires --final")
    argv = list(target_gate or ())
    operator = wave_driver.validate_gate_command(argv)
    if operator is not None:
        raise CodexWaveError(
            f"CODEX_WAVE_GATE_COMMAND: --gate-command runs no shell, so bare {operator!r} "
            f"reaches {argv[0]!r} as a literal argument and the chain after it never runs; "
            "run the chain through an explicit shell as the last option: "
            "--gate-command sh -c '<command && command>'"
        )
    steps = (
        ["capture", "integration-commit", "wave-gate", "tier-honouring"]
        if integration
        else ["capture", "producing-commit", "tree-check", "cherry-pick"]
    )
    if final:
        steps.extend(("clone", "target-gate", "readings"))
    return steps


def _clone_integrated_checkout(root: Path, clone: Path, head: str) -> None:
    cloned = subprocess.run(
        [
            "git",
            "-c",
            f"core.hooksPath={os.devnull}",
            "clone",
            "--shared",
            "--quiet",
            str(root),
            str(clone),
        ],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if cloned.returncode:
        raise CodexWaveError(
            f"CODEX_WAVE_FINAL_CLONE: exit {cloned.returncode}: {cloned.stderr.strip()}"
        )
    if _git(clone, "rev-parse", "HEAD") != head:
        raise CodexWaveError(
            f"CODEX_WAVE_FINAL_CLONE: clone is not at integrated head {head}"
        )


def _close_final(
    *,
    root: Path,
    guide: Path,
    wave: int,
    cards: Sequence[str] | None,
    records: Path,
    target_gate: Sequence[str],
    gate_overlays: Sequence[str] = (),
    base: str | None = None,
) -> dict[str, Any]:
    """Run the final gate and selected readings in a clean integrated clone.

    The gate's class is the one declared at *base*, the first writer's base.

    The readings use the same card union admitted for close.
    """

    root, guide, records = root.resolve(), guide.resolve(), records.resolve()
    gate_overlays = wave_driver.validate_gate_overlays(root, gate_overlays)
    integrated_head = _git(root, "rev-parse", "HEAD")
    final_dir = records / f"close-final-wave-{wave}"
    clone = final_dir / "checkout"
    log = final_dir / "target-gate.log"
    record_path = final_dir / "target-gate.record.json"
    if final_dir.exists():
        raise CodexWaveError(f"CODEX_WAVE_FINAL_EXISTS: {final_dir}")
    final_dir.mkdir(parents=True)
    _clone_integrated_checkout(root, clone, integrated_head)
    wave_driver.apply_gate_overlays(root, clone, gate_overlays)
    gate = _run_tool(
        "round_evidence.py",
        tuple(
            wave_driver.target_gate_arguments(
                clone, log, target_gate, gate_overlays, base
            )
        ),
    )
    try:
        gate_record = json.loads(gate.stdout)
    except (TypeError, json.JSONDecodeError) as error:
        detail = gate.stderr.decode("utf-8", "replace").strip() or str(error)
        raise CodexWaveError(
            f"CODEX_WAVE_TARGET_GATE: gate-run did not return its evidence record: {detail}"
        ) from error
    if (
        not isinstance(gate_record, dict)
        or gate_record.get("schema") != "full-gate-run-v1"
    ):
        raise CodexWaveError(
            "CODEX_WAVE_TARGET_GATE: gate-run returned a malformed evidence record"
        )
    record_path.write_text(
        json.dumps(gate_record, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    if gate.returncode:
        raise CodexWaveError(
            f"CODEX_WAVE_TARGET_GATE: exit {gate.returncode}; record={record_path}; log={log}"
        )
    # The Claude final close's one readings step: its card selection and rows.
    try:
        rows, _transcript = wave_driver.final_readings(
            clone, guide.relative_to(root).as_posix(), cards or ()
        )
    except wave_driver.WaveDriverError as error:
        raise CodexWaveError(f"CODEX_WAVE_READING: {error}") from error
    readings_path = final_dir / "readings.json"
    readings_path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    return {
        "head": integrated_head,
        "clone": str(clone),
        "target_gate_exit": gate.returncode,
        "target_gate_record": str(record_path),
        "target_gate_log": str(log),
        "readings": rows,
        "readings_path": str(readings_path),
        "gate_overlays": list(gate_overlays),
    }


def _closed_cards(
    root: Path,
    text: str,
    journal: Mapping[str, Any],
    base: str,
    launched: set[str] | None,
    verification: str | None,
) -> set[str]:
    """Use each writer's retained capture and its pick on the current ancestry."""
    start = journal["base"]
    picks = {
        row["producing_commit"]: row["resulting_commit"]
        for row in journal["cherry_picks"]
    }
    cards: set[str] = set()
    wave, selected = journal["wave"], journal.get("cards")
    text = round_evidence.repair_wave_plan(text, wave, selected, verification)
    for agent in read_wave_agents(text, wave, selected):
        if launched is not None and agent.plan.name not in launched:
            continue
        capture = _journal_capture(journal, agent.plan.name)
        if capture is None:
            continue
        producing = journal["writers"][agent.plan.name]["producing_commit"]
        if FULL_SHA.fullmatch(producing) is None:
            continue
        _validate_retained_capture(capture, agent, start, producing)
        picked = picks.get(producing, "")
        if producing == start or (
            FULL_SHA.fullmatch(picked) and round_close._is_ancestor(root, picked, base)
        ):
            cards.update(agent.plan.cards)
    return cards


def _resumed_act(launch: Mapping[str, Any]) -> str | None:
    """The resumption act a launch continues under: its attempt is not the stopped one."""
    budget = launch.get("execution_budget")
    feedback = budget.get("feedback") if isinstance(budget, Mapping) else None
    return feedback if "#RESUME-" in str(feedback) else None


def _round_start(
    args: argparse.Namespace, guide: Path, cards: Sequence[str] | None
) -> tuple[str, tuple[str, ...], bool]:
    root = args.root.resolve()
    wave, base = args.wave, args.base
    text = guide.read_text(encoding="utf-8")
    managed = round_evidence._oracle_ledger(root, text) is not None
    selected: Sequence[str] = ()
    if args.attempt_context:
        selected = json.loads(args.attempt_context.read_text())["attempted_cards"]
    scope = {tier.normalise_card(card.rpartition("#")[2]) for card in selected or ()}
    feedback = None if args.verification == "none" else args.verification
    if feedback and args.measurement_repairs:
        text = round_evidence.repair_guide_text(
            root, guide, args.measurement_repairs, feedback, recheck_readers=False
        )
    wave_plan = round_evidence.repair_wave_plan(text, wave, cards, feedback)
    plan = tier.read_plan(wave_plan)
    # Standalone first passes have no saved selection, but still owe a base from
    # each earlier wave. A repair's exact cards come from its context or the fold.
    earlier_waves = (
        {agent.wave for agent in plan if agent.wave < wave}
        if not managed and not feedback and not scope
        else set()
    )
    earlier = {
        (agent.wave, card)
        for agent in plan
        if agent.wave < wave
        for card in agent.cards
        if card in scope
    }
    covered = {
        card
        for agent in read_wave_agents(wave_plan, wave, cards)
        for card in agent.plan.cards
    }
    records = args.records.resolve()
    parent = records.parent
    pool = parent.parent if parent.name.startswith("codex-wave-") else parent
    origin = round_close.artifact_file(root, feedback) if feedback else guide
    first_possible = round_close._adding_commit(
        root, base, origin.relative_to(root).as_posix()
    )
    declared = {
        "guide": str(guide),
        "base": base,
        "verification": feedback,
        "measurement_repairs": args.measurement_repairs,
        "attempt_context": str(args.attempt_context.resolve())
        if args.attempt_context
        else None,
    }
    acts = set()
    for path in records.glob("agent-*-launch-context.json"):
        with suppress(OSError, ValueError, KeyError, TypeError, AttributeError):
            launch = json.loads(path.read_text(encoding="utf-8"))
            if attempt_identity.record_value(launch, "wave") == wave:
                acts.add(_resumed_act(launch))
    act = acts.pop() if len(acts) == 1 else None
    bases = set()
    for directory in dict.fromkeys((records, *pool.glob("codex-wave-*/records"))):
        launches = list(directory.glob("agent-*-launch-context.json"))
        matching: dict[tuple[int, str], set[str]] = {}
        for path in launches:
            with suppress(OSError, ValueError, KeyError, TypeError, AttributeError):
                launch = json.loads(path.read_text(encoding="utf-8"))
                start = launch["writer_dispatch"]["base"]
                number = attempt_identity.record_value(launch, "wave")
                if (
                    0 < number <= wave
                    and attempt_identity.same_dispatch(launch, declared)
                    and _resumed_act(launch) == act
                    and _base_in_round(root, first_possible, start, base)
                ):
                    matching.setdefault((number, start), set()).add(launch["agent"])
                    bases.add(start)
        for path in directory.glob("close-wave-*.json"):
            with suppress(OSError, ValueError, KeyError, TypeError, AttributeError):
                journal = json.loads(path.read_text(encoding="utf-8"))
                start = journal["base"]
                number = attempt_identity.record_value(journal, "wave")
                if (
                    0 < number <= wave
                    and (directory != records or number < wave)
                    and journal["schema"] == CLOSE_JOURNAL_SCHEMA
                    and journal["runtime"] == args.runtime
                    and journal["guide"] == str(guide)
                    and ((number, start) in matching or (not launches and not feedback))
                    and _base_in_round(root, first_possible, start, base)
                    and (
                        prior := _closed_cards(
                            root,
                            text,
                            journal,
                            base,
                            matching.get((number, start)),
                            feedback,
                        )
                    )
                ):
                    covered.update(prior)
                    bases.add(start)
                    earlier_waves.discard(number)
    missing = earlier_waves | {
        number for number, card in earlier if card not in covered
    }
    if missing:
        raise CodexWaveError(
            f"CODEX_WAVE_CLOSE_BASE: retain the close journals of waves {sorted(missing)}"
        )
    return (
        wave_driver.round_base(root, records, declared, sorted(bases)),
        tuple(sorted(covered)),
        managed,
    )


def _base_in_round(root: Path, first: str, start: str, base: str) -> bool:
    return (
        FULL_SHA.fullmatch(start) is not None
        and round_close._is_ancestor(root, first, start)
        and round_close._is_ancestor(root, start, base)
    )


def _close_main(argv: Sequence[str]) -> int:
    parser = _close_parser()
    args = parser.parse_args(list(argv))
    if args.prune:
        if (
            args.integration
            or args.final
            or args.gate_command
            or args.message_file
            or args.guide
            or args.wave
            or args.base
            or args.cards
        ):
            parser.error("close --prune takes no other close argument")
        try:
            result = prune_writers(root=args.root, upstream=args.upstream)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"codex wave close blocked: {error}", file=sys.stderr)
            return 1
        if args.output is not None:
            _write_json(args.output, result)
        print(json.dumps(result, sort_keys=True))
        return 0
    target_gate = list(args.gate_command or ())
    if target_gate[:1] == ["--"]:
        target_gate = target_gate[1:]
    try:
        close_steps(
            integration=args.integration,
            final=args.final,
            target_gate=target_gate,
            gate_overlays=args.gate_overlay,
        )
    except CodexWaveError as error:
        parser.error(str(error))
    if args.guide is None or args.wave is None or args.base is None:
        parser.error("close needs --guide, --wave and --base")
    if args.integration:
        if args.integration_base is None:
            parser.error("close --integration needs --integration-base")
        if args.message_file:
            parser.error("close --integration makes no producing commit")
    elif not args.message_file:
        parser.error("close needs one --message-file per agent in plan order")
    if args.records is None or args.worktrees is None:
        parser.error("close needs --records and --worktrees")
    try:
        gate_overlays = wave_driver.validate_gate_overlays(args.root, args.gate_overlay)
    except (OSError, ValueError, wave_driver.WaveDriverError) as error:
        print(f"codex wave close blocked: {error}", file=sys.stderr)
        return 1
    guide = (args.root / args.guide).resolve()
    try:
        cards = parse_cards(args.cards)
        gate_base = args.base
        if args.final:
            root = args.root.resolve()
            gate_base, covered, managed = _round_start(args, guide, cards)
            refused = round_evidence.oracle_attempt_errors(
                root,
                guide.relative_to(root).as_posix(),
                args.verification or "none",
                args.measurement_repairs,
                covered,
                context=args.attempt_context,
            )
            if refused:
                raise CodexWaveError("CODEX_WAVE_ATTEMPT: " + "; ".join(refused))
        result = (
            close_integration(
                root=args.root,
                guide=guide,
                wave=args.wave,
                base=args.base,
                records=args.records,
                worktrees=args.worktrees,
                integration_base=args.integration_base,
                integration_owner=args.integration_owner,
                runtime=args.runtime,
                cards=cards,
                verification=args.verification,
                measurement_repairs=args.measurement_repairs,
                attempt_context=args.attempt_context,
                gate_overlays=gate_overlays,
            )
            if args.integration
            else close_wave(
                root=args.root,
                guide=guide,
                wave=args.wave,
                base=args.base,
                records=args.records,
                worktrees=args.worktrees,
                message_files=args.message_file,
                runtime=args.runtime,
                cards=cards,
                verification=args.verification,
                measurement_repairs=args.measurement_repairs,
                attempt_context=args.attempt_context,
            )
        )
        if args.final:
            result["final"] = _close_final(
                root=args.root,
                guide=guide,
                wave=args.wave,
                cards=covered if managed or cards or args.attempt_context else None,
                records=args.records,
                target_gate=target_gate,
                gate_overlays=gate_overlays,
                base=gate_base,
            )
        if args.output is not None:
            _write_json(args.output, result)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.TimeoutExpired,
    ) as error:
        print(f"codex wave close blocked: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    command_argv = list(sys.argv[1:] if argv is None else argv)
    if command_argv[:1] == ["close"]:
        return _close_main(command_argv)
    args = _parser().parse_args(command_argv)
    if args.orchestrator_runtime == agy_models.ANTIGRAVITY_RUNTIME:
        print(
            "codex wave blocked: CODEX_WAVE_AGY_ROUTE: this is the Codex writer "
            "route; under Antigravity the writer wave runs through "
            "`wave_driver.py prepare --orchestrator-runtime antigravity`",
            file=sys.stderr,
        )
        return 1
    try:
        parse_skip_declarations(args.skip, allowed_steps=(ADMISSION_STEP,))
    except ValueError as error:
        print(f"codex wave blocked: {error}", file=sys.stderr)
        return 1
    if args.records is None or args.worktrees is None:
        try:
            waves = evidence_retention.provision_kind(args.root, "waves")
            session = Path(
                tempfile.mkdtemp(prefix=f"codex-wave-{args.wave}-", dir=waves)
            )
        except (OSError, RuntimeError) as error:
            print(f"codex wave blocked: {error}", file=sys.stderr)
            return 1
        records = args.records if args.records is not None else session / "records"
        worktrees = (
            args.worktrees if args.worktrees is not None else session / "worktrees"
        )
    else:
        records = args.records
        worktrees = args.worktrees
    guide = args.guide if args.guide.is_absolute() else args.root / args.guide
    try:
        from tools.delegated_routing import read_routing_retries

        result = execute_wave(
            root=args.root,
            guide=guide,
            wave=args.wave,
            base=args.base,
            records=records,
            worktrees=worktrees,
            timeout=args.timeout,
            sandbox=args.sandbox,
            prompt_files=args.prompt_file,
            cards=parse_cards(args.cards),
            verification=args.verification,
            measurement_repairs=args.measurement_repairs,
            attempt_context=args.attempt_context,
            execution_budget=json.loads(args.execution_budget.read_text())
            if args.execution_budget
            else None,
            admission_collections=args.admission_collection,
            skip_declarations=args.skip,
            decisions=args.decisions,
            executor_choice=args.executor_choice,
            cycle_invocation=args.cycle_invocation,
            orchestrator_runtime=args.orchestrator_runtime,
            routing_retries=read_routing_retries(args.routing_retries)
            if args.routing_retries
            else None,
            service_tier=args.service_tier,
        )
        if args.output is not None:
            _write_json(args.output, result)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.TimeoutExpired,
    ) as error:
        print(f"codex wave blocked: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return (
        0 if all(row["terminal_state"] == "complete" for row in result["agents"]) else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
