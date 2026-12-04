"""Public reconstruction of an EFF branch after corrected, committed root history."""

from __future__ import annotations

import hashlib
import io
import json
import re
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tests.artifact_layout import identity
from tests.test_round_close import LEDGER, drive, git
from tests.test_round_close_outcome_resume import OutcomeResumeFixture
from tools import observation_correction, round_close as subject
from tools import round_evidence
from tools.protected_runtime_record import canonical_json
from tools.refusal_route import next_step


SOURCE_REPORTS_REFUSAL = (
    "round close blocked: resume: report Source reports differ from Goal roots; "
    f"{next_step()}\n"
)
#: The `Next:` tail of a refused `resume --outcome` replay.
OUTCOME_NEXT = "; " + next_step(subject.NEXT_RESUME_OUTCOME)
NONE_NEXT = f"; {next_step()}"
_ARTIFACT_PATH_TEXT = re.compile(
    r"(?<![\w/])docs/(?:plumbrule/)?(?:audits|impl-guides)/[^\s`'\"<>),;]+"
)


def identity_text(text: str) -> str:
    """Fold lifecycle paths embedded in a message before comparing its wording."""
    return _ARTIFACT_PATH_TEXT.sub(lambda match: identity(match.group()), text)


class EffectBranchFixture(OutcomeResumeFixture):
    """Seven roots, sixteen refs and a real corrected observation Git history."""

    sources = tuple(f"docs/audits/root-{index}.md" for index in range(1, 8))
    root_counts = (2, 3, 1, 2, 5, 2, 1)
    root_outcomes = tuple(
        f"docs/audits/outcome-review-root-{index}-verify-report-20260101-{1200 + index:04}.md"
        for index in range(1, 8)
    )
    outcome = root_outcomes[5]
    effect_guide = "docs/impl-guides/effect-impl-guide-20260101-1400.md"
    effect_impl = "docs/impl-guides/effect-impl-report-20260101-1500.md"
    effect_verification = "docs/impl-guides/effect-verify-report-20260101-1600.md"
    effect_outcome = "docs/audits/outcome-review-effect-20260101-1700.md"

    # Hook for a partial-source subclass: root index -> finding numbers the
    # First guide's cards never source. Empty by default — every finding of
    # every root is selected, matching every other existing fixture/test.
    unselected: dict[int, tuple[int, ...]] = {}

    # Hook: `Source reports` the First guide's implementation and verification
    # declare; None omits the field, as every other fixture does.
    first_source_reports: tuple[str, ...] | None = None

    def __init__(
        self, root: Path, *, roots_to_publish: int = 7, round_bound: int = 2
    ) -> None:
        root = root.resolve()
        self.root, self.ledger = root, root / "ledger.md"
        self.round_bound = round_bound
        git(root, "init", "--quiet")
        git(root, "config", "user.email", "effect@example.invalid")
        git(root, "config", "user.name", "Effect fixture")
        self.package = (
            f"**Goal doc:** `{self.goal}`\n**First guide:** `{self.guide}`\n"
            "**Parent cycle:** `none — standalone goal`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        self.write(
            self.goal,
            "# Goal\n\n"
            + self.package
            + "**Source reports:** "
            + ", ".join(f"`{source}`" for source in self.sources)
            + f"\n**Round bound:** {self.round_bound}\n\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n"
            "| BC-1 | marker is available | independent marker reading |\n",
        )
        for index, (source, count) in enumerate(
            zip(self.sources, self.root_counts, strict=True)
        ):
            rejected = self.unselected.get(index, ())
            text = (
                "# Findings\n\n## Findings\n\n"
                "| ID | Severity | Location | Problem | Recommendation |\n|---|---|---|---|---|\n"
                + "".join(
                    f"| OP-{i:02} | medium | src/product.py | marker absent | retain marker |\n"
                    for i in range(1, count + 1)
                )
                + "\n## Expected effects\n\n| Finding | Observable | Read how | Value at emission |\n|---|---|---|---|\n"
                + "".join(
                    f"| `{source}#OP-{i:02}` | product marker | independent fixture read | absent |\n"
                    for i in range(1, count + 1)
                )
            )
            if rejected:
                # The toolkit's one closure outside `verified`: a finding no
                # active guide plans, confirmed by the operator before this
                # Goal ever selected its root's findings into cards.
                text += (
                    "\n## Finding decisions\n\n"
                    "| Finding | Decision | Confirmed by | Reason | Revisit when |\n"
                    "|---|---|---|---|---|\n"
                    + "".join(
                        f"| `{source}#OP-{i:02}` | rejected | operator | Not "
                        "pursued this cycle; retained as evidence only. | if "
                        "resubmitted by the operator |\n"
                        for i in rejected
                    )
                )
            scope = ", ".join(f"`OP-{i:02}`" for i in range(1, count + 1))
            if rejected:
                # The decisions role becomes Scope's expected exact-ref role
                # once this report carries any; name each decided finding by
                # its full ref too, alongside every bare ID above.
                scope += ", " + ", ".join(
                    f"`{source}#OP-{i:02}`" for i in sorted(rejected)
                )
            text += self.handoff(
                "operator",
                "open",
                scope,
            )
            self.write(source, text)
        self.card_sources = self._select_card_sources()
        self.lineage = tuple(
            f"docs/cycle-state/evidence/marker-history-{index}.md"
            for index in range(1, 5)
        )
        for path, evidence in zip(
            self.lineage,
            (
                "Original marker was emitted without a card: attempted=0.",
                "Successor IMPL-20 remained partial for shutdown; marker reading achieved.",
                "Shutdown repair IMPL-21 carried both prior failed shutdown attempts: attempted=2.",
                "Independent verification of IMPL-21 achieved shutdown and marker; named convergence clears recurrence, historical two-attempt cost retained.",
            ),
            strict=True,
        ):
            self.write(path, "# Named marker subject history\n\n" + evidence + "\n")
        self.write(self.guide, self.guide_text(self.card_sources))
        self.rows: list[str] = []
        self.appendix = ""
        self.record_observation(0, 0, set(self.refs), set(), set(self.refs))
        self.base = self.commit("initial seven-root package")
        self.write(
            self.impl,
            self.implementation_text(
                self.guide, 1, range(1, 8), source_reports=self.first_source_reports
            ),
        )
        self.record_observation(1, 1, set(self.refs), set(), set())
        self.original = self.commit("attempt one with omitted target metadata")
        self.record_observation(2, 1, set(self.refs), set(), set(self.refs))
        self.appendix = "\n## Observation provenance\n\nObservation 2 only supplies omitted observation 1 target metadata. No separate attempt or measurement occurred.\n"
        self.render_ledger()
        self.redundant = self.commit("supply missing metadata only")
        self.write(
            self.verification,
            self.verification_text(
                self.guide,
                self.impl,
                1,
                range(1, 8),
                source_reports=self.first_source_reports,
            ),
        )
        self.record_observation(3, 1, set(), set(self.refs), set())
        self.commit("independent clean verification closes sixteen refs")
        self.correct_observations()
        self.record_observation(4, 1, set(), set(), set())
        self.observation_head = self.commit("genuine later unchanged observation")
        self.historical_bytes = self.ledger.read_bytes()
        self.historical_rows = tuple(self.rows)
        self.historical_snapshots = {
            path: path.read_bytes() for path in root.rglob("ledger-open-refs-*.json")
        }
        for index in range(roots_to_publish):
            self.add_root_outcome(index)
        self.accounting = {
            "schema": "outcome-entering-ref-accounting-v1",
            "rows": [
                {
                    "ref": self.effect,
                    "subject": "product marker",
                    "prior_cycle_count": 0,
                    "current_cycle_cost": 1,
                    "provenance": [
                        {
                            "path": path,
                            "sha256": hashlib.sha256(
                                (root / path).read_bytes()
                            ).hexdigest(),
                            "supports": supports,
                            "reason": reason,
                        }
                        for path, supports, reason in (
                            (
                                self.outcome,
                                ["subject"],
                                "Unavailable original marker read retains the same subject.",
                            ),
                            (
                                self.guide,
                                ["prior_cycle_count"],
                                "No prior nonconverged marker implementation cycle.",
                            ),
                            (
                                self.verification,
                                ["current_cycle_cost"],
                                "One current implementation attempt independently verified.",
                            ),
                            *(
                                (
                                    path,
                                    ["prior_cycle_count"],
                                    "Named convergence preserves historical costs without resetting the subject.",
                                )
                                for path in self.lineage
                            ),
                        )
                    ],
                }
            ],
        }

    def ref(self, root_index: int, number: int) -> str:
        return f"{self.sources[root_index]}#OP-{number:02}"

    def _unselected_refs(self) -> set[str]:
        return {
            self.ref(index, number)
            for index, numbers in self.unselected.items()
            for number in numbers
        }

    @property
    def refs(self) -> tuple[str, ...]:
        """Every finding this cycle targets — an `unselected` one never enters
        this round's ledger; it was closed by an earlier operator decision."""
        removed = self._unselected_refs()
        return tuple(
            self.ref(index, number)
            for index, count in enumerate(self.root_counts)
            for number in range(1, count + 1)
            if self.ref(index, number) not in removed
        )

    def build_card_sources(self) -> dict[int, list[str]]:
        """Overridable so a partial-source subclass can source a finding
        elsewhere without duplicating this whole fixed map."""
        return {
            1: [self.ref(0, 1)],
            2: [self.ref(1, 1), self.ref(5, 1)],
            3: [
                self.ref(1, 2),
                self.ref(1, 3),
                self.ref(3, 1),
                self.ref(3, 2),
                *[self.ref(4, i) for i in (1, 2, 3, 5)],
            ],
            4: [self.ref(4, 4), self.ref(6, 1)],
            5: [self.ref(2, 1)],
            6: [self.ref(5, 2)],
            7: [self.ref(0, 2)],
        }

    def _select_card_sources(self) -> dict[int, list[str]]:
        """Drop every `unselected` finding from whichever card sourced it."""
        removed = self._unselected_refs()
        return {
            key: [ref for ref in refs if ref not in removed]
            for key, refs in self.build_card_sources().items()
        }

    @property
    def all_outcomes(self) -> list[str]:
        return [
            *(path for path in self.root_outcomes if (self.root / path).exists()),
            *(
                [self.effect_outcome]
                if (self.root / self.effect_outcome).exists()
                else []
            ),
        ]

    def guide_text(self, cards: dict[int, list[str]], *, effect: bool = False) -> str:
        return (
            "# Guide\n\n"
            + self.package
            + (f"**Source:** `{self.outcome}`\n" if effect else "")
            + "**Acceptance sweep:** `python3 marker.py --strict` — owner verifier\n\n"
            + "".join(
                f"### IMPL-{number}: Retain marker {number}\n\n**Source:** "
                + ", ".join(f"`{ref}`" for ref in refs)
                + "\n\n#### Scope\n- Files: `src/product.py`\n\n"
                for number, refs in cards.items()
            )
            + self.handoff(
                self.outcome if effect else self.sources[0],
                "planned",
                ", ".join(f"`{ref}`" for refs in cards.values() for ref in refs),
            )
        )

    @staticmethod
    def source_reports_line(source_reports: tuple[str, ...] | None) -> str:
        if source_reports is None:
            return ""
        return (
            "**Source reports:** "
            + ", ".join(f"`{source}`" for source in source_reports)
            + "\n"
        )

    def implementation_text(
        self,
        guide: str,
        delivery: int,
        cards,
        *,
        feedback: str = "none",
        source_reports: tuple[str, ...] | None = None,
    ) -> str:
        return (
            f"# Implementation report\n**Delivery round:** {delivery} of {self.round_bound}\n"
            f"**Source:** `{guide}`, `{feedback}`\n"
            + self.package
            + self.source_reports_line(source_reports)
            + "\n## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{guide}#IMPL-{number}` | implemented | marker retention change |\n"
                for number in cards
            )
            + self.handoff(
                guide,
                "implemented",
                ", ".join(f"`{guide}#IMPL-{number}`" for number in cards),
            )
        )

    def verification_text(
        self,
        guide: str,
        impl: str,
        delivery: int,
        cards,
        *,
        clean: bool = True,
        source_reports: tuple[str, ...] | None = None,
    ) -> str:
        verdict = "verified" if clean else "partial"
        return (
            f"# Verification\n**Delivery round:** {delivery} of {self.round_bound}\n**Source:** `{guide}`, `{impl}`, `none`\n"
            + self.package
            + self.source_reports_line(source_reports)
            + "**Previous verification-chain head:** `none`\n"
            "\n## Global checks\n| Check | Outcome | Evidence |\n|---|---|---|\n"
            "| full regression | PASS | `python3 -m unittest` exit 0; tests 2/2 |\n"
            "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |\n"
            "| holistic audit | PASS | See `## Holistic audit`; independent walk |\n"
            "\n## Holistic audit\nIndependent fixture walk.\n\n## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{guide}#IMPL-{number}` | {verdict} | independently read marker |\n"
                for number in cards
            )
            + self.admission(f"verification-{delivery}")
            + self.handoff(
                guide,
                verdict,
                ", ".join(f"`{guide}#IMPL-{number}`" for number in cards),
            )
        )

    def render_ledger(self) -> None:
        self.ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n"
            + LEDGER.replace(
                "\n## A prose section",
                "\n" + "\n".join(self.rows) + "\n\n## A prose section",
            )
            + self.appendix
        )

    def record_observation(
        self,
        number: int,
        delivery: int,
        opened: set[str],
        left: set[str],
        target: set[str],
        *,
        guide: str | None = None,
        entered: set[str] | None = None,
    ) -> None:
        self.rows.append(
            f"| {number} | {delivery} | {'package' if number == 0 else 'implementation' if number < 3 else 'verification'} | `{subject.open_set_digest(opened)}` · {len(opened)} | {subject._ref_cell(sorted(left))} | {subject._ref_cell(sorted(entered or set()))} | {subject._ref_cell(sorted(target))} | `{guide or self.guide}` | {0 if number == 0 else 1} | independently recorded | none | none |"
        )
        self.render_ledger()
        self.write(
            str(
                subject.EVIDENCE_ROOT
                / f"round-{delivery}"
                / f"ledger-open-refs-{number}.json"
            ),
            canonical_json(
                {
                    "schema": "round-close-open-refs-v1",
                    "iteration": number,
                    "delivery_round": delivery,
                    "digest": subject.open_set_digest(opened),
                    "cardinality": len(opened),
                    "refs": sorted(opened),
                }
            ),
        )

    def correct_observations(self) -> None:
        native = self.root / ".git/operator-native.json"
        native.write_text(
            json.dumps(
                [
                    {"type": "session_meta", "payload": {"id": "fixture-operator"}},
                    {
                        "type": "response_item",
                        "payload": {
                            "id": "metadata-authorization",
                            "role": "user",
                            "content": [
                                {
                                    "type": "input_text",
                                    "text": f"Authorize observation metadata correction: ledger.md; original {self.original}; redundant {self.redundant}. I confirm no separate implementation attempt, measurement, or state change occurred between these observations.",
                                }
                            ],
                        },
                    },
                ]
            )
        )
        correction = observation_correction.derive(
            root=self.root,
            ledger=self.ledger,
            iteration=1,
            redundant_iteration=2,
            reason="Restore O1 omitted targets; O2 supplied metadata only.",
            confirm_no_execution=True,
            native=native,
            message="metadata-authorization",
        )
        self.appendix += (
            "\n## Observation metadata correction\n\n```json\n"
            + json.dumps(correction, indent=2, sort_keys=True)
            + "\n```\n"
        )
        self.render_ledger()
        self.commit("append authorized evidence-bound correction")

    def foreign_excluded_rows(self, index: int) -> dict[str, tuple[str, str]]:
        """Hook: noise rows naming another root's finding, ignored by the reader."""
        return {}

    def add_root_outcome(self, index: int) -> None:
        source, path = self.sources[index], self.root_outcomes[index]
        unselected_numbers = self.unselected.get(index, ())
        refs = [
            self.ref(index, i)
            for i in range(1, self.root_counts[index] + 1)
            if i not in unselected_numbers
        ]
        excluded = {
            self.ref(index, i): (
                "Closed by an earlier operator `rejected` decision; the Goal's "
                "First guide never sources it.",
                "docs/plumbrule/audits/operator-decisions-20260101-1300-root-rejections.md",
            )
            for i in unselected_numbers
        }
        excluded.update(self.foreign_excluded_rows(index))
        self.write(
            path,
            self.outcome_text(
                source,
                path,
                self.verification,
                refs,
                unavailable=self.ref(5, 2) if index == 5 else None,
                excluded=excluded,
            ),
        )
        self.commit(f"publish protected root outcome {index + 1}")

    def outcome_text(
        self,
        source: str,
        path: str,
        closing: str,
        refs: list[str],
        *,
        unavailable: str | None = None,
        excluded: dict[str, tuple[str, str]] | None = None,
    ) -> str:
        text = f"# Outcome review\n\n**Source report:** `{source}`\n**Closing report:** `{closing}`\n**Mode:** closing\n\n## Measurements\n\n| Finding | Class | Observable | Value at emission | Value now | Read how |\n|---|---|---|---|---|---|\n"
        text += "".join(
            f"| `{ref}` | {'not read' if ref == unavailable else 'achieved'} | product marker | absent | {'unavailable' if ref == unavailable else 'present'} | independent fixture read |\n"
            for ref in refs
        )
        if excluded:
            text += (
                "\n## Excluded from measurement\n\n| Finding | Reason | Evidence |\n|---|---|---|\n"
                + "".join(
                    f"| `{ref}` | {reason} | `{evidence}` |\n"
                    for ref, (reason, evidence) in excluded.items()
                )
            )
        if unavailable:
            card = (
                f"{self.guide}#IMPL-6"
                if path == self.outcome
                else f"{self.effect_guide}#IMPL-8"
            )
            text += (
                "\n## Findings\n\n| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |\n|---|---|---|---|---|---|---|\n"
                + f"| EFF-01 | not read | medium | `{unavailable}` | `{card}` | marker unavailable | retain independent marker |\n"
                + "\n## Expected effects\n\n| Finding | Observable | Read how | Value at emission |\n|---|---|---|---|\n"
                + f"| `{path}#EFF-01` | product marker | independent fixture read | unavailable |\n"
            )
        return (
            text
            + self.admission(Path(path).stem)
            + self.handoff(
                source,
                "open" if unavailable else "achieved",
                "`EFF-01`" if unavailable else "none",
            )
        )

    def add_effect_guide(self) -> None:
        self.write(self.effect_guide, self.guide_text({8: [self.effect]}, effect=True))
        self.commit("plan only the queued EFF branch")

    def add_effect_attempt(
        self,
        *,
        feedback: str = "none",
        cards=(8,),
        delivery: int = 2,
        report_path: str | None = None,
        source_reports: tuple[str, ...] | None = None,
    ) -> None:
        self.write("src/product.py", "marker = 'retained'\n")
        report = report_path or self.effect_impl
        self.write(
            report,
            self.implementation_text(
                self.effect_guide,
                delivery,
                cards,
                feedback=feedback,
                source_reports=source_reports,
            ),
        )
        self.base = self.commit("attempt two implements marker retention")

    def add_effect_verification(
        self,
        *,
        clean: bool = True,
        observe: bool = True,
        source_reports: tuple[str, ...] | None = None,
    ) -> None:
        self.write(
            self.effect_verification,
            self.verification_text(
                self.effect_guide,
                self.effect_impl,
                2,
                (8,),
                clean=clean,
                source_reports=source_reports,
            ),
        )
        if observe:
            self.record_observation(
                5,
                2,
                set() if clean else {self.effect},
                set(),
                set() if clean else {self.effect},
                guide=self.effect_guide,
                entered=set() if clean else {self.effect},
            )
        self.commit("independent effect verification and next real observation")

    def add_effect_outcome(self, *, classification: str = "achieved") -> None:
        self.write(
            self.effect_outcome,
            self.outcome_text(
                self.outcome,
                self.effect_outcome,
                self.effect_verification,
                [self.effect],
                unavailable=self.effect if classification != "achieved" else None,
            ),
        )
        self.commit("fresh protected effect outcome")
        if classification != "achieved":
            self.accounting["rows"].append(
                {
                    "ref": self.effect_outcome + "#EFF-01",
                    "subject": "product marker",
                    "prior_cycle_count": 0,
                    "current_cycle_cost": 2,
                    "provenance": [
                        {
                            "path": path,
                            "sha256": hashlib.sha256(
                                (self.root / path).read_bytes()
                            ).hexdigest(),
                            "supports": supports,
                            "reason": reason,
                        }
                        for path, supports, reason in (
                            (
                                self.effect_outcome,
                                ["subject"],
                                "Still-unavailable original marker after fresh independent read.",
                            ),
                            (
                                self.guide,
                                ["prior_cycle_count"],
                                "Preserved converged earlier subject lineage.",
                            ),
                            (
                                self.effect_verification,
                                ["current_cycle_cost"],
                                "Second real implementation attempt independently verified.",
                            ),
                        )
                    ],
                }
            )

    def complete_effect_branch(
        self, *, source_reports: tuple[str, ...] | None = None
    ) -> None:
        self.add_effect_guide()
        self.add_effect_attempt(source_reports=source_reports)
        self.add_effect_verification(source_reports=source_reports)
        self.add_effect_outcome()

    def cli(
        self,
        *,
        guide: str | None = None,
        verification: str | None = None,
        outcomes=None,
        accounting: bool = True,
    ):
        path = self.root / ".git/accounting.json"
        path.write_text(json.dumps(self.accounting))
        argv = [
            "resume",
            "--root",
            str(self.root),
            "--guide",
            guide or self.effect_guide,
            "--verification",
            verification
            or (
                self.effect_verification
                if (self.root / self.effect_verification).exists()
                else self.verification
            ),
            "--ledger",
            str(self.ledger),
        ]
        for outcome in self.all_outcomes if outcomes is None else outcomes:
            argv += ["--outcome", outcome]
        if accounting:
            argv += ["--outcome-accounting", str(path)]
        self.last_argv = argv
        return drive(*argv)

    def preflight(self, *, cards=("IMPL-8",)):
        accounting = self.root / ".git/accounting.json"
        accounting.write_text(json.dumps(self.accounting))
        argv = [
            "repair-preflight",
            "--root",
            str(self.root),
            "--guide",
            self.effect_guide,
            "--verification",
            self.verification,
            "--ledger",
            str(self.ledger),
            "--cards",
            ",".join(cards),
            "--outcome-accounting",
            str(accounting),
        ]
        for outcome in self.all_outcomes:
            argv += ["--outcome", outcome]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = round_evidence.main(argv)
        return status, out.getvalue(), err.getvalue()


