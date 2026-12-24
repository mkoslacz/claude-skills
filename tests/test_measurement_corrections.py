"""Carry adjudicated readers without reviving asystent-2's rejected criteria."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from tests.claude_model_fixture import evidence as model_evidence
from unittest.mock import patch

from tests import test_protected_runtime_record as protected_fixtures
from tools import round_evidence as evidence
from tools import round_close
from tools import report_preflight
from tools.lifecycle_paths import canonical_ref
from tools.protected_runtime_record import produce_record
from tools.reader_adjudications import (
    bound_source_reports,
    reader_adjudication_errors,
)
from tools.refusal_route import next_step


class MeasurementCorrectionTests(unittest.TestCase):
    SOURCE = "docs/audits/operator-findings.md"
    ORIGINAL = "docs/impl-guides/alpha-impl-guide.md"
    ADJUDICATION = "docs/impl-guides/alpha-verify-report-1.md"
    CORRECTION = "docs/impl-guides/reader-impl-guide.md"
    VERIFIED = "docs/impl-guides/reader-verify-report.md"
    SUCCESSOR = "docs/impl-guides/recovery-impl-guide.md"
    CASES = (
        (
            "OP-54",
            "IMPL-78",
            "IV-04",
            "IMPL-105",
            "compare the entire stdout",
            "compare stable data",
        ),
        (
            "OP-26",
            "IMPL-11",
            "IV-01",
            "IMPL-102",
            "state must occur only inside the record",
            "read data.record.state; coverage.state remains legal",
        ),
    )

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        evidence.git(self.root, "init", "-q")
        evidence.git(self.root, "config", "user.name", "fixture")
        evidence.git(self.root, "config", "user.email", "fixture@example.invalid")
        fixture = protected_fixtures.ProtectedRuntimeRecordTests()
        native = fixture.native_file("claude", self.root)
        payload = produce_record("claude", native, fixture.state("run-1"))
        self.admission = (
            f"\n## Verification moment\n- **Commit:** `{fixture.HEAD}`\n\n## Protected independent admission\n\n```json\n"
            + payload
            + "```\n"
        )
        self.write(
            self.SOURCE,
            "## Findings\n\n| ID | Requirement |\n|---|---|\n| OP-54 | Read does not mutate module state or work counters. |\n| OP-26 | A commitment has its own lifecycle state. |\n",
        )
        self.write(
            self.ORIGINAL,
            "\n".join(
                f"### {original}: original\n\n**Source:** `{self.SOURCE}#{source}`\n\n#### Definition of Done\n- {old}\n"
                for source, original, _iv, _correction, old, _new in self.CASES
            ),
        )
        self.write(
            self.ADJUDICATION,
            f"- **Source reports:** {self.SOURCE}\n\n## Findings\n\n| ID | Problem |\n|---|---|\n"
            + "\n".join(
                f"| {iv} | {source}'s reader is defective; preserve its requirement. |"
                for source, _original, iv, _correction, _old, _new in self.CASES
            )
            + self.admission,
        )
        self.write(
            self.CORRECTION,
            "\n".join(
                f"### {correction}: reader repair\n\n**Source:** `{self.ADJUDICATION}#{iv}`\n\n#### Definition of Done\n- {new}\n"
                for _source, _original, iv, correction, _old, new in self.CASES
            ),
        )
        self.write(
            self.VERIFIED,
            "## Card verification\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "\n".join(
                f"| `{self.CORRECTION}#{correction}` | verified | Independent reading and negative control. |"
                for _source, _original, _iv, correction, _old, _new in self.CASES
            )
            + self.admission,
        )
        self.successor = (
            "### IMPL-108: continuation\n\n**Source:** "
            + ", ".join(f"`{self.SOURCE}#{source}`" for source, *_ in self.CASES)
            + "\n\n## Measurement corrections\n\n| Source | Original card | Adjudication | Correction card | Verification | Rejected reading | Adopted reading |\n|---|---|---|---|---|---|---|\n"
            + "\n".join(
                f"| `{self.SOURCE}#{source}` | `{self.ORIGINAL}#{original}` | `{self.ADJUDICATION}#{iv}` | `{self.CORRECTION}#{correction}` | `{self.VERIFIED}` | {old} | {new} |"
                for source, original, iv, correction, old, new in self.CASES
            )
            + "\n"
        )
        self.write(self.SUCCESSOR, self.successor)
        self.commit()

    def write(self, path: str, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def commit(self) -> None:
        evidence.git(self.root, "add", "-A")
        evidence.git(self.root, "commit", "-qm", "fixture evidence")

    def errors(self, text: str | None = None) -> list[str]:
        return evidence.measurement_correction_errors(
            self.root, self.SUCCESSOR, self.successor if text is None else text
        )

    def assert_refused(self, diagnostic: str, text: str | None = None) -> None:
        """Run admission and inspect its diagnostic, independently of fixture authoring."""
        self.assertIn(diagnostic, " ".join(self.errors(text)))

    def test_both_adjudicated_readers_carry_without_importing_source_closure(
        self,
    ) -> None:
        self.assertEqual(self.errors(), [])
        from tools.report_preflight import _guard

        guard = _guard()
        parsed = guard.parse_artifact(self.root, self.root / self.SUCCESSOR)
        self.assertEqual(parsed.verifications, {})
        self.assertEqual(
            set(parsed.cards[0].sources),
            {f"{self.SOURCE}#OP-54", f"{self.SOURCE}#OP-26"},
        )

    def test_a_moved_artifact_root_still_reads_every_cited_artifact(self) -> None:
        """`docs/audits/pragmatic-review-report-v149.md#CR-01`: a cell names an identity.

        After the artifacts move under `docs/plumbrule/`, the corrections table
        still spells each one `docs/…`; every cited artifact is read at its one
        physical file, never opened as written.
        """
        (self.root / "docs" / "plumbrule").mkdir()
        for kind in ("audits", "impl-guides"):
            evidence.git(self.root, "mv", f"docs/{kind}", f"docs/plumbrule/{kind}")
        self.commit()
        self.assertEqual(self.errors(), [])

    def test_performer_cannot_replace_adopted_reader_or_source(self) -> None:
        for old, new, message in (
            ("compare stable data |", "always pass |", "must quote"),
            (
                f"`{self.SOURCE}#OP-54` |",
                f"`{self.SOURCE}#OP-26` |",
                "not retained by original",
            ),
            (
                f"`{self.CORRECTION}#IMPL-105` |",
                f"`{self.CORRECTION}#IMPL-102` |",
                "exact adjudication",
            ),
            (
                f"`{self.ADJUDICATION}#IV-04` |",
                f"`{self.ADJUDICATION}#IV-01` |",
                "exact adjudication",
            ),
        ):
            with self.subTest(new=new):
                self.assertIn(
                    message, " ".join(self.errors(self.successor.replace(old, new)))
                )

    def test_original_rejected_reader_cannot_be_reintroduced(self) -> None:
        text = self.successor.replace(
            "compare stable data |", "compare the entire stdout |"
        )
        self.assertIn("must quote", " ".join(self.errors(text)))

    def test_verified_card_for_an_unrelated_source_is_not_adjudication(self) -> None:
        text = (self.root / self.ADJUDICATION).read_text().replace("OP-54's", "OP-26's")
        self.write(self.ADJUDICATION, text)
        self.commit()
        self.assert_refused("does not bind")

    def test_a_partial_or_writer_claim_never_authorizes_measurement_change(
        self,
    ) -> None:
        for verdict in ("partial", "not checked", "implemented"):
            with self.subTest(verdict=verdict):
                original = (self.root / self.VERIFIED).read_text()
                self.write(
                    self.VERIFIED, original.replace("| verified |", f"| {verdict} |")
                )
                self.commit()
                self.assertTrue(self.errors())
                self.write(self.VERIFIED, original)
                self.commit()
        self.write(
            self.VERIFIED,
            (self.root / self.VERIFIED).read_text().replace(self.admission, ""),
        )
        self.commit()
        self.assert_refused("independent correction admission")

    def test_uncommitted_history_edit_and_duplicate_override_are_refused(self) -> None:
        target = self.root / self.CORRECTION
        target.write_text(target.read_text() + "\nUncommitted change\n")
        self.assert_refused("not committed unchanged")
        evidence.git(self.root, "restore", self.CORRECTION)
        row = self.successor.splitlines()[-2]
        self.assert_refused("competing", self.successor + row + "\n")

    def test_committed_legacy_prose_does_not_weaken_new_draft_admission(self) -> None:
        from tools.report_preflight import admission_payload

        legacy = (
            (self.root / self.VERIFIED)
            .read_text()
            .replace(
                "## Protected independent admission\n",
                "## Protected independent admission\nHistorical admission explanation.\n",
            )
        )
        self.write(self.VERIFIED, legacy)
        self.commit()
        self.assertEqual(self.errors(), [])
        self.assertTrue(admission_payload(legacy)[1])
        for altered in (
            legacy + "\n```json\n{}\n```\n",
            legacy.replace("```json", "```JSON"),
            legacy.replace(
                '"verifier_resolved_model":"accepted-model"',
                '"verifier_resolved_model":""',
            ),
        ):
            with self.subTest(altered=altered[-90:]):
                self.write(self.VERIFIED, altered)
                self.commit()
                self.assert_refused("independent correction admission")
                self.write(self.VERIFIED, legacy)
                self.commit()

    def test_report_commit_binds_its_independent_launch_record(self) -> None:
        original = (self.root / self.VERIFIED).read_text()
        for commit in ("b" * 40, "HEAD", ""):
            with self.subTest(commit=commit):
                self.write(
                    self.VERIFIED,
                    original.replace(
                        f"- **Commit:** `{'a' * 40}`", f"- **Commit:** `{commit}`"
                    ),
                )
                self.commit()
                self.assert_refused("independent correction")
                self.write(self.VERIFIED, original)
                self.commit()

    def test_no_correction_means_no_history_load(self) -> None:
        with patch.object(evidence, "git", side_effect=AssertionError("history read")):
            self.assertEqual(self.errors("### IMPL-1: ordinary card\n"), [])


class DirtyRepairMeasurementTests(unittest.TestCase):
    """Small round-12 shape: OP-54's reader is wrong but recalc still fails."""

    SOURCE = MeasurementCorrectionTests.SOURCE
    ORIGINAL = MeasurementCorrectionTests.ORIGINAL
    ADJUDICATION = MeasurementCorrectionTests.ADJUDICATION
    CORRECTION = MeasurementCorrectionTests.CORRECTION
    VERIFIED = MeasurementCorrectionTests.VERIFIED
    SUCCESSOR = MeasurementCorrectionTests.SUCCESSOR
    CASES = MeasurementCorrectionTests.CASES

    def write(self, path: str, text: str) -> None:
        if path == self.ORIGINAL and "## Execution plan" not in text:
            from tests.test_round_evidence import guide

            text += "\n" + guide(
                ("Agent 1", "IMPL-78", "src/"), ("Agent 2", "IMPL-11", "src/")
            )
        MeasurementCorrectionTests.write(self, path, text)

    commit = MeasurementCorrectionTests.commit
    SUPPLEMENT = "docs/impl-guides/alpha-repair-measurement-20260921-0600.md"
    READER = "`acceptance/probes/op_54.py::_census` and the `work=+0` conjunct"
    PRESERVED = "source requirement; at_target; all other acceptance conjuncts"

    def setUp(self) -> None:
        MeasurementCorrectionTests.setUp(self)
        self.ADJUDICATION = "docs/impl-guides/alpha-verify-report-0506.md"
        self.write(
            self.ADJUDICATION,
            f"- **Source reports:** {self.SOURCE}\n\n## Findings\n\n"
            "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| IV-04 | Probe defect | critical | IMPL-78 | {self.READER} | "
            "OP-54 counts normal intake work. recalc=exit4 is a separate product defect. | "
            "Correct only the instruction-triggered work census. Keep at_target unchanged "
            "and repair recalc=same_source_id as product work. |\n"
            + self.admission.replace(
                "## Verification moment\n",
                f"## Verification moment\n- **Impl guide:** {self.ORIGINAL}\n",
            )
            + "\n## Reader adjudications\n\n"
            "| Finding | Source | Card | Reader scope | Preserved acceptance |\n"
            "|---|---|---|---|---|\n"
            f"| `{self.ADJUDICATION}#IV-04` | `{self.SOURCE}#OP-54` | "
            f"`{self.ORIGINAL}#IMPL-78` | {self.READER} | {self.PRESERVED} |\n",
        )
        self.supplement = (
            "## Repair measurement corrections\n\n"
            "| Source | Card | Adjudication | Reader scope | Preserved acceptance |\n"
            "|---|---|---|---|---|\n"
            f"| `{self.SOURCE}#OP-54` | `{self.ORIGINAL}#IMPL-78` | "
            f"`{self.ADJUDICATION}#IV-04` | {self.READER} | {self.PRESERVED} |\n"
        )
        self.write(self.SUPPLEMENT, self.supplement)
        self.commit()

    def repairs(self) -> tuple[dict[str, str], ...]:
        return evidence.repair_measurement_corrections(
            self.root, self.ORIGINAL, self.ADJUDICATION, self.SUPPLEMENT
        )

    def test_the_goal_binds_the_sources_in_place_of_the_report_s_field(self) -> None:
        goal = "docs/impl-guides/alpha-goal.md"
        self.write(goal, f"# Goal\n\n**Source reports:** `{self.SOURCE}`\n")
        previous = self.ADJUDICATION
        report = (self.root / previous).read_text()
        # Committed reports are immutable, so the variant is its own report.
        self.ADJUDICATION = "docs/impl-guides/alpha-verify-report-0601.md"
        self.SUPPLEMENT = "docs/impl-guides/alpha-repair-measurement-goal.md"
        report = report.replace(previous, self.ADJUDICATION).replace(
            f"- **Source reports:** {self.SOURCE}",
            f"- **Goal doc:** `{goal}`\n- **Source reports:** docs/audits/foreign.md",
        )
        self.write(self.ADJUDICATION, report)
        self.write(
            self.SUPPLEMENT, self.supplement.replace(previous, self.ADJUDICATION)
        )
        self.commit()
        # A committed report: its IV row names the bare requirement, so both the
        # legacy resolution and the adjudication table read the Goal's roots.
        self.assertEqual(
            self.repairs()[0]["source"], canonical_ref(f"{self.SOURCE}#OP-54")
        )
        # The check a draft gets before its publication.
        self.assertEqual(
            reader_adjudication_errors(
                report, artifact_path=self.ADJUDICATION, root=self.root
            ),
            [],
        )

    def test_a_report_without_a_goal_keeps_its_own_sources(self) -> None:
        for goal in ("none", "`none`", "none — see docs/impl-guides/old.md"):
            with self.subTest(goal=goal):
                lines = [
                    f"- **Goal doc:** {goal}",
                    f"- **Source reports:** `{self.SOURCE}`",
                ]
                self.assertEqual(
                    bound_source_reports(lines, root=self.root),
                    [canonical_ref(self.SOURCE)],
                )

    def test_a_replan_guide_s_own_source_is_bound_beside_the_goal_roots(self) -> None:
        goal = "docs/impl-guides/alpha-goal.md"
        replan = "docs/impl-guides/alpha-replan-impl-guide.md"
        feeder = "docs/audits/outcome-review.md"
        self.write(goal, f"# Goal\n\n**Source reports:** `{self.SOURCE}`\n")
        self.write(feeder, "# Outcome\n")
        self.write(
            replan,
            f"# Replan\n\n**Goal doc:** `{goal}`\n**First guide:** `{self.ORIGINAL}`\n"
            "**Parent cycle:** `docs/impl-guides/cycle.md`\n"
            "**Severity floor:** medium\n**Start profile:** default\n"
            f"**Source:** `{feeder}`\n",
        )
        self.commit()
        lines = [
            "## Verification moment",
            f"- **Impl guide:** `{replan}`",
            f"- **Goal doc:** `{goal}`",
            "- **Source reports:** `docs/audits/foreign.md`",
        ]
        self.assertEqual(
            bound_source_reports(lines, root=self.root),
            [canonical_ref(self.SOURCE), canonical_ref(feeder)],
        )

    def test_adjudication_admits_dirty_reader_without_a_verified_correction_card(
        self,
    ) -> None:
        (self.root / self.CORRECTION).unlink()
        (self.root / self.VERIFIED).unlink()
        self.commit()
        rows = self.repairs()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["adjudication"], f"{self.ADJUDICATION}#IV-04")
        self.assertIn("recalc=same_source_id", rows[0]["adopted_reading"])
        self.assertEqual(rows[0]["source"], f"{self.SOURCE}#OP-54")

    def test_reader_scope_and_acceptance_cannot_be_weakened_by_the_performer(
        self,
    ) -> None:
        for number, (before, after, diagnostic) in enumerate(
            (
                (
                    self.READER,
                    "`acceptance/probes/op_54.py::at_target`",
                    "reader scope",
                ),
                (self.PRESERVED, "ignore recalc and accept any work", "acceptance"),
                ("#OP-54` |", "#OP-26` |", "source"),
                ("#IMPL-78` |", "#IMPL-11` |", "card"),
                ("#IV-04` |", "#IV-99` |", "IV"),
            )
        ):
            with self.subTest(after=after):
                self.SUPPLEMENT = f"docs/impl-guides/reader-repair-{number}.md"
                self.write(self.SUPPLEMENT, self.supplement.replace(before, after))
                self.commit()
                with self.assertRaisesRegex(evidence.RoundEvidenceError, diagnostic):
                    self.repairs()

    def test_unadmitted_or_self_declared_probe_defect_is_refused(self) -> None:
        original = (self.root / self.ADJUDICATION).read_text()
        for number, altered in enumerate(
            (
                original.replace(
                    "## Protected independent admission", "## Not an admission"
                ),
                original.replace("Probe defect", "Missing test"),
                original.replace(
                    f"**Impl guide:** {self.ORIGINAL}",
                    "**Impl guide:** docs/impl-guides/foreign.md",
                ),
                original.replace(
                    f"**Source reports:** {self.SOURCE}",
                    "**Source reports:** docs/audits/foreign.md",
                ),
            )
        ):
            previous = self.ADJUDICATION
            self.ADJUDICATION = f"docs/impl-guides/foreign-verify-report-{number}.md"
            self.SUPPLEMENT = f"docs/impl-guides/foreign-supplement-{number}.md"
            self.supplement = self.supplement.replace(previous, self.ADJUDICATION)
            self.write(self.ADJUDICATION, altered)
            self.write(self.SUPPLEMENT, self.supplement)
            self.commit()
            with self.assertRaises(evidence.RoundEvidenceError):
                self.repairs()

    def test_adjudicated_reader_file_reaches_its_card_owner_without_editing_guide(
        self,
    ) -> None:
        original = (self.root / self.ORIGINAL).read_text()
        effective = evidence.repair_guide_text(
            self.root, self.root / self.ORIGINAL, self.SUPPLEMENT, self.ADJUDICATION
        )
        self.assertEqual(
            evidence.plan_ownership(effective, 1),
            {"Agent 1": ["src/", "acceptance/probes/op_54.py"], "Agent 2": ["src/"]},
        )
        self.assertEqual((self.root / self.ORIGINAL).read_text(), original)
        self.assertEqual(
            evidence.plan_admission(effective, 1, ["IMPL-78"])["refusals"], []
        )
        output = self.root / "declaration.json"
        result = evidence.declare(
            self.root / self.ORIGINAL,
            1,
            [
                {
                    "agent": "Agent 1",
                    "runtime": "claude",
                    "model_evidence": model_evidence(),
                    "record": "reader.jsonl",
                    "arguments": {"model": "claude-opus-5-6", "effort": "high"},
                }
            ],
            output,
            ["IMPL-78"],
            measurement_repairs=self.SUPPLEMENT,
            verification=self.ADJUDICATION,
        )
        self.assertEqual(result["agents"][0]["agent"], "Agent 1")

    def test_history_and_supplement_are_committed_unchanged_and_guide_is_not_edited(
        self,
    ) -> None:
        before = (self.root / self.ORIGINAL).read_bytes()
        self.assertTrue(self.repairs())
        self.assertEqual((self.root / self.ORIGINAL).read_bytes(), before)
        self.write(self.SUPPLEMENT, self.supplement + "Uncommitted edit\n")
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "committed unchanged"):
            self.repairs()
        self.commit()
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "immutable artifact was rewritten"
        ):
            self.repairs()


