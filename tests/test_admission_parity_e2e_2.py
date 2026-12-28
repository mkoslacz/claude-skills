"""Admission parity cells, EFF replan shape.

`docs/audits/pragmatic-review-report-v154.md#CR-01`. A closing outcome emits
`EFF-01` and `EFF-02`. The oracle admits an EFF replan guide only when its
cards cover every queued EFF ref; a first dispatch read only that each card
source is an EFF of its Source, so a guide carding `EFF-01` alone was prepared
and reserved. The documented route, `repair-preflight`'s JSON as the attempt
context with the closing report as `--verification`, was refused. Each cell
reads both guides, rewinding the synthetic repository between them, because a
committed EFF guide is the only one its outcome may start. The fixture and the
points are `tests.test_admission_parity_e2e`'s, reached by attribute.
"""

from __future__ import annotations

import json

from tests import test_admission_parity_e2e as cells
from tests import test_delivery_flow_e2e as base
from tools.refusal_route import next_step


class EffectReplanCell(cells.AdmissionParityFixture):
    def exercise_effect_replan(self, path: str) -> None:
        _impl, head, _collections, observed, _resumed = self.first_chain_round(path)
        assert observed is not None
        outcome = self.publish_effect_outcome(path, head)
        alias = base.alias(self.artifact_root, outcome)
        refs = (f"{alias}#EFF-01", f"{alias}#EFF-02")
        accounting = self.effect_accounting(outcome, head, refs)
        replay = ("--outcome", outcome, "--outcome-accounting", str(accounting))
        entered = self.tool(
            "round_close.py",
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--iter",
            "2",
            "--delivery-round",
            "1",
            "--phase",
            "verify-complete",
            "--guide",
            self.guide,
            "--round-cost",
            "1",
            "--progress-render",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            observed["snapshot"],
            *replay,
            *(argument for ref in refs for argument in ("--target-subset", ref)),
        )
        self.assertEqual(0, entered.returncode, entered.stderr)
        self.commit_observation(json.loads(entered.stdout))
        before = base.git(self.root, "rev-parse", "HEAD")
        first_pass = {"feedback": outcome, "kind": "planned", "cycle": 0}
        context_route = "an EFF replan's first pass needs the phase oracle's admission"

        partial = self.effect_guide(outcome, refs[:1])
        oracle = self.oracle(partial, head, "IMPL-1", *replay)
        reply = json.loads(oracle.stdout)
        self.assertEqual(
            (
                1,
                "",
                False,
                f"resume: effect replan {partial}: effect replan target-card "
                f"sources must cover every queued EFF ref; {next_step()}",
            ),
            (
                oracle.returncode,
                oracle.stderr,
                reply["launch_admitted"],
                reply["reason"],
            ),
        )
        for run_id, extra in (
            ("effect-partial-1", ()),
            ("effect-partial-2", ("--verification", head)),
        ):
            refused = self.dispatch(run_id, partial, first_pass, *extra)
            self.assertEqual(
                (2, True),
                (refused.returncode, context_route in refused.stderr),
                refused.stderr,
            )
            self.assertFalse((self.records / run_id).exists())

        base.git(self.root, "reset", "--quiet", "--hard", before)
        full = self.effect_guide(outcome, refs)
        without_accounting = self.oracle(full, head, "IMPL-1", "--outcome", outcome)
        self.assertEqual(0, without_accounting.returncode, without_accounting.stderr)
        admitted = self.oracle(full, head, "IMPL-1", *replay)
        self.assertEqual(0, admitted.returncode, admitted.stderr)
        self.assertEqual(
            json.loads(without_accounting.stdout), json.loads(admitted.stdout)
        )
        context = self.directory / "effect-context.json"
        context.write_text(admitted.stdout, encoding="utf-8")
        refused = self.dispatch("effect-full-1", full, first_pass)
        self.assertEqual(
            (2, True), (refused.returncode, context_route in refused.stderr)
        )
        prepared = self.dispatch(
            "effect-full-2",
            full,
            first_pass,
            "--verification",
            head,
            "--attempt-context",
            str(context),
        )
        self.assertEqual(0, prepared.returncode, prepared.stderr)


class LegacyEffectReplanTests(EffectReplanCell):
    def test_an_effect_replan_dispatch_is_admitted_only_as_the_oracle_admits(
        self,
    ) -> None:
        self.exercise_effect_replan("legacy_effect_replan")


class NewEffectReplanTests(EffectReplanCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_an_effect_replan_dispatch_is_admitted_only_as_the_oracle_admits(
        self,
    ) -> None:
        self.exercise_effect_replan("new_effect_replan")
