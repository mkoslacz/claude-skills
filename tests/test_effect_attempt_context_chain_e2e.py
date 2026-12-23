"""Drive an EFF replan and its repair through context-bound verification."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tools import implementation_authorship, wave_driver

EFFECT_PROVENANCE = (identity("docs/audits/pragmatic-review-report-v165.md#CR-04"),)
EFFECT_STEPS = chain.EFFECT_ATTEMPT_CONTEXT_STEPS


class EffectAttemptContextCell(base.DeliveryFlowFixture):
    directory: Path
    class_step_log: Path

    @classmethod
    def setUpClass(cls) -> None:
        fixture_package = base._fixture_package

        def parent_cycle_fixture(root: Path, artifact_root: str, cards) -> None:
            fixture_package(root, artifact_root, cards)
            for path in (
                base.rooted(artifact_root, base.GOAL),
                base.rooted(artifact_root, base.PLAN),
            ):
                target = root / path
                target.write_text(
                    target.read_text(encoding="utf-8").replace(
                        "**Round bound:** 2", "**Round bound:** 3", 1
                    ),
                    encoding="utf-8",
                )

        package_facts = base._package_facts

        def parent_cycle_facts(root: Path, artifact_root: str, cards) -> dict[str, Any]:
            facts = package_facts(root, artifact_root, cards)
            facts["pointers"]["round_bound"] = 3
            return facts

        with (
            patch.object(base, "_fixture_package", side_effect=parent_cycle_fixture),
            patch.object(base, "_package_facts", side_effect=parent_cycle_facts),
        ):
            super().setUpClass()

    @property
    def source(self) -> str:
        return getattr(self, "effect_source_outcome", super().source)

    def _effect_preflight(self, path: str, verification: str) -> Path:
        accounting = self.directory / f"{path}-effect-accounting.json"
        accounting.write_text(json.dumps(self.effect_accounting), encoding="utf-8")
        arguments = [
            "repair-preflight",
            "--root",
            str(self.root),
            "--guide",
            self.effect_guide,
            "--verification",
            verification,
            "--ledger",
            str(self.root / self.ledger),
            "--cards",
            "IMPL-8",
            "--outcome-accounting",
            str(accounting),
            "--outcome",
            self.effect_source_outcome,
        ]
        completed = subprocess.run(
            [sys.executable, str(base.ROOT / "tools/round_evidence.py"), *arguments],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, completed.returncode, completed.stderr)
        context = (
            self.directory / f"{path}-{Path(verification).stem}-attempt-context.json"
        )
        context.write_text(completed.stdout, encoding="utf-8")
        self.assertEqual(True, json.loads(completed.stdout)["launch_admitted"])
        return context

    def _emit_effect_source_outcome(self, path: str, verification: str) -> str:
        outcome = self.publish_outcome(
            path, verification, guide=self.guide, stamp="1200"
        )
        report = self.root / outcome
        lines = report.read_text(encoding="utf-8").splitlines()
        measurement = next(
            index
            for index, line in enumerate(lines)
            if line.startswith("| ") and f"#{self.package_cards[1].finding} |" in line
        )
        lines[measurement] = lines[measurement].replace(
            "| achieved | fixture output | absent | present | fixture reading |",
            "| not read | fixture output | absent | unavailable | fixture reading |",
        )
        handoff = lines.index("## Handoff")
        effect_sections = [
            "## Findings",
            "",
            "| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |",
            "|---|---|---|---|---|---|---|",
            f"| EFF-01 | not read | medium | `{base.alias(self.artifact_root, self.source)}#{self.package_cards[1].finding}` | `{self.effect_guide}#IMPL-8` | The second fixture measurement is unavailable. | Retain an independent fixture measurement. |",
            "",
            "## Expected effects",
            "",
            "| Finding | Observable | Read how | Value at emission |",
            "|---|---|---|---|",
            f"| `{outcome}#EFF-01` | second fixture output | independent fixture reading | unavailable |",
            "",
            "## Handoff",
            f"- Source: `{self.source}`",
            "- Scope: `EFF-01`",
            "- State: `open`",
            "- Evidence: `fixture`",
            "- Next: `none`",
        ]
        report.write_text(
            "\n".join([*lines[:handoff], *effect_sections, ""]), encoding="utf-8"
        )
        base.git(self.root, "add", "--", outcome)
        base.git(
            self.root,
            "commit",
            "--amend",  # one first version: a rewritten outcome is a contradiction
            "--quiet",
            "--message",
            "fixture closing outcome emits EFF [IMPL-11]",
        )
        return outcome

    def _write_effect_guide(self) -> None:
        self.effect_guide = base.rooted(
            self.artifact_root, "docs/impl-guides/effect-impl-guide-20261204-1200.md"
        )
        source = base.alias(self.artifact_root, self.effect_source_outcome)
        source_ref = f"{source}#EFF-01"
        guide = f"""# Implementation guide — fixture EFF branch

