"""Public reconstruction of an EFF branch after committed root history."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from pathlib import Path

from tests.artifact_layout import identity
from tests.test_round_close import (
    LEDGER,
    budget_decision,
    drive,
    git,
    machine_refusal,
)
from tests.test_round_close_outcome_resume import OutcomeResumeFixture
from tools import round_close as subject
from tools import round_evidence, wave_driver
from tools.protected_runtime_record import canonical_json
from tools.refusal_route import next_step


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
    """Seven roots, sixteen refs and a real observation Git history."""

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

    # Hook: `Source reports` the First guide's implementation and verification
    # declare; None omits the field, as every other fixture does.
    first_source_reports: tuple[str, ...] | None = None
    parent = "none — standalone goal"

    def __init__(
        self,
        root: Path,
        *,
        roots_to_publish: int = 7,
        round_bound: int = 2,
        last_root_below_floor: bool = False,
        stall_window: int | None = None,
    ) -> None:
        root = root.resolve()
        self.root, self.ledger = root, root / "ledger.md"
        self.round_bound = round_bound
        self.last_root_below_floor = last_root_below_floor
        git(root, "init", "--quiet")
        git(root, "config", "user.email", "effect@example.invalid")
        git(root, "config", "user.name", "Effect fixture")
        self.package = (
            f"**Goal doc:** `{self.goal}`\n**First guide:** `{self.guide}`\n"
            f"**Parent cycle:** `{self.parent}`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        bounds = f"**Round bound:** {self.round_bound}\n"
        if stall_window is not None:
            bounds += f"**Stall window:** {stall_window}\n"
        self.write(
            self.goal,
            "# Goal\n\n"
            + self.package
            + "**Source reports:** "
            + ", ".join(f"`{source}`" for source in self.sources)
            + f"\n{bounds}\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n"
            "| BC-1 | marker is available | independent marker reading |\n",
        )
        if self.parent != "none — standalone goal":
            self.write(
                self.parent,
                "# Cycle plan\n\n" + self.package + bounds,
            )
        for source, count in zip(self.sources, self.root_counts, strict=True):
            severity = (
                "low"
                if last_root_below_floor and source == self.sources[-1]
                else "medium"
            )
            text = (
                "# Findings\n\n## Findings\n\n"
                "| ID | Severity | Location | Problem | Recommendation |\n|---|---|---|---|---|\n"
                + "".join(
                    f"| OP-{i:02} | {severity} | src/product.py | marker absent | retain marker |\n"
                    for i in range(1, count + 1)
                )
                + "\n## Expected effects\n\n| Finding | Observable | Read how | Value at emission |\n|---|---|---|---|\n"
                + "".join(
                    f"| `{source}#OP-{i:02}` | product marker | independent fixture read | absent |\n"
                    for i in range(1, count + 1)
                )
            )
            scope = ", ".join(f"`OP-{i:02}`" for i in range(1, count + 1))
            text += self.handoff(
                "operator",
                "open",
                scope,
            )
            self.write(source, text)
        self.card_sources = self.build_card_sources()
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
        self.record_observation(0, 0, set(self.refs), set(), set(self.refs))
        self.base = self.commit("initial seven-root package")
        self.write(
            self.impl,
            self.implementation_text(
                self.guide, 1, range(1, 8), source_reports=self.first_source_reports
            ),
        )
        self.record_observation(1, 1, set(self.refs), set(), set(self.refs))
        self.commit("attempt one records its complete target subset")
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
        self.record_observation(2, 1, set(), set(self.refs), set())
        self.commit("independent clean verification closes sixteen refs")
        self.record_observation(3, 1, set(), set(), set())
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

    @property
    def refs(self) -> tuple[str, ...]:
        """Every finding this cycle targets."""
        return tuple(
            self.ref(index, number)
            for index, count in enumerate(self.root_counts)
            if index != 6 or not self.last_root_below_floor
            for number in range(1, count + 1)
        )

    def build_card_sources(self) -> dict[int, list[str]]:
        """The fixed map from card number to the findings it sources."""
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
            4: [self.ref(4, 4)]
            + ([self.ref(6, 1)] if not self.last_root_below_floor else []),
            5: [self.ref(2, 1)],
            6: [self.ref(5, 2)],
            7: [self.ref(0, 2)],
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
            f"**Cycle plan:** `{self.parent}`\n\n"
            + LEDGER.replace(
                "\n## A prose section",
                "\n" + "\n".join(self.rows) + "\n\n## A prose section",
            )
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
            f"| {number} | {delivery} | {'package' if number == 0 else 'implementation' if number < 2 else 'verification'} | `{subject.open_set_digest(opened)}` · {len(opened)} | {subject._ref_cell(sorted(left))} | {subject._ref_cell(sorted(entered or set()))} | {subject._ref_cell(sorted(target))} | `{guide or self.guide}` | {0 if number == 0 else 1} | independently recorded | none | none |"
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

    def add_root_outcome(self, index: int) -> None:
        source, path = self.sources[index], self.root_outcomes[index]
        refs = [self.ref(index, i) for i in range(1, self.root_counts[index] + 1)]
        self.write(
            path,
            self.outcome_text(
                source,
                path,
                self.verification,
                refs,
                unavailable=self.ref(5, 2) if index == 5 else None,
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
    ) -> str:
        text = f"# Outcome review\n\n**Source report:** `{source}`\n**Closing report:** `{closing}`\n**Mode:** closing\n\n## Measurements\n\n| Finding | Class | Observable | Value at emission | Value now | Read how |\n|---|---|---|---|---|---|\n"
        text += "".join(
            f"| `{ref}` | {'not read' if ref == unavailable else 'achieved'} | product marker | absent | {'unavailable' if ref == unavailable else 'present'} | independent fixture read |\n"
            for ref in refs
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
                4,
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

    def launch(
        self,
        *,
        guide: str | None = None,
        verification: str | None = None,
        outcomes=None,
        accounting: bool = True,
    ) -> tuple[int, str, str]:
        """What the machine a launch asks says to `cli`'s own options.

        Its refusals stand until W2; `said` gives the state `resume` prints beside.
        """
        verified = (self.root / self.effect_verification).exists()
        refusal = machine_refusal(
            admitted=True,
            root=self.root,
            guide=guide or self.effect_guide,
            verification=verification
            or (self.effect_verification if verified else self.verification),
            ledger=self.ledger,
            outcomes=self.all_outcomes if outcomes is None else outcomes,
            outcome_accounting=self.accounting if accounting else None,
        )
        return 1, "", f"{refusal}\n"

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


class InCycleEffectBranchFixture(EffectBranchFixture):
    parent = "docs/impl-guides/package-cycle-plan.md"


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
            ("effect plan", 1, 3, 3),
        )
        fixture.add_effect_guide()
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual((result["spent_rounds"], result["round_bound"]), (1, 2))
        self.assertEqual((result["phase"], result["next_attempt"]), ("implement", 2))
        self.assertEqual(result["outcome_pending"], [])
        self.assertEqual(result["outcome_accounting"], before["outcome_accounting"])
        self.assertEqual([], result["outcome_accounting"]["rows"])
        self.assertEqual(fixture.ledger.read_bytes(), fixture.historical_bytes)

    def test_a_not_read_effect_closes_through_the_ordinary_eff_replan(self) -> None:
        fixture = self.fixture
        self.assertIsNone(
            importlib.util.find_spec("tools.outcome_measurement_recovery")
        )
        status, out, err = fixture.cli(guide=fixture.guide)
        self.assertEqual((status, err), (0, ""))
        queued = json.loads(out)
        self.assertEqual(
            (queued["phase"], queued["cycle_complete"]), ("effect plan", False)
        )
        # The effect stands in no row yet, so the observation comes before its replan.
        self.assertTrue(queued["next_action"].startswith("write O(4): "))
        self.assertEqual(
            [
                (item["refs"], item["branch_origin"])
                for item in queued["effect_pending"]
            ],
            [
                (
                    [identity(f"{fixture.root_outcomes[5]}#EFF-01")],
                    identity(fixture.sources[5]),
                )
            ],
        )
        fixture.complete_effect_branch()
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        closed = json.loads(out)
        self.assertEqual(
            (closed["cycle_complete"], closed["effect_pending"], closed["stop_reason"]),
            (True, [], None),
        )

    def test_completed_branch_is_idempotent_and_retains_round_cost(self) -> None:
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
            (state["raw_ledger_iteration"], state["ledger_iteration"]), (4, 4)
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
        self.assertEqual([], state["outcome_accounting"]["rows"])
        self.assertEqual(result, fixture.cli())
        self.assertEqual(fixture.ledger.read_bytes(), ledger_before)
        self.assertEqual(git(fixture.root, "rev-parse", "HEAD"), head_before)
        self.assertEqual(
            fixture.historical_snapshots,
            {path: path.read_bytes() for path in fixture.historical_snapshots},
        )
        lines = fixture.ledger.read_text().splitlines()
        self.assertEqual(
            tuple(line for line in lines if line in fixture.historical_rows),
            fixture.historical_rows,
        )

    def test_reemitted_effect_counts_the_completed_branch_round_without_accounting(
        self,
    ):
        fixture = self.fixture
        fixture.add_effect_guide()
        fixture.add_effect_attempt()
        fixture.add_effect_verification()
        fixture.add_effect_outcome(classification="not read")
        machine, summary = subject.resume_machine(
            root=fixture.root,
            guide=fixture.effect_guide,
            verification=fixture.effect_verification,
            ledger=fixture.ledger,
            outcomes=fixture.all_outcomes,
        )
        (entry,) = machine.pointers.entering_ref_accounting
        self.assertEqual(f"{fixture.effect_outcome}#EFF-01", entry.ref)
        self.assertEqual((1, 2), (entry.prior_cycle_count, entry.current_cycle_cost))
        self.assertEqual([], summary["outcome_accounting"]["rows"])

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
        result["state"]["next_attempt"] = 1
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
        segments = subject._guide_segments(
            fixture.root,
            guide=fixture.effect_guide,
            verification=fixture.effect_verification,
            pending_attempt=pending_attempt,
            package=package,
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
            "invalid attempt context: attempt is no longer admitted: an implementation "
            "attempt is already admitted; run /impl-verify; "
            f"{next_step(round_evidence.ROUTE_REPAIR_PREFLIGHT)}",
            str(card_refusal.exception),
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
        self.assertEqual((0, False, [identity(fixture.effect)], 0), fixture.said())
        status, out, err = fixture.launch()
        self.assertEqual(
            (
                1,
                "",
                "round close blocked: resume: the replanned guide's first attempt "
                f"{identity(fixture.effect_impl)} is committed; reuse evidence with round_gaps "
                "and merge_collections in tools/round_evidence.py, then resume from its verification "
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

    def test_an_attempt_reported_twice_keeps_its_context_and_one_round(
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

        # The same attempt reported twice is one attempt and costs one round.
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
        state = subject.cycle_state(
            fixture.root, fixture.effect_guide, ledger=fixture.ledger
        )
        self.assertEqual(2, state.spent)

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
                self.assertEqual(
                    (0, False, [identity(fixture.effect)], 0),
                    fixture.said(outcomes=outcomes),
                )
                status, out, err = fixture.launch(outcomes=outcomes)
                self.assertEqual((status, out), (1, ""))
                # A root left out stays queued; the machine refuses before the branch.
                self.assertRegex(
                    err, r"^round close blocked: .*(outcome|next queued branch)"
                )
        self.assertEqual(fixture.ledger.read_bytes(), fixture.historical_bytes)

    def test_admission_requires_original_roots_before_guide_publication(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            fixture = EffectBranchFixture(Path(directory), roots_to_publish=6)
            fixture.add_effect_guide()
            fixture.add_root_outcome(6)
            self.assertEqual((0, False, [identity(fixture.effect)], 0), fixture.said())
            status, out, err = fixture.launch()
            self.assertEqual((status, out), (1, ""))
            self.assertRegex(
                err, r"^round close blocked: .*closing outcomes/effect guide"
            )

    def test_effect_replan_waits_for_all_original_root_outcomes(self) -> None:
        for below_floor in (False, True):
            with self.subTest(below_floor=below_floor):
                self.check_missing_root_outcome(below_floor=below_floor)

    def check_missing_root_outcome(self, *, below_floor: bool) -> None:
        with tempfile.TemporaryDirectory() as directory:
            fixture = InCycleEffectBranchFixture(
                Path(directory), roots_to_publish=6, last_root_below_floor=below_floor
            )
            guide = fixture.guide_text({8: [fixture.effect]}, effect=True)

            def check() -> subprocess.CompletedProcess[str]:
                fixture.write(fixture.effect_guide, guide)
                git(fixture.root, "add", "--", fixture.effect_guide)
                return subprocess.run(
                    [
                        sys.executable,
                        str(subject.TOOLKIT_ROOT / "references/finding_guard.py"),
                        "check",
                        "--root",
                        str(fixture.root),
                        "--base",
                        "HEAD",
                    ],
                    text=True,
                    capture_output=True,
                    check=False,
                )

            before = check()
            with self.subTest("draft"):
                self.assertEqual(1, before.returncode, before.stdout)
                self.assertIn(
                    "effect guide requires the next queued branch", before.stderr
                )
            fixture.commit("publish the premature guide despite the draft check")
            status, refusal, err = fixture.preflight()
            self.assertEqual(1, status, err)
            with self.subTest("same refusal"):
                launch_reason = json.loads(refusal)["reason"].partition(
                    f"{fixture.effect_guide}: "
                )[2]
                self.assertEqual(
                    f"ERROR: {fixture.effect_guide}: {launch_reason.split('; Next:')[0]}\n",
                    before.stderr,
                )
            fixture.add_effect_attempt()
            fixture.add_effect_verification()
            fixture.add_effect_outcome()
            state = subject.cycle_state(
                fixture.root, fixture.effect_guide, ledger=fixture.ledger
            )
            with self.subTest("committed evidence"):
                self.assertEqual(
                    (False, (fixture.sources[6],)),
                    (state.complete, state.outcome_pending),
                )
                owed = (
                    f"{fixture.sources[6]}: no closing outcome measures this root at the original verification"
                    if below_floor
                    else f"{fixture.ref(6, 1)}: no closing outcome of {fixture.sources[6]} measures it"
                )
                self.assertIn(owed, state.owed)
            git(fixture.root, "reset", "--hard", "HEAD~4")
            fixture.add_root_outcome(6)
            after = check()
            self.assertEqual(0, after.returncode, after.stderr)

    def test_two_roots_emit_effects_measured_in_separate_rounds(self) -> None:
        self.measure_two_root_effects(retry=False)

    def test_first_root_retains_its_place_when_its_effect_is_reemitted(self) -> None:
        self.measure_two_root_effects(retry=True)

    def test_outcomes_of_two_roots_in_one_commit_keep_both_branches(self) -> None:
        self.measure_two_root_effects(retry=False, joined=True)

    def test_iv_replan_between_two_original_effect_branches_completes(self) -> None:
        self.measure_two_root_effects(retry=False, target_iv=True)

    def test_first_pass_names_an_unusable_parked_decision(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            fixture = InCycleEffectBranchFixture(Path(directory))
            fixture.add_effect_guide()
            decision = "docs/audits/operator-decisions-20260101-1800.md#D-01"
            result = round_evidence.repair_preflight(
                fixture.root,
                fixture.effect_guide,
                fixture.verification,
                fixture.ledger,
                None,
                ["IMPL-8"],
                parked=[decision],
            )
            self.assertEqual(False, result["launch_admitted"])
            self.assertEqual(
                f"{decision} parks nothing: no single entry D-01 is committed in a decision register at HEAD",
                result["reason"],
            )

    def measure_two_root_effects(
        self, *, retry: bool, joined: bool = False, target_iv: bool = False
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            fixture = InCycleEffectBranchFixture(
                Path(directory),
                roots_to_publish=6,
                round_bound=5 if retry else 4 if target_iv else 3,
                stall_window=5 if retry else None,
            )
            second = fixture.root_outcomes[6]
            second_ref = f"{second}#EFF-01"
            fixture.write(
                second,
                fixture.outcome_text(
                    fixture.sources[6],
                    second,
                    fixture.verification,
                    [fixture.ref(6, 1)],
                    unavailable=fixture.ref(6, 1),
                ).replace(f"{fixture.effect_guide}#IMPL-8", f"{fixture.guide}#IMPL-4"),
            )
            second_accounting = deepcopy(fixture.accounting["rows"][0])
            second_accounting["ref"] = second_ref
            proof = second_accounting["provenance"][0]
            proof["path"] = second
            proof["sha256"] = hashlib.sha256(
                (fixture.root / second).read_bytes()
            ).hexdigest()
            fixture.accounting["rows"].append(second_accounting)
            fixture.write(
                "docs/cycle-state/evidence/accounting.json",
                canonical_json(fixture.accounting),
            )
            fixture.commit("publish the second root effect")
            if joined:
                added = git(
                    fixture.root, "log", "--format=%H", "--", fixture.outcome
                ).split()[-1]
                git(fixture.root, "reset", "--soft", f"{added}^")
                fixture.commit("publish the outcomes of every root")
            fixture.add_effect_guide()
            fixture.add_effect_attempt()
            if target_iv:
                self.deliver_effect_iv(fixture, second_ref)
            else:
                fixture.add_effect_verification(observe=False)
                fixture.record_observation(
                    4,
                    2,
                    {second_ref},
                    set(),
                    {second_ref},
                    guide=fixture.effect_guide,
                    entered={second_ref},
                )
                fixture.commit("the next root effect stays open")
                observation = wave_driver._validate_outcome_observation(
                    fixture.root,
                    git(fixture.root, "rev-parse", "HEAD"),
                    fixture.ledger,
                    guide=fixture.effect_guide,
                    verification=fixture.effect_verification,
                    source=fixture.outcome,
                )
                self.assertEqual(4, observation["iteration"])
                fixture.add_effect_outcome(
                    classification="not read" if retry else "achieved"
                )
            next_guide = "docs/impl-guides/second-effect-impl-guide-20260101-1800.md"
            guide_text = fixture.guide_text({8: [second_ref]}, effect=True).replace(
                f"`{fixture.outcome}`", f"`{second}`"
            )

            def draft(guide: str, text: str) -> list[str]:
                fixture.write(guide, text)
                try:
                    return subject.prospective_replan_errors(
                        fixture.root, guide, text=text
                    )
                finally:
                    (fixture.root / guide).unlink()

            def deliver(
                guide: str,
                text: str,
                delivery: int,
                source: str,
                closing_head: str,
                remaining: set[str],
            ) -> str:
                fixture.write(guide, text)
                fixture.commit("plan the next queued effect")
                with self.subTest("launch", source=source):
                    result = round_evidence.repair_preflight(
                        fixture.root,
                        guide,
                        closing_head,
                        fixture.ledger,
                        None,
                        ["IMPL-8"],
                        # The committed root outcomes supply the missing evidence.
                        outcomes=tuple(outcomes[:1] if target_iv else outcomes),
                        outcome_accounting=fixture.accounting,
                        recheck_readers=False,
                    )
                    context = fixture.root / ".git/replan-attempt-context.json"
                    context.write_text(canonical_json(result))
                    self.assertTrue(
                        round_evidence.effect_first_pass_admission(
                            fixture.root,
                            guide,
                            text,
                            {"feedback": source},
                            ["IMPL-8"],
                            context,
                            closing_head,
                        )
                    )
                    self.assertEqual(
                        (True, [f"{guide}#IMPL-8"], delivery, delivery - 1, None),
                        (
                            result["launch_admitted"],
                            result["attempted_cards"],
                            result["state"]["next_attempt"],
                            result["state"]["spent_rounds"],
                            result["reason"],
                        ),
                    )
                    if not target_iv:
                        legacy_machine, replay = subject.replay_chain(
                            fixture.root,
                            guide=guide,
                            verification=closing_head,
                            ledger=fixture.ledger,
                        )
                        self.assertEqual(
                            (
                                result["attempted_cards"],
                                result["inputs"]["verification"],
                                result["state"]["next_attempt"],
                                result["state"]["replayed_outcomes"],
                            ),
                            (
                                sorted(legacy_machine.target_cards),
                                replay["guide_chain"][-1]["source_verification"],
                                replay["next_attempt"],
                                replay["replayed_outcomes"],
                            ),
                        )
                implementation = guide.replace("-guide-", "-report-")
                verification = guide.replace("-impl-guide-", "-verify-report-")
                fixture.write(
                    implementation, fixture.implementation_text(guide, delivery, (8,))
                )
                fixture.base = fixture.commit("implement the next effect")
                fixture.write(
                    verification,
                    fixture.verification_text(guide, implementation, delivery, (8,)),
                )
                ref = f"{source}#EFF-01"
                fixture.record_observation(
                    len(fixture.rows),
                    delivery,
                    remaining,
                    {ref},
                    remaining,
                    guide=guide,
                )
                fixture.commit("verify the next effect and observe its closure")
                after = subject.cycle_state(fixture.root, guide, ledger=fixture.ledger)
                with self.subTest("await measurement", source=source):
                    self.assertEqual(
                        (False, "effect"), (after.complete, after.next_step()[0])
                    )
                outcome = f"docs/audits/outcome-review-effect-round-{delivery}-20260101-1900.md"
                fixture.write(
                    outcome, fixture.outcome_text(source, outcome, verification, [ref])
                )
                fixture.commit("read the branch outcome")
                outcomes.append(outcome)
                return verification

            outcomes = fixture.all_outcomes
            if retry:
                fixture.write(RETAINED_ACCOUNTING, canonical_json(fixture.accounting))
                fixture.commit("retain accounting for all three emitted effects")
                retry_ref = f"{fixture.effect_outcome}#EFF-01"
                retry_guide = (
                    "docs/impl-guides/retry-effect-impl-guide-20260101-1730.md"
                )
                retry_text = fixture.guide_text({8: [retry_ref]}, effect=True).replace(
                    f"`{fixture.outcome}`", f"`{fixture.effect_outcome}`"
                )
                # The observation preceding the retry must account for its entering ref.
                fixture.record_observation(
                    5,
                    2,
                    {retry_ref, second_ref},
                    set(),
                    {retry_ref, second_ref},
                    guide=fixture.effect_guide,
                    entered={retry_ref},
                )
                fixture.commit("observe the reemitted effect in its original branch")
                with self.subTest("draft skips first branch"):
                    self.assertTrue(draft(next_guide, guide_text))
                with self.subTest("draft continues first branch"):
                    self.assertEqual([], draft(retry_guide, retry_text))
                deliver(
                    retry_guide,
                    retry_text,
                    3,
                    fixture.effect_outcome,
                    fixture.effect_verification,
                    {second_ref},
                )

            before = subject.cycle_state(
                fixture.root, fixture.effect_guide, ledger=fixture.ledger
            )
            self.assertEqual(
                (False, "replan"), (before.complete, before.next_step()[0])
            )

            self.assertTrue(
                draft(
                    next_guide,
                    guide_text.replace(
                        f"**Source:** `{second_ref}`",
                        f"**Source:** `{second_ref}`, `{fixture.effect}`",
                    ),
                )
            )
            for parent in (
                "docs/cycle-state/another-plan.md",
                "none — standalone goal",
            ):
                with self.subTest("draft of another cycle", parent=parent):
                    foreign = re.sub(
                        r"(\*\*Parent cycle:\*\*) `[^`]+`",
                        rf"\1 `{parent}`",
                        guide_text,
                    )
                    self.assertNotEqual(guide_text, foreign)
                    self.assertTrue(draft(next_guide, foreign))
            with self.subTest("draft next branch"):
                self.assertEqual([], draft(next_guide, guide_text))
            delivery = 4 if retry or target_iv else 3
            verification = deliver(
                next_guide, guide_text, delivery, second, fixture.verification, set()
            )
            state = subject.cycle_state(fixture.root, next_guide, ledger=fixture.ledger)
            with self.subTest("complete"):
                self.assertEqual(
                    (True, delivery, delivery, ()),
                    (state.complete, state.spent, state.completed, state.owed),
                    state.contradictions,
                )
            if target_iv:
                status, out, err = fixture.cli(
                    guide=next_guide, verification=verification
                )
                self.assertEqual(0, status, err)
                result = json.loads(out)
                self.assertEqual(
                    (True, 4, [], []),
                    (
                        result["cycle_complete"],
                        result["spent_rounds"],
                        result["effect_pending"],
                        result["owed"],
                    ),
                )
                return
            machine, legacy = subject.replay_chain(
                fixture.root,
                guide=next_guide,
                verification=verification,
                ledger=fixture.ledger,
                outcomes=outcomes,
                outcome_accounting=fixture.accounting,
            )
            self.assertEqual(
                (True, delivery, []),
                (
                    machine.outcomes.empty,
                    legacy["spent_rounds"],
                    legacy["effect_pending"],
                ),
            )

    def deliver_effect_iv(self, fixture: EffectBranchFixture, pending: str) -> None:
        head = fixture.effect_verification
        ref = f"{head}#IV-01"
        text = fixture.verification_text(
            fixture.effect_guide, fixture.effect_impl, 2, (8,)
        )
        findings = (
            "## Findings\n\n"
            "| ID | Severity | Card | Problem | Recommendation |\n"
            "|---|---|---|---|---|\n"
            "| IV-01 | medium | IMPL-8 | marker needs a follow-up | verify marker |\n\n"
        )
        fixture.write(
            head,
            text.replace("## Handoff", findings + "## Handoff", 1).replace(
                f"- Scope: `{fixture.effect_guide}#IMPL-8`",
                f"- Scope: `{fixture.effect_guide}#IMPL-8`, `IV-01`",
            ),
        )
        fixture.record_observation(
            4,
            2,
            {ref, pending},
            set(),
            {ref, pending},
            guide=fixture.effect_guide,
            entered={ref, pending},
        )
        fixture.commit("verify the effect and record its follow-up IV")

        guide = TARGET_IV_GUIDE
        text = fixture.guide_text({9: [ref]}, effect=True).replace(
            f"`{fixture.outcome}`", f"`{head}`"
        )
        fixture.write(guide, text)
        self.assertEqual(
            [],
            subject.prospective_replan_errors(
                fixture.root, guide, text=text, ledger=fixture.ledger
            ),
        )
        fixture.commit("replan the IV before the next effect branch")
        status, out, err = fixture.cli(guide=guide, verification=head)
        self.assertEqual(0, status, err)
        self.assertEqual(3, json.loads(out)["next_attempt"], out)
        result = round_evidence.repair_preflight(
            fixture.root,
            guide,
            head,
            fixture.ledger,
            None,
            ["IMPL-9"],
        )
        self.assertEqual(
            (True, [f"{guide}#IMPL-9"], 3),
            (
                result["launch_admitted"],
                result.get("attempted_cards"),
                result["state"]["next_attempt"],
            ),
            result,
        )
        implementation = guide.replace("-impl-guide-", "-impl-report-")
        verification = guide.replace("-impl-guide-", "-verify-report-")
        fixture.write(
            implementation, fixture.implementation_text(guide, 3, (9,), feedback=head)
        )
        fixture.base = fixture.commit("implement the IV replan")
        text = (
            fixture.verification_text(guide, implementation, 3, (9,))
            .replace(f"`{implementation}`, `none`", f"`{implementation}`, `{head}`")
            .replace(
                "**Previous verification-chain head:** `none`",
                f"**Previous verification-chain head:** `{head}`",
            )
        )
        fixture.write(verification, text)
        fixture.record_observation(5, 3, {pending}, {ref}, {pending}, guide=guide)
        fixture.commit("verify the IV replan")
        fixture.write(
            fixture.effect_outcome,
            fixture.outcome_text(
                fixture.outcome, fixture.effect_outcome, verification, [fixture.effect]
            ),
        )
        fixture.commit("read the first effect after the IV")

    def test_legacy_accounting_citing_the_ledger_does_not_change_observe(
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
            "4",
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
                fixture.root / subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-3.json"
            ),
            "--outcome-accounting",
            str(accounting),
        ]
        for outcome in fixture.root_outcomes:
            argv += ["--outcome", outcome]
        status, _, err = drive(*argv)
        self.assertEqual(
            (status, err),
            (
                0,
                "round close: --phase verification is not used; the row records "
                "verify clean\n",
            ),
        )
        fixture.commit("publish public observation of actual second attempt")
        fixture.add_effect_outcome()
        status, _, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        proof["sha256"] = "0" * 64
        self.assertEqual((0, True, [], 0), fixture.said())

    def test_closing_outcome_replays_without_accounting(self) -> None:
        fixture = self.fixture
        fixture.complete_effect_branch()
        self.assertEqual((0, True, [], 0), fixture.said(accounting=False))
        machine, state = subject.resume_machine(
            root=fixture.root,
            guide=fixture.effect_guide,
            verification=fixture.effect_verification,
            ledger=fixture.ledger,
            outcomes=fixture.all_outcomes,
        )
        self.assertTrue(machine.outcomes.empty)
        self.assertEqual((2, []), (state["spent_rounds"], state["effect_pending"]))

    def test_goal_debt_at_an_effect_head_keeps_the_effect_source_due(self) -> None:
        fixture = self.fixture
        fixture.add_effect_guide()
        fixture.add_effect_attempt()
        fixture.add_effect_verification()
        report = fixture.outcome_text(
            fixture.outcome,
            fixture.effect_outcome,
            fixture.effect_verification,
            [fixture.effect],
        )
        fixture.write(
            fixture.effect_outcome,
            report
            + (
                "\n## Business criteria\n\n"
                "| Criterion | Judgment | Evidence |\n|---|---|---|\n"
                "| BC-1 | not measured | reader unavailable |\n"
            ),
        )
        fixture.commit("retain a business judgment still owed at the effect head")
        status, output, error = fixture.cli(accounting=False)
        state = json.loads(output)
        self.assertEqual(
            (0, False, []),
            (status, state["cycle_complete"], state["outcome_pending"]),
            error,
        )
        self.assertIn("fresh independent closing outcome", state["next_action"])
        head = git(fixture.root, "rev-parse", "HEAD")
        observation = wave_driver._validate_outcome_observation(
            fixture.root,
            head,
            fixture.ledger,
            guide=fixture.effect_guide,
            verification=fixture.effect_verification,
            source=fixture.outcome,
        )
        self.assertEqual(4, observation["iteration"])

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
        self.assertEqual((1, False, [], 1), fixture.said())
        status, out, err = fixture.launch()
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
        self.assertEqual((1, False, [], 1), fixture.said())
        status, out, err = fixture.launch()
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
            "4",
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
                fixture.root / subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-3.json"
            ),
            "--outcome-accounting",
            str(accounting),
        ]
        for outcome in fixture.root_outcomes:
            argv += ["--outcome", outcome]
        status, out, err = drive(*argv)
        self.assertEqual(
            (status, err),
            (
                0,
                "round close: --phase verification is not used; the row records "
                "verify clean\n",
            ),
        )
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
        self.assertEqual(
            (0, False, [identity(fixture.effect)], 0),
            fixture.said(outcomes=[*fixture.root_outcomes, fixture.outcome]),
        )
        status, out, err = fixture.launch(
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
        self.assertEqual(
            (0, False, [identity(fixture.effect)], 0),
            fixture.said(guide=fixture.guide, verification=fixture.verification),
        )
        status, out, err = fixture.launch(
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
                self.assertEqual(
                    (1, False, [identity(fixture.effect)], 1),
                    fixture.said(),
                )
                status, out, err = fixture.launch()
                self.assertEqual(
                    (status, out, identity_text(err)),
                    (
                        1,
                        "",
                        "round close blocked: resume: the chain has more than one end: "
                        + ", ".join(
                            sorted([identity(path), identity(fixture.effect_guide)])
                        )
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
                1,
            ),
            (
                original.replace(
                    "**Start profile:** default", "**Start profile:** economy"
                ),
                "round close blocked: resume: guide and Goal package identity differ"
                + NONE_NEXT
                + "\n",
                1,
            ),
            (
                original.replace(fixture.effect, fixture.refs[0]),
                f"round close blocked: {identity(fixture.refs[0])!r} must name a EFF- identity\n",
                1,
            ),
        )
        for modified, expected, changed in variants:
            with self.subTest(expected=expected):
                path.write_text(modified)
                fixture.commit("alter proposed effect guide identity")
                self.assertEqual(
                    (changed, False, [identity(fixture.effect)], changed),
                    fixture.said(),
                )
                status, out, err = fixture.launch()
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
        self.assertEqual((1, False, [], 1), fixture.said())
        status, out, err = fixture.launch()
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
        self.assertEqual(
            (0, False, [identity(fixture.effect)], 0),
            fixture.said(verification=verification),
        )
        status, out, err = fixture.launch(verification=verification)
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
                        4, 2, set(), set(), set(), guide=fixture.effect_guide
                    )
                    fixture.commit(
                        "observe completed attempt after already-published outcome"
                    )
                self.assertEqual((0, True, [], 0), fixture.said())
                status, out, err = fixture.launch()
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
        self.assertEqual((0, True, [], 0), fixture.said())
        status, out, err = fixture.launch()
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
        self.assertEqual((1, False, [identity(fixture.effect)], 1), fixture.said())
        status, out, err = fixture.launch()
        self.assertEqual(
            (status, out, identity_text(err)),
            (
                1,
                "",
                "round close blocked: resume: the chain has more than one end: "
                f"{identity(fixture.effect_verification)}, {identity(extra)}"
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

    def machine_reads(self, fixture: EffectBranchFixture, **arguments) -> None:
        subject.resume_machine(root=fixture.root, ledger=fixture.ledger, **arguments)

    def test_a_committed_effect_report_source_reports_is_not_judged(self) -> None:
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
                self.assertEqual((0, True, [], 0), fixture.said())
                self.machine_reads(
                    fixture,
                    guide=fixture.effect_guide,
                    verification=fixture.effect_verification,
                    outcomes=fixture.all_outcomes,
                    outcome_accounting=fixture.accounting,
                )

    def test_a_first_guide_report_naming_an_effect_source_is_not_judged(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            fixture = FirstGuideEffectSourceFixture(Path(directory))
            self.machine_reads(
                fixture,
                guide=fixture.guide,
                verification=fixture.verification,
                outcomes=fixture.all_outcomes,
                outcome_accounting=fixture.accounting,
            )
            fixture.add_effect_guide()
            self.assertEqual((0, False, [identity(fixture.effect)], 0), fixture.said())


RETAINED_ACCOUNTING = (
    "docs/cycle-state/evidence/round-1/closing-outcome-accounting-20260101-1210.json"
)
TARGET_IV_GUIDE = "docs/impl-guides/target-iv-impl-guide-20260101-1630.md"


class ProspectiveReplanAfterEffectTests(unittest.TestCase):
    """A target-IV replan over an effect chain replays its committed closing history."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = EffectBranchFixture(Path(temporary.name), round_bound=3)

    def retain(
        self,
        accounting: dict | None = None,
        path: str = RETAINED_ACCOUNTING,
        *,
        commit: bool = True,
    ) -> None:
        fixture = self.fixture
        fixture.write(
            path, json.dumps(fixture.accounting if accounting is None else accounting)
        )
        if commit:
            fixture.commit("retain closing outcome accounting")

    def replan(self, *, commit: bool = False) -> str:
        """The effect chain's dirty verification, then a guide replanning its IV."""
        fixture, bar, tick = self.fixture, "|", "`"
        fixture.add_effect_guide()
        fixture.add_effect_attempt()
        text = fixture.verification_text(
            fixture.effect_guide, fixture.effect_impl, 2, (8,), clean=True
        )
        iv = f"{fixture.effect_verification}#IV-01"
        findings = (
            "## Findings\n\n"
            + f"{bar} ID {bar} Severity {bar} Card {bar} Problem {bar} Recommendation {bar}\n"
            + f"{bar}---{bar}---{bar}---{bar}---{bar}---{bar}\n"
            + f"{bar} IV-01 {bar} medium {bar} IMPL-8 {bar} follow-up check {bar} confirm marker {bar}\n\n"
            + "## Handoff"
        )
        scope = f"- Scope: {tick}{fixture.effect_guide}#IMPL-8{tick}"
        fixture.write(
            fixture.effect_verification,
            text.replace("## Handoff", findings, 1).replace(
                scope, f"{scope}, {tick}IV-01{tick}", 1
            ),
        )
        fixture.record_observation(
            4, 2, {iv}, set(), {iv}, guide=fixture.effect_guide, entered={iv}
        )
        fixture.commit("effect verify with IV-01")
        fixture.write(
            TARGET_IV_GUIDE,
            f"# Target IV Guide\n\n**Source:** {tick}{fixture.effect_verification}{tick}\n"
            + fixture.package
            + f"\n## Cards\n\n### IMPL-9: close IV-01\n\n**Source:** {tick}{iv}{tick}\n\n"
            + f"## Handoff\n- Source: {tick}{fixture.effect_verification}{tick}\n"
            + f"- Scope: {tick}{iv}{tick}\n- State: {tick}planned{tick}\n"
            + f"- Evidence: {tick}{fixture.base}{tick}\n"
            + f"- Next: {tick}/start-impl {TARGET_IV_GUIDE}{tick}\n",
        )
        if commit:
            fixture.commit("target-IV replan guide")
        else:
            git(fixture.root, "add", TARGET_IV_GUIDE)
        return TARGET_IV_GUIDE

    def errors(self, guide: str) -> list[str]:
        return subject.prospective_replan_errors(
            self.fixture.root, guide, ledger=self.fixture.ledger
        )

    def reason(self, guide: str) -> str:
        """The one refusal's reason, before its `Next:` tail."""
        errors = self.errors(guide)
        self.assertEqual(1, len(errors), errors)
        return errors[0].split("; Next:")[0]

    def test_the_committed_outcomes_admit_the_staged_replan(
        self,
    ) -> None:
        guide = self.replan()
        fixture = self.fixture
        self.assertEqual([], self.errors(guide))
        self.assertEqual(
            (fixture.root_outcomes, None),
            subject.chain_closing_evidence(
                fixture.root,
                guide=guide,
                verification=fixture.effect_verification,
                draft_guide=(guide, (fixture.root / guide).read_text()),
            ),
        )

    def test_an_amended_effect_chain_replays_under_its_approval(self) -> None:
        root = self.fixture.root / "in-cycle"
        root.mkdir()
        fixture = self.fixture = InCycleEffectBranchFixture(root, round_bound=3)
        self.retain()
        guide = self.replan()
        for path in (fixture.goal, fixture.parent):
            text = (fixture.root / path).read_text(encoding="utf-8")
            fixture.write(
                path, text.replace("**Round bound:** 3", "**Round bound:** 1")
            )
        approval = "docs/audits/operator-decisions-budget.md"
        fixture.write(
            approval,
            budget_decision(3, fixture.parent)
            .replace("docs/impl-guides/first-guide-goal.md", fixture.goal)
            .replace("docs/impl-guides/first-guide.md", fixture.guide),
        )
        git(fixture.root, "add", fixture.goal, fixture.parent, approval)
        git(
            fixture.root,
            *("commit", "--quiet", "--message", "amend the bound"),
            *("--", fixture.goal, fixture.parent, approval),
        )
        refused = self.errors(guide)
        self.assertEqual(1, len(refused), refused)
        self.assertEqual(
            [],
            subject.prospective_replan_errors(
                fixture.root,
                guide,
                ledger=fixture.ledger,
                budget_amendments=[approval],
            ),
        )
        # The closing outcomes are read at the approved bound, not the raw field.
        git(fixture.root, "commit", "--quiet", "--message", "target-IV replan guide")
        arguments = {"guide": guide, "verification": fixture.effect_verification}
        self.assertEqual(
            ((), None),
            subject.chain_closing_evidence(fixture.root, **arguments),
        )
        outcomes, accounting = subject.chain_closing_evidence(
            fixture.root, **arguments, budget_amendments=[approval]
        )
        self.assertEqual(fixture.root_outcomes, outcomes)
        self.assertIsNone(accounting)

    def test_the_outcomes_are_handed_over_in_original_root_order(self) -> None:
        self.retain()
        self.replan(commit=True)
        fixture = self.fixture
        outcomes, accounting = subject.chain_closing_evidence(
            fixture.root,
            guide=TARGET_IV_GUIDE,
            verification=fixture.effect_verification,
        )
        self.assertEqual(fixture.root_outcomes, outcomes)
        self.assertIsNone(accounting)

    def test_target_iv_draft_refuses_mixed_sources_and_an_older_head(self) -> None:
        guide = self.replan()
        fixture = self.fixture
        text = (fixture.root / guide).read_text()
        head = fixture.effect_verification
        ref = f"{head}#IV-01"
        for altered, reason in (
            (
                text.replace(
                    f"**Source:** `{ref}`",
                    f"**Source:** `{ref}`, `{fixture.ref(0, 1)}`",
                ),
                "target IV replan card sources must belong to its direct or typed transitive provenance reports",
            ),
            (
                text.replace(
                    f"**Source:** `{head}`", f"**Source:** `{fixture.verification}`"
                ),
                "target IV guide sources must equal the exact dirty verification report",
            ),
        ):
            with self.subTest(reason=reason):
                self.assertEqual(
                    [reason],
                    subject.prospective_replan_errors(
                        fixture.root, guide, text=altered, ledger=fixture.ledger
                    ),
                )

    def test_target_iv_draft_respects_the_stall(self) -> None:
        guide = self.replan()
        fixture = self.fixture
        fixture.record_observation(
            5,
            2,
            {f"{fixture.effect_verification}#IV-01"},
            set(),
            {f"{fixture.effect_verification}#IV-01"},
            guide=fixture.effect_guide,
        )
        fixture.commit("observe another quiet iteration")
        self.assertEqual(["STALL: no further attempt is admitted"], self.errors(guide))

    def test_target_iv_draft_waits_for_the_original_roots(self) -> None:
        root = self.fixture.root / "missing-root"
        root.mkdir()
        self.fixture = EffectBranchFixture(root, roots_to_publish=6, round_bound=3)
        guide = self.replan()
        self.assertEqual(
            [
                "target IV replan requires closing outcomes for all original roots before continuing an effect"
            ],
            self.errors(guide),
        )

    def test_a_chain_without_an_effect_replan_hands_over_nothing(self) -> None:
        fixture = self.fixture
        self.retain()
        self.assertEqual(
            ((), None),
            subject.chain_closing_evidence(
                fixture.root, guide=fixture.guide, verification=fixture.verification
            ),
        )

    def test_untracked_staged_and_committed_accounting_do_not_change_admission(self):
        guide = self.replan()
        expected = self.errors(guide)
        self.assertEqual([], expected)
        self.retain(commit=False)
        self.assertEqual(expected, self.errors(guide))
        git(self.fixture.root, "add", RETAINED_ACCOUNTING)
        self.assertEqual(expected, self.errors(guide))
        git(
            self.fixture.root,
            "commit",
            "-qm",
            "retain old accounting",
            "--",
            RETAINED_ACCOUNTING,
        )
        self.retain(
            {"rows": "unsupported"}, RETAINED_ACCOUNTING.replace("round-1", "round-2")
        )
        self.assertEqual(expected, self.errors(guide))

    def test_the_oracle_dispatch_reading_admits_the_committed_chain(self) -> None:
        guide = self.replan(commit=True)
        fixture = self.fixture
        round_evidence._oracle_dispatch_reading(
            fixture.root, guide, fixture.effect_verification, fixture.ledger, ["IMPL-9"]
        )
