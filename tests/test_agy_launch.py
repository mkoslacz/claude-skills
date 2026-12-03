"""The agy swarm launch plan, its `add` checks, collection before `kill` and retention.

`OP-01` of the antigravity-delivery source report: the toolkit renders one
`agy-swarm-launch-plan-v1` per protected role, refuses a mismatched or missing `add`
by name, carries each `share` writer's work into its provisioned worktree before
`kill`, and retains each member's records as an `agy-swarm-collection-v1` after it.
The coordinator rows are copied in shape from the measured run `c2a58e46-…` (steps 1
to 3), with values bound to each test's own plan. A temporary Git worktree on a
`swarm-alpha-<hex>` branch stands in for agy's `share` worktree; nothing reads
`~/.gemini`.
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import sqlite3
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tests.test_agy_models import LIVE_LISTING
from tools import agy_models as subject
from tools import wave_driver

ROOT = Path(__file__).resolve().parents[1]
COORDINATOR = "c2a58e46-e994-46fe-9b3c-d7a563a2d910"
ALPHA = "18de7577-5d22-4cee-b6f5-dad1b0100590"
BETA = "1839b997-e4e4-41fb-ad0d-419482d0dbc1"
VERIFIER = "8ebae71b-af9d-46c5-8e25-712a2eec8730"
UNRELATED = "3e2b77c8-1c2a-41ed-aed4-78ea9b8ddc08"
CONVERSATIONS = {"alpha": ALPHA, "beta": BETA, "verifier": VERIFIER}
PLANNING_BASE = "ee1bfedd10dc18a1ee4fb55d362c3483f435a1fb"
SHARE_BRANCH = "swarm-alpha-ffd43d7e"
#: The `standard` and `high` tiers' Claude pairs (runtime-execution advisory rows).
STANDARD = {"model": "claude-sonnet-5-5", "effort": "high"}
HIGH = {"model": "claude-opus-5-5", "effort": "high"}
#: The `note` agy returns with each add result (step 2 of `c2a58e46-…`), shortened.
ADD_NOTE = (
    "The brief is on the board as #1, where every member of the swarm can read it."
)


def git(cwd: Path, *arguments: str) -> str:
    result = subprocess.run(
        [
            "git",
            "-c",
            "user.name=test",
            "-c",
            "user.email=test@localhost",
            "-c",
            "commit.gpgsign=false",
            *arguments,
        ],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_brief(directory: Path, name: str) -> dict[str, str]:
    path = directory / "briefs" / f"{name}.brief.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"brief for {name}\n", encoding="utf-8")
    return {"path": str(path), "sha256": sha256(path.read_bytes())}


def member(
    directory: Path, name: str, pair: dict[str, str], tier: str, workspace: str
) -> dict[str, Any]:
    return {
        "name": name,
        "claude": dict(pair),
        "tier": tier,
        "brief": write_brief(directory, name),
        "workspace": workspace,
    }


def planner_response(plans: list[dict[str, Any]]) -> dict[str, Any]:
    """Step 1 of `c2a58e46-…`: one `PLANNER_RESPONSE` with every `swarm add` call."""

    return {
        "step_index": 1,
        "source": "MODEL",
        "type": "PLANNER_RESPONSE",
        "status": "DONE",
        "created_at": "2026-12-02T20:05:07Z",
        "model": "gemini-4-neon-medium",
        "tool_calls": [
            {
                "name": "swarm",
                "args": {
                    "action": "add",
                    "brief": entry["add_brief"],
                    "model": entry["model"],
                    "name": entry["name"],
                    "workspace": entry["workspace"],
                },
            }
            for plan in plans
            for entry in plan["members"]
        ],
    }


def add_result(step: int, entry: dict[str, Any]) -> dict[str, Any]:
    """Steps 2 and 3 of `c2a58e46-…`: one `GENERIC` row per add, JSON after timings."""

    result = {
        "status": "added",
        "name": entry["name"],
        "model": entry["model"],
        "model_display_name": "Gemini 4 Neon",
        "conversation_id": CONVERSATIONS[entry["name"]],
        "note": ADD_NOTE,
    }
    return {
        "step_index": step,
        "source": "MODEL",
        "type": "GENERIC",
        "status": "DONE",
        "created_at": "2026-12-02T20:05:23Z",
        "content": "Created At: 2026-12-02T21:05:23+01:00\n"
        "Completed At: 2026-12-02T21:05:30+01:00\n"
        + json.dumps(result, separators=(",", ":")),
    }


def coordinator_rows(plans: list[dict[str, Any]]) -> list[dict[str, Any]]:
    response = planner_response(plans)
    entries = [entry for plan in plans for entry in plan["members"]]
    return [
        response,
        *(add_result(step, entry) for step, entry in enumerate(entries, start=2)),
    ]


def members_state(
    plans: list[dict[str, Any]], phase: str, workspaces: dict[str, str]
) -> dict[str, Any]:
    """The coordinator's `swarm/members.json`, in the shape of `c2a58e46-…`."""

    members: dict[str, Any] = {}
    for plan in plans:
        for entry in plan["members"]:
            members[entry["name"]] = {
                "conversation_id": CONVERSATIONS[entry["name"]],
                "role": "worker",
                "applied_model": entry["model"],
                "workspace_mode": entry["workspace"],
                "phase": phase,
                "killed": phase == "KILLED",
                "model": entry["model"],
            }
            if entry["name"] in workspaces:
                members[entry["name"]]["workspace"] = workspaces[entry["name"]]
    return {"title": "", "members": members}


