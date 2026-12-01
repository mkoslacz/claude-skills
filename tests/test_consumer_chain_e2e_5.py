"""The decision-supplement fixture and legacy matrix cell."""

from __future__ import annotations

import importlib
import sys
import unittest

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests import test_round_close as close_fixture


class DecisionSupplementChainCell(base.DeliveryFlowFixture):
    package_cards = base.TWO_CARD_PACKAGE

    def exercise_decision_supplement(self, path: str) -> None:
        initial_verification = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        source_ref = f"{base.alias(self.artifact_root, self.source)}#OP-01"
        card_ref = f"{self.guide}#IMPL-1"
        iv_ref = f"{initial_verification}#IV-01"
        adopted_reading = "Read the fixture value at the target while preserving the source requirement."
        findings = {
            "Findings": {
                "columns": [
                    "ID",
                    "Type",
                    "Severity",
                    "Source",
                    "Location",
                    "Problem",
                    "Recommendation",
                ],
                "rows": [
                    [
                        "IV-01",
                        "Probe defect",
                        "⚠️ med.",
                        "IMPL-1",
                        "`src/a.py`",
                        "The probe reads the wrong fixture property. First found by: "
                        "review — verifier. Class: singular "
                        "— one named fixture probe; Reach: pipeline; trigger: fixture "
                        "reading; evidence: fixture",
                        adopted_reading,
                    ]
                ],
            },
            "Reader adjudications": {
                "columns": [
                    "Finding",
                    "Source",
                    "Card",
                    "Reader scope",
                    "Preserved acceptance",
                ],
                "rows": [
                    [
                        iv_ref,
                        source_ref,
                        card_ref,
                        "`src/a.py`",
                        "source requirement; at_target; all other acceptance conjuncts",
                    ]
                ],
            },
            "Expected effects": {
                "columns": ["Finding", "Observable", "Read how", "Value at emission"],
                "rows": [
                    [
                        iv_ref,
                        "fixture reader",
                        '`python3 -c "print(1)"`',
                        "probe rejected",
                    ]
                ],
            },
        }
        initial_impl, verification, _initial_collections, observed_one, resumed_one = (
            self.first_chain_round(
                path,
                card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
                findings=findings,
                observe=True,
            )
        )
        assert observed_one is not None
        assert resumed_one is not None
        self.assertEqual("verify dirty", resumed_one["phase"])
        self.assertEqual(
            [base.alias(self.artifact_root, f"{self.guide}#IMPL-1")],
            resumed_one["dirty"],
        )

        supplement = f"docs/impl-guides/{path}-measurement-repair-20261130-1240.md"
        physical_supplement = base.rooted(self.artifact_root, supplement)
        base._write(
            self.root / physical_supplement,
            "# Measurement repair supplement\n\n"
            "## Repair measurement corrections\n\n"
            "| Source | Card | Adjudication | Reader scope | Preserved acceptance |\n"
            "|---|---|---|---|---|\n"
            f"| `{source_ref}` | `{card_ref}` | `{iv_ref}` | `src/a.py` | "
            "source requirement; at_target; all other acceptance conjuncts |\n",
        )
        self.dispatcher_commit(
            physical_supplement, "commit reader correction supplement"
        )
        admitted = self.step(
            path,
            "measurement-repair",
            "round_evidence.py",
            "measurement-repair",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--verification",
            verification,
            "--supplement",
            supplement,
        )
        self.assertEqual(
            adopted_reading,
            admitted["measurement_corrections"][0]["adopted_reading"],
        )

        # The ordinary rule carries IV-01 until its own lifecycle closes it
        # (`references/measurement-corrections.md`): the checked reader closes nothing.
        repair_findings = {
            "Carried target IVs": {
                "columns": ["Finding", "Card"],
                "rows": [[f"`{iv_ref}`", f"`{card_ref}`"]],
            },
            "Repair measurement verification": {
                "columns": ["Adjudication", "Outcome", "Evidence"],
                "rows": [
                    [
                        iv_ref,
                        "checked",
                        "The result commit preserves at_target and all other acceptance readings.",
                    ]
                ],
            },
        }
        _repair_implementation, repair_verification, repair_collections = (
            self.repair_chain_card(
                path,
                "IMPL-1",
                initial_impl,
                verification,
                supplement=supplement,
                verification_findings=repair_findings,
            )
        )
        self.assertIn(
            f"`{base.alias(self.artifact_root, iv_ref)}`",
            base.git(self.root, "show", f"HEAD:{repair_verification}")
            .partition("## Handoff")[2]
            .partition("- State:")[0],
        )
        # The operator closes the carried IV: the checked reader repair landed in
        # the repair round's commit on the IV's own Location.
        delivery_commit = base.git(
            self.root, "rev-list", "-1", "HEAD", "--", "src/a.py"
        )
        decision = base.rooted(
            self.artifact_root,
            f"docs/audits/operator-decisions-{path}-20261130-1230.md",
        )
        base._write(
            self.root / decision,
            close_fixture.decision_report(
                base.alias(self.artifact_root, iv_ref), delivery_commit
            ),
        )
        self.dispatcher_commit(decision, "record landed reader-correction IV")
        observed_two = chain.LayoutNewChainTests.observe_round(
            self, path, self.guide, 2, observed_one["snapshot"]
        )
        resumed_two = self.resume(path, repair_verification)
        self.assertEqual("verify clean", resumed_two["phase"])
        self.assertEqual([], resumed_two["dirty"])
        self.assertIn(
            base.alias(self.artifact_root, f"{self.guide}#IMPL-1"),
            resumed_two["verified"],
        )
        launched = self.launch_outcome(
            path,
            repair_verification,
            (
                *repair_collections,
                self.records / f"verify-{path}-repair" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (launched["status"], launched["command"])
        )
        self.finish_closing_outcome(
            path,
            repair_verification,
            (
                *repair_collections,
                self.records / f"verify-{path}-repair" / "collect-final.json",
            ),
            observed_two,
            iteration=3,
            delivery_round=2,
        )


class LegacyDecisionSupplementTests(DecisionSupplementChainCell):
    def test_decision_supplement(self) -> None:
        self.exercise_decision_supplement("legacy_decision_supplement")


def load_tests(
    loader: unittest.TestLoader,
    standard_tests: unittest.TestSuite,
    pattern: str | None,
) -> unittest.TestSuite:
    """Run only the tests this module defines."""

    native = unittest.TestSuite()
    pending = [standard_tests]
    while pending:
        item = pending.pop(0)
        if isinstance(item, unittest.TestSuite):
            pending[:0] = list(item)
        elif type(item).__module__ == __name__:
            native.addTest(item)
    return native


# Re-export by attribute. If the new shard is the entry point, it is still
# importing here and this public attribute reads as None.
_shard = sys.modules.get("tests.test_consumer_chain_e2e_9")
if _shard is None:
    _shard = importlib.import_module("tests.test_consumer_chain_e2e_9")
NewDecisionSupplementTests = getattr(_shard, "NewDecisionSupplementTests", None)
