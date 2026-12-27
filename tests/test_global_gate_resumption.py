"""One committed operator act continues a GLOBAL_GATE stop, whatever failed.

The act imports no verdict, spends the next existing delivery round under the
unchanged bound, and the next fresh verification must pass every global check.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import shlex
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from tests.contract_support import ROOT
from tests import test_review_cycle_phase_contract as phase
from tests.artifact_layout import identity
from tests.test_round_close import LEDGER, git, machine_refusal
from tools import global_gate_resumption, round_close, round_evidence
from tools.refusal_route import next_step

CONTRACT = phase.CONTRACT
GUIDE = "docs/impl-guides/dix-guide.md"
SOURCE = "docs/audits/dix-source.md"
GOAL = "docs/impl-guides/dix-guide-goal.md"
REPORT = "docs/impl-guides/dix-guide-{}-report-20260101-{}.md"
IMPL1, VERIFY1 = REPORT.format("impl", "1000"), REPORT.format("verify", "1100")
IMPL2, VERIFY2 = REPORT.format("impl", "1300"), REPORT.format("verify", "1400")
IMPL3, VERIFY3 = REPORT.format("impl", "1600"), REPORT.format("verify", "1700")
REPORTS = {1: (IMPL1, VERIFY1), 2: (IMPL2, VERIFY2), 3: (IMPL3, VERIFY3)}
O0 = "docs/cycle-state/evidence/round-0/o0.json"
TERMINAL = "docs/impl-guides/dix-guide-ledger-20260101-1330.md"
PRE_VERIFY_CHECKS = "quality gates, holistic audit"
TERMINAL_TEXT = """# Terminal ledger — BLOCKED

## Blocked handover

```text
state: BLOCKED
stop_reason: {stop}
phase_at_stop: {phase}
failed_global_checks: {failed}
latest_impl_report: {impl}
verification_chain_head: {head}
```
"""
ACT = "docs/audits/operator-decisions-20260101-{}-resume.md#RESUME-{:02d}"
LEGACY = (
    "resource-global-gate-resumption-v1",
    "report-readiness-global-gate-resumption-v1",
)
NEXT_ACTION = (
    "fix the failed global gates; continue only under a committed operator "
    "Global-gate resumption act (round_close.py observe/resume "
    "--global-gate-resumption)"
)
CHECKS = {
    "full regression": "`python3 -m unittest` exit {}; tests {}/4",
    "quality gates": "`./check.sh` exit {}; stages {}/3",
}
IMPL_TEXT = """# Implementation report
**Delivery round:** {number} of {bound}
**Source:** `{guide}`, `{feedback}`
{package}{act}
## Card results
| Card | Outcome | Evidence |
|---|---|---|
{results}"""
VERIFY_TEXT = """# Verification
**Delivery round:** {number} of {bound}
**Source:** `{guide}`, `{impl}`, `{feedback}`
{package}**Previous verification-chain head:** `{feedback}`
{act}
## Global checks
| Check | Outcome | Evidence |
|---|---|---|
{rows}
## Holistic audit
{audit}

## Protected independent admission

```json
{{"fixture": "independence validation is isolated in these chain tests"}}
```

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
{verdicts}
## Findings
| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
{finding}"""
HANDOFF = """
## Handoff
- Source: `{}`
- Scope: {}
- State: `{}`
- Evidence: `fixture`
- Next: `none`
"""


def target_cell(ledger: Path) -> str:
    """The newest row's target subset."""
    rows = [x for x in ledger.read_text().splitlines() if x[2:3].isdigit()]
    return rows[-1].split("|")[7]


def quiet():
    """Protected-admission bytes are isolated from these chain tests."""
    return patch.object(round_close, "validate_record_bytes", return_value=[])


def cli(module, command: str, *argv: object) -> tuple[int, str, str]:
    """Run a shipped CLI in process, so the published option is what is measured."""
    out, err = io.StringIO(), io.StringIO()
    with quiet(), redirect_stdout(out), redirect_stderr(err):
        code = module.main([*command.split(), *map(str, argv)])
    return code, out.getvalue(), err.getvalue()


class Chain:
    """A Goal package whose one guide carries `cards` cards, in a scratch repository."""

    def __init__(self, case: TestCase, *, cards: int = 8, bound: int = 5) -> None:
        scratch = tempfile.TemporaryDirectory()
        case.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.bound = bound
        numbers = range(1, cards + 1)
        self.cards = [f"{GUIDE}#IMPL-{n}" for n in numbers]
        self.ops = [f"{SOURCE}#OP-{n:02d}" for n in numbers]
        self.ledger = self.root / "ledger.md"
        self.snapshot0 = self.root / O0
        self.package = (
            f"**Goal doc:** `{GOAL}`\n**First guide:** `{GUIDE}`\n"
            "**Parent cycle:** `none — standalone goal`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        refs = ", ".join(f"`{ref}`" for ref in self.ops)
        digest = round_close.open_set_digest(self.ops)
        o0 = f"| 0 | 0 | intake | `{digest}` · {cards} | none | none | {refs} | `{GUIDE}` |"
        cards_text = "".join(
            f"### IMPL-{n}: Card {n}\n\n**Source:** `{SOURCE}#OP-{n:02d}`\n\n"
            f"#### Scope\n- Files: `src/card-{n}.py`\n\n"
            for n in numbers
        )
        findings = "".join(f"| OP-{n:02d} | medium | need {n} |\n" for n in numbers)
        ids = ", ".join(f"OP-{n:02d}" for n in numbers)
        self.write(
            {
                GOAL: f"# Goal\n\n{self.package}**Source reports:** `{SOURCE}`\n"
                f"**Round bound:** {bound}\n\n## Business acceptance criteria\n\n"
                "| ID | Criterion | How to verify |\n|---|---|---|\n| BC-1 | kept | read |\n",
                SOURCE: "# Source\n\n## Findings\n\n| ID | Severity | Description |\n"
                f"|---|---|---|\n{findings}" + HANDOFF.format("operator", ids, "open"),
                GUIDE: f"# Implementation guide\n\n{self.package}\n## Cards\n\n{cards_text}"
                "## Execution plan\n\n### Guide execution wave 1\n\n- **Agent 1 — "
                "Workstream A: Product** — IMPL-1 — files: `src/card-1.py` — complexity: M"
                " — reasoning: high\n" + HANDOFF.format(SOURCE, refs, "planned"),
                "ledger.md": "**Cycle plan:** `none — standalone goal`\n\n"
                + LEDGER.replace(
                    "\n## A prose",
                    f"\n{o0} 0 | baseline | none | none |\n\n## A prose",
                ),
                O0: json.dumps({"refs": self.ops}),
            }
        )
        git(self.root, "init", "-q", "--initial-branch", "main")
        git(self.root, "config", "user.email", "resume@example.invalid")
        git(self.root, "config", "user.name", "Resume")
        self.commit()

    def write(self, files: dict[str, str]) -> None:
        for path, text in files.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text, encoding="utf-8")

    def commit(self) -> str:
        git(self.root, "add", "--all")
        git(self.root, "commit", "-qm", "fixture")
        return git(self.root, "rev-parse", "HEAD")

    def sha(self, path: str) -> str:
        return hashlib.sha256((self.root / path).read_bytes()).hexdigest()

    def fields(self, number: int, feedback: str | None, act: str | None) -> dict:
        return {
            "number": number,
            "bound": self.bound,
            "guide": GUIDE,
            "feedback": feedback or "none",
            "package": self.package,
            "act": "" if act is None else f"**Global-gate resumption:** `{act}`\n",
        }

    def impl_text(self, number: int, feedback=None, act=None, cards=None) -> str:
        cards = self.cards if cards is None else cards
        results = "".join(f"| `{card}` | implemented | fixture |\n" for card in cards)
        scope = ", ".join(f"`{card}`" for card in cards)
        return IMPL_TEXT.format(
            **self.fields(number, feedback, act), results=results
        ) + (HANDOFF.format(GUIDE, scope, "implemented"))

    def round(
        self, number, *, failed, outcomes, iv=False, act=None, ivs=None, **fed
    ) -> str:
        """Commit one round's implementation and verification; return that commit.

        ``ivs`` maps each holistic IV row to its Severity cell; ``iv`` is IV-01 at
        ``medium``, the package floor. ``feedback`` names another chain head than
        the previous round's verification, ``cards`` the attempted set and
        ``tail`` any sections after the findings.
        """
        ivs = ({"IV-01": "medium"} if iv else {}) if ivs is None else ivs
        impl, verify = REPORTS[number]
        feedback = fed.get("feedback", REPORTS.get(number - 1, [None])[-1])
        rows = "".join(
            f"| {name} | FAIL | {row.format(1, 1)} |\n"
            if name in failed
            else f"| {name} | PASS | {row.format(0, row[-1])} |\n"
            for name, row in CHECKS.items()
        )
        holistic = "holistic audit" in failed
        rows += (
            "| holistic audit | NOT RUN | min-free-bytes-reserve |\n"
            if holistic
            else "| holistic audit | PASS | See `## Holistic audit`; independent walk |\n"
        )
        verdicts = "".join(
            f"| `{card}` | {outcomes.get(card, 'partial')} | fixture |\n"
            for card in self.cards
        )
        scope = ", ".join(f"`{card}`" for card in self.cards)
        scope += "".join(f", {finding}" for finding in ivs)
        verification = VERIFY_TEXT.format(
            **self.fields(number, feedback, act),
            impl=impl,
            rows=rows,
            audit="NOT RUN — min-free-bytes-reserve." if holistic else "Walk done.",
            verdicts=verdicts,
            finding="".join(
                f"| {finding} | Regression | {severity} | holistic | tests/ | cost | fix |\n"
                for finding, severity in ivs.items()
            ),
        )
        self.write(
            {
                impl: self.impl_text(number, feedback, act, fed.get("cards")),
                verify: verification
                + fed.get("tail", "")
                + HANDOFF.format(GUIDE, scope, "partial"),
            }
        )
        return self.commit()

    def pre_verify_stop(self, cards=None, *, commit=True, **recorded) -> None:
        """Round 2 is implemented, then the global gate stops it before verification."""
        recorded = {
            "stop": "global gate",
            "phase": "verify",
            "failed": PRE_VERIFY_CHECKS,
            "impl": IMPL2,
            "head": VERIFY1,
            **recorded,
        }
        self.write(
            {
                IMPL2: self.impl_text(2, VERIFY1, None, cards),
                TERMINAL: TERMINAL_TEXT.format(**recorded),
            }
        )
        if commit:
            self.commit()

    def act(self, stamp, number, *, verify=VERIFY1, impl=IMPL1, commit=True, **values):
        """Write one act: `failed`, `kind`, `status` and legacy `extra` fields vary."""
        values = {
            "failed": "full regression, quality gates",
            "kind": global_gate_resumption.KIND,
            "status": "approved",
            "extra": "",
            **values,
        }
        # ``ledger`` binds a pre-verify stop: the terminal ledger, no blocked report.
        ledger = values.get("ledger")
        blocked = (
            ("Blocked verification", verify)
            if ledger is None
            else (global_gate_resumption.LEDGER_LABEL, ledger)
        )
        bound = "".join(
            f"**{label}:** `{path}`\n**{label} commit:** "
            f"{git(self.root, 'log', '-1', '--format=%H', '--', path)}\n"
            f"**{label} SHA256:** {self.sha(path)}\n"
            for label, path in (blocked, ("Latest implementation", impl))
        )
        ref = ACT.format(stamp, number)
        self.write(
            {
                ref.partition("#")[0]: f"# Act\n\n## RESUME-{number:02d}\n\n"
                f"**Status:** {values['status']}\n**Kind:** {values['kind']}\n"
                f"**Guide:** `{GUIDE}`\n{bound}"
                f"**Failed global checks:** `{values['failed']}`\n{values['extra']}"
                "**Operator message:** msg_0123-abcd — 2026-01-01T12:00:00Z — continue\n"
                f"**Scope:** {values.get('scope', global_gate_resumption.SCOPE)}\n"
                f"**Round bound:** {values.get('bound', self.bound)}\n"
            }
        )
        if commit:
            self.commit()
        return ref

    def dix(self, ivs: dict[str, str] | None = None) -> None:
        """Round 1 fails regression and quality; one card verified, holistic IVs."""
        last = {self.cards[-1]: "verified"}
        failed = ("full regression", "quality gates")
        self.round(1, failed=failed, outcomes=last, iv=True, ivs=ivs)

    def observe(self, act: str | None, targets: list[str] | None = None) -> dict:
        targets = [*self.ops[:-1], f"{VERIFY1}#IV-01"] if targets is None else targets
        cells = {"iteration": 1, "delivery_round": 1, "phase": "verify", "guide": GUIDE}
        cells.update(round_cost="1", progress="stopped", gate="none", terminator="none")
        paths = {"root": self.root, "ledger": self.ledger, "previous": self.snapshot0}
        with quiet():
            return round_close.observe(
                **cells, **paths, target_subset=targets, global_gate_resumption=act
            )

    def resume(self, act: str | None = None, verification: str = VERIFY1):
        paths = {"root": self.root, "guide": GUIDE, "ledger": self.ledger}
        with quiet():
            return round_close.resume_machine(
                **paths, verification=verification, global_gate_resumption=act
            )


