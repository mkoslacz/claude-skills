"""IMPL-2: the `antigravity` native record adapter over `agy-swarm-collection-v1`.

The fixtures under ``tests/fixtures/agy/`` are derived from the planner's read-only
copies of the measured agy records: the E-11 coordinator ``c2a58e46-…`` with alpha
(``share``) and beta (``inherit``), and the E-10 coordinator ``3e2b77c8-…`` with
reviewer. Conversation content is reduced to the fields a reader reads. A
``<cid>.db`` is carried as its ``executor_metadata`` blob (the protobuf reduced to
the 10.1.28 path plus the varints a reader skips) and its ``steps`` statuses;
:func:`AgyFixture.stage` rebuilds it as a temporary SQLite file, exports the two
summaries rows and writes the collection record. Every refusal is planted in that
temporary copy, never in a committed fixture.
"""

from __future__ import annotations

import base64
import hashlib
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import delegated_routing, round_evidence  # noqa: E402
from tools.protected_runtime_record import (  # noqa: E402
    ADAPTERS,
    ProtectedAdmissionError,
    _agy_retained_paths,
    native_runtimes,
    read_launch_coordinates,
)
from tools.refusal_route import next_step  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures" / "agy"
E11 = "c2a58e46-e994-46fe-9b3c-d7a563a2d910"
E10 = "3e2b77c8-1c2a-41ed-aed4-78ea9b8ddc08"
ALPHA = "18de7577-5d22-4cee-b6f5-dad1b0100590"
BETA = "1839b997-e4e4-41fb-ad0d-419482d0dbc1"
REVIEWER = "8ebae71b-af9d-46c5-8e25-712a2eec8730"
MEMBERS = {
    "alpha": ("e11", E11, ALPHA),
    "beta": ("e11", E11, BETA),
    "reviewer": ("e10", E10, REVIEWER),
}
#: alpha's commit and tree in the E-11 probe repository (E-17).
ALPHA_HEAD = {
    "tree": "ac2bef458d4d8ed2f8e8c080a4e3205e0895d606",
    "head": "f0bf1b906559e35ad7281074b6a6512fd474ed66",
}
ALPHA_WRITER = {
    "joined_at": "2026-12-02T20:05:41Z",
    "owner": ALPHA,
    "terminal_state": "complete",
}
ALPHA_LAUNCH = {
    "accepted_model": "gemini-4-neon-low",
    "accepted_effort": "low",
    "no_history_run_id": ALPHA,
    "issued_at": "2026-12-02T20:05:31Z",
}
ADAPTER = ADAPTERS["antigravity"]

Edit = Callable[[Any], Any]


def _varint(value: int) -> bytes:
    out = bytearray()
    while True:
        byte, value = value & 0x7F, value >> 7
        out.append(byte | (0x80 if value else 0))
        if not value:
            return bytes(out)


def _field(number: int, payload: bytes) -> bytes:
    return _varint(number << 3 | 2) + _varint(len(payload)) + payload


def executor_metadata(model: str) -> bytes:
    """An ``executor_metadata`` blob holding *model* at field 10.1.28 only."""

    return _field(10, _field(1, _field(28, model.encode())))


def jsonl(rows: list[dict[str, Any]]) -> str:
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)


