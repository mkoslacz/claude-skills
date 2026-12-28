"""Replan admission cells: every admission point refuses what the phase oracle refuses.

`docs/audits/pragmatic-review-report-v153.md#CR-01`. A target-IV replan guide
written while its head guide's cards are cumulatively dirty is refused by the
phase oracle at its first observation. Before the fix the staged guide gate
read that refusal only in the legacy layout (layout `new` found no ledger
under the folded `Parent cycle`), and the dispatch admission every wave of a
cycle guide passes never read it, so the guide spent a full round first.

Each cell writes one dirty first round, then the replan, and reads each
admission point the replan reaches before its round: plan admission (which
reads no `**Source:**`), the staged guide gate, `resume`'s admission and
prepare's first pass. This module holds the re-card shape the consumer wrote
by `impl-guide`'s blocked-round re-carding route; `tests.test_replan_admission_e2e_2`
holds the smallest shape, one partial card with an IV on it. The fixture is
reached through `tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import json
import subprocess
import sys
from typing import Any

from tests import test_delivery_flow_e2e as base
from tests.test_round_close import budget_decision
from tests.test_runtime_execution_contract import committed_budget_approvals
from tools import inner_redispatch, round_close
from tools.round_evidence import ORACLE_DISPATCH_REFUSAL
from tools.refusal_route import next_step, untail

#: Two first-round cards, both left `partial` by the re-card cell.
PACKAGE_CARDS = (
    base.FixtureCard("IMPL-1", "OP-01", 1, "src/a.py"),
    base.FixtureCard("IMPL-2", "OP-02", 1, "src/b.py"),
)
PROVENANCE_REFUSAL = (
    "target IV replan card sources must belong to its direct or typed "
    "transitive provenance reports"
)
BOUND_REFUSAL = "BOUND: 1/1 rounds spent"


def head_ivs(head: str, rows: tuple[tuple[str, str], ...]) -> dict[str, Any]:
    """Target IV rows of the head: `(ID, card or holistic)`, with their effects."""
    return {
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
                    identifier,
                    "Regression",
                    "⚠️ med.",
                    card,
                    "`src/e.py`",
                    f"The fixture reading {identifier} is stale. "
                    "First found by: review — verifier. Class: singular — "
                    "one named fixture reading; Reach: reachable; trigger: fixture "
                    "reading; evidence: fixture",
                    "Refresh the fixture reading.",
                ]
                for identifier, card in rows
            ],
        },
        "Expected effects": {
            "columns": ["Finding", "Observable", "Read how", "Value at emission"],
            "rows": [
                [
                    f"`{head}#{identifier}`",
                    "fixture reading",
                    "`python3 -c \"print('fixture')\"`",
                    "stale",
                ]
                for identifier, _card in rows
            ],
        },
    }


class ReplanAdmissionFixture(base.DeliveryFlowFixture):
    """One dirty first round, then a replan read at every admission point."""

    package_cards = PACKAGE_CARDS

    def path(self, legacy: str) -> str:
        return base.rooted(self.artifact_root, legacy)

    def tool(self, script: str, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(base.ROOT / "tools" / script), *arguments],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )

    def last_line(self, completed: subprocess.CompletedProcess[str]) -> str:
        lines = (completed.stderr or "").strip().splitlines()
        return lines[-1] if lines else ""

    def replan_guide(
        self, head: str, cards: tuple[tuple[str, tuple[str, ...], str, bool], ...]
    ) -> str:
        """A replan guide sourcing only ``head``: `(card, sources, file, record-only)`."""
        guide = head.removesuffix(".md") + "-impl-guide-20261024-0400.md"
        sections = ""
        for card, refs, file, record_only in cards:
            context = (
                "#### Context\n\n**Record-only.** Re-cards a dirty card's own "
                "finding; its bytes already reached the tree.\n\n"
                if record_only
                else ""
            )
            readings = "\n\n".join(
                f"`{ref}` — From the repository root: `python3 -c \"print('fixture')\"`"
                for ref in refs
            )
            sections += f"""### {card}: Re-read the fixture product file `{file}`

**Source:** {", ".join(f"`{ref}`" for ref in refs)}
**Severity/Priority:** medium
**Wave:** 1
**Reasoning tier:** standard

