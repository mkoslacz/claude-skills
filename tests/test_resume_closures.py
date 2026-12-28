"""Resume closes a card its discharged sole Source settles.

A defect of the 16.6.0 cycle, measured on its own history (root 1 of
`docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`):

- `#OP-02`: G-66 discharged OP-17 on its sole partial card IMPL-8, yet `resume`
  still read `phase=verify dirty` with IMPL-8 dirty, so the closing outcome was
  never legal. A `DischargedCardClosure` now leaves such a card out of the dirty
  set and the clean-phase test, keeping its `partial` outcome and spent rounds.

This module imports `tools.round_close` and no other tool at module scope, and
loads the phase contract through `round_close`'s own loader: the wave plan keeps
it free of the tools the parallel workstream changes.
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any

from tools import round_close as subject

CONTRACT = subject._phase_contract()

SOURCE = "docs/audits/source.md"
GUIDE = "docs/impl-guides/guide.md"
GOAL = "docs/impl-guides/guide-goal.md"
DECISION = "docs/audits/operator-decisions-20260101-1500.md"
OP_1, OP_2, OP_3 = (f"{SOURCE}#OP-0{number}" for number in (1, 2, 3))
CARD_A, CARD_B, CARD_C = (f"{GUIDE}#IMPL-{number}" for number in (1, 2, 3))
IMPL_1 = "docs/impl-guides/guide-impl-report-20260101-1100.md"
VERIFY_1 = "docs/impl-guides/guide-verify-report-20260101-1130.md"
IMPL_2 = "docs/impl-guides/guide-impl-report-20260101-1200.md"
VERIFY_2 = "docs/impl-guides/guide-verify-report-20260101-1230.md"
SCOPED = "docs/audits/outcome-review-source-20260101-1600.md"
CHECKS = CONTRACT.GlobalChecks(True, True, True)
COMMIT_1, COMMIT_2 = "1" * 40, "2" * 40
EFF_1 = f"{SCOPED}#EFF-01"
EFF_2 = f"{SCOPED}#EFF-02"
EFFECT_GUIDE = "docs/impl-guides/effect-guide.md"


# --- the phase contract, driven directly ---------------------------------------


# --- resume over a committed fixture cycle --------------------------------------


def git(root: Path, *argv: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *argv],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def canonical_json(record: dict[str, Any]) -> str:
    return json.dumps(record, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def handoff(source: str, state: str, scope: str) -> str:
    return (
        f"\n## Handoff\n- Source: `{source}`\n- Scope: {scope}\n- State: `{state}`\n"
        "- Evidence: `fixture`\n- Next: `none`\n"
    )


class Cycle:
    """A committed Goal package on one guide, each round a real Git history."""

    LEDGER_HEADER = (
        "| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | "
        "exact entered(n) | exact target subset | Current guide | Round cost | "
        "Progress | Gate | Terminator |\n|---|---|---|---|---|---|---|---|---|---|---|---|"
    )

    def __init__(self, root: Path, sources: dict[str, tuple[str, ...]]) -> None:
        self.root = root
        self.sources = sources
        self.ledger = root / "ledger.md"
        self.rows: list[str] = []
        self.opened: set[str] = set()
        self.head: str | None = None
        self.effect_outcome: str | None = None
        self.outcome_accounting: dict[str, Any] | None = None
        self.package = (
            f"**Goal doc:** `{GOAL}`\n**First guide:** `{GUIDE}`\n"
            "**Parent cycle:** `none — standalone goal`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        git(root, "init", "--quiet")
        git(root, "config", "user.email", "closures@example.invalid")
        git(root, "config", "user.name", "Closures fixture")
        findings = sorted({ref for refs in sources.values() for ref in refs})
        self.write(
            GOAL,
            f"# Goal\n\n{self.package}**Source reports:** `{SOURCE}`\n"
            "**Round bound:** 3\n\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n"
            "| BC-1 | delivered | independent reading |\n",
        )
        self.write(
            SOURCE,
            "# Source\n\n## Findings\n\n| ID | Severity | Description |\n|---|---|---|\n"
            + "".join(
                f"| {ref.rpartition('#')[2]} | medium | requirement {ref[-2:]} |\n"
                for ref in findings
            )
            + handoff(
                "operator",
                "open",
                ", ".join(ref.rpartition("#")[2] for ref in findings),
            ),
        )
        self.write(
            GUIDE,
            f"# Implementation guide\n\n{self.package}\n## Cards\n\n"
            + "".join(
                f"### {card.rpartition('#')[2]}: Card {card[-1]}\n\n"
                f"**Source:** {', '.join(f'`{ref}`' for ref in refs)}\n\n"
                f"#### Scope\n- Files: `src/{card[-1]}.py`\n\n"
                for card, refs in sources.items()
            )
            + handoff(SOURCE, "planned", ", ".join(f"`{ref}`" for ref in findings)),
        )
        for card in sources:
            self.write(f"src/{card[-1]}.py", "original\n")
        self.observe(0, 0, set(findings))
        self.commit("package")

    def write(self, path: str, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def commit(self, message: str) -> str:
        git(self.root, "add", "--all")
        git(self.root, "commit", "--quiet", "--message", message)
        return git(self.root, "rev-parse", "HEAD")

    def observe(
        self, number: int, delivery: int, opened: set[str], guide: str = GUIDE
    ) -> None:
        """Append O(number) and its open-refs snapshot; the caller commits them."""

        left = sorted(self.opened - opened) if number else []
        entered = sorted(opened - self.opened) if number else []
        digest = subject.open_set_digest(opened)
        self.rows.append(
            f"| {number} | {delivery} | {'intake' if not number else 'verify-complete'} | "
            f"`{digest}` · {len(opened)} | {subject._ref_cell(left)} | "
            f"{subject._ref_cell(entered)} | {subject._ref_cell(sorted(opened))} | "
            f"`{guide}` | {delivery} | measured | none | none |"
        )
        self.opened = set(opened)
        self.ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n# Iteration ledger\n\n"
            + self.LEDGER_HEADER
            + "\n"
            + "\n".join(self.rows)
            + "\n",
            encoding="utf-8",
        )
        self.write(
            (
                subject.EVIDENCE_ROOT
                / f"round-{delivery}"
                / f"ledger-open-refs-{number}.json"
            ).as_posix(),
            canonical_json(
                {
                    "schema": "round-close-open-refs-v1",
                    "iteration": number,
                    "delivery_round": delivery,
                    "digest": digest,
                    "cardinality": len(opened),
                    "refs": sorted(opened),
                }
            ),
        )

    @staticmethod
    def admission(owner: str, base: str) -> str:
        record = {
            "schema": "direct-protected-admission-v1",
            "admission_started_at": "2026-01-01T02:00:00Z",
            "verifier_resolved_model": "fixture",
            "verifier_resolved_effort": "high",
            "direct_launch_receipt": {
                "accepted_model": "fixture",
                "accepted_effort": "high",
                "admitted_writer_owners": ["fixture-writer"],
                "no_history_run_id": owner,
                "execution_owner": owner,
                "verdict_owner": owner,
                "expected_base": base,
                "issued_at": "2026-01-01T02:00:00Z",
            },
            "admitted_writer_rows": [
                {
                    "owner": "fixture-writer",
                    "final_head": base,
                    "joined_at": "2026-01-01T01:00:00Z",
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                }
            ],
        }
        return (
            "\n## Protected independent admission\n\n```json\n"
            + canonical_json(record)
            + "\n```\n"
        )

    def delivery(
        self,
        number: int,
        outcomes: dict[str, str],
        *,
        touch: tuple[str, ...],
        guide: str = GUIDE,
    ) -> str:
        """One delivery round: the writers' change, the report and its verification.

        Returns the verification report; the round's O(n) is the caller's.
        """

        for path in touch:
            self.write(path, f"round {number}\n")
        measured = self.commit(f"round {number} product change")
        attempted = [
            card for card, outcome in outcomes.items() if outcome != "not checked"
        ]
        stem = guide.removesuffix(".md")
        impl = f"{stem}-impl-report-20260101-1{number}00.md"
        verify = f"{stem}-verify-report-20260101-1{number}30.md"
        previous = self.head if self.head and self.head.startswith(stem) else "none"
        self.write(
            impl,
            f"# Implementation report\n**Delivery round:** {number} of 3\n"
            f"**Source:** `{guide}`, `{previous}`\n{self.package}"
            "\n## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{card}` | implemented | product change |\n" for card in attempted
            )
            + handoff(
                guide, "implemented", ", ".join(f"`{card}`" for card in attempted)
            ),
        )
        self.write(
            verify,
            f"# Verification\n**Delivery round:** {number} of 3\n"
            f"**Source:** `{guide}`, `{impl}`, `{previous}`\n{self.package}"
            f"**Previous verification-chain head:** `{previous}`\n\n"
            f"## Verification moment\n- **Commit:** `{measured}` — measured tree\n\n"
            "## Global checks\n| Check | Outcome | Evidence |\n|---|---|---|\n"
            "| full regression | PASS | `python3 -m unittest` exit 0; tests 2/2 |\n"
            "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |\n"
            "| holistic audit | PASS | See `## Holistic audit`; completed independent walk |\n"
            "\n## Holistic audit\nIndependent fixture walk.\n\n"
            "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{card}` | {outcome} | independently read |\n"
                for card, outcome in outcomes.items()
            )
            + self.admission(f"verifier-{number}", measured)
            + handoff(guide, "verified", ", ".join(f"`{card}`" for card in outcomes)),
        )
        self.head = verify
        self.commit(f"round {number} reports")
        return verify

    def add_effect_outcome(
        self, rows: tuple[tuple[str, str], ...] = (("not read", "product marker"),)
    ) -> tuple[str, dict[str, Any] | None]:
        """Commit a closing outcome over OP-01's `(class, observable)` rows.

        Its first non-achieved row emits EFF-01 with exact provenance; with none,
        nothing is emitted and there is no accounting.
        """

        path = "docs/audits/outcome-review-source-20260101-1600.md"
        effect = f"{path}#EFF-01"
        base = git(self.root, "rev-parse", "HEAD")
        carried = next((row for row in rows if row[0] != "achieved"), None)
        emitted = (
            ""
            if carried is None
            else "\n## Findings\n\n"
            "| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| EFF-01 | {carried[0]} | medium | `{OP_1}` | `{CARD_A}` | reading unavailable | obtain authorized reading |\n"
            "\n## Expected effects\n\n"
            "| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            f"| `{effect}` | {carried[1]} | fixture read | unavailable |\n"
        )
        self.write(
            path,
            "# Outcome review\n\n"
            f"**Source report:** `{SOURCE}`\n"
            f"**Closing report:** `{self.head}`\n**Mode:** closing\n\n"
            "## Measurements\n\n"
            "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
            "|---|---|---|---|---|---|\n"
            + "".join(
                f"| `{OP_1}` | {klass} | {observable} | absent | "
                f"{'present' if klass == 'achieved' else 'unavailable'} | fixture read |\n"
                for klass, observable in rows
            )
            + emitted
            + self.admission("closing-outcome", base)
            + handoff(SOURCE, "open", "none" if carried is None else "`EFF-01`"),
        )
        self.commit("publish closing outcome with EFF-01")
        self.effect_outcome = path
        if carried is None:
            return path, None
        provenance = [
            {
                "path": report,
                "sha256": hashlib.sha256(
                    subject.artifact_file(self.root, report).read_bytes()
                ).hexdigest(),
                "supports": supports,
                "reason": reason,
            }
            for report, supports, reason in (
                (
                    path,
                    ["subject"],
                    "The emitted EFF retains the original marker.",
                ),
                (
                    GUIDE,
                    ["prior_cycle_count"],
                    "The initial package has no previous attempt.",
                ),
                (
                    self.head or "",
                    ["current_cycle_cost"],
                    "Exactly one current implementation round was verified.",
                ),
            )
        ]
        self.outcome_accounting = {
            "schema": "outcome-entering-ref-accounting-v1",
            "rows": [
                {
                    "ref": effect,
                    "subject": "product marker",
                    "prior_cycle_count": 0,
                    "current_cycle_cost": 1,
                    "provenance": provenance,
                }
            ],
        }
        return path, self.outcome_accounting

    def add_effect_decision(
        self,
        effect: str = "docs/audits/outcome-review-source-20260101-1600.md#EFF-01",
        *,
        commit: bool = True,
    ) -> str:
        delivery = git(self.root, "log", "-1", "--format=%H", "--", "src/1.py")
        self.write(
            DECISION,
            "# Operator decisions — fixture\n\n## Finding decisions\n\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f'| `{effect}` | landed | operator, fixture session | the effect landed in the delivery commit | the reading changes | `{delivery}` | `python3 -c "print(1)"` | at target |\n'
            + handoff(effect.rpartition("#")[0], "decided", f"`{effect}`"),
        )
        if commit:
            self.commit("record landed EFF-01 decision")
        return DECISION

    def discharge(self, finding: str, *cards: str) -> None:
        """A `discharged` row: one card is the sole planning card, partial.

        Several cards are the verified card that carried the finding and every
        card that cannot converge.
        """

        self.write(
            DECISION,
            "# Operator decisions — fixture\n\n## Finding decisions\n\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when | "
            "Convergence evidence |\n|---|---|---|---|---|---|\n"
            f"| `{finding}` | discharged | operator, fixture session | its planned work "
            "landed; the card's DoD reads recorded history | the reading turns | "
            + " and ".join(f"`{card}`" for card in cards)
            + f" as recorded in `{self.head}` |\n"
            + handoff("operator", "decided", f"`{finding}`"),
        )

    def decide(self, finding: str, word: str) -> None:
        """A `landed` or `rejected` row on ``finding``; the caller commits it."""

        delivery = git(self.root, "log", "-1", "--format=%H", "--", "src/1.py")
        tail = (
            (" Delivery commit | Read how | Value at decision |", "---|---|---|")
            if word == "landed"
            else ("", "")
        )
        cells = f' `{delivery}` | `python3 -c "print(1)"` | at target |'
        self.write(
            DECISION,
            "# Operator decisions — fixture\n\n## Finding decisions\n\n"
            f"| Finding | Decision | Confirmed by | Reason | Revisit when |{tail[0]}\n"
            f"|---|---|---|---|---|{tail[1]}\n"
            f"| `{finding}` | {word} | operator, fixture session | every planning card "
            "ran and stopped short | the reading turns |"
            + (cells if word == "landed" else "")
            + "\n"
            + handoff(finding.rpartition("#")[0], "decided", f"`{finding}`"),
        )

    def cli(
        self,
        *,
        outcomes: tuple[str, ...] = (),
        outcome_accounting: dict[str, Any] | None = None,
        guide: str = GUIDE,
    ) -> dict[str, Any]:
        """The shipped `round_close.py resume` command, as its JSON."""

        out, err = io.StringIO(), io.StringIO()
        argv = [
            "resume",
            "--root",
            str(self.root),
            "--guide",
            guide,
            "--verification",
            self.head or "",
            "--ledger",
            str(self.ledger),
        ]
        for outcome in outcomes:
            argv.extend(("--outcome", outcome))
        with tempfile.TemporaryDirectory() as accounting_dir:
            if outcome_accounting is not None:
                accounting_path = Path(accounting_dir) / "accounting.json"
                accounting_path.write_text(json.dumps(outcome_accounting))
                argv.extend(("--outcome-accounting", str(accounting_path)))
            with redirect_stdout(out), redirect_stderr(err):
                code = subject.main(argv)
        if code != 0:
            raise AssertionError(err.getvalue())
        return dict(json.loads(out.getvalue()))


class NewLayoutCycle(Cycle):
    """The same history with every lifecycle artifact under `docs/plumbrule/`.

    The refs stay the folded identities; with ``physical`` set, the reports also
    spell every lifecycle ref under the new root, as a consumer writing exact
    paths does.
    """

    physical = False

    def write(self, path: str, text: str) -> None:
        if path.startswith(("docs/audits/", "docs/impl-guides/")):
            path = path.replace("docs/", "docs/plumbrule/", 1)
            if self.physical:
                for kind in ("audits", "impl-guides"):
                    text = text.replace(f"`docs/{kind}/", f"`docs/plumbrule/{kind}/")
        super().write(path, text)


class PhysicalNewLayoutCycle(NewLayoutCycle):
    physical = True


LAYOUTS = (Cycle, NewLayoutCycle, PhysicalNewLayoutCycle)


class CycleTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:  # pragma: no cover - host without git
            raise unittest.SkipTest("git is not available")

    def cycle(
        self, sources: dict[str, tuple[str, ...]], layout: type[Cycle] = Cycle
    ) -> Cycle:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        return layout(Path(scratch.name), sources)


class EffectDecisionResumeTests(CycleTestCase):
    def emitted_effect(self) -> tuple[Cycle, str, dict[str, Any], str, str]:
        cycle = self.cycle({CARD_A: (OP_1,)})
        cycle.delivery(1, {CARD_A: "verified"}, touch=("src/1.py",))
        cycle.observe(1, 1, set())
        cycle.commit("O(1) after verification")
        cycle.observe(2, 1, set())
        cycle.commit("O(2) before closing outcome")
        outcome, accounting = cycle.add_effect_outcome()
        effect = f"{outcome}#EFF-01"
        before_decision = git(cycle.root, "rev-parse", "HEAD")
        return cycle, outcome, accounting, effect, before_decision

    def test_resume_closes_a_decided_effect_at_the_first_omitting_observation(
        self,
    ) -> None:
        cycle, outcome, accounting, effect, before_decision = self.emitted_effect()
        with tempfile.TemporaryDirectory() as worktree_parent:
            worktree = Path(worktree_parent) / "before-decision"
            git(
                cycle.root,
                "worktree",
                "add",
                "--quiet",
                "--detach",
                str(worktree),
                before_decision,
            )
            before = copy.copy(cycle)
            before.root = worktree
            before.ledger = worktree / "ledger.md"
            pending = before.cli(outcomes=(outcome,), outcome_accounting=accounting)
            self.assertFalse(pending["cycle_complete"])
            self.assertEqual([effect], pending["effect_pending"][0]["refs"])

            cycle.add_effect_decision(effect)
            cycle.observe(3, 1, set())
            cycle.commit("O(3) omits decided EFF-01")
            closed = cycle.cli(outcomes=(outcome,), outcome_accounting=accounting)

        self.assertTrue(closed["cycle_complete"])
        self.assertEqual([], closed["effect_pending"])
        self.assertEqual(pending["spent_rounds"], closed["spent_rounds"])

    def shipped(self, *argv: str) -> tuple[int, str]:
        """The shipped `round_close.py` CLI's exit status and stderr."""

        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = subject.main(list(argv))
        return code, err.getvalue()

    def resume_then_observe(
        self, cycle: Cycle, outcome: str, accounting: dict[str, Any], iteration: int
    ) -> tuple[tuple[int, str], tuple[int, str], tuple[str, ...]]:
        """`resume --outcome`, then the shipped `observe` of ``iteration``."""

        path = cycle.root / ".git" / "accounting.json"
        path.write_text(json.dumps(accounting), encoding="utf-8")
        replay = ("--outcome", outcome, "--outcome-accounting", str(path))
        resume = ("resume", "--root", str(cycle.root), "--guide", GUIDE, *replay)
        resume += ("--verification", cycle.head or "", "--ledger", str(cycle.ledger))
        refused = self.shipped(*resume)
        previous = (
            cycle.root
            / subject.EVIDENCE_ROOT
            / "round-1"
            / f"ledger-open-refs-{iteration - 1}.json"
        )
        observed = self.shipped(
            *("observe", "--root", str(cycle.root), "--ledger", str(cycle.ledger)),
            *("--iter", str(iteration), "--delivery-round", "1", "--guide", GUIDE),
            *("--phase", "verify-complete", "--round-cost", "1", "--gate", "PASS"),
            *("--progress", "fixture", "--terminator", "none"),
            *("--previous", str(previous), *replay),
        )
        return refused, observed, resume

    def said(self, *resume: str) -> tuple[Any, ...]:
        """The phase, the stop and the completeness a shipped `resume` prints."""

        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            self.assertEqual(0, subject.main(list(resume)))
        state = json.loads(out.getvalue())
        return state["phase"], state["stop_reason"], state["cycle_complete"]

    def test_a_decided_effect_completes_before_and_after_its_observation(self) -> None:
        # cr-v4-cycle on 16.12.29: a decision closed the closing outcome's queued
        # EFF-01, and `resume --outcome` refused without naming the next step.
        cycle, outcome, accounting, effect, _ = self.emitted_effect()
        cycle.add_effect_decision(effect)
        resumed, observed, resume = self.resume_then_observe(
            cycle, outcome, accounting, 3
        )
        before = self.said(*resume)
        cycle.commit("O(3) omits decided EFF-01")
        self.assertEqual(
            [
                (0, ""),
                (
                    0,
                    "round close: --phase verify-complete is not used; the row "
                    "records outcome\n",
                ),
                ("outcome", None, True),
                ("outcome", None, True),
            ],
            [resumed, observed, before, self.said(*resume)],
        )

    def test_quiet_rows_without_a_target_are_no_stall(self) -> None:
        cycle, outcome, accounting, effect, _ = self.emitted_effect()
        cycle.observe(3, 1, {effect})
        cycle.commit("O(3) holds EFF-01: a second empty left(n), so a stall")
        cycle.add_effect_decision(effect)
        resumed, observed, resume = self.resume_then_observe(
            cycle, outcome, accounting, 4
        )
        # Two quiet rows whose target cell is empty are no stall (R14), and the
        # decision closes the effect (R5): observe writes the row from the state.
        self.assertEqual([(0, ""), 0], [resumed, observed[0]], observed[1])
        cycle.commit("O(4) after the decided effect")
        self.assertEqual(("outcome", None, True), self.said(*resume))
        # Two more rows with neither a left cell nor a target end the ledger.
        for number in (5, 6):
            _, observed, resume = self.resume_then_observe(
                cycle, outcome, accounting, number
            )
            self.assertEqual(0, observed[0], observed[1])
            cycle.commit(f"O({number}) after everything closed")
        self.assertEqual(("outcome", None, True), self.said(*resume))


