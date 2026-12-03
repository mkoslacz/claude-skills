"""IMPL-6: the base delivery chain under an Antigravity (`agy`) orchestrator.

Each cell drives the real CLIs from `prepare` to `terminal` with every protected
role launched through its swarm plan: the writers, the report signer, the
verifier, the outcome owner and the terminal owner. No agy member runs. Each
role's coordinator work is replayed as agy records rendered in the shape of
IMPL-2's committed fixtures (`tests/fixtures/agy/e11`), with values bound to the
cell's own plan: brief digests, conversation IDs and each role's resolved model.
A writer is added under the name its plan's `add` call gives it, which must pass
agy's own name rule, and does only what the board brief it receives says: it
reads the brief file that names, works where that file sends it or else in the
`share` worktree agy assigned, and leaves its bytes uncommitted. Every member
recovered from rejected tool calls, as the live G-441 run-1 writer did: its
conversation database records those steps as errors (IV-03), and the proof
before that repair reproduces the live refusal of each one. IMPL-1's
`collect_heads` runs before the stand-in `kill` and `retain` after it, into a
temporary records root; `HOME` points into a temporary directory, so nothing
reads `~/.gemini`.

The verifier and the outcome owner receive the exact protected dispatch payload
their launch wrote and act on its admission order (IV-01): a payload whose
envelope makes the admission host-bound is read, judged and drafted with an
empty admission fence, and the host's `--collect` rerun of the launch binds the
retained record into the draft that publication then renders byte for byte; an
admission-first payload, as the launch wrote it before that repair, leaves the
member nothing to admit itself with, so it posts the live run's `[blocked]`.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import site
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.claude_model_fixture import write_cache
from tests.test_agy_models import LIVE_LISTING
from tests.test_agy_native_records import (
    ALPHA,
    BETA,
    E11,
    FIXTURES,
    executor_metadata,
    jsonl,
)
from tests.test_agy_routes import RECORDED_ERROR, agy_accepts
from tools import agy_models, protected_runtime_record, report_preflight, wave_driver

FLOOR_ID = "gemini-4-neon-xhigh"
#: The agy version a stand-in `retain` records; no `agy --version` runs.
AGY_VERSION = "1.5.22"
#: Binaries no step may start: the cells stand in for every member.
REFUSED_BINARIES = frozenset({"agy", "claude", "codex"})
#: The minute IMPL-2's E-11 records were written in; rendered instants keep their offset.
TEMPLATE_MINUTE = datetime(2026, 12, 2, 20, 5, tzinfo=UTC)
INSTANT = "%Y-%m-%dT%H:%M:%SZ"
TEMPLATE = FIXTURES / "e11"
#: The E-11 member whose records each workspace kind is rendered from.
TEMPLATE_MEMBERS = {"share": ("alpha", ALPHA), "inherit": ("beta", BETA)}
#: agy's `swarm add` refusal of a member name, as the live G-441 run recorded it.
AGY_NAME_REFUSAL = (
    'name "{name}" must be lowercase letters, digits, - or _, '
    "starting with a letter or digit"
)
#: The board brief's pointer to the brief file, as a live member reads it.
BOARD_BRIEF = re.compile(
    r"Read (\S+) in full before anything else\. Verify its SHA-256 is ([0-9a-f]{64});"
)
BRIEF_WORKDIR = re.compile(r"^(?:Work in|Your working directory is) `([^`]+)`", re.M)
BRIEF_BASE = re.compile(r"Expected base commit: `([0-9a-f]{40})`")
BRIEF_OWNED = re.compile(
    r"^## Files you own — create or modify NOTHING else\n```\n(.*?)\n```$",
    re.M | re.S,
)
#: Where the protected payload carries its dispatch envelope, as context_packet writes it.
ENVELOPE_MARK = "\n\n--- protected dispatch envelope ---\n"
TASK_MARK = "\n\n--- protected task ---\n"
#: The live verifier member's `[blocked]` post under an admission-first payload (G-441).
PRE_ADMISSION_DEADLOCK = (
    "Pre-admission deadlock on antigravity protected verification "
    "(missing admission coordinate: `direct_launch_receipt`)"
)
#: Each judgment member and the report role it drafts.
JUDGMENT_REPORTS = {"verification": "verifier", "outcome": "outcome-owner"}
#: The tool-call result steps each template member reaches before its post (alpha's
#: `write_file` and `run_command`, beta's `run_command`), stored as agy stores a
#: call it rejected and the member retried: status 7 with `error_details`.
RECOVERED_STEPS = {"share": (3, 5), "inherit": (3,)}
RECORDED_ERROR_STATUS = 7
#: The live run-1 close-round refusal of a writer that posted `[done]` (IV-03).
UNFINISHED_STEP = (
    "ProtectedAdmissionError: Antigravity collection: "
    "conversation database holds an unfinished step"
)


def _found(pattern: re.Pattern[str], text: str, what: str) -> re.Match[str]:
    match = pattern.search(text)
    if match is None:
        raise AssertionError(f"the writer's brief names no {what}")
    return match


def follow_brief(
    board_brief: str, assigned: Path, value: str
) -> tuple[Path, list[str]]:
    """Do what a `share` writer does with *board_brief*, in agy's *assigned* worktree.

    It reads the brief file the board brief names and blocks on a digest
    mismatch, works in the directory that file names or else in *assigned*,
    stops unless that directory's HEAD is the expected base, writes *value* to
    every file it owns and commits nothing. Returns the directory it worked in
    and the files it wrote.
    """

    path, digest = _found(BOARD_BRIEF, board_brief, "brief file").groups()
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise AssertionError(f"brief {path} does not hash to {digest}")
    brief = data.decode("utf-8")
    named = BRIEF_WORKDIR.search(brief)
    workdir = Path(named.group(1)) if named else assigned
    expected = _found(BRIEF_BASE, brief, "expected base").group(1)
    head = base.git(workdir, "rev-parse", "HEAD")
    if head != expected:
        raise AssertionError(
            f"HEAD precondition: {workdir} is at {head}, not {expected}"
        )
    owned = _found(BRIEF_OWNED, brief, "owned files").group(1).splitlines()
    for relative in owned:
        target = workdir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"VALUE = {value!r}\n", encoding="utf-8")
    return workdir, owned


def received_envelope(board_brief: str) -> dict[str, Any]:
    """The dispatch envelope of the payload *board_brief* sends a judgment member to.

    It reads the brief file the board brief names, blocks on a digest mismatch,
    and parses the envelope `context_packet` wrote into that payload.
    """

    path, digest = _found(BOARD_BRIEF, board_brief, "payload").groups()
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise AssertionError(f"payload {path} does not hash to {digest}")
    text = data.decode("utf-8").split(ENVELOPE_MARK, 1)[1].split(TASK_MARK, 1)[0]
    envelope: dict[str, Any] = json.loads(text)["envelope"]
    return envelope


def judgment_draft(facts: dict[str, Any], report: str, root: Path) -> str:
    """The report a judgment member drafts while no admission record exists.

    It is *facts* rendered without an admission, its moment's last field the
    pending `Protected admission` and its admission fence `{}` before Handoff:
    where rendering with the admission record puts that field and fence.
    """

    unadmitted = {key: value for key, value in facts.items() if key != "admission"}
    text = report_preflight.render_draft(unadmitted, artifact_path=report, root=root)
    moment = {"verification": "Verification moment", "outcome": "Review moment"}[
        facts["role"]
    ]
    before, rest = text.split(f"\n## {moment}\n\n", 1)
    fields, after = rest.split("\n\n", 1)
    text = (
        f"{before}\n## {moment}\n\n{fields}\n"
        f"- **Protected admission:** {wave_driver.AGY_ADMISSION_PENDING}\n\n{after}"
    )
    before, handoff = text.split("\n## Handoff\n", 1)
    return f"{before}\n{wave_driver.AGY_ADMISSION_PLACEHOLDER}\n## Handoff\n{handoff}"


def _template_json(relative: str) -> Any:
    return json.loads((TEMPLATE / relative).read_text(encoding="utf-8"))


def _template_rows(relative: str) -> list[dict[str, Any]]:
    text = (TEMPLATE / relative).read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines() if line]


def _shifted(instant: str, slot: datetime) -> str:
    """*instant*, a template `created_at`, moved into the launch's *slot* minute."""

    offset = datetime.strptime(instant, INSTANT).replace(tzinfo=UTC) - TEMPLATE_MINUTE
    return (slot + offset).strftime(INSTANT)