def evidence(**changes):
    return CONTRACT.GlobalGateResumption(
        **{
            "decision": ACT.format("1200", 1),
            "guide": phase.GUIDE,
            "report": phase.VERIFY_1,
            "implementation_report": phase.IMPL_1,
            "implementation_order": 1,
            "round_bound": 5,
            "failed_global_checks": ("full regression", "quality gates"),
            **changes,
        }
    )


def verify(machine, order: int, checks: tuple[bool, bool, bool], verdict: str):
    """Implement and verify one round of the phase fixture's two cards."""
    impl, report = (
        (phase.IMPL_1, phase.VERIFY_1) if order == 1 else (phase.IMPL_2, phase.VERIFY_2)
    )
    previous = None if order == 1 else phase.VERIFY_1
    phase.admit_and_accept_implementation(
        machine, phase.implementation(impl, order, phase.CARDS, previous)
    )
    return machine.accept_verification(
        phase.verification(
            report=report,
            implementation_report=impl,
            implementation_order=order,
            previous=previous,
            outcomes={phase.CARD_A: "verified", phase.CARD_B: verdict},
            checks=CONTRACT.GlobalChecks(*checks),
        )
    )


def stopped(*, bound: int = 5):
    """Round 1 of the phase fixture stops at FAIL/FAIL/PASS with one card verified."""
    machine = phase.machine(round_bound=bound)
    return machine, verify(machine, 1, (False, False, True), "partial")


