"""Committed closing effects must not rewrite the observation that preceded them.

A closing outcome's launch identities must each be fresh, in the replay and in the
preflight of its draft.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.artifact_layout import identity
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tests.test_round_close import (
    LEDGER,
    REPORT,
    decision_report,
    drive,
    git,
    machine_refusal,
)
from tools import cycle_fold, report_preflight, wave_driver
from tools import round_close as subject
from tools.protected_runtime_record import canonical_json
from tools.refusal_route import next_step, untail

#: The three identities a protected launch records, each of which must be fresh.
IDENTITY_FIELDS = ("no_history_run_id", "execution_owner", "verdict_owner")
#: Each position paired with the identity another position of an earlier launch holds.
ROTATED = (
    ("no_history_run_id", "execution_owner"),
    ("execution_owner", "verdict_owner"),
    ("verdict_owner", "no_history_run_id"),
)
FRESH = {field: f"fresh:{field}" for field in IDENTITY_FIELDS}
#: A path no committed report holds, so a draft there collides with no history of its own.
DRAFT_PATH = "docs/audits/outcome-review-second-20260101-1400.md"
REFUSED_AS_REUSED = (
    "round close blocked: resume/outcome: outcome needs a fresh independent owner; "
    f"{next_step()}\n"
)
REFUSED_AS_INVALID = (
    "round close blocked: resume/outcome: protected independent admission is "
    f"missing or invalid; {next_step()}\n"
)


def with_identity(text: str, field: str, value: str) -> str:
    """``text`` with the one launch-receipt ``field`` of its admission set to ``value``."""
    text = re.sub(rf'("{field}":)"[^"]*"', rf'\1"{value}"', text)
    return re.sub(
        rf"(?<=`){re.escape(field)}=[^`\r\n]+(?=`)",
        f"{field}={value}",
        text,
        count=1,
    )


def iv_report(name: str, goal_doc: str) -> str:
    """A report whose `IV-01` names the standalone goal `goal_doc` as its package."""
    return (
        REPORT.format(name=name)
        .replace("OP-01", "IV-01")
        .replace(
            "*fixture*\n",
            "*fixture*\n\n**Parent cycle:** `none — standalone goal`\n"
            f"**Goal doc:** `{goal_doc}`\n",
            1,
        )
    )


def owed_refusal(source: str) -> str:
    """The launch check's refusal of a source finding nothing measures."""
    return (
        f"round close blocked: resume/outcome: {source}#OP-01: no closing outcome "
        f"of {source} measures it; give it an `achieved` row, or name it in an EFF "
        f"of one; {next_step(subject.NEXT_RESUME_OUTCOME)}\n"
    )


def refusal(field: str, value: str, holder: str) -> str:
    """The draft preflight's refusal of one reused identity, naming who holds it."""
    return f"outcome needs a fresh independent owner: {field} {value!r} is already used by {holder}"


MET_CRITERIA = (
    "\n## Business criteria\n\n"
    "| Criterion | Judgment | Evidence |\n|---|---|---|\n"
    "| BC-1 | met | independent fixture read |\n"
)


