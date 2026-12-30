"""Report-only repairs retain authorship before an independent verifier launches."""

import base64
import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests.test_round_close import decision_report
from tests.artifact_layout import identity
from tests.gate_scope import (
    PROSE_CONTRACT_SUBJECT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
)
from tools import report_preflight as subject
from tools import round_evidence as evidence
from tools import tier_honouring
from tools.refusal_route import next_step, untail

ADMISSION_REFUSAL = (
    "expected exactly one reader-visible '## Protected independent admission' "
    "section, found 0"
)


class SourceIdentityTests(unittest.TestCase):
    def test_aliases_preserve_order_and_reject_other_sources(self):
        guide = identity("docs/impl-guides/g.md")
        text = (
            "**Source:** `docs/plumbrule/impl-guides/g.md`, `none`\n\n"
            "## Summary\n"
            f"- **Source guide:** {guide}\n"
            "- **Previous verification-chain head:** none\n\n"
            f"## Handoff\n- Source: `{guide}`\n"
        )
        self.assertEqual([], subject.source_errors(text, "implementation"))
        self.assertIn(
            "Handoff Source differs",
            "; ".join(
                subject.source_errors(
                    text.replace(
                        f"- Source: `{guide}`",
                        f"- Source: `{identity('docs/impl-guides/other.md')}`",
                    ),
                    "implementation",
                )
            ),
        )


class AttemptBaseTests(unittest.TestCase):
    def test_attempt_base_is_the_guide_admission_commit_on_a_first_attempt(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(root),
                    "config",
                    "user.email",
                    "test@example.invalid",
                ],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(root), "config", "user.name", "fixture"],
                check=True,
            )
            guide = root / "docs/impl-guides/guide.md"
            guide.parent.mkdir(parents=True)
            guide.write_text("# Guide\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "--all"], check=True)
            subprocess.run(
                ["git", "-C", str(root), "commit", "-qm", "guide"], check=True
            )
            guide_commit = subprocess.run(
                ["git", "-C", str(root), "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            (root / "src").mkdir()
            (root / "src/product.py").write_text("value = 1\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "--all"], check=True)
            subprocess.run(
                ["git", "-C", str(root), "commit", "-qm", "product"], check=True
            )
            text = (
                "**Source:** `docs/impl-guides/guide.md`, `none`\n\n## Card results\n"
            )
            self.assertEqual(guide_commit, subject.attempt_base_commit(text, root))

    def test_attempt_base_reads_the_chain_head_through_the_owner(self) -> None:
        # OP-01: the Source's members after its guide are the attempt's feedback
        # (`attempt_identity.report_identity`); the head admitted the attempt.
        from tools import round_close

        read: list[str] = []

        def artifact_file(root: Path, ref: str) -> Path:
            read.append(ref)
            return root.resolve() / ref

        guide = "docs/impl-guides/guide.md"
        head = "docs/impl-guides/guide-verify-report-20261009-1201.md"
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(round_close, "artifact_file", side_effect=artifact_file),
            patch.object(round_close, "_adding_commit", return_value="c" * 40),
            patch.object(
                subject.attempt_identity,
                "report_identity",
                wraps=subject.attempt_identity.report_identity,
            ) as owner,
        ):
            root = Path(directory)
            bases = [
                subject.attempt_base_commit(
                    f"**Source:** `{guide}`, `{feedback}`\n", root
                )
                for feedback in ("none", head)
            ]
        self.assertEqual(
            (["c" * 40] * 2, [guide, head], 2), (bases, read, owner.call_count)
        )


class ChainHeadIdentityTests(unittest.TestCase):
    """`chain_head_errors` compares the stated and the chained feedback by the owner."""

    GUIDE = "docs/impl-guides/guide.md"
    HEAD = "docs/impl-guides/guide-verify-report-20261009-1201.md"
    REPORT = "docs/impl-guides/guide-impl-report-20261009-1300.md"

    def errors(self, stated: str, expected: str | None) -> list[str]:
        from tools import round_close

        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(round_close, "attempt_lineage", return_value=[]),
            patch.object(round_close, "chain_feeding_head", return_value=expected),
            patch.object(round_close, "committed_successor", return_value=None),
            patch.object(
                subject.attempt_identity,
                "compare",
                wraps=subject.attempt_identity.compare,
            ) as owner,
        ):
            errors = subject.chain_head_errors(
                f"**Source:** `{self.GUIDE}`, `{stated}`\n",
                root=Path(directory),
                artifact_path=self.REPORT,
            )
        self.assertEqual(1, owner.call_count)
        return errors

    def test_a_head_matching_the_chain_is_admitted_in_either_layout(self) -> None:
        for stated, expected in (
            ("none", None),
            ("none", ""),
            (self.HEAD, self.HEAD),
            (identity(self.HEAD), self.HEAD),
        ):
            with self.subTest(stated=stated, expected=expected):
                self.assertEqual([], self.errors(stated, expected))

    def test_a_head_differing_from_the_chain_is_refused_by_name(self) -> None:
        feedback = (
            "a replan source or other execution feedback is Verification feedback"
        )
        self.assertEqual(
            [
                f"Source names `{self.HEAD}` as the previous verification-chain head, "
                "but its guide's own chain had no verification before this attempt: "
                f"record `none`; {feedback}"
            ],
            self.errors(self.HEAD, None),
        )
        self.assertEqual(
            [
                "Source names `none` as the previous verification-chain head, "
                f"but its guide's own chain head is `{self.HEAD}`; {feedback}"
            ],
            self.errors("none", self.HEAD),
        )


class WaveGateStatusTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name).resolve()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "fixture")
        (self.root / "start-impl").mkdir()
        template = Path(__file__).resolve().parents[1] / "start-impl/SKILL.md"
        (self.root / "start-impl/SKILL.md").write_bytes(template.read_bytes())
        self.git("add", "--", "start-impl/SKILL.md")
        self.git("commit", "-qm", "template")

    def git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", "-C", str(self.root), *args],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def guide(self, *, integration: bool = False) -> str:
        integration_wave = (
            "\n### Guide execution wave 3 — Integration\n" if integration else ""
        )
        return (
            "# Guide\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: first** — IMPL-1 — files: `a.py` — complexity: S — reasoning: standard\n\n"
            "### Guide execution wave 2 (after wave 1)\n"
            "- **Agent 2 — Workstream B: second** — IMPL-2 — files: `b.py` — complexity: S — reasoning: standard\n"
            + integration_wave
            + "\n### IMPL-1: First\n\n#### Scope\n- Files: `a.py`\n\n"
            "### IMPL-2: Second\n\n#### Scope\n- Files: `b.py`\n"
        )

    def report(self, statuses: str, cards: tuple[str, ...]) -> str:
        rows = "".join(
            f"| `docs/impl-guides/guide.md#{card}` | implemented | recorded |\n"
            for card in cards
        )
        return (
            "# Implementation report\n\n"
            f"- **Wave gate exit status:** {statuses}\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n" + rows
        )

    def errors(
        self, statuses: str, cards: tuple[str, ...], *, integration: bool = False
    ) -> list[str]:
        return subject.wave_gate_status_errors(
            self.report(statuses, cards),
            root=self.root,
            artifact_path="docs/impl-guides/impl-report.md",
            guide=self.guide(integration=integration),
        )

    def test_selective_repair_may_mark_an_unattempted_card_wave(self) -> None:
        self.assertEqual(
            [],
            self.errors(
                "wave 1: 0 (marker present, log 12B); wave 2: not attempted",
                ("IMPL-1",),
            ),
        )

    def test_attempted_and_cardless_waves_cannot_be_marked_not_attempted(self) -> None:
        attempted = self.errors(
            "wave 1: 0 (marker present, log 12B); wave 2: not attempted",
            ("IMPL-2",),
        )
        self.assertIn(
            "wave 2: `not attempted` includes attempted cards IMPL-2", attempted
        )
        cardless = self.errors(
            "wave 1: 0 (marker present, log 12B); wave 2: 0 (marker present, log 12B); "
            "wave 3: not attempted",
            ("IMPL-1",),
            integration=True,
        )
        self.assertIn("wave 3: a cardless integration wave", "; ".join(cardless))

    def test_a_bound_unreadable_agent_line_reads_its_bound_cards(self) -> None:
        guide = self.guide().replace(
            "— IMPL-2 — files:", "— IMPL-2 (in this order) — files:"
        )
        entry = next(
            line.strip()
            for line in guide.splitlines()
            if line.startswith("- **Agent 2 —")
        )
        self.assertIsNone(tier_honouring.AGENT_CARD_LIST.search(entry))

        statuses = "wave 1: 0 (marker present, log 12B); wave 2: not attempted"

        def errors_for(cards: tuple[str, ...]) -> list[str]:
            return subject.wave_gate_status_errors(
                self.report(statuses, cards),
                root=self.root,
                artifact_path="docs/impl-guides/impl-report.md",
                guide=guide,
            )

        self.assertEqual(
            ["wave 2: a cardless integration wave cannot be `not attempted`"],
            errors_for(("IMPL-1",)),
        )

        digest = hashlib.sha256(entry.encode()).hexdigest()
        with patch.dict(tier_honouring.BOUND_AGENT_LINES, {digest: ("IMPL-2",)}):
            self.assertEqual([], errors_for(("IMPL-1",)))
            self.assertEqual(
                ["wave 2: `not attempted` includes attempted cards IMPL-2"],
                errors_for(("IMPL-2",)),
            )
        self.assertEqual((), tier_honouring.entry_cards("\ud800"))
        oversized = f"- **Agent 1** — IMPL-{'1' * 5000} — files: `a.py`"
        self.assertEqual((), tier_honouring.entry_cards(oversized))

    def test_a_repair_across_waves_records_its_gate_under_each_of_them(self) -> None:
        cards, gate = ("IMPL-1", "IMPL-2"), "0 (marker present, log 12B)"
        self.assertEqual([], self.errors(f"wave 1: {gate}; wave 2: {gate}", cards))
        self.assertEqual(
            ["wave 2: the round record carries no wave gate exit status"],
            self.errors(f"wave 1: {gate}", cards),
        )
        self.assertIn(
            "wave 99: guide declares no execution wave 99",
            self.errors(f"wave 99: {gate}", cards),
        )

    def test_each_declared_wave_has_one_completion_record(self) -> None:
        report = self.errors(
            "wave 1: 0; wave 1: 0; wave 2: 0 (marker present, log 12B); wave 9: 0",
            ("IMPL-1",),
        )
        joined = "; ".join(report)
        self.assertIn("wave 1: wave gate exit status is repeated", joined)
        self.assertIn("guide declares no execution wave 9", joined)
        bare = self.errors(
            "wave 1: 0; wave 2: 0 (marker present, log 12B)", ("IMPL-1",)
        )
        self.assertIn("wave 1: '0' is a bare exit code", "; ".join(bare))

    def test_draft_and_signer_hooks_use_the_same_wave_reader(self) -> None:
        from tools import launch_preconditions

        guide_path = "docs/impl-guides/guide.md"
        report_path = "docs/impl-guides/guide-impl-report-20260101-1100.md"
        package = (
            "**Goal doc:** `docs/impl-guides/goal.md`\n"
            "**First guide:** `docs/impl-guides/first.md`\n"
            "**Parent cycle:** `none — standalone goal`\n"
            "**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        guide = (
            f"# Guide\n{package}\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: first** — IMPL-1 — files: `a.py` — complexity: S — reasoning: standard\n\n"
            "### IMPL-1: First\n\n#### Scope\n- Files: `a.py`\n"
        )
        report = (
            f"# Implementation report\n**Source:** `{guide_path}`, `none`\n{package}\n"
            f"- **Wave gate exit status:** wave 1: 0\n\n"
            "## Summary\n"
            f"- **Source guide:** `{guide_path}`\n"
            "- **Previous verification-chain head:** `none`\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide_path}#IMPL-1` | implemented | recorded |\n\n"
            "## Handoff\n"
            f"- Source: `{guide_path}`\n- Scope: `{guide_path}#IMPL-1`\n"
            "- State: reviewed\n- Evidence: uncommitted\n- Next: `none`\n"
        )
        for path, value in ((guide_path, guide), (report_path, report)):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(value, encoding="utf-8")
        self.git("add", "--", guide_path, report_path)
        self.git("commit", "-qm", "readiness fixture")
        head = self.git("rev-parse", "HEAD")
        messages = "; ".join(
            subject.implementation_readiness_errors(
                report, root=self.root, artifact_path=report_path
            )
        )
        self.assertIn("wave 1: '0' is a bare exit code", messages)
        draft_errors = subject.draft_errors(
            report,
            artifact_path=report_path,
            role="implementation",
            root=self.root,
        )
        self.assertIn("wave 1: '0' is a bare exit code", "; ".join(draft_errors))

        readiness = {
            "admitted_head": head,
            "collection": {
                "writers": [],
                "receipts": [],
                "manifest": {"workers": []},
                "terminal_records": [],
            },
            "required_readings": [],
        }
        signer_errors = subject.verifier_readiness_errors(
            report, root=self.root, artifact_path=report_path, readiness=readiness
        )
        self.assertIn("wave 1: '0' is a bare exit code", "; ".join(signer_errors))
        ready_path = self.root / "before-verifier.json"
        ready_path.write_text(json.dumps(readiness), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "wave 1: '0' is a bare exit code"):
            launch_preconditions.assert_verifier_readiness(
                {
                    "protected_dispatch": {
                        "root": str(self.root),
                        "expected_base": head,
                        "source_paths": [guide_path, report_path],
                        "instruction": f"/impl-verify {guide_path} {report_path}",
                    },
                    "before_verifier": str(ready_path),
                }
            )