class GlobalGateResumptionTests(TestCase):
    def test_failed_regression_and_quality_resume_under_one_act(self) -> None:
        chain = Chain(self)
        chain.dix()
        act = chain.act("1200", 1)
        chain.observe(act)
        chain.commit()
        with patch("shutil.disk_usage", side_effect=AssertionError("disk read")):
            code, out, err = cli(
                round_close,
                f"resume --guide {GUIDE} --verification {VERIFY1}",
                *("--root", chain.root, "--ledger", chain.ledger),
                *("--global-gate-resumption", act),
            )
        self.assertEqual(0, code, err)
        state = json.loads(out)
        self.assertEqual((2, 1), (state["next_attempt"], state["spent_rounds"]))
        self.assertEqual(sorted(chain.cards), state["repair_selection"])
        self.assertEqual([], state["verified"])
        rows = state["global_gate_resumptions"]
        self.assertEqual([global_gate_resumption.KIND], [r["kind"] for r in rows])
        self.assertEqual(
            [(act, VERIFY1)], [(r["decision"], r["blocked_report"]) for r in rows]
        )

    def test_act_failed_checks_must_equal_the_handover(self) -> None:
        chain = Chain(self)
        chain.dix()
        chain.observe(None)
        chain.commit()
        for stamp, failed in (
            ("1200", "quality gates"),
            ("1201", "full regression, holistic audit"),
        ):
            with self.subTest(failed=failed):
                act = chain.act(stamp, 1, failed=failed)
                before = chain.ledger.read_bytes()
                with self.assertRaisesRegex(ValueError, "continues nothing"):
                    chain.observe(act)
                self.assertEqual(before, chain.ledger.read_bytes())
                with self.assertRaisesRegex(
                    ValueError, "differs from the exact blocked attempt"
                ):
                    chain.resume(act)
        with self.assertRaisesRegex(ValueError, "distinct global checks"):
            chain.observe(chain.act("1210", 1, failed="quality gates, smoke"))

    def test_no_act_keeps_the_global_gate_terminal(self) -> None:
        chain = Chain(self)
        chain.dix()
        blocked = git(chain.root, "rev-parse", "HEAD")
        before = chain.ledger.read_bytes()
        chain.observe(None)
        chain.commit()
        with self.assertRaises(round_close.RoundCloseError) as refused:
            chain.resume(None)
        git(chain.root, "reset", "-q", "--hard", blocked)
        handover = str(refused.exception).splitlines()
        self.assertEqual(
            ["stop_reason: global gate", f"next_action: {NEXT_ACTION}"],
            [line for line in handover if line.startswith(("stop_", "next_"))],
        )
        edited = chain.act("1210", 2)
        act_file = chain.root / edited.partition("#")[0]
        act_file.write_text(act_file.read_text() + "\nedited\n")
        chain.commit()
        cases = [
            (chain.act("1200", 1, status="proposed"), "Status differs"),
            (edited, "changed after its first committed write"),
        ]
        # An act first written before the blocked report reaches it only by a merge.
        early = chain.act("1220", 3, commit=False)
        act_file = chain.root / early.partition("#")[0]
        text = act_file.read_text()
        act_file.unlink()
        git(chain.root, "checkout", "-q", "-b", "early", f"{blocked}~1")
        act_file.write_text(text)
        chain.commit()
        git(chain.root, "checkout", "-q", "main")
        git(chain.root, "merge", "-q", "--no-edit", "early")
        stale = chain.act("1230", 4)
        (chain.root / VERIFY1).write_text((chain.root / VERIFY1).read_text() + "\nx\n")
        chain.commit()
        cases += [(early, "resumption/act-order"), (stale, "committed bytes differ")]
        for act, refusal in cases:
            with (
                self.subTest(refusal=refusal),
                self.assertRaisesRegex(ValueError, refusal),
            ):
                chain.observe(act)
        act_file = chain.root / stale.partition("#")[0]
        act_file.write_text(act_file.read_text() + "local edit\n")
        with self.assertRaisesRegex(ValueError, "uncommitted changes"):
            chain.resume(stale)
        self.assertEqual(before, chain.ledger.read_bytes())
        self.assertFalse((chain.root / "docs/cycle-state/evidence/round-1").exists())

    def test_one_act_per_blocked_report_and_bound_unchanged(self) -> None:
        old, _ = stopped()
        resumed = old.resume_global_gate(evidence())
        self.assertEqual(CONTRACT.Phase.BLOCKED, old.phase)
        with self.assertRaises(CONTRACT.TransitionViolation):
            resumed.resume_global_gate(evidence())
        for changes in ({"round_bound": 6}, {"implementation_order": 2}):
            with (
                self.subTest(changes=changes),
                self.assertRaises(CONTRACT.EvidenceViolation),
            ):
                old.resume_global_gate(evidence(**changes))
        verify(resumed, 2, (True, False, True), "verified")
        second = {
            "report": phase.VERIFY_2,
            "implementation_report": phase.IMPL_2,
            "implementation_order": 2,
            "failed_global_checks": ("quality gates",),
        }
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "stale"):
            resumed.resume_global_gate(evidence(**second))
        decision = ACT.format("1500", 2)
        again = resumed.resume_global_gate(evidence(**second, decision=decision))
        self.assertEqual(2, again.pointers.delivery_round)
        self.assertIs(CONTRACT.Phase.VERIFY_DIRTY, again.phase)
        self.assertEqual(frozenset(phase.CARDS), again.required_implementation_cards())
        exhausted, _ = stopped(bound=1)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "bound is exhausted"):
            exhausted.resume_global_gate(evidence(round_bound=1))

    def test_legacy_resource_and_readiness_acts_still_read(self) -> None:
        chain = Chain(self, cards=2, bound=50)
        unknown = dict.fromkeys(chain.cards, "not checked")
        holistic = {"failed": ("holistic audit",), "outcomes": unknown}
        chain.round(1, **holistic)
        zero, legacy = "0" * 64, {"failed": "holistic audit"}
        terminal = (
            f"**Terminal evidence:** `/no/t`\n**Terminal evidence SHA256:** {zero}\n"
        )
        legacy["extra"] = (
            f"**Resource refusal:** min-free-bytes-reserve\n{terminal}"
            f"**Capacity proof:** `/no/c`\n**Capacity proof SHA256:** {zero}\n"
            "**Required free bytes:** 100\n**Observed free bytes:** 200\n"
        )
        resource = chain.act("1159", 1, kind=LEGACY[0], **legacy)
        chain.observe(resource, targets=chain.ops)
        chain.commit()
        chain.round(2, **holistic, act=resource)
        legacy["extra"] = "**Readiness refusal:** missing-wave-gate-status\n"
        legacy["extra"] += f"**Spent delivery rounds:** 2\n{terminal}"
        readiness = chain.act(
            "1500", 2, verify=VERIFY2, impl=IMPL2, kind=LEGACY[1], **legacy
        )
        with patch("shutil.disk_usage", side_effect=AssertionError("disk read")):
            machine, state = chain.resume(readiness, VERIFY2)
        self.assertEqual((2, 3), (state["spent_rounds"], state["next_attempt"]))
        kinds = [row["kind"] for row in state["global_gate_resumptions"]]
        self.assertEqual(list(LEGACY), kinds)
        self.assertEqual({}, machine.cumulative_outcomes)
        self.assertEqual(sorted(chain.cards), state["repair_selection"])
        # The unobserved-round waiver covers act-resumed rounds only.
        chain.round(3, failed=(), outcomes={}, act=readiness)
        with self.assertRaisesRegex(ValueError, "do not cover ledger baseline"):
            chain.resume(None, VERIFY3)

    def test_resumed_verification_must_pass_every_global_check(self) -> None:
        old, _ = stopped()
        resumed = old.resume_global_gate(evidence())
        handover = verify(resumed, 2, (True, True, False), "verified")
        self.assertIs(CONTRACT.StopReason.GLOBAL_GATE, handover.stop_reason)
        self.assertEqual(("holistic audit",), handover.failed_global_checks)
        self.assertEqual({}, resumed.cumulative_outcomes)
        self.assertEqual({}, resumed.latest_measured_outcomes)

    def test_a_stop_after_an_accepted_dirty_verification_resumes(self) -> None:
        # Round 1 is accepted dirty, so the round-2 stop follows an accepted report.
        machine = phase.machine(round_bound=5)
        self.assertIsNone(verify(machine, 1, (True, True, True), "partial"))
        phase.admit_and_accept_implementation(
            machine,
            phase.implementation(
                phase.IMPL_2, 2, frozenset({phase.CARD_B}), phase.VERIFY_1
            ),
        )
        handover = machine.accept_verification(
            phase.verification(
                report=phase.VERIFY_2,
                implementation_report=phase.IMPL_2,
                implementation_order=2,
                previous=phase.VERIFY_1,
                outcomes={phase.CARD_A: "not checked", phase.CARD_B: "verified"},
                checks=CONTRACT.GlobalChecks(False, False, True),
            )
        )
        self.assertIs(CONTRACT.StopReason.GLOBAL_GATE, handover.stop_reason)
        resumed = machine.resume_global_gate(
            evidence(
                report=phase.VERIFY_2,
                implementation_report=phase.IMPL_2,
                implementation_order=2,
            )
        )
        self.assertIs(CONTRACT.Phase.VERIFY_DIRTY, resumed.phase)
        self.assertEqual(phase.VERIFY_2, resumed.pointers.verification_chain_head)
        self.assertEqual(
            frozenset({phase.CARD_B}), resumed.required_implementation_cards()
        )

    def test_the_global_gate_handover_names_the_resumption_route(self) -> None:
        _, handover = stopped()
        self.assertEqual(NEXT_ACTION, handover.next_action)
        self.assertEqual("global gate", str(handover.stop_reason))


class PlainResumeRouteTests(TestCase):
    """A GLOBAL_GATE refusal ends with the route its handover names (v166 CR-02)."""

    def setUp(self) -> None:
        self.chain = Chain(self)
        self.chain.dix()
        tool = str(round_close.TOOLKIT_ROOT / "tools" / "round_close.py")
        self.resume = ["python3", tool, "resume", "--root", str(self.chain.root)]
        self.resume += ["--guide", GUIDE, "--verification", VERIFY1]
        self.resume += ["--ledger", str(self.chain.ledger)]

    def plain(self) -> str:
        """Plain `resume`, with no act, prints the gate; a launch is refused: its
        last line returned."""
        code, out, _ = cli(round_close, *self.resume[2:])
        state = json.loads(out)
        self.assertEqual(
            (0, None, None, True),
            (
                code,
                state["next_attempt"],
                state["repair_invocation"],
                state["next_action"].startswith("GLOBAL GATE: "),
            ),
        )
        refusal = machine_refusal(
            root=self.chain.root,
            guide=GUIDE,
            verification=VERIFY1,
            ledger=self.chain.ledger,
        )
        return refusal.splitlines()[-1]

    def test_one_approved_act_names_the_exact_resume_and_that_command_runs(
        self,
    ) -> None:
        act = self.chain.act("1200", 1)
        self.chain.observe(act)
        self.chain.commit()
        command = shlex.join([*self.resume, "--global-gate-resumption", act])
        self.assertEqual(
            f"Next: {command}",
            machine_refusal(
                root=self.chain.root,
                guide=GUIDE,
                verification=VERIFY1,
                ledger=self.chain.ledger,
            ).splitlines()[-1],
        )
        argv = shlex.split(command)
        self.assertEqual(self.resume[:2], argv[:2])
        code, out, err = cli(round_close, *argv[2:])
        self.assertEqual((0, "", "verify dirty"), (code, err, json.loads(out)["phase"]))
        self.assertEqual((code, out, err), cli(round_close, *self.resume[2:]))

    def test_no_counted_act_names_the_operator_act_route(self) -> None:
        self.chain.observe(None)
        self.chain.commit()
        command = shlex.join(self.resume)
        route = round_close.NEXT_GLOBAL_GATE_ACT.format(report=VERIFY1, command=command)
        self.assertEqual(f"Next: {route}", self.plain())
        git(self.chain.root, "reset", "-q", "--hard", "HEAD~1")
        act = self.chain.act("1200", 1)
        self.chain.observe(act)
        self.chain.commit()
        # The act's digest no longer matches the blocked report: not counted.
        blocked = self.chain.root / VERIFY1
        blocked.write_text(blocked.read_text() + "\nedited\n")
        self.chain.commit()
        command = shlex.join(self.resume)
        route = round_close.NEXT_GLOBAL_GATE_ACT.format(report=VERIFY1, command=command)
        code, out, _ = cli(round_close, *self.resume[2:])
        self.assertEqual(1, code)
        self.assertEqual(act, json.loads(out)["contradictions"][0].partition(": ")[0])
        self.assertTrue(json.loads(out)["next_action"].endswith(f"Next: {route}"))

    def test_two_approved_acts_name_the_operator_route_and_both_refs(self) -> None:
        first = self.chain.act("1200", 1)
        self.chain.observe(first)
        self.chain.commit()
        second = self.chain.act("1201", 2)
        route = round_close.NEXT_GLOBAL_GATE_PICK.format(
            report=VERIFY1, acts=f"{first}, {second}", command=shlex.join(self.resume)
        )
        code, out, _ = cli(round_close, *self.resume[2:])
        self.assertEqual(1, code)
        state = json.loads(out)
        self.assertIsNone(state["next_attempt"])
        self.assertTrue(state["next_action"].endswith(f"Next: {route}"))
        self.assertEqual(
            [f"multiple Global-gate resumption acts: {first}, {second}"],
            state["contradictions"],
        )