class MeasuredClassesTests(unittest.TestCase):
    """The one rule the closing and recovery readers share."""

    def test_each_finding_gets_one_class_from_its_rows(self) -> None:
        cases = {
            "one row": ([(OP_1, "a", "A")], {OP_1: "A"}),
            "unmet after achieved": (
                [(OP_1, "a", "achieved"), (OP_1, "b", "A")],
                {OP_1: "A"},
            ),
            "unmet before achieved": (
                [(OP_1, "b", "C"), (OP_1, "a", "achieved")],
                {OP_1: "C"},
            ),
            "two achieved": (
                [(OP_1, "a", "achieved"), (OP_1, "b", "achieved")],
                {OP_1: "achieved"},
            ),
            "two findings": (
                [(OP_1, "a", "achieved"), (OP_2, "a", "B")],
                {OP_1: "achieved", OP_2: "B"},
            ),
            "repeated row": ([(OP_1, "a", "achieved"), (OP_1, "a", "achieved")], None),
            "one observable, two classes": (
                [(OP_1, "a  b", "achieved"), (OP_1, "a b", "A")],
                None,
            ),
            "two unmet": ([(OP_1, "a", "A"), (OP_1, "b", "A")], None),
        }
        for name, (rows, expected) in cases.items():
            with self.subTest(name):
                self.assertEqual(expected, subject.measured_classes(rows))