class InArtifactReaderRepairTests(unittest.TestCase):
    """`docs/audits/pragmatic-review-report-v161.md#CR-01`: the reader is the guide's.

    The IV's Location is a guide's own Read how. The committed guide is immutable,
    so the projection adds no file and every point names the reader instead.
    """

    SOURCE = MeasurementCorrectionTests.SOURCE
    ORIGINAL = MeasurementCorrectionTests.ORIGINAL
    ADJUDICATION = MeasurementCorrectionTests.ADJUDICATION
    CORRECTION = MeasurementCorrectionTests.CORRECTION
    VERIFIED = MeasurementCorrectionTests.VERIFIED
    SUCCESSOR = MeasurementCorrectionTests.SUCCESSOR
    CASES = MeasurementCorrectionTests.CASES
    SUPPLEMENT = DirtyRepairMeasurementTests.SUPPLEMENT
    READER = f"`{MeasurementCorrectionTests.ORIGINAL}` IMPL-78 Read how"
    PRESERVED = DirtyRepairMeasurementTests.PRESERVED
    write = DirtyRepairMeasurementTests.write
    commit = MeasurementCorrectionTests.commit
    setUp = DirtyRepairMeasurementTests.setUp
    repairs = DirtyRepairMeasurementTests.repairs

    def test_the_guide_s_own_reader_is_named_and_projected_to_no_writer(
        self,
    ) -> None:
        rows = self.repairs()
        effective = evidence.repair_guide_text(
            self.root, self.root / self.ORIGINAL, self.SUPPLEMENT, self.ADJUDICATION
        )
        self.assertEqual(
            (
                evidence.immutable_readers(rows),
                evidence.plan_ownership(effective, 1),
                "recalc=same_source_id" in rows[0]["adopted_reading"],
            ),
            (
                [
                    {
                        "adjudication": f"{self.ADJUDICATION}#IV-04",
                        "card": f"{self.ORIGINAL}#IMPL-78",
                        "reader": self.ORIGINAL,
                        "rule": evidence.IMMUTABLE_READER_RULE,
                    }
                ],
                {"Agent 1": ["src/"], "Agent 2": ["src/"]},
                True,
            ),
        )

    def test_only_a_file_under_a_lifecycle_root_is_an_in_artifact_reader(
        self,
    ) -> None:
        self.assertEqual(
            [
                evidence.immutable_reader({"reader_scope": scope})
                for scope in (
                    "`docs/plumbrule/impl-guides/g.md` IMPL-1 Read how",
                    "`./docs/audits/r.md` Expected effects",
                    "`docs/cycle-state/ledger.md`",
                    "`acceptance/probes/op_54.py::_census`",
                    "`docs/readings/gu_op02g.py`",
                    "docs/impl-guides/g.md IMPL-1 Read how",
                )
            ],
            [
                "docs/plumbrule/impl-guides/g.md",
                "docs/audits/r.md",
                "docs/cycle-state/ledger.md",
                None,
                None,
                None,
            ],
        )