class FirstGuideEffectSourceFixture(EffectBranchFixture):
    """Only a replan guide's reports may name its EFF source; this First guide's do."""

    first_source_reports = (EffectBranchFixture.outcome,)


class EffectBranchResumeTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = EffectBranchFixture(Path(temporary.name))

    def test_public_admission_only_keeps_original_history_and_cost(self) -> None:
        fixture = self.fixture
        status, out, err = fixture.cli(guide=fixture.guide)
        self.assertEqual((status, err), (0, ""))
        before = json.loads(out)
        self.assertEqual(
            (
                before["phase"],
                before["spent_rounds"],
                before["raw_ledger_iteration"],
                before["ledger_iteration"],
            ),
            ("effect plan", 1, 4, 3),
        )
        fixture.add_effect_guide()
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual((result["spent_rounds"], result["round_bound"]), (1, 2))
        self.assertEqual((result["phase"], result["next_attempt"]), ("implement", 2))
        self.assertEqual(result["outcome_pending"], [])
        self.assertEqual(result["outcome_accounting"], before["outcome_accounting"])
        self.assertEqual(len(result["outcome_accounting"]["rows"][0]["provenance"]), 7)
        self.assertEqual(fixture.ledger.read_bytes(), fixture.historical_bytes)

    def test_completed_branch_is_idempotent_and_retains_emission_cost(self) -> None:
        fixture = self.fixture
        status, out, err = fixture.cli(guide=fixture.guide)
        self.assertEqual((status, err), (0, ""))
        accounting = json.loads(out)["outcome_accounting"]
        fixture.complete_effect_branch()
        ledger_before = fixture.ledger.read_bytes()
        head_before = git(fixture.root, "rev-parse", "HEAD")
        result = fixture.cli()
        self.assertEqual((result[0], result[2]), (0, ""))
        state = json.loads(result[1])
        self.assertEqual((state["spent_rounds"], state["round_bound"]), (2, 2))
        self.assertEqual(
            (state["historical_rounds"], state["completed_current_rounds"]), (0, 2)
        )
        self.assertEqual(
            (state["raw_ledger_iteration"], state["ledger_iteration"]), (5, 4)
        )
        self.assertEqual(
            [identity(path) for path in state["replayed_outcomes"]],
            [identity(path) for path in fixture.all_outcomes],
        )
        self.assertEqual(state["outcome_pending"], [])
        self.assertEqual(state["effect_pending"], [])
        self.assertEqual(state["open_set_cardinality"], 0)
        self.assertIsNone(state["stop_reason"])
        self.assertFalse(state["launch_admitted"])
        self.assertIsNone(state["next_attempt"])
        self.assertEqual(state["outcome_accounting"], accounting)
        self.assertEqual(
            state["outcome_accounting"]["rows"][0]["current_cycle_cost"], 1
        )
        self.assertEqual(result, fixture.cli())
        self.assertEqual(fixture.ledger.read_bytes(), ledger_before)
        self.assertEqual(git(fixture.root, "rev-parse", "HEAD"), head_before)
        self.assertEqual(
            fixture.historical_snapshots,
            {path: path.read_bytes() for path in fixture.historical_snapshots},
        )
        current_rows = observation_correction._rows(fixture.ledger.read_text())
        self.assertEqual(
            tuple(current_rows[index][0] for index in range(5)),
            fixture.historical_rows,
        )

    def test_preflight_prices_attempt_two_without_mutating_durable_history(
        self,
    ) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        before = (git(fixture.root, "rev-parse", "HEAD"), fixture.ledger.read_bytes())
        status, out, err = fixture.preflight()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertTrue(result["launch_admitted"])
        self.assertEqual(
            result["attempted_cards"], [f"{identity(fixture.effect_guide)}#IMPL-8"]
        )
        self.assertEqual(
            (result["state"]["spent_rounds"], result["state"]["round_bound"]), (1, 2)
        )
        self.assertEqual(
            before,
            (git(fixture.root, "rev-parse", "HEAD"), fixture.ledger.read_bytes()),
        )
        context = fixture.root / ".git/attempt-context.json"
        context.write_text(out)
        self.assertEqual(
            round_evidence.repair_dispatch_context(
                fixture.root,
                fixture.effect_guide,
                fixture.verification,
                None,
                ["IMPL-8"],
                context,
            ),
            (),
        )
        result["state"]["spent_rounds"] = 0
        context.write_text(json.dumps(result))
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "attempt context is stale or altered"
        ):
            round_evidence.repair_dispatch_context(
                fixture.root,
                fixture.effect_guide,
                fixture.verification,
                None,
                ["IMPL-8"],
                context,
            )
        self.assertEqual(
            before,
            (git(fixture.root, "rev-parse", "HEAD"), fixture.ledger.read_bytes()),
        )

    def test_first_pass_attempt_context_is_admitted_before_and_after_report_commit(
        self,
    ) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        status, out, err = fixture.preflight()
        self.assertEqual((0, ""), (status, err))
        context = fixture.root / ".git/attempt-context.json"
        context.write_text(out)
        self.assertEqual(
            (),
            round_evidence.repair_dispatch_context(
                fixture.root,
                fixture.effect_guide,
                fixture.verification,
                None,
                ["IMPL-8"],
                context,
            ),
        )

        fixture.add_effect_attempt()
        self.assertEqual(
            (),
            round_evidence.repair_dispatch_context(
                fixture.root,
                fixture.effect_guide,
                fixture.verification,
                None,
                ["IMPL-8"],
                context,
            ),
        )

    def test_effect_repair_context_is_admitted_after_its_report_commit(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        fixture = EffectBranchFixture(Path(temporary.name), round_bound=3)
        fixture.add_effect_guide()
        fixture.add_effect_attempt()
        fixture.add_effect_verification(clean=False, observe=False)

        pending_report = "docs/impl-guides/effect-impl-report-20260101-1520.md"
        fixture.add_effect_attempt(
            feedback=fixture.effect_verification,
            delivery=3,
            report_path=pending_report,
        )
        pending_attempt = round_evidence.attempt_identity.report_identity(
            (identity(fixture.effect_guide), identity(fixture.effect_verification)),
            None,
            [f"{identity(fixture.effect_guide)}#IMPL-8"],
        )
        _, guide_text = subject._committed_text(fixture.root, fixture.effect_guide)
        package = subject._resume_package_tuple(guide_text)
        _, goal_text = subject._committed_text(fixture.root, package["Goal doc"])
        roots = tuple(
            subject.canonical_ref(path)
            for path in subject.source_field(goal_text, "Source reports")
        )
        segments = subject._guide_segments(
            fixture.root,
            guide=fixture.effect_guide,
            verification=fixture.effect_verification,
            pending_attempt=pending_attempt,
            package=package,
            roots=roots,
            bound=fixture.round_bound,
        )
        self.assertEqual(
            ((identity(fixture.effect_verification), identity(fixture.effect_impl)),),
            tuple(
                (identity(link[0]), identity(link[2])) for link in segments[-1].links
            ),
        )

    def test_pending_attempt_context_refuses_other_feedback_and_card_sets(self) -> None:
        fixture = self.fixture
        fixture.write(
            fixture.effect_guide,
            fixture.guide_text({8: [fixture.effect], 9: [fixture.effect]}, effect=True),
        )
        fixture.commit("plan two cards for the queued EFF branch")
        status, out, err = fixture.preflight(cards=("IMPL-8", "IMPL-9"))
        self.assertEqual((0, ""), (status, err))
        context = fixture.root / ".git/attempt-context.json"
        context.write_text(out)
        fixture.add_effect_attempt(cards=(8, 9))

        changed_cards = json.loads(out)
        changed_cards["attempted_cards"] = [f"{identity(fixture.effect_guide)}#IMPL-8"]
        context.write_text(round_evidence.canonical_json(changed_cards))
        with self.assertRaises(round_evidence.RoundEvidenceError) as card_refusal:
            round_evidence.repair_dispatch_context(
                fixture.root,
                fixture.effect_guide,
                fixture.verification,
                None,
                ["IMPL-8"],
                context,
            )
        self.assertEqual(
            (
                "invalid attempt context: resume: effect chain omits an unsuperseded "
                f"implementation report: {identity(fixture.effect_impl)}; committed attempt cards "
                f"['{identity(fixture.effect_guide)}#IMPL-8', '{identity(fixture.effect_guide)}#IMPL-9'] "
                f"differ from context cards ['{identity(fixture.effect_guide)}#IMPL-8']; "
                f"{next_step(round_evidence.ROUTE_REPAIR_PREFLIGHT)}"
            ),
            identity_text(str(card_refusal.exception)),
        )

        other_feedback = json.loads(out)
        other_feedback["inputs"]["verification"] = fixture.effect_verification
        context.write_text(round_evidence.canonical_json(other_feedback))
        with self.assertRaises(round_evidence.RoundEvidenceError) as feedback_refusal:
            round_evidence.repair_dispatch_context(
                fixture.root,
                fixture.effect_guide,
                fixture.verification,
                None,
                ["IMPL-8", "IMPL-9"],
                context,
            )
        self.assertEqual(
            "invalid attempt context: attempt context differs from dispatch; "
            + next_step(round_evidence.ROUTE_REPAIR_PREFLIGHT),
            str(feedback_refusal.exception),
        )

    def test_no_context_resume_keeps_the_committed_first_attempt_refusal(self) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        fixture.add_effect_attempt()
        status, out, err = fixture.cli()
        self.assertEqual(
            (
                1,
                "",
                "round close blocked: resume: the replanned guide's first attempt "
                f"{identity(fixture.effect_impl)} is committed; resume from its verification "
                f"once that is committed; {next_step(subject.NEXT_IMPL_VERIFY)}\n",
            ),
            (status, out, identity_text(err)),
        )

    def test_pending_attempt_context_selects_only_the_unsuperseded_report(self) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        status, out, err = fixture.preflight()
        self.assertEqual((0, ""), (status, err))
        context = fixture.root / ".git/attempt-context.json"
        context.write_text(out)
        fixture.add_effect_attempt()
        successor = "docs/impl-guides/effect-impl-report-20260101-1510.md"
        fixture.write(
            successor,
            (fixture.root / fixture.effect_impl).read_text()
            + "\n## Superseded report\n\n"
            + f"This report supersedes `{fixture.effect_impl}` for the same delivery round and attempted card subset.\n",
        )
        fixture.commit("publish same-attempt effect report successor")
        self.assertEqual(
            (),
            round_evidence.repair_dispatch_context(
                fixture.root,
                fixture.effect_guide,
                fixture.verification,
                None,
                ["IMPL-8"],
                context,
            ),
        )

    def test_pending_attempt_context_refuses_duplicate_unsuperseded_reports(
        self,
    ) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        status, out, err = fixture.preflight()
        self.assertEqual((0, ""), (status, err))
        context = fixture.root / ".git/attempt-context.json"
        context.write_text(out)
        fixture.add_effect_attempt()

        duplicate = "docs/impl-guides/effect-impl-report-20260101-1501.md"
        fixture.write(
            duplicate,
            (fixture.root / fixture.effect_impl).read_text(encoding="utf-8"),
        )
        fixture.commit("publish duplicate unsuperseded effect attempt report")

        with self.assertRaises(round_evidence.RoundEvidenceError) as refusal:
            round_evidence.repair_dispatch_context(
                fixture.root,
                fixture.effect_guide,
                fixture.verification,
                None,
                ["IMPL-8"],
                context,
            )
        self.assertEqual(
            "invalid attempt context: resume: effect chain omits an unsuperseded "
            "implementation report: "
            f"{identity(fixture.effect_impl)}, {identity(duplicate)}; "
            f"{next_step(round_evidence.ROUTE_REPAIR_PREFLIGHT)}",
            identity_text(str(refusal.exception)),
        )

    def test_missing_or_reordered_original_outcomes_cannot_admit_effect(self) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        for outcomes in (
            list(fixture.root_outcomes[:-1]),
            [
                *fixture.root_outcomes[:-2],
                fixture.root_outcomes[-1],
                fixture.root_outcomes[-2],
            ],
        ):
            with self.subTest(outcomes=outcomes):
                status, out, err = fixture.cli(outcomes=outcomes)
                self.assertEqual((status, out), (1, ""))
                self.assertRegex(err, r"^round close blocked: .*outcome")
        self.assertEqual(fixture.ledger.read_bytes(), fixture.historical_bytes)

    def test_admission_requires_original_roots_before_guide_publication(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            fixture = EffectBranchFixture(Path(directory), roots_to_publish=6)
            fixture.add_effect_guide()
            fixture.add_root_outcome(6)
            status, out, err = fixture.cli()
            self.assertEqual((status, out), (1, ""))
            self.assertRegex(
                err, r"^round close blocked: .*closing outcomes/effect guide"
            )

    def test_accounting_citing_the_ledger_survives_the_observation_it_admits(
        self,
    ) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        fixture.add_effect_attempt()
        fixture.add_effect_verification(observe=False)
        proof = {
            "path": fixture.ledger.resolve()
            .relative_to(fixture.root.resolve())
            .as_posix(),
            "sha256": hashlib.sha256(fixture.ledger.read_bytes()).hexdigest(),
            "supports": ["current_cycle_cost"],
            "reason": "The cycle ledger records the delivery rounds.",
        }
        fixture.accounting["rows"][0]["provenance"].append(proof)
        accounting = fixture.root / ".git/accounting.json"
        accounting.write_text(json.dumps(fixture.accounting))
        argv = [
            "observe",
            "--root",
            str(fixture.root),
            "--ledger",
            str(fixture.ledger),
            "--iter",
            "5",
            "--delivery-round",
            "2",
            "--phase",
            "verification",
            "--guide",
            fixture.effect_guide,
            "--round-cost",
            "1",
            "--progress",
            "**ELI5:** second attempt verified; fresh effect read remains owed",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(
                fixture.root / subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-4.json"
            ),
            "--outcome-accounting",
            str(accounting),
        ]
        for outcome in fixture.root_outcomes:
            argv += ["--outcome", outcome]
        status, _, err = drive(*argv)
        self.assertEqual((status, err), (0, ""))
        fixture.commit("publish public observation of actual second attempt")
        fixture.add_effect_outcome()
        status, _, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        proof["sha256"] = "0" * 64
        status, out, err = fixture.cli()
        self.assertEqual(
            (status, out, err),
            (
                1,
                "",
                "round close blocked: resume/outcome: accounting provenance digest differs"
                + OUTCOME_NEXT
                + "\n",
            ),
        )

    def test_emitted_ref_provenance_cannot_be_repriced_or_rehashed(self) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        original = json.loads(json.dumps(fixture.accounting))
        fixture.accounting["rows"][0]["current_cycle_cost"] = 2
        status, out, err = fixture.cli()
        self.assertEqual((status, out), (1, ""))
        self.assertEqual(
            err,
            "round close blocked: resume/outcome: invalid subject/cycle/cost accounting at emission"
            + OUTCOME_NEXT
            + "\n",
        )
        fixture.accounting = original
        path = fixture.lineage[-1]
        fixture.write(
            path, (fixture.root / path).read_text() + "Contradictory later edit.\n"
        )
        fixture.commit("alter evidence without replacing its historical hash")
        status, out, err = fixture.cli()
        self.assertEqual((status, out), (1, ""))
        self.assertEqual(
            err,
            "round close blocked: resume/outcome: accounting provenance digest differs"
            + OUTCOME_NEXT
            + "\n",
        )

    def test_closing_outcome_without_accounting_names_option_and_schema(self) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        status, out, err = fixture.cli(accounting=False)
        self.assertEqual(
            (status, out, err),
            (
                1,
                "",
                "round close blocked: resume/outcome: omitted EFF or missing entering-ref accounting; "
                "pass --outcome-accounting <file> holding an "
                "outcome-entering-ref-accounting-v1 row for every entering ref"
                + OUTCOME_NEXT
                + "\n",
            ),
        )

    def test_cross_branch_outcome_owner_reuse_refuses(self) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        path = fixture.root / fixture.effect_outcome
        path.write_text(
            path.read_text().replace(
                Path(fixture.effect_outcome).stem, Path(fixture.root_outcomes[0]).stem
            )
        )
        fixture.commit("reuse earlier root outcome owner")
        status, out, err = fixture.cli()
        self.assertEqual((status, out), (1, ""))
        self.assertEqual(
            err,
            "round close blocked: resume/outcome: outcome needs a fresh independent owner"
            + NONE_NEXT
            + "\n",
        )

    def test_cross_branch_verifier_owner_reuse_refuses(self) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        path = fixture.root / fixture.effect_verification
        path.write_text(
            path.read_text().replace('"verification-2"', '"verification-1"')
        )
        fixture.commit("reuse earlier verification owner")
        status, out, err = fixture.cli()
        self.assertEqual((status, out), (1, ""))
        self.assertEqual(
            err,
            "round close blocked: resume: effect verification needs a fresh independent owner"
            + NONE_NEXT
            + "\n",
        )

    def test_public_observe_accepts_authentic_effect_attempt_history(self) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        fixture.add_effect_attempt()
        fixture.add_effect_verification(observe=False)
        accounting = fixture.root / ".git/accounting.json"
        accounting.write_text(json.dumps(fixture.accounting))
        argv = [
            "observe",
            "--root",
            str(fixture.root),
            "--ledger",
            str(fixture.ledger),
            "--iter",
            "5",
            "--delivery-round",
            "2",
            "--phase",
            "verification",
            "--guide",
            fixture.effect_guide,
            "--round-cost",
            "1",
            "--progress",
            "**ELI5:** second attempt verified; fresh effect read remains owed",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(
                fixture.root / subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-4.json"
            ),
            "--outcome-accounting",
            str(accounting),
        ]
        for outcome in fixture.root_outcomes:
            argv += ["--outcome", outcome]
        status, out, err = drive(*argv)
        self.assertEqual((status, err), (0, ""))
        observed = json.loads(out)
        self.assertEqual(observed["refs"], [])
        fixture.commit("publish public observation of actual second attempt")
        fixture.add_effect_outcome()
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        self.assertEqual(json.loads(out)["spent_rounds"], 2)

    def test_duplicate_outcome_and_omitted_committed_effect_segment_refuse(
        self,
    ) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        status, out, err = fixture.cli(
            outcomes=[*fixture.root_outcomes, fixture.outcome]
        )
        self.assertEqual(
            (status, out, err),
            (
                1,
                "",
                "round close blocked: resume/outcome: duplicate outcome report"
                + OUTCOME_NEXT
                + "\n",
            ),
        )
        status, out, err = fixture.cli(
            guide=fixture.guide, verification=fixture.verification
        )
        self.assertEqual(
            (status, out, identity_text(err)),
            (
                1,
                "",
                f"round close blocked: resume: {identity(fixture.outcome)} already starts the replan guide {identity(fixture.effect_guide)}; resume from that guide; "
                + next_step(
                    subject.NEXT_RESUME.replace(
                        "<guide>", identity(fixture.effect_guide)
                    )
                )
                + "\n",
            ),
        )

    def test_same_source_guide_forks_refuse_even_without_timestamp_name(self) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        for path in (
            "docs/impl-guides/alternate-impl-guide-20260101-1410.md",
            "docs/impl-guides/alternate.md",
        ):
            with self.subTest(path=path):
                fixture.write(path, (fixture.root / fixture.effect_guide).read_text())
                fixture.commit("fork one emitted effect source into two guides")
                status, out, err = fixture.cli()
                self.assertEqual(
                    (status, out, identity_text(err)),
                    (
                        1,
                        "",
                        f"round close blocked: resume: replan source {identity(fixture.verification)} starts more than one guide: {identity(path)}"
                        + NONE_NEXT
                        + "\n",
                    ),
                )
                (fixture.root / path).unlink()
                fixture.commit("remove isolated negative fixture fork")

    def test_effect_source_package_and_card_mapping_must_match(self) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        path = fixture.root / fixture.effect_guide
        original = path.read_text()
        variants = (
            (
                original.replace(
                    f"**Source:** `{fixture.outcome}`",
                    f"**Source:** `{fixture.root_outcomes[0]}`",
                    1,
                ),
                "round close blocked: effect replan card sources must belong only to its exact outcome report\n",
            ),
            (
                original.replace(
                    "**Start profile:** default", "**Start profile:** economy"
                ),
                "round close blocked: resume: guide and Goal package identity differ"
                + NONE_NEXT
                + "\n",
            ),
            (
                original.replace(fixture.effect, fixture.refs[0]),
                f"round close blocked: {identity(fixture.refs[0])!r} must name a EFF- identity\n",
            ),
        )
        for modified, expected in variants:
            with self.subTest(expected=expected):
                path.write_text(modified)
                fixture.commit("alter proposed effect guide identity")
                status, out, err = fixture.cli()
                self.assertEqual(
                    (status, out, identity_text(err)), (1, "", identity_text(expected))
                )
                path.write_text(original)
                fixture.commit("restore isolated negative fixture guide")

    def test_missing_effect_implementation_cannot_be_inferred_from_verdict(
        self,
    ) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        (fixture.root / fixture.effect_impl).unlink()
        fixture.commit("remove the purported effect implementation")
        status, out, err = fixture.cli()
        self.assertEqual(
            (status, out, identity_text(err)),
            (
                1,
                "",
                f"round close blocked: artifact path {identity(fixture.effect_impl)!r} resolves to 0 files"
                + NONE_NEXT
                + "\n",
            ),
        )

    def test_attempt_three_cannot_extend_the_two_attempt_package(self) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        impl = "docs/impl-guides/effect-impl-report-20260101-1800.md"
        verification = "docs/impl-guides/effect-verify-report-20260101-1900.md"
        fixture.write(
            impl,
            fixture.implementation_text(fixture.effect_guide, 3, (8,)).replace(
                f"**Source:** `{fixture.effect_guide}`, `none`",
                f"**Source:** `{fixture.effect_guide}`, `{fixture.effect_verification}`",
            ),
        )
        fixture.commit("purport to begin disallowed third implementation")
        fixture.write(
            verification,
            fixture.verification_text(fixture.effect_guide, impl, 3, (8,))
            .replace(
                f"**Source:** `{fixture.effect_guide}`, `{impl}`, `none`",
                f"**Source:** `{fixture.effect_guide}`, `{impl}`, `{fixture.effect_verification}`",
            )
            .replace(
                "**Previous verification-chain head:** `none`",
                f"**Previous verification-chain head:** `{fixture.effect_verification}`",
            ),
        )
        fixture.commit("purport to verify attempt three under bound two")
        status, out, err = fixture.cli(verification=verification)
        self.assertEqual(
            (status, out, err),
            (
                1,
                "",
                "round close blocked: resume: verification needs a Delivery round within its recorded bound and the current package bound"
                + NONE_NEXT
                + "\n",
            ),
        )

    def test_effect_outcome_cannot_precede_actual_verification_or_observation(
        self,
    ) -> None:
        for before_verification in (True, False):
            with (
                self.subTest(before_verification=before_verification),
                tempfile.TemporaryDirectory() as directory,
            ):
                fixture = EffectBranchFixture(Path(directory))
                fixture.add_effect_guide()
                fixture.add_effect_attempt()
                if not before_verification:
                    fixture.add_effect_verification(observe=False)
                fixture.add_effect_outcome()
                if before_verification:
                    fixture.add_effect_verification()
                else:
                    fixture.record_observation(
                        5, 2, set(), set(), set(), guide=fixture.effect_guide
                    )
                    fixture.commit(
                        "observe completed attempt after already-published outcome"
                    )
                status, out, err = fixture.cli()
                self.assertEqual(
                    (status, out, err),
                    (
                        1,
                        "",
                        "round close blocked: resume/outcome: report precedes its observation or prior outcome"
                        + NONE_NEXT
                        + "\n",
                    ),
                )

    def test_unsuperseded_effect_implementation_is_not_silently_omitted(self) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        extra = "docs/impl-guides/effect-impl-report-20260101-1510.md"
        fixture.write(extra, fixture.implementation_text(fixture.effect_guide, 2, (8,)))
        fixture.commit("publish competing unsuperseded effect implementation")
        status, out, err = fixture.cli()
        self.assertEqual(
            (status, out, identity_text(err)),
            (
                1,
                "",
                f"round close blocked: resume: effect chain omits an unsuperseded implementation report: {identity(extra)}"
                + NONE_NEXT
                + "\n",
            ),
        )

    def test_parallel_effect_verification_is_not_silently_omitted(self) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        extra = "docs/impl-guides/parallel-effect-reading.md"
        fixture.write(
            extra,
            fixture.verification_text(
                fixture.effect_guide, fixture.effect_impl, 2, (8,)
            ).replace("verification-2", "parallel-independent-verifier"),
        )
        fixture.commit("publish independently owned parallel effect verification")
        status, out, err = fixture.cli()
        self.assertEqual(
            (status, out, identity_text(err)),
            (
                1,
                "",
                f"round close blocked: resume: effect verification chain omits a committed report: {identity(extra)}"
                + NONE_NEXT
                + "\n",
            ),
        )

    def test_explicit_same_attempt_effect_successor_keeps_cost_two(self) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        successor = "docs/impl-guides/effect-impl-report-20260101-1510.md"
        fixture.write(
            successor,
            (fixture.root / fixture.effect_impl).read_text()
            + "\n## Superseded report\n\n"
            + f"This report supersedes `{fixture.effect_impl}` for the same delivery round and attempted card subset.\n",
        )
        fixture.commit("publish explicit same-attempt report successor")
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(
            (
                result["phase"],
                result["spent_rounds"],
                result["completed_current_rounds"],
            ),
            ("outcome", 2, 2),
        )
        self.assertEqual(result["effect_pending"], [])

    def test_effect_guide_reports_accept_their_own_source_or_the_goal_roots(
        self,
    ) -> None:
        for label, declared in (
            ("the guide's own EFF source", (EffectBranchFixture.outcome,)),
            ("the Goal roots", EffectBranchFixture.sources),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as directory:
                fixture = EffectBranchFixture(Path(directory))
                fixture.complete_effect_branch(source_reports=declared)
                status, out, err = fixture.cli()
                self.assertEqual((status, err), (0, ""))
                state = json.loads(out)
                self.assertEqual(
                    (
                        state["spent_rounds"],
                        state["effect_pending"],
                        [identity(path) for path in state["replayed_outcomes"]],
                    ),
                    (2, [], [identity(path) for path in fixture.all_outcomes]),
                )

    def test_effect_guide_reports_refuse_every_other_source_reports(self) -> None:
        for label, declared in (
            ("an unrelated report", (EffectBranchFixture.root_outcomes[0],)),
            (
                "its own source and a root",
                (EffectBranchFixture.outcome, EffectBranchFixture.sources[0]),
            ),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as directory:
                fixture = EffectBranchFixture(Path(directory))
                fixture.complete_effect_branch(source_reports=declared)
                self.assertEqual(
                    fixture.cli(),
                    (1, "", SOURCE_REPORTS_REFUSAL),
                )

    def test_first_guide_reports_cannot_declare_an_effect_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            fixture = FirstGuideEffectSourceFixture(Path(directory))
            self.assertEqual(
                fixture.cli(guide=fixture.guide), (1, "", SOURCE_REPORTS_REFUSAL)
            )
            fixture.add_effect_guide()
            self.assertEqual(fixture.cli(), (1, "", SOURCE_REPORTS_REFUSAL))
