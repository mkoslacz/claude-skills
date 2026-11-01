"""Executable contract for Review Cycle's direct-change entry and bounded driver.

These tests pin the source-report, cycle-plan, execution-mode, and route-selection
contracts, exercise one representative emitted report through the real lifecycle parser,
and keep the routing examples connected to the direct-entry rules.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any, cast
from unittest import mock

from tests.contract_support import (
    active_instruction_markdown,
    contains_vendor_model,
    tracked_markdown_records,
)
from tests.gate_scope import (
    CORPUS_SWEEP_SCOPE,
    PROSE_CONTRACT_SUBJECT,
    STAGED_ARTIFACT_SCOPE,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
    gate_scope_load_tests,
    narrow_to_staged_subject,
    staged_subject_paths,
)
from tests.test_skill_behaviour import CONDITION_MARKERS
from tests.support import load_guard

load_tests = gate_scope_load_tests()


ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "review-cycle" / "SKILL.md"
ENTRY_REFERENCE_PATH = ROOT / "references" / "review-cycle-change-entry.md"
INTAKE_REFERENCE_PATH = ROOT / "references" / "operator-intake-research.md"
DIVERGENT_LEDGER_DISPATCH_PATH = ROOT / "references" / "divergent-ledger-dispatch.md"
# IMPL-06 (`…-1526` guide): the operator-findings paragraph and its fenced template
# left `review-cycle/SKILL.md` for the skill that owns authoring. `review-cycle` keeps
# dispatch, execution mode, safety, scope, and the pause boundary — the five things the
# change-entry section's own boundary sentence already reserved for it — so the
# assertions below moved with the text rather than being dropped with it.
OPERATOR_BRIEF_PATH = ROOT / "operator-brief" / "SKILL.md"
SOURCE_REPORT_TEMPLATE_MARKER = "# Operator findings — {short scope}"
CAPABILITY_PLAN_PATH = (
    ROOT / "docs" / "impl-guides" / "review-cycle-capability-20260807-1237.md"
)
HISTORICAL_REPORT_PATH = (
    "docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md"
)
ROUTING_FIXTURE_PATH = (
    ROOT / "tests" / "fixtures" / "skill-behaviour" / "routing-briefs.json"
)
FAMILIES_FIXTURE_PATH = (
    ROOT / "tests" / "fixtures" / "skill-behaviour" / "families.json"
)
IMMUTABLE_REPORT_BASE = "adacfa115f9a449b7550ee6fb25bdd4a79f35db4"
FIXTURE_REPORT_RELATIVE = "docs/audits/operator-findings-direct-change-contract.md"
GUARD = load_guard("finding_guard_review_cycle_change_brief_contract")

FULL_PROFILE_RULE_TOKENS = (
    "{profile}",
    "empty",
    "default",
    " --runtime-profile promoted",
    "promoted",
    "planner",
    "vendor",
)

# The full route owns a small but load-bearing command transformation.  Keeping the
# two values as separate literal-preserving patterns makes this a check of what each
# documented surface *binds*, rather than a tautology that substitutes values chosen
# by the test after it has read the prose.  The Polish Goal condition has an
# assignment-shaped spelling; the other four normative surfaces use prose.
FULL_PROFILE_BINDINGS = {
    "default_empty": (
        re.compile(
            r"(?:`?\{profile\}`?|profile)\s*(?::|is|=)\s*"
            r"(?:the\s+)?(?:empty(?:\s+suffix)?|\"\")\s*"
            r"(?:for|when|dla)\s*"
            r"(?:start profile is\s+|start_profile=)?`?default`?"
        ),
    ),
    "promoted_suffix": (
        re.compile(
            r"(?:exact(?:ly)?\s+)?[`\"]?\s*--runtime-profile promoted[`\"]?\s*"
            r"(?:for|when|dla)\s*"
            r"(?:start profile is\s+|start_profile=)?`?promoted`?"
        ),
    ),
    "default_suffix": (
        re.compile(
            r"(?:exact(?:ly)?\s+)?[`\"]?\s*--runtime-profile promoted[`\"]?\s*"
            r"(?:for|when|dla)\s*"
            r"(?:start profile is\s+|start_profile=)?`?default`?"
        ),
    ),
    "promoted_empty": (
        re.compile(
            r"(?:`?\{profile\}`?|profile)\s*(?::|is|=)\s*"
            r"(?:the\s+)?(?:empty(?:\s+suffix)?|\"\")\s*"
            r"(?:for|when|dla)\s*"
            r"(?:start profile is\s+|start_profile=)?`?promoted`?"
        ),
    ),
}

POLISH_REPOSITORY_WORD = re.compile(
    r"\b(?:Bazowy|Gdy|brak|przeczytaj|prześledź|prośba|korekta|pozostałe|"
    r"nową|zapisuje|wymaga|Pracuj|Wejściem|uruchom|wypisz|zatrzymaj|"
    r"wyłącznie|każdy|wszystkie)\b",
    re.IGNORECASE,
)

OP_02_EFFECT_ROW = (
    "| `docs/audits/operator-findings-direct-change-contract.md#OP-02` "
    "| failed payments expose a machine-readable reason "
    "| `python3 -m unittest tests.test_payments.PaymentTests.test_failure_reason` "
    "| command fails because no failure reason is exposed |"
)

REPRESENTATIVE_DIRECT_CHANGE_REPORT = f"""# Operator findings — payment recovery

**Toolkit version:** 7.1.1
**Generated:** 2026-08-07 15:00:00 +0200
**Source:** operator request in Polish; no reference evidence supplied
**Target:** `checkout/`

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | A failed payment can be retried. | E-01, E-02 | OP-01 |
| B-02 | A failed payment exposes its reason. | E-01, E-03 | OP-02 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | request in Polish | defines both requested outcomes | observed | B-01, B-02; OP-01, OP-02 |
| E-02 | local | `checkout/retry.py`; retry test | no retry action or passing test exists | observed | B-01; OP-01 |
| E-03 | local | `checkout/failure.py`; failure-reason test | no machine-readable reason exists | observed | B-02; OP-02 |
| E-04 | web | not used | local code and tests settle every material claim | not-needed | B-01, B-02 |

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-WEB | E-02, E-03 | `Web: skip`; local evidence is decisive | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | recovery | Failed payments need a retry action with a checkable success state. |
| OP-02 | medium | observability | Failed payments need a machine-readable reason that support can inspect. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-direct-change-contract.md#OP-01` | a failed payment exposes one retry action | `python3 -m unittest tests.test_payments.PaymentTests.test_retry_action` | command fails because no retry action exists |
{OP_02_EFFECT_ROW}

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | add retry behavior | retry test passes | E-01, E-02; no assumptions | unrelated payment flows |
| OP-02 | expose a machine-readable failure reason | failure-reason test passes | E-01, E-03; no assumptions | support UI redesign |

## Handoff

