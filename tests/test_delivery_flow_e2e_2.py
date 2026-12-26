"""Run `test_full_flow` in a separate process as a retained matrix cell.

The shard reaches shared fixture helpers through the base module by attribute.
"""

from __future__ import annotations

import hashlib
import json

from tests import test_delivery_flow_e2e as base


class DeliveryFlowSlowE2ETests(base.DeliveryFlowFixture):
    def test_full_flow(self) -> None:
        self.prepare("full_flow", "run-1", wave=1)
        self.writer_commits("run-1")
        first = self.close_round("full_flow", "run-1", 1)
        self.assertEqual("ok", first["status"])
        self.retain_final_writer_captures("run-1")
        self.prepare("full_flow", "run-2", wave=2)
        self.writer_commits("run-2")
        final = self.close_round(
            "full_flow",
            "run-2",
            2,
            final=True,
        )
        self.assertEqual("ok", final["status"])
        self.retain_final_writer_captures("run-2")
        implementation = self.stub_implementation_report(
            "full_flow",
            ("run-1", "run-2"),
            wave_status=(
                "wave 1: blocked — the first wave closed before final integration; "
                "wave 2: 0 (marker present, log 13B)"
            ),
        )
        collections = tuple(
            self.records / run / "collect.json" for run in ("run-1", "run-2")
        )
        verified = self.launch_verify(
            "full_flow",
            implementation,
            collections=collections,
            cards=("IMPL-1", "IMPL-2"),
            wave=2,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
        verifier_report = self._verification_report(
            implementation,
            card_outcomes={"IMPL-1": "verified", "IMPL-2": "verified"},
            log_path="full_flow",
        )
        observed = self.observe_verify("full_flow")
        self.assertEqual(
            ("round-close-observe-v1", 1),
            (observed["schema"], observed["iteration"]),
        )
        self.commit_observation(observed)
        resumed = self.resume("full_flow", verifier_report)
        self.assertEqual("verify clean", resumed["phase"])
        outcome = self.launch_outcome(
            "full_flow",
            verifier_report,
            collections=(
                *collections,
                self.records / "verify-full_flow" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (outcome["status"], outcome["command"])
        )
        context = json.loads(
            (self.records / "outcome-full_flow" / "launch-context.json").read_text()
        )
        self.assertIn(self.goal, context["protected_dispatch"]["source_paths"])
        binding = json.loads(
            (self.records / "outcome-full_flow" / "binding.json").read_text()
        )
        goal = next(row for row in binding["source_tuple"] if row["path"] == self.goal)
        self.assertEqual(
            hashlib.sha256((self.root / self.goal).read_bytes()).hexdigest(),
            goal["sha256"],
        )
        self.finish_closing_outcome(
            "full_flow",
            verifier_report,
            (
                *collections,
                self.records / "verify-full_flow" / "collect-final.json",
            ),
            observed,
        )