def render_swarm(
    records_root: Path,
    plan: dict[str, Any],
    *,
    coordinator: str,
    conversations: dict[str, str],
    slot: datetime,
    posts: dict[str, str],
    workspaces: dict[str, Path],
    killed: bool,
    altered: frozenset[str] = frozenset(),
    blocked: frozenset[str] = frozenset(),
) -> dict[str, str]:
    """Write the agy records of one coordinator that executed *plan*'s `swarm add` calls.

    Every file takes the key set and nesting of its E-11 template; the values come
    from the plan: each member's `add_brief`, model and workspace, its
    conversation ID and its terminal post `posts[name]` (after
    `@coordinator [done] `, or `[blocked] ` for a member in *blocked*). A member
    in *altered* carries a board return one byte longer than its post. Returns
    each member's first instant, its issue time.
    """

    system = records_root / "brain" / coordinator / ".system_generated"
    template_system = f"brain/{E11}/.system_generated"
    template_members = _template_json(f"{template_system}/swarm/members.json")[
        "members"
    ]
    planner, *results = _template_rows(f"{template_system}/logs/transcript_full.jsonl")
    template_board = _template_rows(f"{template_system}/swarm/board.jsonl")
    template_summaries = {
        row["conversation_id"]: row
        for row in _template_json("conversation_summaries-rows.json")
    }
    phase = "KILLED" if killed else "RUNNING"
    members: dict[str, Any] = {}
    calls: list[dict[str, Any]] = []
    answers: list[dict[str, Any]] = []
    briefs: list[dict[str, Any]] = []
    returns: list[dict[str, Any]] = []
    summaries = [{**template_summaries[E11], "conversation_id": coordinator}]
    issued: dict[str, str] = {}
    for seq, member in enumerate(plan["members"], start=1):
        name, model, mode = member["name"], member["model"], member["workspace"]
        conversation = conversations[name]
        old_name, old_conversation = TEMPLATE_MEMBERS[mode]
        uris = json.dumps([workspaces[name].as_uri()])
        calls.append(
            {
                "name": "swarm",
                "args": {
                    "action": "add",
                    "brief": member["add_brief"],
                    "model": model,
                    "name": name,
                    "workspace": mode,
                },
            }
        )
        template_answer = results[0 if mode == "share" else 1]
        *timing, result_line = template_answer["content"].split("\n")
        result = json.loads(result_line)
        line, _, effort = model.removeprefix(f"{agy_models.ID_PREFIX}-").partition("-")
        result.update(
            name=name,
            model=model,
            model_display_name=f"Gemini 4 {line.title()} ({effort.title()})",
            conversation_id=conversation,
            note=result["note"].replace("#1", f"#{seq}").replace("#2", f"#{seq}"),
        )
        if mode == "share":
            result["workspace"] = str(workspaces[name])
        answers.append(
            {
                **template_answer,
                "step_index": len(answers) + 2,
                "created_at": _shifted(template_answer["created_at"], slot),
                "content": "\n".join([*timing, json.dumps(result)]),
            }
        )
        entry = {
            **template_members[old_name],
            "conversation_id": conversation,
            "desired_state": phase,
            "desired_model": model,
            "applied_model": model,
            "workspace_mode": mode,
            "phase": phase,
            "killed": killed,
            "model": model,
        }
        if mode == "share":
            entry["workspace"] = str(workspaces[name])
        members[name] = entry
        template_brief = template_board[0 if mode == "share" else 1]
        briefs.append(
            {
                **template_brief,
                "seq": seq,
                "text": f"@{name} {member['add_brief']}",
                "request_id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{name}/brief")),
            }
        )
        marker = "blocked" if name in blocked else "done"
        post = f"@coordinator [{marker}] {posts[name]}"
        template_return = next(
            row for row in template_board if row["agent"] == old_name
        )
        returns.append(
            {
                **template_return,
                "agent": name,
                "text": post + ("." if name in altered else ""),
                "request_id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{name}/return")),
            }
        )
        subagent = _template_json(
            f"{template_system}/subagents/{old_conversation}.json"
        )
        subagent.update(
            conversationId=conversation,
            subagentDescriptor={
                **subagent["subagentDescriptor"],
                "role": f"Swarm Worker ({name})",
            },
            state="SUBAGENT_STATE_KILLED" if killed else "SUBAGENT_STATE_RUNNING",
            workspaceUris=[workspaces[name].as_uri()],
        )
        _write(system / "subagents" / f"{conversation}.json", json.dumps(subagent))
        transcript = _member_transcript(
            old_name,
            old_conversation,
            name=name,
            seq=seq,
            brief=member["add_brief"],
            model=model,
            post=post,
            coordinator=coordinator,
            slot=slot,
        )
        issued[name] = min(row["created_at"] for row in transcript)
        _write(
            records_root
            / "brain"
            / conversation
            / ".system_generated"
            / "logs"
            / "transcript_full.jsonl",
            jsonl(transcript),
        )
        _conversation_database(
            records_root / "conversations" / f"{conversation}.db",
            old_conversation,
            model,
            RECOVERED_STEPS[mode],
        )
        summaries.append(
            {
                **template_summaries[old_conversation],
                "conversation_id": conversation,
                "agent_name": name,
                "parent_conversation_id": coordinator,
                "killed": int(killed),
                "workspace_uris": uris,
            }
        )
    members["coordinator"] = {
        **template_members["coordinator"],
        "conversation_id": coordinator,
    }
    _write(
        system / "logs" / "transcript_full.jsonl",
        jsonl(
            [
                {
                    **planner,
                    "created_at": _shifted(planner["created_at"], slot),
                    "tool_calls": calls,
                },
                *answers,
            ]
        ),
    )
    _write(
        system / "swarm" / "members.json",
        json.dumps({"title": "", "members": members}, indent=2),
    )
    _write(
        system / "swarm" / "board.jsonl",
        "".join(
            json.dumps(row, separators=(",", ":")) + "\n" for row in briefs + returns
        ),
    )
    swarm = _template_json(f"{template_system}/swarm/swarm.json")
    swarm.update(swarm_id=coordinator, created_at=slot.strftime(INSTANT))
    _write(system / "swarm" / "swarm.json", json.dumps(swarm, separators=(",", ":")))
    _summaries_database(records_root / "conversation_summaries.db", summaries)
    return issued


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _member_transcript(
    old_name: str,
    old_conversation: str,
    *,
    name: str,
    seq: int,
    brief: str,
    model: str,
    post: str,
    coordinator: str,
    slot: datetime,
) -> list[dict[str, Any]]:
    """The E-11 member's transcript, briefed, modelled and posting as this member."""

    rows = _template_rows(
        f"brain/{old_conversation}/.system_generated/logs/transcript_full.jsonl"
    )
    old_seq = 1 if old_name == "alpha" else 2
    assignment = rows[1]["content"]
    old_brief = assignment.split(f"for @{old_name}):\n\n", 1)[1].removesuffix(
        "\n</SYSTEM_MESSAGE>"
    )
    for row in rows:
        row["created_at"] = _shifted(row["created_at"], slot)
        if row["type"] == "PLANNER_RESPONSE":
            row["model"] = model
            for call in row["tool_calls"]:
                if call["name"] == "post_message":
                    call["args"]["text"] = post
    rows[0]["content"] = rows[0]["content"].replace(
        f"new board message #{old_seq}", f"new board message #{seq}"
    )
    rows[1]["content"] = (
        assignment.replace(f"sender={E11} ", f"sender={coordinator} ")
        .replace(f"#{old_seq} for @{old_name}):", f"#{seq} for @{name}):")
        .replace(old_brief, brief)
    )
    return rows


