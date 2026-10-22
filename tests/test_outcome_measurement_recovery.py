"""Public protected recovery: original native failure, one new reading, immutable proof."""

from __future__ import annotations

import json
import io
import importlib
from contextlib import ExitStack, contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tests.outcome_recovery_fixture import TOOLKIT, RecoveryFixture
from tests.test_round_close import git
from references import finding_guard
from tools import (
    codex_native,
    outcome_measurement_recovery as recovery,
    report_preflight,
    context_packet,
    round_close,
    round_evidence,
)

try:
    ZSTD = importlib.import_module("compression.zstd")
except ImportError:
    ZSTD = None


@contextmanager
def moved(path: Path):
    saved = path.with_name(path.name + ".moved")
    path.rename(saved)
    try:
        yield
    finally:
        saved.rename(path)


class PlumbruleRecoveryFixture(RecoveryFixture):
    """Physical consumer artifact root differs from canonical lifecycle identity."""

    guide = RecoveryFixture.guide.replace("docs/", "docs/plumbrule/", 1)
    goal = RecoveryFixture.goal.replace("docs/", "docs/plumbrule/", 1)
    impl = RecoveryFixture.impl.replace("docs/", "docs/plumbrule/", 1)
    verification = RecoveryFixture.verification.replace("docs/", "docs/plumbrule/", 1)
    sources = tuple(
        path.replace("docs/", "docs/plumbrule/", 1) for path in RecoveryFixture.sources
    )
    root_outcomes = tuple(
        path.replace("docs/", "docs/plumbrule/", 1)
        for path in RecoveryFixture.root_outcomes
    )
    outcome = root_outcomes[5]
    recovered_report = RecoveryFixture.recovered_report.replace(
        "docs/", "docs/plumbrule/", 1
    )


class StoppedRecoveryFixture(RecoveryFixture):
    def add_root_outcome(self, index: int) -> None:
        if index == 0:
            self.record_observation(5, 1, set(), set(), set())
            self.commit(
                "second real unchanged observation derives STALL before closing outcomes"
            )
        super().add_root_outcome(index)


def caller_context(fixture: RecoveryFixture) -> dict:
    """Ordinary public input can be authored without using the prepare command."""
    directory = fixture.records / "recovery"
    directory.mkdir(exist_ok=True)
    spec = {
        "schema": recovery.SCHEMA,
        "root": str(fixture.root),
        "expected_base": git(fixture.root, "rev-parse", "HEAD"),
        "guide": fixture.guide,
        "verification": fixture.verification,
        "ledger": "ledger.md",
        "outcomes": fixture.outcomes,
        "outcome_accounting": fixture.accounting,
        "source_report": fixture.outcome,
        "effect_refs": [fixture.effect],
        "provenance_changes": [],
        "original": {
            "context": str(fixture.original_context),
            "measurement": fixture.failed_record,
            "native": fixture.original_native,
            "call_id": "call-1",
        },
        "repair": fixture.repair,
        "authorization": fixture.authorization,
        "output": fixture.recovered_report,
        "orchestrator_owner": "fixture-orchestrator",
        "command": fixture.command,
    }
    subject = recovery._source_subject(fixture.root, spec, live=True)
    spec["provenance_diffs"] = subject["provenance_diffs"]
    spec["failed_capture"] = recovery._original_failure(fixture.root, spec, subject)
    spec["authorized_capture"] = recovery._authorization(fixture.authorization)
    return {
        "task_class": "verification",
        "execution_runtime": "codex",
        "orchestrator_runtime": "codex",
        "record": str(directory / "native.json"),
        "calls": str(directory / "calls.json"),
        "outcome_measurement_recovery": spec,
        "protected_dispatch": {
            "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
            "root": str(fixture.root),
            "toolkit_root": str(round_close.TOOLKIT_ROOT),
            "expected_base": spec["expected_base"],
            "source_paths": subject["inventory"],
            "instruction": recovery.instruction(spec),
            "envelope": {
                "collections": [str(fixture.collection)],
                "reasoning_tier": "high",
                "start_profile": "default",
                "outcome_measurement_recovery": spec,
            },
        },
    }


class OutcomeMeasurementRecoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        base = Path(self.directory.name).resolve()
        root = base / "consumer"
        root.mkdir()
        fixture_class = (
            PlumbruleRecoveryFixture
            if self._testMethodName
            == "test_public_reading_is_draft_then_immutable_committed_proof"
            else RecoveryFixture
        )
        if self._testMethodName == "test_public_launch_cannot_bypass_derived_stall":
            fixture_class = StoppedRecoveryFixture
        self.fixture = fixture_class(root, base / "native")

    def test_public_reading_is_draft_then_immutable_committed_proof(self) -> None:
        fixture = self.fixture
        result, draft = fixture.report_draft()
        text = draft.read_text()
        effect = round_close.canonical_ref(fixture.effect)
        proof = recovery.validate_report(fixture.root, fixture.recovered_report, text)
        self.assertEqual(proof.achieved_refs, {effect})
        self.assertEqual(proof.effect_refs, {effect})
        self.assertIsNone(proof.publication_commit)
        self.assertEqual(proof.measurement_cost_seconds, 0.25)
        self.assertEqual(result["implementation_attempts_added"], 0)
        self.assertFalse((fixture.root / fixture.recovered_report).exists())
        self.assertEqual(report_preflight.source_errors(text, "outcome"), [])
        self.assertIn(fixture.failed_record, proof.evidence_paths)
        product = fixture.root / "src/product.py"
        original_product = product.read_text()
        product.write_text("changed_after_measurement = True\n")
        with self.assertRaisesRegex(ValueError, "changed after measurement"):
            recovery.validate_report(fixture.root, fixture.recovered_report, text)
        product.write_text(original_product)
        fixture.write(fixture.recovered_report, text)
        published = fixture.commit("publish the independent recovery reading")
        committed = recovery.validate_report(
            fixture.root, fixture.recovered_report, text
        )
        self.assertEqual(committed.publication_commit, published)
        self.assertEqual(committed.achieved_refs, {effect})
        # A committed recovery validates against the evidence it recorded,
        # even once the original native rollout is pruned.
        Path(fixture.original_native).unlink()
        pruned = recovery.validate_report(fixture.root, fixture.recovered_report, text)
        self.assertEqual(pruned.achieved_refs, {effect})

    def test_valid_miss_retains_original_effect_without_successor(self) -> None:
        fixture = self.fixture
        _, draft = fixture.report_draft(classification="off-target", positive=False)
        text = draft.read_text()
        proof = recovery.validate_report(fixture.root, fixture.recovered_report, text)
        self.assertEqual(proof.achieved_refs, set())
        self.assertEqual(proof.effect_refs, {fixture.effect})
        self.assertEqual(proof.original_classes, ((fixture.effect, "not read"),))
        artifact, _ = report_preflight._guard()._artifact_from_text(
            fixture.recovered_report, text
        )
        self.assertEqual(artifact.findings, [])
        measurements = recovery._rows(text, "## Measurements", "| Finding |")
        self.assertEqual(
            [(row[0].strip("`"), row[1]) for row in measurements],
            [(fixture.effect, "A")],
        )

    def test_invalid_measurement_cannot_close_or_display_achieved(self) -> None:
        fixture = self.fixture
        _, draft = fixture.report_draft(classification="achieved", valid=False)
        text = draft.read_text()
        proof = recovery.validate_report(fixture.root, fixture.recovered_report, text)
        self.assertEqual(proof.achieved_refs, set())
        measurements = recovery._rows(text, "## Measurements", "| Finding |")
        self.assertEqual(
            [(row[0].strip("`"), row[1]) for row in measurements],
            [(fixture.effect, "not read")],
        )
        self.assertEqual(proof.measurement_cost_seconds, 0.25)

    def test_native_consent_must_follow_failure_and_remain_unused(self) -> None:
        fixture = self.fixture
        path = Path(fixture.authorization["native"])
        original = path.read_text()
        rows = [json.loads(line) for line in original.splitlines()]
        rows[-1]["timestamp"] = "2097-01-01T00:00:00Z"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        with self.assertRaisesRegex(ValueError, "consent predates"):
            fixture.prepare()
        path.write_text(original)
        rows = [json.loads(line) for line in original.splitlines()]
        rows.append(
            {
                "type": "response_item",
                "timestamp": "2098-02-01T00:00:03Z",
                "payload": {
                    "type": "function_call",
                    "name": "plumbrule_workspace",
                    "arguments": json.dumps(fixture.measurement_arguments()),
                },
            }
        )
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        with self.assertRaisesRegex(ValueError, "already contains this measurement"):
            fixture.prepare()
        path.write_text(original)
        rows = [json.loads(line) for line in original.splitlines()]
        rows[-1]["payload"]["type"] = "function_call_output"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        with self.assertRaisesRegex(ValueError, "actual native consent"):
            fixture.prepare()

    @unittest.skipUnless(ZSTD is not None, "compression.zstd is unavailable")
    def test_zst_only_consent_validates_and_a_changed_activity_refuses_only_the_draft(
        self,
    ) -> None:
        assert ZSTD is not None
        fixture = self.fixture
        path = Path(fixture.authorization["native"])
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        rows.append(
            {
                "type": "response_item",
                "timestamp": "2098-02-01T00:00:03Z",
                "payload": {
                    "type": "function_call",
                    "name": "fixture_tool",
                    "arguments": {"value": "original"},
                },
            }
        )
        content = "".join(json.dumps(row) + "\n" for row in rows).encode()
        sibling = path.with_name(path.name + ".zst")
        sibling.write_bytes(ZSTD.compress(content))
        path.unlink()

        _, draft = fixture.report_draft()
        report = draft.read_text()
        proof = recovery.validate_report(fixture.root, fixture.recovered_report, report)
        self.assertEqual(proof.achieved_refs, {fixture.effect})

        changed = [
            json.loads(line)
            for line in ZSTD.decompress(sibling.read_bytes()).decode().splitlines()
        ]
        changed[-1]["payload"]["arguments"]["value"] = "altered"
        sibling.write_bytes(
            ZSTD.compress("".join(json.dumps(row) + "\n" for row in changed).encode())
        )
        with self.assertRaisesRegex(ValueError, "native activity changed"):
            recovery.validate_report(fixture.root, fixture.recovered_report, report)
        fixture.write(fixture.recovered_report, report)
        fixture.commit("publish the independent recovery reading")
        proof = recovery.validate_report(fixture.root, fixture.recovered_report, report)
        self.assertEqual(proof.achieved_refs, {fixture.effect})

    @unittest.skipUnless(ZSTD is not None, "compression.zstd is unavailable")
    def test_a_published_recovery_needs_neither_rollout_reader_nor_retained_toolkit(
        self,
    ) -> None:
        assert ZSTD is not None
        fixture = self.fixture
        _, draft = fixture.report_draft()
        rollout = Path(fixture.original_native)
        rollout.with_name(rollout.name + ".zst").write_bytes(
            ZSTD.compress(rollout.read_bytes())
        )
        rollout.unlink()
        alternate = Path(self.directory.name) / "other-checkout" / "round_evidence.py"
        alternate.parent.mkdir()
        read_calls = round_evidence.read_calls

        def plain_only_reader(path: Path, **kwargs) -> bytes:
            return Path(path).read_bytes()

        def running_checkout_only(path: Path, **kwargs):
            return read_calls(path)

        fixture.write(fixture.recovered_report, draft.read_text())
        with (
            patch.object(
                codex_native,
                "read_rollout_bytes",
                side_effect=plain_only_reader,
                create=True,
            ),
            patch.object(round_evidence, "__file__", str(alternate)),
            patch.object(
                round_evidence, "read_calls", side_effect=running_checkout_only
            ),
        ):
            drafted = finding_guard.analyze(fixture.root)
            fixture.commit("publish the independent recovery reading")
            published = finding_guard.analyze(fixture.root)

        recovery_errors = [
            error for error in drafted.errors if "not-read recovery:" in error
        ]
        self.assertTrue(recovery_errors)
        self.assertTrue(
            all(fixture.recovered_report in error for error in recovery_errors)
        )
        scope_errors = [
            error
            for error in drafted.errors
            if "Handoff Scope exact refs differ" in error
        ]
        self.assertTrue(scope_errors)
        self.assertTrue(
            all(
                fixture.recovered_report in error and fixture.effect in error
                for error in scope_errors
            )
        )
        opened = {ref for _, ref, _ in finding_guard.open_findings(drafted)}
        self.assertIn(fixture.effect, opened)
        self.assertEqual(published.errors, [])
        self.assertIn(fixture.effect, published.accepted_recovery_closures)
        opened = {ref for _, ref, _ in finding_guard.open_findings(published)}
        self.assertNotIn(fixture.effect, opened)

    def test_cancellation_between_admission_and_measurement_blocks_child(self) -> None:
        fixture = self.fixture
        authorize = recovery.RecoveryPolicy.authorize

        def revoke(policy, *args, **kwargs):
            result = authorize(policy, *args, **kwargs)
            path = Path(fixture.authorization["native"])
            with path.open("a") as stream:
                stream.write(
                    json.dumps(
                        {
                            "type": "response_item",
                            "timestamp": "2098-02-01T00:00:03Z",
                            "payload": {
                                "type": "message",
                                "id": "cancel",
                                "role": "user",
                                "content": [
                                    {
                                        "type": "input_text",
                                        "text": "Cancel the further reading.",
                                    }
                                ],
                            },
                        }
                    )
                    + "\n"
                )
            return result

        with patch.object(recovery.RecoveryPolicy, "authorize", revoke):
            fixture.dispatch()
        metadata = json.loads(fixture.context.read_text())
        directory = Path(
            metadata["protected_dispatch"]["envelope"]["protected_execution"][
                "evidence_directory"
            ]
        )
        self.assertEqual(list(directory.glob("measurement-*.json")), [])
        with self.assertRaisesRegex(ValueError, "operator input changed"):
            fixture.collect()

    def test_same_permission_cannot_prepare_another_fresh_context(self) -> None:
        fixture = self.fixture
        fixture.report_draft()
        with self.assertRaisesRegex(ValueError, "already reserved or consumed"):
            fixture.prepare()

    def test_public_launch_cannot_bypass_derived_stall(self) -> None:
        fixture = self.fixture
        with self.assertRaisesRegex(
            ValueError, "stall stop cannot consume closing outcomes"
        ):
            fixture.prepare()
        metadata = caller_context(fixture)
        fixture.context.write_text(json.dumps(metadata))
        errors = io.StringIO()
        with redirect_stderr(errors):
            status = fixture.dispatch()
        self.assertNotEqual(status, 0)
        self.assertIn("stall stop cannot consume closing outcomes", errors.getvalue())
        self.assertFalse((fixture.records / "recovery/runtime/rollout.jsonl").exists())

    def test_public_launch_cannot_bypass_malformed_observation(
        self,
    ) -> None:
        fixture = self.fixture
        metadata = fixture.prepare()
        fixture.record_observation(5, 1, {fixture.effect}, set(), {fixture.effect})
        head = fixture.commit(
            "publish malformed observation delta at otherwise clean HEAD"
        )
        spec = metadata["outcome_measurement_recovery"]
        spec["expected_base"] = head
        spec["provenance_changes"] = [
            "docs/cycle-state/evidence/round-1/ledger-open-refs-5.json"
        ]
        spec.pop("provenance_diffs")
        subject = recovery._source_subject(fixture.root, spec, live=True)
        spec["provenance_diffs"] = subject["provenance_diffs"]
        request = metadata["protected_dispatch"]
        request["expected_base"] = head
        request["source_paths"] = subject["inventory"]
        request["instruction"] = recovery.instruction(spec)
        request["envelope"]["outcome_measurement_recovery"] = spec
        fixture._collection(fixture.collection)
        fixture.context.write_text(json.dumps(metadata))
        errors = io.StringIO()
        with redirect_stderr(errors):
            status = fixture.dispatch()
        self.assertNotEqual(status, 0)
        self.assertIn(
            "ledger deltas differ from retained observation snapshots",
            errors.getvalue(),
        )
        self.assertFalse((fixture.records / "recovery/runtime/rollout.jsonl").exists())

    def test_public_launch_cannot_change_original_outcome_accounting(self) -> None:
        fixture = self.fixture
        metadata = fixture.prepare()
        spec = metadata["outcome_measurement_recovery"]
        spec["outcome_accounting"]["rows"][0]["current_cycle_cost"] = 0
        metadata["protected_dispatch"]["instruction"] = recovery.instruction(spec)
        fixture.context.write_text(json.dumps(metadata))
        errors = io.StringIO()
        with redirect_stderr(errors):
            status = fixture.dispatch()
        self.assertNotEqual(status, 0)
        self.assertIn("invalid subject/cycle/cost accounting", errors.getvalue())
        self.assertFalse((fixture.records / "recovery/runtime/rollout.jsonl").exists())

    def test_nested_repair_repository_is_not_external(self) -> None:
        fixture = self.fixture
        metadata = fixture.prepare()
        nested = fixture.root / ".git" / "nested-infrastructure"
        import shutil

        shutil.copytree(fixture.repair["root"], nested)
        spec = metadata["outcome_measurement_recovery"]
        spec["repair"]["root"] = str(nested)
        with self.assertRaisesRegex(ValueError, "repair must be external to product"):
            recovery._source_subject(fixture.root, spec, live=True)

    def test_product_scope_change_is_not_measurement_recovery(self) -> None:
        fixture = self.fixture
        fixture.write("src/product.py", "changed = True\n")
        fixture.commit("change the original effect product scope")
        fixture._collection(fixture.collection)
        with self.assertRaisesRegex(ValueError, "queued effect product scope changed"):
            fixture.prepare()


class RecoveryCommittedEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        base = Path(cls.directory.name).resolve()
        root = base / "consumer"
        root.mkdir()
        with redirect_stdout(io.StringIO()):
            cls.fixture = RecoveryFixture(root, base / "native")
            cls.result = cls.fixture.publish_recovery()
        cls.text = (root / cls.fixture.recovered_report).read_text()
        cls.proof = json.loads(
            cls.text.split(recovery.HEADING + "\n", 1)[1]
            .split("```json\n", 1)[1]
            .split("\n```", 1)[0]
        )

    def test_unpublished_draft_still_refuses_a_missing_original_rollout(self) -> None:
        fixture = self.fixture
        published = self.result["publication_commit"]
        try:
            git(fixture.root, "reset", "--soft", published + "~1")
            with moved(Path(fixture.original_native)):
                errors = finding_guard.analyze(fixture.root).errors
        finally:
            git(fixture.root, "reset", "--soft", published)
        self.assertTrue(
            any(
                "not-read recovery:" in error
                and "DELEGATED_CHILDREN_UNREADABLE" in error
                for error in errors
            ),
            errors,
        )

    def test_published_recovery_validates_after_temporary_evidence_is_removed(
        self,
    ) -> None:
        fixture = self.fixture
        repair = Path(fixture.repair["root"])
        evidence = {
            Path(self.proof["subject"]["failed_capture"]["evidence_directory"]),
            Path(
                self.proof["request"]["envelope"]["protected_execution"][
                    "evidence_directory"
                ]
            ),
        }
        values = [self.proof]
        named = set()
        while values:
            value = values.pop()
            if isinstance(value, dict):
                values.extend(value.values())
            elif isinstance(value, list):
                values.extend(value)
            elif isinstance(value, str) and value[:1] == "/":
                named.add(Path(value))
        host = sorted(
            path
            for path in named
            if not any(path.is_relative_to(kept) for kept in (fixture.root, TOOLKIT))
            and not path.is_relative_to(repair)
        )
        self.assertTrue(host)
        # The pinned repair commit stays: its Git objects are not host evidence.
        aside = [child for child in fixture.records.iterdir() if child != repair]
        with ExitStack() as stack:
            for path in sorted([*evidence, *aside]):
                stack.enter_context(moved(path))
            self.assertEqual([path for path in host if path.exists()], [])
            proof = recovery.validate_report(
                fixture.root, fixture.recovered_report, self.text
            )
            analysis = finding_guard.analyze(fixture.root)
        self.assertEqual(proof.publication_commit, self.result["publication_commit"])
        self.assertEqual(proof.achieved_refs, {fixture.effect})
        self.assertEqual(analysis.errors, [])
        self.assertIn(fixture.effect, analysis.accepted_recovery_closures)

    def test_a_published_recovery_rewritten_after_its_first_write_refuses(
        self,
    ) -> None:
        fixture = self.fixture
        published = self.result["publication_commit"]
        rewritten = self.text + "\nRewritten after its first write.\n"
        try:
            fixture.write(fixture.recovered_report, rewritten)
            fixture.commit("rewrite the published recovery")
            with self.assertRaisesRegex(ValueError, "published recovery was modified"):
                recovery.validate_report(
                    fixture.root, fixture.recovered_report, rewritten
                )
        finally:
            git(fixture.root, "reset", "--hard", "--quiet", published)


if __name__ == "__main__":
    unittest.main()
