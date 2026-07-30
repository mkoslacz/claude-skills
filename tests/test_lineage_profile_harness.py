"""Contract tests for the opt-in lineage profile registry."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from lineage.cli import SUBCOMMAND_HANDLERS
from lineage.model import load_graph
from lineage.snapshot import create_snapshot
from lineage.profile_instrumentation import StageCollector, collecting
from lineage.profile_harness import (
    COMMAND_CLASSIFICATIONS,
    DEFAULT_LINEAR_EVENT_COUNT,
    ProfileHarness,
    ProfileTemplates,
    READ_STAGES,
    REAL_SHAPE_EVENT_COUNT,
    REAL_SHAPE_HEAD_MOVEMENT_COUNT,
    ROUTINE_OPERATIONS,
    dispatcher_partition,
    profile_census,
    scan_skill_command_sites,
    validate_profile_report,
    validate_registry,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_LINEAR_EVENT_COUNT = 32


class ProfileRegistryTests(unittest.TestCase):
    def test_dispatcher_partition_is_complete_and_names_all_recovery_exclusions(
        self,
    ) -> None:
        partition = dispatcher_partition()

        self.assertEqual(set(SUBCOMMAND_HANDLERS), set(COMMAND_CLASSIFICATIONS))
        self.assertEqual(
            {
                "snapshot",
                "verify-snapshot",
                "append",
                "record-integration",
                "register-artifact",
                "verify-artifact",
                "ingest-review",
                "ingest-proposal",
                "ingest-findings",
                "ingest-merged-review",
                "impl-verify-record",
                "resolve",
                "project-cases",
                "active-planning-set",
                "lint",
            },
            {item.command for item in partition["routine"]},
        )
        self.assertEqual(
            {
                "init",
                "recover-init",
                "legacy-bootstrap-preflight",
                "bootstrap-legacy-ledger",
                "recover-legacy-bootstrap",
                "verify-legacy-archive",
                "legacy-detached-verify-preflight",
            },
            {item.command for item in partition["recovery"]},
        )
        self.assertTrue(all(item.reason for item in partition["recovery"]))

    def test_registry_has_a_real_public_row_for_every_routine_handler(self) -> None:
        validate_registry()
        routine = {item.command for item in dispatcher_partition()["routine"]}
        covered = {
            item.command for item in ROUTINE_OPERATIONS if item.command is not None
        }

        self.assertTrue(routine <= covered)
        self.assertTrue(
            all(item.public_api.startswith("lineage.") for item in ROUTINE_OPERATIONS)
        )
        self.assertTrue(all(item.stages for item in ROUTINE_OPERATIONS))

    def test_active_planning_operation_is_a_zero_write_public_read(self) -> None:
        operation = next(
            item
            for item in ROUTINE_OPERATIONS
            if item.operation_id == "active-planning-set"
        )

        self.assertEqual("active-planning-set", operation.command)
        self.assertEqual("read", operation.kind)
        self.assertEqual("wide", operation.scenario)
        self.assertEqual("complete", operation.expected_status)
        self.assertEqual(0, operation.event_delta)
        self.assertEqual(READ_STAGES, operation.stages)
        self.assertEqual(
            "lineage.active_planning.project_active_planning_set", operation.public_api
        )

    def test_missing_dispatcher_classification_fails_closed(self) -> None:
        classifications = dict(COMMAND_CLASSIFICATIONS)
        classifications.pop("lint")

        with self.assertRaisesRegex(
            ValueError, "UNCLASSIFIED_DISPATCHER_COMMANDS:lint"
        ):
            dispatcher_partition(classifications=classifications)

    def test_recovery_row_cannot_sneak_into_routine_suite(self) -> None:
        mutated = (
            *ROUTINE_OPERATIONS,
            ROUTINE_OPERATIONS[2].__class__(
                operation_id="forbidden-recovery-row",
                command="init",
                kind="write",
                scenario="forbidden",
                expected_status="complete",
                event_delta=2,
                stages=("writer.lock_wait",),
                public_api="lineage.cli.run_init",
            ),
        )

        with self.assertRaisesRegex(
            ValueError, "RECOVERY_COMMAND_IN_ROUTINE_SUITE:init"
        ):
            validate_registry(operations=mutated)

    def test_skill_site_scan_and_census_are_derived_from_real_skill_documents(
        self,
    ) -> None:
        root = REPOSITORY_ROOT
        sites = scan_skill_command_sites(root)
        census = profile_census(root)

        self.assertIn("lint", sites)
        self.assertIn("resolve", sites)
        self.assertEqual(sorted(SUBCOMMAND_HANDLERS), census["dispatcher_commands"])
        self.assertEqual(15, len(census["routine"]))
        self.assertEqual(7, len(census["recovery"]))

    def test_unknown_skill_command_site_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "example" / "SKILL.md"
            skill.parent.mkdir()
            skill.write_text(
                "python3 references/lineage-v4.py imaginary-command --root .\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                ValueError, "UNKNOWN_SKILL_COMMAND_SITE:imaginary-command"
            ):
                profile_census(root)


class ProfileTemplateTests(unittest.TestCase):
    def test_templates_are_deterministic_and_include_ledger_and_document_bytes(
        self,
    ) -> None:
        with (
            ProfileTemplates(linear_event_count=TEST_LINEAR_EVENT_COUNT) as first,
            ProfileTemplates(linear_event_count=TEST_LINEAR_EVENT_COUNT) as second,
        ):
            first_manifests = {
                name: template.manifest for name, template in first.templates.items()
            }
            second_manifests = {
                name: template.manifest for name, template in second.templates.items()
            }

            self.assertEqual(first_manifests, second_manifests)
            for template in first.templates.values():
                paths = {entry["path"] for entry in template.manifest["entries"]}
                self.assertTrue(
                    any(path.startswith(".review-lineage/") for path in paths),
                    template.name,
                )
                self.assertTrue(
                    any(path.startswith("docs/") for path in paths), template.name
                )
            multirepo = first.templates["multirepo"]
            self.assertEqual(2, multirepo.metadata["repository_count"])
            self.assertEqual(2, len(load_graph(multirepo.root).repositories))
            linear = first.templates["linear"]
            self.assertEqual(
                TEST_LINEAR_EVENT_COUNT, linear.metadata["linear_event_count"]
            )
            self.assertEqual(TEST_LINEAR_EVENT_COUNT, linear.counts["events"])

    def test_real_shape_is_exact_and_keeps_carry_and_verification_semantics(
        self,
    ) -> None:
        with ProfileTemplates(linear_event_count=TEST_LINEAR_EVENT_COUNT) as templates:
            real_shape = templates.templates["real-shape"]
            graph = load_graph(real_shape.root)

        topology = real_shape.metadata["topology"]
        self.assertEqual(REAL_SHAPE_EVENT_COUNT, real_shape.counts["events"])
        self.assertEqual(REAL_SHAPE_EVENT_COUNT, topology["event_count"])
        self.assertEqual(REAL_SHAPE_HEAD_MOVEMENT_COUNT, topology["head_movements"])
        self.assertEqual(1, topology["healthy_heads"])
        self.assertEqual(2, topology["attempts"])
        self.assertEqual(1, topology["verification_records"])
        self.assertEqual(REAL_SHAPE_HEAD_MOVEMENT_COUNT, len(graph.head_moves))
        self.assertEqual(
            "verified_resolved",
            graph.cases["case-profile-real-shape-verified"]["outcome"],
        )
        self.assertEqual(
            "merged",
            graph.attempts["attempt-profile-real-shape-pending"]["integration_state"],
        )

    def test_real_shape_exposes_structural_baseline_counters_without_time_gate(
        self,
    ) -> None:
        operation = next(
            item for item in ROUTINE_OPERATIONS if item.operation_id == "load-graph"
        )
        report = ProfileHarness(
            REPOSITORY_ROOT,
            samples=5,
            warmups=0,
            linear_event_count=TEST_LINEAR_EVENT_COUNT,
        ).run((operation,))

        counters = {
            row["stage"]: row["calls"]
            for row in report["operations"][0]["samples"][0]["counters"]
        }
        self.assertEqual(REAL_SHAPE_EVENT_COUNT, counters["fixture.events"])
        self.assertEqual(REAL_SHAPE_EVENT_COUNT - 1, counters["fixture.causal_edges"])
        self.assertEqual(REAL_SHAPE_HEAD_MOVEMENT_COUNT, counters["fixture.head_moves"])
        self.assertEqual(0, counters["cache.memoized_closure_hits"])
        self.assertGreater(counters["signature.ref_set_reuses"], 0)

    def test_branch_fixture_proves_ambiguity_reconciliation_and_clone_boundary(
        self,
    ) -> None:
        with ProfileTemplates(linear_event_count=TEST_LINEAR_EVENT_COUNT) as templates:
            branch = templates.templates["branch-reconcile"]
            linear = templates.templates["linear"]
            self.assertEqual("ambiguous", branch.metadata["ambiguous_status"])
            self.assertEqual("complete", branch.metadata["complete_status"])

            linear_collector = StageCollector()
            with collecting(linear_collector):
                load_graph(linear.root)
            branch_collector = StageCollector()
            with collecting(branch_collector):
                load_graph(branch.root)

            self.assertNotIn("graph.clone", linear_collector.values)
            self.assertGreater(branch_collector.values["graph.clone"]["calls"], 0)
            templates.assert_unchanged("branch-reconcile")


class ProfileRunnerTests(unittest.TestCase):
    def test_runner_emits_five_raw_samples_cprofile_and_writer_isolation(self) -> None:
        selected_ids = {
            "load-graph-branch-reconcile",
            "append-conflict",
            "ingest-findings-document",
        }
        selected = tuple(
            spec for spec in ROUTINE_OPERATIONS if spec.operation_id in selected_ids
        )

        report = ProfileHarness(
            REPOSITORY_ROOT,
            samples=5,
            warmups=0,
            linear_event_count=TEST_LINEAR_EVENT_COUNT,
        ).run(selected)

        validate_profile_report(report)
        self.assertEqual(5, report["measurement"]["samples_per_operation"])
        self.assertEqual(
            TEST_LINEAR_EVENT_COUNT, report["measurement"]["linear_event_count"]
        )
        operations = {
            operation["operation_id"]: operation for operation in report["operations"]
        }
        self.assertEqual(selected_ids, set(operations))
        self.assertTrue(
            all(len(operation["samples"]) == 5 for operation in operations.values())
        )
        conflict = operations["append-conflict"]
        self.assertTrue(
            all(sample["status"] == "stale" for sample in conflict["samples"])
        )
        self.assertTrue(
            all(
                sample["isolation"]["event_delta"] == 1
                for sample in conflict["samples"]
            )
        )
        branch = operations["load-graph-branch-reconcile"]
        self.assertTrue(
            any(
                counter["stage"] == "graph.clone"
                for counter in branch["samples"][0]["counters"]
            )
        )
        function_names = {
            row["function"] for row in branch["function_profile"]["function_rows"]
        }
        self.assertIn("lineage.model._clone_projection", function_names)

    def test_runner_requires_five_samples(self) -> None:
        with self.assertRaisesRegex(
            ValueError, "PROFILE_REQUIRES_AT_LEAST_FIVE_SAMPLES"
        ):
            ProfileHarness(REPOSITORY_ROOT, samples=4)

    def test_active_planning_profile_sample_remains_read_only(self) -> None:
        operation = next(
            item
            for item in ROUTINE_OPERATIONS
            if item.operation_id == "active-planning-set"
        )
        report = ProfileHarness(
            REPOSITORY_ROOT,
            samples=5,
            warmups=0,
            linear_event_count=TEST_LINEAR_EVENT_COUNT,
        ).run((operation,))

        measured = report["operations"][0]
        self.assertEqual("active-planning-set", measured["operation_id"])
        self.assertTrue(
            all(sample["status"] == "complete" for sample in measured["samples"])
        )
        self.assertTrue(
            all(
                sample["isolation"]["event_delta"] == 0
                for sample in measured["samples"]
            )
        )

    def test_linear_history_scale_is_explicit_and_has_a_512_event_default(self) -> None:
        self.assertEqual(
            DEFAULT_LINEAR_EVENT_COUNT,
            ProfileHarness(REPOSITORY_ROOT).linear_event_count,
        )
        with self.assertRaisesRegex(ValueError, "PROFILE_LINEAR_EVENT_COUNT_MINIMUM:6"):
            ProfileHarness(REPOSITORY_ROOT, linear_event_count=5)


class ProfileLauncherTests(unittest.TestCase):
    def test_launcher_refuses_explicit_current_directory_as_writer_root(self) -> None:
        launcher = REPOSITORY_ROOT / "references" / "lineage-profile.py"
        completed = subprocess.run(
            [sys.executable, "-B", str(launcher), "--root", "."],
            cwd=REPOSITORY_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(2, completed.returncode)
        self.assertIn("PROFILE_WRITER_ROOT_FORBIDDEN", completed.stderr)

    def test_launcher_refuses_output_inside_source_checkout(self) -> None:
        launcher = REPOSITORY_ROOT / "references" / "lineage-profile.py"
        forbidden = REPOSITORY_ROOT / "profile-report-forbidden.json"
        self.assertFalse(forbidden.exists())
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run(
                [sys.executable, "-B", str(launcher), "--output", str(forbidden)],
                cwd=directory,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(2, completed.returncode)
        self.assertIn("PROFILE_OUTPUT_MUST_BE_OUTSIDE_SOURCE_ROOT", completed.stderr)
        self.assertFalse(forbidden.exists())

    def test_launcher_writes_bounded_external_observation_without_graph_mutation(
        self,
    ) -> None:
        launcher = REPOSITORY_ROOT / "references" / "lineage-profile.py"
        events = REPOSITORY_ROOT / ".review-lineage" / "v4" / "events"
        before = {
            path.name: path.read_bytes()
            for path in events.glob("*.json")
            if path.is_file()
        }
        identity = create_snapshot(
            REPOSITORY_ROOT,
            repo_id="repo-claude-skills-profile-test",
            repo_key="github.com/example/claude-skills-profile-test",
            component="toolkit",
        )["ref_set"]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "observation.json"
            completed = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(launcher),
                    "--root",
                    str(REPOSITORY_ROOT),
                    "--operations",
                    "load-graph",
                    "--samples",
                    "5",
                    "--warmups",
                    "0",
                    "--observation-output",
                    str(output),
                    "--observed-ref-set",
                    json.dumps(identity),
                    "--host-wait-facts",
                    json.dumps(
                        {
                            "source": "profile-launcher-test",
                            "queue_wait_ns": 17,
                            "dispatch_wait_ns": 23,
                            "queue_depth": 2,
                        }
                    ),
                ],
                cwd=directory,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(0, completed.returncode, completed.stderr)
            self.assertEqual("", completed.stdout)
            receipt = json.loads(output.read_text(encoding="utf-8"))

        after = {
            path.name: path.read_bytes()
            for path in events.glob("*.json")
            if path.is_file()
        }
        self.assertEqual(before, after)
        self.assertEqual("lineage-profile-observation/v1", receipt["schema"])
        self.assertEqual(identity, receipt["ref_identity"])
        self.assertEqual(17, receipt["host_wait_facts"]["queue_wait_ns"])
        self.assertEqual(
            ["load-graph"],
            [row["operation_id"] for row in receipt["stage_durations"]],
        )

    def test_launcher_refuses_unknown_profile_operation_before_running(self) -> None:
        launcher = REPOSITORY_ROOT / "references" / "lineage-profile.py"
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(launcher),
                    "--operations",
                    "unknown-profile-operation",
                ],
                cwd=directory,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(2, completed.returncode)
        self.assertIn("PROFILE_UNKNOWN_OPERATION", completed.stderr)

    def test_launcher_requires_ref_identity_before_observing(self) -> None:
        launcher = REPOSITORY_ROOT / "references" / "lineage-profile.py"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "observation.json"
            completed = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(launcher),
                    "--operations",
                    "load-graph",
                    "--observation-output",
                    str(output),
                ],
                cwd=directory,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertFalse(output.exists())

        self.assertEqual(2, completed.returncode)
        self.assertIn("PROFILE_OBSERVATION_REF_IDENTITY_REQUIRED", completed.stderr)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
