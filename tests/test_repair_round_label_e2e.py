"""Repair-round label cells: `resume` places a repair by attempt order, not its label.

`docs/audits/pragmatic-review-report-v155.md#CR-01`. A consumer's same-guide
repair round (travelio-creative cycle 3, 16.12.54) published an implementation
report and a verification that both carried round 1's `**Delivery round:** 1 of 5`,
written by the report signer and the verifier. `resume` read the verification's
ordinal as the attempt's round, so `observe --iter 2 --delivery-round 2` refused
with "linked completed attempts do not cover ledger baseline + 1 through current
cost" and the committed reports, being immutable, left no route. In the
consumer's cycle 2 the same shape passed only because its verifier wrote 2.

Each cell drives round 1 with IMPL-2 `partial`, O(1), then a same-guide repair of
IMPL-2 through prepare, close-round --final, the report route, launch-verify with
`--verification` and the verifier payload, both reports labelled `1 of 2`, then
O(2) and resume. This module holds the legacy layout; `_2` holds layout `new`.
The fixture is reached through `tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

from tests import test_delivery_flow_e2e as base


class RepairRoundLabelCell(base.DeliveryFlowFixture):
    def exercise_copied_label(self, path: str) -> None:
        implementation, verification, _collections, observed, resumed = (
            self.first_chain_round(
                path, card_outcomes={"IMPL-1": "verified", "IMPL-2": "partial"}
            )
        )
        assert observed is not None and resumed is not None
        self.assertEqual("verify dirty", resumed["phase"])
        _repair, repair_verification, _ = self.repair_chain_card(
            path,
            "IMPL-2",
            implementation,
            verification,
            delivery_rounds=("1 of 2", "1 of 2"),
            launch_feedback=True,
        )
        self.assertEqual(
            ["**Delivery round:** 1 of 2"],
            [
                line
                for line in (self.root / repair_verification)
                .read_text(encoding="utf-8")
                .splitlines()
                if line.startswith("**Delivery round:**")
            ],
        )
        observed_two = self.step(
            path,
            "observe",
            "round_close.py",
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--guide",
            self.guide,
            "--iter",
            "2",
            "--delivery-round",
            "2",
            "--phase",
            "repair",
            "--round-cost",
            "2",
            "--progress-render",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            observed["snapshot"],
        )
        self.commit_observation(observed_two)
        resumed_two = self.resume(path, repair_verification)
        self.assertEqual(
            ("verify clean", [], [1, 2], 2),
            (
                resumed_two["phase"],
                resumed_two["dirty"],
                resumed_two["guide_chain"][0]["rounds"],
                resumed_two["spent_rounds"],
            ),
        )


class LegacyRepairRoundLabelTests(RepairRoundLabelCell):
    def test_a_repair_carrying_round_ones_label_resumes_as_round_two(self) -> None:
        self.exercise_copied_label("legacy_copied_label")
