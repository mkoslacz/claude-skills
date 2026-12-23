"""The consumer's global-gate floor shape, legacy layout, through terminal.

`docs/audits/pragmatic-review-report-v165.md#CR-01` and `#CR-02`: a round-1
verification stops at `GLOBAL_GATE` over dirty cards with one IV below the
package floor; a committed no-kept act; an O(1) that omits that IV, the variant
naming it refused with its route; `resume`; a repair round; the next
observation, whose row naming a departed target is refused with its list (B5);
the closing outcome and `terminal`. The new-layout cell is
`tests.test_global_gate_floor_chain_e2e_2`.
"""

from __future__ import annotations

import hashlib
import json
import shlex
import subprocess
from pathlib import Path
from typing import Any

from tests import test_admission_parity_e2e as cells
from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tools import global_gate_resumption, round_close
from tools.refusal_route import next_step

CR_01 = identity("docs/audits/pragmatic-review-report-v165.md#CR-01")
CR_02 = identity("docs/audits/pragmatic-review-report-v165.md#CR-02")
CR_02_V166 = identity("docs/audits/pragmatic-review-report-v166.md#CR-02")
CARD_IDS = ("IMPL-1", "IMPL-2")
FAILED = "full regression, quality gates"
ADMITS = "the replay admits this --target-subset list"


def observe_route(iteration: int, refs: tuple[str, ...], act: str | None) -> str:
    """The `Next:` tail naming the exact `--target-subset` list the replay admits."""
    command = round_close.NEXT_OBSERVE.replace("<n>", str(iteration))
    command += "" if act is None else f" --global-gate-resumption {act}"
    return next_step(
        command + "".join(f" --target-subset {ref}" for ref in sorted(refs))
    )