class SeveralMeasurementRowsResumeTests(CycleTestCase):
    """A closing outcome may measure one finding against several Observables.

    Measured: the canonical-layout cycle's committed outcome holds OP-01's own
    reading (`achieved`) beside the source's closing acceptance (`A`, EFF-01),
    and 16.12.35 refused it as a duplicate (`pragmatic-review-report-v124.md`).
    """

    OWN, ACCEPTANCE = "product marker", "closing acceptance over a fresh review"

    def outcome(
        self, *rows: tuple[str, str]
    ) -> tuple[Cycle, str, dict[str, Any] | None]:
        cycle = self.cycle({CARD_A: (OP_1,)})
        cycle.delivery(1, {CARD_A: "verified"}, touch=("src/1.py",))
        cycle.observe(1, 1, set())
        cycle.commit("O(1) after verification")
        cycle.observe(2, 1, set())
        cycle.commit("O(2) before closing outcome")
        outcome, accounting = cycle.add_effect_outcome(rows)
        return cycle, outcome, accounting

    def test_an_achieved_row_beside_an_unmet_acceptance_queues_its_effect_and_a_rejection_completes(
        self,
    ) -> None:
        cycle, outcome, accounting = self.outcome(
            ("achieved", self.OWN), ("A", self.ACCEPTANCE)
        )
        effect = f"{outcome}#EFF-01"
        pending = cycle.cli(outcomes=(outcome,), outcome_accounting=accounting)
        self.assertEqual(
            (False, [[effect]]),
            (
                pending["cycle_complete"],
                [item["refs"] for item in pending["effect_pending"]],
            ),
        )
        cycle.write(
            DECISION,
            "# Operator decisions — fixture\n\n## Finding decisions\n\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when |\n"
            "|---|---|---|---|---|\n"
            f"| `{effect}` | rejected | operator, fixture session | one combined "
            "finding answers the acceptance | the acceptance is re-scoped |\n"
            + handoff(outcome, "decided", f"`{effect}`"),
        )
        cycle.commit("reject EFF-01")
        cycle.observe(3, 1, set())
        cycle.commit("O(3) omits rejected EFF-01")
        closed = cycle.cli(outcomes=(outcome,), outcome_accounting=accounting)
        self.assertEqual(
            (True, [], pending["spent_rounds"]),
            (
                closed["cycle_complete"],
                closed["effect_pending"],
                closed["spent_rounds"],
            ),
        )

    def test_two_achieved_rows_on_distinct_observables_complete_without_an_effect(
        self,
    ) -> None:
        cycle, outcome, accounting = self.outcome(
            ("achieved", self.OWN), ("achieved", self.ACCEPTANCE)
        )
        self.assertIsNone(accounting)
        closed = cycle.cli(outcomes=(outcome,))
        self.assertEqual(
            (True, []), (closed["cycle_complete"], closed["effect_pending"])
        )

    def test_a_repeated_row_or_two_unmet_rows_for_one_finding_stop_only_a_launch(
        self,
    ) -> None:
        for rows, effects in (
            ((("achieved", self.OWN), ("achieved", self.OWN)), 0),
            ((("achieved", self.OWN), ("A", self.OWN)), 1),
            ((("A", self.OWN), ("C", self.ACCEPTANCE)), 1),
        ):
            with self.subTest(rows=rows):
                cycle, outcome, accounting = self.outcome(*rows)
                # R1 and R15: an achieved row measures, an effect stays open.
                state = cycle.cli(outcomes=(outcome,), outcome_accounting=accounting)
                self.assertEqual(
                    (not effects, effects),
                    (state["cycle_complete"], len(state["effect_pending"])),
                )


