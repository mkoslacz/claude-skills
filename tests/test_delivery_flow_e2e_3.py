"""Third shard of `tests.test_delivery_flow_e2e`, split off by test method.

`docs/audits/pragmatic-review-report-v73.md#CR-05`: the module ran 787 s at `4becae3` and
929–1,292 s in the three throttled runs at `740408f`, with one unthrottled run at
1,391 s (`6b8f3347`), against the 1,800 s module bound. Its 16 flow tests are one class,
so no split by whole TestCase can halve it. Its two slowest methods (203 of 417 s alone),
which no committed reading runs by name, move here verbatim on the same fixture base, the
shape `tests/test_delivery_flow_e2e_2.py` set.
"""

from __future__ import annotations


from tests import test_delivery_flow_e2e as base
from tests.test_delivery_flow_e2e import (
    GUIDE,
    SOURCE,
    git,
)


class DeliveryFlowObservationE2ETests(base.DeliveryFlowFixture):
    """Moved verbatim from `DeliveryFlowE2ETests`, whose fixture it borrows."""

    def test_discharged_partial(self) -> None:
        self.prepare_writers_close("discharged_partial", "discharge-run-1", 1)
        self.prepare_writers_close("discharged_partial", "discharge-run-2", 2)
        self.retain_final_writer_captures("discharge-run-2")
        decision = (
            self.root / "docs" / "audits" / "fixture-e2e-decision-20261024-0200.md"
        )
        decision.write_text(
            "# Fixture operator decision\n\n"
            "## Finding decisions\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |\n"
            "|---|---|---|---|---|---|\n"
            f"| `{SOURCE}#OP-01` | discharged | operator fixture | IMPL-1's DoD pins a fixture count later rounds legitimately moved, so no legal edit satisfies it | the pinned count becomes the current fixture reading again | `{GUIDE}#IMPL-1` cannot converge |\n\n"
            "## Handoff\n"
            f"- Source: `{SOURCE}`\n"
            f"- Scope: `{SOURCE}#OP-01`\n"
            "- State: `decided`\n- Evidence: `fixture decision`\n- Next: `none`\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--", decision.relative_to(self.root).as_posix())
        git(self.root, "commit", "--quiet", "--message", "fixture discharge decision")
        implementation = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            wave_status="wave 1: blocked — non-final wave close; wave 2: blocked — discharge fixture",
        )
        collections = tuple(
            self.records / run_id / "collect.json"
            for run_id in ("discharge-run-1", "discharge-run-2")
        )
        verified = self.launch_verify(
            "discharged_partial",
            implementation,
            collections=collections,
            cards=("IMPL-1", "IMPL-2"),
            wave=2,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
        verification = self._verification_report(
            implementation,
            card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
            path="docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0210.md",
            log_path="discharged_partial",
        )
        observed = self.observe_verify("discharged_partial")
        self.commit_observation(observed)
        resumed = self.resume("discharged_partial", verification)
        self.assertEqual(
            ("verify clean", []),
            (resumed["phase"], resumed["dirty"]),
            "discharged_partial/resume: discharged partial card stays out of dirty",
        )
        outcome = self.launch_outcome(
            "discharged_partial",
            verification,
            collections=(
                *collections,
                self.records / "verify-discharged_partial" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (outcome["status"], outcome["command"])
        )

    def test_mid_round_observation(self) -> None:
        self._mid_round_observation("implement")