class AgyFixture(unittest.TestCase):
    def stage(
        self,
        name: str,
        *,
        edits: dict[str, Edit] | None = None,
        rows: Edit | None = None,
        label: str | None = None,
        record: Callable[[dict[str, Any]], None] | None = None,
    ) -> Path:
        """Stage one member's retained root and collection record in a temp dir.

        *edits* rewrite a retained JSON file (``members``, ``swarm``, ``subagent``,
        ``summaries``) or JSONL file (``board``, ``transcript``) by role before it
        is hashed; *rows* rewrites the database rows; *label* adds the
        ``gen_metadata`` label agy writes beside them; *record* edits the
        collection record after its digests are bound.
        """

        case, coordinator, conversation = MEMBERS[name]
        directory = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, directory)
        root = directory / "retained"
        source = FIXTURES / case
        paths = _agy_retained_paths(coordinator, conversation)
        edits = edits or {}
        for role, relative in paths.items():
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if role == "database":
                continue
            if role == "summaries":
                data: Any = [
                    row
                    for row in json.loads((source / relative).read_text())
                    if row["conversation_id"] in {coordinator, conversation}
                ]
            elif relative.endswith(".jsonl"):
                text = (source / relative).read_text()
                data = [json.loads(line) for line in text.splitlines() if line]
            else:
                data = json.loads((source / relative).read_text())
            if role in edits:
                data = edits[role](data)
            target.write_text(
                jsonl(data) if relative.endswith(".jsonl") else json.dumps(data)
            )
        stored = json.loads(
            (source / "conversations" / f"{conversation}.rows.json").read_text()
        )
        stored = rows(stored) if rows is not None else stored
        connection = sqlite3.connect(root / paths["database"])
        connection.execute("create table executor_metadata (idx integer, data blob)")
        connection.execute("create table steps (idx integer, status integer)")
        connection.executemany(
            "insert into executor_metadata values (?, ?)",
            [
                (row["idx"], base64.b64decode(row["data"]))
                for row in stored["executor_metadata"]
            ],
        )
        connection.executemany(
            "insert into steps values (?, ?)",
            [(row["idx"], row["status"]) for row in stored["steps"]],
        )
        if label is not None:
            connection.execute("create table gen_metadata (idx integer, data blob)")
            connection.execute(
                "insert into gen_metadata values (0, ?)",
                (
                    _field(
                        1,
                        _field(19, b"gemini-4-neon") + _field(21, label.encode()),
                    ),
                ),
            )
        connection.commit()
        connection.close()
        members = json.loads((root / paths["members"]).read_text())["members"]
        board = [
            json.loads(line)
            for line in (root / paths["board"]).read_text().splitlines()
        ]
        briefs = [
            row
            for row in board
            if row.get("kind") == "brief" and row["text"].startswith(f"@{name} ")
        ]
        brief = briefs[0]["text"][len(name) + 2 :] if briefs else ""
        collection: dict[str, Any] = {
            "schema": "agy-swarm-collection-v1",
            "agy_version": "1.5.22",
            "plan": {"path": "plan.json", "sha256": "0" * 64},
            "coordinator": coordinator,
            "member": {
                "name": name,
                "conversation_id": conversation,
                "workspace_mode": members[name]["workspace_mode"],
                "applied_model": members[name]["applied_model"],
                "add_brief_sha256": hashlib.sha256(brief.encode()).hexdigest(),
            },
            "head": dict(ALPHA_HEAD) if name == "alpha" else None,
            "retained_root": "retained",
            "retained": {
                relative: hashlib.sha256((root / relative).read_bytes()).hexdigest()
                for relative in paths.values()
            },
        }
        if record is not None:
            record(collection)
        path = directory / "collection.json"
        path.write_text(json.dumps(collection))
        return path

    def refusal(self, path: Path, read: str = "read") -> str:
        with self.assertRaises(ProtectedAdmissionError) as caught:
            getattr(ADAPTER, read)(path)
        return str(caught.exception)


