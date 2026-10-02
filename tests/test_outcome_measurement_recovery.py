"""Public protected recovery: original native failure, one new reading, immutable proof."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tests.outcome_recovery_fixture import RecoveryFixture
from tools import (
    outcome_measurement_recovery as recovery,
    report_preflight,
    round_close,
)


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
        # Committing a capture never replaces the original native proof.
        Path(fixture.original_native).unlink()
        with self.assertRaises((ValueError, OSError)):
            recovery.validate_report(fixture.root, fixture.recovered_report, text)

    def test_valid_miss_retains_original_effect_without_successor(self) -> None:
        fixture = self.fixture
        _, draft = fixture.report_draft(classification="off-target", positive=False)
        proof = recovery.validate_report(
            fixture.root, fixture.recovered_report, draft.read_text()
        )
        self.assertEqual(proof.achieved_refs, set())
        self.assertEqual(proof.effect_refs, {fixture.effect})
        self.assertEqual(proof.original_classes, ((fixture.effect, "not read"),))
        self.assertNotIn("## Findings", draft.read_text())
        self.assertIn(" | A | ", draft.read_text())

    def test_invalid_measurement_cannot_close_or_display_achieved(self) -> None:
        fixture = self.fixture
        _, draft = fixture.report_draft(classification="achieved", valid=False)
        text = draft.read_text()
        proof = recovery.validate_report(fixture.root, fixture.recovered_report, text)
        self.assertEqual(proof.achieved_refs, set())
        self.assertIn(f"| `{fixture.effect}` | not read |", text)
        self.assertNotIn(f"| `{fixture.effect}` | achieved |", text)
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

    def test_product_scope_change_is_not_measurement_recovery(self) -> None:
        fixture = self.fixture
        fixture.write("src/product.py", "changed = True\n")
        fixture.commit("change the original effect product scope")
        fixture._collection(fixture.collection)
        with self.assertRaisesRegex(ValueError, "queued effect product scope changed"):
            fixture.prepare()


if __name__ == "__main__":
    unittest.main()
