"""Executable contracts for the fixed deterministic Node evidence producer."""

from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools import node_gate_evidence as node


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NODE_B0_FIXTURE_PATH = (
    "design-prototype/tools/test/d2-fixtures/node-gate-b0-baseline.js"
)
NODE_B0_SEED_PATH = "tests/fixtures/default-optimization-admission-v3/seeds/node.json"
NODE_B0_CONSUMERS = ("impl-verify-node-gate-v3", "start-impl-node-gate-v3")
NODE_B0_ACTION_PLANS = {
    node.CONTROL_ROUTE: "fa08dc51fb7edd18dc7d7602c7be3fb9940de3eab34a743cdc46b6d6d0763690",
    node.CANDIDATE_ROUTE: "73d9b7adc499fd8185685201279cf1e44791446d0bfa1bff4a561e91ef954375",
}


class NodeGateEvidenceTests(unittest.TestCase):
    """IMPL-09: only two serial consumers may carry the sealed fixed pair."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="node-gate-evidence-test-")
        self.root = Path(self.temporary.name) / "repository"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "node-gate@example.invalid")
        self.git("config", "user.name", "Node Gate Evidence")
        (self.root / "design-prototype" / "tools").mkdir(parents=True)
        (self.root / "references").mkdir()
        (self.root / "design-prototype" / "tools" / "package.json").write_text(
            '{"scripts":{"format:check":"true","lint":"true"}}\n',
            encoding="utf-8",
        )
        (self.root / "design-prototype" / "tools" / "local.js").write_text(
            "export const local = true;\n", encoding="utf-8"
        )
        self.seed_path = self.root / "fixtures" / "staged.md"
        self.seed_path.parent.mkdir()
        self.seed_base = b"base staged fixture\n"
        self.seed_staged = b"seeded staged fixture\n"
        self.seed_path.write_bytes(self.seed_base)
        (self.root / "README.md").write_text("base\n", encoding="utf-8")
        (self.root / "references" / "design-prototype-contract.md").write_text(
            "# Contract\n", encoding="utf-8"
        )
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.head = self.git("rev-parse", "HEAD").stdout.strip()
        self.stage_seed()
        self.action_calls: list[tuple[str, ...]] = []
        self.node_version = "v22.18.0"
        self.original_run = node._run

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def git(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *arguments],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=True,
        )

    def request(
        self,
        *,
        writer_state: str = "complete",
        verdict_owner: str = "verifier-01",
    ) -> dict[str, object]:
        return {
            "schema": node.REQUEST_SCHEMA,
            "cycle_id": "cycle-01",
            "batch_id": "batch-01",
            "producer_id": "producer-01",
            "run_id": "run-01",
            "task_class": "gates",
            "producer_authority": "evidence-only",
            "producer_route": node.CANDIDATE_ROUTE,
            "execution_owner": "producer-01",
            "verdict_owner": verdict_owner,
            "writer_terminal_evidence": [
                {
                    "owner": "writer-01",
                    "terminal_state": writer_state,
                    "final_head": self.head,
                    "joined_at": "2020-01-01T00:00:00Z",
                    "workspace_closeout": "clean",
                }
            ],
            "verified_base": self.head,
            "eligible_consumers": ["consumer-a", "consumer-b"],
            "staged_seed": self.seed_descriptor(),
        }

    def stage_seed(self, value: bytes | None = None) -> None:
        self.seed_path.write_bytes(self.seed_staged if value is None else value)
        self.git("add", str(self.seed_path.relative_to(self.root)))

    def seed_descriptor(self) -> dict[str, object]:
        head_tree = self.git("rev-parse", "HEAD^{tree}").stdout.strip()
        index_tree = self.git("write-tree").stdout.strip()
        return {
            "schema": node.STAGED_SEED_SCHEMA,
            "seed_sha256": "1" * 64,
            "head_tree": head_tree,
            "index_tree": index_tree,
            "entries": [
                {
                    "path": self.seed_path.relative_to(self.root).as_posix(),
                    "expected_base_sha256": hashlib.sha256(self.seed_base).hexdigest(),
                    "staged_sha256": hashlib.sha256(self.seed_staged).hexdigest(),
                    "worktree_sha256": hashlib.sha256(self.seed_staged).hexdigest(),
                }
            ],
        }

    def fake_run(
        self, argv: tuple[str, ...] | list[str], cwd: Path
    ) -> subprocess.CompletedProcess[bytes]:
        command = tuple(argv)
        if command[0] == "git":
            return self.original_run(command, cwd)
        if command == ("node", "--version"):
            return subprocess.CompletedProcess(
                command, 0, self.node_version.encode(), b""
            )
        if command == ("npm", "--version"):
            return subprocess.CompletedProcess(command, 0, b"10.9.3\n", b"")
        if command in (node.FIXED_ACTIONS[0][1], node.FIXED_ACTIONS[1][1]):
            self.action_calls.append(command)
            return subprocess.CompletedProcess(
                command, 0, f"{command[-1]} ok\n".encode(), b""
            )
        self.fail(f"unexpected child argv: {command!r}")

    def batch(self) -> Path:
        created = node.create_batch("batch-01")
        path = created["batch_dir"]
        self.assertIsInstance(path, str)
        return Path(path)

    def produced(self, batch: Path) -> dict[str, object]:
        with (
            patch.object(node, "_run", side_effect=self.fake_run),
            patch.object(
                node, "_resolved_executable", side_effect=lambda name: f"/closed/{name}"
            ),
        ):
            return node.produce(self.root, batch, self.request())

    def consumed(
        self,
        batch: Path,
        consumer: str,
        request: dict[str, object] | None = None,
    ) -> dict[str, object]:
        with (
            patch.object(node, "_run", side_effect=self.fake_run),
            patch.object(
                node, "_resolved_executable", side_effect=lambda name: f"/closed/{name}"
            ),
        ):
            return node.consume(self.root, batch, consumer, request or self.request())

    def test_two_declared_serial_consumers_reuse_one_complete_pair_then_cleanup(
        self,
    ) -> None:
        batch = self.batch()
        produced = self.produced(batch)

        self.assertEqual(produced["decision"], "produced")
        self.assertEqual(
            self.action_calls, [node.FIXED_ACTIONS[0][1], node.FIXED_ACTIONS[1][1]]
        )
        envelope = json.loads((batch / node.ENVELOPE_NAME).read_text(encoding="utf-8"))
        binding = envelope["binding"]
        assert isinstance(binding, dict)
        self.assertNotEqual(binding["head_tree"], binding["index_tree"])
        self.assertEqual(
            binding["staged_paths"], [self.seed_path.relative_to(self.root).as_posix()]
        )
        staged_seed = binding["staged_seed"]
        assert isinstance(staged_seed, dict)
        entries = staged_seed["entries"]
        assert isinstance(entries, list)
        self.assertEqual(entries[0]["worktree_sha256"], entries[0]["staged_sha256"])
        self.assertEqual(stat.S_IMODE(batch.stat().st_mode), 0o700)
        for name in (node.SENTINEL_NAME, node.ENVELOPE_NAME):
            self.assertEqual(stat.S_IMODE((batch / name).stat().st_mode), 0o600)

        first = self.consumed(batch, "consumer-a")
        second = self.consumed(batch, "consumer-b")
        self.assertEqual(first["decision"], "reuse")
        self.assertEqual(second["decision"], "reuse")
        self.assertEqual(len(self.action_calls), 2)
        self.assertEqual(first["reused_actions"], list(node.ACTION_IDS))
        self.assertEqual(first["claim_index"], 0)
        self.assertEqual(second["claim_index"], 1)
        for consumer in ("consumer-a", "consumer-b"):
            claim = batch / f"{node.CLAIM_PREFIX}{consumer}{node.CLAIM_SUFFIX}"
            self.assertEqual(stat.S_IMODE(claim.stat().st_mode), 0o600)

        with patch.object(node, "_run", side_effect=self.fake_run):
            result = node.cleanup(self.root, batch)
        self.assertEqual(result["decision"], "deleted")
        self.assertFalse(batch.exists())

    def test_consumers_are_claimed_once_and_only_in_the_sealed_order(self) -> None:
        batch = self.batch()
        self.produced(batch)

        early = self.consumed(batch, "consumer-b")
        self.assertEqual(early["decision"], "rerun")
        first = self.consumed(batch, "consumer-a")
        self.assertEqual(first["decision"], "reuse")
        with (
            patch.object(node, "_run", side_effect=self.fake_run),
            self.assertRaisesRegex(node.NodeGateRefused, "partially consumed"),
        ):
            node.cleanup(self.root, batch)
        duplicate = self.consumed(batch, "consumer-a")
        self.assertEqual(duplicate["decision"], "rerun")
        second = self.consumed(batch, "consumer-b")
        self.assertEqual(second["decision"], "reuse")
        self.assertEqual(len(self.action_calls), 6)

    def test_invalid_or_foreign_consumer_reruns_the_whole_fixed_pair(self) -> None:
        batch = self.batch()
        self.produced(batch)

        result = self.consumed(batch, "consumer-c")
        self.assertEqual(result["decision"], "rerun")
        self.assertEqual(len(result["rerun_actions"]), 2)
        self.assertEqual(len(self.action_calls), 4)

    def test_second_producer_cannot_launch_a_second_pair(self) -> None:
        batch = self.batch()
        self.produced(batch)

        with (
            patch.object(node, "_run", side_effect=self.fake_run),
            patch.object(
                node, "_resolved_executable", side_effect=lambda name: f"/closed/{name}"
            ),
            self.assertRaisesRegex(node.NodeGateRefused, "must be empty"),
        ):
            node.produce(self.root, batch, self.request())
        self.assertEqual(len(self.action_calls), 2)

    def test_o_excl_sentinel_collision_cannot_launch_the_fixed_pair(self) -> None:
        batch = self.batch()
        original_write = node._atomic_write_new

        def collide(path: Path, payload: bytes) -> None:
            original_write(path, payload)
            raise FileExistsError(path)

        with (
            patch.object(node, "_run", side_effect=self.fake_run),
            patch.object(
                node, "_resolved_executable", side_effect=lambda name: f"/closed/{name}"
            ),
            patch.object(node, "_atomic_write_new", side_effect=collide),
            self.assertRaisesRegex(node.NodeGateRefused, "producer sentinel"),
        ):
            node.produce(self.root, batch, self.request())
        self.assertEqual(self.action_calls, [])
        with patch.object(node, "_run", side_effect=self.fake_run):
            node.cleanup(self.root, batch)

    def test_writer_terminality_is_checked_before_the_claim_or_fixed_actions(
        self,
    ) -> None:
        batch = self.batch()
        invalid = self.request(writer_state="running")
        with (
            patch.object(node, "_run", side_effect=self.fake_run),
            patch.object(
                node, "_resolved_executable", side_effect=lambda name: f"/closed/{name}"
            ),
            self.assertRaisesRegex(node.NodeGateRefused, "terminal writer"),
        ):
            node.produce(self.root, batch, invalid)
        self.assertEqual(self.action_calls, [])
        self.assertEqual(list(batch.iterdir()), [])

    def test_changed_subject_runtime_log_or_sentinel_forces_ordinary_actions(
        self,
    ) -> None:
        cases = ("subject", "tree", "runtime", "owner", "writer", "log", "sentinel")
        for case in cases:
            with self.subTest(case=case):
                self.action_calls.clear()
                self.node_version = "v22.18.0"
                batch = self.batch()
                self.produced(batch)
                if case == "subject":
                    (self.root / "design-prototype" / "tools" / "local.js").write_text(
                        "export const local = false;\n", encoding="utf-8"
                    )
                elif case == "tree":
                    (self.root / "README.md").write_text("changed\n", encoding="utf-8")
                    self.git("add", "README.md")
                elif case == "runtime":
                    self.node_version = "v22.19.0"
                elif case == "log":
                    envelope = batch / node.ENVELOPE_NAME
                    envelope_value = json.loads(envelope.read_text(encoding="utf-8"))
                    record = envelope_value["actions"][0]
                    changed = b"format:check NO\n"
                    record["stdout_b64"] = base64.b64encode(changed).decode("ascii")
                    record["stdout_sha256"] = hashlib.sha256(changed).hexdigest()
                    envelope.write_bytes(
                        node.canonical_json_bytes(envelope_value) + b"\n"
                    )
                elif case in {"owner", "writer"}:
                    pass
                else:
                    sentinel = batch / node.SENTINEL_NAME
                    sentinel.write_bytes(
                        sentinel.read_bytes().replace(b"complete", b"running", 1)
                    )
                request = (
                    self.request(verdict_owner="verifier-02")
                    if case == "owner"
                    else self.request(writer_state="running")
                    if case == "writer"
                    else None
                )
                result = self.consumed(batch, "consumer-a", request)
                self.assertEqual(result["decision"], "rerun")
                self.assertEqual(len(self.action_calls), 4)
                if case == "subject":
                    self.git("checkout", "--", "design-prototype/tools/local.js")
                if case == "tree":
                    self.git("reset", "--hard", "HEAD")
                    self.stage_seed()
                if case in {"log", "sentinel"}:
                    with (
                        patch.object(node, "_run", side_effect=self.fake_run),
                        self.assertRaises(node.NodeGateRefused),
                    ):
                        node.cleanup(self.root, batch)
                else:
                    with patch.object(node, "_run", side_effect=self.fake_run):
                        node.cleanup(self.root, batch)

    def test_in_repository_or_wrong_mode_batches_refuse_before_execution(self) -> None:
        inside = self.root / f"{node.TEMP_PREFIX}inside"
        inside.mkdir(mode=0o700)
        with (
            patch.object(node, "_run", side_effect=self.fake_run),
            self.assertRaisesRegex(node.NodeGateRefused, "outside the repository"),
        ):
            node.produce(self.root, inside, self.request())
        self.assertEqual(self.action_calls, [])

        batch = self.batch()
        batch.chmod(0o755)
        with (
            patch.object(node, "_run", side_effect=self.fake_run),
            self.assertRaisesRegex(node.NodeGateRefused, "mode 0700"),
        ):
            node.produce(self.root, batch, self.request())
        self.assertEqual(self.action_calls, [])

    @staticmethod
    def action(identifier: str, text: bytes) -> dict[str, object]:
        argv = dict(node.FIXED_ACTIONS)[identifier]
        stderr = b""
        return {
            "id": identifier,
            "argv": list(argv),
            "argv_sha256": node.sha256_json(list(argv)),
            "stdout_b64": base64.b64encode(text).decode("ascii"),
            "stdout_sha256": hashlib.sha256(text).hexdigest(),
            "stderr_b64": base64.b64encode(stderr).decode("ascii"),
            "stderr_sha256": hashlib.sha256(stderr).hexdigest(),
            "exit_code": 0,
            "started_monotonic_ns": 10,
            "ended_monotonic_ns": 11,
        }

    def shadow_binding(self) -> dict[str, object]:
        return {
            "cycle_id": "cycle-01",
            "batch_id": "batch-01",
            "producer_id": "producer-01",
            "run_id": "run-01",
            "task_class": "gates",
            "producer_authority": "evidence-only",
            "producer_route": node.CANDIDATE_ROUTE,
            "execution_owner": "producer-01",
            "verdict_owner": "verifier-01",
            "writer_terminal_evidence": [
                {
                    "owner": "writer-01",
                    "terminal_state": "complete",
                    "final_head": "a" * 40,
                    "joined_at": "2020-01-01T00:00:00Z",
                    "workspace_closeout": "clean",
                }
            ],
            "canonical_cwd": "/tmp/checkout",
            "worktree_git_dir": "/tmp/checkout/.git",
            "head": "a" * 40,
            "head_tree": "b" * 40,
            "index_tree": "d" * 40,
            "staged_seed": {
                "schema": node.STAGED_SEED_SCHEMA,
                "seed_sha256": "1" * 64,
                "head_tree": "b" * 40,
                "index_tree": "d" * 40,
                "entries": [
                    {
                        "path": "fixtures/staged.md",
                        "expected_base_sha256": "c" * 64,
                        "staged_sha256": "d" * 64,
                        "worktree_sha256": "d" * 64,
                    }
                ],
            },
            "staged_paths": ["fixtures/staged.md"],
            "tracked_worktree_diff": [],
            "untracked_paths": [],
            "report_stage": "before-report-staging",
            "verified_base": "a" * 40,
            "subject_paths": ["design-prototype/tools/local.js"],
            "subject_digests": {"design-prototype/tools/local.js": "e" * 64},
            "committed_subject_diff": [],
            "tracked_subject_diff": [],
            "staged_subject_paths": [],
            "untracked_subject_paths": [],
            "subject_comparison_statuses": [0, 0, 0, 0],
            "node_version": "v22.18.0",
            "npm_version": "10.9.3",
            "platform": "test-platform",
            "runtime_identity": {"implementation": "CPython", "version": "3.12.0"},
            "tool_versions": {
                "git": "git version test",
                "node": "v22.18.0",
                "npm": "10.9.3",
            },
            "environment_selectors": {
                "platform": "test-platform",
                "node_executable": "/closed/node",
                "npm_executable": "/closed/npm",
                "python_executable": "/closed/python",
            },
            "tool_path": node.TOOL_PATH,
            "tool_sha256": "f" * 64,
        }

    @staticmethod
    def shadow_seed_entries() -> list[dict[str, str]]:
        return [
            {
                "path": "fixtures/staged.md",
                "expected_base_sha256": "c" * 64,
                "staged_sha256": "d" * 64,
            }
        ]

    def test_closed_shadow_shape_derives_exactly_four_control_and_two_candidate_actions(
        self,
    ) -> None:
        binding = self.shadow_binding()
        consumers = ["consumer-a", "consumer-b"]
        actions = [
            self.action("format-check", b"format\n"),
            self.action("lint", b"lint\n"),
        ]
        control = {
            "schema": node.SCHEMA,
            "route": node.CONTROL_ROUTE,
            "binding": binding,
            "consumers": consumers,
            "actions": {
                "producer": {"kind": "none"},
                "consumers": [
                    {"id": consumer, "kind": "executed", "records": actions}
                    for consumer in consumers
                ],
            },
            "external_batch": {"kind": "none"},
        }
        candidate = {
            "schema": node.SCHEMA,
            "route": node.CANDIDATE_ROUTE,
            "binding": binding,
            "consumers": consumers,
            "actions": {
                "producer": {"kind": "executed", "records": actions},
                "consumers": [
                    {
                        "id": consumer,
                        "kind": "reused",
                        "directly_read": True,
                        "envelope_sha256": "1" * 64,
                        "sentinel_sha256": "2" * 64,
                        "binding_sha256": node.sha256_json(binding),
                        "claim_sha256": str(index + 3) * 64,
                        "claim_index": index,
                    }
                    for index, consumer in enumerate(consumers)
                ],
            },
            "external_batch": {
                "kind": "external",
                "envelope_sha256": "1" * 64,
                "sentinel_sha256": "2" * 64,
                "directory_mode": "0700",
                "file_mode": "0600",
                "claim_before_actions": True,
                "outside_repository": True,
                "complete": True,
            },
        }
        control_result = node.extract_shadow_evidence(
            control,
            route=node.CONTROL_ROUTE,
            head="a" * 40,
            head_tree="b" * 40,
            index_tree="d" * 40,
            seed_sha256="1" * 64,
            seed_entries=self.shadow_seed_entries(),
        )
        candidate_result = node.extract_shadow_evidence(
            candidate,
            route=node.CANDIDATE_ROUTE,
            head="a" * 40,
            head_tree="b" * 40,
            index_tree="d" * 40,
            seed_sha256="1" * 64,
            seed_entries=self.shadow_seed_entries(),
        )
        self.assertEqual(control_result["node_actions"], 4)
        self.assertEqual(candidate_result["node_actions"], 2)
        self.assertEqual(
            control_result["binding_sha256"], candidate_result["binding_sha256"]
        )
        self.assertEqual(
            control_result["output_sha256"], candidate_result["output_sha256"]
        )

    def test_shadow_shape_rejects_mutated_action_route_consumer_or_output(
        self,
    ) -> None:
        binding = self.shadow_binding()
        actions = [
            self.action("format-check", b"format\n"),
            self.action("lint", b"lint\n"),
        ]
        base = {
            "schema": node.SCHEMA,
            "route": node.CONTROL_ROUTE,
            "binding": binding,
            "consumers": ["consumer-a", "consumer-b"],
            "actions": {
                "producer": {"kind": "none"},
                "consumers": [
                    {"id": "consumer-a", "kind": "executed", "records": actions},
                    {"id": "consumer-b", "kind": "executed", "records": actions},
                ],
            },
            "external_batch": {"kind": "none"},
        }
        cases = {
            "one": lambda value: value.update(consumers=["consumer-a"]),
            "three": lambda value: value.update(
                consumers=["consumer-a", "consumer-b", "consumer-c"]
            ),
            "output": lambda value: value["actions"]["consumers"][1]["records"][
                0
            ].update(
                stdout_b64=base64.b64encode(b"different\n").decode("ascii"),
                stdout_sha256=hashlib.sha256(b"different\n").hexdigest(),
            ),
            "action": lambda value: value["actions"]["consumers"][0]["records"][
                0
            ].update(argv=["npm", "run", "anything"]),
            "route": lambda value: value.update(route=node.CANDIDATE_ROUTE),
            "consumer": lambda value: value.update(
                consumers=["consumer-a", "consumer-z"]
            ),
        }
        for name, mutate in cases.items():
            with self.subTest(name=name):
                value = json.loads(json.dumps(base))
                mutate(value)
                with self.assertRaises(node.NodeGateRefused):
                    node.extract_shadow_evidence(
                        value,
                        route=node.CONTROL_ROUTE,
                        head="a" * 40,
                        head_tree="b" * 40,
                        index_tree="d" * 40,
                        seed_sha256="1" * 64,
                        seed_entries=self.shadow_seed_entries(),
                    )

    def test_seed_descriptor_refuses_absent_mismatched_extra_or_worktree_bytes(
        self,
    ) -> None:
        cases = ("absent", "mismatched", "extra", "worktree")
        for case in cases:
            with self.subTest(case=case):
                self.action_calls.clear()
                batch = self.batch()
                if case == "absent":
                    self.git(
                        "reset", "HEAD", str(self.seed_path.relative_to(self.root))
                    )
                elif case == "mismatched":
                    self.stage_seed(b"unexpected staged bytes\n")
                elif case == "extra":
                    (self.root / "README.md").write_text("extra\n", encoding="utf-8")
                    self.git("add", "README.md")
                else:
                    self.seed_path.write_bytes(b"worktree differs from staged\n")
                with (
                    patch.object(node, "_run", side_effect=self.fake_run),
                    patch.object(
                        node,
                        "_resolved_executable",
                        side_effect=lambda name: f"/closed/{name}",
                    ),
                    self.assertRaises(node.NodeGateRefused),
                ):
                    node.produce(self.root, batch, self.request())
                self.assertEqual(self.action_calls, [])
                self.git("reset", "--hard", "HEAD")
                self.stage_seed()

    def test_changed_binding_between_initial_collect_and_claim_reruns(self) -> None:
        batch = self.batch()
        self.produced(batch)
        original_recheck = node._recheck_binding
        mutated = False

        def mutate_before_claim(root: Path, request: object, binding: object) -> None:
            nonlocal mutated
            if not mutated:
                mutated = True
                (self.root / "design-prototype" / "tools" / "local.js").write_text(
                    "export const local = false;\n", encoding="utf-8"
                )
            assert isinstance(request, dict)
            assert isinstance(binding, dict)
            original_recheck(root, request, binding)

        with patch.object(node, "_recheck_binding", side_effect=mutate_before_claim):
            result = self.consumed(batch, "consumer-a")
        self.assertEqual(result["decision"], "rerun")
        self.assertFalse(
            (batch / f"{node.CLAIM_PREFIX}consumer-a{node.CLAIM_SUFFIX}").exists()
        )
        self.assertEqual(len(self.action_calls), 4)
        self.git("checkout", "--", "design-prototype/tools/local.js")

    def test_changed_binding_after_producer_before_reuse_reruns(self) -> None:
        batch = self.batch()
        self.produced(batch)
        (self.root / "design-prototype" / "tools" / "local.js").write_text(
            "export const local = false;\n", encoding="utf-8"
        )
        result = self.consumed(batch, "consumer-a")
        self.assertEqual(result["decision"], "rerun")
        self.assertEqual(len(self.action_calls), 4)
        self.git("checkout", "--", "design-prototype/tools/local.js")

    def test_producer_binding_change_before_second_action_discards_candidate(
        self,
    ) -> None:
        batch = self.batch()

        def mutate_after_first(
            argv: tuple[str, ...] | list[str], cwd: Path
        ) -> subprocess.CompletedProcess[bytes]:
            completed = self.fake_run(argv, cwd)
            if tuple(argv) == node.FIXED_ACTIONS[0][1]:
                (self.root / "design-prototype" / "tools" / "local.js").write_text(
                    "export const local = false;\n", encoding="utf-8"
                )
            return completed

        with (
            patch.object(node, "_run", side_effect=mutate_after_first),
            patch.object(
                node, "_resolved_executable", side_effect=lambda name: f"/closed/{name}"
            ),
        ):
            result = node.produce(self.root, batch, self.request())
        self.assertEqual(result["decision"], "rerun")
        self.assertEqual(len(result["rerun_actions"]), 2)
        self.assertFalse((batch / node.SENTINEL_NAME).exists())
        self.assertFalse((batch / node.ENVELOPE_NAME).exists())
        self.assertEqual(len(self.action_calls), 3)
        self.git("checkout", "--", "design-prototype/tools/local.js")

    def test_producer_binding_change_after_pair_before_complete_discards_candidate(
        self,
    ) -> None:
        batch = self.batch()
        original_write = node._atomic_write_new

        def write_envelope_then_mutate(path: Path, payload: bytes) -> None:
            original_write(path, payload)
            if path.name == node.ENVELOPE_NAME:
                (self.root / "design-prototype" / "tools" / "local.js").write_text(
                    "export const local = false;\n", encoding="utf-8"
                )

        with patch.object(
            node, "_atomic_write_new", side_effect=write_envelope_then_mutate
        ):
            result = self.produced(batch)
        self.assertEqual(result["decision"], "rerun")
        self.assertFalse((batch / node.SENTINEL_NAME).exists())
        self.assertFalse((batch / node.ENVELOPE_NAME).exists())
        self.assertEqual(len(self.action_calls), 4)
        self.git("checkout", "--", "design-prototype/tools/local.js")


class NodeB0FixtureTests(unittest.TestCase):
    """The prospective Node seed reaches the real fixed local gate pair."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="node-b0-fixture-test-")
        self.root = Path(self.temporary.name) / "repository"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "node-b0@example.invalid")
        self.git("config", "user.name", "Node B0 Fixture")

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def git(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *arguments],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=True,
        )

    def test_canonical_seed_binds_real_gate_input_and_two_named_consumers(
        self,
    ) -> None:
        seed_raw = (PROJECT_ROOT / NODE_B0_SEED_PATH).read_bytes()
        seed_value = json.loads(seed_raw)
        self.assertEqual(seed_raw, node.canonical_json_bytes(seed_value))
        self.assertIsInstance(seed_value, dict)
        assert isinstance(seed_value, dict)
        self.assertEqual(seed_value.get("schema"), "optimization-shadow-seed-v3")
        entries = seed_value.get("entries")
        self.assertIsInstance(entries, list)
        assert isinstance(entries, list)
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertIsInstance(entry, dict)
        assert isinstance(entry, dict)
        self.assertEqual(
            set(entry),
            {
                "action",
                "expected_base_sha256",
                "path",
                "staged_b64",
                "staged_sha256",
            },
        )
        self.assertEqual(entry["action"], "replace")
        self.assertEqual(entry["path"], NODE_B0_FIXTURE_PATH)
        expected_base = entry["expected_base_sha256"]
        staged_b64 = entry["staged_b64"]
        staged_sha256 = entry["staged_sha256"]
        self.assertIsInstance(expected_base, str)
        self.assertIsInstance(staged_b64, str)
        self.assertIsInstance(staged_sha256, str)
        assert isinstance(expected_base, str)
        assert isinstance(staged_b64, str)
        assert isinstance(staged_sha256, str)
        staged = base64.b64decode(staged_b64, validate=True)
        self.assertEqual(base64.b64encode(staged).decode("ascii"), staged_b64)
        self.assertEqual(hashlib.sha256(staged).hexdigest(), staged_sha256)

        source_fixture = PROJECT_ROOT / NODE_B0_FIXTURE_PATH
        baseline = source_fixture.read_bytes()
        self.assertEqual(hashlib.sha256(baseline).hexdigest(), expected_base)
        self.assertNotEqual(baseline, staged)

        shutil.copytree(
            PROJECT_ROOT / "design-prototype",
            self.root / "design-prototype",
            ignore=shutil.ignore_patterns("node_modules"),
        )
        (self.root / ".gitignore").write_text(
            "design-prototype/tools/node_modules\n", encoding="utf-8"
        )
        os.symlink(
            PROJECT_ROOT / "design-prototype" / "tools" / "node_modules",
            self.root / "design-prototype" / "tools" / "node_modules",
        )
        self.git("add", ".")
        self.git("commit", "-qm", "Node B0 baseline")
        head = self.git("rev-parse", "HEAD").stdout.strip()
        head_tree = self.git("rev-parse", "HEAD^{tree}").stdout.strip()

        fixture = self.root / NODE_B0_FIXTURE_PATH
        self.assertEqual(fixture.read_bytes(), baseline)
        fixture.write_bytes(staged)
        self.git("add", "--", NODE_B0_FIXTURE_PATH)
        index_tree = self.git("write-tree").stdout.strip()
        descriptor = {
            "schema": node.STAGED_SEED_SCHEMA,
            "seed_sha256": hashlib.sha256(seed_raw).hexdigest(),
            "head_tree": head_tree,
            "index_tree": index_tree,
            "entries": [
                {
                    "path": NODE_B0_FIXTURE_PATH,
                    "expected_base_sha256": expected_base,
                    "staged_sha256": staged_sha256,
                    "worktree_sha256": staged_sha256,
                }
            ],
        }

        self.assertEqual(tuple(NODE_B0_CONSUMERS), tuple(sorted(NODE_B0_CONSUMERS)))
        for route, expected_hash in NODE_B0_ACTION_PLANS.items():
            with self.subTest(route=route):
                self.assertEqual(
                    node.action_plan_sha256(route, list(NODE_B0_CONSUMERS)),
                    expected_hash,
                )

        request = {
            "schema": node.REQUEST_SCHEMA,
            "cycle_id": "node-b0-cycle",
            "batch_id": "node-b0-batch",
            "producer_id": "node-b0-producer",
            "run_id": "node-b0-run",
            "task_class": "gates",
            "producer_authority": "evidence-only",
            "producer_route": node.CANDIDATE_ROUTE,
            "execution_owner": "node-b0-producer",
            "verdict_owner": "node-b0-verifier",
            "writer_terminal_evidence": [
                {
                    "owner": "node-b0-writer",
                    "terminal_state": "complete",
                    "final_head": head,
                    "joined_at": "2020-01-01T00:00:00Z",
                    "workspace_closeout": "clean",
                }
            ],
            "verified_base": head,
            "eligible_consumers": list(NODE_B0_CONSUMERS),
            "staged_seed": descriptor,
        }
        batch_value = node.create_batch("node-b0-batch")
        batch_dir = Path(batch_value["batch_dir"])
        try:
            produced = node.produce(self.root, batch_dir, request)
            self.assertEqual(produced["decision"], "produced")
            self.assertEqual(
                [record["argv"] for record in produced["actions"]],
                [list(argv) for _, argv in node.FIXED_ACTIONS],
            )
            envelope = json.loads((batch_dir / node.ENVELOPE_NAME).read_bytes())
            binding = envelope["binding"]
            self.assertIsInstance(binding, dict)
            assert isinstance(binding, dict)
            self.assertEqual(binding["staged_seed"], descriptor)
            self.assertEqual(binding["staged_paths"], [NODE_B0_FIXTURE_PATH])
            self.assertIn(NODE_B0_FIXTURE_PATH, binding["subject_paths"])
            self.assertEqual(binding["staged_subject_paths"], [NODE_B0_FIXTURE_PATH])

            for consumer in NODE_B0_CONSUMERS:
                reused = node.consume(self.root, batch_dir, consumer, request)
                self.assertEqual(reused["decision"], "reuse")
        finally:
            if (
                batch_dir.exists()
                and (batch_dir / node.SENTINEL_NAME).exists()
                and (batch_dir / node.ENVELOPE_NAME).exists()
            ):
                node.cleanup(self.root, batch_dir)


if __name__ == "__main__":
    unittest.main()