class GlobalGateFloorChainCell(cells.AdmissionParityFixture):
    """One blocked round with a below-floor IV, its act, a repair and its close."""

    act: str | None = None

    def _report_facts(self, report: str, **kwargs: Any) -> dict[str, Any]:
        facts = super()._report_facts(report, **kwargs)
        if self.act is not None:
            facts["global_gate_resumption"] = self.act
        return facts

    def write_act(self, path: str, verification: str, implementation: str) -> str:
        """Commit the operator's no-kept `global-gate-resumption-v1` act."""

        def bound(label: str, artifact: str) -> str:
            commit = base.git(self.root, "log", "-1", "--format=%H", "--", artifact)
            digest = hashlib.sha256((self.root / artifact).read_bytes()).hexdigest()
            return (
                f"**{label}:** `{artifact}`\n**{label} commit:** {commit}\n"
                f"**{label} SHA256:** {digest}\n"
            )

        act = base.rooted(
            self.artifact_root, f"docs/audits/operator-decisions-{path}-resume.md"
        )
        base._write(
            self.root / act,
            "# Global-gate resumption\n\n## RESUME-01\n\n**Status:** approved\n"
            f"**Kind:** {global_gate_resumption.KIND}\n**Guide:** `{self.guide}`\n"
            + bound("Blocked verification", verification)
            + bound("Latest implementation", implementation)
            + f"**Failed global checks:** `{FAILED}`\n"
            "**Operator message:** msg_0123-abcd — 2026-12-04T12:00:00Z — continue\n"
            f"**Scope:** {global_gate_resumption.SCOPE}\n**Round bound:** 2\n",
        )
        base.git(self.root, "add", "--", act)
        base.git(
            self.root,
            "commit",
            "--quiet",
            "--message",
            "docs: approve global-gate resumption [IMPL-17]",
        )
        return f"{act}#RESUME-01"

    def observe_one(
        self, *targets: str, act: str | None, iteration: int = 1, previous: str = ""
    ) -> list[str]:
        """The `observe` argv of one verify-phase observation."""
        return [
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--iter",
            str(iteration),
            "--delivery-round",
            str(iteration),
            "--phase",
            "verify",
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
            previous or str(self.initial_snapshot_path),
            *(("--global-gate-resumption", act) if act else ()),
            *(argument for ref in targets for argument in ("--target-subset", ref)),
        ]

    def refused_observation(self, argv: list[str]) -> str:
        """Run one observation the replay refuses; the ledger keeps its bytes."""
        before = (self.root / self.ledger).read_bytes()
        refused = self.tool("round_close.py", *argv)
        self.assertEqual(1, refused.returncode, refused.stdout)
        self.assertEqual(before, (self.root / self.ledger).read_bytes())
        return self.reason(refused, "round close blocked: ")

    def refused_handover(self, argv: list[str]) -> str:
        """Run one command the replay refuses with a rendered handover; keep the ledger."""
        before = (self.root / self.ledger).read_bytes()
        refused = self.tool("round_close.py", *argv)
        self.assertEqual(1, refused.returncode, refused.stdout)
        self.assertEqual(before, (self.root / self.ledger).read_bytes())
        self.assertTrue(refused.stderr.startswith("round close blocked: "))
        return refused.stderr.strip()

    def plain_resume(self, argv: list[str]) -> tuple[str, str]:
        """The next action and the notes of a resume that names no act; it admits no
        attempt and preserves the ledger."""
        before = (self.root / self.ledger).read_bytes()
        done = self.tool("round_close.py", *argv)
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual(before, (self.root / self.ledger).read_bytes())
        state = json.loads(done.stdout)
        self.assertEqual(
            (False, None, None),
            (
                state["cycle_complete"],
                state["next_attempt"],
                state["repair_invocation"],
            ),
        )
        return state["next_action"], done.stderr.strip()

    def blocked_findings(self, verification: str) -> dict[str, Any]:
        """FAIL global checks, and `IV-01` below the floor naming dirty `IMPL-1`."""
        head = base.git(self.root, "rev-parse", "HEAD")
        return {
            "Global checks": {
                "columns": ["Check", "Outcome", "Evidence"],
                "rows": [
                    [
                        "full regression",
                        "FAIL",
                        f"`python3 -c 'raise SystemExit(1)'` exit 1; tests 0/1; `{head}`",
                    ],
                    [
                        "quality gates",
                        "FAIL",
                        f"`python3 -c 'raise SystemExit(1)'` exit 1; stages 0/1; `{head}`",
                    ],
                    [
                        "holistic audit",
                        "PASS",
                        "See `## Holistic audit`; completed independent fixture audit",
                    ],
                ],
            },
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
                        "Regression",
                        "💡 low",
                        "IMPL-1",
                        "`src/a.py`",
                        "A cosmetic message reads oddly. First found by: review —"
                        " verifier. Class: singular — one named line; Reach:"
                        " pipeline; trigger: fixture reading; evidence: fixture",
                        "Reword the message; no acceptance reading changes.",
                    ]
                ],
            },
            "Expected effects": {
                "columns": ["Finding", "Observable", "Read how", "Value at emission"],
                "rows": [
                    [
                        f"{verification}#IV-01",
                        "fixture message",
                        '`python3 -c "print(1)"`',
                        "reads oddly",
                    ]
                ],
            },
        }

    def repair_round(
        self, path: str, implementation: str, verification: str
    ) -> tuple[str, str, tuple[Path, ...]]:
        """Round 2 under the act: every unverified card, both waves, verified."""
        preflight = self.oracle(
            self.guide,
            verification,
            ",".join(CARD_IDS),
            "--global-gate-resumption",
            str(self.act),
        )
        self.assertEqual(0, preflight.returncode, preflight.stderr)
        context = self.directory / f"{path}-repair-context.json"
        context.write_text(preflight.stdout, encoding="utf-8")
        run_ids = (f"{path}-repair-wave-1", f"{path}-repair-wave-2")
        for wave, (card, run_id) in enumerate(zip(CARD_IDS, run_ids, strict=True), 1):
            self.prepare(
                path,
                run_id,
                wave=wave,
                cards=card,
                verification=verification,
                attempt_context=context,
            )
            self.writer_commits(run_id, suffix="-repair")
            closed = self.close_round(path, run_id, wave, final=wave == 2)
            self.assertEqual("ok", closed["status"])
        self.retain_final_writer_captures(run_ids[-1])
        collections = tuple(
            self.records / run_id / "collect.json" for run_id in run_ids
        )
        repair = self.stub_implementation_report(
            path,
            run_ids,
            cards=CARD_IDS,
            wave_status=(
                "wave 1: blocked — the fixture closes this wave before final "
                "integration; wave 2: 0 (marker present, log 13B)"
            ),
            report=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-impl-report-20261204-1300.md",
            ),
            delivery_round="2 of 2",
            summary={
                "Invocation mode": "same-guide selective repair",
                "Verification feedback": f"`{verification}`",
                "Previous verification-chain head": f"`{verification}`",
                "Newest prior implementation evidence": f"`{implementation}`",
            },
        )
        launched = self.launch_verify(
            path,
            repair,
            collections=collections,
            cards=CARD_IDS,
            wave=2,
            suffix="-repair",
            verification=verification,
            attempt_context=context,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (launched["status"], launched["command"])
        )
        repaired = self._verification_report(
            repair,
            card_outcomes=dict.fromkeys(CARD_IDS, "verified"),
            path=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-verify-report-20261204-1310.md",
            ),
            log_path=path,
            delivery_round="2 of 2",
            previous_verification=verification,
            findings={
                "Global-gate resumption": f"**Global-gate resumption:** `{self.act}`"
            },
        )
        return repair, repaired, collections

    def exercise_floor(self, path: str) -> None:
        verification = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        implementation, verification, _first, _observed, _resumed = (
            self.first_chain_round(
                path,
                card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
                findings=self.blocked_findings(verification),
                observe=False,
            )
        )
        resume_args = [
            "resume",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--verification",
            verification,
            "--ledger",
            str(self.root / self.ledger),
        ]
        source = base.alias(self.artifact_root, self.source)
        op_01, iv = (
            f"{source}#OP-01",
            base.alias(self.artifact_root, f"{verification}#IV-01"),
        )
        # Before the act no O(1) can be written: plain resume asks for it, and the
        # act-less observation refuses and names the operator act route.
        action, notes = self.plain_resume(resume_args)
        self.assertEqual(("write O(1)", ""), (action.partition(":")[0], notes))
        before_act = self.refused_handover(self.observe_one(op_01, act=None))
        self.assertTrue(
            before_act.endswith(
                next_step(
                    round_close.NEXT_GLOBAL_GATE_ACT.format(
                        report=verification,
                        command=round_close.NEXT_OBSERVE.replace("<n>", "1"),
                    )
                )
            ),
            before_act,
        )
        self.assertEqual(1, before_act.count("Next:"))
        self.act = self.write_act(path, verification, implementation)

        # Negative control: naming the below-floor IV promotes nothing; refused.
        self.assertEqual(
            "observe: a target subset cannot name an IV held below the package "
            f"severity floor (medium): {identity(iv)}; {ADMITS}; "
            + observe_route(1, (identity(op_01),), self.act),
            self.refused_observation(self.observe_one(op_01, iv, act=self.act)),
        )
        observed = self.step(
            path, "observe", "round_close.py", *self.observe_one(op_01, act=self.act)
        )
        self.commit_observation(observed)
        action, notes = self.plain_resume(resume_args)
        self.assertEqual(
            (
                "GLOBAL GATE",
                f"round close: {self.act}: a committed resumption act that acts only "
                "when --global-gate-resumption names it",
            ),
            (action.partition(":")[0], notes),
        )
        resume_command = shlex.join(
            [
                "python3",
                str(base.ROOT / "tools/round_close.py"),
                *resume_args,
                "--global-gate-resumption",
                self.act,
            ]
        )
        resumed_process = subprocess.run(
            shlex.split(resume_command),
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, resumed_process.returncode, resumed_process.stderr)
        resumed = json.loads(resumed_process.stdout)
        self.test_step_log.parent.mkdir(parents=True, exist_ok=True)
        with self.test_step_log.open("a", encoding="utf-8") as handle:
            handle.write(
                json.dumps(
                    {
                        "path": path,
                        "step": "resume",
                        "argv": shlex.split(resume_command),
                        "exit": resumed_process.returncode,
                        "outcome": "ok",
                        "role": None,
                    },
                    sort_keys=True,
                )
                + "\n"
            )
        self.assertEqual(
            ("verify dirty", None, 2, [identity(iv)], [], []),
            (
                resumed["phase"],
                resumed["stop_reason"],
                resumed["next_attempt"],
                resumed["open_below_floor_ivs"],
                resumed["open_target_ivs"],
                resumed["verified"],
            ),
        )

        _repair, repaired, collections = self.repair_round(
            path, implementation, verification
        )
        # B5: a row still naming the departed OP-01 is refused with its list.
        b5 = self.refused_observation(
            self.observe_one(
                op_01, act=None, iteration=2, previous=observed["snapshot"]
            )
        )
        self.assertEqual(
            "resume: O(2) target or deltas contradict the recorded set; outside the "
            f"set: {[identity(op_01)]}; left but still held: []; {ADMITS}; "
            + observe_route(2, (), None),
            b5,
        )
        second = chain.LayoutNewChainTests.observe_round(
            self, path, self.guide, 2, observed["snapshot"], delivery_round=2
        )
        resumed_repair = self.resume(path, repaired)
        self.assertEqual(
            ("verify clean", [], [], [identity(iv)], 2),
            (
                resumed_repair["phase"],
                resumed_repair["dirty"],
                resumed_repair["open_target_ivs"],
                resumed_repair["open_below_floor_ivs"],
                resumed_repair["spent_rounds"],
            ),
        )
        launched = self.launch_outcome(
            path,
            repaired,
            collections=(
                *collections,
                self.records / f"verify-{path}-repair" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (launched["status"], launched["command"])
        )
        completed = self.finish_closing_outcome(
            path, repaired, collections, second, iteration=3, delivery_round=2
        )
        self.assertIs(completed.get("cycle_complete"), True)
        self.assertEqual([identity(iv)], completed["open_below_floor_ivs"])
        records = base._step_records(self.class_step_log) + base._step_records(
            self.test_step_log
        )
        self.assertEqual(
            list(chain.THROUGH_TERMINAL), chain.logged_chain_steps(records)
        )

    def cell(self, layout: str) -> chain.ChainCell:
        found = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape) == (layout, "global-gate-floor")
        )
        self.assertEqual((CR_01, CR_02_V166, CR_02), found.provenance)
        return found


class LegacyGlobalGateFloorChainTests(GlobalGateFloorChainCell):
    def test_global_gate_floor(self) -> None:
        self.assertEqual("terminal", self.cell("legacy").steps[-1])
        self.exercise_floor("legacy_global_gate_floor_chain")


if __name__ == "__main__":
    import unittest

    unittest.main()