def edit_step(index: int, change: Callable[[dict[str, Any]], None]) -> Edit:
    def apply(steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
        for step in steps:
            if step["step_index"] == index:
                change(step)
        return steps

    return apply


def edit_member(name: str, **values: Any) -> Edit:
    def apply(members: dict[str, Any]) -> dict[str, Any]:
        members["members"][name].update(values)
        return members

    return apply


class FixtureAdmissionTests(AgyFixture):
    def test_alpha_reads_its_launch_and_one_complete_writer(self) -> None:
        self.assertEqual(
            ADAPTER.read(self.stage("alpha")),
            {**ALPHA_LAUNCH, "writers": [ALPHA_WRITER]},
        )

    def test_beta_reads_medium_and_is_no_writer(self) -> None:
        self.assertEqual(
            ADAPTER.read(self.stage("beta")),
            {
                "accepted_model": "gemini-4-neon-medium",
                "accepted_effort": "medium",
                "no_history_run_id": BETA,
                "issued_at": "2026-12-02T20:05:32Z",
                "writers": [],
            },
        )

    def test_reviewer_reads_high_and_is_no_writer(self) -> None:
        self.assertEqual(
            ADAPTER.read(self.stage("reviewer")),
            {
                "accepted_model": "gemini-4-neon-high",
                "accepted_effort": "high",
                "no_history_run_id": REVIEWER,
                "issued_at": "2026-12-02T15:52:00Z",
                "writers": [],
            },
        )

    def test_read_verifier_returns_exactly_the_four_verifier_coordinates(self) -> None:
        self.assertEqual(ADAPTER.read_verifier(self.stage("alpha")), ALPHA_LAUNCH)
        self.assertEqual(
            ADAPTER.read_verifier(self.stage("beta")),
            {
                "accepted_model": "gemini-4-neon-medium",
                "accepted_effort": "medium",
                "no_history_run_id": BETA,
                "issued_at": "2026-12-02T20:05:32Z",
            },
        )

    def test_read_writers_returns_exactly_the_writers(self) -> None:
        self.assertEqual(
            ADAPTER.read_writers(self.stage("alpha")), {"writers": [ALPHA_WRITER]}
        )

    def test_an_inherit_member_is_admitted_as_a_verifier_never_as_a_writer(
        self,
    ) -> None:
        self.assertEqual(
            self.refusal(self.stage("beta"), "read_writers"),
            "Antigravity member 'beta' ran with workspace inherit: a writer row "
            "needs a share member",
        )

    def test_the_effort_is_the_id_suffix_never_the_label(self) -> None:
        # The label agy stores beside the ID says High; the ID says low.
        path = self.stage("alpha", label="Gemini 4 Neon (High)")
        self.assertEqual(ADAPTER.read_verifier(path)["accepted_effort"], "low")

    def test_a_blocked_post_yields_a_blocked_writer(self) -> None:
        blocked = "@coordinator [blocked] cannot commit"

        def post(step: dict[str, Any]) -> None:
            step["tool_calls"][0]["args"]["text"] = blocked

        def board(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            for row in rows:
                if row["agent"] == "alpha":
                    row["text"] = blocked
            return rows

        path = self.stage(
            "alpha", edits={"transcript": edit_step(6, post), "board": board}
        )
        self.assertEqual(
            ADAPTER.read_writers(path),
            {"writers": [{**ALPHA_WRITER, "terminal_state": "blocked"}]},
        )

    def test_the_registry_and_the_reading_route_resolve_the_same_adapter(
        self,
    ) -> None:
        path = self.stage("reviewer")
        self.assertEqual(
            round_evidence.registered_runtime("antigravity").adapter, ADAPTER
        )
        self.assertEqual(
            read_launch_coordinates("antigravity", path),
            {
                "accepted_model": "gemini-4-neon-high",
                "accepted_effort": "high",
                "no_history_run_id": REVIEWER,
                "issued_at": "2026-12-02T15:52:00Z",
            },
        )

    def test_an_absolute_retained_root_reads_the_same_record(self) -> None:
        path = self.stage("alpha")
        relative = ADAPTER.read(path)
        collection = json.loads(path.read_text())
        collection["retained_root"] = str(path.parent / "retained")
        path.write_text(json.dumps(collection))
        self.assertEqual(ADAPTER.read(path), relative)


class AuthorshipRefusalTests(AgyFixture):
    def test_a_different_parent_refuses(self) -> None:
        other = "00000000-0000-4000-8000-000000000000"

        def parent(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            for row in rows:
                if row["conversation_id"] == ALPHA:
                    row["parent_conversation_id"] = other
            return rows

        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"summaries": parent})),
            f"Antigravity authorship: member 'alpha' has parent {other!r} at depth "
            f"1 as 'alpha', not a child of coordinator {E11} at depth 1",
        )

    def test_a_step_one_sender_other_than_the_coordinator_refuses(self) -> None:
        def sender(step: dict[str, Any]) -> None:
            step["content"] = step["content"].replace(f"sender={E11}", "sender=system")

        path = self.stage("alpha", edits={"transcript": edit_step(1, sender)})
        self.assertEqual(
            self.refusal(path),
            f"Antigravity authorship: member 'alpha' was not started by coordinator {E11}",
        )

    def test_a_board_brief_whose_digest_differs_refuses(self) -> None:
        def digest(collection: dict[str, Any]) -> None:
            collection["member"]["add_brief_sha256"] = hashlib.sha256(
                b"another brief"
            ).hexdigest()

        self.assertEqual(
            self.refusal(self.stage("alpha", record=digest)),
            "Antigravity authorship: member 'alpha' has a board brief whose digest "
            "differs from add_brief_sha256",
        )

    def test_two_brief_rows_for_one_member_refuse(self) -> None:
        def twice(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            return [*rows, {**rows[0], "seq": 9}]

        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"board": twice})),
            "Antigravity authorship: member 'alpha' has 2 board brief rows, not one",
        )

    def test_a_missing_brief_row_refuses(self) -> None:
        def drop(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            return [row for row in rows if not row["text"].startswith("@alpha ")]

        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"board": drop})),
            "Antigravity authorship: member 'alpha' has 0 board brief rows, not one",
        )

    def test_a_brief_with_a_trailing_newline_step_one_lacks_refuses(self) -> None:
        def newline(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            rows[0]["text"] += "\n"
            return rows

        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"board": newline})),
            "Antigravity authorship: member 'alpha' has a step-1 assignment that is "
            "not its board brief",
        )


