"""Optional real-history replay, with a synthetic continuation only in a disposable clone.

No product command runs. Future budget, launch and verification records are test
inputs, never operator authorization or evidence of Asystent product correctness.
The portable parser tests use the retained full reports beside this module.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from functools import lru_cache
from pathlib import Path
from tests.claude_model_fixture import evidence as model_evidence

from tests import test_protected_runtime_record as protected_fixtures
from tools import (
    context_packet,
    inner_redispatch,
    round_close,
    round_evidence,
    wave_driver,
)
from tools.protected_runtime_record import produce_record
from tools.reader_adjudications import PRESERVED, read_reader_adjudications
from tools.reader_dependencies import report_dependencies
from tools.report_preflight import _guard, draft_errors, protected_envelope_value

TOOLKIT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = Path(
    os.environ.get("ASYSTENT_REPRO_ROOT", str(TOOLKIT.parents[1] / "asystent-2"))
)
PREFIX = "docs/plumbrule/impl-guides/"
GUIDE = PREFIX + "i1-alpha-recovery-impl-guide-20260920-1531.md"
HEAD_REPORT = GUIDE.replace(".md", "-verify-report-20260921-2258.md")
LEDGER = PREFIX + "review-cycle-delivery-20260920-1531-ledger-20260921-2307.md"
REPRO_HEAD = "94f2f57c4672c1bac116b455716d5395ccd449af"
LIVE_LEDGER = (
    "docs/cycle-state/review-cycle-delivery-20260920-1531-ledger-20260920-1531.md"
)


def synthetic_writer_call(
    root: Path,
    guide_text: str,
    feedback: str,
    records: Path,
    measurement_repairs: str | None = None,
) -> dict:
    """Generate real admission inputs without launching a product worker."""

    agent = wave_driver.read_wave_agents(guide_text, 1, ["IMPL-108"])[0]
    execution_budget = {
        "record": LIVE_LEDGER,
        "feedback": feedback,
        "kind": "planned",
        "cycle": 0,
        "dispatch": "synthetic-split-writer",
    }
    # As prepare does: the reservation is a commit, and the writer starts at it.
    base = inner_redispatch.admit(
        root=root,
        guide=root / GUIDE,
        wave=1,
        agents=[agent.plan.name],
        request=execution_budget,
    )["commit"]
    # prepare's native shape: <run>/briefs/<brief> and <run>/worktrees/<workstream>.
    brief = records / "briefs" / "SYNTHETIC-writer-brief.txt"
    brief.parent.mkdir()
    worktree = (
        brief.resolve().parent.parent / "worktrees" / wave_driver._worktree_name(agent)
    )
    brief.write_text(
        wave_driver.render_brief(
            guide_path=(root / GUIDE).resolve(),
            guide=guide_text,
            wave=1,
            base=base,
            agent=agent,
            prefix=context_packet.full_worker_prefix(TOOLKIT).decode(),
            brief=brief,
            workspace_path=worktree,
            verification=root / feedback,
            measurement_repairs=measurement_repairs,
        )
    )
    return {
        "agent": "Agent 1",
        "runtime": "claude",
        "model_evidence": model_evidence(),
        "record": "synthetic-only.jsonl",
        "worktree": str(worktree),
        "arguments": {
            "model": "claude-sonnet-5-5",
            "effort": "high",
            "cwd": str(worktree),
            "prompt": wave_driver.brief_instruction(
                str(brief.resolve()), hashlib.sha256(brief.read_bytes()).hexdigest()
            ),
        },
        "writer_dispatch": wave_driver.writer_dispatch(agent, brief, base),
        "execution_budget": execution_budget,
    }


@unittest.skipUnless(
    (SOURCE_ROOT / ".git").exists(),
    "set ASYSTENT_REPRO_ROOT for read-only real-history replay",
)
class AsystentRound14FlowTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> str:
        return subprocess.run(
            ["git", "-c", f"core.hooksPath={os.devnull}", "-C", str(root), *args],
            check=True,
            text=True,
            capture_output=True,
        ).stdout.strip()

    def commit(self, root: Path) -> None:
        self.git(root, "add", "docs")
        self.git(
            root,
            "commit",
            "-qm",
            "SYNTHETIC TEST ONLY: no operator authorization or product claim",
        )

    def public_resume(self, root: Path, report: str, ledger: str) -> dict:
        result = subprocess.run(
            [
                sys.executable,
                str(TOOLKIT / "tools/round_close.py"),
                "resume",
                "--root",
                str(root),
                "--guide",
                GUIDE,
                "--verification",
                report,
                "--ledger",
                str(root / ledger),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_actual_chain_and_verified_reader_dependency_reach_second_public_resume(
        self,
    ) -> None:
        source_head = self.git(SOURCE_ROOT, "rev-parse", "HEAD")
        source_status = self.git(
            SOURCE_ROOT, "status", "--porcelain=v1", "--untracked-files=all"
        )
        with tempfile.TemporaryDirectory(prefix="plumbrule-round14-flow-") as temporary:
            root = Path(temporary).resolve() / "fixture"
            subprocess.run(
                [
                    "git",
                    "-c",
                    f"core.hooksPath={os.devnull}",
                    "clone",
                    "--shared",
                    "--quiet",
                    str(SOURCE_ROOT),
                    str(root),
                ],
                check=True,
            )
            self.git(root, "config", "user.name", "synthetic fixture")
            self.git(root, "config", "user.email", "fixture@example.invalid")
            self.git(root, "config", "core.hooksPath", os.devnull)
            self.git(root, "checkout", "--quiet", "--detach", REPRO_HEAD)
            historical = {
                path.relative_to(root).as_posix(): hashlib.sha256(
                    path.read_bytes()
                ).hexdigest()
                for path in (root / PREFIX).glob("*report*.md")
            }
            actual = self.public_resume(root, HEAD_REPORT, LEDGER)
            self.assertEqual(
                (actual["spent_rounds"], actual["round_bound"], actual["next_attempt"]),
                (14, 14, None),
            )
            self.assertEqual(len(actual["verified"]), 2)
            self.assertEqual(len(actual["dirty"]), 4)
            self.assertEqual(len(actual["open_target_ivs"]), 17)
            self.assertEqual(len(actual["historical_iv_copies"]), 17)
            machine, _ = round_close.resume_machine(
                root=root, guide=GUIDE, verification=HEAD_REPORT, ledger=root / LEDGER
            )
            contract = round_close._phase_contract()
            self.assertIsNotNone(
                machine.begin_implementation_attempt(
                    guide=round_close.canonical_ref(GUIDE),
                    attempted_cards=frozenset(actual["dirty"]),
                )
            )

            # This only changes the disposable test package, never an old report.
            for relative in (
                GUIDE.replace(".md", "-goal.md"),
                PREFIX + "review-cycle-delivery-20260920-1531.md",
            ):
                path = root / relative
                original = path.read_text()
                path.write_text(
                    original.replace("**Round bound:** 14", "**Round bound:** 15")
                )
            self.commit(root)
            guard = _guard()
            report_text = (root / HEAD_REPORT).read_text()
            guide = guard.parse_artifact(root, root / GUIDE)

            @lru_cache
            def load(path: str):
                return guard.parse_artifact(root, round_close.artifact_file(root, path))

            bindings = read_reader_adjudications(
                report_text, artifact_path=HEAD_REPORT, loader=load, allow_legacy=True
            )
            dependencies = report_dependencies(report_text, HEAD_REPORT, guide)
            supplement = PREFIX + "synthetic-reader-repair-20260922-0001.md"
            reader_rows = [
                bindings[name]
                for name in (
                    "IV-15",
                    "IV-16",
                    "IV-07",
                    "IV-08",
                    "IV-09",
                    "IV-10",
                    "IV-11",
                    "IV-12",
                )
            ]
            iv15 = reader_rows[0]["adjudication"]
            dependency = dependencies[iv15]
            body = "# SYNTHETIC TEST ONLY — no real next attempt authorized\n\n## Repair measurement corrections\n\n| Source | Card | Adjudication | Reader scope | Preserved acceptance |\n|---|---|---|---|---|\n"
            body += "\n".join(
                f"| `{row['source']}` | `{row['card']}` | `{row['adjudication']}` | {row['reader_scope']} | {PRESERVED} |"
                for row in reader_rows
            )
            body += "\n\n## Repair measurement dependencies\n\n| Adjudication | Required by | Source | Evidence |\n|---|---|---|---|\n"
            body += f"| `{iv15}` | `{dependency['dependency_card']}` | `{dependency['dependency_source']}` | {dependency['dependency_evidence']} |\n"
            (root / supplement).write_text(body)
            self.commit(root)
            repairs = round_evidence.repair_measurement_corrections(
                root, GUIDE, HEAD_REPORT, supplement
            )
            preflight = round_evidence.repair_preflight(
                root, GUIDE, HEAD_REPORT, root / LEDGER, supplement, actual["dirty"]
            )
            self.assertTrue(preflight["launch_admitted"])
            projected = round_evidence.effective_repair_guide(
                (root / GUIDE).read_text(), repairs
            )
            ownership = round_evidence.plan_ownership(projected, 1)
            original_ownership = round_evidence.plan_ownership(
                (root / GUIDE).read_text(), 1
            )
            self.assertEqual(
                {path for paths in ownership.values() for path in paths}
                - {path for paths in original_ownership.values() for path in paths},
                {"acceptance/probes/op_05_record_revision.py"},
            )
            self.assertEqual(preflight["attempted_cards"], actual["dirty"])

            # Whole-attempt prerequisites never become this wave's writer scope.
            # This is synthetic admission inside this clone, not Asystent consent.
            context_path = Path(temporary) / "attempt.json"
            context_path.write_text(json.dumps(preflight))
            with self.assertRaisesRegex(round_evidence.RoundEvidenceError, "IV-16"):
                round_evidence.repair_feasibility(
                    root, GUIDE, HEAD_REPORT, supplement, ["IMPL-108"]
                )
            declaration = round_evidence.declare(
                root / GUIDE,
                1,
                [synthetic_writer_call(root, projected, HEAD_REPORT, Path(temporary))],
                Path(temporary) / "declaration.json",
                ["IMPL-108"],
                verification=HEAD_REPORT,
                measurement_repairs=supplement,
                attempt_context=context_path,
            )
            self.assertEqual(
                [row["agent"] for row in declaration["agents"]], ["Agent 1"]
            )
            for invalid in (None, [], ["IMPL-108", "IMPL-108"], ["IMPL-999"]):
                with (
                    self.subTest(cards=invalid),
                    self.assertRaises(round_evidence.RoundEvidenceError),
                ):
                    round_evidence.repair_dispatch_context(
                        root, GUIDE, HEAD_REPORT, supplement, invalid, context_path
                    )
            tampered = dict(preflight, attempted_cards=[f"{GUIDE}#IMPL-108"])
            context_path.write_text(json.dumps(tampered))
            with self.assertRaises(round_evidence.RoundEvidenceError):
                round_evidence.repair_dispatch_context(
                    root, GUIDE, HEAD_REPORT, supplement, ["IMPL-108"], context_path
                )
            context_path.write_text(json.dumps(preflight))

            machine, resumed = round_close.resume_machine(
                root=root, guide=GUIDE, verification=HEAD_REPORT, ledger=root / LEDGER
            )
            corrections = tuple(
                contract.RepairMeasurementCorrection(**row) for row in repairs
            )
            self.assertIsNone(
                machine.begin_implementation_attempt(
                    guide=round_close.canonical_ref(GUIDE),
                    attempted_cards=frozenset(resumed["dirty"]),
                    measurement_corrections=corrections,
                )
            )
            impl = GUIDE.replace(".md", "-impl-report-20260922-0002.md")
            verify = GUIDE.replace(".md", "-verify-report-20260922-0003.md")
            package = round_close._resume_package_tuple((root / GUIDE).read_text())
            metadata = "\n".join(
                f"- **{key}:** `{value}`" for key, value in package.items()
            )
            source = "docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md"
            selected = frozenset(resumed["dirty"])
            cards = frozenset(card.key for card in guide.cards)
            outcomes = {
                card: "partial" if card in selected else "not checked" for card in cards
            }
            impl_text = f"# SYNTHETIC TEST ONLY implementation evidence\n\n**Source:** `{GUIDE}`, `{HEAD_REPORT}`\n\n## Summary\n- **Source guide:** `{GUIDE}`\n- **Previous verification-chain head:** `{HEAD_REPORT}`\n- **Source reports:** `{source}`\n- **Measurement repair supplement:** `{supplement}`\n{metadata}\n\n## Card results\n\n| Card | Status | Evidence |\n|---|---|---|\n"
            impl_text += "\n".join(
                f"| `{card}` | implemented | Synthetic protocol fixture; no product operation or success claim. |"
                for card in sorted(selected)
            )
            impl_text += self.handoff(
                f"{GUIDE}`, `{HEAD_REPORT}", selected, "implemented"
            )
            (root / impl).write_text(impl_text)
            self.commit(root)
            commit = self.git(root, "rev-parse", "HEAD")
            fixture = protected_fixtures.ProtectedRuntimeRecordTests()
            fixture.HEAD = commit
            native = fixture.native_file("claude", Path(temporary))
            admission = produce_record("claude", native, fixture.state("run-1"))
            envelope = protected_envelope_value(json.loads(admission), root=root)
            verification = f"# SYNTHETIC TEST ONLY independent verification\n\nNo product checks were run. All evidence below models protocol transitions only.\n\n**Delivery round:** 15 of 15\n**Source:** `{GUIDE}`, `{impl}`, `{HEAD_REPORT}`\n\n## Verification moment\n- **Protected admission:** {envelope}\n- **Commit:** `{commit}`\n- **Impl guide:** `{GUIDE}`\n- **Implementation report:** `{impl}`\n- **Previous verification-chain head:** `{HEAD_REPORT}`\n- **Source reports:** `{source}`\n{metadata}\n\n## Protected independent admission\n\n```json\n{admission}```\n\n## Global checks\n\n| Check | Outcome | Evidence |\n|---|---|---|\n| full regression | PASS | Synthetic fixture: tests 1/1, exit 0 at `{commit}` |\n| quality gates | PASS | Synthetic fixture: stages 1/1, exit 0 at `{commit}` |\n| holistic audit | PASS | Synthetic fixture: ## Holistic audit |\n\n## Holistic audit\nSynthetic fixture: all original product gaps and card statuses retained.\n\n## Card verification\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            verification += "\n".join(
                f"| `{card}` | {outcomes[card]} | Synthetic fixture; no claimed product closure. |"
                for card in sorted(cards)
            )
            verification += (
                "\n\n## Carried target IVs\n\n| Finding | Card |\n|---|---|\n"
            )
            verification += "\n".join(
                f"| `{iv}` | "
                + ", ".join(f"`{card}`" for card in sorted(owners))
                + " |"
                for iv, owners in sorted(machine.open_target_ivs.items())
            )
            verification += "\n\n## Repair measurement verification\n\n| Adjudication | Outcome | Evidence |\n|---|---|---|\n"
            verification += "\n".join(
                f"| `{row['adjudication']}` | checked | Synthetic assertion: preserved reader scope, at_target and remaining conjuncts; positive and negative controls modeled. |"
                for row in repairs
            )
            verification += "\n\n## Reader dependency verification\n\n| Adjudication | Reader source | Required by | Affected source | Outcome | Evidence |\n|---|---|---|---|---|---|\n"
            verification += f"| `{iv15}` | `{reader_rows[0]['source']}` | `{dependency['dependency_card']}` | `{dependency['dependency_source']}` | checked | Synthetic assertion: reader and affected OP-17 behavior checked without reopening IMPL-109. |\n"
            verification += self.handoff(
                f"{GUIDE}`, `{impl}`, `{HEAD_REPORT}",
                cards | frozenset(machine.open_target_ivs),
                "partial",
            )
            self.assertEqual(
                draft_errors(
                    verification, artifact_path=verify, role="verification", root=root
                ),
                [],
            )
            (root / verify).write_text(verification)
            self.commit(root)
            machine.accept_implementation(
                contract.ImplementationEvidence(
                    report=round_close.canonical_ref(impl),
                    guide=round_close.canonical_ref(GUIDE),
                    order=15,
                    attempted_cards=selected,
                    feedback_verification=round_close.canonical_ref(HEAD_REPORT),
                )
            )
            kwargs = {
                "report": round_close.canonical_ref(verify),
                "guide": round_close.canonical_ref(GUIDE),
                "implementation_report": round_close.canonical_ref(impl),
                "implementation_order": 15,
                "previous_verification_report": round_close.canonical_ref(HEAD_REPORT),
                "outcomes": outcomes,
                "target_open_ivs": dict(machine.open_target_ivs),
                "global_checks": contract.GlobalChecks(True, True, True),
                "measurement_corrections_checked": frozenset(
                    row["adjudication"] for row in repairs
                ),
            }
            with self.assertRaises(contract.EvidenceViolation):
                machine.accept_verification(contract.VerificationEvidence(**kwargs))
            self.assertIsNone(
                machine.accept_verification(
                    contract.VerificationEvidence(
                        **kwargs, measurement_dependencies_checked=frozenset({iv15})
                    )
                )
            )

            next_ledger = PREFIX + "synthetic-ledger-20260922-0004.md"
            ledger_text = (root / LEDGER).read_text()
            opened = sorted(
                ref for _state, ref, _reason in guard.open_findings(guard.analyze(root))
            )
            ledger_text += "\n\n## Synthetic fixture continuation\n\n"
            ledger_text += (
                "| 4 | 15 | verify-complete | `"
                + round_close.open_set_digest(opened)
                + "` · "
                + str(len(opened))
                + " | none | none | "
                + ", ".join(f"`{ref}`" for ref in opened)
                + f" | `{GUIDE}` | synthetic fixture only | **ELI5:** same card status | none | bound |\n"
            )
            (root / next_ledger).write_text(ledger_text)
            self.commit(root)
            final = self.public_resume(root, verify, next_ledger)
            with self.assertRaisesRegex(
                round_evidence.RoundEvidenceError, "attempt context"
            ):
                round_evidence.repair_dispatch_context(
                    root, GUIDE, verify, supplement, ["IMPL-108"], context_path
                )
            self.assertEqual(
                (final["spent_rounds"], final["round_bound"], final["next_attempt"]),
                (15, 15, None),
            )
            self.assertEqual(final["verified"], actual["verified"])
            self.assertEqual(final["dirty"], actual["dirty"])
            self.assertEqual(final["open_target_ivs"], actual["open_target_ivs"])
            self.assertEqual(
                final["open_set_cardinality"], actual["open_set_cardinality"]
            )
            carried_supplement = (
                PREFIX + "synthetic-carried-reader-repair-20260922-0005.md"
            )
            carried_body = body
            for row in repairs:
                carried_body = carried_body.replace(
                    row["adjudication"], row["finding_identity"]
                )
            (root / carried_supplement).write_text(carried_body)
            self.commit(root)
            carried_repairs = round_evidence.repair_measurement_corrections(
                root, GUIDE, verify, carried_supplement
            )
            with self.assertRaisesRegex(
                round_evidence.RoundEvidenceError, "unresolved reader prerequisite"
            ):
                round_evidence.repair_feasibility(
                    root, GUIDE, verify, None, ["IMPL-111"]
                )
            self.assertEqual(
                round_evidence.repair_feasibility(
                    root, GUIDE, verify, carried_supplement, ["IMPL-111"]
                ),
                carried_repairs,
            )
            self.assertEqual(
                {row["adjudication"] for row in carried_repairs},
                {row["adjudication"] for row in repairs},
            )
            self.assertEqual(
                {row["finding_identity"] for row in carried_repairs},
                {row["finding_identity"] for row in repairs},
            )
            self.assertEqual(
                {row["verification_head"] for row in carried_repairs},
                {round_close.canonical_ref(verify)},
            )
            newest_caveat = next(
                row for row in carried_repairs if row["adjudication"].endswith("#IV-10")
            )
            self.assertEqual(
                newest_caveat["adopted_reading"], bindings["IV-10"]["adopted_reading"]
            )
            self.assertTrue(
                newest_caveat["adjudication"].startswith(
                    round_close.canonical_ref(HEAD_REPORT)
                )
            )
            carried_dependency = next(
                row for row in carried_repairs if row["adjudication"] == iv15
            )
            self.assertEqual(
                carried_dependency["dependency_card"], dependency["dependency_card"]
            )
            for relative, digest in historical.items():
                self.assertEqual(
                    hashlib.sha256((root / relative).read_bytes()).hexdigest(), digest
                )
        self.assertEqual(self.git(SOURCE_ROOT, "rev-parse", "HEAD"), source_head)
        self.assertEqual(
            self.git(SOURCE_ROOT, "status", "--porcelain=v1", "--untracked-files=all"),
            source_status,
        )

    @staticmethod
    def handoff(guide: str, cards: frozenset[str], state: str) -> str:
        return (
            f"\n\n## Handoff\n- Source: `{guide}`\n- Scope: "
            + ", ".join(f"`{card}`" for card in sorted(cards))
            + f"\n- State: `{state}`\n- Evidence: synthetic fixture only\n- Next: no real product attempt authorized\n"
        )


if __name__ == "__main__":
    unittest.main()