**Toolkit version:** {(base.ROOT / "version.txt").read_text(encoding="utf-8").strip()}
**Source:** `{source}`
**Generated:** 2026-12-04 12:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `{self.goal}`
**First guide:** `{self.guide}`
**Parent cycle:** `{self.plan}`
**Acceptance sweep:** none

### IMPL-8: Retain the effect branch marker

**Source:** `{source_ref}`
**Severity/Priority:** medium
**Wave:** 1
**Reasoning tier:** standard

#### What to do

Retain the second fixture product marker.

#### Scope
- Files: `src/product.py`
- New files: none
- Dependencies: none

#### Reading at guide time

`{source_ref}` — From the repository root: `python3 -c "print('fixture')"`

Value at emission: unavailable

#### Definition of Done
- [ ] The second fixture measurement is available.

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: effect fixture** — IMPL-8 — files: `src/product.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `fixture repository` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 -c "print('fixture gate')"` |

## Handoff
- Source: `{source}`
- Scope: `{source_ref}`
- State: `planned`
- Evidence: `fixture EFF branch`
- Next: `/start-impl {self.effect_guide}`
"""
        target = self.root / self.effect_guide
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(guide, encoding="utf-8")
        base.git(self.root, "add", "--", self.effect_guide)
        base.git(
            self.root,
            "commit",
            "--quiet",
            "--message",
            "fixture plans parent-cycle EFF guide [IMPL-11]",
        )

    def _write_effect_accounting(self, verification: str) -> None:
        def proof(path: str, supports: list[str], reason: str) -> dict[str, Any]:
            return {
                "path": path,
                "sha256": hashlib.sha256((self.root / path).read_bytes()).hexdigest(),
                "supports": supports,
                "reason": reason,
            }

        self.effect_accounting = {
            "schema": "outcome-entering-ref-accounting-v1",
            "rows": [
                {
                    "ref": f"{self.effect_source_outcome}#EFF-01",
                    "subject": "second fixture output",
                    "prior_cycle_count": 0,
                    "current_cycle_cost": 1,
                    "provenance": [
                        proof(
                            self.effect_source_outcome,
                            ["subject"],
                            "The closing outcome records the unavailable second measurement.",
                        ),
                        proof(
                            self.guide,
                            ["prior_cycle_count"],
                            "The first guide has no earlier nonconverged measurement cycle.",
                        ),
                        proof(
                            verification,
                            ["current_cycle_cost"],
                            "The first guide's implementation round was independently verified.",
                        ),
                    ],
                }
            ],
        }

    def _prepare_effect_attempt(
        self,
        path: str,
        run_id: str,
        *,
        feedback: str,
        verification: str,
        attempt_context: Path,
        kind: str,
        cycle: int,
    ) -> dict[str, Any]:
        budget = self.directory / f"{run_id}-execution-budget.json"
        budget.write_text(
            json.dumps(
                {
                    "record": self.ledger,
                    "feedback": feedback,
                    "kind": kind,
                    "cycle": cycle,
                    "dispatch": run_id,
                }
            ),
            encoding="utf-8",
        )
        return self.step(
            path,
            "prepare",
            "wave_driver.py",
            "prepare",
            self.effect_guide,
            "1",
            base.git(self.root, "rev-parse", "HEAD"),
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--run-id",
            run_id,
            "--toolkit",
            str(base.ROOT),
            "--execution-budget",
            str(budget),
            "--claude-catalogue",
            str(self.claude_catalogue),
            "--install-command",
            "none",
            "--cards",
            "IMPL-8",
            "--verification",
            verification,
            "--attempt-context",
            str(attempt_context),
            "--json",
        )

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
        first_pass: bool = False,
    ) -> str:
        facts = self._report_facts(
            report,
            cards=("IMPL-8",),
            outcome=outcome,
            guide=self.effect_guide,
            delivery_round=delivery_round,
            wave_status="wave 1: 0 (marker present, log 13B)",
            overrides={
                "Invocation mode": "effect replan first pass"
                if first_pass
                else "same-guide selective repair",
                "Verification feedback": f"`{feedback}`",
                "Previous verification-chain head": "`none`"
                if first_pass
                else f"`{feedback}`",
                "Newest prior implementation evidence": f"`{prior_impl}`",
            },
        )
        draft = self._render_implementation_draft(
            report, facts, guide=self.effect_guide
        )
        draft_path = self.directory / f"{path}-implementation-draft.md"
        draft_path.write_text(draft, encoding="utf-8")
        kit = self.report_route(
            path,
            (run_id,),
            draft=draft_path,
            guide=self.effect_guide,
        )
        native = self._report_native(kit["roles"]["signer"]["route"], "signer", path)
        decisions = self.directory / f"{path}-signer-decisions.json"
        decisions.write_text(
            json.dumps(
                {
                    "signer_run_id": self.signer_run_id(path),
                    "report_sha256": implementation_authorship.content_digest(draft),
                    "card_outcomes": {f"{self.effect_guide}#IMPL-8": outcome},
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
            guide=self.effect_guide,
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
        subset: tuple[str, ...] = (),
    ) -> dict[str, Any]:
        accounting = self.directory / f"{path}-effect-accounting.json"
        accounting.write_text(json.dumps(self.effect_accounting), encoding="utf-8")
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
            self.effect_guide,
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
            "--outcome",
            self.effect_source_outcome,
            *(argument for ref in subset for argument in ("--target-subset", ref)),
        ]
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
        (
            initial_impl,
            initial_verification,
            initial_collections,
            initial_observation,
            initial_resume,
        ) = self.first_chain_round(path)
        self.assertEqual("verify clean", initial_resume["phase"])
        launched_outcome = self.launch_outcome(
            path,
            initial_verification,
            collections=(
                *initial_collections,
                self.records / f"verify-{path}" / "collect-final.json",
            ),
            include_ledger=False,
            guide=self.guide,
        )
        self.assertEqual(
            ("ok", "launch-outcome"),
            (launched_outcome["status"], launched_outcome["command"]),
        )
        self.effect_guide = base.rooted(
            self.artifact_root, "docs/impl-guides/effect-impl-guide-20261204-1200.md"
        )
        self.effect_source_outcome = self._emit_effect_source_outcome(
            path, initial_verification
        )
        self.effect_source_feedback = base.alias(
            self.artifact_root, self.effect_source_outcome
        )
        self._write_effect_guide()
        self._write_effect_accounting(initial_verification)
        self.effect_accounting_file = self.directory / f"{path}-effect-accounting.json"
        self.effect_accounting_file.write_text(
            json.dumps(self.effect_accounting), encoding="utf-8"
        )
        fixture = SimpleNamespace(
            root=self.root,
            outcome=self.effect_source_outcome,
            effect_guide=self.effect_guide,
            verification=initial_verification,
            impl=initial_impl,
            effect=f"{self.effect_source_outcome}#EFF-01",
            effect_verification=base.rooted(
                self.artifact_root,
                "docs/impl-guides/effect-verify-report-20261204-1240.md",
            ),
            all_outcomes=[self.effect_source_outcome],
            accounting=self.effect_accounting,
        )
        self.effect_fixture = fixture

        first_context = self._effect_preflight(path, fixture.verification)
        first_run = f"{path}-effect-first-pass"
        self._prepare_effect_attempt(
            path,
            first_run,
            feedback=self.effect_source_feedback,
            verification=fixture.verification,
            attempt_context=first_context,
            kind="planned",
            cycle=0,
        )
        first_launch = json.loads(
            (self.records / first_run / "launch-input.json").read_text(encoding="utf-8")
        )
        self.assertEqual(None, first_launch["attempt_context"])
        self.writer_commits(first_run, suffix="-effect-first-pass")
        first_closed = self.close_round(path, first_run, 1, final=True)
        self.assertEqual("ok", first_closed["status"])

        first_impl = base.rooted(
            self.artifact_root, "docs/impl-guides/effect-impl-report-20261204-1210.md"
        )
        first_impl = self._publish_implementation(
            f"{path}-effect-first-pass",
            first_run,
            first_impl,
            outcome="implemented",
            delivery_round="2 of 3",
            feedback=self.effect_source_feedback,
            prior_impl=fixture.impl,
            first_pass=True,
        )
        first_verify = base.rooted(
            self.artifact_root,
            "docs/impl-guides/effect-verify-report-20261204-1220.md",
        )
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
            previous_verification=None,
        )
        self.assertEqual(
            True,
            f"| `{fixture.effect_guide}#IMPL-8` | partial |"
            in (self.root / first_verify).read_text(encoding="utf-8"),
        )
        self._refuse_close_attempt_context(path, first_run, first_context)
        first_observation = self._observe_effect(
            path,
            2,
            2,
            initial_observation["snapshot"],
            message="**ELI5:** the EFF first pass leaves IMPL-8 dirty",
            subset=(f"{self.effect_source_outcome}#EFF-01",),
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
        self._prepare_effect_attempt(
            path,
            repair_run,
            feedback=first_verify,
            verification=first_verify,
            attempt_context=repair_context,
            kind="repair",
            cycle=1,
        )
        repair_launch = json.loads(
            (self.records / repair_run / "launch-input.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(str(repair_context), repair_launch["attempt_context"])
        self.writer_commits(repair_run, suffix="-effect-repair")
        repair_closed = self.close_round(path, repair_run, 1, final=True)
        self.assertEqual("ok", repair_closed["status"])

        repair_impl = base.rooted(
            self.artifact_root, "docs/impl-guides/effect-impl-report-20261204-1230.md"
        )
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
        repair_verify = base.rooted(
            self.artifact_root,
            "docs/impl-guides/effect-verify-report-20261204-1240.md",
        )
        repair_verify = self._verification_report(
            repair_impl,
            card_outcomes={"IMPL-8": "verified"},
            path=repair_verify,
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
            3,
            3,
            first_observation["snapshot"],
            message="**ELI5:** the EFF repair verifies IMPL-8 clean",
        )
        self.assertEqual(False, bool(repair_observation.get("refs")))
        launch = self.launch_outcome(
            path,
            repair_verify,
            collections=(
                self.records / repair_run / "collect.json",
                self.records / f"verify-{path}-effect-repair" / "collect-final.json",
            ),
            include_ledger=False,
            guide=fixture.effect_guide,
            suffix="-effect",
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
            iteration=4,
            delivery_round=3,
            guide=fixture.effect_guide,
            accounting=self.effect_accounting_file,
        )
        self.assertEqual(True, "snapshot" in outcome_observation)
        complete = self.resume_outcomes(
            path,
            repair_verify,
            tuple(fixture.all_outcomes) + (effect_outcome,),
            guide=fixture.effect_guide,
            accounting=self.effect_accounting_file,
        )
        self.assertEqual(True, complete["cycle_complete"])
        self.terminal_cell(
            path,
            repair_verify,
            tuple(fixture.all_outcomes) + (effect_outcome,),
            (
                self.records / repair_run / "collect.json",
                self.records / f"verify-{path}-effect-repair" / "collect-final.json",
            ),
            guide=fixture.effect_guide,
            accounting=complete.get("outcome_accounting"),
        )
        records = base._step_records(self.class_step_log) + base._step_records(
            self.test_step_log
        )
        self.assertEqual(list(EFFECT_STEPS), chain.logged_chain_steps(records))
        self.assertEqual(
            hashlib.sha256(repair_context.read_bytes()).hexdigest(),
            hashlib.sha256(
                Path(repair_launch["attempt_context"]).read_bytes()
            ).hexdigest(),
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