class ModelRefusalTests(AgyFixture):
    def test_one_planner_response_with_another_model_refuses(self) -> None:
        def model(step: dict[str, Any]) -> None:
            step["model"] = "gemini-4-neon-medium"

        path = self.stage("alpha", edits={"transcript": edit_step(4, model)})
        self.assertEqual(
            self.refusal(path),
            "Antigravity model: member 'alpha' reads 'gemini-4-neon-medium' in "
            "PLANNER_RESPONSE step 4, not members.json applied_model "
            "'gemini-4-neon-low'",
        )

    def test_an_executor_metadata_model_that_differs_refuses(self) -> None:
        def rows(stored: dict[str, Any]) -> dict[str, Any]:
            blob = executor_metadata("gemini-4-neon-high")
            stored["executor_metadata"][0]["data"] = base64.b64encode(blob).decode()
            return stored

        self.assertEqual(
            self.refusal(self.stage("alpha", rows=rows)),
            "Antigravity model: member 'alpha' reads 'gemini-4-neon-high' in "
            "executor_metadata 10.1.28, not members.json applied_model "
            "'gemini-4-neon-low'",
        )

    def test_applied_model_unequal_to_desired_model_refuses(self) -> None:
        members = edit_member("alpha", desired_model="gemini-4-neon-medium")
        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"members": members})),
            "Antigravity model: member 'alpha' reads 'gemini-4-neon-medium' in "
            "members.json desired_model, not members.json applied_model "
            "'gemini-4-neon-low'",
        )

    def test_a_claude_id_refuses(self) -> None:
        members = edit_member("alpha", applied_model="claude-opus-5-5-high")
        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"members": members})),
            "Antigravity model: member 'alpha' ran 'claude-opus-5-5-high', a Claude "
            "ID agy lists; only Google models are admitted",
        )

    def test_the_orchestrator_id_refuses(self) -> None:
        members = edit_member("alpha", applied_model="gemini-pro-orchestrator-neon")
        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"members": members})),
            "Antigravity model: member 'alpha' ran 'gemini-pro-orchestrator-neon', "
            "agy's orchestrator ID, which carries no line or effort",
        )

    def test_an_effort_its_line_does_not_offer_refuses(self) -> None:
        members = edit_member("alpha", applied_model="gemini-4-carbon-xhigh")
        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"members": members})),
            "Antigravity model: member 'alpha' ran 'gemini-4-carbon-xhigh', which is "
            "not gemini-4-<line>-<effort> at an effort its line offers",
        )

    def test_the_adapter_never_reads_the_safety_monitor_setting(self) -> None:
        source = (ROOT / "tools" / "protected_runtime_record.py").read_text()
        self.assertEqual(source.count("thinking" + "_level"), 0)


class ReturnRefusalTests(AgyFixture):
    def test_a_board_return_differing_by_one_byte_refuses(self) -> None:
        def alter(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            for row in rows:
                if row["agent"] == "alpha":
                    row["text"] = row["text"][:-1] + "X"
            return rows

        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"board": alter})),
            "Antigravity unaltered return: member 'alpha' has a board row that "
            "differs from its post",
        )

    def test_a_second_post_by_the_member_refuses(self) -> None:
        def second(step: dict[str, Any]) -> None:
            step["tool_calls"].insert(
                0, {"name": "post_message", "args": {"text": "@coordinator working"}}
            )

        path = self.stage("alpha", edits={"transcript": edit_step(4, second)})
        self.assertEqual(
            self.refusal(path),
            "Antigravity unaltered return: member 'alpha' made 2 posts, not one",
        )

    def test_a_missing_board_row_refuses(self) -> None:
        def drop(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            return [row for row in rows if row["agent"] != "alpha"]

        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"board": drop})),
            "Antigravity unaltered return: member 'alpha' has 0 board rows, not one",
        )


