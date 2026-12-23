"""Round-close resume, replan, head-correction and continuation readers, split off `tests.test_round_close`.

`IMPL-9` of the merged-review v8 package: `tests.test_round_close` ran 234 tests in
one process, so one module's wall clock carried every class. The five classes below
are independent of the rest and move here unchanged. Every helper they share stays
in `tests.test_round_close`, which other modules import by name; a TestCase is
reached through the module (`base`), never imported by name, because a TestCase
imported by name would be collected, and run, a second time in this module.
"""

from __future__ import annotations

import hashlib
import inspect
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Mapping
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

from tests import test_global_gate_resumption as gate
from tests import test_round_close as base
from tests.artifact_layout import identity
from tests.gate_scope import WHOLE_TREE_SCOPE, gate_scope
from tests.test_round_close import (
    ADMISSION_BLOCK,
    REPORT,
    ROOT,
    _ledger_row,
    build_replan_history,
    decision_report,
    drive,
    git,
    succeeds,
    tail,
)
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import (
    context_packet,
    cycle_fold,
    inner_redispatch,
    report_preflight,
    round_evidence,
)
from tools import round_close as subject
from tools.protected_runtime_record import canonical_json
from tools.worker_terminal_record import collect_receipts
from tools.refusal_route import next_step


class LandedTargetIVResumeTests(unittest.TestCase):
    """A committed decision closing a carried target IV before the terminal.

    Measured on asystent-2 at `972aaaa`: the operator's `landed` row for
    verification 1142's `IV-01` and O(3) recording it leaving were committed, the
    canonical reader agreed, and public resume still refused every ledger row.
    Here the same shape is built on the reduced round-12 history and driven
    through the public `observe` and `resume` commands.
    """

    DECISION = "docs/audits/operator-decisions-20260101-1200.md"

    def setUp(self) -> None:
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root
        self.guide_ref = identity(helper.guide)
        admission = patch.object(subject, "validate_record_bytes", return_value=[])
        admission.start()
        self.addCleanup(admission.stop)
        self.iv = identity(f"{helper.verification}#IV-01")
        self.op = identity(f"{helper.fixture.SOURCE}#OP-02")
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.previous = Path(scratch.name) / "open-refs-1.json"
        self.previous.write_text(json.dumps({"refs": sorted({self.op, self.iv})}))

    def decide(self, ref: str, *, path: str | None = None, **kwargs: str) -> str:
        path = path or self.DECISION
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        commit = git(self.root, "rev-parse", "HEAD")
        target.write_text(decision_report(ref, commit, **kwargs))
        return path

    def observe(self, *, target: str | None = None) -> dict[str, Any]:
        return succeeds(
            self,
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.helper.ledger),
            "--iter",
            "2",
            "--delivery-round",
            "4",
            "--phase",
            "operator decision: IV-01 closed; IMPL-2 still dirty",
            "--guide",
            self.helper.guide,
            "--target-subset",
            target or self.op,
            "--round-cost",
            "no attempt: an operator decision row",
            "--progress",
            "fixture",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(self.previous),
        )

    def append_row(self, open_set: set[str], left: set[str], target: set[str]) -> None:
        """O(2) by hand, its target subset free to differ from its O(n)."""
        row = _ledger_row(
            2,
            4,
            "hand-written",
            open_set,
            left,
            set(),
            identity(self.helper.guide),
        )
        cells = row.split(" | ")
        cells[6] = ", ".join(f"`{ref}`" for ref in sorted(target))
        ledger = self.helper.ledger
        ledger.write_text(
            ledger.read_text().replace(
                "\n\n## A prose section",
                "\n" + " | ".join(cells) + "\n\n## A prose section",
            )
        )

    def omission_refusal(self, where: str, commit: str) -> str:
        return (
            f"round close blocked: resume: {where} omits held target IV {self.iv}, "
            f"but its decision ({self.DECISION}) was not committed by {commit}, the "
            f"commit that first wrote it{tail()}\n"
        )

    def public(self, verification: str | None = None) -> tuple[int, str, str]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return drive(
                "resume",
                "--root",
                str(self.root),
                "--guide",
                self.helper.guide,
                "--verification",
                verification or self.helper.verification,
                "--ledger",
                str(self.helper.ledger),
            )

    def resumed(self) -> dict[str, Any]:
        code, out, err = self.public()
        self.assertEqual((0, ""), (code, err))
        return dict(json.loads(out))

    def refused(
        self,
        open_ivs: list[str],
        *,
        contradicted: bool = False,
        verification: str | None = None,
    ) -> str:
        """The machine's refusal of a history whose state `resume` prints.

        ``open_ivs`` is that state's: a decision closes its IV whenever it was
        committed, and an omission without one leaves it open.
        """
        verification = verification or self.helper.verification
        code, out, _ = self.public(verification)
        state = json.loads(out)
        self.assertEqual(
            (int(contradicted), open_ivs, None, contradicted),
            (
                code,
                state["open_target_ivs"],
                state["repair_invocation"],
                bool(state["contradictions"]),
            ),
        )
        refusal = base.machine_refusal(
            root=self.root,
            guide=self.helper.guide,
            verification=verification,
            ledger=self.helper.ledger,
        )
        return f"{refusal}\n"

    def test_public_observe_and_resume_apply_the_decision_at_its_observation(
        self,
    ) -> None:
        self.decide(self.iv)
        self.helper.commit()
        # A decision nobody observed yet leaves the ledger behind the reader.
        self.assertEqual(
            "round close blocked: resume: O(1) cardinality/digest does not bind "
            "the reconstructed canonical set; the open set changed "
            "since O(1); write O(2) with round_close.py observe first"
            f"{tail(subject.NEXT_OBSERVE.replace('<n>', '2'))}\n",
            self.refused([]),
        )
        observed = self.observe()
        self.assertEqual(([self.iv], []), (observed["left"], observed["entered"]))
        self.helper.commit()
        row_commit = git(self.root, "rev-parse", "HEAD")
        result = self.resumed()
        self.assertEqual(
            (
                2,
                1,
                [],
                [f"{self.guide_ref}#IMPL-2"],
                [f"{self.guide_ref}#IMPL-1"],
            ),
            (
                result["ledger_iteration"],
                result["open_set_cardinality"],
                result["open_target_ivs"],
                result["dirty"],
                result["verified"],
            ),
        )
        # Routing: the dirty card is still repaired; nothing was refunded.
        self.assertEqual(
            (4, 50, 5, [f"{self.guide_ref}#IMPL-2"]),
            (
                result["spent_rounds"],
                result["round_bound"],
                result["next_attempt"],
                result["repair_selection"],
            ),
        )
        self.assertEqual(result["next_action"][:22], "same-guide selective r")
        from tools import round_evidence

        with patch.object(subject, "validate_record_bytes", return_value=[]):
            machine, _ = subject.resume_machine(
                root=self.root,
                guide=self.helper.guide,
                verification=self.helper.verification,
                ledger=self.helper.ledger,
            )
            repaired = round_evidence.repair_preflight(
                self.root.resolve(),
                self.helper.guide,
                self.helper.verification,
                self.helper.ledger,
                None,
                ["IMPL-2"],
            )
        self.assertEqual(machine.pointers.target_open_refs, frozenset({self.op}))
        self.assertEqual(
            {
                ref: (row.decision_report, row.decision, row.omitting_commit)
                for ref, row in machine._decision_closures.items()
            },
            {self.iv: (identity(self.DECISION), "landed", row_commit)},
        )
        self.assertIn(identity(self.DECISION), machine.terminal_report_inventory)
        self.assertIn(self.iv, machine.terminal_target_lineage)
        self.assertEqual(
            (True, []),
            (repaired["launch_admitted"], repaired["state"]["open_target_ivs"]),
        )

    def test_physical_root_aliases_close_the_canonical_iv(self) -> None:
        alias = self.iv.replace("docs/", "docs/plumbrule/", 1)
        path = self.decide(
            alias, path="docs/plumbrule/audits/operator-decisions-20260101-1200.md"
        )
        self.helper.commit()
        self.observe()
        self.helper.commit()
        result = self.resumed()
        self.assertEqual([], result["open_target_ivs"])
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            machine, _ = subject.resume_machine(
                root=self.root,
                guide=self.helper.guide,
                verification=self.helper.verification,
                ledger=self.helper.ledger,
            )
        self.assertEqual(
            [subject.canonical_ref(path)],
            [row.decision_report for row in machine._decision_closures.values()],
        )

    def test_an_omission_without_a_decision_still_refuses(self) -> None:
        # Dropped from O(n) too: the canonical reader still lists IV-01.
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        self.assertEqual(
            "round close blocked: resume: O(2) cardinality/digest does not bind "
            "the reconstructed canonical set; the open set changed "
            "since O(2); write O(3) with round_close.py observe first"
            f"{tail(subject.NEXT_OBSERVE.replace('<n>', '3'))}\n",
            self.refused([self.iv]),
        )
        git(self.root, "reset", "--quiet", "--hard", "HEAD~1")
        # Kept in O(n), dropped only from the target subset.
        self.append_row({self.op, self.iv}, set(), {self.op})
        self.helper.commit()
        # The committed row omitted a held target IV: it has no command route.
        self.assertEqual(
            "round close blocked: ledger target subset must retain every still-open "
            f"target ref; required {sorted([self.op, self.iv])!r}; observe refuses "
            f"such a row before it writes it{tail()}\n",
            self.refused([self.iv]),
        )

    def test_a_decision_on_another_ref_leaves_the_target_iv_open(self) -> None:
        # OP-02's only card ran and stopped short, so its decision is admitted.
        self.decide(self.op, word="rejected")
        self.helper.commit()
        self.previous.write_text(json.dumps({"refs": sorted({self.op, self.iv})}))
        self.observe(target=self.iv)
        self.helper.commit()
        result = self.resumed()
        self.assertEqual(
            ([self.iv], 1), (result["open_target_ivs"], result["open_set_cardinality"])
        )

    def test_an_uncommitted_decision_closes_nothing(self) -> None:
        self.decide(self.iv)
        self.append_row({self.op}, {self.iv}, {self.op})
        git(self.root, "add", "--", str(self.helper.ledger))
        git(self.root, "commit", "--quiet", "--message", "row without its decision")
        self.assertEqual(
            "round close blocked: resume: a decision closure is read only from a "
            "lifecycle corpus identical to HEAD; uncommitted: "
            f"{self.DECISION}{tail(subject.NEXT_COMMIT)}\n",
            self.refused([self.iv]),
        )

    def test_any_uncommitted_lifecycle_report_refuses_the_closure(self) -> None:
        # An uncommitted report can widen what the reader admits (an abandoned
        # card, a discharge), so the closure never reads past HEAD.
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        draft = self.root / "docs/audits/draft notes.md"
        draft.write_text("# Draft\n")
        self.assertEqual(
            "round close blocked: resume: a decision closure is read only from a "
            "lifecycle corpus identical to HEAD; uncommitted: "
            f"docs/audits/draft notes.md{tail(subject.NEXT_COMMIT)}\n",
            self.refused([]),
        )
        draft.unlink()
        self.assertEqual([], self.resumed()["open_target_ivs"])

    def test_a_decision_committed_after_its_row_rewrites_no_history(self) -> None:
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        row_commit = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        refusal = (
            f"round close blocked: resume: O(2) omits held target IV {self.iv}, but "
            f"its decision ({self.DECISION}) was not committed by {row_commit}, the "
            f"commit that first wrote it{tail()}\n"
        )
        self.assertEqual(refusal, self.refused([]))
        # Editing another cell of the row is a contradiction (R12); it, moving its line
        # with a separator git does not count, or configuring blame moves no history.
        ledger = self.helper.ledger
        ledger.write_text(
            ledger.read_text()
            .replace(
                "# Iteration ledger — fixture", "# Iteration ledger — fixture\u2028"
            )
            .replace("| 1 | fixture |", "| 1 | fixture, edited |")
        )
        git(self.root, "config", "blame.ignoreRevsFile", ".missing-ignore-revs")
        self.helper.commit()
        self.assertEqual(refusal, self.refused([], contradicted=True))

    def test_an_invalid_decision_closes_nothing(self) -> None:
        target = self.root / self.decide(self.iv)
        target.write_text(
            target.read_text().replace(
                f"`{git(self.root, 'rev-parse', 'HEAD')}` | `python3",
                "`defaced` | `python3",
            )
        )
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        error = self.refused([self.iv])
        self.assertEqual(
            (error[:35], "defaced" in error),
            ("round close blocked: observe/open: ", True),
        )

    def test_a_decision_outside_a_decision_root_closes_nothing(self) -> None:
        self.decide(
            self.iv, path="docs/impl-guides/operator-decisions-20260101-1200.md"
        )
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        error = self.refused([self.iv])
        self.assertEqual(
            (error[:48], "so this section closes nothing" in error),
            ("round close blocked: observe/open: exit 1: ERROR", True),
        )

    V5 = "docs/impl-guides/first-guide-verify-report-20260101-1300.md"

    def verify_round_five(self, *, decided: bool, decide_after: bool = False) -> None:
        """Round 5 repairs IMPL-2; its verifier carries only still-open IVs."""
        helper, root, guide = self.helper, self.root, self.helper.guide
        guide_ref = identity(guide)
        verification_ref = identity(helper.verification)
        impl = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
        impl_ref = identity(impl)
        if decided and not decide_after:
            self.decide(self.iv)
            helper.commit()
        package = "\n".join(
            line
            for line in (root / guide).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        (root / impl).write_text(
            f"""# Implementation report
**Delivery round:** 5 of 50
**Source:** `{guide_ref}`, `{verification_ref}`
{package}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{guide_ref}#IMPL-2` | implemented | remaining gap repaired |

## Handoff
- Source: `{guide_ref}`
- Scope: `{guide_ref}#IMPL-2`
- State: `implemented`
- Evidence: `fixture`
- Next: `none`
"""
        )
        (root / self.V5).write_text(
            f"""# Verification
**Delivery round:** 5 of 50
**Source:** `{guide_ref}`, `{impl_ref}`, `{verification_ref}`
{package}
- **Previous verification-chain head:** `{verification_ref}`

## Global checks
| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 -m unittest` exit 0; tests 5/5 |
| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |
| holistic audit | PASS | See `## Holistic audit`; completed independent walk |

## Holistic audit
Independent walk: IMPL-2 still has a gap.

{ADMISSION_BLOCK}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{guide_ref}#IMPL-1` | not checked | outside the repair attempt |
| `{guide_ref}#IMPL-2` | partial | gap remains |

## Verification chain

- Attempted set: `{guide_ref}#IMPL-2`
- Re-measured set: none

## Handoff
- Source: `{guide_ref}`
- Scope: `{guide_ref}#IMPL-1`, `{guide_ref}#IMPL-2`
- State: `partial`
- Evidence: `fixture`
- Next: `none`
"""
        )
        helper.commit()
        if decided and decide_after:
            self.decide(self.iv)
            helper.commit()
        row = _ledger_row(
            2,
            5,
            "verify-complete",
            {self.op},
            {self.iv},
            set(),
            identity(helper.guide),
        )
        helper.ledger.write_text(
            helper.ledger.read_text().replace(
                "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
            )
        )
        helper.commit()

    def resume_round_five(self) -> tuple[int, str, str]:
        return self.public(self.V5)

    def test_a_verification_written_after_the_decision_omits_the_iv(self) -> None:
        # The operator lands IV-01 after O(1) listed it; the next repair's
        # verifier no longer carries it, and O(2) then records it leaving.
        self.verify_round_five(decided=True)
        code, out, err = self.resume_round_five()
        self.assertEqual((0, ""), (code, err))
        result = json.loads(out)
        self.assertEqual(
            (2, [], [identity(f"{self.helper.guide}#IMPL-2")], 5),
            (
                result["ledger_iteration"],
                result["open_target_ivs"],
                result["dirty"],
                result["spent_rounds"],
            ),
        )

    def test_a_verification_omitting_an_undecided_iv_still_refuses(self) -> None:
        for decide_after, error in (
            (
                None,
                "round close blocked: resume: O(2) cardinality/digest does not bind "
                "the reconstructed canonical set; the open set changed "
                "since O(2); write O(3) with round_close.py observe first"
                f"{tail(subject.NEXT_OBSERVE.replace('<n>', '3'))}\n",
            ),
            (
                True,
                f"round close blocked: resume: verification {self.V5} omits held "
                f"target IV {self.iv}, but its decision ({self.DECISION}) was not "
                "committed by {commit}, the commit that first wrote it" + tail() + "\n",
            ),
        ):
            with self.subTest(decide_after=decide_after):
                self.setUp()
                self.verify_round_five(
                    decided=decide_after is not None, decide_after=bool(decide_after)
                )
                added = git(
                    self.root, "log", "--format=%H", "--diff-filter=A", "--", self.V5
                )
                self.assertEqual(
                    error.format(commit=added),
                    self.refused(
                        [] if decide_after else [self.iv], verification=self.V5
                    ),
                )

    def test_a_decision_in_an_ignored_directory_closes_nothing(self) -> None:
        (self.root / ".gitignore").write_text("docs/audits/private/\n")
        self.helper.commit()
        self.decide(self.iv, path="docs/audits/private/operator-decisions-1200.md")
        # Retain the legacy bad row as a fixture: public observe now refuses it
        # before writing, while resume must still reject old committed history.
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        self.assertEqual(
            "round close blocked: resume: a decision closure is read only from a "
            "lifecycle corpus identical to HEAD; uncommitted: docs/audits/private/"
            f"{tail(subject.NEXT_COMMIT)}\n",
            self.refused([self.iv]),
        )

    def machine(self, verification: str | None = None, guide: str | None = None):
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return subject.resume_machine(
                root=self.root,
                guide=guide or self.helper.guide,
                verification=verification or self.helper.verification,
                ledger=self.helper.ledger,
            )[0]

    # R07: a working decision report git status cannot see is not HEAD's.
    def test_a_skip_worktree_edit_of_the_decision_closes_nothing(self) -> None:
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        # `git status` cannot see either kind of hidden entry.
        for flag in ("--skip-worktree", "--assume-unchanged"):
            with self.subTest(flag=flag):
                git(self.root, "update-index", flag, self.DECISION)
                target = self.root / self.DECISION
                target.write_text(target.read_text() + "\n")
                self.assertEqual(
                    "round close blocked: resume: a decision closure is read only "
                    "from a lifecycle corpus identical to HEAD; uncommitted: "
                    f"{self.DECISION}{tail(subject.NEXT_COMMIT)}\n",
                    self.refused([]),
                )
                git(
                    self.root,
                    "update-index",
                    flag.replace("--", "--no-", 1),
                    self.DECISION,
                )
                git(self.root, "checkout", "--", self.DECISION)

    # R09: the decision must hold the same bytes at the anchor, not merely exist.
    def test_a_decision_rewritten_after_its_row_closes_nothing(self) -> None:
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        row = git(self.root, "rev-parse", "HEAD")
        target = self.root / self.DECISION
        target.write_text(
            target.read_text().replace("landed as a direct commit", "landed later")
        )
        self.helper.commit()
        self.assertEqual(self.omission_refusal("O(2)", row), self.refused([]))

    # R26: every lifecycle root is part of the corpus, not only docs/audits.
    def test_an_uncommitted_report_under_any_lifecycle_root_stops_a_launch(
        self,
    ) -> None:
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        for draft in (
            "docs/impl-guides/draft notes.md",
            "docs/plumbrule/audits/draft notes.md",
        ):
            with self.subTest(draft=draft):
                path = self.root / draft
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("# Draft\n")
                self.assertIn(f"uncommitted: {draft}", self.refused([]))
                path.unlink()

    # R20: the closure carries the admitted row's own word.
    def test_a_rejected_row_closes_with_its_own_word(self) -> None:
        self.decide(self.iv, word="rejected")
        self.helper.commit()
        self.observe()
        self.helper.commit()
        self.assertEqual(
            "rejected", self.machine()._decision_closures[self.iv].decision
        )

    # R12: a renamed ledger keeps the first write of its row.
    def test_a_renamed_ledger_keeps_its_row_s_first_write(self) -> None:
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        row_commit = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        moved = self.helper.ledger.with_name("ledger-moved.md")
        git(self.root, "mv", self.helper.ledger.name, moved.name)
        self.helper.commit()
        self.helper.ledger = moved
        self.assertEqual(self.omission_refusal("O(2)", row_commit), self.refused([]))

    # R15 R16: a replan written after the decision leaves its IV uncarded.
    def replan_after(self, *, decide_first: bool) -> dict[str, str]:
        paths = build_replan_history(self.helper, with_replan_guide=False)
        root, g0, v5 = self.root, self.helper.guide, paths["v5"]
        v5_ref = identity(v5)
        iv1, iv2 = f"{identity(paths['v4'])}#IV-01", f"{identity(v5)}#IV-02"
        decision = "docs/audits/operator-decisions-20260101-1350.md"

        def decide() -> None:
            (root / decision).write_text(
                decision_report(iv1, git(root, "rev-parse", "HEAD"))
            )
            self.helper.commit()

        if decide_first:
            decide()
        package = "\n".join(
            line
            for line in (root / g0).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        g1 = "docs/impl-guides/replan-impl-guide-20260101-1400.md"
        (root / g1).write_text(
            f"""# Implementation guide — target-IV replan

**Source:** `{v5_ref}`
{package}

## Cards

### IMPL-3: Restore the regressed observable

**Source:** `{iv2}`

#### Scope
- Files: `src/path.py`

## Execution plan

### Guide execution wave 1

- **Agent 1 — Workstream A: Product** — IMPL-3 — files: `src/path.py` — complexity: M — reasoning: high

## Handoff
- Source: `{v5_ref}`
- Scope: `{iv2}`
- State: `planned`
- Evidence: `fixture`
- Next: `none`
"""
        )
        self.helper.commit()
        added = git(root, "rev-parse", "HEAD")
        if not decide_first:
            decide()
        row = _ledger_row(
            5, 5, "replan — IV-01 decided", {iv2}, {iv1}, set(), identity(g1)
        )
        self.helper.ledger.write_text(
            self.helper.ledger.read_text().replace(
                "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
            )
        )
        self.helper.commit()
        return {"g1": g1, "v5": v5, "iv1": iv1, "added": added, "decision": decision}

    def test_a_replan_written_after_the_decision_resumes(self) -> None:
        paths = self.replan_after(decide_first=True)
        machine = self.machine(paths["v5"], paths["g1"])
        row = machine._decision_closures[identity(paths["iv1"])]
        self.assertEqual(
            (row.decision_report, row.omitting_commit),
            (identity(paths["decision"]), paths["added"]),
        )

    def test_a_replan_written_before_the_decision_refuses(self) -> None:
        paths = self.replan_after(decide_first=False)
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            f"target-IV replan {paths['g1']} omits held target IV .*not committed "
            f"by {paths['added']}",
        ):
            self.machine(paths["v5"], paths["g1"])

    # R31: an edit of the verification after the decision does not move its write.
    def test_an_edit_after_the_decision_keeps_the_verification_s_first_write(self):
        self.verify_round_five(decided=True, decide_after=True)
        added = git(self.root, "log", "--format=%H", "--diff-filter=A", "--", self.V5)
        target = self.root / self.V5
        target.write_text(target.read_text() + "\n")
        self.helper.commit()
        self.assertEqual(
            self.omission_refusal(f"verification {self.V5}", added),
            self.refused([], verification=self.V5),
        )

    # R28: a stale carry is not a closure at the verification; the row is.
    def test_a_verification_still_carrying_a_decided_iv_closes_it_at_its_row(self):
        v4 = self.root / self.helper.verification
        v4.write_text(
            v4.read_text().replace(
                "| ID | Card | Severity | Problem |\n|---|---|---|---|\n"
                "| IV-01 | IMPL-2 | medium | rejected measurement |",
                "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|---|\n"
                "| IV-01 | DoD gap | medium | IMPL-2 | `src/path.py` | rejected measurement | repair it |",
            )
        )
        self.helper.commit()
        self.verify_round_five(decided=True)
        git(self.root, "reset", "--quiet", "HEAD~2")
        guide = self.helper.guide
        guide_ref = identity(guide)
        target = self.root / self.V5
        target.write_text(
            target.read_text()
            .replace(
                "## Handoff",
                f"## Carried target IVs\n\n| Finding | Card |\n|---|---|\n"
                f"| `{self.iv}` | `{guide_ref}#IMPL-2` |\n\n## Handoff",
                1,
            )
            .replace(
                f"- Scope: `{guide_ref}#IMPL-1`, `{guide_ref}#IMPL-2`\n",
                f"- Scope: `{guide_ref}#IMPL-1`, `{guide_ref}#IMPL-2`, `{self.iv}`\n",
            )
        )
        git(self.root, "add", "docs")
        git(self.root, "commit", "--quiet", "-m", "verification")
        self.helper.commit()
        code, out, err = self.resume_round_five()
        self.assertEqual((0, ""), (code, err))

    # R10: a row rewritten to omit the IV keeps its first write as its anchor.
    def test_a_row_rewritten_after_the_decision_keeps_its_first_write(self) -> None:
        self.append_row({self.op, self.iv}, set(), {self.op, self.iv})
        self.helper.commit()
        first = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        ledger = self.helper.ledger
        lines = ledger.read_text().splitlines(keepends=True)
        ledger.write_text(
            "".join(line for line in lines if not line.startswith("| 2 |"))
        )
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        self.assertEqual(
            self.omission_refusal("O(2)", first), self.refused([], contradicted=True)
        )

    def test_a_ledger_copied_from_another_keeps_its_own_rows(self) -> None:
        old = self.helper.ledger
        copied = old.with_name("cycle-ledger.md")
        copied.write_text(old.read_text())
        git(self.root, "add", copied.name)
        git(self.root, "commit", "--quiet", "-m", "successor ledger")
        self.helper.ledger = copied
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        self.assertEqual([], self.resumed()["open_target_ivs"])

    def test_a_verification_a_merge_brings_in_has_its_first_write(self) -> None:
        # The merge itself adds the report (resolved into it), so only the
        # merge's own diff against its first parent shows where it was written.
        self.verify_round_five(decided=True)
        impl = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
        written = {path: (self.root / path).read_text() for path in (impl, self.V5)}
        git(self.root, "reset", "--quiet", "--hard", "HEAD~2")
        git(self.root, "checkout", "--quiet", "-b", "side")
        (self.root / "side.txt").write_text("side\n")
        self.helper.commit()
        git(self.root, "checkout", "--quiet", "-")
        git(self.root, "merge", "--quiet", "--no-ff", "--no-commit", "side")
        for path, text in written.items():
            (self.root / path).write_text(text)
        git(self.root, "add", "--all")
        git(self.root, "commit", "--quiet", "-m", "merge the round-5 verification")
        row = _ledger_row(
            2, 5, "verify-complete", {self.op}, {self.iv}, set(), self.helper.guide
        )
        self.helper.ledger.write_text(
            self.helper.ledger.read_text().replace(
                "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
            )
        )
        self.helper.commit()
        code, out, err = self.resume_round_five()
        self.assertEqual((0, ""), (code, err))
        self.assertEqual([], json.loads(out)["open_target_ivs"])

    def test_a_shallow_clone_is_refused_by_name(self) -> None:
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        # Deep enough to hold the decision's delivery commit, still shallow.
        shallow = Path(tempfile.mkdtemp(dir=self.root.parent)) / "shallow"
        self.addCleanup(shutil.rmtree, shallow.parent)
        git(
            self.root.parent,
            "clone",
            "--quiet",
            "--depth",
            "3",
            f"file://{self.root}",
            str(shallow),
        )
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            code, out, err = drive(
                "resume",
                "--root",
                str(shallow),
                "--guide",
                self.helper.guide,
                "--verification",
                self.helper.verification,
                "--ledger",
                str(shallow / self.helper.ledger.name),
            )
        self.assertEqual(
            (
                1,
                "",
                "round close blocked: state: a cycle is read from the whole "
                "history; this clone is shallow"
                f"{tail(subject.NEXT_UNSHALLOW)}\n",
            ),
            (code, out, err),
        )

    def test_a_ledger_moved_with_an_edit_admits_no_closure(self) -> None:
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        self.decide(self.iv)
        self.helper.commit()
        ledger = self.helper.ledger
        moved = ledger.with_name("ledger-moved.md")
        git(self.root, "mv", ledger.name, moved.name)
        moved.write_text(moved.read_text() + "\nA note added with the move.\n")
        self.helper.commit()
        move = git(self.root, "rev-parse", "HEAD")
        self.helper.ledger = moved
        self.assertEqual(
            f"round close blocked: resume: {moved.name} was moved from {ledger.name} "
            f"with an edit in {move}; its first write cannot be read, so no "
            f"decision closure is admitted{tail()}\n",
            self.refused([], contradicted=True),
        )

    def test_a_row_first_written_in_an_unreadable_ledger_keeps_that_write(self) -> None:
        ledger = self.helper.ledger
        text = ledger.read_text()
        ledger.write_text(text.replace("| Iter |", "| Iteration |", 1))
        self.append_row({self.op}, {self.iv}, {self.op})
        self.helper.commit()
        first = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        ledger.write_text(ledger.read_text().replace("| Iteration |", "| Iter |", 1))
        self.helper.commit()
        self.assertEqual(self.omission_refusal("O(2)", first), self.refused([]))

    def test_a_non_ascii_ledger_path_keeps_its_history(self) -> None:
        ledger = self.helper.ledger
        moved = ledger.with_name("ledger-żółw.md")
        git(self.root, "mv", ledger.name, moved.name)
        self.helper.commit()
        self.helper.ledger = moved
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        self.assertEqual([], self.resumed()["open_target_ivs"])

    def test_the_history_before_the_decision_keeps_its_open_iv(self) -> None:
        before = git(self.root, "rev-parse", "HEAD")
        self.decide(self.iv)
        self.helper.commit()
        self.observe()
        self.helper.commit()
        self.assertEqual([], self.resumed()["open_target_ivs"])
        git(self.root, "checkout", "--quiet", before)
        historical = self.resumed()
        self.assertEqual(
            (1, [self.iv]),
            (historical["ledger_iteration"], historical["open_target_ivs"]),
        )


class PrunedWriterResumeTests(unittest.TestCase):
    """Resume reads a committed chain whose writer commits no clone carries.

    ``base.RoundCloseResumeTests`` publishes its verification report in one commit.
    Here that report carries a real admission of two writers integrated by
    cherry-pick, whose own commits are then pruned from this fixture repository
    only: the state of every fresh clone of the chain.
    """

    PLACEHOLDER = (
        b'{"fixture": "independence validation is isolated in these chain tests"}'
    )
    WRITERS = (("writer-a", "src/a.py"), ("writer-b", "src/b.py"))

    def setUp(self) -> None:
        helper = base.RoundCloseResumeTests()
        publish = helper.commit

        def admit_then_publish(*, first: bool = False) -> None:
            helper.commit = publish  # type: ignore[method-assign]
            self.admit(helper.root, helper.root / helper.verification)
            publish()

        helper.commit = admit_then_publish  # type: ignore[method-assign]
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root
        self.guide_ref = identity(helper.guide)

    @staticmethod
    def receipt(
        root: Path, owner: str, paths: list[str], base: str, head: str, status: str
    ) -> dict[str, object]:
        return collect_receipts(
            [{"owner": owner, "cards": [], "owned_paths": paths}],
            base,
            "isolated",
            [
                {
                    "owner": owner,
                    "final_head": head,
                    "actual_changed_paths": paths,
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                    "collector_status": status,
                }
            ],
            paths,
            root=root,
        )[0]

    def admit(self, root: Path, verification: Path) -> None:
        """Two isolated writers, their cherry-picks, and the report's admission."""
        base = git(root, "rev-parse", "HEAD")
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.writers: dict[str, tuple[str, Path]] = {}
        receipts = []
        for owner, path in self.WRITERS:
            worktree = Path(scratch.name) / owner
            git(
                root,
                "worktree",
                "add",
                "-q",
                "-b",
                f"throwaway/{owner}",
                str(worktree),
                base,
            )
            (worktree / path).parent.mkdir(parents=True, exist_ok=True)
            (worktree / path).write_text(f"{owner.replace('-', '_')} = 1\n")
            git(worktree, "add", path)
            git(worktree, "commit", "-qm", owner)
            head = git(worktree, "rev-parse", "HEAD")
            self.writers[owner] = (head, worktree)
            receipts.append(self.receipt(root, owner, [path], base, head, "normal"))
        for head, _ in self.writers.values():
            # A distinct committer keeps the integrated commit distinct from the
            # writer's, even when both land in the same second on the same parent.
            git(root, "-c", "user.name=Integrator", "cherry-pick", head)
        admitted = git(root, "rev-parse", "HEAD")
        owner = "orchestrator:integration"
        receipts.append(self.receipt(root, owner, [], admitted, admitted, "no-op"))
        rows = sorted(receipts, key=lambda receipt: str(receipt["owner"]))
        record = {
            "schema": "direct-protected-admission-v1",
            "admission_started_at": "2026-01-01T02:00:00Z",
            "verifier_resolved_model": "fixture",
            "verifier_resolved_effort": "high",
            "direct_launch_receipt": {
                "accepted_model": "fixture",
                "accepted_effort": "high",
                "admitted_writer_owners": [str(row["owner"]) for row in rows],
                "execution_owner": "prior-independent",
                "verdict_owner": "prior-independent",
                "expected_base": admitted,
                "issued_at": "2026-01-01T02:00:00Z",
                "no_history_run_id": "prior-independent",
            },
            "admitted_writer_rows": [
                {
                    "owner": row["owner"],
                    "final_head": row["final_head"],
                    "joined_at": "2026-01-01T01:00:00Z",
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                    "terminal_receipt": row,
                }
                for row in rows
            ],
        }
        self.payload = canonical_json(record) + "\n"
        verification.write_bytes(
            verification.read_bytes().replace(
                self.PLACEHOLDER, canonical_json(record).encode("utf-8")
            )
        )

    def present(self, commit: str) -> bool:
        return (
            subprocess.run(
                ["git", "-C", str(self.root), "cat-file", "-e", f"{commit}^{{commit}}"],
                capture_output=True,
                check=False,
            ).returncode
            == 0
        )

    def prune(self) -> None:
        """Drop the writers' worktrees, branches and reflogs, then collect them."""
        for owner, (_, worktree) in self.writers.items():
            git(self.root, "worktree", "remove", "--force", str(worktree))
            git(self.root, "branch", "-D", f"throwaway/{owner}")
        git(self.root, "reflog", "expire", "--expire=now", "--all")
        git(self.root, "gc", "-q", "--prune=now")
        self.assertEqual(
            [self.present(head) for head, _ in self.writers.values()], [False, False]
        )

    def resume(self) -> tuple[Any, dict[str, Any]]:
        return subject.resume_machine(
            root=self.root,
            guide=self.helper.guide,
            verification=self.helper.verification,
            ledger=self.helper.ledger,
        )

    def test_resume_reads_a_committed_admission_whose_writers_are_pruned(
        self,
    ) -> None:
        _, before = self.resume()
        self.prune()
        self.assertEqual(
            subject.validate_record_bytes(self.payload, root=self.root),
            ["writer 'writer-a' provenance commit is unreadable"],
        )
        _, after = self.resume()
        self.assertEqual(after, before)
        self.assertEqual(after["dirty"], [f"{self.guide_ref}#IMPL-2"])

    def test_a_link_rewritten_at_its_own_path_is_read_strictly(self) -> None:
        self.prune()
        report = self.root / self.helper.verification
        report.write_bytes(report.read_bytes() + b"\n")
        self.helper.commit()
        with self.assertRaises(subject.RoundCloseError) as caught:
            self.resume()
        self.assertEqual(
            str(caught.exception),
            "resume: writer 'writer-a' provenance commit is unreadable; "
            "committed-report context not established: "
            f"{self.helper.verification} changed after the commit that added it"
            f"{tail()}",
        )


def replan_route(head: str) -> str:
    """The replan a refused target-IV replan without dirty cards names (v102)."""

    return f"/impl-guide {head} medium --goal"


class RoundCloseReplanResumeTests(unittest.TestCase):
    """Public resume across an authorized target-IV replan (Asystent rounds 17 → 18)."""

    def setUp(self) -> None:
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root

    def resume(self, guide: str, verification: str) -> tuple[Any, dict[str, Any]]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return subject.resume_machine(
                root=self.root,
                guide=guide,
                verification=verification,
                ledger=self.helper.ledger,
            )

    def public(
        self, guide: str, verification: str, *extra: str
    ) -> tuple[int, str, str]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return drive(
                "resume",
                "--root",
                str(self.root),
                "--guide",
                guide,
                "--verification",
                verification,
                "--ledger",
                str(self.helper.ledger),
                *extra,
            )

    def lifted_stall(self, guide: str, verification: str) -> tuple[str, dict[str, Any]]:
        """The machine's refusal of rows after a stall, and the state beside it.

        A later live row lifts a stop (R14), so `resume` reads on and names no launch.
        """
        code, out, err = self.public(guide, verification)
        state = json.loads(out)
        self.assertEqual(
            (0, "", None, [], None, None),
            (
                code,
                err,
                state["stop_reason"],
                state["contradictions"],
                state["next_attempt"],
                state["repair_invocation"],
            ),
        )
        refusal = base.machine_refusal(
            root=self.root,
            guide=guide,
            verification=verification,
            ledger=self.helper.ledger,
        )
        return f"{refusal}\n", state

    def budget_chain(self, second_window: str = "") -> tuple[str, ...]:
        first = "docs/audits/operator-decisions-budget.md"
        second = "docs/cycle-state/review-cycle-decisions-2.md"
        (self.root / first).write_text(
            base.budget_decision(10) + "**New stall window:** 3\n"
        )
        (self.root / second).parent.mkdir(exist_ok=True)
        (self.root / second).write_text(base.budget_decision(15) + second_window)
        self.helper.commit()
        return ("--budget-amendment", first, "--budget-amendment", second)

    def test_operator_chain_extends_five_spent_rounds_without_changing_history(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, bound=5, through_round_six=False)
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        digest = hashlib.sha256(goal.read_bytes()).digest()
        ledger = self.helper.ledger.read_bytes()
        flags = self.budget_chain()

        def replay(*args: str) -> dict[str, Any]:
            code, out, err = self.public(paths["g1"], paths["v5"], *args)
            self.assertEqual(code, 0, err)
            return json.loads(out)

        original = replay()
        self.assertEqual("exhausted", original["budget_state"])
        self.assertIsNone(original["next_attempt"])
        for chain, expected in ((flags[:2], 10), (flags, 15)):
            result = replay(*chain)
            self.assertEqual(result["budget_amendments"], list(chain[1::2]))
            self.assertEqual(result["round_bound"], expected)
            self.assertEqual(result["stall_window"], 3)
            self.assertEqual(result["budget_state"], "available")
            self.assertEqual(result["spent_rounds"], 5)
            self.assertEqual(result["next_attempt"], 6)
            self.assertFalse(result["launch_admitted"])
            for key in (
                "guide_chain",
                "verified",
                "dirty",
                "open_target_ivs",
                "open_set_digest",
                "ledger_iteration",
            ):
                self.assertEqual(result[key], original[key], key)
        self.assertEqual(original, replay())
        self.assertEqual(digest, hashlib.sha256(goal.read_bytes()).digest())
        self.assertEqual(ledger, self.helper.ledger.read_bytes())

    def test_a_replans_stopped_first_pass_resumes_from_its_replan_source(
        self,
    ) -> None:
        """The global gate stops round 6, a replan's first pass, before verification."""
        paths = build_replan_history(self.helper, bound=7, through_round_six=False)
        g1 = identity(paths["g1"])
        package = "\n".join(
            line
            for line in (self.root / self.helper.guide).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        i6 = paths["g1"].removesuffix(".md") + "-impl-report-20260101-1500.md"
        (self.root / i6).write_text(
            f"# Implementation report\n**Delivery round:** 6 of 7\n"
            f"**Source:** `{g1}`, `none`\n{package}\n\n## Card results\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{g1}#IMPL-3` | implemented | fixture |\n"
            f"| `{g1}#IMPL-4` | implemented | fixture |\n"
        )
        ledger = "docs/impl-guides/replan-ledger-20260101-1530.md"
        (self.root / ledger).write_text(
            gate.TERMINAL_TEXT.format(
                stop="global gate",
                phase="verify",
                failed="quality gates",
                impl=identity(i6),
                head="none",
            )
        )
        iv1 = identity(f"{paths['v4']}#IV-01")
        iv2 = identity(f"{paths['v5']}#IV-02")
        row = _ledger_row(5, 6, "verify — global gate", {iv1, iv2}, set(), set(), g1)
        self.helper.ledger.write_text(
            self.helper.ledger.read_text().replace(
                "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
            )
        )
        self.helper.commit()
        bound = "".join(
            f"**{label}:** `{path}`\n**{label} commit:** "
            f"{git(self.root, 'log', '-1', '--format=%H', '--', path)}\n"
            f"**{label} SHA256:** "
            f"{hashlib.sha256((self.root / path).read_bytes()).hexdigest()}\n"
            for label, path in (
                ("Blocked terminal ledger", ledger),
                ("Latest implementation", i6),
            )
        )
        act = "docs/audits/operator-decisions-20260101-1540-resume.md"
        (self.root / act).write_text(
            "# Act\n\n## RESUME-01\n\n**Status:** approved\n"
            f"**Kind:** global-gate-resumption-v1\n**Guide:** `{g1}`\n{bound}"
            "**Failed global checks:** `quality gates`\n"
            "**Operator message:** msg_0123-abcd — 2026-01-01T12:00:00Z — continue\n"
            "**Scope:** same guide; all unverified cards; no imported verdicts\n"
            "**Round bound:** 7\n"
        )
        self.helper.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "first attempt"):
            self.resume(paths["g1"], paths["v5"])
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            machine, state = subject.resume_machine(
                root=self.root,
                guide=paths["g1"],
                verification=paths["v5"],
                ledger=self.helper.ledger,
                global_gate_resumption=f"{act}#RESUME-01",
            )
        self.assertEqual(
            ("verify dirty", 6, 7, [f"{g1}#IMPL-3", f"{g1}#IMPL-4"]),
            (
                state["phase"],
                state["spent_rounds"],
                state["next_attempt"],
                state["repair_selection"],
            ),
        )
        # The replan guide's own chain has no head yet; its source stays the feed.
        self.assertIsNone(machine.pointers.verification_chain_head)

    def test_an_approved_amendment_admits_round_six_through_repair_preflight(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, bound=5, through_round_six=False)
        flags = self.budget_chain()
        common = ("--root", self.root, "--guide", paths["g1"])
        common += ("--verification", paths["v5"], "--ledger", self.helper.ledger)
        call = ("repair-preflight", *common, "--cards", "IMPL-3,IMPL-4")

        def both(*chain: str) -> tuple[int, str, str]:
            """One call through each entry point; they must agree byte for byte."""
            by_tool = [
                gate.cli(tool, *call, *chain) for tool in (round_evidence, subject)
            ]
            self.assertEqual(by_tool[0][:2], by_tool[1][:2])
            self.assertEqual(
                by_tool[0][2].partition("blocked: ")[2],
                by_tool[1][2].partition("blocked: ")[2],
            )
            return by_tool[0]

        code, out, err = both()
        bound = json.loads(out)
        self.assertEqual(
            (1, "", "BOUND", 5, False),
            (
                code,
                err,
                bound["reason"],
                bound["state"]["round_bound"],
                bound["launch_admitted"],
            ),
        )
        code, out, err = both(*flags[:2])
        admitted = json.loads(out)
        self.assertEqual(
            (0, "", True, 10, 6, [flags[1]]),
            (
                code,
                err,
                admitted["launch_admitted"],
                admitted["state"]["round_bound"],
                admitted["state"]["next_attempt"],
                admitted["inputs"]["budget_amendments"],
            ),
        )
        # A lowering or uncommitted approval is refused exactly as resume refuses it.
        lowering = self.root / flags[3]
        lowering.write_text(base.budget_decision(7))
        self.helper.commit()
        for label in ("New round bound", "uncommitted"):
            with self.subTest(label=label):
                _, _, resumed = gate.cli(subject, "resume", *common, *flags)
                code, out, refused = both(*flags)
                self.assertEqual((1, ""), (code, out))
                self.assertIn(label, refused)
                self.assertEqual(
                    resumed.partition("blocked: ")[2],
                    refused.partition("blocked: ")[2],
                )
            lowering.write_text(base.budget_decision(15) + "edited\n")

    def sixth_observation(self, paths: Mapping[str, str]) -> tuple[str, ...]:
        previous = self.root / ".git" / "previous.json"
        iv = identity(paths["v4"]) + "#IV-01"
        previous.write_text(json.dumps({"refs": [iv]}))
        return (
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.helper.ledger),
            "--guide",
            paths["g1"],
            "--iter",
            "6",
            "--delivery-round",
            "6",
            "--phase",
            "verify dirty",
            "--round-cost",
            "1",
            "--progress",
            "dirty",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--target-subset",
            iv,
            "--previous",
            str(previous),
        )

    def test_ambiguous_second_amendment_refuses_both_commands_before_writes(
        self,
    ) -> None:
        flags = self.budget_chain()
        paths = build_replan_history(self.helper, bound=5, sixth_bound=10)
        observe = self.sixth_observation(paths)
        before = self.helper.ledger.read_bytes()
        approved = base.budget_decision(15)
        cases = [
            (approved + "  **Status:** denied\n", "Status"),
            (approved + " **New round bound:** 7\n", "New round bound"),
            (approved + "  **New stall window:** 1\n", "New stall window"),
            (
                approved + "**New stall window:** 3\n  **New stall window:** 4\n",
                "New stall window",
            ),
            (approved + "   - **Goal doc:** other.md\n", "Goal doc"),
            (approved + "* **First guide:** other.md\n", "First guide"),
            (approved + "1. **Cycle plan:** other.md\n", "Cycle plan"),
        ]
        if limit := sys.get_int_max_str_digits():
            oversized = "9" * (limit + 1)
            cases.extend(
                [
                    (approved.replace("15", oversized), "New round bound"),
                    (
                        approved + f"**New stall window:** {oversized}\n",
                        "New stall window",
                    ),
                ]
            )
        for text, label in cases:
            with (
                self.subTest(label=label),
                patch.object(subject, "validate_record_bytes", return_value=[]),
            ):
                (self.root / flags[-1]).write_text(text)
                self.helper.commit()
                code, _, error = self.public(paths["g1"], paths["v6"], *flags)
                self.assertEqual(1, code, error)
                for refusal in (error, base.refuses(self, *observe, *flags)):
                    self.assertIn(flags[-1], refusal)
                    self.assertIn(label, refusal)
                    self.assertEqual(1, refusal.count("Next:"))
                self.assertEqual(before, self.helper.ledger.read_bytes())
                self.assertFalse((self.root / subject.EVIDENCE_ROOT).exists())

    def test_observe_then_resume_amended_sixth_round_preserves_historical_denominators(
        self,
    ) -> None:
        flags = self.budget_chain(
            "  **New stall window:** 3\n\n> **Status:** denied\n\n"
            "    **Status:** denied\n\n```\n  **New round bound:** 7\n```\n"
        )
        paths = build_replan_history(self.helper, bound=5, sixth_bound=10)
        ledger = self.helper.ledger
        observe = self.sixth_observation(paths)
        before = ledger.read_bytes()
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            for chain, cause in (
                ((), "current package bound"),
                (flags[:2] * 2, flags[1]),
            ):
                err = base.refuses(self, *observe, *chain)
                self.assertIn(cause, err)
                self.assertEqual(before, ledger.read_bytes())
                self.assertFalse((self.root / subject.EVIDENCE_ROOT).exists())
            result = succeeds(self, *observe, *flags)
        self.assertTrue(Path(result["snapshot"]).is_file())
        self.helper.commit()
        code, out, err = self.public(paths["g1"], paths["v6"], *flags)
        self.assertEqual(code, 0, err)
        replay = json.loads(out)
        self.assertEqual(replay["budget_amendments"], list(flags[1::2]))
        self.assertEqual(replay["round_bound"], 15)
        self.assertEqual(replay["stall_window"], 3)
        self.assertEqual(replay["spent_rounds"], 6)
        self.assertEqual(replay["next_attempt"], 7)
        self.assertEqual(replay["ledger_iteration"], 6)
        # An approval acts only when it is named; the state then has no attempt left.
        code, out, err = self.public(paths["g1"], paths["v6"])
        unnamed = json.loads(out)
        self.assertEqual(
            (0, 5, "exhausted", None, [], 2),
            (
                code,
                unnamed["round_bound"],
                unnamed["budget_state"],
                unnamed["next_attempt"],
                unnamed["budget_amendments"],
                sum(flag in err for flag in flags[1::2]),
            ),
        )

    def staged_replan_text(
        self, helper: base.RoundCloseResumeTests, paths: dict[str, str]
    ) -> str:
        package = "\n".join(
            line
            for line in (helper.root / paths["g0"]).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        v5_ref = identity(paths["v5"])
        iv2 = f"{v5_ref}#IV-02"
        return f"""# Implementation guide — target-IV replan

**Source:** `{v5_ref}`
{package}

## Cards

### IMPL-3: Restore the regressed observable

**Source:** `{iv2}`

#### Scope
- Files: `src/path.py`

## Execution plan

### Guide execution wave 1

- **Agent 1 — Workstream A: Product** — IMPL-3 — files: `src/path.py` — complexity: M — reasoning: high

## Handoff
- Source: `{v5_ref}`
- Scope: `{iv2}`
- State: `planned`
- Evidence: `fixture`
- Next: `none`
"""

    def test_a_staged_replan_guide_is_read_by_resume_before_its_commit(self) -> None:
        """v102 CR-01: refuse before the commit that would fork the head."""
        paths = build_replan_history(self.helper, through_round_six=False)
        git(self.root, "reset", "--soft", "HEAD^")
        guide = self.root / paths["g1"]
        text = guide.read_text()

        def staged() -> list[str]:
            with patch.object(subject, "validate_record_bytes", return_value=[]):
                return subject.prospective_replan_errors(
                    self.root, paths["g1"], ledger=self.helper.ledger
                )

        git(self.root, "add", "--", paths["g1"])
        self.assertEqual(staged(), [])
        self.assertIsNone(subject._PROSPECTIVE_GUIDE.get())
        guide.write_text(
            (text[: text.index("### IMPL-4")] + text[text.index("## Execution plan") :])
            .replace(f", `{identity(paths['v4'])}#IV-01`", "")
            .replace("IMPL-3, IMPL-4", "IMPL-3")
        )
        git(self.root, "add", "--", paths["g1"])
        self.assertEqual(
            staged(),
            [
                f"resume: target-IV replan {paths['g1']} from {paths['v5']}: target IV "
                "replan target-card sources must cover every emitted target IV"
                f"{tail(replan_route(paths['v5']))}"
            ],
        )
        self.assertIsNone(subject._PROSPECTIVE_GUIDE.get())

    def test_a_staged_replan_reads_as_resume_reads_it_once_committed(self) -> None:
        cases = (
            "omits",
            "covers",
            "fork",
            "decision before observation",
            "decision then observation with replaced guide",
            "decision then observation with replan guide",
        )
        for case in cases:
            with self.subTest(case=case):
                helper = base.RoundCloseResumeTests()
                helper.setUp()
                self.addCleanup(helper.doCleanups)
                root = helper.root

                if case in {"omits", "covers"}:
                    paths = build_replan_history(helper, through_round_six=False)
                    guide = paths["g1"]
                    git(root, "reset", "--soft", "HEAD^")
                    if case == "omits":
                        path = root / guide
                        text = path.read_text()
                        path.write_text(
                            (
                                text[: text.index("### IMPL-4")]
                                + text[text.index("## Execution plan") :]
                            )
                            .replace(f", `{identity(paths['v4'])}#IV-01`", "")
                            .replace("IMPL-3, IMPL-4", "IMPL-3")
                        )
                        expected = [
                            f"resume: target-IV replan {guide} from {paths['v5']}: "
                            "target IV replan target-card sources must cover every emitted target IV"
                            f"{tail(replan_route(paths['v5']))}"
                        ]
                    else:
                        expected = []
                    git(root, "add", "--", guide)
                elif case == "fork":
                    paths = build_replan_history(helper, through_round_six=False)
                    guide = "docs/impl-guides/replan-impl-guide-20260101-1401.md"
                    (root / guide).write_text((root / paths["g1"]).read_text())
                    git(root, "add", "--", guide)
                    expected = [
                        f"resume: replan source {identity(paths['v5'])} starts more than one guide: "
                        f"{paths['g1']}{tail()}"
                    ]
                else:
                    paths = build_replan_history(helper, with_replan_guide=False)
                    iv1 = f"{identity(paths['v4'])}#IV-01"
                    iv2 = f"{identity(paths['v5'])}#IV-02"
                    decision = root / "docs/audits/operator-decisions-20260101-1350.md"
                    decision.write_text(
                        decision_report(
                            iv1, git(root, "rev-parse", "HEAD"), word="rejected"
                        )
                    )
                    helper.commit()
                    guide = "docs/impl-guides/replan-impl-guide-20260101-1400.md"
                    if case == "decision before observation":
                        expected = [
                            "resume: O(4) cardinality/digest does not bind the reconstructed "
                            "canonical set; the open set changed since O(4); write O(5) "
                            "with round_close.py observe first"
                            f"{tail(subject.NEXT_OBSERVE.replace('<n>', '5'))}"
                        ]
                    else:
                        current_guide = (
                            paths["g0"]
                            if case == "decision then observation with replaced guide"
                            else guide
                        )
                        row = _ledger_row(
                            5,
                            5,
                            "replan — IV-01 decided",
                            {iv2},
                            {iv1},
                            set(),
                            current_guide,
                        )
                        helper.ledger.write_text(
                            helper.ledger.read_text().replace(
                                "\n\n## A prose section",
                                "\n" + row + "\n\n## A prose section",
                            )
                        )
                        helper.commit()
                        expected = []
                    (root / guide).write_text(self.staged_replan_text(helper, paths))
                    git(root, "add", "--", guide)

                with patch.object(subject, "validate_record_bytes", return_value=[]):
                    staged = subject.prospective_replan_errors(
                        root, guide, ledger=helper.ledger
                    )
                helper.commit()
                try:
                    with patch.object(
                        subject, "validate_record_bytes", return_value=[]
                    ):
                        subject.resume_machine(
                            root=root,
                            guide=guide,
                            verification=paths["v5"],
                            ledger=helper.ledger,
                        )
                except subject.RoundCloseError as error:
                    committed = [str(error)]
                else:
                    committed = []
                self.assertEqual(staged, committed)
                self.assertEqual(staged, expected)

    def test_a_staged_guide_that_is_no_target_iv_replan_reads_no_ledger(self) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        git(self.root, "reset", "--soft", "HEAD^")
        guide = self.root / paths["g1"]
        text = guide.read_text()
        guide.write_text(
            (text[: text.index("### IMPL-4")] + text[text.index("## Execution plan") :])
            .replace(f", `{identity(paths['v4'])}#IV-01`", "")
            .replace("IMPL-3, IMPL-4", "IMPL-3")
        )
        plain = "docs/impl-guides/plain-impl-guide-20260101-1410.md"
        (self.root / plain).write_text(
            f"# Plain guide\n\n**Source:** `{paths['v5']}`\n\n## Cards\n"
        )
        for staged_guide in (plain, paths["g0"], paths["g1"]):
            git(self.root, "add", "--", staged_guide)
            with (
                self.subTest(guide=staged_guide),
                patch.object(subject, "validate_record_bytes", return_value=[]),
                patch.object(
                    inner_redispatch,
                    "cycle_ledgers",
                    side_effect=AssertionError("ledger lookup must be skipped"),
                ),
            ):
                self.assertEqual(
                    [], subject.prospective_replan_errors(self.root, staged_guide)
                )

    def test_a_staged_replan_finds_its_one_ledger_through_its_parent_cycle(
        self,
    ) -> None:
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        paths = build_replan_history(helper, with_replan_guide=False)
        root = helper.root
        parent = "docs/impl-guides/cycle.md"
        old_parent = "**Parent cycle:** `none — standalone goal`"
        new_parent = f"**Parent cycle:** `{parent}`"
        for path in root.rglob("*.md"):
            text = path.read_text()
            if old_parent in text:
                path.write_text(text.replace(old_parent, new_parent))
        package = "\n".join(
            line
            for line in (root / "docs/impl-guides/first-guide-goal.md")
            .read_text()
            .splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        (root / parent).write_text(f"# Cycle plan\n\n{package}\n")
        helper.ledger.write_text(
            helper.ledger.read_text().replace(
                "**Cycle plan:** `none — standalone goal`",
                f"**Cycle plan:** `{parent}`",
            )
        )
        helper.commit()

        guide = "docs/impl-guides/replan-impl-guide-20260101-1400.md"
        (root / guide).write_text(self.staged_replan_text(helper, paths))
        git(root, "add", "--", guide)
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            explicit = subject.prospective_replan_errors(
                root, guide, ledger=helper.ledger
            )
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            discovered = subject.prospective_replan_errors(root, guide)
        self.assertEqual(discovered, explicit)
        self.assertEqual(
            [
                f"resume: target-IV replan {guide} from {paths['v5']}: "
                "target IV replan target-card sources must cover every emitted target IV"
                f"{tail(replan_route(paths['v5']))}"
            ],
            discovered,
        )

        second = root / "docs/cycle-state/duplicate-ledger.md"
        second.parent.mkdir(parents=True, exist_ok=True)
        second.write_bytes(helper.ledger.read_bytes())
        git(root, "add", "--", second.relative_to(root).as_posix())
        git(
            root,
            "commit",
            "-qm",
            "add duplicate cycle ledger",
            "--only",
            "--",
            second.relative_to(root).as_posix(),
        )
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            self.assertEqual([], subject.prospective_replan_errors(root, guide))

    def replayed_stall_history(
        self,
        helper: base.RoundCloseResumeTests,
        stall_window: str | None = None,
    ) -> dict[str, str]:
        paths = build_replan_history(helper, with_replan_guide=False)
        if stall_window is not None:
            goal = helper.root / "docs/impl-guides/first-guide-goal.md"
            goal.write_text(
                goal.read_text().replace(
                    "**Round bound:** 6",
                    f"**Round bound:** 6\n**Stall window:** {stall_window}",
                )
            )
            helper.commit()
        g0, v4 = paths["g0"], paths["v4"]
        source = helper.fixture.SOURCE
        still_open = {
            f"{source}#OP-02",
            f"{v4}#IV-01",
            f"{paths['adjudication']}#IV-01",
        }
        ledger = helper.ledger
        text = (
            ledger.read_text()
            .replace("| 4 | 5 | operator decision", "| 5 | 5 | operator decision")
            .replace("| 3 | 5 | verify-complete", "| 4 | 5 | verify-complete")
        )
        head, marker, rest = text.partition(
            "\n| 2 | 4 | historical-reader-adjudication"
        )
        row, newline, tail = rest.partition("\n")
        stall = _ledger_row(3, 4, "verify-complete", still_open, set(), set(), g0)
        ledger.write_text(head + marker + row + "\n" + stall + newline + tail)
        helper.commit()
        return paths

    def test_a_raised_stall_window_resumes_past_two_quiet_observations(self) -> None:
        paths = self.replayed_stall_history(self.helper, "3")
        machine, result = self.resume(paths["g0"], paths["v5"])
        self.assertEqual(
            (None, None, 3),
            (
                machine.terminal_reason,
                result["stop_reason"],
                machine.GLOBAL_STALL_WINDOW,
            ),
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_amended_window_is_local_to_this_replay(self) -> None:
        paths = self.replayed_stall_history(self.helper)
        flags = self.budget_chain("  **New stall window:** 4\n")
        for chain, expected in ((flags[:2], 3), (flags, 4)):
            code, out, err = self.public(paths["g0"], paths["v5"], *chain)
            self.assertEqual(code, 0, err)
            self.assertEqual(json.loads(out)["stall_window"], expected)
        # Under the Goal's own window the later rows lifted the stall (R14), but the
        # machine that guards the replan still stops there, so no attempt is named.
        code, out, _ = self.public(paths["g0"], paths["v5"])
        state = json.loads(out)
        self.assertEqual(
            (0, 2, None, None),
            (code, state["stall_window"], state["stop_reason"], state["next_attempt"]),
        )
        with self.assertRaisesRegex(subject.RoundCloseError, "terminal stall stop"):
            self.resume(paths["g0"], paths["v5"])

    def test_a_stall_window_below_the_default_is_refused(self) -> None:
        paths = self.replayed_stall_history(self.helper, "1")
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            r"^resume: Stall window must be an integer of at least 2; Next: none at ",
        ):
            self.resume(paths["g0"], paths["v5"])

    def test_a_stall_window_that_is_not_an_integer_is_refused(self) -> None:
        for value in ("two", "3.5"):
            with self.subTest(value=value):
                helper = base.RoundCloseResumeTests()
                helper.setUp()
                self.addCleanup(helper.doCleanups)
                paths = self.replayed_stall_history(helper, value)
                with (
                    patch.object(subject, "validate_record_bytes", return_value=[]),
                    self.assertRaisesRegex(
                        subject.RoundCloseError,
                        r"^resume: Stall window must be an integer of at least 2; Next: none at ",
                    ),
                ):
                    subject.resume_machine(
                        root=helper.root,
                        guide=paths["g0"],
                        verification=paths["v5"],
                        ledger=helper.ledger,
                    )

    def test_the_replaced_head_s_guide_observes_until_the_ledger_names_the_replan(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        refs = tuple(sorted(subject.open_refs(self.root)))
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        previous = Path(scratch.name) / "previous.json"
        previous.write_text(json.dumps({"refs": refs}))

        def observe_fifth() -> dict[str, Any]:
            with patch.object(subject, "validate_record_bytes", return_value=[]):
                return subject.observe(
                    root=self.root,
                    ledger=self.helper.ledger,
                    iteration=5,
                    delivery_round=5,
                    phase="verify dirty",
                    guide=paths["g0"],
                    target_subset=refs,
                    round_cost="fixture",
                    progress="fixture",
                    gate="none",
                    terminator="none",
                    previous=previous,
                )

        admitted = observe_fifth()
        self.assertEqual((5, 5), (admitted["iteration"], admitted["delivery_round"]))
        self.helper.ledger.write_text(
            self.helper.ledger.read_text()
            + "\n## Internal dispatch cost\n\n"
            + "| Guide | Feedback | Limit | Cycle | Kind | Wave | Agents | Dispatch | Cost event |\n"
            + "|---|---|---|---|---|---|---|---|---|\n"
            + f"| {paths['g1']} | {paths['v5']} | 1 | 0 | planned | 1 | Agent 1 | fixture | fixture |\n"
        )
        self.helper.commit()
        with self.assertRaises(subject.RoundCloseError) as refused:
            observe_fifth()
        self.assertEqual(
            f"resume: {paths['v5']} already starts the replan guide {paths['g1']}; "
            "resume from that guide"
            f"{tail(subject.NEXT_RESUME.replace('<guide>', paths['g1']))}",
            str(refused.exception),
        )

    def test_holistic_original_ref_survives_repair_carry_and_public_replan(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, holistic=True)
        code, out, err = self.public(paths["g1"], paths["v6"])
        self.assertEqual(code, 0, err)
        result = json.loads(out)
        original = f"{identity(paths['v4'])}#IV-01"
        self.assertEqual(result["spent_rounds"], 6)
        self.assertEqual(result["round_bound"], 6)
        self.assertEqual(result["budget_state"], "exhausted")
        self.assertEqual(result["dirty"], [f"{identity(paths['g1'])}#IMPL-4"])
        self.assertEqual(result["open_set_cardinality"], 1)
        self.assertEqual(result["open_set_digest"], subject.open_set_digest([original]))
        self.assertIsNone(result["next_attempt"])

    def test_public_resume_follows_the_replan_and_keeps_cost_and_bound(self) -> None:
        paths = build_replan_history(self.helper)
        code, out, err = self.public(paths["g1"], paths["v6"])
        self.assertEqual(0, code, err)
        result = json.loads(out)
        self.assertEqual(
            (3, 3, 6, 6, None, "exhausted"),
            tuple(
                result[key]
                for key in (
                    "historical_rounds",
                    "completed_current_rounds",
                    "spent_rounds",
                    "round_bound",
                    "next_attempt",
                    "budget_state",
                )
            ),
        )
        self.assertEqual(
            "BOUND: no further attempt without an operator-approved budget",
            result["next_action"],
        )
        self.assertEqual([f"{identity(paths['g1'])}#IMPL-4"], result["dirty"])
        # A spent bound keeps the admitted selection as data but publishes no
        # command beside `next_attempt: null`: admission would refuse it (BOUND).
        self.assertEqual(
            ([f"{identity(paths['g1'])}#IMPL-4"], None),
            (result["repair_selection"], result["repair_invocation"]),
        )
        self.assertEqual([f"{identity(paths['g1'])}#IMPL-3"], result["verified"])
        self.assertEqual(paths["v6"], result["verification_head"])
        self.assertEqual(
            [
                {
                    "guide": paths["g0"],
                    "source_verification": None,
                    "head": paths["v5"],
                    "rounds": [4, 5],
                },
                {
                    "guide": paths["g1"],
                    "source_verification": paths["v5"],
                    "head": paths["v6"],
                    "rounds": [6],
                },
            ],
            result["guide_chain"],
        )
        self.assertEqual(5, result["ledger_iteration"])
        self.assertEqual({"OP": 0, "IV": 1, "EFF": 0}, result["open_counts"])
        self.assertEqual(
            subject.open_set_digest([f"{identity(paths['v4'])}#IV-01"]),
            result["open_set_digest"],
        )
        self.assertFalse(result["launch_admitted"])
        # Replaying the same committed bytes changes nothing: no cost or effect twice.
        self.assertEqual((0, out, err), self.public(paths["g1"], paths["v6"]))

    # v121 CR-01: `/impl-guide` names a target-IV replan from its source
    # verification, so every report of that guide carries `-verify-report-`.
    TARGET_IV_REPLAN = (
        "docs/impl-guides/first-guide-verify-report-20260101-1300"
        "-impl-guide-20260101-1400.md"
    )

    def target_iv_replan_repair(self) -> tuple[dict[str, str], Path]:
        """Round 7 repairs IMPL-4 of a canonically named replan and commits its report.

        Returns the history and the repair-preflight attempt context collect re-reads.
        """
        from tools import round_evidence

        paths = build_replan_history(
            self.helper, bound=8, replan_guide=self.TARGET_IV_REPLAN
        )
        g1, v6 = paths["g1"], paths["v6"]
        g1_ref, v6_ref = identity(g1), identity(v6)
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            context = round_evidence.repair_preflight(
                self.root.resolve(), g1, v6, self.helper.ledger, None, ["IMPL-4"]
            )
        self.assertEqual(
            (True, [f"{g1_ref}#IMPL-4"]),
            (context["launch_admitted"], context["attempted_cards"]),
        )
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        context_file = Path(scratch.name) / "attempt-context.json"
        context_file.write_text(json.dumps(context))
        package = "\n".join(
            line
            for line in (self.root / g1).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        i7 = g1.removesuffix(".md") + "-impl-report-20260101-1700.md"
        (self.root / i7).write_text(
            f"# Implementation report\n**Delivery round:** 7 of 8\n"
            f"**Source:** `{g1_ref}`, `{v6_ref}`\n{package}\n\n## Summary\n"
            f"- **Previous verification-chain head:** `{v6_ref}`\n"
            "- **Wave gate exit status:** wave 1: 0 (marker present, log 12B)\n\n"
            "## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{g1_ref}#IMPL-4` | implemented | gap closed |\n\n"
            f"## Handoff\n- Source: `{g1_ref}`\n- Scope: `{g1_ref}#IMPL-4`\n"
            "- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        self.helper.commit()
        paths["i7"] = i7
        return paths, context_file

    def test_a_target_iv_replan_s_repair_report_is_no_successor_verification(
        self,
    ) -> None:
        from tools import round_evidence

        paths, context_file = self.target_iv_replan_repair()
        g1, v6 = paths["g1"], paths["v6"]
        _, result = self.resume(g1, v6)
        self.assertEqual(
            ("verify dirty", [f"{identity(g1)}#IMPL-4"], 7),
            (result["phase"], result["dirty"], result["next_attempt"]),
        )
        code, _, err = self.public(g1, v6)
        self.assertEqual((0, ""), (code, err))
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            round_evidence.repair_dispatch_context(
                self.root.resolve(), g1, v6, None, ["IMPL-4"], context_file
            )

    def test_a_target_iv_replan_s_successor_verification_still_refuses(self) -> None:
        paths, _ = self.target_iv_replan_repair()
        g1, i6, v6, i7 = paths["g1"], paths["i6"], paths["v6"], paths["i7"]
        v7 = g1.removesuffix(".md") + "-verify-report-20260101-1800.md"
        (self.root / v7).write_text(
            (self.root / v6)
            .read_text()
            .replace("**Delivery round:** 6 of 8", "**Delivery round:** 7 of 8")
            .replace(f"`{i6}`", f"`{i7}`")
            .replace(
                "**Previous verification-chain head:** none",
                f"**Previous verification-chain head:** `{v6}`",
            )
        )
        self.helper.commit()
        with self.assertRaises(subject.RoundCloseError) as refused:
            self.resume(g1, v6)
        self.assertEqual(
            f"resume: supplied verification has a committed successor: {v7}"
            f"{tail(subject.NEXT_RESUME.replace('<verification report>', v7))}",
            str(refused.exception),
        )

    def test_a_target_iv_replan_report_may_name_its_guide_s_own_source(self) -> None:
        """v94 CR-01: as an EFF replan's, a direct IV replan's reports name its Source."""
        results = []
        for declared in ("v5", "goal", "v4"):
            helper = base.RoundCloseResumeTests()
            helper.setUp()
            self.addCleanup(helper.doCleanups)
            self.helper, self.root = helper, helper.root
            paths = build_replan_history(helper)
            report = helper.root / paths["v6"]
            named = helper.fixture.SOURCE if declared == "goal" else paths[declared]
            report.write_text(
                report.read_text().replace(
                    "**Previous verification-chain head:** none",
                    f"**Source reports:** `{named}`\n"
                    "**Previous verification-chain head:** none",
                )
            )
            helper.commit(first=True)
            code, out, err = self.public(paths["g1"], paths["v6"])
            results.append((declared, code, json.loads(out)["contradictions"], err))
        # A committed report's `Source reports` is not judged; the machine still is.
        self.assertEqual(
            [("v5", 0, [], ""), ("goal", 0, [], ""), ("v4", 0, [], "")], results
        )
        self.assertEqual(
            "round close blocked: resume: report Source reports differ from Goal roots"
            + tail(
                subject.NEXT_CORRECT_SOURCE.replace(
                    "<verification report>", paths["v6"]
                )
            ),
            base.machine_refusal(
                root=self.root,
                guide=paths["g1"],
                verification=paths["v6"],
                ledger=self.helper.ledger,
            ),
        )

    def test_preflight_judges_source_reports_by_resume_s_own_set(self) -> None:
        """v159 CR-01: preflight refuses exactly the `Source reports` resume refuses.

        The consumer's value is the replan's own Source plus its two IV originals.
        """
        paths = build_replan_history(self.helper)
        source, v4, v5, v6 = (
            self.helper.fixture.SOURCE,
            *map(paths.get, ("v4", "v5", "v6")),
        )
        accepted = subject.accepted_source_reports(self.root, paths["g1"])
        text = (self.root / v6).read_text()
        implementation = (self.root / paths["i6"]).read_text()
        draft = v6.replace("20260101-1600", "20260101-1601")
        refusal = "resume: report Source reports differ from Goal roots"

        def refused(errors: list[str]) -> int:
            return len([error for error in errors if refusal in error])

        readings = []
        for declared in ((v5,), (source,), (v4,), (v5, f"{v4}#IV-01", f"{v5}#IV-02")):
            line = "**Source reports:** " + ", ".join(f"`{ref}`" for ref in declared)
            report = text.replace(
                "**Previous verification-chain head:** none",
                f"{line}\n**Previous verification-chain head:** none",
            )
            readings.append(
                (
                    subject.source_reports_refusal(report, accepted),
                    refused(
                        report_preflight.draft_errors(
                            report,
                            artifact_path=draft,
                            role="verification",
                            root=self.root,
                        )
                    ),
                    refused(
                        report_preflight.implementation_readiness_errors(
                            implementation.replace(
                                "## Summary", f"{line}\n\n## Summary"
                            ),
                            root=self.root,
                            artifact_path=paths["i6"],
                        )
                    ),
                )
            )
        self.assertEqual(
            (
                ((v5,), (source,)),
                [(None, 0, 0), (None, 0, 0), (refusal, 1, 1), (refusal, 1, 1)],
            ),
            (accepted, readings),
        )

    def test_a_pre_clause_verification_s_correction_passes_its_staged_reader(
        self,
    ) -> None:
        """G-424-Q4: a `correct-source` restatement is judged by its original's history.

        Round 6's verification is committed as a release before 16.12.59 wrote it:
        its IV row has a Class clause and no `First found by:`, and its `Source
        reports` is the consumer's. Its restatement passes the staged verification
        reader. A successor that changes or adds an IV row is no restatement: that
        reader reads it as new and refuses it, and the guard refuses it too.
        """
        from tests import test_falsifiable_card_contract as staged

        paths = build_replan_history(self.helper)
        v4, v5, v6 = paths["v4"], paths["v5"], paths["v6"]
        row = (
            "| IV-01 | Fixture drift | 💡 low | holistic | `src/a.py` | The fixture "
            "reading is stale. Class: singular — one named fixture reading; Reach: "
            "pipeline; trigger: fixture reading; evidence: fixture | Refresh it. |"
        )
        consumer = ", ".join(f"`{ref}`" for ref in (v5, f"{v4}#IV-01", f"{v5}#IV-02"))
        report = self.root / v6
        report.write_text(
            report.read_text()
            .replace(
                "**Previous verification-chain head:** none",
                f"- **Source reports:** {consumer}\n"
                "**Previous verification-chain head:** none",
            )
            .replace(
                "\n## Handoff",
                "\n## Findings (sorted by severity)\n\n"
                "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
                f"|---|---|---|---|---|---|---|\n{row}\n\n## Handoff",
            )
        )
        self.helper.commit()
        correction = v6.replace("20260101-1600", "20260101-1601")
        subject.correct_source(root=self.root, report=v6, output=self.root / correction)
        restatement = (self.root / correction).read_text()
        added = row.replace("IV-01", "IV-02").replace(
            "stale. Class:", "stale. First found by: review — verifier. Class:"
        )
        successors = {
            "changed": restatement.replace("reading is stale.", "reading is wrong."),
            "added": restatement.replace(row, f"{row}\n{added}"),
        }
        reader = staged.StagedFindingClassTests(
            "test_staged_verification_reports_have_class_and_control_readings"
        )
        guard = report_preflight._guard()

        def restatement_errors() -> list[str]:
            errors = guard.analyze(self.root).errors
            return [error for error in errors if "restatement" in error]

        with (
            patch.object(
                staged, "staged_subject_paths", return_value=frozenset({correction})
            ),
            patch(
                "tests.test_runtime_execution_contract.artifact_target_root",
                return_value=self.root,
            ),
        ):
            selected = staged.StagedFindingClassTests.staged_artifacts()
            self.assertEqual((correction,), (selected or {})["verification"])
            reader.test_staged_verification_reports_have_class_and_control_readings()
            self.assertEqual([], restatement_errors())
            for name, successor in successors.items():
                self.assertNotEqual(restatement, successor)
                (self.root / correction).write_text(successor)
                with self.subTest(successor=name):
                    with self.assertRaisesRegex(
                        AssertionError, "IV-01: declares no First found by clause"
                    ):
                        reader.test_staged_verification_reports_have_class_and_control_readings()
                    self.assertEqual(
                        [
                            f"{correction}: supersedes `{identity(v6)}` but is not its "
                            "restatement with only `Source reports` corrected"
                        ],
                        restatement_errors(),
                    )

    def test_the_bound_stop_is_reachable_and_admits_no_further_attempt(self) -> None:
        paths = build_replan_history(self.helper)
        machine, result = self.resume(paths["g1"], paths["v6"])
        contract = subject._phase_contract()
        self.assertEqual(identity(paths["g1"]), machine.pointers.current_guide)
        self.assertEqual(
            identity(paths["g0"]), machine.terminal_package_context.entry_guide
        )
        blocked = machine.begin_implementation_attempt(
            guide=identity(paths["g1"]), attempted_cards=frozenset(result["dirty"])
        )
        self.assertIsNotNone(blocked)
        self.assertIs(contract.Phase.BLOCKED, machine.phase)
        self.assertIs(contract.StopReason.BOUND, blocked.stop_reason)
        self.assertEqual(
            frozenset({f"{identity(paths['v4'])}#IV-01"}),
            blocked.unresolved_target_refs,
        )

    def test_admission_only_resume_publicly_admits_the_replan_s_first_attempt(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        machine, result = self.resume(paths["g1"], paths["v5"])
        self.assertEqual(
            ("implement", 5, 6, 6),
            (
                result["phase"],
                result["spent_rounds"],
                result["round_bound"],
                result["next_attempt"],
            ),
        )
        self.assertEqual([], result["guide_chain"][-1]["rounds"])
        self.assertIsNone(result["verification_head"])
        with self.assertRaisesRegex(Exception, "repair selection"):
            machine.begin_implementation_attempt(
                guide=identity(paths["g1"]),
                attempted_cards=frozenset({f"{identity(paths['g1'])}#IMPL-3"}),
            )
        self.assertIsNone(
            machine.begin_implementation_attempt(
                guide=identity(paths["g1"]),
                attempted_cards=frozenset(
                    {
                        f"{identity(paths['g1'])}#IMPL-3",
                        f"{identity(paths['g1'])}#IMPL-4",
                    }
                ),
            )
        )
        self.assertEqual(
            6, machine.pointers.pending_implementation_attempt.delivery_round
        )

    def test_admission_only_resume_refuses_once_the_replan_has_an_attempt(self) -> None:
        paths = build_replan_history(self.helper)
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            r"first attempt .* is committed.*round_gaps.*merge_collections.*resume from its verification",
        ):
            self.resume(paths["g1"], paths["v5"])

    def test_the_predecessor_head_alone_is_stale_once_the_ledger_moved_on(self) -> None:
        paths = build_replan_history(self.helper)
        with self.assertRaisesRegex(
            subject.RoundCloseError, "already starts the replan guide"
        ):
            self.resume(paths["g0"], paths["v5"])

    def test_without_the_operator_decision_the_mixed_replan_is_refused(self) -> None:
        paths = build_replan_history(self.helper, decision=False)
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "target-IV replan .*card exactly the open historical adjudication IVs",
        ):
            self.resume(paths["g1"], paths["v6"])

    def test_a_replan_guide_that_drops_a_carried_iv_is_refused(self) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        guide = self.root / paths["g1"]
        text = guide.read_text()
        dropped = (
            text[: text.index("### IMPL-4")] + text[text.index("## Execution plan") :]
        )
        guide.write_text(
            dropped.replace(
                f"- Scope: `{identity(paths['v5'])}#IV-02`, `{identity(paths['v4'])}#IV-01`",
                f"- Scope: `{identity(paths['v5'])}#IV-02`",
            ).replace("IMPL-3, IMPL-4", "IMPL-3")
        )
        self.helper.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError, "resume: target-IV replan .*cover every"
        ):
            self.resume(paths["g1"], paths["v5"])

    def test_contradictory_ledger_guide_runs_are_refused(self) -> None:
        paths = build_replan_history(self.helper)
        text = self.helper.ledger.read_text()
        lines = [
            line.replace(
                f"`{identity(paths['g0'])}`",
                f"`{identity('docs/impl-guides/elsewhere.md')}`",
            )
            if line.startswith("| 3 |")
            else line
            for line in text.splitlines()
        ]
        self.helper.ledger.write_text("\n".join(lines) + "\n")
        self.helper.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError, r"O\(3\) Current guide contradicts"
        ):
            self.resume(paths["g1"], paths["v6"])

    def test_a_second_guide_from_the_same_head_is_refused(self) -> None:
        paths = build_replan_history(self.helper)
        rival = "docs/impl-guides/rival-impl-guide-20260101-1401.md"
        (self.root / rival).write_text((self.root / paths["g1"]).read_text())
        self.helper.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError, "starts more than one guide"
        ):
            self.resume(paths["g1"], paths["v6"])

    def test_a_later_attempt_on_the_replaced_guide_is_refused(self) -> None:
        paths = build_replan_history(self.helper)
        later = "docs/impl-guides/first-guide-impl-report-20260101-1700.md"
        (self.root / later).write_text(
            (self.root / paths["i5"])
            .read_text()
            .replace(
                f"**Source:** `{identity(paths['g0'])}`, `{identity(paths['v4'])}`",
                f"**Source:** `{identity(paths['g0'])}`, `{identity(paths['v5'])}`",
            )
        )
        self.helper.commit()
        with self.assertRaisesRegex(
            subject.RoundCloseError, "later attempt on its own guide"
        ):
            self.resume(paths["g1"], paths["v6"])

    def test_history_from_another_cycle_is_refused(self) -> None:
        paths = build_replan_history(self.helper)
        v5 = self.root / paths["v5"]
        v5.write_text(
            v5.read_text().replace(
                "**Start profile:** default", "**Start profile:** promoted"
            )
        )
        self.helper.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "another Goal package"):
            self.resume(paths["g1"], paths["v6"])

    def test_an_incomplete_round_sequence_is_refused(self) -> None:
        paths = build_replan_history(self.helper)
        text = self.helper.ledger.read_text()
        self.helper.ledger.write_text(text.replace("| 5 | 6 |", "| 5 | 7 |"))
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        goal.write_text(
            goal.read_text().replace("**Round bound:** 6", "**Round bound:** 7")
        )
        self.helper.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "do not cover ledger"):
            self.resume(paths["g1"], paths["v6"])

    def test_a_historical_iv_is_carded_by_the_replan_and_closed_without_a_decision(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, historical_card=True)
        historical = (
            paths["adjudication"],
            paths["original"],
            paths["closure"],
            self.helper.fixture.SOURCE,
        )
        committed = {
            path: git(self.root, "log", "--format=%H", "--", path).splitlines()
            for path in historical
        }
        code, out, err = self.public(paths["g1"], paths["v6"])
        self.assertEqual(0, code, err)
        result = json.loads(out)
        self.assertEqual(
            (6, 6, None),
            (result["spent_rounds"], result["round_bound"], result["next_attempt"]),
        )
        self.assertEqual(
            [
                f"{identity(paths['g1'])}#IMPL-3",
                f"{identity(paths['g1'])}#IMPL-5",
            ],
            result["verified"],
        )
        self.assertEqual([f"{identity(paths['g1'])}#IMPL-4"], result["dirty"])
        # The adjudication IV closed through its own card's verification, beside the
        # other current IVs, and every other obligation is still open.
        self.assertEqual(
            subject.open_set_digest([f"{identity(paths['v4'])}#IV-01"]),
            result["open_set_digest"],
        )
        closing = {
            cells[3].strip("`"): cells[4]
            for line in subject.run_step(
                "guard/closed",
                [
                    sys.executable,
                    str(ROOT / "references" / "finding_guard.py"),
                    "closed",
                    "--root",
                    str(self.root),
                ],
            ).splitlines()
            if line.startswith("| ")
            and len(cells := [cell.strip() for cell in line.strip("|").split("|")]) == 5
        }
        self.assertEqual(
            paths["v6"],
            closing[f"{identity(paths['adjudication'])}#IV-01"],
        )
        # The original requirement keeps its own earlier closure.
        self.assertEqual(
            paths["closure"],
            closing[f"{identity(self.helper.fixture.SOURCE)}#OP-03"],
        )
        self.assertEqual(
            [], list((self.root / "docs/audits").glob("operator-decisions-*.md"))
        )
        for path in historical:
            # Original requirement, earlier closure and adjudication are never rewritten.
            self.assertEqual(
                committed[path],
                git(self.root, "log", "--format=%H", "--", path).splitlines(),
            )
            self.assertEqual(
                1 if path != self.helper.fixture.SOURCE else len(committed[path]),
                len(committed[path]),
            )

    def test_a_historical_card_that_also_sources_another_iv_is_refused(self) -> None:
        paths = build_replan_history(
            self.helper, historical_card=True, through_round_six=False
        )
        guide = self.root / paths["g1"]
        guide.write_text(
            guide.read_text().replace(
                f"**Source:** `{identity(paths['adjudication'])}#IV-01`",
                f"**Source:** `{identity(paths['adjudication'])}#IV-01`, "
                f"`{identity(paths['v4'])}#IV-01`",
            )
        )
        self.helper.commit()
        with self.assertRaisesRegex(subject.RoundCloseError, "must name only that IV"):
            self.resume(paths["g1"], paths["v5"])

    def test_a_measured_regression_keeps_its_real_outcome_and_its_iv(self) -> None:
        paths = build_replan_history(
            self.helper, remeasured=True, with_replan_guide=False
        )
        machine, result = self.resume(paths["g0"], paths["v5"])
        contract = subject._phase_contract()
        self.assertIs(
            contract.CardOutcome.PARTIAL,
            machine.latest_measured_outcomes[f"{identity(paths['g0'])}#IMPL-1"],
        )
        self.assertEqual(
            [
                f"{identity(paths['g0'])}#IMPL-1",
                f"{identity(paths['g0'])}#IMPL-2",
            ],
            result["verified"],
        )
        self.assertEqual(
            [
                f"{identity(paths['v4'])}#IV-01",
                f"{identity(paths['v5'])}#IV-02",
            ],
            result["open_target_ivs"],
        )
        self.assertEqual(
            "target-IV replan required: commit a new guide sourcing this verification head, then prepare its first wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only",
            result["next_action"],
        )

    def test_an_undeclared_re_measurement_is_refused_before_publication(
        self,
    ) -> None:
        paths = build_replan_history(
            self.helper, remeasured=True, with_replan_guide=False
        )
        text = (self.root / paths["v5"]).read_text()
        undeclared = text.replace(
            f"- Re-measured set: `{identity(paths['g0'])}#IMPL-2`, "
            f"`{identity(paths['g0'])}#IMPL-1`",
            f"- Re-measured set: `{identity(paths['g0'])}#IMPL-2`",
        )
        errors = report_preflight.draft_errors(
            undeclared, artifact_path=paths["v5"], role="verification"
        )
        self.assertEqual(
            [
                "a card measured outside the attempted set must be listed by exact "
                f"ref in `Re-measured set`: {identity(paths['g0'])}#IMPL-1"
            ],
            [error for error in errors if "Re-measured set" in error],
        )
        declared = report_preflight.draft_errors(
            text, artifact_path=paths["v5"], role="verification"
        )
        self.assertEqual(
            [],
            [error for error in declared if "Re-measured set" in error],
        )

    def test_a_replan_after_a_replayed_stall_is_refused(self) -> None:
        # Round 5 ends with two observations that leave nothing: the stall ends
        # the cycle before the target-IV replan that follows it in the history.
        paths = build_replan_history(self.helper)
        v4, v5 = paths["v4"], paths["v5"]
        still_open = {f"{identity(v4)}#IV-01", f"{identity(v5)}#IV-02"}
        ledger = self.helper.ledger
        text = ledger.read_text().replace(
            "| 5 | 6 | verify-complete — BOUND", "| 7 | 6 | verify-complete — BOUND"
        )
        head, marker, rest = text.partition("\n| 4 | 5 | operator decision")
        row, newline, tail = rest.partition("\n")
        quiet = "\n".join(
            _ledger_row(
                number, 5, "quiet", still_open, set(), set(), identity(paths["g0"])
            )
            for number in (5, 6)
        )
        ledger.write_text(head + marker + row + "\n" + quiet + newline + tail)
        self.helper.commit()
        err, state = self.lifted_stall(paths["g1"], paths["v6"])
        self.assertEqual(6, state["spent_rounds"])
        self.assertEqual(
            f"round close blocked: resume: target-IV replan {paths['g1']} follows the "
            "terminal stall stop; history after a stop is contradictory"
            f"{base.tail(subject.NEXT_TERMINAL)}\n",
            err,
        )

    def test_a_delivery_round_after_a_replayed_stall_is_refused(self) -> None:
        # O(2) and a new O(3) of round 4 leave nothing: the stall ends the cycle
        # there, so the committed round 5 is contradictory history, not a repair.
        paths = self.replayed_stall_history(self.helper)
        err, state = self.lifted_stall(paths["g0"], paths["v5"])
        self.assertEqual(5, state["spent_rounds"])
        self.assertEqual(
            "round close blocked: resume: delivery round 5 follows the terminal stall "
            "stop; history after a stop is contradictory"
            f"{tail(subject.NEXT_TERMINAL)}\n",
            err,
        )

    def test_a_legacy_declared_but_abstained_card_still_resumes(self) -> None:
        # The old template listed scope-changed cards whose rows stayed
        # `not checked`; declaration without a measured row re-measures nothing.
        paths = build_replan_history(self.helper, with_replan_guide=False)
        v5 = self.root / paths["v5"]
        v5.write_text(
            v5.read_text().replace(
                f"- Re-measured set: `{identity(paths['g0'])}#IMPL-2`",
                f"- Re-measured set: `{identity(paths['g0'])}#IMPL-2`, "
                f"`{identity(paths['g0'])}#IMPL-1`",
            )
        )
        self.helper.commit()
        _, result = self.resume(paths["g0"], paths["v5"])
        self.assertEqual((5, 6), (result["spent_rounds"], result["next_attempt"]))

    def test_the_replaced_head_is_refused_and_names_its_replan_guide(self) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            f"already starts the replan guide {paths['g1']}; resume from that guide",
        ):
            self.resume(paths["g0"], paths["v5"])

    def test_an_open_historical_iv_is_shown_and_routes_to_a_replan(self) -> None:
        paths = build_replan_history(
            self.helper, decision=False, with_replan_guide=False
        )
        _, result = self.resume(paths["g0"], paths["v5"])
        self.assertEqual(
            [f"{identity(paths['adjudication'])}#IV-01"],
            result["open_historical_ivs"],
        )
        self.assertEqual(
            "target-IV replan required: commit a new guide sourcing this verification head, then prepare its first wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only",
            result["next_action"],
        )

    def test_the_same_guide_history_still_resumes_unchanged(self) -> None:
        machine, result = self.resume(self.helper.guide, self.helper.verification)
        self.assertEqual(
            [
                {
                    "guide": self.helper.guide,
                    "source_verification": None,
                    "head": self.helper.verification,
                    "rounds": [4],
                }
            ],
            result["guide_chain"],
        )
        self.assertEqual((4, 5), (result["spent_rounds"], result["next_attempt"]))