class ImplementationReadinessPackageTests(unittest.TestCase):
    """Readiness reads a Goal package only where the guide declares one."""

    setUp = WaveGateStatusTests.setUp
    git = WaveGateStatusTests.git

    GUIDE = "docs/impl-guides/guide.md"
    REPORT = "docs/impl-guides/guide-impl-report-20260101-1100.md"

    def readiness(self, guide_metadata: str, report_metadata: str) -> list[str]:
        guide = f"# Guide\n{guide_metadata}\n### IMPL-1: First\n\n#### Scope\n- Files: `a.py`\n"
        report = (
            f"# Implementation report\n**Source:** `{self.GUIDE}`, `none`\n"
            f"{report_metadata}\n## Summary\n"
            f"- **Source guide:** `{self.GUIDE}`\n"
            "- **Previous verification-chain head:** `none`\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.GUIDE}#IMPL-1` | implemented | recorded |\n"
        )
        for path, value in ((self.GUIDE, guide), (self.REPORT, report)):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(value, encoding="utf-8")
        self.git("add", "--", self.GUIDE, self.REPORT)
        self.git("commit", "-qm", "readiness fixture")
        return subject.implementation_readiness_errors(
            report, root=self.root, artifact_path=self.REPORT
        )

    def package_errors(self, errors: list[str]) -> list[str]:
        return [error for error in errors if "Goal package" in error]

    def test_a_standalone_guide_without_a_package_is_admitted(self) -> None:
        # The SPA delivery's shape: the guide carries no identity field and
        # its report records `none` for each one.
        guide = "**Severity filter:** low\n**Start profile:** default\n"
        report = (
            "- **Goal doc:** `none`\n- **First guide:** `none`\n"
            "- **Parent cycle:** `none`\n- **Severity floor:** `low`\n"
            "- **Start profile:** `default`\n"
        )
        self.assertEqual([], self.package_errors(self.readiness(guide, report)))

    def test_a_bare_standalone_guide_and_report_are_admitted(self) -> None:
        self.assertEqual([], self.package_errors(self.readiness("", "")))

    def test_a_standalone_goal_package_is_admitted(self) -> None:
        self.assertEqual([], self.package_errors(self.readiness(PACKAGE, PACKAGE)))

    def test_an_incomplete_declared_package_is_refused(self) -> None:
        incomplete = "".join(
            line + "\n"
            for line in PACKAGE.splitlines()
            if not line.startswith("**First guide:**")
        )
        self.assertEqual(
            [f"resume: incomplete Goal package tuple; {next_step()}"],
            self.package_errors(self.readiness(incomplete, PACKAGE)),
        )

    def test_a_report_of_another_package_is_refused(self) -> None:
        other = PACKAGE.replace("goal.md", "other-goal.md")
        self.assertEqual(
            ["resume: implementation belongs to another Goal package"],
            self.package_errors(self.readiness(PACKAGE, other)),
        )


class ImplementationReadinessReaderParityTests(unittest.TestCase):
    def test_reader_adjudication_for_an_attempted_card_requires_explicit_supplement(
        self,
    ) -> None:
        from tests.test_measurement_corrections import DirtyRepairMeasurementTests

        fixture = DirtyRepairMeasurementTests(
            "test_adjudication_admits_dirty_reader_without_a_verified_correction_card"
        )
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        report_path = "docs/impl-guides/repair-impl-report-20260921-0700.md"
        text = (
            "# Implementation report\n"
            f"**Source:** `{fixture.ORIGINAL}`, `{fixture.ADJUDICATION}`\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{fixture.ORIGINAL}#IMPL-78` | implemented | repaired reader |\n"
        )
        errors = subject.implementation_readiness_errors(
            text, root=fixture.root, artifact_path=report_path
        )
        self.assertTrue(
            any(
                "IV-04 adjudicates a reader defect for attempted" in error
                and "Measurement repair supplement" in error
                for error in errors
            ),
            errors,
        )


class DirectAdmissionEnvelopePreflightTests(unittest.TestCase):
    """A real authored shape passed preflight but failed the staged binding reader."""

    def setUp(self):
        from tests.test_report_content_contract_2 import (
            DirectProtectedAdmissionInVerificationReportsTests,
        )
        from tests.test_round_close import MechanicalReportDraftTests

        self.record = DirectProtectedAdmissionInVerificationReportsTests().record()
        self.facts = MechanicalReportDraftTests().facts()
        self.path = MechanicalReportDraftTests.REPORT_PATH
        self.facts["admission"] = self.record
        self.canonical = subject.render_draft(self.facts, artifact_path=self.path)
        self.envelope = subject.protected_envelope_value(self.record)
        bindings = subject.current_protected_envelope(self.canonical)
        assert bindings is not None
        # Exact observed mistake: bare keys plus backticked values, rather than
        # complete key=value clauses. The native JSON itself is unchanged.
        bad_value = "; ".join(f"{key} `{value}`" for key, value in bindings.items())
        self.bad = self.canonical.replace(self.envelope, bad_value, 1)

    def errors(self, text):
        return subject.draft_errors(
            text,
            artifact_path=self.path,
            role="verification",
            source_reports=self.facts["source_reports"],
        )

    def test_public_preflight_and_staged_reader_agree_on_actual_bad_field(self):
        from tests.test_report_content_contract_2 import (
            direct_protected_admission_report_errors,
        )

        for reader in (self.errors, direct_protected_admission_report_errors):
            with self.subTest(reader=reader.__name__):
                self.assertEqual([], reader(self.canonical))
                self.assertIn("no parseable current", "; ".join(reader(self.bad)))
        for key, value in subject.current_protected_envelope(self.canonical).items():
            with self.subTest(identity=key):
                changed = self.canonical.replace(
                    f"`{key}={value}`", f"`{key}=other`", 1
                )
                self.assertIn("differs from", "; ".join(self.errors(changed)))

    def test_outcome_admission_binds_under_review_moment(self):
        outcome = self.canonical.replace(
            "## Verification moment", "## Review moment", 1
        )
        self.assertEqual(
            subject.current_protected_envelope(self.canonical),
            subject.current_protected_envelope(outcome, role="outcome"),
        )
        self.assertEqual(
            outcome,
            subject.bind_admission_envelope(
                outcome, record=self.record, role="outcome"
            ),
        )

    def test_public_generator_changes_only_machine_field_and_preserves_native_record(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            draft, admission = root / "draft.md", root / "admission.json"
            draft.write_text(self.bad)
            admission.write_text(json.dumps(self.record))
            result = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).resolve().parents[1] / "tools/round_close.py"),
                    "admission-envelope",
                    "--draft",
                    str(draft),
                    "--admission",
                    str(admission),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual(self.canonical, result.stdout)
            self.assertEqual(self.bad, draft.read_text())
            self.assertEqual([], self.errors(result.stdout))
            changed = [
                (before, after)
                for before, after in zip(
                    self.bad.splitlines(), result.stdout.splitlines(), strict=True
                )
                if before != after
            ]
            self.assertEqual(1, len(changed))
            self.assertTrue(changed[0][1].startswith("- **Protected admission:** "))

    def test_generator_refuses_foreign_receipt_duplicate_fields_and_bound_cost(self):
        wrong = copy.deepcopy(self.record)
        wrong["verifier_resolved_model"] = "foreign-model"
        with self.assertRaisesRegex(subject.DraftError, "differs from the report"):
            subject.bind_admission_envelope(self.bad, record=wrong)
        duplicated = self.bad.replace(
            "## Verification moment\n",
            "## Verification moment\n- **Protected admission:** duplicated\n",
        )
        with self.assertRaisesRegex(subject.DraftError, "exactly one current"):
            subject.bind_admission_envelope(duplicated, record=self.record)
        cost_bound = self.bad + '\n```json\n{"schema":"runtime-cost-receipt-v1"}\n```\n'
        with self.assertRaisesRegex(
            subject.DraftError, "before generating the cost receipt"
        ):
            subject.bind_admission_envelope(cost_bound, record=self.record)


class ProtectedAdmissionPreflightTests(unittest.TestCase):
    """OP-02: preflight asks a protected draft for one reader-visible admission."""

    HEADING = "## Protected independent admission"
    PLACEHOLDER = HEADING + "\n\n```json\n{}\n```\n"
    ROLES = (
        (
            "verification",
            "docs/impl-guides/x-impl-guide-20261209-0300-verify-report-20261209-0301.md",
        ),
        ("outcome", "docs/audits/outcome-review-x-20261209-0302.md"),
    )

    def setUp(self):
        from tests.test_report_content_contract_2 import (
            DirectProtectedAdmissionInVerificationReportsTests,
            PreAdmissionBlockedVerificationReportsTests,
        )
        from tests.test_round_close import MechanicalReportDraftTests

        facts = MechanicalReportDraftTests().facts()
        facts["admission"] = (
            DirectProtectedAdmissionInVerificationReportsTests().record()
        )
        self.path = MechanicalReportDraftTests.REPORT_PATH
        self.admitted = subject.render_draft(facts, artifact_path=self.path)
        self.blocked = PreAdmissionBlockedVerificationReportsTests().report()
        head, _, tail = self.admitted.partition(self.HEADING)
        _section, _, rest = tail.partition("\n## ")
        self.agy = head + self.PLACEHOLDER + "\n## " + rest
        self.missing = head + "## " + rest

    def missing_for(self, role: str) -> str:
        if role == "verification":
            return self.missing
        return self.missing.replace("## Verification moment", "## Review moment", 1)

    def hidden(self, role: str) -> str:
        moment = "Verification moment" if role == "verification" else "Review moment"
        fence = "```"
        return "\n".join(
            ["# Report", "", f"## {moment}", "- **Commit:** x", "- **Pairs:** reading"]
            + [f"  {fence}text", "0 collisions", f"  {fence}", "", self.PLACEHOLDER]
            + ["## Handoff", "- Source: x", ""]
        )

    def errors(self, text, role, path, **keywords):
        return subject.draft_errors(text, artifact_path=path, role=role, **keywords)

    def preflight(self, text: str, role: str, path: str) -> dict[str, Any]:
        toolkit = Path(__file__).resolve().parents[1]
        environment = dict(os.environ)
        environment["PYTHONPATH"] = os.pathsep.join(
            entry
            for entry in environment.get("PYTHONPATH", "").split(os.pathsep)
            if entry and Path(entry).resolve() != toolkit
        )
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / "draft.md"
            draft.write_text(text, encoding="utf-8")
            done = subprocess.run(
                [sys.executable, str(toolkit / "tools" / "round_close.py")]
                + ["preflight", "--draft", str(draft)]
                + ["--artifact-path", path, "--role", role],
                capture_output=True,
                text=True,
                cwd=directory,
                env=environment,
                check=False,
            )
        return json.loads(done.stdout)

    def test_a_hidden_or_missing_section_is_refused_by_the_cli_for_both_roles(self):
        for role, path in self.ROLES:
            for shape, text in (
                ("hidden", self.hidden(role)),
                (
                    "missing",
                    self.missing.replace("Verification moment", "Review moment"),
                ),
            ):
                with self.subTest(role=role, shape=shape):
                    out = self.preflight(text, role, path)
                    self.assertEqual(
                        [ADMISSION_REFUSAL],
                        [e for e in out["errors"] if "reader-visible" in e],
                    )
                    self.assertFalse(out["mechanically_valid"])

    def test_the_keyword_adds_only_the_admission_refusal(self):
        for role, path in self.ROLES:
            text = self.hidden(role)
            with self.subTest(role=role):
                self.assertEqual(
                    self.errors(text, role, path) + [ADMISSION_REFUSAL],
                    self.errors(text, role, path, require_admission=True),
                )

    def test_controls_gain_no_visibility_refusal(self):
        controls = (
            ("admitted", self.admitted, "verification", self.path),
            ("antigravity", self.agy, "verification", self.path),
            ("blocked", self.blocked, "verification", self.ROLES[0][1]),
        )
        for name, text, role, path in controls:
            with self.subTest(control=name):
                self.assertEqual(
                    self.errors(text, role, path),
                    self.errors(text, role, path, require_admission=True),
                )
        outcome = self.admitted.replace("## Verification moment", "## Review moment", 1)
        self.assertEqual(
            self.errors(outcome, "outcome", self.ROLES[1][1]),
            self.errors(outcome, "outcome", self.ROLES[1][1], require_admission=True),
        )

    def test_other_roles_are_never_asked_for_an_admission(self):
        for role in ("implementation", "source"):
            with self.subTest(role=role):
                self.assertEqual(
                    self.errors(self.missing, role, self.path),
                    self.errors(self.missing, role, self.path, require_admission=True),
                )


PACKAGE = (
    "**Goal doc:** `docs/impl-guides/goal.md`\n"
    "**First guide:** `docs/impl-guides/first.md`\n"
    "**Parent cycle:** `none — standalone goal`\n"
    "**Severity floor:** medium\n"
    "**Start profile:** default\n"
)