def system_dir(records_root: Path, conversation: str) -> Path:
    return records_root / "brain" / conversation / ".system_generated"


def write_coordinator(
    records_root: Path, rows: list[dict[str, Any]], members: dict[str, Any]
) -> None:
    system = system_dir(records_root, COORDINATOR)
    (system / "logs").mkdir(parents=True, exist_ok=True)
    (system / "swarm").mkdir(parents=True, exist_ok=True)
    (system / "logs" / "transcript_full.jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
    )
    (system / "swarm" / "members.json").write_text(
        json.dumps(members, indent=2), encoding="utf-8"
    )


def write_member_records(records_root: Path, name: str) -> None:
    """The member-side files `retain` copies, plus the coordinator's board files."""

    conversation = CONVERSATIONS[name]
    system = system_dir(records_root, COORDINATOR)
    for folder in ("subagents", "swarm"):
        (system / folder).mkdir(parents=True, exist_ok=True)
    (system / "swarm" / "board.jsonl").write_text(
        json.dumps({"seq": 1, "agent": "coordinator", "kind": "brief"}) + "\n",
        encoding="utf-8",
    )
    (system / "swarm" / "swarm.json").write_text(
        json.dumps({"version": 1, "backend": "local", "swarm_id": COORDINATOR}),
        encoding="utf-8",
    )
    (system / "subagents" / f"{conversation}.json").write_text(
        json.dumps({"conversationId": conversation, "state": "SUBAGENT_STATE_KILLED"}),
        encoding="utf-8",
    )
    own = system_dir(records_root, conversation) / "logs"
    own.mkdir(parents=True, exist_ok=True)
    (own / "transcript_full.jsonl").write_text(
        json.dumps({"step_index": 0, "type": "USER_INPUT"}) + "\n", encoding="utf-8"
    )
    conversations = records_root / "conversations"
    conversations.mkdir(parents=True, exist_ok=True)
    (conversations / f"{conversation}.db").write_bytes(
        b"SQLite stand-in " + name.encode()
    )


def write_summaries(records_root: Path, conversations: list[str]) -> None:
    """`conversation_summaries.db` with one row per conversation, unrelated ones too."""

    database = records_root / "conversation_summaries.db"
    connection = sqlite3.connect(database)
    try:
        connection.execute(
            "CREATE TABLE conversation_summaries (conversation_id text PRIMARY KEY, "
            "title text, step_count integer, status text, agent_name text, "
            "parent_conversation_id text, nesting_depth integer, killed numeric, "
            "workspace_uris text, last_modified_time datetime, raw_summary blob)"
        )
        for index, conversation in enumerate(conversations):
            connection.execute(
                "INSERT INTO conversation_summaries VALUES "
                "(?, 'title', ?, 'CASCADE_RUN_STATUS_IDLE', ?, ?, ?, 1, '[]', "
                "'2026-12-02 20:05:50+00:00', x'00')",
                (
                    conversation,
                    index + 7,
                    "" if conversation == COORDINATOR else "member",
                    "" if conversation == COORDINATOR else COORDINATOR,
                    0 if conversation == COORDINATOR else 1,
                ),
            )
        connection.commit()
    finally:
        connection.close()


def run_quietly(argv: list[str]) -> tuple[int, str, str]:
    stdout, stderr = io.StringIO(), io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        code = subject.main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


class PlanFixture(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name).resolve()

    def writer_plan(self, base: str = PLANNING_BASE) -> dict[str, Any]:
        return subject.render_plan(
            "writer",
            "run-1",
            base,
            LIVE_LISTING,
            [
                member(self.directory, "alpha", STANDARD, "standard", "share"),
                member(self.directory, "beta", HIGH, "high", "share"),
            ],
        )

    def single_plan(self, role: str, name: str) -> dict[str, Any]:
        return subject.render_plan(
            role,
            "run-1",
            PLANNING_BASE,
            LIVE_LISTING,
            [member(self.directory, name, HIGH, "high", "inherit")],
        )