class ObservationRoundOrderTests(base.GitFixture):
    def setUp(self) -> None:
        super().setUp()
        self.ledger = "docs/cycle-state/ledger.md"
        self.verification = "docs/impl-guides/verification.md"
        (self.root / self.ledger).parent.mkdir(parents=True)
        (self.root / self.verification).parent.mkdir(parents=True)
        ledger = self.root / self.ledger
        ledger.write_text("| 1 | first row\n")
        self.commit("first observation")
        ledger.write_text("| 1 | first row\n| 2 | same-commit row\n")
        (self.root / self.verification).write_text("verification\n")
        self.commit("same-commit observation and verification")
        ledger.write_text(ledger.read_text() + "| 3 | later row\n")
        self.later = self.commit("later observation")
        ledger.write_text(ledger.read_text() + "| 4 | uncommitted row\n")

    def inside_round(
        self, iteration: int, phase: str, verification: str | None
    ) -> bool:
        return subject._observation_inside_round(
            self.root,
            self.later,
            ledger=self.ledger,
            iteration=iteration,
            phase=phase,
            verification=verification,
        )

    def test_observation_first_write_orders_it_against_verification(self) -> None:
        self.assertTrue(self.inside_round(1, "verify", self.verification))
        self.assertFalse(self.inside_round(2, "verify", self.verification))
        self.assertFalse(self.inside_round(3, "verify", self.verification))
        self.assertTrue(self.inside_round(4, "implement", self.verification))
        self.assertFalse(self.inside_round(4, "verify", self.verification))
        self.assertTrue(self.inside_round(4, "implement", None))
        self.assertFalse(self.inside_round(4, "verify", None))


