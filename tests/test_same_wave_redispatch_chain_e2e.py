from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from tests import test_admission_parity_e2e as admission
from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tools import attempt_identity, inner_redispatch

PROVENANCE = identity("docs/audits/pragmatic-review-report-v166.md#CR-05")
CARDS = ("IMPL-1", "IMPL-2")
PACKAGE_CARDS = (
    base.FixtureCard("IMPL-1", "OP-01", 1, "src/a.py"),
    base.FixtureCard("IMPL-2", "OP-02", 1, "src/b.py"),
)


class SameWaveRedispatchCell(admission.AdmissionParityFixture):
    package_cards = PACKAGE_CARDS

    @classmethod
    def setUpClass(cls) -> None:
        original = base._fixture_package

        def fixture_package(
            root: Path, artifact_root: str, cards: tuple[base.FixtureCard, ...]
        ) -> None:
            original(root, artifact_root, cards)
            guide = root / base.rooted(artifact_root, base.GUIDE)
            text = guide.read_text(encoding="utf-8")
            guide.write_text(
                text.replace(
                    "## Execution plan\n",
                    "## Execution plan\n\n**Internal redispatch limit:** 2\n",
                    1,
                ),
                encoding="utf-8",
            )

        with patch.object(base, "_fixture_package", fixture_package):
            super().setUpClass()

    def exercise_same_wave_redispatch(self, path: str) -> None:
        first_implementation, verification, _initial, observed, resumed = (
            self.first_chain_round(
                path,
                card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
            )
        )
        assert observed is not None
        assert resumed is not None
        self.assertEqual("verify dirty", resumed["phase"])

        preflight = self.oracle(self.guide, verification, "IMPL-1")
        self.assertEqual(0, preflight.returncode, preflight.stderr)
        context = self.directory / f"{path}-repair-context.json"
        context.write_text(preflight.stdout, encoding="utf-8")

        first_run = f"{path}-repair-first-pass"
        redispatch_run = f"{path}-repair-redispatch"
        first_prepared = self.dispatch(
            first_run,
            self.guide,
            {"feedback": verification, "kind": "repair", "cycle": 1},
            "--cards",
            "IMPL-1",
            "--verification",
            verification,
            "--attempt-context",
            str(context),
        )
        self.assertEqual(0, first_prepared.returncode, first_prepared.stderr)
        self.writer_commits(first_run, cards=("IMPL-1",), suffix="-first-pass")
        first_close = self.close_round(path, first_run, 1)
        self.assertEqual("ok", first_close["status"])

        negative_context = self.directory / f"{path}-other-context.json"
        negative_context.write_text(
            json.dumps(
                {
                    **json.loads(context.read_text(encoding="utf-8")),
                    "attempted_cards": [],
                }
            ),
            encoding="utf-8",
        )
        negative_run = self.records / f"{path}-other-attempt-context"
        negative_run.mkdir()
        negative_launch = json.loads(
            (self.records / first_run / "launch-input.json").read_text(encoding="utf-8")
        )
        negative_launch["attempt_context"] = str(negative_context)
        (negative_run / "launch-input.json").write_text(
            json.dumps(negative_launch), encoding="utf-8"
        )
        (negative_run / "collect.json").write_bytes(
            (self.records / first_run / "collect.json").read_bytes()
        )
        self.assertNotEqual(
            attempt_identity.attempt_context_digest(context),
            attempt_identity.attempt_context_digest(negative_context),
        )

        redispatch_prepared = self.dispatch(
            redispatch_run,
            self.guide,
            {"feedback": verification, "kind": "repair", "cycle": 2},
            "--cards",
            "IMPL-1",
            "--verification",
            verification,
            "--attempt-context",
            str(context),
        )
        self.assertEqual(0, redispatch_prepared.returncode, redispatch_prepared.stderr)
        self.writer_commits(redispatch_run, cards=("IMPL-1",), suffix="-redispatch")
        final = self.close_round(path, redispatch_run, 1, final=True)
        self.assertEqual("ok", final["status"])

        handover = (
            self.records / redispatch_run / "close-round" / "handover.md"
        ).read_text(encoding="utf-8")
        first_collection = self.records / first_run / "collect.json"
        redispatch_collection = self.records / redispatch_run / "collect.json"
        self.assertIn(str(first_collection), handover)
        self.assertIn(str(redispatch_collection), handover)
        self.assertNotIn(str(negative_run / "collect.json"), handover)
        readings = json.loads(
            (
                self.records / redispatch_run / "close-round" / "required-readings.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(["IMPL-1"], [row["card"] for row in readings])

        rows = inner_redispatch._rows(
            (self.root / self.ledger).read_text(encoding="utf-8")
        )
        repair_rows = [row for row in rows if row[7] in {first_run, redispatch_run}]
        self.assertEqual(2, len(repair_rows))
        self.assertEqual({"1", "2"}, {row[3] for row in repair_rows})
        self.assertEqual({"repair"}, {row[4] for row in repair_rows})
        self.assertEqual({"1"}, {row[5] for row in repair_rows})

        repair_runs = (first_run, redispatch_run)
        repair_collections = tuple(
            self.records / run / "collect.json" for run in repair_runs
        )
        implementation = self.stub_implementation_report(
            path,
            repair_runs,
            cards=("IMPL-1",),
            wave_status="wave 1: 0 (marker present, log 13B)",
            report=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-impl-report-20261204-2310.md",
            ),
            delivery_round="2 of 2",
            summary={
                "Invocation mode": "same-guide selective repair",
                "Verification feedback": f"`{verification}`",
                "Previous verification-chain head": f"`{verification}`",
                "Newest prior implementation evidence": f"`{first_implementation}`",
            },
        )
        brief = (
            self.records / f"{path}-{redispatch_run}-report-kit" / "signer-brief.md"
        ).read_text(encoding="utf-8")
        card_section = brief.split("## Card IDs\n\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual(
            [f"{self.guide}#IMPL-1"], [line[3:-1] for line in card_section.splitlines()]
        )

        launched = self.launch_verify(
            path,
            implementation,
            collections=repair_collections,
            cards=("IMPL-1",),
            wave=1,
            suffix="-repair",
            verification=verification,
            attempt_context=context,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (launched["status"], launched["command"])
        )
        repair_verification = self._verification_report(
            implementation,
            card_outcomes=dict.fromkeys(CARDS, "verified"),
            path=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-verify-report-20261204-2320.md",
            ),
            log_path=path,
            delivery_round="2 of 2",
            previous_verification=verification,
        )
        second_observation = chain.LayoutNewChainTests.observe_round(
            self,
            path,
            self.guide,
            2,
            observed["snapshot"],
            delivery_round=2,
        )
        resumed_repair = self.resume(path, repair_verification)
        self.assertEqual(
            ("verify clean", [], []),
            (
                resumed_repair["phase"],
                resumed_repair["dirty"],
                resumed_repair["open_target_ivs"],
            ),
        )
        final_verifier_collection = (
            self.records / f"verify-{path}-repair" / "collect-final.json"
        )
        outcome = self.launch_outcome(
            path,
            repair_verification,
            collections=(*repair_collections, final_verifier_collection),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (outcome["status"], outcome["command"])
        )
        completed = self.finish_closing_outcome(
            path,
            repair_verification,
            repair_collections,
            second_observation,
            iteration=3,
            delivery_round=2,
        )
        self.assertIs(completed.get("cycle_complete"), True)

        records = base._step_records(self.class_step_log) + base._step_records(
            self.test_step_log
        )
        self.assertEqual(
            list(chain.THROUGH_TERMINAL), chain.logged_chain_steps(records)
        )


class LegacySameWaveRedispatchChainTests(SameWaveRedispatchCell):
    def test_same_wave_redispatch(self) -> None:
        cell = next(
            item
            for item in chain.CHAIN_MATRIX
            if (item.layout, item.shape) == ("legacy", "same-wave-redispatch")
        )
        self.assertEqual((PROVENANCE,), cell.provenance)
        self.exercise_same_wave_redispatch("legacy_same_wave_redispatch")
