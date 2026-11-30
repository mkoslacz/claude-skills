"""Landed-target-IV cells, split from the matrix declaration module."""

from __future__ import annotations

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests import test_round_close as close_fixture


class LandedChainCell(base.DeliveryFlowFixture):
    package_cards = base.TWO_CARD_PACKAGE

    def exercise_landed(self, path: str) -> None:
        verification_head = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        findings = chain.LayoutNewChainTests.iv_finding(
            self, verification_head, "IMPL-1"
        )
        _implementation, verification, collections, observed_one, resumed_one = (
            self.first_chain_round(path, findings=findings)
        )
        assert observed_one is not None
        assert resumed_one is not None
        iv = f"{base.alias(self.artifact_root, verification_head)}#IV-01"
        self.assertEqual(
            ("verify dirty", [iv]),
            (resumed_one["phase"], resumed_one["open_target_ivs"]),
        )

        product = self.root / "src/a.py"
        product.write_text("VALUE = 'landed'\n", encoding="utf-8")
        base.git(self.root, "add", "--", "src/a.py")
        base.git(
            self.root, "commit", "--quiet", "--message", "land fixture product output"
        )
        delivery_commit = base.git(self.root, "rev-parse", "HEAD")
        self.assertNotIn(
            "Inline-repair:",
            base.git(self.root, "show", "-s", "--format=%B", delivery_commit),
        )
        base.git(self.root, "cat-file", "-e", f"{delivery_commit}^{{commit}}")

        decision = base.rooted(
            self.artifact_root,
            f"docs/audits/operator-decisions-{path}-20261130-1230.md",
        )
        base._write(
            self.root / decision,
            close_fixture.decision_report(iv, delivery_commit),
        )
        self.dispatcher_commit(decision, "record landed target IV")
        decision_text = base.git(self.root, "show", f"HEAD:{decision}")
        self.assertIn("Delivery commit | Read how | Value at decision", decision_text)
        self.assertIn(f"`{delivery_commit}`", decision_text)

        observed_two = chain.LayoutNewChainTests.observe_round(
            self,
            path,
            self.guide,
            2,
            observed_one["snapshot"],
            f"{base.alias(self.artifact_root, self.source)}#OP-01",
        )
        resumed_two = self.resume(path, verification)
        self.assertEqual(
            ("verify clean", []), (resumed_two["phase"], resumed_two["open_target_ivs"])
        )
        launched = self.launch_outcome(
            path,
            verification,
            (
                *collections,
                self.records / f"verify-{path}" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (launched["status"], launched["command"])
        )
        self.finish_closing_outcome(
            path,
            verification,
            (
                *collections,
                self.records / f"verify-{path}" / "collect-final.json",
            ),
            observed_two,
            iteration=3,
        )


class LegacyLandedTests(LandedChainCell):
    def test_landed(self) -> None:
        self.exercise_landed("legacy_landed")


class NewLandedTests(LandedChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_landed(self) -> None:
        self.exercise_landed("new_landed")