class InitialContinuationTests(base.GitFixture):
    """Real Git grant/reservation history keeps one unverified delivery attempt."""

    GUIDE = "docs/impl-guides/initial-impl-guide-20261001-0800.md"
    OLD = "docs/impl-guides/initial-impl-report-20261001-0900.md"
    NEW = "docs/impl-guides/initial-impl-report-20261001-1000.md"
    CHECK = "docs/impl-guides/initial-verify-report-20261001-1100.md"
    GUIDE_REF = identity("docs/impl-guides/initial-impl-guide-20261001-0800.md")
    OLD_REF = identity("docs/impl-guides/initial-impl-report-20261001-0900.md")
    NEW_REF = identity("docs/impl-guides/initial-impl-report-20261001-1000.md")
    CHECK_REF = identity("docs/impl-guides/initial-verify-report-20261001-1100.md")

    def setUp(self) -> None:
        super().setUp()
        self.root = self.root.resolve()
        from tools import inner_redispatch

        self.budget = inner_redispatch
        (self.root / "docs/impl-guides").mkdir(parents=True)
        (self.root / "docs/audits").mkdir(parents=True)
        goal_ref = identity("docs/impl-guides/goal.md")
        cycle_ref = identity("docs/impl-guides/cycle.md")
        source_ref = identity("docs/audits/review.md")
        self.package = (
            f"**Goal doc:** `{goal_ref}`\n"
            f"**First guide:** `{self.GUIDE_REF}`\n"
            f"**Parent cycle:** `{cycle_ref}`\n"
            "**Severity floor:** medium\n**Start profile:** default\n"
        )
        (self.root / "docs/audits/review.md").write_text(
            REPORT.format(name="review.md")
        )
        (self.root / self.GUIDE).write_text(
            f"# Guide\n**Source:** `{source_ref}`\n"
            + self.package
            + f"\n### IMPL-1: Repair\n**Source:** `{identity('docs/audits/review.md#OP-01')}`\n"
            "**Wave:** 1\n\n## Execution plan\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: repair** — IMPL-1 — files: `src/a.py` — complexity: M — reasoning: high\n"
            f"\n## Handoff\n- Source: `{source_ref}`\n"
            f"- Scope: `{identity('docs/audits/review.md#OP-01')}`\n- State: `planned`\n"
            "- Evidence: `fixture`\n- Next: `none`\n"
        )
        for name in ("goal", "cycle"):
            (self.root / f"docs/impl-guides/{name}.md").write_text(
                f"# {name}\n"
                + self.package
                + f"**Source reports:** `{source_ref}`\n**Round bound:** 5\n"
            )
        self.ledger = self.root / "ledger.md"
        self.ledger.write_text(f"# Iteration ledger\n**Cycle plan:** `{cycle_ref}`\n")
        self.commit("package")
        self.reserve(0)
        self.reserve(1)
        self.ledger.write_text(
            self.ledger.read_text().replace(
                self.budget.HEADING,
                "| Iter | Delivery round | Phase | Current guide |\n"
                "|---|---|---|---|\n"
                f"| 0 | 0 | intake | `{self.GUIDE}` |\n"
                f"| 1 | 1 | implementation | `{self.GUIDE}` |\n\n"
                + self.budget.HEADING,
            )
        )
        self.old_result = self.commit("failed implementation")
        (self.root / self.OLD).write_text(self.report(self.old_result, failed=True))
        self.old_commit = self.commit("failed report")

    def reserve(self, cycle: int) -> None:
        self.budget.admit(
            root=self.root,
            guide=self.root / self.GUIDE,
            wave=1,
            agents=("Agent 1",),
            reserve=True,
            request={
                "record": "ledger.md",
                "feedback": "initial",
                "kind": "planned" if cycle == 0 else "repair",
                "cycle": cycle,
                "dispatch": f"dispatch-{cycle}",
            },
        )

    def report(self, result: str, *, failed: bool = False) -> str:
        outcome = "failed" if failed else "implemented"
        text = (
            f"# Implementation\n**Delivery round:** 1 of 5\n"
            f"**Source:** `{self.GUIDE_REF}`, `none`\n"
            + self.package
            + f"\n## Summary\n- **Source guide:** `{self.GUIDE_REF}`\n"
            "- **Previous verification-chain head:** none\n"
            f"- **Attempted card subset:** `{self.GUIDE_REF}#IMPL-1`\n"
            "- **Wave gate exit status:** wave 1: 0 (marker present, log 12B)\n"
            f"- **Result commit:** `{result}`\n\n"
            "## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.GUIDE_REF}#IMPL-1` | {outcome} | actual result `{result}` |\n"
            f"\n## Handoff\n- Source: `{self.GUIDE_REF}`\n"
            f"- Scope: `{self.GUIDE_REF}#IMPL-1`\n- State: `{outcome}`\n"
            f"- Evidence: `{result}`\n- Next: `none`\n"
        )
        if not failed:
            text += f"\n## Superseded report\n\nThis report supersedes `{self.OLD_REF}` for the same delivery round and attempted card subset.\n"
        return text

    def grant(
        self,
        *,
        commit: bool = True,
        reserve: bool = True,
        additional: int = 2,
        reserve_cycle: int = 2,
        dispatch: str = "user-grant",
    ) -> str:
        native = self.directory / "native.jsonl"
        native.write_text(
            json.dumps({"type": "session_meta", "payload": {"id": dispatch}})
            + "\n"
            + json.dumps(
                {
                    "type": "response_item",
                    "payload": {
                        "id": dispatch,
                        "type": "message",
                        "role": "user",
                        "content": [
                            {
                                "type": "input_text",
                                "text": f"Add {additional} internal repair cycles and continue.",
                            }
                        ],
                    },
                }
            )
            + "\n"
        )
        self.budget.amend(
            root=self.root,
            guide=self.root / self.GUIDE,
            request={
                "record": "ledger.md",
                "feedback": "initial",
                "additional": additional,
                "report": f"{self.OLD_REF}@{self.old_commit}",
                "native": str(native),
                "message": dispatch,
            },
        )
        if commit:
            self.commit("operator amendment")
            if reserve:
                self.reserve(reserve_cycle)
                self.commit("reserve continuation before writing")
        return git(self.root, "rev-parse", "HEAD")

    def continued(self) -> str:
        self.grant()
        (self.root / "src/a.py").write_text("repaired\n")
        self.result = self.commit("continued implementation")
        return self.report(self.result)

    def errors(self, text: str) -> list[str]:
        return report_preflight.chain_head_errors(
            text, root=self.root, artifact_path=self.NEW
        )

    def verify(self) -> None:
        (self.root / self.CHECK).write_text(
            f"# Verification\n**Delivery round:** 1 of 5\n"
            f"**Source:** `{self.GUIDE_REF}`, `{self.NEW_REF}`, `none`\n"
            + self.package
            + "**Previous verification-chain head:** none\n"
            "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.GUIDE_REF}#IMPL-1` | verified | independent reading |\n"
            f"\n## Handoff\n- Source: `{self.GUIDE_REF}`, `{self.NEW_REF}`, `none`\n"
            f"- Scope: `{self.GUIDE_REF}#IMPL-1`\n- State: `verified`\n"
            "- Evidence: `fixture`\n- Next: `none`\n"
        )
        self.commit("independent verification")

    def test_public_preflight_progress_and_resume_reader_keep_one_attempt(self) -> None:
        text = self.continued()
        draft = self.directory / "draft.md"
        draft.write_text(text)
        code, out, err = drive(
            "preflight",
            "--root",
            str(self.root),
            "--draft",
            str(draft),
            "--artifact-path",
            self.NEW,
            "--role",
            "implementation",
        )
        self.assertEqual(code, 0, out + err)
        (self.root / self.NEW).write_text(text)
        self.commit("continued report")
        before = subject.render_progress(self.root, self.GUIDE)
        self.assertEqual(
            next(row for row in before["rows"] if row["level"] == "repair round")["of"],
            "1",
        )
        self.verify()
        self.assertEqual(self.errors(text), [])
        self.assertEqual(
            subject._attempt_report(
                self.root, self.NEW, guide_id=self.GUIDE_REF, previous=None
            ),
            (self.NEW, text),
        )
        after = subject.render_progress(self.root, self.GUIDE)
        self.assertEqual(after["completed_current_rounds"], 1)
        self.assertIn("1 done / 0 running", after["display"])
        self.assertEqual((after["spent_rounds"], after["round_bound"]), (1, 5))

    def test_no_grant_or_only_staged_grant_cannot_change_result(self) -> None:
        (self.root / "src/a.py").write_text("without grant\n")
        result = self.commit("unapproved result")
        self.assertTrue(self.errors(self.report(result)))
        self.grant(commit=False)
        self.assertTrue(self.errors(self.report(result)))

    def test_grant_without_reservation_and_unrelated_result_refuse(self) -> None:
        self.grant(reserve=False)
        (self.root / "src/a.py").write_text("an unreserved result\n")
        result = self.commit("result without a reservation")
        self.assertIn(
            "bounded dispatch reservation", self.errors(self.report(result))[0]
        )
        self.reserve(2)
        self.commit("reservation")
        self.assertTrue(self.errors(self.report(self.old_commit)))
        unrelated = git(
            self.root,
            "commit-tree",
            f"{self.old_result}^{{tree}}",
            "-m",
            "unrelated result",
        )
        self.assertIn("continuation-ancestry", self.errors(self.report(unrelated))[0])
        self.assertTrue(self.errors(self.report("f" * 40)))

    def test_identity_changes_and_equal_result_disguised_by_format_refuse(self) -> None:
        text = self.continued()
        for changed in (
            text.replace("1 of 5", "2 of 5"),
            text.replace("1 of 5", "1 of 6"),
            text.replace("#IMPL-1", "#IMPL-2"),
            text.replace(
                "`none`",
                f"`{identity('docs/impl-guides/prior-verify-report-20261001-0800.md')}`",
            ),
            text.replace("**Start profile:** default", "**Start profile:** deep"),
            text.replace(
                f"**Goal doc:** `{identity('docs/impl-guides/goal.md')}`",
                f"**Goal doc:** `{identity('docs/impl-guides/other.md')}`",
            ),
            text.replace(f"`{self.result}`", self.old_result),
        ):
            with self.subTest(changed=changed.splitlines()[:9]):
                self.assertTrue(self.errors(changed))

    def test_verification_before_successor_blocks_but_future_one_does_not(self) -> None:
        text = self.continued()
        self.verify()
        self.assertIn("existing guide verification", self.errors(text)[0])

    def test_changed_cost_prefix_refuses(self) -> None:
        text = self.continued()
        original = self.ledger.read_text()
        self.ledger.write_text(original.replace("dispatch-0", "erased-dispatch"))
        self.commit("corrupted cost prefix")
        self.assertTrue(self.errors(text))

    def test_self_consistent_cost_row_cannot_exceed_the_finite_grant(self) -> None:
        self.continued()
        row = list(self.budget._rows(self.ledger.read_bytes().decode())[-1][:-1])
        row[3], row[7] = "4", "unauthorized-cycle-4"
        event = (
            "launch:"
            + hashlib.sha256(
                json.dumps(row, separators=(",", ":")).encode()
            ).hexdigest()
        )
        self.ledger.write_text(
            self.ledger.read_bytes().decode()
            + "| "
            + " | ".join([*row, event])
            + " |\n"
        )
        result = self.commit("self-consistent but unapproved reservation")
        self.assertIn(
            "bounded dispatch reservation", self.errors(self.report(result))[0]
        )

    def test_planned_cycle_zero_after_repair_is_a_valid_continuation_row(self) -> None:
        plan = (
            (self.root / self.GUIDE)
            .read_text(encoding="utf-8")
            .replace(
                "### Guide execution wave 1 (parallel)\n"
                "- **Agent 1 — Workstream A: repair** — IMPL-1 — files: `src/a.py` — complexity: M — reasoning: high\n",
                "### Guide execution wave 1 (parallel)\n"
                "- **Agent 1 — Workstream A: repair** — IMPL-1 — files: `src/a.py` — complexity: M — reasoning: high\n"
                "- **Agent 2 — Workstream B: repair** — IMPL-2 — files: `src/b.py` — complexity: M — reasoning: high\n",
            )
        )
        (self.root / self.GUIDE).write_text(plan, encoding="utf-8")
        self.commit("add a second planned owner")
        self.budget.admit(
            root=self.root,
            guide=self.root / self.GUIDE,
            wave=1,
            agents=("Agent 2",),
            reserve=True,
            request={
                "record": "ledger.md",
                "feedback": "initial",
                "kind": "planned",
                "cycle": 0,
                "dispatch": "planned-after-repair",
            },
        )
        self.commit("planned row follows repair")
        text = self.continued()
        self.assertEqual([], self.errors(text))

    def test_chained_grants_are_admitted_when_each_one_is_used(self) -> None:
        self.grant(additional=1, reserve_cycle=2, dispatch="grant-one")
        self.grant(additional=1, reserve_cycle=3, dispatch="grant-two")
        (self.root / "src/a.py").write_text("repaired twice\n")
        result = self.commit("continued implementation under chained grants")
        self.assertEqual([], self.errors(self.report(result)))

    def test_a_committed_grant_without_a_later_cycle_is_named_as_unused(self) -> None:
        self.grant(additional=1, reserve_cycle=2, dispatch="grant-one")
        self.grant(
            additional=1,
            reserve=False,
            dispatch="unused-grant",
        )
        (self.root / "src/a.py").write_text("result after the unused grant\n")
        result = self.commit("continued implementation without using final grant")
        errors = self.errors(self.report(result))
        self.assertTrue(errors)
        self.assertIn("every committed grant must be used", errors[0])

    def test_later_terminal_ledger_copy_does_not_change_the_cutoff_proof(self) -> None:
        text = self.continued()
        (self.root / "terminal-ledger.md").write_text(
            f"# Terminal ledger\n\n**Cycle plan:** `{identity('docs/impl-guides/cycle.md')}`\n"
            "**Live register:** `ledger.md`\n"
        )
        self.commit("write a terminal ledger copy after the result")
        self.assertEqual([], self.errors(text))

    def test_second_successor_and_unproven_resume_lineage_refuse(self) -> None:
        text = self.continued()
        (self.root / self.NEW).write_text(text)
        self.commit("successor")
        other = self.NEW.replace("1000", "1030")
        self.assertIn(
            "already superseded",
            report_preflight.chain_head_errors(
                text, root=self.root, artifact_path=other
            )[0],
        )
        wrong = text.replace(f"`{self.result}`", f"`{self.old_commit}`")
        (self.root / self.NEW).write_text(wrong)
        self.commit("invalid successor rewrite")
        with self.assertRaises(subject.RoundCloseError):
            subject._attempt_report(
                self.root, self.NEW, guide_id=self.GUIDE_REF, previous=None
            )

    def test_amend_reads_the_ledger_current_guide_in_either_root_spelling(
        self,
    ) -> None:
        # docs/audits/pragmatic-review-report-v158.md#CR-01: `observe` records the
        # guide it is handed; the pending-implementation check compares identities.
        text = self.ledger.read_text(encoding="utf-8")
        self.ledger.write_text(
            text.replace(f"`{self.GUIDE}`", f"`{self.GUIDE_REF}`"), encoding="utf-8"
        )
        self.commit("the ledger names the guide's folded identity")
        self.grant(reserve=False)
        self.assertEqual(
            1, len(self.budget._amendments(self.ledger.read_text(encoding="utf-8")))
        )

    def test_correct_supplement_successor_is_exact_and_resume_reads_it(self) -> None:
        supplement = "docs/impl-guides/repair-measurements-20261001-0920.md"
        supplement_ref = identity(supplement)
        supplement_file = self.root / supplement
        supplement_file.write_text("# Repair measurement supplement\n")
        old_text = (self.root / self.OLD).read_text(encoding="utf-8")
        old_text += f"\nThe measurement repair supplement is `{supplement_ref}`.\n"
        (self.root / self.OLD).write_text(old_text, encoding="utf-8")
        self.commit("record prose-only supplement")
        successor = self.OLD.replace("0900.md", "0930.md")
        code, out, err = drive(
            "correct-supplement",
            "--root",
            str(self.root),
            "--report",
            self.OLD,
            "--supplement",
            supplement_ref,
            "--output",
            str(self.root / successor),
        )
        self.assertEqual(code, 0, out + err)
        self.assertEqual(json.loads(out)["report"], successor)
        corrected = (self.root / successor).read_text(encoding="utf-8")
        self.assertTrue(
            subject.measurement_supplement_correction(
                old_text, corrected, old_path=self.OLD
            )
        )
        changed_elsewhere = corrected.replace(
            "failed | actual result", "failed | altered result"
        )
        self.assertFalse(
            subject.measurement_supplement_correction(
                old_text, changed_elsewhere, old_path=self.OLD
            )
        )
        self.commit("publish supplement correction")
        selected_path, selected_text = subject._attempt_report(
            self.root, self.OLD, guide_id=self.GUIDE_REF, previous=None
        )
        self.assertEqual(selected_path, successor)
        self.assertEqual(
            subject._unquoted(
                subject._field(selected_text, "Measurement repair supplement")
            ),
            supplement_ref,
        )
        progress = subject.render_progress(self.root, self.GUIDE)
        self.assertEqual(progress["spent_rounds"], 1)
        self.assertEqual(progress["attempted"], 1)
        self.assertEqual(progress["completed_current_rounds"], 0)
        self.assertEqual(
            subject._attempt_successors(
                [self.OLD, successor],
                {self.OLD: old_text, successor: corrected},
                root=self.root,
            ),
            {self.OLD: successor},
        )
        with self.assertRaisesRegex(subject.RoundCloseError, "already supersedes"):
            subject.correct_supplement(
                root=self.root,
                report=self.OLD,
                supplement=supplement,
                output=self.root / self.OLD.replace("0900.md", "0940.md"),
            )

    def test_a_plain_same_attempt_successor_leaves_the_named_attempt(self) -> None:
        # A successor of a matching report that adds no supplement is judged by
        # supersession, as before the supplement correction existed; one that
        # adds a supplement and changes anything else still refuses.
        old_text = (self.root / self.OLD).read_text(encoding="utf-8")
        section = (
            "\n## Superseded report\n\nThis report supersedes "
            f"`{self.OLD}` for the same delivery round and attempted card subset.\n"
        )
        successor = self.OLD.replace("0900.md", "0930.md")
        (self.root / successor).write_text(old_text + section, encoding="utf-8")
        self.commit("publish plain same-attempt successor")
        self.assertEqual(
            subject._attempt_report(
                self.root, self.OLD, guide_id=self.GUIDE_REF, previous=None
            )[0],
            self.OLD,
        )
        supplemented = old_text.replace(
            "failed | actual result", "failed | altered result"
        ).replace(
            "## Card results",
            f"- **Measurement repair supplement:** `{identity('docs/impl-guides/s.md')}`\n\n"
            "## Card results",
            1,
        )
        self.assertNotEqual(supplemented, old_text)
        (self.root / successor).write_text(supplemented + section, encoding="utf-8")
        self.commit("rewrite successor to add a supplement and alter a result")
        with self.assertRaisesRegex(
            subject.RoundCloseError, "than its permitted same-attempt correction"
        ):
            subject._attempt_report(
                self.root, self.OLD, guide_id=self.GUIDE_REF, previous=None
            )

    # v121 CR-01: `/impl-guide` names a target-IV replan from its source
    # verification, so every report of that guide carries `-verify-report-`.
    def run_as_target_iv_replan(self, method: str) -> list[str]:
        """One method of this class, every artifact named as a target-IV replan's."""
        shaped = type(
            "TargetIVReplanContinuation",
            (InitialContinuationTests,),
            {
                "GUIDE": "docs/impl-guides/src-impl-guide-20261001-0600-verify-report-20261001-0700-impl-guide-20261001-0800.md",
                "OLD": "docs/impl-guides/src-impl-guide-20261001-0600-verify-report-20261001-0700-impl-guide-20261001-0800-impl-report-20261001-0900.md",
                "NEW": "docs/impl-guides/src-impl-guide-20261001-0600-verify-report-20261001-0700-impl-guide-20261001-0800-impl-report-20261001-1000.md",
                "CHECK": "docs/impl-guides/src-impl-guide-20261001-0600-verify-report-20261001-0700-impl-guide-20261001-0800-verify-report-20261001-1100.md",
                "GUIDE_REF": identity(
                    "docs/impl-guides/src-impl-guide-20261001-0600-verify-report-20261001-0700-impl-guide-20261001-0800.md"
                ),
                "OLD_REF": identity(
                    "docs/impl-guides/src-impl-guide-20261001-0600-verify-report-20261001-0700-impl-guide-20261001-0800-impl-report-20261001-0900.md"
                ),
                "NEW_REF": identity(
                    "docs/impl-guides/src-impl-guide-20261001-0600-verify-report-20261001-0700-impl-guide-20261001-0800-impl-report-20261001-1000.md"
                ),
                "CHECK_REF": identity(
                    "docs/impl-guides/src-impl-guide-20261001-0600-verify-report-20261001-0700-impl-guide-20261001-0800-verify-report-20261001-1100.md"
                ),
            },
        )
        result = unittest.TestResult()
        shaped(method).run(result)
        self.assertEqual(1, result.testsRun)
        return [trace for _, trace in result.errors + result.failures]

    def check_a_verification_refuses_the_amendment(self) -> None:
        self.verify()
        with self.assertRaises(self.budget.InnerRedispatchError) as refused:
            self.grant()
        self.assertEqual(
            "INNER_REDISPATCH: initial attempt already has a verification; "
            "use its exact feedback; " + next_step(inner_redispatch.AMEND_COMMAND),
            str(refused.exception),
        )

    def check_a_verification_refuses_the_continuation(self) -> None:
        text = self.continued()
        self.verify()
        self.assertEqual(
            [f"continuation follows an existing guide verification{tail()}"],
            self.errors(text),
        )

    def test_a_target_iv_replan_s_failed_report_is_no_verification(self) -> None:
        self.assertEqual(
            [],
            self.run_as_target_iv_replan(
                "test_public_preflight_progress_and_resume_reader_keep_one_attempt"
            ),
        )

    def test_a_target_iv_replan_s_own_verification_still_refuses(self) -> None:
        for method in (
            "check_a_verification_refuses_the_amendment",
            "check_a_verification_refuses_the_continuation",
        ):
            with self.subTest(method=method):
                self.assertEqual([], self.run_as_target_iv_replan(method))


