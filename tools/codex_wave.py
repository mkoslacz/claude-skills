#!/usr/bin/env python3
"""Launch every delegated Codex agent in one guide wave before awaiting any.

The launcher owns only ephemeral launch material and detached worktrees.  It
does not commit, capture returned bytes, or collect a round.  The orchestrator
does those after it has re-measured every returned claim.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Mapping, Sequence
from contextlib import closing, suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol, TextIO

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import context_packet, round_evidence, tier_honouring as tier
from tools.codex_thread import AppServer, DaemonError, control_socket, run_thread
from tools.launch_preconditions import (
    codex_preflight,
    installed_codex_version,
    resolve_codex_pair,
    resolved_codex_path,
)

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
    """One shared-reader plan row and its original execution-plan bullet."""

    plan: tier.PlanAgent
    entry: str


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


def read_wave_agents(guide: str, wave: int) -> tuple[WaveAgent, ...]:
    """Read one wave through ``tier_honouring``'s sole agent-line reader."""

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
    for entry in entries:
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
        result.append(WaveAgent(agent, entry))
    if not result or len(result) != len(agents):
        raise CodexWaveError(
            f"CODEX_WAVE_EMPTY: guide has no complete agents in wave {wave}"
        )
    return tuple(result)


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
        ["git", *arguments],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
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
        raise CodexWaveError("CODEX_WAVE_DIRTY: primary checkout is not clean")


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
    if _git(destination, "rev-parse", "HEAD") != base:
        raise CodexWaveError(
            f"CODEX_WAVE_WORKTREE_BASE: {destination} is not at {base}"
        )
    if _git(destination, "status", "--porcelain"):
        raise CodexWaveError(f"CODEX_WAVE_WORKTREE_DIRTY: {destination}")


def _read_prompts(
    prompt_files: Sequence[Path], agents: Sequence[WaveAgent]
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
    return prompts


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
) -> PreparedWave:
    """Cut N worktrees and declare N exact app-server calls before dispatch."""

    root = root.resolve()
    guide = guide.resolve()
    _validate_source(root, base)
    wave_agents = read_wave_agents(guide.read_text(encoding="utf-8"), wave)
    prompts = _read_prompts(prompt_files, wave_agents)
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
    resolved: list[tuple[str, str]] = []
    for agent in wave_agents:
        assert agent.plan.assigned_tier is not None
        model, effort = resolve_codex_pair(
            agent.plan.assigned_tier, agent.plan.start_profile, catalogue
        )
        codex_preflight(version, catalogue, model, effort)
        resolved.append((model, effort))

    prepared: list[PreparedAgent] = []
    calls: list[dict[str, Any]] = []
    for index, (agent, pair) in enumerate(
        zip(wave_agents, resolved, strict=True), start=1
    ):
        label = f"agent-{index}"
        worktree = worktrees / label
        _cut_worktree(root, worktree, base)
        context = records / f"{label}-launch-context.json"
        record = records / f"{label}-native.jsonl"
        log = records / f"{label}-events.jsonl"
        prompt = prompts[index - 1]
        model, effort = pair
        argv = (
            str(Path(sys.executable).resolve()),
            str(CLIENT),
            "--cd",
            str(worktree),
            "--model",
            model,
            "--sandbox",
            sandbox,
            "--effort",
            effort,
            "--prompt",
            prompt,
            "--log",
            str(log),
            "--launch-context",
            str(context),
        )
        call = {
            "agent": agent.plan.name,
            "runtime": "codex",
            "record": str(record),
            "catalogue": str(catalogue_path),
            "argv": list(argv),
            "launcher": {
                "argv": list(argv),
                "route": "app-server",
                "binary": str(binary),
                "version": version,
                "fallback": None,
            },
        }
        calls.append(call)
        _write_json(
            context,
            {
                "agent": agent.plan.name,
                "guide": str(guide),
                "wave": wave,
                "record": str(record),
                "catalogue": str(catalogue_path),
                "calls": str(calls_path),
                "output": str(declaration_path),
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
            )
        )

    _write_json(calls_path, calls)
    round_evidence.declare(
        guide, wave, round_evidence.read_calls(calls_path), declaration_path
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
                    {
                        "owner": thread_id,
                        "joined_at": started_at,
                    }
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
) -> dict[str, Any]:
    """Read one catalogue, prepare the whole wave, launch it, and summarize it."""

    root = root.resolve()
    guide = guide.resolve()
    _validate_source(root, base)
    agents = read_wave_agents(guide.read_text(encoding="utf-8"), wave)
    _read_prompts(prompt_files, agents)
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


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--guide", type=Path, required=True)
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
        "--sandbox",
        choices=("read-only", "workspace-write"),
        default="workspace-write",
    )
    parser.add_argument("--timeout", type=float, default=3600)
    parser.add_argument("--output", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(list(argv) if argv is not None else sys.argv[1:])
    if args.records is None or args.worktrees is None:
        session = Path(tempfile.mkdtemp(prefix=f"codex-wave-{args.wave}-"))
        records = args.records if args.records is not None else session / "records"
        worktrees = (
            args.worktrees if args.worktrees is not None else session / "worktrees"
        )
    else:
        records = args.records
        worktrees = args.worktrees
    guide = args.guide if args.guide.is_absolute() else args.root / args.guide
    try:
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
