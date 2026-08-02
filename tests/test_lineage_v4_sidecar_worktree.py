"""Behavioural sidecar controls for batching, cutover recovery and lifecycle.

The storage unit tests cover individual refusals.  These controls deliberately
run against real temporary Git roots and the public CLI parser so a regression
cannot hide behind an in-process helper or a hand-built marker.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from lineage import model, settlement
from lineage.cli import main as cli_main
from lineage.cli import parser as cli_parser
from lineage.cli import SUBCOMMAND_HANDLERS
from lineage.git_head import current_git_ref_set
from lineage.linter import lint
from lineage.model import (
    append_verification_batch,
    graph_heads,
    init_ledger,
    initialization_transaction_path,
    load_graph,
    seal_event,
    verification_batch_transaction_path,
)
from lineage.schema import LedgerError
from lineage.storage import (
    CUTOVER_MARKER,
    LEGACY_EVENTS_DIRECTORY,
    SidecarError,
    event_bytes,
    load_event_records,
    legacy_cutover_marker_value,
    load_events,
    migrate_legacy,
    publish_events,
    push_namespace,
    sidecar_status,
    transaction_refs,
    write_cutover_marker,
)
from tests.sidecar_refusal_inventory import (
    PUBLIC_BOUNDARY_CONTRACTS,
    SIDECAR_REFUSAL_ROUTES,
    audit_sidecar_refusal_inventory,
    mutated_routes_without,
    producer_sources,
)


def run_cli(*argv: str) -> tuple[int, dict[str, Any]]:
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        code = cli_main(list(argv))
    return code, json.loads(captured.getvalue())


@unittest.skipUnless(shutil.which("git"), "sidecar worktree tests need local Git")
class LineageV4SidecarWorktreeTests(unittest.TestCase):
    project_id = "project-sidecar-worktree"
    project_key = "example/sidecar-worktree"
    repo_id = "repo-sidecar-worktree"
    repo_key = "github.com/example/sidecar-worktree"

    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(
            prefix="lineage-sidecar-worktree-"
        )
        self.addCleanup(self._temporary.cleanup)

    def git(self, root: Path, *args: str) -> str:
        completed = subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return completed.stdout.strip()

    def initialise_git(self, name: str) -> Path:
        root = Path(self._temporary.name) / name
        root.mkdir()
        self.git(root, "init", "-q")
        self.git(root, "config", "user.name", "sidecar-worktree")
        self.git(root, "config", "user.email", "sidecar-worktree@example.invalid")
        (root / "README.md").write_text("# sidecar worktree\n", encoding="utf-8")
        self.git(root, "add", "README.md")
        self.git(root, "commit", "-qm", "seed")
        return root

    @classmethod
    def refs(cls) -> list[dict[str, str]]:
        return [
            {
                "repo_id": cls.repo_id,
                "component": "toolkit",
                "head": "git:" + "1" * 40,
                "tree": "git-tree:" + "2" * 40,
                "content_digest": "sha256:" + "3" * 64,
            }
        ]

    def legacy_root(
        self, name: str, *, total_events: int = 2
    ) -> tuple[Path, list[dict[str, str]]]:
        """Create a valid old-format graph, then turn its directory into Git."""

        root = Path(self._temporary.name) / name
        root.mkdir()
        refs = self.refs()
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        graph = load_graph(root)
        parent = graph.heads[0]
        event_directory = root / LEGACY_EVENTS_DIRECTORY
        # ``init_ledger`` has already created the two-event genesis pair.
        # Include the upper bound so the caller's ``total_events`` is the
        # actual replay size, not an off-by-one label for it.
        for number in range(3, total_events + 1):
            event = seal_event(
                {
                    "event_id": f"evt-sidecar-batch-{number:04d}",
                    "event_type": "run_recorded",
                    "project": {
                        "project_id": self.project_id,
                        "project_key": self.project_key,
                    },
                    "scope": [{"repo_id": self.repo_id, "component": "toolkit"}],
                    "payload": {
                        "run_id": f"run-sidecar-batch-{number:04d}",
                        "run_type": "review",
                        "ref_set": refs,
                        "input_artifact_ids": [],
                        "status": "completed",
                    },
                },
                [parent],
            )
            event_directory.joinpath(
                event["event_digest"].removeprefix("sha256:") + ".json"
            ).write_bytes(event_bytes(event))
            parent = event["event_id"]
        self.git(root, "init", "-q")
        self.git(root, "config", "user.name", "sidecar-worktree")
        self.git(root, "config", "user.email", "sidecar-worktree@example.invalid")
        (root / "README.md").write_text("# legacy sidecar\n", encoding="utf-8")
        self.git(root, "add", "README.md", ".review-lineage")
        self.git(root, "commit", "-qm", "legacy graph")
        return root, refs

    @staticmethod
    def graph_facts(root: Path) -> tuple[Any, ...]:
        graph = load_graph(root)
        return (
            graph.heads,
            graph.topological_order,
            graph.current_refs,
            {event_id: graph.events[event_id] for event_id in graph.topological_order},
        )

    def seal_legacy(self, root: Path) -> Any:
        published = migrate_legacy(root)
        self.assertTrue(write_cutover_marker(root, published))
        return published

    def json_request(self, name: str, value: dict[str, Any]) -> Path:
        """Keep parser inputs outside a checkout whose clean state matters."""

        path = Path(self._temporary.name) / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def finalisation_events(
        self,
        *,
        refs: list[dict[str, str]],
        document_refs: list[dict[str, str]],
        document: bytes,
        suffix: str,
    ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
        project = {"project_id": self.project_id, "project_key": self.project_key}
        scope = [{"repo_id": self.repo_id, "component": "toolkit"}]
        run_id = f"run-sidecar-parser-{suffix}"
        return (
            {
                "event_id": f"evt-sidecar-parser-run-{suffix}",
                "event_type": "run_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "run_id": run_id,
                    "run_type": "implementation",
                    "ref_set": refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            },
            {
                "event_id": f"evt-sidecar-parser-artifact-{suffix}",
                "event_type": "artifact_registered",
                "project": project,
                "scope": scope,
                "payload": {
                    "artifact_id": f"art-sidecar-parser-{suffix}",
                    "artifact_type": "implementation_report",
                    "document_ref": (
                        "repo:"
                        + self.repo_key
                        + "@"
                        + document_refs[0]["head"]
                        + ":docs/report.md"
                    ),
                    "content_digest": "sha256:" + hashlib.sha256(document).hexdigest(),
                    "ref_set": refs,
                    "document_ref_set": document_refs,
                    "run_id": run_id,
                    "based_on": [],
                },
            },
            {
                "event_id": f"evt-sidecar-parser-settlement-{suffix}",
                "event_type": "integration_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "operation": "pipeline_settlement",
                    "expected_head_set": refs,
                    "attempt_ids": [],
                    "attempt_source_ref_sets": [],
                    "case_ids": [],
                },
            },
        )

    def install_manual_transaction(
        self, root: Path, records: tuple[Any, ...]
    ) -> tuple[str, str]:
        """Create a deliberately external sidecar transaction in a temp repo.

        Normal writers reject overlap. These inventory controls need the
        adversarial namespace shapes an operator must classify before a repair,
        so they construct immutable objects directly only inside the temporary
        Git root owned by this test.
        """

        import lineage.storage as storage

        metadata, digest = storage._transaction_metadata(records)
        commit = storage._write_transaction_commit(root, records, metadata)
        ref = storage.transaction_ref_name(digest)
        self.git(root, "update-ref", ref, commit)
        return ref, commit

    def test_batch_reader_stays_one_child_for_111_and_1000_event_replays(self) -> None:
        """The cutover proof and graph replay share one batched object child."""

        import lineage.storage as storage

        total_children_by_replay: dict[int, int] = {}
        for total_events in (111, 1000):
            with self.subTest(total_events=total_events):
                root, _refs = self.legacy_root(
                    f"batch-{total_events}", total_events=total_events
                )
                control = self.graph_facts(root)
                control_raw_bytes = [
                    path.read_bytes()
                    for path in sorted((root / LEGACY_EVENTS_DIRECTORY).glob("*.json"))
                ]
                self.assertEqual(total_events, len(control[1]))
                self.assertEqual(
                    control_raw_bytes,
                    [record.raw_bytes for record in load_event_records(root)],
                )
                self.seal_legacy(root)
                storage._CUTOVER_PROOF_CACHE.clear()
                real_popen = subprocess.Popen
                children: list[list[str]] = []

                def count_popen(
                    command: list[str],
                    *args: Any,
                    recorded_children: list[list[str]] = children,
                    popen: Any = real_popen,
                    **kwargs: Any,
                ) -> Any:
                    recorded_children.append(command)
                    return popen(command, *args, **kwargs)

                with patch("lineage.storage.subprocess.Popen", side_effect=count_popen):
                    replay = self.graph_facts(root)
                    lint_result = lint(root)

                self.assertEqual(control, replay)
                self.assertEqual(
                    control_raw_bytes,
                    [record.raw_bytes for record in load_event_records(root)],
                )
                self.assertEqual("complete", lint_result["status"], lint_result)
                batch_children = [
                    command
                    for command in children
                    if command[-2:] == ["cat-file", "--batch"]
                ]
                # ``subprocess.run`` also calls ``Popen`` for fixed-cost
                # repository-plane probes.  What must not grow with event
                # count is the object reader: one persistent batch child
                # serves both the cutover validation and graph replay.
                self.assertEqual(1, len(batch_children), children)
                total_children_by_replay[total_events] = len(children)

        # This measures the whole Git child budget, not only cat-file. A
        # future per-event `show`, `ls-tree`, or another helper process now
        # changes the 1,000-event count and fails the regression directly.
        self.assertEqual(total_children_by_replay[111], total_children_by_replay[1000])
        self.assertGreater(total_children_by_replay[111], 0)

    def test_cutover_cache_revalidates_marker_and_legacy_bytes_after_a_warm_read(
        self,
    ) -> None:
        """Every proof input bypasses neither the process cache nor a reader refusal."""

        import lineage.storage as storage

        for mutation, expected in (
            ("marker", "SIDECAR_CUTOVER_MARKER_INVALID"),
            ("legacy_bytes", "SIDECAR_CUTOVER_LEGACY_MISMATCH"),
        ):
            with self.subTest(mutation=mutation):
                root, _refs = self.legacy_root(f"warm-cache-{mutation}")
                self.seal_legacy(root)
                storage._CUTOVER_PROOF_CACHE.clear()
                baseline = load_events(root)
                self.assertEqual(2, len(baseline))
                self.assertEqual("sidecar", sidecar_status(root).mode)
                self.assertEqual(1, len(storage._CUTOVER_PROOF_CACHE))
                refs_before = tuple(
                    (item.ref, item.object_id) for item in transaction_refs(root)
                )
                if mutation == "marker":
                    # Valid JSON with the wrong schema must select a fresh
                    # cache key and fail validation; whitespace-only rewrites
                    # would not prove that a changed marker was rejected.
                    (root / CUTOVER_MARKER).write_bytes(b"{}\n")
                else:
                    event_path = next((root / LEGACY_EVENTS_DIRECTORY).glob("*.json"))
                    event_path.write_bytes(event_path.read_bytes() + b"\n")
                for reader in (sidecar_status, load_events):
                    with self.assertRaisesRegex(SidecarError, expected):
                        reader(root)
                self.assertEqual(
                    refs_before,
                    tuple(
                        (item.ref, item.object_id) for item in transaction_refs(root)
                    ),
                )

    def test_authoritative_reader_refuses_poisoned_transaction_objects_without_mutation(
        self,
    ) -> None:
        """Malformed, missing, colliding and misnamed objects never become history."""

        import lineage.storage as storage

        def assert_reader_refusal(root: Path, expected: str) -> None:
            refs_before = tuple(
                (item.ref, item.object_id) for item in transaction_refs(root)
            )
            with self.assertRaisesRegex(SidecarError, expected):
                load_events(root)
            self.assertEqual(
                refs_before,
                tuple((item.ref, item.object_id) for item in transaction_refs(root)),
            )

        duplicate_root, _refs = self.legacy_root("reader-poison-duplicate")
        self.seal_legacy(duplicate_root)
        original = load_event_records(duplicate_root)[0]
        alternate_raw = (
            json.dumps(
                original.event,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            + "\n"
        ).encode("utf-8")
        self.assertNotEqual(original.raw_bytes, alternate_raw)
        self.install_manual_transaction(
            duplicate_root,
            (storage.EventRecord(event=original.event, raw_bytes=alternate_raw),),
        )
        assert_reader_refusal(duplicate_root, "SIDECAR_EVENT_BYTE_COLLISION")

        digest_root, _refs = self.legacy_root("reader-poison-ref-digest")
        self.seal_legacy(digest_root)
        record = load_event_records(digest_root)[0]
        metadata, _actual_digest = storage._transaction_metadata((record,))
        commit = storage._write_transaction_commit(digest_root, (record,), metadata)
        wrong_ref = storage.transaction_ref_name("sha256:" + "f" * 64)
        self.git(digest_root, "update-ref", wrong_ref, commit)
        assert_reader_refusal(digest_root, "SIDECAR_TRANSACTION_REF_DIGEST_MISMATCH")

        malformed_root, _refs = self.legacy_root("reader-poison-malformed")
        self.seal_legacy(malformed_root)
        malformed_ref = storage.transaction_ref_name("sha256:" + "e" * 64)
        self.git(malformed_root, "update-ref", malformed_ref, "HEAD")
        assert_reader_refusal(malformed_root, "SIDECAR_TRANSACTION_TREE_INVALID")

        missing_root, _refs = self.legacy_root("reader-poison-missing")
        self.seal_legacy(missing_root)
        missing_event = seal_event(
            {
                "event_id": "evt-sidecar-reader-missing",
                "event_type": "project_registered",
                "project": {
                    "project_id": "project-reader-missing",
                    "project_key": "example/reader-missing",
                },
                "scope": [],
                "payload": {"note": "missing immutable blob"},
            },
            [],
        )
        missing_record = storage.EventRecord(
            event=missing_event, raw_bytes=event_bytes(missing_event)
        )
        missing_metadata, missing_digest = storage._transaction_metadata(
            (missing_record,)
        )
        metadata_blob = storage._hash_object(
            missing_root, storage._metadata_bytes(missing_metadata)
        )
        missing_blob = "0" * 40
        event_name = missing_record.digest.removeprefix("sha256:") + ".json"
        missing_tree = (
            subprocess.run(
                ["git", "-C", str(missing_root), "mktree", "--missing"],
                input=(f"100644 blob {missing_blob}\t{event_name}\n").encode("ascii"),
                check=True,
                capture_output=True,
            )
            .stdout.decode("ascii")
            .strip()
        )
        root_tree = storage._mktree(
            missing_root,
            [
                ("100644", "blob", metadata_blob, "transaction.json"),
                ("040000", "tree", missing_tree, "events"),
            ],
        )
        missing_commit = storage._commit_tree(missing_root, root_tree)
        missing_ref = storage.transaction_ref_name(missing_digest)
        self.git(missing_root, "update-ref", missing_ref, missing_commit)
        assert_reader_refusal(missing_root, "SIDECAR_TRANSACTION_OBJECT_INVALID")

    def test_sealed_legacy_mutations_fail_closed_without_an_append(self) -> None:
        """Every tracked legacy byte remains proof input after the marker lands."""

        for mutation in (
            "delete",
            "add",
            "bytes",
            "rename",
            "stray",
            "symlink_directory",
        ):
            with self.subTest(mutation=mutation):
                root, _refs = self.legacy_root(f"mutation-{mutation}")
                self.seal_legacy(root)
                event_path = next((root / LEGACY_EVENTS_DIRECTORY).glob("*.json"))
                if mutation == "delete":
                    event_path.unlink()
                elif mutation == "add":
                    extra = seal_event(
                        {
                            "event_id": "evt-sidecar-extra",
                            "event_type": "project_registered",
                            "project": {
                                "project_id": "project-extra",
                                "project_key": "example/extra",
                            },
                            "scope": [],
                            "payload": {"note": "unexpected legacy byte"},
                        },
                        [],
                    )
                    event_path.parent.joinpath(
                        extra["event_digest"].removeprefix("sha256:") + ".json"
                    ).write_bytes(event_bytes(extra))
                elif mutation == "bytes":
                    event_path.write_bytes(event_path.read_bytes() + b"\n")
                elif mutation == "rename":
                    event_path.rename(event_path.with_name("renamed.json"))
                elif mutation == "stray":
                    event_path.parent.joinpath("stray.json").write_text(
                        "{}\n", encoding="utf-8"
                    )
                else:
                    outside = Path(self._temporary.name) / "sealed-symlink-target"
                    outside.mkdir()
                    outside.joinpath("stray.json").write_text("{}\n", encoding="utf-8")
                    event_path.parent.joinpath("linked-events").symlink_to(
                        outside, target_is_directory=True
                    )
                refs_before = tuple(
                    (item.ref, item.object_id) for item in transaction_refs(root)
                )
                legacy_before = {
                    path.relative_to(root).as_posix(): path.read_bytes()
                    for path in (root / LEGACY_EVENTS_DIRECTORY).rglob("*.json")
                }
                for reader in (sidecar_status, load_events):
                    with self.assertRaisesRegex(
                        SidecarError, "SIDECAR_CUTOVER_LEGACY_MISMATCH"
                    ):
                        reader(root)
                with self.assertRaisesRegex(
                    SidecarError, "SIDECAR_CUTOVER_LEGACY_MISMATCH"
                ):
                    publish_events(
                        root,
                        [
                            seal_event(
                                {
                                    "event_id": "evt-sidecar-refused-append",
                                    "event_type": "project_registered",
                                    "project": {
                                        "project_id": "project-refused",
                                        "project_key": "example/refused",
                                    },
                                    "scope": [],
                                    "payload": {"note": "must not append"},
                                },
                                [],
                            )
                        ],
                    )
                self.assertEqual(
                    refs_before,
                    tuple(
                        (item.ref, item.object_id) for item in transaction_refs(root)
                    ),
                )
                self.assertEqual(
                    legacy_before,
                    {
                        path.relative_to(root).as_posix(): path.read_bytes()
                        for path in (root / LEGACY_EVENTS_DIRECTORY).rglob("*.json")
                    },
                )

    def test_gc_inventory_is_read_only_for_transactions_and_pending_is_explicit(
        self,
    ) -> None:
        root, _refs = self.legacy_root("gc")
        self.seal_legacy(root)
        pending = root / ".review-lineage" / "pending" / "request.json"
        pending.parent.mkdir(parents=True)
        pending.write_text("{}\n", encoding="utf-8")
        refs_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )

        code, inventory = run_cli("gc", "--root", str(root), "--inventory-only")

        self.assertEqual(0, code)
        self.assertEqual("complete", inventory["status"])
        self.assertTrue(pending.exists())
        transactions = inventory["sidecar_inventory"]["transactions"]
        self.assertEqual(1, len(transactions))
        self.assertFalse(transactions[0]["removable"])
        self.assertIn("removal_refusal", transactions[0])
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

        code, cleaned = run_cli("gc", "--root", str(root))

        self.assertEqual(0, code)
        self.assertEqual(1, cleaned["deleted_files"])
        self.assertFalse(pending.exists())
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

    def test_git_root_bootstrap_journal_recovers_like_an_uninterrupted_control(
        self,
    ) -> None:
        """A writer-created legacy journal remains recoverable after Git exists."""

        fixed_now = "2026-08-01T10:00:00Z"
        refs = self.refs()
        control = Path(self._temporary.name) / "bootstrap-control"
        interrupted = Path(self._temporary.name) / "bootstrap-interrupted"
        control.mkdir()
        interrupted.mkdir()
        with patch("lineage.model.utc_now", return_value=fixed_now):
            init_ledger(
                control,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                initial_ref_set=refs,
            )
        control_records = [
            path.read_bytes()
            for path in sorted((control / LEGACY_EVENTS_DIRECTORY).glob("*.json"))
        ]
        control_facts = self.graph_facts(control)

        real_write = model._write_event_file
        writes = 0

        def fail_after_journal(directory: Path, event: dict[str, Any]) -> Path:
            nonlocal writes
            writes += 1
            if writes == 2:
                raise OSError("injected interruption after journal durability")
            return real_write(directory, event)

        with (
            patch("lineage.model._write_event_file", side_effect=fail_after_journal),
            patch("lineage.model.utc_now", return_value=fixed_now),
            self.assertRaises(OSError),
        ):
            init_ledger(
                interrupted,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                initial_ref_set=refs,
            )
        self.assertTrue(initialization_transaction_path(interrupted).exists())
        with self.assertRaisesRegex(LedgerError, "RECOVERY_REQUIRED"):
            load_graph(interrupted)

        # The interrupted writer was a real legacy writer. Only afterwards
        # does this checkout gain Git identity through an unrelated source
        # commit; recovery must still honor the durable legacy journal.
        self.git(interrupted, "init", "-q")
        self.git(interrupted, "config", "user.name", "sidecar-worktree")
        self.git(
            interrupted, "config", "user.email", "sidecar-worktree@example.invalid"
        )
        interrupted.joinpath("README.md").write_text(
            "# bootstrap after interruption\n", encoding="utf-8"
        )
        self.git(interrupted, "add", "README.md")
        self.git(interrupted, "commit", "-qm", "add normal source after interruption")

        code, recovery = run_cli("recover", "--root", str(interrupted))
        self.assertEqual(0, code)
        self.assertEqual("complete", recovery["status"])
        self.assertTrue(recovery["recovered"])
        recovered = recovery["events"]
        self.assertIsNotNone(recovered)
        recovered_records = [
            record.raw_bytes for record in load_event_records(interrupted)
        ]
        self.assertEqual(control_records, recovered_records)
        self.assertEqual(control_facts, self.graph_facts(interrupted))
        self.assertEqual("complete", lint(interrupted)["status"])
        bytes_before_second_recovery = list(recovered_records)
        code, second_recovery = run_cli("recover", "--root", str(interrupted))
        self.assertEqual(0, code)
        self.assertFalse(second_recovery["recovered"])
        self.assertEqual(
            bytes_before_second_recovery,
            [record.raw_bytes for record in load_event_records(interrupted)],
        )

    def test_pending_verification_journal_blocks_a_fresh_git_sidecar_genesis(
        self,
    ) -> None:
        """A legacy verification recovery claim cannot be skipped by sidecar birth."""

        root = self.initialise_git("verification-journal")
        journal = root / ".review-lineage" / "v4" / ".verification-batch-recovery.json"
        journal.parent.mkdir(parents=True)
        journal.write_text("{}\n", encoding="utf-8")
        refs = self.refs()

        with self.assertRaisesRegex(
            LedgerError, "VERIFICATION_BATCH_RECOVERY_REQUIRED"
        ):
            init_ledger(
                root,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                initial_ref_set=refs,
            )

        self.assertTrue(journal.exists())
        self.assertEqual((), transaction_refs(root))

    def test_production_verification_journal_stays_fatal_on_an_active_sidecar_root(
        self,
    ) -> None:
        """An actual writer-shaped journal cannot disappear behind active sidecar state."""

        # First create bytes through the actual legacy writer and a filesystem
        # refusal rather than a mocked writer. Those bytes then model an
        # adversarial residual journal on an otherwise normal sidecar root.
        from tests.test_lineage_v4_graph_engine import GraphEngineContractsTests

        fixture = GraphEngineContractsTests(methodName="runTest")
        self.addCleanup(fixture.doCleanups)
        harness, report, run, artifact, observations, verification = fixture.make_batch(
            "same-git-root"
        )
        event_directory = harness.root / LEGACY_EVENTS_DIRECTORY
        original_mode = event_directory.stat().st_mode
        os.chmod(event_directory, 0o500)
        try:
            with self.assertRaises(OSError):
                append_verification_batch(
                    harness.root,
                    run_event=run,
                    artifact_event=artifact,
                    observation_events=observations,
                    verification_event=verification,
                    expected_heads=harness.heads,
                    artifact_file=report,
                )
        finally:
            os.chmod(event_directory, original_mode)
        journal = verification_batch_transaction_path(harness.root)
        self.assertTrue(journal.exists())

        journal_bytes = journal.read_bytes()
        root = self.initialise_git("active-sidecar-journal-residue")
        refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        self.assertEqual("sidecar", sidecar_status(root).mode)
        journal = verification_batch_transaction_path(root)
        journal.parent.mkdir(parents=True, exist_ok=True)
        journal.write_bytes(journal_bytes)
        bytes_before = [record.raw_bytes for record in load_event_records(root)]
        refs_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )

        code, refused = run_cli(
            "recover",
            "--root",
            str(root),
            "--artifact-file",
            str(report),
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", refused["status"])
        self.assertIn("VERIFICATION_BATCH_RECOVERY_REQUIRED", refused["reasons"])
        self.assertTrue(journal.exists())
        self.assertEqual(
            bytes_before,
            [record.raw_bytes for record in load_event_records(root)],
        )
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

    def test_public_sidecar_and_finalization_commands_use_the_real_parser(self) -> None:
        """Exercise command schemas, refusals and no-mutation guards end to end."""

        source, _refs = self.legacy_root("parser-transport")
        code, status = run_cli("sidecar-status", "--root", str(source))
        self.assertEqual(0, code)
        self.assertEqual("complete", status["status"])
        self.assertEqual("legacy", status["storage_mode"])
        self.assertEqual([], status["transactions"])

        code, migrated = run_cli(
            "sidecar-migrate", "--root", str(source), "--write-cutover-marker"
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", migrated["status"])
        self.assertTrue(migrated["cutover_marker_written"])
        source_refs = tuple(
            (item.ref, item.object_id) for item in transaction_refs(source)
        )

        code, repeated_migration = run_cli("sidecar-migrate", "--root", str(source))
        self.assertEqual(0, code)
        self.assertEqual("complete", repeated_migration["status"])
        self.assertFalse(repeated_migration["transaction"]["created"])
        self.assertEqual(
            source_refs,
            tuple((item.ref, item.object_id) for item in transaction_refs(source)),
        )

        empty_source = self.initialise_git("parser-empty-migration")
        code, refused_migration = run_cli(
            "sidecar-migrate", "--root", str(empty_source)
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", refused_migration["status"])
        self.assertEqual((), transaction_refs(empty_source))

        remote = Path(self._temporary.name) / "parser-transport.git"
        subprocess.run(
            ["git", "init", "--bare", "-q", str(remote)],
            check=True,
            capture_output=True,
        )
        code, pushed = run_cli(
            "sidecar-push", "--root", str(source), "--remote", str(remote)
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", pushed["status"])
        self.assertEqual(1, len(pushed["transactions"]))
        code, refused_push = run_cli(
            "sidecar-push", "--root", str(source), "--remote", ""
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", refused_push["status"])
        self.assertEqual(
            source_refs,
            tuple((item.ref, item.object_id) for item in transaction_refs(source)),
        )

        target = self.initialise_git("parser-fetch-target")
        code, fetched = run_cli(
            "sidecar-fetch", "--root", str(target), "--remote", str(remote)
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", fetched["status"])
        self.assertEqual(
            source_refs,
            tuple((item["ref"], item["object_id"]) for item in fetched["transactions"]),
        )
        target_refs = tuple(
            (item.ref, item.object_id) for item in transaction_refs(target)
        )
        code, refused_fetch = run_cli(
            "sidecar-fetch", "--root", str(target), "--remote", ""
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", refused_fetch["status"])
        self.assertEqual(
            target_refs,
            tuple((item.ref, item.object_id) for item in transaction_refs(target)),
        )

        root = self.initialise_git("parser-finalization")
        refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        final = b"# Parser-finalized report\n"
        invocation_id = "sidecar-parser-finalization"
        prepare_request = self.json_request(
            "prepare-settlement.json",
            {
                "invocation_id": invocation_id,
                "expected_ref_set": refs,
                "allowed_paths": ["docs/report.md"],
                "document_bindings": [
                    {
                        "path": "docs/report.md",
                        "digest": "sha256:" + hashlib.sha256(final).hexdigest(),
                    }
                ],
            },
        )
        transactions_before_prepare = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )
        code, invalid_prepare = run_cli(
            "prepare-pipeline-settlement",
            "--root",
            str(root),
            "--request",
            str(
                self.json_request(
                    "invalid-prepare.json", {"invocation_id": invocation_id}
                )
            ),
        )
        self.assertEqual(13, code)
        self.assertEqual("invalid", invalid_prepare["status"])
        self.assertEqual(
            transactions_before_prepare,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )
        code, prepared = run_cli(
            "prepare-pipeline-settlement",
            "--root",
            str(root),
            "--request",
            str(prepare_request),
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", prepared["status"])
        self.assertIn("intent", prepared)

        report = root / "docs" / "report.md"
        report.parent.mkdir()
        report.write_bytes(final)
        self.git(root, "add", "docs/report.md")
        self.git(root, "commit", "-qm", "commit parser report")
        document_refs = current_git_ref_set(
            root, repo_id=self.repo_id, component="toolkit"
        )
        run_event, artifact_event, settlement_event = self.finalisation_events(
            refs=refs,
            document_refs=document_refs,
            document=final,
            suffix="artifact",
        )
        finalization_request = self.json_request(
            "finalize-artifact.json",
            {
                "run_event": run_event,
                "artifact_event": artifact_event,
                "settlement_event": settlement_event,
                "invocation_id": invocation_id,
            },
        )
        transactions_before_refusal = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )
        code, stale = run_cli(
            "finalize-pipeline-artifact",
            "--root",
            str(root),
            "--request",
            str(finalization_request),
            "--artifact-file",
            str(report),
            "--expect",
            "GENESIS",
        )
        self.assertEqual(11, code)
        self.assertEqual("stale", stale["status"])
        self.assertEqual(
            transactions_before_refusal,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )
        code, finalized = run_cli(
            "finalize-pipeline-artifact",
            "--root",
            str(root),
            "--request",
            str(finalization_request),
            "--artifact-file",
            str(report),
            "--expected-heads",
            ",".join(graph_heads(root)),
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", finalized["status"])
        self.assertEqual(3, len(finalized["events"]))
        self.assertIn("receipt", finalized)

        transactions_before_invalid_verification = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )
        code, invalid_verification = run_cli(
            "finalize-pipeline-verification-batch",
            "--root",
            str(root),
            "--request",
            str(self.json_request("invalid-verification.json", {})),
            "--artifact-file",
            str(report),
            "--expect",
            ",".join(graph_heads(root)),
        )
        self.assertEqual(13, code)
        self.assertEqual("invalid", invalid_verification["status"])
        self.assertEqual(
            transactions_before_invalid_verification,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

        # Model an interrupted host-local cleanup: the graph remains the
        # authority and the receipt must become an explicit retained record,
        # not an orphan silently eligible for deletion.
        intent_paths = tuple(settlement._intent_directory(root).glob("*.json"))
        self.assertEqual(1, len(intent_paths))
        intent_paths[0].unlink()
        code, retained = run_cli("gc", "--root", str(root), "--inventory-only")
        self.assertEqual(0, code)
        self.assertEqual(
            "retained_receipt",
            retained["settlement_metadata"]["before"]["receipts"][0]["state"],
        )

        code, candidates = run_cli(
            "gc", "--root", str(root), "--settlement-retention-seconds", "0"
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", candidates["status"])
        self.assertEqual(
            0, candidates["settlement_metadata"]["cleanup"]["deleted_files"]
        )
        candidate_targets = candidates["settlement_metadata"]["before"][
            "cleanup_candidates"
        ]
        self.assertEqual(
            1,
            len(candidate_targets),
        )
        target = candidate_targets[0]["target_id"]
        code, refused_prune = run_cli(
            "gc",
            "--root",
            str(root),
            "--settlement-retention-seconds",
            "0",
            "--prune-settlement-target",
            target,
            "--confirm-settlement-prune",
            "wrong-confirmation",
        )
        self.assertEqual(13, code)
        self.assertEqual("invalid", refused_prune["status"])
        self.assertTrue(
            next(settlement._receipt_directory(root).glob("*.json")).exists()
        )
        code, cleaned = run_cli(
            "gc",
            "--root",
            str(root),
            "--settlement-retention-seconds",
            "0",
            "--prune-settlement-target",
            target,
            "--confirm-settlement-prune",
            target,
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", cleaned["status"])
        self.assertEqual(1, cleaned["settlement_metadata"]["cleanup"]["deleted_files"])
        self.assertEqual(
            [target],
            [
                row["target_id"]
                for row in cleaned["settlement_metadata"]["cleanup"]["targets"]
            ],
        )
        code, cleaned_again = run_cli(
            "gc",
            "--root",
            str(root),
            "--settlement-retention-seconds",
            "0",
            "--prune-settlement-target",
            target,
            "--confirm-settlement-prune",
            target,
        )
        self.assertEqual(0, code)
        self.assertEqual(
            0, cleaned_again["settlement_metadata"]["cleanup"]["deleted_files"]
        )

    def test_inventory_classifies_reachable_orphaned_unreadable_and_conflicting_refs(
        self,
    ) -> None:
        """An operator sees every damaged namespace shape before any mutation."""

        import lineage.storage as storage

        orphan_root, _refs = self.legacy_root("inventory-orphaned")
        sealed = self.seal_legacy(orphan_root)
        duplicated = load_event_records(orphan_root)[0]
        orphan_ref, orphan_object = self.install_manual_transaction(
            orphan_root, (duplicated,)
        )
        orphan_inventory = storage.sidecar_transaction_inventory(orphan_root)
        states = {row["ref"]: row["state"] for row in orphan_inventory["transactions"]}
        sealed_ref = sealed.ref.ref
        self.assertEqual("reachable", states[sealed_ref])
        sealed_row = next(
            row for row in orphan_inventory["transactions"] if row["ref"] == sealed_ref
        )
        self.assertFalse(sealed_row["removable"])
        self.assertEqual(
            "graph_impact_changes_authoritative_history",
            sealed_row["removal_refusal"],
        )
        self.assertEqual("orphaned", states[orphan_ref])
        orphan_row = next(
            row for row in orphan_inventory["transactions"] if row["ref"] == orphan_ref
        )
        self.assertTrue(orphan_row["removable"])
        self.assertEqual("unchanged", orphan_row["graph_impact"])
        self.assertEqual(
            {
                "total": 2,
                "reachable": 1,
                "orphaned": 1,
                "unreadable": 0,
                "conflicting": 0,
            },
            orphan_inventory["counts"],
        )

        remote = Path(self._temporary.name) / "inventory-orphaned.git"
        subprocess.run(
            ["git", "init", "--bare", "-q", str(remote)],
            check=True,
            capture_output=True,
        )
        code, pushed = run_cli(
            "sidecar-push", "--root", str(orphan_root), "--remote", str(remote)
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", pushed["status"])
        refs_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(orphan_root)
        )
        code, preflight = run_cli(
            "gc",
            "--root",
            str(orphan_root),
            "--removal-preflight",
            orphan_ref,
            "--expected-object",
            orphan_object,
            "--confirm-removal",
            f"{orphan_ref}@{orphan_object}",
            "--remote",
            str(remote),
        )
        self.assertEqual(0, code)
        self.assertEqual("not_performed", preflight["removal_preflight"]["mutation"])
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(orphan_root)),
        )

        # A ref present only on the declared remote is visible to read-only
        # inventory, but cannot be smuggled into a local compare/delete route.
        remote_only_root = self.initialise_git("inventory-remote-only")
        remote_only_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(remote_only_root)
        )
        code, remote_only_inventory = run_cli(
            "gc",
            "--root",
            str(remote_only_root),
            "--inventory-only",
            "--remote",
            str(remote),
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", remote_only_inventory["status"])
        remote_sidecar = remote_only_inventory["sidecar_inventory"]
        self.assertEqual(str(remote), remote_sidecar["remote"])
        self.assertEqual(0, remote_sidecar["counts"]["total"])
        remote_only_row = next(
            row
            for row in remote_sidecar["remote_only_transactions"]
            if row["ref"] == orphan_ref
        )
        self.assertEqual("remote_only", remote_only_row["state"])
        self.assertFalse(remote_only_row["removable"])
        self.assertEqual(
            "not_a_local_compare_and_delete_target",
            remote_only_row["removal_refusal"],
        )
        code, missing_local_target = run_cli(
            "gc",
            "--root",
            str(remote_only_root),
            "--removal-preflight",
            orphan_ref,
            "--expected-object",
            orphan_object,
            "--confirm-removal",
            f"{orphan_ref}@{orphan_object}",
            "--remote",
            str(remote),
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", missing_local_target["status"])
        self.assertIn(
            "SIDECAR_GC_REMOVAL_TARGET_MISSING", missing_local_target["reasons"]
        )
        self.assertEqual(
            remote_only_before,
            tuple(
                (item.ref, item.object_id)
                for item in transaction_refs(remote_only_root)
            ),
        )
        code, refused_preflight = run_cli(
            "gc",
            "--root",
            str(orphan_root),
            "--removal-preflight",
            orphan_ref,
            "--expected-object",
            orphan_object,
            "--confirm-removal",
            "wrong-confirmation",
            "--remote",
            str(remote),
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", refused_preflight["status"])
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(orphan_root)),
        )

        conflict_root, _refs = self.legacy_root("inventory-conflicting")
        self.seal_legacy(conflict_root)
        original = load_event_records(conflict_root)[0]
        alternate_raw = (
            json.dumps(
                original.event,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            + "\n"
        ).encode("utf-8")
        self.assertNotEqual(original.raw_bytes, alternate_raw)
        conflicting_record = storage.EventRecord(
            event=original.event, raw_bytes=alternate_raw
        )
        conflict_ref, _conflict_object = self.install_manual_transaction(
            conflict_root, (conflicting_record,)
        )
        conflict_inventory = storage.sidecar_transaction_inventory(conflict_root)
        conflict_states = {
            row["ref"]: row["state"] for row in conflict_inventory["transactions"]
        }
        self.assertEqual("conflicting", conflict_states[conflict_ref])
        self.assertEqual("conflicting", conflict_inventory["storage_mode"])
        # Both contributors to one same-digest/different-byte collision are
        # classified as conflicting; neither is silently made removable.
        self.assertEqual(2, conflict_inventory["counts"]["conflicting"])
        with self.assertRaisesRegex(
            SidecarError, "SIDECAR_GC_REMOVAL_STORAGE_UNAVAILABLE"
        ):
            storage.preflight_orphaned_transaction_removal(
                conflict_root,
                ref=conflict_ref,
                object_id=_conflict_object,
                confirmation=f"{conflict_ref}@{_conflict_object}",
                remote="unused-remote",
            )

        unreadable_root, _refs = self.legacy_root("inventory-unreadable")
        self.seal_legacy(unreadable_root)
        unreadable_ref = "refs/review-lineage/v4/transactions/" + "f" * 64
        self.git(unreadable_root, "update-ref", unreadable_ref, "HEAD")
        unreadable_inventory = storage.sidecar_transaction_inventory(unreadable_root)
        unreadable_row = next(
            row
            for row in unreadable_inventory["transactions"]
            if row["ref"] == unreadable_ref
        )
        self.assertEqual("unreadable", unreadable_row["state"])
        self.assertFalse(unreadable_row["removable"])
        self.assertEqual(1, unreadable_inventory["counts"]["unreadable"])

    def test_operator_confirmed_removal_executes_compare_and_delete_exactly_once(
        self,
    ) -> None:
        """The executor removes one proven orphan and refuses everything else.

        Happy path runs through the real CLI: the orphaned ref disappears, the
        reachable set and the byte projection stay identical, the declared
        remote still retains the exact object, a second call refuses on the
        now-missing target, and a reachable ref is never removable through
        this route.
        """

        root, _refs = self.legacy_root("removal-execute")
        self.seal_legacy(root)
        duplicated = load_event_records(root)[0]
        orphan_ref, orphan_object = self.install_manual_transaction(root, (duplicated,))
        remote = Path(self._temporary.name) / "removal-execute.git"
        subprocess.run(
            ["git", "init", "--bare", "-q", str(remote)],
            check=True,
            capture_output=True,
        )
        code, pushed = run_cli(
            "sidecar-push", "--root", str(root), "--remote", str(remote)
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", pushed["status"])
        facts_before = self.graph_facts(root)
        reachable_before = tuple(
            (item.ref, item.object_id)
            for item in transaction_refs(root)
            if item.ref != orphan_ref
        )

        code, removed = run_cli(
            "sidecar-remove-transaction",
            "--root",
            str(root),
            "--ref",
            orphan_ref,
            "--expected-object",
            orphan_object,
            "--confirm-removal",
            f"{orphan_ref}@{orphan_object}",
            "--remote",
            str(remote),
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", removed["status"])
        self.assertEqual("performed", removed["removal"]["mutation"])
        self.assertEqual(orphan_ref, removed["removal"]["ref"])
        self.assertEqual(orphan_object, removed["removal"]["object_id"])
        remaining = tuple((item.ref, item.object_id) for item in transaction_refs(root))
        self.assertEqual(reachable_before, remaining)
        self.assertEqual(facts_before, self.graph_facts(root))
        listed = subprocess.run(
            ["git", "ls-remote", str(remote), orphan_ref],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn(orphan_object, listed.stdout)

        code, second = run_cli(
            "sidecar-remove-transaction",
            "--root",
            str(root),
            "--ref",
            orphan_ref,
            "--expected-object",
            orphan_object,
            "--confirm-removal",
            f"{orphan_ref}@{orphan_object}",
            "--remote",
            str(remote),
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", second["status"])
        self.assertIn("SIDECAR_GC_REMOVAL_TARGET_MISSING", second["reasons"])
        self.assertEqual(
            remaining,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

        keep_ref, keep_object = remaining[0]
        code, refused = run_cli(
            "sidecar-remove-transaction",
            "--root",
            str(root),
            "--ref",
            keep_ref,
            "--expected-object",
            keep_object,
            "--confirm-removal",
            f"{keep_ref}@{keep_object}",
            "--remote",
            str(remote),
        )
        self.assertEqual(12, code)
        self.assertIn("SIDECAR_GC_REMOVAL_GRAPH_IMPACT", refused["reasons"])
        self.assertEqual(
            remaining,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

    def test_removal_compare_and_delete_guard_mutant_is_killed(self) -> None:
        """A bypassed preflight still cannot blind-delete a moved target.

        The mutant simulates a validator that lies about the expected object:
        Git's own compare-and-delete must refuse and the ref must survive.
        The control proves the real preflight refuses the same wrong object
        far earlier, so both layers of the guard are load-bearing.
        """

        import lineage.storage as storage

        root, _refs = self.legacy_root("removal-cad-mutant")
        self.seal_legacy(root)
        duplicated = load_event_records(root)[0]
        orphan_ref, _orphan_object = self.install_manual_transaction(
            root, (duplicated,)
        )
        wrong_object = "1" * 40
        with (
            patch.object(
                storage,
                "preflight_orphaned_transaction_removal",
                return_value={
                    "ref": orphan_ref,
                    "object_id": wrong_object,
                    "graph_impact": "unchanged",
                    "remote_state": "exact_object_present",
                    "mutation": "not_performed",
                },
            ),
            self.assertRaisesRegex(SidecarError, "SIDECAR_GC_REMOVAL_RACE_LOST"),
        ):
            storage.remove_orphaned_transaction(
                root,
                ref=orphan_ref,
                object_id=wrong_object,
                confirmation=f"{orphan_ref}@{wrong_object}",
                remote="unused-remote",
            )
        self.assertIn(orphan_ref, [item.ref for item in transaction_refs(root)])
        with self.assertRaisesRegex(SidecarError, "SIDECAR_GC_REMOVAL_OBJECT_MISMATCH"):
            storage.remove_orphaned_transaction(
                root,
                ref=orphan_ref,
                object_id=wrong_object,
                confirmation=f"{orphan_ref}@{wrong_object}",
                remote="unused-remote",
            )

    def test_transport_collisions_refuse_before_any_namespace_mutation(self) -> None:
        """Both transport directions reject a same-name/different-object ref."""

        source, _refs = self.legacy_root("transport-collisions")
        self.seal_legacy(source)
        transaction = transaction_refs(source)[0]
        head = self.git(source, "rev-parse", "HEAD")

        conflicting_remote = Path(self._temporary.name) / "transport-conflict.git"
        subprocess.run(
            ["git", "init", "--bare", "-q", str(conflicting_remote)],
            check=True,
            capture_output=True,
        )
        self.git(source, "remote", "add", "collision", str(conflicting_remote))
        self.git(source, "push", "-q", "collision", "HEAD:refs/heads/main")
        subprocess.run(
            [
                "git",
                "-C",
                str(conflicting_remote),
                "update-ref",
                transaction.ref,
                head,
            ],
            check=True,
            capture_output=True,
        )
        source_refs_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(source)
        )
        code, refused_push = run_cli(
            "sidecar-push",
            "--root",
            str(source),
            "--remote",
            str(conflicting_remote),
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", refused_push["status"])
        self.assertIn("SIDECAR_TRANSACTION_COLLISION", refused_push["reasons"])
        self.assertEqual(
            source_refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(source)),
        )

        good_remote = Path(self._temporary.name) / "transport-good.git"
        subprocess.run(
            ["git", "init", "--bare", "-q", str(good_remote)],
            check=True,
            capture_output=True,
        )
        code, pushed = run_cli(
            "sidecar-push", "--root", str(source), "--remote", str(good_remote)
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", pushed["status"])
        target = self.initialise_git("transport-fetch-collision")
        target_head = self.git(target, "rev-parse", "HEAD")
        self.git(target, "update-ref", transaction.ref, target_head)
        code, refused_fetch = run_cli(
            "sidecar-fetch",
            "--root",
            str(target),
            "--remote",
            str(good_remote),
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", refused_fetch["status"])
        self.assertEqual(
            target_head,
            next(
                item.object_id
                for item in transaction_refs(target)
                if item.ref == transaction.ref
            ),
        )

    def test_transport_collision_guard_mutant_is_killed(self) -> None:
        """Removing the pre-push collision guard changes the control refusal."""

        source, _refs = self.legacy_root("transport-mutant")
        self.seal_legacy(source)
        transaction = transaction_refs(source)[0]
        remote = Path(self._temporary.name) / "transport-mutant.git"
        subprocess.run(
            ["git", "init", "--bare", "-q", str(remote)],
            check=True,
            capture_output=True,
        )
        self.git(source, "remote", "add", "mutant", str(remote))
        self.git(source, "push", "-q", "mutant", "HEAD:refs/heads/main")
        competing = self.git(source, "rev-parse", "HEAD")
        self.git(remote, "update-ref", transaction.ref, competing)
        remote_before = self.git(remote, "rev-parse", transaction.ref)

        def control() -> None:
            with self.assertRaisesRegex(SidecarError, "SIDECAR_TRANSACTION_COLLISION"):
                push_namespace(source, str(remote))

        control()
        with (
            patch(
                "lineage.storage._require_no_transaction_collision", return_value=None
            ),
            self.assertRaises(AssertionError),
        ):
            # The same collision now reaches the later generic remote refusal,
            # proving that this precise early guard is what the control kills.
            control()
        self.assertEqual(remote_before, self.git(remote, "rev-parse", transaction.ref))

    def test_cutover_seal_guard_mutant_is_killed(self) -> None:
        """Bypassing the seal validator makes a sealed-byte control fail."""

        root, _refs = self.legacy_root("seal-mutant")
        self.seal_legacy(root)
        event_path = next((root / LEGACY_EVENTS_DIRECTORY).glob("*.json"))
        event_path.write_bytes(event_path.read_bytes() + b"\n")
        refs_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )

        def control() -> None:
            with self.assertRaisesRegex(
                SidecarError, "SIDECAR_CUTOVER_LEGACY_MISMATCH"
            ):
                sidecar_status(root)

        control()
        with (
            patch("lineage.storage._validate_cutover_marker", return_value=((), ())),
            self.assertRaises(AssertionError),
        ):
            control()
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

    def test_frontier_cas_guard_mutant_is_killed(self) -> None:
        """A stale append succeeds under the no-op frontier-normalization mutant."""

        root = self.initialise_git("cas-mutant")
        refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        event = {
            "event_id": "evt-sidecar-cas-mutant",
            "event_type": "run_recorded",
            "project": {
                "project_id": self.project_id,
                "project_key": self.project_key,
            },
            "scope": [{"repo_id": self.repo_id, "component": "toolkit"}],
            "payload": {
                "run_id": "run-sidecar-cas-mutant",
                "run_type": "review",
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
        }
        heads = graph_heads(root)
        transactions_before = len(transaction_refs(root))

        def control() -> None:
            with self.assertRaises(model.StaleGraphHead):
                model.append_lifecycle_event(root, event, "GENESIS")

        control()
        with (
            patch("lineage.model.normalize_heads", return_value=heads),
            self.assertRaises(AssertionError),
        ):
            control()
        self.assertEqual(transactions_before + 1, len(transaction_refs(root)))

    def test_settlement_direct_child_guard_mutant_is_killed(self) -> None:
        """Two allowed document commits bypass settlement only under the mutant."""

        root = self.initialise_git("settlement-mutant")
        refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        final = b"# Final report\n"
        invocation_id = "sidecar-settlement-mutant"
        model.prepare_pipeline_settlement(
            root,
            invocation_id=invocation_id,
            expected_ref_set=refs,
            allowed_paths=["docs/report.md"],
            document_bindings=[
                {
                    "path": "docs/report.md",
                    "digest": "sha256:" + hashlib.sha256(final).hexdigest(),
                }
            ],
        )
        report = root / "docs" / "report.md"
        report.parent.mkdir()
        report.write_text("# Intermediate report\n", encoding="utf-8")
        self.git(root, "add", "docs/report.md")
        self.git(root, "commit", "-qm", "first allowed report edit")
        report.write_bytes(final)
        self.git(root, "add", "docs/report.md")
        self.git(root, "commit", "-qm", "second allowed report edit")
        _run, _artifact, settlement_event = self.finalisation_events(
            refs=refs,
            document_refs=current_git_ref_set(
                root, repo_id=self.repo_id, component="toolkit"
            ),
            document=final,
            suffix="settlement-mutant",
        )

        def control() -> None:
            with self.assertRaisesRegex(
                settlement.SettlementError,
                "PIPELINE_SETTLEMENT_RESULT_NOT_DIRECT_CHILD",
            ):
                settlement.settle_pipeline_invocation(
                    root,
                    settlement_event,
                    list(graph_heads(root)),
                    invocation_id=invocation_id,
                )

        control()
        with (
            patch("lineage.settlement._require_direct_child", return_value=None),
            self.assertRaises(AssertionError),
        ):
            control()

    def test_recovery_pending_guard_mutant_is_killed(self) -> None:
        """A pending initialization blocks verification recovery unless bypassed."""

        root = Path(self._temporary.name) / "recovery-mutant"
        root.mkdir()
        with (
            patch(
                "lineage.model._write_event_file",
                side_effect=OSError("injected journal interruption"),
            ),
            self.assertRaises(OSError),
        ):
            init_ledger(
                root,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                initial_ref_set=self.refs(),
            )
        self.assertTrue(initialization_transaction_path(root).exists())

        def control() -> None:
            with self.assertRaisesRegex(
                LedgerError, "LEDGER_INITIALIZATION_RECOVERY_REQUIRED"
            ):
                model.recover_verification_batch(root)

        control()
        with (
            patch("lineage.model._raise_if_initialization_pending", return_value=None),
            self.assertRaises(AssertionError),
        ):
            control()

    def test_old_marker_layout_and_legacy_status_fail_closed(self) -> None:
        """Old markers stay idempotent only while their original layout survives."""

        root, _refs = self.legacy_root("old-marker")
        published = migrate_legacy(root)
        # A historical marker is installed through the real atomic marker
        # writer. The fixture replaces only its value factory with the
        # production compatibility projection; it does not reconstruct JSON
        # fields or bytes in the test.
        with patch(
            "lineage.storage.cutover_marker_value",
            return_value=legacy_cutover_marker_value(root, published),
        ):
            self.assertTrue(write_cutover_marker(root, published))
        self.assertFalse(write_cutover_marker(root, published))
        self.assertEqual("sidecar", sidecar_status(root).mode)
        legacy_event = next((root / LEGACY_EVENTS_DIRECTORY).glob("*.json"))
        nested = legacy_event.parent / "nested" / legacy_event.name
        nested.parent.mkdir()
        legacy_event.rename(nested)
        with self.assertRaisesRegex(SidecarError, "SIDECAR_CUTOVER_LEGACY_MISMATCH"):
            sidecar_status(root)
        code, refused_status = run_cli("sidecar-status", "--root", str(root))
        self.assertEqual(12, code)
        self.assertEqual("unavailable", refused_status["status"])
        self.assertIn("SIDECAR_CUTOVER_LEGACY_MISMATCH", refused_status["reasons"])
        refs_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )
        code, refused_migrate = run_cli("sidecar-migrate", "--root", str(root))
        self.assertEqual(12, code)
        self.assertEqual("unavailable", refused_migrate["status"])
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

        invalid_root, _refs = self.legacy_root("invalid-legacy-status")
        invalid_event = next((invalid_root / LEGACY_EVENTS_DIRECTORY).glob("*.json"))
        invalid_event.write_text("{}\n", encoding="utf-8")
        with self.assertRaises(SidecarError):
            sidecar_status(invalid_root)

    def test_verification_finalizer_cli_happy_path_uses_parser(self) -> None:
        """The public verification finalizer accepts one real settled chain."""

        # The direct storage test owns the deliberately full guide → attempt
        # → integration fixture. Reusing its fixture here keeps the public CLI
        # assertion faithful to the production semantic chain instead of
        # weakening it into a hand-written lookalike request.
        from tests.test_lineage_v4_sidecar_storage import LineageV4SidecarStorageTests

        fixture = LineageV4SidecarStorageTests(methodName="runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        inputs = fixture.verification_finalisation_inputs(suffix="cli-parser")
        request = {
            key: inputs[key]
            for key in (
                "run_event",
                "artifact_event",
                "observation_events",
                "verification_event",
                "settlement_event",
                "invocation_id",
            )
        }
        request_path = self.json_request("verification-finalizer.json", request)
        arguments = (
            "finalize-pipeline-verification-batch",
            "--root",
            str(fixture.root),
            "--request",
            str(request_path),
            "--artifact-file",
            str(inputs["artifact_file"]),
            "--expected-heads",
            ",".join(inputs["expected_heads"]),
        )

        code, completed = run_cli(*arguments)

        self.assertEqual(0, code)
        self.assertEqual("complete", completed["status"])
        self.assertFalse(completed["recovered"])
        self.assertEqual(5, len(completed["events"]))
        code, retry = run_cli(*arguments)
        self.assertEqual(0, code)
        self.assertTrue(retry["recovered"])

    def test_public_sidecar_refusal_boundaries_use_real_cli_handlers(self) -> None:
        """Every public reason crosses its real parser/handler dependency.

        This is deliberately a propagation harness, not a replacement for the
        real Git fixtures above. It drives the real parser and command handler
        for every classified public code, patches only the storage/model
        dependency imported by that handler, and proves the result's exit,
        status and reason. No ``run_*`` function or handler table is patched.
        """

        fake_sidecar_inventory = {
            "repository_state": "git",
            "storage_mode": "sidecar",
            "transactions": [],
            "counts": {
                "total": 0,
                "reachable": 0,
                "orphaned": 0,
                "unreadable": 0,
                "conflicting": 0,
            },
            "remote_only_transactions": [],
        }
        fake_unreadable_inventory = {
            **fake_sidecar_inventory,
            "repository_state": "not-git",
            "storage_mode": "unreadable",
        }
        append_request = self.json_request("public-boundary-append.json", {})
        review_request = self.json_request(
            "public-boundary-review.json",
            {
                "expected_graph_heads": [],
                "findings": [],
                "source_available": True,
            },
        )
        removal_ref = "refs/review-lineage/v4/transactions/" + "a" * 64
        removal_object = "b" * 40

        for refusal, route in sorted(SIDECAR_REFUSAL_ROUTES.items()):
            if route["surface"] != "public":
                continue
            boundary = route["boundary"]
            contract = PUBLIC_BOUNDARY_CONTRACTS[boundary]
            with self.subTest(refusal=refusal, boundary=boundary):
                if boundary == "gc-parser":
                    if refusal == "SIDECAR_GC_REMOVAL_PREFLIGHT_REQUIRED":
                        arguments = (
                            "gc",
                            "--root",
                            "not-used",
                            "--expected-object",
                            removal_object,
                        )
                    else:
                        arguments = (
                            "gc",
                            "--root",
                            "not-used",
                            "--removal-preflight",
                            removal_ref,
                        )
                    exit_code, payload = run_cli(*arguments)
                    self.assertEqual(13, exit_code)
                    self.assertEqual("invalid", payload["status"])
                    self.assertEqual([refusal], payload["reasons"])
                    continue

                if boundary == "gc-storage":
                    with patch(
                        "lineage.cli.sidecar_transaction_inventory",
                        return_value=fake_unreadable_inventory,
                    ) as producer:
                        exit_code, payload = run_cli("gc", "--root", "not-used")
                elif boundary == "gc-owner":
                    with (
                        patch(
                            "lineage.cli.sidecar_transaction_inventory",
                            return_value=fake_sidecar_inventory,
                        ),
                        patch(
                            "lineage.cli.require_sidecar_write_owner",
                            side_effect=SidecarError(refusal),
                        ) as producer,
                    ):
                        exit_code, payload = run_cli("gc", "--root", "not-used")
                elif boundary == "gc-preflight":
                    with (
                        patch(
                            "lineage.cli.sidecar_transaction_inventory",
                            return_value=fake_sidecar_inventory,
                        ),
                        patch(
                            "lineage.cli.preflight_orphaned_transaction_removal",
                            side_effect=SidecarError(refusal),
                        ) as producer,
                    ):
                        exit_code, payload = run_cli(
                            "gc",
                            "--root",
                            "not-used",
                            "--removal-preflight",
                            removal_ref,
                            "--expected-object",
                            removal_object,
                            "--confirm-removal",
                            f"{removal_ref}@{removal_object}",
                            "--remote",
                            "origin",
                        )
                elif boundary == "append":
                    with patch(
                        contract["cli_dependency"],
                        side_effect=SidecarError(refusal),
                    ) as producer:
                        exit_code, payload = run_cli(
                            "append",
                            "--root",
                            "not-used",
                            "--event",
                            str(append_request),
                            "--expected-heads",
                            "GENESIS",
                        )
                elif boundary == "ingest-review":
                    with (
                        patch(
                            "lineage.cli.derive_git_source_ref_set",
                            return_value=([], None),
                        ) as source_ref,
                        patch(
                            contract["cli_dependency"],
                            side_effect=LedgerError(refusal),
                        ) as producer,
                    ):
                        exit_code, payload = run_cli(
                            "ingest-review",
                            "--root",
                            "not-used",
                            "--request",
                            str(review_request),
                            "--artifact-file",
                            "not-used.md",
                        )
                    source_ref.assert_called_once()
                else:
                    arguments_by_boundary = {
                        "sidecar-status": ("sidecar-status", "--root", "not-used"),
                        "sidecar-migrate": ("sidecar-migrate", "--root", "not-used"),
                        "sidecar-fetch": (
                            "sidecar-fetch",
                            "--root",
                            "not-used",
                            "--remote",
                            "origin",
                        ),
                        "sidecar-push": (
                            "sidecar-push",
                            "--root",
                            "not-used",
                            "--remote",
                            "origin",
                        ),
                        "sidecar-remove-transaction": (
                            "sidecar-remove-transaction",
                            "--root",
                            "not-used",
                            "--ref",
                            removal_ref,
                            "--expected-object",
                            removal_object,
                            "--confirm-removal",
                            f"{removal_ref}@{removal_object}",
                            "--remote",
                            "origin",
                        ),
                    }
                    with patch(
                        contract["cli_dependency"],
                        side_effect=SidecarError(refusal),
                    ) as producer:
                        exit_code, payload = run_cli(*arguments_by_boundary[boundary])

                producer.assert_called_once()
                self.assertEqual(12, exit_code)
                self.assertEqual("unavailable", payload["status"])
                self.assertEqual([refusal], payload["reasons"])

    def test_derived_sidecar_refusal_inventory_has_a_complete_three_part_shape(
        self,
    ) -> None:
        """Every emitted code has a producer, public route and live assertion."""

        command_action = next(
            action for action in cli_parser()._actions if action.dest == "command"
        )
        inventory = audit_sidecar_refusal_inventory(
            cli_commands=set(command_action.choices),
            cli_handlers=set(SUBCOMMAND_HANDLERS),
        )

        self.assertEqual(
            {
                "missing_routes": 0,
                "stale_routes": 0,
                "invalid_cli_commands": 0,
                "missing_assertions": 0,
                "internal_classification": 0,
                "public_reachability": 0,
                "mutation_probes": 0,
            },
            inventory["zero_gap_counts"],
        )
        self.assertEqual(
            inventory["counts"]["producer_codes"], inventory["counts"]["records"]
        )
        self.assertGreater(inventory["counts"]["producer_sites"], 0)
        for record in inventory["records"]:
            self.assertTrue(record["producer_sites"], record)
            if record["surface"] == "public":
                self.assertTrue(record["cli_commands"], record)
                self.assertTrue(record["assertions"], record)
            else:
                self.assertEqual("internal", record["surface"])
                self.assertEqual(
                    "private_handoff_api_without_cli_command",
                    record["classification"],
                )
                self.assertTrue(record["api_entrypoints"], record)

        # These three controlled deletions prove the inventory is not merely a
        # static list: losing a source producer, route or test assertion makes
        # a concrete, classified gap.
        code = "SIDECAR_CUTOVER_LEGACY_MISMATCH"
        no_route = audit_sidecar_refusal_inventory(
            routes=mutated_routes_without(code),
            cli_commands=set(command_action.choices),
            cli_handlers=set(SUBCOMMAND_HANDLERS),
        )
        self.assertIn(code, no_route["gaps"]["missing_routes"])
        producerless_sources = {
            relative: re.sub(rf"\b{code}\b", "REMOVED_CUTOVER_GUARD", source)
            for relative, source in producer_sources().items()
        }
        no_producer = audit_sidecar_refusal_inventory(
            sources=producerless_sources,
            cli_commands=set(command_action.choices),
            cli_handlers=set(SUBCOMMAND_HANDLERS),
        )
        self.assertIn(code, no_producer["gaps"]["stale_routes"])
        no_assertion_routes = {
            route_code: dict(route)
            for route_code, route in SIDECAR_REFUSAL_ROUTES.items()
        }
        no_assertion_routes[code] = {
            **no_assertion_routes[code],
            "assertions": (
                "tests/test_lineage_v4_sidecar_worktree.py::test_removed_assertion",
            ),
        }
        no_assertion = audit_sidecar_refusal_inventory(
            routes=no_assertion_routes,
            cli_commands=set(command_action.choices),
            cli_handlers=set(SUBCOMMAND_HANDLERS),
        )
        self.assertIn(code, no_assertion["gaps"]["missing_assertions"])
        no_boundary_routes = {
            route_code: dict(route)
            for route_code, route in SIDECAR_REFUSAL_ROUTES.items()
        }
        no_boundary_routes[code] = {
            **no_boundary_routes[code],
            "boundary": "removed-public-boundary",
        }
        no_boundary = audit_sidecar_refusal_inventory(
            routes=no_boundary_routes,
            cli_commands=set(command_action.choices),
            cli_handlers=set(SUBCOMMAND_HANDLERS),
        )
        self.assertIn(code, no_boundary["gaps"]["public_reachability"])
        harness_relative = "tests/test_lineage_v4_sidecar_worktree.py"
        harness_source = Path(__file__).read_text(encoding="utf-8")
        no_harness = audit_sidecar_refusal_inventory(
            test_sources={
                harness_relative: harness_source.replace("run_cli(", "removed_cli(")
            },
            cli_commands=set(command_action.choices),
            cli_handlers=set(SUBCOMMAND_HANDLERS),
        )
        self.assertIn(code, no_harness["gaps"]["missing_assertions"])
        guardless_sources = producer_sources()
        guardless_sources["lineage/settlement.py"] = guardless_sources[
            "lineage/settlement.py"
        ].replace("def _require_direct_child(", "def removed_direct_child_guard(")
        no_guard = audit_sidecar_refusal_inventory(
            sources=guardless_sources,
            cli_commands=set(command_action.choices),
            cli_handlers=set(SUBCOMMAND_HANDLERS),
        )
        self.assertEqual(
            ["guard"], no_guard["gaps"]["mutation_probes"]["settlement_direct_child"]
        )

    def test_settlement_inventory_prunes_only_explicit_stale_intents_and_refuses_unavailable_graphs(
        self,
    ) -> None:
        """A stale intent needs a literal target; unavailable graph proof stays fatal."""

        root = self.initialise_git("stale-settlement")
        refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        final = b"# Future report\n"
        request = self.json_request(
            "stale-settlement.json",
            {
                "invocation_id": "stale-settlement",
                "expected_ref_set": refs,
                "allowed_paths": ["docs/report.md"],
                "document_bindings": [
                    {
                        "path": "docs/report.md",
                        "digest": "sha256:" + hashlib.sha256(final).hexdigest(),
                    }
                ],
            },
        )
        code, prepared = run_cli(
            "prepare-pipeline-settlement",
            "--root",
            str(root),
            "--request",
            str(request),
        )
        self.assertEqual(0, code)
        self.assertEqual("complete", prepared["status"])
        (root / "unrelated.txt").write_text("one\n", encoding="utf-8")
        self.git(root, "add", "unrelated.txt")
        self.git(root, "commit", "-qm", "incompatible direct child")
        inventory = settlement.settlement_metadata_inventory(root, retention_seconds=0)
        self.assertEqual("complete", inventory["graph_proof"]["state"])
        self.assertEqual("stale_intent", inventory["intents"][0]["state"])
        self.assertEqual(1, len(inventory["cleanup_candidates"]))
        target = inventory["cleanup_candidates"][0]["target_id"]
        self.assertTrue(target.startswith("intent:"))
        preflight = settlement.preflight_settlement_metadata_cleanup(
            root,
            retention_seconds=0,
            target_ids=[target],
            confirmation=target,
        )
        self.assertEqual("not_performed", preflight["mutation"])
        self.assertEqual([target], [row["target_id"] for row in preflight["targets"]])

        # A later exact metadata cleanup can still refuse after its advisory
        # preflight (for example, on an identity race). That refusal must not
        # first remove ordinary staging from the same `gc` invocation.
        pending = root / ".review-lineage" / "pending" / "request.json"
        pending.parent.mkdir(parents=True)
        pending.write_text("{}\n", encoding="utf-8")
        with patch(
            "lineage.cli.cleanup_settlement_metadata",
            side_effect=settlement.SettlementError(
                "PIPELINE_SETTLEMENT_METADATA_TARGET_CHANGED"
            ),
        ):
            code, refused_cleanup = run_cli(
                "gc",
                "--root",
                str(root),
                "--settlement-retention-seconds",
                "0",
                "--prune-settlement-target",
                target,
                "--confirm-settlement-prune",
                target,
            )
        self.assertEqual(13, code)
        self.assertEqual("invalid", refused_cleanup["status"])
        self.assertIn(
            "PIPELINE_SETTLEMENT_METADATA_TARGET_CHANGED",
            refused_cleanup["reasons"],
        )
        self.assertTrue(pending.exists())

        cleaned = settlement.cleanup_settlement_metadata(
            root,
            retention_seconds=0,
            target_ids=[target],
            confirmation=target,
        )
        self.assertEqual(1, cleaned["deleted_files"])
        self.assertEqual([target], [row["target_id"] for row in cleaned["targets"]])
        cleaned_again = settlement.cleanup_settlement_metadata(
            root,
            retention_seconds=0,
            target_ids=[target],
            confirmation=target,
        )
        self.assertEqual(0, cleaned_again["deleted_files"])
        self.assertEqual("already_absent", cleaned_again["targets"][0]["state"])

        refs_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )

        with patch("lineage.model.load_graph", side_effect=LedgerError("GRAPH_BROKEN")):
            unavailable = settlement.settlement_metadata_inventory(root)
            self.assertEqual("unavailable", unavailable["graph_proof"]["state"])
            self.assertIn("GRAPH_BROKEN", unavailable["graph_proof"]["reason"])
            with self.assertRaisesRegex(
                LedgerError, "PIPELINE_SETTLEMENT_GRAPH_UNAVAILABLE"
            ):
                settlement.cleanup_settlement_metadata(
                    root,
                    retention_seconds=0,
                    target_ids=[target],
                    confirmation=target,
                )
            code, unavailable_prune = run_cli(
                "gc",
                "--root",
                str(root),
                "--settlement-retention-seconds",
                "0",
                "--prune-settlement-target",
                target,
                "--confirm-settlement-prune",
                target,
            )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", unavailable_prune["status"])
        self.assertIn(
            "PIPELINE_SETTLEMENT_GRAPH_UNAVAILABLE", unavailable_prune["reasons"]
        )
        self.assertTrue(pending.exists())
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

    def test_common_dir_cleanup_retains_a_linked_worktree_finalization_route(
        self,
    ) -> None:
        """Primary movement cannot prune an intent still valid in a linked checkout."""

        root = self.initialise_git("cleanup-linked-finalization")
        refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        linked = Path(self._temporary.name) / "cleanup-linked-finalization-linked"
        self.git(
            root,
            "worktree",
            "add",
            "-q",
            "-b",
            "cleanup-linked-finalization-branch",
            str(linked),
        )
        self.addCleanup(
            lambda: (
                self.git(root, "worktree", "remove", "--force", str(linked))
                if linked.exists()
                else None
            )
        )
        linked_refs = current_git_ref_set(
            linked, repo_id=self.repo_id, component="toolkit"
        )
        final = b"# Linked final report\n"
        intent = settlement.prepare_pipeline_settlement(
            linked,
            invocation_id="cleanup-linked-finalization",
            expected_ref_set=linked_refs,
            allowed_paths=["docs/report.md"],
            document_bindings=[
                {
                    "path": "docs/report.md",
                    "digest": "sha256:" + hashlib.sha256(final).hexdigest(),
                }
            ],
        )
        report = linked / "docs" / "report.md"
        report.parent.mkdir()
        report.write_bytes(final)
        self.git(linked, "add", "docs/report.md")
        self.git(linked, "commit", "-qm", "linked allowed finalization")

        for number in (1, 2):
            (root / "unrelated.txt").write_text(
                f"primary move {number}\n", encoding="utf-8"
            )
            self.git(root, "add", "unrelated.txt")
            self.git(root, "commit", "-qm", f"primary unrelated move {number}")

        inventory = settlement.settlement_metadata_inventory(root, retention_seconds=0)
        self.assertEqual("complete", inventory["graph_proof"]["state"])
        self.assertEqual(1, len(inventory["intents"]))
        self.assertEqual("prepared", inventory["intents"][0]["state"])
        self.assertEqual(
            intent["intent_digest"], inventory["intents"][0]["intent_digest"]
        )
        self.assertEqual([], inventory["cleanup_candidates"])
        # The common-dir intent remains usable by the linked worktree despite
        # two primary-only commits after its prepared base.
        self.assertEqual(
            intent,
            settlement.prepare_pipeline_settlement(
                linked,
                invocation_id="cleanup-linked-finalization",
                expected_ref_set=linked_refs,
                allowed_paths=["docs/report.md"],
                document_bindings=[
                    {
                        "path": "docs/report.md",
                        "digest": "sha256:" + hashlib.sha256(final).hexdigest(),
                    }
                ],
            ),
        )

    def test_cleanup_refuses_a_metadata_replacement_after_identity_census(self) -> None:
        """A newer pathname inode survives the final compare before unlink."""

        root = self.initialise_git("cleanup-identity-race")
        refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        final = b"# Race report\n"
        settlement.prepare_pipeline_settlement(
            root,
            invocation_id="cleanup-identity-race",
            expected_ref_set=refs,
            allowed_paths=["docs/report.md"],
            document_bindings=[
                {
                    "path": "docs/report.md",
                    "digest": "sha256:" + hashlib.sha256(final).hexdigest(),
                }
            ],
        )
        (root / "unrelated.txt").write_text("race\n", encoding="utf-8")
        self.git(root, "add", "unrelated.txt")
        self.git(root, "commit", "-qm", "incompatible finalization")
        inventory = settlement.settlement_metadata_inventory(root, retention_seconds=0)
        target = inventory["cleanup_candidates"][0]["target_id"]
        metadata_path = settlement._intent_path(root, "cleanup-identity-race")
        replacement_bytes = metadata_path.read_bytes() + b"\n"
        original_identity = settlement._metadata_identity_is_current
        replaced = False

        def replace_after_first_identity(
            entry: dict[str, Any],
        ) -> tuple[bool, int]:
            nonlocal replaced
            current, size = original_identity(entry)
            if current and not replaced:
                replacement = metadata_path.with_name(metadata_path.name + ".new")
                replacement.write_bytes(replacement_bytes)
                os.replace(replacement, metadata_path)
                replaced = True
            return current, size

        with (
            patch(
                "lineage.settlement._metadata_identity_is_current",
                side_effect=replace_after_first_identity,
            ),
            self.assertRaisesRegex(
                settlement.SettlementError,
                "PIPELINE_SETTLEMENT_METADATA_TARGET_CHANGED",
            ),
        ):
            settlement.cleanup_settlement_metadata(
                root,
                retention_seconds=0,
                target_ids=[target],
                confirmation=target,
            )
        self.assertTrue(replaced)
        self.assertTrue(metadata_path.exists())
        self.assertEqual(replacement_bytes, metadata_path.read_bytes())

    def test_metadata_cleanup_serializes_against_an_active_intent_writer(self) -> None:
        """`gc` cannot inspect or unlink while another writer owns metadata."""

        root = self.initialise_git("cleanup-metadata-lock")
        base_refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=base_refs,
        )
        stale_final = b"# Stale report\n"
        settlement.prepare_pipeline_settlement(
            root,
            invocation_id="cleanup-metadata-stale",
            expected_ref_set=base_refs,
            allowed_paths=["docs/stale.md"],
            document_bindings=[
                {
                    "path": "docs/stale.md",
                    "digest": "sha256:" + hashlib.sha256(stale_final).hexdigest(),
                }
            ],
        )
        (root / "unrelated.txt").write_text("move\n", encoding="utf-8")
        self.git(root, "add", "unrelated.txt")
        self.git(root, "commit", "-qm", "make first intent stale")
        stale_inventory = settlement.settlement_metadata_inventory(
            root, retention_seconds=0
        )
        stale_target = stale_inventory["cleanup_candidates"][0]["target_id"]

        live_refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        live_final = b"# Live report\n"
        live_invocation = "cleanup-metadata-live"
        live_path = settlement._intent_path(root, live_invocation)
        writer_entered = threading.Event()
        cleanup_entered = threading.Event()
        release_writer = threading.Event()
        writer_result: list[dict[str, Any]] = []
        failures: list[BaseException] = []
        cleanup_result: list[dict[str, Any]] = []
        original_write = settlement._write_immutable_json
        original_preflight = settlement._preflight_settlement_metadata_cleanup

        def pause_live_write(
            path: Path, value: dict[str, Any], *, conflict: str
        ) -> dict[str, Any]:
            if path == live_path:
                writer_entered.set()
                if not release_writer.wait(timeout=5):
                    raise AssertionError("metadata writer was not released")
            return original_write(path, value, conflict=conflict)

        def note_cleanup_preflight(*args: Any, **kwargs: Any) -> Any:
            cleanup_entered.set()
            return original_preflight(*args, **kwargs)

        def write_live_intent() -> None:
            try:
                writer_result.append(
                    settlement.prepare_pipeline_settlement(
                        root,
                        invocation_id=live_invocation,
                        expected_ref_set=live_refs,
                        allowed_paths=["docs/live.md"],
                        document_bindings=[
                            {
                                "path": "docs/live.md",
                                "digest": "sha256:"
                                + hashlib.sha256(live_final).hexdigest(),
                            }
                        ],
                    )
                )
            except BaseException as exc:  # keep the thread assertion local
                failures.append(exc)

        def clean_stale_intent() -> None:
            try:
                cleanup_result.append(
                    settlement.cleanup_settlement_metadata(
                        root,
                        retention_seconds=0,
                        target_ids=[stale_target],
                        confirmation=stale_target,
                    )
                )
            except BaseException as exc:  # keep the thread assertion local
                failures.append(exc)

        with (
            patch(
                "lineage.settlement._write_immutable_json",
                side_effect=pause_live_write,
            ),
            patch(
                "lineage.settlement._preflight_settlement_metadata_cleanup",
                side_effect=note_cleanup_preflight,
            ),
        ):
            writer = threading.Thread(target=write_live_intent)
            writer.start()
            self.assertTrue(writer_entered.wait(timeout=2))
            cleaner = threading.Thread(target=clean_stale_intent)
            cleaner.start()
            self.assertFalse(cleanup_entered.wait(timeout=0.25))
            release_writer.set()
            writer.join(timeout=5)
            cleaner.join(timeout=5)

        self.assertFalse(writer.is_alive())
        self.assertFalse(cleaner.is_alive())
        self.assertEqual([], failures)
        self.assertTrue(cleanup_entered.is_set())
        self.assertEqual(1, len(writer_result))
        self.assertEqual(1, cleanup_result[0]["deleted_files"])
        after = settlement.settlement_metadata_inventory(root, retention_seconds=0)
        self.assertEqual(
            [writer_result[0]["intent_digest"]],
            [entry["intent_digest"] for entry in after["intents"]],
        )
        self.assertFalse(live_path.is_symlink())
        self.assertTrue(live_path.is_file())

    def test_gc_mutations_refuse_an_unowned_linked_worktree_before_staging(
        self,
    ) -> None:
        """A linked checkout cannot clean shared metadata or its scratch without handoff."""

        root = self.initialise_git("gc-linked-owner")
        refs = current_git_ref_set(root, repo_id=self.repo_id, component="toolkit")
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        linked = Path(self._temporary.name) / "gc-linked-owner-linked"
        self.git(
            root,
            "worktree",
            "add",
            "-q",
            "-b",
            "gc-linked-owner-branch",
            str(linked),
        )
        self.addCleanup(
            lambda: (
                self.git(root, "worktree", "remove", "--force", str(linked))
                if linked.exists()
                else None
            )
        )
        pending = linked / ".review-lineage" / "pending" / "request.json"
        pending.parent.mkdir(parents=True)
        pending.write_text("{}\n", encoding="utf-8")
        refs_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )

        code, default_cleanup = run_cli("gc", "--root", str(linked))
        self.assertEqual(12, code)
        self.assertEqual("unavailable", default_cleanup["status"])
        self.assertIn(
            "SIDECAR_WRITE_PRIMARY_OWNER_REQUIRED", default_cleanup["reasons"]
        )
        self.assertTrue(pending.exists())

        target = "intent:" + "0" * 64 + ".json:sha256:" + "0" * 64
        code, prune = run_cli(
            "gc",
            "--root",
            str(linked),
            "--settlement-retention-seconds",
            "0",
            "--prune-settlement-target",
            target,
            "--confirm-settlement-prune",
            target,
        )
        self.assertEqual(12, code)
        self.assertEqual("unavailable", prune["status"])
        self.assertIn("SIDECAR_WRITE_PRIMARY_OWNER_REQUIRED", prune["reasons"])
        self.assertTrue(pending.exists())
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

    def test_gc_parser_rejects_ambiguous_cleanup_and_negative_retention_without_mutation(
        self,
    ) -> None:
        """The parser itself owns mutually-exclusive lifecycle modes."""

        root, _refs = self.legacy_root("gc-parser-refusal")
        pending = root / ".review-lineage" / "pending" / "request.json"
        pending.parent.mkdir(parents=True)
        pending.write_text("{}\n", encoding="utf-8")
        refs_before = tuple(
            (item.ref, item.object_id) for item in transaction_refs(root)
        )
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli_parser().parse_args(
                [
                    "gc",
                    "--root",
                    str(root),
                    "--inventory-only",
                    "--prune-settlement-target",
                    "intent:0.json:sha256:" + "0" * 64,
                ]
            )
        code, negative = run_cli(
            "gc", "--root", str(root), "--settlement-retention-seconds", "-1"
        )
        self.assertEqual(13, code)
        self.assertEqual("invalid", negative["status"])
        self.assertTrue(pending.exists())
        self.assertEqual(
            refs_before,
            tuple((item.ref, item.object_id) for item in transaction_refs(root)),
        )

        companion = run_cli(
            "gc",
            "--root",
            str(root),
            "--expected-object",
            "0" * 40,
        )
        self.assertEqual(13, companion[0])
        self.assertEqual("invalid", companion[1]["status"])
        self.assertTrue(pending.exists())

        prune_target = "intent:" + "0" * 64 + ".json:sha256:" + "0" * 64
        code, missing_retention = run_cli(
            "gc",
            "--root",
            str(root),
            "--prune-settlement-target",
            prune_target,
            "--confirm-settlement-prune",
            prune_target,
        )
        self.assertEqual(13, code)
        self.assertEqual("invalid", missing_retention["status"])
        self.assertTrue(pending.exists())

        non_git = Path(self._temporary.name) / "gc-negative-non-git"
        non_git_pending = non_git / ".review-lineage" / "pending" / "request.json"
        non_git_pending.parent.mkdir(parents=True)
        non_git_pending.write_text("{}\n", encoding="utf-8")
        code, non_git_negative = run_cli(
            "gc",
            "--root",
            str(non_git),
            "--settlement-retention-seconds",
            "-1",
        )
        self.assertEqual(13, code)
        self.assertEqual("invalid", non_git_negative["status"])
        self.assertTrue(non_git_pending.exists())

        broken_root = self.initialise_git("gc-cutover-broken")
        marker = broken_root / CUTOVER_MARKER
        marker.parent.mkdir(parents=True)
        marker.write_text("{}\n", encoding="utf-8")
        broken_pending = broken_root / ".review-lineage" / "pending" / "request.json"
        broken_pending.parent.mkdir(parents=True)
        broken_pending.write_text("{}\n", encoding="utf-8")
        code, broken_inventory = run_cli(
            "gc", "--root", str(broken_root), "--inventory-only"
        )
        self.assertEqual(0, code)
        self.assertEqual(
            "cutover-broken", broken_inventory["sidecar_inventory"]["storage_mode"]
        )
        code, broken_cleanup = run_cli("gc", "--root", str(broken_root))
        self.assertEqual(12, code)
        self.assertEqual("unavailable", broken_cleanup["status"])
        self.assertTrue(broken_pending.exists())


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