class ReportMetadataRegionTests(unittest.TestCase):
    def test_resume_and_readiness_share_the_measurement_supplement_reader(self) -> None:
        from tools import report_preflight

        self.assertIn(
            "attempt_measurement_corrections(",
            inspect.getsource(subject.resume_machine),
        )
        self.assertIn(
            "attempt_measurement_corrections(",
            inspect.getsource(report_preflight.implementation_readiness_errors),
        )

    def test_superseded_report_strict_mode_requires_one_sentence(self) -> None:
        canonical = (
            "# Implementation\n\n## Superseded report\n\n"
            "This report supersedes `docs/impl-guides/old.md` for the same delivery "
            "round and attempted card subset.\n"
        )
        self.assertEqual(
            "docs/impl-guides/old.md",
            subject.superseded_report(canonical, strict=True),
        )
        for invalid in (
            canonical.replace("This report supersedes", "This report replaces"),
            canonical.replace(
                " for the same delivery round and attempted card subset.\n", "\n"
            ),
            canonical.replace(
                "attempted card subset.",
                "attempted card subset. This report supersedes `another.md`.",
            ),
        ):
            with (
                self.subTest(invalid=invalid),
                self.assertRaisesRegex(
                    subject.RoundCloseError, "Superseded report"
                ) as raised,
            ):
                subject.superseded_report(invalid, strict=True)
            self.assertIn(
                "for the same delivery round and attempted card subset",
                str(raised.exception),
            )
        self.assertIsNone(subject.superseded_report("# No supersession\n"))

    def test_resume_package_ignores_a_quoted_package_appended_after_summary(
        self,
    ) -> None:
        text = (
            "# Implementation\n"
            "**Goal doc:** `docs/impl-guides/goal.md`\n"
            "**First guide:** `docs/impl-guides/first.md`\n"
            "**Parent cycle:** `docs/impl-guides/cycle.md`\n"
            "**Severity floor:** medium\n"
            "## Summary\n"
            "- **Budget state:** approved\n"
            "## Notes\n"
            "Quoted package: **First guide:** `docs/impl-guides/other.md`\n"
            "## Verification moment\n"
            "**Start profile:** default\n"
        )
        self.assertEqual(
            identity("docs/impl-guides/first.md"),
            subject._resume_package_tuple(text)["First guide"],
        )
        duplicate = text.replace(
            "- **Budget state:** approved\n",
            "- **Budget state:** approved\n"
            "- **First guide:** `docs/impl-guides/other.md`\n",
        )
        with self.assertRaisesRegex(subject.RoundCloseError, "duplicate First guide"):
            subject._resume_package_tuple(duplicate)
        repeated = text.replace("## Notes\n", "## Summary\n\n## Notes\n")
        with self.assertRaisesRegex(subject.RoundCloseError, "repeated Summary"):
            subject._resume_package_tuple(repeated)


