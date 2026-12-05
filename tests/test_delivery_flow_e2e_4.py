"""The three non-matrix tests moved from the slow delivery-flow shard."""

from __future__ import annotations

import subprocess
import sys
from typing import Any

from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity


class DeliveryFlowSlowE2ETests(base.DeliveryFlowFixture):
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

    def _drive_iv(self, label: str, severity: str) -> tuple[str, dict[str, Any]]:
        """G-242: two closed waves, both cards verified, one holistic IV of ``severity``.

        The fixture's floor is `medium`. Only a target IV is named in the
        observation's target subset; `finding_guard.py open` must list the IV
        either way.
        """
        self.prepare_writers_close(label, f"{label}-run-1", 1)
        self.prepare_writers_close(label, f"{label}-run-2", 2)
        implementation = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            wave_status="wave 1: blocked — non-final wave close; wave 2: blocked — G-242 fixture",
        )
        path = base.rooted(
            self.artifact_root,
            "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0230.md",
        )
        physical = f"{path}#IV-01"
        iv = identity(physical)
        verification = self._verification_report(
            implementation,
            card_outcomes={"IMPL-1": "verified", "IMPL-2": "verified"},
            path=path,
            log_path=label,
            findings={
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
                            "Duplication",
                            severity,
                            "holistic",
                            "`fixture.txt`",
                            "Two cards restate one rule. First found by: review — verifier. Class: singular — one synthetic rule; Reach: synthetic; trigger: a shared rule; evidence: fixture",
                            "Keep the rule in one place.",
                        ]
                    ],
                },
                "Expected effects": {
                    "columns": [
                        "Finding",
                        "Observable",
                        "Read how",
                        "Value at emission",
                    ],
                    "rows": [
                        [
                            f"`{physical}`",
                            "fixture output",
                            "`python3 -c \"print('fixture')\"`",
                            "duplicated",
                        ]
                    ],
                },
            },
        )
        opened = subprocess.run(
            [
                sys.executable,
                str(base.ROOT / "references" / "finding_guard.py"),
                "open",
                "--root",
                str(self.root),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual((0, True), (opened.returncode, iv in opened.stdout))
        target = () if "low" in severity else ("--target-subset", iv)
        observed = self.step(
            label,
            "observe",
            "round_close.py",
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--guide",
            self.guide,
            "--iter",
            "1",
            "--delivery-round",
            "1",
            "--phase",
            "verify",
            "--round-cost",
            "1",
            "--progress-render",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(self.initial_snapshot_path),
            *target,
        )
        self.commit_observation(observed)
        return iv, self.resume(label, verification)

    def test_a_low_iv_under_a_medium_floor_stays_open_without_blocking(self) -> None:
        iv, resumed = self._drive_iv("g242_low", "💡 low")
        self.assertEqual(
            ("verify clean", [], [iv], []),
            (
                resumed["phase"],
                resumed["open_target_ivs"],
                resumed["open_below_floor_ivs"],
                resumed["dirty"],
            ),
        )
        self.assertTrue(
            resumed["next_action"].startswith(
                "after the committed post-verification O(n) observation, launch "
                "/outcome-review "
            ),
            resumed["next_action"],
        )

    def test_a_medium_iv_under_a_medium_floor_still_requires_its_replan(self) -> None:
        iv, resumed = self._drive_iv("g242_medium", "⚠️ med.")
        self.assertEqual(
            (
                "verify dirty",
                [iv],
                [],
                "target-IV replan required: commit a new guide sourcing this verification head, then prepare its first wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only",
            ),
            (
                resumed["phase"],
                resumed["open_target_ivs"],
                resumed["open_below_floor_ivs"],
                resumed["next_action"],
            ),
        )


class NewDeliveryFlowSlowE2ETests(DeliveryFlowSlowE2ETests):
    artifact_root = base.LAYOUT_NEW_ROOT