{context}#### What to do

Re-read the fixture product file.

#### Scope
- Files: `{file}`
- New files: none
- Dependencies: none

#### Reading at guide time

{readings}

Value at emission: stale

#### Definition of Done
- [ ] The fixture reading prints `fixture`.
  reading: `python3 -c "print('fixture')"`

"""
        agents = "".join(
            f"- **Agent {index + 1} — Workstream {chr(ord('A') + index)}: replan "
            f"{index + 1}** — {card} — files: `{file}` — complexity: S — reasoning: standard\n"
            for index, (card, _refs, file, _record_only) in enumerate(cards)
        )
        version = (base.ROOT / "version.txt").read_text(encoding="utf-8").strip()
        scope = ", ".join(f"`{ref}`" for _c, refs, _f, _r in cards for ref in refs)
        base._write(
            self.root / guide,
            f"""# Implementation guide — fixture target-IV replan

**Toolkit version:** {version}
**Source:** `{head}`
**Generated:** 2026-10-24 04:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `{self.goal}`
**First guide:** `{self.guide}`
**Parent cycle:** `{self.plan}`
**Acceptance sweep:** none

{sections}## Execution plan

### Guide execution wave 1 (parallel)
{agents}
| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | {len(cards)} | {len(cards)} | S | standard | default | none | `fixture repository` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 -c "print('fixture gate')"` |

## Handoff
- Source: `{head}`
- Scope: {scope}
- State: `planned`
- Evidence: `fixture replan`
- Next: `/start-impl {guide}`
""",
        )
        return guide

    def staged_gate_failures(self, guide: str) -> tuple[int, list[str]]:
        """Stage ``guide`` and run the dispatcher's gated commit on it."""
        base.git(self.root, "add", "--", guide)
        message = self.directory / "replan-message.txt"
        message.write_text("fixture replan\n", encoding="utf-8")
        completed = subprocess.run(
            [
                sys.executable,
                str(base.ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--root",
                str(self.root),
                "--path",
                guide,
                "--execute",
                "--then-commit",
                "--message-file",
                str(message),
                "--capture-base",
                base.git(self.root, "rev-parse", "HEAD"),
                "--capture-output",
                str(self.directory / "replan-capture.json"),
                "--capture-owner",
                "fixture:dispatch-replan",
            ],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        output = (completed.stderr or "") + (completed.stdout or "")
        failing = sorted(
            {
                line.partition(": ")[2]
                for line in output.splitlines()
                if line.startswith(("FAIL: ", "ERROR: "))
            }
        )
        return completed.returncode, failing

    def prepare_refusal(
        self,
        path: str,
        guide: str,
        head: str,
        refusal: str,
        approvals: tuple[str, ...] = (),
    ) -> None:
        """Prepare's first pass of ``guide`` refuses with exit 2 and ``refusal``."""
        budget = self.directory / "replan-execution-budget.json"
        budget.write_text(
            json.dumps(
                {
                    "record": self.ledger,
                    "feedback": "initial",
                    "kind": "planned",
                    "cycle": 0,
                    "dispatch": "replan-1",
                    **({"budget_amendments": list(approvals)} if approvals else {}),
                }
            ),
            encoding="utf-8",
        )
        self.step(
            path,
            "replan-prepare",
            "wave_driver.py",
            "prepare",
            guide,
            "1",
            base.git(self.root, "rev-parse", "HEAD"),
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--run-id",
            "replan-1",
            "--toolkit",
            str(base.ROOT),
            "--execution-budget",
            str(budget),
            "--claude-catalogue",
            str(self.claude_catalogue),
            "--install-command",
            "none",
            "--json",
            refusal=(2, f"wave driver: {refusal}"),
        )
        self.assertFalse((self.records / "replan-1").exists())

        request = json.loads(budget.read_text())
        request["feedback"] = head
        budget.write_text(json.dumps(request))
        before = base.git(self.root, "rev-parse", "HEAD")
        direct = self.tool(
            "inner_redispatch.py",
            "--guide",
            guide,
            "--wave",
            "1",
            "--agent",
            "Agent 1",
            "--request",
            str(budget),
            "--reserve",
        )
        self.assertEqual(2, direct.returncode, direct.stderr)
        self.assertEqual(
            f"INNER_REDISPATCH: {untail(refusal.removeprefix(ORACLE_DISPATCH_REFUSAL))[0]}",
            untail(self.last_line(direct))[0],
        )
        with self.assertRaises(inner_redispatch.InnerRedispatchError) as refused:
            inner_redispatch.admit(
                root=self.root,
                guide=self.root / guide,
                wave=1,
                agents=["Agent 1"],
                request={**request, "kind": "hunt", "cycle": 1},
                reserve=False,
            )
        self.assertIn(
            untail(refusal.removeprefix(ORACLE_DISPATCH_REFUSAL))[0],
            str(refused.exception),
        )
        self.assertEqual(before, base.git(self.root, "rev-parse", "HEAD"))

    def assert_refused_before_its_round(
        self, path: str, guide: str, head: str, oracle: str
    ) -> None:
        """Every admission point refuses ``guide`` with the oracle's own reading."""
        planned = self.tool(
            "round_evidence.py",
            "plan-admission",
            "--root",
            str(self.root),
            "--guide",
            guide,
            "--wave",
            "1",
        )
        # Plan admission reads agent lines against `#### Scope`, never a Source.
        self.assertEqual(0, planned.returncode, planned.stderr)
        status, failing = self.staged_gate_failures(guide)
        self.assertEqual((1, [f"{guide}: {oracle}"]), (status, failing))
        # A guide committed outside the gate still meets the dispatch admission.
        base.git(self.root, "add", "--", guide)
        base.git(self.root, "commit", "--quiet", "--message", "fixture replan guide")
        resumed = self.tool(
            "round_close.py",
            "resume",
            "--root",
            str(self.root),
            "--guide",
            guide,
            "--verification",
            head,
            "--ledger",
            str(self.root / self.ledger),
        )
        # The state is readable; the launch it would lead to is not.
        self.assertEqual(
            (0, f"the next launch is refused: {untail(oracle)[0]}", None),
            (
                resumed.returncode,
                *map(json.loads(resumed.stdout).get, ("next_action", "next_attempt")),
            ),
        )
        # Prepare reads the oracle's admission of the whole first attempt
        # (`pragmatic-review-report-v154.md#CR-01`) before `admit` would.
        self.prepare_refusal(path, guide, head, f"{ORACLE_DISPATCH_REFUSAL}{oracle}")