class ObservedGlobalGateTests(TestCase):
    def test_a_downgraded_verified_card_is_owed_through_its_iv_after_an_act(
        self,
    ) -> None:
        chain = Chain(self, cards=2)
        first, second = chain.cards
        chain.round(1, failed=(), outcomes={first: "verified"})
        one = chain.observe(None, targets=chain.ops[1:])
        chain.commit()
        chain.round(
            2, failed=("full regression",), outcomes={}, iv=True, cards=[second]
        )
        draft = chain.root / VERIFY2
        draft.write_text(
            draft.read_text().replace(
                "| medium | holistic |", f"| medium | `{first}` |"
            )
        )
        git(chain.root, "add", "--", VERIFY2)
        git(chain.root, "commit", "--quiet", "--amend", "--no-edit")
        act = chain.act("1200", 1, verify=VERIFY2, impl=IMPL2, failed="full regression")
        code, _, error = observe_round(
            chain, 2, Path(one["snapshot"]), "--global-gate-resumption", act
        )
        self.assertEqual(0, code, error)
        chain.commit()
        old, old_state = chain.resume(act, verification=VERIFY2)
        preflight = (
            f"repair-preflight --guide {GUIDE} --verification {VERIFY2} --cards IMPL-2"
        )
        code, out, error = cli(
            round_evidence, preflight, *("--root", chain.root, "--ledger", chain.ledger)
        )
        self.assertEqual(0, code, error or out)
        new = json.loads(out)
        self.assertEqual([second], sorted(old.required_implementation_cards()))
        self.assertEqual([second], new["attempted_cards"])
        self.assertEqual(old_state["next_attempt"], new["delivery_round"])
        self.assertEqual([f"{VERIFY2}#IV-01"], new["state"]["open_target_ivs"])
        chain.round(
            3,
            failed=(),
            outcomes={first: "not checked", second: "verified"},
            act=act,
            feedback=VERIFY2,
            cards=[second],
        )
        resumed = round_close.cycle_state(chain.root, GUIDE, ledger=chain.ledger)
        self.assertTrue({f"{VERIFY2}#IV-01"} <= resumed.cycle.opened)
        self.assertFalse(resumed.complete)

    def setUp(self) -> None:
        self.chain = Chain(self)
        self.chain.dix()
        self.act = self.chain.act("1200", 1)

    def test_observe_writes_the_blocked_round_under_an_act(self) -> None:
        chain, targets = self.chain, [*self.chain.ops[:-1], f"{VERIFY1}#IV-01"]
        code, out, err = cli(
            round_close,
            f"observe --iter 1 --delivery-round 1 --phase verify --guide {GUIDE} "
            "--round-cost 1 --progress stopped --gate none --terminator none",
            *("--root", chain.root, "--ledger", chain.ledger),
            *("--previous", chain.snapshot0),
            *[part for ref in targets for part in ("--target-subset", ref)],
            *("--global-gate-resumption", self.act),
        )
        self.assertEqual(0, code, err)
        observed = json.loads(out)
        self.assertEqual((1, 1), (observed["iteration"], observed["delivery_round"]))
        snapshot = Path(observed["snapshot"])
        self.assertTrue(
            snapshot.as_posix().endswith("/round-1/ledger-open-refs-1.json")
        )
        self.assertTrue(snapshot.is_file())
        row = next(
            line
            for line in chain.ledger.read_text().splitlines()
            if line.startswith("| 1 |")
        )
        self.assertEqual(
            ["1", "1", "verify dirty"], [c.strip() for c in row.split("|")[1:4]]
        )
        chain.commit()
        pre = f"repair-preflight --guide {GUIDE} --verification {VERIFY1} --cards "
        paths = ("--root", chain.root, "--ledger", chain.ledger)
        paths += ("--global-gate-resumption", self.act)
        seven = ",".join(f"IMPL-{n}" for n in range(1, 8))
        code, _, err = cli(round_evidence, pre + seven, *paths)
        refs = sorted(chain.cards)
        refusal = "round evidence blocked: implementation attempt must equal the repair"
        refusal += f" selection; expected {refs}, got {refs[:-1]}"
        self.assertEqual((1, refusal), (code, err.splitlines()[-1]))
        code, out, err = cli(round_evidence, pre + seven + ",IMPL-8", *paths)
        self.assertEqual(0, code, err)
        priced = json.loads(out)
        self.assertEqual(self.act, priced["inputs"]["global_gate_resumption"])
        self.assertEqual(sorted(chain.cards), priced["attempted_cards"])

    def test_blocked_reports_own_iv_enters_as_a_target(self) -> None:
        iv = f"{VERIFY1}#IV-01"
        self.chain.observe(self.act)
        self.chain.commit()
        machine, state = self.chain.resume(self.act)
        self.assertIsNone(state["stop_reason"])
        accounting = machine.pointers.entering_ref_accounting
        entry = {i.ref: i for i in accounting}[identity(iv)]
        self.assertEqual((0, 1), (entry.prior_cycle_count, entry.current_cycle_cost))
        self.assertIn(identity(iv), machine.pointers.target_open_refs)
        self.assertEqual([identity(iv)], state["open_target_ivs"])
        git(self.chain.root, "reset", "-q", "--hard", "HEAD~1")
        # An at-floor IV of the blocked report is target work: a row typed without
        # it still carries it.
        self.chain.observe(self.act, targets=self.chain.ops[:-1])
        self.assertIn(identity(iv), target_cell(self.chain.ledger))

    def test_same_cardinality_open_set_change_observes_cleanly(self) -> None:
        observed = self.chain.observe(self.act)
        self.assertEqual([self.chain.ops[-1]], observed["left"])
        self.assertEqual([f"{VERIFY1}#IV-01"], observed["entered"])
        self.assertEqual(observed["previous_cardinality"], observed["cardinality"])
        self.chain.commit()
        state = self.chain.resume(self.act)[1]
        observed = (state["ledger_iteration"], state["ledger_observed_spent_rounds"])
        self.assertEqual((1, 1), observed)
        first = round_close._checked_ledger(self.chain.ledger.read_text(), "test").rows
        self.assertEqual(
            f"`{round_close.open_set_digest(self.chain.ops)}` · 8",
            first[0]["O(n) digest + cardinality"],
        )

    def test_the_phase_contract_owns_the_recovery_set(self) -> None:
        chain, act = self.chain, self.act
        draft = chain.impl_text(2, VERIFY1, act)
        seven = chain.impl_text(2, VERIFY1, act, chain.cards[:-1])
        errors = global_gate_resumption.report_errors
        self.assertEqual([], errors(draft, chain.root) + errors(seven, chain.root))
        self.assertTrue(errors(chain.impl_text(2, None, act), chain.root))
        unmarked = errors(chain.impl_text(2, VERIFY1), chain.root)
        self.assertIn("requires its exact Global-gate resumption", "".join(unmarked))
        chain.write({IMPL2: draft})
        chain.commit()
        fields, head = chain.fields(2, VERIFY1, act), VERIFY_TEXT.split("{act}")[0]
        verification = head.format(**fields, impl=IMPL2) + fields["act"]
        self.assertEqual([], errors(verification, chain.root))
        unbound = errors(verification.replace(IMPL2, IMPL1), chain.root)
        self.assertIn("must bind the same act", "".join(unbound))


