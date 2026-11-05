"""Run `test_full_flow` and `test_failed_card_no_bytes` in a separate process to keep the delivery-flow module below its per-module gate timeout.

The shard reaches shared fixture helpers through the base module by attribute.
"""

from __future__ import annotations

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

    def test_failed_card_no_bytes(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self.prepare("failed_card_no_bytes", "failed-no-bytes-run")
        self._no_op_collection("failed_card_no_bytes", "failed-no-bytes-run", "IMPL-1")
        self.writer_commits("failed-no-bytes-run", cards=("IMPL-2",))
        self.close_round("failed_card_no_bytes", "failed-no-bytes-run", 1)
        report = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            outcome="implemented",
            card_outcomes={"IMPL-1": "failed", "IMPL-2": "implemented"},
            wave_status="wave 1: blocked — failed-card fixture does not run final integration",
        )
        report_collection = self._include_report_commit(
            "failed_card_no_bytes", "failed-no-bytes-run", "IMPL-2"
        )
        verified = self.launch_verify(
            "failed_card_no_bytes",
            report,
            collections=(
                self.records / "failed-no-bytes-run" / "collect.json",
                report_collection,
            ),
            cards=("IMPL-1", "IMPL-2"),
            wave=1,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
