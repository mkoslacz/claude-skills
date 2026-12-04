"""Drive an EFF replan and its repair through context-bound verification."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests import test_round_close_effect_branch as effect
from tests.artifact_layout import identity
from tools import implementation_authorship, wave_driver

EFFECT_PROVENANCE = (identity("docs/audits/pragmatic-review-report-v165.md#CR-04"),)
EFFECT_STEPS = chain.EFFECT_ATTEMPT_CONTEXT_STEPS


class EffectAttemptContextCell(base.DeliveryFlowFixture):
    directory: Path
    class_step_log: Path

    @property
    def source(self) -> str:
        fixture = getattr(self, "effect_fixture", None)
        return fixture.outcome if fixture is not None else super().source

    @property
    def goal(self) -> str:
        fixture = getattr(self, "effect_fixture", None)
        return fixture.goal if fixture is not None else super().goal

    @property
    def guide(self) -> str:
        fixture = getattr(self, "effect_fixture", None)
        return fixture.guide if fixture is not None else super().guide

    @property
    def plan(self) -> str:
        fixture = getattr(self, "effect_fixture", None)
        return "none — standalone goal" if fixture is not None else super().plan

    def _effect_preflight(self, path: str, verification: str) -> Path:
        fixture = self.effect_fixture
        accounting = self.root / ".git/accounting.json"
        accounting.write_text(json.dumps(fixture.accounting), encoding="utf-8")
        arguments = [
            "repair-preflight",
            "--root",
            str(self.root),
            "--guide",
            fixture.effect_guide,
            "--verification",
            verification,
            "--ledger",
            str(self.root / self.ledger),
            "--cards",
            "IMPL-8",
            "--outcome-accounting",
            str(accounting),
        ]
        for outcome in fixture.all_outcomes:
            arguments.extend(("--outcome", outcome))
        completed = subprocess.run(
            [sys.executable, str(base.ROOT / "tools/round_evidence.py"), *arguments],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, completed.returncode, completed.stderr)
        context = self.directory / f"{path}-attempt-context.json"
        context.write_text(completed.stdout, encoding="utf-8")
        self.assertEqual(True, json.loads(completed.stdout)["launch_admitted"])
        return context

    def _publish_implementation(
        self,
        path: str,
        run_id: str,
        report: str,
        *,
        outcome: str,
        delivery_round: str,
        feedback: str,
        prior_impl: str,
    ) -> str:
        facts = self._report_facts(
            report,
            cards=("IMPL-8",),
            outcome=outcome,
            guide=self.effect_fixture.effect_guide,
            delivery_round=delivery_round,
            wave_status="wave 1: 0 (fixture chain completed)",
            overrides={
                "Invocation mode": "effect replan first pass"
                if outcome == "partial"
                else "same-guide selective repair",
                "Verification feedback": f"`{feedback}`",
                "Previous verification-chain head": f"`{feedback}`",
                "Newest prior implementation evidence": f"`{prior_impl}`",
            },
        )
        draft = self._render_implementation_draft(
            report, facts, guide=self.effect_fixture.effect_guide
        )
        draft_path = self.directory / f"{path}-implementation-draft.md"
        draft_path.write_text(draft, encoding="utf-8")
        kit = self.report_route(
            path,
            (run_id,),
            draft=draft_path,
            guide=self.effect_fixture.effect_guide,
        )
        native = self._report_native(kit["roles"]["signer"]["route"], "signer", path)
        decisions = self.directory / f"{path}-signer-decisions.json"
        decisions.write_text(
            json.dumps(
                {
                    "signer_run_id": self.signer_run_id(path),
                    "report_sha256": implementation_authorship.content_digest(draft),
                    "card_outcomes": {
                        f"{self.effect_fixture.effect_guide}#IMPL-8": outcome
                    },
                }
            ),
            encoding="utf-8",
        )
        readings = self.directory / f"{path}-required-readings.json"
        readings.write_text("[]\n", encoding="utf-8")
        signer = self.step(
            path,
            "report-author",
            "round_close.py",
            "report-author",
            "--role",
            "signer",
            "--resolution",
            kit["roles"]["signer"]["route"],
            "--native",
            str(native),
            "--root",
            str(self.root),
            "--draft",
            str(draft_path),
            "--artifact-path",
            report,
            "--decisions",
            str(decisions),
            "--required-readings",
            str(readings),
        )
        facts["authorship"] = signer
        self._report_publish(
            path,
            report,
            facts,
            step="report-publish",
            guide=self.effect_fixture.effect_guide,
        )
        return report

    def _observe_effect(
        self,
        path: str,
        iteration: int,
        delivery_round: int,
        previous: str,
        *,
        message: str,
    ) -> dict[str, Any]:
        fixture = self.effect_fixture
        accounting = self.root / ".git/accounting.json"
        accounting.write_text(json.dumps(fixture.accounting), encoding="utf-8")
        arguments = [
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--iter",
            str(iteration),
            "--delivery-round",
            str(delivery_round),
            "--phase",
            "verification",
            "--guide",
            fixture.effect_guide,
            "--round-cost",
            "1",
            "--progress",
            message,
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            previous,
            "--outcome-accounting",
            str(accounting),
        ]
        for outcome in fixture.all_outcomes:
            arguments.extend(("--outcome", outcome))
        observed = self.step(path, "observe", "round_close.py", *arguments)
        self.commit_observation(observed)
        return observed

    def _refuse_close_attempt_context(
        self, path: str, run_id: str, context: Path
    ) -> None:
        subcommands = next(
            action.choices
            for action in wave_driver._parser()._actions
            if isinstance(action, argparse._SubParsersAction)
        )
        close_round = subcommands["close-round"]
        self.assertEqual(
            False, "--attempt-context" in close_round._option_string_actions
        )
        refused = self.step(
            path,
            "close-round-attempt-context-refusal",
            "wave_driver.py",
            "close-round",
            "1",
            run_id,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--toolkit",
            str(base.ROOT),
            "--attempt-context",
            str(context),
            refusal=(2, "unrecognized arguments"),
        )
        self.assertEqual(True, "refusal" in refused)

    def exercise_effect_attempt_context(self, path: str, layout: str) -> None:
        cell = next(
            candidate
            for candidate in chain.CHAIN_MATRIX
            if (candidate.layout, candidate.shape) == (layout, "effect-attempt-context")
        )
        self.assertEqual(
            (EFFECT_PROVENANCE, "terminal"), (cell.provenance, cell.steps[-1])
        )
        fixture_root = self.directory / "effect-repository"
        fixture_root.mkdir()
        fixture = effect.EffectBranchFixture(fixture_root, round_bound=3)
        fixture.add_effect_guide()
        self.effect_fixture = fixture
        self.root = fixture.root
        self.records = self.directory / "records"
        self.records.mkdir(exist_ok=True)
        self.ledger = "ledger.md"
        self.package_cards = (
            base.FixtureCard("IMPL-8", "EFF-01", 1, "src/product.py"),
        )
        self.initial_snapshot_path = (
            self.root / "docs/cycle-state/evidence/round-1/ledger-open-refs-4.json"
        )
        self.assertEqual(
            True,
            fixture.effect in (self.root / fixture.outcome).read_text(encoding="utf-8"),
        )

        first_context = self._effect_preflight(path, fixture.verification)
        first_run = f"{path}-effect-first-pass"
        self.prepare(
            path,
            first_run,
            cards="IMPL-8",
            guide=fixture.effect_guide,
            verification=fixture.verification,
            attempt_context=first_context,
        )
        first_launch = json.loads(
            (self.records / first_run / "launch-input.json").read_text(encoding="utf-8")
        )
        self.assertEqual(str(first_context), first_launch["attempt_context"])
        self.writer_commits(first_run, suffix="-effect-first-pass")
        first_closed = self.close_round(path, first_run, 1, final=True, retain=True)
        self.assertEqual("ok", first_closed["status"])

        first_impl = "docs/impl-guides/effect-impl-report-20260101-1520.md"
        first_impl = self._publish_implementation(
            f"{path}-effect-first-pass",
            first_run,
            first_impl,
            outcome="partial",
            delivery_round="2 of 3",
            feedback=fixture.verification,
            prior_impl=fixture.impl,
        )
        first_verify = "docs/impl-guides/effect-verify-report-20260101-1525.md"
        launched_first = self.launch_verify(
            path,
            first_impl,
            collections=(self.records / first_run / "collect.json",),
            cards=("IMPL-8",),
            wave=1,
            guide=fixture.effect_guide,
            verification=fixture.verification,
            attempt_context=first_context,
            suffix="-effect-first-pass",
        )
        self.assertEqual(
            ("ok", "launch-verify"),
            (launched_first["status"], launched_first["command"]),
        )
        first_verify = self._verification_report(
            first_impl,
            card_outcomes={"IMPL-8": "partial"},
            path=first_verify,
            log_path=f"{path}-effect-first-pass",
            guide=fixture.effect_guide,
            delivery_round="2 of 3",
            previous_verification=fixture.verification,
        )
        self.assertEqual(
            True,
            f"| `{fixture.effect_guide}#IMPL-8` | partial |"
            in (self.root / first_verify).read_text(encoding="utf-8"),
        )
        self._refuse_close_attempt_context(path, first_run, first_context)
        first_observation = self._observe_effect(
            path,
            5,
            2,
            str(self.initial_snapshot_path),
            message="**ELI5:** the EFF first pass leaves IMPL-8 dirty",
        )
        repair_context = self._effect_preflight(path, first_verify)
        repair_admission = json.loads(repair_context.read_text(encoding="utf-8"))
        self.assertEqual(3, repair_admission["state"]["next_attempt"])
        self.assertEqual(
            True,
            hashlib.sha256(first_context.read_bytes()).hexdigest()
            != hashlib.sha256(repair_context.read_bytes()).hexdigest(),
        )
        repair_run = f"{path}-effect-repair"
        self.prepare(
            path,
            repair_run,
            cards="IMPL-8",
            guide=fixture.effect_guide,
            verification=first_verify,
            attempt_context=repair_context,
        )
        repair_launch = json.loads(
            (self.records / repair_run / "launch-input.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(str(repair_context), repair_launch["attempt_context"])
        self.writer_commits(repair_run, suffix="-effect-repair")
        repair_closed = self.close_round(path, repair_run, 1, final=True, retain=True)
        self.assertEqual("ok", repair_closed["status"])

        repair_impl = "docs/impl-guides/effect-impl-report-20260101-1530.md"
        repair_impl = self._publish_implementation(
            f"{path}-effect-repair",
            repair_run,
            repair_impl,
            outcome="implemented",
            delivery_round="3 of 3",
            feedback=first_verify,
            prior_impl=first_impl,
        )
        launched_repair = self.launch_verify(
            path,
            repair_impl,
            collections=(self.records / repair_run / "collect.json",),
            cards=("IMPL-8",),
            wave=1,
            guide=fixture.effect_guide,
            verification=first_verify,
            attempt_context=repair_context,
            suffix="-effect-repair",
        )
        self.assertEqual(
            ("ok", "launch-verify"),
            (launched_repair["status"], launched_repair["command"]),
        )
        repair_verify = self._verification_report(
            repair_impl,
            card_outcomes={"IMPL-8": "verified"},
            path=fixture.effect_verification,
            log_path=f"{path}-effect-repair",
            guide=fixture.effect_guide,
            delivery_round="3 of 3",
            previous_verification=first_verify,
        )
        self.assertEqual(
            True,
            f"| `{fixture.effect_guide}#IMPL-8` | verified |"
            in (self.root / repair_verify).read_text(encoding="utf-8"),
        )
        self._refuse_close_attempt_context(path, repair_run, repair_context)
        repair_observation = self._observe_effect(
            path,
            6,
            3,
            first_observation["snapshot"],
            message="**ELI5:** the EFF repair verifies IMPL-8 clean",
        )
        self.assertEqual(False, bool(repair_observation.get("refs")))
        launch = self.launch_outcome(
            path,
            repair_verify,
            collections=(
                self.records / first_run / "collect.json",
                self.records / repair_run / "collect.json",
            ),
            include_ledger=False,
            guide=fixture.effect_guide,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (launch["status"], launch["command"])
        )
        effect_outcome = self.publish_outcome(
            path,
            repair_verify,
            guide=fixture.effect_guide,
            finding_refs=(fixture.effect,),
            stamp="1630",
        )
        self.assertEqual(True, (self.root / effect_outcome).is_file())
        outcome_observation = self.observe_outcomes(
            path,
            tuple(fixture.all_outcomes) + (effect_outcome,),
            repair_observation["snapshot"],
            iteration=7,
            delivery_round=3,
            guide=fixture.effect_guide,
            accounting=self.root / ".git/accounting.json",
        )
        self.assertEqual("ok", outcome_observation["status"])
        complete = self.resume_outcomes(
            path,
            repair_verify,
            tuple(fixture.all_outcomes) + (effect_outcome,),
            guide=fixture.effect_guide,
            accounting=self.root / ".git/accounting.json",
        )
        self.assertEqual(True, complete["cycle_complete"])
        self.terminal_cell(
            path,
            repair_verify,
            tuple(fixture.all_outcomes) + (effect_outcome,),
            (
                self.records / first_run / "collect.json",
                self.records / repair_run / "collect.json",
            ),
            guide=fixture.effect_guide,
            accounting=complete.get("outcome_accounting"),
        )
        records = base._step_records(self.class_step_log) + base._step_records(
            self.test_step_log
        )
        self.assertEqual(list(EFFECT_STEPS), chain.logged_chain_steps(records))
        self.assertEqual(
            [
                hashlib.sha256(first_context.read_bytes()).hexdigest(),
                hashlib.sha256(repair_context.read_bytes()).hexdigest(),
            ],
            [
                hashlib.sha256(
                    Path(first_launch["attempt_context"]).read_bytes()
                ).hexdigest(),
                hashlib.sha256(
                    Path(repair_launch["attempt_context"]).read_bytes()
                ).hexdigest(),
            ],
        )


class LegacyEffectAttemptContextChainTests(EffectAttemptContextCell):
    artifact_root = base.LEGACY_ROOT

    def test_effect_attempt_context(self) -> None:
        cell = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape) == ("legacy", "effect-attempt-context")
        )
        self.assertEqual(EFFECT_PROVENANCE, cell.provenance)
        self.exercise_effect_attempt_context("legacy_effect_attempt_context", "legacy")


if __name__ == "__main__":
    import unittest

    unittest.main()
