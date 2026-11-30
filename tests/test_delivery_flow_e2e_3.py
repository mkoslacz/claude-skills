"""The legacy discharge residue and retained mid-round observation tests."""

from __future__ import annotations

import re

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base


DISCHARGED_PACKAGE = (
    base.FixtureCard("IMPL-1", "OP-01", 1, "src/a.py"),
    base.FixtureCard("IMPL-2", "OP-01", 1, "src/b.py"),
    base.FixtureCard("IMPL-3", "OP-01", 1, "src/c.py"),
    base.FixtureCard("IMPL-4", "OP-02", 1, "src/d.py"),
)


class DeliveryFlowObservationE2ETests(base.DeliveryFlowFixture):
    """The original two-card package for the mid-round observation case."""

    package_cards = base.TWO_CARD_PACKAGE

    def test_mid_round_observation(self) -> None:
        self._mid_round_observation("implement")


class DischargedPartialE2ETests(base.DeliveryFlowFixture):
    package_cards = DISCHARGED_PACKAGE

    def test_discharged_partial(self) -> None:
        path = "discharged_partial"
        _implementation, verification, collections, _observed, _resumed = (
            self.first_chain_round(
                path,
                card_outcomes={
                    "IMPL-1": "verified",
                    "IMPL-2": "partial",
                    "IMPL-3": "failed",
                    "IMPL-4": "partial",
                },
                observe=False,
            )
        )
        decision = "docs/audits/fixture-e2e-decision-20261024-0200.md"
        decision_text = (
            "# Fixture operator decision\n\n"
            "## Finding decisions\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |\n"
            "|---|---|---|---|---|---|\n"
            f"| `{self.source}#OP-01` | discharged | operator fixture | the first "
            "finding is foreclosed while the three-card residue remains recorded | "
            "the decision is reversed | `"
            f"{self.guide}#IMPL-1` verified; `{self.guide}#IMPL-2` partial, cannot "
            f"converge; `{self.guide}#IMPL-3` failed, cannot converge |\n"
            f"| `{self.source}#OP-02` | discharged | operator fixture | the "
            "second finding is foreclosed while its sole planning card remains "
            "recorded | the decision is reversed | "
            f"`{self.guide}#IMPL-4` partial, cannot converge |\n\n"
            "## Handoff\n"
            f"- Source: `{self.source}`\n"
            f"- Scope: `{self.source}#OP-01`, `{self.source}#OP-02`\n"
            "- State: `decided`\n- Evidence: `fixture decision`\n- Next: `none`\n"
        )
        base._write(self.root / decision, decision_text)
        plan = self.dispatcher_commit(decision, "fixture discharge with residue cards")
        rows = [
            line
            for line in base.git(self.root, "show", f"HEAD:{decision}").splitlines()
            if "| discharged |" in line
        ]
        self.assertEqual(
            ([(decision, "outcome-decision-merge")], ["OP-01", "OP-02"]),
            (
                [(entry["path"], entry["role"]) for entry in plan["paths"]],
                [re.search(r"#(OP-\d+)`", row).group(1) for row in rows],
            ),
        )
        self.assertEqual(
            [list(chain.THREE_CARDS), ["IMPL-4"]],
            [re.findall(r"#(IMPL-\d+)`", row.rsplit("|", 2)[1]) for row in rows],
        )
        observed = self.observe_verify(path)
        self.commit_observation(observed)
        resumed = self.resume(path, verification)
        self.assertEqual(
            ("verify clean", []),
            (resumed["phase"], resumed["dirty"]),
            "discharged_partial/resume: discharged partial cards stay out of dirty",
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
        self.finish_closing_outcome(path, verification, collections, observed)