class ChainHeadCorrectionTests(unittest.TestCase):
    """F-01: a replan's first-pass report named its execution feedback as its head.

    Asystent's `…-0533-impl-report-20260930-0608.md` named the replan source
    verification where its own guide's head, `none`, belongs. Preflight and
    publication let it through, a paid verifier ran, and resume then refused the
    chain. The draft is now refused before it is written or verified, and a
    committed one is corrected by a same-attempt successor that changes only
    that head: one attempt, no new round, no outcome changed.
    """

    def setUp(self) -> None:
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root

    def resume(self, paths: Mapping[str, str]) -> tuple[int, Any]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            code, out, err = drive(
                "resume",
                "--root",
                str(self.root),
                "--guide",
                paths["g1"],
                "--verification",
                paths["v6"],
                "--ledger",
                str(self.helper.ledger),
            )
        return code, json.loads(out) if out else err.strip()

    def progress(self, paths: Mapping[str, str]) -> tuple[int, Any]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            code, out, err = drive(
                "progress", "--root", str(self.root), "--guide", paths["g1"], "--json"
            )
        return code, json.loads(out) if out else err.strip()

    def launch_refusal(self, paths: Mapping[str, str]) -> tuple[int, str]:
        """The machine's refusal of a history `resume` reads as the canonical one.

        A verification's own previous head places the attempt it names, whatever the
        report, or a correction of it, says.
        """
        code, state = self.resume(paths)
        self.assertEqual(
            (0, [], 6, None, [f"{identity(paths['g1'])}#IMPL-4"]),
            (
                code,
                state["contradictions"],
                state["spent_rounds"],
                state["next_attempt"],
                state["dirty"],
            ),
        )
        return 1, base.machine_refusal(
            root=self.root,
            guide=paths["g1"],
            verification=paths["v6"],
            ledger=self.helper.ledger,
        )

    def draft(self, guide: str, head: str, *, feedback: str | None = None) -> str:
        """A later draft of ``guide`` naming ``head``, shaped like round 6's report."""
        guide_ref = identity(guide)
        head_ref = identity(head)
        package = "\n".join(
            line
            for line in (self.root / guide).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        feed = (
            f"\n- **Verification feedback:** `{identity(feedback)}`" if feedback else ""
        )
        return (
            f"# Implementation report\n**Delivery round:** 7 of 7\n"
            f"**Source:** `{guide_ref}`, `{head_ref}`\n{package}\n\n## Summary\n"
            f"- **Source guide:** `{guide_ref}`\n"
            f"- **Previous verification-chain head:** `{head_ref}`{feed}\n\n"
            f"## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide_ref}#IMPL-4` | implemented | gap closed |\n\n## Handoff\n"
            f"- Source: `{guide_ref}`\n- Scope: `{guide_ref}#IMPL-4`\n"
            "- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )

    def head_errors(self, guide: str, head: str, **kwargs: str) -> list[str]:
        artifact = guide.removesuffix(".md") + "-impl-report-20260101-1700.md"
        return [
            error
            for error in report_preflight.draft_errors(
                self.draft(guide, head, **kwargs),
                artifact_path=artifact,
                role="implementation",
                root=self.root,
            )
            if error.startswith("Source names ")
        ]

    def correct(self, paths: Mapping[str, str], stamp: str = "1510") -> str:
        successor = paths["i6"].replace("-1500.md", f"-{stamp}.md")
        result = subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / successor
        )
        self.assertEqual(
            (result["supersedes"], result["report"], result["previous_head"]),
            (paths["i6"], successor, None),
        )
        self.helper.commit()
        return successor

    def test_a_replan_first_pass_naming_its_feedback_is_refused_before_any_write(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, through_round_six=False)
        g1, v5 = paths["g1"], paths["v5"]
        self.assertEqual(
            self.head_errors(g1, v5),
            [
                f"Source names `{identity(v5)}` as the previous verification-chain head, but "
                "its guide's own chain had no verification before this attempt: "
                "record `none`; a replan source or other execution feedback is "
                "Verification feedback"
            ],
        )
        # The execution feedback itself stays valid where it belongs.
        self.assertEqual(self.head_errors(g1, "none", feedback=v5), [])

    def test_an_ordinary_retry_names_its_own_guides_current_head(self) -> None:
        paths = build_replan_history(self.helper)
        g0, g1, v4, v5, v6 = (paths[key] for key in ("g0", "g1", "v4", "v5", "v6"))
        self.assertEqual((self.head_errors(g0, v5), self.head_errors(g1, v6)), ([], []))
        self.assertEqual(
            (self.head_errors(g0, v4), self.head_errors(g1, v5)),
            (
                [
                    f"Source names `{identity(v4)}` as the previous verification-chain head, "
                    f"but its guide's own chain head is `{v5}`; a replan source or "
                    "other execution feedback is Verification feedback"
                ],
                [
                    f"Source names `{identity(v5)}` as the previous verification-chain head, "
                    f"but its guide's own chain head is `{v6}`; a replan source or "
                    "other execution feedback is Verification feedback"
                ],
            ),
        )

    def test_a_verifier_never_starts_on_a_report_resume_would_refuse(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")

        def readiness(report: str) -> list[str]:
            errors = report_preflight.verifier_readiness_errors(
                (self.root / report).read_text(),
                root=self.root,
                artifact_path=report,
                readiness={
                    "admitted_head": "0" * 40,
                    "collection": {},
                    "required_readings": [],
                },
            )
            return [error for error in errors if error.startswith("Source names ")]

        refusal = (
            f"Source names `{identity(paths['v5'])}` as the previous verification-chain head, "
            "but its guide's own chain had no verification before this attempt: "
            "record `none`; a replan source or other execution feedback is "
            "Verification feedback"
        )
        self.assertEqual(readiness(paths["i6"]), [refusal])
        successor = self.correct(paths)
        self.assertEqual(readiness(successor), [])
        # The committed original still refuses, and now names what to verify.
        self.assertEqual(
            readiness(paths["i6"]),
            [
                f"{refusal}; committed `{successor}` supersedes this report: verify that one"
            ],
        )

    def test_resume_keeps_the_chain_head_apart_from_the_replan_source(self) -> None:
        # Before the replan's first pass, resume admits it from the source head,
        # yet the new guide's own chain head is none: two roles, two fields.
        paths = build_replan_history(self.helper, through_round_six=False)
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            state = succeeds(
                self,
                "resume",
                "--root",
                str(self.root),
                "--guide",
                paths["g1"],
                "--verification",
                paths["v5"],
                "--ledger",
                str(self.helper.ledger),
            )
        self.assertEqual(
            (
                state["verification_head"],
                state["guide_chain"][-1]["source_verification"],
            ),
            (None, paths["v5"]),
        )

    def test_a_committed_report_is_read_as_the_verification_that_names_it(
        self,
    ) -> None:
        # Preflight of history reads the head its own verification recorded,
        # never the guide's current tip: round 6's `none` stays valid.
        paths = build_replan_history(self.helper)
        errors = report_preflight.draft_errors(
            (self.root / paths["i6"]).read_text(),
            artifact_path=paths["i6"],
            role="implementation",
            root=self.root,
        )
        self.assertEqual([e for e in errors if e.startswith("Source names ")], [])

    def test_a_committed_malformed_head_is_corrected_without_a_new_round(
        self,
    ) -> None:
        canonical = build_replan_history(self.helper)
        expected_resume = self.resume(canonical)
        expected_progress = self.progress(canonical)
        self.assertEqual((expected_resume[0], expected_progress[0]), (0, 0))

        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root
        paths = build_replan_history(self.helper, first_pass_head="v5")
        self.assertEqual(
            self.launch_refusal(paths),
            (
                1,
                "round close blocked: resume: implementation guide or feedback "
                f"differs from verification{tail()}",
            ),
        )
        self.assertEqual(self.resume(paths), expected_resume)
        ledger = self.helper.ledger.read_text()
        successor = self.correct(paths)
        code, corrected = self.resume(paths)
        self.assertEqual(code, 0, corrected)
        # The same state as the history that was never wrong: rounds, spent and
        # bound, dirty and verified cards, open set, next attempt.
        self.assertEqual(corrected, expected_resume[1])
        self.assertEqual(
            self.progress(paths)[1]["completed_current_rounds"],
            expected_progress[1]["completed_current_rounds"],
        )
        self.assertEqual(self.helper.ledger.read_text(), ledger)
        self.assertEqual(
            git(self.root, "show", "--name-status", "--format=", "HEAD").split(),
            ["A", successor],
        )

    def test_a_correction_that_changes_anything_else_still_refuses(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        successor = paths["i6"].replace("-1500.md", "-1510.md")
        subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / successor
        )
        changed = (
            (self.root / successor).read_text().replace("gap narrowed", "gap closed")
        )
        (self.root / successor).write_text(changed)
        self.helper.commit()
        self.assertEqual(
            self.launch_refusal(paths),
            (
                1,
                f"round close blocked: resume: {successor} changes more of "
                f"{paths['i6']} than its permitted same-attempt correction{tail()}",
            ),
        )
        # `progress` reads the same chain: one attempt, however many reports.
        code, progress = self.progress(paths)
        self.assertEqual((0, 6), (code, progress["spent_rounds"]))

    def test_a_correction_carrying_more_in_its_supersession_section_refuses(
        self,
    ) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        successor = paths["i6"].replace("-1500.md", "-1510.md")
        subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / successor
        )
        with (self.root / successor).open("a") as stream:
            stream.write(f"| `{paths['g1']}#IMPL-4` | implemented | gap closed |\n")
        self.helper.commit()
        self.assertEqual(
            self.launch_refusal(paths),
            (
                1,
                f"round close blocked: resume: {successor} changes more of "
                f"{paths['i6']} than its permitted same-attempt correction{tail()}",
            ),
        )

    def test_two_corrections_of_one_report_refuse(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        first = self.correct(paths, "1510")
        second = paths["i6"].replace("-1500.md", "-1520.md")
        (self.root / second).write_text((self.root / first).read_text())
        self.helper.commit()
        self.assertEqual(
            self.launch_refusal(paths),
            (
                1,
                f"round close blocked: resume: {paths['i6']} has more than one "
                f"superseding report{tail()}",
            ),
        )
        # `progress` reads the same chain: one attempt, however many reports.
        code, progress = self.progress(paths)
        self.assertEqual((0, 6), (code, progress["spent_rounds"]))

    def test_a_correction_to_another_wrong_head_or_uncommitted_refuses(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        successor = paths["i6"].replace("-1500.md", "-1510.md")
        subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / successor
        )
        # Written but not committed: resume reads committed history only.
        self.assertEqual(self.launch_refusal(paths)[0], 1)
        wrong = (
            (self.root / successor)
            .read_text()
            .replace(
                f"**Source:** `{identity(paths['g1'])}`, `none`",
                f"**Source:** `{identity(paths['g1'])}`, `{identity(paths['v4'])}`",
            )
        )
        (self.root / successor).write_text(wrong)
        self.helper.commit()
        self.assertEqual(
            self.launch_refusal(paths),
            (
                1,
                "round close blocked: resume: implementation guide or feedback "
                f"differs from verification{tail()}",
            ),
        )

    def test_a_correction_stamped_before_its_report_refuses(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        later = paths["i6"].replace("-1500.md", "-1510.md")
        subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / later
        )
        earlier = paths["i6"].replace("-1500.md", "-1450.md")
        (self.root / later).rename(self.root / earlier)
        self.helper.commit()
        self.assertEqual(
            self.launch_refusal(paths),
            (
                1,
                f"round close blocked: resume: {earlier} changes more of "
                f"{paths['i6']} than its permitted same-attempt correction{tail()}",
            ),
        )

    def test_correct_head_refuses_what_is_not_a_head_correction(self) -> None:
        paths = build_replan_history(self.helper)
        later = paths["i6"].replace("-1500.md", "-1510.md")
        earlier = paths["i6"].replace("-1500.md", "-1450.md")
        other = paths["i6"].replace("replan-impl-guide", "other-impl-guide")
        cases = (
            (
                later,
                f"correct-head: {paths['i6']} already names its previous head"
                f"{tail(subject.NEXT_RESUME)}",
            ),
            (
                earlier,
                "correct-head: the successor is the same guide's report with a later "
                f"stamp{tail(subject.NEXT_CORRECT_HEAD)}",
            ),
            (
                other,
                "correct-head: the successor is the same guide's report with a later "
                f"stamp{tail(subject.NEXT_CORRECT_HEAD)}",
            ),
        )
        for output, message in cases:
            with self.subTest(output=output):
                with self.assertRaises(subject.RoundCloseError) as raised:
                    subject.correct_head(
                        root=self.root, report=paths["i6"], output=self.root / output
                    )
                self.assertEqual(str(raised.exception), message)
                self.assertFalse((self.root / output).exists())

    def chain_errors(self, report: str, text: str | None = None) -> list[str]:
        """The chain-head check of ``report``: its committed text, or ``text``."""
        return report_preflight.chain_head_errors(
            (self.root / report).read_text() if text is None else text,
            root=self.root,
            artifact_path=report,
        )

    def later_report(self, paths: Mapping[str, str], stamp: str, head: str) -> str:
        """A committed later pass of g1 naming ``head``, at ``stamp``."""
        report = paths["g1"].removesuffix(".md") + f"-impl-report-20260101-{stamp}.md"
        (self.root / report).write_text(self.draft(paths["g1"], head))
        return report

    def verification(
        self, paths: Mapping[str, str], stamp: str, report: str, previous: str
    ) -> str:
        """A committed verification of g1 naming ``report`` after ``previous``."""
        path = paths["g1"].removesuffix(".md") + f"-verify-report-20260101-{stamp}.md"
        (self.root / path).write_text(
            (self.root / paths["v6"])
            .read_text()
            .replace(identity(paths["i6"]), identity(report))
            .replace(
                f"`{identity(report)}`, `none`\n**Goal",
                f"`{identity(report)}`, `{identity(previous)}`\n**Goal",
            )
            .replace(
                "**Previous verification-chain head:** none",
                f"**Previous verification-chain head:** `{identity(previous)}`",
            )
        )
        return path

    def test_a_repair_after_a_pre_admission_block_names_the_blocked_head(
        self,
    ) -> None:
        # A pre-admission-blocked verification carries its lineage only in its
        # Handoff; start-impl and the phase contract make it the repair's head.
        paths = build_replan_history(self.helper)
        g1, v6 = paths["g1"], paths["v6"]
        i7 = self.later_report(paths, "1620", v6)
        blocked = g1.removesuffix(".md") + "-verify-report-20260101-1650.md"
        (self.root / blocked).write_text(
            "# Verification — pre-admission blocked\n\n## Handoff\n"
            f"- Source: `{identity(g1)}`, `{identity(i7)}`, `{identity(v6)}`\n"
            f"- Scope: `{identity(g1)}#IMPL-4`\n"
            "- State: `blocked`\n- Evidence: `pre-admission-blocked-v1`\n"
            "- Next: `none`\n"
        )
        self.helper.commit()
        self.assertEqual(self.chain_errors(i7), [])
        self.assertEqual(self.head_errors(g1, blocked), [])
        self.assertEqual(
            self.head_errors(g1, v6),
            [
                f"Source names `{identity(v6)}` as the previous verification-chain head, but "
                f"its guide's own chain head is `{blocked}`; a replan source or "
                "other execution feedback is Verification feedback"
            ],
        )

    def test_a_supersession_claim_counts_only_once_proven(self) -> None:
        # A draft naming the stale head `none` cannot adopt i6's head by
        # declaring it replaces i6: it is another attempt.
        paths = build_replan_history(self.helper)
        g1, i6 = paths["g1"], paths["i6"]
        report = g1.removesuffix(".md") + "-impl-report-20260101-1700.md"
        claim = (
            "\n## Superseded report\n\nThis report supersedes `{}` for the same "
            "delivery round and the same attempted card subset.\n"
        )
        unproven = self.draft(g1, "none") + claim.format(identity(i6))
        self.assertEqual(
            self.chain_errors(report, unproven),
            [
                f"progress/supersession: {report} changes the attempted cards, "
                f"result commit or delivery round{tail()}"
            ],
        )
        earlier = g1.removesuffix(".md") + "-impl-report-20260101-1450.md"
        self.assertEqual(
            self.chain_errors(
                earlier, self.draft(g1, "none") + claim.format(identity(i6))
            ),
            [
                f"progress/supersession: {earlier} names an unavailable or "
                f"non-earlier report{tail()}"
            ],
        )
        missing = paths["g1"].removesuffix(".md") + "-impl-report-20260101-1450.md"
        self.assertEqual(
            self.chain_errors(
                report,
                self.draft(g1, "none") + claim.format(identity(missing)),
            ),
            [
                f"supersession: {report} supersedes `{identity(missing)}`, which is no "
                f"committed implementation report{tail()}"
            ],
        )

    def test_a_staged_verification_is_not_history(self) -> None:
        paths = build_replan_history(self.helper)
        g1, v6 = paths["g1"], paths["v6"]
        staged = [
            self.verification(paths, "1650", paths["i6"], v6),
            "docs/impl-guides/other-impl-guide-20260101-0900-verify-report-20260101-1250.md",
        ]
        (self.root / staged[1]).write_text((self.root / v6).read_text())
        git(self.root, "add", "--", *staged)
        report = g1.removesuffix(".md") + "-impl-report-20260101-1700.md"
        self.assertEqual(self.chain_errors(report, self.draft(g1, v6)), [])

    def test_a_re_measured_report_keeps_its_first_verifications_head(self) -> None:
        # A second verification of i6 re-measures it after v6: i6's own head is
        # still the one v6 recorded, and a further verifier may launch on it.
        paths = build_replan_history(self.helper)
        remeasured = self.verification(paths, "1650", paths["i6"], paths["v6"])
        self.helper.commit()
        self.assertEqual(self.chain_errors(paths["i6"]), [])
        self.assertEqual(self.head_errors(paths["g1"], remeasured), [])

    def test_an_original_already_corrected_is_not_corrected_again(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        first = self.correct(paths, "1510")
        second = paths["i6"].replace("-1500.md", "-1520.md")
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.correct_head(
                root=self.root, report=paths["i6"], output=self.root / second
            )
        self.assertEqual(
            str(raised.exception),
            f"correct-head: {first} already supersedes {paths['i6']}"
            f"{tail(subject.NEXT_RESUME)}",
        )
        self.assertFalse((self.root / second).exists())
        # A copy written by hand is refused before it can be committed.
        self.assertEqual(
            self.chain_errors(second, (self.root / first).read_text()),
            [f"supersession: {paths['i6']} is already superseded by {first}{tail()}"],
        )

    def test_a_revision_of_a_correction_keeps_the_attempts_head(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        first = self.correct(paths, "1510")
        revision = paths["i6"].replace("-1500.md", "-1520.md")
        text = (
            (self.root / first)
            .read_text()
            .replace("| implemented | gap narrowed |", "| failed | gap narrowed |")
        )
        text = text[: text.index("## Superseded report")] + (
            f"## Superseded report\n\nThis report supersedes `{identity(first)}` for the same "
            "delivery round and the same attempted card subset.\n"
        )
        self.assertEqual(self.chain_errors(revision, text), [])
        wrong = text.replace(
            f"**Source:** `{identity(paths['g1'])}`, `none`",
            f"**Source:** `{identity(paths['g1'])}`, `{identity(paths['v6'])}`",
        )
        self.assertEqual(
            self.chain_errors(revision, wrong),
            [
                f"progress/supersession: {revision} changes the attempted cards, "
                f"result commit or delivery round{tail()}"
            ],
        )

    def test_no_verifier_payload_is_built_on_a_report_naming_another_head(
        self,
    ) -> None:
        # Every protected route, the Claude one included, builds this payload.
        paths = build_replan_history(self.helper, first_pass_head="v5")

        def payload(report: str) -> bytes:
            return context_packet.protected_payload(
                {
                    "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                    "root": str(self.root),
                    "toolkit_root": str(ROOT),
                    "expected_base": git(self.root, "rev-parse", "HEAD"),
                    "instruction": f"/impl-verify {paths['g1']} {report}",
                    "source_paths": [paths["g1"], report],
                    "envelope": {"fixture": "chain head"},
                }
            )[0]

        with self.assertRaises(context_packet.PacketRefused) as raised:
            payload(paths["i6"])
        self.assertEqual(
            str(raised.exception),
            f"PROTECTED_CHAIN_HEAD_INVALID: Source names `{identity(paths['v5'])}` as the "
            "previous verification-chain head, but its guide's own chain had no "
            "verification before this attempt: record `none`; a replan source or "
            "other execution feedback is Verification feedback",
        )
        self.assertTrue(raised.exception.blocking)
        successor = self.correct(paths)
        self.assertEqual(
            payload(successor).rsplit(b"\n", 2)[1],
            f"/impl-verify {paths['g1']} {successor}".encode(),
        )

    def test_a_head_is_compared_by_identity_never_by_spelling(self) -> None:
        # Asystent keeps its lifecycle under docs/plumbrule/; a head is read
        # and named there, never as its folded docs/impl-guides/ alias.
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        stem = "docs/plumbrule/impl-guides/p-impl-guide-20260101-1000"
        guide = f"{stem}.md"
        first, second = (
            f"{stem}-impl-report-20260101-{t}.md" for t in ("1100", "1210")
        )
        head, tip = (f"{stem}-verify-report-20260101-{t}.md" for t in ("1200", "1220"))
        (root / guide).parent.mkdir(parents=True)
        (root / guide).write_text("# Guide\n")
        for path, source in (
            (first, f"`{guide}`, `none`"),
            (head, f"`{guide}`, `{first}`, `none`"),
            (second, f"`{guide}`, `none`"),
            (tip, f"`{guide}`, `{second}`, `{head}`"),
        ):
            (root / path).write_text(f"# Report\n**Source:** {source}\n")
        git(root, "init", "--quiet")
        git(root, "add", "--all")
        git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "f")

        def errors(report: str, named: str) -> list[str]:
            return report_preflight.chain_head_errors(
                f"# Report\n**Source:** `{guide}`, `{named}`\n",
                root=root,
                artifact_path=report,
            )

        def refusal(named: str, expected: str) -> list[str]:
            return [
                f"Source names `{named}` as the previous verification-chain head, but "
                f"its guide's own chain head is `{expected}`; a replan source or "
                "other execution feedback is Verification feedback"
            ]

        later = f"{stem}-impl-report-20260101-1300.md"
        self.assertEqual(errors(later, tip), [])
        self.assertEqual(errors(later, "none"), refusal("none", tip))
        # The head a verification recorded comes back as its repository names it.
        self.assertEqual(errors(second, "none"), refusal("none", head))

    def test_an_attempt_the_chain_moved_past_is_never_given_its_later_head(
        self,
    ) -> None:
        # i7 predates v6 and no verification names it: v6 is not the head it
        # was admitted from, so neither the check nor correct-head adopts it.
        paths = build_replan_history(self.helper)
        stale = self.later_report(paths, "1550", paths["v5"])
        self.helper.commit()
        refusal = (
            f"preflight: no verification names {stale}, and its guide's chain head "
            f"{paths['v6']} is not older than it: the chain moved past this attempt"
            f"{tail()}"
        )
        self.assertEqual(self.chain_errors(stale), [refusal])
        output = stale.replace("-1550.md", "-1555.md")
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.correct_head(
                root=self.root, report=stale, output=self.root / output
            )
        self.assertEqual(str(raised.exception), refusal)
        self.assertFalse((self.root / output).exists())
        # A successor written by hand is the same attempt, as old as its original.
        successor = stale.replace("-1550.md", "-1700.md")
        text = (self.root / stale).read_text().replace(
            f"`{identity(paths['v5'])}`", f"`{identity(paths['v6'])}`"
        ) + (
            f"\n## Superseded report\n\nThis report supersedes `{identity(stale)}` for the same "
            "delivery round and the same attempted card subset.\n"
        )
        self.assertEqual(
            self.chain_errors(successor, text),
            [
                f"progress/supersession: {successor} corrects the head of {stale}: "
                + refusal
            ],
        )
        # An ordinary revision is as old as the attempt it revises.
        revision = (self.root / stale).read_text().replace(
            "| implemented | gap closed |", "| failed | gap closed |"
        ) + (
            f"\n## Superseded report\n\nThis report supersedes `{identity(stale)}` for the same "
            "delivery round and the same attempted card subset.\n"
        )
        self.assertEqual(
            self.chain_errors(successor, revision),
            [refusal.replace(f"names {stale}", f"names {successor}")],
        )

    def test_a_successor_not_yet_committed_already_blocks_a_second(self) -> None:
        for staged in (False, True):
            with self.subTest(staged=staged):
                helper = base.RoundCloseResumeTests()
                helper.setUp()
                self.addCleanup(helper.doCleanups)
                self.helper, self.root = helper, helper.root
                paths = build_replan_history(helper, first_pass_head="v5")
                first = paths["i6"].replace("-1500.md", "-1510.md")
                subject.correct_head(
                    root=self.root, report=paths["i6"], output=self.root / first
                )
                if staged:
                    git(self.root, "add", "--", first)
                second = paths["i6"].replace("-1500.md", "-1520.md")
                with self.assertRaises(subject.RoundCloseError) as raised:
                    subject.correct_head(
                        root=self.root, report=paths["i6"], output=self.root / second
                    )
                self.assertEqual(
                    str(raised.exception),
                    f"correct-head: {first} already supersedes {paths['i6']}"
                    f"{tail(subject.NEXT_RESUME)}",
                )
                self.assertFalse((self.root / second).exists())
                self.assertEqual(
                    self.chain_errors(second, (self.root / first).read_text()),
                    [
                        f"supersession: {paths['i6']} is already superseded by {first}{tail()}"
                    ],
                )

    def test_a_correction_that_makes_a_right_head_wrong_moves_no_round(
        self,
    ) -> None:
        # i6 names `none`, the head v6 recorded; a successor naming the replan
        # source instead is no correction.
        paths = build_replan_history(self.helper)
        wrong = paths["i6"].replace("-1500.md", "-1510.md")
        text = (self.root / paths["i6"]).read_text().replace(
            f"**Source:** `{identity(paths['g1'])}`, `none`",
            f"**Source:** `{identity(paths['g1'])}`, `{identity(paths['v5'])}`",
        ) + (
            f"\n## Superseded report\n\nThis report supersedes `{identity(paths['i6'])}` for "
            "the same delivery round and the same attempted card subset.\n"
        )
        self.assertTrue(
            subject.head_correction((self.root / paths["i6"]).read_text(), text)
        )
        (self.root / wrong).write_text(text)
        self.helper.commit()
        # The verification names the right head, so the later report changes no round;
        # a launch still refuses it as a correction (IMPL-21).
        code, progress = self.progress(paths)
        self.assertEqual((0, 6), (code, progress["spent_rounds"]))
        self.assertEqual(
            self.launch_refusal(paths),
            (
                1,
                f"round close blocked: resume: {wrong} changes more of "
                f"{paths['i6']} than its permitted same-attempt correction{tail()}",
            ),
        )

    def test_an_unborn_repository_has_no_chain_head_yet(self) -> None:
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        git(root, "init", "--quiet")
        guide = "docs/impl-guides/u-impl-guide-20260101-1000.md"
        report = (
            "docs/impl-guides/u-impl-guide-20260101-1000-impl-report-20260101-1100.md"
        )
        self.assertEqual(
            report_preflight.chain_head_errors(
                f"# Report\n**Source:** `{guide}`, `none`\n",
                root=root,
                artifact_path=report,
            ),
            [],
        )

    def test_a_legacy_verification_is_read_as_progress_reads_it(self) -> None:
        # A two-member bold Source beside a `Previous verification-chain head`
        # field: progress reads it as the guide's head, and so does the check.
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        folder = "docs/impl-guides"
        guide = f"{folder}/l-impl-guide-20260101-1000.md"
        first = f"{folder}/l-impl-guide-20260101-1000-impl-report-20260101-1100.md"
        # Named as no verification, it is one by its `## Card verification`.
        head = f"{folder}/l-impl-guide-20260101-1000-review-20260101-1200.md"
        (root / folder).mkdir(parents=True)
        (root / guide).write_text("# Guide\n\n### IMPL-1: One card\n")
        (root / first).write_text(f"# Report\n**Source:** `{guide}`, `none`\n")
        (root / head).write_text(
            f"# Verification\n**Source:** `{guide}`, `{first}`\n\n## Verification "
            "moment\n- **Previous verification-chain head:** none\n\n## Card "
            f"verification\n| Card | Outcome | Evidence |\n|---|---|---|\n| `{guide}"
            "#IMPL-1` | partial | gap |\n"
        )
        git(root, "init", "--quiet")
        git(root, "add", "--all")
        git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "f")
        report = f"{folder}/l-impl-guide-20260101-1000-impl-report-20260101-1300.md"

        def errors(named: str) -> list[str]:
            return report_preflight.chain_head_errors(
                f"# Report\n**Source:** `{guide}`, `{named}`\n",
                root=root,
                artifact_path=report,
            )

        self.assertEqual(errors(head), [])
        self.assertEqual(
            errors("none"),
            [
                "Source names `none` as the previous verification-chain head, but its "
                f"guide's own chain head is `{head}`; a replan source or other "
                "execution feedback is Verification feedback"
            ],
        )

    def test_a_forked_chain_refuses_even_where_a_verification_names_the_report(
        self,
    ) -> None:
        paths = build_replan_history(self.helper)
        i7 = self.later_report(paths, "1620", paths["v6"])
        fork = self.verification(paths, "1650", i7, "none")
        self.helper.commit()
        refusal = (
            f"preflight: {identity(paths['g1'])} has more than one verification-chain head: "
            f"{paths['v6']}, {fork}{tail()}"
        )
        self.assertEqual(self.chain_errors(i7), [refusal])
        output = i7.replace("-1620.md", "-1630.md")
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject.correct_head(root=self.root, report=i7, output=self.root / output)
        self.assertEqual(str(raised.exception), refusal)
        self.assertFalse((self.root / output).exists())


class AttemptIdentityRoutingTests(unittest.TestCase):
    """OP-01 IMPL-2: `round_close`'s attempt sites read an attempt through its owner.

    `tools/attempt_identity.py` states an attempt as its guide and the head that
    fed it; the chain head, the guide links, the named attempt report, the
    continued initial attempt and the attempt feed each compare that identity,
    so a second spelling of one path is one attempt.
    """

    STEM = "docs/impl-guides/p-impl-guide-20260101-1000"
    ALIAS = "docs/plumbrule/impl-guides/p-impl-guide-20260101-1000"
    PACKAGE = (
        "**Goal doc:** `docs/audits/goal.md`\n"
        "**First guide:** `docs/impl-guides/p-impl-guide-20260101-1000.md`\n"
        "**Parent cycle:** none — standalone goal\n"
        "**Severity floor:** low\n"
        "**Start profile:** default\n"
    )

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        self.guide = f"{self.STEM}.md"
        self.first, self.second = (
            f"{self.STEM}-impl-report-20260101-{t}.md" for t in ("1100", "1210")
        )
        self.v1, self.v2, self.v3, self.v4 = (
            f"{self.STEM}-verify-report-20260101-{t}.md"
            for t in ("1200", "1300", "1400", "1500")
        )
        (self.root / self.guide).parent.mkdir(parents=True)
        (self.root / self.guide).write_text("# Guide\n")
        git(self.root, "init", "--quiet")

    def commit(self, sources: Mapping[str, str], extra: str = "") -> None:
        for path, source in sources.items():
            (self.root / path).write_text(f"# Report\n**Source:** {source}\n{extra}")
        git(self.root, "add", "--all")
        git(
            self.root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "f"
        )

    def head(self, report: str) -> str | None:
        return subject.expected_previous_head(
            self.root, guide=self.guide, report=report
        )

    def refusal(self, error: subject.RoundCloseError, code: str) -> str:
        """The refusal's code, read without the tail a later card appends."""
        return str(error)[: len(code)]

    def test_a_second_attempt_is_fed_by_the_first_attempts_verification(self) -> None:
        g = f"`{self.guide}`"
        self.commit(
            {
                self.first: f"{g}, `none`",
                self.v1: f"{g}, `{self.first}`, `none`",
                self.second: f"{g}, `{self.v1}`",
            }
        )
        # Before any verification names it, the second attempt is fed by the tip.
        self.assertEqual(
            (None, self.v1), (self.head(self.first), self.head(self.second))
        )
        self.commit(
            {
                self.v2: f"{g}, `{self.second}`, `{self.v1}`",
                self.v3: f"{g}, `{self.second}`, `{self.v2}`",
            }
        )
        # Its re-measurement keeps the head its first verification recorded.
        self.assertEqual(
            (None, self.v1), (self.head(self.first), self.head(self.second))
        )

    def test_two_first_verifications_of_one_attempt_state_two_attempts(self) -> None:
        g = f"`{self.guide}`"
        self.commit(
            {
                self.first: f"{g}, `none`",
                self.v1: f"{g}, `{self.first}`, `none`",
                self.second: f"{g}, `{self.v1}`",
                self.v2: f"{g}, `{self.second}`, `{self.v1}`",
                self.v3: f"{g}, `{self.first}`, `{self.v2}`",
                self.v4: f"{g}, `{self.second}`, `{self.v3}`",
            }
        )
        code = (
            f"preflight: verifications of {self.guide} name {self.second} "
            "with different previous heads"
        )
        with self.assertRaises(subject.RoundCloseError) as raised:
            self.head(self.second)
        self.assertEqual(code, self.refusal(raised.exception, code))

    def links(self, head: str) -> list[tuple[str, str, str, str, int]]:
        return subject._guide_links(
            self.root,
            guide_id=identity(self.guide),
            head=head,
            package=subject._resume_package_tuple(self.PACKAGE),
            roots=(),
            bound=1,
        )

    def test_a_guide_link_compares_the_named_attempts_guide_and_feedback(self) -> None:
        other = f"`{self.STEM.replace('p-impl', 'q-impl')}.md`"
        alias = f"`{self.ALIAS}.md`"
        self.commit(
            {
                self.v1: f"{other}, `{self.first}`, `none`",
                self.v2: f"{alias}, `{self.first}`, `none`",
                self.v3: f"`{self.guide}`, `{self.first}`, `none`",
            },
            extra=self.PACKAGE + f"**Previous verification-chain head:** `{self.v1}`\n",
        )
        guide_code = "resume: verification must name the exact current guide"
        feedback_code = "resume: previous verification head differs from Source tuple"
        # Another guide refuses; the guide's second spelling reaches the feedback.
        expected = {self.v1: guide_code, self.v2: feedback_code, self.v3: feedback_code}
        observed = {}
        for head, code in expected.items():
            with self.assertRaises(subject.RoundCloseError) as raised:
                self.links(head)
            observed[head] = self.refusal(raised.exception, code)
        self.assertEqual(expected, observed)

    def test_a_named_attempt_report_is_one_attempt_under_either_spelling(self) -> None:
        self.commit(
            {
                self.first: f"`{self.ALIAS}.md`, `none`",
                self.second: f"`{self.guide}`, `{self.v1}`",
            }
        )
        named = self.first.replace(self.STEM, self.ALIAS)
        path, _text = subject._attempt_report(
            self.root, named, guide_id=identity(self.guide), previous=None
        )
        self.assertEqual(self.first, path)
        code = "resume: implementation guide or feedback differs from verification"
        with self.assertRaises(subject.RoundCloseError) as raised:
            subject._attempt_report(
                self.root, self.second, guide_id=identity(self.guide), previous=None
            )
        self.assertEqual(code, self.refusal(raised.exception, code))

    def test_only_an_initial_attempt_continues(self) -> None:
        texts = {
            "fed": f"**Source:** `{self.guide}`, `{self.v1}`\n",
            "verification": f"**Source:** `{self.guide}`, `{self.first}`, `none`\n",
        }
        self.assertEqual(
            [False, False],
            [
                subject._continued_initial_attempt(self.root, old, "new", texts)
                for old in ("fed", "verification")
            ],
        )

    def test_an_attempts_feedback_is_the_sources_one_previous_head(self) -> None:
        # The record holds the folded identity, so the expected heads are
        # folded too; the new layout's physical spelling is one identity.
        cases = {
            f"**Source:** `{self.guide}`, `{self.v1}`\n": identity(self.v1),
            f"**Source:** `{self.guide}`, `{self.ALIAS}-verify-report-20260101-1200.md`\n": identity(
                self.v1
            ),
            f"**Source:** `{self.guide}`, `none`\n": "none",
            f"**Source:** `{self.guide}`, `{self.first}`, `none`\n": None,
            (
                f"**Source:** `{self.guide}`\n\n## Summary\n"
                f"- **Previous verification-chain head:** `{self.v2}`\n"
            ): identity(self.v2),
        }
        self.assertEqual(
            list(cases.values()),
            [cycle_fold._record("report.md", text).feedback for text in cases],
        )


class RetriedPreAdmissionBlockTests(unittest.TestCase):
    """A protected retry of a pre-admission-blocked attempt is that guide's one head.

    Measured in a consumer: `…-verify-report-20261128-1855.md` was blocked before
    admission and `…-2024.md` verified the same implementation report, both naming
    `none`. `resume` reads `2024` alone, because it never walks a blocked report,
    while observe, the chain-head preflight and progress counted two tips, so
    `observe` refused and the only exit was deleting the committed `1855`.
    """

    BLOCK = gate.REPORT.format("verify", "1050")
    FIXTURE = ROOT / "tests" / "fixtures" / "pre-admission" / "canonical-block.md"

    def canonical_report(self, text: str) -> str:
        for ref in (
            gate.GUIDE,
            gate.SOURCE,
            gate.GOAL,
            gate.IMPL1,
            gate.VERIFY1,
            gate.VERIFY3,
            "docs/impl-guides/guide.md",
            "docs/impl-guides/impl.md",
        ):
            text = text.replace(ref, identity(ref))
        return text

    def setUp(self) -> None:
        self.chain = gate.Chain(self, cards=3)
        self.chain.write({gate.IMPL1: self.canonical_report(self.chain.impl_text(1))})
        self.commits = {"impl": self.chain.commit()}

    def blocked(self, path: str = BLOCK, previous: str = "none") -> str:
        """The shipped canonical block, for this chain's attempt and cards."""
        cards = [identity(card) for card in self.chain.cards]
        guide = identity("docs/impl-guides/guide.md")
        lines = []
        for line in self.FIXTURE.read_text(encoding="utf-8").splitlines():
            if f"`{guide}#IMPL-02` |" in line:
                continue
            first = f"{guide}#IMPL-01"
            lines.extend(
                [line.replace(first, card) for card in cards]
                if first in line and line.startswith("|")
                else [line]
            )
        text = "\n".join(lines).replace("a" * 40, self.commits["impl"]) + "\n"
        text = text.replace(
            f"`{guide}`, `{identity('docs/impl-guides/impl.md')}`, `none`",
            f"`{identity(gate.GUIDE)}`, `{identity(gate.IMPL1)}`, "
            f"`{identity(previous)}`",
        ).replace(
            f"- Scope: `{guide}#IMPL-01`, `{guide}#IMPL-02`",
            "- Scope: " + ", ".join(f"`{card}`" for card in cards),
        )
        text = self.canonical_report(text)
        self.chain.write({path: text})
        return self.chain.commit()

    def verified(self, path: str = gate.VERIFY1, impl: str = gate.IMPL1) -> str:
        """A protected verification of ``impl`` naming `none`: IMPL-3 stays dirty."""
        rows = "".join(
            f"| {name} | PASS | {row.format(0, row[-1])} |\n"
            for name, row in gate.CHECKS.items()
        )
        rows += (
            "| holistic audit | PASS | See `## Holistic audit`; independent walk |\n"
        )
        verdicts = "".join(
            f"| `{identity(card)}` | {'partial' if card.endswith('-3') else 'verified'} | fixture |\n"
            for card in self.chain.cards
        )
        cards = [identity(card) for card in self.chain.cards]
        scope = ", ".join(f"`{card}`" for card in cards)
        text = gate.VERIFY_TEXT.format(
            **self.chain.fields(1, None, None),
            impl=impl,
            rows=rows,
            audit="Walk done.",
            verdicts=verdicts,
            finding="",
        )
        self.chain.write(
            {
                path: self.canonical_report(
                    text + gate.HANDOFF.format(gate.GUIDE, scope, "partial")
                )
            }
        )
        return self.chain.commit()

    def heads(self) -> tuple[str, str, str]:
        """The chain tip as observe, the next report's preflight and progress read it."""
        root, text = self.chain.root, (self.chain.root / gate.GUIDE).read_text()
        readings = []
        for read in (
            lambda: subject._observation_verification_head(root, gate.GUIDE, text),
            lambda: subject.expected_previous_head(
                root, guide=gate.GUIDE, report=gate.IMPL2
            ),
        ):
            try:
                readings.append(str(read()))
            except subject.RoundCloseError as error:
                readings.append(str(error))
        view = cycle_fold.guide_chain(cycle_fold.read(root), gate.GUIDE)
        tip = view.head_unavailable or view.head and view.head.path
        return readings[0], readings[1], str(tip)

    def resumed(self) -> tuple[list[str], list[str], int]:
        self.chain.observe(None, targets=[self.chain.ops[2]])
        self.chain.commit()
        _machine, state = self.chain.resume()
        return state["verified"], state["repair_selection"], state["spent_rounds"]

    def test_a_protected_retry_of_a_blocked_attempt_is_the_one_chain_head(
        self,
    ) -> None:
        self.blocked()
        self.verified()
        self.assertEqual((gate.VERIFY1,) * 3, self.heads())
        cards = [identity(card) for card in self.chain.cards]
        self.assertEqual((cards[:2], cards[2:], 1), self.resumed())

    def test_a_restored_block_reads_as_if_never_deleted(self) -> None:
        block = self.blocked()
        verify = self.verified()
        blob = (self.chain.root / self.BLOCK).read_bytes()
        (self.chain.root / self.BLOCK).unlink()
        self.chain.commit()
        (self.chain.root / self.BLOCK).write_bytes(blob)
        self.chain.commit()
        self.assertEqual((gate.VERIFY1,) * 3, self.heads())
        guard = ROOT / "references" / "finding_guard.py"
        exits = [
            subprocess.run(
                [
                    sys.executable,
                    str(guard),
                    "check",
                    "--root",
                    str(self.chain.root),
                    "--base",
                    base_commit,
                ],
                capture_output=True,
                check=False,
            ).returncode
            for base_commit in (block, verify, "HEAD")
        ]
        self.assertEqual([0, 0, 0], exits)
        cards = [identity(card) for card in self.chain.cards]
        self.assertEqual((cards[:2], cards[2:], 1), self.resumed())

    def test_a_lone_block_stays_the_head_its_repair_names(self) -> None:
        # start-impl's repair rule: a blocked head no verification retried yet.
        self.blocked()
        self.assertEqual((self.BLOCK,) * 3, self.heads())

    def test_two_verdict_bearing_heads_still_fork(self) -> None:
        later = gate.REPORT.format("verify", "1110")
        other = gate.REPORT.format("impl", "1005")
        fork = (
            f"observe/lineage: {gate.GUIDE} has no unique committed verification-chain head",
            f"preflight: {gate.GUIDE} has more than one verification-chain head: ",
        )
        cases = {
            "two real verifications": lambda: (self.verified(), self.verified(later)),
            "a block carrying a verdict": lambda: (
                self.blocked(),
                (self.chain.root / self.BLOCK).write_text(
                    (self.chain.root / self.BLOCK)
                    .read_text()
                    .replace(
                        "| not checked | Admission facts",
                        "| verified | Admission facts",
                        1,
                    )
                ),
                self.verified(),
            ),
            "a block retried from another head": lambda: (
                self.blocked(previous=gate.VERIFY3),
                self.verified(),
            ),
            "a block after the verification": lambda: (
                self.verified(),
                self.blocked(gate.REPORT.format("verify", "1150")),
            ),
            "a block of another attempt": lambda: (
                self.blocked(),
                self.chain.write(
                    {other: self.canonical_report(self.chain.impl_text(1))}
                ),
                self.chain.commit(),
                self.verified(impl=other),
            ),
        }
        for name, build in cases.items():
            with self.subTest(name):
                self.setUp()
                build()
                observe, preflight, progress = self.heads()
                self.assertEqual(
                    fork, (observe[: len(fork[0])], preflight[: len(fork[1])])
                )
                # Two chain ends, or a block rewritten or linked to no head.
                self.assertNotIn(progress, (gate.VERIFY1, later, self.BLOCK))


class LegacySupersessionTests(unittest.TestCase):
    def setUp(self) -> None:
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root

    def resume(self, paths: Mapping[str, str]) -> tuple[int, Any]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            code, out, err = drive(
                "resume",
                "--root",
                str(self.root),
                "--guide",
                paths["g1"],
                "--verification",
                paths["v6"],
                "--ledger",
                str(self.helper.ledger),
            )
        return code, json.loads(out) if out else err.strip()

    def spa_wording(self, predecessor: str) -> str:
        old_text = (self.root / predecessor).read_text(encoding="utf-8")
        old_commit = git(self.root, "rev-parse", "HEAD")
        old_digest = hashlib.sha256(old_text.encode("utf-8")).hexdigest()
        return (
            "\n## Superseded report\n\n"
            f"Supersede ONLY the actual committed P1 report: {identity(predecessor)}, "
            f"commit {old_commit}, SHA-256 {old_digest}. The previous P2 signer "
            "output was never published and is not named as superseded.\n"
        )

    def add_unrelated_spa_report(self) -> str:
        report = (
            "docs/impl-guides/other-impl-guide-20261001-0800-impl-report-"
            "20261001-0930.md"
        )
        predecessor = (
            "docs/impl-guides/other-impl-guide-20261001-0800-impl-report-"
            "20261001-0900.md"
        )
        text = (
            "# Implementation\n\n## Summary\n- x\n\n## Superseded report\n\n"
            f"This report replaces `{identity(predecessor)}`, which named the wrong head.\n"
        )
        target = self.root / report
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self.helper.commit()
        return report

    def test_committed_spa_wording_is_one_progress_and_resume_successor(self) -> None:
        paths = build_replan_history(self.helper)
        before_progress = subject.render_progress(self.root, paths["g1"])
        before_resume = self.resume(paths)
        self.assertEqual(0, before_resume[0], before_resume[1])

        old = paths["i6"]
        successor = old.replace("-1500.md", "-1510.md")
        old_text = (self.root / old).read_text(encoding="utf-8")
        successor_text = old_text + self.spa_wording(old)
        (self.root / successor).write_text(successor_text, encoding="utf-8")
        verify_path = self.root / paths["v6"]
        verify_text = verify_path.read_text(encoding="utf-8")
        source = f"**Source:** `{identity(paths['g1'])}`, `{identity(old)}`, `none`"
        self.assertEqual(1, verify_text.count(source))
        verify_path.write_text(
            verify_text.replace(
                source,
                f"**Source:** `{identity(paths['g1'])}`, `{identity(successor)}`, `none`",
            ),
            encoding="utf-8",
        )
        self.helper.commit(first=True)

        self.assertEqual(
            {old: successor},
            subject._attempt_successors(
                [old, successor],
                {old: old_text, successor: successor_text},
                root=self.root,
            ),
        )
        errors = report_preflight.draft_errors(
            successor_text,
            artifact_path=successor,
            role="implementation",
            root=self.root,
        )
        self.assertFalse(any("Superseded report" in error for error in errors))
        after_progress = subject.render_progress(self.root, paths["g1"])
        after_resume = self.resume(paths)
        self.assertEqual(0, after_resume[0], after_resume[1])
        self.assertEqual(before_resume[1], after_resume[1])
        for key in ("spent_rounds", "completed_current_rounds", "attempted"):
            self.assertEqual(before_progress[key], after_progress[key], key)

    def test_progress_only_uses_head_text_for_legacy_successors(self) -> None:
        paths = build_replan_history(self.helper)
        old = paths["i6"]
        successor = old.replace("-1500.md", "-1510.md")
        old_text = (self.root / old).read_text(encoding="utf-8")
        successor_text = old_text + self.spa_wording(old)
        target = self.root / successor
        target.write_text(successor_text, encoding="utf-8")
        git(self.root, "add", "--", successor)

        # A staged report is not history: it changes no figure.
        self.assertEqual(
            6, subject.render_progress(self.root, paths["g1"])["spent_rounds"]
        )

        self.helper.commit()
        progress = subject.render_progress(self.root, paths["g1"])
        self.assertEqual(
            {old: successor},
            subject._attempt_successors(
                [old, successor],
                {old: old_text, successor: successor_text},
                root=self.root,
            ),
        )
        self.assertEqual(2, progress["attempted"])
        self.assertEqual(6, progress["spent_rounds"])

    def test_two_legacy_report_paths_refuse_own_reads_but_scans_ignore_them(
        self,
    ) -> None:
        paths = build_replan_history(self.helper)
        old, other = paths["i6"], paths["i5"]
        successor = old.replace("-1500.md", "-1510.md")
        old_text = (self.root / old).read_text(encoding="utf-8")
        text = old_text + self.spa_wording(old).replace(
            f"report: {identity(old)},",
            f"report: {identity(old)} and {identity(other)},",
        )
        (self.root / successor).write_text(text, encoding="utf-8")
        self.helper.commit()

        with self.assertRaisesRegex(subject.RoundCloseError, "Superseded report"):
            subject._attempt_successors(
                [old, successor], {old: old_text, successor: text}, root=self.root
            )
        with self.assertRaisesRegex(subject.RoundCloseError, "Superseded report"):
            subject.attempt_lineage(self.root, text, successor)
        self.assertEqual([], subject._declared_successors(self.root, old))
        self.assertIsNone(subject.committed_successor(self.root, old))

    def test_uncommitted_spa_wording_is_not_accepted_as_a_legacy_successor(
        self,
    ) -> None:
        paths = build_replan_history(self.helper)
        old = paths["i6"]
        successor = old.replace("-1500.md", "-1510.md")
        text = (self.root / old).read_text(encoding="utf-8") + self.spa_wording(old)
        target = self.root / successor
        target.write_text(text, encoding="utf-8")
        git(self.root, "add", "--", successor)

        with self.assertRaisesRegex(subject.RoundCloseError, "Superseded report"):
            subject.superseded_report(text, strict=True)
        self.assertEqual([], subject._declared_successors(self.root, old))

    def test_correct_head_ignores_an_unrelated_spa_worded_report(self) -> None:
        paths = build_replan_history(self.helper, first_pass_head="v5")
        self.add_unrelated_spa_report()
        output = paths["i6"].replace("-1500.md", "-1510.md")

        result = subject.correct_head(
            root=self.root, report=paths["i6"], output=self.root / output
        )
        self.assertEqual(output, result["report"])

    def test_correct_supplement_ignores_an_unrelated_spa_worded_report(self) -> None:
        guide = "docs/impl-guides/m-impl-guide-20261008-2225.md"
        verification = (
            "docs/impl-guides/m-impl-guide-20261008-2225-verify-report-20261017-1348.md"
        )
        report = (
            "docs/impl-guides/m-impl-guide-20261008-2225-impl-report-20261017-1544.md"
        )
        supplement = (
            "docs/impl-guides/m-impl-guide-20261008-2225-measurement-repair-"
            "20261017-1435.md"
        )
        report_text = (
            f"# Implementation\n\n**Source:** `{guide}`, `{verification}`\n"
            "**Delivery round:** 4 of 10\n\n## Summary\n\n"
            f"- **Source guide:** `{guide}`\n"
            f"- **Previous verification-chain head:** `{verification}`\n"
            f"- **Attempted card subset:** `{guide}#IMPL-1`\n"
            f"- **Result commit:** `{'a' * 40}`\n\n"
            f"Ordinary same-guide measurement repair is recorded through supplement `{supplement}`.\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide}#IMPL-1` | implemented | e |\n\n"
            f"## Handoff\n- Source: `{guide}`\n- Scope: `{guide}#IMPL-1`\n"
            "- State: implemented\n- Evidence: e\n- Next: none\n"
        )
        for path, text in (
            (guide, "# Guide\n"),
            (verification, "# Verification\n"),
            (supplement, "# Measurement repair supplement\n"),
            (report, report_text),
        ):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        self.add_unrelated_spa_report()

        output = report.replace("1544.md", "1600.md")
        result = subject.correct_supplement(
            root=self.root,
            report=report,
            supplement=supplement,
            output=self.root / output,
        )
        self.assertEqual(output, result["report"])


class BelowFloorTargetSubsetTests(unittest.TestCase):
    """v117 CR-01: a new observation never promotes an IV held below the floor.

    Measured on a consumer cycle: O(2) named three `low` IVs under a `medium`
    floor by mistake, the next verifier (handed no ledger) carried none of them,
    and no later observation or resume could be written.
    """

    def test_observe_refuses_a_target_subset_naming_a_below_floor_iv(self) -> None:
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        root, guide, source = helper.root, helper.guide, helper.fixture.SOURCE
        source_ref = identity(source)
        report = root / helper.verification
        report.write_text(
            report.read_text().replace(
                "| ID | Card | Severity | Problem |\n|---|---|---|---|\n"
                "| IV-01 | IMPL-2 | medium | rejected measurement |",
                "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|---|\n"
                "| IV-01 | Weak test | 💡 low | IMPL-1 | `src/path.py` | constant only | compare a value |",
            )
        )
        opened = [f"{source_ref}#OP-01", f"{source_ref}#OP-02"]
        first = [
            line
            for line in helper.ledger.read_text().splitlines()
            if line.startswith("| 0 | 3 |")
        ][0]
        ledger = root / "below-floor-ledger.md"
        ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n"
            + base.LEDGER.replace(
                "\n## A prose section", f"\n{first}\n\n## A prose section"
            )
        )
        previous = (
            root
            / subject.EVIDENCE_ROOT
            / "round-3"
            / "below-floor-ledger-open-refs-0.json"
        )
        previous.parent.mkdir(parents=True)
        previous.write_text(
            canonical_json(
                {
                    "schema": "round-close-open-refs-v1",
                    "iteration": 0,
                    "delivery_round": 3,
                    "digest": subject.open_set_digest(opened),
                    "cardinality": 2,
                    "refs": sorted(opened),
                }
            )
        )
        helper.commit()
        iv = identity(f"{helper.verification}#IV-01")
        argv = [
            "observe",
            "--root",
            str(root),
            "--ledger",
            str(ledger),
            "--guide",
            guide,
            "--iter",
            "1",
            "--delivery-round",
            "4",
            "--phase",
            "verify",
            "--round-cost",
            "1",
            "--progress",
            "fixture",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(previous),
            "--target-subset",
            f"{source_ref}#OP-02",
        ]
        before = ledger.read_bytes()
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            refused = drive(*argv, "--target-subset", iv)
            self.assertEqual(
                (
                    1,
                    [
                        "round close blocked: observe: a target subset cannot name an IV "
                        f"held below the package severity floor (medium): {iv}; the "
                        "replay admits this --target-subset list"
                        + tail(
                            subject.NEXT_OBSERVE.replace("<n>", "1")
                            + f" --target-subset {identity(f'{source_ref}#OP-02')}"
                        )
                    ],
                    before,
                ),
                (refused[0], refused[2].strip().splitlines()[-1:], ledger.read_bytes()),
            )
            self.assertEqual(0, drive(*argv)[0])


class AttemptRoundsTests(unittest.TestCase):
    """pragmatic v155 CR-01: `resume` numbers chain links by attempt order alone."""

    def test_a_new_implementation_opens_the_next_round_and_a_reuse_keeps_it(
        self,
    ) -> None:
        links = [
            f"docs/impl-guides/g-impl-report-20260101-{stamp}.md"
            for stamp in ("0100", "0200", "0200", "0300")
        ]
        self.assertEqual([1, 2, 2, 3], subject.attempt_rounds(links, first=1))
        self.assertEqual([4, 5, 5, 6], subject.attempt_rounds(links, first=4))
        self.assertEqual([], subject.attempt_rounds([], first=1))
        # Both layouts name one attempt: the alias is the same implementation.
        self.assertEqual(
            [1, 1],
            subject.attempt_rounds(
                [
                    identity("docs/impl-guides/g-impl-report-20260101-0100.md"),
                    "docs/plumbrule/impl-guides/g-impl-report-20260101-0100.md",
                ],
                first=1,
            ),
        )


class RemeasurementResumeTests(unittest.TestCase):
    """A verification that re-measures the implementation report its head verified.

    CLAUDE.md "Lifecycle" names this the closure path for a card a later round
    repaired: `impl-verify` on the original guide a second time, reusing the
    implementation report its predecessor consumed. Measured on the 16.12.29
    unattended-start cycle: its committed `…-verify-report-20261127-1033.md`
    (previous head `…-2335`, the same implementation report) stopped `resume`
    at "implementation guide or feedback differs from verification".
    """

    def setUp(self) -> None:
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root, self.guide = helper, helper.root, helper.guide
        self.guide_ref = identity(helper.guide)
        source = helper.fixture.SOURCE
        source_ref = identity(source)
        self.op1, self.op2 = f"{source_ref}#OP-01", f"{source_ref}#OP-02"
        self.iv1 = identity(f"{helper.verification}#IV-01")
        head = self.root / helper.verification
        head.write_text(
            head.read_text().replace(
                "| ID | Card | Severity | Problem |\n|---|---|---|---|\n"
                "| IV-01 | IMPL-2 | medium | rejected measurement |",
                "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|---|\n"
                "| IV-01 | Blocker | ⚠️ med. | IMPL-2 | `src/path.py` | external blocker | re-measure |",
            )
        )
        for number, delivery, refs in (
            (0, 3, [self.op1, self.op2]),
            (1, 4, [self.op2, self.iv1]),
        ):
            self.snapshot(number, delivery, refs)
        helper.commit()

    def snapshot(self, number: int, delivery: int, refs: list[str]) -> Path:
        path = (
            self.root
            / subject.EVIDENCE_ROOT
            / f"round-{delivery}"
            / f"{self.helper.ledger.stem}-open-refs-{number}.json"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            canonical_json(
                {
                    "schema": "round-close-open-refs-v1",
                    "iteration": number,
                    "delivery_round": delivery,
                    "digest": subject.open_set_digest(refs),
                    "cardinality": len(refs),
                    "refs": sorted(refs),
                }
            )
        )
        return path

    def remeasure(
        self, *, implementation: str, previous: str, stamp: str, delivery: int = 4
    ) -> str:
        """Write and commit one verification of ``implementation`` after ``previous``."""
        helper, guide = self.helper, self.guide_ref
        implementation_ref = identity(implementation)
        previous_ref = identity(previous)
        report = f"docs/impl-guides/first-guide-verify-report-20260101-{stamp}.md"
        text = (self.root / helper.verification).read_text()
        head, _, _ = text.partition("## Card verification")
        package = head.split("**Previous verification-chain head:**")[0]
        package = package.replace(
            f"**Source:** `{guide}`, `{identity(helper.impl)}`, `none`",
            f"**Source:** `{guide}`, `{implementation_ref}`, `{previous_ref}`",
        ).replace(
            "**Delivery round:** 4 of 50", f"**Delivery round:** {delivery} of 50"
        )
        (self.root / report).write_text(
            package
            + f"- **Previous verification-chain head:** `{previous_ref}`\n"
            + head.split("**Previous verification-chain head:** `none`\n", 1)[1]
            + f"""## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{guide}#IMPL-1` | verified | re-measured unchanged |
| `{guide}#IMPL-2` | verified | re-measured after the external blocker cleared |

## Carried target IVs
| Finding | Card |
|---|---|
| `{self.iv1}` | `{guide}#IMPL-2` |

## Handoff
- Source: `{guide}`
- Scope: `{guide}#IMPL-1`, `{guide}#IMPL-2`, `{self.iv1}`
- State: `verified`
- Evidence: `fixture`
- Next: `none`
"""
        )
        helper.commit()
        return report

    def observe(self) -> tuple[int, str, str]:
        """Write O(2) after the re-measurement: OP-02 left, IV-01 still carried."""
        previous = self.snapshot(1, 4, [self.op2, self.iv1])
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return drive(
                "observe", "--root", str(self.root), "--ledger", str(self.helper.ledger),
                "--guide", self.guide, "--iter", "2", "--delivery-round", "4",
                "--phase", "verify", "--round-cost", "1", "--progress", "fixture",
                "--gate", "none", "--terminator", "none", "--previous", str(previous),
                "--target-subset", self.iv1,
            )  # fmt: skip

    def resume(self, verification: str) -> dict[str, Any]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return subject.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=verification,
                ledger=self.helper.ledger,
            )[1]

    def test_resume_replays_a_remeasurement_without_spending_a_delivery_round(
        self,
    ) -> None:
        helper = self.helper
        report = self.remeasure(
            implementation=helper.impl, previous=helper.verification, stamp="1200"
        )
        with self.assertRaisesRegex(subject.RoundCloseError, "write O\\(2\\)"):
            self.resume(report)
        observed = self.observe()
        self.assertEqual(0, observed[0], observed[2])
        helper.commit()
        result = self.resume(report)
        self.assertEqual(
            (
                "verify dirty",
                report,
                [4, 4],
                4,
                [f"{self.guide_ref}#IMPL-1", f"{self.guide_ref}#IMPL-2"],
                [self.iv1],
                2,
            ),
            (
                result["phase"],
                result["verification_head"],
                result["guide_chain"][0]["rounds"],
                result["spent_rounds"],
                sorted(result["verified"]),
                result["open_target_ivs"],
                result["ledger_iteration"],
            ),
        )

    def test_a_remeasurement_keeps_its_implementations_delivery_round(self) -> None:
        """pragmatic v155 CR-01: the round is the attempt's position, never the label.

        The re-measurement's own `Delivery round` says 5; it reuses round 4's
        implementation report, so `resume` places it in round 4 and spends nothing.
        """
        helper = self.helper
        report = self.remeasure(
            implementation=helper.impl,
            previous=helper.verification,
            stamp="1200",
            delivery=5,
        )
        code, _, err = self.observe()
        self.assertEqual(0, code, err)
        helper.commit()
        result = self.resume(report)
        self.assertEqual(
            (report, [4, 4], 4),
            (
                result["verification_head"],
                result["guide_chain"][0]["rounds"],
                result["spent_rounds"],
            ),
        )

    def test_reusing_an_implementation_the_chain_moved_past_still_refuses(
        self,
    ) -> None:
        helper = self.helper
        later = "docs/impl-guides/first-guide-impl-report-20260101-1130.md"
        implemented = (self.root / helper.impl).read_text()
        (self.root / later).write_text(
            implemented.split("\n## Superseded report", 1)[0]
            .replace(
                f"**Source:** `{self.guide}`, `none`",
                f"**Source:** `{self.guide_ref}`, `{identity(helper.verification)}`",
            )
            .replace("**Delivery round:** 4 of 50", "**Delivery round:** 5 of 50")
            + implemented.split("## Handoff", 1)[0][:0]
            + "\n## Handoff\n- Source: `" + self.guide_ref + "`\n- Scope: `"
            + self.guide_ref + "#IMPL-2`\n- State: `implemented`\n"
            "- Evidence: `fixture`\n- Next: `none`\n"
        )  # fmt: skip
        helper.commit()
        moved = self.remeasure(
            implementation=later, previous=helper.verification, stamp="1200", delivery=5
        )
        stale = self.remeasure(
            implementation=helper.impl, previous=moved, stamp="1300", delivery=4
        )
        with self.assertRaises(subject.RoundCloseError) as raised:
            self.resume(stale)
        self.assertEqual(
            f"resume: implementation guide or feedback differs from verification{tail()}",
            str(raised.exception),
        )


