"""Legacy target-IV-replan matrix cell."""

from __future__ import annotations

import json

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base


class LegacyTargetIVReplanTests(base.DeliveryFlowFixture):
    def test_target_iv_replan(self) -> None:
        path = "legacy_target_iv_replan"
        head = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        findings = chain.LayoutNewChainTests.iv_finding(self, head, "IMPL-1")
        _implementation, _verification, _collections, observed, resumed = (
            self.first_chain_round(path, findings=findings)
        )
        self.assertIsNotNone(observed)
        self.assertIsNotNone(resumed)
        assert observed is not None
        assert resumed is not None
        iv = f"{base.alias(self.artifact_root, head)}#IV-01"
        self.assertEqual("verify dirty", resumed["phase"])
        self.assertIn(iv, resumed["open_target_ivs"])

        replan_cards = {"IMPL-1": "src/b.py", "IMPL-2": "src/c.py"}
        replan = chain.LayoutNewChainTests.replan_guide(self, head, replan_cards)
        replan_path, run_id = f"{path}-replan", f"{path}-replan-run"
        self.prepare(replan_path, run_id, guide=replan)
        launch = json.loads(
            (self.records / run_id / "launch-input.json").read_text(encoding="utf-8")
        )
        rows = chain.inner_redispatch._rows(
            (self.root / self.ledger).read_text(encoding="utf-8")
        )
        self.assertEqual(
            ([(replan, head, "planned", "Agent 1,Agent 2")], sorted(replan_cards)),
            (
                [(row[0], row[1], row[4], row[6]) for row in rows if row[7] == run_id],
                sorted(card for agent in launch["agents"] for card in agent["cards"]),
            ),
        )
        self.writer_commits(run_id)
        self.assertEqual(
            "ok", self.close_round(replan_path, run_id, 1, final=True)["status"]
        )
        self.retain_final_writer_captures(run_id)
        stem = replan.removesuffix(".md")
        replan_implementation = self.stub_implementation_report(
            replan_path,
            (run_id,),
            cards=tuple(replan_cards),
            wave_status="wave 1: 0 (marker present, log 13B)",
            guide=replan,
            report=f"{stem}-impl-report-20261130-1300.md",
            delivery_round="2 of 2",
            summary={"Verification feedback": f"`{head}`"},
            step="replan-report-publish",
        )
        replan_collections = (self.records / run_id / "collect.json",)
        self.assertEqual(
            "ok",
            self.launch_verify(
                replan_path,
                replan_implementation,
                collections=replan_collections,
                cards=tuple(replan_cards),
                wave=1,
                guide=replan,
            )["status"],
        )
        replan_verification = self._verification_report(
            replan_implementation,
            card_outcomes=dict.fromkeys(replan_cards, "verified"),
            path=f"{stem}-verify-report-20261130-1310.md",
            log_path=replan_path,
            guide=replan,
            delivery_round="2 of 2",
        )
        observed_two = chain.LayoutNewChainTests.observe_round(
            self, replan_path, replan, 2, observed["snapshot"]
        )
        resumed_two = self.resume(replan_path, replan_verification, guide=replan)
        self.assertEqual(
            ("verify clean", [], []),
            (
                resumed_two["phase"],
                resumed_two["dirty"],
                resumed_two["open_target_ivs"],
            ),
        )
        launched = self.launch_outcome(
            replan_path,
            replan_verification,
            (
                *replan_collections,
                self.records / f"verify-{replan_path}" / "collect-final.json",
            ),
            include_ledger=False,
            guide=replan,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (launched["status"], launched["command"])
        )
        self.finish_closing_outcome(
            replan_path,
            replan_verification,
            (
                *replan_collections,
                self.records / f"verify-{replan_path}" / "collect-final.json",
            ),
            observed_two,
            guide=replan,
            iteration=3,
            delivery_round=2,
        )
