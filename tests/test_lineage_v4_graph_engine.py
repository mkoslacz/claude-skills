"""Focused contracts for the memoized graph engine and verification batch."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import lineage.model as model
from lineage import (
    GraphError,
    LedgerError,
    append_verification_batch,
    load_graph,
    recover_verification_batch,
)
from lineage.cli import main as cli_main
from lineage.model import (
    append_lifecycle_event,
    init_ledger,
    initialization_transaction_path,
    verification_batch_transaction_path,
)
from lineage.profile_instrumentation import StageCollector, collecting
from lineage.schema import CarriedHeadIndex, validate_ref_set
from lineage.snapshot import file_digest

from tests.lineage_test_support import LedgerHarness, ref_set


class GraphEngineContractsTests(unittest.TestCase):
    def make_batch(
        self, suffix: str
    ) -> tuple[
        LedgerHarness,
        Path,
        dict,
        dict,
        list[dict],
        dict,
    ]:
        """Create an implemented attempt and its fixed verification sequence."""

        harness = LedgerHarness()
        self.addCleanup(harness.close)
        case_id = f"case-batch-{suffix}"
        harness.open_case(case_id)
        guide = harness.guide(
            f"guide-batch-{suffix}", harness.base_refs, case_ids=[case_id]
        )
        attempt_id = f"attempt-batch-{suffix}"
        harness.start_attempt(attempt_id, guide, [case_id], harness.base_refs)
        harness.progress_attempt(attempt_id, harness.base_refs)

        report = harness.root / "docs" / f"verification-batch-{suffix}.md"
        report.parent.mkdir(exist_ok=True)
        report.write_text("# Verification batch\n", encoding="utf-8")
        run_id = f"run-batch-{suffix}"
        artifact_id = f"artifact-batch-{suffix}"
        scope = harness.scope(harness.base_refs)
        run = harness.raw_event(
            f"evt-batch-run-{suffix}",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": "verification",
                "ref_set": harness.base_refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=scope,
        )
        artifact = harness.raw_event(
            f"evt-batch-artifact-{suffix}",
            "artifact_registered",
            {
                "artifact_id": artifact_id,
                "artifact_type": "verification_report",
                "document_ref": (
                    "repo:github.com/acme/web@"
                    + harness.base_refs[0]["head"]
                    + f":docs/verification-batch-{suffix}.md"
                ),
                "content_digest": file_digest(report),
                "ref_set": harness.base_refs,
                "run_id": run_id,
                "based_on": [],
            },
            scope=scope,
        )
        observations = [
            harness.raw_event(
                f"evt-batch-observation-{suffix}",
                "observation_recorded",
                {
                    "observation_id": f"observation-batch-{suffix}",
                    "artifact_id": artifact_id,
                    "run_id": run_id,
                    "case_id": case_id,
                    "status": "persists",
                    "ref_set": harness.base_refs,
                },
                scope=scope,
            )
        ]
        verification = harness.raw_event(
            f"evt-batch-closure-{suffix}",
            "verification_recorded",
            {
                "verify_artifact_id": artifact_id,
                "verification_run_id": run_id,
                "guide_artifact_id": guide,
                "attempt_ids": [attempt_id],
                "verified_ref_set": harness.base_refs,
                "outcome": "failed",
                "case_results": [{"case_id": case_id, "result": "unresolved"}],
            },
            scope=scope,
        )
        return harness, report, run, artifact, observations, verification

    @staticmethod
    def append_batch(
        harness: LedgerHarness,
        report: Path,
        run: dict,
        artifact: dict,
        observations: list[dict],
        verification: dict,
    ) -> list[dict]:
        return append_verification_batch(
            harness.root,
            run_event=run,
            artifact_event=artifact,
            observation_events=observations,
            verification_event=verification,
            expected_heads=harness.heads,
            artifact_file=report,
        )

    def test_batch_commits_distinct_events_and_stamps_impl_verify(self) -> None:
        harness, report, run, artifact, observations, verification = self.make_batch(
            "happy"
        )

        events = self.append_batch(
            harness, report, run, artifact, observations, verification
        )

        self.assertEqual(
            [
                "run_recorded",
                "artifact_registered",
                "observation_recorded",
                "verification_recorded",
            ],
            [event["event_type"] for event in events],
        )
        self.assertEqual("impl-verify", events[-1]["payload"]["emitted_by"])
        self.assertFalse(verification_batch_transaction_path(harness.root).exists())
        graph = load_graph(harness.root)
        self.assertIn(run["payload"]["run_id"], graph.runs)
        self.assertIn(artifact["payload"]["artifact_id"], graph.artifacts)

    def test_normal_batch_reuses_its_one_locked_projection(self) -> None:
        harness, report, run, artifact, observations, verification = self.make_batch(
            "one-projection"
        )
        expected_heads = harness.heads

        with patch("lineage.model.build_graph", wraps=model.build_graph) as replay:
            append_verification_batch(
                harness.root,
                run_event=run,
                artifact_event=artifact,
                observation_events=observations,
                verification_event=verification,
                expected_heads=expected_heads,
                artifact_file=report,
            )

        self.assertEqual(1, replay.call_count)

    def test_batch_keeps_multihead_reconciliation_refusal(self) -> None:
        harness, report, run, artifact, observations, verification = self.make_batch(
            "multihead"
        )
        common_parent = harness.heads
        for suffix in ("one", "two"):
            harness.unchecked(
                f"evt-batch-multihead-{suffix}",
                "run_recorded",
                {
                    "run_id": f"run-batch-multihead-{suffix}",
                    "run_type": "implementation",
                    "ref_set": harness.base_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                parents=common_parent,
                scope=harness.scope(harness.base_refs),
            )
        self.assertEqual(2, len(harness.heads))

        with self.assertRaisesRegex(GraphError, "MULTI_PARENT_REQUIRES_RECONCILIATION"):
            self.append_batch(
                harness, report, run, artifact, observations, verification
            )
        self.assertEqual(2, len(load_graph(harness.root).heads))

    def test_pending_batch_refuses_readers_and_recovers_after_every_write(self) -> None:
        for interrupt_after in range(4):
            with self.subTest(interrupt_after=interrupt_after):
                harness, report, run, artifact, observations, verification = (
                    self.make_batch(f"write-{interrupt_after}")
                )
                original = model._write_event_file
                calls = 0

                def interrupt_after_write(
                    directory: Path,
                    event: dict,
                    original_write: object = original,
                    interrupted_at: int = interrupt_after,
                ) -> Path:
                    nonlocal calls
                    assert callable(original_write)
                    written = original_write(directory, event)
                    if calls == interrupted_at:
                        raise RuntimeError("simulated interruption")
                    calls += 1
                    return written

                with (
                    patch(
                        "lineage.model._write_event_file",
                        side_effect=interrupt_after_write,
                    ),
                    self.assertRaisesRegex(RuntimeError, "simulated interruption"),
                ):
                    self.append_batch(
                        harness, report, run, artifact, observations, verification
                    )
                self.assertTrue(
                    verification_batch_transaction_path(harness.root).exists()
                )
                with self.assertRaisesRegex(
                    LedgerError, "VERIFICATION_BATCH_RECOVERY_REQUIRED"
                ):
                    load_graph(harness.root)

                recovered = recover_verification_batch(
                    harness.root, artifact_file=report
                )
                self.assertIsNotNone(recovered)
                self.assertFalse(
                    verification_batch_transaction_path(harness.root).exists()
                )
                self.assertEqual(4, len(recovered or []))
                self.assertIsNone(
                    recover_verification_batch(harness.root, artifact_file=report)
                )
                self.assertIn(
                    artifact["payload"]["artifact_id"],
                    load_graph(harness.root).artifacts,
                )

    def test_pending_batch_after_journal_requires_current_report_bytes(self) -> None:
        harness, report, run, artifact, observations, verification = self.make_batch(
            "mutated"
        )
        with (
            patch(
                "lineage.model._write_event_file",
                side_effect=RuntimeError("interrupt before first event"),
            ),
            self.assertRaisesRegex(RuntimeError, "interrupt before first event"),
        ):
            self.append_batch(
                harness, report, run, artifact, observations, verification
            )
        report.write_text("# Mutated after journal\n", encoding="utf-8")

        with self.assertRaisesRegex(GraphError, "ARTIFACT_DIGEST_BYTES_MISMATCH"):
            recover_verification_batch(harness.root, artifact_file=report)
        self.assertTrue(verification_batch_transaction_path(harness.root).exists())
        report.unlink()
        with self.assertRaises(LedgerError):
            recover_verification_batch(harness.root, artifact_file=report)
        self.assertTrue(verification_batch_transaction_path(harness.root).exists())

    def test_pending_batch_without_explicit_report_refuses_recovery(self) -> None:
        harness, report, run, artifact, observations, verification = self.make_batch(
            "missing-input"
        )
        with (
            patch(
                "lineage.model._write_event_file",
                side_effect=RuntimeError("interrupt before first event"),
            ),
            self.assertRaises(RuntimeError),
        ):
            self.append_batch(
                harness, report, run, artifact, observations, verification
            )
        with self.assertRaisesRegex(
            LedgerError, "VERIFICATION_BATCH_ARTIFACT_FILE_REQUIRED"
        ):
            recover_verification_batch(harness.root)

    def test_cli_commits_and_recovers_the_fixed_verification_batch(self) -> None:
        harness, report, run, artifact, observations, verification = self.make_batch(
            "cli-happy"
        )
        request = harness.root / "verification-batch-request.json"
        request.write_text(
            json.dumps(
                {
                    "run_event": run,
                    "artifact_event": artifact,
                    "observation_events": observations,
                    "verification_event": verification,
                }
            ),
            encoding="utf-8",
        )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = cli_main(
                [
                    "impl-verify-batch",
                    "--root",
                    str(harness.root),
                    "--request",
                    str(request),
                    "--artifact-file",
                    str(report),
                    "--expected-heads",
                    ",".join(harness.heads),
                ]
            )
        self.assertEqual(0, exit_code)
        self.assertEqual("complete", json.loads(output.getvalue())["status"])

        (
            pending,
            pending_report,
            pending_run,
            pending_artifact,
            pending_observations,
            pending_verification,
        ) = self.make_batch("cli-recovery")
        with (
            patch(
                "lineage.model._write_event_file",
                side_effect=RuntimeError("interrupt before first event"),
            ),
            self.assertRaisesRegex(RuntimeError, "interrupt before first event"),
        ):
            self.append_batch(
                pending,
                pending_report,
                pending_run,
                pending_artifact,
                pending_observations,
                pending_verification,
            )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = cli_main(
                [
                    "recover-verification-batch",
                    "--root",
                    str(pending.root),
                    "--artifact-file",
                    str(pending_report),
                ]
            )
        self.assertEqual(0, exit_code)
        recovered = json.loads(output.getvalue())
        self.assertTrue(recovered["recovered"])
        self.assertEqual(4, len(recovered["events"]))

    def test_ordinary_writer_refuses_an_interrupted_initialization(self) -> None:
        with tempfile.TemporaryDirectory(prefix="lineage-init-pending-") as raw_root:
            root = Path(raw_root)
            refs = ref_set("repo-init-pending", "toolkit", "base")
            original_recovery = model._recover_initialization_locked
            recovery_calls = 0

            def interrupt_after_journal(initialization_root: Path) -> list[dict] | None:
                nonlocal recovery_calls
                recovery_calls += 1
                if recovery_calls == 2:
                    raise RuntimeError("interrupt after init journal")
                return original_recovery(initialization_root)

            with (
                patch(
                    "lineage.model._recover_initialization_locked",
                    side_effect=interrupt_after_journal,
                ),
                self.assertRaisesRegex(RuntimeError, "interrupt after init journal"),
            ):
                init_ledger(
                    root,
                    project_id="project-init-pending",
                    project_key="example/init-pending",
                    repo_id="repo-init-pending",
                    repo_key="github.com/example/init-pending",
                    initial_ref_set=refs,
                )
            self.assertTrue(initialization_transaction_path(root).exists())
            with self.assertRaisesRegex(
                LedgerError, "LEDGER_INITIALIZATION_RECOVERY_REQUIRED"
            ):
                append_lifecycle_event(
                    root,
                    {
                        "event_id": "evt-init-pending-ordinary",
                        "event_type": "run_recorded",
                        "project": {
                            "project_id": "project-init-pending",
                            "project_key": "example/init-pending",
                        },
                        "scope": [
                            {"repo_id": "repo-init-pending", "component": "toolkit"}
                        ],
                        "payload": {
                            "run_id": "run-init-pending-ordinary",
                            "run_type": "implementation",
                            "ref_set": refs,
                            "input_artifact_ids": [],
                            "status": "completed",
                        },
                    },
                    "GENESIS",
                )

    def test_one_head_append_reuses_its_locked_projection(self) -> None:
        harness = LedgerHarness()
        self.addCleanup(harness.close)
        expected_heads = harness.heads
        event = harness.raw_event(
            "evt-one-projection",
            "run_recorded",
            {
                "run_id": "run-one-projection",
                "run_type": "implementation",
                "ref_set": harness.base_refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=harness.scope(harness.base_refs),
        )
        with patch("lineage.model.build_graph", wraps=model.build_graph) as replay:
            append_lifecycle_event(harness.root, event, expected_heads)
        self.assertEqual(1, replay.call_count)

    def test_carry_query_uses_preordered_index_without_resorting(self) -> None:
        refs_a = validate_ref_set(ref_set("repo-carry", "toolkit", "a"), "refs_a")
        refs_b = validate_ref_set(ref_set("repo-carry", "toolkit", "b"), "refs_b")
        refs_c = validate_ref_set(ref_set("repo-carry", "toolkit", "c"), "refs_c")
        refs_d = validate_ref_set(ref_set("repo-carry", "toolkit", "d"), "refs_d")
        index = CarriedHeadIndex()
        index.add("merge", refs_a, refs_c)
        index.add("cherry_pick", refs_b, refs_c)
        index.add("merge", refs_c, refs_d)

        with patch("lineage.schema.sorted", side_effect=AssertionError("resorted")):
            carried = index.carried_into(refs_d)
        self.assertEqual([refs_d, refs_c, refs_a, refs_b], carried)

    def test_carry_query_preserves_legacy_fixed_point_discovery_order(self) -> None:
        refs = {
            name: validate_ref_set(
                ref_set("repo-carry-order", "toolkit", name), f"refs_{name}"
            )
            for name in ("a", "b", "e", "f", "g", "target")
        }
        index = CarriedHeadIndex()
        # A fixed-point scan sees E at edge three, which makes F and G visible
        # later in that same pass; A and B were earlier edges and wait for pass
        # two. A breadth-first walk would incorrectly return A/B before F/G.
        index.add("merge", refs["a"], refs["e"])
        index.add("merge", refs["b"], refs["f"])
        index.add("merge", refs["e"], refs["target"])
        index.add("merge", refs["f"], refs["e"])
        index.add("merge", refs["g"], refs["f"])

        with patch("lineage.schema.sorted", side_effect=AssertionError("resorted")):
            carried = index.carried_into(refs["target"])

        self.assertEqual(
            [
                refs["target"],
                refs["e"],
                refs["f"],
                refs["g"],
                refs["a"],
                refs["b"],
            ],
            carried,
        )

    def test_carry_cache_invalidates_only_affected_closures(self) -> None:
        refs = {
            name: validate_ref_set(
                ref_set("repo-carry-cache", "toolkit", name), f"refs_{name}"
            )
            for name in ("a", "b", "c", "d", "new", "revert")
        }
        index = CarriedHeadIndex()
        index.add("merge", refs["a"], refs["b"])
        index.add("merge", refs["c"], refs["d"])
        index.carried_into(refs["b"])
        index.carried_into(refs["d"])
        unaffected = index.closures[refs["d"].signature]

        index.add("merge", refs["new"], refs["b"])

        self.assertNotIn(refs["b"].signature, index.closures)
        self.assertIs(unaffected, index.closures[refs["d"].signature])
        index.add("revert", refs["revert"], refs["b"])
        self.assertIs(unaffected, index.closures[refs["d"].signature])

    def test_carry_telemetry_counts_discoveries_not_stale_heap_entries(self) -> None:
        refs = {
            name: validate_ref_set(
                ref_set("repo-carry-telemetry", "toolkit", name), f"refs_{name}"
            )
            for name in ("a", "b", "target", "x")
        }
        index = CarriedHeadIndex()
        # B queues X at sequence four; A then finds its earlier sequence-three
        # arrival, leaving exactly one stale heap entry for X.
        index.add("merge", refs["b"], refs["target"])
        index.add("merge", refs["a"], refs["target"])
        index.add("merge", refs["x"], refs["a"])
        index.add("merge", refs["x"], refs["b"])
        collector = StageCollector()

        with collecting(collector):
            self.assertEqual(
                [refs["target"], refs["b"], refs["a"], refs["x"]],
                index.carried_into(refs["target"]),
            )

        self.assertEqual(3, collector.values["carry.reached_states"]["calls"])

    def test_graph_cache_hits_per_target_without_cross_load_leakage(self) -> None:
        harness = LedgerHarness()
        self.addCleanup(harness.close)
        refs_b = ref_set(harness.primary_repo_id, harness.primary_component, "memo-b")
        refs_c = ref_set(harness.primary_repo_id, harness.primary_component, "memo-c")
        harness.integrate(
            "memo-one",
            operation="merge",
            expected_refs=harness.base_refs,
            result_refs=refs_b,
            reason="first memoized carry move",
        )
        harness.integrate(
            "memo-two",
            operation="cherry_pick",
            expected_refs=refs_b,
            result_refs=refs_c,
            reason="second memoized carry move",
        )
        first_graph = load_graph(harness.root)
        first_collector = StageCollector()
        with collecting(first_collector):
            first = first_graph.heads_carried_into(refs_c)
            traversed_once = first_collector.values["carry.traversal_edges"]["calls"]
            second = first_graph.heads_carried_into(refs_c)

        self.assertEqual(first, second)
        self.assertEqual(
            traversed_once,
            first_collector.values["carry.traversal_edges"]["calls"],
        )
        self.assertEqual(1, first_collector.values["carry.closure_misses"]["calls"])
        self.assertEqual(1, first_collector.values["carry.closure_hits"]["calls"])

        second_graph = load_graph(harness.root)
        self.assertIsNot(
            first_graph.carried_head_index, second_graph.carried_head_index
        )
        self.assertEqual({}, second_graph.carried_head_index.closures)
        second_collector = StageCollector()
        with collecting(second_collector):
            self.assertEqual(first, second_graph.heads_carried_into(refs_c))
        self.assertEqual(1, second_collector.values["carry.closure_misses"]["calls"])

    def test_validated_ref_set_mutation_invalidates_its_cached_signature(self) -> None:
        refs = validate_ref_set(ref_set("repo-frozen", "toolkit", "one"), "refs")
        before = refs.signature

        refs[0]["head"] = "git:" + "0" * 40

        self.assertNotEqual(before, refs.signature)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