class FloorClassifiedResumptionTests(TestCase):
    """A no-kept act classifies the blocked report's IVs by the package floor.

    The stop came before `_accept_verification`'s floor split, so the act does it,
    importing no verdict (pragmatic v165 CR-01): below the floor held, at the floor
    target work.
    """

    def stopped(self, ivs: dict[str, str]) -> tuple[Chain, str]:
        chain = Chain(self)
        chain.dix(ivs)
        return chain, chain.act("1200", 1)

    def test_the_consumers_below_floor_iv_is_held_and_its_omitting_row_resumes(
        self,
    ) -> None:
        chain, act = self.stopped({"IV-01": "low"})
        iv = identity(f"{VERIFY1}#IV-01")
        observed = chain.observe(act, targets=chain.ops[:-1])
        self.assertEqual([iv], observed["entered"])
        chain.commit()
        machine, state = chain.resume(act)
        self.assertEqual(
            ("verify dirty", None, 2, frozenset({iv}), []),
            (
                state["phase"],
                state["stop_reason"],
                state["next_attempt"],
                machine.below_floor_ivs,
                state["open_target_ivs"],
            ),
        )
        # No verdict is imported: every card stays unverified repair work.
        self.assertEqual(
            ([], sorted(map(identity, chain.cards)), {}),
            (state["verified"], state["repair_selection"], machine.cumulative_outcomes),
        )

    def test_a_row_typed_with_the_below_floor_iv_leaves_it_out(self) -> None:
        chain, act = self.stopped({"IV-01": "low"})
        iv = f"{VERIFY1}#IV-01"
        self.assertEqual(
            1, chain.observe(act, targets=[*chain.ops[:-1], iv])["iteration"]
        )
        self.assertNotIn(identity(iv), target_cell(chain.ledger))

    def test_floor_splits_the_blocked_reports_ivs(self) -> None:
        chain, act = self.stopped({"IV-01": "low", "IV-02": "medium"})
        low, med = (identity(f"{VERIFY1}#IV-0{n}") for n in (1, 2))
        chain.observe(act, targets=[*chain.ops[:-1], f"{VERIFY1}#IV-02"])
        chain.commit()
        machine, state = chain.resume(act)
        self.assertEqual(
            (frozenset({low}), [med], "verify dirty", None),
            (
                machine.below_floor_ivs,
                state["open_target_ivs"],
                state["phase"],
                state["stop_reason"],
            ),
        )
        self.assertIn(med, machine.terminal_target_lineage)

    def test_a_blocked_report_without_iv_rows_stores_nothing(self) -> None:
        old, _ = stopped()
        resumed = old.resume_global_gate(evidence())
        self.assertEqual(
            (frozenset(), {}, {}),
            (
                resumed.below_floor_ivs,
                resumed.open_target_ivs,
                resumed.cumulative_outcomes,
            ),
        )
        self.assertEqual(
            frozenset(phase.CARDS), resumed.required_implementation_cards()
        )

    def test_global_gate_recovery_lasts_until_verification_and_blocks_premature_replan(
        self,
    ) -> None:
        """Whole-class lifetime: recovery cards stay dirty through implementation
        until a fresh verification is accepted, blocking premature target-IV
        replans and admitting the resumed verification before replan."""

        machine = phase.machine(round_bound=5)
        iv = f"{phase.VERIFY_1}#IV-01"
        self.assertIsNone(
            phase.admit_and_accept_implementation(
                machine, phase.implementation(phase.IMPL_1, 1, phase.CARDS, None)
            )
        )
        blocked = machine.accept_verification(
            phase.verification(
                report=phase.VERIFY_1,
                implementation_report=phase.IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={
                    phase.CARD_A: "verified",
                    phase.CARD_B: "partial",
                },
                target_ivs={iv: frozenset()},
                holistic_ivs=frozenset({iv}),
                checks=CONTRACT.GlobalChecks(False, False, True),
            )
        )
        self.assertIsNotNone(blocked)
        assert blocked is not None
        self.assertIs(blocked.stop_reason, CONTRACT.StopReason.GLOBAL_GATE)

        resumed = machine.resume_global_gate(evidence())
        self.assertEqual({iv: frozenset()}, resumed.open_target_ivs)
        self.assertEqual(frozenset(phase.CARDS), resumed._dirty_target_cards())

        # Sibling #1: admitting a target-IV replan before re-verifying recovery cards
        # is refused by the single dirty-cards owner.
        replan_guide = "docs/impl-guides/replan-iv-guide.md"
        replan_card = f"{replan_guide}#IMPL-1"
        with self.assertRaisesRegex(
            CONTRACT.TransitionViolation,
            "repair the dirty cards on the current guide before this target IV replan",
        ):
            resumed.accept_target_iv_guide(
                evidence=CONTRACT.TargetIVReplanEvidence(
                    guide=replan_guide,
                    source_reports=frozenset({phase.VERIFY_1}),
                    card_sources={replan_card: frozenset({iv})},
                ),
                target_cards=frozenset({replan_card}),
                invocation_interface_cards=frozenset(),
            )

        # Accepting the resumed implementation must NOT clear recovery cards yet.
        self.assertIsNone(
            phase.admit_and_accept_implementation(
                resumed,
                phase.implementation(phase.IMPL_2, 2, phase.CARDS, phase.VERIFY_1),
            )
        )
        self.assertEqual(frozenset(phase.CARDS), resumed._dirty_target_cards())

        # Negative control: dropping the carried target IV is still refused.
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "a repair verification must carry every target IV open on entry",
        ):
            resumed.accept_verification(
                phase.verification(
                    report=phase.VERIFY_2,
                    implementation_report=phase.IMPL_2,
                    implementation_order=2,
                    previous=phase.VERIFY_1,
                    outcomes={
                        phase.CARD_A: "verified",
                        phase.CARD_B: "verified",
                    },
                    target_ivs={},
                    holistic_ivs=frozenset(),
                    checks=CONTRACT.GlobalChecks(True, True, True),
                )
            )

        # Passing verification with exact carried IV is accepted, clears recovery
        # cards, and makes the target-IV replan due.
        self.assertIsNone(
            resumed.accept_verification(
                phase.verification(
                    report=phase.VERIFY_2,
                    implementation_report=phase.IMPL_2,
                    implementation_order=2,
                    previous=phase.VERIFY_1,
                    outcomes={
                        phase.CARD_A: "verified",
                        phase.CARD_B: "verified",
                    },
                    target_ivs={iv: frozenset()},
                    holistic_ivs=frozenset({iv}),
                    checks=CONTRACT.GlobalChecks(True, True, True),
                )
            )
        )
        self.assertEqual(phase.VERIFY_2, resumed.pointers.verification_chain_head)
        self.assertEqual({iv: frozenset()}, resumed.open_target_ivs)
        self.assertEqual(frozenset(), resumed._global_gate_recovery_cards)
        self.assertEqual(frozenset(), resumed._dirty_target_cards())
        self.assertTrue(resumed._target_iv_replan_due())

    def test_global_gate_recovery_retains_state_across_second_global_gate_stop(
        self,
    ) -> None:
        machine = phase.machine(round_bound=5)
        iv = f"{phase.VERIFY_1}#IV-01"
        phase.admit_and_accept_implementation(
            machine, phase.implementation(phase.IMPL_1, 1, phase.CARDS, None)
        )
        machine.accept_verification(
            phase.verification(
                report=phase.VERIFY_1,
                implementation_report=phase.IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={phase.CARD_A: "verified", phase.CARD_B: "partial"},
                target_ivs={iv: frozenset()},
                holistic_ivs=frozenset({iv}),
                checks=CONTRACT.GlobalChecks(False, False, True),
            )
        )
        resumed = machine.resume_global_gate(evidence())
        phase.admit_and_accept_implementation(
            resumed,
            phase.implementation(phase.IMPL_2, 2, phase.CARDS, phase.VERIFY_1),
        )
        second_stop = resumed.accept_verification(
            phase.verification(
                report=phase.VERIFY_2,
                implementation_report=phase.IMPL_2,
                implementation_order=2,
                previous=phase.VERIFY_1,
                outcomes={phase.CARD_A: "verified", phase.CARD_B: "verified"},
                target_ivs={iv: frozenset()},
                holistic_ivs=frozenset({iv}),
                checks=CONTRACT.GlobalChecks(False, True, True),
            )
        )
        self.assertIsNotNone(second_stop)
        assert second_stop is not None
        self.assertIs(second_stop.stop_reason, CONTRACT.StopReason.GLOBAL_GATE)
        self.assertEqual(frozenset(phase.CARDS), resumed._global_gate_recovery_cards)

    def test_without_a_stored_floor_every_iv_stays_target_work(self) -> None:
        machine = phase.machine(round_bound=5)
        phase.admit_and_accept_implementation(
            machine, phase.implementation(phase.IMPL_1, 1, phase.CARDS, None)
        )
        own = f"{phase.VERIFY_1}#IV-01"
        handover = machine.accept_verification(
            CONTRACT.VerificationEvidence(
                report=phase.VERIFY_1,
                guide=phase.GUIDE,
                implementation_report=phase.IMPL_1,
                implementation_order=1,
                previous_verification_report=None,
                outcomes={phase.CARD_A: "verified", phase.CARD_B: "partial"},
                target_open_ivs={own: frozenset()},
                holistic_ivs=frozenset({own}),
                iv_severities=(
                    CONTRACT.VerificationIVSeverity(
                        ref=own, severity=CONTRACT.FindingSeverity.LOW
                    ),
                ),
                global_checks=CONTRACT.GlobalChecks(False, False, True),
            )
        )
        self.assertIs(CONTRACT.StopReason.GLOBAL_GATE, handover.stop_reason)
        resumed = machine.resume_global_gate(evidence())
        self.assertEqual(
            ({own: frozenset()}, frozenset(), {}),
            (
                dict(resumed.open_target_ivs),
                resumed.below_floor_ivs,
                resumed.cumulative_outcomes,
            ),
        )
        self.assertEqual(
            frozenset(phase.CARDS), resumed.required_implementation_cards()
        )


def observe_round(chain: Chain, iteration: int, previous: Path, *flags: object):
    """Observe one verify-phase round over the still-open source refs."""
    return cli(
        round_close,
        f"observe --iter {iteration} --delivery-round {iteration} --phase verify "
        f"--guide {GUIDE} --round-cost 1 --progress dirty --gate none --terminator none",
        *("--root", chain.root, "--ledger", chain.ledger, "--previous", previous),
        *[part for ref in chain.ops[1:] for part in ("--target-subset", ref)],
        *flags,
    )


def snapshot(observed: str) -> Path:
    return Path(json.loads(observed)["snapshot"])


def pre_verify_evidence(**changes):
    """The oracle's form of a pre-verify act for round 2 of the phase fixture."""
    return evidence(
        **{
            "report": None,
            "ledger": TERMINAL,
            "implementation_report": phase.IMPL_2,
            "implementation_order": 2,
            "failed_global_checks": ("quality gates", "holistic audit"),
            **changes,
        }
    )