class VerifierReadinessTests(unittest.TestCase):
    CARD = identity("docs/impl-guides/guide.md#IMPL-88")
    COMMAND = "python3 acceptance/run.py --op OP-01 --no-cache"
    RESULT = '{"value":"gitindex=unchanged","at_target":true}'

    def test_receiptless_cards_exempts_only_uncollected_blocked_results(self):
        results = {
            "docs/impl-guides/guide.md#IMPL-3": "blocked",
            "docs/impl-guides/guide.md#IMPL-4": "blocked",
            "docs/impl-guides/guide.md#IMPL-5": "implemented",
        }
        receipts = [{"cards": ["docs/impl-guides/guide.md#IMPL-4"]}]
        self.assertEqual({"IMPL-3"}, subject.receiptless_cards(results, receipts))

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "fixture")
        (self.root / "product.py").write_text("# working product\n")
        (self.root / "old-report.md").write_text("historical report missing readings\n")
        self.base = self.commit()
        self.text = (
            "# Implementation Report\n\n## Card results\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.CARD}` | implemented | recording corrected; no product edit |\n\n"
            f"### IMPL-88 — Required readings\n\n`{self.COMMAND}`\n\n"
            f"```json\n{self.RESULT}\n```\n"
        )
        (self.root / "new-report.md").write_text(self.text)
        self.head = self.commit()
        native = self.native = Path(self.directory.name) / "writer.jsonl"
        native.write_text(
            "\n".join(
                json.dumps(row)
                for row in [
                    {
                        "type": "session_meta",
                        "timestamp": "2026-09-20T10:00:00Z",
                        "payload": {"session_id": "writer:report"},
                    },
                    {"type": "event_msg", "payload": {"type": "task_complete"}},
                ]
            )
        )
        capture = evidence.capture(
            self.root, self.base, agent="Agent 1", runtime="codex", record=native
        )
        guide = self.guide = (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: record** — IMPL-88 — files: `new-report.md` — complexity: M — reasoning: high\n"
        )
        collection = evidence.generate_round(self.root, guide, 1, [capture], self.head)
        self.ready = {
            "admitted_head": self.head,
            "collection": collection,
            "required_readings": [
                {"card": self.CARD, "command": self.COMMAND, "result": self.RESULT}
            ],
        }

    def git(self, *args):
        return evidence.git(self.root, *args).decode().strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def errors(self, text=None, ready=None):
        return subject.verifier_readiness_errors(
            text or self.text,
            root=self.root,
            artifact_path="new-report.md",
            readiness=ready or self.ready,
        )

    def rewrite_report(self, text):
        self.text = text
        (self.root / "new-report.md").write_text(text)
        self.head = self.commit()
        capture = evidence.capture(
            self.root, self.base, agent="Agent 1", runtime="codex", record=self.native
        )
        self.ready["admitted_head"] = self.head
        self.ready["collection"] = evidence.generate_round(
            self.root, self.guide, 1, [capture], self.head
        )

    def test_record_only_repair_is_ready_without_product_change_or_closure(self):
        self.assertEqual([], self.errors())
        self.assertEqual(
            "new-report.md", self.git("diff", "--name-only", self.base, self.head)
        )
        self.assertEqual(
            "historical report missing readings", self.git("show", "HEAD:old-report.md")
        )
        self.assertNotIn("verified", self.text)

    def test_a_zero_padded_card_is_one_card_to_the_readiness_reader(self):
        # Zero padding is not identity: a reading named `#IMPL-1` belongs to the
        # Card results row `#IMPL-01`, and a heading `### IMPL-1` records it.
        padded = self.CARD.replace("IMPL-88", "IMPL-01")
        plain = self.CARD.replace("IMPL-88", "IMPL-1")
        self.guide = self.guide.replace("IMPL-88", "IMPL-01")
        report = self.text.replace(f"`{self.CARD}`", f"`{padded}`")
        cases = (
            (
                "padded reading",
                report.replace("### IMPL-88", "### IMPL-01"),
                padded,
                [],
            ),
            ("plain reading", report.replace("### IMPL-88", "### IMPL-01"), plain, []),
            ("plain heading", report.replace("### IMPL-88", "### IMPL-1"), padded, []),
            (
                "missing recording",
                report.split("### IMPL-88")[0],
                plain,
                [f"missing required recording for {padded}: {self.COMMAND}"],
            ),
            (
                "another card",
                report.replace("### IMPL-88", "### IMPL-01"),
                self.CARD.replace("IMPL-88", "IMPL-3"),
                [
                    "required reading card is outside Card results: "
                    + self.CARD.replace("IMPL-88", "IMPL-3")
                ],
            ),
        )
        for name, text, card, expected in cases:
            with self.subTest(case=name):
                if text != self.text:
                    self.rewrite_report(text)
                self.ready["required_readings"] = [
                    {"card": card, "command": self.COMMAND, "result": self.RESULT}
                ]
                self.assertEqual(expected, self.errors())
        rows = f"| `{self.CARD.replace('IMPL-88', 'IMPL-02')}` | implemented | x |"
        self.rewrite_report(
            report.replace("\n\n### IMPL-88", f"\n{rows}\n\n### IMPL-01")
        )
        self.ready["required_readings"] = []
        self.assertEqual(
            [
                "before-verifier writer provenance: missing card receipts: IMPL-2; "
                "capture each writer with round_evidence.py capture, declare a "
                "host-killed writer with capture --lost, or repair the card; only "
                "as a last resort, after a committed operator decision row naming "
                "the cards and commits, recover committed bytes with "
                "capture --unadmitted <decision path#row>; "
                + next_step(evidence.ROUTE_CAPTURE)
            ],
            self.errors(),
        )

    def test_failed_cards_without_receipts_need_source_to_check_hidden_bytes(self):
        rows = "\n".join(
            f"| `{self.CARD.replace('IMPL-88', f'IMPL-{number}')}` | failed | needs repair |"
            for number in range(89, 94)
        )
        self.rewrite_report(
            self.text.replace("\n\n### IMPL-88", f"\n{rows}\n\n### IMPL-88")
        )
        self.ready["required_readings"] = []
        self.assertEqual(
            [
                "a receiptless card needs the report's Source tuple to read its attempt base"
                f"; {next_step()}"
            ],
            self.errors(),
        )

    def test_foreign_guide_cannot_borrow_a_same_id_card_receipt(self):
        source = (
            f"**Source:** `docs/plumbrule/impl-guides/guide.md`, `none`\n\n{PACKAGE}\n"
        )
        guide = self.root / "docs/plumbrule/impl-guides/guide.md"
        guide.parent.mkdir(parents=True)
        guide.write_text(f"# Guide\n{PACKAGE}\n### IMPL-88: Record\n")
        self.guide = self.guide.replace(
            "`new-report.md`", "`new-report.md`, `docs/plumbrule/impl-guides/guide.md`"
        )
        self.rewrite_report(source + self.text)
        self.assertEqual([], self.errors())
        self.rewrite_report(
            self.text.replace(
                f"`{self.CARD}`", f"`{self.CARD.replace('guide.md', 'foreign.md')}`"
            )
        )
        self.ready["required_readings"] = []
        self.assertIn(
            "Card results name a different source guide", "; ".join(self.errors())
        )

    def test_same_guide_report_repair_uses_noop_worker_and_real_report_writer(self):
        # The original guide owns product.py, not the later implementation
        # report. The worker measures without product edits; the integrator
        # writes the fresh report through the existing record boundary.
        product_guide = self.guide.replace("new-report.md", "product.py")
        worker = evidence.capture(
            self.root, self.head, agent="Agent 1", runtime="codex", record=self.native
        )
        report_path = "docs/impl-guides/repair-impl-report-20260920-1730.md"
        report = self.root / report_path
        report.parent.mkdir(parents=True)
        report.write_text(self.text)
        repair_head = self.commit()
        integrator = evidence.capture(
            self.root, self.head, integration_owner="orchestrator:repair-report"
        )
        collection = evidence.generate_round(
            self.root, product_guide, 1, [worker, integrator], repair_head
        )
        self.assertEqual(
            [],
            subject.verifier_readiness_errors(
                self.text,
                root=self.root,
                artifact_path=report_path,
                readiness={
                    **self.ready,
                    "admitted_head": repair_head,
                    "collection": collection,
                },
            ),
        )
        self.assertEqual(
            report_path, self.git("diff", "--name-only", self.head, repair_head)
        )
        self.assertEqual(
            [],
            next(row for row in collection["receipts"] if row["cards"])[
                "actual_changed_paths"
            ],
        )
        parsed, _ = subject._guard()._artifact_from_text(
            report_path, report.read_text()
        )
        self.assertEqual({}, parsed.verifications)

    def test_missing_reading_is_caught_before_verification(self):
        self.assertIn(
            "missing required recording",
            "; ".join(self.errors(self.text.replace(self.RESULT, "not recorded"))),
        )
        # An unrelated card's complete reading is not this card's receipt.
        self.assertIn(
            "missing required recording",
            "; ".join(self.errors(self.text.replace("### IMPL-88", "### IMPL-89"))),
        )

    def test_missing_or_stale_writer_collection_refuses(self):
        ready = copy.deepcopy(self.ready)
        ready["collection"] = {"receipts": [], "writers": []}
        self.assertIn("no terminal receipts", "; ".join(self.errors(ready=ready)))
        (self.root / "another-report.md").write_text("uncaptured writing\n")
        new_head = self.commit()
        self.assertIn("not the current HEAD", "; ".join(self.errors()))
        ready = copy.deepcopy(self.ready)
        ready["admitted_head"] = new_head
        self.assertIn("writer union", "; ".join(self.errors(ready=ready)))

    def test_admitted_report_bytes_and_its_own_receipt_are_required(self):
        (self.root / "new-report.md").write_text("uncaptured report edit\n")
        self.assertIn("bytes differ from admitted HEAD", "; ".join(self.errors()))
        (self.root / "new-report.md").write_text(self.text)
        self.assertIn(
            "bytes differ from admitted HEAD",
            "; ".join(self.errors(self.text + "\nan uncommitted detail\n")),
        )

        # A later valid collection cannot stand in for the report's own author.
        report_head = self.head
        (self.root / "another-report.md").write_text("later report\n")
        later_head = self.commit()
        capture = evidence.capture(
            self.root, report_head, agent="Agent 1", runtime="codex", record=self.native
        )
        collection = evidence.generate_round(
            self.root,
            self.guide.replace("new-report.md", "another-report.md"),
            1,
            [capture],
            later_head,
        )
        ready = {**self.ready, "admitted_head": later_head, "collection": collection}
        self.assertIn(
            "no collected writer receipt", "; ".join(self.errors(ready=ready))
        )

    def test_unrelated_tables_or_hidden_text_do_not_fill_a_required_reading(self):
        cases = [
            self.text.replace("### IMPL-88", "### IMPL-89")
            + f"\n## Unrelated table\n\n| Reference | Historical example |\n|---|---|\n"
            f"| `{self.CARD}` | {self.COMMAND} {self.RESULT} |\n",
            self.text.replace(self.RESULT, "not recorded")
            + f"\n<!-- {self.RESULT} -->\n",
            self.text.replace(self.RESULT, "not recorded") + f"\n~~{self.RESULT}~~\n",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.rewrite_report(text)
                self.assertIn("missing required recording", "; ".join(self.errors()))

    def test_card_results_evidence_cell_remains_an_admitted_recording(self):
        self.rewrite_report(
            self.text.split("### IMPL-88", 1)[0].replace(
                "recording corrected; no product edit",
                f"`{self.COMMAND}` → `{self.RESULT}`",
            )
        )
        self.assertEqual([], self.errors())

    def test_physical_card_path_and_alias_have_one_recording_identity(self):
        physical = self.CARD.replace("docs/impl-guides/", "docs/plumbrule/impl-guides/")
        self.rewrite_report(
            self.text.split("### IMPL-88", 1)[0]
            .replace(self.CARD, physical)
            .replace(
                "recording corrected; no product edit",
                f"`{self.COMMAND}` → `{self.RESULT}`",
            )
        )
        self.ready["required_readings"][0]["card"] = physical
        self.assertEqual([], self.errors())
        self.ready["required_readings"][0]["card"] = self.CARD
        self.assertEqual([], self.errors())

    def test_alias_cannot_duplicate_or_borrow_another_cards_reading(self):
        physical = self.CARD.replace("docs/impl-guides/", "docs/plumbrule/impl-guides/")
        self.ready["required_readings"].append(
            {"card": physical, "command": self.COMMAND, "result": self.RESULT}
        )
        self.assertIn("duplicate required reading", "; ".join(self.errors()))
        self.ready["required_readings"] = [
            {
                "card": physical.replace("guide.md", "other.md"),
                "command": self.COMMAND,
                "result": self.RESULT,
            }
        ]
        self.assertIn("outside Card results", "; ".join(self.errors()))

    SKIPPED = CARD.replace("IMPL-88", "IMPL-89")
    REPORT = "docs/impl-guides/guide-impl-report-20261009-1200.md"

    def skipped_attempt(
        self,
        *,
        dispatched=False,
        collected=False,
        source=True,
        outcome="skipped",
        moved=False,
    ):
        """IMPL-88 is implemented; IMPL-89 is receiptless in the report."""
        guide = self.root / "docs/impl-guides/guide.md"
        guide.parent.mkdir(parents=True)
        guide.write_text(
            f"# Guide\n{PACKAGE}\n### IMPL-88: Record\n\n### IMPL-89: Product\n"
        )
        attempt = self.commit()
        captures, start = [], attempt
        if dispatched:
            if moved:
                (self.root / "docs/audits").mkdir(parents=True)
                self.git("mv", "product.py", "docs/audits/product.md")
            else:
                (self.root / "product.py").write_text("# the skipped card's bytes\n")
            start = self.commit()
            if collected:
                native = Path(self.directory.name) / "product-writer.jsonl"
                native.write_text(
                    self.native.read_text().replace("writer:report", "writer:product")
                )
                captures.append(
                    evidence.capture(
                        self.root,
                        attempt,
                        agent="Agent 2",
                        runtime="codex",
                        record=native,
                    )
                )
        receiptless_row = (
            f"| `{self.SKIPPED}` | skipped | never dispatched |\n"
            if outcome == "skipped"
            else f"| `{self.SKIPPED}` | {outcome} | never dispatched |\n"
        )
        text = (
            f"**Source:** `docs/impl-guides/guide.md`, `none`\n\n{PACKAGE}\n"
            if source
            else ""
        ) + self.text.replace(
            "no product edit |\n",
            f"no product edit |\n{receiptless_row}",
        )
        (self.root / self.REPORT).write_text(text)
        head = self.commit()
        captures.append(
            evidence.capture(
                self.root, start, agent="Agent 1", runtime="codex", record=self.native
            )
        )
        plan = (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            f"- **Agent 1 — Workstream A: record** — IMPL-88 — files: `{self.REPORT}` "
            "— complexity: M — reasoning: high\n"
            "- **Agent 2 — Workstream B: product** — IMPL-89 — files: `product.py` "
            "— complexity: M — reasoning: high\n"
        )
        collection = evidence.generate_round(
            self.root,
            plan,
            1,
            captures,
            head,
            cards=["IMPL-88", "IMPL-89"] if collected else ["IMPL-88"],
        )
        return subject.verifier_readiness_errors(
            text,
            root=self.root,
            artifact_path=self.REPORT,
            readiness={**self.ready, "admitted_head": head, "collection": collection},
        )

    def test_a_skipped_card_with_no_writer_does_not_block_readiness(self):
        # OP-23: a card never dispatched has no writer, so it can have no receipt.
        self.assertEqual([], self.skipped_attempt())

    def test_a_receiptless_card_whose_bytes_are_integrated_still_refuses_readiness(
        self,
    ):
        self.assertEqual(
            [
                "receiptless card IMPL-89 has integrated bytes from writer "
                "'writer:product'; record the outcome its writer reached"
            ],
            self.skipped_attempt(dispatched=True, collected=True),
        )

    def test_a_skipped_card_cannot_hide_bytes_before_the_collections_origin(self):
        (error,) = self.skipped_attempt(dispatched=True)
        self.assertTrue(error.startswith("the collection starts at "), error)
        self.assertTrue(
            error.endswith(
                ": product.py changed outside every collected writer, so a receiptless "
                "label could hide them"
            ),
            error,
        )

    def test_a_product_file_moved_into_a_lifecycle_root_is_not_hidden(self):
        # v85 CR-01: rename pairing printed only the lifecycle destination, so
        # the product path that left the tree never reached the hidden set.
        (error,) = self.skipped_attempt(dispatched=True, moved=True)
        self.assertTrue(
            error.endswith(
                ": product.py changed outside every collected writer, so a receiptless "
                "label could hide them"
            ),
            error,
        )

    def test_a_skipped_card_needs_the_source_tuple_its_attempt_base_is_read_from(
        self,
    ):
        self.assertEqual(
            [
                "a receiptless card needs the report's Source tuple to read its attempt base"
                f"; {next_step()}"
            ],
            self.skipped_attempt(source=False),
        )

    def test_a_failed_card_without_a_receipt_does_not_block_readiness(self):
        self.assertEqual([], self.skipped_attempt(outcome="failed"))

    def test_a_failed_receiptless_card_cannot_hide_bytes_before_the_collection(self):
        (error,) = self.skipped_attempt(dispatched=True, outcome="failed")
        self.assertTrue(error.startswith("the collection starts at "), error)
        self.assertTrue(
            error.endswith(
                ": product.py changed outside every collected writer, so a receiptless "
                "label could hide them"
            ),
            error,
        )

    def test_a_blocked_card_without_a_receipt_does_not_block_readiness(self):
        self.assertEqual([], self.skipped_attempt(outcome="blocked"))

    def test_a_blocked_receiptless_card_cannot_hide_bytes_before_the_collection(self):
        (error,) = self.skipped_attempt(dispatched=True, outcome="blocked")
        self.assertTrue(error.startswith("the collection starts at "), error)
        self.assertTrue(
            error.endswith(
                ": product.py changed outside every collected writer, so a receiptless "
                "label could hide them"
            ),
            error,
        )

    def test_malformed_or_unrelated_recordings_fail_closed(self):
        cases = [
            None,
            {},
            {**self.ready, "admitted_head": "HEAD"},
            {**self.ready, "required_readings": None},
            {**self.ready, "required_readings": [{}]},
            {
                **self.ready,
                "required_readings": [
                    {"card": "other#IMPL-1", "command": "read", "result": "ok"}
                ],
            },
            {
                **self.ready,
                "required_readings": [
                    {"card": self.CARD, "command": "", "result": "ok"}
                ],
            },
            {**self.ready, "required_readings": self.ready["required_readings"] * 2},
        ]
        for ready in cases:
            with self.subTest(ready=ready):
                self.assertTrue(
                    subject.verifier_readiness_errors(
                        self.text,
                        root=self.root,
                        artifact_path="new-report.md",
                        readiness=ready,
                    )
                )


class DraftRequiredReadingsTests(unittest.TestCase):
    """OP-26: readiness's readings half runs on an editable draft, before commit."""

    def test_an_editable_draft_missing_a_required_reading_is_refused_before_commit(
        self,
    ):
        from tests.test_implementation_authorship import CARD, REPORT

        card = identity(CARD)
        command = "python3 -m unittest tests.test_fixture.FixtureTests"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            guide = root / "docs/impl-guides/guide.md"
            guide.parent.mkdir(parents=True)
            guide.write_text(f"# Guide\n{PACKAGE}\n### IMPL-1: Fixture\n")
            for args in (
                ["init", "-q"],
                ["config", "user.email", "test@example.invalid"],
                ["config", "user.name", "fixture"],
                ["add", "--", "docs/impl-guides/guide.md"],
                ["commit", "-qm", "base"],
            ):
                subprocess.run(
                    ["git", *args], cwd=root, check=True, capture_output=True
                )
            draft, readings = (
                Path(directory) / "draft.md",
                Path(directory) / "readings.json",
            )
            readings.write_text(
                json.dumps(
                    [{"card": card, "command": command, "result": "OK (1 test)"}]
                )
            )

            def preflight(text):
                draft.write_text(text)
                result = subprocess.run(
                    [
                        sys.executable,
                        str(
                            Path(__file__).resolve().parents[1] / "tools/round_close.py"
                        ),
                        "preflight",
                        "--root",
                        str(root),
                        "--draft",
                        str(draft),
                        "--artifact-path",
                        "docs/impl-guides/guide-impl-report-20261009-1200.md",
                        "--role",
                        "implementation",
                        "--required-readings",
                        str(readings),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                return result.returncode, json.loads(result.stdout)["errors"]

            report = REPORT.replace(
                "`none`\n\n## Summary", f"`none`\n\n{PACKAGE}\n## Summary", 1
            )
            self.assertEqual(
                (1, [f"missing required recording for {card}: {command}"]),
                preflight(report),
            )
            self.assertEqual(
                (0, []),
                preflight(
                    report.replace("named test exit 0", f"`{command}` → OK (1 test)")
                ),
            )
            self.assertEqual(
                "",
                subprocess.run(
                    ["git", "status", "--porcelain"],
                    cwd=root,
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout,
                "a draft-time check writes and commits nothing",
            )


class AttemptedCardSubsetDraftTests(unittest.TestCase):
    """A draft is new by definition, so the attempted-card contract binds it whole.

    Committed reports are read by their Card results, but a draft has no history
    to protect: every field problem and the three-way equality refuse it, in the
    initial/full and the repair invocation alike.
    """

    GUIDE = "docs/impl-guides/guide.md"
    FEEDBACK = "docs/impl-guides/guide-verify-report-20260101-1100.md"
    PATH = "docs/impl-guides/guide-impl-report-20260101-1200.md"
    MODES = ("initial/full", "repair")

    def draft(
        self,
        mode: str,
        subset: str | None,
        cards: tuple[str, ...] = ("IMPL-1", "IMPL-2"),
    ) -> str:
        head = "none" if mode == "initial/full" else self.FEEDBACK
        field = "" if subset is None else f"- **Attempted card subset:** {subset}\n"
        rows = "\n".join(
            f"| `{self.GUIDE}#{card}` | implemented | abc123 |" for card in cards
        )
        scope = ", ".join(f"`{self.GUIDE}#{card}`" for card in cards)
        return (
            f"# Implementation Report\n\n**Source:** `{self.GUIDE}`, `{head}`\n\n"
            "## Summary\n"
            f"- **Source guide:** `{self.GUIDE}`\n"
            f"- **Previous verification-chain head:** `{head}`\n"
            f"- **Invocation mode:** {mode}\n"
            f"{field}\n"
            "## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"{rows}\n\n"
            "## Handoff\n"
            f"- Source: `{self.GUIDE}`\n- Scope: {scope}\n"
            "- State: implemented\n- Evidence: abc123\n"
            f"- Next: `/impl-verify {self.GUIDE} {self.PATH}`\n"
        )

    def errors(self, text: str) -> list[str]:
        return subject.draft_errors(
            text, artifact_path=self.PATH, role="implementation"
        )

    def ref(self, card: str) -> str:
        return f"`{self.GUIDE}#{card}`"

    def test_the_exact_form_is_accepted_in_both_invocation_modes(self) -> None:
        exact = f"{self.ref('IMPL-1')}, {self.ref('IMPL-2')}"
        # Prose beside the exact refs is prose: naming the same IDs again, or a
        # card the round did not attempt, adds nothing to the declared set.
        cases: dict[str, tuple[str, tuple[str, ...]]] = {
            "exact refs": (exact, ("IMPL-1", "IMPL-2")),
            "exact refs plus prose repeating them": (
                f"{exact} — IMPL-1 and IMPL-2, both cards of the guide",
                ("IMPL-1", "IMPL-2"),
            ),
            "exact refs plus a deferred card": (
                f"{exact} (IMPL-3 deferred)",
                ("IMPL-1", "IMPL-2"),
            ),
        }
        for mode in self.MODES:
            for name, (subset, cards) in cases.items():
                with self.subTest(mode=mode, shape=name):
                    self.assertEqual([], self.errors(self.draft(mode, subset, cards)))

    def test_preflight_names_an_unrecognised_superseded_section_once(self) -> None:
        text = self.draft("initial/full", self.ref("IMPL-1"))
        text += (
            "\n## Superseded report\n\n"
            "This report replaces `docs/impl-guides/previous.md`.\n"
        )
        errors = self.errors(text)
        superseded = [error for error in errors if "Superseded report" in error]
        self.assertEqual(1, len(superseded), errors)

    def test_every_malformed_shape_and_set_mismatch_is_refused(self) -> None:
        equality = "implementation card-set equality failed"
        both = f"{self.ref('IMPL-1')}, {self.ref('IMPL-2')}"
        three = ("IMPL-1", "IMPL-2", "IMPL-3")
        # A card ID the ref grammar does not resolve is prose, so every pathless
        # shape parses to an incomplete set and the equality refuses it.
        cases: dict[str, tuple[str | None, tuple[str, ...], str]] = {
            "bare-ids": ("`IMPL-1`, `IMPL-2`", ("IMPL-1", "IMPL-2"), equality),
            "bare-id-plus-prose": (
                "`IMPL-2` only. `IMPL-1` is unchanged since\n  the earlier round.",
                ("IMPL-2",),
                equality,
            ),
            "prose": ("both cards", ("IMPL-1", "IMPL-2"), equality),
            "pathless-range": (
                "the guide, `#IMPL-1` through `#IMPL-2`",
                ("IMPL-1", "IMPL-2"),
                equality,
            ),
            "finding-ref": (
                f"`docs/audits/review.md#CR-01`, {both}",
                ("IMPL-1", "IMPL-2"),
                "exact implementation card refs only",
            ),
            "elided-path": (
                f"`…/guide.md#IMPL-1`, {self.ref('IMPL-2')}",
                ("IMPL-1", "IMPL-2"),
                "names a path finding_guard cannot resolve",
            ),
            "full-ref-ellipsis": (
                f"{self.ref('IMPL-1')} … {self.ref('IMPL-3')}",
                three,
                equality,
            ),
            "absent-field": (None, ("IMPL-1", "IMPL-2"), "exactly one"),
            "empty-value": ("", ("IMPL-1", "IMPL-2"), equality),
            "incomplete-subset": (self.ref("IMPL-1"), ("IMPL-1", "IMPL-2"), equality),
            "duplicate-field-lines": (
                f"{both}\n- **Attempted card subset:** {both}",
                ("IMPL-1", "IMPL-2"),
                "exactly one",
            ),
            "duplicate-refs": (
                f"{self.ref('IMPL-1')}, {both}",
                ("IMPL-1", "IMPL-2"),
                "duplicate refs",
            ),
            "set-mismatch": (
                f"{both}, {self.ref('IMPL-3')}",
                ("IMPL-1", "IMPL-2"),
                equality,
            ),
        }
        for mode in self.MODES:
            for name, (subset, cards, expected) in cases.items():
                with self.subTest(mode=mode, shape=name):
                    errors = self.errors(self.draft(mode, subset, cards))
                    self.assertTrue(
                        any(expected in error for error in errors),
                        f"{expected!r} not in {errors}",
                    )

    # Committed history: `round_close.py preflight --before-verifier` runs before
    # every verifier launch, including a re-measurement that reuses a committed
    # implementation report, so the same function also reads committed bytes.

    BARE = "`IMPL-1`, `IMPL-2`"
    EQUALITY = "implementation card-set equality failed"

    def repository(self, files: dict[str, str]) -> Path:
        """A work tree whose one commit carries `files`, repository-relative."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        evidence.git(root, "init", "-q")
        evidence.git(root, "config", "user.email", "test@example.invalid")
        evidence.git(root, "config", "user.name", "fixture")
        for relative, text in files.items():
            (root / relative).parent.mkdir(parents=True, exist_ok=True)
            (root / relative).write_text(text, encoding="utf-8")
        evidence.git(root, "add", "-A")
        evidence.git(root, "commit", "-qm", "fixture")
        return root

    @staticmethod
    def attempted(errors: list[str]) -> list[str]:
        return [
            error
            for error in errors
            if "Attempted card subset" in error or "card-set equality" in error
        ]

    def test_a_report_active_at_head_is_history_and_everything_else_is_strict(
        self,
    ) -> None:
        """A committed report is immutable, so its attempted-card field is history.

        Refusing it would block the verifier with no legal edit. A root that
        places the path in HEAD, active, therefore reads it by its Card results;
        the same bytes at any other path, or with no root to ask, are a draft
        and bound whole.
        """
        text = self.draft("initial/full", self.BARE)
        other = self.PATH.replace("1200", "1300")
        root = self.repository({self.PATH: text})
        nested = self.repository({f"toolkit/{self.PATH}": text})

        def errors(path: str, where: Path | None) -> list[str]:
            return subject.draft_errors(
                text, artifact_path=path, role="implementation", root=where
            )

        self.assertEqual([], self.attempted(errors(self.PATH, root)))
        # A root below the work-tree root resolves its prefix, as `check` does.
        self.assertEqual([], self.attempted(errors(self.PATH, nested / "toolkit")))
        for name, path, where in (
            ("uncommitted path", other, root),
            ("no root", self.PATH, None),
        ):
            with self.subTest(name=name):
                refused = errors(path, where)
                self.assertTrue(
                    any(self.EQUALITY in error for error in refused), refused
                )

    def test_a_committed_handoff_less_stub_is_not_history(self) -> None:
        """Only an active report is immutable, so only an active one is history."""
        text = self.draft("initial/full", self.BARE)
        root = self.repository({self.PATH: "# Implementation Report\n\nDraft.\n"})

        errors = subject.draft_errors(
            text, artifact_path=self.PATH, role="implementation", root=root
        )

        self.assertTrue(any(self.EQUALITY in error for error in errors), errors)

    def test_a_wedged_head_lookup_is_an_error_never_an_answer(self) -> None:
        text = self.draft("initial/full", self.BARE)
        root = self.repository({self.PATH: text})
        original = subprocess.run

        def wedged(*args: Any, **kwargs: Any) -> Any:
            if f"HEAD:{self.PATH}" in args[0]:
                raise subprocess.TimeoutExpired(args[0], timeout=60)
            return original(*args, **kwargs)

        with patch.object(subject._guard().subprocess, "run", side_effect=wedged):
            errors = subject.draft_errors(
                text, artifact_path=self.PATH, role="implementation", root=root
            )

        self.assertIn(f"{self.PATH}: git show timed out (60s)", errors)
        self.assertFalse(any(self.EQUALITY in error for error in errors), errors)


@gate_scope(WHOLE_TREE_SCOPE)
class ProspectiveProxyReadingTests(unittest.TestCase):
    """A new source report declares its proxy readings; committed history is exempt.

    `consumer_core_plan` narrows a consumer's staged gates to the lossless check, so
    the declaration is read where every consumer runs it: the draft preflight.
    """

    PATH = "docs/audits/op.md"
    UNDECLARED = "`grep -rn foo src`"
    DECLARED = (
        "`grep -rn foo src` proxy: matches the text foo; "
        "negative control: src/bar.py \u2192 0 matches"
    )
    EXACT = "`python3 references/finding_guard.py open`"

    def report(self, read_how: str, *, findings: bool = True) -> str:
        table = "## Findings\n\n| ID | Severity | Area | Finding |\n|---|---|---|---|\n"
        table += "| OP-01 | high | app | Gap |\n\n" if findings else "\n"
        return (
            f"# Operator findings\n\n{table}## Expected effects\n\n"
            "| Finding | Observable | Read how | Value at emission |\n|---|---|---|---|\n"
            f"| `{self.PATH}#OP-01` | x | {read_how} | 1; target: 0 |\n\n"
            "## Handoff\n- Source: operator\n- Scope: `OP-01`\n- State: `reviewed`\n"
            f"- Evidence: `abc`\n- Next: `/impl-guide {self.PATH}`\n"
        )

    @staticmethod
    def proxy(errors: list[str]) -> list[str]:
        return [error for error in errors if "proxy" in error.split()]

    def errors(
        self, text: str, role: str = "source", root: Path | None = None
    ) -> list[str]:
        return subject.draft_errors(text, artifact_path=self.PATH, role=role, root=root)

    def repository(self, committed: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        evidence.git(root, "init", "-q")
        evidence.git(root, "config", "user.email", "test@example.invalid")
        evidence.git(root, "config", "user.name", "fixture")
        (root / self.PATH).parent.mkdir(parents=True)
        (root / self.PATH).write_text(committed, encoding="utf-8")
        evidence.git(root, "add", "-A")
        evidence.git(root, "commit", "-qm", "fixture")
        return root

    def test_an_undeclared_grep_row_in_a_new_source_report_is_refused(self) -> None:
        (error,) = self.proxy(self.errors(self.report(self.UNDECLARED)))
        self.assertIn(
            f"`{self.PATH}#OP-01`: reaches its observable through a proxy", error
        )

    def test_a_declared_proxy_and_an_exact_reading_are_admitted(self) -> None:
        for name, read_how in (("declared", self.DECLARED), ("exact", self.EXACT)):
            with self.subTest(name=name):
                self.assertEqual([], self.proxy(self.errors(self.report(read_how))))

    def test_the_same_text_at_a_committed_path_is_history(self) -> None:
        text = self.report(self.UNDECLARED)
        root = self.repository(text)

        self.assertEqual([], self.proxy(self.errors(text, root=root)))
        self.assertEqual(1, len(self.proxy(self.errors(text))))

    def test_a_completed_handoff_less_stub_is_read_as_new(self) -> None:
        root = self.repository("# Operator findings\n\nDraft.\n")

        errors = self.errors(self.report(self.UNDECLARED), root=root)

        self.assertEqual(1, len(self.proxy(errors)), errors)

    def test_a_non_source_role_and_a_report_without_findings_are_untouched(
        self,
    ) -> None:
        text = self.report(self.UNDECLARED)
        for role in ("implementation", "verification", "outcome"):
            with self.subTest(role=role):
                self.assertEqual([], self.proxy(self.errors(text, role=role)))
        bare = self.report(self.UNDECLARED, findings=False)
        self.assertEqual([], self.proxy(self.errors(bare)))


@gate_scope(WHOLE_TREE_SCOPE)
class ProspectiveNegativeControlTests(unittest.TestCase):
    PATH = "docs/audits/op.md"
    BAD = (
        '`python3 -c 1` — proxy: printed keys; negative control: alt → {"a": 0, "b": 1}'
    )
    NAMED = BAD + "; unreached: {b}"
    GOOD = (
        '`python3 -c 1` — proxy: printed keys; negative control: alt → {"a": 0, "b": 0}'
    )
    VALUE = '{"a": 1, "b": 1}'

    def report(self, read_how: str) -> str:
        return (
            "# Operator findings\n\n"
            "## Findings\n\n"
            "| ID | Severity | Area | Finding |\n"
            "|---|---|---|---|\n"
            "| OP-01 | high | app | Gap |\n\n"
            "## Expected effects\n\n"
            "| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            f"| `{self.PATH}#OP-01` | x | {read_how} | {self.VALUE} |\n\n"
            "## Handoff\n- Source: operator\n- Scope: `OP-01`\n"
            "- State: `reviewed`\n- Evidence: `abc`\n"
            f"- Next: `/impl-guide {self.PATH}`\n"
        )

    @staticmethod
    def control_errors(errors: list[str]) -> list[str]:
        return [error for error in errors if "control" in error.split()]

    def errors(self, text: str, *, role: str = "source", root: Path | None = None):
        return subject.draft_errors(text, artifact_path=self.PATH, role=role, root=root)

    def repository(self, text: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        evidence.git(root, "init", "-q")
        evidence.git(root, "config", "user.email", "test@example.invalid")
        evidence.git(root, "config", "user.name", "fixture")
        path = root / self.PATH
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
        evidence.git(root, "add", "-A")
        evidence.git(root, "commit", "-qm", "fixture")
        return root

    def test_an_unmoved_control_key_is_refused(self) -> None:
        errors = self.control_errors(self.errors(self.report(self.BAD)))

        self.assertTrue(any("control" in error.split() for error in errors), errors)

    def test_a_named_unreached_key_is_admitted(self) -> None:
        errors = self.control_errors(self.errors(self.report(self.NAMED)))

        self.assertEqual([], errors)

    def test_a_control_reaching_every_key_is_admitted(self) -> None:
        errors = self.control_errors(self.errors(self.report(self.GOOD)))

        self.assertEqual([], errors)

    def test_the_same_text_at_a_committed_path_is_history(self) -> None:
        text = self.report(self.BAD)
        root = self.repository(text)

        self.assertEqual([], self.control_errors(self.errors(text, root=root)))

    def test_a_non_source_role_is_untouched(self) -> None:
        errors = self.control_errors(
            self.errors(self.report(self.BAD), role="implementation")
        )

        self.assertEqual([], errors)


@gate_scope(WHOLE_TREE_SCOPE)
class IdenticalNegativeControlTests(unittest.TestCase):
    PATH = "docs/audits/op.md"
    PREFIX = "`python3 -c 1` — proxy: output; negative control: alt → "
    MATRIX = (
        (
            "backticks, commit and target note",
            PREFIX + "`False True`",
            "`False True` at `dc8e0133`; target: `True True`",
            True,
        ),
        ("literal dictionaries", PREFIX + "{'a': 1}", '{"a": 1}', True),
        (
            "unreached clause",
            PREFIX + "True False; unreached: {}",
            "True False",
            True,
        ),
        ("whitespace", PREFIX + "True  False", "True False", True),
        ("discriminating result", PREFIX + "False False", "True False", False),
        (
            "result-less control",
            "`python3 -c 1` — proxy: output; negative control: alt True False",
            "True False",
            False,
        ),
        ("no control", "x", "True False", False),
        ("case is preserved", PREFIX + "true false", "True False", False),
        ("empty emission", PREFIX + "True False", "", False),
    )

    def report(self, read_how: str, value_at_emission: str) -> str:
        return (
            "# Operator findings\n\n"
            "## Findings\n\n"
            "| ID | Severity | Area | Finding |\n"
            "|---|---|---|---|\n"
            "| OP-01 | high | app | Gap |\n\n"
            "## Expected effects\n\n"
            "| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            f"| `{self.PATH}#OP-01` | x | {read_how} | {value_at_emission} |\n\n"
            "## Handoff\n- Source: operator\n- Scope: `OP-01`\n"
            "- State: `reviewed`\n- Evidence: `abc`\n"
            f"- Next: `/impl-guide {self.PATH}`\n"
        )

    @staticmethod
    def identity_errors(
        errors: list[str],
    ) -> list[str]:
        return [error for error in errors if "negative control " in error]

    def draft_identity_errors(
        self,
        read_how: str,
        value_at_emission: str,
        *,
        role: str = "source",
        root: Path | None = None,
    ) -> list[str]:
        errors = subject.draft_errors(
            self.report(read_how, value_at_emission),
            artifact_path=self.PATH,
            role=role,
            root=root,
        )
        return self.identity_errors(errors)

    def repository(self, text: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        evidence.git(root, "init", "-q")
        evidence.git(root, "config", "user.email", "test@example.invalid")
        evidence.git(root, "config", "user.name", "fixture")
        path = root / self.PATH
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
        evidence.git(root, "add", "-A")
        evidence.git(root, "commit", "-qm", "fixture")
        return root

    def test_normalization_matrix(self) -> None:
        actual = [
            subject.negative_control_identity_defect(read_how, value) is not None
            for _, read_how, value, _ in self.MATRIX
        ]

        self.assertEqual([case[3] for case in self.MATRIX], actual)

    def test_draft_errors_applies_every_matrix_case(self) -> None:
        for name, read_how, value, refused in self.MATRIX:
            with self.subTest(name=name):
                errors = self.draft_identity_errors(read_how, value)

                self.assertEqual(refused, bool(errors), errors)

    def test_a_committed_identical_row_is_history(self) -> None:
        _, read_how, value, _ = self.MATRIX[0]
        text = self.report(read_how, value)
        root = self.repository(text)

        self.assertEqual([], self.draft_identity_errors(read_how, value, root=root))

    def test_a_non_source_role_is_untouched(self) -> None:
        _, read_how, value, _ = self.MATRIX[0]

        self.assertEqual(
            [],
            self.draft_identity_errors(read_how, value, role="implementation"),
        )

    def test_the_proxy_reader_still_names_a_resultless_control(self) -> None:
        read_how = "`grep foo` — proxy: output; negative control: alt True False"
        value = "True False"
        errors = subject.draft_errors(
            self.report(read_how, value), artifact_path=self.PATH, role="source"
        )

        self.assertTrue(any("control" in error.split() for error in errors), errors)


@gate_scope(WHOLE_TREE_SCOPE)
class StrictSubsetNegativeControlTests(unittest.TestCase):
    PATH = "docs/audits/op.md"
    BAD = '`python3 -c 1` — proxy: keys; negative control: alt → {"b": False}'
    EMPTY_CONTROL = "`python3 -c 1` — proxy: keys; negative control: alt → {}"
    EMPTY_UNREACHED = BAD + "; unreached: {}"
    NAMED = BAD + "; unreached: {a}"
    EXTRA_KEY = (
        '`python3 -c 1` — proxy: keys; negative control: alt → {"b": False, "c": True}'
    )
    VALUE = '{"a": True, "b": True}'

    def report(self, read_how: str) -> str:
        return (
            "# Operator findings\n\n"
            "## Findings\n\n"
            "| ID | Severity | Area | Finding |\n"
            "|---|---|---|---|\n"
            "| OP-01 | high | app | Gap |\n\n"
            "## Expected effects\n\n"
            "| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            f"| `{self.PATH}#OP-01` | x | {read_how} | {self.VALUE} |\n\n"
            "## Handoff\n- Source: operator\n- Scope: `OP-01`\n"
            "- State: `reviewed`\n- Evidence: `abc`\n"
            f"- Next: `/impl-guide {self.PATH}`\n"
        )

    def control_errors(self, read_how: str, *, root: Path | None = None) -> list[str]:
        errors = subject.draft_errors(
            self.report(read_how),
            artifact_path=self.PATH,
            role="source",
            root=root,
        )
        return [error for error in errors if "control" in error.split()]

    def repository(self, text: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        evidence.git(root, "init", "-q")
        evidence.git(root, "config", "user.email", "test@example.invalid")
        evidence.git(root, "config", "user.name", "fixture")
        path = root / self.PATH
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
        evidence.git(root, "add", "-A")
        evidence.git(root, "commit", "-qm", "fixture")
        return root

    def test_a_strict_subset_without_unreached_is_refused(self) -> None:
        errors = self.control_errors(self.BAD)

        self.assertTrue(errors, errors)

    def test_an_empty_unreached_clause_names_no_keys(self) -> None:
        errors = self.control_errors(self.EMPTY_UNREACHED)

        self.assertTrue(errors, errors)

    def test_an_empty_control_is_outside_the_subject(self) -> None:
        errors = self.control_errors(self.EMPTY_CONTROL)

        self.assertEqual([], errors)

    def test_naming_the_absent_key_admits_the_control(self) -> None:
        errors = self.control_errors(self.NAMED)

        self.assertEqual([], errors)

    def test_a_control_with_an_extra_key_is_outside_the_subject(self) -> None:
        errors = self.control_errors(self.EXTRA_KEY)

        self.assertEqual([], errors)

    def test_the_same_text_at_a_committed_path_is_history(self) -> None:
        text = self.report(self.BAD)
        root = self.repository(text)

        self.assertEqual([], self.control_errors(self.BAD, root=root))


class PreAdmissionPublicationTests(unittest.TestCase):
    """The public refusal route validates the form without creating a verdict."""

    PATH = identity("docs/impl-guides/fixture-verify-report-20260927-2200.md")

    def setUp(self):
        from tests.test_report_content_contract_2 import (
            PreAdmissionBlockedVerificationReportsTests,
        )

        self.fixture = PreAdmissionBlockedVerificationReportsTests()
        self.text = self.fixture.report()

    def errors(self, text):
        return subject.draft_errors(text, artifact_path=self.PATH, role="verification")

    def root_variants(self):
        text = self.text.replace("docs/plumbrule/", "docs/")
        return (
            ("legacy", text, self.PATH),
            (
                "plumbrule",
                text.replace("docs/", "docs/plumbrule/"),
                self.PATH.replace("docs/", "docs/plumbrule/"),
            ),
            (
                "mixed historical provenance",
                text.replace(
                    f"`{identity('docs/impl-guides/fixture-impl-report.md')}`, `none`",
                    "`docs/plumbrule/impl-guides/fixture-impl-report.md`, "
                    f"`{identity('docs/impl-guides/prior-verify-report-20260926-2200.md')}`",
                ),
                self.PATH.replace("docs/", "docs/plumbrule/"),
            ),
        )

    def public_preflight(self, root, text, artifact_path):
        draft = root / "draft.md"
        draft.write_text(text, encoding="utf-8")
        done = subprocess.run(
            [
                sys.executable,
                str(Path(subject.__file__).with_name("round_close.py")),
                "preflight",
                "--root",
                str(root),
                "--draft",
                str(draft),
                "--artifact-path",
                artifact_path,
                "--role",
                "verification",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(text, draft.read_text(encoding="utf-8"))
        return done

    def test_canonical_report_passes_the_actual_public_preflight_command(self):
        from tests.test_report_content_contract_2 import (
            pre_admission_blocked_report_errors,
        )

        for name, text, artifact_path in self.root_variants():
            with self.subTest(layout=name), tempfile.TemporaryDirectory() as directory:
                self.assertEqual([], pre_admission_blocked_report_errors(text))
                self.assertEqual([], self.errors(text))
                root = Path(directory)
                done = self.public_preflight(root, text, artifact_path)
                self.assertEqual(0, done.returncode, done.stderr + done.stdout)
                result = json.loads(done.stdout)
                self.assertTrue(result["mechanically_valid"])
                self.assertEqual([], result["errors"])
                self.assertEqual([root / "draft.md"], list(root.iterdir()))

    def test_publication_reader_accepts_exact_staged_paths_in_both_roots(self):
        from tests.test_report_content_contract_2 import (
            _init_test_git_repository,
            _test_git,
        )

        for name, text, artifact_path in self.root_variants():
            with self.subTest(layout=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                head = _init_test_git_repository(root)
                text = text.replace(self.fixture.HEAD, head)
                path = root / artifact_path
                path.parent.mkdir(parents=True)
                path.write_text(text, encoding="utf-8")
                _test_git(root, "add", "--", artifact_path)

                def publication_result(root=root, artifact_path=artifact_path):
                    return subprocess.run(
                        [
                            sys.executable,
                            "-m",
                            "unittest",
                            "-v",
                            "tests.test_report_content_contract_2.BoundDispatchReportTests."
                            "test_new_verification_reports_bind_the_actual_dispatch",
                        ],
                        cwd=Path(subject.__file__).resolve().parents[1],
                        env={
                            **os.environ,
                            "LIFECYCLE_GATE_TARGET_ROOT": str(root),
                            "LIFECYCLE_GATE_STAGED_PATHS": json.dumps([artifact_path]),
                        },
                        capture_output=True,
                        text=True,
                        check=False,
                    )

                done = publication_result()
                self.assertEqual(0, done.returncode, done.stdout + done.stderr)
                self.assertIn("Ran 1 test", done.stderr)
                self.assertNotIn("skipped", done.stderr)
                self.assertEqual(text.encode("utf-8"), path.read_bytes())
                self.assertEqual(
                    text.strip(), _test_git(root, "show", f":{artifact_path}")
                )
                source = next(
                    line for line in text.splitlines() if line.startswith("- Source: ")
                )
                for mutated, error in (
                    (text.replace(source, source + ", `none`"), "Handoff Source"),
                    ("Extra preamble.\n" + text, "preamble"),
                ):
                    # The valid worktree copy cannot hide malformed staged bytes.
                    path.write_text(mutated, encoding="utf-8")
                    _test_git(root, "add", "--", artifact_path)
                    path.write_text(text, encoding="utf-8")
                    refused = publication_result()
                    self.assertEqual(1, refused.returncode, refused.stderr)
                    self.assertIn(error, refused.stderr)
                    self.assertNotIn("skipped", refused.stderr)

    def test_both_readers_refuse_malformed_source_tuples_and_author_mutations(self):
        from tests.test_report_content_contract_2 import (
            verification_admission_report_errors,
        )

        for name, text, artifact_path in self.root_variants():
            source = next(
                line for line in text.splitlines() if line.startswith("- Source: ")
            )
            members = source.removeprefix("- Source: ").split(", ")
            cases = {
                "missing member": source.rsplit(", ", 1)[0],
                "extra member": source + ", `none`",
                "unquoted member": source.replace(members[0], members[0].strip("`")),
                "wrong separator": source.replace(", ", "; "),
                "unseparated members": source.replace(", ", " "),
                "prose suffix": source + " — failed verifier",
                "foreign directory": source.replace("impl-guides/", "context/", 1),
                "parent alias": source.replace(
                    "impl-guides/", "impl-guides/../impl-guides/", 1
                ),
                "relative alias": source.replace("impl-guides/", "impl-guides/./", 1),
                "doubled separator": source.replace("impl-guides/", "impl-guides//", 1),
            }
            mutations = {
                label: text.replace(source, value) for label, value in cases.items()
            }
            mutations.update(
                {
                    "extra preamble": "An attempted verifier.\n" + text,
                    "extra moment field": text.replace(
                        "## Verification moment",
                        "## Verification moment\n- **Reviewer:** verifier",
                    ),
                    "noncanonical evidence": text.replace(
                        "- Evidence: `pre-admission-blocked-v1`",
                        "- Evidence: admission failed",
                    ),
                }
            )
            for label, mutated in mutations.items():
                with self.subTest(layout=name, mutation=label):
                    self.assertTrue(self.errors(mutated))
                    self.assertTrue(verification_admission_report_errors(mutated))
                    with tempfile.TemporaryDirectory() as directory:
                        done = self.public_preflight(
                            Path(directory), mutated, artifact_path
                        )
                        self.assertEqual(1, done.returncode, done.stdout + done.stderr)
                        self.assertFalse(json.loads(done.stdout)["mechanically_valid"])

    def test_published_and_editable_readers_reject_author_mutations(self):
        from tests.test_report_content_contract_2 import (
            verification_admission_report_errors,
        )

        marker = "- **Protected admission:** `pre-admission-blocked-v1`"
        source = "- Source: `docs/impl-guides/fixture.md`, `docs/impl-guides/fixture-impl-report.md`, `none`"
        cases = {
            "extra preamble": (
                "Provenance before the canonical title.\n" + self.text,
                "preamble",
            ),
            "extra moment": (
                self.text.replace(
                    marker,
                    marker + "\n- **Source guide:** `docs/impl-guides/fixture.md`",
                ),
                "noncanonical field",
            ),
            "handoff evidence": (
                self.text.replace(
                    "- Evidence: `pre-admission-blocked-v1`",
                    "- Evidence: permission denied in /private/tmp",
                ),
                "Handoff Evidence",
            ),
            "handoff source": (
                self.text.replace(source, source + " — failed verifier"),
                "Handoff Source",
            ),
            "duplicate marker": (
                self.text.replace(marker, marker + "\n" + marker),
                "exact Protected admission marker",
            ),
            "miscased marker": (
                self.text.replace(marker, marker.replace("Protected", "protected")),
                "exact Protected admission marker",
            ),
            "unknown coordinate": (
                self.text.replace("`accepted_model`", "`made_up`"),
                "unknown direct-admission key",
            ),
            "claimed verification": (
                self.text.replace("| not checked |", "| verified |", 1),
                "outcomes",
            ),
            "claimed probes": (
                self.text.replace(
                    "## Falsifiability samples",
                    "| P1 | IMPL-01 | x | y | cmd | match | test |\n\n## Falsifiability samples",
                ),
                "Probe results",
            ),
            "invented admission": (
                self.text.replace(
                    "## Handoff",
                    '```json\n{"schema":"direct-protected-admission-v2"}\n```\n\n## Handoff',
                ),
                "direct-admission JSON",
            ),
        }
        for name, (mutated, expected) in cases.items():
            with self.subTest(mutation=name):
                for reader in (self.errors, verification_admission_report_errors):
                    errors = reader(mutated)
                    self.assertTrue(any(expected in error for error in errors), errors)
        for replacement in (
            "`not-the-marker`",
            "> " + marker,
            "```text\n" + marker + "\n```",
        ):
            with self.subTest(malformed_marker=replacement):
                malformed = self.text.replace(marker, replacement)
                self.assertTrue(self.errors(malformed))
                self.assertTrue(verification_admission_report_errors(malformed))

    def test_shared_grammar_tables_match_the_published_skill_template(self):
        from tests.test_report_content_contract import (
            IMPL_VERIFY_SKILL,
            VERIFICATION_TEMPLATE_ANCHOR,
            mandated_report_columns,
        )
        from tools.pre_admission_report import TABLES

        for heading, columns in TABLES.items():
            self.assertEqual(
                mandated_report_columns(
                    IMPL_VERIFY_SKILL, VERIFICATION_TEMPLATE_ANCHOR, heading
                ),
                columns,
            )

    def test_preflight_refusal_publication_cannot_close_pending_cards(self):
        from tests.test_finding_guard import (
            CANONICAL_PRE_ADMISSION_FIXTURE,
            GUIDE,
            IMPLEMENTATION,
            SOURCE,
            VERIFIED,
        )

        text = CANONICAL_PRE_ADMISSION_FIXTURE.read_text(encoding="utf-8")
        for name, replacements in (
            ("legacy", {}),
            ("plumbrule", {"docs/": "docs/plumbrule/"}),
            (
                "mixed historical provenance",
                {
                    identity(
                        "docs/impl-guides/impl.md"
                    ): "docs/plumbrule/impl-guides/impl.md"
                },
            ),
        ):
            with self.subTest(layout=name), tempfile.TemporaryDirectory() as directory:

                def as_layout(value, replacements=replacements):
                    value = value.replace("docs/plumbrule/", "docs/")
                    for original, replacement in replacements.items():
                        value = value.replace(original, replacement)
                    return value

                self.assertEqual([], self.errors(as_layout(text)))
                root = Path(directory)
                for relative, content in {
                    identity("docs/audits/review.md"): SOURCE,
                    identity("docs/impl-guides/guide.md"): GUIDE,
                    identity("docs/impl-guides/impl.md"): IMPLEMENTATION,
                    self.PATH: text,
                }.items():
                    path = root / as_layout(relative)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(as_layout(content), encoding="utf-8")
                guard = subject._guard()
                analysis = guard.analyze(root)
                self.assertEqual([], analysis.errors)
                self.assertEqual(
                    {
                        identity("docs/audits/review.md#CR-01"),
                        identity("docs/audits/review.md#CR-02"),
                    },
                    {ref for _state, ref, _why in guard.open_findings(analysis)},
                )
                # Existing verified work stays closed after the refusal is published.
                prior = as_layout(
                    identity("docs/impl-guides/prior-verify-report-20260926-2200.md")
                )
                (root / prior).write_text(as_layout(VERIFIED), encoding="utf-8")
                analysis = guard.analyze(root)
                self.assertEqual([], analysis.errors)
                self.assertEqual([], guard.open_findings(analysis))


class ConfirmedByDraftTests(unittest.TestCase):
    """A decision draft names who confirmed it; history is never re-read for it."""

    PATH = "docs/audits/operator-decisions-20260101-1200.md"

    def refused(self, cell: str, root: Path | None = None) -> bool:
        draft = decision_report(
            "docs/audits/source.md#OP-01", "a" * 40, word="rejected"
        ).replace("operator, fixture session", cell)
        errors = subject.draft_errors(
            draft, artifact_path=self.PATH, role="source", root=root
        )
        return any("is confirmed by nobody" in error for error in errors)

    def test_each_supported_spelling_of_nobody_is_refused(self) -> None:
        for cell in (
            "-",
            "\u2013",
            "\u2014",
            "TBD",
            "pending",
            "n/a",
            "`N/A`",
            "'tbd'",
        ):
            with self.subTest(cell=cell):
                self.assertTrue(self.refused(cell))

    def test_every_other_text_passes(self) -> None:
        for cell in (
            "operator",
            "Ann Pending",
            "pending review by the operator",
            "n/a-team",
            "TBD Jones",
            "--",
        ):
            with self.subTest(cell=cell):
                self.assertFalse(self.refused(cell))


class LegacySupersessionDraftTests(unittest.TestCase):
    def test_spa_wording_remains_refused_in_a_draft(self) -> None:
        guide = "docs/impl-guides/g-impl-guide-20261016-0504.md"
        predecessor = (
            "docs/impl-guides/g-impl-guide-20261016-0504-impl-report-20261015-1928.md"
        )
        report = (
            "docs/impl-guides/g-impl-guide-20261016-0504-impl-report-20261016-1223.md"
        )
        text = (
            f"# Implementation\n\n**Source:** `{guide}`, `none`\n"
            "**Delivery round:** 1 of 10\n\n## Summary\n- x\n\n"
            "## Superseded report\n\n"
            f"Supersede ONLY the actual committed P1 report: {predecessor}, "
            f"commit {'0' * 40}, SHA-256 {'1' * 64}.\n\n"
            f"## Handoff\n- Source: `{guide}`\n- Scope: `{guide}#IMPL-1`\n"
            "- State: implemented\n- Evidence: fixture\n- Next: none\n"
        )

        errors = subject.draft_errors(text, artifact_path=report, role="implementation")

        self.assertIn(
            "Superseded report section needs exactly one This report supersedes <path> sentence",
            errors,
        )


class VerificationIVSeverityPreflightTests(unittest.TestCase):
    """v86 IV-01: preflight refuses the IV Severity cell resume later refuses."""

    def draft(self, severity):
        from tests.test_round_close import MechanicalReportDraftTests

        facts = MechanicalReportDraftTests().facts()
        path = MechanicalReportDraftTests.REPORT_PATH
        facts["sections"] = {
            **facts["sections"],
            "Findings": (
                "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| IV-01 | Fixture drift | {severity} | holistic | `fixture.txt` | "
                "The fixture output is stale. Reach: pipeline; trigger: fixture "
                "reading; evidence: fixture | Refresh the fixture output. |\n"
            ),
            "Expected effects": (
                "| Finding | Observable | Read how | Value at emission |\n"
                "|---|---|---|---|\n"
                f"| `{path}#IV-01` | fixture output | "
                "`python3 -c \"print('fixture')\"` | stale |\n"
            ),
        }
        return subject.render_draft(facts, artifact_path=path)

    def test_an_unclassifiable_iv_severity_cell_is_refused_before_publication(self):
        self.assertIn("| IV-01 | Fixture drift | 💡 low |", self.draft("💡 low"))
        with self.assertRaises(subject.DraftError) as raised:
            self.draft("⚠️ high")
        self.assertEqual(
            f"resume: {identity('docs/impl-guides/fixture-verify-report.md')}#IV-01 Severity cell "
            "'⚠️ high' is not critical, medium or low"
            f"; {next_step(subject.DRAFT_COMMAND)}",
            str(raised.exception),
        )


class ProbePayloadPreflightTests(unittest.TestCase):
    """v119 CR-03: preflight refuses the Probe results payloads the staged gate refuses."""

    COLUMNS = (
        "Probe",
        "Card",
        "Target",
        "Payload (old → new)",
        "Command",
        "Verdict",
        "Reddened (set difference)",
    )

    def draft(self, payload: str) -> str:
        from tests.test_round_close import MechanicalReportDraftTests

        facts = MechanicalReportDraftTests().facts()
        facts["sections"]["Probe results"] = {
            "columns": list(self.COLUMNS),
            "rows": [
                [
                    "`PROBE-01`",
                    f"`{MechanicalReportDraftTests.GUIDE}#IMPL-1`",
                    "`src/a.py`",
                    payload,
                    "`python3 scratch_workspace.py run-probes`",
                    "match",
                    "`test_a`",
                ]
            ],
        }
        return subject.render_draft(
            facts, artifact_path=MechanicalReportDraftTests.REPORT_PATH
        )

    def test_a_payload_the_gate_refuses_is_refused_before_publication(self) -> None:
        # 2026-11-27, gu re-measurement 2: preflight admitted 15 payload cells written
        # with the stdlib defaults (`=` kept, non-ASCII escaped), and the staged gate
        # refused them, so the protected verifier ran again.
        from tests import test_report_content_contract_2 as gate

        def values(old: str, new: str) -> dict[str, str]:
            return {
                "after": "",
                "before": "",
                "new": new,
                "old": old,
                "target": "src/a.py",
            }

        def stdlib_cell(payload: dict[str, str]) -> str:
            raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
            return f"`probe-payload:v1:{base64.urlsafe_b64encode(raw).decode()}`"

        refusals = []
        for payload in (values("return 1\n", "return 0\n"), values("x —\n", "y\n")):
            with self.assertRaises(subject.DraftError) as raised:
                self.draft(stdlib_cell(payload))
            refusals.append(str(raised.exception))
        canonical = gate.encode_probe_payload(
            gate.ProbePayloadEvidence(**values("x —\n", "y\n"))
        )
        self.assertEqual(
            (
                refusals,
                subject.probe_payload_errors(self.draft(f"`{canonical}`")),
                gate.decode_probe_payload is subject.decode_probe_payload,
            ),
            (
                [
                    # One tail (OP-03): the draft's command replaces the row's own.
                    "Probe results row 1: payload suffix is not unpadded base64url"
                    f"; {next_step(subject.DRAFT_COMMAND)}",
                    "Probe results row 1: payload JSON/base64url is not in its one "
                    f"canonical form; {next_step(subject.DRAFT_COMMAND)}",
                ],
                [],
                True,
            ),
        )


class CardCellReaderPreflightTests(unittest.TestCase):
    """v131 CR-01: preflight refuses the card Evidence cells the staged gate refuses."""

    GUIDE_TEXT = (
        "### IMPL-1: fixture\n\n#### Reading at guide time\n\n"
        "Lead: `python3 -c \"print({'tool': True, 'rows': 1})\"`\n\n"
        "#### What to do\n\n1. Fixture.\n"
    )
    REFUSAL = (
        "docs/impl-guides/guide.md#IMPL-1: mapping output 1 disagrees with the guide "
        "reading's complete key set; missing ['rows'], unexpected []"
    )

    def repository(self, *, on_boundary: bool) -> tuple[Path, str]:
        """A synthetic guide in a repository on (or off) the report-cell boundary."""
        directory = tempfile.TemporaryDirectory(prefix="card-cell-preflight-")
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)

        def git(*args: str) -> str:
            return subprocess.run(
                ["git", "-C", str(root), *args],
                check=True,
                capture_output=True,
                text=True,
                input="",
            ).stdout.strip()

        toolkit = Path(__file__).resolve().parents[1]
        common = subprocess.run(
            ["git", "-C", str(toolkit), "rev-parse", "--path-format=absolute"]
            + ["--git-common-dir"],
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        git("init", "-q")
        parents: list[str] = []
        if on_boundary:
            known = subprocess.run(
                [
                    "git",
                    "-C",
                    str(toolkit),
                    "cat-file",
                    "-e",
                    f"{subject.REPORT_CELL_RULE_COMMIT}^{{commit}}",
                ],
                capture_output=True,
                check=False,
            )
            if known.returncode != 0 or not common:
                self.skipTest(
                    f"{subject.REPORT_CELL_RULE_COMMIT} does not resolve in this checkout"
                )
            alternates = root / ".git" / "objects" / "info" / "alternates"
            alternates.write_text(f"{common}/objects\n", encoding="utf-8")
            parents = ["-p", subject.REPORT_CELL_RULE_COMMIT]
        guide = root / "docs/impl-guides" / "guide.md"
        guide.parent.mkdir(parents=True)
        guide.write_text(self.GUIDE_TEXT, encoding="utf-8")
        # The readers take an uncommitted guide from the work tree; HEAD only places
        # the repository on (or off) the boundary, so it commits an empty tree.
        tree = git("write-tree")
        head = git(
            "-c",
            "user.name=fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "commit-tree",
            tree,
            *parents,
            "-m",
            "fixture",
        )
        git("update-ref", "HEAD", head)
        return root, head

    def draft(self, head: str, lead: str) -> str:
        from tests.test_round_close import MechanicalReportDraftTests

        facts = MechanicalReportDraftTests().facts()
        facts["sections"]["Verification moment"]["fields"]["Commit"] = f"`{head}`"
        for row in facts["sections"]["Global checks"]["rows"][:2]:
            row[2] += f"; `{head}`"
        facts["sections"]["Card verification"]["rows"][0][2] = (
            f"read at `{head[:12]}`: lead `{lead}`"
        )
        return subject.render_draft(
            facts, artifact_path=MechanicalReportDraftTests.REPORT_PATH
        )

    def preflight(self, text: str, root: Path) -> list[str]:
        from tests.test_round_close import MechanicalReportDraftTests

        return subject.draft_errors(
            text,
            artifact_path=MechanicalReportDraftTests.REPORT_PATH,
            role="verification",
            root=root,
        )

    def test_a_cell_the_staged_readers_refuse_is_refused_before_publication(
        self,
    ) -> None:
        from tests import test_report_content_contract as cells
        from tests import test_report_content_contract_2 as gate

        root, head = self.repository(on_boundary=True)
        partial = self.draft(head, "{'tool': True}")
        whole = self.draft(head, "{'tool': True, 'rows': 1}")
        self.assertEqual(
            (
                gate._prospective_report_cell_violations(
                    partial, record=None, root=root
                ),
                cells.card_result_reading_errors(partial, root=root),
                subject.card_cell_reader_errors(partial, root=root),
                self.preflight(partial, root),
                self.preflight(whole, root),
            ),
            ([self.REFUSAL], [self.REFUSAL], [self.REFUSAL], [self.REFUSAL], []),
        )

    def test_a_target_the_rule_boundary_never_reached_runs_no_cell_reader(
        self,
    ) -> None:
        # The staged gate skips there too: its corpus boundary does not resolve.
        root, head = self.repository(on_boundary=False)
        self.assertEqual(
            subject.card_cell_reader_errors(self.draft(head, "{'tool': 1}"), root=root),
            [],
        )

    def test_a_reader_child_that_does_not_answer_fails_closed(self) -> None:
        unchecked = [
            "the staged card-cell readers did not run, so this draft is unchecked"
        ]
        known = subprocess.CompletedProcess([], 0, stdout=b"", stderr=b"")
        failed = subprocess.CompletedProcess([], 1, stdout="", stderr="ImportError")
        timeout = subprocess.TimeoutExpired(cmd="python3", timeout=300)
        readings = []
        for child in (failed, timeout):
            with patch.object(subject.subprocess, "run", side_effect=[known, child]):
                readings.append(subject.card_cell_reader_errors("x", root=Path(".")))
        self.assertEqual(readings, [unchecked, unchecked])

    def test_the_preflight_cli_runs_the_readers_in_script_mode(self) -> None:
        from tests.test_round_close import MechanicalReportDraftTests

        toolkit = Path(__file__).resolve().parents[1]
        root, head = self.repository(on_boundary=True)
        draft = root.parent / f"{root.name}-draft.md"
        self.addCleanup(draft.unlink, missing_ok=True)
        draft.write_text(self.draft(head, "{'tool': True}"), encoding="utf-8")
        environment = dict(os.environ)
        kept = [
            entry
            for entry in environment.get("PYTHONPATH", "").split(os.pathsep)
            if entry and Path(entry).resolve() != toolkit
        ]
        environment["PYTHONPATH"] = os.pathsep.join(kept)
        done = subprocess.run(
            [sys.executable, str(toolkit / "tools" / "round_close.py"), "preflight"]
            + ["--root", str(root), "--draft", str(draft), "--role", "verification"]
            + ["--artifact-path", MechanicalReportDraftTests.REPORT_PATH],
            capture_output=True,
            text=True,
            cwd=root,
            env=environment,
            check=False,
        )
        self.assertEqual(
            (done.returncode, json.loads(done.stdout)["errors"]),
            (1, [self.REFUSAL, ADMISSION_REFUSAL]),
        )


class StagedGateDryRunTests(unittest.TestCase):
    """v146 CR-01: preflight can run the staged role gate itself, before publication."""

    ARTIFACT = "docs/impl-guides/g-verify-report-20261129-2359.md"
    TRANSCRIPT = (
        "Ran 21 tests in 0.4s\n\nOK\n"
        "======================================================================\n"
        "FAIL: test_rows (tests.test_x.ProbeTests.test_rows) (report='d.md')\n"
        "----------------------------------------------------------------------\n"
        "Traceback (most recent call last):\n"
        '  File "t.py", line 1, in test_rows\n'
        "AssertionError: Lists differ: [['P1']] != []\n"
        "======================================================================\n"
        "ERROR: test_class (tests.test_y.ClassTests.test_class)\n"
        "----------------------------------------------------------------------\n"
        "Traceback (most recent call last):\n"
        "KeyError: 'IV-01'\n"
        "----------------------------------------------------------------------\n"
        "Ran 9 tests in 0.1s\n\nFAILED (failures=1, errors=1)\n"
    )

    def repository(self) -> Path:
        directory = tempfile.TemporaryDirectory(prefix="staged-gate-target-")
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        for args in (
            ("init", "-q"),
            ("config", "user.email", "fixture@example.invalid"),
            ("config", "user.name", "fixture"),
        ):
            subprocess.run(["git", "-C", str(root), *args], check=True)
        (root / "README.md").write_text("fixture\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", "README.md"], check=True)
        subprocess.run(
            ["git", "-C", str(root), "commit", "-q", "-m", "fixture"], check=True
        )
        return root

    def test_the_draft_is_staged_in_a_disposable_clone_and_the_target_is_untouched(
        self,
    ) -> None:
        root = self.repository()
        head = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        seen: dict[str, Any] = {}

        def gate(argv, *, cwd, env):
            clone = Path(argv[argv.index("--root") + 1])

            def read(*args: str) -> str:
                return subprocess.run(
                    ["git", "-C", str(clone), *args],
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout

            seen.update(
                argv=list(argv),
                cwd=cwd,
                clone=clone,
                inherited=sorted(set(subject.STAGED_GATE_INHERITED) & set(env)),
                staged=read("diff", "--cached", "--name-only").split(),
                blob=read("show", f":{self.ARTIFACT}"),
                head=read("rev-parse", "HEAD").strip(),
            )
            return subprocess.CompletedProcess(argv, 0, stdout="OK\n", stderr="")

        toolkit = Path(__file__).resolve().parents[1]
        selector = dict.fromkeys(subject.STAGED_GATE_INHERITED, "outer")
        with (
            patch.dict(os.environ, selector),
            patch.object(subject, "_run_staged_gate", side_effect=gate),
        ):
            errors = subject.staged_gate_errors(
                "# draft\n", root=root, artifact_path=self.ARTIFACT
            )
        clone = seen.pop("clone")
        self.assertEqual(
            (errors, seen),
            (
                [],
                {
                    "argv": [
                        sys.executable,
                        str(toolkit / "tools" / "lifecycle_gate_dispatch.py"),
                        "--root",
                        str(clone),
                        "--path",
                        self.ARTIFACT,
                        "--execute",
                    ],
                    "cwd": toolkit,
                    "inherited": [],
                    "staged": [self.ARTIFACT],
                    "blob": "# draft\n",
                    "head": head,
                },
            ),
        )
        status = subprocess.run(
            ["git", "-C", str(root), "status", "--porcelain"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        self.assertEqual((status, clone.exists()), ("", False))

    def test_a_refusing_gate_names_each_failing_test_and_its_error(self) -> None:
        root = self.repository()
        refused = subprocess.CompletedProcess([], 1, stdout=self.TRANSCRIPT, stderr="")
        with patch.object(subject, "_run_staged_gate", return_value=refused):
            errors = subject.staged_gate_errors(
                "# draft\n", root=root, artifact_path=self.ARTIFACT
            )
        self.assertEqual(
            errors,
            [
                "staged role gate FAIL: test_rows (tests.test_x.ProbeTests.test_rows) "
                "(report='d.md'): AssertionError: Lists differ: [['P1']] != []",
                "staged role gate ERROR: test_class "
                "(tests.test_y.ClassTests.test_class): KeyError: 'IV-01'",
            ],
        )

    def test_a_gate_that_does_not_answer_or_refuses_without_a_test_fails_closed(
        self,
    ) -> None:
        root = self.repository()
        readings = []
        for outcome in (
            subprocess.TimeoutExpired(cmd="dispatch", timeout=1),
            subprocess.CompletedProcess([], 2, stdout="", stderr="refused: foreign\n"),
        ):
            with patch.object(subject, "_run_staged_gate", side_effect=[outcome]):
                readings.append(
                    subject.staged_gate_errors(
                        "# draft\n", root=root, artifact_path=self.ARTIFACT
                    )
                )
        self.assertEqual(
            readings,
            [
                [
                    "the staged role gate did not run, so this draft is unchecked: "
                    "Command 'dispatch' timed out after 1 seconds"
                ],
                ["staged role gate refused this draft (exit 2): refused: foreign"],
            ],
        )
        self.assertEqual(
            subject.staged_gate_errors("x", root=root, artifact_path="../escape.md"),
            ["staged gate dry run refuses the artifact path '../escape.md'"],
        )

    def test_the_preflight_cli_runs_the_gate_only_when_asked(self) -> None:
        from tests.test_round_close import drive

        root = self.repository()
        draft = root.parent / f"{root.name}-draft.md"
        self.addCleanup(draft.unlink, missing_ok=True)
        draft.write_text("# draft\n", encoding="utf-8")
        argv = ("preflight", "--root", str(root), "--draft", str(draft))
        argv += ("--artifact-path", self.ARTIFACT, "--role", "verification")
        calls = []

        def refusal(text, *, root, artifact_path):
            calls.append((text, artifact_path))
            return ["staged role gate FAIL: t (m.C.t): AssertionError: x"]

        with patch.object(subject, "staged_gate_errors", side_effect=refusal):
            plain = json.loads(drive(*argv)[1])["errors"]
            gated = json.loads(drive(*argv, "--staged-gate")[1])["errors"]
        self.assertEqual(
            (calls, gated[len(plain) :], plain == gated[: len(plain)]),
            (
                [("# draft\n", self.ARTIFACT)],
                ["staged role gate FAIL: t (m.C.t): AssertionError: x"],
                True,
            ),
        )


class StagedGateProducerRouteTests(unittest.TestCase):
    """G-399 (v147 CR-01): every report producer's route runs the dry run."""

    def test_implementation_signing_refuses_a_failed_staged_gate(self) -> None:
        from tests.test_round_close import RoundCloseReportCommandTests
        from tools import attempt_identity, report_kit

        fixture = RoundCloseReportCommandTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        kit = fixture.directory
        facts = fixture.facts()
        (kit / attempt_identity.LAUNCH_INPUTS_NAME).write_text(
            json.dumps({"root": str(fixture.root)})
        )
        (kit / "artifact-path.txt").write_text(fixture.artifact_path)
        (kit / "facts-draft.json").write_text(json.dumps(facts))
        (kit / "judgment.json").write_text("{}")
        (kit / "diff.json").write_text("null")
        (kit / "required-readings.json").write_text("[]")
        refusal = "staged role gate refused the draft"
        with (
            patch.object(subject, "staged_gate_errors", return_value=[refusal]) as gate,
            self.assertRaisesRegex(ValueError, refusal),
        ):
            report_kit.sign(kit)
        gate.assert_called_once_with(
            fixture.render(facts),
            root=fixture.root,
            artifact_path=fixture.artifact_path,
        )
        self.assertFalse((kit / "facts-signed.json").exists())

    def test_judgment_producer_instructions_name_the_staged_gate(self) -> None:
        from tools import wave_driver

        self.assertEqual(
            [
                "preflight --role verification --staged-gate"
                in wave_driver.VERIFY_PUBLICATION,
                "TMPDIR set to verifier_scratch" in wave_driver.VERIFY_PUBLICATION,
                "preflight --role outcome --staged-gate"
                in wave_driver.OUTCOME_PUBLICATION,
                "TMPDIR set to outcome_scratch" in wave_driver.OUTCOME_PUBLICATION,
            ],
            [True] * 4,
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_producer_reference_runs_the_last_preflight_with_the_staged_gate(
        self,
    ) -> None:
        root = Path(__file__).resolve().parents[1]
        reference = (root / "references" / "report-draft-preflight.md").read_text(
            encoding="utf-8"
        )
        commands = [
            line
            for line in reference.splitlines()
            if line.startswith(
                "python3 <resolved-toolkit>/tools/round_close.py preflight"
            )
            and "--before-verifier" not in line
        ]
        self.assertEqual(
            [command.endswith("--staged-gate") for command in commands],
            [False, True, True],
        )


class ProbeBatchReferenceTests(unittest.TestCase):
    """v128 CR-01: a batch row cites its own spec of the one declared batch run.

    A protected verifier ran 98 probes in one 13-spec batch (2,015 s), then ran them
    all again per card (1,801 s) only because each row's Command cell had to repeat
    the batch's 13 `--spec` arguments: 134,064 B of the 335,855 B draft. The call is
    now declared once and each row cites it, while preflight and the staged gate
    still refuse a row bound to no declared run.
    """

    SPEC = ".plumbrule/verifier-specs/impl-{:02d}.json"
    BATCH = "Probe batch `batch-1`: `python3 /t/references/scratch_workspace.py run-probes {specs} --json`"

    def readings(
        self, commands: list[str], prose: str = ""
    ) -> tuple[list[str], list[str]]:
        from tests import test_report_content_contract_2 as gate
        from tests.test_round_close import MechanicalReportDraftTests

        payload = subject.encode_probe_payload(
            subject.ProbePayloadEvidence(
                after="",
                before="",
                new="return 0\n",
                old="return 1\n",
                target="src/a.py",
            )
        )
        header = "| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |"
        rows = [
            f"| `P-{n}` | `{MechanicalReportDraftTests.GUIDE}#IMPL-1` | `src/a.py` | "
            f"`{payload}` | `{command}` | match | `test_a` |"
            for n, command in enumerate(commands, start=1)
        ]
        facts = MechanicalReportDraftTests().facts()
        facts["sections"]["Probe results"] = "\n".join(
            [prose, "", header, "|" + "---|" * 7, *rows]
        ).strip()
        with patch.object(subject, "draft_errors", lambda *_args, **_kwargs: []):
            text = subject.render_draft(
                facts, artifact_path=MechanicalReportDraftTests.REPORT_PATH
            )
        preflight = subject.draft_errors(
            text,
            artifact_path=MechanicalReportDraftTests.REPORT_PATH,
            role="verification",
        )
        staged = gate.report_payload_violations(
            text, "verification", blob_reader=lambda *_args: b"def f():\n    return 1\n"
        )
        return preflight, staged

    def batch(self, *numbers: int) -> str:
        return self.BATCH.format(
            specs=" ".join(f"--spec {self.SPEC.format(n)}" for n in numbers)
        )

    def cite(self, number: int) -> str:
        return f"batch-1 --spec {self.SPEC.format(number)}"

    def test_a_row_citing_its_spec_of_the_declared_batch_passes_both_readers(
        self,
    ) -> None:
        self.assertEqual(
            self.readings([self.cite(1), self.cite(2)], self.batch(1, 2)), ([], [])
        )

    def test_a_row_bound_to_no_declared_run_refuses_in_both_readers(self) -> None:
        foreign = [
            f"Probe results row 2: {self.SPEC.format(3)} is no --spec of a declared "
            "Probe batch batch-1"
        ]
        undeclared = [
            f"Probe results row 1: {self.SPEC.format(1)} is no --spec of a declared "
            "Probe batch batch-1"
        ]
        self.assertEqual(
            (
                self.readings([self.cite(1), self.cite(3)], self.batch(1, 2)),
                self.readings([self.cite(1)]),
            ),
            ((foreign, foreign), (undeclared, undeclared)),
        )

    def test_a_declaration_that_is_no_single_run_probes_call_refuses(self) -> None:
        refusal = ["Probe batch batch-1: one `run-probes … --json` call each"]
        inner = (
            f"Probe batch `batch-1`: `python3 -m unittest --spec {self.SPEC.format(1)}`"
        )
        unbounded = self.batch(1).replace(" --json`", "`")
        twice = f"{self.batch(1)}\n\n{self.batch(1)}"
        self.assertEqual(
            [
                self.readings([self.cite(1)], prose)
                for prose in (inner, unbounded, twice)
            ],
            [(refusal, refusal)] * 3,
        )

    def test_a_command_cell_in_any_other_form_is_left_unread(self) -> None:
        full = self.batch(1, 2).split(": ", 1)[1].strip("`")
        single = full.replace(f" --spec {self.SPEC.format(2)}", "")
        self.assertEqual(
            [self.readings([command] * 2) for command in (full, single, "echo x")],
            [([], [])] * 3,
        )

    def test_the_verification_template_names_the_form_the_reader_admits(self) -> None:
        text = (
            Path(__file__).resolve().parents[1] / "impl-verify" / "SKILL.md"
        ).read_text(encoding="utf-8")
        section = text.rsplit("## Probe results", 1)[1].split("\n## ", 1)[0]
        prose = " ".join(
            line for line in section.splitlines() if not line.startswith("|")
        )
        declared = subject.re.search(r"``(Probe batch `batch-1`: `<call>`) ``", prose)
        cited = subject.re.search(r"`(batch-1 --spec <spec>)`", prose)
        assert declared is not None and cited is not None
        call = self.batch(7).split(": ", 1)[1].strip("`")
        self.assertEqual(
            self.readings(
                [cited[1].replace("<spec>", self.SPEC.format(7))],
                declared[1].replace("<call>", call),
            ),
            ([], []),
        )
        self.assertEqual(
            [s.strip() for s in prose.split(".") if "re-run" in s],
            ["Never re-run to shorten a row"],
        )


class CriticalPathReportPreflightTests(unittest.TestCase):
    GUIDE = "docs/impl-guides/guide.md"
    VERIFICATION = "docs/impl-guides/verify.md"
    OUTCOME = "docs/audits/outcome.md"

    def repository(self) -> Path:
        return StagedGateDryRunTests.repository(self)

    def git(self, root: Path, *args: str) -> str:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def write(self, root: Path, relative: str, text: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def guide(self, source: str = "docs/audits/source.md#OP-01") -> str:
        return (
            "# Guide\n\n## Cards\n\n### IMPL-1: fixture\n\n"
            f"**Source:** `{source}`\n\n**Wave:** 1\n\n"
            "**Critical business path:** invoice; class: A — preserves the export; "
            "risk: low; callers: app/export.py:88 (form); narrowing: no\n\n"
            "#### Definition of Done\n- [ ] exercised in the running app: case S15\n"
        )

    def verification(self, recommendation: str) -> str:
        return (
            "# Verification report\n\n"
            f"**Source:** `{self.GUIDE}`, `docs/impl-guides/implementation.md`, `none`\n\n"
            "## Critical path exercise\n"
            "| Card | Critical business path | Risk | Exercised by | State |\n"
            "|---|---|---|---|---|\n"
            f"| `{self.GUIDE}#IMPL-1` | invoice | low | tests/test_export.py | "
            "unit level only — critical path not exercised |\n\n"
            "## Recommendation\n\n"
            f"{recommendation}\n\n"
            "## Handoff\n- Source: none\n- Scope: none\n- State: verified\n"
            "- Evidence: independent reading\n- Next: none\n"
        )

    def outcome(self, measured_in: str = "stubs only") -> str:
        return (
            "# Outcome report\n\n## Review moment\n\n"
            f"**Guide:** `{self.GUIDE}`\n\n"
            "## Measurements\n"
            "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
            "|---|---|---|---|---|---|\n"
            "| `docs/audits/source.md#OP-01` | achieved | export status | 400 | 200 | lane S15 |\n\n"
            "## Running-app coverage\n"
            "| Critical business path | Cards | Measured in | Evidence |\n"
            "|---|---|---|---|\n"
            f"| invoice | IMPL-1 | {measured_in} | tests/test_export.py |\n\n"
            "## Handoff\n- State: reviewed\n- Evidence: independent reading\n- Next: none\n"
        )

    @staticmethod
    def critical_path_errors(errors: list[str]) -> list[str]:
        return [
            error
            for error in errors
            if "critical path exercise" in error
            or "unit-level-only row" in error
            or "critical business path" in error
            or "running-app coverage" in error
        ]

    def test_verification_draft_reads_guide_and_history_stays_immutable(self) -> None:
        root = self.repository()
        self.write(root, self.GUIDE, self.guide())
        self.git(root, "add", "--", self.GUIDE)
        self.git(root, "commit", "-qm", "guide")
        report = self.verification("✅ **Implementation complete**: unit tests pass")
        errors = subject.draft_errors(
            report,
            artifact_path=self.VERIFICATION,
            role="verification",
            root=root,
        )
        self.assertEqual(
            self.critical_path_errors(errors),
            [
                "IMPL-1: unit-level-only row lacks the distinct recommendation verdict",
                "IMPL-1: unit-level-only row cannot claim Implementation complete",
            ],
        )
        admitted = self.verification(
            "⚠️ **Verified at unit level only — critical path not exercised**: IMPL-1"
        )
        self.assertEqual(
            self.critical_path_errors(
                subject.draft_errors(
                    admitted,
                    artifact_path=self.VERIFICATION,
                    role="verification",
                    root=root,
                )
            ),
            [],
        )
        self.write(root, self.VERIFICATION, report)
        self.git(root, "add", "--", self.VERIFICATION)
        self.git(root, "commit", "-qm", "historical verification")
        self.assertEqual(
            subject._guard()._committed_history(root, self.VERIFICATION), True
        )
        self.assertEqual(
            self.critical_path_errors(
                subject.draft_errors(
                    report,
                    artifact_path=self.VERIFICATION,
                    role="verification",
                    root=root,
                )
            ),
            [],
        )

    def test_outcome_draft_reads_guide_and_refuses_achieved_stubs(self) -> None:
        root = self.repository()
        self.write(root, self.GUIDE, self.guide())
        self.git(root, "add", "--", self.GUIDE)
        self.git(root, "commit", "-qm", "guide")
        report = self.outcome()
        errors = subject.draft_errors(
            report,
            artifact_path=self.OUTCOME,
            role="outcome",
            root=root,
        )
        self.assertEqual(
            self.critical_path_errors(errors),
            [
                "docs/audits/source.md#OP-01: achieved critical business path 'invoice' has no running app coverage"
            ],
        )
        self.assertEqual(
            self.critical_path_errors(
                subject.draft_errors(
                    self.outcome("running app"),
                    artifact_path=self.OUTCOME,
                    role="outcome",
                    root=root,
                )
            ),
            [],
        )


class RefusalRouteTests(unittest.TestCase):
    """OP-03 (IMPL-17): a draft refusal ends with its lawful next step."""

    def test_every_toolkit_route_names_the_resolved_toolkit(self) -> None:
        # v164 CR-01: a consumer cannot run a target-relative `python3 tools/…`.
        routes = {
            name: value
            for name, value in vars(subject).items()
            if name.endswith("_COMMAND") and isinstance(value, str)
        }
        self.assertEqual(
            sorted(routes),
            [
                "ADMISSION_ENVELOPE_COMMAND",
                "BEFORE_VERIFIER_COMMAND",
                "COST_RECEIPT_COMMAND",
                "DRAFT_COMMAND",
                "PREFLIGHT_COMMAND",
            ],
        )
        self.assertEqual(
            [
                name
                for name, value in sorted(routes.items())
                if not value.startswith(
                    "python3 <resolved-toolkit>/tools/round_close.py "
                )
            ],
            [],
        )

    def test_a_bare_source_names_the_one_form_the_reader_accepts(self) -> None:
        with self.assertRaises(subject.DraftError) as caught:
            subject._tuple("docs/impl-guides/g.md, none")
        self.assertEqual(
            str(caught.exception),
            "Source must be an exact comma-separated tuple of code spans; the "
            "reader accepts one line, `**Source:** `<path>`, `<path>``; Next: "
            "python3 <resolved-toolkit>/tools/round_close.py preflight --draft <draft> "
            "--artifact-path <artifact-path> --role <role>",
        )

    def test_a_cost_receipt_refusal_names_the_cost_receipt_command(self) -> None:
        with self.assertRaises(subject.DraftError) as caught:
            subject.bind_cost_receipt("draft\n", artifact_path="r.md", cost={})
        self.assertEqual(
            str(caught.exception),
            "cost requires runtime artifact_commit, events, local and optional "
            f"native; {next_step(subject.COST_RECEIPT_COMMAND)}",
        )

    def test_a_wrapped_refusal_keeps_one_tail_the_wrappers_command(self) -> None:
        # OP-03's single-tail rule: an inner refusal's own tail under a wrapper
        # that names a command leaves exactly one tail, the wrapper's, at the end.
        inner = f"receipt refused; {next_step('python3 tools/inner.py')}"
        with (
            patch.object(
                subject,
                "produce_runtime_cost_receipt",
                side_effect=subject.RuntimeCostReceiptError(inner),
            ),
            self.assertRaises(subject.DraftError) as caught,
        ):
            subject.bind_cost_receipt(
                "# Report\n\n## Handoff\n",
                artifact_path="r.md",
                cost={"artifact_commit": "a", "events": [], "local": {}},
            )
        self.assertEqual(
            str(caught.exception),
            f"receipt refused; {next_step(subject.COST_RECEIPT_COMMAND)}",
        )
        # A wrapper that would add only the "none" form keeps the inner command.
        self.assertEqual(untail(inner), ("receipt refused", "python3 tools/inner.py"))


class DodReadingPreflightTests(unittest.TestCase):
    GUIDE = """# Guide

## Cards

### IMPL-11: fixture

#### Definition of Done
A note before the checklist.
- [ ] direct reading: `python3 -c "print('direct')"`
- [ ] wrapped check
  reading: ``printf `wrapped` ``
- [ ] judgment: manual review
- [ ] unmarked criterion
- [ ] malformed reading: plain text
- [ ] unclosed reading: `echo "unfinished"

### IMPL-12: next card

#### Definition of Done
- [ ] final reading: `echo "last"`

### IMPL-13: empty checklist

#### Definition of Done

#### Edge cases
None.
"""

    def test_commands_keep_card_order_and_read_wrapped_longer_fences(self) -> None:
        self.assertEqual(
            [
                ("IMPL-11", "python3 -c \"print('direct')\""),
                ("IMPL-11", "printf `wrapped`"),
                ("IMPL-12", 'echo "last"'),
            ],
            subject.dod_readings(self.GUIDE),
        )

    def test_unmarked_and_malformed_bullets_name_the_card_and_bullet(self) -> None:
        errors = subject.dod_reading_errors(self.GUIDE)
        self.assertEqual(len(errors), 3)
        self.assertIn("IMPL-11: Definition of Done bullet 4", errors[0])
        self.assertIn("unmarked criterion", errors[0])
        self.assertIn("IMPL-11: Definition of Done bullet 5", errors[1])
        self.assertIn("malformed reading", errors[1])
        self.assertIn("IMPL-11: Definition of Done bullet 6", errors[2])
        self.assertIn("unclosed reading", errors[2])

    def test_non_checkbox_sibling_does_not_supply_a_reading(self) -> None:
        guide = """# Guide

## Cards

### IMPL-11: fixture

#### Definition of Done
- [ ] missing reading
- unrelated note: `reading: false`
- [ ] reading: `true`
"""
        self.assertEqual(
            [
                "IMPL-11: Definition of Done bullet 1 (missing reading) has "
                "neither a backticked reading command nor a `judgment:` mark"
            ],
            subject.dod_reading_errors(guide),
        )
        self.assertEqual([("IMPL-11", "true")], subject.dod_readings(guide))
