"""Executable contract for Review Cycle's direct-change entry.

The skill is an emitter, not an executor. These tests therefore pin the source-report
and cycle-plan contracts it documents, exercise one representative emitted report
through the real lifecycle parser, and keep the routing examples in the behavioural
fixture connected to the direct-entry rules.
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

from tests.support import load_guard


ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "review-cycle" / "SKILL.md"
ENTRY_REFERENCE_PATH = ROOT / "references" / "review-cycle-change-entry.md"
INTAKE_REFERENCE_PATH = ROOT / "references" / "operator-intake-research.md"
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
        self.assertIn("the first `/impl-guide` source", normalized(skill))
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
        full_review = next(
            case
            for case in fixture(ROUTING_FIXTURE_PATH)["briefs"]
            if case["brief"]
            == "Do a full code review of the whole project and save the audit report"
        )
        self.assertEqual(full_review["expected"], ["extended-code-review"])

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
            "Root the first `/impl-guide` only in this report", direct_entry_text
        )
        self.assertIn(
            "legacy refs remain integrity evidence outside scope until the scope gate passes",
            direct_entry_text,
        )
        self.assertIn(
            "no legacy ref becomes a card unless the operator passes the scope gate",
            entry_reference,
        )

    def test_multi_source_delivery_dispatches_without_adopting_legacy_work(
        self,
    ) -> None:
        skill = normalized(read(SKILL_PATH))
        phase_reference = normalized(
            read(ROOT / "references" / "prototype-delivery-phase-machine.md")
        )
        self.assertIn(
            "**MUST** dispatch to `references/prototype-delivery-phase-machine.md`",
            skill,
        )
        self.assertIn("a combined projection closes through original refs", skill)
        self.assertIn("it is never an effect source", skill)
        self.assertIn("Legacy refs remain visible", phase_reference)
        self.assertIn("never become target cards", phase_reference)
        self.assertIn("ends the current run as blocked", phase_reference)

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
        self.assertIn(
            "| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |",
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

    def test_the_direct_entry_emits_but_never_auto_invokes(self) -> None:
        skill = read(SKILL_PATH)
        boundary = normalized(
            section(skill, "## The boundary: this skill invokes nothing")
        )
        direct_entry_text = normalized(direct_change_entry(skill))
        self.assertIn("the harness is the invoker", boundary)
        self.assertIn("It never runs a review skill", boundary)
        self.assertIn("The harness then uses `/impl-guide`", direct_entry_text)
        self.assertIn("write a source report", normalized(skill))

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

    def test_review_cycle_is_an_evidence_emitter_not_a_delivery_gap(self) -> None:
        delivery = fixture(FAMILIES_FIXTURE_PATH)["families"]["delivery"]
        self.assertIn("review-cycle", delivery["evidence_skills"])
        self.assertNotIn("review-cycle", delivery["gaps"])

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
                "only in this report; legacy refs remain integrity evidence outside scope",
                "in every open report; legacy refs enter planning scope",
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


if __name__ == "__main__":
    unittest.main()