class DischargedCardResumeTests(CycleTestCase):
    """`resume` replays a committed discharge at the observation that omits its Source."""

    def partial_round(
        self,
        sources: dict[str, tuple[str, ...]],
        verified: frozenset[str] = frozenset(),
    ) -> Cycle:
        """Round 1: IMPL-1 and ``verified`` verified, every other card partial; O(1)."""

        verified = verified | {CARD_A}
        cycle = self.cycle(sources)
        cycle.delivery(
            1,
            {card: "verified" if card in verified else "partial" for card in sources},
            touch=tuple(f"src/{card[-1]}.py" for card in sources),
        )
        cycle.observe(
            1,
            1,
            {
                ref
                for card, refs in sources.items()
                if card not in verified
                for ref in refs
            },
        )
        cycle.commit("O(1)")
        return cycle

    def test_a_discharged_sole_source_closes_its_partial_card(self) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2,)})
        before = git(cycle.root, "rev-parse", "HEAD")
        cycle.discharge(OP_2, CARD_B)
        cycle.commit("discharge OP-02 on its sole partial card")
        cycle.observe(2, 1, set())
        cycle.commit("O(2) after the discharge")

        after = cycle.cli()
        self.assertEqual(
            {
                key: after[key]
                for key in ("phase", "dirty", "verified", "repair_selection")
            },
            {
                "phase": "verify clean",
                "dirty": [],
                "verified": [CARD_A],
                "repair_selection": [],
            },
        )
        self.assertEqual(
            (after["spent_rounds"], after["next_attempt"], after["repair_invocation"]),
            (1, 2, None),
        )

        # The control arm: the same history at the commit before the decision.
        git(cycle.root, "checkout", "--quiet", before)
        control = cycle.cli()
        self.assertEqual(
            {key: control[key] for key in ("phase", "dirty", "repair_selection")},
            {"phase": "verify dirty", "dirty": [CARD_B], "repair_selection": [CARD_B]},
        )
        self.assertEqual(control["spent_rounds"], after["spent_rounds"])

    def test_a_partial_card_with_an_open_source_stays_dirty(self) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2, OP_3)})
        cycle.discharge(OP_2, CARD_B)
        cycle.observe(2, 1, {OP_3})
        cycle.commit("discharge one of two Sources")
        result = cycle.cli()
        self.assertEqual(
            (
                result["phase"],
                result["dirty"],
                result["verified"],
                result["spent_rounds"],
            ),
            ("verify dirty", [CARD_B], [CARD_A], 1),
        )

    def test_a_discharge_naming_another_card_leaves_this_card_dirty(self) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2,), CARD_C: (OP_3,)})
        cycle.discharge(OP_3, CARD_C)
        cycle.observe(2, 1, {OP_2})
        cycle.commit("discharge OP-03 on IMPL-3")
        result = cycle.cli()
        self.assertEqual(
            (result["phase"], result["dirty"], result["repair_selection"]),
            ("verify dirty", [CARD_B], [CARD_B]),
        )

    def test_a_discharge_naming_every_foreclosed_card_closes_each_of_them(
        self,
    ) -> None:
        """The measured shape: one verified card, one `failed`, one `partial`.

        One operator decision foreclosed the two unverified cards of one finding.
        The guard admits the row naming all three, and `resume` releases both
        residue cards at the first O(n) omitting the finding, keeping each outcome
        and the spent round.
        """
        cycle = self.cycle({CARD_A: (OP_2,), CARD_B: (OP_2,), CARD_C: (OP_2,)})
        cycle.delivery(
            1,
            {CARD_A: "verified", CARD_B: "failed", CARD_C: "partial"},
            touch=("src/1.py", "src/2.py", "src/3.py"),
        )
        cycle.observe(1, 1, {OP_2})
        cycle.commit("O(1)")
        before = git(cycle.root, "rev-parse", "HEAD")
        cycle.discharge(OP_2, CARD_A, CARD_B, CARD_C)
        cycle.commit("discharge OP-02 on its two foreclosed cards")
        cycle.observe(2, 1, set())
        cycle.commit("O(2) after the discharge")

        guard = subject.report_preflight._guard()
        analysis = guard.analyze(cycle.root)
        self.assertEqual(analysis.errors, [])
        self.assertNotIn(OP_2, [ref for _, ref, _ in guard.open_findings(analysis)])
        after = cycle.cli()
        self.assertEqual(
            {
                key: after[key]
                for key in ("phase", "dirty", "verified", "repair_selection")
            },
            {
                "phase": "verify clean",
                "dirty": [],
                "verified": [CARD_A],
                "repair_selection": [],
            },
        )
        self.assertEqual(after["spent_rounds"], 1)

        git(cycle.root, "checkout", "--quiet", before)
        control = cycle.cli()
        self.assertEqual(
            {key: control[key] for key in ("phase", "dirty")},
            {"phase": "verify dirty", "dirty": [CARD_B, CARD_C]},
        )

        # Two planning cards: the row names the verified card beside the partial
        # one, and that card is released too.
        shared = self.partial_round(
            {CARD_A: (OP_1,), CARD_B: (OP_2,), CARD_C: (OP_2,)}, frozenset({CARD_C})
        )
        shared.discharge(OP_2, CARD_C, CARD_B)
        shared.observe(2, 1, set())
        shared.commit("discharge OP-02 on IMPL-3 and IMPL-2")
        result = shared.cli()
        self.assertEqual(
            (result["phase"], result["dirty"], result["verified"]),
            ("verify clean", [], [CARD_A, CARD_C]),
        )

    def test_a_discharge_committed_after_the_observation_closes_its_card(
        self,
    ) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2,)})
        cycle.observe(2, 1, set())
        cycle.commit("O(2) omits OP-02 before any decision exists")
        cycle.discharge(OP_2, CARD_B)
        cycle.commit("the decision comes later")
        # R5 asks for the decision, not for a row after it.
        self.assertEqual(cycle.cli()["dirty"], [])
        cycle.observe(3, 1, set())
        cycle.commit("O(3) after the decision")
        self.assertEqual(
            {key: cycle.cli()[key] for key in ("phase", "dirty")},
            {"phase": "verify clean", "dirty": []},
        )