class _ResolvedRepairChain:
    """OP-01 fixture: a dirty round 4 binds IV-01 to IMPL-2; round 5 repairs IMPL-2.

    Built on `RemeasurementResumeTests`' setUp, reached through an instance so no
    TestCase is collected twice. ``verify`` writes and commits the repair
    verification with an optional `## Resolved prior IVs` body.
    """

    REPAIR_IMPL = "docs/impl-guides/first-guide-impl-report-20260101-1130.md"
    REPAIR_VERIFY = "docs/impl-guides/first-guide-verify-report-20260101-1200.md"

    def __init__(self, test: unittest.TestCase) -> None:
        chain = RemeasurementResumeTests()
        chain.setUp()
        test.addCleanup(chain.doCleanups)
        self.chain, self.helper, self.root = chain, chain.helper, chain.root
        self.guide, self.iv1 = chain.guide_ref, chain.iv1
        self.head = identity(self.helper.verification)

    def implement(self) -> None:
        guide, head = self.guide, self.head
        package = "".join(
            f"{line}\n"
            for line in (self.root / self.helper.impl).read_text().splitlines()
            if line.startswith("**")
            and not line.startswith(("**Source:", "**Delivery round:"))
        )
        (self.root / self.REPAIR_IMPL).write_text(
            "# Implementation report\n**Delivery round:** 5 of 50\n"
            f"**Source:** `{guide}`, `{head}`\n{package}\n## Card results\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide}#IMPL-2` | implemented | repaired |\n\n## Handoff\n"
            f"- Source: `{guide}`\n- Scope: `{guide}#IMPL-2`\n"
            "- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )

    def verify(self, resolved: str = "", *, outcome: str = "verified") -> None:
        guide, head = self.guide, self.head
        text = (self.root / self.helper.verification).read_text()
        package, _, _ = text.partition("## Card verification")
        package = (
            package.replace(
                f"**Source:** `{guide}`, `{identity(self.helper.impl)}`, `none`",
                f"**Source:** `{guide}`, `{identity(self.REPAIR_IMPL)}`, `{head}`",
            )
            .replace(
                "**Previous verification-chain head:** `none`",
                f"- **Previous verification-chain head:** `{head}`",
            )
            .replace("**Delivery round:** 4 of 50", "**Delivery round:** 5 of 50")
        )
        (self.root / self.REPAIR_VERIFY).write_text(
            package
            + "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + f"| `{guide}#IMPL-1` | not checked | outside the repair selection |\n"
            + f"| `{guide}#IMPL-2` | {outcome} | repaired |\n"
            + resolved
            + f"\n## Handoff\n- Source: `{guide}`\n"
            + f"- Scope: `{guide}#IMPL-1`, `{guide}#IMPL-2`\n- State: `verified`\n"
            + "- Evidence: `fixture`\n- Next: `none`\n"
        )
        self.helper.commit()

    def table(self, *rows: str) -> str:
        return (
            "\n## Resolved prior IVs\n| Finding | Cards | Evidence |\n|---|---|---|\n"
            + "".join(f"{row}\n" for row in rows)
        )

    def row(self, ref: str | None = None, card: str = "IMPL-2") -> str:
        return f"| `{ref or self.iv1}` | `{self.guide}#{card}` | freshly verified |"

    def observe(self, *, open_refs: list[str]) -> tuple[int, str, str]:
        previous = self.chain.snapshot(1, 4, [self.chain.op2, self.iv1])
        subset = ["--target-subset", *open_refs] if open_refs else []
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return drive(
                "observe", "--root", str(self.root), "--ledger", str(self.helper.ledger),
                "--guide", self.helper.guide, "--iter", "2", "--delivery-round", "5",
                "--phase", "verify", "--round-cost", "1", "--progress", "fixture",
                "--gate", "none", "--terminator", "none", "--previous", str(previous),
                *subset,
            )  # fmt: skip


@gate_scope(WHOLE_TREE_SCOPE)
class ResolvedPriorIVGuardTests(unittest.TestCase):
    """OP-01 — `finding_guard` closes an IV only through a valid resolution row."""

    def setUp(self) -> None:
        self.fixture = _ResolvedRepairChain(self)
        self.fixture.implement()

    def read(self) -> tuple[list[str], list[str], dict[str, str]]:
        guard = report_preflight._guard()
        analysis = guard.analyze(self.fixture.root)
        return (
            analysis.errors,
            [ref for _state, ref, _why in guard.open_findings(analysis)],
            {ref: by for _date, ref, by in guard.closed_findings(analysis)},
        )

    def test_a_valid_row_closes_the_iv_in_open_and_lists_it_in_closed(
        self,
    ) -> None:
        fixture = self.fixture
        fixture.verify(fixture.table(fixture.row()))

        errors, open_refs, closed = self.read()

        self.assertEqual([], errors)
        self.assertNotIn(fixture.iv1, open_refs)
        self.assertEqual(fixture.REPAIR_VERIFY, closed.get(fixture.iv1))

    def test_each_invalid_row_is_an_error_and_closes_nothing(self) -> None:
        fixture = self.fixture
        refused = f"resolved prior IV {fixture.iv1} refused"
        unknown = f"{fixture.head}#IV-09"
        carried = (
            "\n## Carried target IVs\n| Finding | Card |\n|---|---|\n"
            f"| `{fixture.iv1}` | `{fixture.guide}#IMPL-2` |\n"
        )
        cases = {
            "other cards": (fixture.table(fixture.row(card="IMPL-1")), {}, refused),
            "bound card partial": (
                fixture.table(fixture.row()),
                {"outcome": "partial"},
                refused,
            ),
            "also carried": (carried + fixture.table(fixture.row()), {}, refused),
            "not open on the head": (
                fixture.table(fixture.row(unknown)),
                {},
                f"resolved prior IV {unknown} refused",
            ),
            "no evidence": (
                fixture.table(f"| `{fixture.iv1}` | `{fixture.guide}#IMPL-2` | |"),
                {},
                "Resolved prior IVs requires unique exact",
            ),
        }
        for name, (resolved, options, message) in cases.items():
            with self.subTest(name):
                fixture.verify(resolved, **options)

                errors, open_refs, closed = self.read()

                self.assertTrue(any(message in error for error in errors), errors)
                self.assertNotIn(fixture.iv1, closed)

    def test_a_holistic_iv_is_never_resolved(self) -> None:
        fixture = self.fixture
        head = fixture.root / fixture.helper.verification
        head.write_text(
            head.read_text().replace(
                "| IV-01 | Blocker | ⚠️ med. | IMPL-2 |",
                "| IV-01 | Blocker | ⚠️ med. | holistic |",
            )
        )
        fixture.verify(fixture.table(fixture.row()))

        errors, _open_refs, closed = self.read()

        self.assertTrue(
            any(f"resolved prior IV {fixture.iv1} refused" in e for e in errors),
            errors,
        )
        self.assertNotIn(fixture.iv1, closed)


@gate_scope(WHOLE_TREE_SCOPE)
class ResolvedPriorIVResumeTests(unittest.TestCase):
    """OP-01 — `resume` replays a resolving repair round to `verify clean`."""

    def setUp(self) -> None:
        self.fixture = _ResolvedRepairChain(self)
        self.fixture.implement()

    def test_a_resolving_repair_verification_resumes_to_verify_clean(self) -> None:
        fixture = self.fixture
        fixture.verify(fixture.table(fixture.row()))

        code, _out, err = fixture.observe(open_refs=[])
        self.assertEqual(0, code, err)
        fixture.helper.commit()
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            result = subject.resume_machine(
                root=fixture.root,
                guide=fixture.helper.guide,
                verification=fixture.REPAIR_VERIFY,
                ledger=fixture.helper.ledger,
            )[1]

        self.assertEqual(
            ("verify clean", fixture.REPAIR_VERIFY, []),
            (
                result["phase"],
                result["verification_head"],
                result["open_target_ivs"],
            ),
        )

    def test_omitting_the_iv_without_the_table_still_refuses(self) -> None:
        fixture = self.fixture
        fixture.verify()

        code, _out, err = fixture.observe(open_refs=[fixture.iv1])

        self.assertEqual(1, code)
        self.assertIn("must carry every target IV open on entry", err)
        with (
            patch.object(subject, "validate_record_bytes", return_value=[]),
            self.assertRaises(subject.RoundCloseError),
        ):
            subject.resume_machine(
                root=fixture.root,
                guide=fixture.helper.guide,
                verification=fixture.REPAIR_VERIFY,
                ledger=fixture.helper.ledger,
            )


class ReplanSourceDecisionAfterStallTests(unittest.TestCase):
    """A decision closing a target-IV replan's Source IV after the replay's stall.

    szallas-cr-v5-cycle on 16.12.36 (pragmatic v126 CR-01): O(7) of a direct-only
    target-IV replan stalled holding the replan's Source IV-03, and a new
    operator-decisions report first written after O(7) rejected it. Accepting the
    replan had moved IV-03 out of `open_target_ivs` into the guide's target refs,
    so the post-stop reading held it as no target ref and refused.
    """

    FRESH = "docs/audits/operator-decisions-20260101-1800.md"
    FRESH_REF = identity("docs/audits/operator-decisions-20260101-1800.md")
    # The fixture's own landed decision, first written before the stop.
    EARLY = "docs/audits/operator-decisions-20260101-1330.md"
    EARLY_REF = identity("docs/audits/operator-decisions-20260101-1330.md")

    def setUp(self) -> None:
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root
        self.paths = build_replan_history(
            helper, bound=8, replan_guide=RoundCloseReplanResumeTests.TARGET_IV_REPLAN
        )
        self.iv = f"{identity(self.paths['v4'])}#IV-01"

    def stall(self) -> str:
        """O(6) and O(7) of round 6 leave nothing; each keeps its committed snapshot."""
        ledger = self.helper.ledger
        rows = "".join(
            "\n"
            + _ledger_row(
                number,
                6,
                "verify-complete",
                {self.iv},
                set(),
                set(),
                identity(self.paths["g1"]),
            )
            for number in (6, 7)
        )
        ledger.write_text(
            ledger.read_text().replace(
                "\n\n## A prose section", rows + "\n\n## A prose section"
            )
        )
        for number in (6, 7):
            retained = (
                self.root
                / subject.EVIDENCE_ROOT
                / "round-6"
                / f"{ledger.stem}-open-refs-{number}.json"
            )
            retained.parent.mkdir(parents=True, exist_ok=True)
            retained.write_text(
                subject.canonical_json(
                    {
                        "schema": "round-close-open-refs-v1",
                        "iteration": number,
                        "delivery_round": 6,
                        "digest": subject.open_set_digest([self.iv]),
                        "cardinality": 1,
                        "refs": [self.iv],
                    }
                )
            )
        self.helper.commit()
        return git(self.root, "rev-parse", "HEAD")

    def decide(self) -> None:
        (self.root / self.FRESH).write_text(
            decision_report(
                self.iv, git(self.root, "rev-parse", "HEAD"), word="rejected"
            )
        )
        self.helper.commit()

    def append_to_early(self) -> None:
        """Append a rejection row for the IV to the report first written before the stop."""
        path = self.root / self.EARLY
        path.write_text(
            path.read_text()
            .replace(
                "\n\n## Handoff",
                f"\n| `{self.iv}` | rejected | operator, fixture session | abandoned "
                "after the stall | the reading turns again | | | |\n\n## Handoff",
                1,
            )
            .replace("- Scope: `", f"- Scope: `{self.iv}`, `", 1)
        )
        self.helper.commit()

    def resume(self) -> tuple[int, str, str]:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            return drive(
                "resume",
                "--root",
                str(self.root),
                "--guide",
                self.paths["g1"],
                "--verification",
                self.paths["v6"],
                "--ledger",
                str(self.helper.ledger),
            )

    def stopped(self) -> tuple[Any, ...]:
        code, out, err = self.resume()
        self.assertEqual((0, ""), (code, err))
        result = json.loads(out)
        return (
            result["phase"],
            result["stop_reason"],
            result["next_attempt"],
            result["open_target_ivs"],
            result["closed_after_stop"],
        )

    def not_after(self, stop: str, report: str) -> str:
        return (
            "round close blocked: resume: the open set after the terminal stall stop "
            f"omits held target ref {self.iv}, but its decision ({identity(report)}) was not "
            f"first written after {stop}, the commit that first wrote O(7), which "
            f"still holds it{tail()}\n"
        )

    def launch_refusal(self) -> str:
        refusal = base.machine_refusal(
            root=self.root,
            guide=self.paths["g1"],
            verification=self.paths["v6"],
            ledger=self.helper.ledger,
        )
        return f"{refusal}\n"

    def test_a_decision_after_the_stall_closes_the_replans_source_iv(self) -> None:
        self.stall()
        self.assertEqual(("blocked", "stall", None, [], {}), self.stopped())
        self.decide()
        self.assertEqual(
            ("blocked", "stall", None, [], {self.iv: self.FRESH_REF}), self.stopped()
        )

    def test_a_decision_written_before_the_stall_refuses(self) -> None:
        self.decide()
        stop = self.stall()
        # The state needs no order between a stop and a decision; a launch does.
        self.assertEqual(
            ("blocked", "stall", None, [], {self.iv: self.FRESH_REF}), self.stopped()
        )
        self.assertEqual(self.not_after(stop, self.FRESH_REF), self.launch_refusal())

    def test_a_row_appended_to_a_report_written_before_the_stall_refuses(
        self,
    ) -> None:
        stop = self.stall()
        self.append_to_early()
        # R11: the decisions of a committed report changed.
        code, out, _ = self.resume()
        (entry,) = json.loads(out)["contradictions"]
        self.assertEqual((1, True), (code, entry.startswith(self.EARLY)))
        self.assertEqual(self.not_after(stop, self.EARLY_REF), self.launch_refusal())

    def test_a_new_decision_beside_an_edit_of_an_earlier_report_refuses(
        self,
    ) -> None:
        stop = self.stall()
        self.decide()
        self.append_to_early()
        # R11: the decisions of a committed report changed.
        code, out, _ = self.resume()
        (entry,) = json.loads(out)["contradictions"]
        self.assertEqual((1, True), (code, entry.startswith(self.EARLY)))
        self.assertEqual(self.not_after(stop, self.EARLY_REF), self.launch_refusal())


class TargetIVReplanRouteTests(unittest.TestCase):
    """v102 and v153 (`OP-03`): a refused target-IV replan names its lawful step."""

    GUIDE = "docs/impl-guides/g-impl-guide-20260101-1200.md"
    HEAD = "docs/impl-guides/g-impl-guide-20260101-1200-verify-report-20260101-1300.md"

    def setUp(self) -> None:
        self.contract = subject._phase_contract()
        self.root = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.root)
        (self.root / "docs/impl-guides").mkdir(parents=True)
        for path in (self.GUIDE, self.HEAD):
            (self.root / path).write_text("fixture\n", encoding="utf-8")

    def route(self, *dirty: str) -> str:
        machine = SimpleNamespace(
            phase=self.contract.Phase.VERIFY_DIRTY,
            _target_iv_replan_due=lambda: not dirty,
            required_implementation_cards=lambda: frozenset(
                f"{self.GUIDE}#{card}" for card in dirty
            ),
            pointers=SimpleNamespace(
                severity_floor=self.contract.SeverityFloor.LOW,
                verification_chain_head=self.HEAD,
                current_guide=self.GUIDE,
            ),
        )
        return subject._target_iv_replan_route(
            self.contract, self.root, machine, self.HEAD
        )

    def test_dirty_cards_name_the_same_guide_repair_first(self) -> None:
        self.assertEqual(
            f"/start-impl {self.GUIDE} IMPL-1,IMPL-2 {self.HEAD}",
            self.route("IMPL-2", "IMPL-1"),
        )

    def test_a_clean_guide_names_the_replan_at_the_package_floor(self) -> None:
        self.assertEqual(f"/impl-guide {self.HEAD} low --goal", self.route())