class PreVerifyResumptionTests(TestCase):
    """`pre-verify-global-gate-resumption`: the gate stops round 2 before its verification."""

    def stopped(self, *, bound: int = 5, **recorded) -> tuple[Chain, Path]:
        """Round 1 is verified dirty and observed; round 2 stops before verification."""
        chain = Chain(self, cards=3, bound=bound)
        chain.round(1, failed=(), outcomes={chain.cards[0]: "verified"})
        code, out, err = observe_round(chain, 1, chain.snapshot0)
        self.assertEqual(0, code, err)
        chain.commit()
        chain.pre_verify_stop(chain.cards[1:], **recorded)
        return chain, snapshot(out)

    def act(self, chain: Chain, stamp: str = "1340", **values) -> str:
        values = {"failed": PRE_VERIFY_CHECKS, "ledger": TERMINAL, **values}
        return chain.act(stamp, 1, impl=IMPL2, **values)

    def assert_the_act_makes_the_repair_due(self, common, act) -> None:
        """The committed act names the same repair with or without the flag."""
        for given in (act, ()):
            code, out, err = cli(round_close, "resume", *common, *given)
            self.assertEqual(0, code, err)
            state = json.loads(out)
            phase_, action = state["phase"], state["next_action"]
            self.assertEqual("verify dirty", phase_)
            self.assertEqual("same-guide selective repair", action.partition(";")[0])

    def test_the_act_reader_returns_the_pre_verify_record(self) -> None:
        chain, _ = self.stopped()
        stated = f"**{global_gate_resumption.BLOCKED_LABEL}:** "
        stated += f"{global_gate_resumption.PRE_VERIFY}\n"
        for stamp, extra in (("1340", ""), ("1341", stated)):
            with self.subTest(extra=extra):
                ref = self.act(chain, stamp, extra=extra)
                record = global_gate_resumption.read(chain.root, ref)
                self.assertEqual(
                    {
                        "kind": global_gate_resumption.KIND,
                        "decision": ref,
                        "guide": identity(GUIDE),
                        "round_bound": 5,
                        "failed_global_checks": ("quality gates", "holistic audit"),
                        "kept_verdicts": False,
                        "report": None,
                        "ledger": identity(TERMINAL),
                        "implementation_report": identity(IMPL2),
                        "implementation_order": 2,
                        "feedback": identity(VERIFY1),
                    },
                    record,
                )
                self.assertEqual(
                    [], global_gate_resumption.binding_acts(chain.root, VERIFY1)
                )
        self.assertEqual(3, len(global_gate_resumption.KINDS))

    def test_each_malformed_ledger_is_refused_by_name(self) -> None:
        label = global_gate_resumption.LEDGER_LABEL

        def mutated(chain: Chain) -> str:
            ref = self.act(chain)
            chain.write({TERMINAL: (chain.root / TERMINAL).read_text() + "edited\n"})
            chain.commit()
            return ref

        def uncommitted(chain: Chain) -> str:
            ref = self.act(chain)
            chain.write({TERMINAL: (chain.root / TERMINAL).read_text() + "edited\n"})
            return ref

        def verified(chain: Chain) -> str:
            unknown = dict.fromkeys(chain.cards, "not checked")
            chain.round(2, failed=(), outcomes=unknown, cards=chain.cards[1:])
            return self.act(chain)

        cases = {
            "another stop reason": (
                {"stop": "bound"},
                self.act,
                f"{label} must record `stop_reason: global gate` exactly once",
            ),
            "another phase": (
                {"phase": "verify dirty"},
                self.act,
                f"{label} must record `phase_at_stop: verify` exactly once",
            ),
            "a verification verdict for the attempt": (
                {},
                verified,
                f"{label} follows a verification verdict for the blocked attempt: "
                + VERIFY2,
            ),
            "a wrong digest": ({}, mutated, f"{label} committed bytes differ"),
            "an uncommitted path": (
                {},
                uncommitted,
                f"resume: {TERMINAL} has uncommitted changes",
            ),
            "another attempt": (
                {"impl": IMPL1},
                self.act,
                f"{label} records another attempt, chain head or failed global checks",
            ),
        }
        for name, (recorded, write_act, refusal) in cases.items():
            with self.subTest(name):
                chain, previous = self.stopped(**recorded)
                ref = write_act(chain)
                before = chain.ledger.read_bytes()
                with self.assertRaises(round_close.RoundCloseError) as refused:
                    global_gate_resumption.read(chain.root, ref)
                self.assertEqual(
                    refusal,
                    str(refused.exception)
                    .removeprefix("global-gate resumption: ")
                    .partition("; Next:")[0],
                )
                # The replay refuses it too, before any state changes.
                code, out, _ = observe_round(
                    chain, 2, previous, "--global-gate-resumption", ref
                )
                self.assertEqual(
                    (1, "", before), (code, out, chain.ledger.read_bytes())
                )

    def test_an_act_binds_a_blocked_report_or_a_ledger_never_neither(self) -> None:
        chain, _ = self.stopped()
        binds = "an act binds a Blocked verification report or"
        # `verify` names no committed report here, so only the labels are judged.
        text = (chain.root / self.act(chain).partition("#")[0]).read_text()
        start = text.index(f"**{global_gate_resumption.LEDGER_LABEL}:**")
        unbound = text[:start] + text[text.index("**Latest implementation:**") :]
        both = text.replace(
            "**Latest implementation:**",
            f"**Blocked verification:** `{VERIFY1}`\n**Latest implementation:**",
            1,
        )
        for stamp, body, refusal in (
            ("1350", unbound, binds),
            ("1351", both, binds),
            (
                "1352",
                text.replace(
                    global_gate_resumption.SCOPE, global_gate_resumption.SCOPE_KEPT
                ),
                "a pre-verify stop has no verdicts to keep",
            ),
        ):
            with self.subTest(stamp=stamp):
                ref = ACT.format(stamp, 1)
                chain.write({ref.partition("#")[0]: body})
                chain.commit()
                with self.assertRaisesRegex(round_close.RoundCloseError, refusal):
                    chain.resume(ref)

    def test_a_ledger_committed_after_the_acts_first_write_is_refused(self) -> None:
        chain, _ = self.stopped()
        stop = git(chain.root, "rev-parse", "HEAD")
        late = self.act(chain, commit=False)
        act_file = chain.root / late.partition("#")[0]
        text = act_file.read_text()
        act_file.unlink()
        git(chain.root, "checkout", "-q", "-b", "early", f"{stop}~1")
        act_file.parent.mkdir(parents=True, exist_ok=True)
        act_file.write_text(text)
        chain.commit()
        git(chain.root, "checkout", "-q", "main")
        git(chain.root, "merge", "-q", "--no-edit", "early")
        with self.assertRaisesRegex(ValueError, "resumption/act-order"):
            chain.resume(late)

    def test_the_stopped_round_resumes_with_no_imported_verdict(self) -> None:
        chain, previous = self.stopped()
        ref = self.act(chain)
        act = ("--global-gate-resumption", ref)
        code, out, err = observe_round(chain, 2, previous, *act)
        self.assertEqual(0, code, err)
        previous = snapshot(out)
        chain.commit()
        machine, state = chain.resume(ref)
        cards = [identity(card) for card in chain.cards]
        self.assertEqual(
            ("verify dirty", None, 2, 3, cards[:1], cards[1:]),
            (
                state["phase"],
                state["stop_reason"],
                state["spent_rounds"],
                state["next_attempt"],
                state["verified"],
                state["repair_selection"],
            ),
        )
        self.assertEqual(
            [
                {
                    "kind": global_gate_resumption.KIND,
                    "decision": ref,
                    "blocked_report": None,
                    "blocked_implementation": identity(IMPL2),
                    "terminal_ledger": identity(TERMINAL),
                }
            ],
            state["global_gate_resumptions"],
        )
        # Round 1's verdicts are the only ones: the stopped attempt added none.
        self.assertEqual(
            {cards[0]: "verified", **dict.fromkeys(cards[1:], "partial")},
            {card: str(value) for card, value in machine.cumulative_outcomes.items()},
        )
        self.assertEqual(identity(VERIFY1), machine.pointers.verification_chain_head)
        paths = ("--root", chain.root, "--ledger", chain.ledger)
        common = (*paths, "--guide", GUIDE, "--verification", VERIFY1)
        self.assert_the_act_makes_the_repair_due(common, act)
        pre = ("repair-preflight", *common, "--cards", "IMPL-2,IMPL-3")
        for tool in (round_evidence, round_close):
            code, out, err = cli(tool, *pre, *act)
            self.assertEqual(0, code, err)
            self.assertEqual(ref, json.loads(out)["inputs"]["global_gate_resumption"])
        draft = chain.impl_text(3, VERIFY1, ref, chain.cards[1:])
        self.assertEqual([], global_gate_resumption.report_errors(draft, chain.root))
        outcomes = {chain.cards[0]: "not checked"}
        outcomes.update(dict.fromkeys(chain.cards[1:], "verified"))
        chain.round(
            3,
            failed=(),
            outcomes=outcomes,
            act=ref,
            feedback=VERIFY1,
            cards=chain.cards[1:],
        )
        # Every source ref has left: the typed targets are reported, not written.
        code, _, err = observe_round(chain, 3, previous)
        self.assertEqual(0, code, err)
        self.assertIn("--target-subset", err)
        chain.commit()
        machine, state = chain.resume(None, VERIFY3)
        self.assertEqual(
            ("verify clean", 3, sorted(cards), []),
            (state["phase"], state["spent_rounds"], state["verified"], state["dirty"]),
        )
        self.assertEqual(
            [ref], [r["decision"] for r in state["global_gate_resumptions"]]
        )

    def test_a_first_attempts_stop_resumes_from_no_verification(self) -> None:
        """Round 1 stops before any verification; `--verification none` resumes it."""
        recorded = {"stop": "global gate", "phase": "verify", "impl": IMPL1}
        recorded.update(failed=PRE_VERIFY_CHECKS, head="none")
        self.first_attempt_resumption(TERMINAL_TEXT.format(**recorded))

    def test_schedule_example_resumes_from_no_verification(self) -> None:
        scheduling = (ROOT / "references/review-cycle-scheduling.md").read_text()
        example = scheduling.split("## Hand-written pre-verify stop\n", 1)[1]
        ledger = example.split("```text\n", 1)[1].split("```", 1)[0]
        self.first_attempt_resumption(
            ledger.replace(
                "docs/impl-guides/example-impl-report-20260101-1100.md", IMPL1
            ).replace("full regression, quality gates", PRE_VERIFY_CHECKS),
            TERMINAL.replace("-ledger-", "-terminal-ledger-"),
            staged=True,
        )

    def first_attempt_resumption(
        self, ledger: str, path: str = TERMINAL, *, staged: bool = False
    ) -> None:
        chain = Chain(self, cards=3)
        chain.write({IMPL1: chain.impl_text(1)})
        chain.commit()
        chain.write({path: ledger})
        if staged:
            git(chain.root, "add", "--", path)
            message = chain.root / ".git" / "message.txt"
            message.write_text("Record the pre-verification stop\n")
            published = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools/lifecycle_gate_dispatch.py"),
                    "--root",
                    str(chain.root),
                    "--path",
                    path,
                    "--execute",
                    "--then-commit",
                    "--message-file",
                    str(message),
                    "--capture-base",
                    git(chain.root, "rev-parse", "HEAD"),
                    "--capture-output",
                    str(chain.root / ".git" / "stop-capture.json"),
                    "--capture-owner",
                    "fixture:stop",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                0, published.returncode, published.stderr or published.stdout
            )
            self.assertEqual(ledger.rstrip(), git(chain.root, "show", f"HEAD:{path}"))
        else:
            chain.commit()
        ref = chain.act("1340", 1, impl=IMPL1, failed=PRE_VERIFY_CHECKS, ledger=path)
        record = global_gate_resumption.read(chain.root, ref)
        self.assertEqual(
            ("none", 1), (record["feedback"], record["implementation_order"])
        )
        paths = ("--root", chain.root, "--ledger", chain.ledger)
        targets = [part for op in chain.ops for part in ("--target-subset", op)]
        observe = (
            f"observe --iter 1 --delivery-round 1 --phase verify --guide {GUIDE} "
            "--round-cost 1 --progress stopped --gate none --terminator none"
        )
        previous = ("--previous", chain.snapshot0)
        # Without the act the replay never sees the stop, and none is refused.
        with self.assertRaisesRegex(round_close.RoundCloseError, "needs a pre-verify"):
            chain.resume(None, "none")
        act = ("--global-gate-resumption", ref)
        code, out, err = cli(round_close, observe, *paths, *previous, *targets, *act)
        self.assertEqual(0, code, err)
        previous = ("--previous", snapshot(out))
        chain.commit()
        machine, state = chain.resume(ref, "none")
        cards = [identity(card) for card in chain.cards]
        self.assertEqual(
            ("verify dirty", 1, 2, [], cards),
            (
                state["phase"],
                state["spent_rounds"],
                state["next_attempt"],
                state["verified"],
                state["repair_selection"],
            ),
        )
        self.assertIsNone(machine.pointers.verification_chain_head)
        self.assertEqual({}, dict(machine.cumulative_outcomes))
        common = (*paths, "--guide", GUIDE, "--verification", "none")
        self.assert_the_act_makes_the_repair_due(common, act)
        pre = ("repair-preflight", *common, "--cards", "IMPL-1,IMPL-2,IMPL-3")
        for tool in (round_evidence, round_close):
            code, out, err = cli(tool, *pre, *act)
            self.assertEqual(0, code, err)
            attempt = json.loads(out)
            self.assertEqual(
                (
                    True,
                    sorted(machine.required_implementation_cards()),
                    "none",
                    2,
                    None,
                ),
                (
                    attempt["launch_admitted"],
                    attempt["attempted_cards"],
                    attempt["inputs"]["verification"],
                    attempt["delivery_round"],
                    attempt["reason"],
                ),
            )
        draft = chain.impl_text(2, None, ref)
        self.assertEqual([], global_gate_resumption.report_errors(draft, chain.root))
        everything = dict.fromkeys(chain.cards, "verified")
        chain.round(2, failed=(), outcomes=everything, act=ref, feedback=None)
        observe = observe.replace("1 --delivery-round 1", "2 --delivery-round 2")
        observe = observe.replace("stopped", "clean")
        code, _, err = cli(round_close, observe, *paths, *previous)
        self.assertEqual(0, code, err)
        chain.commit()
        # A verification now heads the guide, so `none` names a moved-past head.
        with self.assertRaisesRegex(round_close.RoundCloseError, "committed successor"):
            chain.resume(ref, "none")
        _, state = chain.resume(None, VERIFY2)
        self.assertEqual(
            ("verify clean", 2, sorted(cards)),
            (state["phase"], state["spent_rounds"], state["verified"]),
        )
        self.assertEqual(
            [ref], [r["decision"] for r in state["global_gate_resumptions"]]
        )

    def test_a_spent_bound_needs_a_committed_approval(self) -> None:
        chain, previous = self.stopped(bound=2)
        spent = self.act(chain)
        code, _, err = observe_round(
            chain, 2, previous, "--global-gate-resumption", spent
        )
        self.assertEqual(0, code, err)
        chain.commit()
        # The row records the stop; the launch check holds the budget.
        with self.assertRaisesRegex(ValueError, "the round bound is exhausted"):
            chain.resume(spent)
        git(chain.root, "reset", "-q", "--hard", "HEAD~1")
        approval = "docs/audits/operator-decisions-20260101-1345-budget.md"
        chain.write(
            {
                approval: "**Status:** approved\n"
                f"**Goal doc:** `{GOAL}`\n**First guide:** `{GUIDE}`\n"
                "**Cycle plan:** `none — standalone goal`\n**New round bound:** 3\n"
            }
        )
        chain.commit()
        raised = self.act(chain, "1350", bound=3)
        flags = ("--global-gate-resumption", raised)
        flags += ("--budget-amendment", approval)
        code, _, err = observe_round(chain, 2, previous, *flags)
        self.assertEqual(0, code, err)
        chain.commit()
        with self.assertRaisesRegex(ValueError, "the round bound is exhausted"):
            chain.resume(raised)
        common = ("--root", chain.root, "--ledger", chain.ledger)
        common += ("--guide", GUIDE, "--verification", VERIFY1)
        code, out, err = cli(round_close, "resume", *common, *flags)
        self.assertEqual(0, code, err)
        state = json.loads(out)
        self.assertEqual(
            (3, 2, 3),
            (state["round_bound"], state["spent_rounds"], state["next_attempt"]),
        )
        pre = ("repair-preflight", *common, "--cards", "IMPL-2,IMPL-3")
        code, out, err = cli(round_evidence, *pre, *flags)
        self.assertEqual((0, "", True), (code, err, json.loads(out)["launch_admitted"]))

    def test_the_oracle_continues_only_the_attempt_awaiting_verification(self) -> None:
        machine = phase.machine(round_bound=5)
        self.assertIsNone(verify(machine, 1, (True, True, True), "partial"))
        with self.assertRaises(CONTRACT.TransitionViolation):
            machine.resume_global_gate(pre_verify_evidence())
        phase.admit_and_accept_implementation(
            machine,
            phase.implementation(
                phase.IMPL_2, 2, frozenset({phase.CARD_B}), phase.VERIFY_1
            ),
        )
        for changes in (
            {"implementation_order": 1},
            {"round_bound": 6},
            {"implementation_report": phase.IMPL_1},
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, "stale or differs"),
            ):
                machine.resume_global_gate(pre_verify_evidence(**changes))
        resumed = machine.resume_global_gate(pre_verify_evidence())
        self.assertEqual(
            (CONTRACT.Phase.VERIFY, CONTRACT.Phase.VERIFY_DIRTY),
            (machine.phase, resumed.phase),
        )
        self.assertEqual(
            (phase.VERIFY_1, 2, frozenset({phase.CARD_B})),
            (
                resumed.pointers.verification_chain_head,
                resumed.pointers.delivery_round,
                resumed.required_implementation_cards(),
            ),
        )
        self.assertEqual(machine.cumulative_outcomes, resumed.cumulative_outcomes)
        with self.assertRaises(CONTRACT.TransitionViolation):
            resumed.resume_global_gate(pre_verify_evidence())
        for changes, refusal in (
            ({"ledger": None}, "binds a blocked report or"),
            ({"report": phase.VERIFY_2}, "binds a blocked report or"),
            (
                {"kept_verdicts": True, "failed_global_checks": ("quality gates",)},
                "keeps verdicts only",
            ),
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, refusal),
            ):
                pre_verify_evidence(**changes)


