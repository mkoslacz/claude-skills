"""Committed closing effects must not rewrite the observation that preceded them.

A closing outcome's launch identities must each be fresh, in the replay and in the
preflight of its draft.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tests.test_round_close import LEDGER, REPORT, decision_report, drive, git
from tools import report_preflight
from tools import round_close as subject
from tools.protected_runtime_record import canonical_json
from tools.refusal_route import next_step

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


def refusal(field: str, value: str, holder: str) -> str:
    """The draft preflight's refusal of one reused identity, naming who holds it."""
    return f"outcome needs a fresh independent owner: {field} {value!r} is already used by {holder}"


class OutcomeResumeFixture:
    """Small real Git history with two roots and a protected, unavailable effect."""

    guide = "docs/impl-guides/first-guide.md"
    goal = "docs/impl-guides/first-guide-goal.md"
    impl = "docs/impl-guides/first-guide-impl-report-20260101-1000.md"
    verification = "docs/impl-guides/first-guide-verify-report-20260101-1100.md"
    sources = ("docs/audits/source.md", "docs/audits/second.md")
    outcome = "docs/audits/outcome-review-source-20260101-1200.md"
    second_outcome = "docs/audits/outcome-review-second-20260101-1300.md"

    def __init__(
        self, root: Path, *, scoped: str | None = None, with_closing: bool = True
    ) -> None:
        self.root = root
        self.ledger = root / "ledger.md"
        git(root, "init", "--quiet")
        git(root, "config", "user.email", "outcome@example.invalid")
        git(root, "config", "user.name", "Outcome fixture")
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
            ),
        )
        self.scoped_outcome: str | None = None
        self.scoped_achieved = scoped == "achieved"
        if scoped is not None:
            self.verification_commit = self.commit("clean implementation verification")
            self.add_scoped_outcome(achieved=self.scoped_achieved)
            opened = (
                set() if self.scoped_achieved else {f"{self.scoped_outcome}#EFF-01"}
            )
            self.observation(1, 1, opened, set(self.refs), target_subset=set())
        else:
            self.observation(1, 1, set(), set(self.refs))
        self.observation_head = self.commit(
            "clean verification and authentic empty observation"
        )
        self.historical_bytes = self.ledger.read_bytes()
        if with_closing:
            self.add_outcome()
        else:
            scoped_row = self.scoped_accounting_row()
            self.accounting = {
                "schema": "outcome-entering-ref-accounting-v1",
                "rows": [scoped_row] if scoped_row is not None else [],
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
            "**Cycle plan:** `none — standalone goal`\n\n"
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
        reuse_scoped: bool = False,
    ) -> str:
        """A protected closing outcome's bytes; ``owner`` names the launch that admitted it.

        The second root's outcome is always achieved; ``achieved`` makes the first one
        achieved too, so it emits no effect.
        """
        source = self.sources[1] if second else self.sources[0]
        achieved = achieved or second or reuse_scoped
        classification = "achieved" if achieved else "not read"
        text = (
            f"# Outcome review\n\n**Source report:** `{source}`\n"
            f"**Closing report:** `{self.verification}`\n**Mode:** closing\n\n"
            "## Measurements\n\n| Finding | Class | Observable | Value at emission | Value now | Read how |\n|---|---|---|---|---|---|\n"
        )
        if not reuse_scoped:
            text += (
                f"| `{source}#OP-01` | {classification} | product marker | absent | "
                f"{'present' if achieved else 'unavailable'} | independent fixture read |\n"
            )
        else:
            assert self.scoped_outcome is not None
            text += (
                "\n## Reused scoped achievements (closing only)\n\n"
                "| Finding | Scoped report | Named measured commit | Covering cards and declared scope | Scope-change evidence |\n"
                "|---|---|---|---|---|\n"
                f"| `{source}#OP-01` | `{self.scoped_outcome}` | `{self.verification_commit}` | "
                f"`{self.guide}#IMPL-1` Files: `src/product.py`; New files: none | "
                "no declared scope changes since the named measured commit |\n"
            )
        if not achieved and not reuse_scoped:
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

    def draft_text(self, *, owner: str) -> str:
        """The second root's closing outcome as an editable draft that preflight admits.

        A report still in review carries its review moment and names the closing
        verification in its handoff.
        """
        from tools import report_preflight

        source = self.sources[1]
        text = self.closing_outcome_text(second=True, owner=owner)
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
            self.closing_outcome_text(
                second=second,
                reuse_scoped=self.scoped_achieved and not second,
            ),
        )
        self.commit("publish protected closing outcome")
        rows = []
        if not self.scoped_achieved:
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
        if (scoped_row := self.scoped_accounting_row()) is not None:
            rows.append(scoped_row)
        self.accounting = {
            "schema": "outcome-entering-ref-accounting-v1",
            "rows": rows,
        }

    def scoped_accounting_row(self) -> dict[str, object] | None:
        if self.scoped_outcome is None or self.scoped_achieved:
            return None
        source = self.sources[0]
        effect_line = (
            f"| EFF-01 | not read | medium | `{source}#OP-01` | "
            f"`{self.guide}#IMPL-1` | reading unavailable | obtain authorized reading |"
        )
        effect_cells = report_preflight._guard()._cells(effect_line)
        return {
            "ref": f"{self.scoped_outcome}#EFF-01",
            "subject": " | ".join(effect_cells[1:]),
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
                        self.scoped_outcome,
                        ["subject"],
                        "The scoped EFF retains its measured subject.",
                    ),
                    (
                        self.guide,
                        ["prior_cycle_count"],
                        "The initial package has no prior scoped effect.",
                    ),
                    (
                        self.verification,
                        ["current_cycle_cost"],
                        "The scoped measurement follows one verified delivery round.",
                    ),
                )
            ],
        }

    @property
    def scoped_effect(self) -> str:
        assert self.scoped_outcome is not None
        return f"{self.scoped_outcome}#EFF-01"

    def scoped_outcome_text(self, *, achieved: bool) -> str:
        source = self.sources[0]
        outcome = "docs/audits/outcome-review-source-20260101-1150.md"
        self.scoped_outcome = outcome
        text = (
            "# Outcome Review\n\n## Review moment\n"
            "- **Date:** 2026-01-01 02:00:00\n"
            "- **Branch:** main\n"
            f"- **Commit:** `{self.verification_commit}` — measured tree\n"
            f"- **Source report:** `{source}`\n"
            "- **Mode:** scoped\n"
            f"- **Verification report:** `{self.verification}`\n"
            "- **Closing report:** none — scoped\n"
            f"- **Guide:** `{self.guide}`\n"
            f"- **Scoped findings:** `{source}#OP-01`\n"
            f"- **Scoped card evidence:** `{source}#OP-01` → `{self.guide}#IMPL-1` verified; "
            "Files: `src/product.py`; New files: none\n"
            "- **Findings:** 1 in source — 1 freshly measured, 0 reused, 0 excluded\n"
            "- **Reviewer:** fixture\n"
            "- **Toolkit version:** fixture\n"
            "\n## Measurements\n\n"
            "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
            "|---|---|---|---|---|---|\n"
            f"| `{source}#OP-01` | {'achieved' if achieved else 'not read'} | product marker | absent | "
            f"{'present' if achieved else 'unavailable'} | independent fixture read |\n"
        )
        if not achieved:
            text += (
                "\n## Findings\n\n"
                "| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| EFF-01 | not read | medium | `{source}#OP-01` | `{self.guide}#IMPL-1` | "
                "reading unavailable | obtain authorized reading |\n"
                "\n## Expected effects\n\n"
                "| Finding | Observable | Read how | Value at emission |\n"
                "|---|---|---|---|\n"
                f"| `{outcome}#EFF-01` | product marker | independent fixture read | unavailable |\n"
            )
        text += self.admission("scoped-outcome")
        text += self.handoff(source, "reviewed", "`EFF-01`" if not achieved else "none")
        return text

    def add_scoped_outcome(self, *, achieved: bool) -> None:
        assert hasattr(self, "verification_commit")
        assert self.scoped_outcome is None
        path = "docs/audits/outcome-review-source-20260101-1150.md"
        self.scoped_outcome = path
        self.write(path, self.scoped_outcome_text(achieved=achieved))
        self.commit("publish protected scoped outcome")

    def resume(self, *, second: bool = False):
        return subject.resume_machine(
            root=self.root,
            guide=self.guide,
            verification=self.verification,
            ledger=self.ledger,
            outcomes=(
                ([self.scoped_outcome] if self.scoped_outcome is not None else [])
                + [self.outcome, *([self.second_outcome] if second else [])]
            ),
            outcome_accounting=self.accounting,
        )

    def resume_with_open_set(self, opened: frozenset[str]):
        """Resume as if the repository's open set were ``opened``."""
        return subject.resume_machine(
            root=self.root,
            guide=self.guide,
            verification=self.verification,
            ledger=self.ledger,
            outcomes=[self.outcome],
            outcome_accounting=self.accounting,
            _prospective_open_set=opened,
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


class ScopedOutcomeLayoutTests(unittest.TestCase):
    """`docs/audits/pragmatic-review-report-v150.md#CR-03`: both layouts, both spellings."""

    LAYOUTS = (
        OutcomeResumeFixture,
        NewLayoutOutcomeResumeFixture,
        PhysicalNewLayoutOutcomeResumeFixture,
    )

    def replayed(self, layout: type[OutcomeResumeFixture], *, with_closing: bool):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        fixture = layout(
            Path(temporary.name), scoped="achieved", with_closing=with_closing
        )
        assert fixture.scoped_outcome is not None
        outcomes = [
            fixture.scoped_outcome,
            *([fixture.outcome] if with_closing else []),
        ]
        machine, result = subject.resume_machine(
            root=fixture.root,
            guide=fixture.guide,
            verification=fixture.verification,
            ledger=fixture.ledger,
            outcomes=outcomes,
            outcome_accounting=fixture.accounting,
        )
        physical = [
            subject.artifact_file(fixture.root, path)
            .relative_to(fixture.root.resolve())
            .as_posix()
            for path in outcomes
        ]
        return machine, result, physical

    def test_a_scoped_outcome_replays_at_its_verification_in_every_layout(self):
        contract = subject._phase_contract()
        for layout in self.LAYOUTS:
            with self.subTest(layout=layout.__name__):
                machine, result, physical = self.replayed(layout, with_closing=False)
                self.assertEqual(
                    (contract.Phase.VERIFY_CLEAN, physical),
                    (machine.phase, result["replayed_outcomes"]),
                )

    def test_closing_reuses_a_scoped_achievement_in_every_layout(self):
        contract = subject._phase_contract()
        for layout in self.LAYOUTS:
            with self.subTest(layout=layout.__name__):
                machine, result, physical = self.replayed(layout, with_closing=True)
                self.assertEqual(
                    (contract.Phase.OUTCOME, physical, 1),
                    (
                        machine.phase,
                        result["replayed_outcomes"],
                        len(machine.scoped_outcomes),
                    ),
                )


class ScopedOutcomeReplayTests(unittest.TestCase):
    def fixture(self, *, scoped: str, with_closing: bool = False):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        return OutcomeResumeFixture(
            Path(temporary.name), scoped=scoped, with_closing=with_closing
        )

    def replay(self, fixture: OutcomeResumeFixture, outcomes: list[str]):
        return subject.resume_machine(
            root=fixture.root,
            guide=fixture.guide,
            verification=fixture.verification,
            ledger=fixture.ledger,
            outcomes=outcomes,
            outcome_accounting=fixture.accounting,
        )

    def test_scoped_report_replays_before_its_effect_enters_the_observation(self):
        fixture = self.fixture(scoped="not read")
        machine, result = self.replay(fixture, [fixture.scoped_outcome])
        self.assertEqual(machine.phase, subject._phase_contract().Phase.VERIFY_CLEAN)
        self.assertEqual(len(machine.scoped_outcomes), 1)
        self.assertEqual(machine.scoped_outcomes[0].measured_refs, {fixture.refs[0]})
        self.assertEqual(machine.scoped_outcomes[0].achieved_refs, frozenset())
        self.assertEqual(machine.outcomes.effect_pending, [])
        self.assertIn(fixture.scoped_effect, machine.pointers.global_open_set)
        self.assertNotIn(fixture.scoped_effect, machine.pointers.target_open_refs)
        self.assertEqual(result["replayed_outcomes"], [fixture.scoped_outcome])

    def test_scoped_report_published_after_observation_replays_and_observes_cleanly(
        self,
    ):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        fixture = OutcomeResumeFixture(
            Path(temporary.name), scoped=None, with_closing=False
        )
        fixture.verification_commit = fixture.observation_head
        fixture.add_scoped_outcome(achieved=False)
        assert fixture.scoped_outcome is not None
        scoped_row = fixture.scoped_accounting_row()
        assert scoped_row is not None
        fixture.accounting = {
            "schema": "outcome-entering-ref-accounting-v1",
            "rows": [scoped_row],
        }
        accounting_file = Path(temporary.name) / "accounting.json"
        accounting_file.write_text(json.dumps(fixture.accounting), encoding="utf-8")
        # 1. Resume after scoped publication and before O(2) succeeds cleanly.
        machine, result = self.replay(fixture, [fixture.scoped_outcome])
        self.assertEqual(machine.phase, subject._phase_contract().Phase.VERIFY_CLEAN)
        self.assertEqual(result["replayed_outcomes"], [fixture.scoped_outcome])
        self.assertEqual(len(machine.scoped_outcomes), 1)

        # 2. Recording O(2) after the scoped outcome and resuming afterwards succeeds
        #    and keeps the scoped effect in global_open_set but out of target_open_refs.
        previous_snapshot = str(
            fixture.root
            / "docs/cycle-state/evidence/round-1"
            / f"{fixture.ledger.stem}-open-refs-1.json"
        )
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = subject.main(
                [
                    "observe",
                    "--root",
                    str(fixture.root),
                    "--guide",
                    fixture.guide,
                    "--ledger",
                    str(fixture.ledger),
                    "--iter",
                    "2",
                    "--delivery-round",
                    "1",
                    "--phase",
                    "verify clean",
                    "--round-cost",
                    "1",
                    "--progress",
                    "**ELI5:** scoped outcome observed",
                    "--gate",
                    "scoped outcome recorded",
                    "--terminator",
                    "none",
                    "--previous",
                    previous_snapshot,
                    "--outcome",
                    fixture.scoped_outcome,
                    "--outcome-accounting",
                    str(accounting_file),
                ]
            )
        self.assertEqual(status, 0, err.getvalue())
        fixture.commit("record O(2) after scoped outcome")
        after_o2 = git(fixture.root, "rev-parse", "HEAD")

        machine_after, result_after = self.replay(fixture, [fixture.scoped_outcome])
        self.assertEqual(
            machine_after.phase, subject._phase_contract().Phase.VERIFY_CLEAN
        )
        self.assertEqual(result_after["replayed_outcomes"], [fixture.scoped_outcome])
        self.assertEqual(result_after["ledger_iteration"], 2)
        self.assertIn(fixture.scoped_effect, machine_after.pointers.global_open_set)
        self.assertNotIn(fixture.scoped_effect, machine_after.pointers.target_open_refs)

        # 3. Negative control: a prior observation commit that is strictly later than
        #    the scoped report's publication still refuses history order.
        history = subject._ClosingOutcomeReplay(
            fixture.root,
            [fixture.scoped_outcome],
            fixture.accounting,
        )
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "scoped outcome observation contradicts committed history order",
        ):
            subject._replay_scoped_outcome(
                root=fixture.root,
                machine=machine_after,
                path=fixture.scoped_outcome,
                current_cycle_cost=1,
                observation_commit=after_o2,
                history=history,
            )

    def test_nonachieved_scoped_reading_is_fresh_at_closing_and_closing_eff_opens_branch(
        self,
    ):
        fixture = self.fixture(scoped="not read", with_closing=True)
        contract = subject._phase_contract()
        finish = contract.DeliveryPhaseMachine.finish_outcome
        closing_fresh = []

        def record_closing_scope(machine, *args, **kwargs):
            if machine.current_closing_scope is not None:
                closing_fresh.append(machine.current_closing_scope.fresh_refs)
            return finish(machine, *args, **kwargs)

        with patch.object(
            contract.DeliveryPhaseMachine, "finish_outcome", record_closing_scope
        ):
            machine, _result = self.replay(
                fixture, [fixture.scoped_outcome, fixture.outcome]
            )

        self.assertEqual(len(closing_fresh), 1)
        self.assertIn(fixture.refs[0], closing_fresh[0])
        self.assertEqual({fixture.effect}, subject.effect_pending_refs(machine))
        self.assertIn(fixture.scoped_effect, machine.pointers.global_open_set)
        self.assertNotIn(fixture.scoped_effect, machine.pointers.target_open_refs)

    def test_a_committed_scoped_report_must_be_named_for_replay(self):
        fixture = self.fixture(scoped="not read")
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "committed scoped report omitted from explicit replay",
        ):
            self.replay(fixture, [])

    def test_context_free_internal_replay_admits_committed_scoped_report_with_full_validation(
        self,
    ):
        fixture = self.fixture(scoped="not read")
        assert fixture.scoped_outcome is not None
        # Public replay still refuses omitting the committed scoped report.
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "committed scoped report omitted from explicit replay",
        ):
            subject.resume_machine(
                root=fixture.root,
                guide=fixture.guide,
                verification=fixture.verification,
                ledger=fixture.ledger,
            )

        # Context-free internal callers replay committed scoped reports automatically
        # with deterministic EFF accounting derived from the committed report.
        machine, result = subject.resume_machine(
            root=fixture.root,
            guide=fixture.guide,
            verification=fixture.verification,
            ledger=fixture.ledger,
            _replay_committed_scoped=True,
        )
        self.assertEqual(machine.phase, subject._phase_contract().Phase.VERIFY_CLEAN)
        self.assertEqual(len(machine.scoped_outcomes), 1)
        self.assertEqual(result["replayed_outcomes"], [fixture.scoped_outcome])
        self.assertIn(fixture.scoped_effect, machine.pointers.global_open_set)
        self.assertNotIn(fixture.scoped_effect, machine.pointers.target_open_refs)

        # Negative control: corrupting the committed scoped report's admission payload
        # is still refused even under _replay_committed_scoped=True.
        scoped_file = fixture.root / fixture.scoped_outcome
        scoped_text = scoped_file.read_text(encoding="utf-8")
        tampered = scoped_text.replace(
            "direct-protected-admission-v1", "tampered-admission-v0"
        )
        self.assertNotEqual(tampered, scoped_text)
        scoped_file.write_text(tampered, encoding="utf-8")
        fixture.commit("tamper scoped report admission")
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "resume/outcome: protected independent admission is missing or invalid",
        ):
            subject.resume_machine(
                root=fixture.root,
                guide=fixture.guide,
                verification=fixture.verification,
                ledger=fixture.ledger,
                _replay_committed_scoped=True,
            )

    def test_closing_reuses_an_achieved_scoped_finding_and_fresh_rows_still_refuse(
        self,
    ):
        fixture = self.fixture(scoped="achieved", with_closing=True)
        machine, result = fixture.resume()
        self.assertEqual(machine.phase, subject._phase_contract().Phase.OUTCOME)
        self.assertEqual(len(machine.scoped_outcomes), 1)
        self.assertEqual(
            result["replayed_outcomes"], [fixture.scoped_outcome, fixture.outcome]
        )

        invalid = self.fixture(scoped="achieved")
        invalid.write(invalid.outcome, invalid.closing_outcome_text(achieved=True))
        invalid.commit("publish a closing report that measures a reused finding")
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "closing outcome must measure exactly the scope's fresh refs",
        ):
            self.replay(invalid, [invalid.scoped_outcome, invalid.outcome])

    def test_scope_changes_match_directory_prefixes_and_exact_declared_files(self):
        fixture = self.fixture(scoped="achieved")
        guide = fixture.root / fixture.guide
        guide_text = guide.read_text()
        guide_text = guide_text.replace(
            "**Source:** `docs/audits/source.md#OP-01`\n",
            "**Source:** `docs/audits/source.md#OP-01`\n"
            "\n#### Scope\n- Files: `src/` (only product adapters)\n- New files: none\n",
            1,
        )
        guide_text = guide_text.replace(
            "**Source:** `docs/audits/second.md#OP-01`\n",
            "**Source:** `docs/audits/second.md#OP-01`\n"
            "\n#### Scope\n- Files: `docs/other.md`\n- New files: none\n",
            1,
        )
        guide.write_text(guide_text)
        measure = fixture.commit("declare scoped outcome paths")
        fixture.write("src/product.py", "changed within directory\n")
        fixture.write("docs/other.md", "changed exact file\n")
        closing = "docs/impl-guides/first-guide-verify-report-20260101-1250.md"
        fixture.write(closing, "# Closing verification\n")
        fixture.commit("touch both scoped paths and add closing verification")
        contract = subject._phase_contract()
        cards = (
            (f"{fixture.guide}#IMPL-1", frozenset({fixture.refs[0]})),
            (f"{fixture.guide}#IMPL-2", frozenset({fixture.refs[1]})),
        )
        rows = tuple((card, contract.CardOutcome.VERIFIED) for card, _ in cards)
        admissions = (
            contract.ScopedOutcomeAdmission(
                source_report=fixture.sources[0],
                verification_report=fixture.verification,
                measurement_commit=measure,
                outcome_report="docs/audits/outcome-review-source-20260101-1151.md",
                finding_refs=frozenset({fixture.refs[0]}),
                card_sources=cards,
                verification_rows=rows,
            ),
            contract.ScopedOutcomeAdmission(
                source_report=fixture.sources[1],
                verification_report=fixture.verification,
                measurement_commit=measure,
                outcome_report="docs/audits/outcome-review-second-20260101-1151.md",
                finding_refs=frozenset({fixture.refs[1]}),
                card_sources=cards,
                verification_rows=rows,
            ),
        )
        changes = subject.scoped_scope_changes(
            fixture.root, fixture.guide, admissions, closing
        )
        self.assertEqual(
            [row.changed_declared_scope for row in changes],
            [
                frozenset({f"{fixture.guide}#IMPL-1"}),
                frozenset({f"{fixture.guide}#IMPL-2"}),
            ],
        )

    def test_scope_changes_read_covering_card_from_its_own_guide_after_replan(self):
        contract = subject._phase_contract()
        for changed_path, expected in (
            ("src/a.py", {"docs/impl-guides/first-guide.md#IMPL-1"}),
            ("src/replan.py", set()),
        ):
            with self.subTest(changed_path=changed_path):
                fixture = self.fixture(scoped="achieved")
                first_guide = fixture.root / fixture.guide
                first_text = first_guide.read_text(encoding="utf-8")
                first_guide.write_text(
                    first_text.replace(
                        "- Files: `src/product.py`",
                        "- Files: `src/a.py`",
                        1,
                    ),
                    encoding="utf-8",
                )
                replan = "docs/impl-guides/replan-guide.md"
                (fixture.root / replan).parent.mkdir(parents=True, exist_ok=True)
                (fixture.root / replan).write_text(
                    "# Replan\n\n### IMPL-1: Replanned product\n\n"
                    "#### Scope\n- Files: `src/replan.py`\n- New files: none\n",
                    encoding="utf-8",
                )
                measured = fixture.commit("record original and replan scopes")
                fixture.write(changed_path, "changed\n")
                closing = "docs/impl-guides/replan-verify-report-20260101-1250.md"
                fixture.write(closing, "# Closing verification\n")
                fixture.commit("change one declared scope file")
                card = f"{fixture.guide}#IMPL-1"
                admission = contract.ScopedOutcomeAdmission(
                    source_report=fixture.sources[0],
                    verification_report=fixture.verification,
                    measurement_commit=measured,
                    outcome_report="docs/audits/scoped-outcome.md",
                    finding_refs=frozenset({fixture.refs[0]}),
                    card_sources=((card, frozenset({fixture.refs[0]})),),
                    verification_rows=((card, contract.CardOutcome.VERIFIED),),
                )
                changes = subject.scoped_scope_changes(
                    fixture.root, replan, (admission,), closing
                )
                self.assertEqual(changes[0].changed_declared_scope, frozenset(expected))


