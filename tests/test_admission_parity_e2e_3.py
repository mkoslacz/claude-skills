"""Admission parity cells, a repair dispatch's own card bound.

`docs/audits/pragmatic-review-report-v154.md#CR-01`. `IMPL-1` is dirty and
`IMPL-2` verified, so the oracle's repair selection is `IMPL-1` alone. A
context-free repair dispatch read only that its cards exist, so a dispatch of
the verified `IMPL-2` was prepared and reserved; the oracle refuses that
attempt. Each cell reads the oracle's admission and the dispatch for both
cards. The fixture and the points are `tests.test_admission_parity_e2e`'s,
reached by attribute.
"""

from __future__ import annotations

from tests import test_admission_parity_e2e as cells
from tests import test_delivery_flow_e2e as base
from tools.round_evidence import ORACLE_DISPATCH_REFUSAL


class VerifiedCardRepairCell(cells.AdmissionParityFixture):
    def exercise_verified_card_repair(self, path: str) -> None:
        _impl, head, _collections, _observed, resumed = self.first_chain_round(
            path, card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"}
        )
        assert resumed is not None
        dirty = f"{base.alias(self.artifact_root, self.guide)}#IMPL-1"
        self.assertEqual(
            ("verify dirty", [dirty]), (resumed["phase"], resumed["dirty"])
        )
        repair = {"feedback": head, "kind": "repair", "cycle": 1}
        verdicts = []
        for card, wave in (("IMPL-2", "2"), ("IMPL-1", "1")):
            oracle = self.oracle(self.guide, head, card)
            run_id = f"verified-card-{card}"
            point = self.dispatch(
                run_id,
                self.guide,
                repair,
                "--cards",
                card,
                "--verification",
                head,
                wave=wave,
            )
            verdicts.append((card, oracle.returncode == 0, point.returncode == 0))
            if point.returncode:
                self.assertTrue(
                    self.reason(point, "wave driver: ").startswith(
                        f"{ORACLE_DISPATCH_REFUSAL}cards outside the repair selection"
                    ),
                    point.stderr,
                )
                self.assertFalse((self.records / run_id).exists())
        self.assertEqual([("IMPL-2", False, False), ("IMPL-1", True, True)], verdicts)


class LegacyVerifiedCardRepairTests(VerifiedCardRepairCell):
    def test_a_repair_dispatch_holds_only_cards_the_oracle_selects(self) -> None:
        self.exercise_verified_card_repair("legacy_verified_card")


class NewVerifiedCardRepairTests(VerifiedCardRepairCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_repair_dispatch_holds_only_cards_the_oracle_selects(self) -> None:
        self.exercise_verified_card_repair("new_verified_card")
