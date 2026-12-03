"""Replan admission cells, smallest shape: one partial card with an IV on it.

`docs/audits/pragmatic-review-report-v153.md#CR-01`. A direct-only replan of
that IV sources nothing but the head, so only the oracle's first rule refuses
it: the head guide's card is still cumulatively dirty. The fixture and the
admission points are `tests.test_replan_admission_e2e`'s, reached by attribute.
"""

from __future__ import annotations

from tests import test_replan_admission_e2e as cells
from tests import test_delivery_flow_e2e as base
from tools.refusal_route import next_step


class PartialCardReplanCell(cells.ReplanAdmissionFixture):
    def exercise_partial_card(self, path: str) -> None:
        head = self.path(base.VERIFICATION_REPORT)
        _impl, _verification, _collections, _observed, resumed = self.first_chain_round(
            path,
            card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
            findings=cells.head_ivs(head, (("IV-01", "IMPL-1"),)),
        )
        assert resumed is not None
        dirty = f"{base.alias(self.artifact_root, self.guide)}#IMPL-1"
        self.assertEqual(
            ("verify dirty", [dirty]), (resumed["phase"], resumed["dirty"])
        )
        # The refusal names the same-guide repair resume itself names (IMPL-14).
        self.assertIsNotNone(resumed["repair_invocation"])
        guide = self.replan_guide(
            head, (("IMPL-1", (f"{head}#IV-01",), "src/a.py", False),)
        )
        self.assert_refused_before_its_round(
            path,
            guide,
            head,
            f"resume: target-IV replan {guide} from {head}: repair the dirty cards "
            "on the current guide before this target IV replan; still dirty: "
            f"{dirty}; {next_step(resumed['repair_invocation'])}",
        )


class LegacyPartialCardReplanTests(PartialCardReplanCell):
    def test_partial_card_replan_is_refused_before_its_round(self) -> None:
        self.exercise_partial_card("legacy_partial_card_replan")


class NewPartialCardReplanTests(PartialCardReplanCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_partial_card_replan_is_refused_before_its_round(self) -> None:
        self.exercise_partial_card("new_partial_card_replan")
