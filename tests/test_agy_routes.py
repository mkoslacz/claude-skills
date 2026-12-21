"""IMPL-4 and IMPL-5: the agy route at every protected step.

`wave_driver.py prepare --orchestrator-runtime antigravity` renders the Claude
route's briefs and worktrees and writes the writer swarm plan in place of the
Workflow script; close-round admits each writer's collection record through the
`antigravity` adapter; `round_close.py report-route`/`report-kit --runtime
antigravity` resolve and plan the signer, and `report-author` admits its
collection. `launch-verify`, `launch-outcome` and `round_close.py terminal` write
one judgment-role plan at the floor; admission and `terminal --collect` read its
member's collection through the adapter. Every collection here is built from
IMPL-2's committed fixtures, re-bound to this test's own plan, member, model and
worktree.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import shlex
import shutil
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests import test_terminal_owner as terminal_tests
from tests import test_wave_driver as base
from tests import test_wave_driver_2 as wave_two
from tests.claude_model_fixture import write_cache
from tests.test_agy_models import LIVE_LISTING
from tests.test_agy_native_records import (
    E10,
    E11,
    FIXTURES,
    MEMBERS,
    executor_metadata,
    jsonl,
)
from tests.test_wave_driver import GUIDE_PATH, STUB, drive, git
from tools import (
    agy_models,
    context_packet,
    implementation_authorship,
    protected_runtime_record,
    report_preflight,
    round_close,
    round_evidence,
    terminal_owner,
    wave_driver,
)
from tools.protected_runtime_record import (
    ADAPTERS,
    ProtectedAdmissionError,
    _agy_retained_paths,
)
from tools.refusal_route import next_step

ADAPTER = ADAPTERS["antigravity"]
#: The model each fixture member ran, replaced by the model its plan names.
FIXTURE_MODELS = {"alpha": "gemini-4-neon-low", "reviewer": "gemini-4-neon-high"}
WRITER_CONVERSATIONS = (
    "11111111-2222-4333-8444-555555555555",
    "66666666-7777-4888-9999-aaaaaaaaaaaa",
)
SIGNER_CONVERSATION = "bbbbbbbb-cccc-4ddd-8eee-ffffffffffff"
JUDGE_CONVERSATION = "cccccccc-dddd-4eee-8fff-000000000000"
FLOOR_ID = "gemini-4-neon-xhigh"
#: The `error_details` agy recorded for a rejected `read_file` (live writer
#: 424f867f-fb01-41e9-8087-f303a8e83141, step 8): its message twice, fields 2 and 3.
_ERROR_TEXT = (
    b"declaring permissions: failed to parse path: calc.py must be an absolute "
    b"path: path is not absolute"
)
RECORDED_ERROR = b"\x12c" + _ERROR_TEXT + b"\x1ac" + _ERROR_TEXT


def _swapped(value: Any, swaps: list[tuple[str, str]]) -> Any:
    """*value* with every string, key included, rewritten through *swaps* in order."""

    if isinstance(value, str):
        for old, new in swaps:
            value = value.replace(old, new)
        return value
    if isinstance(value, list):
        return [_swapped(item, swaps) for item in value]
    if isinstance(value, dict):
        return {
            _swapped(key, swaps): _swapped(item, swaps) for key, item in value.items()
        }
    return value


def agy_collection(
    directory: Path,
    fixture: str,
    *,
    name: str,
    conversation: str,
    model: str,
    brief: str,
    plan_sha256: str,
    head: dict[str, str] | None = None,
    returned: str | None = None,
    extra_swaps: tuple[tuple[str, str], ...] = (),
    steps: dict[int, tuple[int, bytes]] | None = None,
) -> Path:
    """One `agy-swarm-collection-v1` built from IMPL-2's *fixture* member.

    The member is renamed *name*, runs *model* under *conversation* and was briefed
    with *brief* (its plan's `add_brief`); *returned*, when given, replaces the
    text of its one terminal post after its marker, and *extra_swaps* rewrite any
    other string last; *steps* replaces the `status` and `error_details` of the
    database steps it names. Every retained file is rewritten to agree, so the
    adapter's four proofs hold for the new identity.
    """

    case, coordinator, old_conversation = MEMBERS[fixture]
    source = FIXTURES / case
    old_paths = _agy_retained_paths(coordinator, old_conversation)
    new_paths = _agy_retained_paths(coordinator, conversation)
    board_rows = [
        json.loads(line)
        for line in (source / old_paths["board"]).read_text().splitlines()
        if line
    ]
    old_brief = next(
        row["text"][len(fixture) + 2 :]
        for row in board_rows
        if row.get("kind") == "brief" and row["text"].startswith(f"@{fixture} ")
    )
    old_return = next(
        row["text"].split("] ", 1)[1]
        for row in board_rows
        if row.get("agent") == fixture
    )
    swaps = [
        *([(old_return, returned)] if returned is not None else []),
        (old_brief, brief),
        (FIXTURE_MODELS[fixture], model),
        (old_conversation, conversation),
        (fixture, name),
        *extra_swaps,
    ]
    root = directory / "retained"
    if root.exists():
        shutil.rmtree(root)
    for role, relative in old_paths.items():
        target = root / new_paths[role]
        target.parent.mkdir(parents=True, exist_ok=True)
        if role == "database":
            continue
        text = (source / relative).read_text()
        if role == "summaries":
            data: Any = [
                row
                for row in json.loads(text)
                if row["conversation_id"] in {coordinator, old_conversation}
            ]
        elif relative.endswith(".jsonl"):
            data = [json.loads(line) for line in text.splitlines() if line]
        else:
            data = json.loads(text)
        data = _swapped(data, swaps)
        target.write_text(
            jsonl(data) if relative.endswith(".jsonl") else json.dumps(data)
        )
    stored = json.loads(
        (source / "conversations" / f"{old_conversation}.rows.json").read_text()
    )
    connection = sqlite3.connect(root / new_paths["database"])
    connection.execute("create table executor_metadata (idx integer, data blob)")
    connection.execute(
        "create table steps (idx integer, status integer, error_details blob)"
    )
    connection.executemany(
        "insert into executor_metadata values (?, ?)",
        [(row["idx"], executor_metadata(model)) for row in stored["executor_metadata"]],
    )
    connection.executemany(
        "insert into steps values (?, ?, ?)",
        [
            (row["idx"], *(steps or {}).get(row["idx"], (row["status"], None)))
            for row in stored["steps"]
        ],
    )
    connection.commit()
    connection.close()
    members = json.loads((root / new_paths["members"]).read_text())["members"]
    record = {
        "schema": agy_models.COLLECTION_SCHEMA,
        "agy_version": "1.5.22",
        "plan": {"path": "plan.json", "sha256": plan_sha256},
        "coordinator": coordinator,
        "member": {
            "name": name,
            "conversation_id": conversation,
            "workspace_mode": members[name]["workspace_mode"],
            "applied_model": model,
            "add_brief_sha256": hashlib.sha256(brief.encode()).hexdigest(),
        },
        "head": head,
        "retained_root": "retained",
        "retained": {
            relative: hashlib.sha256((root / relative).read_bytes()).hexdigest()
            for relative in new_paths.values()
        },
    }
    path = directory / "collection.json"
    path.write_text(json.dumps(record, indent=2) + "\n")
    return path


def run_quietly(call: Any, argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = call(argv)
    return code, out.getvalue(), err.getvalue()


class AgyWriterFixture(base.GitFixture):
    """The wave driver's git fixture with a saved `agy models` listing."""

    def setUp(self) -> None:
        super().setUp()
        self.listing = self.directory / "agy-models.txt"
        self.listing.write_text(LIVE_LISTING, encoding="utf-8")

    def agy_prepare(
        self, *extra: str, listing: Path | None = None, run_id: str = "run-1"
    ) -> tuple[int, str, str]:
        return drive(
            "prepare",
            GUIDE_PATH,
            "1",
            self.base,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--run-id",
            run_id,
            "--json",
            "--orchestrator-runtime",
            "antigravity",
            "--agy-models",
            str(listing or self.listing),
            *extra,
        )

    def launch(self, run_id: str = "run-1") -> dict[str, Any]:
        return dict(
            json.loads(
                (self.records_root / run_id / "launch-input.json").read_text(
                    encoding="utf-8"
                )
            )
        )


def agy_accepts(name: str) -> bool:
    """agy's `swarm add` name rule, restated from its own refusal independently of
    the subject: lowercase letters, digits, - or _, starting with a letter or digit."""

    allowed = set("abcdefghijklmnopqrstuvwxyz0123456789-_")
    return name[:1].isalnum() and set(name) <= allowed


def without_worktree(brief: str, worktree: str) -> str:
    """*brief* with the provisioned-worktree lines the Claude route renders taken out."""

    head, rest = brief.split("## Working directory\n", 1)
    _section, tail = rest.split("## Mandatory HEAD precondition\n", 1)
    return (head + "## Mandatory HEAD precondition\n" + tail).replace(
        f"Work in `{worktree}`.\n",
        "Use the workspace assigned by the launch runtime.\n",
    )


class AgyWriterPlanTests(AgyWriterFixture):
    def test_the_writer_plan_carries_the_claude_route_s_briefs(self) -> None:
        claude = self.prepare(run_id="run-1")
        calls = json.loads(Path(claude["calls"]).read_text(encoding="utf-8"))
        claude_briefs = [
            (
                call["writer_dispatch"]["brief"],
                Path(call["writer_dispatch"]["brief"]).read_text(encoding="utf-8"),
                call["worktree"],
            )
            for call in calls
        ]
        claude_pairs = [
            (call["arguments"]["model"], call["arguments"]["effort"]) for call in calls
        ]
        for agent in claude["agents"]:
            git(self.root, "worktree", "remove", "--force", agent["worktree"])
        shutil.rmtree(self.records_root / "run-1")

        code, out, err = self.agy_prepare()
        self.assertEqual(0, code, err)
        result = json.loads(out)
        run_dir = self.records_root / "run-1"
        plan, plan_sha = agy_models.load_plan(Path(result["launch_script"]))
        briefs = [
            Path(member["brief"]["path"]).read_text(encoding="utf-8")
            for member in plan["members"]
        ]
        # The same rendering as the Claude route, at the same path, less only the
        # provisioned worktree: a `share` member works where agy puts it.
        self.assertEqual(
            (
                Path(result["launch_script"]),
                False,
                "writer",
                [
                    (member["brief"]["path"], member["brief"]["sha256"])
                    for member in plan["members"]
                ],
                briefs,
                [False, False],
                [member["model"] for member in plan["members"]],
                [member["workspace"] for member in plan["members"]],
                ["agent1-workstream-a", "agent2-workstream-b"],
                [True, True],
            ),
            (
                run_dir / "agy-writer-plan.json",
                (run_dir / "launch.workflow.js").exists(),
                plan["role"],
                [
                    (path, hashlib.sha256(text.encode()).hexdigest())
                    for path, text in zip(
                        [path for path, _text, _worktree in claude_briefs],
                        briefs,
                        strict=True,
                    )
                ],
                [
                    without_worktree(text, worktree)
                    for _path, text, worktree in claude_briefs
                ],
                [
                    worktree in brief
                    for brief, (_path, _text, worktree) in zip(
                        briefs, claude_briefs, strict=True
                    )
                ],
                [
                    agy_models.resolve(model, effort, LIVE_LISTING)
                    for model, effort in claude_pairs
                ],
                ["share", "share"],
                [member["name"] for member in plan["members"]],
                [agy_accepts(member["name"]) for member in plan["members"]],
            ),
        )
        self.assertEqual(
            {
                "plan": str(run_dir / "agy-writer-plan.json"),
                "plan_sha256": plan_sha,
                "records_dir": str(run_dir / "agy"),
                "models_file": str(self.listing.resolve()),
            },
            self.launch()["agy"],
        )

    def test_the_rendered_agy_calls_are_admitted_as_generated_bytes(self) -> None:
        code, out, err = self.agy_prepare()
        self.assertEqual(0, code, err)
        calls = json.loads(Path(json.loads(out)["calls"]).read_text(encoding="utf-8"))
        guide = self.root / GUIDE_PATH
        text = guide.read_text(encoding="utf-8")
        for call in calls:
            wave_driver.validate_writer_call(guide, text, 1, call)
        pinned = dict(calls[0])
        brief = Path(pinned["writer_dispatch"]["brief"])
        brief.write_text(
            brief.read_text(encoding="utf-8").replace(
                "Use the workspace assigned by the launch runtime.\n",
                f"Work in `{pinned['worktree']}`.\n",
            ),
            encoding="utf-8",
        )
        with self.assertRaises(wave_driver.WaveDriverError) as raised:
            wave_driver.validate_writer_call(guide, text, 1, pinned)
        self.assertEqual(
            "WRITER_TEST_SCOPE: brief differs from generated instructions "
            "(prefix, cards or suffix); "
            + next_step(
                wave_driver._driver(
                    "prepare", "<guide>", "<wave>", "<base>", "--run-id <new run id>"
                )
            ),
            str(raised.exception),
        )

    def test_the_declaration_records_the_agy_pair_and_its_claude_pair(self) -> None:
        code, out, err = self.agy_prepare()
        self.assertEqual(0, code, err)
        declared = json.loads(
            Path(json.loads(out)["tier_resolution"]).read_text(encoding="utf-8")
        )
        self.assertEqual(
            [
                (
                    "antigravity",
                    "gemini-4-neon-medium",
                    "medium",
                    {"model": "claude-sonnet-5-6", "effort": "high"},
                    f"agent{index}-workstream-{letter}.jsonl",
                )
                for index, letter in ((1, "A"), (2, "B"))
            ],
            [
                (
                    agent["runtime"],
                    agent["declared_model"],
                    agent["declared_effort"],
                    agent["claude"],
                    agent["record"],
                )
                for agent in declared["agents"]
            ],
        )

    def test_executor_choice_with_antigravity_refuses_by_name(self) -> None:
        code, _out, err = self.agy_prepare("--executor-choice", "d.md#D-01")
        self.assertEqual(
            (2, False),
            (code, (self.records_root / "run-1").exists()),
        )
        self.assertEqual(
            "wave driver: WAVE_DRIVER_AGY_ROUTE: --orchestrator-runtime antigravity "
            "is the agy writer route; --executor-choice choose the delegated Codex "
            "pipeline, another route; "
            + next_step(
                wave_driver._driver(
                    "prepare",
                    "<guide>",
                    "<wave>",
                    "<base>",
                    "--orchestrator-runtime antigravity "
                    "--agy-models <saved agy models listing>",
                )
            )
            + "\n",
            err,
        )

    def test_a_listing_lacking_a_writer_id_refuses_before_any_worktree(self) -> None:
        listing = self.directory / "short-listing.txt"
        listing.write_text(
            LIVE_LISTING.replace("gemini-4-neon-medium\t", "retired\t"),
            encoding="utf-8",
        )
        worktrees_before = git(self.root, "worktree", "list", "--porcelain")
        code, _out, err = self.agy_prepare(listing=listing)
        self.assertEqual(
            (
                2,
                "wave driver: WAVE_DRIVER_AGY_MODEL: Agent 1 — Workstream A: alpha: "
                "AGY_MODEL_ABSENT: line 'neon' at effort 'medium' "
                "(gemini-4-neon-medium) is not in the live `agy models` listing; "
                + next_step("agy models > <saved agy models listing>")
                + "\n",
                False,
                worktrees_before,
            ),
            (
                code,
                err,
                (self.records_root / "run-1").exists(),
                git(self.root, "worktree", "list", "--porcelain"),
            ),
        )


class AgyCloseRoundTests(AgyWriterFixture):
    """prepare → stand-in `collect-heads` and `retain` → close-round, two writers."""

    def setUp(self) -> None:
        super().setUp()
        self.toolkit = self.directory / "stub-toolkit"
        (self.toolkit / "tools").mkdir(parents=True)
        for name in base.StubToolkitFixture.TOOLS:
            (self.toolkit / "tools" / name).write_text(STUB, encoding="utf-8")
        self.log = self.directory / "stub-log.json"
        for variable, value in (
            ("WAVE_DRIVER_STUB_LOG", str(self.log)),
            ("WAVE_DRIVER_STUB_COMMIT_INDEX", "1"),
        ):
            os.environ[variable] = value
            self.addCleanup(os.environ.pop, variable, None)
        code, _out, err = self.agy_prepare()
        self.assertEqual(0, code, err)
        self.declared = self.launch()
        self.base = self.declared["base"]
        plan, self.plan_sha = agy_models.load_plan(Path(self.declared["agy"]["plan"]))
        self.members = {member["name"]: member for member in plan["members"]}
        self.collections: dict[str, Path] = {}
        for agent, conversation in zip(
            self.declared["agents"], WRITER_CONVERSATIONS, strict=True
        ):
            worktree = Path(agent["worktree"])
            owned = worktree / agent["files"][0]
            owned.write_text(f"# {agent['agy_member']} wrote this\n", encoding="utf-8")
            member = self.members[agent["agy_member"]]
            self.collections[agent["agy_member"]] = agy_collection(
                Path(self.declared["agy"]["records_dir"]) / agent["agy_member"],
                "alpha",
                name=agent["agy_member"],
                conversation=conversation,
                model=member["model"],
                brief=member["add_brief"],
                plan_sha256=self.plan_sha,
                head={
                    "tree": agy_models.worktree_tree(worktree),
                    "head": self.base,
                },
            )

    def close_round(self) -> dict[str, Any]:
        code, out, err = drive(
            "close-round",
            "1",
            "run-1",
            "--root",
            str(self.root),
            "--records-root",
            str(self.records_root),
            "--toolkit",
            str(self.toolkit),
            "--records",
            str(self.directory / "launch-records"),
            "--skip",
            "commit=fixture omits commit",
            "--skip",
            "context=fixture omits context",
            "--gate-command",
            "python3 -m unittest discover",
        )
        self.assertEqual(False, code == 2, err)
        return dict(json.loads(out))

    def retain_step(self, result: dict[str, Any]) -> dict[str, Any]:
        return next(step for step in result["steps"] if step["step"] == "retain")

    def test_close_round_integrates_both_writers_from_their_collections(self) -> None:
        result = self.close_round()
        retained = json.loads(
            Path(f"{self.retain_step(result)['log']}.out").read_text(encoding="utf-8")
        )
        stub_calls = json.loads(self.log.read_text(encoding="utf-8"))
        captures = [
            (
                call["argv"][call["argv"].index("--runtime") + 1],
                call["argv"][call["argv"].index("--record") + 1],
            )
            for call in stub_calls
            if call["tool"] == "round_evidence.py" and call["argv"][0] == "capture"
        ]
        heads = [
            git(Path(agent["worktree"]), "rev-parse", "HEAD")
            for agent in self.declared["agents"]
        ]
        integrate = next(
            call["argv"]
            for call in stub_calls
            if call["tool"] == "round_close.py" and call["argv"][0] == "integrate"
        )
        self.assertEqual(
            (
                "ok",
                [
                    {
                        "agent": agent["name"],
                        "member": agent["agy_member"],
                        "collection": str(self.collections[agent["agy_member"]]),
                        "record": agent["record"],
                        "writers": ADAPTER.read_writers(
                            self.collections[agent["agy_member"]]
                        )["writers"],
                    }
                    for agent in self.declared["agents"]
                ],
                [
                    ("antigravity", agent["record"])
                    for agent in self.declared["agents"]
                    for _ in range(2)
                ],
                [
                    f"# {agent['agy_member']} wrote this\n"
                    for agent in self.declared["agents"]
                ],
                heads,
            ),
            (
                result["status"],
                retained,
                captures,
                [
                    git(Path(agent["worktree"]), "show", f"HEAD:{agent['files'][0]}")
                    + "\n"
                    for agent in self.declared["agents"]
                ],
                [
                    integrate[index + 1]
                    for index, argument in enumerate(integrate)
                    if argument == "--writer"
                ],
            ),
        )
        self.assertEqual(
            [
                ADAPTER.read_writers(Path(agent["record"]))
                for agent in self.declared["agents"]
            ],
            [
                {
                    "writers": [
                        {
                            "joined_at": "2026-12-02T20:05:41Z",
                            "owner": conversation,
                            "terminal_state": "complete",
                        }
                    ]
                }
                for conversation in WRITER_CONVERSATIONS
            ],
        )

    def test_a_missing_collection_refuses_naming_the_writer(self) -> None:
        missing = self.collections["agent2-workstream-b"]
        missing.unlink()
        result = self.close_round()
        self.assertEqual(
            (
                "failed",
                "retain",
                "WaveDriverError: WAVE_DRIVER_AGY_COLLECTION: writer Agent 2 — "
                "Workstream B: beta (member agent2-workstream-b) has no collection "
                f"record {missing}; run `agy_models.py retain` after kill; "
                + next_step(
                    f"{wave_driver._tool('agy_models.py')} retain "
                    f"--plan {self.declared['agy']['plan']} "
                    "--coordinator <conversation ID> "
                    f"--records-dir {self.declared['agy']['records_dir']}"
                ),
            ),
            (
                result["status"],
                result["failed_step"],
                self.retain_step(result)["detail"],
            ),
        )

    def test_a_head_tree_other_than_the_worktree_refuses(self) -> None:
        agent = self.declared["agents"][0]
        worktree = Path(agent["worktree"])
        collected = json.loads(
            self.collections[agent["agy_member"]].read_text(encoding="utf-8")
        )["head"]
        (worktree / "stray.txt").write_text("after collection\n", encoding="utf-8")
        result = self.close_round()
        self.assertEqual(
            (
                "failed",
                "retain",
                "WaveDriverError: WAVE_DRIVER_AGY_HEAD: writer Agent 1 — Workstream "
                f"A: alpha collected tree {collected['tree']} at {collected['head']}; "
                f"its provisioned worktree {worktree} holds tree "
                f"{agy_models.worktree_tree(worktree)} at {self.base}; {next_step()}",
            ),
            (
                result["status"],
                result["failed_step"],
                self.retain_step(result)["detail"],
            ),
        )

    def test_a_member_on_another_model_refuses_at_close_round(self) -> None:
        agent = self.declared["agents"][0]
        member = self.members[agent["agy_member"]]
        worktree = Path(agent["worktree"])
        agy_collection(
            Path(self.declared["agy"]["records_dir"]) / agent["agy_member"],
            "alpha",
            name=agent["agy_member"],
            conversation=WRITER_CONVERSATIONS[0],
            model="gemini-4-neon-high",
            brief=member["add_brief"],
            plan_sha256=self.plan_sha,
            head={"tree": agy_models.worktree_tree(worktree), "head": self.base},
        )
        result = self.close_round()
        self.assertEqual(
            (
                "failed",
                "WaveDriverError: WAVE_DRIVER_AGY_MODEL: writer Agent 1 — Workstream "
                "A: alpha ran 'gemini-4-neon-high'; its plan member names "
                f"'gemini-4-neon-medium'; {next_step()}",
            ),
            (result["status"], self.retain_step(result)["detail"]),
        )

    def recollect_first(self, steps: dict[int, tuple[int, bytes]]) -> Path:
        """Agent 1's collection again, its database *steps* replaced."""

        agent = self.declared["agents"][0]
        member = self.members[agent["agy_member"]]
        return agy_collection(
            Path(self.declared["agy"]["records_dir"]) / agent["agy_member"],
            "alpha",
            name=agent["agy_member"],
            conversation=WRITER_CONVERSATIONS[0],
            model=member["model"],
            brief=member["add_brief"],
            plan_sha256=self.plan_sha,
            head={
                "tree": agy_models.worktree_tree(Path(agent["worktree"])),
                "head": self.base,
            },
            steps=steps,
        )

    def test_a_writer_that_recorded_tool_errors_is_integrated(self) -> None:
        # IV-03: steps 3 and 5 are alpha's `write_file` and `run_command` results;
        # agy recorded both as errors, as live writer 424f867f… did for two reads.
        collection = self.recollect_first(
            {3: (7, RECORDED_ERROR), 5: (7, RECORDED_ERROR)}
        )
        result = self.close_round()
        retained = json.loads(
            Path(f"{self.retain_step(result)['log']}.out").read_text(encoding="utf-8")
        )
        writers = [
            {
                "joined_at": "2026-12-02T20:05:41Z",
                "owner": WRITER_CONVERSATIONS[0],
                "terminal_state": "complete",
            }
        ]
        self.assertEqual(
            ("ok", writers, writers),
            (
                result["status"],
                retained[0]["writers"],
                ADAPTER.read_writers(collection)["writers"],
            ),
        )

    def test_an_unfinished_writer_step_still_refuses_at_close_round(self) -> None:
        for steps in ({5: (2, RECORDED_ERROR)}, {5: (7, b"")}):
            with self.subTest(steps=steps):
                self.recollect_first(steps)
                result = self.close_round()
                self.assertEqual(
                    (
                        "failed",
                        "retain",
                        "ProtectedAdmissionError: Antigravity collection: "
                        "conversation database holds an unfinished step",
                    ),
                    (
                        result["status"],
                        result["failed_step"],
                        self.retain_step(result)["detail"],
                    ),
                )

    def test_a_blocked_member_captures_as_a_blocked_writer(self) -> None:
        agent = self.declared["agents"][0]
        member = self.members[agent["agy_member"]]
        worktree = Path(agent["worktree"])
        directory = Path(tempfile.mkdtemp(dir=self.directory))
        record = agy_collection(
            directory,
            "alpha",
            name=agent["agy_member"],
            conversation=WRITER_CONVERSATIONS[0],
            model=member["model"],
            brief=member["add_brief"],
            plan_sha256=self.plan_sha,
            head={"tree": agy_models.worktree_tree(worktree), "head": self.base},
        )
        blocked = "@coordinator [blocked] cannot commit"
        retained = directory / "retained"
        paths = _agy_retained_paths(E11, WRITER_CONVERSATIONS[0])
        board = retained / paths["board"]
        board.write_text(
            board.read_text().replace(
                "@coordinator [done] HEAD=f0bf1b906559e35ad7281074b6a6512fd474ed66 "
                "PWD=/Users/botmateusz/.gemini/antigravity-cli/worktrees/"
                f"{E11}/swarm-{agent['agy_member']}-ffd43d7e",
                blocked,
            )
        )
        transcript = retained / paths["transcript"]
        rows = [json.loads(line) for line in transcript.read_text().splitlines()]
        for row in rows:
            for call in row.get("tool_calls") or ():
                if call.get("name") == "post_message":
                    call["args"]["text"] = blocked
        transcript.write_text(jsonl(rows))
        data = json.loads(record.read_text())
        for role in ("board", "transcript"):
            data["retained"][paths[role]] = hashlib.sha256(
                (retained / paths[role]).read_bytes()
            ).hexdigest()
        record.write_text(json.dumps(data))
        captured = round_evidence.capture(
            worktree,
            self.base,
            agent=agent["name"],
            runtime="antigravity",
            record=record,
        )
        self.assertEqual(
            (WRITER_CONVERSATIONS[0], "blocked", [agent["files"][0]]),
            (
                captured["owner"],
                captured["terminal_state"],
                sorted(captured["produced_entries"]),
            ),
        )


class AgySigningTests(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name).resolve()
        self.cache = write_cache(self.directory / "claude-catalogue.json")
        self.listing = self.directory / "agy-models.txt"
        self.listing.write_text(LIVE_LISTING, encoding="utf-8")

    def route(self, role: str) -> dict[str, Any]:
        code, out, err = run_quietly(
            round_close.main,
            [
                "report-route",
                "--role",
                role,
                "--runtime",
                "antigravity",
                "--agy-models",
                str(self.listing),
                "--catalogue",
                str(self.cache),
            ],
        )
        self.assertEqual(0, code, err)
        return dict(json.loads(out))

    def claude_route(self, role: str) -> dict[str, Any]:
        return dict(
            json.loads(
                json.dumps(
                    implementation_authorship.resolve_route(
                        role, "claude-code", catalogue=self.cache
                    )
                )
            )
        )

    def test_the_signer_resolves_the_judgment_floor(self) -> None:
        route, claude = self.route("signer"), self.claude_route("signer")
        self.assertEqual(
            (
                "antigravity",
                {"model": "gemini-4-neon-xhigh", "effort": "xhigh"},
                {"model": "gemini-4-neon-xhigh", "effort": "xhigh"},
                claude["resolved"],
                (claude["tier"], claude["profile"]),
            ),
            (
                route["runtime"],
                route["resolved"],
                route["arguments"],
                route["claude"],
                (route["tier"], route["profile"]),
            ),
        )

    def test_the_drafter_translates_its_claude_pair_and_is_never_floored(
        self,
    ) -> None:
        route, claude = self.route("drafter"), self.claude_route("drafter")
        translated = agy_models.resolve(
            claude["resolved"]["model"], claude["resolved"]["effort"], LIVE_LISTING
        )
        self.assertEqual(
            (claude["resolved"], translated, translated.rsplit("-", 1)[1], False),
            (
                route["claude"],
                route["resolved"]["model"],
                route["resolved"]["effort"],
                route["resolved"]["model"] == "gemini-4-neon-xhigh",
            ),
        )

    def test_report_kit_writes_a_signer_plan(self) -> None:
        root = self.directory / "target"
        guide = root / "docs" / "impl-guides" / "fixture.md"
        guide.parent.mkdir(parents=True)
        guide.write_text(
            "### IMPL-1: card 1\n\n#### Definition of Done\n- [ ] Complete.\n\n",
            encoding="utf-8",
        )
        (root / "runs" / "wave-1").mkdir(parents=True)
        collection = root / "collection.json"
        collection.write_text(json.dumps({"receipts": []}), encoding="utf-8")
        git(root.parent, "init", "--quiet", str(root))
        for argv in (
            ("config", "user.email", "kit@example.com"),
            ("config", "user.name", "Kit"),
            ("add", "--all"),
            ("commit", "--quiet", "--message", "kit base"),
        ):
            git(root, *argv)
        code, out, err = run_quietly(
            round_close.main,
            [
                "report-kit",
                "--root",
                str(root),
                "--guide",
                "docs/impl-guides/fixture.md",
                "--run-dir",
                "runs/wave-1",
                "--collection",
                "collection.json",
                "--output-dir",
                "kit",
                "--runtime",
                "antigravity",
                "--agy-models",
                str(self.listing),
                "--catalogue",
                str(self.cache),
            ],
        )
        self.assertEqual(0, code, err)
        signer = json.loads(out)["roles"]["signer"]
        plan, _digest = agy_models.load_plan(Path(signer["script"]))
        brief = root / "kit" / "signer-brief.md"
        self.assertEqual(
            (
                root / "kit" / "signer-run" / "signer.agy-plan.json",
                "signer",
                git(root, "rev-parse", "HEAD"),
                [
                    (
                        "report-signer",
                        "gemini-4-neon-xhigh",
                        "inherit",
                        {
                            "path": str(brief),
                            "sha256": hashlib.sha256(brief.read_bytes()).hexdigest(),
                        },
                    )
                ],
                ("gemini-4-neon-xhigh", "xhigh"),
                [],
            ),
            (
                Path(signer["script"]),
                plan["role"],
                plan["base"],
                [
                    (m["name"], m["model"], m["workspace"], m["brief"])
                    for m in plan["members"]
                ],
                (signer["model"], signer["effort"]),
                sorted((root / "kit").rglob("*.workflow.js")),
            ),
        )

    def signer_collection(self, directory: Path, model: str) -> Path:
        return agy_collection(
            directory,
            "reviewer",
            name="report-signer",
            conversation=SIGNER_CONVERSATION,
            model=model,
            brief="Read the signer brief.",
            plan_sha256="0" * 64,
        )

    def test_report_author_admits_a_signer_collection(self) -> None:
        route = self.route("signer")
        record = self.signer_collection(
            self.directory / "signer", "gemini-4-neon-xhigh"
        )
        author = implementation_authorship.record_author("signer", route, record)
        self.assertEqual(
            (
                "antigravity",
                "gemini-4-neon-xhigh",
                "xhigh",
                SIGNER_CONVERSATION,
                str(record.resolve()),
            ),
            (
                author["resolution"]["runtime"],
                author["launch_receipt"]["accepted_model"],
                author["launch_receipt"]["accepted_effort"],
                author["launch_receipt"]["no_history_run_id"],
                author["launch_receipt"]["native_record"],
            ),
        )

    def test_report_author_refuses_a_tampered_signer_collection(self) -> None:
        route = self.route("signer")
        record = self.signer_collection(
            self.directory / "signer", "gemini-4-neon-xhigh"
        )
        board = (
            self.directory
            / "signer"
            / "retained"
            / _agy_retained_paths(E10, SIGNER_CONVERSATION)["board"]
        )
        board.write_bytes(board.read_bytes() + b"\n")
        with self.assertRaises(ProtectedAdmissionError) as raised:
            implementation_authorship.record_author("signer", route, record)
        self.assertEqual(
            "Antigravity collection: digest mismatch for "
            f"{_agy_retained_paths(E10, SIGNER_CONVERSATION)['board']}",
            str(raised.exception),
        )

    def test_a_signer_collection_below_the_floor_is_refused(self) -> None:
        route = self.route("signer")
        record = self.signer_collection(self.directory / "signer", "gemini-4-neon-high")
        with self.assertRaises(implementation_authorship.AuthorshipError) as raised:
            implementation_authorship.record_author("signer", route, record)
        self.assertEqual(
            "REPORT_LAUNCH_MISMATCH: requested and accepted coordinates differ",
            str(raised.exception),
        )


class CollectionFixtureTests(unittest.TestCase):
    """The re-bound fixture still proves exactly what IMPL-2's fixture proves."""

    def test_a_rebound_member_reads_its_new_identity(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            record = agy_collection(
                Path(directory),
                "alpha",
                name="writer-x",
                conversation=WRITER_CONVERSATIONS[1],
                model="gemini-4-neon-high",
                brief="Read the writer brief.",
                plan_sha256="0" * 64,
                head={"tree": "a" * 40, "head": "b" * 40},
            )
            self.assertEqual(
                {
                    "accepted_model": "gemini-4-neon-high",
                    "accepted_effort": "high",
                    "no_history_run_id": WRITER_CONVERSATIONS[1],
                    "issued_at": "2026-12-02T20:05:31Z",
                    "writers": [
                        {
                            "joined_at": "2026-12-02T20:05:41Z",
                            "owner": WRITER_CONVERSATIONS[1],
                            "terminal_state": "complete",
                        }
                    ],
                },
                dict(ADAPTER.read(record)),
            )


def write_listing(directory: Path) -> Path:
    listing = directory / "agy-models.txt"
    listing.write_text(LIVE_LISTING, encoding="utf-8")
    return listing


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verifier_launch(directory: Path, role: str = "verifier") -> dict[str, Any]:
    """A committed target, its *role* payload and the dispatch calls bound to its plan.

    The payload and binding are `context_packet`'s own; the call is written by the
    route `launch-verify` writes it through, `publish_agy_dispatch`.
    """

    root = directory / "target"
    root.mkdir()
    (root / "report.md").write_text("# report\n", encoding="utf-8")
    git(directory, "init", "--quiet", str(root))
    for argv in (
        ("config", "user.email", "agy@example.com"),
        ("config", "user.name", "Agy"),
        ("add", "--all"),
        ("commit", "--quiet", "--message", "target"),
    ):
        git(root, *argv)
    head = git(root, "rev-parse", "HEAD")
    listing = write_listing(directory)
    payload, binding = context_packet.protected_payload(
        {
            "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
            "root": str(root),
            "toolkit_root": str(Path(__file__).resolve().parents[1]),
            "expected_base": head,
            "source_paths": ["report.md"],
            "instruction": "/impl-verify report.md",
            "envelope": {"model": FLOOR_ID, "effort": "xhigh"},
        }
    )
    prompt = directory / "prompt.txt"
    prompt.write_bytes(payload)
    calls = directory / "dispatch-calls.json"
    call = wave_driver.publish_agy_dispatch(
        {"dispatch-calls": calls},
        {
            "runtime": "antigravity",
            "provenance": "verification",
            "catalogue": str(listing),
            "swarm": {"model": FLOOR_ID, "effort": "xhigh"},
        },
        binding,
        role=role,
        run="nonce-1",
        base=head,
        listing=LIVE_LISTING,
        prompt=prompt,
        tier_name="high",
        resolved_model=FLOOR_ID,
        efforts=["xhigh"],
    )
    return {"root": root, "head": head, "calls": calls, "call": call}


def admit_verifier(
    launch: dict[str, Any], directory: Path, model: str, brief: str | None = None
) -> tuple[int, str, str]:
    """`protected_runtime_record.py --runtime antigravity` on a verifier collection.

    The round's one writer is an agy `share` member, read from its own collection;
    its instants move before the E-10 verifier's, as a writer joins before its
    verifier is admitted.
    """

    swarm = launch["call"]["swarm"]
    writer = agy_collection(
        directory / "writer",
        "alpha",
        name="writer-a",
        conversation=WRITER_CONVERSATIONS[0],
        model="gemini-4-neon-low",
        brief="Read the writer brief.",
        plan_sha256="0" * 64,
        head={"tree": "a" * 40, "head": launch["head"]},
        extra_swaps=(("2026-12-02T20:05", "2026-12-02T15:05"),),
    )
    record = agy_collection(
        directory,
        "reviewer",
        name="verifier",
        conversation=JUDGE_CONVERSATION,
        model=model,
        brief=brief or swarm["add_brief"],
        plan_sha256=swarm["plan_sha256"],
    )
    native = ADAPTER.read_verifier(record)
    state = directory / "state.json"
    state.write_text(
        json.dumps(
            {
                "admission_started_at": native["issued_at"],
                "expected_base": launch["head"],
                "execution_owner": "verifier:nonce-1",
                "verdict_owner": "verdict:nonce-1",
                "verifier_resolved_model": model,
                "verifier_resolved_effort": native["accepted_effort"],
                "no_history_run_id": JUDGE_CONVERSATION,
                "writers": [
                    {
                        "owner": WRITER_CONVERSATIONS[0],
                        "final_head": launch["head"],
                        "workspace_closeout": "clean",
                    }
                ],
                "canonical_cwd": str(launch["root"]),
            }
        ),
        encoding="utf-8",
    )
    return run_quietly(
        protected_runtime_record._cli,
        [
            "--runtime",
            "antigravity",
            "--native",
            str(record),
            "--state",
            str(state),
            "--dispatch-calls",
            str(launch["calls"]),
            "--writer-runtime",
            "antigravity",
            "--writer-native",
            str(writer),
        ],
    )


class AgyLaunchVerifyTests(unittest.TestCase):
    """`launch-verify --orchestrator-runtime antigravity` writes one verifier plan."""

    def setUp(self) -> None:
        self.fixture = wave_two.LaunchVerifyTests(
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call"
        )
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.listing = write_listing(self.fixture.directory)

    def test_the_verifier_plan_carries_the_floor_and_the_dispatch_payload(
        self,
    ) -> None:
        code, result, err = self.fixture.launch_verify(
            "--orchestrator-runtime", "antigravity", "--agy-models", str(self.listing)
        )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        out = self.fixture.out.resolve()
        plan_path = out / "agy-verifier-plan.json"
        plan, digest = agy_models.load_plan(plan_path)
        [member] = plan["members"]
        [call] = json.loads((out / "dispatch-calls.json").read_text())
        envelope = json.loads((out / "launch-context.json").read_text())[
            "protected_dispatch"
        ]["envelope"]
        inventory = json.loads((out / "inventory.json").read_text())
        prompt = out / "prompt.txt"
        collect = shlex.split(result["launch"]["collect"])
        self.assertEqual(
            (
                "verifier",
                self.fixture.head,
                FLOOR_ID,
                "inherit",
                {"path": str(prompt), "sha256": sha256(prompt)},
                [
                    "catalogue",
                    "dispatch_payload_binding",
                    "launcher",
                    "provenance",
                    "runtime",
                    "swarm",
                ],
                {
                    "plan": str(plan_path),
                    "plan_sha256": digest,
                    "member": "verifier",
                    "model": FLOOR_ID,
                    "effort": "xhigh",
                    "add_brief": member["add_brief"],
                    "add_brief_sha256": member["add_brief_sha256"],
                },
                str(self.listing.resolve()),
                (FLOOR_ID, "xhigh", agy_models.LAUNCH_COMMAND, False),
                ["swarm-add"],
                False,
                {
                    "runtime": "antigravity",
                    "tool": "swarm.add",
                    "plan": str(plan_path),
                    "member": "verifier",
                    "dispatch_calls": str(out / "dispatch-calls.json"),
                    "report_draft": str(
                        out / "verifier" / wave_driver.REPORT_DRAFT_NAME
                    ),
                    "records_dir": str(out / "agy"),
                    "collect": result["launch"]["collect"],
                },
                (
                    ["python3", str(Path(wave_driver.__file__).resolve())],
                    ["launch-verify", "--collect"],
                    str(self.fixture.out),
                ),
                (wave_driver.AGY_VERIFY_PUBLICATION, wave_driver.AGY_NATIVE_ADMISSION),
            ),
            (
                plan["role"],
                plan["base"],
                member["model"],
                member["workspace"],
                member["brief"],
                sorted(call),
                call["swarm"],
                call["catalogue"],
                (
                    envelope["resolved_model"],
                    envelope["resolved_effort"],
                    envelope["launch_call"],
                    "read_source_command" in envelope,
                ),
                [entry["id"] for entry in inventory["launch_calls"]],
                (out / "args.json").exists(),
                result["launch"],
                (
                    collect[:2],
                    [collect[2], collect[-1]],
                    collect[collect.index("--out") + 1],
                ),
                (envelope["publication"], envelope["native_admission"]),
            ),
        )

    def test_the_claude_route_s_envelope_is_unchanged(self) -> None:
        code, result, err = self.fixture.launch_verify()
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        envelope = json.loads((self.fixture.out / "launch-context.json").read_text())[
            "protected_dispatch"
        ]["envelope"]
        self.assertEqual(
            (wave_driver.VERIFY_PUBLICATION, None, None),
            (
                envelope["publication"],
                envelope.get("native_admission"),
                result["launch"].get("collect"),
            ),
        )

    def test_a_listing_without_the_floor_refuses_before_any_step(self) -> None:
        self.listing.write_text(
            LIVE_LISTING.replace(FLOOR_ID + "\t", "retired\t"), encoding="utf-8"
        )
        code, result, err = self.fixture.launch_verify(
            "--orchestrator-runtime", "antigravity", "--agy-models", str(self.listing)
        )
        self.assertEqual(
            (
                2,
                {},
                "wave driver: WAVE_DRIVER_AGY_MODEL: AGY_MODEL_ABSENT: line 'neon' at "
                f"effort 'xhigh' ({FLOOR_ID}) is not in the live `agy models` listing; "
                + next_step("agy models > <saved agy models listing>")
                + "\n",
                False,
            ),
            (code, result, err, self.fixture.out.exists()),
        )


class AgyLaunchOutcomeTests(unittest.TestCase):
    """`launch-outcome --runtime antigravity` writes one outcome-owner plan."""

    def setUp(self) -> None:
        self.fixture = wave_two.LaunchOutcomeTests(
            "test_launch_outcome_reads_canonical_and_physical_paths_under_docs_plumbrule"
        )
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.listing = write_listing(self.fixture.directory)

    def test_the_outcome_owner_plan_carries_the_floor(self) -> None:
        code, result, err = self.fixture.launch_outcome(
            "--runtime", "antigravity", "--agy-models", str(self.listing)
        )
        self.assertEqual((0, "ok"), (code, result["status"]), (result, err))
        out = self.fixture.out.resolve()
        plan, digest = agy_models.load_plan(out / "agy-outcome-owner-plan.json")
        [member] = plan["members"]
        [call] = json.loads((out / "dispatch-calls.json").read_text())
        envelope = json.loads((out / "launch-context.json").read_text())[
            "protected_dispatch"
        ]["envelope"]
        prompt = out / "prompt.txt"
        self.assertEqual(
            (
                "outcome-owner",
                FLOOR_ID,
                {"path": str(prompt), "sha256": sha256(prompt)},
                (digest, FLOOR_ID, "xhigh"),
                False,
                (
                    wave_driver.AGY_OUTCOME_PUBLICATION,
                    wave_driver.AGY_NATIVE_ADMISSION,
                    str(out / "agy"),
                ),
            ),
            (
                plan["role"],
                member["model"],
                member["brief"],
                (
                    call["swarm"]["plan_sha256"],
                    call["swarm"]["model"],
                    call["swarm"]["effort"],
                ),
                "arguments" in call,
                (
                    envelope["publication"],
                    envelope["native_admission"],
                    result["launch"]["records_dir"],
                ),
            ),
        )


class AgyVerifierAdmissionTests(unittest.TestCase):
    """Admission reads the plan the verifier launch wrote, never a later one."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name).resolve()
        self.launch = verifier_launch(self.directory)

    def test_a_collection_briefed_with_another_payload_refuses_by_name(self) -> None:
        code, _out, err = admit_verifier(
            self.launch, self.directory / "other", FLOOR_ID, "Another payload."
        )
        self.assertEqual(
            (
                1,
                "BLOCKED: Antigravity authorship: member 'verifier' add_brief_sha256 "
                "binds another dispatch payload than the plan the launch wrote\n",
            ),
            (code, err),
        )

    def test_a_plan_rewritten_after_the_launch_is_never_read(self) -> None:
        plan = Path(self.launch["call"]["swarm"]["plan"])
        plan.write_text(plan.read_text() + "\n", encoding="utf-8")
        code, _out, err = admit_verifier(self.launch, self.directory / "x", FLOOR_ID)
        self.assertEqual(
            (
                1,
                f"BLOCKED: Antigravity launch: plan {plan} changed after the launch "
                "wrote it\n",
            ),
            (code, err),
        )


def captured_writer(head: str) -> dict[str, Any]:
    """The integration writer `admitted-state` projects from a captured receipt."""

    owner = "orchestrator:integration-final-fixture"
    return {
        "owner": owner,
        "final_head": head,
        "workspace_closeout": "clean",
        "joined_at": "2026-12-02T15:00:00Z",
        "terminal_receipt": {
            "actual_changed_paths": [],
            "cards": [],
            "collector_status": "no-op",
            "expected_base": head,
            "final_head": head,
            "owner": owner,
            "schema": "worker-terminal-receipt-v1",
            "terminal_state": "complete",
            "workspace_closeout": "clean",
        },
    }


class AgyJudgmentCollectTests(unittest.TestCase):
    """IV-01: a launch's `--collect` admits a killed judgment member, then binds its draft.

    The member read, judged and drafted with no admission of its own; the host
    admits its retained collection and writes the record into the draft, or
    refuses publication by name.
    """

    MOMENT = {"verifier": "Verification moment", "outcome-owner": "Review moment"}

    def launch(self, role: str = "verifier") -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.out = Path(scratch.name).resolve()
        self.role = role
        self.started = verifier_launch(self.out, role)
        self.draft = self.out / "scratch" / wave_driver.REPORT_DRAFT_NAME
        self.draft.parent.mkdir()
        self.draft.write_text(
            f"# Report\n\n## {self.MOMENT[role]}\n"
            f"- **Protected admission:** {wave_driver.AGY_ADMISSION_PENDING}\n\n"
            + wave_driver.AGY_ADMISSION_PLACEHOLDER
            + "\n## Handoff\n- State: `verified`\n",
            encoding="utf-8",
        )
        envelope = {
            "resolved_model": FLOOR_ID,
            "resolved_effort": "xhigh",
            "expected_base": self.started["head"],
            "canonical_cwd": str(self.started["root"]),
            "collections": [],
            "execution_owner": f"{role}:nonce-1",
            "verdict_owner": "verdict:nonce-1",
            "report_draft": str(self.draft),
            "admitted_state_probe": {
                "command": "python3 tools/round_evidence.py admitted-state --probe "
                "--cards IMPL-5,IMPL-6 --head " + self.started["head"]
            },
        }
        (self.out / "launch-context.json").write_text(
            json.dumps(
                {
                    "execution_runtime": "antigravity",
                    "protected_dispatch": {"envelope": envelope},
                }
            ),
            encoding="utf-8",
        )
        self.collection = self.out / "agy" / role / "collection.json"
        self.states: list[tuple[Any, ...]] = []

    def retain(
        self,
        model: str = FLOOR_ID,
        post: str | None = None,
        marker: str = "done",
        steps: dict[int, tuple[int, bytes]] | None = None,
    ) -> None:
        """Stand in for `agy_models.py retain` after the member posted *post*."""

        swarm = self.started["call"]["swarm"]
        digest = sha256(self.draft)
        text = post or f"{self.draft} {self.draft.stat().st_size} B SHA-256 {digest}"
        agy_collection(
            self.collection.parent,
            "reviewer",
            name=self.role,
            conversation=JUDGE_CONVERSATION,
            model=model,
            brief=swarm["add_brief"],
            plan_sha256=swarm["plan_sha256"],
            returned=text,
            extra_swaps=((f"[done] {text}", f"[{marker}] {text}"),),
            steps=steps,
        )

    def admitted_state(
        self,
        root: Path,
        collected: list[Any],
        runtime: str,
        native: Path,
        execution_owner: str,
        verdict_owner: str,
        orchestrator_runtime: str,
        *,
        required_cards: list[str] | None = None,
    ) -> dict[str, Any]:
        """`round_evidence.admitted_state`'s projection over the fixture's writer."""

        self.states.append(
            (root, collected, runtime, native, orchestrator_runtime, required_cards)
        )
        launched = ADAPTER.read_verifier(native)
        return {
            "canonical_cwd": str(root),
            "execution_runtime": runtime,
            "orchestrator_runtime": orchestrator_runtime,
            "expected_base": self.started["head"],
            "admission_started_at": launched["issued_at"],
            "no_history_run_id": launched["no_history_run_id"],
            "verifier_resolved_model": launched["accepted_model"],
            "verifier_resolved_effort": launched["accepted_effort"],
            "execution_owner": execution_owner,
            "verdict_owner": verdict_owner,
            "writers": [captured_writer(self.started["head"])],
        }

    def collect(self) -> dict[str, Any]:
        with patch.object(
            round_evidence, "admitted_state", side_effect=self.admitted_state
        ):
            return wave_driver.collect_judgment(self.out)

    def refusal(self) -> str:
        with self.assertRaises(wave_driver.WaveDriverError) as raised:
            self.collect()
        return str(raised.exception)

    def bound(self) -> tuple[str, str]:
        """The record collect wrote, and the draft it must turn into."""

        record = (self.out / wave_driver.AGY_ADMISSION_NAME).read_text()
        fence = wave_driver.AGY_ADMISSION_PLACEHOLDER.replace("{}", record.rstrip())
        field = report_preflight.protected_envelope_value(
            json.loads(record), root=self.started["root"]
        )
        return record, (
            self.draft.read_text()
            .replace(wave_driver.AGY_ADMISSION_PLACEHOLDER, fence)
            .replace(wave_driver.AGY_ADMISSION_PENDING, field)
        )

    def test_the_verifier_s_record_is_bound_into_its_draft(self) -> None:
        self.launch()
        self.retain()
        result = self.collect()
        record, expected = self.bound()
        report = self.draft.with_name(wave_driver.AGY_BOUND_REPORT_NAME)
        receipt = json.loads(record)["direct_launch_receipt"]
        self.assertEqual(
            (
                {
                    "command": "collect",
                    "status": "ok",
                    "member": "verifier",
                    "collection": str(self.collection),
                    "admission": str(self.out / wave_driver.AGY_ADMISSION_NAME),
                    "draft": str(self.draft),
                    "report": str(report),
                    "bytes": len(expected.encode()),
                    "sha256": hashlib.sha256(expected.encode()).hexdigest(),
                },
                expected,
                (FLOOR_ID, "xhigh", JUDGE_CONVERSATION, "verifier:nonce-1"),
                [
                    (
                        self.started["root"],
                        [],
                        "antigravity",
                        self.collection,
                        "antigravity",
                        ["IMPL-5", "IMPL-6"],
                    )
                ],
            ),
            (
                result,
                report.read_text(),
                (
                    receipt["accepted_model"],
                    receipt["accepted_effort"],
                    receipt["no_history_run_id"],
                    receipt["execution_owner"],
                ),
                self.states,
            ),
        )

    def test_the_outcome_owner_s_record_is_bound_into_its_review_moment(self) -> None:
        self.launch("outcome-owner")
        self.retain()
        result = self.collect()
        _record, expected = self.bound()
        self.assertEqual(
            ("outcome-owner", expected),
            (result["member"], Path(result["report"]).read_text()),
        )

    def test_collect_before_retain_refuses_naming_retain(self) -> None:
        self.launch()
        launch = ["--guide", "g.md", "--report", "r.md", "--head", "h", "--wave", "1"]
        code, out, err = run_quietly(
            wave_driver.main,
            [
                "launch-verify",
                *launch,
                *("--required-readings", "x.json", "--model", "opus"),
                *("--effort", "high", "--run-nonce", "n", "--out", str(self.out)),
                "--collect",
            ],
        )
        self.assertEqual(
            (
                2,
                "",
                "wave driver: WAVE_DRIVER_AGY_ADMISSION: no collection record at "
                f"{self.collection}; kill the member, run `agy_models.py retain "
                f"--records-dir {self.out / 'agy'}`, then collect; publication "
                "refused\n",
            ),
            (code, out, err),
        )

    def test_a_blocked_post_refuses_publication_naming_the_post(self) -> None:
        self.launch()
        self.retain(post="Pre-admission deadlock", marker="blocked")
        self.assertEqual(
            "WAVE_DRIVER_AGY_ADMISSION: member 'verifier' posted [blocked]: "
            '"Pre-admission deadlock"; publication refused',
            self.refusal(),
        )

    def test_a_draft_changed_after_the_post_refuses_publication(self) -> None:
        self.launch()
        self.retain()
        self.draft.write_text(self.draft.read_text() + "edited\n", encoding="utf-8")
        self.assertEqual(
            "WAVE_DRIVER_AGY_ADMISSION: member 'verifier' posted no SHA-256 of "
            f"{self.draft} ({sha256(self.draft)}): the draft is not the one it "
            "returned; publication refused",
            self.refusal(),
        )

    def test_a_collection_below_the_floor_refuses_naming_the_floor(self) -> None:
        self.launch()
        self.retain("gemini-4-neon-high")
        self.assertEqual(
            (
                "WAVE_DRIVER_AGY_ADMISSION: member 'verifier' ran "
                f"gemini-4-neon-high/high, not the judgment floor {FLOOR_ID}/xhigh "
                "its plan named; publication refused",
                False,
            ),
            (
                self.refusal(),
                self.draft.with_name(wave_driver.AGY_BOUND_REPORT_NAME).exists(),
            ),
        )

    def test_a_collection_briefed_with_another_payload_refuses_by_name(self) -> None:
        self.launch()
        self.retain()
        swarm = self.started["call"]["swarm"]
        agy_collection(
            self.collection.parent,
            "reviewer",
            name="verifier",
            conversation=JUDGE_CONVERSATION,
            model=FLOOR_ID,
            brief="Another payload.",
            plan_sha256=swarm["plan_sha256"],
            returned=f"{self.draft} SHA-256 {sha256(self.draft)}",
        )
        self.assertEqual(
            "WAVE_DRIVER_AGY_ADMISSION: member 'verifier' collection "
            f"{self.collection}: Antigravity authorship: member 'verifier' "
            "add_brief_sha256 binds another dispatch payload than the plan the "
            # The embedded refusal's own tail ends the message (OP-03).
            f"launch wrote; publication refused; {next_step()}",
            self.refusal(),
        )

    def test_a_member_that_recorded_tool_errors_is_admitted(self) -> None:
        # IV-04: steps 3 and 4 are `read_file` results; agy recorded both as errors.
        self.launch()
        self.retain(steps={3: (7, RECORDED_ERROR), 4: (7, RECORDED_ERROR)})
        result = self.collect()
        self.assertEqual(
            ("ok", "verifier", True),
            (result["status"], result["member"], Path(result["report"]).is_file()),
        )

    def test_an_unfinished_step_still_refuses_publication(self) -> None:
        self.launch()
        for steps in ({4: (2, RECORDED_ERROR)}, {4: (7, b"")}):
            with self.subTest(steps=steps):
                self.retain(steps=steps)
                self.assertEqual(
                    "WAVE_DRIVER_AGY_ADMISSION: member 'verifier' collection "
                    f"{self.collection}: Antigravity collection: conversation "
                    "database holds an unfinished step; publication refused",
                    self.refusal(),
                )

    def test_a_draft_without_the_placeholder_refuses(self) -> None:
        self.launch()
        self.draft.write_text(
            self.draft.read_text().replace("{}", '{"pasted": true}'),
            encoding="utf-8",
        )
        self.retain()
        self.assertEqual(
            "WAVE_DRIVER_AGY_ADMISSION: the draft does not hold the admission "
            f"placeholder exactly once: {wave_driver.AGY_ADMISSION_PLACEHOLDER!r}; "
            + next_step(),
            self.refusal(),
        )


class AgyTerminalOwnerTests(unittest.TestCase):
    """`round_close.py terminal` under agy: a plan at the floor, then `--collect`."""

    def setUp(self) -> None:
        self.owner = terminal_tests.TerminalOwnerTests(
            "test_bound_cannot_be_reported_as_product_success"
        )
        self.owner.setUp()
        self.addCleanup(self.owner.doCleanups)
        records = self.owner.records
        self.listing = write_listing(records)
        self.record = records / "agy" / "terminal-owner" / "collection.json"
        metadata = json.loads(self.owner.context.read_text())
        metadata.update(
            orchestrator_runtime="antigravity",
            execution_runtime="antigravity",
            catalogue=str(self.listing),
            record=str(self.record),
        )
        self.owner.context.write_text(json.dumps(metadata))

    def retain(self, model: str = FLOOR_ID) -> Path:
        """Stand in for `agy_models.py retain`: the member's collection record."""

        [call] = json.loads((self.owner.records / "calls.json").read_text())
        return agy_collection(
            self.record.parent,
            "reviewer",
            name="terminal-owner",
            conversation=JUDGE_CONVERSATION,
            model=model,
            brief=call["swarm"]["add_brief"],
            plan_sha256=call["swarm"]["plan_sha256"],
            returned=json.dumps(self.owner.result),
        )

    def collect(self) -> dict[str, Any]:
        real = round_close.run_step

        def steps(step: str, argv: list[str], *, cwd: Path | None = None) -> str:
            if step == "terminal/gate":
                return "fixture staged-role gate passed"
            return real(step, argv, cwd=cwd)

        with patch.object(round_close, "run_step", side_effect=steps):
            return terminal_owner.collect(self.owner.context)

    def refusal(self) -> str:
        with self.assertRaises(ValueError) as raised:
            self.collect()
        return str(raised.exception)

    def test_the_launch_writes_a_floor_plan_and_starts_no_process(self) -> None:
        launched = terminal_owner.launch(self.owner.context)
        plan, digest = agy_models.load_plan(Path(launched["plan"]))
        [member] = plan["members"]
        [call] = json.loads((self.owner.records / "calls.json").read_text())
        prompt = self.owner.context.with_suffix(".prompt.txt")
        self.assertEqual(
            (
                {
                    "schema": terminal_owner.AGY_LAUNCH_SCHEMA,
                    "state": "launched",
                    "plan": str(self.owner.context.with_suffix(".agy-plan.json")),
                    "member": "terminal-owner",
                    "model": FLOOR_ID,
                    "effort": "xhigh",
                    "records_dir": str(self.record.parent.parent),
                    "record": str(self.record),
                    "launch_admitted": False,
                },
                ("terminal-owner", FLOOR_ID, "inherit"),
                {"path": str(prompt), "sha256": sha256(prompt)},
                (digest, "antigravity", str(self.record)),
                False,
            ),
            (
                launched,
                (plan["role"], member["model"], member["workspace"]),
                member["brief"],
                (call["swarm"]["plan_sha256"], call["runtime"], call["record"]),
                self.record.exists(),
            ),
        )

    def test_collect_before_retain_refuses_naming_retain(self) -> None:
        terminal_owner.launch(self.owner.context)
        self.assertEqual(
            f"terminal owner: no Antigravity collection record at {self.record}; "
            "kill the member, run `agy_models.py retain`, then collect",
            self.refusal(),
        )

    def test_collect_twice_returns_one_result(self) -> None:
        terminal_owner.launch(self.owner.context)
        self.retain()
        first = self.collect()
        second = self.collect()
        self.assertEqual(first, second)
        self.assertEqual(
            ("blocked", JUDGE_CONVERSATION, False),
            (first["state"], first["owner"], first["product_success"]),
        )

    def test_a_mutated_retained_byte_refuses_naming_the_file(self) -> None:
        terminal_owner.launch(self.owner.context)
        self.retain()
        board = _agy_retained_paths(E10, JUDGE_CONVERSATION)["board"]
        retained = self.record.parent / "retained" / board
        retained.write_bytes(retained.read_bytes() + b"\n")
        self.assertEqual(
            f"Antigravity collection: digest mismatch for {board}", self.refusal()
        )

    def test_a_collection_below_the_floor_refuses_naming_the_floor(self) -> None:
        terminal_owner.launch(self.owner.context)
        self.retain("gemini-4-neon-high")
        self.assertEqual(
            "terminal owner: native owner does not meet the protected reasoning "
            f"floor: launched {FLOOR_ID}/xhigh, native gemini-4-neon-high/high, "
            f"allowed {FLOOR_ID}/xhigh",
            self.refusal(),
        )


if __name__ == "__main__":
    unittest.main()


class AgyOutcomeTargetTests(unittest.TestCase):
    """An agy outcome owner's ``--target`` is a clean checkout of ``--head``."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = self.tmp / "root"
        self.root.mkdir()
        for argv in (
            ["init", "-q"],
            [
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@t",
                "commit",
                "-q",
                "--allow-empty",
                "-m",
                "base",
            ],
        ):
            base.git(self.root, *argv)
        self.head = base.git(self.root, "rev-parse", "HEAD").strip()

    def test_an_empty_or_absent_target_is_provisioned_at_head(self) -> None:
        from tools import wave_driver

        empty = self.tmp / "empty"
        empty.mkdir()
        for target in (empty, self.tmp / "absent"):
            wave_driver._ensure_outcome_target(self.root, target, self.head)
            self.assertEqual(base.git(target, "rev-parse", "HEAD").strip(), self.head)

    def test_a_foreign_directory_refuses(self) -> None:
        from tools import wave_driver

        foreign = self.tmp / "foreign"
        foreign.mkdir()
        (foreign / "file").write_text("x", encoding="utf-8")
        with self.assertRaises(wave_driver.WaveDriverError):
            wave_driver._ensure_outcome_target(self.root, foreign, self.head)
