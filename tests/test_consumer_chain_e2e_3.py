"""The new-layout discharge-residue matrix cell."""

from __future__ import annotations

import re

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base


class NewDischargeTests(base.DeliveryFlowFixture):
    artifact_root = base.LAYOUT_NEW_ROOT
    package_cards = chain.THREE_CARD_PACKAGE

    def test_discharge_residue(self) -> None:
        path = "new_discharge_residue"
        _implementation, verification, collections, _observed, _resumed = (
            self.first_chain_round(
                path,
                card_outcomes={
                    "IMPL-1": "verified",
                    "IMPL-2": "partial",
                    "IMPL-3": "failed",
                },
                observe=False,
            )
        )
        decision = base.rooted(
            self.artifact_root, "docs/audits/fixture-e2e-decision-20261024-0300.md"
        )
        convergence = (
            f"`{self.guide}#IMPL-1` verified; `{self.guide}#IMPL-2` partial, cannot "
            f"converge; `{self.guide}#IMPL-3` failed, cannot converge"
        )
        base._write(
            self.root / decision,
            "# Fixture operator decision\n\n"
            "## Finding decisions\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |\n"
            "|---|---|---|---|---|---|\n"
            f"| `{self.source}#CR-01` | discharged | operator fixture | one operator "
            "decision forecloses what IMPL-2 and IMPL-3 still owe | that decision is "
            f"reversed | {convergence} |\n\n"
            "## Handoff\n"
            f"- Source: `{self.source}`\n"
            f"- Scope: `{self.source}#CR-01`\n"
            "- State: `decided`\n- Evidence: `fixture decision`\n- Next: `none`\n",
        )
        plan = self.dispatcher_commit(decision, "fixture discharge with residue cards")
        row = next(
            line
            for line in base.git(self.root, "show", f"HEAD:{decision}").splitlines()
            if "| discharged |" in line
        )
        self.assertEqual(
            ([(decision, "outcome-decision-merge")], list(chain.THREE_CARDS)),
            (
                [(entry["path"], entry["role"]) for entry in plan["paths"]],
                re.findall(r"#(IMPL-\d+)`", row.rsplit("|", 2)[1]),
            ),
        )
        observed = self.observe_verify(path)
        self.commit_observation(observed)
        resumed = self.resume(path, verification)
        self.assertEqual(("verify clean", []), (resumed["phase"], resumed["dirty"]))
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