NOT_RUN = "| quality gates | NOT RUN | The target declares no quality-gate block |\n"
FAILED = "| quality gates | FAIL | `./check.sh` exit 1; stages 1/3 |\n"


def quality_stop(chain: Chain, quality_row: str, *, all_verified: bool = False) -> str:
    """Round 1 of three cards: IMPL-1/IMPL-2 verified, IMPL-3 partial."""
    rows = "| full regression | PASS | `python3 -m unittest` exit 0; tests 4/4 |\n"
    rows += quality_row
    rows += "| holistic audit | PASS | See `## Holistic audit`; independent walk |\n"
    verdicts = "".join(
        f"| `{card}` | {'partial' if card == chain.cards[-1] and not all_verified else 'verified'} | x |\n"
        for card in chain.cards
    )
    text = VERIFY_TEXT.format(
        **chain.fields(1, None, None),
        impl=IMPL1,
        rows=rows,
        audit="Walk done.",
        verdicts=verdicts,
        finding="",
    )
    scope = ", ".join(f"`{card}`" for card in chain.cards)
    chain.write(
        {
            IMPL1: chain.impl_text(1),
            VERIFY1: text + HANDOFF.format(GUIDE, scope, "partial"),
        }
    )
    chain.commit()
    chain.write({"check.sh": "#!/bin/sh\nruff check . && python3 -m unittest\n"})
    return chain.commit()


def kept_act(chain: Chain, stamp: str, number: int, gate: str, commit: str) -> str:
    """An act keeping the blocked verdicts for a gate `commit` declares."""
    extra = f"**Declared gate:** `{gate}`\n**Declared gate commit:** {commit}\n"
    ref = chain.act(stamp, number, commit=False, failed="quality gates", extra=extra)
    path = chain.root / ref.partition("#")[0]
    scope = global_gate_resumption.SCOPE
    path.write_text(path.read_text().replace(scope, global_gate_resumption.SCOPE_KEPT))
    chain.commit()
    return ref