class TerminalRefusalTests(AgyFixture):
    def test_a_member_not_killed_refuses(self) -> None:
        members = edit_member("alpha", phase="RUNNING", killed=False)
        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"members": members})),
            "Antigravity single terminal writer: member 'alpha' is not KILLED in "
            "every swarm record",
        )

    def test_a_tool_call_after_the_terminal_post_other_than_swarm_wait_refuses(
        self,
    ) -> None:
        def read_board(step: dict[str, Any]) -> None:
            step["tool_calls"].append({"name": "read_board", "args": {}})

        path = self.stage("alpha", edits={"transcript": edit_step(6, read_board)})
        self.assertEqual(
            self.refusal(path),
            "Antigravity single terminal writer: member 'alpha' called swarm_wait, "
            "read_board after its terminal post",
        )

    def test_two_terminal_posts_refuse(self) -> None:
        def twice(step: dict[str, Any]) -> None:
            step["tool_calls"].insert(1, step["tool_calls"][0])

        path = self.stage("alpha", edits={"transcript": edit_step(6, twice)})
        self.assertEqual(
            self.refusal(path),
            "Antigravity single terminal writer: member 'alpha' made 2 terminal posts",
        )

    def test_a_post_with_neither_done_nor_blocked_refuses(self) -> None:
        def plain(step: dict[str, Any]) -> None:
            step["tool_calls"][0]["args"]["text"] = "@coordinator finished"

        path = self.stage("alpha", edits={"transcript": edit_step(6, plain)})
        self.assertEqual(
            self.refusal(path),
            "Antigravity single terminal writer: member 'alpha' posted neither "
            "`@coordinator [done]` nor `@coordinator [blocked]`",
        )

    def test_a_member_that_never_posted_refuses_as_no_terminal_post(self) -> None:
        # Its model records disagree too; the missing post is named first.
        def silent(step: dict[str, Any]) -> None:
            step["tool_calls"] = step["tool_calls"][1:]
            step["model"] = "gemini-4-neon-medium"

        path = self.stage("alpha", edits={"transcript": edit_step(6, silent)})
        self.assertEqual(
            self.refusal(path),
            "Antigravity single terminal writer: member 'alpha' has no terminal post",
        )

    def test_an_unfinished_step_refuses(self) -> None:
        def unfinished(stored: dict[str, Any]) -> dict[str, Any]:
            stored["steps"][-1]["status"] = 2
            return stored

        self.assertEqual(
            self.refusal(self.stage("alpha", rows=unfinished)),
            "Antigravity collection: conversation database holds an unfinished step",
        )


