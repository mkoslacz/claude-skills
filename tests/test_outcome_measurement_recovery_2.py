"""Second shard of `tests.test_outcome_measurement_recovery`, split off by test method.

`docs/audits/pragmatic-review-report-v73.md#CR-03`: the module ran 971 s at `4becae3` and
1,431–1,678 s in the three throttled runs at `740408f`, against the 1,800 s module bound.
`OutcomeMeasurementRecoveryTests` alone ran 621 s, so no split by whole TestCase can
halve it. Four of its methods, named by no committed artifact, move here verbatim
(293 s of the 621 s alone), the shape `tests/test_delivery_flow_e2e_2.py` set. The class
below borrows the original class's `setUp` through the module (`base`), never by
importing the class itself — a TestCase imported by name would run a second time here.
"""

from __future__ import annotations

import json
import unittest

from pathlib import Path
from tools import (
    outcome_measurement_recovery as recovery,
    report_preflight,
)
from unittest.mock import patch

from tests import test_outcome_measurement_recovery as base


class OutcomeMeasurementRecoverySplitTests(unittest.TestCase):
    """Moved verbatim from `OutcomeMeasurementRecoveryTests`, whose fixture it borrows."""

    setUp = base.OutcomeMeasurementRecoveryTests.setUp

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