class KeptVerdictResumptionTests(TestCase):
    def resumed(self, chain: Chain, act: str) -> dict:
        chain.observe(act, targets=chain.ops[-1:])
        chain.commit()
        code, out, err = cli(
            round_close,
            f"resume --guide {GUIDE} --verification {VERIFY1}",
            *("--root", chain.root, "--ledger", chain.ledger),
            *("--global-gate-resumption", act),
        )
        self.assertEqual(0, code, err)
        return json.loads(out)

    def test_an_undeclared_quality_gate_keeps_the_blocked_verdicts(self) -> None:
        chain = Chain(self, cards=3)
        gate = quality_stop(chain, NOT_RUN)
        state = self.resumed(chain, kept_act(chain, "1200", 1, "check.sh", gate))
        self.assertEqual(
            (chain.cards[:2], chain.cards[2:], 2, 1),
            (
                state["verified"],
                state["repair_selection"],
                state["next_attempt"],
                state["spent_rounds"],
            ),
        )
        self.assertEqual(
            f"/start-impl {GUIDE} IMPL-3 {VERIFY1}", state["repair_invocation"]
        )

    def test_a_failed_quality_gate_keeps_the_wipe(self) -> None:
        for row in (FAILED, NOT_RUN):
            with self.subTest(row=row):
                chain = Chain(self, cards=3)
                gate = quality_stop(chain, row)
                if row == FAILED:
                    with self.assertRaisesRegex(ValueError, "a FAIL keeps the wipe"):
                        chain.observe(kept_act(chain, "1200", 1, "check.sh", gate))
                state = self.resumed(
                    chain, chain.act("1300", 2, failed="quality gates")
                )
                self.assertEqual(
                    ([], sorted(chain.cards)),
                    (state["verified"], state["repair_selection"]),
                )

    def test_a_kept_act_must_bind_the_commit_that_adds_the_gate(self) -> None:
        chain = Chain(self, cards=3)
        gate = quality_stop(chain, NOT_RUN)
        chain.act("1100", 9)  # any later commit adding no gate file
        later = git(chain.root, "rev-parse", "HEAD")
        for number, (path, commit) in enumerate(
            (
                ("ledger.md", gate),  # tracked when the report was blocked
                ("check.sh", later),  # not the commit that adds it
                ("check.sh", gate[:12]),  # not an exact commit
                ("absent.sh", gate),  # never added
            ),
            start=1,
        ):
            with (
                self.subTest(path=path, commit=commit),
                self.assertRaisesRegex(ValueError, "one Declared gate path"),
            ):
                chain.observe(kept_act(chain, f"12{number:02d}", number, path, commit))
        # Deleted after the stop and added again: absent when the report was blocked.
        again = Chain(self, cards=3)
        again.write({"check.sh": "#!/bin/sh\n"})
        quality_stop(again, NOT_RUN)
        (again.root / "check.sh").unlink()
        again.commit()
        again.write({"check.sh": "#!/bin/sh\nruff check .\n"})
        readded = again.commit()
        with self.assertRaisesRegex(ValueError, "one Declared gate path"):
            again.observe(kept_act(again, "1300", 1, "check.sh", readded))
        # A commit adding the gate off this history declares nothing here.
        git(chain.root, "checkout", "-q", "-b", "side", f"{gate}~1")
        chain.write({"check.sh": "#!/bin/sh\n"})
        side = chain.commit()
        git(chain.root, "checkout", "-q", "main")
        with self.assertRaisesRegex(ValueError, "resumption/gate-order"):
            chain.observe(kept_act(chain, "1400", 7, "check.sh", side))

    def test_kept_verdicts_need_quality_gates_alone_and_dirty_work(self) -> None:
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "quality gates alone"):
            evidence(kept_verdicts=True)
        kept = evidence(failed_global_checks=("quality gates",), kept_verdicts=True)
        clean = phase.machine(round_bound=5)
        verify(clean, 1, (True, False, True), "verified")
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "need dirty work"):
            clean.resume_global_gate(kept)
        self.assertIs(CONTRACT.Phase.BLOCKED, clean.phase)
        machine = phase.machine(round_bound=5)
        verify(machine, 1, (True, False, True), "partial")
        resumed = machine.resume_global_gate(kept)
        self.assertEqual({}, machine.cumulative_outcomes)
        self.assertEqual(
            frozenset({phase.CARD_B}), resumed.required_implementation_cards()
        )
        attempt = phase.implementation(
            phase.IMPL_2, 2, frozenset({phase.CARD_B}), phase.VERIFY_1
        )
        phase.admit_and_accept_implementation(resumed, attempt)
        handover = resumed.accept_verification(
            phase.verification(
                report=phase.VERIFY_2,
                implementation_report=phase.IMPL_2,
                implementation_order=2,
                previous=phase.VERIFY_1,
                outcomes={phase.CARD_A: "not checked", phase.CARD_B: "verified"},
                checks=CONTRACT.GlobalChecks(True, False, True),
            )
        )
        self.assertEqual(("quality gates",), handover.failed_global_checks)


GAP_REFUSAL = (
    "WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: "
    "check.sh, src/card-1.py"
)


def gap_collection_at(chain: Chain, base: str, label: str, out: Path) -> Path:
    """An integration-only round collection from `base` to HEAD."""
    paths = sorted(git(chain.root, "diff", "--name-only", base, "HEAD").split())
    snapshot = round_evidence.capture(
        chain.root, base, integration_owner=f"orchestrator:{label}"
    )
    value = round_evidence.generate_round(
        chain.root,
        (chain.root / GUIDE).read_text(encoding="utf-8"),
        1,
        [snapshot],
        snapshot["observed_head"],
        declared=paths,
        integration_repairs=dict.fromkeys(paths, "fixture wave"),
        integration_only=True,
    )
    path = out / f"{label}-collect.json"
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


def kept_cycle(case: TestCase, out: Path, shape: str) -> tuple[Chain, list[Path], str]:
    """Round 1 stops on an undeclared gate; one commit adds it and edits a card's
    file; a kept act resumes; round 2 repairs IMPL-3 and is verified."""
    chain = Chain(case, cards=3)
    start = git(chain.root, "rev-parse", "HEAD")
    chain.write({f"src/card-{n}.py": f"import os\nVALUE = {n}\n" for n in (1, 2, 3)})
    chain.commit()
    first = gap_collection_at(chain, start, "r1", out)
    quality_stop(chain, NOT_RUN)
    chain.write({"src/card-1.py": "VALUE = 1\n"})  # the import the gate found
    if shape == "verification written by the gate commit":
        chain.write({VERIFY2: "# Verification\n"})
    git(chain.root, "add", "--all")
    git(chain.root, "commit", "-q", "--amend", "--no-edit")
    gate = git(chain.root, "rev-parse", "HEAD")
    if shape in {"second commit", "gate edited again"}:
        later = "src/card-2.py" if shape == "second commit" else "check.sh"
        chain.write({later: "VALUE = 2\n"})
        chain.commit()
    if shape == "wipe act":
        act, attempted = chain.act("1300", 2, failed="quality gates"), chain.cards
    else:
        act, attempted = kept_act(chain, "1200", 1, "check.sh", gate), chain.cards[2:]
    base = git(chain.root, "rev-parse", "HEAD")
    chain.write({"src/card-3.py": "VALUE = 33\n"})
    chain.commit()
    second = gap_collection_at(chain, base, "r2", out)
    chain.write({IMPL2: chain.impl_text(2, VERIFY1, act, cards=attempted)})
    chain.commit()
    if shape != "no covering verification":
        rows = "".join(
            f"| {name} | PASS | evidence |\n"
            for name in ("full regression", "quality gates", "holistic audit")
        )
        text = VERIFY_TEXT.format(
            **chain.fields(2, VERIFY1, act),
            impl=IMPL2,
            rows=rows,
            audit="Walk done.",
            verdicts="".join(f"| `{card}` | verified | x |\n" for card in chain.cards),
            finding="",
        )
        scope = ", ".join(f"`{card}`" for card in chain.cards)
        chain.write({VERIFY2: text + HANDOFF.format(GUIDE, scope, "verified")})
        chain.commit()
    if shape == "uncommitted corpus":
        chain.write({"docs/audits/draft.md": "# Draft\n"})
    return chain, [first, second], git(chain.root, "rev-parse", "HEAD")


class KeptVerdictOutcomeGapTests(TestCase):
    """A kept act's Declared gate commit lies between the rounds by construction."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name).resolve()

    def gaps(self, shape: str = "kept") -> tuple[list[Path], list[Path], Path]:
        from tools import wave_driver

        out = self.scratch / shape.replace(" ", "-")
        out.mkdir()
        chain, collections, head = kept_cycle(self, out, shape)
        derived = wave_driver._outcome_collections_with_gaps(
            chain.root, collections, head, GUIDE, 1, out / "outcome"
        )
        return collections, derived, out / "outcome"

    def test_the_declared_gate_commit_enters_the_closing_outcome_gap(self) -> None:
        (first, second), derived, out = self.gaps()
        self.assertEqual(
            [
                first,
                (out / "collection-outcome-gap-1.json").resolve(),
                second,
                (out / "collection-outcome-gap-3.json").resolve(),
            ],
            derived,
        )

    def test_only_that_commit_under_its_kept_act_and_a_later_verification(
        self,
    ) -> None:
        from tools import wave_driver

        uncommitted = (
            "WAVE_DRIVER_OUTCOME: launch-outcome: a declared gate commit is read only "
            "from a lifecycle corpus identical to HEAD; uncommitted: docs/audits/draft.md"
            # One tail (OP-03): the wrapper's commit route replaces resume's own.
            f"; {next_step(wave_driver.COMMIT_ROUTE)}"
        )
        gap_next = "; " + next_step(
            wave_driver._driver(
                "close-round",
                "<wave>",
                "<run-id>",
                "--integration-path P --integration-repair 'P=REASON naming the commit'",
            )
        )
        for shape, refusal in (
            ("no covering verification", GAP_REFUSAL + gap_next),
            ("wipe act", GAP_REFUSAL + gap_next),
            ("second commit", GAP_REFUSAL + ", src/card-2.py" + gap_next),
            ("gate edited again", GAP_REFUSAL + gap_next),
            ("verification written by the gate commit", GAP_REFUSAL + gap_next),
            ("uncommitted corpus", uncommitted),
        ):
            with (
                self.subTest(shape=shape),
                self.assertRaisesRegex(
                    wave_driver.WaveDriverError, f"^{re.escape(refusal)}$"
                ),
            ):
                self.gaps(shape)