class OutcomeResumeFixture:
    """Small real Git history with two roots and a protected, unavailable effect."""

    guide = "docs/impl-guides/first-guide.md"
    goal = "docs/impl-guides/first-guide-goal.md"
    impl = "docs/impl-guides/first-guide-impl-report-20260101-1000.md"
    verification = "docs/impl-guides/first-guide-verify-report-20260101-1100.md"
    sources = ("docs/audits/source.md", "docs/audits/second.md")
    outcome = "docs/audits/outcome-review-source-20260101-1200.md"
    second_outcome = "docs/audits/outcome-review-second-20260101-1300.md"
    parent = "none — standalone goal"

    def __init__(
        self, root: Path, *, achieved: bool = False, with_closing: bool = True
    ) -> None:
        self.root = root
        self.ledger = root / "ledger.md"
        git(root, "init", "--quiet")
        git(root, "config", "user.email", "outcome@example.invalid")
        git(root, "config", "user.name", "Outcome fixture")
        self.package = (
            f"**Goal doc:** `{self.goal}`\n**First guide:** `{self.guide}`\n"
            f"**Parent cycle:** `{self.parent}`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        if self.parent.endswith(".md"):
            self.write(
                self.parent, "# Cycle plan\n\n" + self.package + "**Round bound:** 2\n"
            )
        self.write(
            self.goal,
            "# Goal\n\n"
            + self.package
            + "**Source reports:** "
            + ", ".join(f"`{p}`" for p in self.sources)
            + "\n**Round bound:** 2\n\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n| BC-1 | measured | independent reading |\n",
        )
        self.write(
            self.guide,
            "# Guide\n\n"
            + self.package
            + "\n"
            + "\n".join(
                f"### IMPL-{i}: Product {i}\n\n**Source:** `{source}#OP-01`\n"
                "\n#### Scope\n- Files: `src/product.py`\n"
                for i, source in enumerate(self.sources, 1)
            )
            + self.handoff(
                self.sources[0], "planned", ", ".join(f"`{ref}`" for ref in self.refs)
            ),
        )
        for source in self.sources:
            self.write(source, REPORT.format(name=Path(source).name))
        self.rows: list[str] = []
        self.previous_opened: set[str] = set()
        self.observation(0, 0, set(self.refs), set())
        self.base = self.commit("initial package and observation")
        self.write(
            self.impl,
            "# Implementation report\n**Delivery round:** 1 of 2\n"
            f"**Source:** `{self.guide}`, `none`\n"
            + self.package
            + "\n## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{self.guide}#IMPL-{i}` | implemented | product change |\n"
                for i in (1, 2)
            )
            + self.handoff(
                self.guide,
                "implemented",
                ", ".join(f"`{self.guide}#IMPL-{i}`" for i in (1, 2)),
            ),
        )
        self.write(
            self.verification,
            "# Verification\n**Delivery round:** 1 of 2\n"
            f"**Source:** `{self.guide}`, `{self.impl}`, `none`\n"
            + self.package
            + "**Previous verification-chain head:** `none`\n"
            "\n## Verification moment\n\n"
            f"- **Impl guide:** `{self.guide}`\n"
            f"- **Implementation report:** `{self.impl}`\n"
            "- **Previous verification-chain head:** `none`\n\n"
            "## Global checks\n| Check | Outcome | Evidence |\n|---|---|---|\n"
            "| full regression | PASS | `python3 -m unittest` exit 0; tests 2/2 |\n"
            "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |\n"
            "| holistic audit | PASS | See `## Holistic audit`; completed independent walk |\n"
            "\n## Holistic audit\nIndependent fixture walk.\n\n"
            "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{self.guide}#IMPL-{i}` | verified | independently read |\n"
                for i in (1, 2)
            )
            + self.admission("verification")
            + self.handoff(
                self.guide,
                "verified",
                ", ".join(f"`{self.guide}#IMPL-{i}`" for i in (1, 2)),
            ).replace(
                f"- Source: `{self.guide}`",
                f"- Source: `{self.guide}`, `{self.impl}`, `none`",
            ),
        )
        self.achieved = achieved
        self.observation(1, 1, set(), set(self.refs))
        self.observation_head = self.commit(
            "clean verification and authentic empty observation"
        )
        self.historical_bytes = self.ledger.read_bytes()
        if with_closing:
            self.add_outcome()
        else:
            self.accounting = {
                "schema": "outcome-entering-ref-accounting-v1",
                "rows": [],
            }

    @property
    def refs(self) -> tuple[str, ...]:
        return tuple(f"{source}#OP-01" for source in self.sources)

    @property
    def effect(self) -> str:
        return self.outcome + "#EFF-01"

    def write(self, path: str, text: str) -> None:
        destination = self.root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text)

    def commit(self, reason: str = "fixture update") -> str:
        git(self.root, "add", "--all")
        git(self.root, "commit", "-qm", reason)
        return git(self.root, "rev-parse", "HEAD")

    def handoff(self, source: str, state: str, scope: str = "none") -> str:
        return f"\n## Handoff\n- Source: `{source}`\n- Scope: {scope}\n- State: `{state}`\n- Evidence: `fixture`\n- Next: `none`\n"

    def identities(self, owner: str) -> dict[str, str]:
        """The identities a launch named ``owner`` records: here one repeated value.

        The terminal owner and the Codex route name one value for all three.
        """
        return dict.fromkeys(IDENTITY_FIELDS, owner)

    def admission(self, owner: str) -> str:
        record = {
            "schema": "direct-protected-admission-v1",
            "admission_started_at": "2026-01-01T02:00:00Z",
            "verifier_resolved_model": "fixture",
            "verifier_resolved_effort": "high",
            "direct_launch_receipt": {
                "accepted_model": "fixture",
                "accepted_effort": "high",
                "admitted_writer_owners": ["fixture-writer"],
                **self.identities(owner),
                "expected_base": self.base,
                "issued_at": "2026-01-01T02:00:00Z",
            },
            "admitted_writer_rows": [
                {
                    "owner": "fixture-writer",
                    "final_head": self.base,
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

    #: Refs outside the cycle that every observation also records open.
    backlog: tuple[str, ...] = ()

    def observation(
        self,
        number: int,
        delivery: int,
        opened: set[str],
        left: set[str],
        *,
        target_subset: set[str] | None = None,
    ) -> None:
        target, opened = opened, set(opened) | set(self.backlog)
        if target_subset is not None:
            target = set(target_subset)
        entered = set() if number == 0 else opened - self.previous_opened
        self.rows.append(
            f"| {number} | {delivery} | {'intake' if not number else 'verify-complete'} | "
            f"`{subject.open_set_digest(opened)}` · {len(opened)} | {subject._ref_cell(sorted(left))} | "
            f"{subject._ref_cell(sorted(entered))} | {subject._ref_cell(sorted(target))} | `{self.guide}` | {delivery} | measured | none | none |"
        )
        self.previous_opened = opened
        self.ledger.write_text(
            f"**Cycle plan:** `{self.parent}`\n\n"
            + LEDGER.replace(
                "\n## A prose section",
                "\n" + "\n".join(self.rows) + "\n\n## A prose section",
            )
        )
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

    def closing_outcome_text(
        self,
        *,
        second: bool = False,
        owner: str | None = None,
        achieved: bool = False,
    ) -> str:
        """A protected closing outcome's bytes; ``owner`` names the launch that admitted it.

        The second root's outcome is always achieved; ``achieved`` makes the first one
        achieved too, so it emits no effect.
        """
        source = self.sources[1] if second else self.sources[0]
        achieved = achieved or second
        classification = "achieved" if achieved else "not read"
        text = (
            f"# Outcome review\n\n**Source report:** `{source}`\n"
            f"**Closing report:** `{self.verification}`\n**Mode:** closing\n\n"
            "## Measurements\n\n| Finding | Class | Observable | Value at emission | Value now | Read how |\n|---|---|---|---|---|---|\n"
        )
        text += (
            f"| `{source}#OP-01` | {classification} | product marker | absent | "
            f"{'present' if achieved else 'unavailable'} | independent fixture read |\n"
        )
        if not achieved:
            text += (
                "\n## Findings\n\n| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |\n|---|---|---|---|---|---|---|\n"
                f"| EFF-01 | not read | medium | `{source}#OP-01` | `{self.guide}#IMPL-1` | reading unavailable | obtain authorized reading |\n"
                "\n## Expected effects\n\n| Finding | Observable | Read how | Value at emission |\n|---|---|---|---|\n"
                f"| `{self.effect}` | product marker | independent fixture read | unavailable |\n"
            )
        text += self.admission(
            owner or ("outcome-second" if second else "outcome-first")
        )
        text += self.handoff(
            source,
            "achieved" if achieved else "open",
            "none" if achieved else "`EFF-01`",
        )
        return text

    def draft_text(self, *, owner: str, legacy: bool = False) -> str:
        """The second root's closing outcome as an editable draft that preflight admits.

        A report still in review carries its review moment and names the closing
        verification in its handoff.
        """
        from tools import report_preflight

        source = self.sources[1]
        text = self.closing_outcome_text(second=True, owner=owner)
        if not legacy:
            text += MET_CRITERIA
        payload, defects = report_preflight.admission_payload(text)
        if payload is None or defects:
            raise AssertionError(defects)
        envelope = report_preflight.protected_envelope_value(
            json.loads(payload), root=self.root
        )
        moment = (
            "\n## Review moment\n\n"
            f"- **Source report:** `{source}`\n"
            f"- **Verification report:** `{self.verification}`\n"
            f"- **Protected admission:** {envelope}\n\n"
        )
        return text.replace("\n## Measurements", moment + "## Measurements", 1).replace(
            f"- Source: `{source}`\n", f"- Source: `{source}`, `{self.verification}`\n"
        )

    def set_identities(self, path: str, identities: dict[str, str]) -> None:
        """Recommit a committed outcome naming ``identities`` in its launch receipt.

        The accounting row pins the first outcome by digest, so it follows the rewrite.
        """
        report = self.root / path
        text = report.read_text()
        for field, value in identities.items():
            text = with_identity(text, field, value)
        report.write_text(text)
        self.commit(f"rewrite the launch identities of {path}")
        if path == self.outcome:
            self.accounting["rows"][0]["provenance"][0]["sha256"] = hashlib.sha256(
                report.read_bytes()
            ).hexdigest()

    def add_outcome(self, *, second: bool = False) -> None:
        path = self.second_outcome if second else self.outcome
        self.write(
            path,
            self.closing_outcome_text(second=second, achieved=self.achieved),
        )
        self.commit("publish protected closing outcome")
        rows = []
        if not self.achieved:
            rows.append(
                {
                    "ref": self.effect,
                    "subject": "product marker",
                    "prior_cycle_count": 0,
                    "current_cycle_cost": 1,
                    "provenance": [
                        {
                            "path": report,
                            "sha256": hashlib.sha256(
                                (self.root / report).read_bytes()
                            ).hexdigest(),
                            "supports": supports,
                            "reason": reason,
                        }
                        for report, supports, reason in (
                            (
                                self.outcome,
                                ["subject"],
                                "The emitted EFF retains the original marker.",
                            ),
                            (
                                self.guide,
                                ["prior_cycle_count"],
                                "The initial package has no previous attempt.",
                            ),
                            (
                                self.verification,
                                ["current_cycle_cost"],
                                "Exactly one current implementation round was verified.",
                            ),
                        )
                    ],
                }
            )
        self.accounting = {
            "schema": "outcome-entering-ref-accounting-v1",
            "rows": rows,
        }

    def resume(self, *, second: bool = False):
        return subject.resume_machine(
            root=self.root,
            guide=self.guide,
            verification=self.verification,
            ledger=self.ledger,
            outcomes=[self.outcome, *([self.second_outcome] if second else [])],
        )

    def resume_with_open_set(self, opened: frozenset[str]):
        """Resume as if the repository's open set were ``opened``."""
        with patch.object(subject, "open_refs", return_value=tuple(sorted(opened))):
            return self.resume()

    def launch_refusal(self, *, second: bool = False, outcomes=None) -> str:
        """The refusal of the machine a launch asks, for `cli`'s own options."""
        if outcomes is None:
            outcomes = [self.outcome, *([self.second_outcome] if second else [])]
        refusal = machine_refusal(
            admitted=True,
            root=self.root,
            guide=self.guide,
            verification=self.verification,
            ledger=self.ledger,
            outcomes=outcomes,
        )
        return f"{refusal}\n"

    def said(self, **options) -> tuple[int, bool, list[str], int]:
        """`resume`'s exit status, completeness, effects and contradictions."""
        status, out, _ = self.cli(**options)
        state = json.loads(out)
        return (
            status,
            state["cycle_complete"],
            [ref for item in state["effect_pending"] for ref in item["refs"]],
            len(state["contradictions"]),
        )

    def cli(self, *, second: bool = False, accounting=True, outcomes=None):
        path = self.root / ".git" / "accounting.json"
        path.write_text(json.dumps(self.accounting))
        argv = [
            "resume",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--verification",
            self.verification,
            "--ledger",
            str(self.ledger),
        ]
        for outcome in (
            outcomes
            if outcomes is not None
            else [self.outcome, *([self.second_outcome] if second else [])]
        ):
            argv += ["--outcome", outcome]
        if accounting:
            argv += ["--outcome-accounting", str(path)]
        return drive(*argv)


class BacklogResumeFixture(OutcomeResumeFixture):
    """An unrelated finding open in the backlog from intake (O(0)) through O(1)."""

    backlog = ("docs/audits/backlog.md#OP-01",)

    def observation(
        self, number: int, delivery: int, opened: set[str], left: set[str]
    ) -> None:
        if number == 0:
            self.write("docs/audits/backlog.md", REPORT.format(name="backlog.md"))
        super().observation(number, delivery, opened, left)

    def close_backlog(self) -> None:
        """Other work closes the backlog finding after the cycle's last observation."""
        self.write(
            "docs/audits/operator-decisions-20260101-1400.md",
            decision_report(
                self.backlog[0], git(self.root, "rev-parse", "HEAD"), word="rejected"
            ),
        )
        self.commit("an operator decision closes the backlog finding")


class MidCycleEntryFixture(OutcomeResumeFixture):
    """Findings committed while the cycle runs enter its post-verification O(1).

    ``entering`` maps each report the verification commit adds to its text; every
    finding of those reports enters O(1) without being a target ref.
    """

    def __init__(self, root: Path, entering: dict[str, str]) -> None:
        self.entering = entering
        super().__init__(root)

    def observation(
        self, number: int, delivery: int, opened: set[str], left: set[str]
    ) -> None:
        if number == 1:
            for path, text in self.entering.items():
                self.write(path, text)
            identity = re.compile(r"^\| ((?:OP|IV|EFF)-\d+) \|", re.MULTILINE)
            self.backlog = tuple(
                sorted(
                    f"{path}#{found}"
                    for path, text in self.entering.items()
                    for found in identity.findall(text)
                )
            )
        super().observation(number, delivery, opened, left)


class BelowFloorIvFixture(OutcomeResumeFixture):
    """The clean verification also emits one holistic `💡 low` IV under the `medium` floor.

    The IV enters O(1) outside its target subset: it is open and visible, never
    target work.
    """

    iv = OutcomeResumeFixture.verification + "#IV-01"

    def write(self, path: str, text: str) -> None:
        if path == self.verification:
            text = text.replace(
                "\n## Card verification\n",
                "\n## Findings\n"
                "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|---|\n"
                "| IV-01 | Duplication | 💡 low | holistic | `src/product.py` | Two "
                "helpers repeat one parse. Reach: none; trigger: none; evidence: "
                "fixture | Share one helper |\n"
                "\n## Card verification\n",
                1,
            ).replace("\n- Scope: ", "\n- Scope: IV-01, ", 1)
        super().write(path, text)

    def observation(
        self,
        number: int,
        delivery: int,
        opened: set[str],
        left: set[str],
        *,
        target_subset: set[str] | None = None,
    ) -> None:
        if number == 1:
            target_subset = set(opened) if target_subset is None else target_subset
            opened = set(opened) | {self.iv}
        super().observation(number, delivery, opened, left, target_subset=target_subset)


class NewLayoutOutcomeResumeFixture(OutcomeResumeFixture):
    """The same history with every lifecycle artifact under `docs/plumbrule/`.

    `docs/audits/pragmatic-review-report-v150.md#CR-03`. The fixture's attributes
    stay the folded identities the phase machine holds; with ``physical`` set, the
    reports also spell every lifecycle ref under the new root, as a consumer
    writing exact paths does.
    """

    physical = False

    def write(self, path: str, text: str) -> None:
        if path.startswith(("docs/audits/", "docs/impl-guides/")):
            path = path.replace("docs/", "docs/plumbrule/", 1)
            if self.physical:
                for kind in ("audits", "impl-guides"):
                    text = text.replace(f"`docs/{kind}/", f"`docs/plumbrule/{kind}/")
        super().write(path, text)


class PhysicalNewLayoutOutcomeResumeFixture(NewLayoutOutcomeResumeFixture):
    physical = True


class WorkflowRouteFixture(OutcomeResumeFixture):
    """A Claude Workflow launch records three distinct labels, never one repeated value."""

    def identities(self, owner: str) -> dict[str, str]:
        return {
            "no_history_run_id": f"run:{owner}",
            "execution_owner": f"exec:{owner}",
            "verdict_owner": f"verdict:{owner}",
        }


class ParentCycleOutcomeFixture(OutcomeResumeFixture):
    parent = "docs/impl-guides/review-cycle-plan.md"


class ClosingDecisionRegisterTests(unittest.TestCase):
    def test_refused_decisions_of_this_cycle_block_resume_and_observe(self):
        register = "docs/audits/operator-decisions-20260101-1400.md"
        foreign = "docs/audits/foreign.md"
        for case, report, word, diagnostic in (
            (
                "missing implementation finding",
                "impl",
                "rejected",
                "missing decided finding",
            ),
            ("missing plan finding", "parent", "rejected", "missing decided finding"),
            ("invalid decision", "impl", "waived", "invalid decision"),
            ("wrong heading", "impl", "rejected", "Handoff Scope exact refs differ"),
            ("fenced table", "impl", "rejected", "lifecycle content is quoted"),
            (
                "fenced table, no Scope refs",
                "impl",
                "rejected",
                "lifecycle content is quoted",
            ),
            ("fenced foreign table", None, "rejected", ""),
            ("fenced foreign table, missing report", None, "rejected", ""),
            ("fenced foreign table, cross-cycle reason", None, "rejected", ""),
            ("ordinary note", "impl", "rejected", ""),
        ):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                fixture = ParentCycleOutcomeFixture(Path(directory), achieved=True)
                fixture.add_outcome(second=True)
                self.assertEqual((0, True, [], 0), fixture.said(second=True))
                if report is None:
                    ref = f"{foreign}#OP-01"
                    if case != "fenced foreign table, missing report":
                        fixture.write(foreign, REPORT.format(name="foreign.md"))
                else:
                    ref = f"{getattr(fixture, report)}#IV-01"
                text = decision_report(ref, fixture.observation_head, word=word)
                text = text.replace("- State: `decided`", "- State: `reviewed`")
                if case == "wrong heading":
                    text = text.replace("## Finding decisions", "## Decisions")
                elif case.startswith("fenced"):
                    text = text.replace(
                        "## Finding decisions\n", "## Finding decisions\n\n```\n"
                    )
                    if case == "fenced foreign table, cross-cycle reason":
                        text = text.replace(
                            "the IV's fix landed as a direct commit",
                            f"compare with `{fixture.impl}` for context",
                        )
                elif case == "ordinary note":
                    body, handoff = text.split("## Handoff", 1)
                    text = (
                        f"# Budget note\n\n```markdown\n{body}```\n\n"
                        "## Discussion\n\n| Finding | Decision |\n|---|---|\n"
                        f"| `{ref}` | discuss next cycle |\n\n## Handoff{handoff}"
                    )
                if case in {"fenced table, no Scope refs", "ordinary note"}:
                    text = text.replace(f"- Scope: `{ref}`", "- Scope: none")
                fixture.write(register, text)
                fixture.commit(case)
                status, out, err = fixture.cli(second=True)
                state = json.loads(out)
                observe, _, error = drive(
                    "observe",
                    "--root",
                    str(fixture.root),
                    "--ledger",
                    str(fixture.ledger),
                    "--guide",
                    fixture.guide,
                    "--iter",
                    "2",
                    "--delivery-round",
                    "1",
                    "--phase",
                    "outcome",
                    "--round-cost",
                    "1",
                    "--progress",
                    "measured",
                    "--gate",
                    "PASS",
                    "--terminator",
                    "success",
                    "--previous",
                    str(
                        fixture.root
                        / subject.EVIDENCE_ROOT
                        / "round-1/ledger-open-refs-1.json"
                    ),
                    "--outcome",
                    fixture.outcome,
                    "--outcome",
                    fixture.second_outcome,
                )
                self.assertEqual(
                    (int(bool(diagnostic)),) * 2,
                    (status, observe),
                    (state["contradictions"], err, error),
                )
                self.assertIs(state["cycle_complete"], not diagnostic)
                if diagnostic:
                    contradictions = state["contradictions"]
                    self.assertEqual(
                        {register}, {line.partition(": ")[0] for line in contradictions}
                    )
                    self.assertIn(diagnostic, "\n".join(contradictions))
                    self.assertIn(diagnostic, error)
                    if case in {
                        "missing implementation finding",
                        "missing plan finding",
                        "invalid decision",
                    }:
                        self.assertIn(ref, "\n".join(contradictions))
                    self.assertEqual(
                        fixture.historical_bytes, fixture.ledger.read_bytes()
                    )
                else:
                    ledger = cycle_fold.read_ledger(fixture.ledger.read_text())
                    self.assertEqual("success", ledger.rows[-1]["Terminator"])

    def test_a_plain_decision_record_may_leave_a_finished_cycle(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = ParentCycleOutcomeFixture(Path(directory), achieved=True)
            fixture.add_outcome(second=True)
            record = "docs/audits/operator-decisions-20260101-1400.md"
            fixture.write(
                record,
                "# Decision record\n\nThe operator said yes.\n"
                + fixture.handoff(fixture.impl, "decided"),
            )
            fixture.commit("record an answer")
            self.assertEqual((0, True, [], 0), fixture.said(second=True))
            (fixture.root / record).unlink()
            fixture.commit("remove the record")
            self.assertEqual((0, True, [], 0), fixture.said(second=True))


class OutcomeResumeTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = OutcomeResumeFixture(Path(temporary.name))

    def test_public_observe_runs_at_the_outcome_commit_with_and_without_eff(self):
        for achieved, target in ((False, "eff"), (True, "empty")):
            with (
                self.subTest(target=target),
                tempfile.TemporaryDirectory() as directory,
            ):
                fixture = OutcomeResumeFixture(
                    Path(directory), achieved=achieved, with_closing=True
                )
                head = git(fixture.root, "rev-parse", "HEAD")
                self.assertEqual(
                    head,
                    subject._adding_commit(fixture.root, head, fixture.outcome),
                )
                previous = (
                    fixture.root
                    / subject.EVIDENCE_ROOT
                    / "round-1"
                    / "ledger-open-refs-1.json"
                )
                accounting = Path(directory) / "outcome-accounting.json"
                accounting.write_text(json.dumps(fixture.accounting), encoding="utf-8")
                argv = [
                    "observe",
                    "--root",
                    str(fixture.root),
                    "--ledger",
                    str(fixture.ledger),
                    "--iter",
                    "2",
                    "--delivery-round",
                    "1",
                    "--phase",
                    "verify-complete",
                    "--guide",
                    fixture.guide,
                    "--round-cost",
                    "2",
                    "--progress",
                    "fixture observation",
                    "--gate",
                    "PASS",
                    "--terminator",
                    "none",
                    "--previous",
                    str(previous),
                ]
                argv.extend(
                    (
                        "--outcome",
                        fixture.outcome,
                        "--outcome-accounting",
                        str(accounting),
                    )
                )
                if target == "eff":
                    argv.extend(("--target-subset", fixture.effect))
                status, _out, error = drive(*argv)
                self.assertEqual(
                    (
                        0,
                        "round close: --phase verify-complete is not used; the row "
                        "records outcome\n",
                    ),
                    (status, error),
                )

    def test_public_resume_retains_old_empty_observation_then_real_effect_and_roots(
        self,
    ):
        fixture = self.fixture
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual((result["spent_rounds"], result["round_bound"]), (1, 2))
        self.assertEqual(result["phase"], "outcome")
        self.assertEqual(result["outcome_pending"], [fixture.sources[1]])
        self.assertEqual(result["effect_pending"][0]["refs"], [fixture.effect])
        machine, _ = fixture.resume()
        self.assertEqual(
            machine.begin_next_outcome(fixture.verification), fixture.sources[1]
        )
        self.assertEqual(machine.outcomes.current_kind, "root")
        self.assertEqual(fixture.ledger.read_bytes(), fixture.historical_bytes)
        fixture.add_outcome(second=True)
        status, out, err = fixture.cli(second=True)
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(result["phase"], "effect plan")
        self.assertEqual(result["outcome_pending"], [])
        self.assertEqual(result["open_set_cardinality"], 1)
        self.assertEqual((result["spent_rounds"], result["round_bound"]), (1, 2))
        machine, _ = fixture.resume(second=True)
        self.assertEqual(machine.pointers.entering_ref_accounting, ())
        with self.assertRaisesRegex(
            subject._phase_contract().ContractViolation, "success|effect|queue"
        ):
            machine.declare_success()
        self.assertEqual(fixture.ledger.read_bytes(), fixture.historical_bytes)

    def test_a_closing_outcomes_effect_enters_the_next_observation_with_its_accounting(
        self,
    ):
        # SPA on 16.8.0: the observation after a closing outcome that emitted EFFs
        # refused "entering subject needs explicit IV finding evidence", so no O(n)
        # could follow a closing outcome's effects.
        fixture = self.fixture
        fixture.observation(2, 1, {fixture.effect}, set())
        fixture.commit("observe the closing outcome's effect")
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(result["ledger_iteration"], 2)
        self.assertEqual(result["effect_pending"][0]["refs"], [fixture.effect])
        machine, _ = fixture.resume()
        self.assertIn(fixture.effect, machine.pointers.global_open_set)

    def test_clean_verification_without_an_outcome_names_the_first_pending_root(self):
        fixture = self.fixture
        (fixture.root / fixture.outcome).unlink()
        git(fixture.root, "add", "--all", "--")
        git(fixture.root, "commit", "--quiet", "--message", "remove closing outcome")
        _machine, result = subject.resume_machine(
            root=fixture.root,
            guide=fixture.guide,
            verification=fixture.verification,
            ledger=fixture.ledger,
            outcomes=(),
        )
        self.assertEqual(
            "after the committed post-verification O(n) observation, launch "
            f"/outcome-review {fixture.sources[0]} {fixture.verification} "
            "with wave_driver.py launch-outcome --collection <each close-round collect.json of --guide's own waves> "
            "--collection <launch-verify collect-final.json>",
            result["next_action"],
        )

    def test_two_root_resume_names_the_next_root_after_the_first_outcome(self):
        fixture = self.fixture
        _machine, result = fixture.resume()
        self.assertEqual(
            "after the committed post-verification O(n) observation, launch "
            f"/outcome-review {fixture.sources[1]} {fixture.verification} "
            "with wave_driver.py launch-outcome --collection <each close-round collect.json of --guide's own waves> "
            "--collection <launch-verify collect-final.json>",
            result["next_action"],
        )

    def test_resume_drains_pending_roots_before_recording_a_current_effect(self):
        fixture = self.fixture
        status, out, err = fixture.cli()
        state = json.loads(out)
        self.assertEqual((0, ""), (status, err))
        self.assertEqual([fixture.sources[1]], state["outcome_pending"])
        self.assertEqual([fixture.effect], state["effect_pending"][0]["refs"])
        self.assertEqual(1, state["ledger_iteration"])
        self.assertIn(f"/outcome-review {fixture.sources[1]}", state["next_action"])
        self.assertEqual(
            1,
            wave_driver._validate_outcome_observation(
                fixture.root,
                git(fixture.root, "rev-parse", "HEAD"),
                fixture.ledger,
                guide=fixture.guide,
                verification=fixture.verification,
            )["iteration"],
        )
        fixture.add_outcome(second=True)
        status, out, err = fixture.cli(second=True)
        state = json.loads(out)
        self.assertEqual((0, ""), (status, err))
        self.assertEqual([], state["outcome_pending"])
        self.assertEqual([fixture.effect], state["effect_pending"][0]["refs"])
        self.assertTrue(
            state["next_action"].startswith("write O(2)"), state["next_action"]
        )
        fixture.observation(2, 1, {fixture.effect}, set())
        fixture.commit("observe after both closing outcomes")
        status, out, err = fixture.cli(second=True)
        state = json.loads(out)
        self.assertEqual((0, ""), (status, err))
        self.assertEqual([fixture.effect], state["effect_pending"][0]["refs"])
        self.assertEqual(2, state["ledger_iteration"])
        self.assertIn("plan the remaining emitted effects", state["next_action"])

    def test_resume_reuses_its_cycle_read_when_the_next_root_is_due(self):
        fixture = self.fixture
        with patch.object(subject, "cycle_state", wraps=subject.cycle_state) as read:
            status, out, error = fixture.cli()
        self.assertEqual((0, ""), (status, error))
        self.assertIn(
            f"/outcome-review {fixture.sources[1]} ", json.loads(out)["next_action"]
        )
        read.assert_called_once()

    def test_an_already_recorded_effect_target_still_blocks_the_second_root(self):
        fixture = self.fixture
        fixture.observation(2, 1, {fixture.effect}, set())
        head = fixture.commit("observe the effect before the second outcome")
        with self.assertRaisesRegex(
            wave_driver.WaveDriverError, r"O\(2\) has a non-empty exact target subset"
        ):
            wave_driver._validate_outcome_observation(
                fixture.root,
                head,
                fixture.ledger,
                guide=fixture.guide,
                verification=fixture.verification,
            )

    def test_an_effect_from_an_earlier_verification_still_owes_an_observation(self):
        fixture = self.fixture
        previous = fixture.verification
        text = (fixture.root / previous).read_text()
        fixture.verification = previous.replace("-1100.md", "-1210.md")
        fixture.write(
            fixture.verification,
            text.replace(f"`{fixture.impl}`, `none`", f"`{fixture.impl}`, `{previous}`")
            .replace(
                "**Previous verification-chain head:** `none`",
                f"**Previous verification-chain head:** `{previous}`",
            )
            .replace(
                fixture.admission("verification"), fixture.admission("remeasurement")
            ),
        )
        fixture.commit("independently measure the same attempt at a new head")
        status, out, err = fixture.cli()
        state = json.loads(out)
        self.assertEqual(0, status, (err, state["contradictions"]))
        self.assertEqual(list(fixture.sources), state["outcome_pending"])
        self.assertEqual([fixture.effect], state["effect_pending"][0]["refs"])
        self.assertTrue(
            state["next_action"].startswith("write O(2)"), state["next_action"]
        )

    def test_resume_refuses_a_committed_scoped_outcome_by_name(self):
        fixture = self.fixture
        scoped = "docs/audits/outcome-review-source-20260101-1150.md"
        fixture.write(
            scoped,
            fixture.closing_outcome_text(achieved=True).replace(
                f"**Closing report:** `{fixture.verification}`\n**Mode:** closing",
                f"**Verification report:** `{fixture.verification}`\n"
                "**Closing report:** none — scoped\n**Mode:** scoped",
            ),
        )
        fixture.commit("publish a retired scoped outcome")
        # It measures nothing; a launch refuses beside it even when it is not named.
        for outcomes in (
            [scoped, fixture.outcome],
            [fixture.outcome, scoped],
            [fixture.outcome],
        ):
            with self.subTest(outcomes=outcomes):
                self.assertEqual(
                    (0, False, [fixture.effect], 0), fixture.said(outcomes=outcomes)
                )
                error = fixture.launch_refusal(outcomes=outcomes)
                self.assertIn(f"{scoped} is a scoped outcome report", error)
                self.assertIn("Mode: scoped", error)
                self.assertNotIn("does not follow the reconstructed chain", error)

    def test_missing_outcome_and_duplicate_outcome_refuse(self):
        fixture = self.fixture
        for options, reason in (
            ({"outcomes": []}, "cardinality/digest"),
            ({"outcomes": [fixture.outcome, fixture.outcome]}, "duplicate outcome"),
        ):
            with self.subTest(options=options):
                self.assertEqual(
                    (0, False, [fixture.effect], 0), fixture.said(**options)
                )
                self.assertIn(reason, fixture.launch_refusal(**options))

    def test_snapshot_and_historical_row_tampering_refuse(self):
        fixture = self.fixture
        snapshot = (
            fixture.root / subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-1.json"
        )
        original = snapshot.read_bytes()
        snapshot.write_bytes(original.replace(b'"cardinality":0', b'"cardinality":1'))
        fixture.commit()
        self.assertEqual((1, False, [fixture.effect], 1), fixture.said())
        self.assertIn("byte-identical", fixture.launch_refusal())

    def test_legacy_accounting_file_and_missing_option_path_have_no_effect(self):
        fixture = self.fixture
        fixture.add_outcome(second=True)
        fixture.observation(2, 1, {fixture.effect}, set())
        fixture.commit("observe the open effect")
        expected = fixture.cli(second=True, accounting=False)
        fixture.write(
            "docs/cycle-state/evidence/outcome-accounting.json",
            json.dumps(fixture.accounting),
        )
        fixture.commit("retain legacy accounting")
        self.assertEqual(expected, fixture.cli(second=True, accounting=False))
        self.assertEqual(expected, fixture.cli(second=True))
        self.assertEqual(
            expected,
            drive(
                "resume",
                "--root",
                str(fixture.root),
                "--ledger",
                str(fixture.ledger),
                "--guide",
                fixture.guide,
                "--verification",
                fixture.verification,
                "--outcome-accounting",
                str(fixture.root / "missing.json"),
            ),
        )

    def test_a_committed_achieved_root_counts_without_being_named(self):
        fixture = self.fixture
        fixture.add_outcome(second=True)
        # A committed outcome counts whether or not it is named.
        status, out, _ = fixture.cli()
        self.assertEqual((0, []), (status, json.loads(out)["outcome_pending"]))
        # The machine, which the terminal owner asks, keeps an unnamed root queued.
        _, summary = fixture.resume()
        self.assertEqual([fixture.sources[1]], summary["outcome_pending"])

    def test_historical_digest_rewrite_refuses(self):
        fixture = self.fixture
        fixture.ledger.write_text(
            fixture.ledger.read_text().replace(subject.open_set_digest([]), "0" * 64)
        )
        fixture.commit()
        self.assertEqual((1, False, [fixture.effect], 1), fixture.said())
        self.assertEqual(
            fixture.launch_refusal(),
            "round close blocked: resume: O(1) changed since its committed first write; "
            f"{next_step()}\n",
        )

    def test_snapshot_must_exist_at_original_observation_commit(self):
        class MissingSnapshot(OutcomeResumeFixture):
            def observation(self, number, delivery, opened, left):
                super().observation(number, delivery, opened, left)
                if number == 1:
                    snapshot = (
                        self.root
                        / subject.EVIDENCE_ROOT
                        / "round-1/ledger-open-refs-1.json"
                    )
                    self.saved_snapshot = snapshot.read_bytes()
                    snapshot.unlink()

        with tempfile.TemporaryDirectory() as directory:
            fixture = MissingSnapshot(Path(directory))
            snapshot = (
                fixture.root / subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-1.json"
            )
            snapshot.write_bytes(fixture.saved_snapshot)
            fixture.commit("add a too-late snapshot")
            self.assertEqual((0, False, [fixture.effect], 0), fixture.said())
            self.assertIn("absent at", fixture.launch_refusal())

    def test_protected_admission_closing_head_and_effect_mapping_refuse(self):
        transformations = (
            (
                lambda text: text.replace(
                    "## Protected independent admission", "## Unadmitted claim"
                ),
                "protected independent admission",
                1,
            ),
            (
                lambda text: text.replace(
                    f"**Closing report:** `{self.fixture.verification}`",
                    "**Closing report:** `docs/impl-guides/wrong-verify-report-20260101-1100.md`",
                ),
                "closing source, head",
                1,
            ),
            (
                # No rule reads the class of an EFF row.
                lambda text: text.replace("| EFF-01 | not read |", "| EFF-01 | A |"),
                "EFF mapping",
                0,
            ),
            (
                lambda text: text.replace(
                    "| not read | product marker |", "| achieved | product marker |"
                ),
                "EFF mapping",
                1,
            ),
            (
                lambda text: (
                    text.replace(
                        '"no_history_run_id":"outcome-first"',
                        '"no_history_run_id":"verification"',
                    )
                    .replace(
                        '"execution_owner":"outcome-first"',
                        '"execution_owner":"verification"',
                    )
                    .replace(
                        '"verdict_owner":"outcome-first"',
                        '"verdict_owner":"verification"',
                    )
                ),
                "fresh independent owner",
                1,
            ),
        )
        for transform, reason, changed in transformations:
            with (
                self.subTest(reason=reason),
                tempfile.TemporaryDirectory() as directory,
            ):
                fixture = OutcomeResumeFixture(Path(directory))
                report = fixture.root / fixture.outcome
                report.write_text(transform(report.read_text()))
                fixture.commit()
                fixture.accounting["rows"][0]["provenance"][0]["sha256"] = (
                    hashlib.sha256(report.read_bytes()).hexdigest()
                )
                # R11: a committed report whose facts changed is a contradiction.
                status, complete, _, contradictions = fixture.said()
                self.assertEqual(
                    (changed, False, changed), (status, complete, contradictions)
                )
                self.assertIn(reason, fixture.launch_refusal())

    def test_unaccounted_current_ref_refuses(self):
        fixture = self.fixture
        fixture.write("docs/audits/extra.md", iv_report("extra.md", fixture.goal))
        fixture.commit()
        status, out, _ = fixture.cli()
        self.assertEqual(
            (0, ["docs/audits/extra.md#IV-01"]),
            (status, json.loads(out)["open_historical_ivs"]),
        )
        self.assertIn("current canonical open set", fixture.launch_refusal())


class ClosingOutcomeGoalsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = OutcomeResumeFixture(Path(temporary.name), achieved=True)

    def draft_errors(self, text):
        fixture = self.fixture
        draft = fixture.root / ".git/draft.md"
        draft.write_text(text)
        _, output, _ = drive(
            "preflight",
            "--root",
            str(fixture.root),
            "--role",
            "outcome",
            "--draft",
            str(draft),
            "--artifact-path",
            fixture.second_outcome,
        )
        return json.loads(output)["errors"]

    def test_due_outcome_draft_refuses_foreign_closing_report(self):
        fixture = self.fixture
        foreign = "docs/impl-guides/foreign-verify-report-20260101-1100.md"
        guide = "docs/impl-guides/foreign.md"
        fixture.write(
            foreign,
            (fixture.root / fixture.verification)
            .read_text()
            .replace(fixture.package, "")
            .replace(fixture.guide, guide),
        )
        fixture.write(
            guide,
            (fixture.root / fixture.guide).read_text().replace(fixture.package, ""),
        )
        fixture.commit("add verification outside the cycle")
        draft = fixture.draft_text(owner="fresh-second-root")
        errors = self.draft_errors(draft.replace(fixture.verification, foreign))
        self.assertTrue(
            any(
                f"it is measured at {fixture.verification}" in error for error in errors
            ),
            errors,
        )
        other_goal = "docs/impl-guides/shared-source-goal.md"
        other_guide = "docs/impl-guides/shared-source-guide.md"
        other_plan = "docs/impl-guides/shared-source-plan.md"
        for original, copy in (
            (fixture.goal, other_goal),
            (fixture.guide, other_guide),
        ):
            fixture.write(
                copy,
                (fixture.root / original)
                .read_text()
                .replace(fixture.goal, other_goal)
                .replace(fixture.guide, other_guide)
                .replace(fixture.parent, other_plan),
            )
        fixture.write(other_plan, "# Cycle plan\n\n**Round bound:** 2\n")
        fixture.commit("plan another cycle from the same source")
        self.assertEqual([], self.draft_errors(draft))
        errors = self.draft_errors(draft.replace(fixture.verification, foreign))
        self.assertTrue(
            any(f"it is measured at {fixture.verification}" in e for e in errors),
            errors,
        )

    def test_goal_requires_a_judgment_and_evidence_in_a_new_draft(self):
        fixture = self.fixture
        draft = fixture.draft_text(owner="fresh-second-root", legacy=True)
        self.assertTrue(any("BC-1" in error for error in self.draft_errors(draft)))
        for word, evidence, admitted in (
            ("met", "reader exit 0", True),
            ("met", "", False),
            ("met", "—", False),
            ("met", "`TBD`", False),
            ("met", "n/a", False),
            ("met", "_TBD_", False),
            ("met", "...", False),
            ("met", "not measured", False),
            ("maybe", "reader exit 0", False),
            ("not measured", "reader unavailable", False),
        ):
            with self.subTest(word=word, evidence=evidence):
                judged = draft + (
                    "\n## Business criteria\n\n"
                    "| Criterion | Judgment | Evidence |\n|---|---|---|\n"
                    f"| BC-1 | {word} | {evidence} |\n"
                )
                self.assertEqual(admitted, not self.draft_errors(judged))

    def test_goal_requires_the_exact_ordered_criteria(self):
        fixture = self.fixture
        goal = fixture.root / fixture.goal
        goal.write_text(goal.read_text() + "| BC-2 | retained | independent read |\n")
        fixture.commit("record a second business criterion")
        draft = fixture.draft_text(owner="fresh-second-root")
        row1 = "| BC-1 | met | independent fixture read |\n"
        row2 = row1.replace("BC-1", "BC-2")
        self.assertEqual([], self.draft_errors(draft + row2))
        for rows in (row2 + row1, row1 + row2 + row2.replace("BC-2", "BC-3")):
            with self.subTest(rows=rows):
                self.assertTrue(self.draft_errors(draft.replace(row1, rows)))

    def test_committed_criteria_heading_without_a_table_stays_complete(self):
        fixture = self.fixture
        report = fixture.closing_outcome_text(second=True).replace(
            "\n**Source report:", "\n\n## Review moment\n\n- **Source report:", 1
        )
        fixture.write(
            fixture.second_outcome,
            report + "\n## Business criteria\n\nSee Goal.\n",
        )
        fixture.commit("record a legacy outcome with a prose note on criteria")
        machine, _ = fixture.resume(second=True)
        self.assertTrue(machine.outcomes.empty)
        self.assertEqual((0, True, [], 0), fixture.said(second=True, accounting=False))

    def test_conflicting_source_in_the_review_moment_still_refuses_replay(self):
        fixture = self.fixture
        report = fixture.draft_text(owner="fresh-second-root").replace(
            f"- **Source report:** `{fixture.sources[1]}`",
            f"- **Source report:** `{fixture.sources[0]}`",
        )
        fixture.write(fixture.second_outcome, report)
        fixture.commit("retain a report with conflicting source fields")
        self.assertIn(
            "duplicate Source report metadata",
            fixture.launch_refusal(second=True),
        )

    def test_committed_placeholder_evidence_leaves_a_criterion_owed(self):
        fixture = self.fixture
        fixture.write(
            fixture.second_outcome,
            fixture.closing_outcome_text(second=True)
            + MET_CRITERIA.replace("independent fixture read", "—"),
        )
        fixture.commit("record a judgment whose evidence is still owed")
        status, output, error = fixture.cli(second=True, accounting=False)
        state = json.loads(output)
        self.assertEqual((0, False), (status, state["cycle_complete"]), error)
        self.assertTrue(any("BC-1" in owed for owed in state["owed"]), state)

    def test_unmeasured_goal_without_a_finding_is_owed(self):
        fixture = self.fixture
        report = fixture.closing_outcome_text(second=True)
        fixture.write(
            fixture.second_outcome,
            report
            + (
                "\n## Business criteria\n\n"
                "| Criterion | Judgment | Evidence |\n|---|---|---|\n"
                "| BC-1 | not measured | reader unavailable |\n"
            ),
        )
        fixture.commit("retain a goal with no business reading")
        status, output, error = fixture.cli(second=True, accounting=False)
        state = json.loads(output)
        self.assertEqual((0, False), (status, state["cycle_complete"]), error)
        self.assertTrue(any("BC-1" in owed for owed in state["owed"]), state)

    def test_padding_or_missing_rows_never_change_what_a_criteria_table_says(self):
        for table, complete in (
            (
                "| Criterion | Judgment     | Evidence           |\n"
                "|-----------|--------------|--------------------|\n"
                "| BC-1      | not measured | reader unavailable |\n",
                False,
            ),
            ("| Criterion | Judgment | Evidence |\n", True),
        ):
            with self.subTest(table=table):
                self.setUp()
                fixture = self.fixture
                report = fixture.closing_outcome_text(second=True)
                fixture.write(
                    fixture.second_outcome,
                    report + "\n## Business criteria\n\n" + table,
                )
                fixture.commit("retain a differently written criteria table")
                state = json.loads(fixture.cli(second=True, accounting=False)[1])
                self.assertEqual(complete, state["cycle_complete"])

    def test_operator_decision_closes_the_effect_of_an_unmet_goal(self):
        fixture = self.fixture
        outcome = fixture.second_outcome
        effect = f"{outcome}#EFF-01"
        report = fixture.draft_text(owner="fresh-second-root").replace(
            MET_CRITERIA, MET_CRITERIA.replace("| met |", "| not met |")
        )
        report = report.replace(
            "\n## Handoff",
            "\n## Findings\n\n"
            "| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|---|\n"
            "| EFF-01 | A | medium | `BC-1` | none | marker absent | retain marker |\n"
            "\n## Expected effects\n\n| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            f"| `{effect}` | marker | independent fixture read | absent |\n"
            "\n## Handoff",
        ).replace("- Scope: none", "- Scope: `EFF-01`")
        self.assertEqual([], self.draft_errors(report))
        fixture.write(outcome, report)
        fixture.commit("publish the unmet goal with its effect")
        machine, _ = fixture.resume(second=True)
        self.assertEqual({effect}, subject.effect_pending_refs(machine))
        status, output, error = fixture.cli(second=True, accounting=False)
        state = json.loads(output)
        self.assertEqual((0, False), (status, state["cycle_complete"]), error)
        self.assertIn(f"{effect}: it is open; BC-1 is not met", state["owed"])
        fixture.write(
            "docs/audits/operator-decisions-20260101-1400.md",
            decision_report(effect, fixture.observation_head, word="rejected"),
        )
        fixture.commit("operator approves leaving the criterion unmet")
        status, output, error = fixture.cli(second=True, accounting=False)
        self.assertEqual(
            (0, True), (status, json.loads(output)["cycle_complete"]), error
        )
        self.assertIn("BC-1 is not met; an operator decision closed it", error)

    def test_later_class_c_without_an_effect_cannot_finish_an_open_cycle(self):
        fixture = self.fixture
        source = fixture.sources[0]
        later = "docs/audits/outcome-review-source-20260101-1250.md"
        report = fixture.closing_outcome_text(achieved=True, owner="later-root-reading")
        report = report.replace("| achieved |", "| C |")
        fixture.write(later, report)
        fixture.commit("record a class C without its effect")
        fixture.add_outcome(second=True)
        status, output, error = fixture.cli(second=True, accounting=False)
        state = json.loads(output)
        self.assertEqual((0, False), (status, state["cycle_complete"]), error)
        self.assertTrue(any(f"{source}#OP-01" in owed for owed in state["owed"]), state)

    def test_completed_legacy_cycle_stays_complete_after_an_unread_rerun(self):
        fixture = self.fixture
        fixture.add_outcome(second=True)
        later = "docs/audits/outcome-review-source-20260101-1400.md"
        report = fixture.closing_outcome_text(achieved=True, owner="later-root-reading")
        fixture.write(later, report.replace("| achieved |", "| C |"))
        fixture.commit("retain a rerun of an already finished cycle")
        self.assertEqual((0, True, [], 0), fixture.said(second=True, accounting=False))

    def test_only_the_pending_root_can_launch_at_the_common_head(self):
        fixture = self.fixture
        from tools import wave_driver

        machine, replay = fixture.resume()
        state = subject.cycle_state(fixture.root, fixture.guide, ledger=fixture.ledger)
        source = machine.begin_next_outcome(fixture.verification)
        due_source, due_head = state.due_outcome
        self.assertEqual((source, fixture.verification), (due_source, due_head.path))
        self.assertEqual(
            (set(replay["verified"]), replay["spent_rounds"]),
            (set(state.summary()["verified"]), state.spent),
        )
        head = git(fixture.root, "rev-parse", "HEAD")
        self.assertEqual(
            1,
            wave_driver._validate_outcome_observation(
                fixture.root,
                head,
                fixture.ledger,
                guide=fixture.guide,
                verification=fixture.verification,
                source=source,
            )["iteration"],
        )
        argv = [
            "launch-outcome",
            "--root",
            str(fixture.root),
            "--guide",
            fixture.guide,
            "--verification",
            fixture.verification,
            "--head",
            head,
            "--ledger",
            str(fixture.ledger),
            "--model",
            "opus",
            "--effort",
            "high",
            "--run-nonce",
            "outcome",
            "--capture",
            str(fixture.root / "no-capture.json"),
            "--out",
            str(fixture.root / "out"),
        ]
        from tests.test_wave_driver import drive as launch

        code, _, error = launch(*argv, "--source", fixture.sources[0])
        self.assertEqual(2, code)
        self.assertIn(fixture.sources[1], error)
        self.assertIn("is due", error)

    def test_verified_work_with_an_open_effect_can_resume_without_accounting(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = OutcomeResumeFixture(Path(directory))
            fixture.add_outcome(second=True)
            fixture.observation(2, 1, {fixture.effect}, set())
            fixture.commit("observe the open effect")
            status, output, error = fixture.cli(second=True, accounting=False)
            state = json.loads(output)
            self.assertEqual((0, False), (status, state["cycle_complete"]), error)
            self.assertEqual([fixture.effect], state["effect_pending"][0]["refs"])
            self.assertIn("plan the remaining emitted effects", state["next_action"])
            self.assertNotIn("accounting", state["next_action"])


class ClosingOutcomeCommitOrderTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = OutcomeResumeFixture(Path(temporary.name), with_closing=False)

    def test_outcomes_committed_out_of_root_order_replay_in_root_order(self):
        fixture = self.fixture
        fixture.write(
            fixture.second_outcome,
            fixture.closing_outcome_text(second=True),
        )
        fixture.commit("publish the second root first")
        fixture.write(
            fixture.outcome,
            fixture.closing_outcome_text(achieved=True),
        )
        fixture.commit("publish the first root second")

        status, out, error = fixture.cli(second=True, accounting=False)
        self.assertEqual((0, ""), (status, error))
        result = json.loads(out)
        self.assertIs(result["cycle_complete"], True)
        self.assertEqual(
            [fixture.outcome, fixture.second_outcome], result["replayed_outcomes"]
        )

    def test_outcomes_committed_together_replay_in_root_order(self):
        fixture = self.fixture
        fixture.write(
            fixture.outcome,
            fixture.closing_outcome_text(achieved=True),
        )
        fixture.write(
            fixture.second_outcome,
            fixture.closing_outcome_text(second=True),
        )
        fixture.commit("publish both closing outcomes")

        status, out, error = fixture.cli(
            outcomes=[fixture.outcome, fixture.second_outcome], accounting=False
        )
        self.assertEqual((0, ""), (status, error))
        result = json.loads(out)
        self.assertIs(result["cycle_complete"], True)
        self.assertEqual(
            [fixture.outcome, fixture.second_outcome], result["replayed_outcomes"]
        )

        # The order they are named in changes no state, only what a launch replays.
        named = [fixture.second_outcome, fixture.outcome]
        self.assertEqual((0, out, ""), fixture.cli(outcomes=named, accounting=False))
        error = fixture.launch_refusal(outcomes=named)
        self.assertIn(
            "round close blocked: resume/outcome: closing source, head, mode or findings differ",
            error,
        )

    def test_resume_without_outcome_counts_the_committed_closing_outcomes(self):
        # Spa.cz on 16.12.21: with the closing outcome committed, a resume that
        # named no --outcome still told the operator to launch another one.
        fixture = self.fixture
        fixture.write(fixture.outcome, fixture.closing_outcome_text(achieved=True))
        fixture.write(fixture.second_outcome, fixture.closing_outcome_text(second=True))
        fixture.commit("publish both closing outcomes")

        status, out, error = fixture.cli(outcomes=[], accounting=False)
        self.assertEqual((0, ""), (status, error))
        state = json.loads(out)
        self.assertEqual(
            (True, [fixture.outcome, fixture.second_outcome]),
            (state["cycle_complete"], state["replayed_outcomes"]),
        )

    def test_an_unnamed_rerun_of_a_named_root_counts_with_its_effect(self):
        extra = "docs/audits/outcome-review-source-20260101-1210.md"
        for achieved in (True, False):
            with (
                self.subTest(achieved=achieved),
                tempfile.TemporaryDirectory() as directory,
            ):
                fixture = OutcomeResumeFixture(Path(directory), with_closing=False)
                fixture.write(
                    fixture.outcome,
                    fixture.closing_outcome_text(achieved=True),
                )
                fixture.write(
                    fixture.second_outcome,
                    fixture.closing_outcome_text(second=True),
                )
                extra_text = fixture.closing_outcome_text(
                    achieved=achieved, owner="outcome-rerun"
                )
                if not achieved:
                    extra_text = extra_text.replace(fixture.effect, f"{extra}#EFF-01")
                fixture.write(extra, extra_text)
                fixture.commit("publish named outcomes and an unnamed rerun")

                outcomes = [fixture.outcome, fixture.second_outcome]
                effects = [] if achieved else [f"{extra}#EFF-01"]
                self.assertEqual(
                    (0, achieved, effects, 0),
                    fixture.said(outcomes=outcomes, accounting=False),
                )
                if not achieved:
                    self.assertIn(
                        f"resume/outcome: {extra}#EFF-01: an open effect of "
                        f"{fixture.sources[0]} from an outcome nobody named",
                        fixture.launch_refusal(outcomes=outcomes),
                    )


class CycleScopedReconcileTests(unittest.TestCase):
    """Resume reconciles the cycle's own refs; any other open finding is reported."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = OutcomeResumeFixture(Path(temporary.name))

    def test_an_open_finding_outside_the_cycle_does_not_block_resume(self):
        fixture = self.fixture
        fixture.write("docs/audits/foreign.md", REPORT.format(name="foreign.md"))
        fixture.write(
            "docs/audits/other-goal.md",
            iv_report("other-goal.md", "docs/impl-guides/another-goal.md"),
        )
        fixture.commit()
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(
            result["open_outside_cycle"],
            ["docs/audits/foreign.md#OP-01", "docs/audits/other-goal.md#IV-01"],
        )
        # The set that is open at HEAD: the cycle's own effect and the two outside.
        self.assertEqual(result["open_set_cardinality"], 3)
        self.assertIs(result["cycle_complete"], False)
        with self.assertRaisesRegex(
            subject.RoundCloseError, "current canonical open set"
        ):
            fixture.resume_with_open_set(frozenset())

    def test_a_foreign_finding_entering_mid_cycle_is_reported_not_refused(self):
        foreign = {
            "docs/audits/unrelated-source.md": REPORT.format(
                name="unrelated-source.md"
            ),
            "docs/audits/other-guide-verify.md": iv_report(
                "other-guide-verify.md", "docs/impl-guides/another-goal.md"
            ),
        }
        with tempfile.TemporaryDirectory() as directory:
            fixture = MidCycleEntryFixture(Path(directory), foreign)
            status, out, err = fixture.cli()
            machine, _ = fixture.resume()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        outside = [
            "docs/audits/other-guide-verify.md#IV-01",
            "docs/audits/unrelated-source.md#OP-01",
        ]
        self.assertEqual(result["open_outside_cycle"], outside)
        self.assertIsNone(result["stop_reason"])
        self.assertEqual(result["ledger_iteration"], 1)
        # Carried in the global set and never adopted as target work.
        self.assertLessEqual(frozenset(outside), machine.pointers.global_open_set)
        self.assertFalse(frozenset(outside) & machine.terminal_target_lineage)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_cycle_own_entering_non_iv_ref_still_needs_its_accounting(self):
        own = "docs/audits/own-outcome.md"
        text = iv_report("own-outcome.md", OutcomeResumeFixture.goal).replace(
            "IV-01", "EFF-01"
        )
        with tempfile.TemporaryDirectory() as directory:
            fixture = MidCycleEntryFixture(Path(directory), {own: text})
            status, complete, effects, _ = fixture.said()
            err = fixture.launch_refusal()
            # Unwrite O(1): the same entry is then an `observe` prospective row.
            fixture.ledger.write_text(
                fixture.ledger.read_text().replace(fixture.rows[-1] + "\n", "")
            )
            (
                fixture.root
                / subject.EVIDENCE_ROOT
                / "round-1"
                / "ledger-open-refs-1.json"
            ).unlink()
            fixture.commit("observation 1 not yet written")
            observed = drive(
                "observe",
                *("--root", str(fixture.root), "--ledger", str(fixture.ledger)),
                *("--iter", "1", "--delivery-round", "1", "--phase", "verify-complete"),
                *(
                    "--guide",
                    fixture.guide,
                    "--round-cost",
                    "1",
                    "--progress",
                    "measured",
                ),
                *("--gate", "none", "--terminator", "none"),
                *(
                    "--previous",
                    str(
                        fixture.root
                        / subject.EVIDENCE_ROOT
                        / "round-0"
                        / "ledger-open-refs-0.json"
                    ),
                ),
            )
        # An effect report of this Goal without an admission is a contradiction (R7),
        # and its effect stays open (R15).
        self.assertEqual((1, False), (status, complete))
        self.assertIn(f"{own}#EFF-01", effects)
        self.assertIn(
            f"entering subject needs explicit IV finding evidence: {own}#EFF-01",
            err,
        )
        self.assertEqual(untail(err.strip())[1], subject.NEXT_RESUME_OUTCOME)
        self.assertEqual(observed[0], 1)
        self.assertIn(own, observed[2])

    def test_an_entering_non_eff_ref_keeps_the_none_route(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs/audits").mkdir(parents=True)
            (root / "docs/audits/o.md").write_text(
                REPORT.format(name="o.md")  # an `OP-01` row
            )
            git(root, "init", "--quiet")
            git(root, "-c", "user.email=a@b", "-c", "user.name=a", "add", "--all")
            git(root, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "f")
            for ref, route in (
                ("docs/audits/o.md#OP-01", None),
                ("docs/audits/o.md#EFF-01", subject.NEXT_RESUME_OUTCOME),
            ):
                with self.assertRaises(subject.RoundCloseError) as raised:
                    subject._entering_accounting(None, root, frozenset({ref}), 1)
                self.assertEqual(untail(str(raised.exception))[1], route)

    def test_committed_free_text_terminators_still_replay(self):
        # The closed vocabulary binds what `observe` writes; a word outside it in a
        # row committed before is no stop.
        class FreeText(OutcomeResumeFixture):
            def commit(self, reason: str = "fixture update") -> str:
                self.ledger.write_text(
                    self.ledger.read_text().replace(
                        "| measured | none | none |",
                        "| measured | none | floor met (gate) |",
                    )
                )
                return super().commit(reason)

        with tempfile.TemporaryDirectory() as directory:
            fixture = FreeText(Path(directory), with_closing=False)
            free = fixture.cli(outcomes=[], accounting=False)
        with tempfile.TemporaryDirectory() as directory:
            fixture = OutcomeResumeFixture(Path(directory), with_closing=False)
            plain = fixture.cli(outcomes=[], accounting=False)
        self.assertEqual((0, ""), (plain[0], plain[2]))
        self.assertEqual(plain, free)

    def test_a_sibling_finding_the_guide_prose_names_stays_outside_the_cycle(self):
        # pragmatic v170 CR-01: a guide naming another cycle's EFF to keep it out
        # of scope does not make it a cycle source; only card `**Source:**` does.
        sibling = "docs/audits/sibling-outcome.md"
        text = REPORT.format(name="sibling-outcome.md").replace("OP-01", "EFF-01")

        class ProseNamingFixture(MidCycleEntryFixture):
            def write(self, path: str, body: str) -> None:
                if path == self.guide:
                    body = body.replace(
                        "\n## ",
                        f"\n\nOut of this target: `{sibling}#EFF-01`.\n\n## ",
                        1,
                    )
                super().write(path, body)

        with tempfile.TemporaryDirectory() as directory:
            fixture = ProseNamingFixture(Path(directory), {sibling: text})
            status, out, err = fixture.cli()
            rows = subject.render_progress(fixture.root, fixture.guide)["rows"]
        self.assertEqual((status, err), (0, ""))
        self.assertEqual(json.loads(out)["open_outside_cycle"], [f"{sibling}#EFF-01"])
        cycle_row = next(row for row in rows if row["level"] == "open — this cycle")
        # Only the closing outcome's own effect is this cycle's.
        self.assertEqual(cycle_row["done"], "1")

    def test_achieved_closing_outcomes_end_the_cycle_without_a_terminal(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        fixture = OutcomeResumeFixture(Path(temporary.name), with_closing=False)
        fixture.write(fixture.outcome, fixture.closing_outcome_text(achieved=True))
        fixture.write(fixture.second_outcome, fixture.closing_outcome_text(second=True))
        fixture.write("docs/audits/foreign.md", REPORT.format(name="foreign.md"))
        fixture.commit()
        status, out, err = fixture.cli(second=True, accounting=False)
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(result["phase"], "outcome")
        self.assertEqual(result["open_outside_cycle"], ["docs/audits/foreign.md#OP-01"])
        self.assertIs(result["cycle_complete"], True)
        self.assertEqual(
            result["next_action"],
            "cycle complete: clean verification chain and achieved closing outcomes",
        )
        fixture.write("docs/audits/extra.md", iv_report("extra.md", fixture.goal))
        fixture.commit()
        # An open IV of this Goal enters after the last row: the state names it.
        status, out, _ = fixture.cli(second=True, accounting=False)
        result = json.loads(out)
        self.assertEqual(
            (0, False, ["docs/audits/extra.md#IV-01"]),
            (status, result["cycle_complete"], result["open_historical_ivs"]),
        )
        self.assertIn(
            "current canonical open set",
            fixture.launch_refusal(second=True),
        )

    def test_an_open_below_floor_iv_of_the_cycle_does_not_block_cycle_complete(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            fixture = BelowFloorIvFixture(Path(directory), with_closing=False)
            fixture.write(fixture.outcome, fixture.closing_outcome_text(achieved=True))
            fixture.write(
                fixture.second_outcome, fixture.closing_outcome_text(second=True)
            )
            fixture.commit()
            status, out, err = fixture.cli(second=True, accounting=False)
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(
            (
                result["open_target_ivs"],
                result["open_below_floor_ivs"],
                result["open_outside_cycle"],
                result["cycle_complete"],
            ),
            ([], [fixture.iv], [], True),
        )
        self.assertTrue(result["next_action"].startswith("cycle complete:"))

    def test_an_iv_severity_cell_outside_the_three_classes_refuses_by_name(self):
        report = BelowFloorIvFixture.verification
        guard = report_preflight._guard()
        contract = subject._phase_contract()
        table = (
            "# Verification\n\n## Findings\n"
            "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|---|\n"
            "| IV-01 | Duplication | {} | holistic | `a.py` | p | r |\n"
        )
        self.assertEqual(
            (contract.FindingSeverity.MEDIUM,),
            tuple(
                row.severity
                for row in subject._verification_iv_severities(
                    contract, guard, table.format("⚠️ med."), report
                )
            ),
        )
        for cell in ("ℹ️ answered", "⚠️ high", ""):
            with (
                self.subTest(cell=cell),
                self.assertRaises(subject.RoundCloseError) as caught,
            ):
                subject._verification_iv_severities(
                    contract, guard, table.format(cell), report
                )
            self.assertEqual(
                f"resume: {report}#IV-01 Severity cell {cell!r} is not critical, "
                f"medium or low; {next_step()}",
                str(caught.exception),
            )

    def test_a_backlog_ref_closed_after_the_last_observation_does_not_block_resume(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            fixture = BacklogResumeFixture(Path(directory), with_closing=False)
            fixture.write(fixture.outcome, fixture.closing_outcome_text(achieved=True))
            fixture.write(
                fixture.second_outcome, fixture.closing_outcome_text(second=True)
            )
            fixture.commit()
            fixture.close_backlog()
            status, out, err = fixture.cli(second=True, accounting=False)
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(result["open_outside_cycle"], [])
        self.assertIs(result["cycle_complete"], True)
        self.assertTrue(result["next_action"].startswith("cycle complete:"))
        # The Goal condition exact-matches this printed form (`references/goal-loop.md`).
        self.assertIn(canonical_json({"cycle_complete": True})[1:-1], out)

    def test_an_observed_backlog_ref_still_open_is_listed_outside_the_cycle(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = BacklogResumeFixture(Path(directory))
            status, out, err = fixture.cli()
            self.assertEqual((status, err), (0, ""))
            result = json.loads(out)
            self.assertEqual(result["open_outside_cycle"], list(fixture.backlog))
            self.assertIs(result["cycle_complete"], False)
            # The cycle's own effect, missing from the open set, still refuses.
            with self.assertRaisesRegex(
                subject.RoundCloseError, "current canonical open set"
            ):
                fixture.resume_with_open_set(frozenset(fixture.backlog))

    def test_cycle_membership_attributes_source_rows_and_parent_cycle_iv_eff_refs(
        self,
    ):
        plan, goal = "docs/impl-guides/cycle-plan.md", self.fixture.goal

        def report(name: str, identity: str, parent: str, goal_doc: str = "") -> str:
            path = f"docs/audits/{name}.md"
            header = f"**Parent cycle:** `{parent}`\n" + (
                f"**Goal doc:** `{goal_doc}`\n" if goal_doc else ""
            )
            self.fixture.write(
                path,
                REPORT.format(name=f"{name}.md")
                .replace("OP-01", identity)
                .replace("*fixture*\n", f"*fixture*\n\n{header}", 1),
            )
            return f"{path}#{identity}"

        standalone = "none — standalone goal"
        own = [
            f"{self.fixture.sources[0]}#OP-01",
            report("cycle-verify", "IV-01", plan),
            report("cycle-outcome", "EFF-01", plan),
        ]
        foreign = [
            report("other-cycle", "IV-01", "docs/impl-guides/other-plan.md"),
            report("unrelated", "OP-01", plan),
        ]
        in_cycle = subject.cycle_membership(
            self.fixture.root, frozenset([self.fixture.sources[0]]), plan
        )
        self.assertEqual([in_cycle(ref) for ref in own], [True, True, True])
        self.assertEqual([in_cycle(ref) for ref in foreign], [False, False])
        # A standalone goal shares the Parent cycle sentinel: its Goal doc decides.
        mine = report("own-goal", "IV-01", standalone, goal)
        theirs = report("other-goal", "EFF-01", standalone, "docs/impl-guides/x.md")
        scoped = subject.cycle_membership(
            self.fixture.root, frozenset(), standalone, goal
        )
        self.assertEqual([scoped(mine), scoped(theirs)], [True, False])
        unscoped = subject.cycle_membership(self.fixture.root, frozenset(), standalone)
        self.assertEqual([unscoped(mine), unscoped(theirs)], [True, True])


class ClosingOutcomeOwnerReplayTests(unittest.TestCase):
    """The replay asks each owner identity to be fresh, not the three to be equal."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = WorkflowRouteFixture(Path(temporary.name))

    def test_distinct_workflow_labels_replay_in_both_roots(self):
        fixture = self.fixture
        status, out, err = fixture.cli()
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(
            (result["phase"], result["outcome_pending"]),
            ("outcome", [fixture.sources[1]]),
        )
        fixture.add_outcome(second=True)
        status, out, err = fixture.cli(second=True)
        self.assertEqual((status, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(
            (result["phase"], result["outcome_pending"]), ("effect plan", [])
        )

    def test_a_closing_verifications_identity_is_refused_in_any_position(self):
        fixture = self.fixture
        for position, donor in ROTATED:
            with self.subTest(position=position, donor=donor):
                fixture.set_identities(
                    fixture.outcome,
                    {**FRESH, position: fixture.identities("verification")[donor]},
                )
                self.assertEqual(1, fixture.said()[0])
                self.assertEqual(REFUSED_AS_REUSED, fixture.launch_refusal())

    def test_an_earlier_outcomes_identity_is_refused_in_any_position(self):
        fixture = self.fixture
        fixture.add_outcome(second=True)
        for position, donor in ROTATED:
            with self.subTest(position=position, donor=donor):
                fixture.set_identities(
                    fixture.second_outcome,
                    {**FRESH, position: fixture.identities("outcome-first")[donor]},
                )
                self.assertEqual(1, fixture.said(second=True)[0])
                self.assertEqual(REFUSED_AS_REUSED, fixture.launch_refusal(second=True))

    def test_a_blank_execution_or_verdict_owner_is_never_fresh(self):
        fixture = self.fixture
        for field in ("execution_owner", "verdict_owner"):
            with self.subTest(field=field):
                fixture.set_identities(fixture.outcome, {**FRESH, field: ""})
                self.assertEqual(1, fixture.said()[0])
                self.assertEqual(REFUSED_AS_INVALID, fixture.launch_refusal())


class ClosingOutcomeOwnerPreflightTests(unittest.TestCase):
    """A closing draft is refused for a reused owner while the report is still editable.

    The tests share one committed history and only read it; a test that needs another
    commit builds its own fixture.
    """

    @classmethod
    def setUpClass(cls) -> None:
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.fixture = WorkflowRouteFixture(Path(temporary.name))

    def errors(
        self,
        draft: str,
        path: str = DRAFT_PATH,
        fixture: OutcomeResumeFixture | None = None,
    ) -> list[str]:
        return report_preflight.draft_errors(
            draft,
            artifact_path=path,
            role="outcome",
            root=(fixture or self.fixture).root,
        )

    def test_a_closing_draft_reusing_its_verifications_owner_is_refused(self):
        fixture = self.fixture
        holder = f"closing verification {fixture.verification}"
        self.assertEqual(
            self.errors(fixture.draft_text(owner="verification")),
            [
                refusal(field, fixture.identities("verification")[field], holder)
                for field in IDENTITY_FIELDS
            ],
        )
        for position, donor in ROTATED:
            with self.subTest(position=position, donor=donor):
                value = fixture.identities("verification")[donor]
                draft = with_identity(
                    fixture.draft_text(owner="fresh"), position, value
                )
                self.assertEqual(self.errors(draft), [refusal(position, value, holder)])

    def test_a_closing_draft_with_fresh_owner_labels_is_admitted(self):
        fixture = self.fixture
        draft = fixture.draft_text(owner="fresh")
        self.assertEqual(self.errors(draft), [])
        for field in IDENTITY_FIELDS:
            draft = with_identity(draft, field, "fresh-terminal-owner")
        self.assertEqual(self.errors(draft), [])

    def test_a_closing_draft_cannot_reuse_an_earlier_verifications_owner(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = WorkflowRouteFixture(Path(directory), with_closing=False)
            later = "docs/impl-guides/first-guide-verify-report-20260101-1250.md"
            original = (fixture.root / fixture.verification).read_text()
            fixture.write(
                later,
                original.replace(
                    fixture.admission("verification"),
                    fixture.admission("remeasurement"),
                ).replace("`none`", f"`{fixture.verification}`"),
            )
            fixture.commit("independent same-attempt remeasurement")
            draft = fixture.draft_text(owner="verification").replace(
                fixture.verification, later
            )
            errors = self.errors(draft, fixture.second_outcome, fixture)
            self.assertTrue(
                any(
                    f"used by verification {fixture.verification}" in err
                    for err in errors
                ),
                errors,
            )

    def test_a_closing_draft_reusing_a_committed_outcomes_owner_is_refused(self):
        fixture = self.fixture
        holder = f"closing outcome {fixture.outcome}"
        self.assertEqual(
            self.errors(fixture.draft_text(owner="outcome-first")),
            [
                refusal(field, fixture.identities("outcome-first")[field], holder)
                for field in IDENTITY_FIELDS
            ],
        )

    def test_a_committed_outcome_is_not_its_own_earlier_user(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = WorkflowRouteFixture(Path(directory))
            fixture.add_outcome(second=True)
            draft = fixture.draft_text(owner="outcome-second")
            self.assertEqual(self.errors(draft, fixture.second_outcome, fixture), [])
            holder = f"closing outcome {fixture.second_outcome}"
            self.assertEqual(
                self.errors(draft, DRAFT_PATH, fixture),
                [
                    refusal(field, fixture.identities("outcome-second")[field], holder)
                    for field in IDENTITY_FIELDS
                ],
            )

    def test_the_preflight_command_applies_the_same_rule(self):
        fixture = self.fixture
        draft = fixture.root / ".git" / "draft.md"
        holder = f"closing verification {fixture.verification}"
        for owner, expected_status in (("verification", 1), ("fresh", 0)):
            with self.subTest(owner=owner):
                draft.write_text(fixture.draft_text(owner=owner))
                status, out, err = drive(
                    "preflight",
                    "--role",
                    "outcome",
                    "--root",
                    str(fixture.root),
                    "--draft",
                    str(draft),
                    "--artifact-path",
                    DRAFT_PATH,
                )
                report = json.loads(out)
                self.assertEqual(
                    (status, err, report["errors"], report["mechanically_valid"]),
                    (
                        expected_status,
                        "",
                        [
                            refusal(field, fixture.identities(owner)[field], holder)
                            for field in IDENTITY_FIELDS
                        ]
                        if expected_status
                        else [],
                        expected_status == 0,
                    ),
                )

    def test_preflight_refuses_a_missing_implementation_report_finding(self):
        fixture = self.fixture
        ref = f"{fixture.impl}#IV-01"
        text = fixture.draft_text(owner="fresh")
        row = next(
            line
            for line in text.splitlines()
            if line.startswith(f"| `{fixture.refs[1]}`")
        )
        draft = fixture.root / ".git" / "draft.md"
        draft.write_text(
            text.replace(row, f"{row}\n{row.replace(fixture.refs[1], ref)}", 1)
        )
        status, out, err = drive(
            "preflight",
            "--role",
            "outcome",
            "--root",
            str(fixture.root),
            "--draft",
            str(draft),
            "--artifact-path",
            DRAFT_PATH,
        )
        self.assertEqual(
            (1, [ref]),
            (
                status,
                [reason.partition(": ")[0] for reason in json.loads(out)["errors"]],
            ),
            err,
        )

    def test_a_head_that_cannot_be_read_is_an_error_not_a_pass(self):
        unreadable = "closing outcome owner freshness cannot be checked: "
        fixture = self.fixture
        draft = fixture.draft_text(owner="fresh")
        payload, _ = report_preflight.admission_payload(draft)
        missing = "docs/impl-guides/missing-verify-report-20260101-1100.md"
        self.assertEqual(
            subject.closing_outcome_owner_errors(
                fixture.root,
                draft.replace(fixture.verification, missing),
                payload,
                DRAFT_PATH,
            ),
            [
                f"{unreadable}artifact path '{missing}' resolves to 0 files; {next_step()}"
            ],
        )
        with tempfile.TemporaryDirectory() as directory:
            private = WorkflowRouteFixture(Path(directory))
            report = private.root / private.verification
            report.write_text(
                report.read_text().replace(
                    "## Protected independent admission", "## Unadmitted claim"
                )
            )
            private.commit("withdraw the closing verification's admission")
            self.assertEqual(
                self.errors(draft, fixture=private),
                [
                    f"{unreadable}closing verification admission is missing; "
                    f"{next_step()}"
                ],
            )

    def test_only_a_closing_outcome_is_judged_for_owner_freshness(self):
        fixture = self.fixture
        draft = fixture.draft_text(owner="verification")
        payload, _ = report_preflight.admission_payload(draft)
        scoped = draft.replace("**Mode:** closing", "**Mode:** scoped")
        self.assertEqual(
            (
                subject.closing_outcome_owner_errors(
                    fixture.root, scoped, payload, DRAFT_PATH
                ),
                len(
                    subject.closing_outcome_owner_errors(
                        fixture.root, draft, payload, DRAFT_PATH
                    )
                ),
            ),
            ([], len(IDENTITY_FIELDS)),
        )

    def test_without_a_root_the_draft_is_not_judged_for_owner_freshness(self):
        fixture = self.fixture
        reused, fresh = (
            report_preflight.draft_errors(
                fixture.draft_text(owner=owner),
                artifact_path=DRAFT_PATH,
                role="outcome",
            )
            for owner in ("verification", "fresh")
        )
        self.assertEqual(reused, fresh)


class LaunchIdentityReaderTests(unittest.TestCase):
    """The one rule the replay and the draft preflight share, read without a repository."""

    def test_only_named_non_blank_string_identities_are_read(self):
        def receipt(**fields):
            return json.dumps({"direct_launch_receipt": fields})

        for payload, expected in (
            (
                receipt(no_history_run_id="a", execution_owner="b", verdict_owner="c"),
                {
                    "no_history_run_id": "a",
                    "execution_owner": "b",
                    "verdict_owner": "c",
                },
            ),
            (
                receipt(no_history_run_id="a", execution_owner="", verdict_owner="  "),
                {"no_history_run_id": "a"},
            ),
            (receipt(no_history_run_id=7, execution_owner=None), {}),
            (json.dumps({"direct_launch_receipt": ["a"]}), {}),
            (json.dumps({"schema": "no receipt"}), {}),
            (json.dumps(["not an object"]), {}),
            ("not json", {}),
        ):
            with self.subTest(payload=payload):
                self.assertEqual(report_preflight.launch_identities(payload), expected)

    def test_an_absent_or_used_identity_is_unfresh_and_equal_values_are_not(self):
        self.assertEqual(report_preflight.OWNER_IDENTITY_FIELDS, IDENTITY_FIELDS)
        one_value = dict.fromkeys(IDENTITY_FIELDS, "a")
        distinct = {
            "no_history_run_id": "a",
            "execution_owner": "b",
            "verdict_owner": "c",
        }
        for identities, used, expected in (
            (one_value, set(), []),
            (distinct, set(), []),
            (one_value, {"a"}, list(IDENTITY_FIELDS)),
            (distinct, {"b"}, ["execution_owner"]),
            ({"no_history_run_id": "a"}, set(), ["execution_owner", "verdict_owner"]),
            ({}, {"a"}, list(IDENTITY_FIELDS)),
        ):
            with self.subTest(identities=identities, used=used):
                self.assertEqual(
                    report_preflight.unfresh_launch_identities(identities, used),
                    expected,
                )


class InlineLandedReReadTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.fixture = OutcomeResumeFixture(
            Path(self.temporary.name), with_closing=False
        )

    def test_an_extra_measurement_is_refused_only_for_a_foreign_report(self):
        """R1a: a draft may not measure a foreign finding; history ignores it."""
        first, second = OutcomeResumeFixture.sources
        own = OutcomeResumeFixture.verification
        foreign = "docs/impl-guides/foreign-guide-verify-report-20260101-1100.md"
        row = (
            "| `{}` | achieved | product marker | absent | present | "
            "independent fixture read |"
        )
        for extra, refused in (
            (f"{first}#OP-02", False),
            (f"{second}#OP-02", False),
            (f"{own}#IV-07", False),
            (f"{foreign}#IV-07", True),
        ):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as directory:
                fixture = OutcomeResumeFixture(Path(directory), with_closing=False)
                first_row = row.format(f"{first}#OP-01")
                text = fixture.closing_outcome_text(achieved=True).replace(
                    first_row, f"{first_row}\n{row.format(extra)}", 1
                )
                text += MET_CRITERIA
                reasons = cycle_fold.draft_refusals(fixture.root, fixture.outcome, text)
                self.assertEqual(
                    [extra] if refused else [],
                    [reason.partition(": ")[0] for reason in reasons],
                )
                fixture.write(fixture.outcome, text)
                fixture.commit("publish first achieved closing outcome")
                fixture.write(
                    fixture.second_outcome, fixture.closing_outcome_text(second=True)
                )
                fixture.commit("publish second achieved closing outcome")
                self.assertEqual(
                    (0, True, [], 0), fixture.said(second=True, accounting=False)
                )
                _, summary = fixture.resume(second=True)
                self.assertEqual([], summary["outcome_pending"])

    def test_a_second_finding_table_is_read_as_measurements_only_when_it_is_one(self):
        """A controls table beside the measurements is another table, in either order."""
        source = OutcomeResumeFixture.sources[0]
        head = (
            "| Finding | Class | Observable | Value at emission | Value now | "
            "Read how |\n|---|---|---|---|---|---|\n"
        )
        row = (
            f"| `{source}#OP-01` | achieved | product marker | absent | present | "
            "independent fixture read |\n"
        )
        controls = (
            "| Finding | Why an empty reading could mislead | Control run now | "
            f"Result |\n|---|---|---|---|\n| `{source}#OP-01` | a missing file | "
            "planted marker | found |\n"
        )
        renamed = head.replace("Class", "Verdict") + row

        def refused(reason: str) -> tuple[int, str]:
            return 1, f"round close blocked: resume/outcome{reason}; {next_step()}\n"

        changed = refused("-measurements: repeated register header changes its schema")
        cases = (
            (
                "controls after",
                f"{head}{row}\n### Controls\n\n{controls}",
                (0, ""),
                True,
            ),
            ("controls before", f"{controls}\n{head}{row}", (0, ""), True),
            ("changed schema", f"{head}{row}\n### Again\n\n{renamed}", changed, False),
            (
                "duplicate measurement",
                f"{head}{row}\n### Again\n\n{head}{row}",
                refused(": duplicate measured finding"),
                True,
            ),
            (
                "missing measurement",
                f"{head}\n### Controls\n\n{controls}",
                (1, owed_refusal(source)),
                False,
            ),
        )
        for name, tables, expected, measured in cases:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                fixture = OutcomeResumeFixture(Path(directory), with_closing=False)
                text = fixture.closing_outcome_text(achieved=True)
                self.assertEqual(1, text.count(head + row))
                fixture.write(fixture.outcome, text.replace(head + row, tables))
                fixture.commit("publish first achieved closing outcome")
                fixture.write(
                    fixture.second_outcome, fixture.closing_outcome_text(second=True)
                )
                fixture.commit("publish second achieved closing outcome")
                # R1: what no row calls achieved, or no table can be read, is owed.
                self.assertEqual(
                    (0, measured, [], 0), fixture.said(second=True, accounting=False)
                )
                if expected != (0, ""):
                    self.assertEqual(
                        expected[1],
                        fixture.launch_refusal(second=True),
                    )

    def test_an_outcome_past_the_drained_queue_is_refused_by_name(self):
        fixture = self.fixture
        fixture.write(
            fixture.outcome,
            fixture.closing_outcome_text(achieved=True),
        )
        fixture.commit("publish first achieved closing outcome")
        fixture.write(
            fixture.second_outcome,
            fixture.closing_outcome_text(second=True),
        )
        fixture.commit("publish second achieved closing outcome")
        third = "docs/audits/outcome-review-landed-20260101-1400.md"
        third_text = fixture.closing_outcome_text(second=True, owner="third").replace(
            fixture.sources[1], "docs/audits/landed.md"
        )
        fixture.write("docs/audits/landed.md", REPORT.format(name="landed.md"))
        fixture.write(third, third_text)
        fixture.commit("publish unqueued closing outcome")

        outcomes = [fixture.outcome, fixture.second_outcome, third]
        status, out, err = fixture.cli(outcomes=outcomes, accounting=False)
        self.assertEqual(
            (0, True, True), (status, json.loads(out)["cycle_complete"], third in err)
        )
        self.assertEqual(
            fixture.launch_refusal(outcomes=outcomes),
            "round close blocked: resume/outcome: no queued root or effect source "
            f"is left for {third}; omit it from --outcome; "
            + next_step(subject.NEXT_RESUME_OUTCOME)
            + "\n",
        )


class LandedBeforeCycleFixture(OutcomeResumeFixture):
    """The first root also holds OP-02, landed by an operator row before the cycle."""

    def write(self, path: str, text: str) -> None:
        if path == self.goal:
            git(self.root, "commit", "--allow-empty", "-qm", "direct delivery of OP-02")
            delivery = git(self.root, "rev-parse", "HEAD")
            super().write(
                "docs/audits/operator-decisions-20251231-1200.md",
                decision_report(f"{self.sources[0]}#OP-02", delivery),
            )
        if path == self.sources[0]:
            text = text.replace(
                "| OP-01 | medium | src/a.py | a defect | fix it |\n",
                "| OP-01 | medium | src/a.py | a defect | fix it |\n"
                "| OP-02 | medium | src/b.py | a defect | fix it |\n",
            ).replace("- Scope: `OP-01`", "- Scope: `OP-01`, `OP-02`")
            text = text.replace(
                f'| `{path}#OP-01` | a marker | `python3 -c "print(1)"` | absent |\n',
                f'| `{path}#OP-01` | a marker | `python3 -c "print(1)"` | absent |\n'
                f'| `{path}#OP-02` | a marker | `python3 -c "print(1)"` | absent |\n',
            )
        super().write(path, text)


class LandedOutsideLineageClosingTests(unittest.TestCase):
    """A `landed` row closed outside the cycle is excluded at closing, not re-read (v103)."""

    def test_a_landed_row_of_a_root_is_an_extra_measurement(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = LandedBeforeCycleFixture(Path(directory), with_closing=False)
            landed = f"{fixture.sources[0]}#OP-02"
            first_row = (
                f"| `{fixture.sources[0]}#OP-01` | achieved | product marker | absent | "
                "present | independent fixture read |"
            )
            extra_row = (
                f"| `{landed}` | achieved | product marker | absent | "
                "present | independent fixture read |"
            )
            fixture.write(
                fixture.outcome,
                fixture.closing_outcome_text(achieved=True).replace(
                    first_row, f"{first_row}\n{extra_row}", 1
                ),
            )
            fixture.commit("publish closing outcome re-reading the landed row")
            fixture.write(
                fixture.second_outcome, fixture.closing_outcome_text(second=True)
            )
            fixture.commit("publish second achieved closing outcome")
            options = {"second": True, "accounting": False}
            self.assertEqual((0, True, [], 0), fixture.said(**options))
            _, summary = fixture.resume(second=True)
            self.assertEqual([], summary["outcome_pending"])

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_skill_excludes_that_row_at_closing(self):
        skill = Path(__file__).resolve().parents[1] / "outcome-review" / "SKILL.md"
        bullet = next(
            block
            for block in skill.read_text().split("\n- ")
            if block.startswith("**A finding closed by an operator `rejected`")
        )
        self.assertIn(
            "refuses a finding of any other report, so exclude its `landed` row.",
            " ".join(bullet.split()),
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_inline_repair_only_requires_closing_measurements_for_this_cycle(self):
        reference = (
            Path(__file__).resolve().parents[1] / "references" / "inline-repair.md"
        )
        rule = (
            reference.read_text().split("- **Independence.**", 1)[1].split("\n- ", 1)[0]
        )
        self.assertEqual(
            "The orchestrator never marks a card `verified`. A fresh independent verification "
            "re-measures each card whose declared scope the commit touched, and the closing outcome "
            "re-reads every inline `landed` row for a finding of this cycle. For a finding of another "
            "report, its decision row closes it and the closing outcome does not measure it. An inline "
            "repair committed after the last closing outcome owes one closing-outcome pass over its "
            "row before the cycle completes if its finding belongs to this cycle.",
            " ".join(rule.split()),
        )


class DecidedInCycleFixture(OutcomeResumeFixture):
    """The first root also plans OP-02, whose card stays `partial` until a decision.

    ``decisions`` maps each decision report committed with O(1) to the word closing
    OP-02; ``confirmed`` fills their `Confirmed by` cell. With none, OP-02 stays open.
    """

    def __init__(
        self,
        root: Path,
        decisions: tuple[str, ...],
        *,
        confirmed: str = "operator, fixture session",
    ) -> None:
        self.decisions = decisions
        self.confirmed = confirmed
        super().__init__(root, with_closing=False)

    @property
    def decided(self) -> str:
        return f"{self.sources[0]}#OP-02"

    @property
    def refs(self) -> tuple[str, ...]:
        return (*super().refs, self.decided)

    def write(self, path: str, text: str) -> None:
        card = f"`{self.guide}#IMPL-3`"
        if path == self.sources[0]:
            finding = "| OP-01 | medium | src/a.py | a defect | fix it |\n"
            effect = (
                f'| `{path}#OP-01` | a marker | `python3 -c "print(1)"` | absent |\n'
            )
            text = (
                text.replace(finding, finding + finding.replace("OP-01", "OP-02"))
                .replace(effect, effect + effect.replace("OP-01", "OP-02"))
                .replace("- Scope: `OP-01`", "- Scope: `OP-01`, `OP-02`")
            )
        elif path == self.guide:
            text = text.replace(
                "\n## Handoff",
                f"\n### IMPL-3: Product 3\n\n**Source:** `{self.decided}`\n"
                "\n#### Scope\n- Files: `src/third.py`\n\n## Handoff",
            )
        elif path in {self.impl, self.verification}:
            word = "implemented" if path == self.impl else "verified"
            row = next(
                line
                for line in text.splitlines()
                if line.startswith(f"| `{self.guide}#IMPL-2` | {word}")
            )
            third = row.replace("IMPL-2", "IMPL-3").replace("verified", "partial")
            text = text.replace(row, f"{row}\n{third}")
            text = text.replace(
                f"`{self.guide}#IMPL-2`\n- State",
                f"`{self.guide}#IMPL-2`, {card}\n- State",
            )
        super().write(path, text)

    def decision(self, word: str, index: int = 0) -> None:
        head = git(self.root, "rev-parse", "HEAD")
        text = decision_report(self.decided, head, word=word).replace(
            "operator, fixture session", self.confirmed
        )
        if word == "discharged":
            text = (
                text.replace("Revisit when |", "Revisit when | Convergence evidence |")
                .replace("|---|---|---|---|---|", "|---|---|---|---|---|---|")
                .replace("turns again |", f"turns again | `{self.guide}#IMPL-3` |")
            )
        self.write(f"docs/audits/operator-decisions-20260101-113{index}.md", text)

    def observation(
        self, number: int, delivery: int, opened: set[str], left: set[str]
    ) -> None:
        if number == 1:
            for index, word in enumerate(self.decisions):
                self.decision(word, index)
            if not self.decisions:
                opened, left = {self.decided}, left - {self.decided}
        super().observation(number, delivery, opened, left)

    def measuring(self, measured: tuple[str, ...]) -> str:
        """The first root's achieved closing outcome, measuring ``measured``."""
        row = (
            "| `{}` | achieved | product marker | absent | present | "
            "independent fixture read |\n"
        )
        text = self.closing_outcome_text(achieved=True) + MET_CRITERIA
        only = row.format(self.refs[0])
        assert text.count(only) == 1
        return text.replace(only, "".join(map(row.format, measured)))

    def close(self, text: str) -> dict:
        """The state once ``text`` and the second root's outcome are committed."""
        self.write(self.outcome, text)
        self.write(self.second_outcome, self.closing_outcome_text(second=True))
        self.commit("publish both achieved closing outcomes")
        _, out, err = self.cli(second=True, accounting=False)
        assert out, err
        return json.loads(out)


class DecidedInCycleClosingTests(unittest.TestCase):
    """The decision word says whether a closing outcome owes a finding's measurement."""

    first, decided = (f"{OutcomeResumeFixture.sources[0]}#OP-0{n}" for n in (1, 2))

    def read(self, decisions, measured, **options) -> tuple[list[str], list[str], bool]:
        """The refs the draft names, the refs the committed copy owes, completeness."""
        with tempfile.TemporaryDirectory() as directory:
            fixture = DecidedInCycleFixture(Path(directory), decisions, **options)
            text = fixture.measuring(measured)
            reasons = cycle_fold.draft_refusals(fixture.root, fixture.outcome, text)
            state = fixture.close(text)
        return (
            [reason.partition(": ")[0] for reason in reasons],
            [
                entry.partition(": ")[0]
                for entry in state["owed"]
                if "no closing outcome" in entry
            ],
            state["cycle_complete"],
        )

    def test_only_a_rejected_finding_may_stay_unmeasured(self):
        """The draft is refused for a missing measurement exactly when the committed
        copy leaves something owed."""
        first, decided = self.first, self.decided
        other = f"{OutcomeResumeFixture.sources[1]}#OP-01"
        for decisions, measured, missing in (
            (("rejected",), (first,), []),
            (("rejected",), (first, decided), []),
            (("rejected",), (first, other), []),
            (("rejected",), (decided,), [first]),
            (("landed",), (first,), [decided]),
            (("landed",), (first, decided), []),
            (("discharged",), (first,), [decided]),
            (("discharged",), (first, decided), []),
            (("rejected", "landed"), (first,), []),
        ):
            with self.subTest(decisions=decisions, measured=measured):
                self.assertEqual(
                    (missing, missing, not missing), self.read(decisions, measured)
                )

    def test_a_repeated_measurement_is_refused_on_the_draft_only(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = DecidedInCycleFixture(Path(directory), ("rejected",))
            text = fixture.measuring((self.first, self.first))
            reasons = cycle_fold.draft_refusals(fixture.root, fixture.outcome, text)
            state = fixture.close(text)
        self.assertEqual(
            ([fixture.outcome], True),
            (
                [reason.partition(": ")[0] for reason in reasons],
                state["cycle_complete"],
            ),
        )

    def test_an_undecided_or_unconfirmed_finding_never_closes_unmeasured(self):
        for decisions, confirmed in (((), "operator"), (("rejected",), " ")):
            with self.subTest(decisions=decisions):
                drafted, owed, complete = self.read(
                    decisions, (self.first,), confirmed=confirmed
                )
                self.assertEqual(([self.decided], False), (drafted, complete))
                self.assertIn(self.decided, owed)

    def test_a_draft_whose_every_finding_an_effect_names_passes(self):
        """Read as `not read`, named by an EFF: measured, so nothing is missing."""
        with tempfile.TemporaryDirectory() as directory:
            fixture = OutcomeResumeFixture(Path(directory), with_closing=False)
            self.assertEqual(
                [],
                cycle_fold.draft_refusals(
                    fixture.root,
                    fixture.outcome,
                    fixture.closing_outcome_text() + MET_CRITERIA,
                ),
            )

    def test_a_row_read_as_nothing_without_an_effect_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = DecidedInCycleFixture(Path(directory), ("landed",))
            text = fixture.measuring((self.first, self.decided)).replace(
                "| achieved |", "| not read |"
            )
            reasons = cycle_fold.draft_refusals(fixture.root, fixture.outcome, text)
            state = fixture.close(text)
        missing = [self.first, self.decided]
        self.assertEqual(
            (missing, missing),
            tuple(
                [x.partition(": ")[0] for x in entries if "no closing outcome" in x]
                for entries in (reasons, state["owed"])
            ),
        )

    def test_the_preflight_command_names_the_finding_left_out(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = DecidedInCycleFixture(Path(directory), ("landed",))
            draft = fixture.root / ".git/draft.md"
            draft.write_text(fixture.measuring((self.first,)))
            status, out, _ = drive(
                *("preflight", "--role", "outcome", "--root", str(fixture.root)),
                *("--artifact-path", fixture.outcome, "--draft", str(draft)),
            )
        self.assertEqual(1, status)
        self.assertTrue(
            any(
                error.startswith(f"{self.decided}: no closing outcome")
                for error in json.loads(out)["errors"]
            )
        )

    def test_the_waiting_hand_backs_observe_writes_success(self):
        """A rejected finding with no measurement keeps no cycle from success."""
        with tempfile.TemporaryDirectory() as directory:
            fixture = DecidedInCycleFixture(Path(directory), ("rejected",))
            fixture.close(fixture.measuring((self.first,)))
            ledger = fixture.root / "cycle-ledger-fixture.md"
            git(fixture.root, "mv", str(fixture.ledger), str(ledger))
            fixture.ledger = ledger
            stages = fixture.root / "cycle-stages-fixture.md"
            stages.write_text(
                "**Cycle plan:** `none — standalone goal`\n\n"
                + subject.STAGE_TABLE
                + "\n"
            )
            fixture.commit("retain stages")
            previous = subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-1.json"
            status, out, err = drive(
                *("observe", "--root", str(fixture.root)),
                *("--ledger", str(fixture.ledger), "--guide", fixture.guide),
                *("--iter", "2", "--delivery-round", "1", "--phase", "outcome"),
                *("--round-cost", "1", "--progress", "measured", "--gate", "PASS"),
                *("--terminator", "success"),
                *("--previous", str(fixture.root / previous)),
                *("--outcome", fixture.outcome, "--outcome", fixture.second_outcome),
            )
            row = fixture.ledger.read_text().partition("| 2 |")[2].split("\n")[0]
            self.assertEqual(0, status, err)
            result = json.loads(out)
            self.assertEqual("appended", result["stage_row"]["stages"]["state"])
            paths = (fixture.ledger, stages, Path(result["snapshot"]))
            subprocess.run(
                result["commit_command"], shell=True, check=True, capture_output=True
            )
            self.assertEqual(
                {
                    path.resolve().relative_to(fixture.root.resolve()).as_posix()
                    for path in paths
                },
                set(
                    git(
                        fixture.root,
                        "diff-tree",
                        "--no-commit-id",
                        "--name-only",
                        "-r",
                        "HEAD",
                    ).splitlines()
                ),
            )
        self.assertEqual("success", row.split("|")[-2].strip())

    def test_a_rejection_after_its_outcome_excuses_nothing(self):
        for same_commit, owed in ((False, [self.decided]), (True, [])):
            with (
                self.subTest(same_commit=same_commit),
                tempfile.TemporaryDirectory() as directory,
            ):
                fixture = DecidedInCycleFixture(Path(directory), ())
                fixture.write(fixture.outcome, fixture.measuring((self.first,)))
                if not same_commit:
                    fixture.commit("publish the outcome before the decision")
                fixture.decision("rejected")
                fixture.commit("an operator rejects OP-02")
                state = fixture.close((fixture.root / fixture.outcome).read_text())
                self.assertEqual(
                    owed,
                    [
                        entry.partition(": ")[0]
                        for entry in state["owed"]
                        if "no closing outcome" in entry
                    ],
                )

    def test_a_draft_without_the_closing_mode_is_refused_only_while_owed(self):
        closing = "**Mode:** closing\n"
        for line, anchored in (("", True), ("**Mode:** scoped\n", True), ("", False)):
            with (
                self.subTest(line=line, anchored=anchored),
                tempfile.TemporaryDirectory() as directory,
            ):
                fixture = DecidedInCycleFixture(Path(directory), ("rejected",))
                text = fixture.measuring((self.first,)).replace(closing, line)
                if not anchored:
                    text = re.sub(r"\*\*Closing report:\*\*.*\n", "", text)
                reasons = cycle_fold.draft_refusals(fixture.root, fixture.outcome, text)
                state = fixture.close(text)
                owed = [
                    entry.partition(": ")[0]
                    for entry in state["owed"]
                    if "no closing outcome" in entry
                ]
                self.assertEqual(
                    ([identity(self.first)], [identity(self.first)], False),
                    (
                        [reason.partition(": ")[0] for reason in reasons],
                        owed,
                        state["cycle_complete"],
                    ),
                )
                self.assertTrue(closing.strip() in reasons[0])
                # Once a closing outcome measures it, the same draft owes nothing.
                fixture.write(DRAFT_PATH, fixture.measuring((self.first,)))
                fixture.commit("measure the first root")
                self.assertEqual(
                    [], cycle_fold.draft_refusals(fixture.root, fixture.outcome, text)
                )

    def test_a_row_not_achieved_on_a_finding_nobody_owes_needs_an_effect(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = DecidedInCycleFixture(Path(directory), ("rejected",))
            text = fixture.measuring((self.first, self.decided))
            row = next(
                line
                for line in text.splitlines()
                if line.startswith(f"| `{self.decided}`")
            )
            reasons = cycle_fold.draft_refusals(
                fixture.root,
                fixture.outcome,
                text.replace(row, row.replace("achieved", "not read")),
            )
        self.assertEqual(
            [identity(self.decided)], [r.partition(": ")[0] for r in reasons]
        )

    def test_a_draft_at_a_head_its_source_is_not_measured_at_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = OutcomeResumeFixture(Path(directory), with_closing=False)
            text = fixture.closing_outcome_text(achieved=True) + MET_CRITERIA
            later = "docs/impl-guides/first-guide-verify-report-20260101-1400.md"
            again = (
                (fixture.root / fixture.verification)
                .read_text()
                .replace(fixture.admission("verification"), fixture.admission("second"))
                .replace("head:** `none", f"head:** `{fixture.verification}")
                .replace(
                    f"{fixture.impl}`, `none",
                    f"{fixture.impl}`, `{fixture.verification}",
                )
            )
            fixture.write(later, again)
            fixture.commit("measure it again")
            reasons = cycle_fold.draft_refusals(fixture.root, fixture.outcome, text)
        self.assertEqual(
            [identity(fixture.sources[0])], [r.partition(": ")[0] for r in reasons]
        )


if __name__ == "__main__":
    unittest.main()