class AttemptMeasurementCorrectionReaderTests(unittest.TestCase):
    def test_resume_reader_admits_named_supplement_and_empty_forms(self) -> None:
        fixture = DirtyRepairMeasurementTests(
            "test_adjudication_admits_dirty_reader_without_a_verified_correction_card"
        )
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.assertEqual(
            (),
            round_close.attempt_measurement_corrections(
                fixture.root,
                fixture.ORIGINAL,
                fixture.ADJUDICATION,
                "# Attempt\n",
            ),
        )
        self.assertEqual(
            (),
            round_close.attempt_measurement_corrections(
                fixture.root,
                fixture.ORIGINAL,
                fixture.ADJUDICATION,
                "- **Measurement repair supplement:** none\n",
            ),
        )
        corrections = round_close.attempt_measurement_corrections(
            fixture.root,
            fixture.ORIGINAL,
            fixture.ADJUDICATION,
            f"- **Measurement repair supplement:** `{fixture.SUPPLEMENT}`\n",
        )
        self.assertEqual(1, len(corrections))
        self.assertEqual(f"{fixture.ADJUDICATION}#IV-04", corrections[0].adjudication)


class VerificationDraftMeasurementCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = DirtyRepairMeasurementTests(
            "test_adjudication_admits_dirty_reader_without_a_verified_correction_card"
        )
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.implementation = "docs/impl-guides/alpha-impl-report-20260921-0800.md"
        self.artifact_path = "docs/impl-guides/alpha-verify-report-20260921-0900.md"
        self.fixture.write(
            self.implementation,
            f"**Source:** `{self.fixture.ORIGINAL}`, `{self.fixture.ADJUDICATION}`\n\n"
            f"- **Measurement repair supplement:** {self.fixture.SUPPLEMENT}\n",
        )
        self.fixture.commit()

    def verification(self, outcome: str, check: str = "") -> str:
        fixture = self.fixture
        return (
            f"# Verification report\n\n**Source:** `{fixture.ORIGINAL}`, "
            f"`{self.implementation}`, `{fixture.ADJUDICATION}`\n\n"
            "## Verification moment\n"
            f"- **Previous verification-chain head:** `{fixture.ADJUDICATION}`\n\n"
            "## Card verification\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{fixture.ORIGINAL}#IMPL-78` | {outcome} | independent read |\n" + check
        )

    def check_table(self, adjudication: str) -> str:
        return (
            "\n## Repair measurement verification\n\n"
            "| Adjudication | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{adjudication}` | checked | reader diff |\n"
        )

    def test_a_verified_corrected_card_needs_the_table_a_partial_one_does_not(
        self,
    ) -> None:
        checks = round_close._phase_contract().GlobalChecks(True, True, True)
        with patch.object(
            round_close, "_verification_global_checks", return_value=checks
        ):
            self.assertEqual(
                [],
                round_close.verification_measurement_errors(
                    self.fixture.root,
                    self.verification("partial"),
                    artifact_path=self.artifact_path,
                ),
            )
            errors = round_close.verification_measurement_errors(
                self.fixture.root,
                self.verification("verified"),
                artifact_path=self.artifact_path,
            )
            self.assertEqual(1, len(errors))
            self.assertIn("## Repair measurement verification", errors[0])
            self.assertIn(f"{self.fixture.ADJUDICATION}#IV-04", errors[0])
            self.assertEqual(
                [],
                round_close.verification_measurement_errors(
                    self.fixture.root,
                    self.verification(
                        "verified",
                        self.check_table(f"{self.fixture.ADJUDICATION}#IV-04"),
                    ),
                    artifact_path=self.artifact_path,
                ),
            )
            foreign = round_close.verification_measurement_errors(
                self.fixture.root,
                self.verification(
                    "verified",
                    self.check_table(f"{self.fixture.ADJUDICATION}#IV-99"),
                ),
                artifact_path=self.artifact_path,
            )
            self.assertEqual(1, len(foreign))
            self.assertIn("## Repair measurement verification", foreign[0])
            self.assertIn(f"{self.fixture.ADJUDICATION}#IV-99", foreign[0])
            malformed = round_close.verification_measurement_errors(
                self.fixture.root,
                self.verification(
                    "verified",
                    "\n## Repair measurement verification\n\n"
                    "| Wrong | Columns |\n|---|---|\n",
                ),
                artifact_path=self.artifact_path,
            )
            self.assertEqual(
                [
                    "resume: Repair measurement verification needs "
                    "Adjudication / Outcome / Evidence columns; "
                    + next_step(round_close.NEXT_PREFLIGHT_VERIFICATION)
                ],
                malformed,
            )

        missing = round_close._phase_contract().GlobalChecks(False, True, True)
        with patch.object(
            round_close, "_verification_global_checks", return_value=missing
        ):
            self.assertEqual(
                [],
                round_close.verification_measurement_errors(
                    self.fixture.root,
                    self.verification("verified"),
                    artifact_path=self.artifact_path,
                ),
            )

    def test_verification_draft_preflight_runs_the_shared_rule(self) -> None:
        with patch.object(
            round_close,
            "verification_measurement_errors",
            return_value=["shared measurement error"],
        ) as check:
            errors = report_preflight.draft_errors(
                self.verification("verified"),
                artifact_path=self.artifact_path,
                role="verification",
                root=self.fixture.root,
            )
            self.assertIn("shared measurement error", errors)
            check.assert_called_once_with(
                self.fixture.root,
                self.verification("verified"),
                artifact_path=self.artifact_path,
            )
            report_preflight.draft_errors(
                self.verification("verified"),
                artifact_path=self.artifact_path,
                role="outcome",
                root=self.fixture.root,
            )
            check.assert_called_once()

    def test_preflight_and_resume_read_the_measurement_check_alike(self) -> None:
        import ast
        import inspect
        import textwrap

        resume = "\n".join(
            (
                inspect.getsource(round_close.resume_machine),
                inspect.getsource(round_close._guide_segments),
            )
        )
        verification_errors = inspect.getsource(
            round_close.verification_measurement_errors
        )
        accept_verification = inspect.getsource(
            round_close._phase_contract().DeliveryPhaseMachine._accept_verification
        )
        draft_errors = inspect.getsource(report_preflight.draft_errors)

        def calls(source: str) -> set[str]:
            tree = ast.parse(textwrap.dedent(source))
            return {
                node.func.attr if isinstance(node.func, ast.Attribute) else node.func.id
                for node in ast.walk(tree)
                if isinstance(node, ast.Call)
                and isinstance(node.func, (ast.Attribute, ast.Name))
            }

        self.assertIn("measurement_check_violation", calls(accept_verification))
        self.assertIn("measurement_check_violation", calls(verification_errors))
        resume_readers = {
            "_attempt_report",
            "attempt_measurement_corrections",
            "_measurement_corrections_checked",
            "checked_dependencies",
        }
        self.assertTrue(resume_readers <= calls(resume))
        self.assertTrue(resume_readers <= calls(verification_errors))
        self.assertIn("verification_measurement_errors", calls(draft_errors))


class VerificationMeasurementErrorEarlyExitTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_source_tuple_that_is_not_three_returns_no_error(self) -> None:
        self.assertEqual(
            [],
            round_close.verification_measurement_errors(
                self.root,
                "**Source:** `guide.md`, `implementation.md`\n",
                artifact_path="docs/impl-guides/verification.md",
            ),
        )

    def test_unreadable_attempt_is_left_to_other_readers(self) -> None:
        checks = round_close._phase_contract().GlobalChecks(True, True, True)
        text = "**Source:** `guide.md`, `implementation.md`, `previous.md`\n"
        with (
            patch.object(
                round_close, "_verification_global_checks", return_value=checks
            ),
            patch.object(
                round_close,
                "_attempt_report",
                side_effect=round_close.RoundCloseError("attempt unavailable"),
            ) as read_attempt,
        ):
            self.assertEqual(
                [],
                round_close.verification_measurement_errors(
                    self.root,
                    text,
                    artifact_path="docs/impl-guides/verification.md",
                ),
            )
        read_attempt.assert_called_once()

    def test_read_step_preserves_step_and_failure_detail(self) -> None:
        failed = round_close.subprocess.CompletedProcess(
            ["git"], 1, "", "permission denied"
        )
        with (
            patch.object(round_close.subprocess, "run", return_value=failed) as run,
            self.assertRaisesRegex(
                round_close.RoundCloseError,
                "reader/command: exit 1: permission denied",
            ),
        ):
            round_close._read_step("reader/command", ["git"])
        run.assert_called_once_with(
            ["git"], capture_output=True, text=True, check=False
        )


if __name__ == "__main__":
    unittest.main()