class RecardReplanCell(ReplanAdmissionFixture):
    """The consumer's shape: a re-card guide from a head whose cards are dirty."""

    def recard_replan(self, path: str) -> tuple[str, str]:
        """The dirty first round and its re-card replan guide, written and unstaged."""
        head = self.path(base.VERIFICATION_REPORT)
        _impl, verification, _collections, _observed, resumed = self.first_chain_round(
            path,
            card_outcomes=dict.fromkeys(("IMPL-1", "IMPL-2"), "partial"),
            findings=head_ivs(head, (("IV-01", "holistic"), ("IV-02", "holistic"))),
        )
        assert resumed is not None
        self.assertEqual(("verify dirty", 2), (resumed["phase"], len(resumed["dirty"])))
        # The refusal names the same-guide repair resume itself names (IMPL-14).
        self.assertIsNotNone(resumed["repair_invocation"])
        source = self.source
        # Without its re-cards the replan is a direct-only one, and the oracle
        # still refuses it: dirty cards come first, whatever the card sources.
        direct = self.replan_guide(
            head,
            (
                ("IMPL-3", (f"{head}#IV-01",), "src/e.py", False),
                ("IMPL-4", (f"{head}#IV-02",), "src/f.py", False),
            ),
        )
        base.git(self.root, "add", "--", direct)
        dirty = ", ".join(
            f"{base.alias(self.artifact_root, self.guide)}#{card}"
            for card in ("IMPL-1", "IMPL-2")
        )
        self.assertEqual(
            [
                f"resume: target-IV replan {direct} from {head}: repair the dirty "
                "cards on the current guide before this target IV replan; still "
                f"dirty: {dirty}; {next_step(resumed['repair_invocation'])}"
            ],
            round_close.prospective_replan_errors(self.root, direct),
        )
        base.git(self.root, "rm", "--quiet", "--cached", "--", direct)
        # The re-carding route's guide: each dirty card's exact Source, record-only.
        guide = self.replan_guide(
            head,
            (
                ("IMPL-3", (f"{source}#OP-01",), "src/a.py", True),
                ("IMPL-4", (f"{source}#OP-02",), "src/b.py", True),
                ("IMPL-5", (f"{head}#IV-01",), "src/e.py", False),
                ("IMPL-6", (f"{head}#IV-02",), "src/f.py", False),
            ),
        )
        return head, guide

    def exercise_recard(self, path: str) -> None:
        head, guide = self.recard_replan(path)
        self.assert_refused_before_its_round(path, guide, head, PROVENANCE_REFUSAL)

    def exercise_amended_recard(self, path: str) -> None:
        """The same replan under a Goal bound below its verification's, and one approval.

        The approval restores the bound the dirty verification recorded, so every
        admission point that replays under it reaches the oracle's re-card refusal;
        one that replays without it stops earlier, at the bound.
        """
        head, guide = self.recard_replan(path)
        for artifact in (self.goal, self.plan):
            text = (self.root / artifact).read_text(encoding="utf-8")
            self.assertIn("**Round bound:** 2", text)
            base._write(
                self.root / artifact,
                text.replace("**Round bound:** 2", "**Round bound:** 1"),
            )
        approval = self.path("docs/audits/operator-decisions-budget.md")
        base._write(
            self.root / approval,
            budget_decision(2, self.plan)
            .replace("docs/impl-guides/first-guide-goal.md", self.goal)
            .replace("docs/impl-guides/first-guide.md", self.guide),
        )
        base.git(self.root, "add", "--", self.goal, self.plan, approval)
        base.git(self.root, "commit", "--quiet", "--message", "fixture amended bound")

        # The staged gate: the approvals it derives are the ones `resume` takes.
        base.git(self.root, "add", "--", guide)
        self.assertEqual([approval], committed_budget_approvals(self.root, guide))
        unamended = round_close.prospective_replan_errors(self.root, guide)
        self.assertEqual(1, len(unamended), unamended)
        self.assertIn(BOUND_REFUSAL, unamended[0])
        self.assertEqual(
            [PROVENANCE_REFUSAL],
            round_close.prospective_replan_errors(
                self.root, guide, budget_amendments=[approval]
            ),
        )
        base.git(self.root, "commit", "--quiet", "--message", "fixture replan guide")

        def resumed(*amendments: str) -> tuple[int, str]:
            completed = self.tool(
                "round_close.py",
                "resume",
                *("--root", str(self.root), "--guide", guide),
                *("--verification", head, "--ledger", str(self.root / self.ledger)),
                *(part for item in amendments for part in ("--budget-amendment", item)),
            )
            state = json.loads(completed.stdout)
            self.assertIsNone(state["next_attempt"])
            return completed.returncode, state["next_action"]

        self.assertEqual(
            (0, f"the next launch is refused: {PROVENANCE_REFUSAL}"), resumed(approval)
        )
        # The committed approval acts by itself, for `resume` and for prepare.
        self.assertEqual(resumed(approval), resumed())
        for named in ((approval,), ()):
            self.prepare_refusal(
                path,
                guide,
                head,
                f"{ORACLE_DISPATCH_REFUSAL}{PROVENANCE_REFUSAL}",
                named,
            )


class LegacyRecardReplanTests(RecardReplanCell):
    def test_recard_replan_is_refused_before_its_round(self) -> None:
        self.exercise_recard("legacy_recard_replan")

    def test_an_amended_recard_replan_is_refused_by_the_oracle_not_the_bound(
        self,
    ) -> None:
        self.exercise_amended_recard("legacy_amended_recard_replan")


class NewRecardReplanTests(RecardReplanCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_recard_replan_is_refused_before_its_round(self) -> None:
        self.exercise_recard("new_recard_replan")

    def test_an_amended_recard_replan_is_refused_by_the_oracle_not_the_bound(
        self,
    ) -> None:
        self.exercise_amended_recard("new_amended_recard_replan")