class CollectionRefusalTests(AgyFixture):
    def test_a_retained_file_changed_by_one_byte_after_collection_refuses(
        self,
    ) -> None:
        path = self.stage("alpha")
        relative = f"brain/{ALPHA}/.system_generated/logs/transcript_full.jsonl"
        retained = path.parent / "retained" / relative
        retained.write_bytes(retained.read_bytes() + b" ")
        self.assertEqual(
            self.refusal(path),
            f"Antigravity collection: digest mismatch for {relative}",
        )

    def test_an_unknown_schema_refuses(self) -> None:
        def schema(collection: dict[str, Any]) -> None:
            collection["schema"] = "agy-swarm-collection-v2"

        self.assertEqual(
            self.refusal(self.stage("alpha", record=schema)),
            "Antigravity collection: unknown schema 'agy-swarm-collection-v2'",
        )

    def test_an_unknown_key_refuses(self) -> None:
        def extra(collection: dict[str, Any]) -> None:
            collection["member"]["model_display_name"] = "Gemini 4 Neon (Low)"

        self.assertEqual(
            self.refusal(self.stage("alpha", record=extra)),
            "Antigravity collection: member carries unknown key 'model_display_name'",
        )

    def test_a_missing_key_refuses(self) -> None:
        def missing(collection: dict[str, Any]) -> None:
            del collection["agy_version"]

        self.assertEqual(
            self.refusal(self.stage("alpha", record=missing)),
            "Antigravity collection: collection is missing key 'agy_version'",
        )

    def test_a_missing_file_refuses(self) -> None:
        path = self.stage("alpha")
        relative = f"brain/{E11}/.system_generated/subagents/{ALPHA}.json"
        (path.parent / "retained" / relative).unlink()
        self.assertEqual(
            self.refusal(path), f"Antigravity collection: missing file {relative}"
        )

    def test_a_retained_file_linked_outside_the_retained_root_refuses(self) -> None:
        # The same bytes, so only the location can refuse it.
        path = self.stage("alpha")
        relative = f"brain/{E11}/.system_generated/swarm/swarm.json"
        retained = path.parent / "retained" / relative
        outside = path.parent / "swarm.json"
        outside.write_bytes(retained.read_bytes())
        retained.unlink()
        retained.symlink_to(outside)
        self.assertEqual(
            self.refusal(path),
            f"Antigravity collection: {relative} resolves outside retained_root",
        )

    def test_a_third_summaries_row_refuses(self) -> None:
        def third(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            return [*rows, {**rows[0], "conversation_id": BETA}]

        self.assertEqual(
            self.refusal(self.stage("alpha", edits={"summaries": third})),
            "Antigravity collection: summaries export holds 3 rows; exactly the "
            "member's and the coordinator's are read",
        )

    def test_an_unreadable_executor_metadata_refuses(self) -> None:
        def truncated(stored: dict[str, Any]) -> dict[str, Any]:
            stored["executor_metadata"][0]["data"] = base64.b64encode(b"\xff").decode()
            return stored

        self.assertEqual(
            self.refusal(self.stage("alpha", rows=truncated)),
            "Antigravity collection: executor_metadata is not a readable message: "
            "truncated protobuf varint",
        )


class RegistryBranchTests(unittest.TestCase):
    CALL = {"runtime": "antigravity", "arguments": {"model": "gemini-4-neon-low"}}

    def test_native_runtimes_name_antigravity(self) -> None:
        self.assertEqual(
            native_runtimes(), ("antigravity", "claude", "claude-code", "codex")
        )

    def test_the_registry_row_reads_its_own_family_and_pair_source(self) -> None:
        entry = round_evidence.registered_runtime("antigravity")
        self.assertEqual(
            (entry.runtime_family, entry.pair_source, entry.catalogue_probe),
            ("antigravity", "swarm", "agy models"),
        )

    def test_launch_pair_refuses_a_swarm_call_by_name(self) -> None:
        for reader in (round_evidence.launch_pair, round_evidence.writer_launch_pair):
            with self.subTest(reader=reader.__name__):
                with self.assertRaises(round_evidence.RoundEvidenceError) as caught:
                    reader(self.CALL)
                self.assertEqual(
                    str(caught.exception),
                    "SWARM_PAIR_SOURCE: Antigravity launches through the agy swarm "
                    "launch plan; its pair is the plan member's model, proven by the "
                    "member's collection record, never a launch call's arguments or "
                    "argv; " + next_step(round_evidence.ROUTE_DECLARE),
                )

    def test_a_swarm_call_carries_no_degradation_reason(self) -> None:
        self.assertEqual(round_evidence.launch_degradation_reason(self.CALL), None)

    def test_transported_swarm_calls_need_no_launcher_argv(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            calls = Path(directory) / "calls.json"
            calls.write_text(json.dumps([self.CALL]))
            self.assertEqual(round_evidence.read_calls(calls), [self.CALL])

    def test_a_routing_retry_refuses_a_swarm_call_by_name(self) -> None:
        with self.assertRaises(delegated_routing.RoutingRefusal) as caught:
            delegated_routing.recheck_retry(
                guide=Path("guide.md"),
                cards=["IMPL-1"],
                tier="high",
                profile="default",
                model="gemini-4-neon-high",
                effort="high",
                call=self.CALL,
                contract="",
            )
        self.assertEqual(
            str(caught.exception),
            "ROUTING_RETRY_UNSUPPORTED: Antigravity launches through the agy swarm "
            "launch plan, which has no retry rung",
        )


if __name__ == "__main__":
    unittest.main()