- Source: `operator request 2026-08-07; no reference evidence supplied`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `uncommitted on 68150b917ac0b767bd5708cc3a797f6da8996de7; both readings fail at emission`
- Next: `/impl-guide {FIXTURE_REPORT_RELATIVE} medium`
"""


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def fixture(path: Path) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads(read(path)))


def section(text: str, heading: str) -> str:
    """Return one Markdown section through the next peer-or-higher heading."""
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line.strip() == heading]
    if len(starts) != 1:
        raise AssertionError(f"expected one {heading!r}, found {len(starts)}")
    start = starts[0]
    level = len(heading) - len(heading.lstrip("#"))
    end = len(lines)
    for index in range(start + 1, len(lines)):
        match = re.match(r"^(#+)\s", lines[index])
        if match and len(match.group(1)) <= level:
            end = index
            break
    return "\n".join(lines[start:end])


def normalized(text: str) -> str:
    return " ".join(text.split())


def full_profile_binding_counts(text: str) -> dict[str, int]:
    """Count each profile-to-suffix binding stated by a full-route surface."""
    collapsed = normalized(text).casefold()
    return {
        name: sum(len(pattern.findall(collapsed)) for pattern in patterns)
        for name, patterns in FULL_PROFILE_BINDINGS.items()
    }


def region(text: str, start: str, end: str) -> str:
    """Return a raw documented region whose example contains nested headings."""
    start_index = text.find(start)
    if start_index < 0:
        raise AssertionError(f"missing region start {start!r}")
    end_index = text.find(end, start_index + len(start))
    if end_index < 0:
        raise AssertionError(f"missing region end {end!r}")
    return text[start_index:end_index]


def capability_entry(text: str) -> str:
    return region(
        text,
        "### `capability` — reference-backed change to a standard delivery entry",
        "### `direct-change` — reference-free change to a standard delivery entry",
    )


def direct_change_entry(text: str) -> str:
    return region(
        text,
        "### `direct-change` — reference-free change to a standard delivery entry",
        "## Termination",
    )


def goal_condition(plan: str) -> str:
    handoff = section(plan, "## Goal handoff")
    matches: list[str] = re.findall(r"```text\s*\n(.*?)\n```", handoff, re.DOTALL)
    if len(matches) != 1:
        raise AssertionError(
            f"expected one fenced Goal condition, found {len(matches)}"
        )
    return matches[0]


def without_goal_condition(plan: str) -> str:
    condition = goal_condition(plan)
    return plan.replace(f"```text\n{condition}\n```", "```text\n<goal-condition>\n```")


def parse_report(text: str) -> Any:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        path = root / FIXTURE_REPORT_RELATIVE
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
        parse_errors: list[str] = []
        artifact = GUARD.parse_artifact(root, path, parse_errors)
        artifact.errors[:0] = parse_errors
        return artifact


@gate_scope(STAGED_ARTIFACT_SCOPE)
class ReviewCycleChangeBriefContractTests(unittest.TestCase):
    def test_both_change_routes_dispatch_to_shared_research_before_op_emission(
        self,
    ) -> None:
        entry = normalized(
            section(read(ENTRY_REFERENCE_PATH), "## Mandatory researched intake")
        )
        contract = normalized(
            section(read(INTAKE_REFERENCE_PATH), "## Mandatory conditional dispatch")
        )

        self.assertIn("**MUST** read and complete", entry)
        self.assertIn("`references/operator-intake-research.md`", entry)
        self.assertIn("both `capability` and `direct-change`", entry)
        self.assertIn("Do not allocate the report path or write an `OP-nn` row", entry)
        self.assertIn("stops without an artifact", entry)
        self.assertIn("Both callers **MUST** complete this contract", contract)
        self.assertIn("before allocating an operator-findings report path", contract)

    def test_a_capability_brief_requires_reference_evidence(self) -> None:
        skill = read(SKILL_PATH)
        capability_entry_text = normalized(capability_entry(skill))
        procedure = normalized(section(skill, "## Procedure"))
        entry_reference = normalized(read(ENTRY_REFERENCE_PATH))

        self.assertIn(
            "one concrete reference artifact or specification", capability_entry_text
        )
        self.assertIn("ask only for that evidence and stop", capability_entry_text)
        self.assertIn(
            "never silently downgrade to `direct-change`",
            capability_entry_text,
        )
        self.assertIn(
            "Use this report as the first `/impl-guide` source", normalized(skill)
        )
        self.assertIn("`capability` requires one exact target", entry_reference)
        self.assertIn("never silently downgrade to `direct-change`", entry_reference)
        self.assertRegex(
            procedure,
            re.compile(
                r"`capability` requires a target, reference evidence, and checkable requested outcomes",
                re.IGNORECASE,
            ),
        )

    def test_a_direct_change_brief_needs_no_review_or_reference(self) -> None:
        skill = read(SKILL_PATH)
        direct_entry_text = normalized(direct_change_entry(skill))
        procedure = normalized(section(skill, "## Procedure"))
        entry_reference = normalized(read(ENTRY_REFERENCE_PATH))

        self.assertIn(
            "at least one independently checkable requested outcome",
            direct_entry_text,
        )
        self.assertIn("without reference evidence", direct_entry_text)
        self.assertIn(
            "Reference evidence is optional, not a prerequisite for `direct-change`",
            direct_entry_text,
        )
        self.assertIn("A named report or guide remains `delivery`", direct_entry_text)
        self.assertIn("without reference evidence", entry_reference)
        self.assertRegex(
            procedure,
            re.compile(
                r"`direct-change` requires a target and checkable requested outcomes without reference evidence",
                re.IGNORECASE,
            ),
        )

        cases = {
            case["contract"]: case
            for case in fixture(ROUTING_FIXTURE_PATH)["briefs"]
            if "contract" in case
        }
        for contract in ("direct-change-en", "direct-change-pl"):
            with self.subTest(contract=contract):
                case = cases[contract]
                self.assertEqual(case["expected"], ["review-cycle"])
                self.assertFalse(case["reference_supplied"])

        one_shot = cases["execute-default-pl"]
        self.assertEqual(one_shot["expected"], ["review-cycle"])
        self.assertEqual(one_shot["execution_mode"], "run")
        self.assertFalse(one_shot["reference_supplied"])
        full_review = next(
            case
            for case in fixture(ROUTING_FIXTURE_PATH)["briefs"]
            if case["brief"]
            == "Do a full code review of the whole project and save the audit report"
        )
        self.assertEqual(full_review["expected"], ["extended-code-review"])

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_source_report_template_has_exactly_one_non_docs_owner(self) -> None:
        """OP-06: five non-docs files spelled the source-report contract; one owns it now.

        The subject set is derived — every tracked Markdown file carrying active
        instructions, which is `active_instruction_markdown`'s own class — so a sixth
        home planted in a skill or reference nobody listed here still reddens this.
        `docs/` is exempt for the reason that helper states: a committed report
        legitimately quotes the template it was written from.

        `corpus-sweep`: runs the whole corpus in the whole-tree gate and narrows to
        the staged subject in the staged-artifact gate, by exact record.
        """
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; the tracked sweep has no subjects")
        subjects = active_instruction_markdown(records)
        staged = staged_subject_paths()
        if staged is not None:
            named = [(path.relative_to(ROOT).as_posix(), path) for path in subjects]
            narrowed = narrow_to_staged_subject(named, staged)
            if not narrowed:
                self.skipTest(
                    "the staged subject names no active-instruction Markdown file"
                )
            subjects = [path for _, path in narrowed]
        self.assertTrue(subjects, "the instruction corpus emptied; nothing was swept")
        owners = sorted(
            path.relative_to(ROOT).as_posix()
            for path in subjects
            if SOURCE_REPORT_TEMPLATE_MARKER in read(path)
        )

        if staged is None:
            self.assertEqual(owners, ["operator-brief/SKILL.md"])
        else:
            # Narrowed to the staged subject: the single owner may or may not be
            # among what was staged, but nothing else may claim the marker.
            self.assertIn(owners, ([], ["operator-brief/SKILL.md"]))

        # And every route that used to restate it now names that owner.
        for path in (
            SKILL_PATH,
            ROOT / "impl-guide" / "SKILL.md",
            ENTRY_REFERENCE_PATH,
            INTAKE_REFERENCE_PATH,
        ):
            with self.subTest(pointer=path.name):
                self.assertIn("`operator-brief`", read(path))

    def test_the_owner_keeps_the_three_emission_rules_and_the_route_keeps_its_five(
        self,
    ) -> None:
        """The move is a relocation, not a deletion, in both directions.

        `references/review-cycle-change-entry.md`'s own boundary sentence already named
        what stays with the orchestrator; this asserts the split it describes actually
        holds after the paragraph left.
        """
        owner = normalized(read(OPERATOR_BRIEF_PATH))
        skill = normalized(read(SKILL_PATH))
        for rule in (
            "one stable `OP-nn` per independently verifiable outcome",
            "a matching executable `## Expected effects` row",
            "a complete five-field `## Handoff`",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, owner)
        self.assertIn(
            "dispatch, execution mode, safety, scope, and pause boundaries remain binding here",
            skill,
        )

    def test_each_requested_outcome_gets_a_source_identity(self) -> None:
        entry_reference = normalized(read(ENTRY_REFERENCE_PATH))
        self.assertIn(
            "Keep two outcomes separate when either could pass while the other fails",
            entry_reference,
        )
        self.assertIn(
            "Mint exactly one stable `OP-nn` row per independently verifiable requested outcome",
            entry_reference,
        )
        self.assertIn(
            "`## Expected effects` contains one matching row per finding",
            entry_reference,
        )
        self.assertIn("`## Handoff` has all five fields", entry_reference)

        artifact = parse_report(REPRESENTATIVE_DIRECT_CHANGE_REPORT)
        self.assertTrue(artifact.active)
        self.assertEqual(artifact.errors, [])
        self.assertEqual(artifact.findings, ["OP-01", "OP-02"])
        self.assertEqual(
            artifact.effects,
            [
                f"{FIXTURE_REPORT_RELATIVE}#OP-01",
                f"{FIXTURE_REPORT_RELATIVE}#OP-02",
            ],
        )
        self.assertEqual(set(artifact.handoff), GUARD.HANDOFF_FIELDS)
        self.assertEqual(artifact.handoff["Scope"], "`OP-01`, `OP-02`")

    def test_representative_report_keeps_the_researched_trace_and_preview(self) -> None:
        report = REPRESENTATIVE_DIRECT_CHANGE_REPORT
        headings = (
            "## Brief coverage",
            "## Research evidence",
            "## Conflicts",
            "## Assumptions",
            "## Gate decisions",
            "## Findings",
            "## Expected effects",
            "## Execution preview",
            "## Handoff",
        )
        positions = [report.find(heading) for heading in headings]

        self.assertNotIn(-1, positions)
        self.assertEqual(positions, sorted(positions))
        coverage = section(report, "## Brief coverage")
        preview = section(report, "## Execution preview")
        for brief_id, evidence_id, finding_id in (
            ("B-01", "E-02", "OP-01"),
            ("B-02", "E-03", "OP-02"),
        ):
            with self.subTest(brief=brief_id):
                self.assertRegex(
                    coverage,
                    re.compile(
                        rf"^\| {brief_id} \|.*\b{evidence_id}\b.*\b{finding_id}\b",
                        re.MULTILINE,
                    ),
                )
                self.assertRegex(
                    preview,
                    re.compile(
                        rf"^\| {finding_id} \|.*\b{evidence_id}\b",
                        re.MULTILINE,
                    ),
                )
        self.assertIn("`Web: skip`", section(report, "## Gate decisions"))
        self.assertIn("no assumptions", preview)

    def test_the_handoff_replans_from_the_latest_verification(self) -> None:
        skill = normalized(read(SKILL_PATH))
        plan = read(CAPABILITY_PLAN_PATH)
        plan_without_goal = normalized(without_goal_condition(plan))
        condition = normalized(goal_condition(plan))

        for subject, text in (
            ("review-cycle/SKILL.md", skill),
            (CAPABILITY_PLAN_PATH.name, plan_without_goal),
        ):
            with self.subTest(subject=subject):
                self.assertRegex(
                    text, re.compile(r"(?:latest|newest)[^.]*verify-report", re.I)
                )
                self.assertRegex(
                    text, re.compile(r"/impl-guide[^.]*verify-report", re.I)
                )
                self.assertRegex(
                    text,
                    re.compile(r"(?:becomes|make|replace\w*)[^.]*current guide", re.I),
                )

        self.assertIn("/impl-guide", condition)
        self.assertIn("verify-report", condition)
        self.assertRegex(condition, re.compile(r"(?:najnowsz|latest|newest)", re.I))

    def test_legacy_findings_stay_outside_the_first_guide(self) -> None:
        direct_entry_text = normalized(direct_change_entry(read(SKILL_PATH)))
        entry_reference = normalized(read(ENTRY_REFERENCE_PATH))
        self.assertIn(
            "Use this report as the first `/impl-guide` source", direct_entry_text
        )
        self.assertIn(
            "legacy refs remain integrity evidence outside scope until the scope gate passes",
            direct_entry_text,
        )
        self.assertIn(
            "no legacy ref becomes a card unless the operator passes the scope gate",
            entry_reference,
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_multi_source_delivery_dispatches_without_adopting_legacy_work(
        self,
    ) -> None:
        skill = normalized(read(SKILL_PATH))
        dispatch_reference = normalized(read(DIVERGENT_LEDGER_DISPATCH_PATH))
        phase_reference = normalized(
            read(ROOT / "references" / "prototype-delivery-phase-machine.md")
        )
        dispatch_section = section(read(SKILL_PATH), "### Divergent blocked ledger")
        citations = [
            line.strip()
            for line in dispatch_section.splitlines()
            if "references/divergent-ledger-dispatch.md" in line
        ]
        self.assertEqual(len(citations), 1)
        self.assertTrue(
            set(re.findall(r"\w+", citations[0].casefold())) & CONDITION_MARKERS
        )
        self.assertIn(
            "**MUST** dispatch to `references/prototype-delivery-phase-machine.md`",
            skill,
        )
        self.assertIn(
            "a combined projection closes through original refs", dispatch_reference
        )
        self.assertIn("it is never an effect source", dispatch_reference)
        self.assertIn("Legacy refs remain visible", phase_reference)
        self.assertIn("never become target cards", phase_reference)
        self.assertIn("ends the current run as blocked", phase_reference)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_each_terminator_report_ends_with_one_wrap_up_question(self) -> None:
        text = read(SKILL_PATH)
        heading = "### The four terminators, each ending in a report"
        terminators = section(text, heading)
        questions = [
            line.strip()
            for line in terminators.splitlines()
            if "/session-wrap-up" in line and "?" in line
        ]

        self.assertEqual(len(questions), 1)
        question = questions[0]
        self.assertIn("yes/no", question)
        self.assertIn("Run `/session-wrap-up`?", question)
        self.assertIn("yes runs it", question)
        self.assertIn("no does nothing", question)
        self.assertIn("BLOCKED walkthrough first", question)
        self.assertIn("no new state or auto-run", question)
        self.assertLessEqual(len(question.encode("utf-8")), 150)

        moved = text.replace(question, "", 1)
        gate_heading = "## Operator gates — the loop stops and asks; it never decides"
        moved = moved.replace(gate_heading, f"{gate_heading}\n\n{question}", 1)
        moved_terminators = section(moved, heading)
        self.assertFalse(
            any("/session-wrap-up" in line for line in moved_terminators.splitlines())
        )

    def test_cycle_plan_emits_the_complete_start_and_verify_interface_matrix(
        self,
    ) -> None:
        skill = normalized(read(SKILL_PATH))
        for required in (
            "initial: /start-impl {current guide path}",
            "/start-impl {current guide path} {repair IDs} {exact verify report}",
            "/impl-verify {current guide path} {newer impl report}",
        ):
            with self.subTest(required=required):
                self.assertIn(required, skill)
        # Each path is an argument now, not a line printed before the call: the
        # interface gate opened on 2026-08-08 and the matrix carries one row per
        # step rather than a closed-gate and an open-gate arm.
        for retired in (
            "print/open Verification feedback:",
            "print/open newer impl report",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, skill)

    def test_cycle_plan_preserves_the_explicit_runtime_profile_on_every_plan(
        self,
    ) -> None:
        skill = normalized(read(SKILL_PATH))
        entry_reference = normalized(read(ENTRY_REFERENCE_PATH))
        self.assertIn("| runtime profile | `default` or `promoted` |", skill)
        self.assertIn("**Start profile:** {default | promoted}", skill)
        self.assertIn(
            "/impl-guide {exact source report path} {floor}{PROFILE} --goal", skill
        )
        self.assertIn(
            "/impl-guide docs/audits/operator-findings-YYYYMMDD-HHMM-"
            "{short-scope}.md {floor}{PROFILE}",
            normalized(read(OPERATOR_BRIEF_PATH)),
        )
        self.assertIn("author the source report with `operator-brief`", skill)
        self.assertIn(
            "/impl-guide {newest exact *-verify-report-*.md} {floor}{PROFILE}", skill
        )
        for token in FULL_PROFILE_RULE_TOKENS:
            self.assertIn(token, skill.lower())
        self.assertIn("runtime-profile preservation", skill)
        self.assertIn(
            "/impl-guide {exact report path} {severity floor}{PROFILE} --goal",
            entry_reference,
        )
        self.assertIn("placeholder never persists", entry_reference)

    def test_every_full_reaudit_replan_preserves_floor_and_profile(self) -> None:
        skill_raw = read(SKILL_PATH)
        full = normalized(
            section(skill_raw, "### `full` — opt-in, from a review to a re-audit")
        )
        cycle_plan = normalized(
            next(
                block
                for block in re.findall(
                    r"```markdown\n(.*?)\n```", skill_raw, re.DOTALL
                )
                if "# Cycle plan" in block
            )
        )
        goal_raw = read(ROOT / "references" / "goal-loop.md")
        goal_playbook = normalized(
            next(
                block
                for block in re.findall(r"```markdown\n(.*?)\n```", goal_raw, re.DOTALL)
                if "# Goal —" in block
            )
        )
        goal_condition_text = normalized(
            next(
                block
                for block in re.findall(r"```text\n(.*?)\n```", goal_raw, re.DOTALL)
                if "<exact-redo-report>" in block
            )
        )
        phase_reference = normalized(
            section(
                read(ROOT / "references" / "prototype-delivery-phase-machine.md"),
                "### Full-pipeline closing re-audit",
            )
        )

        invocation_surfaces = {
            "full route": (
                full,
                "/impl-guide {fresh report} {floor}{PROFILE}",
                "{fresh report}",
            ),
            "cycle plan": (
                cycle_plan,
                "/impl-guide {fresh report} {floor}{PROFILE}",
                "{fresh report}",
            ),
            "Goal playbook": (
                goal_playbook,
                "/impl-guide {exact redo report} {floor}{PROFILE}",
                "{exact redo report}",
            ),
            "phase reference": (
                phase_reference,
                "/impl-guide {exact fresh code-review report} {floor}{PROFILE}",
                "{exact fresh code-review report}",
            ),
        }
        expected_profile_bindings = {
            "default_empty": 1,
            "promoted_suffix": 1,
            "default_suffix": 0,
            "promoted_empty": 0,
        }
        for surface, (body, command, report_path) in invocation_surfaces.items():
            with self.subTest(surface=surface):
                self.assertIn(command, body)
                for token in FULL_PROFILE_RULE_TOKENS:
                    self.assertIn(token, body.lower())
                self.assertFalse(contains_vendor_model(body))
                self.assertEqual(
                    full_profile_binding_counts(body),
                    expected_profile_bindings,
                    f"{surface} must bind default to an empty suffix and promoted "
                    "to the exact runtime-profile suffix, never the reverse",
                )
                for start_profile, suffix in (
                    ("default", ""),
                    ("promoted", " --runtime-profile promoted"),
                ):
                    with self.subTest(surface=surface, start_profile=start_profile):
                        resolved = command.replace("{floor}", "medium").replace(
                            "{PROFILE}", suffix
                        )
                        self.assertEqual(
                            resolved,
                            f"/impl-guide {report_path} medium{suffix}",
                        )
                        self.assertNotIn("{PROFILE}", resolved)
                        self.assertFalse(contains_vendor_model(resolved))

        condition_command = "/impl-guide <exact-redo-report> <severity_floor><PROFILE>"
        self.assertIn(condition_command, goal_condition_text)
        self.assertIn('PROFILE="" dla start_profile=default', goal_condition_text)
        self.assertIn(
            'PROFILE=" --runtime-profile promoted" dla start_profile=promoted',
            goal_condition_text,
        )
        self.assertIn("nie wpisuj nazwy modelu ani dostawcy", goal_condition_text)
        self.assertFalse(contains_vendor_model(goal_condition_text))
        self.assertEqual(
            full_profile_binding_counts(goal_condition_text),
            expected_profile_bindings,
            "Goal condition must preserve the same default/promoted suffix mapping",
        )
        for start_profile, suffix in (
            ("default", ""),
            ("promoted", " --runtime-profile promoted"),
        ):
            with self.subTest(surface="Goal condition", start_profile=start_profile):
                resolved = condition_command.replace(
                    "<severity_floor>", "medium"
                ).replace("<PROFILE>", suffix)
                self.assertEqual(
                    resolved,
                    f"/impl-guide <exact-redo-report> medium{suffix}",
                )
                self.assertNotIn("<PROFILE>", resolved)
                self.assertFalse(contains_vendor_model(resolved))

    def test_every_iteration_prints_exact_open_set_deltas_and_target_refs(self) -> None:
        skill = read(SKILL_PATH)
        progress = normalized(
            section(skill, "### 1. The progress measure is the open set, not its count")
        )
        self.assertIn("exact ref set `O(n)`", progress)
        self.assertRegex(
            progress, re.compile(r"left\(n\)\s*=\s*O\(n-1\)\s*\\\s*O\(n\)")
        )
        self.assertRegex(
            progress, re.compile(r"entered\(n\)\s*=\s*O\(n\)\s*\\\s*O\(n-1\)")
        )
        # `O(n)` alone is bounded to a digest plus cardinality, the form
        # `references/prototype-delivery-phase-machine.md` pins; the three
        # remaining set columns keep their exact identities.
        self.assertIn(
            "| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |",
            skill,
        )

        plan = read(CAPABILITY_PLAN_PATH)
        condition = goal_condition(plan)
        for token in ("O(n)", "left(n)", "entered(n)"):
            with self.subTest(token=token):
                self.assertIn(token, condition)
        self.assertRegex(
            condition,
            re.compile(r"target subset|podzbioru docelowego", re.IGNORECASE),
        )

    def test_the_capability_plan_records_a_reachable_commit(self) -> None:
        plan = read(CAPABILITY_PLAN_PATH)
        match = re.search(r"^\*\*Commit:\*\*\s+`?([0-9a-f]{40})`?", plan, re.MULTILINE)
        self.assertIsNotNone(match, "the capability plan records no exact commit")
        assert match is not None
        result = subprocess.run(
            ["git", "cat-file", "-t", match.group(1)],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "commit")

    def test_the_direct_entry_runs_by_default_and_plan_only_stops_before_impl(
        self,
    ) -> None:
        skill = read(SKILL_PATH)
        boundary = normalized(
            section(skill, "## Execution ownership and pause boundary")
        )
        direct_entry_text = normalized(direct_change_entry(skill))
        self.assertIn("defaults to `run`", boundary)
        self.assertIn("do not ask for another prompt", boundary)
        self.assertIn("Bare planning language", boundary)
        self.assertIn("`plan-only` stops before `/start-impl`", boundary)
        self.assertIn("invoke every legal next skill", boundary)
        self.assertIn("In `run`, invoke `/impl-guide`", direct_entry_text)
        self.assertIn("`plan-only` invokes the first `/impl-guide`", direct_entry_text)
        self.assertIn("embedding that same condition", normalized(skill))
        self.assertIn("never a second one", normalized(skill))
        self.assertIn(
            "Before planning, author the source report with `operator-brief`",
            normalized(skill),
        )

        procedure = section(skill, "## Procedure")
        step_6 = procedure.index("6. Save")
        step_7 = procedure.index("7. `run`")
        self.assertLess(step_6, step_7)
        self.assertIn("`plan-only` prints the package and stops", procedure)

    def test_every_tagged_mode_brief_matches_the_mode_resolution_rule(self) -> None:
        cases = [
            case
            for case in fixture(ROUTING_FIXTURE_PATH)["briefs"]
            if "execution_mode" in case
        ]
        self.assertEqual(
            {case["execution_mode"] for case in cases},
            {"run", "plan-only", "no-delivery"},
        )
        stop_markers = (
            "plan-only",
            "do not implement",
            "tylko zaplanuj",
            "bez implementacji",
            "nie implementuj",
        )
        for case in cases:
            brief = case["brief"].lower()
            with self.subTest(brief=case["brief"]):
                if case["request_kind"] == "meta-question":
                    derived_mode = "no-delivery"
                elif any(marker in brief for marker in stop_markers):
                    derived_mode = "plan-only"
                else:
                    derived_mode = "run"
                self.assertEqual(case["execution_mode"], derived_mode)

        contracts = {case.get("contract"): case for case in cases}
        self.assertEqual(contracts["planning-default-run-pl"]["execution_mode"], "run")
        self.assertEqual(
            contracts["meta-question-no-delivery"]["execution_mode"], "no-delivery"
        )
        self.assertEqual(
            contracts["interrogative-action-run-pl"]["execution_mode"], "run"
        )
        self.assertTrue(contracts["interrogative-action-run-pl"]["brief"].endswith("?"))
        self.assertEqual(
            contracts["explicit-plan-only-pl"]["execution_mode"], "plan-only"
        )
        self.assertEqual(
            contracts["delivery-guide-default-run"]["execution_mode"], "run"
        )
        self.assertEqual(
            contracts["delivery-verification-default-run"]["execution_mode"], "run"
        )
        self.assertEqual(
            contracts["delivery-guide-explicit-plan-only"]["execution_mode"],
            "plan-only",
        )
        for contract in (
            "delivery-guide-default-run",
            "delivery-verification-default-run",
            "delivery-guide-explicit-plan-only",
        ):
            with self.subTest(delivery_contract=contract):
                self.assertTrue(contracts[contract]["reference_supplied"])
                self.assertIn("docs/impl-guides/", contracts[contract]["brief"])
        one_shot = contracts["execute-default-pl"]["brief"].lower()
        for observable in ("ponowienie", "powód błędu", "test regresji"):
            self.assertIn(observable, one_shot)

    def test_entry_route_selection_has_all_five_decision_cases(self) -> None:
        skill = normalized(read(SKILL_PATH))
        entry = normalized(read(ENTRY_REFERENCE_PATH))
        cases = {
            "delivery": "An explicitly named existing report or guide selects `delivery`",
            "direct-change": "outcomes without reference evidence defining them",
            "capability": "Select `capability` automatically when the request binds an outcome to a supplied reference",
            "nearby-reference": "mere nearby or integrity evidence does not select it",
            "full": "`full` needs explicit opt-in",
        }
        for name, phrase in cases.items():
            with self.subTest(route=name):
                haystack = skill if name == "full" else entry
                self.assertIn(phrase, haystack)

    def test_midflight_delivery_reuses_the_existing_guide_for_goal_bootstrap(
        self,
    ) -> None:
        cycle = normalized(read(SKILL_PATH))
        planner_raw = read(ROOT / "impl-guide" / "SKILL.md")
        resume_contract = normalized(
            section(planner_raw, "### Goal-resume input (only with `--goal`)")
        )
        goal_step = normalized(
            section(
                planner_raw, "### Step 7: Goal handoff package (only with `--goal`)"
            )
        )
        goal_loop = normalized(read(ROOT / "references" / "goal-loop.md"))
        self.assertIn(
            "exact active implementation guide or verification report",
            resume_contract,
        )
        self.assertIn("Skip Steps 1–6 and run Step 7", resume_contract)
        for field in ("`**Goal doc:**`", "`**First guide:**`", "`**Parent cycle:**`"):
            with self.subTest(field=field):
                self.assertIn(field, resume_contract)
        self.assertIn("severity floor/filter", resume_contract)
        self.assertIn("`**Start profile:**`", resume_contract)
        for token in ("goal-doc and parent agree", "roots", "floor", "profile", "BCs"):
            with self.subTest(resume_agreement=token):
                self.assertIn(token, resume_contract)
        self.assertIn("embedded condition", resume_contract)
        self.assertIn("without rewriting", resume_contract)
        self.assertIn("only when no package exists", resume_contract)
        self.assertIn("path is absent", resume_contract)
        self.assertIn("ambiguity fails closed", resume_contract)
        self.assertIn("without duplicating a guide/goal-doc", resume_contract)
        self.assertIn(
            "without duplicating a guide/goal-doc or parsing either input as source findings",
            resume_contract,
        )
        self.assertIn("is `BLOCKED`, never discovery", resume_contract)
        self.assertIn("never discovery", resume_contract)
        self.assertIn("Create it only when absent", goal_step)
        self.assertIn("never overwrite, duplicate, or silently fork it", goal_step)
        self.assertIn("Reuse its embedded condition byte-for-byte", goal_loop)
        self.assertIn(
            "None permits overwriting or forking immutable acceptance criteria",
            goal_loop,
        )
        self.assertIn("For guide/verification resume, resolve the guide/sources", cycle)
        self.assertIn(
            "/impl-guide {exact current guide or verification report} --goal", cycle
        )

    def test_delivery_resume_defaults_to_run_and_replays_the_committed_phase(
        self,
    ) -> None:
        cycle = normalized(read(SKILL_PATH))
        goal_loop = normalized(read(ROOT / "references" / "goal-loop.md"))
        self.assertIn(
            "requested outcomes or an actionable named delivery artifact defaults to `run`",
            cycle,
        )
        self.assertIn(
            "| execution mode | `run` or `plan-only` | actionable change or delivery artifact → `run` |",
            cycle,
        )
        self.assertIn(
            "replay committed evidence through the oracle to derive clean, dirty, or IV phase",
            cycle,
        )
        self.assertIn(
            "seed its exact linked impl + verify reports; never infer `implement` from a path",
            cycle,
        )
        self.assertIn(
            "replay its committed implementation and verification ancestry",
            goal_loop,
        )

    def test_full_plan_only_runs_the_opening_review_to_build_its_package(self) -> None:
        cycle_raw = read(SKILL_PATH)
        cycle = normalized(cycle_raw)
        self.assertIn(
            "`full` runs fresh `/extended-code-review` in **both** modes and captures its report",
            cycle,
        )
        self.assertIn("Invoke `/impl-guide ... --goal` in both modes", cycle)
        self.assertIn(
            "`plan-only` prints the package and stops before `/start-impl`", cycle
        )
        procedure = normalized(section(cycle_raw, "## Procedure"))
        opener = procedure.index("2. Read the delivery entry; `full` runs fresh")
        package = procedure.index("5. Invoke `/impl-guide ... --goal` in both modes")
        plan_only_stop = procedure.index(
            "`plan-only` prints the package and stops before `/start-impl`"
        )
        run_activation = procedure.index("7. `run` activates Goal")
        self.assertLess(opener, package)
        self.assertLess(package, plan_only_stop)
        self.assertLess(plan_only_stop, run_activation)

    def test_full_route_has_a_compatible_opening_and_closing_code_review(self) -> None:
        cycle = normalized(read(SKILL_PATH))
        phase_reference = normalized(
            read(ROOT / "references" / "prototype-delivery-phase-machine.md")
        )
        self.assertIn(
            "| opening review | `extended-code-review` | none | `full` only", cycle
        )
        self.assertIn(
            "/extended-code-review` — establishes the versioned code audit", cycle
        )
        self.assertIn("code re-review (`full` only)", cycle)
        self.assertIn(
            "`full` runs fresh `/extended-code-review` in **both** modes", cycle
        )
        self.assertIn("`/redo-code-review`; target CRs:", cycle)
        self.assertIn("`/impl-guide {fresh report} {floor}{PROFILE}`", cycle)
        self.assertIn("`accept_full_reaudit`", cycle)
        self.assertIn("requires_closing_reaudit=True", phase_reference)
        self.assertIn("preserving the cycle-wide `delivery_round`", phase_reference)

    def test_new_repository_artifacts_are_english_except_for_the_goal_condition(
        self,
    ) -> None:
        plan = read(CAPABILITY_PLAN_PATH)
        condition = goal_condition(plan)
        report = REPRESENTATIVE_DIRECT_CHANGE_REPORT

        self.assertIsNone(POLISH_REPOSITORY_WORD.search(report))
        self.assertIsNone(
            POLISH_REPOSITORY_WORD.search(without_goal_condition(plan)),
            "Polish repository prose escaped the operator-facing Goal condition",
        )
        self.assertIsNotNone(
            POLISH_REPOSITORY_WORD.search(condition),
            "the documented operator-facing Goal condition is no longer Polish",
        )

        mutated = report.replace(
            "Failed payments need a retry action",
            "Bazowy raport wymaga retry action",
            1,
        )
        self.assertIsNotNone(
            POLISH_REPOSITORY_WORD.search(mutated),
            "the language guard cannot detect its representative Polish mutation",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_real_guard_rejects_a_missing_expected_effect(self) -> None:
        mutated = REPRESENTATIVE_DIRECT_CHANGE_REPORT.replace(
            f"{OP_02_EFFECT_ROW}\n", "", 1
        )
        self.assertNotEqual(mutated, REPRESENTATIVE_DIRECT_CHANGE_REPORT)
        artifact = parse_report(mutated)
        self.assertIn(
            "## Expected effects: every emitted finding needs one row; missing: "
            f"{FIXTURE_REPORT_RELATIVE}#OP-02",
            artifact.errors,
        )

    def test_review_cycle_delegates_emission_and_is_a_recorded_delivery_gap(
        self,
    ) -> None:
        """`OP-06`/`IMPL-06`: the source-report contract has one owner, and it is not this skill.

        This assertion is the inverse of the one it replaces, deliberately. Brief `B-02` asked
        for authoring to move into its own skill so `review-cycle` "uses that skill instead of
        carrying its own copy"; `IMPL-06` moved the operator-findings paragraph and its fenced
        template into `operator-brief` and left a pointer. `review-cycle` consequently defines
        none of the five Handoff fields and documents no guard-registerable row, so
        `RequiredEvidenceTests` would fail on it as an `evidence_skills` member. The pair below
        keeps that a decided fact rather than a drifted one: membership is asserted on both
        sides, and the `gaps` reason must be non-empty, because an empty reason is how a family
        member silently stops being checked for anything.
        """
        delivery = fixture(FAMILIES_FIXTURE_PATH)["families"]["delivery"]
        self.assertNotIn("review-cycle", delivery["evidence_skills"])
        self.assertIn("review-cycle", delivery["gaps"])
        self.assertTrue(delivery["gaps"]["review-cycle"].strip())
        self.assertIn("operator-brief", delivery["evidence_skills"])

    def test_the_committed_capability_report_remains_immutable(self) -> None:
        result = subprocess.run(
            [
                "git",
                "diff",
                "--exit-code",
                IMMUTABLE_REPORT_BASE,
                "--",
                HISTORICAL_REPORT_PATH,
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_contract_mutations_redden_the_exact_named_set(self) -> None:
        probes = (
            (
                "test_both_change_routes_dispatch_to_shared_research_before_op_emission",
                ENTRY_REFERENCE_PATH,
                "**MUST** read and complete",
                "may read",
            ),
            (
                "test_a_capability_brief_requires_reference_evidence",
                SKILL_PATH,
                "artifact or specification",
                "optional evidence",
            ),
            (
                "test_a_direct_change_brief_needs_no_review_or_reference",
                SKILL_PATH,
                "without reference evidence",
                "with required reference evidence",
            ),
            (
                "test_the_handoff_replans_from_the_latest_verification",
                CAPABILITY_PLAN_PATH,
                "the emitted guide replaces `{current guide}`",
                "the emitted guide supplements `{current guide}`",
            ),
            (
                "test_legacy_findings_stay_outside_the_first_guide",
                SKILL_PATH,
                "as the first\n`/impl-guide` source; legacy refs remain integrity evidence outside scope",
                "in every open report; legacy refs enter planning scope",
            ),
            # IMPL-06's two subjects: the template's single owner, and the pointer
            # `review-cycle` keeps in its place. Both must be load-bearing, or the
            # move would read as done while either half quietly vanished.
            (
                "test_the_source_report_template_has_exactly_one_non_docs_owner",
                OPERATOR_BRIEF_PATH,
                SOURCE_REPORT_TEMPLATE_MARKER,
                "# Operator findings report",
            ),
            (
                "test_the_direct_entry_runs_by_default_and_plan_only_stops_before_impl",
                SKILL_PATH,
                "author the source report with `operator-brief`",
                "write the source report here",
            ),
        )
        original_read = read

        for method_name, target_path, old, new in probes:
            with self.subTest(method=method_name):
                self.assertIn(old, original_read(target_path))

                def mutated_read(
                    path: Path,
                    *,
                    expected_path: Path = target_path,
                    needle: str = old,
                    replacement: str = new,
                ) -> str:
                    text = original_read(path)
                    if path == expected_path:
                        return text.replace(needle, replacement, 1)
                    return text

                case = self.__class__(method_name)
                with (
                    mock.patch(f"{__name__}.read", side_effect=mutated_read),
                    self.assertRaises(AssertionError),
                ):
                    getattr(case, method_name)()


@gate_scope(STAGED_ARTIFACT_SCOPE)
class HandoverExclusionContractTests(unittest.TestCase):
    """IMPL-07: precedence is insufficient unless it also prevents side effects."""

    BOUNDARY = "## Future Review Cycle handover boundary"
    FORBIDDEN = (
        "specification",
        "operator source",
        "implementation guide",
        "Goal",
        "parent cycle",
        "decision report",
        "admission",
        "gate run",
        "any lifecycle side effect",
    )

    def handover_text(self) -> str:
        return read(ROOT / "handover" / "SKILL.md")

    def defects(self, texts: dict[Path, str]) -> set[str]:
        handover = texts[ROOT / "handover" / "SKILL.md"]
        operator = normalized(texts[OPERATOR_BRIEF_PATH])
        cycle = normalized(texts[SKILL_PATH])
        defects: set[str] = set()
        boundary = handover.split(self.BOUNDARY, 1)
        if len(boundary) != 2:
            defects.add("handover boundary")
        else:
            text = normalized(boundary[1].split("## Step 1", 1)[0])
            if not all(item in text for item in self.FORBIDDEN):
                defects.add("handover boundary")
        if not all(
            token in operator
            for token in (
                "Future Review Cycle handover",
                "`handover`",
                "creates no specification or source",
                "admits no package, gate run, or lifecycle artifact",
            )
        ):
            defects.add("operator-brief redirect")
        if not all(
            token in cycle
            for token in (
                "Future Review Cycle handover",
                "`handover`",
                "create a package, admission, gate run, or lifecycle artifact",
            )
        ):
            defects.add("review-cycle redirect")
        return defects

    def test_future_cycle_handover_refuses_every_pre_receiving_side_effect(
        self,
    ) -> None:
        texts = {
            ROOT / "handover" / "SKILL.md": self.handover_text(),
            OPERATOR_BRIEF_PATH: read(OPERATOR_BRIEF_PATH),
            SKILL_PATH: read(SKILL_PATH),
        }
        self.assertEqual(self.defects(texts), set())
        text = texts[ROOT / "handover" / "SKILL.md"]
        self.assertIn(self.BOUNDARY, text)
        boundary = normalized(text.split(self.BOUNDARY, 1)[1].split("## Step 1", 1)[0])
        self.assertIn("Before that session begins", boundary)
        self.assertIn("cannot create", boundary)
        for redirect in (OPERATOR_BRIEF_PATH, SKILL_PATH):
            with self.subTest(redirect=redirect.name):
                self.assertIn("Future Review Cycle handover", read(redirect))
                self.assertIn("`handover`", read(redirect))
        for item in self.FORBIDDEN:
            with self.subTest(item=item):
                self.assertIn(item, boundary)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_one_byte_restored_boundary_mutation_reddens_without_changing_precedence(
        self,
    ) -> None:
        originals = {
            ROOT / "handover" / "SKILL.md": self.handover_text(),
            OPERATOR_BRIEF_PATH: read(OPERATOR_BRIEF_PATH),
            SKILL_PATH: read(SKILL_PATH),
        }
        probes = (
            (ROOT / "handover" / "SKILL.md", "handover boundary"),
            (OPERATOR_BRIEF_PATH, "operator-brief redirect"),
            (SKILL_PATH, "review-cycle redirect"),
        )
        for path, expected in probes:
            with self.subTest(path=path.name):
                mutated = dict(originals)
                mutated[path] = mutated[path].replace("gate run", "gate-run", 1)
                self.assertNotEqual(mutated[path], originals[path])
                self.assertEqual(self.defects(mutated), {expected})
        self.assertEqual(
            self.defects(originals), set(), "byte-restored exclusion probes"
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class ReviewCycleRoutingConsumptionTests(unittest.TestCase):
    """IMPL-07: Review Cycle points to the policy owner and does not recreate one."""

    POLICY = "references/runtime-execution.md` → `## Task-class routing policy"
    CONSUMER = "Keep model selection there"

    def defects(self, text: str) -> set[str]:
        defects: set[str] = set()
        collapsed = " ".join(text.split())
        if self.POLICY not in collapsed:
            defects.add("canonical policy citation")
        if self.CONSUMER not in collapsed:
            defects.add("consumer-only declaration")
        if re.search(
            r"(?im)^\|\s*(?:Task class|coordination|planning|implementation|mechanical evidence "
            r"gathering|semantic review|independent verification|outcome measurement|"
            r"synthesis/integration|gates)\s*\|",
            text,
        ):
            defects.add("copied task-class matrix")
        if "resolver" in text or "model matrix" in text:
            defects.add("local resolver or vendor matrix")
        if contains_vendor_model(text):
            defects.add("vendor model mapping")
        return defects

    def test_review_cycle_consumes_the_single_runtime_policy_home(self) -> None:
        text = read(SKILL_PATH)
        self.assertEqual(self.defects(text), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_one_byte_restored_consumer_mutation_reddens_without_changing_policy_citation(
        self,
    ) -> None:
        original = read(SKILL_PATH)
        for task_class in ("planning", "coordination"):
            with self.subTest(task_class=task_class):
                mutated = original.replace(
                    "## Input",
                    f"| {task_class} | local copy |\n\n## Input",
                    1,
                )
                self.assertNotEqual(mutated, original)
                self.assertEqual(self.defects(mutated), {"copied task-class matrix"})
        self.assertEqual(
            self.defects(read(SKILL_PATH)), set(), "byte-restored consumer probe"
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class SourceAuthoringJudgmentRoutingTests(unittest.TestCase):
    """LCR-06: change-entry source authoring is dispatched to a judgment owner.

    OP rows, severity and Expected effects are scope/DoD interpretation, so the
    coordinator hands that authoring to the resolved judgment owner with the operator's
    original request and keeps intake transport and operator gates.
    """

    NAMES = ("Independent judgment routing", "judgment-routing.md")
    KEEPS = "keeps intake transport and operator gates"

    @classmethod
    def reading(cls, skill: str, brief: str, entry: str) -> dict[str, object]:
        def names(text: str) -> bool:
            return any(name in text for name in cls.NAMES)

        paragraphs = [
            paragraph
            for paragraph in re.split(r"\n\s*\n", skill)
            if "author the source report with" in paragraph
        ]
        return {
            "source-authoring paragraph": [names(p) for p in paragraphs],
            "paragraph keeps transport and gates": [
                cls.KEEPS in " ".join(p.split()) for p in paragraphs
            ],
            "operator-brief/SKILL.md": names(brief),
            "references/review-cycle-change-entry.md": names(entry),
        }

    def texts(self) -> dict[str, str]:
        return {
            "source-authoring paragraph": read(SKILL_PATH),
            "operator-brief/SKILL.md": read(OPERATOR_BRIEF_PATH),
            "references/review-cycle-change-entry.md": read(ENTRY_REFERENCE_PATH),
        }

    def read_all(self, texts: dict[str, str]) -> dict[str, object]:
        return self.reading(
            texts["source-authoring paragraph"],
            texts["operator-brief/SKILL.md"],
            texts["references/review-cycle-change-entry.md"],
        )

    def test_every_authoring_surface_routes_to_the_judgment_owner(self) -> None:
        self.assertEqual(
            self.read_all(self.texts()),
            {
                "source-authoring paragraph": [True],
                "paragraph keeps transport and gates": [True],
                "operator-brief/SKILL.md": True,
                "references/review-cycle-change-entry.md": True,
            },
        )

    def test_each_surface_is_load_bearing_alone(self) -> None:
        expected = self.read_all(self.texts())
        for surface in self.texts():
            with self.subTest(surface=surface):
                texts = self.texts()
                for name in self.NAMES:
                    texts[surface] = texts[surface].replace(name, "x")
                observed = self.read_all(texts)
                flipped = {key for key in expected if observed[key] != expected[key]}
                self.assertEqual(flipped, {surface})

    def test_dropping_the_coordinator_boundary_is_named(self) -> None:
        texts = self.texts()
        texts["source-authoring paragraph"] = " ".join(
            texts["source-authoring paragraph"].split()
        ).replace(self.KEEPS, "hands over everything")
        self.assertEqual(
            self.read_all(texts)["paragraph keeps transport and gates"], [False]
        )


SCHEDULING_HEADING = "## Scheduling the next invocations"
SCHEDULING_REFERENCE_PATH = ROOT / "references" / "review-cycle-scheduling.md"
PHASE_CONTRACT_PATH = ROOT / "references" / "review-cycle-phase-contract.py"
RUNTIME_REFERENCE_PATH = ROOT / "references" / "runtime-execution.md"
CONCURRENCY_HEADING = "## Cross-invocation concurrency"
# The verbatim reader of
# docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md#OP-03, kept as
# the pattern it actually is so this test measures the finding's own observable rather
# than a paraphrase of it.
SCHEDULING_HEADING_PATTERN = re.compile(r"schedul|concurren|overlap|parallel", re.I)
SCHEDULING_REASONS = (
    "not legal yet",
    "legal but conflicting",
    "deliberately serialised",
)
PHASE_CONTRACT_ENTRY_POINTS = (
    "classify_open_lineage",
    "select_repair_cards",
    "plan_implementation_invocation",
    "plan_verification_invocation",
)


def markdown_tables(text: str) -> list[tuple[tuple[str, ...], list[tuple[str, ...]]]]:
    """Every pipe table in `text`, as (header cells, body rows)."""

    def cells(line: str) -> tuple[str, ...]:
        return tuple(cell.strip() for cell in line.strip().strip("|").split("|"))

    tables: list[tuple[tuple[str, ...], list[tuple[str, ...]]]] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines) - 1:
        line = lines[index].strip()
        divider = lines[index + 1].strip()
        if line.startswith("|") and re.fullmatch(r"\|[\s:|-]+\|", divider):
            header = cells(line)
            rows: list[tuple[str, ...]] = []
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                rows.append(cells(lines[index]))
                index += 1
            tables.append((header, rows))
            continue
        index += 1
    return tables


@gate_scope(STAGED_ARTIFACT_SCOPE)
class ReviewCycleSchedulingContractTests(unittest.TestCase):
    """IMPL-26: the orchestrator derives its inter-invocation schedule and prints why.

    `docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md#OP-03`
    measured `[]` for a heading sweep of `review-cycle/SKILL.md`: the toolkit's only
    bounded orchestrator had no step deciding what may run at the same time, so the
    schedule was re-derived by judgement every round.
    """

    def setUp(self) -> None:
        self.skill = read(SKILL_PATH)
        self.section = section(self.skill, SCHEDULING_HEADING)
        self.reference = read(SCHEDULING_REFERENCE_PATH)

    def test_the_source_reader_now_finds_a_scheduling_heading(self) -> None:
        headings = [
            heading
            for heading in re.findall(r"^#{2,3} .+", self.skill, re.M)
            if SCHEDULING_HEADING_PATTERN.search(heading)
        ]
        self.assertNotEqual(
            headings, [], "OP-03's reader still measures its emission []"
        )
        self.assertIn(SCHEDULING_HEADING, headings)

    def test_the_step_carries_three_reasons_it_never_collapses(self) -> None:
        collapsed = normalized(self.section)
        for reason in SCHEDULING_REASONS:
            self.assertIn(f"`{reason}`", collapsed, f"the step drops {reason!r}")
        self.assertEqual(len(set(SCHEDULING_REASONS)), 3)
        self.assertRegex(
            collapsed,
            r'never (?:collapsed into )?one "skipped"',
            "the three reasons may collapse into one undifferentiated exclusion",
        )

    def test_legality_is_derived_by_calling_the_phase_contract(self) -> None:
        self.assertIn("`references/review-cycle-phase-contract.py`", self.section)
        contract = read(PHASE_CONTRACT_PATH)
        for entry_point in PHASE_CONTRACT_ENTRY_POINTS:
            with self.subTest(entry_point=entry_point):
                self.assertIn(
                    f"`{entry_point}`",
                    self.reference,
                    "the procedure does not name the call it derives legality from",
                )
                self.assertIn(
                    f"def {entry_point}(",
                    contract,
                    "the procedure cites a phase-contract call that no longer exists",
                )

    def test_the_procedure_reaches_the_cross_invocation_concurrency_home(self) -> None:
        self.assertIn(f"`{CONCURRENCY_HEADING}`", self.reference)
        self.assertIn(
            f"\n{CONCURRENCY_HEADING}\n",
            read(RUNTIME_REFERENCE_PATH),
            "serialisation is derived from a heading its owner no longer carries",
        )

    def test_the_worked_example_returns_three_rows_carrying_three_reasons(self) -> None:
        schedules = [
            rows
            for header, rows in markdown_tables(self.reference)
            if header[:1] == ("Rank",)
        ]
        self.assertEqual(len(schedules), 1, "expected exactly one worked schedule")
        rows = schedules[0]
        self.assertEqual(len(rows), 3, "the three-candidate example lost a candidate")
        reasons = [
            next(
                (reason for reason in SCHEDULING_REASONS if f"`{reason}`" in row[-1]),
                "",
            )
            for row in rows
        ]
        self.assertEqual(sorted(reasons), sorted(SCHEDULING_REASONS))
        refused = rows[reasons.index("not legal yet")]
        self.assertIn("review-cycle-phase-contract.py", refused[-1])
        conflicting = rows[reasons.index("legal but conflicting")]
        self.assertRegex(conflicting[-1], r"`[\w./-]+\.(?:md|py)`")

    def test_a_single_candidate_and_no_candidate_both_still_print(self) -> None:
        edges = normalized(section(self.reference, "## Edge cases"))
        self.assertIn("one-row schedule", edges)
        self.assertIn("Never print an empty schedule with no explanation.", edges)

    def test_the_procedure_is_cited_only_when_the_step_runs(self) -> None:
        citing = [
            sentence
            for sentence in re.split(r"(?<=[.!?])\s+", normalized(self.section))
            if "references/review-cycle-scheduling.md" in sentence
        ]
        self.assertEqual(len(citing), 1, "expected one citation of the procedure")
        self.assertRegex(
            citing[0],
            r"^(?:When|If|Whenever)\b",
            "an unconditional read puts the procedure on every invocation's context",
        )

    @staticmethod
    def authority_defects(section_text: str) -> set[str]:
        """What the section would have to say to claim authority it does not have."""
        collapsed = normalized(section_text)
        defects: set[str] = set()
        if "never widens scope" not in collapsed:
            defects.add("scope boundary missing")
        if "the contract refuses stays refused" not in collapsed:
            defects.add("refusal boundary missing")
        if re.search(
            r"may (?:widen|extend|broaden) (?:the )?scope|"
            r"(?:override|overrule|ignore|bypass) (?:the |a )?(?:phase )?contract|"
            r"schedul\w*[^.]{0,40}\banyway\b",
            collapsed,
            re.I,
        ):
            defects.add("claims authority the contract does not grant")
        return defects

    def test_the_section_claims_no_scope_or_refusal_authority(self) -> None:
        self.assertEqual(self.authority_defects(self.section), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_dropping_either_boundary_or_claiming_authority_reddens(self) -> None:
        self.assertEqual(
            self.authority_defects(
                normalized(self.section).replace("it never widens scope, and ", "")
            ),
            {"scope boundary missing"},
        )
        self.assertEqual(
            self.authority_defects(
                normalized(self.section).replace(
                    "a candidate the contract refuses stays refused",
                    "a refused candidate may be scheduled anyway",
                )
            ),
            {
                "refusal boundary missing",
                "claims authority the contract does not grant",
            },
        )
        self.assertEqual(
            self.authority_defects(section(read(SKILL_PATH), SCHEDULING_HEADING)),
            set(),
            "byte-restored section probe",
        )


if __name__ == "__main__":
    unittest.main()