class PlanTests(PlanFixture):
    def test_two_writers_take_share_at_their_tier_models(self) -> None:
        plan = self.writer_plan()
        self.assertEqual(
            [(entry["model"], entry["workspace"]) for entry in plan["members"]],
            [("gemini-4-neon-medium", "share"), ("gemini-4-neon-high", "share")],
        )
        self.assertEqual(
            [(entry["claude"], entry["tier"]) for entry in plan["members"]],
            [(STANDARD, "standard"), (HIGH, "high")],
        )
        self.assertEqual(
            {key: plan[key] for key in ("schema", "role", "run", "base")},
            {
                "schema": "agy-swarm-launch-plan-v1",
                "role": "writer",
                "run": "run-1",
                "base": PLANNING_BASE,
            },
        )
        self.assertEqual(plan["listing_sha256"], sha256(LIVE_LISTING.encode("utf-8")))

    def test_every_other_role_holds_one_inherit_member_and_judgment_takes_xhigh(
        self,
    ) -> None:
        rows = []
        for role in ("signer", "verifier", "outcome-owner", "terminal-owner"):
            plan = self.single_plan(role, "owner")
            rows.append(
                (
                    role,
                    len(plan["members"]),
                    plan["members"][0]["workspace"],
                    plan["members"][0]["model"],
                )
            )
        self.assertEqual(
            rows,
            [
                ("signer", 1, "inherit", "gemini-4-neon-high"),
                ("verifier", 1, "inherit", "gemini-4-neon-xhigh"),
                ("outcome-owner", 1, "inherit", "gemini-4-neon-xhigh"),
                ("terminal-owner", 1, "inherit", "gemini-4-neon-xhigh"),
            ],
        )
        self.assertEqual(subject.judgment_model(LIVE_LISTING), "gemini-4-neon-xhigh")

    def test_the_add_brief_binds_the_brief_and_the_call_names_the_same_values(
        self,
    ) -> None:
        entry = self.writer_plan()["members"][0]
        path, digest = entry["brief"]["path"], entry["brief"]["sha256"]
        expected = (
            f"Read {path} in full before anything else. "
            f"Verify its SHA-256 is {digest}; block on mismatch. "
            "That file is your complete brief, including its sole Test scope. "
            "Follow its HEAD precondition, commit-nothing rule and exact return shape. "
            "Do not append task or testing instructions from another template. "
            "When you finish, post `@coordinator [done] <your return>` or "
            "`@coordinator [blocked] <exact reason>` exactly once, then wait. "
            "The operator asked for this model."
        )
        self.assertEqual(entry["add_brief"], expected)
        self.assertEqual(digest, sha256(Path(path).read_bytes()))
        self.assertEqual(entry["add_brief_sha256"], sha256(expected.encode("utf-8")))
        self.assertEqual(
            entry["call"],
            'swarm{action:"add", name:"alpha", brief:'
            + json.dumps(expected)
            + ', model:"gemini-4-neon-medium", workspace:"share"}',
        )

    def test_an_unlisted_model_refuses_before_any_plan_is_written(self) -> None:
        members = self.directory / "members.json"
        members.write_text(
            json.dumps(
                [member(self.directory, "alpha", STANDARD, "standard", "share")]
            ),
            encoding="utf-8",
        )
        for role, removed, refusal in (
            (
                "writer",
                "gemini-4-neon-medium",
                "line 'neon' at effort 'medium' (gemini-4-neon-medium)",
            ),
            (
                "verifier",
                "gemini-4-neon-xhigh",
                "line 'neon' at effort 'xhigh' (gemini-4-neon-xhigh)",
            ),
        ):
            with self.subTest(role=role):
                if role == "verifier":
                    members.write_text(
                        json.dumps(
                            [member(self.directory, "owner", HIGH, "high", "inherit")]
                        ),
                        encoding="utf-8",
                    )
                listing = self.directory / f"{role}-models.txt"
                listing.write_text(
                    LIVE_LISTING.replace(removed + "\t", "retired\t"), encoding="utf-8"
                )
                out = self.directory / f"{role}-plan.json"
                code, _stdout, stderr = run_quietly(
                    [
                        "plan",
                        "--role",
                        role,
                        "--run",
                        "run-1",
                        "--base",
                        PLANNING_BASE,
                        "--models-file",
                        str(listing),
                        "--members",
                        str(members),
                        "--out",
                        str(out),
                    ]
                )
                self.assertEqual(
                    (code, stderr, out.exists()),
                    (
                        1,
                        f"agy models: AGY_MODEL_ABSENT: {refusal} is not in the live "
                        "`agy models` listing\n",
                        False,
                    ),
                )

    def test_the_cli_writes_the_rendered_plan(self) -> None:
        members = self.directory / "members.json"
        entries = [member(self.directory, "alpha", STANDARD, "standard", "share")]
        members.write_text(json.dumps(entries), encoding="utf-8")
        listing = self.directory / "models.txt"
        listing.write_text(LIVE_LISTING, encoding="utf-8")
        out = self.directory / "plan.json"
        code, stdout, stderr = run_quietly(
            [
                "plan",
                "--role",
                "writer",
                "--run",
                "run-1",
                "--base",
                PLANNING_BASE,
                "--models-file",
                str(listing),
                "--members",
                str(members),
                "--out",
                str(out),
            ]
        )
        self.assertEqual((code, stdout, stderr), (0, f"{out}\n", ""))
        self.assertEqual(
            json.loads(out.read_text(encoding="utf-8")),
            subject.render_plan(
                "writer", "run-1", PLANNING_BASE, LIVE_LISTING, entries
            ),
        )

    def test_a_role_with_zero_members_refuses(self) -> None:
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            subject.render_plan("verifier", "run-1", PLANNING_BASE, LIVE_LISTING, [])
        self.assertEqual(
            str(raised.exception),
            "AGY_PLAN_EMPTY: role 'verifier': no members; an empty swarm launches nothing",
        )

    def test_only_names_agy_accepts_reach_a_plan(self) -> None:
        # The live G-441 coordinator's `swarm add` refused `agent1-workstream-A` with
        # agy's own rule; the other verdicts follow that stated rule.
        verdicts = []
        for index, name in enumerate(
            (
                "agent1-workstream-a",
                "alpha",
                "9lives_x",
                "agent1-workstream-A",
                "-alpha",
                "_alpha",
                "agent.1",
                "",
            )
        ):
            entry = member(self.directory, f"m{index}", HIGH, "high", "share")
            entry["name"] = name
            try:
                plan = subject.render_plan(
                    "writer", "run-1", PLANNING_BASE, LIVE_LISTING, [entry]
                )
            except subject.AgyModelRefusal as error:
                verdicts.append((name, str(error)))
            else:
                verdicts.append((name, plan["members"][0]["name"]))
        rule = "(lowercase letters, digits, - or _, starting with a letter or digit)"
        self.assertEqual(
            verdicts,
            [
                ("agent1-workstream-a", "agent1-workstream-a"),
                ("alpha", "alpha"),
                ("9lives_x", "9lives_x"),
                *(
                    (
                        name,
                        f"AGY_PLAN_MEMBER: role 'writer': name {name!r} is not an agy "
                        f"swarm member name {rule}",
                    )
                    for name in (
                        "agent1-workstream-A",
                        "-alpha",
                        "_alpha",
                        "agent.1",
                        "",
                    )
                ),
            ],
        )

    def test_every_judgment_member_name_passes_agy_s_rule(self) -> None:
        # agy's rule, restated from its refusal independently of the subject.
        accepted = [
            role
            for role in subject.JUDGMENT_ROLES
            if role[:1].isalnum()
            and all(c in "abcdefghijklmnopqrstuvwxyz0123456789-_" for c in role)
        ]
        self.assertEqual(accepted, list(subject.JUDGMENT_ROLES))
        brief = self.directory / "payload.txt"
        brief.write_text("payload\n", encoding="utf-8")
        names = [
            subject.judgment_launch(
                role,
                "run-1",
                PLANNING_BASE,
                LIVE_LISTING,
                brief,
                "high",
                self.directory / f"{role}-plan.json",
            )["launcher"]["member"]
            for role in subject.JUDGMENT_ROLES
        ]
        self.assertEqual(names, ["verifier", "outcome-owner", "terminal-owner"])

    def test_a_wrong_workspace_or_brief_digest_refuses(self) -> None:
        wrong_workspace = member(
            self.directory, "alpha", STANDARD, "standard", "inherit"
        )
        wrong_digest = member(self.directory, "beta", HIGH, "high", "share")
        wrong_digest["brief"]["sha256"] = "0" * 64
        for entry, message in (
            (
                wrong_workspace,
                "AGY_PLAN_WORKSPACE: role 'writer': member 'alpha' declares workspace "
                "'inherit'; the role takes 'share'",
            ),
            (
                wrong_digest,
                f"AGY_PLAN_BRIEF: role 'writer': member 'beta' brief "
                f"{wrong_digest['brief']['path']} has SHA-256 "
                f"{sha256(b'brief for beta' + bytes([10]))}, not {'0' * 64}",
            ),
        ):
            with self.subTest(member=entry["name"]):
                with self.assertRaises(subject.AgyModelRefusal) as raised:
                    subject.render_plan(
                        "writer", "run-1", PLANNING_BASE, LIVE_LISTING, [entry]
                    )
                self.assertEqual(str(raised.exception), message)


