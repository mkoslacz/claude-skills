"""Admission parity cells, a repair dispatch's own card bound.

`docs/audits/pragmatic-review-report-v154.md#CR-01`. `IMPL-1` is dirty and
`IMPL-2` verified, so the oracle's repair selection is `IMPL-1` alone. A
context-free repair dispatch read only that its cards exist, so a dispatch of
the verified `IMPL-2` was prepared and reserved; the oracle refuses that
attempt. Each cell reads the oracle's admission and the dispatch for both
cards. The fixture and the points are `tests.test_admission_parity_e2e`'s,
reached by attribute.
"""

from __future__ import annotations

import json

from tests import test_admission_parity_e2e as cells
from tests import test_delivery_flow_e2e as base
from tools import codex_wave, inner_redispatch, round_close, round_evidence
from tools.round_evidence import ORACLE_DISPATCH_REFUSAL


class VerifiedCardRepairCell(cells.AdmissionParityFixture):
    def exercise_verified_card_repair(self, path: str) -> None:
        _impl, head, _collections, _observed, resumed = self.first_chain_round(
            path, card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"}
        )
        assert resumed is not None
        dirty = f"{base.alias(self.artifact_root, self.guide)}#IMPL-1"
        self.assertEqual(
            ("verify dirty", [dirty]), (resumed["phase"], resumed["dirty"])
        )
        old, previous = round_close.resume_machine(
            root=self.root,
            guide=self.guide,
            verification=head,
            ledger=self.root / self.ledger,
        )
        expected = sorted(old.required_implementation_cards())
        answer = self.oracle(self.guide, head, "IMPL-1")
        self.assertEqual(0, answer.returncode, answer.stderr)
        admitted = json.loads(answer.stdout)
        self.assertEqual(
            (True, expected, head, previous["next_attempt"], None),
            (
                admitted["launch_admitted"],
                admitted["attempted_cards"],
                admitted["inputs"]["verification"],
                admitted["delivery_round"],
                admitted["reason"],
            ),
        )
        context = self.records / "admitted-attempt.json"
        context.write_text(answer.stdout)
        self.assertEqual(
            (),
            round_evidence.repair_dispatch_context(
                self.root, self.guide, head, None, ["IMPL-1"], context
            ),
        )
        self.assertEqual(
            [],
            round_evidence.oracle_attempt_errors(
                self.root, self.guide, head, None, ["IMPL-1"]
            ),
        )
        # Stop at the writer-capture boundary after the real close admits the
        # saved scope, using the same inputs already compared with resume_machine.
        revision = base.git(self.root, "rev-parse", "HEAD")
        close = self.tool(
            "codex_wave.py",
            "close",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--wave",
            "1",
            "--base",
            revision,
            "--verification",
            head,
            "--cards",
            "IMPL-1",
            "--attempt-context",
            str(context),
            "--records",
            str(self.records / "codex-close"),
            "--worktrees",
            str(self.directory / "absent-writers"),
            "--integration",
            "--integration-base",
            revision,
            "--final",
            "--gate-command",
            "python3",
            "-V",
        )
        self.assertEqual(1, close.returncode)
        self.assertTrue(
            self.reason(close, "codex wave close blocked: ").startswith(
                "CODEX_WAVE_CLOSE_CAPTURE:"
            ),
            close.stderr,
        )
        self.assertFalse((self.records / "codex-close" / "close-final-wave-1").exists())
        guide = self.root / self.guide
        denied = ["IMPL-2"]
        rejected = f"{base.alias(self.artifact_root, self.guide)}#IMPL-2"
        self.assertNotIn(rejected, expected)
        refusal = (
            f"{ORACLE_DISPATCH_REFUSAL}cards outside the repair selection "
            f"{expected}: {[rejected]}; "
        )
        with self.assertRaises(round_evidence.RoundEvidenceError) as codex:
            codex_wave.prepare_wave(
                root=self.root,
                guide=guide,
                wave=2,
                base=base.git(self.root, "rev-parse", "HEAD"),
                catalogue={},
                records=self.records / "codex-denied",
                worktrees=self.directory / "codex-denied",
                verification=head,
                cards=denied,
            )
        declaration = self.records / "declaration-denied"
        with self.assertRaises(round_evidence.RoundEvidenceError) as declared:
            round_evidence.declare(
                guide, 2, (), declaration, cards=denied, verification=head
            )
        for error in (codex, declared):
            self.assertTrue(str(error.exception).startswith(refusal), error.exception)
        self.assertFalse((self.records / "codex-denied").exists())
        self.assertFalse(declaration.exists())
        repair = {"feedback": head, "kind": "repair", "cycle": 1}
        ledger = self.root / self.ledger
        before = ledger.read_bytes()
        with self.assertRaisesRegex(
            inner_redispatch.InnerRedispatchError,
            "writer batch is outside the repair selection",
        ):
            inner_redispatch.admit(
                root=self.root,
                guide=guide,
                wave=2,
                agents=["Agent 2"],
                request={**repair, "record": self.ledger, "dispatch": "reserve-denied"},
            )
        self.assertEqual(before, ledger.read_bytes())
        verdicts = []
        for card, wave in (("IMPL-2", "2"), ("IMPL-1", "1")):
            oracle = self.oracle(self.guide, head, card)
            run_id = f"verified-card-{card}"
            point = self.dispatch(
                run_id,
                self.guide,
                repair,
                "--cards",
                card,
                "--verification",
                head,
                wave=wave,
            )
            verdicts.append((card, oracle.returncode == 0, point.returncode == 0))
            if point.returncode:
                self.assertTrue(
                    self.reason(point, "wave driver: ").startswith(refusal),
                    point.stderr,
                )
                self.assertFalse((self.records / run_id).exists())
        self.assertEqual([("IMPL-2", False, False), ("IMPL-1", True, True)], verdicts)


class LegacyVerifiedCardRepairTests(VerifiedCardRepairCell):
    def test_a_repair_dispatch_holds_only_cards_the_oracle_selects(self) -> None:
        self.exercise_verified_card_repair("legacy_verified_card")


class NewVerifiedCardRepairTests(VerifiedCardRepairCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_repair_dispatch_holds_only_cards_the_oracle_selects(self) -> None:
        self.exercise_verified_card_repair("new_verified_card")
