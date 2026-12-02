"""Admission parity cells for a repair round's decision rows and below-floor IVs.

`docs/audits/pragmatic-review-report-v162.md#CR-01` (abdiag, 16.12.57). Two
consumer rounds stopped at a later point that refused what an earlier one had
admitted:

- a `landed` row on OP-01 was admitted while its sole planning card was `partial`,
  and the repair verification that then measured the card `verified` could not be
  committed: "decision on … conflicts with …; a rejection closes only work no
  active guide plans". The row and the verification record one delivery, so both
  are admitted now, in either order.
- a `💡 low` `Probe defect` IV on the dirty card under a `medium` floor passed
  `measurement-repair`, and `repair-preflight` refused the repair it prescribes:
  "measurement correction requires the admitted IV for its exact card". The oracle
  now admits the correction from the IV it holds below the floor, and the IV stays
  held there, owing no carry or replan.

Each cell drives the consumer's route on the delivery-flow fixture, reached
through `tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import json
import unittest

from tests import test_admission_parity_e2e as cells
from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base

PRESERVED = "source requirement; at_target; all other acceptance conjuncts"


class LandedRowCell(cells.AdmissionParityFixture):
    """A `landed` row written while its planning card is `partial`, then the card verifies."""

    def exercise_landed_row(self, path: str) -> None:
        implementation, verification, _collections, observed, _resumed = (
            self.first_chain_round(
                path, card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"}
            )
        )
        assert observed is not None
        run_id = f"{path}-repair-run"
        self.prepare(path, run_id, wave=1, cards="IMPL-1", verification=verification)
        self.writer_commits(run_id, suffix="-repair")
        closed = self.close_round(path, run_id, 1, final=True)
        self.retain_final_writer_captures(run_id)
        delivery = base.git(self.root, "rev-parse", "HEAD")
        source = base.alias(self.artifact_root, self.source)
        decision = base.rooted(
            self.artifact_root, "docs/audits/operator-decisions-20261130-1300.md"
        )
        base._write(
            self.root / decision,
            "# Operator decisions — fixture landed row\n\n"
            "## Finding decisions\n\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when "
            "| Delivery commit | Read how | Value at decision |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f"| `{source}#OP-01` | landed | operator fixture | delivered by the "
            f"round-2 commit | the reading regresses | `{delivery}` | from the "
            "repository root: `python3 -c \"print('fixture')\"` | `fixture` |\n\n"
            "## Handoff\n"
            f"- Source: `{self.source}`\n"
            f"- Scope: `{source}#OP-01`\n"
            "- State: `decided`\n- Evidence: `fixture decision`\n- Next: `none`\n",
        )
        plan = self.dispatcher_commit(decision, "fixture landed row on OP-01")
        implementation_two = self.stub_implementation_report(
            path,
            (run_id,),
            cards=("IMPL-1",),
            wave_status=(
                "wave 1: 0 (marker present, log 13B); wave 2: blocked — the fixture "
                "repair selects only this card's wave"
            ),
            report=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-impl-report-20261130-1200.md",
            ),
            delivery_round="2 of 2",
            summary={
                "Invocation mode": "same-guide selective repair",
                "Verification feedback": f"`{verification}`",
                "Previous verification-chain head": f"`{verification}`",
                "Newest prior implementation evidence": f"`{implementation}`",
            },
        )
        self.launch_verify(
            path,
            implementation_two,
            collections=(self.records / run_id / "collect.json",),
            cards=("IMPL-1",),
            wave=1,
            suffix="-repair",
        )
        # Refused before the fix: "decision on …#OP-01 conflicts with …#IMPL-1".
        verification_two = self._verification_report(
            implementation_two,
            card_outcomes={"IMPL-1": "verified", "IMPL-2": "not checked"},
            path=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-verify-report-20261130-1210.md",
            ),
            log_path=path,
            delivery_round="2 of 2",
            previous_verification=verification,
        )
        chain.LayoutNewChainTests.observe_round(
            self, path, self.guide, 2, observed["snapshot"]
        )
        resumed = self.resume(path, verification_two)
        self.assertEqual(
            (
                "ok",
                [(decision, "outcome-decision-merge")],
                "verify clean",
                [],
                sorted(
                    base.alias(self.artifact_root, f"{self.guide}#{card}")
                    for card in ("IMPL-1", "IMPL-2")
                ),
            ),
            (
                closed["status"],
                [(entry["path"], entry["role"]) for entry in plan["paths"]],
                resumed["phase"],
                resumed["dirty"],
                sorted(resumed["verified"]),
            ),
        )


class BelowFloorProbeCell(cells.AdmissionParityFixture):
    """A below-floor `Probe defect` IV on the dirty card prescribes its measurement repair."""

    def exercise_below_floor_probe(self, path: str) -> None:
        initial_verification = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        source_ref = f"{base.alias(self.artifact_root, self.source)}#OP-01"
        card_ref = f"{self.guide}#IMPL-1"
        iv_ref = f"{initial_verification}#IV-01"
        location = "`probes/op_01.py` (the fixture reading of IMPL-1)"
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
                        "💡 low",
                        "IMPL-1",
                        location,
                        "The card's own reader keys its map by path. First found by:"
                        " review — verifier. Class: singular — one named reader;"
                        " Reach: pipeline; trigger: fixture reading; evidence: fixture",
                        "Read IMPL-1's output through probes/op_01.py keyed by card,"
                        " not by path; the source requirement, at_target and every"
                        " other conjunct are unchanged.",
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
                "rows": [[iv_ref, source_ref, card_ref, location, PRESERVED]],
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
        implementation, verification, _collections, observed, resumed = (
            self.first_chain_round(
                path,
                card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
                findings=findings,
            )
        )
        assert observed is not None and resumed is not None
        iv = base.alias(self.artifact_root, iv_ref)
        held = (resumed["open_below_floor_ivs"], resumed["open_target_ivs"])
        supplement = base.rooted(
            self.artifact_root,
            f"docs/impl-guides/{path}-measurement-repair-20261130-1240.md",
        )
        base._write(
            self.root / supplement,
            "# Measurement repair supplement\n\n"
            "## Repair measurement corrections\n\n"
            "| Source | Card | Adjudication | Reader scope | Preserved acceptance |\n"
            "|---|---|---|---|---|\n"
            f"| `{source_ref}` | `{card_ref}` | `{iv_ref}` | {location} | {PRESERVED} |\n",
        )
        self.dispatcher_commit(supplement, "commit reader repair supplement")
        repair = self.tool(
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
        # Refused before the fix: "measurement correction requires the admitted IV
        # for its exact card".
        preflight = self.oracle(
            self.guide, verification, "IMPL-1", "--supplement", supplement
        )
        self.assertEqual(0, preflight.returncode, preflight.stderr)
        context = self.directory / "attempt-context.json"
        context.write_text(preflight.stdout, encoding="utf-8")
        repair_findings = {
            "Repair measurement verification": {
                "columns": ["Adjudication", "Outcome", "Evidence"],
                "rows": [
                    [
                        iv_ref,
                        "checked",
                        "IV-01's Recommendation read the card through the corrected"
                        " probe at the result commit; at_target and every other"
                        " acceptance reading preserved.",
                    ]
                ],
            },
        }
        _repair, repair_verification, _repair_collections = self.repair_chain_card(
            path,
            "IMPL-1",
            implementation,
            verification,
            supplement=supplement,
            verification_findings=repair_findings,
            attempt_context=context,
        )
        launch = json.loads(
            (self.records / f"{path}-repair-run" / "launch-input.json").read_text(
                encoding="utf-8"
            )
        )
        chain.LayoutNewChainTests.observe_round(
            self, path, self.guide, 2, observed["snapshot"]
        )
        repaired = self.resume(path, repair_verification)
        self.assertEqual(
            (
                ([iv], []),
                (0, 0, True),
                ["src/a.py", "probes/op_01.py"],
                ("verify clean", [], [iv], []),
                True,
            ),
            (
                held,
                (
                    repair.returncode,
                    preflight.returncode,
                    json.loads(preflight.stdout or "{}").get("launch_admitted"),
                ),
                launch["agents"][0]["files"],
                (
                    repaired["phase"],
                    repaired["dirty"],
                    repaired["open_below_floor_ivs"],
                    repaired["open_target_ivs"],
                ),
                base.alias(self.artifact_root, card_ref) in repaired["verified"],
            ),
            preflight.stderr,
        )


class LegacyLandedRowTests(LandedRowCell):
    def test_a_landed_row_and_its_cards_later_verification_both_commit(self) -> None:
        self.exercise_landed_row("legacy_landed_row")


class NewLandedRowTests(LandedRowCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_landed_row_and_its_cards_later_verification_both_commit(self) -> None:
        self.exercise_landed_row("new_landed_row")


class LegacyBelowFloorProbeTests(BelowFloorProbeCell):
    def test_a_below_floor_probe_defect_admits_its_measurement_repair(self) -> None:
        self.exercise_below_floor_probe("legacy_below_floor_probe")


class NewBelowFloorProbeTests(BelowFloorProbeCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_below_floor_probe_defect_admits_its_measurement_repair(self) -> None:
        self.exercise_below_floor_probe("new_below_floor_probe")


if __name__ == "__main__":
    unittest.main()