class AddCheckTests(PlanFixture):
    """Each refusal refuses only its role's plan and names the member."""

    def setUp(self) -> None:
        super().setUp()
        self.records_root = self.directory / "agy"
        self.writer = self.writer_plan()
        self.verifier = self.single_plan("verifier", "verifier")
        self.rows = coordinator_rows([self.writer, self.verifier])
        self.members = members_state([self.writer, self.verifier], "RUNNING", {})

    def check(self, plan: dict[str, Any]) -> dict[str, str]:
        write_coordinator(self.records_root, self.rows, self.members)
        system = system_dir(self.records_root, COORDINATOR)
        return subject.check_adds(
            plan,
            system / "logs" / "transcript_full.jsonl",
            system / "swarm" / "members.json",
        )

    def assert_only_the_writer_refused(self, message: str) -> None:
        self.assertEqual(self.check(self.verifier), {"verifier": VERIFIER})
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            self.check(self.writer)
        self.assertEqual(str(raised.exception), message)

    def test_matching_adds_return_each_conversation(self) -> None:
        self.assertEqual(self.check(self.writer), {"alpha": ALPHA, "beta": BETA})

    def test_a_missing_call_refuses(self) -> None:
        self.rows[0]["tool_calls"].pop(0)
        self.rows.pop(1)
        self.assert_only_the_writer_refused(
            "AGY_ADD_MISSING: role 'writer' member 'alpha': no `swarm add` call in "
            "the coordinator transcript"
        )

    def test_a_call_that_differs_from_the_plan_refuses(self) -> None:
        self.rows[0]["tool_calls"][0]["args"]["workspace"] = "inherit"
        self.assert_only_the_writer_refused(
            "AGY_ADD_CALL: role 'writer' member 'alpha': call workspace 'inherit' "
            "differs from the plan's 'share'"
        )

    def test_a_result_not_added_or_at_another_model_refuses(self) -> None:
        original = copy.deepcopy(self.rows)
        for field, value, message in (
            (
                "model",
                "gemini-4-neon-low",
                "AGY_ADD_RESULT: role 'writer' member 'alpha': result model "
                "'gemini-4-neon-low' differs from the plan's 'gemini-4-neon-medium'",
            ),
            (
                "status",
                "refused",
                "AGY_ADD_RESULT: role 'writer' member 'alpha': result status "
                "'refused' is not 'added'",
            ),
        ):
            with self.subTest(field=field):
                self.rows = copy.deepcopy(original)
                head, _, body = self.rows[1]["content"].rpartition("\n")
                result = json.loads(body)
                result[field] = value
                self.rows[1]["content"] = head + "\n" + json.dumps(result)
                self.assert_only_the_writer_refused(message)

    def test_a_result_without_a_conversation_id_refuses(self) -> None:
        head, _, body = self.rows[1]["content"].rpartition("\n")
        result = json.loads(body)
        del result["conversation_id"]
        self.rows[1]["content"] = head + "\n" + json.dumps(result)
        self.assert_only_the_writer_refused(
            "AGY_ADD_CONVERSATION: role 'writer' member 'alpha': the result carries "
            "no conversation_id"
        )

    def test_members_json_disagreeing_refuses(self) -> None:
        self.members["members"]["alpha"]["applied_model"] = "gemini-4-neon-low"
        self.assert_only_the_writer_refused(
            "AGY_ADD_MEMBERS: role 'writer' member 'alpha': members.json applied_model "
            "'gemini-4-neon-low' differs from the plan's 'gemini-4-neon-medium'"
        )