class DecisionCardResumeTests(CycleTestCase):
    """`docs/audits/pragmatic-review-report-v152.md#CR-01`, in every layout.

    `resume` releases a dirty card whose every Source an admitted `landed` or
    `rejected` row closed, at the first O(n) omitting them; the card keeps its
    outcome and no round is refunded.
    """

    def blocked_round(
        self, layout: type[Cycle], sources: dict[str, tuple[str, ...]]
    ) -> Cycle:
        cycle = self.cycle(sources, layout)
        cycle.delivery(
            1,
            {card: "blocked" if card == CARD_A else "not checked" for card in sources},
            touch=("src/1.py",),
        )
        cycle.observe(1, 1, {ref for refs in sources.values() for ref in refs})
        cycle.commit("O(1): IMPL-1 verified blocked")
        return cycle

    def test_a_landed_or_rejected_sole_source_releases_its_blocked_card(self) -> None:
        for layout in LAYOUTS:
            for word in ("landed", "rejected"):
                with self.subTest(layout=layout.__name__, word=word):
                    cycle = self.blocked_round(layout, {CARD_A: (OP_1,)})
                    before = git(cycle.root, "rev-parse", "HEAD")
                    cycle.decide(OP_1, word)
                    cycle.commit("decide OP-01 on its abandoned planning")
                    cycle.observe(2, 1, set())
                    cycle.commit("O(2) after the decision")
                    after = cycle.cli()
                    self.assertEqual(
                        (
                            after["phase"],
                            after["dirty"],
                            after["repair_selection"],
                            after["spent_rounds"],
                        ),
                        ("verify clean", [], [], 1),
                    )
                    git(cycle.root, "checkout", "--quiet", before)
                    control = cycle.cli()
                    self.assertEqual(
                        (control["phase"], control["dirty"], control["spent_rounds"]),
                        ("verify dirty", [CARD_A], 1),
                    )

    def test_an_effect_branch_whose_sole_card_is_blocked_completes(self) -> None:
        """The reported shape: the EFF guide's one card verified `blocked`, then
        a decision on EFF-01 and the observation that omits it."""
        for layout in LAYOUTS:
            for word in ("landed", "rejected"):
                with self.subTest(layout=layout.__name__, word=word):
                    cycle = self.cycle({CARD_A: (OP_1,)}, layout)
                    cycle.delivery(1, {CARD_A: "verified"}, touch=("src/1.py",))
                    cycle.observe(1, 1, set())
                    cycle.commit("O(1) after the clean verification")
                    outcome, accounting = cycle.add_effect_outcome()
                    effect = f"{outcome}#EFF-01"
                    cycle.write(
                        EFFECT_GUIDE,
                        f"# Implementation guide\n\n{cycle.package}"
                        f"**Source:** `{outcome}`\n\n## Cards\n\n### IMPL-1: Card 1\n\n"
                        f"**Source:** `{effect}`\n\n#### Scope\n- Files: `src/1.py`\n\n"
                        + handoff(outcome, "planned", f"`{effect}`"),
                    )
                    cycle.commit("plan the EFF branch on one card")
                    cycle.delivery(
                        2,
                        {f"{EFFECT_GUIDE}#IMPL-1": "blocked"},
                        touch=("src/1.py",),
                        guide=EFFECT_GUIDE,
                    )
                    cycle.observe(2, 2, {effect}, EFFECT_GUIDE)
                    cycle.commit("O(2): EFF-01 held over its blocked card")
                    cycle.decide(effect, word)
                    cycle.commit("decide EFF-01 on its abandoned planning")
                    cycle.observe(3, 2, set(), EFFECT_GUIDE)
                    cycle.commit("O(3) omits EFF-01")
                    result = cycle.cli(
                        outcomes=(outcome,),
                        outcome_accounting=accounting,
                        guide=EFFECT_GUIDE,
                    )
                    self.assertEqual(
                        {
                            key: result[key]
                            for key in (
                                "phase",
                                "dirty",
                                "effect_pending",
                                "spent_rounds",
                                "cycle_complete",
                            )
                        },
                        {
                            "phase": "verify clean",
                            "dirty": [],
                            "effect_pending": [],
                            "spent_rounds": 2,
                            "cycle_complete": True,
                        },
                    )

    def test_a_partially_closed_card_stays_dirty(self) -> None:
        for layout in LAYOUTS:
            with self.subTest(layout=layout.__name__):
                cycle = self.blocked_round(layout, {CARD_A: (OP_1, OP_2)})
                cycle.decide(OP_1, "landed")
                cycle.observe(2, 1, {OP_2})
                cycle.commit("O(2): OP-01 decided, OP-02 still open")
                result = cycle.cli()
                self.assertEqual(
                    (result["phase"], result["dirty"], result["repair_selection"]),
                    ("verify dirty", [CARD_A], [CARD_A]),
                )

    def test_a_decision_committed_after_the_observation_closes_its_card(
        self,
    ) -> None:
        for layout in LAYOUTS:
            with self.subTest(layout=layout.__name__):
                cycle = self.blocked_round(layout, {CARD_A: (OP_1,)})
                cycle.observe(2, 1, set())
                cycle.commit("O(2) omits OP-01 before any decision exists")
                cycle.decide(OP_1, "rejected")
                cycle.commit("the decision comes later")
                # R5 asks for the decision, not for a row after it.
                self.assertEqual(cycle.cli()["dirty"], [])
                cycle.observe(3, 1, set())
                cycle.commit("O(3) after the decision")
                self.assertEqual(
                    {key: cycle.cli()[key] for key in ("phase", "dirty")},
                    {"phase": "verify clean", "dirty": []},
                )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