class BudgetAmendmentPreflightTests(unittest.TestCase):
    """One committed approval is read by observe, resume and repair-preflight."""

    def test_observe_resume_and_repair_preflight_read_one_approval(self) -> None:
        chain = gate.Chain(self, cards=2, bound=1)
        chain.round(1, failed=(), outcomes={chain.cards[0]: "verified"})
        approval = "docs/audits/operator-decisions-20260101-1200-budget.md"
        chain.write(
            {
                approval: "**Status:** approved\n"
                f"**Goal doc:** `{gate.GOAL}`\n**First guide:** `{gate.GUIDE}`\n"
                "**Cycle plan:** `none — standalone goal`\n**New round bound:** 2\n"
            }
        )
        chain.commit()
        flag = ("--budget-amendment", approval)
        paths = ("--root", chain.root, "--ledger", chain.ledger)
        code, _, err = gate.cli(
            subject,
            f"observe --iter 1 --delivery-round 1 --phase verify --guide {gate.GUIDE} "
            "--round-cost 1 --progress dirty --gate none --terminator none",
            *paths,
            *("--previous", chain.snapshot0, "--target-subset", chain.ops[1]),
            *flag,
        )
        self.assertEqual((0, ""), (code, err))
        chain.commit()
        common = (*paths, "--guide", gate.GUIDE, "--verification", gate.VERIFY1)
        code, out, err = gate.cli(subject, "resume", *common, *flag)
        self.assertEqual((0, ""), (code, err))
        resumed = json.loads(out)
        self.assertEqual((2, 2), (resumed["round_bound"], resumed["next_attempt"]))
        for tool in (round_evidence, subject):
            with self.subTest(tool=tool.__name__):
                call = ("repair-preflight", *common, "--cards", "IMPL-2")
                code, out, err = gate.cli(tool, *call, *flag)
                self.assertEqual((0, ""), (code, err))
                priced = json.loads(out)
                self.assertEqual(
                    (True, 2, [approval]),
                    (
                        priced["launch_admitted"],
                        priced["state"]["round_bound"],
                        priced["inputs"]["budget_amendments"],
                    ),
                )
                code, out, err = gate.cli(tool, *call)
                self.assertEqual((1, ""), (code, err))
                self.assertEqual("BOUND", json.loads(out)["reason"])


if __name__ == "__main__":
    unittest.main()