class CollectionFixture(PlanFixture):
    """A repository, a provisioned worktree at its base, and an agy `share` stand-in."""

    def setUp(self) -> None:
        super().setUp()
        self.repo = self.directory / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "--quiet")
        (self.repo / "a.txt").write_text("a\n", encoding="utf-8")
        (self.repo / "b.txt").write_text("b\n", encoding="utf-8")
        git(self.repo, "add", "--all")
        git(self.repo, "commit", "--quiet", "-m", "first")
        self.first = git(self.repo, "rev-parse", "HEAD")
        (self.repo / "a.txt").write_text("a2\n", encoding="utf-8")
        git(self.repo, "commit", "--quiet", "-am", "base")
        self.base = git(self.repo, "rev-parse", "HEAD")
        self.provisioned = (self.directory / "run" / "worktrees" / "A").resolve()
        wave_driver._provision_worktree(self.repo, self.provisioned, self.base, [])
        self.records_root = self.directory / "agy"
        self.share = (
            self.records_root / "worktrees" / COORDINATOR / SHARE_BRANCH
        ).resolve()
        self.plan = subject.render_plan(
            "writer",
            "run-1",
            self.base,
            LIVE_LISTING,
            [member(self.directory, "alpha", STANDARD, "standard", "share")],
        )
        self.plan_path = self.directory / "plan.json"
        self.plan_path.write_text(json.dumps(self.plan), encoding="utf-8")

    def make_share(self, at: str, repo: Path | None = None) -> None:
        git(
            repo or self.repo,
            "worktree",
            "add",
            "--quiet",
            "-b",
            SHARE_BRANCH,
            str(self.share),
            at,
        )

    def write_records(self, phase: str = "RUNNING") -> None:
        write_coordinator(
            self.records_root,
            coordinator_rows([self.plan]),
            members_state([self.plan], phase, {"alpha": str(self.share)}),
        )

    def collect(self) -> dict[str, Any]:
        return subject.collect_heads(
            self.plan_path,
            repo=self.repo,
            records_root=self.records_root,
            coordinator=COORDINATOR,
            worktrees={"alpha": self.provisioned},
        )

    def tree_of(self, worktree: Path) -> str:
        """An independent reading: a throwaway index holding every working file."""

        index = self.directory / "reading.index"
        environment = dict(os.environ, GIT_INDEX_FILE=str(index))
        for arguments in (["read-tree", "HEAD"], ["add", "--all"]):
            subprocess.run(
                ["git", *arguments], cwd=worktree, env=environment, check=True
            )
        tree = subprocess.run(
            ["git", "write-tree"],
            cwd=worktree,
            env=environment,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        index.unlink()
        return tree


class CollectHeadsTests(CollectionFixture):
    def test_uncommitted_work_is_carried_byte_for_byte(self) -> None:
        self.make_share(self.base)
        (self.share / "a.txt").write_bytes(b"edited\r\nbytes\x00\n")
        (self.share / "b.txt").unlink()
        (self.share / "nested").mkdir()
        (self.share / "nested" / "c.txt").write_bytes(b"untracked\n")
        self.write_records()
        share_tree = self.tree_of(self.share)
        collected = self.collect()
        self.assertEqual(self.tree_of(self.provisioned), share_tree)
        self.assertEqual(
            collected["heads"],
            {
                "alpha": {
                    "workspace": str(self.share),
                    "provisioned": str(self.provisioned),
                    "head": self.base,
                    "tree": share_tree,
                }
            },
        )
        self.assertEqual(
            [
                (self.provisioned / "a.txt").read_bytes(),
                (self.provisioned / "b.txt").exists(),
                (self.provisioned / "nested" / "c.txt").read_bytes(),
                git(self.provisioned, "rev-parse", "HEAD"),
                git(self.provisioned, "diff", "--cached", "--name-only"),
            ],
            [b"edited\r\nbytes\x00\n", False, b"untracked\n", self.base, ""],
        )

    def test_a_commit_moves_the_provisioned_worktree_and_survives_kill(self) -> None:
        self.make_share(self.base)
        (self.share / "alpha.txt").write_text("alpha\n", encoding="utf-8")
        git(self.share, "add", "alpha.txt")
        git(self.share, "commit", "--quiet", "-m", "alpha")
        commit = git(self.share, "rev-parse", "HEAD")
        self.write_records()
        collected = self.collect()
        self.assertEqual(
            (
                collected["heads"]["alpha"]["head"],
                git(self.provisioned, "rev-parse", "HEAD"),
            ),
            (commit, commit),
        )
        # agy's `kill`: the `share` worktree and its branch are deleted.
        git(self.repo, "worktree", "remove", "--force", str(self.share))
        git(self.repo, "branch", "--quiet", "-D", SHARE_BRANCH)
        unreachable = git(self.repo, "fsck", "--unreachable", "--no-progress")
        self.assertEqual(
            (
                git(self.repo, "cat-file", "-t", commit),
                [line for line in unreachable.splitlines() if commit in line],
                git(self.provisioned, "rev-parse", "HEAD"),
            ),
            ("commit", [], commit),
        )

    def test_work_left_in_the_provisioned_worktree_refuses_untouched(self) -> None:
        # The live G-441 writer worked where its brief sent it, the provisioned
        # worktree, and left its `share` worktree clean at the base.
        self.make_share(self.base)
        (self.provisioned / "a.txt").write_bytes(b"written in the wrong place\n")
        self.write_records()
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            self.collect()
        self.assertEqual(
            str(raised.exception),
            f"AGY_COLLECT_PROVISIONED: role 'writer' member 'alpha': provisioned "
            f"worktree {self.provisioned} has changes; a `share` writer works only in "
            f"the worktree agy gave it ({self.share}), which collect-heads carries in",
        )
        self.assertEqual(
            (
                (self.provisioned / "a.txt").read_bytes(),
                git(self.provisioned, "rev-parse", "HEAD"),
            ),
            (b"written in the wrong place\n", self.base),
        )

    def test_a_provisioned_worktree_off_the_base_refuses(self) -> None:
        self.make_share(self.base)
        git(self.provisioned, "checkout", "--quiet", "--detach", self.first)
        self.write_records()
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            self.collect()
        self.assertEqual(
            str(raised.exception),
            f"AGY_COLLECT_PROVISIONED: role 'writer' member 'alpha': no provisioned "
            f"worktree at {self.base} ({self.provisioned})",
        )

    def test_a_head_that_does_not_descend_from_base_refuses(self) -> None:
        self.make_share(self.first)
        self.write_records()
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            self.collect()
        self.assertEqual(
            str(raised.exception),
            f"AGY_COLLECT_NOT_DESCENDANT: role 'writer' member 'alpha': head "
            f"{self.first} does not descend from {self.base}",
        )

    def test_a_commit_and_uncommitted_changes_refuse(self) -> None:
        self.make_share(self.base)
        (self.share / "alpha.txt").write_text("alpha\n", encoding="utf-8")
        git(self.share, "add", "alpha.txt")
        git(self.share, "commit", "--quiet", "-m", "alpha")
        commit = git(self.share, "rev-parse", "HEAD")
        (self.share / "late.txt").write_text("late\n", encoding="utf-8")
        self.write_records()
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            self.collect()
        self.assertEqual(
            str(raised.exception),
            f"AGY_COLLECT_COMMIT_AND_CHANGES: role 'writer' member 'alpha': head "
            f"{commit} is a commit and the worktree also has uncommitted changes",
        )
        self.assertEqual(git(self.provisioned, "rev-parse", "HEAD"), self.base)

    def test_a_killed_member_refuses(self) -> None:
        self.make_share(self.base)
        self.write_records(phase="KILLED")
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            self.collect()
        self.assertEqual(
            str(raised.exception),
            "AGY_COLLECT_KILLED: role 'writer' member 'alpha': already KILLED; its "
            "`share` worktree and branch are gone",
        )

    def test_a_share_worktree_of_another_repository_refuses(self) -> None:
        foreign = self.directory / "foreign"
        foreign.mkdir()
        git(foreign, "init", "--quiet")
        (foreign / "a.txt").write_text("a\n", encoding="utf-8")
        git(foreign, "add", "--all")
        git(foreign, "commit", "--quiet", "-m", "foreign")
        self.make_share(git(foreign, "rev-parse", "HEAD"), repo=foreign)
        self.write_records()
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            self.collect()
        self.assertEqual(
            str(raised.exception),
            f"AGY_COLLECT_FOREIGN: role 'writer' member 'alpha': {self.share} is not "
            f"a worktree of {self.repo}; its commit would not be in this object store",
        )

    def test_the_cli_writes_the_collected_heads(self) -> None:
        self.make_share(self.base)
        (self.share / "c.txt").write_text("c\n", encoding="utf-8")
        self.write_records()
        out = self.directory / "heads.json"
        code, stdout, stderr = run_quietly(
            [
                "collect-heads",
                "--plan",
                str(self.plan_path),
                "--coordinator",
                COORDINATOR,
                "--records-root",
                str(self.records_root),
                "--repo",
                str(self.repo),
                "--worktree",
                f"alpha={self.provisioned}",
                "--out",
                str(out),
            ]
        )
        self.assertEqual((code, stdout, stderr), (0, f"{out}\n", ""))
        self.assertEqual(
            json.loads(out.read_text(encoding="utf-8"))["plan"],
            {
                "path": str(self.plan_path.resolve()),
                "sha256": sha256(self.plan_path.read_bytes()),
            },
        )


class RetainTests(PlanFixture):
    def setUp(self) -> None:
        super().setUp()
        self.records_root = self.directory / "agy"
        self.records_dir = self.directory / "run" / "records"
        self.plan = self.writer_plan()
        self.plan["members"] = self.plan["members"][:1]
        self.plan_path = self.directory / "plan.json"
        self.plan_path.write_text(json.dumps(self.plan), encoding="utf-8")
        self.heads_path = self.directory / "heads.json"
        self.heads_path.write_text(
            json.dumps(
                {
                    "plan": {"sha256": sha256(self.plan_path.read_bytes())},
                    "heads": {"alpha": {"head": PLANNING_BASE, "tree": "f" * 40}},
                }
            ),
            encoding="utf-8",
        )
        write_member_records(self.records_root, "alpha")
        write_summaries(self.records_root, [COORDINATOR, ALPHA, UNRELATED])

    def write_records(self, phase: str) -> None:
        write_coordinator(
            self.records_root,
            coordinator_rows([self.plan]),
            members_state([self.plan], phase, {"alpha": "/gone"}),
        )

    def retain(self, heads: Path | None = None) -> list[Path]:
        return subject.retain(
            self.plan_path,
            records_root=self.records_root,
            coordinator=COORDINATOR,
            records_dir=self.records_dir,
            heads_path=heads,
            agy_version="1.5.22",
        )

    def test_retain_refuses_before_kill(self) -> None:
        self.write_records("RUNNING")
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            self.retain(self.heads_path)
        self.assertEqual(
            str(raised.exception),
            "AGY_RETAIN_NOT_KILLED: role 'writer' member 'alpha': phase 'RUNNING'; "
            "retain runs after kill",
        )
        self.assertEqual(self.records_dir.exists(), False)

    def test_retain_refuses_a_share_writer_whose_heads_were_not_collected(self) -> None:
        self.write_records("KILLED")
        with self.assertRaises(subject.AgyModelRefusal) as raised:
            self.retain(None)
        self.assertEqual(
            str(raised.exception),
            "AGY_RETAIN_UNCOLLECTED: role 'writer' member 'alpha': its heads were not "
            "collected before kill",
        )

    def test_after_kill_the_record_binds_every_retained_file(self) -> None:
        self.write_records("KILLED")
        [record_path] = self.retain(self.heads_path)
        record = json.loads(record_path.read_text(encoding="utf-8"))
        retained_root = Path(record["retained_root"])
        coordinator = f"brain/{COORDINATOR}/.system_generated"
        expected_files = sorted(
            [
                f"{coordinator}/swarm/members.json",
                f"{coordinator}/swarm/board.jsonl",
                f"{coordinator}/swarm/swarm.json",
                f"{coordinator}/subagents/{ALPHA}.json",
                f"{coordinator}/logs/transcript_full.jsonl",
                f"brain/{ALPHA}/.system_generated/logs/transcript_full.jsonl",
                f"conversations/{ALPHA}.db",
                "conversation_summaries-rows.json",
            ]
        )
        self.assertEqual(sorted(record["retained"]), expected_files)
        self.assertEqual(
            record["retained"],
            {
                relative: sha256((retained_root / relative).read_bytes())
                for relative in expected_files
            },
        )
        self.assertEqual(
            sorted(
                path.relative_to(retained_root).as_posix()
                for path in retained_root.rglob("*")
                if path.is_file()
            ),
            expected_files,
        )
        rows = json.loads(
            (retained_root / "conversation_summaries-rows.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(
            [row["conversation_id"] for row in rows], sorted([ALPHA, COORDINATOR])
        )
        self.assertEqual(
            {
                key: record[key]
                for key in record
                if key not in ("retained", "retained_root")
            },
            {
                "schema": "agy-swarm-collection-v1",
                "agy_version": "1.5.22",
                "plan": {
                    "path": str(self.plan_path.resolve()),
                    "sha256": sha256(self.plan_path.read_bytes()),
                },
                "coordinator": COORDINATOR,
                "member": {
                    "name": "alpha",
                    "conversation_id": ALPHA,
                    "workspace_mode": "share",
                    "applied_model": "gemini-4-neon-medium",
                    "add_brief_sha256": self.plan["members"][0]["add_brief_sha256"],
                },
                "head": {"tree": "f" * 40, "head": PLANNING_BASE},
            },
        )

    def test_an_inherit_member_has_no_head(self) -> None:
        verifier = self.single_plan("verifier", "verifier")
        self.plan_path.write_text(json.dumps(verifier), encoding="utf-8")
        self.plan = verifier
        write_member_records(self.records_root, "verifier")
        (self.records_root / "conversation_summaries.db").unlink()
        write_summaries(self.records_root, [COORDINATOR, VERIFIER, ALPHA])
        self.write_records("KILLED")
        [record_path] = self.retain(None)
        record = json.loads(record_path.read_text(encoding="utf-8"))
        self.assertEqual(
            (record["head"], record["member"]["workspace_mode"]), (None, "inherit")
        )

    def test_retain_run_twice_writes_no_second_record(self) -> None:
        self.write_records("KILLED")
        [record_path] = self.retain(self.heads_path)
        first = record_path.read_bytes()
        transcript = (
            system_dir(self.records_root, ALPHA) / "logs" / "transcript_full.jsonl"
        )
        transcript.write_text("changed after the first retain\n", encoding="utf-8")
        self.assertEqual(self.retain(self.heads_path), [record_path])
        self.assertEqual(record_path.read_bytes(), first)

    def test_the_cli_records_the_agy_version(self) -> None:
        self.write_records("KILLED")
        argv = [
            "retain",
            "--plan",
            str(self.plan_path),
            "--coordinator",
            COORDINATOR,
            "--records-root",
            str(self.records_root),
            "--records-dir",
            str(self.records_dir),
            "--heads",
            str(self.heads_path),
        ]
        with patch.object(subject, "_agy_version", return_value="agy 1.5.22"):
            code, stdout, stderr = run_quietly(argv)
        record_path = self.records_dir / "alpha" / "collection.json"
        self.assertEqual((code, stdout, stderr), (0, f"{record_path}\n", ""))
        self.assertEqual(
            json.loads(record_path.read_text(encoding="utf-8"))["agy_version"],
            "agy 1.5.22",
        )

    def test_an_unavailable_agy_refuses_the_version(self) -> None:
        with (
            patch.dict(os.environ, {"PATH": str(self.directory)}),
            self.assertRaises(subject.AgyModelRefusal) as raised,
        ):
            subject._agy_version()
        self.assertEqual(
            str(raised.exception).split(":", 1)[0], "AGY_VERSION_UNAVAILABLE"
        )


class LaunchCallDocumentTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_launch_call_states_the_route_in_order(self) -> None:
        text = (ROOT / "references" / "antigravity-runtime.md").read_text(
            encoding="utf-8"
        )
        section = text.split("## Launch call", 1)[1].split("\n## ", 1)[0]
        steps = [
            "**The toolkit renders the plan.**",
            "**The coordinator executes its calls in order**",
            "**`collect-heads` runs before any `kill`.**",
            "**`retain` runs after `kill`.**",
        ]
        positions = [section.find(step) for step in steps]
        self.assertEqual(
            (min(positions) >= 0, positions == sorted(positions)), (True, True)
        )


if __name__ == "__main__":
    unittest.main()