def _conversation_database(
    path: Path, old_conversation: str, model: str, recovered: tuple[int, ...]
) -> None:
    """A member's `<cid>.db`: its template's rows, field 10.1.28 naming *model*.

    Each step in *recovered* holds a recorded error instead of its template status.
    """

    stored = json.loads(
        (TEMPLATE / "conversations" / f"{old_conversation}.rows.json").read_text(
            encoding="utf-8"
        )
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    connection = sqlite3.connect(path)
    try:
        connection.execute("create table executor_metadata (idx integer, data blob)")
        connection.execute(
            "create table steps (idx integer, status integer, error_details blob)"
        )
        connection.executemany(
            "insert into executor_metadata values (?, ?)",
            [
                (row["idx"], executor_metadata(model))
                for row in stored["executor_metadata"]
            ],
        )
        connection.executemany(
            "insert into steps values (?, ?, ?)",
            [
                (row["idx"], RECORDED_ERROR_STATUS, RECORDED_ERROR)
                if row["idx"] in recovered
                else (row["idx"], row["status"], None)
                for row in stored["steps"]
            ],
        )
        connection.commit()
    finally:
        connection.close()


def status_three_everywhere(collection: Path) -> str:
    """*collection*'s member state under the proof before IV-03's repair, or its refusal.

    That proof read every step status but DONE (3) as unfinished; with the
    recorded-error status disarmed, the repaired proof is exactly it.
    """

    with patch.object(protected_runtime_record, "_AGY_STEP_ERROR", None):
        try:
            return protected_runtime_record.agy_member_return(collection)[
                "terminal_state"
            ]
        except protected_runtime_record.ProtectedAdmissionError as error:
            return f"{type(error).__name__}: {error}"


def _summaries_database(path: Path, rows: list[dict[str, Any]]) -> None:
    """agy's `conversation_summaries.db`, holding exactly the columns `retain` reads."""

    path.unlink(missing_ok=True)
    connection = sqlite3.connect(path)
    try:
        columns = agy_models.SUMMARY_COLUMNS
        connection.execute(
            f"create table conversation_summaries ({', '.join(columns)})"
        )
        connection.executemany(
            f"insert into conversation_summaries values ({', '.join('?' for _ in columns)})",
            [tuple(row[column] for column in columns) for row in rows],
        )
        connection.commit()
    finally:
        connection.close()


class _RefusingPopen(subprocess.Popen):  # type: ignore[type-arg]
    """`subprocess.Popen` that refuses to start an agy, Claude or Codex binary."""

    def __init__(self, args: Any, *positional: Any, **options: Any) -> None:
        program = options.get("executable") or (
            args if isinstance(args, (str, bytes, os.PathLike)) else args[0]
        )
        name = Path(os.fsdecode(program).split()[0]).name
        if name in REFUSED_BINARIES:
            raise AssertionError(f"a cell step started {name}: {args!r}")
        super().__init__(args, *positional, **options)


class AgyDeliveryFixture(base.DeliveryFlowFixture):
    """The delivery fixture with an agy orchestrator: each protected role is a swarm member.

    The seams it overrides are where a Claude cell's runtime appears: the runtime
    arguments of `prepare`, `launch-verify`, `launch-outcome` and `report-kit`,
    the writers' work, the signer's and the judgment roles' native records, and
    the terminal owner's launch.
    """

    @classmethod
    def setUpClass(cls) -> None:
        # HOME and the refusing binaries cover every step, `package` included.
        home = tempfile.TemporaryDirectory(
            prefix=".plumbrule-agy-home-", dir=base.fixture_parent()
        )
        cls.addClassCleanup(home.cleanup)
        shims = Path(home.name) / "refusing-bin"
        shims.mkdir()
        cls.started_log = Path(home.name) / "started.log"
        for name in sorted(REFUSED_BINARIES):
            shim = shims / name
            shim.write_text(
                f'#!/bin/sh\necho "{name} $*" >> "{cls.started_log}"\nexit 97\n',
                encoding="utf-8",
            )
            shim.chmod(0o755)
        for variable, value in (
            ("PYTHONUSERBASE", os.environ.get("PYTHONUSERBASE", site.getuserbase())),
            ("HOME", str(Path(home.name) / "home")),
            ("CLAUDE_CONFIG_DIR", str(Path(home.name) / "home" / ".claude")),
            ("PATH", os.pathsep.join([str(shims), os.environ.get("PATH", "")])),
        ):
            cls.addClassCleanup(
                base._restore_environment, variable, os.environ.get(variable)
            )
            os.environ[variable] = value
        # close-round's final `readings` step reads the Claude catalogue under
        # CLAUDE_CONFIG_DIR on every runtime and refreshes a stale one with a
        # headless `claude -p` call; a fresh one here means it starts none.
        write_cache(
            Path(os.environ["CLAUDE_CONFIG_DIR"])
            / "cache"
            / "model-catalog"
            / "fixture.json"
        )
        super().setUpClass()
        cls.listing = cls.temporary_root / "agy-models.txt"
        cls.listing.write_text(LIVE_LISTING, encoding="utf-8")

    def setUp(self) -> None:
        super().setUp()
        refusing = patch.object(subprocess, "Popen", _RefusingPopen)
        refusing.start()
        self.addCleanup(refusing.stop)
        #: The next launch's earliest minute: launches never overlap and never precede
        #: the declarations their round wrote before them.
        self.next_slot = datetime.now(UTC).replace(microsecond=0)
        self.launches = 0
        self.judgment_out: dict[str, Path] = {}
        #: Each judgment role's launch result, whose `launch.collect` the host runs.
        self.judgment_launch: dict[str, dict[str, Any]] = {}
        #: Each `--collect` result, in the order the host ran them.
        self.collected: list[dict[str, Any]] = []
        #: A refusal the next `--collect` must end in, and the stderr it printed.
        self.collect_refusal: tuple[int, str] | None = None
        self.refused: str | None = None
        #: Judgment members whose board return differs from their post by one byte.
        self.altered: frozenset[str] = frozenset()
        self.writer_collections: list[Path] = []
        #: Every collection record a stand-in `retain` wrote, in launch order.
        self.retained: list[Path] = []
        #: (role, member, the model its plan names, the model its records carry).
        self.admitted_models: list[tuple[str, str, str, str]] = []
        #: Each file a writer wrote by following its brief, and the value it wrote.
        self.written: dict[str, str] = {}

    # --- the runtime arguments ------------------------------------------------------

    def step(
        self,
        path: str,
        step: str,
        script: str,
        *arguments: str,
        refusal: tuple[int, str] | None = None,
        environment: dict[str, str] | None = None,
        expected_status: str = "ok",
    ) -> dict[str, Any]:
        argv = list(arguments)
        command = argv[0] if argv else ""
        listing = ["--agy-models", str(self.listing)]
        if script == "wave_driver.py" and command in {"prepare", "launch-verify"}:
            argv += ["--orchestrator-runtime", agy_models.ANTIGRAVITY_RUNTIME, *listing]
        elif script == "wave_driver.py" and command == "launch-outcome":
            argv += ["--runtime", agy_models.ANTIGRAVITY_RUNTIME, *listing]
            # Each real admission's owners derive from its run nonce, and the
            # closing outcome refuses the verifier's verdict owner.
            nonce = argv.index("--run-nonce") + 1
            argv[nonce] += "-outcome"
        elif script == "round_close.py" and command == "report-kit":
            argv[argv.index("--runtime") + 1] = agy_models.ANTIGRAVITY_RUNTIME
            argv += listing
        result = super().step(
            path,
            step,
            script,
            *argv,
            refusal=refusal,
            environment=environment,
            expected_status=expected_status,
        )
        if command in {"launch-verify", "launch-outcome"} and refusal is None:
            role = "verifier" if command == "launch-verify" else "outcome-owner"
            self.judgment_out[role] = Path(argv[argv.index("--out") + 1])
            self.judgment_launch[role] = result
        return result

    def close_round(
        self,
        path: str,
        run_id: str,
        wave: int,
        *,
        final: bool = False,
        retain: bool = False,
        extra: tuple[str, ...] = (),
        expected_status: str = "ok",
    ) -> dict[str, Any]:
        """Close-round's `retain` step admits each writer's collection record."""
        return super().close_round(
            path,
            run_id,
            wave,
            final=final,
            retain=True,
            extra=extra,
            expected_status=expected_status,
        )

    # --- the swarm members ------------------------------------------------------------

    def conversation(self, plan: Path, name: str) -> str:
        return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{self.id()}/{plan}/{name}"))

    def swarm(
        self,
        plan_path: Path,
        posts: dict[str, str],
        records_dir: Path,
        *,
        workspaces: dict[str, Path] | None = None,
        conversations: dict[str, str] | None = None,
        provisioned: dict[str, Path] | None = None,
        altered: frozenset[str] = frozenset(),
        blocked: frozenset[str] = frozenset(),
    ) -> dict[str, str]:
        """Replay one coordinator executing *plan_path*, then `kill`, then `retain`.

        A `share` writer's work is carried by `collect_heads` into its
        *provisioned* worktree before the stand-in `kill` removes its `share`
        worktree and branch. Returns each member's issue instant.
        """

        plan, _digest = agy_models.load_plan(plan_path)
        records_root = self.directory / "agy-records" / f"launch-{self.launches}"
        slot = max(self.next_slot, datetime.now(UTC).replace(microsecond=0))
        self.next_slot = slot + timedelta(minutes=1)
        self.launches += 1
        coordinator = self.conversation(plan_path, "coordinator")
        names = [member["name"] for member in plan["members"]]
        bound = conversations or {
            name: self.conversation(plan_path, name) for name in names
        }
        spaces = workspaces or dict.fromkeys(names, self.root)
        render = {
            "coordinator": coordinator,
            "conversations": bound,
            "slot": slot,
            "posts": posts,
            "workspaces": spaces,
            "altered": altered,
            "blocked": blocked,
        }
        render_swarm(records_root, plan, killed=False, **render)
        heads = None
        if provisioned is not None:
            heads = records_dir / "heads.json"
            heads.parent.mkdir(parents=True, exist_ok=True)
            collected = agy_models.collect_heads(
                plan_path,
                repo=self.root,
                records_root=records_root,
                coordinator=coordinator,
                worktrees=provisioned,
            )
            heads.write_text(json.dumps(collected, indent=2) + "\n", encoding="utf-8")
            for name in names:
                share = spaces[name]
                branch = git_branch(share)
                base.git(self.root, "worktree", "remove", "--force", str(share))
                base.git(self.root, "branch", "-D", branch)
        issued = render_swarm(records_root, plan, killed=True, **render)
        written = agy_models.retain(
            plan_path,
            records_root=records_root,
            coordinator=coordinator,
            records_dir=records_dir,
            heads_path=heads,
            agy_version=AGY_VERSION,
        )
        self.retained.extend(written)
        for member, record in zip(plan["members"], written, strict=True):
            applied = json.loads(record.read_text(encoding="utf-8"))["member"]
            self.admitted_models.append(
                (
                    plan["role"],
                    member["name"],
                    member["model"],
                    applied["applied_model"],
                )
            )
        return issued

    def writer_commits(
        self,
        run_id: str,
        *,
        stacked: bool = False,
        cards: tuple[str, ...] | None = None,
        suffix: str = "",
    ) -> list[str]:
        """Each plan member is added as agy adds it and works as its board brief says.

        The stand-in `swarm add` refuses a name agy's swarm refuses and gives the
        member a `share` worktree at the plan's base; the member then does only
        what `follow_brief` reads from the board brief its `add` call carries.
        """

        launch = json.loads(
            (self.records / run_id / "launch-input.json").read_text(encoding="utf-8")
        )
        plan_path = Path(launch["agy"]["plan"])
        plan, _digest = agy_models.load_plan(plan_path)
        agents = {agent["agy_member"]: agent for agent in launch["agents"]}
        shares: dict[str, Path] = {}
        posts: dict[str, str] = {}
        for member in plan["members"]:
            name = member["name"]
            if not agy_accepts(name):
                raise AssertionError(AGY_NAME_REFUSAL.format(name=name))
            share = self.directory / "agy-share" / f"{run_id}-{name}"
            branch = f"swarm-{name}-{hashlib.sha256(name.encode()).hexdigest()[:8]}"
            base.git(
                self.root,
                "worktree",
                "add",
                "--quiet",
                "-b",
                branch,
                str(share),
                plan["base"],
            )
            workdir, owned = follow_brief(member["add_brief"], share, name + suffix)
            self.written.update(dict.fromkeys(owned, name + suffix))
            shares[name] = share
            posts[name] = f"HEAD={base.git(workdir, 'rev-parse', 'HEAD')} PWD={workdir}"
        records_dir = Path(launch["agy"]["records_dir"])
        self.swarm(
            plan_path,
            posts,
            records_dir,
            workspaces=shares,
            provisioned={
                name: Path(agent["worktree"]) for name, agent in agents.items()
            },
        )
        self.writer_collections.extend(
            records_dir / name / "collection.json" for name in agents
        )
        return [
            base.git(Path(agent["worktree"]), "rev-parse", "HEAD")
            for agent in agents.values()
        ]

    def signer_run_id(self, path: str) -> str:
        return self.conversation(Path(path), "report-signer")

    def _report_native(self, route_path: str, role: str, path: str) -> Path:
        """The signer's collection record, retained from the kit's signer plan."""

        run = Path(route_path).parent
        plan_path = run / f"{role}.agy-plan.json"
        plan, _digest = agy_models.load_plan(plan_path)
        [member] = plan["members"]
        self.swarm(
            plan_path,
            {member["name"]: "signed"},
            run / "agy",
            conversations={member["name"]: self.signer_run_id(path)},
        )
        return run / "agy" / member["name"] / "collection.json"

    def launch_outcome(
        self,
        path: str,
        verification: str,
        collections: tuple[Path, ...] = (),
        *,
        include_ledger: bool = True,
        guide: str | None = None,
        suffix: str = "",
    ) -> dict[str, Any]:
        """The owner reads at `--target`, where `--collect` admits it: a clean clone at HEAD."""
        target = self.directory / f"{path}{suffix}-outcome-target"
        base.git(self.root, "clone", "--shared", "--quiet", str(self.root), str(target))
        return super().launch_outcome(
            path,
            verification,
            collections,
            include_ledger=include_ledger,
            guide=guide,
            suffix=suffix,
        )

    def protected_admission(
        self, path: str, role: str, request: dict[str, Any]
    ) -> dict[str, Any]:
        """Under agy no admission exists while the member drafts: the fence is `{}`."""
        return {}

    def _report_publish(
        self,
        path: str,
        report: str,
        facts: dict[str, Any],
        *,
        step: str = "report-publish",
        guide: str | None = None,
    ) -> dict[str, Any]:
        """A judgment report is the member's draft with the host's record bound in.

        The member drafts from the payload its launch wrote; after `kill` and
        `retain` the host runs the launch's `collect` command, and publication
        renders the same facts with that record, which must equal the bound
        report byte for byte. A refused collect publishes nothing.
        """

        member = JUDGMENT_REPORTS.get(str(facts.get("role")))
        if member is None or facts.get("admission") != {}:
            return super()._report_publish(path, report, facts, step=step, guide=guide)
        collected = self.judge(path, member, judgment_draft(facts, report, self.root))
        if collected is None:
            return {}
        record = json.loads(Path(collected["admission"]).read_text(encoding="utf-8"))
        published = super()._report_publish(
            path, report, {**facts, "admission": record}, step=step, guide=guide
        )
        self.assertEqual(
            Path(collected["report"]).read_bytes(), (self.root / report).read_bytes()
        )
        return published

    def judge(self, path: str, role: str, text: str) -> dict[str, Any] | None:
        """Judgment *role*'s member acts on its payload; the host then collects it.

        The member reads the payload its board brief names. If the envelope makes
        its admission host-bound it writes *text* to the envelope's draft path
        and posts that path, its byte count and SHA-256; otherwise the admission
        must precede reading, and with no record yet it posts the live
        `[blocked]`. After `kill` and `retain` the host runs the launch's
        `collect` command. Returns its result, or None when it refused.
        """

        out = self.judgment_out[role]
        plan_path = out / f"agy-{role}-plan.json"
        plan, _digest = agy_models.load_plan(plan_path)
        [member] = plan["members"]
        name = member["name"]
        envelope = received_envelope(member["add_brief"])
        blocked = "native_admission" not in envelope
        if blocked:
            self.assertEqual(False, (out / "agy" / name / "collection.json").exists())
            post = PRE_ADMISSION_DEADLOCK
        else:
            draft = Path(envelope["report_draft"])
            draft.parent.mkdir(parents=True, exist_ok=True)
            draft.write_text(text, encoding="utf-8")
            data = draft.read_bytes()
            post = f"{draft} {len(data)} B SHA-256 {hashlib.sha256(data).hexdigest()}"
        self.swarm(
            plan_path,
            {name: post},
            out / "agy",
            altered=self.altered & {name},
            blocked=frozenset({name}) if blocked else frozenset(),
        )
        collect = shlex.split(self.judgment_launch[role]["launch"]["collect"])
        self.assertEqual(
            ["python3", str((base.ROOT / "tools" / "wave_driver.py").resolve())],
            collect[:2],
        )
        result = base.run_toolkit_step(
            self,
            path,
            f"{role}-collect",
            "wave_driver.py",
            collect[2:],
            cwd=self.root,
            refusal=self.collect_refusal,
        )
        if self.collect_refusal is not None:
            self.refused = result["refusal"]
            return None
        self.collected.append(result)
        return result

    def terminal_runtime(self, records: Path) -> dict[str, str]:
        return {
            "orchestrator_runtime": agy_models.ANTIGRAVITY_RUNTIME,
            "execution_runtime": agy_models.ANTIGRAVITY_RUNTIME,
            "record": str(records / "agy" / "terminal-owner" / "collection.json"),
            "catalogue": str(self.listing),
        }

    def terminal_owner_fixture(self) -> None:
        """No runtime to stand in for: the owner is a swarm member the plan names."""

    def terminal_member(self, path: str, launched: dict[str, Any]) -> dict[str, Any]:
        """The terminal owner posts the result, is killed and retained, then collected."""

        self.assertEqual(
            ("launched", "terminal-owner", FLOOR_ID),
            (launched["state"], launched["member"], launched["model"]),
        )
        self.swarm(
            Path(launched["plan"]),
            {"terminal-owner": json.dumps(self.result)},
            Path(launched["records_dir"]),
        )
        return self.terminal_call(
            path, ["terminal", "--context", str(self.context), "--collect"]
        )

    # --- the cell -----------------------------------------------------------------------

    def agy_chain(self, path: str) -> None:
        _implementation, verification, collections, observed, resumed = (
            self.first_chain_round(path)
        )
        assert observed is not None and resumed is not None
        self.assertEqual(("verify clean", []), (resumed["phase"], resumed["dirty"]))
        launched = self.launch_outcome(
            path,
            verification,
            (*collections, self.records / f"verify-{path}" / "collect-final.json"),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (launched["status"], launched["command"])
        )
        resumed = self.finish_closing_outcome(path, verification, collections, observed)
        self.assertEqual(True, resumed["cycle_complete"])
        self.assertEqual(
            [("collect", "ok", "verifier"), ("collect", "ok", "outcome-owner")],
            [(row["command"], row["status"], row["member"]) for row in self.collected],
        )
        self.assertEqual(
            [
                (role, name, planned, planned)
                for role, name, planned, _ in self.admitted_models
            ],
            self.admitted_models,
        )
        self.assertEqual(
            [
                ("verifier", FLOOR_ID),
                ("outcome-owner", FLOOR_ID),
                ("terminal-owner", FLOOR_ID),
            ],
            [
                (role, model)
                for role, _name, model, _applied in self.admitted_models
                if role in agy_models.JUDGMENT_ROLES
            ],
        )
        self.assertEqual(
            ["writer", "signer", *agy_models.JUDGMENT_ROLES],
            list(dict.fromkeys(role for role, *_rest in self.admitted_models)),
        )
        outcome = base.rooted(
            self.artifact_root, f"docs/audits/outcome-review-{path}-20261130-1200.md"
        )
        self.assertEqual(
            [(FLOOR_ID, "xhigh"), (FLOOR_ID, "xhigh")],
            [self.admitted_pair(report) for report in (verification, outcome)],
        )
        self.assertEqual([], self.started_binaries())
        # Every member admitted with recorded errors in its database; the proof
        # before IV-03's repair refuses each one as it refused the live writer.
        self.assertEqual(
            (
                ["complete"] * len(self.retained),
                [UNFINISHED_STEP] * len(self.retained),
            ),
            (
                [
                    protected_runtime_record.agy_member_return(record)["terminal_state"]
                    for record in self.retained
                ],
                [status_three_everywhere(record) for record in self.retained],
            ),
        )
        # Each writer's uncommitted bytes were carried in and committed by close-round.
        self.assertEqual(
            (
                sorted(card.file for card in self.package_cards),
                {
                    relative: f"VALUE = {value!r}"
                    for relative, value in self.written.items()
                },
            ),
            (
                sorted(self.written),
                {
                    relative: base.git(self.root, "show", f"HEAD:{relative}")
                    for relative in self.written
                },
            ),
        )

    def admitted_pair(self, report: str) -> tuple[str, str]:
        """The model and effort a published report's protected admission accepted."""
        payload, errors = report_preflight.admission_payload(
            (self.root / report).read_text(encoding="utf-8")
        )
        self.assertEqual([], errors)
        assert payload is not None
        receipt = json.loads(payload)["direct_launch_receipt"]
        return receipt["accepted_model"], receipt["accepted_effort"]

    def started_binaries(self) -> list[str]:
        """Every agy, Claude or Codex start a step made, as its refusing shim logged it."""
        if not self.started_log.exists():
            return []
        return self.started_log.read_text(encoding="utf-8").splitlines()


def git_branch(worktree: Path) -> str:
    return base.git(worktree, "rev-parse", "--abbrev-ref", "HEAD")


class LegacyAgyChainTests(AgyDeliveryFixture):
    def test_agy(self) -> None:
        self.agy_chain("legacy_agy")

    def launched_verifier(self, path: str) -> tuple[str, str, str]:
        """Writers, close-round, report and `launch-verify`, as the chain runs them.

        Returns the implementation report, the launched head and the verification
        report's path.
        """
        cards = tuple(card.card for card in self.package_cards)
        run_ids = tuple(f"{path}-run-{card.wave}" for card in self.package_cards)
        for index, (card, run_id) in enumerate(
            zip(self.package_cards, run_ids, strict=True)
        ):
            self.prepare(path, run_id, wave=card.wave)
            self.writer_commits(run_id)
            final = index == len(run_ids) - 1
            self.assertEqual(
                "ok", self.close_round(path, run_id, card.wave, final=final)["status"]
            )
        self.retain_final_writer_captures(run_ids[-1])
        implementation = self.stub_implementation_report(
            path,
            run_ids,
            cards=cards,
            wave_status=(
                "wave 1: blocked — the first wave closed before final integration; "
                "wave 2: 0 (marker present, log 13B)"
            ),
        )
        collections = tuple(self.records / run / "collect.json" for run in run_ids)
        self.launch_verify(path, implementation, collections=collections, cards=cards)
        return (
            implementation,
            base.git(self.root, "rev-parse", "HEAD"),
            base.rooted(self.artifact_root, base.VERIFICATION_REPORT),
        )

    def refused_verification(
        self, implementation: str, path: str, refusal: tuple[int, str]
    ) -> None:
        """The verifier drafts or blocks, and the host's `--collect` ends in *refusal*."""
        self.collect_refusal = refusal
        self._verification_report(
            implementation,
            card_outcomes=dict.fromkeys(
                (card.card for card in self.package_cards), "verified"
            ),
            log_path=path,
        )

    def admission_first(self, out: Path) -> None:
        """Rewrite *out*'s verifier launch as the launch wrote it before IV-01's repair.

        That envelope carried the ordinary publication and no `native_admission`,
        so its payload orders the member's admission before any reading. The
        payload and binding are `context_packet`'s own, and the plan and call are
        `publish_agy_dispatch`'s, as `launch-verify` writes them.
        """
        context_path = out / "launch-context.json"
        context = json.loads(context_path.read_text(encoding="utf-8"))
        envelope = context["protected_dispatch"]["envelope"]
        del envelope["native_admission"]
        envelope["publication"] = wave_driver.VERIFY_PUBLICATION
        context_path.write_text(json.dumps(context, indent=1) + "\n", encoding="utf-8")
        plan, _digest = agy_models.load_plan(out / "agy-verifier-plan.json")
        prompt = Path(plan["members"][0]["brief"]["path"])
        binding_path = Path(envelope["payload_binding"])
        subprocess.run(
            [
                sys.executable,
                str(base.ROOT / "tools" / "context_packet.py"),
                "protected-payload",
                "--context",
                str(context_path),
                "--output",
                str(prompt),
                "--binding-output",
                str(binding_path),
            ],
            cwd=self.root,
            env=base.child_environment(None),
            check=True,
            capture_output=True,
        )
        calls = out / "dispatch-calls.json"
        [call] = json.loads(calls.read_text(encoding="utf-8"))
        wave_driver.publish_agy_dispatch(
            {"dispatch-calls": calls},
            call,
            json.loads(binding_path.read_text(encoding="utf-8")),
            role="verifier",
            run=envelope["run_nonce"],
            base=envelope["expected_base"],
            listing=LIVE_LISTING,
            prompt=prompt,
            tier_name=envelope["reasoning_tier"],
            resolved_model=envelope["resolved_model"],
            efforts=[envelope["resolved_effort"]],
        )

    def test_an_altered_verifier_return_refuses_at_admission(self) -> None:
        path = "agy_refusal"
        implementation, head, verification = self.launched_verifier(path)
        self.altered = frozenset({"verifier"})
        self.refused_verification(implementation, path, (2, "unaltered return"))
        collection = (
            self.judgment_out["verifier"] / "agy" / "verifier" / "collection.json"
        )
        self.assertEqual(
            (
                "wave driver: WAVE_DRIVER_AGY_ADMISSION: member 'verifier' collection "
                f"{collection}: Antigravity unaltered return: member 'verifier' has a "
                "board row that differs from its post; publication refused",
                head,
                False,
            ),
            (
                self.refused,
                base.git(self.root, "rev-parse", "HEAD"),
                (self.root / verification).exists(),
            ),
        )

    def test_the_admission_first_payload_blocks_the_verifier(self) -> None:
        """Negative control: the payload before IV-01's repair reproduces the live block."""
        path = "agy_admission_first"
        implementation, head, verification = self.launched_verifier(path)
        out = self.judgment_out["verifier"]
        self.admission_first(out)
        self.refused_verification(implementation, path, (2, "posted [blocked]"))
        self.assertEqual(
            (
                "wave driver: WAVE_DRIVER_AGY_ADMISSION: member 'verifier' posted "
                f"[blocked]: {json.dumps(PRE_ADMISSION_DEADLOCK)}; publication refused",
                head,
                False,
                False,
            ),
            (
                self.refused,
                base.git(self.root, "rev-parse", "HEAD"),
                (self.root / verification).exists(),
                (out / "agy-admission.json").exists(),
            ),
        )


class NewAgyChainTests(AgyDeliveryFixture):
    artifact_root = base.LAYOUT_NEW_ROOT
    package_cards = chain.THREE_CARD_PACKAGE

    def test_agy(self) -> None:
        self.agy_chain("new_agy")


if __name__ == "__main__":
    unittest.main()