class WorkflowRouteFixture(OutcomeResumeFixture):
    """A Claude Workflow launch records three distinct labels, never one repeated value."""

    def identities(self, owner: str) -> dict[str, str]:
        return {
            "no_history_run_id": f"run:{owner}",
            "execution_owner": f"exec:{owner}",
            "verdict_owner": f"verdict:{owner}",
        }


class OutcomeResumeTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = OutcomeResumeFixture(Path(temporary.name))

    def test_public_observe_runs_at_the_outcome_commit_with_and_without_eff(self):
        for scoped, target in ((None, "eff"), ("achieved", "empty")):
            with (
                self.subTest(target=target),
                tempfile.TemporaryDirectory() as directory,
            ):
                fixture = OutcomeResumeFixture(
                    Path(directory), scoped=scoped, with_closing=True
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
                if fixture.scoped_outcome is not None:
                    argv.extend(("--outcome", fixture.scoped_outcome))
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
                self.assertEqual((0, ""), (status, error))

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
        machine, summary = fixture.resume(second=True)
        self.assertEqual(machine.pointers.entering_ref_accounting, ())
        retained = summary["outcome_accounting"]["rows"]
        self.assertEqual(len(retained), 1)
        self.assertEqual(retained[0]["ref"], fixture.effect)
        self.assertEqual(retained[0]["subject"], "product marker")
        self.assertEqual(
            (retained[0]["prior_cycle_count"], retained[0]["current_cycle_cost"]),
            (0, 1),
        )
        self.assertEqual(
            {proof["path"] for proof in retained[0]["provenance"]},
            {fixture.outcome, fixture.guide, fixture.verification},
        )
        self.assertEqual(
            {
                field
                for proof in retained[0]["provenance"]
                for field in proof["supports"]
            },
            {"subject", "prior_cycle_count", "current_cycle_cost"},
        )
        self.assertEqual(result["outcome_accounting"], summary["outcome_accounting"])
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

    def test_missing_accounting_or_outcome_and_duplicate_outcome_refuse(self):
        fixture = self.fixture
        for options, reason in (
            ({"accounting": False}, "accounting"),
            ({"outcomes": []}, "cardinality/digest"),
            ({"outcomes": [fixture.outcome, fixture.outcome]}, "duplicate outcome"),
        ):
            with self.subTest(options=options):
                status, _, error = fixture.cli(**options)
                self.assertEqual(status, 1)
                self.assertIn(reason, error)

    def test_snapshot_and_historical_row_tampering_refuse(self):
        fixture = self.fixture
        snapshot = (
            fixture.root / subject.EVIDENCE_ROOT / "round-1/ledger-open-refs-1.json"
        )
        original = snapshot.read_bytes()
        snapshot.write_bytes(original.replace(b'"cardinality":0', b'"cardinality":1'))
        fixture.commit()
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertIn("byte-identical", error)

    def test_accounting_provenance_cost_and_missing_support_refuse(self):
        fixture = self.fixture
        original = json.loads(json.dumps(fixture.accounting))
        for field, value, reason in (
            ("current_cycle_cost", 2, "cycle/cost"),
            ("prior_cycle_count", True, "cycle/cost"),
            ("provenance", [], "cycle/cost"),
        ):
            with self.subTest(field=field):
                fixture.accounting = json.loads(json.dumps(original))
                fixture.accounting["rows"][0][field] = value
                status, _, error = fixture.cli()
                self.assertEqual(status, 1)
                self.assertIn(reason, error)
        fixture.accounting = original
        fixture.accounting["rows"][0]["provenance"][0]["sha256"] = "0" * 64
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertIn("provenance digest", error)

    def test_already_committed_achieved_root_cannot_be_omitted(self):
        fixture = self.fixture
        fixture.add_outcome(second=True)
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertIn("committed closing report omitted", error)

    def test_historical_digest_rewrite_refuses(self):
        fixture = self.fixture
        fixture.ledger.write_text(
            fixture.ledger.read_text().replace(subject.open_set_digest([]), "0" * 64)
        )
        fixture.commit()
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertEqual(
            error,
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
            status, _, error = fixture.cli()
            self.assertEqual(status, 1)
            self.assertIn("absent at", error)

    def test_protected_admission_closing_head_and_effect_mapping_refuse(self):
        transformations = (
            (
                lambda text: text.replace(
                    "## Protected independent admission", "## Unadmitted claim"
                ),
                "protected independent admission",
            ),
            (
                lambda text: text.replace(
                    f"**Closing report:** `{self.fixture.verification}`",
                    "**Closing report:** `docs/impl-guides/wrong-verify-report-20260101-1100.md`",
                ),
                "closing source, head",
            ),
            (
                lambda text: text.replace("| EFF-01 | not read |", "| EFF-01 | A |"),
                "EFF mapping",
            ),
            (
                lambda text: text.replace(
                    "| not read | product marker |", "| achieved | product marker |"
                ),
                "EFF mapping",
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
            ),
        )
        for transform, reason in transformations:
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
                status, _, error = fixture.cli()
                self.assertEqual(status, 1)
                self.assertIn(reason, error)

    def test_unaccounted_current_ref_refuses(self):
        fixture = self.fixture
        fixture.write("docs/audits/extra.md", iv_report("extra.md", fixture.goal))
        fixture.commit()
        status, _, error = fixture.cli()
        self.assertEqual(status, 1)
        self.assertIn("current canonical open set", error)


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

        status, _, error = fixture.cli(
            outcomes=[fixture.second_outcome, fixture.outcome], accounting=False
        )
        self.assertEqual(1, status)
        self.assertIn(
            "round close blocked: resume/outcome: closing source, head, mode or findings differ",
            error,
        )

    def test_resume_without_outcome_names_the_committed_closing_outcomes(self):
        # Spa.cz on 16.12.21: with the closing outcome committed, a resume that
        # named no --outcome still told the operator to launch another one.
        fixture = self.fixture
        fixture.write(fixture.outcome, fixture.closing_outcome_text(achieved=True))
        fixture.write(fixture.second_outcome, fixture.closing_outcome_text(second=True))
        fixture.commit("publish both closing outcomes")

        status, out, error = fixture.cli(outcomes=[], accounting=False)
        self.assertEqual((0, ""), (status, error))
        self.assertEqual(
            "closing outcome committed, launch none: rerun resume with --outcome for "
            f"each, in root order: {fixture.second_outcome}, {fixture.outcome}",
            json.loads(out)["next_action"],
        )

    def test_an_omitted_rerun_of_a_named_root_must_emit_no_effect(self):
        extra = "docs/audits/outcome-review-source-20260101-1210.md"
        for achieved, expected_status in ((True, 0), (False, 1)):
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
                extra_text = fixture.closing_outcome_text(achieved=achieved)
                if not achieved:
                    extra_text = extra_text.replace(fixture.effect, f"{extra}#EFF-01")
                fixture.write(extra, extra_text)
                fixture.commit("publish named outcomes and an unnamed rerun")

                status, out, error = fixture.cli(
                    outcomes=[fixture.outcome, fixture.second_outcome],
                    accounting=False,
                )
                self.assertEqual(expected_status, status)
                if achieved:
                    self.assertEqual("", error)
                    self.assertIs(json.loads(out)["cycle_complete"], True)
                else:
                    self.assertIn(
                        "round close blocked: resume/outcome: committed closing report omitted "
                        f"from explicit replay: {extra}",
                        error,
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
        self.assertEqual(result["open_set_cardinality"], 1)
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

    def test_a_cycle_own_entering_non_iv_ref_still_needs_its_accounting(self):
        own = "docs/audits/own-outcome.md"
        text = iv_report("own-outcome.md", OutcomeResumeFixture.goal).replace(
            "IV-01", "EFF-01"
        )
        with tempfile.TemporaryDirectory() as directory:
            fixture = MidCycleEntryFixture(Path(directory), {own: text})
            status, _, err = fixture.cli()
        self.assertEqual(status, 1)
        self.assertIn(
            f"entering subject needs explicit IV finding evidence: {own}#EFF-01",
            err,
        )

    def test_achieved_closing_outcomes_end_the_cycle_without_a_terminal(self):
        fixture = self.fixture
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
            "cycle complete: clean verification chain and achieved closing outcomes; "
            "no terminal is owed (an attestation runs only on operator request)",
        )
        fixture.write("docs/audits/extra.md", iv_report("extra.md", fixture.goal))
        fixture.commit()
        status, _, error = fixture.cli(second=True, accounting=False)
        self.assertEqual(status, 1)
        self.assertIn("current canonical open set", error)

    def test_an_open_below_floor_iv_of_the_cycle_does_not_block_cycle_complete(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            fixture = BelowFloorIvFixture(Path(directory))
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
            fixture = BacklogResumeFixture(Path(directory))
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
                status, _, error = fixture.cli()
                self.assertEqual((status, error), (1, REFUSED_AS_REUSED))

    def test_an_earlier_outcomes_identity_is_refused_in_any_position(self):
        fixture = self.fixture
        fixture.add_outcome(second=True)
        for position, donor in ROTATED:
            with self.subTest(position=position, donor=donor):
                fixture.set_identities(
                    fixture.second_outcome,
                    {**FRESH, position: fixture.identities("outcome-first")[donor]},
                )
                status, _, error = fixture.cli(second=True)
                self.assertEqual((status, error), (1, REFUSED_AS_REUSED))

    def test_a_blank_execution_or_verdict_owner_is_never_fresh(self):
        fixture = self.fixture
        for field in ("execution_owner", "verdict_owner"):
            with self.subTest(field=field):
                fixture.set_identities(fixture.outcome, {**FRESH, field: ""})
                status, _, error = fixture.cli()
                self.assertEqual((status, error), (1, REFUSED_AS_INVALID))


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


class LandedRowClosingOutcomeTests(unittest.TestCase):
    """A closing re-read of an inline `landed` row is evidence, not a queued root."""

    def test_only_a_queued_source_must_be_named_in_the_replay(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            reports = {"landed": "docs/v-report.md", "root": "docs/root.md"}
            for name, source in reports.items():
                path = root / f"docs/audits/outcome-review-{name}-20261031-0800.md"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(
                    "**Mode:** closing\n**Closing report:** `docs/head.md`\n"
                    f"**Source report:** `{source}`\n"
                )
            git(root, "add", "-A")
            git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "r")
            phase = subject._phase_contract().Phase
            lineage = ("docs/v-report.md#IV-01", "docs/root.md#OP-01")
            history = SimpleNamespace(typed={}, named=set())
            for pending, reason in (
                ((), "ordinary report has no admitted outcome queue"),
                (("docs/root.md",), "committed closing report omitted"),
            ):
                machine = SimpleNamespace(
                    phase=phase.VERIFY,
                    pointers=SimpleNamespace(verification_chain_head="docs/head.md"),
                    terminal_target_lineage=lineage,
                    outcomes=SimpleNamespace(root_pending=pending, effect_pending=()),
                )
                with (
                    self.subTest(pending=pending),
                    self.assertRaisesRegex(subject.RoundCloseError, reason),
                ):
                    subject._replay_outcome_group(
                        root=root,
                        machine=machine,
                        outcomes=(),
                        current_cycle_cost=0,
                        observation_commit=None,
                        history=history,
                    )


class InlineLandedReReadTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.fixture = OutcomeResumeFixture(
            Path(self.temporary.name), with_closing=False
        )

    def test_a_roots_outcome_may_re_read_only_its_own_inline_landed_rows(self):
        refused = (
            1,
            "round close blocked: resume/outcome: measurements must cover exactly "
            f"the source findings; {next_step()}\n",
        )
        cases = (
            ("reachable same-source trailer", "first", False, (0, "")),
            ("no trailer", None, False, refused),
            ("other source trailer", "second", False, refused),
            ("trailer after report", "first", True, refused),
        )
        for name, trailer_source, after_first, expected in cases:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                fixture = OutcomeResumeFixture(Path(directory), with_closing=False)
                first_source, second_source = fixture.sources
                measured_ref = (
                    f"{first_source}#OP-02"
                    if trailer_source != "second"
                    else f"{second_source}#OP-02"
                )
                if trailer_source is not None and not after_first:
                    trailer_source_path = (
                        first_source if trailer_source == "first" else second_source
                    )
                    git(
                        fixture.root,
                        "commit",
                        "--allow-empty",
                        "-qm",
                        "inline repair evidence\n\n"
                        f"Inline-repair: {trailer_source_path}#OP-02",
                    )
                first_row = (
                    f"| `{first_source}#OP-01` | achieved | product marker | absent | "
                    "present | independent fixture read |"
                )
                extra_row = (
                    f"| `{measured_ref}` | achieved | product marker | absent | "
                    "present | independent fixture read |"
                )
                first_text = fixture.closing_outcome_text(achieved=True).replace(
                    first_row, f"{first_row}\n{extra_row}", 1
                )
                fixture.write(fixture.outcome, first_text)
                fixture.commit("publish first achieved closing outcome")
                if trailer_source is not None and after_first:
                    git(
                        fixture.root,
                        "commit",
                        "--allow-empty",
                        "-qm",
                        "inline repair evidence\n\n"
                        f"Inline-repair: {first_source}#OP-02",
                    )
                fixture.write(
                    fixture.second_outcome,
                    fixture.closing_outcome_text(second=True),
                )
                fixture.commit("publish second achieved closing outcome")
                status, out, err = fixture.cli(second=True, accounting=False)
                self.assertEqual((status, err), expected)
                if expected == (0, ""):
                    self.assertIs(json.loads(out)["cycle_complete"], True)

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
        third_text = fixture.closing_outcome_text(second=True).replace(
            fixture.sources[1], "docs/audits/landed.md"
        )
        fixture.write(third, third_text)
        fixture.commit("publish unqueued closing outcome")

        status, _, err = fixture.cli(
            outcomes=[fixture.outcome, fixture.second_outcome, third],
            accounting=False,
        )
        self.assertEqual(
            (status, err),
            (
                1,
                "round close blocked: resume/outcome: no queued root or effect source "
                f"is left for {third}; omit it from --outcome; "
                + next_step(subject.NEXT_RESUME_OUTCOME)
                + "\n",
            ),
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

    def test_a_landed_row_outside_the_target_lineage_is_not_admitted(self):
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
            status, _, err = fixture.cli(second=True, accounting=False)
        self.assertEqual(
            (status, err),
            (
                1,
                "round close blocked: resume/outcome: measurements must cover exactly "
                f"the source findings; {next_step()}\n",
            ),
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_skill_excludes_that_row_at_closing(self):
        skill = Path(__file__).resolve().parents[1] / "outcome-review" / "SKILL.md"
        bullet = next(
            block
            for block in skill.read_text().split("\n- ")
            if block.startswith("**A finding closed by an operator `rejected`")
        )
        self.assertIn(
            "exclude any other `landed` row as outside this cycle's lineage.",
            " ".join(bullet.split()),
        )


if __name__ == "__main__":
    unittest.main()
