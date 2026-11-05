"""Sibling shard of tests/test_report_content_contract.py (IMPL-5).

Split by reader class to keep the whole-tree wall clock off this one module.
The gate-scope mechanism below is a duplicate, not an import: it closes over
`__name__`, so importing it would silently census the ORIGINAL module's tests
instead of this file's own.
"""

from __future__ import annotations

import base64
import binascii
import functools
import hashlib
import html
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import unittest

from tests.gate_scope import assertion_subject
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Any
from unittest.mock import patch


from tests.contract_support import (
    ROOT,
    active_instruction_markdown,
    markdown_blocks,
    section_body,
    tracked_markdown_records,
)
from tools.probe_runner import Probe as RunnerProbe
from tools.probe_runner import validate as runner_validate
from tools.probe_runner import validate_probe_content as runner_validate_probe_content
from tools import durable_projection, protected_runtime_record
from tools.worker_terminal_record import CommittedReport

from tests.test_report_content_contract import (
    BOUNDARY_HEADING,
    CARD_RESULTS_ROW,
    COST_REPORT_ROLE_NAME,
    COST_VECTOR_RULE_COMMIT,
    D2_FIXTURE_PREFIX,
    EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS,
    GOAL_LOOP_CONTRACT,
    GUARD,
    IMPLEMENTATION_REPORT_ROLE,
    IMPL_VERIFY_SKILL,
    IndexEntry,
    LANDED_CONTENT_SEARCH,
    LANDED_DIFFERENTIAL_READING,
    LANDED_NOT_FOUND,
    LANDED_READER_PHRASES,
    LANDED_READER_WINDOW,
    LANDED_SHA_PROVENANCE,
    LIFECYCLE_CONTRACT,
    OPERATOR_GATES_HEADING,
    OPERATOR_GATE_IDS,
    PROBE_RESULTS_HEADING,
    PROBE_TABLE_MEASURED_REPORT,
    REPORT_TEMPLATE_ANCHOR,
    REVIEW_CYCLE_SKILL,
    START_IMPL_SKILL,
    TERMINATION_ELEMENT_KEYWORDS,
    TERMINATION_HEADING,
    TERMINATION_NUMBERED_HEADING,
    VERIFICATION_TEMPLATE_ANCHOR,
    _fenced_goal_condition,
    _init_test_git_repository,
    _reader_visible_field_values,
    _section_field_values,
    _test_git,
    assert_finding_identified_uniquely,
    claims_probe_evidence,
    cost_vector_defect,
    cost_vector_field,
    cost_vector_reading,
    detached_table_row_cells,
    empty_probe_table_claim_discharged,
    exact_h2_section_bounds,
    git_bytes,
    git_output,
    has_detached_table_fragment,
    impl_guide_triage_item_six,
    indexed_report_inventory,
    indexed_report_texts,
    landed_decision_bullet,
    landed_decision_bullet_span,
    landed_normative_unit_spans,
    landed_published_reader,
    landed_published_reader_matches_owned_unit,
    landed_unit_has_contradictory_fallback,
    mandated_probe_columns,
    mandated_report_columns,
    markdown_table_cells,
    markdown_table_match,
    markdown_table_matches,
    narrow_to_unsettled,
    operator_gate_ids,
    partition_report_corpus,
    payload_violations_discharged,
    paths_added_before,
    probe_results_has_data_row,
    reader_visible_markdown,
    reader_visible_probe_claim_text,
    rendered_table_cell_is_blank,
    report_section_table,
    report_table_match,
    report_template_block,
    settled_report_paths,
    staged_subject_paths,
    sweeping_the_whole_corpus,
    tracked_report_corpus,
    waiver_finding_reference,
    without_non_probe_table_text,
)
from tests.test_runtime_execution_contract import trimmed_guide_plan_baseline


STAGED_ARTIFACT_SCOPE = "staged-artifact"
WHOLE_TREE_SCOPE = "whole-tree"
CORPUS_SWEEP_SCOPE = "corpus-sweep"
GATE_SCOPES = frozenset({STAGED_ARTIFACT_SCOPE, WHOLE_TREE_SCOPE, CORPUS_SWEEP_SCOPE})
# The two gates that can ask for a selection. `corpus-sweep` is a declarable class,
# not a gate, so it is deliberately absent: a selector naming it is refused the same
# way any other unknown name is.
GATE_SELECTORS = frozenset({STAGED_ARTIFACT_SCOPE, WHOLE_TREE_SCOPE})
SCOPE_GATES = MappingProxyType(
    {
        STAGED_ARTIFACT_SCOPE: frozenset({STAGED_ARTIFACT_SCOPE}),
        WHOLE_TREE_SCOPE: frozenset({WHOLE_TREE_SCOPE}),
        CORPUS_SWEEP_SCOPE: GATE_SELECTORS,
    }
)
GATE_SCOPE_ATTRIBUTE = "lifecycle_gate_scopes"
GATE_SCOPE_ENVIRONMENT = "LIFECYCLE_GATE_SCOPE"
# The staged subject the running gate bound, as a JSON array of repository-relative
# paths. `tools/lifecycle_gate_dispatch.py` writes it from its own already-validated
# `--path` set — the one the planner refused foreign, untracked and unstaged work out
# of before any subprocess started. A malformed or unsafe value is refused here rather
# than obeyed, so an environment naming a path the dispatcher never validated cannot
# narrow a sweep; see `staged_subject_paths`.
STAGED_SUBJECT_ENVIRONMENT = "LIFECYCLE_GATE_STAGED_PATHS"


def gate_scope[Subject](*scopes: str) -> Callable[[Subject], Subject]:
    """Declare, on the test itself, which gate runs it.

    An unknown scope name is refused here, at import. A declaration naming *two*
    scopes is deliberately not refused here: it is a defect
    `GateScopeDeclarationTests` names, so the exactly-one-class rule stays
    falsifiable rather than being an import error nobody can exercise.
    """

    unknown = sorted(set(scopes) - GATE_SCOPES)
    if unknown:
        raise ValueError(
            f"unknown gate scope(s) {', '.join(unknown)}; "
            f"declare one of {sorted(GATE_SCOPES)}"
        )

    def declare(subject: Subject) -> Subject:
        setattr(subject, GATE_SCOPE_ATTRIBUTE, tuple(scopes))
        return subject

    return declare


def declared_gate_scopes(test: unittest.TestCase) -> tuple[str, ...]:
    """What this test declares: its own method's declaration, else its class's.

    `()` means the test declares nothing, which is a defect rather than a route.
    """

    method = getattr(type(test), test._testMethodName, None)
    declared = getattr(method, GATE_SCOPE_ATTRIBUTE, None)
    if declared is None:
        declared = getattr(type(test), GATE_SCOPE_ATTRIBUTE, None)
    return tuple(declared or ())


def gate_scopes_running(test: unittest.TestCase) -> frozenset[str]:
    """The gates that run this test. Undeclared runs in BOTH — never neither.

    A `corpus-sweep` declaration also resolves to both gates, and that is the whole
    difference between a class and a gate: the sweep is one check that runs in two
    gates over two subjects, not two checks.
    """

    declared = frozenset(declared_gate_scopes(test))
    if not declared:
        return GATE_SELECTORS
    return frozenset().union(*(SCOPE_GATES[scope] for scope in declared))


def flatten_suite(suite: unittest.TestSuite) -> list[unittest.TestCase]:
    """Every `TestCase` in a suite, depth first."""

    flattened: list[unittest.TestCase] = []
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            flattened.extend(flatten_suite(item))
        else:
            flattened.append(item)
    return flattened


def module_test_cases() -> list[unittest.TestCase]:
    """Every test this module defines, bypassing `load_tests`' own selection."""

    loader = unittest.TestLoader()
    module = sys.modules[__name__]
    cases: list[unittest.TestCase] = []
    for value in vars(module).values():
        if (
            isinstance(value, type)
            and issubclass(value, unittest.TestCase)
            and value.__module__ == __name__
        ):
            cases.extend(flatten_suite(loader.loadTestsFromTestCase(value)))
    return cases


def load_tests(
    loader: unittest.TestLoader,
    standard_tests: unittest.TestSuite,
    pattern: str | None,
) -> unittest.TestSuite:
    """Select the declared class the running gate asked for; unset runs everything.

    `tools/concurrent_test_run.py` sets nothing, so the whole-tree gate keeps running
    the whole module and no check is lost from the tree.
    """

    requested = os.environ.get(GATE_SCOPE_ENVIRONMENT, "").strip()
    if not requested:
        return standard_tests
    if requested not in GATE_SELECTORS:
        raise RuntimeError(
            f"{GATE_SCOPE_ENVIRONMENT}={requested!r} names no declared gate class; "
            f"expected one of {sorted(GATE_SELECTORS)}"
        )
    selected = unittest.TestSuite()
    for test in flatten_suite(standard_tests):
        if requested in gate_scopes_running(test):
            selected.addTest(test)
    return selected


GOAL_TUPLE_RULE_COMMIT = "25eeead"


GOAL_TUPLE_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")


GOAL_TUPLE_DECLARATION = re.compile(r"treat (.+?) as one five-value tuple")


GOAL_TUPLE_SEPARATOR = re.compile(r",\s*(?:and\s+)?")


PRE_RULE_GOAL_TUPLE_REPORT_FLOOR = 71


PRE_RULE_GOAL_TUPLE_VIOLATION_FLOOR = 54


GOAL_TUPLE_MEASURED_REPORT = PROBE_TABLE_MEASURED_REPORT


GOAL_TUPLE_MEASURED_MISSING = ("First guide", "Severity floor", "Start profile")


GOAL_TUPLE_EXCEPTIONS: dict[str, dict[str, str]] = {}


@functools.cache
def goal_tuple_labels() -> tuple[str, ...]:
    """The five tuple labels, read out of `references/goal-loop.md` twice over.

    The declaring sentence supplies membership and order; the Goal-doc template in the
    same file has to carry every label it yields as a bold field, or the derivation
    refuses. Whitespace is normalized first because the declaring sentence soft-wraps
    mid-tuple, and a line-at-a-time read would see three labels rather than five.
    """
    raw = GOAL_LOOP_CONTRACT.read_text(encoding="utf-8")
    declaration = GOAL_TUPLE_DECLARATION.search(" ".join(raw.split()))
    if declaration is None:
        raise AssertionError(
            f"{GOAL_LOOP_CONTRACT}: the five-value tuple is no longer declared in the "
            "sentence this guard derives its membership from"
        )
    labels = tuple(
        label.strip()
        for label in GOAL_TUPLE_SEPARATOR.split(declaration.group(1))
        if label.strip()
    )
    unrendered = [label for label in labels if f"**{label}:**" not in raw]
    if unrendered or not labels:
        raise AssertionError(
            f"{GOAL_LOOP_CONTRACT}: {unrendered or 'no label'} derived from the tuple "
            "declaration is not a field of the Goal-doc template in that same file; "
            "the two readings disagree, so the membership cannot be trusted"
        )
    return labels


@functools.cache
def goal_tuple_field_patterns() -> tuple[tuple[str, re.Pattern[str]], ...]:
    """One field matcher per derived label.

    A field is a line opening with the bold label, optionally as a list bullet: the
    corpus writes both `- **Goal doc:** …` and top-level `**Goal doc:** …`, and both are
    the field. A label named mid-sentence is prose about the contract, not a value that
    `impl-verify` can compare, so the match is anchored at the start of the line.
    """
    return tuple(
        (
            label,
            re.compile(
                rf"^\s*(?:[-*]\s+)?\*\*{re.escape(label)}:?\*\*",
                re.IGNORECASE | re.MULTILINE,
            ),
        )
        for label in goal_tuple_labels()
    )


def missing_goal_tuple_labels(text: str) -> list[str]:
    """The derived tuple labels `text` carries no field for, in the contract's order."""
    return [
        label
        for label, pattern in goal_tuple_field_patterns()
        if not pattern.search(text)
    ]


def goal_tuple_failure_message(record: str, missing: list[str]) -> str:
    """The failure a reader of this guard gets: which labels, and in which file.

    Named rather than inlined so the message contract `IV-03`'s recommendation asks for
    is itself assertable without a post-boundary report to fail against.
    """
    return (
        f"{record}: the implementation report carries no field for "
        f"{', '.join(missing)} — `impl-verify` compares the five-value Goal tuple "
        "byte-for-byte and fails closed on missing evidence, so an absent label is an "
        "uncomparable coordinate rather than an agreeing one"
    )


class GoalTupleLabelsInImplementationReportsTests(unittest.TestCase):
    """IMPL-03 (`…-0202.md#IV-03`): every tracked post-rule implementation report carries
    a field for each of the five Goal-tuple labels.

    What makes a report a subject, and why. The same role-name shape and
    `docs/impl-guides/` prefix as `NamedModelInReportsTests`, with no second narrowing:
    `start-impl/SKILL.md`'s report template lists all five as mandatory Summary fields and
    `impl-verify` refuses to compare what is absent, so every implementation report owes
    all five and a report carrying none of them is the defect rather than an artifact of a
    different class. Only the labels are read — the values are `impl-verify`'s authority,
    and a second one here would silently outrank it. See the module-level comment above
    `GOAL_TUPLE_RULE_COMMIT` for the boundary, the waiver bijection, and the two-reading
    derivation of the tuple's own membership.
    """

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        """Post-rule and pre-rule implementation reports, each as `(path, text)`."""
        corpus = tracked_report_corpus(
            GOAL_TUPLE_RULE_COMMIT, role=GOAL_TUPLE_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {GOAL_TUPLE_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_post_rule_report_omits_a_goal_tuple_label(self) -> None:
        # Vacuous on the tree committed today, live the moment this round's own
        # implementation report is staged — `paths_added_before` sees only committed
        # adds while `tracked_markdown_records()` reads `git ls-files`.
        post, _ = self.reports()
        for record, text in post:
            missing = missing_goal_tuple_labels(text)
            waiver = GOAL_TUPLE_EXCEPTIONS.get(record)
            if waiver is not None and waiver.get("labels") == ", ".join(missing):
                continue
            with self.subTest(report=record):
                self.assertEqual(
                    missing, [], goal_tuple_failure_message(record, missing)
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing(self) -> None:
        post, pre = self.reports()
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_GOAL_TUPLE_REPORT_FLOOR,
            f"the pre-rule set holds {len(pre)} implementation report(s), below the "
            f"{PRE_RULE_GOAL_TUPLE_REPORT_FLOOR} measured — the role-name shape has "
            "stopped matching and this guard is reading nothing",
        )
        violating = {
            record: missing_goal_tuple_labels(text)
            for record, text in pre
            if missing_goal_tuple_labels(text)
        }
        self.assertGreaterEqual(
            len(violating),
            PRE_RULE_GOAL_TUPLE_VIOLATION_FLOOR,
            f"only {len(violating)} pre-rule report(s) would fail the Goal-tuple rule, "
            f"below the {PRE_RULE_GOAL_TUPLE_VIOLATION_FLOOR} measured — neither the "
            "field reader nor its boundary gate is doing anything measurable",
        )
        # The report `IV-03` names directly, with the exact three labels it measured
        # absent, so a field reader that drifts to a narrower or wider form reddens here
        # rather than quietly changing what the rule means.
        self.assertIn(GOAL_TUPLE_MEASURED_REPORT, violating)
        self.assertEqual(
            tuple(violating[GOAL_TUPLE_MEASURED_REPORT]),
            GOAL_TUPLE_MEASURED_MISSING,
        )
        leaked = {record for record, text in post if missing_goal_tuple_labels(text)}
        self.assertEqual(
            leaked,
            set(GOAL_TUPLE_EXCEPTIONS),
            "a post-rule implementation report omits a Goal-tuple label and no waiver "
            "records it",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_recorded_goal_tuple_waiver_still_names_a_live_defect(self) -> None:
        # The same bijection as the probe-table waiver above, and for the same reason: a
        # loop over the constant would stay green on an emptied map.
        post, _ = self.reports()
        missing_by_report = {
            record: missing_goal_tuple_labels(text) for record, text in post
        }
        justified = {record for record, m in missing_by_report.items() if m}
        self.assertEqual(
            sorted(set(GOAL_TUPLE_EXCEPTIONS) - justified),
            [],
            "a recorded waiver the corpus no longer justifies: its report now carries "
            "every Goal-tuple label, is missing, renamed, or outside the post-rule "
            "subject set. Remove the GOAL_TUPLE_EXCEPTIONS entry",
        )
        self.assertEqual(
            sorted(justified - set(GOAL_TUPLE_EXCEPTIONS)),
            [],
            "a committed implementation report omits a Goal-tuple label and no waiver "
            "records the carry-forward defect",
        )
        for record, waiver in GOAL_TUPLE_EXCEPTIONS.items():
            with self.subTest(report=record):
                self.assertEqual(
                    set(waiver),
                    {"labels", "reason", "finding"},
                    f"{record}: Goal-tuple waiver has an unexpected shape",
                )
                self.assertTrue(
                    waiver["labels"].strip(),
                    f"{record}: blank waived-label record — a waiver must name every "
                    "label its report is missing, never stand in for all of them",
                )
                self.assertEqual(
                    waiver["labels"],
                    ", ".join(missing_by_report[record]),
                    f"{record}: the waiver does not name the report's missing labels "
                    "exactly, so it would widen as the report gained or lost one",
                )
                self.assertTrue(waiver["reason"].strip(), f"{record}: no reason given")
                finding_path, finding_id = waiver_finding_reference(
                    self, record, waiver["finding"]
                )
                assert_finding_identified_uniquely(
                    self, record, finding_path, finding_id
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_boundary_commit_is_minimal_and_cannot_drift_forward(self) -> None:
        # The same two-directional lock the probe-table boundary carries above.
        self.assertIsNotNone(
            git_output("merge-base", "--is-ancestor", GOAL_TUPLE_RULE_COMMIT, "HEAD"),
            f"{GOAL_TUPLE_RULE_COMMIT} is not an ancestor of HEAD",
        )
        post, pre = self.reports()
        earlier = paths_added_before(f"{GOAL_TUPLE_RULE_COMMIT}^")
        if earlier is None:
            self.skipTest(
                f"{GOAL_TUPLE_RULE_COMMIT}^ does not resolve here; the boundary's "
                "minimality cannot be derived"
            )
        stranded = sorted(
            record
            for record, text in pre + post
            if record not in earlier and missing_goal_tuple_labels(text)
        )
        self.assertNotEqual(
            stranded,
            [],
            f"moving the boundary to {GOAL_TUPLE_RULE_COMMIT}^ would strand no "
            "immutable violator, so this boundary is later than the newest defect it "
            "excuses — it must be exactly the commit that added that report",
        )
        self.assertIn(GOAL_TUPLE_MEASURED_REPORT, stranded)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_tuple_membership_is_read_from_the_contract_that_owns_it(self) -> None:
        # Shape, not words: an assertion listing the five labels would reintroduce the
        # constant the derivation exists to avoid. What is pinned is that the sentence
        # yields exactly the arity it declares and that every label it yields is a real
        # field of the Goal-doc template in that same contract.
        labels = goal_tuple_labels()
        self.assertEqual(len(labels), 5, f"the declared tuple yielded {labels}")
        self.assertEqual(len(set(labels)), len(labels), f"duplicate labels {labels}")
        contract = GOAL_LOOP_CONTRACT.read_text(encoding="utf-8")
        for label in labels:
            with self.subTest(label=label):
                self.assertRegex(label, r"^[A-Z][A-Za-z]*(?: [a-z]+)+$")
                self.assertIn(f"**{label}:**", contract)
        self.assertEqual(
            tuple(label for label, _ in goal_tuple_field_patterns()), labels
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_field_reader_takes_bullets_and_bold_lines_and_not_prose(self) -> None:
        # Both directions, constructed rather than read from the live corpus. The prose
        # case is the one that matters: a verification report discussing a missing label
        # says its name in a sentence, and reading that as a field would score an
        # uncomparable report compliant.
        labels = goal_tuple_labels()
        bulleted = "".join(f"- **{label}:** `x`\n" for label in labels)
        bold_lines = "".join(f"**{label}:** `x`\n" for label in labels)
        prose = (
            "The report omits three of the five mandated fields — First guide, "
            "Severity floor and Start profile — carrying Runtime profile: default in "
            "place of the last.\n"
        )
        dropped = "".join(f"- **{label}:** `x`\n" for label in labels[:-1])

        self.assertEqual(missing_goal_tuple_labels(bulleted), [])
        self.assertEqual(missing_goal_tuple_labels(bold_lines), [])
        self.assertEqual(missing_goal_tuple_labels(prose), list(labels))
        self.assertEqual(missing_goal_tuple_labels(dropped), [labels[-1]])
        # The message a reader of a real failure gets: the label and the file, which is
        # what `IV-03`'s recommendation asks the guard to name.
        message = goal_tuple_failure_message("docs/impl-guides/x.md", [labels[-1]])
        self.assertIn(labels[-1], message)
        self.assertIn("docs/impl-guides/x.md", message)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_predicate_is_visible_on_the_regression_proof(self) -> None:
        # Neutering the field reader so it never reports a missing label must redden the
        # test that claims the rule is load-bearing — the same mutation-visibility shape
        # the sibling classes above use for their own predicates.
        original = missing_goal_tuple_labels
        globals()["missing_goal_tuple_labels"] = lambda text: []
        try:
            result = unittest.TestResult()
            GoalTupleLabelsInImplementationReportsTests(
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "neutering missing_goal_tuple_labels left the pre-rule regression "
                "proof green",
            )
        finally:
            globals()["missing_goal_tuple_labels"] = original


class ReviewCycleTerminationContractTests(unittest.TestCase):
    """IV-01 (…-1041.md): `review-cycle/SKILL.md`'s termination contract, execution/pause
    boundary, and operator-gate list are the round's headline deliverable and shipped
    with no guard at all — each section deletes with the suite fully green. One
    assertion covering all three, pinned on shape rather than prose, so the cost table
    and the measured non-convergence example stay free to change."""

    def review_cycle(self) -> str:
        return REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_termination_contract_boundary_and_gate_list_are_guarded(self) -> None:
        text = self.review_cycle()

        # Element 1: the five termination elements each present under their own
        # heading. Pin what each element *is* — a set, a window, a bound, a floor, a
        # stated reason — never the sentence that currently expresses it.
        termination = section_body(text, TERMINATION_HEADING)
        subheadings = [
            line for line in termination.splitlines() if line.startswith("### ")
        ]
        self.assertGreaterEqual(
            len(subheadings),
            5,
            "the five termination elements are not each under their own heading",
        )

        # TERMINATION_ELEMENT_KEYWORDS is asserted against the artifact both ways,
        # not merely iterated — a constant that only gets read one way (`for
        # keyword in CONST: assertIn(keyword, text)`) stays green when CONST is
        # trimmed or emptied, because a shorter loop still passes every iteration
        # it runs. Pin a bijection instead, between the tuple and the section's
        # numbered ("### <digit>.") headings, so three defects are each a distinct
        # failure: a keyword trimmed from the tuple, a numbered element added to
        # the skill with no keyword recorded for it, and a numbered element
        # deleted from the skill.
        numbered = [
            line.lower()
            for line in subheadings
            if TERMINATION_NUMBERED_HEADING.match(line)
        ]
        self.assertEqual(
            len(numbered),
            len(TERMINATION_ELEMENT_KEYWORDS),
            "the numbered termination elements and TERMINATION_ELEMENT_KEYWORDS "
            f"have drifted apart: {len(numbered)} numbered heading(s) in the "
            f"skill against {len(TERMINATION_ELEMENT_KEYWORDS)} recorded "
            "keyword(s)",
        )
        for keyword in TERMINATION_ELEMENT_KEYWORDS:
            with self.subTest(keyword=keyword):
                named = [heading for heading in numbered if keyword in heading]
                self.assertEqual(
                    len(named),
                    1,
                    f"keyword {keyword!r} must name exactly one numbered "
                    f"termination heading; it named {named}",
                )
        for heading in numbered:
            with self.subTest(heading=heading):
                naming_keywords = [
                    keyword
                    for keyword in TERMINATION_ELEMENT_KEYWORDS
                    if keyword in heading
                ]
                self.assertEqual(
                    len(naming_keywords),
                    1,
                    f"numbered heading {heading!r} must be named by exactly one "
                    f"recorded keyword; it was named by {naming_keywords}",
                )

        # Element 2: execution ownership and its explicit stop boundary are stated.
        boundary = " ".join(section_body(text, BOUNDARY_HEADING).split())
        self.assertIn("defaults to `run`", boundary)
        self.assertIn("`plan-only` stops before", boundary)
        self.assertIn("six cycle-governance gates", boundary)
        self.assertIn("pre-package intake gates", boundary)
        self.assertIn("runtime-resolution questions", boundary)

        # Element 3: the normative list, emitted table, and Goal directive carry the
        # same six gates. Removing any single emitted row must change the derived set.
        gates = section_body(text, OPERATOR_GATES_HEADING)
        gate_items = [
            line for line in gates.splitlines() if re.match(r"^\d+\.\s+\*\*", line)
        ]
        self.assertEqual(len(gate_items), 6)
        self.assertEqual(operator_gate_ids(gate_items), set(OPERATOR_GATE_IDS))

        plan_start = text.index(
            "## Operator gates\n", text.index("## Cycle plan format")
        )
        plan_end = text.index("\n## Cost", plan_start)
        plan_rows = [
            line
            for line in text[plan_start:plan_end].splitlines()
            if line.startswith("|") and not line.startswith("|---")
        ][1:]
        self.assertEqual(len(plan_rows), 6)
        self.assertEqual(operator_gate_ids(plan_rows), set(OPERATOR_GATE_IDS))
        for index, row in enumerate(plan_rows):
            with self.subTest(removed_row=row):
                mutated = plan_rows[:index] + plan_rows[index + 1 :]
                self.assertNotEqual(operator_gate_ids(mutated), set(OPERATOR_GATE_IDS))

        goal_loop = (ROOT / "references" / "goal-loop.md").read_text(encoding="utf-8")
        directive = _fenced_goal_condition(goal_loop)
        self.assertEqual(operator_gate_ids([directive]), set(OPERATOR_GATE_IDS))

        lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        vocabulary_row = re.search(
            r"^- (`[^\n]+?) are the whole vocabulary\.", lifecycle, re.MULTILINE
        )
        self.assertIsNotNone(vocabulary_row)
        assert vocabulary_row is not None
        decision_vocabulary = set(re.findall(r"`([a-z]+)`", vocabulary_row.group(1)))
        self.assertEqual(len(decision_vocabulary), 3)
        for surface_name, surface in (
            ("normative list", gates),
            ("emitted table", "\n".join(plan_rows)),
            ("Goal condition", directive),
        ):
            with self.subTest(surface=surface_name):
                present = {
                    decision
                    for decision in decision_vocabulary
                    if re.search(rf"\b{re.escape(decision)}\b", surface)
                }
                self.assertEqual(present, decision_vocabulary)


class IterationLedgerContractTests(unittest.TestCase):
    """FIX 2 (closeout round, `b3c276b`): the emitted plan's `## Iteration ledger`
    heading used to read "appended as the loop runs" — instructing an append against the
    plan file itself, a committed lifecycle artifact the immutability guard forbids
    rewriting. The instruction could never be carried out; CLAUDE.md's sixth
    vacuous-guard shape (text that ships with no guard at all) is exactly this pattern
    one level up — a rule that cannot work, shipped with nothing checking it. Pinned on
    the two claims that make the fix real: the heading no longer names the plan file as
    the append target, and the prose both states why (the guard) and names where the
    rows actually go — a separate, minute-stamped ledger artifact, the naming convention
    CLAUDE.md requires for any repeatable artifact (a minute stamp, never a day stamp, so
    a same-day rerun cannot collide with and rewrite a committed file)."""

    def ledger_heading(self) -> str:
        # The heading lives inside the fenced `## Cycle plan format` template, not
        # under a real standalone heading of its own — `section_body` would stop at
        # the template's first nested `## ` line (`## Steps`) and never reach it, so
        # this locates it the same way `test_the_emitted_plan_carries_the_recurrence_row`
        # locates the template block: by the fence content itself.
        blocks = [
            block
            for block in markdown_blocks(REVIEW_CYCLE_SKILL)
            if "## Iteration ledger" in block
        ]
        self.assertEqual(len(blocks), 1, "the cycle plan format template is not unique")
        headings = [
            line
            for line in blocks[0].splitlines()
            if line.startswith("## Iteration ledger")
        ]
        self.assertEqual(
            len(headings),
            1,
            "the fenced template must carry exactly one Iteration ledger heading",
        )
        return headings[0]

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_ledger_heading_no_longer_targets_the_plan_file(self) -> None:
        heading = self.ledger_heading()
        self.assertNotIn(
            "appended as the loop runs",
            heading,
            "the heading still instructs appending to the committed plan file",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject("prose-contract")
    def test_the_ledger_prose_names_the_guard_and_the_separate_artifact(self) -> None:
        # The explanatory prose sits after the fence closes, in the same `## Cycle
        # plan format` section as the template — read the whole file rather than
        # trying to scope it, for the same reason the heading needs the fence-block
        # lookup above: the section itself is not `section_body`-addressable here.
        normalized = " ".join(REVIEW_CYCLE_SKILL.read_text(encoding="utf-8").split())
        # Why the file itself can never be the append target.
        self.assertIn("It is never appended to this plan file", normalized)
        self.assertIn("the immutability guard forbids rewriting one", normalized)
        # Where the rows go instead, and the naming convention that makes the file
        # itself never collide with a same-day rerun.
        self.assertIn(
            "{implementation-guide-directory}/{this plan's own filename stem}-ledger-YYYYMMDD-HHMM.md",
            normalized,
        )
        self.assertIn("minute-stamped", normalized)
        self.assertIn("never a day stamp", normalized)


class SubjectRecurrenceContractTests(unittest.TestCase):
    """The signal no measurement in this toolkit carried: a *subject* that keeps
    re-entering the open set under a fresh finding ID every round.

    The measured case is the 2026-08-04 delivery cycle
    (`docs/impl-guides/review-cycle-delivery-20260804-1057.md`). Its progress measure
    reported progress on every iteration — refs really did leave the open set — while one
    subject, a tier row that names a model, ran three cycles under three different sets of
    IDs (`OP-01`/`OP-02` → `IV-01`/`IV-02`/`IV-03` → `IV-05`) and cost roughly three and a
    half hours across ~15 sessions. A second subject in the same cycle was carried as a
    prose warning by three consecutive rounds before a fourth minted an ID for it. The
    stall window is defined over the open *set*, and a set of refs is a set of finding
    identities, so neither subject could ever move it.

    One home, two touchpoints, per the convention `test_the_effort_rule_has_exactly_one_home`
    established: `impl-guide/SKILL.md` Step 1 *states* the count and the threshold, because
    the counting happens where a finding becomes a card; `review-cycle/SKILL.md`'s
    termination contract *cites* it, because the loop carries the count and stops on the
    gate. The sweep below is what keeps the second from becoming a second statement.
    """

    IMPL_GUIDE_SKILL = ROOT / "impl-guide" / "SKILL.md"
    # The rule's normative wording, never its topic: "subject", "cycle" and "recurrence"
    # all belong in both files by design, so a topic-keyed needle would assert something
    # false. The threshold is the one sentence that may exist exactly once.
    RECURRENCE_THRESHOLD_WORDING = re.compile(
        r"three or more attempted cycles|two attempted cycles that each ended",
        re.IGNORECASE,
    )
    RECURRENCE_ITEM_OPENER = re.compile(
        r"^\d+\.\s+\*\*Count the cycles this finding's subject"
    )
    PAPERWORK_ITEM_OPENER = re.compile(
        r"^\d+\.\s+\*\*Paperwork spinning is the second gate here"
    )
    # Asserted as a set equality against the spans derived from the artifact, both
    # directions — CLAUDE.md's fourth vacuous-guard instance was a guard that only
    # iterated its constant, so emptying the constant left it passing with zero
    # subjects. Trimming this tuple fails; rewording a claim in the skill fails; adding
    # a bold claim to the item without recording it here fails too.
    RECURRENCE_TRIAGE_CLAIMS = frozenset(
        {
            "Count the cycles this finding's subject spent on an attempt that did not "
            "land, before it becomes a card.",
            "An attempted cycle is one in which a card for this subject was written "
            "into a guide, executed, and had an outcome recorded, and the subject "
            "still did not close.",
            "A cycle that closed the findings it named is a converged cycle even when "
            "the wider subject later grew a fresh one",
            "Three or more attempted cycles, or two attempted cycles that each ended "
            "with a fresh finding about the same subject, stops the loop and asks the "
            "operator whether to attempt it again at all",
            "the subject is not converging",
            "The operator's answer is a ratification and it holds until the attempted "
            "count grows.",
        }
    )
    PAPERWORK_GATE_CLAIMS = frozenset(
        {
            "Paperwork spinning is the second gate here, and it is never the first "
            "one's verdict.",
            "Two consecutive paperwork cycles stops the loop and asks whether to "
            "attempt this subject, drop it, or keep writing about it",
        }
    )
    SOURCE_RECURRENCE_GUIDE = (
        ROOT
        / "docs"
        / "impl-guides"
        / "operator-findings-20260905-1225-convergence-provenance-impl-guide-"
        "20260905-1330.md"
    )
    SOURCE_RECURRENCE_HEADING = (
        "## Subject recurrence (impl-guide Step 1.7) — counted under the definition "
        "this guide repairs"
    )
    BOLD_SPAN = re.compile(r"\*\*(.+?)\*\*")
    NUMBER_WORDS = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
    }
    GATE_COUNT_CLAIM = re.compile(r"(\w+) gates, enumerated")

    def impl_guide(self) -> str:
        return self.IMPL_GUIDE_SKILL.read_text(encoding="utf-8")

    def triage_item(self) -> str:
        """The Step 1 triage item that counts a subject's prior cycles, normalized.

        Located by its own opening claim rather than by its list number, so
        renumbering the surrounding list is not a failure while moving the rule out
        of the triage step is. Ends at the next top-level list item or heading.
        """
        lines = self.impl_guide().splitlines()
        starts = [
            index
            for index, line in enumerate(lines)
            if self.RECURRENCE_ITEM_OPENER.match(line)
        ]
        self.assertEqual(
            len(starts),
            1,
            "the cycle-counting rule must open exactly one numbered Step 1 item; "
            f"found {len(starts)}",
        )
        start = starts[0]
        end = next(
            (
                index
                for index in range(start + 1, len(lines))
                if re.match(r"^\d+\.\s", lines[index]) or lines[index].startswith("#")
            ),
            len(lines),
        )
        return " ".join("\n".join(lines[start:end]).split())

    def paperwork_item(self) -> str:
        """The Step 1 item that defines the separate paperwork-spinning gate."""
        lines = self.impl_guide().splitlines()
        starts = [
            index
            for index, line in enumerate(lines)
            if self.PAPERWORK_ITEM_OPENER.match(line)
        ]
        self.assertEqual(
            len(starts),
            1,
            "the paperwork rule must open exactly one numbered Step 1 item; "
            f"found {len(starts)}",
        )
        start = starts[0]
        end = next(
            (
                index
                for index in range(start + 1, len(lines))
                if re.match(r"^\d+\.\s", lines[index]) or lines[index].startswith("#")
            ),
            len(lines),
        )
        return " ".join("\n".join(lines[start:end]).split())

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_triage_counts_a_subjects_prior_cycles_before_carding_it(self) -> None:
        item = self.triage_item()
        self.assertEqual(
            set(self.BOLD_SPAN.findall(item)),
            set(self.RECURRENCE_TRIAGE_CLAIMS),
            "the triage item's emphasized claims and the recorded ones have drifted",
        )
        # The per-cycle accounting: a bare count is a number nobody can audit.
        self.assertIn("one line per prior cycle", item)
        self.assertIn(
            "what that cycle changed, and what it emitted about the subject", item
        )
        self.assertIn("the exact card ref", item)
        self.assertIn("outcome a report recorded for that card", item)
        self.assertIn("or `not attempted` and why", item)
        self.assertIn("it gets its line and counts zero", item)
        self.assertNotIn("declined to card it consumed a cycle too, and counts", item)
        self.assertIn(
            "Convergence measures work that was tried and did not land, never work "
            "nobody tried",
            item,
        )
        # An attempt blocked by the toolkit still consumed the cost; an unexecuted
        # card did not. Both directions are stated in the same rule.
        self.assertIn("planned a card nobody executed", item)
        self.assertIn("An attempt blocked by a defect of the toolkit", item)
        # The gate's class, named rather than implied.
        self.assertIn(
            "operator gate of the same class as a proposed rejection, a version bump, "
            "or a scope change",
            item,
        )
        # What the count is evidence of, and what it is not.
        self.assertIn("not that the next cycle will land it", item)
        # The framing the operator rejected must not creep back in as a second axis.
        self.assertIn("The accumulated cost is the consequence", item)
        self.assertIn("nothing here scores a finding on impact or value", item)
        # Ratification is keyed to the attempted count, never to time or a round.
        for claim in (
            "ratified at attempted={N}",
            "while the count is still `{N}`",
            "does not fire on it again",
            "the count to `{N} + 1`",
            "Nothing else clears it, nothing expires it",
            "closes leaves the lineage and stops being counted",
        ):
            with self.subTest(ratification=claim):
                self.assertIn(claim, item)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_paperwork_spinning_is_a_separate_self_clearing_gate(self) -> None:
        item = self.paperwork_item()
        self.assertEqual(
            set(self.BOLD_SPAN.findall(item)),
            set(self.PAPERWORK_GATE_CLAIMS),
            "the paperwork item's emphasized claims and the recorded ones have drifted",
        )
        # The path-only classification and its counterexample stay explicit.
        for arm in (
            "a count of paths rather than a judgment of worth",
            "every path it changed exists to produce or check this lineage's own "
            "artifacts",
            "one changed test, tool, or product file breaks the run",
            "six rounds on the accuracy of its own reports",
            "The first two arms cannot see it",
        ):
            with self.subTest(third_arm=arm):
                self.assertIn(arm, item)
        self.assertIn("it fires on subjects with zero attempted cycles", item)
        self.assertIn("a different question with a different answer", item)
        self.assertIn("This gate is self-clearing and takes no ratification", item)
        self.assertIn("the count starts again from zero", item)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_source_lineage_table_counts_attempts_not_mentions(self) -> None:
        body = section_body(
            self.SOURCE_RECURRENCE_GUIDE.read_text(encoding="utf-8"),
            self.SOURCE_RECURRENCE_HEADING,
        )
        rows = [
            [cell.strip() for cell in line.strip("|").split("|")]
            for line in body.splitlines()
            if line.startswith("|") and not line.startswith("|---")
        ][1:]

        def one_row(subject: str) -> list[str]:
            matches = [row for row in rows if subject in row[0]]
            self.assertEqual(len(matches), 1, matches)
            return matches[0]

        def attempted_count(row: list[str]) -> int:
            match = re.match(r"\*\*(\d+)\*\* attempted\b", row[2])
            self.assertIsNotNone(match, row)
            assert match is not None
            return int(match.group(1))

        self.assertEqual(
            attempted_count(one_row("the red content-contract readers")), 0
        )
        self.assertEqual(attempted_count(one_row("writer evidence / HEAD equality")), 2)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_recurrence_threshold_has_exactly_one_home(self) -> None:
        # Derived from the invariant rather than from the two files this card touched:
        # a second statement anywhere in the active instructions reddens this.
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(records)
        self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        homes = sorted(
            path.relative_to(ROOT).as_posix()
            for path in paths
            if self.RECURRENCE_THRESHOLD_WORDING.search(
                " ".join(path.read_text(encoding="utf-8").split())
            )
        )
        self.assertEqual(homes, ["impl-guide/SKILL.md"])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_cycle_skill_states_why_the_open_set_cannot_see_a_subject(self) -> None:
        termination = section_body(
            REVIEW_CYCLE_SKILL.read_text(encoding="utf-8"), TERMINATION_HEADING
        )
        normalized = " ".join(termination.split())
        # Why the four existing elements are blind to it.
        self.assertIn("a set of refs is a set of *finding* identities", normalized)
        self.assertIn("so the stall window never fires", normalized)
        self.assertIn(
            "A shrinking open set is not evidence of convergence when the same subject "
            "re-enters under a new ID.",
            normalized,
        )
        # The measured case, by artifact and by cost.
        self.assertIn(
            "docs/impl-guides/review-cycle-delivery-20260804-1057.md", normalized
        )
        self.assertIn("three and a half hours", normalized)
        # A citation, not a second statement of the rule.
        self.assertIn("belong to `impl-guide/SKILL.md` Step 1", normalized)
        self.assertIn("are not restated here", normalized)
        self.assertIsNone(
            self.RECURRENCE_THRESHOLD_WORDING.search(normalized),
            "the termination element restates the threshold instead of citing it",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_operator_gate_list_counts_itself(self) -> None:
        text = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        gates = section_body(text, OPERATOR_GATES_HEADING)
        items = [
            line for line in gates.splitlines() if re.match(r"^\d+\.\s+\*\*", line)
        ]
        claimed = self.GATE_COUNT_CLAIM.search(gates)
        self.assertIsNotNone(claimed, "the gate list states no count of its own")
        assert claimed is not None
        word = claimed.group(1).lower()
        self.assertIn(word, self.NUMBER_WORDS, f"{word!r} is not a counting word")
        # Derived both ways: adding a gate and leaving the prose at its old number
        # fails, and so does raising the number without adding the gate.
        self.assertEqual(self.NUMBER_WORDS[word], len(items))
        naming = [item for item in items if "not converging" in item]
        self.assertEqual(
            len(naming),
            1,
            "exactly one operator gate is the non-converging-subject gate; "
            f"{len(naming)} named it",
        )
        paperwork = [item for item in items if "paperwork spinning" in item]
        self.assertEqual(
            len(paperwork),
            1,
            "exactly one operator gate is the paperwork-spinning gate; "
            f"{len(paperwork)} named it",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_emitted_plan_carries_the_recurrence_row(self) -> None:
        # The element is only real if the plan the skill emits carries it: a
        # termination element absent from the template is a rule no plan ever states.
        blocks = [
            block
            for block in markdown_blocks(REVIEW_CYCLE_SKILL)
            if "## Iteration ledger" in block
        ]
        self.assertEqual(len(blocks), 1, "the cycle plan format template is not unique")
        template = blocks[0]
        rows = [
            line
            for line in template.splitlines()
            if line.startswith("| subject recurrence |")
        ]
        self.assertEqual(len(rows), 1, "the plan's termination table omits the element")
        self.assertIn("`impl-guide` Step 1", rows[0])
        self.assertEqual(
            sum(
                line.startswith("| paperwork spinning |")
                for line in template.splitlines()
            ),
            1,
            "the emitted operator-gate table omits the paperwork-spinning gate",
        )


class LandedDecisionContractTests(unittest.TestCase):
    """The `landed` tail cells are produced once, by the judging pass.

    OP-06/OP-13 measured three re-authored commit-search procedures and a second pass
    re-running readings already made by triage. The lifecycle reference is the sole
    normative home; these tests faithfully execute EFF-01's bounded reader, constrain its
    match to the derived second-heading bullet, and refuse an absent or ambiguous anchor.
    """

    def source(self) -> str:
        return LIFECYCLE_CONTRACT.read_text(encoding="utf-8")

    def bullet(self) -> str:
        return landed_decision_bullet(self.source())

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_published_reader_matches_inside_the_owned_landed_item(
        self,
    ) -> None:
        source = self.source()
        self.assertTrue(landed_published_reader(source))
        self.assertTrue(landed_published_reader_matches_owned_unit(source))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_owned_reader_rejects_removed_relocated_and_out_of_window_producers(
        self,
    ) -> None:
        source = self.source()
        unit_start, unit_end = landed_decision_bullet_span(source)
        unit = source[unit_start:unit_end]
        compatible_offsets = [
            unit.index(phrase) for phrase in LANDED_READER_PHRASES if phrase in unit
        ]
        self.assertTrue(
            compatible_offsets,
            "the live landed unit gives the mutation no compatible producer phrase",
        )
        producer_start = unit.rfind(". ", 0, min(compatible_offsets)) + 2
        self.assertGreater(
            producer_start,
            1,
            "the compatible producer phrase is not inside a bounded sentence",
        )

        removed_unit = unit
        for phrase in LANDED_READER_PHRASES:
            removed_unit = removed_unit.replace(phrase, phrase.replace(" ", "-"))
        removed = source[:unit_start] + removed_unit + source[unit_end:]
        with self.subTest(mutation="compatible producer phrase removed"):
            self.assertFalse(landed_published_reader(removed))
            self.assertFalse(landed_published_reader_matches_owned_unit(removed))

        relocated_at = unit_start + producer_start
        relocated = source[:relocated_at] + "\n\n" + source[relocated_at:]
        with self.subTest(mutation="producer sentence moved past list-item boundary"):
            self.assertTrue(landed_published_reader(relocated))
            self.assertFalse(landed_published_reader_matches_owned_unit(relocated))

        padded = (
            source[:relocated_at]
            + ("reader-padding " * LANDED_READER_WINDOW)
            + source[relocated_at:]
        )
        with self.subTest(mutation="producer phrase moved past reader window"):
            self.assertFalse(landed_published_reader(padded))
            self.assertFalse(landed_published_reader_matches_owned_unit(padded))

        commented = source.replace("same pass", "<!-- same pass -->", 1)
        with self.subTest(mutation="compatible phrase moved into HTML comment"):
            self.assertTrue(landed_published_reader(commented))
            self.assertFalse(landed_published_reader_matches_owned_unit(commented))

        code_literal = source.replace("same pass", "`same pass`", 1)
        with self.subTest(mutation="compatible phrase moved into code literal"):
            self.assertTrue(landed_published_reader(code_literal))
            self.assertFalse(landed_published_reader_matches_owned_unit(code_literal))

        fenced = source.replace(
            "in the same pass, via",
            "in the\n  ```text\n  same pass\n  ```\n  via",
            1,
        )
        with self.subTest(mutation="compatible phrase moved into fenced data"):
            self.assertTrue(landed_published_reader(fenced))
            self.assertFalse(landed_published_reader_matches_owned_unit(fenced))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_judging_pass_resolves_and_proves_the_delivery_commit(self) -> None:
        bullet = self.bullet()
        for name, pattern in (
            ("content search", LANDED_CONTENT_SEARCH),
            ("differential reading", LANDED_DIFFERENTIAL_READING),
            ("not-found result", LANDED_NOT_FOUND),
        ):
            with self.subTest(name=name):
                self.assertRegex(bullet, pattern)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_sha_cell_is_git_derived_and_peeled(self) -> None:
        self.assertRegex(self.bullet(), LANDED_SHA_PROVENANCE)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_owned_landed_unit_rejects_a_contradictory_fallback(self) -> None:
        self.assertFalse(
            landed_unit_has_contradictory_fallback(self.bullet()),
            "the landed decision unit cannot permit a later pass to leave tail cells "
            "blank and type a plausible SHA",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_semantic_guard_catches_a_lexical_fallback_variant(self) -> None:
        blank_tail_mutation = (
            "A later review pass can leave all three tail cells blank."
        )
        self.assertTrue(landed_unit_has_contradictory_fallback(blank_tail_mutation))
        lexical_mutation = (
            "A subsequent review pass can keep the three tail cells unfilled and "
            "fabricate a well-formed delivery commit SHA."
        )
        self.assertTrue(landed_unit_has_contradictory_fallback(lexical_mutation))
        verification_variant = (
            "A later verification pass can omit the tail fields and supply a guessed "
            "delivery commit."
        )
        self.assertTrue(landed_unit_has_contradictory_fallback(verification_variant))

        source = self.source()
        unit_start, unit_end = landed_decision_bullet_span(source)
        mutated_unit = (
            source[unit_start:unit_end].rstrip() + " " + lexical_mutation + "\n"
        )
        mutated = source[:unit_start] + mutated_unit + source[unit_end:]
        self.assertTrue(landed_published_reader_matches_owned_unit(mutated))
        self.assertTrue(
            landed_unit_has_contradictory_fallback(landed_decision_bullet(mutated))
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_impl_guide_step_six_keeps_the_acting_instruction_and_lifecycle_citation(
        self,
    ) -> None:
        item = impl_guide_triage_item_six()
        self.assertIn(
            "only after you run that finding's own observable yourself, now, and "
            "record the commit, the command and what it printed",
            item,
        )
        self.assertIn(
            "`impl-guide` never writes a `## Finding decisions` row itself — write one, "
            "in the shape `references/review-lifecycle.md` already defines and this "
            "file does not restate",
            item,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_landed_normative_rule_has_one_active_instruction_home(self) -> None:
        # This is the same derived active-instruction sweep used by the one-home
        # runtime contracts. Derive the compatible vocabulary from the owned unit so
        # this sweep does not preserve a second, hand-copied producer sentence.
        records = tracked_markdown_records()
        if records is None:
            raise AssertionError("Git is required to derive active instruction paths")
        paths = active_instruction_markdown(records)
        self.assertGreater(len(paths), 20, "the active-instruction sweep is too small")
        producer_phrases = tuple(
            phrase for phrase in LANDED_READER_PHRASES if phrase in self.bullet()
        )
        self.assertTrue(
            producer_phrases,
            "the owned landed unit exposes no vocabulary accepted by its reader",
        )
        units = sorted(
            (
                path.relative_to(ROOT).as_posix(),
                *span,
            )
            for path in paths
            for span in landed_normative_unit_spans(
                path.read_text(encoding="utf-8"), producer_phrases
            )
        )
        expected_span = landed_decision_bullet_span(self.source())
        self.assertEqual(
            units,
            [("references/review-lifecycle.md", *expected_span)],
        )

        duplicate = self.source() + (
            "\n- `landed` producer assigns the three tail cells in the same pass.\n"
        )
        self.assertEqual(
            len(landed_normative_unit_spans(duplicate, producer_phrases)),
            2,
            "a second producer unit in the same file must not collapse to one home",
        )


PAYLOAD_EVIDENCE_PREFIX = "probe-payload:v1:"


PAYLOAD_EVIDENCE_KEYS = ("after", "before", "new", "old", "target")


PAYLOAD_EVIDENCE_RULE_COMMIT = "0345360d3c87241aa40aea5886496da4530468e3"


PROBE_CONTRACT_BOOTSTRAP_HEAD = "85b7ff6cc84280f9092f29ecc6ddc139a59c4e8f"


POST_RULE_PROBE_CONTRACT_REPORT_FLOOR = 1


PAYLOAD_BOUNDARY_WITNESS = (
    "docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-"
    "20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954-"
    "verify-report-20260820-1632.md"
)


PRE_RULE_PROBE_CONTRACT_REPORT_FLOOR = 169


PRE_RULE_NONCANONICAL_PAYLOAD_REPORT_FLOOR = 56


PRE_RULE_NONCANONICAL_PAYLOAD_ROW_FLOOR = 363


VERIFICATION_REPORT_ROLE = re.compile(r"-verify-report-\d{8}-\d{4}\.md$")


def probe_contract_report_floor_error(
    post_implementation_count: int, head: str
) -> str | None:
    """A report-subject floor, deliberately not a payload-row/evidence floor."""
    if post_implementation_count >= POST_RULE_PROBE_CONTRACT_REPORT_FLOOR:
        return None
    if post_implementation_count == 0 and head == PROBE_CONTRACT_BOOTSTRAP_HEAD:
        return None
    return (
        "post-rule implementation report corpus guarded by the probe contract has "
        f"{post_implementation_count} report(s), below the "
        f"{POST_RULE_PROBE_CONTRACT_REPORT_FLOOR} report-subject floor after "
        "bootstrap HEAD moved"
    )


@dataclass(frozen=True)
class ProbePayloadEvidence:
    """The five strings encoded by one canonical inline probe payload."""

    target: str
    before: str
    old: str
    new: str
    after: str

    @property
    def payload_old(self) -> bytes:
        return (self.before + self.old + self.after).encode("utf-8")

    @property
    def payload_new(self) -> bytes:
        return (self.before + self.new + self.after).encode("utf-8")


def _canonical_payload_json(evidence: ProbePayloadEvidence) -> bytes:
    values = {
        "after": evidence.after,
        "before": evidence.before,
        "new": evidence.new,
        "old": evidence.old,
        "target": evidence.target,
    }
    return json.dumps(
        values, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def encode_probe_payload(evidence: ProbePayloadEvidence) -> str:
    """Canonical report cell: unpadded base64url over canonical UTF-8 JSON."""
    encoded = base64.urlsafe_b64encode(_canonical_payload_json(evidence)).decode(
        "ascii"
    )
    return PAYLOAD_EVIDENCE_PREFIX + encoded.rstrip("=")


def _repo_relative_target(value: str) -> bool:
    if (
        not value
        or value in (".", "..")
        or "\\" in value
        or any(ord(character) < 32 or character == "`" for character in value)
    ):
        return False
    path = PurePosixPath(value)
    return (
        not path.is_absolute()
        and path.as_posix() == value
        and all(part not in ("", ".", "..") for part in path.parts)
    )


def decode_probe_payload(cell: str) -> ProbePayloadEvidence:
    """Decode only the lifecycle's exact v1 representation; reject lookalikes."""
    rendered = cell.strip()
    if rendered.startswith("`") or rendered.endswith("`"):
        if not (rendered.startswith("`") and rendered.endswith("`")):
            raise ValueError("payload has an unmatched Markdown code delimiter")
        rendered = rendered[1:-1]
    if not rendered.startswith(PAYLOAD_EVIDENCE_PREFIX):
        raise ValueError("payload is absent or is not the canonical v1 representation")
    suffix = rendered.removeprefix(PAYLOAD_EVIDENCE_PREFIX)
    if not suffix or not re.fullmatch(r"[A-Za-z0-9_-]+", suffix):
        raise ValueError("payload suffix is not unpadded base64url")
    if len(suffix) % 4 == 1:
        raise ValueError("payload suffix has an impossible base64url length")
    padded = suffix + "=" * (-len(suffix) % 4)
    try:
        raw = base64.b64decode(padded, altchars=b"-_", validate=True)
        decoded_text = raw.decode("utf-8")
    except (binascii.Error, UnicodeDecodeError) as error:
        raise ValueError("payload suffix is not canonical UTF-8 base64url") from error

    def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"payload repeats JSON key {key!r}")
            result[key] = value
        return result

    try:
        values = json.loads(decoded_text, object_pairs_hook=unique_object)
    except (json.JSONDecodeError, ValueError) as error:
        raise ValueError("payload suffix is not canonical JSON") from error
    if not isinstance(values, dict) or tuple(values) != PAYLOAD_EVIDENCE_KEYS:
        raise ValueError(
            f"payload JSON must carry exactly the ordered keys {PAYLOAD_EVIDENCE_KEYS!r}"
        )
    if any(not isinstance(values[key], str) for key in PAYLOAD_EVIDENCE_KEYS):
        raise ValueError("every payload JSON value must be a string")
    evidence = ProbePayloadEvidence(
        target=values["target"],
        before=values["before"],
        old=values["old"],
        new=values["new"],
        after=values["after"],
    )
    try:
        canonical = _canonical_payload_json(evidence)
    except UnicodeEncodeError as error:
        raise ValueError("payload contains a non-UTF-8 Unicode surrogate") from error
    if raw != canonical or encode_probe_payload(evidence) != rendered:
        raise ValueError("payload JSON/base64url is not in its one canonical form")
    if not _repo_relative_target(evidence.target):
        raise ValueError("payload target is not a safe repository-relative path")
    if not evidence.payload_old:
        raise ValueError("derived payload_old is empty")
    if evidence.payload_old == evidence.payload_new:
        raise ValueError("the derived replacement does not change bytes")
    return evidence


def replay_payload_errors(
    evidence: ProbePayloadEvidence, target_bytes: bytes
) -> list[str]:
    """Runner text preflight plus the byte replacement it ultimately performs."""
    try:
        raw_text = target_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return ["target is not readable UTF-8 text"]
    content = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    payload_old = evidence.payload_old.decode("utf-8")
    payload_new = evidence.payload_new.decode("utf-8")
    text_count = content.count(payload_old)
    if text_count != 1:
        return [
            f"universal-newline payload_old occurs {text_count} times instead of once"
        ]
    if content.replace(payload_old, payload_new, 1) == content:
        return ["universal-newline replacement is inert"]
    byte_count = target_bytes.count(evidence.payload_old)
    if byte_count != 1:
        return [f"byte payload_old occurs {byte_count} times instead of exactly once"]
    replaced = target_bytes.replace(evidence.payload_old, evidence.payload_new, 1)
    return (
        [] if replaced != target_bytes else ["replacement does not change target bytes"]
    )


RENDER_BLANK_CELL_FIXTURES = (
    "",
    "&#32;",
    "&nbsp;",
    "&#8203;",
    "&ZeroWidthSpace;",
    "&#xFEFF;",
    "&#x200C;",
    "&shy;",
    "`\u200b`",
)


REPORT_COMMIT_LABEL = {
    "implementation": "Result commit",
    "verification": "Commit",
}


def report_result_commit(text: str, role: str) -> str:
    """The exact full commit the report role declares as its result under test.

    The value is admitted **backticked or bare**. A backtick-only grammar
    refused reports the toolkit's own templates told their authors to write —
    both published templates printed the SHA unbackticked, and two committed,
    therefore immutable, lifecycle reports followed them
    (`docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-02`).
    `references/committed-artifact-repair.md` step 1 calls exactly that a reader
    gap: teach the checker, never the artifact.

    The optional delimiter is captured once and matched again by backreference,
    so the two admitted forms cannot drift apart and a half-backticked value —
    an opening delimiter with no closer — is still refused rather than silently
    read as the bare form. `(?![0-9a-f])` is what stops a longer hex run from
    donating its first 40 characters, which is the only ambiguity dropping the
    delimiters could introduce; a 39-character run never reaches it.

    Nothing else widens: still exactly one declared commit per report, still
    exactly 40 lowercase hex characters, still only at the start of a
    reader-visible line carrying this role's own label — so a short SHA, a
    second declared line, an uppercase value, and a SHA in prose, in a table
    cell, in a quoted block or in code are each still refused. Trailing prose
    after the value — the ` — {message}` the verification template prints — is
    not captured, exactly as it already was not for the backticked form.
    """
    label = REPORT_COMMIT_LABEL[role]
    pattern = re.compile(
        rf"^\s*(?:[-*]\s+)?\*\*{re.escape(label)}:?\*\*\s*"
        rf"(?P<tick>`?)(?P<commit>[0-9a-f]{{40}})(?![0-9a-f])(?P=tick)"
    )
    matches = [
        match.group("commit")
        for line in GUARD._visible_lines(text)
        if (match := pattern.match(line))
    ]
    if len(matches) != 1:
        raise ValueError(
            f"report must carry exactly one full 40-character {label!r}; got {len(matches)}"
        )
    return matches[0]


DIRECT_PROTECTED_ADMISSION_REPORT_RULE_COMMIT = (
    "92ec746abbd7912ca9aa45e6875e98bf53686d78"
)


DIRECT_PROTECTED_ADMISSION_REPORT_HEADING = "## Protected independent admission"


DIRECT_PROTECTED_ADMISSION_REPORT_SCHEMA = "direct-protected-admission-v1"
BOUND_DISPATCH_REPORT_RULE_COMMIT = "94c6ba1d9b701bc90c85d06fca4a72fc349616fa"


DIRECT_PROTECTED_ADMISSION_REPORT_FIELDS = protected_runtime_record.RECORD_FIELDS


DIRECT_PROTECTED_ADMISSION_RECEIPT_FIELDS = protected_runtime_record.RECEIPT_FIELDS


DIRECT_PROTECTED_ADMISSION_ROW_FIELDS = protected_runtime_record.WRITER_FIELDS


DIRECT_PROTECTED_ADMISSION_ENVELOPE_FIELDS = (
    "resolved_model",
    "resolved_effort",
    "expected_base",
    "no_history_run_id",
    "execution_owner",
    "verdict_owner",
)


DIRECT_PROTECTED_ADMISSION_RECEIPT_ENVELOPE_FIELDS = (
    "expected_base",
    "no_history_run_id",
    "execution_owner",
    "verdict_owner",
)


PRE_ADMISSION_BLOCKED_MARKER = "pre-admission-blocked-v1"


PRE_ADMISSION_BLOCKED_TITLE = "# Implementation Verification Report"


PRE_ADMISSION_BLOCKED_MARKER_FIELD = f"`{PRE_ADMISSION_BLOCKED_MARKER}`"


PRE_ADMISSION_BLOCKED_MARKER_LINE = (
    f"- **Protected admission:** {PRE_ADMISSION_BLOCKED_MARKER_FIELD}"
)


PRE_ADMISSION_COORDINATE_RULE_COMMIT = "1019ec8501ab9a52b78ca3032344688532352cbc"


PRE_ADMISSION_BLOCKED_CARD_EVIDENCE = "Admission facts unavailable."


PRE_ADMISSION_BLOCKED_SAMPLE_CELLS = (
    "not measured — pre-admission blocked",
    "0 — card walk forbidden before semantic verification",
    "—",
    "—",
    "—",
)


PRE_ADMISSION_BLOCKED_HANDOFF_NEXT = "direct protected admission required"


DIRECT_PROTECTED_ADMISSION_HEAD = re.compile(r"[0-9a-f]{40}\Z")


DIRECT_PROTECTED_ADMISSION_RFC3339 = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})\Z"
)


PROTECTED_ADMISSION_ENVELOPE_FIELD = re.compile(
    r"^\s*-\s+\*\*Protected admission:?\*\*\s*(?P<value>.*)$",
    re.IGNORECASE,
)


PROTECTED_ADMISSION_ENVELOPE_ASSIGNMENT = re.compile(
    r"^(?P<field>resolved_model|resolved_effort|expected_base|"
    r"no_history_run_id|execution_owner|verdict_owner)=(?P<value>.+)$"
)


VERIFICATION_MOMENT_COMMIT_FIELD = re.compile(
    r"^\s*-\s+\*\*Commit:?\*\*\s*(?P<value>.*)$", re.IGNORECASE
)


VERIFICATION_MOMENT_COMMIT_VALUE = re.compile(
    r"^`(?P<commit>[0-9a-f]{40})`(?:\s+—\s+\S(?:.*\S)?)?$"
)


class _DuplicateAdmissionJsonKey(ValueError):
    """A JSON object repeated a key the canonical record must name once."""


def _duplicate_free_admission_object(
    pairs: list[tuple[str, Any]],
) -> dict[str, Any]:
    """JSON decoder hook which makes duplicate keys an explicit parse failure."""
    decoded: dict[str, Any] = {}
    for key, value in pairs:
        if key in decoded:
            raise _DuplicateAdmissionJsonKey(key)
        decoded[key] = value
    return decoded


def _reject_admission_json_constant(value: str) -> Any:
    """Reject JavaScript-only `NaN`/`Infinity` constants accepted by `json.loads`."""
    raise ValueError(f"non-JSON constant {value!r}")


def _admission_instant(value: object) -> datetime | None:
    """One timezone-aware RFC 3339 instant, otherwise no reliable time fact."""
    if (
        not isinstance(value, str)
        or DIRECT_PROTECTED_ADMISSION_RFC3339.fullmatch(value) is None
    ):
        return None
    try:
        parsed = datetime.fromisoformat(
            f"{value[:-1]}+00:00" if value.endswith("Z") else value
        )
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo is not None else None


def _admission_nonempty_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _direct_protected_admission_payload(text: str) -> tuple[str | None, list[str]]:
    # Authoring preflight and the independent staged reader share the exact
    # CommonMark section/fence grammar; the reader retains its binding checks.
    from tools.report_preflight import admission_payload

    return admission_payload(text)


def _parse_current_protected_envelope(text: str) -> Mapping[str, str] | None:
    """The authoring preflight and staged gate share the complete field grammar."""
    from tools.report_preflight import current_protected_envelope

    return current_protected_envelope(text)


def _verification_report_admitted_head(text: str) -> str | None:
    """One exact Commit in the report's real Verification moment field only."""
    values = _section_field_values(
        text, "## Verification moment", VERIFICATION_MOMENT_COMMIT_FIELD
    )
    if len(values) != 1:
        return None
    match = VERIFICATION_MOMENT_COMMIT_VALUE.fullmatch(values[0])
    return match.group("commit") if match is not None else None


def direct_protected_admission_record_errors(
    record: object,
    *,
    admitted_head: str | None,
    full_envelope: Mapping[str, str] | None,
    root: Path | None = None,
    committed: CommittedReport | None = None,
) -> list[str]:
    """Delegate direct-record semantics to the production validator."""
    return protected_runtime_record.validate_record(
        record,
        admitted_head=admitted_head,
        full_envelope=full_envelope,
        require_envelope=True,
        root=root,
        committed=committed,
    )

    """Legacy implementation retained below only as a source-shape sentinel."""
    if not isinstance(record, Mapping):
        return ["direct protected-admission JSON is not an object"]

    errors: list[str] = []
    if set(record) != DIRECT_PROTECTED_ADMISSION_REPORT_FIELDS:
        errors.append("direct protected-admission record fields are not exact")
    if record.get("schema") != DIRECT_PROTECTED_ADMISSION_REPORT_SCHEMA:
        errors.append("direct protected-admission schema is not canonical")

    verifier_model = record.get("verifier_resolved_model")
    verifier_effort = record.get("verifier_resolved_effort")
    if not _admission_nonempty_text(verifier_model):
        errors.append("verifier resolved model is missing")
    if not _admission_nonempty_text(verifier_effort):
        errors.append("verifier resolved effort is missing")
    admission_started_at = _admission_instant(record.get("admission_started_at"))
    if admission_started_at is None:
        errors.append("admission start is not RFC 3339")

    receipt = record.get("direct_launch_receipt")
    expected_base: str | None = None
    owners: tuple[str, ...] | None = None
    if not isinstance(receipt, Mapping):
        errors.append("direct launch receipt is not an object")
    else:
        if set(receipt) != DIRECT_PROTECTED_ADMISSION_RECEIPT_FIELDS:
            errors.append("direct launch receipt fields are not exact")
        accepted_model = receipt.get("accepted_model")
        accepted_effort = receipt.get("accepted_effort")
        if not _admission_nonempty_text(accepted_model):
            errors.append("launch receipt accepted model is missing")
        elif accepted_model != verifier_model:
            errors.append("launch receipt model differs from verifier model")
        if not _admission_nonempty_text(accepted_effort):
            errors.append("launch receipt accepted effort is missing")
        elif accepted_effort != verifier_effort:
            errors.append("launch receipt effort differs from verifier effort")
        issued_at = receipt.get("issued_at")
        if _admission_instant(issued_at) is None:
            errors.append("direct launch receipt issued at is not RFC 3339")
        elif issued_at != record.get("admission_started_at"):
            errors.append(
                "direct launch receipt issued at differs from admission start"
            )
        if full_envelope is None:
            errors.append(
                "verification report has no parseable current protected-admission envelope"
            )
        elif verifier_model != full_envelope.get("resolved_model"):
            errors.append("verifier model differs from current envelope")
        elif verifier_effort != full_envelope.get("resolved_effort"):
            errors.append("verifier effort differs from current envelope")
        for field in DIRECT_PROTECTED_ADMISSION_RECEIPT_ENVELOPE_FIELDS[1:]:
            receipt_value = receipt.get(field)
            if not _admission_nonempty_text(receipt_value):
                errors.append(f"direct launch receipt {field} is missing")
            elif full_envelope is not None and receipt_value != full_envelope.get(
                field
            ):
                errors.append(
                    f"direct launch receipt {field} differs from current envelope"
                )
        candidate_base = receipt.get("expected_base")
        if (
            not isinstance(candidate_base, str)
            or DIRECT_PROTECTED_ADMISSION_HEAD.fullmatch(candidate_base) is None
        ):
            errors.append("launch receipt expected base is not a full lowercase HEAD")
        else:
            expected_base = candidate_base
            if admitted_head is not None and expected_base != admitted_head:
                errors.append(
                    "launch receipt expected base differs from the report's admitted HEAD"
                )
            if full_envelope is not None and expected_base != full_envelope.get(
                "expected_base"
            ):
                errors.append(
                    "launch receipt expected base differs from current envelope"
                )
        raw_owners = receipt.get("admitted_writer_owners")
        if not isinstance(raw_owners, list) or any(
            not _admission_nonempty_text(owner) for owner in raw_owners
        ):
            errors.append("launch receipt admitted writer owners are malformed")
        else:
            owners = tuple(raw_owners)
            if not owners:
                errors.append("launch receipt has no admitted writer owners")
            elif owners != tuple(sorted(set(owners))):
                errors.append("launch receipt writer owners are not sorted uniquely")

    raw_rows = record.get("admitted_writer_rows")
    if not isinstance(raw_rows, list):
        return [*errors, "admitted writer rows are not an array"]
    if not raw_rows:
        errors.append("direct protected-admission record has no writer rows")
    row_owners: list[str] = []
    for row in raw_rows:
        if not isinstance(row, Mapping):
            errors.append("admitted writer row is not an object")
            continue
        if set(row) != DIRECT_PROTECTED_ADMISSION_ROW_FIELDS:
            errors.append("admitted writer row fields are not exact")
        owner = row.get("owner")
        if not isinstance(owner, str) or not owner.strip():
            errors.append("admitted writer owner is missing")
        else:
            row_owners.append(owner)
        if row.get("terminal_state") not in {"complete", "blocked"}:
            errors.append("admitted writer is not terminal")
        final_head = row.get("final_head")
        if (
            not isinstance(final_head, str)
            or DIRECT_PROTECTED_ADMISSION_HEAD.fullmatch(final_head) is None
        ):
            errors.append("writer final HEAD is not a full lowercase HEAD")
        elif expected_base is not None and final_head != expected_base:
            errors.append("writer final HEAD differs from expected/admitted HEAD")
        joined_at = _admission_instant(row.get("joined_at"))
        if joined_at is None:
            errors.append("writer join time is not RFC 3339")
        elif admission_started_at is not None and joined_at >= admission_started_at:
            errors.append("writer joins at or after admission start")
        if row.get("workspace_closeout") != "clean":
            errors.append("writer workspace closeout is not clean")

    if tuple(row_owners) != tuple(sorted(set(row_owners))):
        errors.append("writer rows are not sorted uniquely by owner")
    if owners is not None and tuple(row_owners) != owners:
        errors.append("writer rows do not equal admitted writer owners")
    if owners is not None:
        protected_owners = {
            value
            for value in (
                receipt.get("execution_owner")
                if isinstance(receipt, Mapping)
                else None,
                receipt.get("verdict_owner") if isinstance(receipt, Mapping) else None,
            )
            if _admission_nonempty_text(value)
        }
        if protected_owners & set(owners):
            errors.append("writer owners overlap protected verifier identities")
    return errors


def direct_protected_admission_report_errors(
    text: str, *, root: Path | None = None, committed: CommittedReport | None = None
) -> list[str]:
    """All prospective direct-admission report defects, without reading legacy reports."""
    payload, errors = _direct_protected_admission_payload(text)
    if payload is None:
        return errors
    try:
        record = json.loads(
            payload,
            object_pairs_hook=_duplicate_free_admission_object,
            parse_constant=_reject_admission_json_constant,
        )
    except _DuplicateAdmissionJsonKey as error:
        return [
            *errors,
            f"direct protected-admission JSON repeats key {error.args[0]!r}",
        ]
    except (json.JSONDecodeError, ValueError):
        return [
            *errors,
            "direct protected-admission fence does not contain strict JSON",
        ]

    canonical = json.dumps(
        record, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    )
    if payload != f"{canonical}\n":
        errors.append("direct protected-admission JSON is not canonical compact form")
    admitted_head = _verification_report_admitted_head(text)
    if admitted_head is None:
        errors.append(
            "verification report has no exact full Commit for direct-admission HEAD "
            "binding"
        )
    errors.extend(
        direct_protected_admission_record_errors(
            record,
            admitted_head=admitted_head,
            full_envelope=_parse_current_protected_envelope(text),
            root=root,
            committed=committed,
        )
    )
    return errors


def _has_direct_protected_admission_json(text: str) -> bool:
    from tools.pre_admission_report import has_direct_admission_json

    return has_direct_admission_json(text)


def pre_admission_blocked_report_errors(
    text: str,
    *,
    require_missing_coordinate: bool = True,
    require_receipt_call: bool = True,
    expected_card_outcome: str = "not checked",
) -> list[str]:
    """Publication and editable preflight validate the same complete refusal form."""
    from tools.pre_admission_report import (
        pre_admission_blocked_report_errors as validate,
    )

    return validate(
        text,
        require_missing_coordinate=require_missing_coordinate,
        require_receipt_call=require_receipt_call,
        expected_card_outcome=expected_card_outcome,
    )


def selects_pre_admission_blocked_form(text: str) -> bool:
    """A field selects the grammar; prose, quotes and hidden mentions do not."""
    from tools.pre_admission_report import selects_pre_admission_blocked_form as selects

    return selects(text)


def verification_admission_report_errors(
    text: str,
    *,
    require_missing_coordinate: bool = True,
    require_receipt_call: bool = True,
    expected_card_outcome: str = "not checked",
    root: Path | None = None,
    committed: CommittedReport | None = None,
) -> list[str]:
    """Strict direct admission unless the report explicitly selects the blocked form."""
    if selects_pre_admission_blocked_form(text):
        return pre_admission_blocked_report_errors(
            text,
            require_missing_coordinate=require_missing_coordinate,
            require_receipt_call=require_receipt_call,
            expected_card_outcome=expected_card_outcome,
        )
    return direct_protected_admission_report_errors(
        text, root=root, committed=committed
    )


def _is_verification_report_document(text: str) -> bool:
    """Content, rather than a mutable filename, identifies a verification report."""
    lines = reader_visible_markdown(text).visible
    return "## Verification moment" in lines and "## Card verification" in lines


def _is_lifecycle_verification_report(record: str, text: str) -> bool:
    """Physical lifecycle Markdown, excluding archived foreign diagnostic proof."""
    return GUARD._lifecycle_path(record) and _is_verification_report_document(text)


def direct_protected_admission_report_corpus(
    boundary: str,
    *,
    root: Path = ROOT,
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]] | None:
    """Every lifecycle verification, including noncanonical names in either root."""
    corpus = tracked_report_corpus(
        boundary, prefix="docs/", role=None, subtree="docs", root=root
    )
    if corpus is None:
        return None
    post, pre = corpus
    return (
        [
            (record, text)
            for record, text in post
            if _is_lifecycle_verification_report(record, text)
        ],
        [
            (record, text)
            for record, text in pre
            if _is_lifecycle_verification_report(record, text)
        ],
    )


def _report_state(
    root: Path,
) -> tuple[str, str, str, frozenset[str] | None, object] | None:
    """The state the pre-admission readers read, as one memo key, or ``None``.

    Resolved root, `HEAD`, a digest of the `git ls-files --stage` snapshot, the staged
    subject `tracked_report_corpus` narrows to when `root` is this repository, and the
    module's current `tracked_report_corpus` global, which a test injects its corpus
    through. ``None`` when `HEAD` does not resolve: there is no token to key on, so the
    caller derives uncached, as `paths_added_before` does.
    """
    head = git_output("rev-parse", "HEAD", root=root)
    staged = git_bytes("ls-files", "--stage", "-z", root=root)
    if head is None or not head.strip() or staged is None:
        return None
    resolved = root.resolve()
    return (
        str(resolved),
        head.strip(),
        hashlib.sha256(staged).hexdigest(),
        staged_subject_paths() if resolved == ROOT.resolve() else None,
        tracked_report_corpus,
    )


@functools.lru_cache(maxsize=16)
def _pre_admission_coordinate_corpus_at(
    root: str, head: str, index: str, subject: frozenset[str] | None, corpus: object
) -> tuple[tuple[tuple[str, str], ...], tuple[tuple[str, str], ...]] | None:
    """`_derive_pre_admission_coordinate_report_corpus` keyed on `_report_state`.

    The state is the freshness token and is deliberately unread in the body. A
    `SkipTest` raised by the derivation is never stored, and the value is a tuple of
    tuples so that no caller can mutate what the next caller receives.
    """
    derived = _derive_pre_admission_coordinate_report_corpus(root=Path(root))
    return None if derived is None else (tuple(derived[0]), tuple(derived[1]))


def pre_admission_coordinate_report_corpus(
    *, root: Path = ROOT
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]] | None:
    """Blocked verification reports partitioned at the missing-coordinate rule commit.

    The legacy set never changes within one `_report_state`, so a process derives it
    once rather than once per report (`docs/audits/tests-review-report-v2.md#CR-01`).
    Every caller receives its own lists.
    """
    state = _report_state(root)
    if state is None:
        return _derive_pre_admission_coordinate_report_corpus(root=root)
    cached = _pre_admission_coordinate_corpus_at(*state)
    return None if cached is None else (list(cached[0]), list(cached[1]))


def _derive_pre_admission_coordinate_report_corpus(
    *, root: Path = ROOT
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]] | None:
    """Blocked verification reports partitioned at the missing-coordinate rule commit."""
    corpus = tracked_report_corpus(
        PRE_ADMISSION_COORDINATE_RULE_COMMIT,
        role=VERIFICATION_REPORT_ROLE,
        root=root,
    )
    if corpus is None:
        return None
    post, pre = corpus
    # The same structural selector the branch above uses. Membership in this corpus and
    # selection of the blocked branch are one question asked twice, so they read one
    # predicate: a corpus built on the retired whole-text substring would have put a
    # report into the legacy set that the validator then judged as a direct record.
    # Measured over the committed corpus at `314f6a2`: the legacy set is unchanged at
    # one report either way, and the only post-boundary member the narrowing drops is
    # the report `IV-02` names, which is a direct-record report and never was blocked.
    return (
        [
            (record, text)
            for record, text in post
            if selects_pre_admission_blocked_form(text)
        ],
        [
            (record, text)
            for record, text in pre
            if selects_pre_admission_blocked_form(text)
        ],
    )


def pre_admission_coordinate_report_errors(
    record: str,
    text: str,
    *,
    root: Path = ROOT,
    committed: CommittedReport | None = None,
) -> list[str]:
    """Apply the new field only to reports added at or after its Git boundary."""
    corpus = pre_admission_coordinate_report_corpus(root=root)
    legacy = (
        frozenset(item[0] for item in corpus[1]) if corpus is not None else frozenset()
    )
    return verification_admission_report_errors(
        text,
        require_missing_coordinate=record not in legacy,
        require_receipt_call=record not in legacy,
        expected_card_outcome="blocked" if record in legacy else "not checked",
        root=root,
        committed=committed,
    )


@functools.lru_cache(maxsize=256)
def _direct_admission_errors_at(
    root: str,
    head: str,
    index: str,
    subject: frozenset[str] | None,
    corpus: object,
    record: str,
    text: str,
) -> tuple[str, ...]:
    """`_derive_direct_protected_admission_corpus_errors` keyed on `_report_state`.

    The record path and its exact text complete the key; the state is a freshness token
    unread in the body, and the value a tuple so that no caller can mutate it.
    """
    return tuple(
        _derive_direct_protected_admission_corpus_errors(record, text, root=Path(root))
    )


def direct_protected_admission_corpus_errors(
    record: str,
    text: str,
    *,
    root: Path = ROOT,
) -> list[str]:
    """Admission-form errors plus the real Git identity of its staged report HEAD.

    The corpus is the HEAD/index union, so each subject claims to be the report
    committed unchanged at HEAD; Git decides whether it is. A staged-new or
    staged-modified report fails that claim and is validated strictly.

    The three report sweeps validate the same reports in one process, so the result is
    memoised per `_report_state`, record and text. Every caller receives its own list.
    """
    state = _report_state(root)
    if state is None:
        return _derive_direct_protected_admission_corpus_errors(record, text, root=root)
    return list(_direct_admission_errors_at(*state, record, text))


def _derive_direct_protected_admission_corpus_errors(
    record: str,
    text: str,
    *,
    root: Path = ROOT,
) -> list[str]:
    errors = pre_admission_coordinate_report_errors(
        record,
        text,
        root=root,
        committed=CommittedReport(path=record, data=text.encode("utf-8")),
    )
    admitted_head = _verification_report_admitted_head(text)
    if admitted_head is not None and (
        commit_error := report_commit_error(record, admitted_head, root=root)
    ):
        errors.append(f"direct-admission Commit is not legitimate: {commit_error}")
    return errors


def bound_dispatch_report_errors(
    record: str, text: str, *, root: Path = ROOT
) -> list[str]:
    """New direct reports retain the binding checked at their native dispatch."""
    errors = direct_protected_admission_corpus_errors(record, text, root=root)
    if selects_pre_admission_blocked_form(text):
        return errors
    payload, _ = _direct_protected_admission_payload(text)
    if payload is not None:
        try:
            value = protected_runtime_record.parse_canonical_json(payload)
        except ValueError:
            return errors
        if value.get("schema") != "direct-protected-admission-v2":
            errors.append(
                "new direct report requires the native dispatch payload binding"
            )
    return errors


def bound_dispatch_report_corpus(
    *, root: Path = ROOT, boundary: str = BOUND_DISPATCH_REPORT_RULE_COMMIT
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Use stage-0 bytes in both artifact roots without reclassifying legacy reports."""
    inventory = indexed_report_inventory(
        prefix="docs/", role=None, subtree="docs", root=root
    )
    if inventory is None:
        raise AssertionError("cannot read protected report index")
    before = paths_added_before(boundary, subtree="docs", root=root)
    if before is None:
        # Foreign Git histories have no toolkit cutover commit. Their existing
        # immutable reports remain legacy; newly staged reports obey today's rule.
        paths = git_bytes(
            "ls-tree", "-r", "--name-only", "-z", "HEAD", "--", "docs", root=root
        )
        if paths is None:
            raise AssertionError("cannot derive foreign protected report history")
        before = {path.decode("utf-8") for path in paths.split(b"\0") if path}
    records, texts = inventory
    return partition_report_corpus(
        [
            record
            for record in records
            if _is_lifecycle_verification_report(record, texts[record])
        ],
        before,
        prefix="docs/",
        role=None,
        read_text=texts.get,
    )


DIRECT_ADMISSION_EXCEPTIONS: dict[str, dict[str, str]] = {}


def direct_admission_discharged(record: str, text: str) -> bool:
    """Whether `record`'s admission defect is the exact one a reviewed entry discharges.

    The recorded `admission` must be the report's complete reader-visible `Protected
    admission` field, and its only one: a report carrying a second such field is a
    different artifact from the one reviewed, and gets no exemption. A record absent
    from `DIRECT_ADMISSION_EXCEPTIONS` is never discharged, whatever its date or path.
    """
    waiver = DIRECT_ADMISSION_EXCEPTIONS.get(record)
    if waiver is None:
        return False
    values = _reader_visible_field_values(text, PROTECTED_ADMISSION_ENVELOPE_FIELD)
    return values == [waiver["admission"]]


class DirectProtectedAdmissionInVerificationReportsTests(unittest.TestCase):
    """Post-cutover verification reports publish one independent admission receipt."""

    HEAD = "a" * 40
    RUN_ID = "fresh-no-history-run"
    EXECUTION_OWNER = "execution:fresh-verifier"
    VERDICT_OWNER = "verdict:fresh-verifier"
    ADMISSION_STARTED_AT = "2026-08-23T10:00:00Z"

    def record(self, head: str | None = None) -> dict[str, object]:
        """One canonical direct record whose independent facts agree."""
        admitted_head = self.HEAD if head is None else head
        return {
            "admission_started_at": self.ADMISSION_STARTED_AT,
            "admitted_writer_rows": [
                {
                    "final_head": admitted_head,
                    "joined_at": "2026-08-23T09:59:58Z",
                    "owner": "writer-a",
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                },
                {
                    "final_head": admitted_head,
                    "joined_at": "2026-08-23T09:59:59Z",
                    "owner": "writer-b",
                    "terminal_state": "blocked",
                    "workspace_closeout": "clean",
                },
            ],
            "direct_launch_receipt": {
                "accepted_effort": "high",
                "accepted_model": "accepted-verifier-model",
                "admitted_writer_owners": ["writer-a", "writer-b"],
                "execution_owner": self.EXECUTION_OWNER,
                "expected_base": admitted_head,
                "issued_at": self.ADMISSION_STARTED_AT,
                "no_history_run_id": self.RUN_ID,
                "verdict_owner": self.VERDICT_OWNER,
            },
            "schema": DIRECT_PROTECTED_ADMISSION_REPORT_SCHEMA,
            "verifier_resolved_effort": "high",
            "verifier_resolved_model": "accepted-verifier-model",
        }

    @staticmethod
    def canonical(record: object) -> str:
        return json.dumps(
            record, ensure_ascii=False, separators=(",", ":"), sort_keys=True
        )

    def report(
        self,
        *,
        record: object | None = None,
        payload: str | None = None,
        fence_info: str = "json",
        before_fence: str = "",
        after_fence: str = "",
        head: str | None = None,
        envelope: str | None = None,
    ) -> str:
        """A minimal produced verification report with an optional adverse shape."""
        admitted_head = self.HEAD if head is None else head
        materialized_record = self.record(admitted_head) if record is None else record
        materialized_payload = (
            self.canonical(materialized_record) if payload is None else payload
        )
        full_envelope = (
            "complete; "
            "`resolved_model=accepted-verifier-model`; "
            "`resolved_effort=high`; "
            f"`expected_base={admitted_head}`; "
            f"`no_history_run_id={self.RUN_ID}`; "
            f"`execution_owner={self.EXECUTION_OWNER}`; "
            f"`verdict_owner={self.VERDICT_OWNER}`"
            if envelope is None
            else envelope
        )
        section = [DIRECT_PROTECTED_ADMISSION_REPORT_HEADING, ""]
        if before_fence:
            section.extend((before_fence, ""))
        section.extend((f"```{fence_info}", materialized_payload, "```"))
        if after_fence:
            section.extend((after_fence, ""))
        return "\n".join(
            (
                "# Implementation Verification Report — fixture",
                "",
                "## Verification moment",
                f"- **Commit:** `{admitted_head}`",
                f"- **Protected admission:** {full_envelope}",
                "",
                *section,
                "",
                "## Handoff",
                "- Source: fixture",
                "",
            )
        )

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = direct_protected_admission_report_corpus(
            DIRECT_PROTECTED_ADMISSION_REPORT_RULE_COMMIT,
        )
        if corpus is None:
            self.skipTest(
                "no Git work tree, or the direct protected-admission boundary does "
                "not resolve here; the prospective corpus cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_verification_report_has_one_valid_direct_record(
        self,
    ) -> None:
        post, _ = self.reports()
        for report, text in post:
            if direct_admission_discharged(report, text):
                continue  # enumerated, reviewed, unrepairable; see the map above
            with self.subTest(report=report):
                self.assertEqual(
                    direct_protected_admission_corpus_errors(report, text),
                    [],
                    f"{report}: protected admission is neither a valid direct receipt "
                    "nor the narrow pre-admission blocked form",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_recorded_admission_exception_still_names_a_live_defect(self) -> None:
        # The same bijection `CHAIN_HEAD_EXCEPTIONS` is held to, for the same reason:
        # a loop over an emptied constant runs zero times and passes.
        post, _ = self.reports()
        texts = dict(post)
        justified = {
            record
            for record, text in post
            if direct_protected_admission_corpus_errors(record, text)
        }
        self.assertEqual(
            sorted(set(DIRECT_ADMISSION_EXCEPTIONS) - justified),
            [],
            "a recorded exception the corpus no longer justifies: its report is "
            "compliant, missing, renamed, or outside the post-rule subject set. "
            "Remove the DIRECT_ADMISSION_EXCEPTIONS entry",
        )
        self.assertEqual(
            sorted(justified - set(DIRECT_ADMISSION_EXCEPTIONS)),
            [],
            "a post-rule verification report publishes neither a valid direct "
            "receipt nor the narrow pre-admission blocked form, and no exception "
            "records it; fix the report before it is committed, or record it with "
            "the finding that carries it forward",
        )
        for record, waiver in DIRECT_ADMISSION_EXCEPTIONS.items():
            with self.subTest(report=record):
                self.assertEqual(
                    set(waiver),
                    {"admission", "reason", "finding"},
                    f"{record}: exception fields are not exact",
                )
                self.assertTrue(
                    direct_admission_discharged(record, texts[record]),
                    f"{record}: the exception's recorded `Protected admission` is "
                    "not the field the report now carries — an exact equality, so "
                    "any edit at all retires the entry rather than widening it",
                )
                self.assertTrue(waiver["reason"].strip(), f"{record}: no reason given")
                finding_path, finding_id = waiver_finding_reference(
                    self, record, waiver["finding"]
                )
                assert_finding_identified_uniquely(
                    self, record, finding_path, finding_id
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_committed_report_reads_its_pruned_writers_as_recorded_history(
        self,
    ) -> None:
        # A fresh clone carries no isolated writer commit; the committed report
        # still reads, while a staged edit or a staged copy of the same bytes
        # does not inherit that context and is validated strictly.
        from tests.test_worker_terminal_record import PrunedWriterHistory

        with tempfile.TemporaryDirectory() as directory:
            history = PrunedWriterHistory(Path(directory))
            head = history.admitted_head
            record = self.record(head)
            record["admitted_writer_rows"] = history.record["admitted_writer_rows"]
            record["direct_launch_receipt"]["admitted_writer_owners"] = history.record[
                "direct_launch_receipt"
            ]["admitted_writer_owners"]
            text = self.report(record=record, head=head)
            path = "docs/impl-guides/pruned-impl-guide-20260101-0000-verify-report-20260101-0800.md"
            (history.root / path).write_bytes(text.encode("utf-8"))
            commit = history.commit("committed verification report")
            history.prune()
            unreadable = "writer 'writer-a' provenance commit is unreadable"
            self.assertEqual(
                direct_protected_admission_report_errors(text, root=history.root),
                [unreadable],
            )
            self.assertEqual(
                direct_protected_admission_corpus_errors(path, text, root=history.root),
                [],
            )
            edited = text + "\n"
            (history.root / path).write_bytes(edited.encode("utf-8"))
            history.git("add", path)
            self.assertEqual(
                direct_protected_admission_corpus_errors(
                    path, edited, root=history.root
                ),
                [
                    f"{unreadable}; committed-report context not established: "
                    f"{path}: the parsed bytes are not the blob committed at {commit}"
                ],
            )
            copy = path.replace("-0800.md", "-0900.md")
            (history.root / copy).write_bytes(text.encode("utf-8"))
            history.git("add", copy)
            self.assertEqual(
                direct_protected_admission_corpus_errors(copy, text, root=history.root),
                [
                    f"{unreadable}; committed-report context not established: "
                    f"{copy} is not one regular blob at {commit}",
                    "direct-admission Commit is not legitimate: a staged report must "
                    "name its clean HEAD as the result commit",
                ],
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_valid_canonical_record_binds_the_parseable_existing_envelope(self) -> None:
        self.assertEqual(direct_protected_admission_report_errors(self.report()), [])

    PROSE_MENTION = (
        f"\nThe control launch returned `{PRE_ADMISSION_BLOCKED_MARKER}`, so this "
        "run\ntook the direct route instead and did not block.\n"
    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_prose_mention_of_the_marker_stays_on_the_direct_branch(self) -> None:
        # IMPL-02 (`…-2118.md#IMPL-02`, source `…-2049.md#IV-04`): the exact tax the
        # previous whole-text selector charged. A report with a valid direct record
        # that merely explains why it did *not* block must read under the direct
        # branch and pass — the author of the report that emitted `IV-04` had to
        # reword three innocent sentences to get a green, and should not have had to.
        text = self.report() + self.PROSE_MENTION
        self.assertIn(PRE_ADMISSION_BLOCKED_MARKER, text)
        self.assertFalse(selects_pre_admission_blocked_form(text))
        self.assertEqual(verification_admission_report_errors(text), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_reverting_to_whole_text_matching_reddens_the_prose_test(self) -> None:
        # Mutation visibility for the test above, in the module's own idiom: put the
        # retired substring predicate back and the prose case must fail again. Without
        # this, a later refactor could restore whole-text matching and nothing would
        # say so.
        original = globals()["selects_pre_admission_blocked_form"]
        globals()["selects_pre_admission_blocked_form"] = lambda text: (
            PRE_ADMISSION_BLOCKED_MARKER in text
        )
        try:
            result = unittest.TestResult()
            DirectProtectedAdmissionInVerificationReportsTests(
                "test_a_prose_mention_of_the_marker_stays_on_the_direct_branch"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "whole-text matching left the prose case green, so that case is not "
                "measuring where the marker counts",
            )
        finally:
            globals()["selects_pre_admission_blocked_form"] = original

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_report_that_emitted_the_finding_reads_under_the_direct_branch(
        self,
    ) -> None:
        # The integration half, read from the committed artifact `IV-04` was measured
        # on rather than from a fixture: injecting the marker into one word of its
        # ordinary prose must not change how it is read. `IV-04`'s own recorded value
        # at emission for this pair was `clean 0 probed 21`.
        record = (
            "docs/impl-guides/operator-findings-20260830-1244-learning-ingest-"
            "impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-"
            "20260831-0002-verify-report-20260831-2049.md"
        )
        source = ROOT / record
        if not source.is_file():
            self.skipTest(f"{record} is not present in this checkout")
        clean = source.read_text(encoding="utf-8")
        probed = clean.replace(
            "narrow pre-admission blocked form",
            f"narrow {PRE_ADMISSION_BLOCKED_MARKER} form",
            1,
        )
        self.assertNotEqual(probed, clean, "the probed prose is no longer present")
        self.assertFalse(selects_pre_admission_blocked_form(probed))
        self.assertEqual(
            verification_admission_report_errors(probed),
            verification_admission_report_errors(clean),
            "one prose word changed the branch a committed report is read under",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_canonical_blocked_field_beside_a_direct_record_stays_an_error(
        self,
    ) -> None:
        # The two forms are exclusive and must remain so: narrowing *where* the marker
        # counts must not let a report claim both. A canonical marker field in
        # `## Verification moment` selects the blocked branch, which then rejects the
        # direct section and its JSON.
        text = self.report().replace(
            "## Protected independent admission",
            f"{PRE_ADMISSION_BLOCKED_MARKER_LINE}\n\n"
            "## Protected independent admission",
            1,
        )
        self.assertTrue(selects_pre_admission_blocked_form(text))
        errors = verification_admission_report_errors(text)
        self.assertIn(
            "pre-admission blocked report contains direct-admission section", errors
        )
        self.assertIn(
            "pre-admission blocked report contains direct-admission JSON", errors
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_exact_json_shape_rejects_extra_missing_and_duplicate_fields(self) -> None:
        top_extra = self.record()
        top_extra["copied"] = "receipt"
        top_missing = self.record()
        top_missing.pop("schema")
        receipt_extra = self.record()
        receipt = receipt_extra["direct_launch_receipt"]
        assert isinstance(receipt, dict)
        receipt["replay"] = "prior"
        receipt_missing = self.record()
        receipt = receipt_missing["direct_launch_receipt"]
        assert isinstance(receipt, dict)
        receipt.pop("accepted_effort")
        row_extra = self.record()
        rows = row_extra["admitted_writer_rows"]
        assert isinstance(rows, list) and isinstance(rows[0], dict)
        rows[0]["copied"] = "row"
        row_missing = self.record()
        rows = row_missing["admitted_writer_rows"]
        assert isinstance(rows, list) and isinstance(rows[0], dict)
        rows[0].pop("workspace_closeout")
        duplicate_payload = self.canonical(self.record()).replace(
            '"schema":"direct-protected-admission-v1"',
            '"schema":"direct-protected-admission-v1",'
            '"schema":"direct-protected-admission-v1"',
            1,
        )
        pretty_payload = json.dumps(self.record(), indent=2, sort_keys=True)
        cases = (
            (
                "extra top-level field",
                self.report(record=top_extra),
                "direct protected-admission record fields are not exact",
            ),
            (
                "missing top-level field",
                self.report(record=top_missing),
                "direct protected-admission record fields are not exact",
            ),
            (
                "extra receipt field",
                self.report(record=receipt_extra),
                "direct launch receipt fields are not exact",
            ),
            (
                "missing receipt field",
                self.report(record=receipt_missing),
                "direct launch receipt fields are not exact",
            ),
            (
                "extra writer-row field",
                self.report(record=row_extra),
                "admitted writer row fields are not exact",
            ),
            (
                "missing writer-row field",
                self.report(record=row_missing),
                "admitted writer row fields are not exact",
            ),
            (
                "duplicate JSON key",
                self.report(payload=duplicate_payload),
                "direct protected-admission JSON repeats key",
            ),
            (
                "non-canonical pretty JSON",
                self.report(payload=pretty_payload),
                "direct protected-admission JSON is not canonical compact form",
            ),
        )
        for name, text, expected in cases:
            with self.subTest(shape=name):
                self.assertTrue(
                    any(
                        expected in error
                        for error in direct_protected_admission_report_errors(text)
                    )
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_semantics_reject_copy_replay_and_mismatched_facts(self) -> None:
        replay = self.record()
        receipt = replay["direct_launch_receipt"]
        assert isinstance(receipt, dict)
        receipt["no_history_run_id"] = "prior-no-history-run"
        wrong_head = self.record()
        receipt = wrong_head["direct_launch_receipt"]
        assert isinstance(receipt, dict)
        receipt["expected_base"] = "b" * 40
        upper_head = self.record()
        rows = upper_head["admitted_writer_rows"]
        assert isinstance(rows, list) and isinstance(rows[0], dict)
        rows[0]["final_head"] = "A" * 40
        owner = self.record()
        rows = owner["admitted_writer_rows"]
        assert isinstance(rows, list) and isinstance(rows[1], dict)
        rows[1]["owner"] = "writer-c"
        timing = self.record()
        rows = timing["admitted_writer_rows"]
        assert isinstance(rows, list) and isinstance(rows[1], dict)
        rows[1]["joined_at"] = self.ADMISSION_STARTED_AT
        model = self.record()
        receipt = model["direct_launch_receipt"]
        assert isinstance(receipt, dict)
        receipt["accepted_model"] = "prior-verifier-model"
        effort = self.record()
        receipt = effort["direct_launch_receipt"]
        assert isinstance(receipt, dict)
        receipt["accepted_effort"] = "prior-verifier-effort"
        empty_writers = self.record()
        receipt = empty_writers["direct_launch_receipt"]
        assert isinstance(receipt, dict)
        receipt["admitted_writer_owners"] = []
        empty_writers["admitted_writer_rows"] = []
        verifier_as_writer = self.record()
        receipt = verifier_as_writer["direct_launch_receipt"]
        rows = verifier_as_writer["admitted_writer_rows"]
        assert isinstance(receipt, dict) and isinstance(rows, list)
        receipt["admitted_writer_owners"] = [self.EXECUTION_OWNER, "writer-b"]
        assert isinstance(rows[0], dict)
        rows[0]["owner"] = self.EXECUTION_OWNER
        missing_commit = self.report().replace(
            f"- **Commit:** `{self.HEAD}`\n",
            "",
            1,
        )
        cases = (
            (
                "copy/replay receipt",
                self.report(record=replay),
                "direct launch receipt no_history_run_id differs from current envelope",
            ),
            (
                "mismatched admitted head",
                self.report(record=wrong_head),
                "launch receipt expected base differs from the report's admitted HEAD",
            ),
            (
                "uppercase writer head",
                self.report(record=upper_head),
                "writer final HEAD is not a full lowercase HEAD",
            ),
            (
                "mismatched writer owner",
                self.report(record=owner),
                "writer rows do not equal admitted writer owners",
            ),
            (
                "late writer",
                self.report(record=timing),
                "writer joins at or after admission start",
            ),
            (
                "mismatched model",
                self.report(record=model),
                "launch receipt model differs from verifier model",
            ),
            (
                "mismatched effort",
                self.report(record=effort),
                "launch receipt effort differs from verifier effort",
            ),
            (
                "empty writer inventory",
                self.report(record=empty_writers),
                "launch receipt has no admitted writer owners",
            ),
            (
                "verifier presented as writer",
                self.report(record=verifier_as_writer),
                "writer owners overlap protected verifier identities",
            ),
            (
                "missing admitted head",
                missing_commit,
                "has no exact full Commit for direct-admission HEAD binding",
            ),
        )
        for name, text, expected in cases:
            with self.subTest(semantic=name):
                self.assertTrue(
                    any(
                        expected in error
                        for error in direct_protected_admission_report_errors(text)
                    )
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_envelope_and_verification_moment_bind_every_direct_identity(self) -> None:
        missing_envelope = self.report().replace(
            f"- **Protected admission:** complete; "
            f"`resolved_model=accepted-verifier-model`; "
            f"`resolved_effort=high`; `expected_base={self.HEAD}`; "
            f"`no_history_run_id={self.RUN_ID}`; "
            f"`execution_owner={self.EXECUTION_OWNER}`; "
            f"`verdict_owner={self.VERDICT_OWNER}`\n",
            "",
            1,
        )
        opaque_envelope = self.report(envelope="complete but not parseable")
        duplicate_envelope = self.report(
            envelope=(
                "`resolved_model=accepted-verifier-model`; "
                "`resolved_effort=high`; "
                f"`expected_base={self.HEAD}`; "
                f"`no_history_run_id={self.RUN_ID}`; "
                f"`execution_owner={self.EXECUTION_OWNER}`; "
                f"`verdict_owner={self.VERDICT_OWNER}`; "
                f"`no_history_run_id={self.RUN_ID}`"
            )
        )
        unavailable_model = self.report().replace(
            "`resolved_model=accepted-verifier-model`",
            "`resolved_model=unavailable`",
            1,
        )
        wrong_effort = self.report().replace(
            "`resolved_effort=high`", "`resolved_effort=low`", 1
        )
        wrong_base = self.report().replace(
            f"`expected_base={self.HEAD}`", f"`expected_base={'b' * 40}`", 1
        )
        malformed_then_handoff = (
            self.report()
            .replace(
                f"- **Commit:** `{self.HEAD}`",
                "- **Commit:** `not-a-commit`",
                1,
            )
            .replace(
                "## Handoff\n- Source: fixture",
                f"## Handoff\n- **Commit:** `{self.HEAD}`\n- Source: fixture",
                1,
            )
        )
        ambiguous_commit = self.report().replace(
            f"- **Commit:** `{self.HEAD}`",
            f"- **Commit:** `{self.HEAD}` and prior `{'b' * 40}`",
            1,
        )
        suffix_commit = self.report().replace(
            f"- **Commit:** `{self.HEAD}`",
            f"- **Commit:** `{self.HEAD}` — verified tree",
            1,
        )
        cases = (
            (
                "missing envelope",
                missing_envelope,
                "has no parseable current protected-admission envelope",
            ),
            (
                "opaque envelope",
                opaque_envelope,
                "has no parseable current protected-admission envelope",
            ),
            (
                "duplicate envelope binding",
                duplicate_envelope,
                "has no parseable current protected-admission envelope",
            ),
            (
                "unavailable envelope model",
                unavailable_model,
                "verifier model differs from current envelope",
            ),
            (
                "contradictory envelope effort",
                wrong_effort,
                "verifier effort differs from current envelope",
            ),
            (
                "contradictory envelope base",
                wrong_base,
                "launch receipt expected base differs from current envelope",
            ),
            (
                "malformed verification Commit plus handoff Commit",
                malformed_then_handoff,
                "has no exact full Commit for direct-admission HEAD binding",
            ),
            (
                "ambiguous verification Commit",
                ambiguous_commit,
                "has no exact full Commit for direct-admission HEAD binding",
            ),
        )
        for name, text, expected in cases:
            with self.subTest(binding=name):
                self.assertTrue(
                    any(
                        expected in error
                        for error in direct_protected_admission_report_errors(text)
                    )
                )
        self.assertEqual(direct_protected_admission_report_errors(suffix_commit), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_section_refuses_omission_malformed_uppercase_multiple_and_prose_fences(
        self,
    ) -> None:
        omitted = self.report().replace(
            DIRECT_PROTECTED_ADMISSION_REPORT_HEADING,
            "## Admission notes",
            1,
        )
        multiple = self.report().replace(
            "```\n\n## Handoff",
            "```\n\n```json\n{}\n```\n\n## Handoff",
            1,
        )
        payload = self.canonical(self.record())
        quoted = self.report().replace(
            f"```json\n{payload}\n```",
            f"> ```json\n> {payload}\n> ```",
            1,
        )
        cases = (
            (
                "omission",
                omitted,
                "expected exactly one reader-visible",
            ),
            (
                "malformed JSON",
                self.report(payload='{"schema":'),
                "does not contain strict JSON",
            ),
            (
                "uppercase fence",
                self.report(fence_info="JSON"),
                "fence must be lower-case `json`",
            ),
            (
                "multiple fences",
                multiple,
                "expected exactly one JSON fence",
            ),
            (
                "prose beside fence",
                self.report(before_fence="A prose substitute is not a receipt."),
                "contains prose or content outside its JSON fence",
            ),
            (
                "prose fence",
                self.report(fence_info="text", payload="not JSON"),
                "fence must be lower-case `json`",
            ),
            (
                "quoted fence",
                quoted,
                "expected exactly one JSON fence",
            ),
        )
        for name, text, expected in cases:
            with self.subTest(section=name):
                self.assertTrue(
                    any(
                        expected in error
                        for error in direct_protected_admission_report_errors(text)
                    )
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_index_visible_post_rule_report_is_a_subject_before_its_commit(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            record = "docs/impl-guides/staged-verify-report-20990101-0000.md"
            path = root / record
            path.parent.mkdir(parents=True)
            text = self.report(head=head)
            path.write_text(text, encoding="utf-8")
            _test_git(root, "add", record)
            corpus = tracked_report_corpus(
                head, role=VERIFICATION_REPORT_ROLE, root=root
            )
            self.assertIsNotNone(corpus)
            assert corpus is not None
            post, pre = corpus
            self.assertEqual(pre, [])
            self.assertEqual(post, [(record, text)])
            self.assertEqual(direct_protected_admission_report_errors(post[0][1]), [])
            self.assertEqual(
                direct_protected_admission_corpus_errors(record, post[0][1], root=root),
                [],
            )
            invalid = text.replace(
                DIRECT_PROTECTED_ADMISSION_REPORT_HEADING,
                "## Missing direct admission",
                1,
            )
            path.write_text(invalid, encoding="utf-8")
            _test_git(root, "add", record)
            invalid_corpus = tracked_report_corpus(
                head, role=VERIFICATION_REPORT_ROLE, root=root
            )
            self.assertIsNotNone(invalid_corpus)
            assert invalid_corpus is not None
            invalid_post, invalid_pre = invalid_corpus
            self.assertEqual(invalid_pre, [])
            self.assertEqual(invalid_post, [(record, invalid)])
            self.assertTrue(
                direct_protected_admission_report_errors(invalid_post[0][1]),
                "the stage-0 corpus reader must surface a newly staged invalid "
                "verification report",
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_lifecycle_roots_remain_checked_beside_foreign_diagnostic_copies(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            text = self.staged_invalid_report().replace(self.HEAD, head)
            reports = [
                f"{prefix}misplaced-report.md" for prefix in GUARD.ARTIFACT_ROOTS
            ]
            copies = [
                "docs/diagnostics/evidence/original-report.txt",
                "docs/diagnostics/evidence/published-report.md",
                "docs/plumbrule/README.md",
            ]
            for record in reports + copies:
                path = root / record
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            _test_git(root, "add", "docs")
            expected = sorted((record, text) for record in reports)
            self.assertEqual(
                direct_protected_admission_report_corpus(head, root=root),
                (expected, []),
            )
            self.assertEqual(
                bound_dispatch_report_corpus(root=root, boundary=head),
                (expected, []),
            )
            for record in reports:
                self.assertTrue(bound_dispatch_report_errors(record, text, root=root))
            for record in copies:
                self.assertEqual((root / record).read_bytes(), text.encode("utf-8"))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_content_subject_and_real_commit_gate_cover_staged_noncanonical_paths(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            record = "docs/audits/misplaced-verification.md"
            path = root / record
            path.parent.mkdir(parents=True)
            text = self.report(head=head).replace(
                "# Implementation Verification Report — fixture",
                "# Verification report — deliberately noncanonical title",
                1,
            )
            text = text.replace(
                "## Protected independent admission",
                "## Card verification\n\n| Card | Outcome | Evidence |\n| --- | --- | --- |\n"
                "| IMPL-01 | blocked | fixture |\n\n"
                "## Protected independent admission",
                1,
            )
            path.write_text(text, encoding="utf-8")
            _test_git(root, "add", record)
            corpus = direct_protected_admission_report_corpus(head, root=root)
            self.assertIsNotNone(corpus)
            assert corpus is not None
            post, pre = corpus
            self.assertEqual(pre, [])
            self.assertEqual(post, [(record, text)])
            self.assertEqual(
                direct_protected_admission_corpus_errors(record, text, root=root), []
            )

            fake_head = "a" * 40
            forged = text.replace(head, fake_head)
            path.write_text(forged, encoding="utf-8")
            _test_git(root, "add", record)
            self.assertEqual(direct_protected_admission_report_errors(forged), [])
            self.assertTrue(
                any(
                    "is not legitimate: result object" in error
                    for error in direct_protected_admission_corpus_errors(
                        record, forged, root=root
                    )
                ),
                "a full-shaped but nonexistent Commit must fail at the staged corpus "
                "boundary",
            )

    # The pre-admission memo (`docs/audits/tests-review-report-v2.md#CR-01`): every
    # reading below compares exact values against an uncached derivation.

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_staged_subject_switch_returns_the_second_subjects_answer(self) -> None:
        blocked = canonical_pre_admission_report()
        subjects = (
            "docs/impl-guides/first-verify-report-20990101-0000.md",
            "docs/impl-guides/second-verify-report-20990101-0000.md",
        )

        def narrowed(boundary: str, **kwargs: object) -> object:
            bound = staged_subject_paths() or frozenset()
            return [], [(path, blocked) for path in sorted(bound)]

        answers = []
        with patch.dict(globals(), {"tracked_report_corpus": narrowed}):
            for subject in subjects:
                bound = {STAGED_SUBJECT_ENVIRONMENT: json.dumps([subject])}
                with patch.dict(os.environ, bound):
                    answers.append(
                        (
                            pre_admission_coordinate_report_corpus(),
                            _derive_pre_admission_coordinate_report_corpus(),
                        )
                    )
        for subject, (cached, uncached) in zip(subjects, answers, strict=True):
            with self.subTest(subject=subject):
                self.assertEqual(cached, ([], [(subject, blocked)]))
                self.assertEqual(cached, uncached)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_legacy_memo_follows_root_head_and_index(self) -> None:
        blocked = canonical_pre_admission_report()

        def state_reading(boundary: str, *, root: Path, **kwargs: object) -> object:
            head = _test_git(root, "rev-parse", "HEAD")
            staged = _test_git(root, "ls-files").split()
            return [], [(f"{root.name}@{head}:{','.join(staged)}", blocked)]

        def check(change: str, root: Path, previous: object) -> object:
            cached = pre_admission_coordinate_report_corpus(root=root)
            with self.subTest(change=change):
                self.assertEqual(
                    cached, _derive_pre_admission_coordinate_report_corpus(root=root)
                )
                self.assertNotEqual(cached, previous)
            return cached

        with (
            tempfile.TemporaryDirectory() as first,
            tempfile.TemporaryDirectory() as second,
            patch.dict(globals(), {"tracked_report_corpus": state_reading}),
        ):
            one, other = Path(first), Path(second)
            _init_test_git_repository(one)
            _init_test_git_repository(other)
            answer = pre_admission_coordinate_report_corpus(root=one)
            answer = check("root", other, answer)
            answer = check("root back", one, answer)
            _test_git(one, "commit", "-q", "--allow-empty", "-m", "move")
            answer = check("HEAD", one, answer)
            (one / "extra.txt").write_text("extra\n", encoding="utf-8")
            _test_git(one, "add", "extra.txt")
            check("index", one, answer)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_legacy_memo_derives_once_and_hands_each_caller_its_own_value(
        self,
    ) -> None:
        blocked = canonical_pre_admission_report()
        legacy = ("docs/impl-guides/legacy-verify-report-20260101-0000.md", blocked)
        injected = ("docs/impl-guides/injected-verify-report-20260101-0000.md", blocked)
        derived: list[str] = []

        def counting(boundary: str, **kwargs: object) -> object:
            derived.append(boundary)
            return [], [legacy]

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            with patch.dict(globals(), {"tracked_report_corpus": counting}):
                first = pre_admission_coordinate_report_corpus(root=root)
                assert first is not None
                first[0].append(("appended", "by a caller"))
                first[1].clear()
                self.assertEqual(
                    pre_admission_coordinate_report_corpus(root=root), ([], [legacy])
                )
            self.assertEqual(derived, [PRE_ADMISSION_COORDINATE_RULE_COMMIT])

            # The same root, HEAD and index under another injected corpus never reads
            # the first one's answer.
            def other(boundary: str, **kwargs: object) -> object:
                return [], [injected]

            with patch.dict(globals(), {"tracked_report_corpus": other}):
                self.assertEqual(
                    pre_admission_coordinate_report_corpus(root=root), ([], [injected])
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_skip_raised_inside_the_derivation_is_never_memoised(self) -> None:
        derived: list[str] = []

        def skipping_once(boundary: str, **kwargs: object) -> object:
            derived.append(boundary)
            if len(derived) == 1:
                raise unittest.SkipTest("the staged subject names no report")
            return [], []

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            with patch.dict(globals(), {"tracked_report_corpus": skipping_once}):
                with self.assertRaises(unittest.SkipTest):
                    pre_admission_coordinate_report_corpus(root=root)
                for _ in range(2):
                    self.assertEqual(
                        pre_admission_coordinate_report_corpus(root=root), ([], [])
                    )
        self.assertEqual(derived, [PRE_ADMISSION_COORDINATE_RULE_COMMIT] * 2)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_admission_memo_follows_the_index_and_the_head(self) -> None:
        blocked = canonical_pre_admission_report()
        record = "docs/impl-guides/legacy-verify-report-20260101-0000.md"

        def legacy_by_state(boundary: str, *, root: Path, **kwargs: object) -> object:
            flagged = (
                "legacy.flag" in _test_git(root, "ls-files").split()
                or int(_test_git(root, "rev-list", "--count", "HEAD")) > 1
            )
            return [], [(record, blocked)] if flagged else []

        def stage_flag(root: Path) -> None:
            (root / "legacy.flag").write_text("flag\n", encoding="utf-8")
            _test_git(root, "add", "legacy.flag")

        def move_head(root: Path) -> None:
            _test_git(root, "commit", "-q", "--allow-empty", "-m", "move")

        for change, mutate in (("index", stage_flag), ("HEAD", move_head)):
            with (
                self.subTest(change=change),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                _init_test_git_repository(root)
                with patch.dict(globals(), {"tracked_report_corpus": legacy_by_state}):
                    before = direct_protected_admission_corpus_errors(
                        record, blocked, root=root
                    )
                    mutate(root)
                    after = direct_protected_admission_corpus_errors(
                        record, blocked, root=root
                    )
                    uncached = _derive_direct_protected_admission_corpus_errors(
                        record, blocked, root=root
                    )
                self.assertNotEqual(after, before)
                self.assertEqual(after, uncached)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_admission_memo_validates_once_and_isolates_its_callers(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            record = "docs/impl-guides/staged-verify-report-20990101-0000.md"
            path = root / record
            path.parent.mkdir(parents=True)
            text = self.report(head=head)
            path.write_text(text, encoding="utf-8")
            _test_git(root, "add", record)
            validated: list[object] = []
            real = protected_runtime_record.validate_record

            def counting(*args: object, **kwargs: object) -> list[str]:
                validated.append(kwargs.get("admitted_head"))
                return real(*args, **kwargs)

            with patch.object(protected_runtime_record, "validate_record", counting):
                first = direct_protected_admission_corpus_errors(
                    record, text, root=root
                )
                first.append("appended by a caller")
                self.assertEqual(
                    bound_dispatch_report_errors(record, text, root=root),
                    ["new direct report requires the native dispatch payload binding"],
                )
                self.assertEqual(
                    direct_protected_admission_corpus_errors(record, text, root=root),
                    [],
                )
                self.assertEqual(validated, [head])
                _test_git(root, "commit", "-q", "-m", "report")
                direct_protected_admission_corpus_errors(record, text, root=root)
                self.assertEqual(validated, [head, head])
                edited = text + "\n"
                path.write_text(edited, encoding="utf-8")
                _test_git(root, "add", record)
                memoised = direct_protected_admission_corpus_errors(
                    record, edited, root=root
                )
            self.assertEqual(
                memoised,
                _derive_direct_protected_admission_corpus_errors(
                    record, edited, root=root
                ),
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_admission_memo_is_bypassed_when_head_does_not_resolve(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _test_git(root, "init", "-q")
            self.assertIsNone(_report_state(root))
            record = "docs/impl-guides/unborn-verify-report-20990101-0000.md"
            text = self.report()
            validated: list[object] = []
            real = protected_runtime_record.validate_record

            def counting(*args: object, **kwargs: object) -> list[str]:
                validated.append(kwargs.get("admitted_head"))
                return real(*args, **kwargs)

            with patch.object(protected_runtime_record, "validate_record", counting):
                answers = [
                    direct_protected_admission_corpus_errors(record, text, root=root)
                    for _ in range(2)
                ]
            self.assertEqual(validated, [self.HEAD, self.HEAD])
            self.assertEqual(
                answers,
                [
                    _derive_direct_protected_admission_corpus_errors(
                        record, text, root=root
                    )
                ]
                * 2,
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_legacy_pre_rule_reports_are_not_reclassified(self) -> None:
        legacy = "# Implementation Verification Report — historical fixture\n"
        self.assertTrue(direct_protected_admission_report_errors(legacy))
        original_corpus = globals()["tracked_report_corpus"]
        calls: list[tuple[str, object | None]] = []

        def pre_rule_only(
            boundary: str, **kwargs: object
        ) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
            calls.append((boundary, kwargs.get("role")))
            return [], [
                ("docs/impl-guides/legacy-verify-report-20260822-0000.md", legacy)
            ]

        try:
            globals()["tracked_report_corpus"] = pre_rule_only
            result = unittest.TestResult()
            DirectProtectedAdmissionInVerificationReportsTests(
                "test_every_post_rule_verification_report_has_one_valid_direct_record"
            ).run(result)
            self.assertTrue(
                result.wasSuccessful(),
                "a pre-rule legacy report must not be treated as a new direct-record "
                "subject",
            )
            self.assertEqual(
                calls,
                [
                    (
                        DIRECT_PROTECTED_ADMISSION_REPORT_RULE_COMMIT,
                        None,
                    )
                ],
            )
        finally:
            globals()["tracked_report_corpus"] = original_corpus

    STAGED_INVALID_RECORD = "docs/impl-guides/staged-verify-report-20990101-0000.md"

    def staged_invalid_report(self) -> str:
        """A post-cutoff verification report carrying no direct-admission record."""
        return (
            self.report()
            .replace(
                "## Protected independent admission",
                "## Card verification\n\n| Card | Outcome | Evidence |\n| --- | --- | --- |\n"
                "| IMPL-01 | blocked | fixture |\n\n"
                "## Protected independent admission",
                1,
            )
            .replace(
                DIRECT_PROTECTED_ADMISSION_REPORT_HEADING,
                "## Missing direct admission",
                1,
            )
        )

    def staged_corpus_gate_is_green(self, invalid: str) -> bool:
        """Run the corpus assertion against one synthetic post-rule subject."""
        original_corpus = globals()["tracked_report_corpus"]
        try:
            globals()["tracked_report_corpus"] = lambda boundary, **kwargs: (
                [(self.STAGED_INVALID_RECORD, invalid)],
                [],
            )
            result = unittest.TestResult()
            DirectProtectedAdmissionInVerificationReportsTests(
                "test_every_post_rule_verification_report_has_one_valid_direct_record"
            ).run(result)
            return result.wasSuccessful()
        finally:
            globals()["tracked_report_corpus"] = original_corpus

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_staged_corpus_assertion_rejects_a_missing_direct_record(self) -> None:
        # Dated 2099, so no age comparison could ever excuse it: the discharge above
        # is an enumeration of exact paths and this report is not on it.
        self.assertNotIn(self.STAGED_INVALID_RECORD, DIRECT_ADMISSION_EXCEPTIONS)
        self.assertFalse(
            self.staged_corpus_gate_is_green(self.staged_invalid_report()),
            "a staged post-rule verification report without the direct record "
            "left the corpus assertion green",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_widening_the_discharge_to_that_report_is_what_would_pass_it(self) -> None:
        # The mutation that proves the test above measures the *enumeration* rather
        # than a predicate that merely happens to be red: name the staged report in
        # the map, with the exact field it carries, and the corpus assertion turns
        # green. If it did not, the discharge route would be doing nothing here.
        invalid = self.staged_invalid_report()
        (admission,) = _reader_visible_field_values(
            invalid, PROTECTED_ADMISSION_ENVELOPE_FIELD
        )
        original = dict(DIRECT_ADMISSION_EXCEPTIONS)
        DIRECT_ADMISSION_EXCEPTIONS[self.STAGED_INVALID_RECORD] = {
            "admission": admission,
            "reason": "mutation probe, never a committed entry",
            "finding": "docs/audits/probe.md#OP-01",
        }
        try:
            self.assertTrue(
                self.staged_corpus_gate_is_green(invalid),
                "an exact entry naming the staged report and its exact admission "
                "field did not discharge it; the discharge route is not the thing "
                "carrying the committed subject",
            )
        finally:
            DIRECT_ADMISSION_EXCEPTIONS.clear()
            DIRECT_ADMISSION_EXCEPTIONS.update(original)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_changed_admission_field_retires_the_discharge(self) -> None:
        # The equality is the whole point of recording the field: an entry naming a
        # report is not an exemption for whatever that report says next.
        invalid = self.staged_invalid_report()
        (admission,) = _reader_visible_field_values(
            invalid, PROTECTED_ADMISSION_ENVELOPE_FIELD
        )
        original = dict(DIRECT_ADMISSION_EXCEPTIONS)
        DIRECT_ADMISSION_EXCEPTIONS[self.STAGED_INVALID_RECORD] = {
            "admission": f"{admission} — one byte more",
            "reason": "mutation probe, never a committed entry",
            "finding": "docs/audits/probe.md#OP-01",
        }
        try:
            self.assertFalse(
                self.staged_corpus_gate_is_green(invalid),
                "an entry whose recorded field is not the report's own field still "
                "discharged it; the equality is not being read",
            )
        finally:
            DIRECT_ADMISSION_EXCEPTIONS.clear()
            DIRECT_ADMISSION_EXCEPTIONS.update(original)


class PreAdmissionBlockedVerificationReportsTests(unittest.TestCase):
    """A blocked-before-semantics report cannot mimic a direct admission verdict."""

    HEAD = "a" * 40
    CARDS = (
        "`docs/impl-guides/fixture.md#IMPL-01`",
        "`docs/impl-guides/fixture.md#IMPL-02`",
    )

    def report(
        self,
        *,
        head: str | None = None,
        marker: str = PRE_ADMISSION_BLOCKED_MARKER_FIELD,
        missing_coordinate: str | None = "`accepted_model`",
        receipt_call: str
        | None = "`python3 tools/protected_runtime_record.py --preflight`",
        outcomes: tuple[str, ...] = ("not checked", "not checked"),
        handoff_state: str = "`blocked`",
        probe_rows: str = "",
        sample_rows: tuple[tuple[str, ...], ...] | None = None,
        extra: str = "",
    ) -> str:
        """One compact report whose pre-admission shape can be independently mutated."""
        admitted_head = self.HEAD if head is None else head
        cards = self.CARDS[: len(outcomes)]
        if sample_rows is None:
            sample_rows = tuple(
                (card, *PRE_ADMISSION_BLOCKED_SAMPLE_CELLS) for card in cards
            )
        card_rows = "\n".join(
            f"| {card} | {outcome} | Admission facts unavailable. |"
            for card, outcome in zip(cards, outcomes, strict=True)
        )
        sample_text = "\n".join("| " + " | ".join(row) + " |" for row in sample_rows)
        return "\n".join(
            (
                PRE_ADMISSION_BLOCKED_TITLE,
                "",
                "## Verification moment",
                f"- **Commit:** `{admitted_head}` — fixture",
                *(
                    (f"- **Missing admission coordinate:** {missing_coordinate}",)
                    if missing_coordinate is not None
                    else ()
                ),
                *(
                    (f"- **Receipt-producing launch call:** {receipt_call}",)
                    if receipt_call is not None
                    else ()
                ),
                f"- **Protected admission:** {marker}",
                "",
                "## Card verification",
                "",
                "| Card | Outcome | Evidence |",
                "|------|---------|----------|",
                card_rows,
                "",
                "## Probe results",
                "",
                "| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |",
                "|-------|------|--------|----------------------|---------|---------|---------------------------|",
                probe_rows,
                "",
                "## Falsifiability samples",
                "",
                "| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |",
                "|------|-----|---------|----------------------|---------------------------|----------|",
                sample_text,
                "",
                extra,
                "## Handoff",
                "- Source: `docs/impl-guides/fixture.md`, "
                "`docs/impl-guides/fixture-impl-report.md`, `none`",
                f"- Scope: {', '.join(cards)}",
                f"- State: {handoff_state}",
                f"- Evidence: {PRE_ADMISSION_BLOCKED_MARKER_FIELD}",
                f"- Next: {PRE_ADMISSION_BLOCKED_HANDOFF_NEXT}",
                "",
            )
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_canonical_pre_admission_block_passes_and_normal_reports_stay_direct(
        self,
    ) -> None:
        text = self.report()
        self.assertEqual(pre_admission_blocked_report_errors(text), [])
        self.assertEqual(verification_admission_report_errors(text), [])
        self.assertTrue(
            verification_admission_report_errors(
                text.replace(PRE_ADMISSION_BLOCKED_MARKER, "admission unavailable", 1)
            ),
            "without the exact marker, every report must return to the direct-record path",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_only_the_verification_moment_field_line_selects_the_blocked_branch(
        self,
    ) -> None:
        # IMPL-02 (`…-2118.md#IMPL-02`, source `…-2049.md#IV-04`): the four shapes that
        # separate a declaration from a mention. The canonical field line selects; the
        # same line inside a fence or a quoted region declares nothing, because
        # `_section_field_values` reads the reader-visible representation; and the same
        # field placed outside `## Verification moment` is not the canonical form the
        # runtime reference defines, so it does not select either.
        canonical = self.report()
        line = PRE_ADMISSION_BLOCKED_MARKER_LINE
        self.assertTrue(selects_pre_admission_blocked_form(canonical))
        self.assertEqual(verification_admission_report_errors(canonical), [])

        fenced = canonical.replace(line, f"```markdown\n{line}\n```", 1)
        quoted = canonical.replace(line, f"> {line}", 1)
        elsewhere = canonical.replace(f"{line}\n", "", 1).replace(
            "## Handoff", f"## Handoff\n{line}", 1
        )
        for name, mutated in (
            ("fenced", fenced),
            ("quoted", quoted),
            ("outside the Verification moment", elsewhere),
        ):
            with self.subTest(shape=name):
                self.assertIn(PRE_ADMISSION_BLOCKED_MARKER, mutated)
                self.assertFalse(selects_pre_admission_blocked_form(mutated))
                # Narrowing where the marker counts must not turn a rejection into a
                # pass: each of these is still an error, now in the direct branch's
                # vocabulary rather than the blocked branch's.
                self.assertTrue(verification_admission_report_errors(mutated))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_duplicated_or_miscased_marker_field_still_selects_and_still_fails(
        self,
    ) -> None:
        # The membership test, rather than an equality over the whole field list, is
        # what keeps these two on the blocked branch: both are attempts at the
        # canonical form, and both must be rejected as malformed blocked reports —
        # not escape into the direct branch and be rejected for something else.
        line = PRE_ADMISSION_BLOCKED_MARKER_LINE
        duplicated = self.report().replace(line, f"{line}\n{line}", 1)
        miscased = self.report().replace(
            "- **Protected admission:**", "- **protected admission:**", 1
        )
        for name, mutated in (
            ("duplicated field", duplicated),
            ("miscased label", miscased),
        ):
            with self.subTest(shape=name):
                self.assertTrue(selects_pre_admission_blocked_form(mutated))
                self.assertTrue(
                    any(
                        "one exact Protected admission marker" in error
                        for error in verification_admission_report_errors(mutated)
                    )
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_missing_coordinate_and_launch_call_are_required_and_bound_to_the_direct_contract(
        self,
    ) -> None:
        missing = pre_admission_blocked_report_errors(
            self.report(missing_coordinate=None)
        )
        self.assertTrue(
            any(
                "requires exactly one Missing admission coordinate field" in error
                for error in missing
            )
        )
        missing_call = pre_admission_blocked_report_errors(
            self.report(receipt_call=None)
        )
        self.assertTrue(
            any(
                "requires exactly one Receipt-producing launch call" in error
                for error in missing_call
            )
        )
        unknown = pre_admission_blocked_report_errors(
            self.report(missing_coordinate="`not_a_direct_key`")
        )
        self.assertTrue(
            any("names an unknown direct-admission key" in error for error in unknown)
        )
        duplicate = self.report().replace(
            "- **Missing admission coordinate:** `accepted_model`",
            "- **Missing admission coordinate:** `accepted_model`\n"
            "- **Missing admission coordinate:** `accepted_effort`",
            1,
        )
        self.assertTrue(
            any(
                "requires exactly one Missing admission coordinate field" in error
                for error in pre_admission_blocked_report_errors(duplicate)
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_coordinate_boundary_is_derived_and_legacy_report_remains_valid(
        self,
    ) -> None:
        corpus = pre_admission_coordinate_report_corpus()
        if corpus is None:
            self.skipTest("the Git report corpus is unavailable")
        post, pre = corpus
        legacy_record = (
            "docs/impl-guides/"
            "code-review-report-v15-impl-guide-20260825-2251-"
            "verify-report-20260826-0814.md"
        )
        legacy = next((text for record, text in pre if record == legacy_record), None)
        self.assertIsNotNone(
            legacy,
            "the committed blocked report must remain on the pre-boundary side",
        )
        self.assertNotIn(legacy_record, {record for record, _text in post})
        assert legacy is not None
        self.assertEqual(
            pre_admission_coordinate_report_errors(legacy_record, legacy), []
        )

        original_corpus = globals()["tracked_report_corpus"]
        synthetic_record = "docs/impl-guides/post-verify-report-20990101-0000.md"
        synthetic = self.report(missing_coordinate=None)

        def staged_corpus(boundary: str, **kwargs: object) -> object:
            if boundary == PRE_ADMISSION_COORDINATE_RULE_COMMIT:
                return ([(synthetic_record, synthetic)], [(legacy_record, legacy)])
            return original_corpus(boundary, **kwargs)

        try:
            globals()["tracked_report_corpus"] = staged_corpus
            synthetic_post, synthetic_pre = pre_admission_coordinate_report_corpus()
            self.assertEqual(synthetic_post, [(synthetic_record, synthetic)])
            self.assertEqual(synthetic_pre, [(legacy_record, legacy)])
            self.assertTrue(
                any(
                    "requires exactly one Missing admission coordinate field" in error
                    for error in pre_admission_coordinate_report_errors(
                        synthetic_record, synthetic
                    )
                )
            )
        finally:
            globals()["tracked_report_corpus"] = original_corpus

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_marker_is_mutually_exclusive_with_direct_json_and_section(self) -> None:
        text = self.report(
            extra=(
                "## Protected independent admission\n\n```json\n"
                '{"schema":"direct-protected-admission-v1"}\n```\n'
            )
        )
        defects = pre_admission_blocked_report_errors(text)
        self.assertIn(
            "pre-admission blocked report contains direct-admission section", defects
        )
        self.assertIn(
            "pre-admission blocked report contains direct-admission JSON", defects
        )
        untyped_fence = self.report(
            extra=('```text\n{"schema":"direct-protected-admission-v1"}\n```\n')
        )
        self.assertIn(
            "pre-admission blocked report contains direct-admission JSON",
            pre_admission_blocked_report_errors(untyped_fence),
        )
        inline_escaped_json = self.report(
            extra='{"schema":"direct-protected-admission-\\u0076\\u0031"}\n'
        )
        self.assertIn(
            "pre-admission blocked report contains direct-admission JSON",
            pre_admission_blocked_report_errors(inline_escaped_json),
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_blocked_form_rejects_every_semantic_or_partial_substitute(self) -> None:
        altered_samples = [
            (card, *PRE_ADMISSION_BLOCKED_SAMPLE_CELLS) for card in self.CARDS
        ]
        altered_samples[1] = (
            self.CARDS[1],
            "0",
            "0 — documentation-only card, nothing to mutate",
            "—",
            "—",
            "—",
        )
        cases = (
            (
                "second admission field",
                self.report().replace(
                    f"- **Protected admission:** {PRE_ADMISSION_BLOCKED_MARKER_FIELD}",
                    f"- **Protected admission:** {PRE_ADMISSION_BLOCKED_MARKER_FIELD}\n"
                    f"- **Protected admission:** {PRE_ADMISSION_BLOCKED_MARKER_FIELD}",
                    1,
                ),
                "one exact Protected admission marker",
            ),
            (
                "nonexact admission marker label",
                self.report().replace(
                    "- **Protected admission:**", "- **protected admission:**", 1
                ),
                "one exact Protected admission marker",
            ),
            (
                "semantic title",
                self.report().replace(
                    PRE_ADMISSION_BLOCKED_TITLE,
                    "# Implementation Verification Report — all cards verified",
                    1,
                ),
                "report preamble is not canonical",
            ),
            (
                "malformed Commit saved by Handoff",
                self.report().replace(
                    f"- **Commit:** `{self.HEAD}` — fixture",
                    "- **Commit:** `not-a-commit`",
                    1,
                ),
                "has no exact full Commit",
            ),
            (
                "semantic Verification moment field",
                self.report().replace(
                    f"- **Protected admission:** {PRE_ADMISSION_BLOCKED_MARKER_FIELD}",
                    f"- **Protected admission:** {PRE_ADMISSION_BLOCKED_MARKER_FIELD}\n"
                    "- **Semantic result:** all card DoD independently verified",
                    1,
                ),
                "Verification moment contains a noncanonical field",
            ),
            (
                "nonblocked card",
                self.report(outcomes=("not checked", "verified")),
                "outcomes are not all `not checked`",
            ),
            (
                "ordinary blocked card",
                self.report(outcomes=("blocked", "not checked")),
                "outcomes are not all `not checked`",
            ),
            (
                "semantic card evidence",
                self.report().replace(
                    PRE_ADMISSION_BLOCKED_CARD_EVIDENCE,
                    "independently verified",
                    1,
                ),
                "Card verification Evidence is not canonical",
            ),
            (
                "nonblocked handoff",
                self.report(handoff_state="`partial`"),
                "Handoff State is not exactly blocked",
            ),
            (
                "semantic Handoff Evidence",
                self.report().replace(
                    f"- Evidence: {PRE_ADMISSION_BLOCKED_MARKER_FIELD}",
                    "- Evidence: independently verified all cards; implementation complete",
                    1,
                ),
                "Handoff Evidence is not canonical",
            ),
            (
                "semantic Handoff Source",
                self.report().replace(
                    "- Source: `docs/impl-guides/fixture.md`, "
                    "`docs/impl-guides/fixture-impl-report.md`, `none`",
                    "- Source: fixture; implementation fully verified",
                    1,
                ),
                "Handoff Source is not canonical",
            ),
            (
                "semantic Handoff Scope",
                self.report().replace(
                    f"- Scope: {', '.join(self.CARDS)}",
                    f"- Scope: all cards verified; {', '.join(self.CARDS)}",
                    1,
                ),
                "Handoff Scope is not canonical",
            ),
            (
                "probe row",
                self.report(
                    probe_rows=(
                        "| `PROBE-01` | `docs/impl-guides/fixture.md#IMPL-01` | `x.py` | "
                        "`payload` | `cmd` | match | `test_x` |"
                    )
                ),
                "has Probe results rows",
            ),
            (
                "noncanonical samples",
                self.report(sample_rows=tuple(altered_samples)),
                "Falsifiability samples are not canonical",
            ),
            *(
                (
                    f"semantic heading {heading}",
                    self.report(extra=f"{heading}\n\nNo semantic claim.\n"),
                    "contains a disallowed heading",
                )
                for heading in (
                    "## Per-card verification",
                    "## Holistic audit",
                    "## Expected effects",
                )
            ),
            (
                "semantic recommendation",
                self.report(
                    extra=(
                        "## Recommendation\n\n"
                        "✅ **Implementation complete** — all work has been verified.\n"
                    )
                ),
                "contains a disallowed heading",
            ),
            (
                "semantic dashboard",
                self.report(
                    extra=(
                        "## Dashboard\n\n"
                        "| Metric | Value |\n|---|---|\n| Status | verified |\n"
                    )
                ),
                "contains a disallowed heading",
            ),
            (
                "semantic prose after a canonical table",
                self.report(extra="Implementation complete — all work is verified.\n"),
                "Falsifiability samples contains prose outside its table",
            ),
            (
                "emitted IV and finding",
                self.report(
                    extra=(
                        "## Findings (sorted by severity)\n\n"
                        "| ID | Problem |\n|----|---------|\n| IV-01 | invented |\n"
                    )
                ),
                "emits IV",
            ),
        )
        for name, text, expected in cases:
            with self.subTest(mutation=name):
                self.assertTrue(
                    any(
                        expected in error
                        for error in pre_admission_blocked_report_errors(text)
                    )
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_pre_admission_commit_must_be_real(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            record = "docs/audits/pre-admission-verification.md"
            path = root / record
            path.parent.mkdir(parents=True)
            text = self.report(head=head)
            path.write_text(text, encoding="utf-8")
            _test_git(root, "add", record)
            self.assertEqual(
                direct_protected_admission_corpus_errors(record, text, root=root), []
            )

            forged = text.replace(head, "a" * 40)
            path.write_text(forged, encoding="utf-8")
            _test_git(root, "add", record)
            self.assertEqual(verification_admission_report_errors(forged), [])
            self.assertTrue(
                any(
                    "is not legitimate: result object" in error
                    for error in direct_protected_admission_corpus_errors(
                        record, forged, root=root
                    )
                )
            )


CANONICAL_PRE_ADMISSION_FIXTURE = (
    ROOT / "tests" / "fixtures" / "pre-admission" / "canonical-block.md"
)


def canonical_pre_admission_report() -> str:
    """The shared canonical pre-admission report body."""
    return CANONICAL_PRE_ADMISSION_FIXTURE.read_text(encoding="utf-8")


class CanonicalPreAdmissionFixtureTests(unittest.TestCase):
    """The fixture both guards read is itself the canonical form."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_shared_fixture_validates_with_zero_errors(self) -> None:
        text = canonical_pre_admission_report()
        self.assertTrue(selects_pre_admission_blocked_form(text))
        self.assertEqual(pre_admission_blocked_report_errors(text), [])
        self.assertEqual(verification_admission_report_errors(text), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_ordinary_blocked_card_outcome_is_a_report_content_error(self) -> None:
        # The negative half of the same fixture, and the half `tests.test_finding_guard`
        # measures the IV-required downgrade on. The pre-admission form abstains; it
        # never borrows the ordinary `blocked` outcome.
        text = canonical_pre_admission_report().replace(
            "| not checked |", "| blocked |"
        )
        self.assertIn("| blocked |", text)
        self.assertIn(
            "pre-admission blocked Card verification outcomes are not all "
            "`not checked`",
            pre_admission_blocked_report_errors(text),
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_iv_row_or_a_non_blocked_handoff_state_is_rejected(self) -> None:
        # The canonical form forbids findings, and the abstention cannot be borrowed by
        # a report whose Handoff State is anything but `blocked`.
        with_finding = canonical_pre_admission_report().replace(
            "## Handoff",
            "## Findings\n\n| ID | Severity | Card | Problem |\n"
            "|----|----------|------|---------|\n"
            "| IV-01 | critical | `docs/impl-guides/guide.md#IMPL-01` | regressed |\n\n"
            "## Handoff",
            1,
        )
        errors = pre_admission_blocked_report_errors(with_finding)
        self.assertIn("pre-admission blocked report emits IV", errors)
        self.assertIn(
            "pre-admission blocked report contains a disallowed heading", errors
        )

        unblocked = canonical_pre_admission_report().replace(
            "- State: `blocked`", "- State: `verified`", 1
        )
        self.assertIn(
            "pre-admission blocked Handoff State is not exactly blocked",
            pre_admission_blocked_report_errors(unblocked),
        )


def implementation_authorship_subjects(*, root: Path = ROOT) -> list[tuple[str, str]]:
    """Read prospective implementation reports from stage-0, in either artifact root."""
    from tools import implementation_authorship as authorship

    inventory = indexed_report_inventory(
        prefix="docs/", role=None, subtree="docs", root=root
    )
    if inventory is None:
        raise AssertionError("cannot read implementation report index")
    boundary = authorship.rule_commit(ROOT)
    before = (
        paths_added_before(boundary, subtree="docs", root=root) if boundary else None
    )
    if before is None:
        paths = git_bytes(
            "ls-tree", "-r", "--name-only", "-z", "HEAD", "--", "docs", root=root
        )
        if paths is None:
            raise AssertionError("cannot derive implementation report history")
        before = {path.decode() for path in paths.split(b"\0") if path}
    records, texts = inventory
    selected = []
    for record in records:
        text = texts[record]
        if "## Card results" not in GUARD._visible_lines(text):
            continue
        if record in before and not authorship._sections(text, authorship.HEADING):
            continue
        # A report merged from a branch predating the rule remains immutable history.
        added = git_output(
            "log", "--diff-filter=A", "--format=%H", "--", record, root=root
        )
        if boundary and added and not authorship._sections(text, authorship.HEADING):
            result = subprocess.run(
                [
                    "git",
                    "merge-base",
                    "--is-ancestor",
                    boundary,
                    added.splitlines()[-1],
                ],
                cwd=root,
                capture_output=True,
                check=False,
            )
            if result.returncode == 1:
                continue
        selected.append((record, text))
    return selected


class ImplementationAuthorshipBindingTests(unittest.TestCase):
    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_new_implementation_reports_require_a_final_signer(self) -> None:
        from tools import implementation_authorship as authorship

        target = Path(os.environ.get("LIFECYCLE_GATE_TARGET_ROOT", str(ROOT))).resolve()
        subjects = implementation_authorship_subjects(root=target)
        staged = staged_subject_paths()
        if staged is not None:
            subjects = [(path, text) for path, text in subjects if path in staged]
            if not subjects:
                self.skipTest(
                    "staged paths contain no prospective implementation report"
                )
        for record, text in subjects:
            with self.subTest(report=record):
                self.assertEqual(
                    authorship.errors(
                        text,
                        recheck_native=staged is not None,
                        root=target,
                        artifact_path=record,
                    ),
                    [],
                )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_a_binary_document_under_docs_does_not_break_the_authorship_sweep(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            BoundDispatchReportTests.report_fixture(root)
            document = root / "docs" / "invoice.pdf"
            document.parent.mkdir(parents=True)
            document.write_bytes(b"%PDF\xff\xfebinary invoice")
            _test_git(root, "add", "docs/invoice.pdf")
            _test_git(root, "commit", "-qm", "binary document")

            self.assertEqual(implementation_authorship_subjects(root=root), [])


class BoundTargetCorpusTests(unittest.TestCase):
    """v70 CR-01: the report corpus is the dispatcher-bound target's.

    A verifier stages its report in a stage clone and runs the readers from another
    toolkit checkout. Read from `ROOT`, the staged report was absent from the corpus,
    so every sweep narrowed to nothing and skipped green.
    """

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_report_staged_in_the_bound_target_is_the_swept_subject(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory).resolve()
            head = _init_test_git_repository(target)
            record = "docs/impl-guides/fixture-impl-report-20990101-0000.md"
            path = target / record
            path.parent.mkdir(parents=True)
            path.write_text("# Fixture\n", encoding="utf-8")
            _test_git(target, "add", record)
            environment = {
                "LIFECYCLE_GATE_TARGET_ROOT": str(target),
                STAGED_SUBJECT_ENVIRONMENT: json.dumps([record]),
            }
            with patch.dict(os.environ, environment):
                corpus = tracked_report_corpus(head, role=IMPLEMENTATION_REPORT_ROLE)
        self.assertEqual(corpus, ([(record, "# Fixture\n")], []))


class BoundDispatchReportTests(unittest.TestCase):
    @staticmethod
    def report_fixture(root: Path) -> tuple[str, str, dict[str, Any]]:
        from tools import context_packet

        _init_test_git_repository(root)
        source = root / "source.md"
        source.write_text("# Exact source\n", encoding="utf-8")
        _test_git(root, "add", "source.md")
        _test_git(root, "commit", "-qm", "source")
        head = _test_git(root, "rev-parse", "HEAD").strip()
        _, binding = context_packet.protected_payload(
            {
                "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                "root": str(root),
                "toolkit_root": str(ROOT),
                "expected_base": head,
                "source_paths": ["source.md"],
                "envelope": {"fixture": "synthetic report-reader control"},
                "instruction": "Synthetic control; no native dispatch or admission.",
            }
        )
        fixture = DirectProtectedAdmissionInVerificationReportsTests()
        record = fixture.record(head)
        record["schema"] = "direct-protected-admission-v2"
        record["dispatch_payload_binding"] = binding
        text = fixture.report(head=head, record=record).replace(
            "## Handoff",
            "## Card verification\n\n| Card | Outcome | Evidence |\n"
            "| --- | --- | --- |\n| IMPL-1 | verified | fixture |\n\n## Handoff",
        )
        return head, text, binding

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_new_verification_reports_bind_the_actual_dispatch(self) -> None:
        target = Path(os.environ.get("LIFECYCLE_GATE_TARGET_ROOT", str(ROOT))).resolve()
        post, _ = bound_dispatch_report_corpus(root=target)
        staged = staged_subject_paths()
        if staged is not None:
            post = [(record, text) for record, text in post if record in staged]
            if not post:
                self.skipTest("staged paths contain no prospective direct report")
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    bound_dispatch_report_errors(record, text, root=target), []
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_canonical_source_tuple_binds_under_docs_plumbrule(self) -> None:
        # asystent-2 on 16.8.1: the binding names `docs/impl-guides/…` while the
        # repository commits it under `docs/plumbrule/`, so the bound report read
        # "unavailable at expected base".
        from tools import context_packet

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _init_test_git_repository(root)
            physical = root / "docs/plumbrule/impl-guides/guide.md"
            physical.parent.mkdir(parents=True)
            physical.write_text("# Exact guide\n", encoding="utf-8")
            _test_git(root, "add", "docs")
            _test_git(root, "commit", "-qm", "guide")
            head = _test_git(root, "rev-parse", "HEAD").strip()
            _, binding = context_packet.protected_payload(
                {
                    "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                    "root": str(root),
                    "toolkit_root": str(ROOT),
                    "expected_base": head,
                    "source_paths": ["docs/impl-guides/guide.md"],
                    "envelope": {"fixture": "synthetic report-reader control"},
                    "instruction": "Synthetic control; no native dispatch or admission.",
                }
            )
            fixture = DirectProtectedAdmissionInVerificationReportsTests()
            record = fixture.record(head)
            record["schema"] = "direct-protected-admission-v2"
            record["dispatch_payload_binding"] = binding
            text = fixture.report(head=head, record=record).replace(
                "## Handoff",
                "## Card verification\n\n| Card | Outcome | Evidence |\n"
                "| --- | --- | --- |\n| IMPL-1 | verified | fixture |\n\n## Handoff",
            )
            self.assertEqual(
                bound_dispatch_report_errors(
                    "docs/plumbrule/impl-guides/verification.md", text, root=root
                ),
                [],
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_stage_bytes_and_committed_sources_bind_both_artifact_roots(self) -> None:
        for directory in ("docs/audits", "docs/impl-guides"):
            with (
                self.subTest(directory=directory),
                tempfile.TemporaryDirectory() as temporary,
            ):
                root = Path(temporary)
                head, text, binding = self.report_fixture(root)
                record = f"{directory}/verification.md"
                path = root / record
                path.parent.mkdir(parents=True)
                path.write_text(text, encoding="utf-8")
                _test_git(root, "add", record)
                post, pre = bound_dispatch_report_corpus(root=root, boundary=head)
                self.assertEqual((post, pre), ([(record, text)], []))
                self.assertEqual(
                    bound_dispatch_report_errors(record, text, root=root), []
                )
                digest = binding["source_tuple"][0]["sha256"]
                stale = text.replace(digest, "0" * 64)
                path.write_text(stale, encoding="utf-8")
                _test_git(root, "add", record)
                path.write_text(text, encoding="utf-8")
                post, _ = bound_dispatch_report_corpus(root=root, boundary=head)
                self.assertEqual(post, [(record, stale)])
                self.assertTrue(
                    any(
                        "digest is stale" in error
                        for error in bound_dispatch_report_errors(
                            record, post[0][1], root=root
                        )
                    )
                )
                _test_git(root, "add", record)
                _test_git(root, "commit", "-qm", "report")
                post, _ = bound_dispatch_report_corpus(root=root, boundary=head)
                self.assertEqual(post, [(record, text)])
                self.assertEqual(
                    bound_dispatch_report_errors(record, text, root=root), []
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_binary_document_under_docs_does_not_break_the_corpus_sweep(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            boundary, _, _ = self.report_fixture(root)
            document = root / "docs" / "invoice.pdf"
            document.parent.mkdir(parents=True)
            document.write_bytes(b"%PDF\xff\xfebinary invoice")
            _test_git(root, "add", "docs/invoice.pdf")
            _test_git(root, "commit", "-qm", "binary document")

            self.assertEqual(
                bound_dispatch_report_corpus(root=root, boundary=boundary),
                ([], []),
            )

            markdown = root / "docs" / "audits" / "binary.md"
            markdown.parent.mkdir(parents=True)
            markdown.write_bytes(b"\xff\xfe")
            _test_git(root, "add", "docs/audits/binary.md")
            with self.assertRaisesRegex(AssertionError, "staged report is not UTF-8"):
                indexed_report_inventory(
                    prefix="docs/", role=None, subtree="docs", root=root
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_legacy_reports_stay_readable_but_new_reports_cannot_drop_binding(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            head, text, _ = self.report_fixture(root)
            fixture = DirectProtectedAdmissionInVerificationReportsTests()
            legacy = fixture.report(head=head).replace(
                "## Handoff", "## Card verification\n\n## Handoff"
            )
            record = "docs/impl-guides/legacy-verification.md"
            path = root / record
            path.parent.mkdir(parents=True)
            path.write_text(legacy, encoding="utf-8")
            _test_git(root, "add", record)
            self.assertEqual(
                direct_protected_admission_corpus_errors(record, legacy, root=root), []
            )
            self.assertEqual(
                bound_dispatch_report_errors(record, legacy, root=root),
                ["new direct report requires the native dispatch payload binding"],
            )
            _test_git(root, "commit", "-qm", "legacy")
            boundary = _test_git(root, "rev-parse", "HEAD").strip()
            self.assertEqual(
                bound_dispatch_report_corpus(root=root, boundary=boundary),
                ([], [(record, legacy)]),
            )
            self.assertTrue(_has_direct_protected_admission_json(text))
            blocked = canonical_pre_admission_report().replace(
                "## Handoff",
                '```text\n{"schema":"direct-protected-admission-v2"}\n```\n\n## Handoff',
            )
            self.assertEqual(
                pre_admission_blocked_report_errors(blocked),
                ["pre-admission blocked report contains direct-admission JSON"],
            )


def report_commit_error(record: str, commit: str, *, root: Path = ROOT) -> str | None:
    """Why a report result commit is not legitimate for that report's history."""
    object_type = git_output("cat-file", "-t", commit, root=root)
    if object_type is None or object_type.strip() != "commit":
        return f"result object {commit} is not an exact commit"
    head = git_output("rev-parse", "--verify", "HEAD^{commit}", root=root)
    additions = git_output(
        "log", "--diff-filter=A", "--format=%H", "--", record, root=root
    )
    if head is None or additions is None:
        return "report history cannot be derived"
    adding_commits = additions.split()
    if not adding_commits:
        if commit != head.strip():
            return "a staged report must name its clean HEAD as the result commit"
        return None
    addition = adding_commits[-1]
    if git_output("merge-base", "--is-ancestor", addition, "HEAD", root=root) is None:
        return f"report addition commit {addition} is not reachable from HEAD"
    if git_output("merge-base", "--is-ancestor", commit, addition, root=root) is None:
        return (
            f"result commit {commit} is not an ancestor of report addition {addition}"
        )
    return None


def git_regular_file_blob(commit: str, target: str, *, root: Path = ROOT) -> bytes:
    """Read one regular repository file at an exact report result commit."""
    if git_output("cat-file", "-t", commit, root=root) != "commit\n":
        raise ValueError(f"result object {commit} is not an exact commit")
    listed = git_bytes("ls-tree", "-z", commit, "--", f":(literal){target}", root=root)
    if listed is None:
        raise ValueError(f"result commit {commit} does not resolve")
    entries = [entry for entry in listed.split(b"\0") if entry]
    if len(entries) != 1 or b"\t" not in entries[0]:
        raise ValueError(f"{target!r} is not one file at result commit {commit}")
    metadata, raw_path = entries[0].split(b"\t", 1)
    fields = metadata.split()
    if (
        len(fields) != 3
        or fields[0] not in (b"100644", b"100755")
        or fields[1] != b"blob"
    ):
        raise ValueError(f"{target!r} is not a regular file at result commit {commit}")
    if raw_path.decode("utf-8") != target:
        raise ValueError(f"Git resolved a different target path for {target!r}")
    blob = git_bytes("cat-file", "blob", fields[2].decode("ascii"), root=root)
    if blob is None:
        raise ValueError(f"Git could not read {target!r} at result commit {commit}")
    return blob


def _code_cell_value(cell: str) -> str:
    match = re.fullmatch(r"`([^`\r\n]+)`", cell.strip())
    if match is None:
        raise ValueError("Target must be one backtick-quoted repository-relative path")
    return html.unescape(match.group(1))


def _prospective_report_cell_violations(
    text: str, *, record: str | None, root: Path
) -> list[str]:
    """Run the four shared card-cell readers without adding a second parser here.

    This shard is also an import entry point, so its sibling can still be partial while
    imports resolve. The functions are looked up only when a report is actually read,
    after both modules have finished loading.
    """
    sibling = sys.modules.get("tests.test_report_content_contract")
    if sibling is None:
        return ["report-cell reader module is unavailable"]
    applies = getattr(sibling, "report_cell_rules_apply", None)
    if applies is None or not applies(record, root=root):
        return []
    violations: list[str] = []
    for name in (
        "confirmation_claim_errors",
        "card_result_reading_errors",
        "card_result_cell_termination_errors",
        "card_result_cell_truncation_errors",
    ):
        reader = getattr(sibling, name, None)
        if reader is None:
            violations.append(f"report-cell reader {name} is unavailable")
            continue
        violations.extend(reader(text, record=record, root=root))
    return violations


def report_payload_violations(
    text: str,
    role: str,
    *,
    record: str | None = None,
    root: Path = ROOT,
    blob_reader: Callable[[str, str], bytes] | None = None,
) -> list[str]:
    """Every reason a produced report's probe rows are not independently replayable."""
    cell_violations = _prospective_report_cell_violations(
        text, record=record, root=root
    )
    skill, anchor = (
        (START_IMPL_SKILL, REPORT_TEMPLATE_ANCHOR)
        if role == "implementation"
        else (IMPL_VERIFY_SKILL, VERIFICATION_TEMPLATE_ANCHOR)
    )
    section = report_table_match(text, PROBE_RESULTS_HEADING)
    table = report_section_table(text, PROBE_RESULTS_HEADING)
    if table is None:
        if (
            section is not None
            and not section[3].table.rows
            and has_detached_table_fragment(section[0], section[3], section[2])
        ):
            return [
                "report claims probe evidence but its Probe results table has no row"
            ] + cell_violations
        return [
            "required Probe results table is missing or malformed"
        ] + cell_violations
    required = mandated_report_columns(skill, anchor, PROBE_RESULTS_HEADING)
    if table.columns != required:
        return [
            "Probe results columns must exactly equal the mandated tuple; "
            f"expected {required!r}, got {table.columns!r}"
        ] + cell_violations
    if not table.rows:
        if claims_probe_evidence(text) and not empty_probe_table_claim_discharged(
            record, text
        ):
            return [
                "report claims probe evidence but its Probe results table has no row"
            ] + cell_violations
        return cell_violations
    target_index = table.columns.index("Target")
    payload_index = table.columns.index("Payload (old → new)")
    try:
        commit = report_result_commit(text, role)
    except ValueError as error:
        return [str(error)] + cell_violations
    if record is not None and (
        commit_error := report_commit_error(record, commit, root=root)
    ):
        return [commit_error] + cell_violations
    read_blob: Callable[[str, str], bytes]
    if blob_reader is None:

        def git_blob(sha: str, path: str) -> bytes:
            return git_regular_file_blob(sha, path, root=root)

        read_blob = git_blob
    else:
        read_blob = blob_reader
    violations: list[str] = list(cell_violations)
    for row_number, row in enumerate(table.rows, start=1):
        try:
            target_cell = row[target_index]
            payload_cell = row[payload_index]
            if r"\|" in target_cell or r"\|" in payload_cell:
                raise ValueError(
                    r"Target/Payload must write a literal pipe as &#124;; \| is forbidden"
                )
            target = _code_cell_value(target_cell)
            evidence = decode_probe_payload(payload_cell)
            if evidence.target != target:
                raise ValueError(
                    f"Target {target!r} does not equal decoded target {evidence.target!r}"
                )
            target_bytes = read_blob(commit, target)
            violations.extend(
                f"row {row_number}: {error}"
                for error in replay_payload_errors(evidence, target_bytes)
            )
        except ValueError as error:
            violations.append(f"row {row_number}: {error}")
    return violations


def noncanonical_payload_row_count(text: str) -> int:
    """Syntactically noncanonical rows, used only to measure immutable baseline."""
    table = report_section_table(text, PROBE_RESULTS_HEADING)
    if table is None or "Payload (old → new)" not in table.columns:
        return 0
    payload_index = table.columns.index("Payload (old → new)")
    invalid = 0
    for row in table.rows:
        try:
            decode_probe_payload(row[payload_index])
        except ValueError:
            invalid += 1
    return invalid


@dataclass(frozen=True)
class ProducedSectionContract:
    role: str
    pattern: re.Pattern[str]
    boundary: str
    # OP-03 (`…-1336-round-10-boundary-package.md`): the corpus-sweep pre/post split
    # and `boundary` above are two different questions — `boundary` is the exact
    # commit that introduced this section into the skill template (structurally
    # verified below by `test_verification_boundary_is_the_commit_introducing_its_
    # template_section` and its implementation-side sibling) and must never move for
    # that reason. `corpus_boundary` is the prospective content-guard boundary the two
    # corpus tests below actually sweep from; it starts equal to `boundary` and only
    # diverges when a later round needs to move the content boundary forward without
    # relitigating which commit added the heading.
    corpus_boundary: str
    heading: str
    skill: Path
    anchor: str
    post_floor: int
    pre_floor: int
    pre_violation_floor: int


PRODUCED_SECTION_CONTRACTS = (
    ProducedSectionContract(
        role="implementation",
        pattern=IMPLEMENTATION_REPORT_ROLE,
        boundary="9956742a1028091c56e34ca9a4bcd6b95f1a9c15",
        corpus_boundary="9956742a1028091c56e34ca9a4bcd6b95f1a9c15",
        heading="## Card walk",
        skill=START_IMPL_SKILL,
        anchor=REPORT_TEMPLATE_ANCHOR,
        post_floor=3,
        pre_floor=78,
        pre_violation_floor=78,
    ),
    ProducedSectionContract(
        role="verification",
        pattern=VERIFICATION_REPORT_ROLE,
        boundary="4e8deb9ae496a84fd2ce1c55c8105e1f6790d614",
        # OP-03 (`…-1336-round-10-boundary-package.md`): moved forward from
        # `4e8deb9a` past the v6 verification report the staged-role gate's own
        # corpus-sweep migration (`4796eeb`) left red — committed the same night,
        # hours before that migration wired this reader into `CORPUS_SWEEP_SCOPE`.
        corpus_boundary="92ec746abbd7912ca9aa45e6875e98bf53686d78",
        heading="## Falsifiability samples",
        skill=IMPL_VERIFY_SKILL,
        anchor=VERIFICATION_TEMPLATE_ANCHOR,
        post_floor=11,
        pre_floor=128,
        pre_violation_floor=84,
    ),
)


TABLE_BARRIER_FIXTURES = (
    ("comment", "<!-- barrier -->\n"),
    ("fence", "```text\nbarrier\n```\n"),
    ("HTML", "<script>\nbarrier\n</script>\n"),
    ("pre", "<pre>\nbarrier\n</pre>\n"),
)


DETACHED_TABLE_BARRIER_FIXTURES = (("blank", "\n"), *TABLE_BARRIER_FIXTURES)


IMPLEMENTATION_SECTION_BOUNDARY_WITNESS = (
    "docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-"
    "20260819-1526-impl-report-20260819-2213.md"
)


def produced_section_violates(text: str, contract: ProducedSectionContract) -> bool:
    table = report_section_table(text, contract.heading)
    if table is None:
        return True
    required = mandated_report_columns(
        contract.skill, contract.anchor, contract.heading
    )
    if table.columns != required:
        return True
    if table.rows:
        return False
    return contract.heading != "## Card walk"


def _synthetic_probe_report(
    role: str,
    payload: str,
    *,
    target: str = "src/example.py",
    commit: str = "a" * 40,
) -> str:
    label = REPORT_COMMIT_LABEL[role]
    return (
        f"- **{label}:** `{commit}`\n\n"
        f"{PROBE_RESULTS_HEADING}\n\n"
        "| Probe | Card | Target | Payload (old → new) | Command | Verdict | "
        "Reddened (set difference) |\n"
        "|-------|------|--------|----------------------|---------|---------|"
        "---------------------------|\n"
        f"| `PROBE-01` | `g.md#IMPL-01` | `{target}` | `{payload}` | `cmd` | "
        "match | `test_x` |\n"
    )


def _empty_probe_report() -> str:
    """The binding no-formal-probe protocol: seven columns and no data row."""
    return (
        f"{PROBE_RESULTS_HEADING}\n\n"
        "| Probe | Card | Target | Payload (old → new) | Command | Verdict | "
        "Reddened (set difference) |\n"
        "|-------|------|--------|----------------------|---------|---------|"
        "---------------------------|\n"
    )


def _empty_probe_report_with_prose(claim: str) -> str:
    """An empty canonical Probe-results table with visible prose in its own section."""
    return _empty_probe_report().replace(
        f"{PROBE_RESULTS_HEADING}\n\n",
        f"{PROBE_RESULTS_HEADING}\n\n{claim}\n\n",
        1,
    )


class ReportCellReaderIntegrationTests(unittest.TestCase):
    """The staged report payload gate composes all four structured card readers."""

    @staticmethod
    def report(evidence: str) -> str:
        return (
            f"- **Commit:** `{'a' * 40}`\n\n"
            f"{_empty_probe_report()}\n"
            "## Card verification\n\n"
            "| Card | Outcome | Evidence |\n"
            "|---|---|---|\n"
            "| `docs/impl-guides/g.md#IMPL-1` | verified | "
            f"{evidence} |\n"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_each_card_reader_can_refuse_through_report_payload_violations(
        self,
    ) -> None:
        cases = (
            (
                "confirmation",
                "confirmed by inspection; nothing changed, nothing to record",
                "claims confirmation",
            ),
            ("commit", "reading: {'x': 1}", "names no commit"),
            ("termination", "reading: {'x': [1", "never closes"),
            (
                "truncation",
                f"reading: `{'a' * 7}` — {{'x': 1}} cut ",
                "truncated",
            ),
        )
        for shape, evidence, expected in cases:
            violations = report_payload_violations(
                self.report(evidence), "verification"
            )
            with self.subTest(shape=shape):
                self.assertTrue(
                    any(expected in violation for violation in violations), violations
                )


COMMITTED_BARE_COMMIT_REPORTS = (
    (
        "docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide"
        "-20260830-1406-verify-report-20260830-2318.md",
        "verification",
        "488a85c9e39c9ce11eb9f50bd532970129139294",
    ),
    (
        "docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide"
        "-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report"
        "-20260831-1016.md",
        "implementation",
        "7f50b11102b268798b1f6641ef1e2c22c01c9a01",
    ),
)


class DeclaredResultCommitGrammarTests(unittest.TestCase):
    """IMPL-02: the declared commit reads backticked or bare, and nothing wider.

    Every widening owes a refusal case, so each admitted shape below has a
    neighbour that must still raise. The refusals are the half that keeps the
    next gap from shipping: a grammar that admitted a short SHA, a second
    declared line, or a value out of prose would read a commit no author
    declared, which is worse than refusing one they did.
    """

    commit = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"

    def declared(self, role: str, value: str) -> str:
        return f"- **{REPORT_COMMIT_LABEL[role]}:** {value}\n"

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_both_delimiter_forms_are_admitted_for_every_role(self) -> None:
        for role in REPORT_COMMIT_LABEL:
            for shape, value in (
                ("backticked", f"`{self.commit}`"),
                ("bare", self.commit),
            ):
                with self.subTest(role=role, shape=shape):
                    self.assertEqual(
                        report_result_commit(self.declared(role, value), role),
                        self.commit,
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_trailing_prose_after_the_value_is_never_captured(self) -> None:
        """`{SHA} — {message}` is the exact shape the committed reports carry."""
        for role in REPORT_COMMIT_LABEL:
            for value in (
                f"{self.commit} — wip: continue learning ingest delivery [handover]",
                f"`{self.commit}` — wip: continue learning ingest delivery [handover]",
                f"{self.commit}, or `uncommitted` with reason",
                f"{self.commit}`",
            ):
                with self.subTest(role=role, value=value):
                    self.assertEqual(
                        report_result_commit(self.declared(role, value), role),
                        self.commit,
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_committed_bare_commit_reports_read_under_their_own_role(self) -> None:
        for record, role, commit in COMMITTED_BARE_COMMIT_REPORTS:
            text = (ROOT / record).read_text(encoding="utf-8")
            with self.subTest(report=record):
                self.assertEqual(report_result_commit(text, role), commit)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_neither_form_admits_a_wrong_length_or_uppercase_value(self) -> None:
        for role in REPORT_COMMIT_LABEL:
            for name, value in (
                ("short", self.commit[:7]),
                ("thirty-nine", self.commit[:39]),
                ("forty-one", f"{self.commit}0"),
                ("uppercase", self.commit.upper()),
                ("non-hex tail", f"{self.commit[:39]}g"),
            ):
                for shape in (value, f"`{value}`"):
                    with (
                        self.subTest(role=role, case=name, shape=shape),
                        self.assertRaisesRegex(ValueError, "got 0"),
                    ):
                        report_result_commit(self.declared(role, shape), role)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_second_declared_line_is_refused_whichever_forms_are_mixed(self) -> None:
        other = "b" * 40
        for role in REPORT_COMMIT_LABEL:
            for first, second in (
                (f"`{self.commit}`", f"`{other}`"),
                (self.commit, other),
                (f"`{self.commit}`", other),
                (self.commit, f"`{other}`"),
                (self.commit, self.commit),
            ):
                report = self.declared(role, first) + self.declared(role, second)
                with (
                    self.subTest(role=role, first=first, second=second),
                    self.assertRaisesRegex(ValueError, "got 2"),
                ):
                    report_result_commit(report, role)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_value_the_reader_does_not_see_as_the_declared_line_is_refused(
        self,
    ) -> None:
        for role, label in REPORT_COMMIT_LABEL.items():
            other = next(name for name in REPORT_COMMIT_LABEL if name != role)
            hidden = {
                "prose": f"The result commit was {self.commit}.\n",
                "label mid-line": f"Prose, then **{label}:** {self.commit}\n",
                "table cell": f"| **{label}:** | {self.commit} |\n",
                "fenced block": f"```text\n- **{label}:** {self.commit}\n```\n",
                "indented code": f"    - **{label}:** {self.commit}\n",
                "block quote": f"> - **{label}:** {self.commit}\n",
                "html comment": f"<!-- - **{label}:** {self.commit} -->\n",
                "struck through": f"~~- **{label}:** {self.commit}~~\n",
                "unterminated delimiter": f"- **{label}:** `{self.commit}\n",
                "the other role's label": self.declared(other, self.commit),
            }
            for case, text in hidden.items():
                with (
                    self.subTest(role=role, case=case),
                    self.assertRaisesRegex(ValueError, "got 0"),
                ):
                    report_result_commit(text, role)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_bullet_colon_and_indent_variations_survive_the_widening(self) -> None:
        for role, label in REPORT_COMMIT_LABEL.items():
            for value in (f"`{self.commit}`", self.commit):
                for line in (
                    f"- **{label}:** {value}",
                    f"* **{label}:** {value}",
                    f"**{label}:** {value}",
                    f"- **{label}** {value}",
                    f"   - **{label}:**{value}",
                ):
                    with self.subTest(role=role, line=line):
                        self.assertEqual(
                            report_result_commit(f"{line}\n", role), self.commit
                        )


class CanonicalProbePayloadEvidenceTests(unittest.TestCase):
    """IMPL-01: canonical payloads round-trip and every post-rule row replays."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_policy_and_both_templates_project_one_canonical_representation(
        self,
    ) -> None:
        lifecycle = LIFECYCLE_CONTRACT.read_text(encoding="utf-8")
        self.assertEqual(lifecycle.count(PAYLOAD_EVIDENCE_PREFIX), 1)
        self.assertIn("use exact seven", lifecycle)
        self.assertIn("zero rows = no claim/evidence; prose claim fails", lifecycle)
        self.assertIn("entity-blank cells fail", lifecycle)
        for role, skill, anchor in (
            ("implementation", START_IMPL_SKILL, REPORT_TEMPLATE_ANCHOR),
            ("verification", IMPL_VERIFY_SKILL, VERIFICATION_TEMPLATE_ANCHOR),
        ):
            with self.subTest(role=role):
                template = report_template_block(skill, anchor)
                self.assertEqual(template.count(PAYLOAD_EVIDENCE_PREFIX), 1)
                self.assertIn("exact seven shown columns/order", template)
                self.assertIn(
                    "Zero rows mean no claim/evidence; contrary prose fails", template
                )
                self.assertIn("entity-blank cells fail", template)
                table = report_section_table(template, PROBE_RESULTS_HEADING)
                self.assertIsNotNone(table)
                assert table is not None
                target = _code_cell_value(table.rows[0][table.columns.index("Target")])
                evidence = decode_probe_payload(
                    table.rows[0][table.columns.index("Payload (old → new)")]
                )
                self.assertEqual(evidence.target, target)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_multiline_and_literal_table_delimiter_round_trip_exactly(self) -> None:
        evidence = ProbePayloadEvidence(
            target="src/example.py",
            before="alpha\n",
            old="left|right\nsecond line",
            new="left\nright|replacement",
            after="\nomega",
        )
        encoded = encode_probe_payload(evidence)
        self.assertNotIn("|", encoded)
        self.assertNotIn("\n", encoded)
        self.assertEqual(decode_probe_payload(f"`{encoded}`"), evidence)
        self.assertEqual(
            decode_probe_payload(encoded).payload_old,
            b"alpha\nleft|right\nsecond line\nomega",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_duplicate_atomic_old_is_replayable_only_with_unique_context(self) -> None:
        target = b"one: value\ntwo: value\n"
        contextual = ProbePayloadEvidence(
            target="src/example.py",
            before="one: ",
            old="value",
            new="changed",
            after="\ntwo: value\n",
        )
        ambiguous = ProbePayloadEvidence(
            target="src/example.py", before="", old="value", new="changed", after=""
        )
        self.assertEqual(target.count(contextual.old.encode()), 2)
        self.assertEqual(replay_payload_errors(contextual, target), [])
        self.assertIn("occurs 2 times", replay_payload_errors(ambiguous, target)[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_payload_old_absent_from_the_target_is_a_direct_failure(self) -> None:
        evidence = ProbePayloadEvidence(
            target="src/example.py", before="", old="missing", new="new", after=""
        )
        errors = replay_payload_errors(evidence, b"present only\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("occurs 0 times", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_crlf_and_non_utf8_preflight_agrees_with_the_runner(self) -> None:
        crlf_bytes = b"before\r\nold\r\nafter"
        crlf_evidence = ProbePayloadEvidence(
            target="src/example.py",
            before="before\r\n",
            old="old",
            new="new",
            after="\r\nafter",
        )
        crlf_probe = RunnerProbe(
            probe_id="P-CRLF",
            target_path=crlf_evidence.target,
            payload_old=crlf_evidence.payload_old.decode("utf-8"),
            payload_new=crlf_evidence.payload_new.decode("utf-8"),
            command="python3 -m unittest",
            predicted=(),
            green_control="newline preflight fixture",
        )
        normalized = crlf_bytes.decode("utf-8").replace("\r\n", "\n")
        self.assertNotEqual(
            runner_validate_probe_content(crlf_probe, normalized, set()), []
        )
        self.assertNotEqual(replay_payload_errors(crlf_evidence, crlf_bytes), [])

        lf_evidence = ProbePayloadEvidence(
            target="src/example.py",
            before="before\n",
            old="old",
            new="new",
            after="\nafter",
        )
        lf_probe = RunnerProbe(
            probe_id="P-LF",
            target_path=lf_evidence.target,
            payload_old=lf_evidence.payload_old.decode("utf-8"),
            payload_new=lf_evidence.payload_new.decode("utf-8"),
            command="python3 -m unittest",
            predicted=(),
            green_control="newline preflight fixture",
        )
        self.assertEqual(runner_validate_probe_content(lf_probe, normalized, set()), [])
        self.assertEqual(
            crlf_bytes.replace(lf_evidence.payload_old, lf_evidence.payload_new, 1),
            crlf_bytes,
        )
        self.assertNotEqual(replay_payload_errors(lf_evidence, crlf_bytes), [])

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "src" / "example.py"
            target.parent.mkdir()
            target.write_bytes(b"\xff")
            self.assertIn("not readable UTF-8", runner_validate(lf_probe, root)[0])
            self.assertEqual(
                replay_payload_errors(lf_evidence, b"\xff"),
                ["target is not readable UTF-8 text"],
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_target_pipe_entity_decodes_to_the_same_safe_git_path(self) -> None:
        evidence = ProbePayloadEvidence(
            target="src/a|b.py", before="", old="old", new="new", after=""
        )
        report = _synthetic_probe_report(
            "implementation",
            encode_probe_payload(evidence),
            target="src/a&#124;b.py",
        )
        table = report_section_table(report, PROBE_RESULTS_HEADING)
        self.assertIsNotNone(table)
        assert table is not None
        self.assertEqual(
            table.rows[0][table.columns.index("Target")], "`src/a&#124;b.py`"
        )
        seen: list[str] = []

        def blob_reader(_commit: str, target: str) -> bytes:
            seen.append(target)
            return b"old"

        self.assertEqual(
            report_payload_violations(
                report, "implementation", blob_reader=blob_reader
            ),
            [],
        )
        self.assertEqual(seen, ["src/a|b.py"])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_staged_escaped_pipe_is_rejected_while_entity_target_resolves(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            target = root / "src" / "a|b.py"
            target.parent.mkdir()
            target.write_text("old", encoding="utf-8")
            _test_git(root, "add", "src/a|b.py")
            _test_git(root, "commit", "-q", "-m", "pipe target")
            head = _test_git(root, "rev-parse", "HEAD")
            record = "docs/impl-guides/staged-impl-report-20990101-0000.md"
            path = root / record
            path.parent.mkdir(parents=True)
            encoded = encode_probe_payload(
                ProbePayloadEvidence(
                    target="src/a|b.py", before="", old="old", new="new", after=""
                )
            )
            variants = (
                ("entity", "src/a&#124;b.py", encoded, False),
                ("escaped target", r"src/a\|b.py", encoded, True),
                ("escaped payload", "src/a&#124;b.py", encoded + r"\|", True),
            )
            for shape, rendered_target, rendered_payload, must_fail in variants:
                report = _synthetic_probe_report(
                    "implementation",
                    rendered_payload,
                    target=rendered_target,
                    commit=head,
                )
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)
                corpus = tracked_report_corpus(
                    head, role=IMPLEMENTATION_REPORT_ROLE, root=root
                )
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(shape=shape):
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    table = report_section_table(report, PROBE_RESULTS_HEADING)
                    self.assertIsNotNone(table)
                    assert table is not None
                    self.assertEqual(
                        table.rows[0][table.columns.index("Target")],
                        f"`{rendered_target}`",
                    )
                    violations = report_payload_violations(
                        post[0][1],
                        "implementation",
                        record=record,
                        root=root,
                    )
                    if must_fail:
                        self.assertIn(r"\| is forbidden", violations[0])
                    else:
                        self.assertEqual(violations, [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_report_subject_floor_is_not_a_payload_row_floor(self) -> None:
        self.assertIsNone(
            probe_contract_report_floor_error(0, PROBE_CONTRACT_BOOTSTRAP_HEAD)
        )
        self.assertIsNotNone(probe_contract_report_floor_error(0, "b" * 40))
        self.assertIsNone(probe_contract_report_floor_error(1, "b" * 40))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_empty_probe_table_is_no_claim_but_a_blank_data_row_fails(self) -> None:
        empty = _empty_probe_report()
        self.assertFalse(claims_probe_evidence(empty))
        evidence = ProbePayloadEvidence(
            target="src/example.py", before="", old="old", new="new", after=""
        )
        valid_cells = [
            "`PROBE-01`",
            "`g.md#IMPL-01`",
            "`src/example.py`",
            f"`{encode_probe_payload(evidence)}`",
            "`cmd`",
            "match",
            "`test_x`",
        ]
        for role in REPORT_COMMIT_LABEL:
            with self.subTest(role=role, shape="empty"):
                self.assertEqual(report_payload_violations(empty, role), [])

            label = REPORT_COMMIT_LABEL[role]
            for blank_index in (*range(len(valid_cells)), -1):
                cells = valid_cells.copy()
                if blank_index == -1:
                    cells = [""] * len(cells)
                else:
                    cells[blank_index] = ""
                blank = (
                    f"- **{label}:** `{'a' * 40}`\n\n"
                    + empty
                    + f"| {' | '.join(cells)} |\n"
                )
                with self.subTest(role=role, blank_index=blank_index):
                    self.assertTrue(claims_probe_evidence(blank))
                    self.assertEqual(
                        report_payload_violations(
                            blank,
                            role,
                            blob_reader=lambda _commit, _target: b"old",
                        ),
                        ["required Probe results table is missing or malformed"],
                    )

            malformed = empty + "| `PROBE-01` | too few |\n"
            with self.subTest(role=role, shape="malformed row"):
                self.assertTrue(claims_probe_evidence(malformed))
                self.assertEqual(
                    report_payload_violations(malformed, role),
                    ["required Probe results table is missing or malformed"],
                )

        self.assertNotEqual(
            report_payload_violations("No Probe results section.\n", "implementation"),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_empty_probe_table_rejects_prose_claims_for_both_roles_and_stage(
        self,
    ) -> None:
        expected = [
            "report claims probe evidence but its Probe results table has no row"
        ]
        claims = (
            "PROBE-77 was recorded.",
            "~~withdrawn~~ PROBE-77 was recorded.",
            "`withdrawn\nclaim` PROBE-77 was recorded.",
            "PROBE&#45;77 was recorded.",
            "The revert probe was executed.",
            "The revert **probe** was executed.",
            "The revert&#32;probe was executed.",
            "The revert&nbsp;probe was executed.",
            "The named test reddened.",
            "The named test redden&#101;d.",
        )
        for claim in claims:
            report = _empty_probe_report_with_prose(claim)
            self.assertTrue(claims_probe_evidence(report))
            for role in REPORT_COMMIT_LABEL:
                with self.subTest(claim=claim, role=role):
                    self.assertEqual(report_payload_violations(report, role), expected)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            record = "docs/impl-guides/staged-impl-report-20990101-0000.md"
            report = _empty_probe_report_with_prose("PROBE&#45;77 was recorded.")
            path = root / record
            path.parent.mkdir(parents=True)
            path.write_text(report, encoding="utf-8")
            _test_git(root, "add", record)
            corpus = tracked_report_corpus(
                head, role=IMPLEMENTATION_REPORT_ROLE, root=root
            )
            self.assertIsNotNone(corpus)
            assert corpus is not None
            post, pre = corpus
            self.assertEqual(pre, [])
            self.assertEqual(post, [(record, report)])
            self.assertEqual(
                report_payload_violations(
                    post[0][1], "implementation", record=record, root=root
                ),
                expected,
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_claim_detector_ignores_reader_invisible_and_protocol_only_text(
        self,
    ) -> None:
        hidden_claims = (
            "<!-- PROBE-77 revert probe reddened -->",
            "~~PROBE-77 revert probe reddened~~",
            "> PROBE-77 revert probe reddened",
            "`PROBE-77 revert probe reddened`",
            "`PROBE&#45;77 revert&#32;probe redden&#101;d`",
            "`PROBE-77\nstill code`",
            "`PROBE&#45;77\nstill code`",
            "```text\nPROBE-77 revert probe reddened\n```",
            "    PROBE-77 revert probe reddened",
            '[PROBE-77]: https://example.test "reddened"',
            '[PROBE&#45;77]: https://example.test "redden&#101;d"',
            "[visible][PROBE-77]\n\n[PROBE-77]: https://example.test",
            "PROBE&amp;#45;77 revert&amp;#32;probe redden&amp;#101;d",
        )
        for hidden in hidden_claims:
            report = _empty_probe_report_with_prose(hidden)
            with self.subTest(hidden=hidden):
                self.assertFalse(claims_probe_evidence(report))
                for role in REPORT_COMMIT_LABEL:
                    self.assertEqual(report_payload_violations(report, role), [])

        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            cells = ["sample"] * len(columns)
            cells[-1] = "the named test reddened"
            direct_evidence = (
                f"{contract.heading}\n\n| {' | '.join(columns)} |\n"
                f"|{'---|' * len(columns)}\n"
                f"| {' | '.join(cells)} |\n"
            )
            with self.subTest(protocol_table=contract.heading):
                self.assertFalse(produced_section_violates(direct_evidence, contract))
                report = f"{_empty_probe_report()}\n{direct_evidence}"
                self.assertNotIn(
                    "reddened", reader_visible_probe_claim_text(report).lower()
                )
                self.assertFalse(claims_probe_evidence(report))
                self.assertEqual(report_payload_violations(report, "verification"), [])

        malformed = (
            "## Falsifiability samples\n\n"
            "| Not the required columns | Reddened |\n"
            "|---|---|\n| sample | the named test reddened |\n\n"
            f"{_empty_probe_report()}"
        )
        self.assertFalse(claims_probe_evidence(malformed))
        self.assertEqual(report_payload_violations(malformed, "verification"), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_malformed_direct_evidence_tables_do_not_mask_probe_claims(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            valid_cells = ["PROBE-77"] + ["value"] * (len(columns) - 1)
            variants = {
                "short": valid_cells[:-1],
                "blank": valid_cells[:-1] + ["&#32;"],
                "extra": valid_cells + ["untracked authority"],
            }
            for shape, cells in variants.items():
                direct_evidence = (
                    f"{contract.heading}\n\n| {' | '.join(columns)} |\n"
                    f"|{'---|' * len(columns)}\n"
                    f"| {' | '.join(cells)} |\n"
                )
                report = f"{_empty_probe_report()}\n{direct_evidence}"
                with self.subTest(role=contract.role, shape=shape):
                    visible = without_non_probe_table_text(
                        reader_visible_markdown(report)
                    )
                    self.assertIn("PROBE-77", "\n".join(visible))
                    self.assertTrue(produced_section_violates(report, contract))
                    self.assertFalse(claims_probe_evidence(report))
                    self.assertEqual(
                        report_payload_violations(report, contract.role),
                        [],
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_probe_cells_reject_entity_blank_after_one_decode(self) -> None:
        evidence = ProbePayloadEvidence(
            target="src/example.py", before="", old="old", new="new", after=""
        )
        valid_cells = [
            "`PROBE-01`",
            "`g.md#IMPL-01`",
            "`src/example.py`",
            f"`{encode_probe_payload(evidence)}`",
            "`cmd`",
            "match",
            "`test_x`",
        ]
        for blank in RENDER_BLANK_CELL_FIXTURES:
            with self.subTest(blank=blank):
                self.assertTrue(rendered_table_cell_is_blank(blank))
        for visible in ("&amp;#32;", "&amp;ZeroWidthSpace;", "&#124;"):
            with self.subTest(visible=visible):
                self.assertFalse(rendered_table_cell_is_blank(visible))
        for role, label in REPORT_COMMIT_LABEL.items():
            for blank in RENDER_BLANK_CELL_FIXTURES:
                for blank_index in range(len(valid_cells)):
                    cells = valid_cells.copy()
                    cells[blank_index] = blank
                    report = (
                        f"- **{label}:** `{'a' * 40}`\n\n"
                        + _empty_probe_report()
                        + f"| {' | '.join(cells)} |\n"
                    )
                    with self.subTest(role=role, blank=blank, blank_index=blank_index):
                        self.assertEqual(
                            report_payload_violations(report, role),
                            ["required Probe results table is missing or malformed"],
                        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_named_zero_width_space_flows_through_all_three_report_tables(
        self,
    ) -> None:
        evidence = ProbePayloadEvidence(
            target="src/example.py", before="", old="old", new="new", after=""
        )
        cells = [
            "`PROBE-01`",
            "`g.md#IMPL-01`",
            "`src/example.py`",
            f"`{encode_probe_payload(evidence)}`",
            "`cmd`",
            "&ZeroWidthSpace;",
            "`test_x`",
        ]
        for role, label in REPORT_COMMIT_LABEL.items():
            report = (
                f"- **{label}:** `{'a' * 40}`\n\n"
                + _empty_probe_report()
                + f"| {' | '.join(cells)} |\n"
            )
            with self.subTest(role=role):
                self.assertEqual(
                    report_payload_violations(report, role),
                    ["required Probe results table is missing or malformed"],
                )

        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            cells = ["value"] * len(columns)
            cells[0] = "&ZeroWidthSpace;"
            report = (
                f"{contract.heading}\n\n| {' | '.join(columns)} |\n"
                f"|{'---|' * len(columns)}\n"
                f"| {' | '.join(cells)} |\n"
            )
            with self.subTest(role=contract.role):
                self.assertTrue(produced_section_violates(report, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_summaries_ellipsis_and_flattened_payloads_are_not_canonical(self) -> None:
        for rendered in (
            "",
            "—",
            "…",
            "`old` → `new`",
            "line one line two → replacement",
            "untracked/probe-spec.json",
        ):
            with self.subTest(rendered=rendered), self.assertRaises(ValueError):
                decode_probe_payload(rendered)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_report_row_uses_its_own_role_commit_and_exact_decoded_target(self) -> None:
        evidence = ProbePayloadEvidence(
            target="src/example.py",
            before="prefix ",
            old="old",
            new="new",
            after=" suffix",
        )
        calls: list[tuple[str, str]] = []

        def blob_reader(commit: str, target: str) -> bytes:
            calls.append((commit, target))
            return b"prefix old suffix"

        for role in REPORT_COMMIT_LABEL:
            with self.subTest(role=role):
                calls.clear()
                report = _synthetic_probe_report(role, encode_probe_payload(evidence))
                self.assertEqual(
                    report_payload_violations(report, role, blob_reader=blob_reader), []
                )
                self.assertEqual(calls, [("a" * 40, "src/example.py")])

        mismatch = _synthetic_probe_report(
            "implementation", encode_probe_payload(evidence), target="src/other.py"
        )
        self.assertIn(
            "does not equal decoded target",
            report_payload_violations(mismatch, "implementation")[0],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_omitted_or_ambiguous_representation_fails_a_probe_row(self) -> None:
        omitted = _synthetic_probe_report("implementation", "…")
        self.assertIn(
            "not the canonical", report_payload_violations(omitted, "implementation")[0]
        )
        ambiguous = ProbePayloadEvidence(
            target="src/example.py", before="", old="same", new="new", after=""
        )
        report = _synthetic_probe_report(
            "implementation", encode_probe_payload(ambiguous)
        )
        violations = report_payload_violations(
            report, "implementation", blob_reader=lambda _commit, _target: b"same same"
        )
        self.assertIn("occurs 2 times", violations[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_empty_probe_table_discharge_still_names_a_live_defect(self) -> None:
        """The discharge constant, probed against the corpus rather than beside it.

        Asserted as a bijection in both directions: an entry whose report no longer
        makes the claim is refused as stale, and a report that makes the claim without
        an entry is refused as undischarged. Iterating the constant alone would run zero
        times on an emptied constant and pass, which is the recorded way to defang this
        shape silently.
        """
        # The FULL post-rule corpus, deliberately not narrowed to unsettled reports.
        # A discharge exists for the rounds that re-sweep everything, so validating it
        # against the narrowed view inverts its purpose: once this module's own commit
        # becomes the boundary, the discharged report is settled, drops out, and its
        # live entry reads as stale. Measured: narrowed 0 claimants against the full
        # corpus's 1, so the narrowed form passed only while this file was dirty.
        claiming: set[str] = set()
        for _role, pattern in (
            ("implementation", IMPLEMENTATION_REPORT_ROLE),
            ("verification", VERIFICATION_REPORT_ROLE),
        ):
            corpus = tracked_report_corpus(PAYLOAD_EVIDENCE_RULE_COMMIT, role=pattern)
            if corpus is None:
                self.skipTest("Git report corpus or payload boundary is unavailable")
            for record, text in corpus[0]:
                if probe_results_has_data_row(text):
                    continue
                if claims_probe_evidence(text):
                    claiming.add(record)
        self.assertEqual(
            sorted(set(EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS) - claiming),
            [],
            "a discharge entry names a report that no longer claims probe evidence "
            "over an empty table; remove the entry rather than carrying it",
        )
        self.assertEqual(
            sorted(claiming - set(EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS)),
            [],
            "a report claims probe evidence over an empty table with no reviewed "
            "discharge entry; file a finding against it rather than widening the rule",
        )
        for record, waiver in EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS.items():
            with self.subTest(report=record):
                text = (ROOT / record).read_text(encoding="utf-8")
                self.assertTrue(
                    empty_probe_table_claim_discharged(record, text),
                    "the recorded claim no longer equals the report's own",
                )
                self.assertNotEqual(
                    waiver["adding_commit"],
                    "",
                    "a discharge must record the commit that made the report immutable",
                )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit(
        self,
    ) -> None:
        post_reports: list[tuple[str, str, str]] = []
        pre_reports: list[tuple[str, str]] = []
        post_implementation_report_count = 0
        # A committed report's bytes are immutable and the target blob each row replays
        # against is pinned to that report's own commit, so a row that replayed clean
        # under this parser cannot stop doing so. Only the parser can change, and the
        # gate re-reads the whole corpus in the round that changes it. The floors below
        # keep the ungated counts; only the replay narrows. Measured at `383e13d`: 23
        # post-rule reports replayed in ~11 s, 2 of which this round added.
        settled = settled_report_paths()
        class_misses: list[str] = []
        for role, pattern in (
            ("implementation", IMPLEMENTATION_REPORT_ROLE),
            ("verification", VERIFICATION_REPORT_ROLE),
        ):
            try:
                corpus = tracked_report_corpus(
                    PAYLOAD_EVIDENCE_RULE_COMMIT, role=pattern
                )
            except unittest.SkipTest as miss:
                # This sweep reads two subject classes, so a staged subject outside
                # one of them is a per-role miss and never a whole-test skip: an
                # implementation report must not silence the verification half.
                class_misses.append(f"{role}: {miss}")
                continue
            if corpus is None:
                self.skipTest("Git report corpus or payload boundary is unavailable")
            post, pre = corpus
            if role == "implementation":
                post_implementation_report_count = len(post)
            post_reports.extend(
                (record, text, role)
                for record, text in narrow_to_unsettled(post, settled)
            )
            pre_reports.extend(pre)
        if not post_reports and not pre_reports:
            self.skipTest("; ".join(class_misses) or "no payload-rule subject resolved")
        head = git_output("rev-parse", "--verify", "HEAD^{commit}")
        if head is None:
            self.skipTest("HEAD cannot be resolved for the payload-report floor")
        # Every floor below reads the ungated corpus; see `sweeping_the_whole_corpus`.
        if sweeping_the_whole_corpus():
            self.assertIsNone(
                probe_contract_report_floor_error(
                    post_implementation_report_count, head.strip()
                )
            )
            self.assertGreaterEqual(
                len(pre_reports), PRE_RULE_PROBE_CONTRACT_REPORT_FLOOR
            )
            noncanonical = {
                record
                for record, text in pre_reports
                if noncanonical_payload_row_count(text)
            }
            self.assertGreaterEqual(
                len(noncanonical), PRE_RULE_NONCANONICAL_PAYLOAD_REPORT_FLOOR
            )
            self.assertGreaterEqual(
                sum(
                    noncanonical_payload_row_count(text)
                    for _record, text in pre_reports
                ),
                PRE_RULE_NONCANONICAL_PAYLOAD_ROW_FLOOR,
            )
        for record, text, role in post_reports:
            with self.subTest(report=record):
                violations = report_payload_violations(text, role, record=record)
                if payload_violations_discharged(record, violations):
                    continue
                self.assertEqual(violations, [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_payload_boundary_is_ancestral_and_its_witness_would_be_stranded_earlier(
        self,
    ) -> None:
        self.assertIsNotNone(
            git_output(
                "merge-base", "--is-ancestor", PAYLOAD_EVIDENCE_RULE_COMMIT, "HEAD"
            )
        )
        at_boundary = paths_added_before(PAYLOAD_EVIDENCE_RULE_COMMIT)
        before_parent = paths_added_before(f"{PAYLOAD_EVIDENCE_RULE_COMMIT}^")
        if at_boundary is None or before_parent is None:
            self.skipTest("payload boundary cannot be resolved from Git")
        added = at_boundary - before_parent
        self.assertIn(PAYLOAD_BOUNDARY_WITNESS, added)
        witness = (ROOT / PAYLOAD_BOUNDARY_WITNESS).read_text(encoding="utf-8")
        self.assertGreater(noncanonical_payload_row_count(witness), 0)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_index_visible_uncommitted_probe_report_is_post_rule_and_fails_closed(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            target = root / "src" / "example.py"
            target.parent.mkdir()
            target.write_text("old", encoding="utf-8")
            _test_git(root, "add", "src/example.py")
            _test_git(root, "commit", "-q", "-m", "target")
            head = _test_git(root, "rev-parse", "HEAD")
            record = "docs/impl-guides/staged-impl-report-20990101-0000.md"
            path = root / record
            path.parent.mkdir(parents=True)
            columns = mandated_probe_columns()
            cells = (
                "`PROBE-01`",
                "`g.md#IMPL-01`",
                "`src/example.py`",
                "`…`",
                "`cmd`",
                "match",
                "`test_x`",
            )
            variants = {
                "leading pipe": "| {} |",
                "three-space indent": "   | {} |",
                "no leading pipe": "{}",
            }

            def row(row_format: str, values: tuple[str, ...]) -> str:
                return row_format.format(" | ".join(values))

            for shape, row_format in variants.items():
                report = (
                    f"- **Result commit:** `{head}`\n\n{PROBE_RESULTS_HEADING}\n\n"
                    f"{row(row_format, columns)}\n"
                    f"{row(row_format, ('---',) * len(columns))}\n"
                    f"{row(row_format, cells)}\n"
                )
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)

                corpus = tracked_report_corpus(
                    head, role=IMPLEMENTATION_REPORT_ROLE, root=root
                )
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(shape=shape):
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    self.assertTrue(probe_results_has_data_row(post[0][1]))
                    self.assertIsNotNone(
                        report_section_table(post[0][1], PROBE_RESULTS_HEADING)
                    )
                    self.assertNotEqual(
                        report_payload_violations(
                            post[0][1],
                            "implementation",
                            record=record,
                            root=root,
                        ),
                        [],
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_staged_reader_barriers_cannot_join_probe_table_lines(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            record = "docs/impl-guides/staged-impl-report-20990101-0000.md"
            path = root / record
            path.parent.mkdir(parents=True)
            columns = mandated_probe_columns()
            header = f"| {' | '.join(columns)} |"
            delimiter = f"|{'---|' * len(columns)}"
            payload = encode_probe_payload(
                ProbePayloadEvidence(
                    target="src/example.py",
                    before="",
                    old="old",
                    new="new",
                    after="",
                )
            )
            row = (
                "| `PROBE-01` | `g.md#IMPL-01` | `src/example.py` | "
                f"`{payload}` | `cmd` | match | `test_x` |"
            )
            expected = {
                "header/delimiter": [
                    "required Probe results table is missing or malformed"
                ],
                "delimiter/row": [
                    "report claims probe evidence but its Probe results table has no row"
                ],
            }
            reports: dict[tuple[str, str], str] = {}
            for barrier_name, barrier in TABLE_BARRIER_FIXTURES:
                for position in expected:
                    if position == "header/delimiter":
                        table = f"{header}\n{barrier}{delimiter}\n{row}\n"
                    else:
                        table = f"{header}\n{delimiter}\n{barrier}{row}\n"
                    report = (
                        f"- **Result commit:** `{head}`\n\n"
                        f"{PROBE_RESULTS_HEADING}\n\n{table}"
                    )
                    reports[(barrier_name, position)] = report
                    with self.subTest(barrier=barrier_name, position=position):
                        self.assertFalse(probe_results_has_data_row(report))
                        self.assertEqual(
                            report_payload_violations(report, "implementation"),
                            expected[position],
                        )
            staged_cases = (
                ("comment", "delimiter/row"),
                ("fence", "header/delimiter"),
            )
            for barrier_name, position in staged_cases:
                report = reports[(barrier_name, position)]
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)
                corpus = tracked_report_corpus(
                    head, role=IMPLEMENTATION_REPORT_ROLE, root=root
                )
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(staged=barrier_name, position=position):
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    self.assertEqual(
                        report_payload_violations(
                            post[0][1],
                            "implementation",
                            record=record,
                            root=root,
                        ),
                        expected[position],
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_staged_probe_table_rejects_duplicate_or_extra_authority_columns(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            target = root / "src" / "example.py"
            target.parent.mkdir()
            target.write_text("old", encoding="utf-8")
            _test_git(root, "add", "src/example.py")
            _test_git(root, "commit", "-q", "-m", "target")
            head = _test_git(root, "rev-parse", "HEAD")
            record = "docs/impl-guides/staged-impl-report-20990101-0000.md"
            path = root / record
            path.parent.mkdir(parents=True)
            (root / "probe-spec.json").write_text("{}\n", encoding="utf-8")
            self.assertEqual(
                git_output("ls-files", "--", "probe-spec.json", root=root), ""
            )
            required = mandated_report_columns(
                START_IMPL_SKILL, REPORT_TEMPLATE_ANCHOR, PROBE_RESULTS_HEADING
            )
            encoded = encode_probe_payload(
                ProbePayloadEvidence(
                    target="src/example.py",
                    before="",
                    old="old",
                    new="new",
                    after="",
                )
            )
            values = {
                "Probe": "`PROBE-01`",
                "Card": "`g.md#IMPL-01`",
                "Target": "`src/example.py`",
                "Payload (old → new)": f"`{encoded}`",
                "Command": "`cmd`",
                "Verdict": "match",
                "Reddened (set difference)": "`test_x`",
                "Spec authority": "`probe-spec.json`",
            }
            variants = (
                (
                    "duplicate payload",
                    required[:4] + ("Payload (old → new)",) + required[4:],
                ),
                ("untracked extra authority", required + ("Spec authority",)),
            )
            for shape, columns in variants:
                report = (
                    f"- **Result commit:** `{head}`\n\n{PROBE_RESULTS_HEADING}\n\n"
                    f"| {' | '.join(columns)} |\n"
                    f"|{'---|' * len(columns)}\n"
                    f"| {' | '.join(values[column] for column in columns)} |\n"
                )
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)
                corpus = tracked_report_corpus(
                    head, role=IMPLEMENTATION_REPORT_ROLE, root=root
                )
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(shape=shape):
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    violations = report_payload_violations(
                        post[0][1],
                        "implementation",
                        record=record,
                        root=root,
                    )
                    self.assertNotEqual(violations, [])
                    self.assertIn(
                        "must exactly equal the mandated tuple",
                        violations[0],
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_second_probe_table_is_rejected_for_both_roles_and_stage(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            target = root / "src" / "example.py"
            target.parent.mkdir()
            target.write_text("old", encoding="utf-8")
            _test_git(root, "add", "src/example.py")
            _test_git(root, "commit", "-q", "-m", "target")
            head = _test_git(root, "rev-parse", "HEAD")
            encoded = encode_probe_payload(
                ProbePayloadEvidence(
                    target="src/example.py",
                    before="",
                    old="old",
                    new="new",
                    after="",
                )
            )
            columns = mandated_probe_columns()
            second_table = (
                f"| {' | '.join(columns)} |\n"
                f"|{'---|' * len(columns)}\n"
                "| `PROBE-02` | `g.md#IMPL-01` | `src/example.py` | `…` | "
                "`cmd` | match | `test_y` |\n"
            )
            roles = (
                ("implementation", IMPLEMENTATION_REPORT_ROLE, "impl"),
                ("verification", VERIFICATION_REPORT_ROLE, "verify"),
            )
            for role, pattern, suffix in roles:
                report = (
                    _synthetic_probe_report(role, encoded, commit=head)
                    + "\n"
                    + second_table
                )
                document = reader_visible_markdown(report)
                bounds = exact_h2_section_bounds(
                    document.visible, PROBE_RESULTS_HEADING
                )
                self.assertIsNotNone(bounds)
                assert bounds is not None
                record = f"docs/impl-guides/staged-{suffix}-report-20990101-0000.md"
                path = root / record
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)
                corpus = tracked_report_corpus(head, role=pattern, root=root)
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(role=role):
                    self.assertEqual(len(markdown_table_matches(document, *bounds)), 2)
                    self.assertIsNone(markdown_table_match(document, *bounds))
                    self.assertIsNone(
                        report_section_table(report, PROBE_RESULTS_HEADING)
                    )
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    self.assertEqual(
                        report_payload_violations(
                            post[0][1], role, record=record, root=root
                        ),
                        ["required Probe results table is missing or malformed"],
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_detached_probe_fragments_fail_after_empty_or_valid_table_and_stage(
        self,
    ) -> None:
        encoded = encode_probe_payload(
            ProbePayloadEvidence(
                target="src/example.py",
                before="",
                old="old",
                new="new",
                after="",
            )
        )
        required_width = len(mandated_probe_columns())
        cardinalities = (1, 2, required_width, required_width + 1)
        roles = (
            ("implementation", IMPLEMENTATION_REPORT_ROLE, "impl"),
            ("verification", VERIFICATION_REPORT_ROLE, "verify"),
        )
        for role, _pattern, _suffix in roles:
            label = REPORT_COMMIT_LABEL[role]
            accepted = (
                (
                    "empty",
                    f"- **{label}:** `{'a' * 40}`\n\n{_empty_probe_report()}",
                ),
                ("valid", _synthetic_probe_report(role, encoded)),
            )
            for first_shape, base in accepted:
                expected = (
                    "report claims probe evidence but its Probe results table has no "
                    "row"
                    if first_shape == "empty"
                    else "required Probe results table is missing or malformed"
                )
                for width in cardinalities:
                    cells = " | ".join(f"value-{index}" for index in range(width))
                    row_forms = [("outer", f"| {cells} |")]
                    if width > 1:
                        row_forms.append(("no outer", cells))
                    for outer, raw_row in row_forms:
                        for indentation in range(4):
                            row = " " * indentation + raw_row
                            for (
                                barrier_name,
                                barrier,
                            ) in DETACHED_TABLE_BARRIER_FIXTURES:
                                report = f"{base}\n{barrier}{row}\n"
                                with self.subTest(
                                    role=role,
                                    first=first_shape,
                                    width=width,
                                    outer=outer,
                                    indentation=indentation,
                                    barrier=barrier_name,
                                ):
                                    self.assertIsNone(
                                        report_section_table(
                                            report, PROBE_RESULTS_HEADING
                                        )
                                    )
                                    self.assertTrue(claims_probe_evidence(report))
                                    self.assertEqual(
                                        report_payload_violations(
                                            report,
                                            role,
                                            blob_reader=lambda _commit, _target: b"old",
                                        ),
                                        [expected],
                                    )

        for role, pattern, suffix in roles:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                head = _init_test_git_repository(root)
                record = f"docs/impl-guides/staged-{suffix}-report-20990101-0000.md"
                report = (
                    f"- **{REPORT_COMMIT_LABEL[role]}:** `{head}`\n\n"
                    f"{_empty_probe_report()}\n<pre>\nbarrier\n</pre>\n"
                    "   value-0 | value-1\n"
                )
                path = root / record
                path.parent.mkdir(parents=True)
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)
                corpus = tracked_report_corpus(head, role=pattern, root=root)
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(staged_role=role):
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    self.assertEqual(
                        report_payload_violations(
                            post[0][1], role, record=record, root=root
                        ),
                        [
                            "report claims probe evidence but its Probe results table "
                            "has no row"
                        ],
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_non_table_prose_after_probe_scaffold_remains_legal(self) -> None:
        report = (
            f"{_empty_probe_report()}\n"
            "Ordinary explanatory prose remains legal.\n"
            "A literal `|` and an escaped \\| remain prose, not detached rows.\n"
            "An entity &#124; remains prose, and so does indented code:\n"
            "    code | stays code\n"
        )
        self.assertIsNotNone(report_section_table(report, PROBE_RESULTS_HEADING))
        self.assertFalse(claims_probe_evidence(report))
        for role in REPORT_COMMIT_LABEL:
            with self.subTest(role=role):
                self.assertEqual(report_payload_violations(report, role), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_one_to_six_backslashes_before_pipe_remain_probe_prose(self) -> None:
        for slash_count in range(1, 7):
            slashes = "\\" * slash_count
            prose = f"slash-run-{slash_count} {slashes}| remains prose."
            report = f"{_empty_probe_report()}\n{prose}\n"
            with self.subTest(slash_count=slash_count):
                self.assertEqual(len(markdown_table_cells(prose)), 1)
                self.assertIsNone(detached_table_row_cells(prose))
                self.assertIsNotNone(
                    report_section_table(report, PROBE_RESULTS_HEADING)
                )
                self.assertFalse(claims_probe_evidence(report))
                for role in REPORT_COMMIT_LABEL:
                    self.assertEqual(report_payload_violations(report, role), [])


class IndexBackedReportCorpusTests(unittest.TestCase):
    """The stage-0 blob is content authority; worktree surrogates cannot bypass it."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_malformed_staged_bytes_survive_copy_deletion_and_symlink_surrogates(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            record = "docs/impl-guides/staged-impl-report-20990101-0000.md"
            path = root / record
            path.parent.mkdir(parents=True)
            staged_bad = (
                "Prose mentions `## Card walk`; the actual section is absent.\n"
            )
            path.write_text(staged_bad, encoding="utf-8")
            _test_git(root, "add", record)

            columns = mandated_report_columns(
                START_IMPL_SKILL, REPORT_TEMPLATE_ANCHOR, "## Card walk"
            )
            compliant = (
                "## Card walk\n\n"
                f"| {' | '.join(columns)} |\n"
                f"|{'---|' * len(columns)}\n"
                f"| {' | '.join('value' for _ in columns)} |\n"
            )
            contract = PRODUCED_SECTION_CONTRACTS[0]
            for surrogate in ("compliant copy", "deletion", "symlink"):
                with self.subTest(surrogate=surrogate):
                    if path.exists() or path.is_symlink():
                        path.unlink()
                    if surrogate == "compliant copy":
                        path.write_text(compliant, encoding="utf-8")
                    elif surrogate == "symlink":
                        path.symlink_to(root / "README.md")
                    corpus = tracked_report_corpus(
                        head, role=IMPLEMENTATION_REPORT_ROLE, root=root
                    )
                    self.assertIsNotNone(corpus)
                    assert corpus is not None
                    post, pre = corpus
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, staged_bad)])
                    self.assertTrue(produced_section_violates(post[0][1], contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_index_reader_refuses_missing_unmerged_symlink_gitlink_and_non_utf8(
        self,
    ) -> None:
        record = "docs/impl-guides/staged-impl-report-20990101-0000.md"
        oid = "a" * 40
        invalid: tuple[dict[str, list[IndexEntry]], ...] = (
            {},
            {
                record: [
                    IndexEntry("100644", oid, 1, record),
                    IndexEntry("100644", "b" * 40, 2, record),
                ]
            },
            {record: [IndexEntry("120000", oid, 0, record)]},
            {record: [IndexEntry("160000", oid, 0, record)]},
        )
        for entries in invalid:
            with self.subTest(entries=entries), self.assertRaises(AssertionError):
                indexed_report_texts([record], entries, lambda _oid: b"valid")
        regular = {record: [IndexEntry("100644", oid, 0, record)]}
        with self.assertRaisesRegex(AssertionError, "not UTF-8"):
            indexed_report_texts([record], regular, lambda _oid: b"\xff")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_tree_and_unreachable_commit_objects_are_rejected(self) -> None:
        tree = git_output("rev-parse", "HEAD^{tree}")
        self.assertIsNotNone(tree)
        assert tree is not None
        tree = tree.strip()
        staged_record = "docs/impl-guides/staged-impl-report-20990101-0000.md"
        self.assertIn(
            "not an exact commit", report_commit_error(staged_record, tree) or ""
        )
        with self.assertRaisesRegex(ValueError, "not an exact commit"):
            git_regular_file_blob(tree, "README.md")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            record = "docs/impl-guides/committed-impl-report-20990101-0000.md"
            report = root / record
            report.parent.mkdir(parents=True)
            report.write_text("report\n", encoding="utf-8")
            _test_git(root, "add", record)
            _test_git(root, "commit", "-q", "-m", "report")
            tree = _test_git(root, "write-tree")
            unrelated = _test_git(root, "commit-tree", tree, "-m", "unrelated")
            error = report_commit_error(record, unrelated, root=root)
            self.assertIsNotNone(error)
            self.assertIn("not an ancestor", error or "")
            error = report_commit_error(staged_record, unrelated, root=root)
            self.assertIn("must name its clean HEAD", error or "")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_git_readers_ignore_replacement_objects(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            tree = _test_git(root, "write-tree")
            replacement = _test_git(root, "commit-tree", tree, "-m", "replacement")
            _test_git(root, "replace", head, replacement)
            subject = git_output("show", "-s", "--format=%s", "HEAD", root=root)
            self.assertEqual(subject, "fixture\n")


class ProducedReportSectionContractTests(unittest.TestCase):
    """IMPL-02: produced reports carry live headings and their mandated tables."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_parser_rejects_prose_and_incomplete_tables_but_accepts_the_mandated_form(
        self,
    ) -> None:
        contract = PRODUCED_SECTION_CONTRACTS[0]
        columns = mandated_report_columns(
            contract.skill, contract.anchor, contract.heading
        )
        table = (
            f"| {' | '.join(columns)} |\n"
            f"|{'---|' * len(columns)}\n"
            f"| {' | '.join('value' for _ in columns)} |\n"
        )
        prose = f"The report discusses `{contract.heading}` but emits no section.\n\n{table}"
        heading_only = f"{contract.heading}\n\nNo table was recorded.\n"
        pipe_prose = f"{contract.heading}\n\nThis | is prose\nnot a delimiter\n"
        incomplete = f"{contract.heading}\n\n| {columns[0]} |\n|---|\n| value |\n"
        valid = f"{contract.heading}\n\n{table}"
        self.assertTrue(produced_section_violates(heading_only, contract))
        self.assertTrue(produced_section_violates(pipe_prose, contract))
        self.assertTrue(produced_section_violates(prose, contract))
        self.assertTrue(produced_section_violates(incomplete, contract))
        self.assertFalse(produced_section_violates(valid, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_empty_card_walk_is_legal_but_empty_verification_samples_are_not(
        self,
    ) -> None:
        """Only Card walk defines header+delimiter as the explicit zero-bullet form."""
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            empty = (
                f"{contract.heading}\n\n| {' | '.join(columns)} |\n"
                f"|{'---|' * len(columns)}\n"
            )
            with self.subTest(role=contract.role):
                self.assertEqual(
                    produced_section_violates(empty, contract),
                    contract.role == "verification",
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_mandatory_data_cell_rejects_raw_or_entity_blank_for_both_roles(
        self,
    ) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            for blank in RENDER_BLANK_CELL_FIXTURES:
                for blank_index in (*range(len(columns)), -1):
                    cells = ["value"] * len(columns)
                    if blank_index == -1:
                        cells = [blank] * len(columns)
                    else:
                        cells[blank_index] = blank
                    report = (
                        f"{contract.heading}\n\n| {' | '.join(columns)} |\n"
                        f"|{'---|' * len(columns)}\n"
                        f"| {' | '.join(cells)} |\n"
                    )
                    with self.subTest(
                        role=contract.role,
                        blank=blank,
                        blank_index=blank_index,
                    ):
                        self.assertTrue(produced_section_violates(report, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_indented_entity_blank_rows_are_seen_then_rejected_for_both_roles(
        self,
    ) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            cells = ["value"] * len(columns)
            cells[0] = "&ZeroWidthSpace;"
            report = (
                f"{contract.heading}\n\n"
                f"   | {' | '.join(columns)} |\n"
                f"   |{'---|' * len(columns)}\n"
                f"   | {' | '.join(cells)} |\n"
            )
            document = reader_visible_markdown(report)
            bounds = exact_h2_section_bounds(document.visible, contract.heading)
            self.assertIsNotNone(bounds)
            assert bounds is not None
            match = markdown_table_match(document, *bounds)
            with self.subTest(role=contract.role):
                self.assertIsNotNone(match)
                assert match is not None
                self.assertEqual(len(match.table.rows), 1)
                self.assertEqual(match.table.rows[0][0], "&ZeroWidthSpace;")
                self.assertIsNone(report_section_table(report, contract.heading))
                self.assertTrue(produced_section_violates(report, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_detached_fragments_fail_after_accepted_tables_for_both_roles_and_stage(
        self,
    ) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            header = f"| {' | '.join(columns)} |\n|{'---|' * len(columns)}\n"
            accepted = [("valid", header + f"| {' | '.join(columns)} |\n")]
            if contract.heading == "## Card walk":
                accepted.append(("empty", header))
            for first_shape, table in accepted:
                for width in (1, 2, len(columns), len(columns) + 1):
                    cells = " | ".join(f"value-{index}" for index in range(width))
                    row_forms = [("outer", f"| {cells} |")]
                    if width > 1:
                        row_forms.append(("no outer", cells))
                    for outer, raw_row in row_forms:
                        for indentation in range(4):
                            row = " " * indentation + raw_row
                            for (
                                barrier_name,
                                barrier,
                            ) in DETACHED_TABLE_BARRIER_FIXTURES:
                                report = (
                                    f"{contract.heading}\n\n{table}\n{barrier}{row}\n"
                                )
                                with self.subTest(
                                    role=contract.role,
                                    first=first_shape,
                                    width=width,
                                    outer=outer,
                                    indentation=indentation,
                                    barrier=barrier_name,
                                ):
                                    self.assertIsNone(
                                        report_section_table(report, contract.heading)
                                    )
                                    self.assertTrue(
                                        produced_section_violates(report, contract)
                                    )

            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                head = _init_test_git_repository(root)
                suffix = "impl" if contract.role == "implementation" else "verify"
                record = f"docs/impl-guides/staged-{suffix}-report-20990101-0000.md"
                if contract.role == "implementation":
                    accepted_table = header
                    barrier = "<!-- barrier -->\n"
                    detached = "   value-0 | value-1\n"
                else:
                    accepted_table = header + f"| {' | '.join(columns)} |\n"
                    barrier = "```text\nbarrier\n```\n"
                    detached = (
                        "| "
                        + " | ".join(
                            f"value-{index}" for index in range(len(columns) + 1)
                        )
                        + " |\n"
                    )
                report = f"{contract.heading}\n\n{accepted_table}\n{barrier}{detached}"
                path = root / record
                path.parent.mkdir(parents=True)
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)
                corpus = tracked_report_corpus(head, role=contract.pattern, root=root)
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(staged_role=contract.role):
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    self.assertTrue(produced_section_violates(post[0][1], contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_non_table_prose_after_produced_table_remains_legal(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            table = f"| {' | '.join(columns)} |\n|{'---|' * len(columns)}\n"
            if contract.role == "verification":
                table += f"| {' | '.join(columns)} |\n"
            report = (
                f"{contract.heading}\n\n{table}\n"
                "Ordinary explanatory prose remains legal.\n"
                "A literal `|` and an escaped \\| remain prose, not detached rows.\n"
                "An entity &#124; remains prose, and so does indented code:\n"
                "    code | stays code\n"
            )
            with self.subTest(role=contract.role):
                self.assertIsNotNone(report_section_table(report, contract.heading))
                self.assertFalse(produced_section_violates(report, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_one_to_six_backslashes_before_pipe_remain_produced_prose(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            columns = mandated_report_columns(
                contract.skill, contract.anchor, contract.heading
            )
            table = f"| {' | '.join(columns)} |\n|{'---|' * len(columns)}\n"
            if contract.role == "verification":
                table += f"| {' | '.join(columns)} |\n"
            for slash_count in range(1, 7):
                slashes = "\\" * slash_count
                prose = f"slash-run-{slash_count} {slashes}| remains prose."
                report = f"{contract.heading}\n\n{table}\n{prose}\n"
                with self.subTest(role=contract.role, slash_count=slash_count):
                    self.assertEqual(len(markdown_table_cells(prose)), 1)
                    self.assertIsNone(detached_table_row_cells(prose))
                    self.assertIsNotNone(report_section_table(report, contract.heading))
                    self.assertFalse(produced_section_violates(report, contract))

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_each_role_has_a_nonvacuous_clean_post_rule_corpus(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            with self.subTest(role=contract.role):
                corpus = tracked_report_corpus(
                    contract.corpus_boundary, role=contract.pattern
                )
                if corpus is None:
                    self.skipTest(f"{contract.role} structure boundary is unavailable")
                post, _ = corpus
                # The non-vacuity floor is ungated; see `sweeping_the_whole_corpus`.
                if sweeping_the_whole_corpus():
                    self.assertGreaterEqual(len(post), contract.post_floor)
                violations = {
                    record
                    for record, text in post
                    if produced_section_violates(text, contract)
                }
                self.assertEqual(violations, set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_pre_rule_reports_are_baseline_not_illegal_rewrite_targets(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            with self.subTest(role=contract.role):
                corpus = tracked_report_corpus(
                    contract.corpus_boundary, role=contract.pattern
                )
                if corpus is None:
                    self.skipTest(f"{contract.role} structure boundary is unavailable")
                post, pre = corpus
                self.assertGreaterEqual(len(pre), contract.pre_floor)
                violations = {
                    record
                    for record, text in pre
                    if produced_section_violates(text, contract)
                }
                self.assertGreaterEqual(len(violations), contract.pre_violation_floor)
                self.assertTrue(
                    all(
                        not produced_section_violates(text, contract)
                        for _record, text in post
                    )
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_implementation_boundary_is_the_commit_adding_the_latest_missing_section(
        self,
    ) -> None:
        contract = PRODUCED_SECTION_CONTRACTS[0]
        self.assertIsNotNone(
            git_output("merge-base", "--is-ancestor", contract.boundary, "HEAD")
        )
        at_boundary = paths_added_before(contract.boundary)
        before_parent = paths_added_before(f"{contract.boundary}^")
        if at_boundary is None or before_parent is None:
            self.skipTest("implementation structure boundary is unavailable")
        self.assertIn(
            IMPLEMENTATION_SECTION_BOUNDARY_WITNESS, at_boundary - before_parent
        )
        witness = (ROOT / IMPLEMENTATION_SECTION_BOUNDARY_WITNESS).read_text(
            encoding="utf-8"
        )
        self.assertTrue(produced_section_violates(witness, contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_verification_boundary_is_the_commit_introducing_its_template_section(
        self,
    ) -> None:
        contract = PRODUCED_SECTION_CONTRACTS[1]
        self.assertIsNotNone(
            git_output("merge-base", "--is-ancestor", contract.boundary, "HEAD")
        )
        current = git_output("show", f"{contract.boundary}:impl-verify/SKILL.md")
        parent = git_output("show", f"{contract.boundary}^:impl-verify/SKILL.md")
        if current is None or parent is None:
            self.skipTest("verification structure boundary is unavailable")
        header = "| Card | `A` | Sampled | Mutation (old → new) |"
        self.assertIn(contract.heading, current)
        self.assertIn(header, current)
        self.assertNotIn(contract.heading, parent)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_staged_reader_barriers_cannot_join_produced_report_rows(self) -> None:
        for contract in PRODUCED_SECTION_CONTRACTS:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                head = _init_test_git_repository(root)
                suffix = "impl" if contract.role == "implementation" else "verify"
                record = f"docs/impl-guides/staged-{suffix}-report-20990101-0000.md"
                path = root / record
                path.parent.mkdir(parents=True)
                columns = mandated_report_columns(
                    contract.skill, contract.anchor, contract.heading
                )
                header = f"| {' | '.join(columns)} |"
                delimiter = f"|{'---|' * len(columns)}"
                row = f"| {' | '.join('value' for _ in columns)} |"
                reports: dict[tuple[str, str], str] = {}
                for barrier_name, barrier in TABLE_BARRIER_FIXTURES:
                    for position in ("header/delimiter", "delimiter/row"):
                        if position == "header/delimiter":
                            table = f"{header}\n{barrier}{delimiter}\n{row}\n"
                        else:
                            table = f"{header}\n{delimiter}\n{barrier}{row}\n"
                        report = f"{contract.heading}\n\n{table}"
                        reports[(barrier_name, position)] = report
                        with self.subTest(
                            role=contract.role,
                            barrier=barrier_name,
                            position=position,
                        ):
                            self.assertTrue(produced_section_violates(report, contract))
                staged_case = (
                    ("HTML", "delimiter/row")
                    if contract.role == "implementation"
                    else ("pre", "header/delimiter")
                )
                report = reports[staged_case]
                path.write_text(report, encoding="utf-8")
                _test_git(root, "add", record)
                corpus = tracked_report_corpus(head, role=contract.pattern, root=root)
                self.assertIsNotNone(corpus)
                assert corpus is not None
                post, pre = corpus
                with self.subTest(role=contract.role, staged=staged_case):
                    self.assertEqual(pre, [])
                    self.assertEqual(post, [(record, report)])
                    self.assertTrue(produced_section_violates(post[0][1], contract))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_index_visible_uncommitted_reports_are_subjects_before_their_commit(
        self,
    ) -> None:
        texts = {
            "docs/impl-guides/staged-impl-report-20990101-0000.md": (
                "Prose mentions `## Card walk`, but there is no heading.\n"
            ),
            "docs/impl-guides/staged-verify-report-20990101-0000.md": (
                "## Falsifiability samples\n\nNo table.\n"
            ),
        }
        for contract in PRODUCED_SECTION_CONTRACTS:
            with self.subTest(role=contract.role):
                post, pre = partition_report_corpus(
                    list(texts),
                    set(),
                    prefix="docs/impl-guides/",
                    role=contract.pattern,
                    read_text=texts.get,
                )
                self.assertEqual(pre, [])
                self.assertEqual(len(post), 1)
                self.assertTrue(produced_section_violates(post[0][1], contract))


PROJECTION_FIELDS = durable_projection.PROJECTION_FIELDS


DELIVERY_REPORT_SKILLS = (
    "start-impl",
    "impl-verify",
    "outcome-review",
    "redo-code-review",
)


INDEPENDENT_REPORT_SKILLS = (
    "impl-verify",
    "outcome-review",
    "redo-code-review",
)


REPORT_TEMPLATE_LOCATORS = {
    "start-impl": ("# Implementation Report — {guide name}", "## Summary"),
    "impl-verify": ("# Implementation Verification Report", "## Verification moment"),
    "outcome-review": ("# Outcome Review — {source report name}", "## Review moment"),
    "redo-code-review": (
        "# Code Review — Full Audit v{N} (Delta)",
        "## Audit metadata",
    ),
}


def documented_projection_fields(text: str) -> tuple[str, ...]:
    """The projection schema the durable-evidence section documents, in written order.

    `()` when the section carries anything but exactly one `text` fence, which is itself
    a defect. Ordered, so a fence with the right members in the wrong order is a
    mismatch: the producer emits a tuple, not a set.
    """
    body = section_body(text, "## Durable evidence and compact projection")
    fences = re.findall(r"```text\n(.*?)\n```", body, re.DOTALL)
    if len(fences) != 1:
        return ()
    return tuple(line.strip() for line in fences[0].splitlines() if line.strip())


def projection_contract_defects(text: str) -> list[str]:
    body = section_body(text, "## Durable evidence and compact projection")
    fields = documented_projection_fields(text)
    defects: list[str] = []
    if fields != PROJECTION_FIELDS:
        defects.append("compact projection is not the exact eight-field schema")
    collapsed = " ".join(body.split())
    defects.extend(
        f"projection contract omits {fragment}"
        for fragment in (
            "complete immutable report or terminal ledger is authoritative",
            "every card/effect",
            "four independent cost dimensions",
            "literal `unavailable`",
            "saved, staged-role checked, committed, and digest-read",
            "cannot mint a lifecycle/terminal outcome",
            "Missing path/commit/digest",
            "falls back to the full output",
            "frozen v1 attestation",
            "runtime-cost-receipt-v1",
            "tools/durable_projection.py",
            "unique event",
            "manual, stale, invented, or unreconciled vector",
        )
        if fragment not in collapsed
    )
    return defects


def report_template_surface(skill: str, text: str) -> str:
    """Return the one fenced report template owned by a delivery skill."""
    anchor, heading = REPORT_TEMPLATE_LOCATORS[skill]
    matches = [
        block
        for block in re.findall(
            r"^```[^\n`]*\n(.*?)^```", text, re.MULTILINE | re.DOTALL
        )
        if anchor in block
    ]
    if len(matches) != 1:
        return ""
    return matches[0]


def report_metadata_surface(skill: str, text: str) -> str:
    """Return the exact metadata section inside one published report template."""

    _, heading = REPORT_TEMPLATE_LOCATORS[skill]
    template = report_template_surface(skill, text)
    if not template:
        return ""
    try:
        return section_body(template, heading)
    except ValueError:
        return ""


def report_metadata_row(metadata: str, label: str) -> str:
    """Return one report-metadata row plus its indented continuation lines."""
    match = re.search(
        rf"^- \*\*{re.escape(label)}:\*\*.*(?:\n  .*)*",
        metadata,
        re.MULTILINE,
    )
    return match.group(0) if match else ""


def selective_verification_contract_defects(text: str) -> list[str]:
    template = report_template_surface("impl-verify", text)
    try:
        rows = section_body(template, "## Card verification")
        chain = section_body(template, "## Verification chain")
    except ValueError:
        return ["selective verification report sections missing"]
    collapsed_rows = " ".join(rows.split())
    collapsed_chain = " ".join(chain.split())
    collapsed_text = " ".join(text.split())
    requirements = (
        (collapsed_rows, "Use exactly one row per guide card"),
        (collapsed_rows, "`not checked`, `blocked`"),
        (
            collapsed_rows,
            "Detailed prose below exists only for a re-measured card, a regression, or an emitted new target `IV-nn`",
        ),
        (
            collapsed_rows,
            "Detailed sections never replace or authorize omission of a compact row",
        ),
        (
            collapsed_chain,
            "later not checked rows do not subtract",
        ),
        (
            collapsed_text,
            "Every other guide card gets an explicit `not checked` row",
        ),
        (
            collapsed_text,
            "a later `not checked` abstention never erases an earlier closure",
        ),
    )
    return [
        f"selective verification contract omits {fragment}"
        for surface, fragment in requirements
        if fragment not in surface
    ]


def routing_evidence_contract_defects(skills: dict[str, str]) -> list[str]:
    defects: list[str] = []
    for skill in DELIVERY_REPORT_SKILLS:
        text = skills.get(skill, "")
        metadata = report_metadata_surface(skill, text)
        if not metadata:
            defects.append(f"{skill} report metadata surface missing or ambiguous")
        routing_receipt = report_metadata_row(metadata, "Routing receipt")
        defects.extend(
            f"{skill} report metadata omits {fragment}"
            for fragment in (
                "**Routing receipt:**",
                "route/authority/capability",
                "expected base",
                "started HEAD",
                "workspace",
                "fallback/escalation",
            )
            if fragment not in routing_receipt
        )
        cost_vector = report_metadata_row(metadata, "Cost vector")
        defects.extend(
            f"{skill} report metadata omits {fragment}"
            for fragment in (
                "**Cost vector:**",
                "wall clock",
                "coordination",
                "`unavailable`",
                "prompt/context byte",
            )
            if fragment not in cost_vector
        )
        defects.extend(
            f"{skill} omits {fragment}"
            for fragment in (
                "eight-field compact",
                "references/review-lifecycle.md",
            )
            if fragment not in text
        )
    for skill in INDEPENDENT_REPORT_SKILLS:
        text = skills.get(skill, "")
        metadata = report_metadata_surface(skill, text)
        defects.extend(
            f"{skill} report metadata omits {fragment}"
            for fragment in (
                "**Protected admission:**",
                "complete recomputed",
                "execution/verdict owners",
            )
            if fragment not in metadata
        )
    return defects


class CycleCostAndProjectionTests(unittest.TestCase):
    """B6: durable evidence is lossless; compact output is only a locator."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        cls.impl_verify = (ROOT / "impl-verify" / "SKILL.md").read_text(
            encoding="utf-8"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_durable_and_compact_projection_contract_is_exact(self) -> None:
        self.assertEqual(projection_contract_defects(self.lifecycle), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_documented_fence_is_the_producer_field_tuple_in_order(self) -> None:
        # IMPL-63: the direct comparison, so the failure names the field rather than
        # only "not the exact eight-field schema". Ordered on purpose — a fence with
        # the right members in the wrong order is a divergence from what is emitted.
        self.assertEqual(
            documented_projection_fields(self.lifecycle),
            durable_projection.PROJECTION_FIELDS,
            "`references/review-lifecycle.md`'s documented compact projection and "
            "`tools/durable_projection.PROJECTION_FIELDS` have diverged",
        )
        self.assertIs(PROJECTION_FIELDS, durable_projection.PROJECTION_FIELDS)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_renaming_or_reordering_a_producer_field_reddens_and_names_it(self) -> None:
        # Renaming `cost_vector` in the producer, and reordering the documented fence
        # without reordering the producer, are the two divergences the hand-typed twin
        # could not see. Both must fail, and the rename must name the field.
        documented = documented_projection_fields(self.lifecycle)
        renamed = tuple(
            "runtime_cost" if field == "cost_vector" else field for field in documented
        )
        self.assertNotEqual(renamed, documented)
        with self.assertRaises(AssertionError) as rename:
            self.assertEqual(documented, renamed)
        self.assertIn("cost_vector", str(rename.exception))
        with patch.object(sys.modules[__name__], "PROJECTION_FIELDS", renamed):
            self.assertNotEqual(projection_contract_defects(self.lifecycle), [])
        reordered = (documented[1], documented[0], *documented[2:])
        with patch.object(sys.modules[__name__], "PROJECTION_FIELDS", reordered):
            self.assertNotEqual(projection_contract_defects(self.lifecycle), [])
            self.assertEqual(sorted(reordered), sorted(documented))
        # A ninth producer field the document does not carry is the same divergence.
        with patch.object(
            sys.modules[__name__], "PROJECTION_FIELDS", (*documented, "ninth_field")
        ):
            self.assertNotEqual(projection_contract_defects(self.lifecycle), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_projection_stays_presentation_only_for_the_lifecycle_guard(
        self,
    ) -> None:
        # The binding above must not turn a projection into lifecycle authority:
        # `finding_guard.py` imports nothing from the producer, asserted directly.
        guard = (ROOT / "references" / "finding_guard.py").read_text(encoding="utf-8")
        self.assertNotIn("durable_projection", guard)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_projection_field_and_authority_boundary_is_load_bearing(
        self,
    ) -> None:
        for field in PROJECTION_FIELDS:
            with self.subTest(field=field):
                mutated = self.lifecycle.replace(f"\n{field}\n", "\n", 1)
                self.assertNotEqual(projection_contract_defects(mutated), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_compact_cost_projection_is_code_owned_and_refusal_preserves_full_evidence(
        self,
    ) -> None:
        for fragment in (
            "runtime-cost-receipt-v1",
            "tools/durable_projection.py",
            "unique event",
            "manual, stale, invented, or unreconciled vector",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.lifecycle)
                self.assertNotEqual(
                    projection_contract_defects(
                        self.lifecycle.replace(fragment, "", 1)
                    ),
                    [],
                )
        for old, new in (
            (
                "cannot mint a lifecycle/terminal outcome",
                "may mint a lifecycle/terminal outcome",
            ),
            ("falls back to\nthe full output", "emits a partial projection"),
            ("committed, and\ndigest-read", "uncommitted, and\ndigest-unread"),
        ):
            with self.subTest(mutation=old):
                self.assertEqual(self.lifecycle.count(old), 1)
                self.assertNotEqual(
                    projection_contract_defects(self.lifecycle.replace(old, new, 1)),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_selective_reports_keep_every_card_and_cumulative_closure(self) -> None:
        self.assertEqual(selective_verification_contract_defects(self.impl_verify), [])
        for old, new in (
            (
                "Use exactly one row per guide card.",
                "A selective report may omit every not-checked card row.",
            ),
            (
                "Detailed prose below exists only for a re-measured card, a regression, or\n"
                "an emitted new target `IV-nn`",
                "Detailed prose repeats every unchanged card",
            ),
            (
                "later not checked rows do not subtract",
                "not checked rows erase prior closure",
            ),
            (
                "Every other guide card gets an explicit `not checked` row",
                "Every other guide card may be omitted",
            ),
        ):
            with self.subTest(mutation=old):
                self.assertEqual(self.impl_verify.count(old), 1)
                self.assertNotEqual(
                    selective_verification_contract_defects(
                        self.impl_verify.replace(old, new, 1)
                    ),
                    [],
                )


class RoutingEvidenceContractTests(unittest.TestCase):
    """B6: every durable delivery report retains independent routing and costs."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.skills = {
            name: (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
            for name in DELIVERY_REPORT_SKILLS
        }

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_delivery_report_template_keeps_routing_and_cost_evidence(
        self,
    ) -> None:
        self.assertEqual(routing_evidence_contract_defects(self.skills), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_each_report_surface_is_independently_mutation_sensitive(self) -> None:
        for skill in DELIVERY_REPORT_SKILLS:
            for fragment in ("**Routing receipt:**", "**Cost vector:**"):
                with self.subTest(skill=skill, fragment=fragment):
                    mutated = dict(self.skills)
                    mutated[skill] = mutated[skill].replace(fragment, "**Summary:**", 1)
                    defects = routing_evidence_contract_defects(mutated)
                    self.assertTrue(
                        any(defect.startswith(f"{skill} report") for defect in defects),
                        defects,
                    )
        for skill in INDEPENDENT_REPORT_SKILLS:
            with self.subTest(skill=skill, fragment="protected admission"):
                mutated = dict(self.skills)
                mutated[skill] = mutated[skill].replace(
                    "- **Protected admission:** {complete recomputed",
                    "- **Admission omitted:** {complete recomputed",
                    1,
                )
                defects = routing_evidence_contract_defects(mutated)
                self.assertTrue(
                    any(defect.startswith(f"{skill} report") for defect in defects),
                    defects,
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_expected_base_started_head_and_workspace_are_distinct_fields(self) -> None:
        receipt_fields = "expected base; started HEAD; workspace"
        omissions = {
            "expected base": "base omitted",
            "started HEAD": "head omitted",
            "workspace": "checkout omitted",
        }
        for skill in DELIVERY_REPORT_SKILLS:
            self.assertEqual(self.skills[skill].count(receipt_fields), 1)
            for field, omission in omissions.items():
                with self.subTest(skill=skill, field=field):
                    mutated = dict(self.skills)
                    mutated[skill] = mutated[skill].replace(
                        receipt_fields,
                        receipt_fields.replace(field, omission),
                        1,
                    )
                    defects = routing_evidence_contract_defects(mutated)
                    self.assertIn(f"{skill} report metadata omits {field}", defects)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_moving_a_durable_row_to_an_inert_comment_does_not_preserve_it(
        self,
    ) -> None:
        for skill in DELIVERY_REPORT_SKILLS:
            with self.subTest(skill=skill):
                mutated = dict(self.skills)
                mutated[skill] = mutated[skill].replace(
                    "**Routing receipt:**", "**Routing omitted from report:**", 1
                )
                mutated[skill] += "\n<!-- inert token: **Routing receipt:** -->\n"
                defects = routing_evidence_contract_defects(mutated)
                self.assertIn(
                    f"{skill} report metadata omits **Routing receipt:**", defects
                )


COST_VECTOR_CORPUS_FLOOR = 233


COST_VECTOR_PRE_BOUNDARY_CARRIER_FLOOR = 16


COST_VECTOR_EXCEPTIONS: dict[str, dict[str, str]] = {}


COST_VECTOR_READING_COMMAND = (
    "python3 -c \"import sys; sys.path.insert(0, '.'); from "
    "tests.test_report_content_contract import cost_vector_reading; "
    'print(cost_vector_reading())"'
)


class CostVectorStatesItsNumberTests(unittest.TestCase):
    """`IMPL-11`: the `Cost vector` rule, enforced against what a report says.

    See the module comment above `COST_VECTOR_RULE_COMMIT` for the subject set, the
    boundary, the exclusion, and why the floors sit where they do.
    """

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]], int]:
        """Post- and pre-boundary carriers as `(path, field)`, plus the pre corpus size.

        The third value is the size of the *unfiltered* pre-boundary role corpus, which
        is what distinguishes "the inventory went dark" from "no report carries the
        field any more". Two failures with two different repairs read identically
        without it.
        """
        corpus = tracked_report_corpus(
            COST_VECTOR_RULE_COMMIT,
            prefix="docs/",
            role=COST_REPORT_ROLE_NAME,
            subtree="docs",
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {COST_VECTOR_RULE_COMMIT} does not resolve "
                "here; the pre-boundary boundary cannot be derived"
            )
        post: list[tuple[str, str]] = []
        pre: list[tuple[str, str]] = []
        for source, target in zip(corpus, (post, pre), strict=True):
            for record, text in source:
                if record.startswith(D2_FIXTURE_PREFIX):
                    continue
                field = cost_vector_field(text)
                if field is not None:
                    target.append((record, field))
        return post, pre, len(corpus[1])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_subject_derivation_is_still_reading_the_corpus(self) -> None:
        _, pre, pre_corpus = self.reports()
        self.assertGreaterEqual(
            pre_corpus,
            COST_VECTOR_CORPUS_FLOOR,
            f"the role sweep found {pre_corpus} pre-boundary report(s), below the "
            f"{COST_VECTOR_CORPUS_FLOOR} measured — the report naming convention or "
            "the ancestry derivation has moved and this guard is reading nothing",
        )
        self.assertGreaterEqual(
            len(pre),
            COST_VECTOR_PRE_BOUNDARY_CARRIER_FLOOR,
            f"only {len(pre)} pre-boundary report(s) carry a `Cost vector` field "
            f"bullet, below the {COST_VECTOR_PRE_BOUNDARY_CARRIER_FLOOR} measured — "
            "the field parser is matching less than it did and the check below would "
            "run on air",
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_boundary_report_states_its_prompt_context_number(self) -> None:
        post, _, _ = self.reports()
        for record, field in post:
            waiver = COST_VECTOR_EXCEPTIONS.get(record)
            with self.subTest(report=record):
                if waiver is not None and field == waiver["field"]:
                    continue
                defect = cost_vector_defect(field)
                self.assertIsNone(
                    defect,
                    f"{record}: the `Cost vector` field {defect} ({field[:220]})",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_recorded_exception_still_names_a_live_defect(self) -> None:
        # Probe the constant against the corpus, not merely alongside it. Asserted as a
        # bijection rather than iterated, because a loop over a constant runs zero times
        # on an emptied constant and passes — CLAUDE.md's recorded way to defang this
        # shape silently. Today both sides are empty and the bijection holds trivially;
        # the day a post-boundary report needs a waiver, both directions bite.
        post, _, _ = self.reports()
        fields = dict(post)
        justified = {
            record for record, field in post if cost_vector_defect(field) is not None
        }
        self.assertEqual(
            sorted(set(COST_VECTOR_EXCEPTIONS) - justified),
            [],
            "a recorded exception the corpus no longer justifies: its report is "
            "compliant, missing, renamed, or outside the post-boundary subject set. "
            "Remove the COST_VECTOR_EXCEPTIONS entry",
        )
        self.assertEqual(
            sorted(justified - set(COST_VECTOR_EXCEPTIONS)),
            [],
            "a committed report's `Cost vector` states no prompt/context number and no "
            "exception records it; state the number before the report is committed, or "
            "record it with the finding that carries it forward",
        )
        for record, waiver in COST_VECTOR_EXCEPTIONS.items():
            with self.subTest(report=record):
                self.assertTrue(
                    waiver["field"].strip(), f"{record}: blank waiver field"
                )
                self.assertEqual(
                    fields[record],
                    waiver["field"],
                    f"{record}: the waiver's recorded field is not the field the "
                    "report now carries — an exact equality, so any edit at all "
                    "retires the waiver rather than widening it",
                )
                self.assertTrue(waiver["reason"].strip(), f"{record}: no reason given")
                finding_path, finding_id = waiver_finding_reference(
                    self, record, waiver["finding"]
                )
                assert_finding_identified_uniquely(
                    self, record, finding_path, finding_id
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pinned_d2_fixture_is_excluded_and_does_not_deadlock_the_sweep(
        self,
    ) -> None:
        # The exclusion is a real property of a real file, so it is asserted rather than
        # trusted: the fixture is named like an implementation report, is in the role
        # corpus, carries the field, and states no number. If it ever stops being all
        # four the exclusion has become dead code and should go, and this says so.
        corpus = tracked_report_corpus(
            COST_VECTOR_RULE_COMMIT,
            prefix="docs/",
            role=COST_REPORT_ROLE_NAME,
            subtree="docs",
        )
        if corpus is None:
            self.skipTest(f"{COST_VECTOR_RULE_COMMIT} does not resolve here")
        fixtures = {
            record: text
            for source in corpus
            for record, text in source
            if record.startswith(D2_FIXTURE_PREFIX)
        }
        self.assertTrue(
            fixtures,
            "no D2 fixture is in the role corpus any more; the exclusion in "
            "`reports` is now dead code and should be removed with this test",
        )
        for record, text in fixtures.items():
            with self.subTest(fixture=record):
                field = cost_vector_field(text)
                self.assertIsNotNone(
                    field, f"{record}: carries no `Cost vector` field to exclude"
                )
                assert field is not None
                self.assertIsNotNone(
                    cost_vector_defect(field),
                    f"{record}: now states its prompt/context number, so it no longer "
                    "needs excluding — drop it from the exclusion",
                )
        post, pre, _ = self.reports()
        self.assertFalse(
            [
                record
                for record, _ in post + pre
                if record.startswith(D2_FIXTURE_PREFIX)
            ],
            "the D2 fixture reached the subject set; the sweep will deadlock against a "
            "byte-pinned fixture that cannot legally be edited",
        )


class CostVectorPredicateTests(unittest.TestCase):
    """`IMPL-11`: the predicate, exercised on synthetic reports.

    The corpus check above cannot demonstrate the rule today — the post-boundary subject
    set is empty at this commit — so these are what make the rule non-vacuous rather
    than a guard waiting for its first subject. Each case is a whole synthetic report,
    not a bare string, so the field reader is exercised too.
    """

    @staticmethod
    def field(cost_vector: str) -> str | None:
        return cost_vector_field(
            "# Implementation report\n"
            "\n"
            "- **Routing receipt:** route/authority/capability recorded.\n"
            f"- **Cost vector:** {cost_vector}\n"
            "- **Reasoning tier applied:** standard → Sonnet 5 at `xhigh`.\n"
            "\n"
            "## Card results\n"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_field_stating_a_byte_number_is_clean(self) -> None:
        field = self.field(
            "tokens `unavailable`; money `unavailable`; wall clock 61 s; coordination "
            "0 launches. Prompt/context bytes: `review` 139,252 B against a 154,000 B "
            "ceiling."
        )
        assert field is not None
        self.assertIsNone(cost_vector_defect(field))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_field_naming_a_file_instead_of_a_number_is_a_defect(self) -> None:
        # The measured defect, in the wording the round actually committed: it names the
        # fixture holding the count and declines to read it.
        field = self.field(
            "tokens `unavailable`; money `unavailable`; wall clock 809.068 s. "
            "Prompt/context bytes remain separated in "
            "`tests/fixtures/skill-behaviour/context-budget.json`; no scalar score was "
            "calculated."
        )
        assert field is not None
        defect = cost_vector_defect(field)
        self.assertIsNotNone(defect)
        assert defect is not None
        self.assertIn("never by naming the file that holds it", defect)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_field_omitting_the_dimension_entirely_is_a_defect(self) -> None:
        field = self.field(
            "tokens unavailable; money unavailable; wall clock not measured; "
            "coordination 0"
        )
        assert field is not None
        self.assertEqual(
            cost_vector_defect(field), "names no prompt/context byte dimension at all"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_round_reaching_no_mandatory_family_discharges_without_a_number(
        self,
    ) -> None:
        field = self.field(
            "tokens `unavailable`; money `unavailable`. Prompt/context bytes: this "
            "round writes only this report, which the live derivation reports as "
            "reaching **no** mandatory invocation-path family, so no ceiling moves."
        )
        assert field is not None
        self.assertIsNone(cost_vector_defect(field))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_count_that_carries_no_byte_unit_does_not_discharge(self) -> None:
        # A `Cost vector` is full of numbers that are not byte counts. Discharging on a
        # bare digit would let "2 retries" answer a question about context size.
        field = self.field(
            "tokens `unavailable`; wall clock 61 s; coordination 2 retries. "
            "Prompt/context bytes: see the budget fixture."
        )
        assert field is not None
        self.assertIsNotNone(cost_vector_defect(field))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_byte_figure_before_the_dimension_does_not_discharge_it(self) -> None:
        # The discharge is read from the dimension onward, so a byte figure quoted for
        # another purpose earlier in the row cannot answer a dimension left open later.
        field = self.field(
            "wall clock 61 s; a 74,513 B fixture was reviewed. Prompt/context bytes: "
            "not measured."
        )
        assert field is not None
        self.assertIsNotNone(cost_vector_defect(field))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_field_is_read_across_the_wrapped_lines_of_one_bullet(self) -> None:
        # Reports wrap this field over several lines; a line-at-a-time read would see
        # the lead-in only and call every wrapped report defective.
        field = cost_vector_field(
            "- **Cost vector:** tokens `unavailable`; money `unavailable`;\n"
            "  wall clock 61 s; coordination 0 launches. Prompt/context bytes:\n"
            "  `delivery` 149,190 B against a 165,000 B ceiling.\n"
            "- **Reasoning tier applied:** standard.\n"
        )
        assert field is not None
        self.assertIn("149,190 B", field)
        self.assertIsNone(cost_vector_defect(field))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_dimension_is_matched_whatever_its_case_or_number(self) -> None:
        # The recorded `Read how` swept case-sensitively for `prompt/context byte`,
        # while every delivered report writes `Prompt/context bytes`. Both spellings
        # are the same dimension, and the reading has to say so.
        for label in ("Prompt/context bytes", "prompt/context byte"):
            with self.subTest(label=label):
                field = self.field(f"wall clock 61 s. {label}: `delivery` 149,190 B.")
                assert field is not None
                self.assertIsNone(cost_vector_defect(field))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_report_only_quoting_the_field_in_a_table_carries_no_field(self) -> None:
        # The finding report and this package's guide both do exactly this. A whole-file
        # substring sweep counts them as carriers; reading the bullet does not.
        self.assertIsNone(
            cost_vector_field(
                "## Findings\n"
                "\n"
                "| ID | What |\n"
                "|---|---|\n"
                "| OP-05 | The **Cost vector:** row omits `prompt/context byte`. |\n"
            )
        )


class CostVectorReadingTests(unittest.TestCase):
    """`IMPL-03`: the reading re-emitted for `…-1400.md#EFF-03`, run as published.

    The predicate's own three demonstrations live in `CostVectorPredicateTests` above —
    the capitalised and lower-case labels both pass, a report that only quotes the
    dimension in a table carries no field at all, and a bullet naming the dimension
    without a number is a defect. What is left to this class is the published spelling:
    that the documented command runs verbatim and that what it prints is what the
    function returns, because a recipe nobody executes is exactly the defect `EFF-03`
    measured.
    """

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_reading_finds_no_defective_carrier_on_the_current_tree(self) -> None:
        reading = cost_vector_reading()
        if reading.startswith("unavailable"):
            self.skipTest(reading)
        # `0 of 0` would be the recorded recipe's failure wearing new clothes, so the
        # denominator is asserted non-zero rather than merely present.
        self.assertRegex(reading, r"^0 of [1-9]\d* post-boundary ")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_underivable_corpus_reads_unavailable_and_never_zero(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            reading = cost_vector_reading(root=Path(raw))
        self.assertTrue(
            reading.startswith("unavailable"),
            f"a tree with no corpus at all reported {reading!r} as a measurement",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_documented_command_prints_exactly_what_the_reading_returns(
        self,
    ) -> None:
        argv = shlex.split(COST_VECTOR_READING_COMMAND)
        self.assertEqual(argv[0], "python3")
        # The published spelling names `python3`; the run uses this interpreter, so the
        # assertion is about the command and not about which Python a PATH resolves.
        completed = subprocess.run(
            [sys.executable, *argv[1:]],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            completed.returncode,
            0,
            f"the documented command failed: {completed.stderr}",
        )
        self.assertEqual(completed.stdout.strip(), cost_vector_reading())


REPORTED_ARTIFACT_RULE_COMMIT = (
    # IV-02 (`…-1410-verify-report-20260906-1707.md`), repaired in round 11: this
    # class's sweep was declared `WHOLE_TREE_SCOPE` although its subject is
    # `tracked_report_corpus(...)`, a set of live tracked paths — so the staged gate
    # never ran it and the boundary could never be "the first commit at which the
    # staged gate ran this reader over every new artifact of its role". The sweep is
    # now `CORPUS_SWEEP_SCOPE`, so that commit exists from this repair onward and the
    # boundary is the commit this repair was written against: `8de4a48`, round 10's
    # verification commit. Every implementation report committed at or before it is
    # pre-rule; every one committed or staged after it goes through the staged gate
    # that now runs this class. Moving the boundary from `b75bee0` re-classifies 23
    # committed implementation reports into the pre-rule set — measured at `8de4a48`,
    # none of them violates this rule, so the move buys the boundary its meaning and
    # strands no live offender.
    "8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21"
)


PRE_RULE_REPORTED_ARTIFACT_REPORT_FLOOR = 135


PRE_RULE_REPORTED_ARTIFACT_VIOLATION_FLOOR = 3


GUIDE_CARD_HEADING = re.compile(r"^### (?P<card>IMPL-[0-9A-Za-z]+)\b")


GUIDE_SUBHEADING = re.compile(r"^#### +(?P<heading>\S.*?)\s*$")


NUMBERED_STEP = re.compile(r"^(?P<number>\d+)\. +(?P<body>\S.*)$")


REQUIRED_REPORT_ARTIFACT = re.compile(
    r"(?i)\b(?P<artifact>[a-z][a-z-]{2,})\s+(?:in|into)\s+the\s+implementation report\b"
)


CONDITIONAL_GUIDE_STEP = re.compile(r"(?i)^(?:if|unless|when)\b")


NON_ARTIFACT_WORDS = frozenset(
    {
        "and",
        "are",
        "but",
        "each",
        "every",
        "her",
        "his",
        "include",
        "its",
        "keep",
        "leave",
        "name",
        "note",
        "put",
        "record",
        "report",
        "say",
        "show",
        "state",
        "write",
        "not",
        "one",
        "only",
        "recorded",
        "reported",
        "said",
        "that",
        "them",
        "these",
        "they",
        "this",
        "those",
        "was",
        "were",
        "which",
        "who",
    }
)


DEVIATIONS_HEADING = "## Deviations from plan"


GUIDE_FINDING_COVERAGE_RULE_COMMIT = (
    # OP-05 (`…-2230-round-25-package.md`): the guide committed here is the last
    # pre-rule guide. Every guide added to the index after this commit is read by
    # the staged `corpus-sweep` gate before it can become another immutable guide.
    "29ffd1dc31f33fb0260b31f64227bd8ca5e75cfe"
)


GUIDE_DOCUMENT_ROLE = re.compile(
    r"^docs/(?:plumbrule/)?impl-guides/[^/]+-impl-guide-\d{8}-\d{4}\.md$"
)


GUIDE_FINDING_COVERAGE_BOUNDARY_GUIDE = (
    "docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-"
    "20260908-2245.md"
)


LIFECYCLE_ARTIFACT_ROLE = re.compile(
    r"^docs/(?:plumbrule/)?(?:audits|impl-guides)/.+\.md$"
)


GUIDE_SEVERITY_FILTER_FIELD = re.compile(
    r"^\*\*Severity filter:\*\*\s*(?P<value>.*?)\s*$", re.IGNORECASE
)


GUIDE_ARTIFACT_PATH = re.compile(rf"{GUARD.ARTIFACT_PATH_PART}[^`\s,;|)]+?\.md")


GUIDE_SEVERITY_RANK = MappingProxyType({"critical": 0, "medium": 1, "low": 2})


DELIBERATE_OMISSION_LEAD = (
    "**Deliberately not carded here, and named so the absence is not read as "
    "completion.**"
)


GUIDE_FINDING_REF_PATTERN = (
    rf"{GUARD.ARTIFACT_PATH_PART}[^`\s,;|)]+\.md#{GUARD.FINDING_TOKEN}"
)


GUIDE_REF_BY_CARD = re.compile(
    rf"`?(?P<ref>{GUIDE_FINDING_REF_PATTERN})`?\s+by\s+"
    r"`?(?P<card>IMPL-[0-9A-Za-z]+)`?(?=\s*(?:[,.;]|$|\band\b))",
    re.IGNORECASE,
)


GUIDE_LEGACY_CLOSURE_LIST = re.compile(
    r"\b(?:refs?|findings?)\s+(?:are|is)\s+closed\s+by\s+cards?\b",
    re.IGNORECASE,
)


GUIDE_REF_CLOSED_BY_CARD = re.compile(
    rf"`?(?P<ref>{GUIDE_FINDING_REF_PATTERN})`?\s+"
    r"(?:(?:is|was|will be|must be)\s+)?closed\s+by\s+"
    r"`?(?P<card>IMPL-[0-9A-Za-z]+)`?",
    re.IGNORECASE,
)


GUIDE_CARD_CLOSES_REF = re.compile(
    r"`?(?P<card>IMPL-[0-9A-Za-z]+)`?\s+"
    r"(?:(?:will|must)\s+)?clos(?:e|es|ed)\s+"
    rf"`?(?P<ref>{GUIDE_FINDING_REF_PATTERN})`?",
    re.IGNORECASE,
)


GUIDE_THIS_CARD_CLOSES_REF = re.compile(
    rf"\bthis(?:\s+card)?(?:\s+also)?\s+"
    rf"(?:(?:will|must)\s+)?clos(?:e|es|ed)\s+"
    rf"`?(?P<ref>{GUIDE_FINDING_REF_PATTERN})`?",
    re.IGNORECASE,
)


GUIDE_REF_CLOSED_BY_THIS_CARD = re.compile(
    rf"`?(?P<ref>{GUIDE_FINDING_REF_PATTERN})`?\s+"
    r"(?:is|was|will be|must be)\s+closed\s+by\s+this\s+card\b",
    re.IGNORECASE,
)


def guide_card_section_lines(guide_text: str, card: str, heading: str) -> list[str]:
    """The body lines of one guide card's `#### {heading}` section.

    One extractor for both readers below (IMPL-55's `#### What to do` and IMPL-56's
    `#### Definition of Done`): a card block runs from its own `### IMPL-nn` heading to
    the next card or document section, and a subsection runs to the next `####`.
    """
    lines = reader_visible_markdown(guide_text).visible
    starts = [
        index
        for index, line in enumerate(lines)
        if (match := GUIDE_CARD_HEADING.match(line)) and match.group("card") == card
    ]
    if len(starts) != 1:
        return []
    start = starts[0]
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if GUIDE_CARD_HEADING.match(lines[index]) or lines[index].startswith("## ")
        ),
        len(lines),
    )
    card_lines = lines[start:end]
    heads = [
        index
        for index, line in enumerate(card_lines)
        if (match := GUIDE_SUBHEADING.match(line))
        and match.group("heading").lower() == heading.lower()
    ]
    if len(heads) != 1:
        return []
    head = heads[0]
    stop = next(
        (
            index
            for index in range(head + 1, len(card_lines))
            if GUIDE_SUBHEADING.match(card_lines[index])
        ),
        len(card_lines),
    )
    return list(card_lines[head + 1 : stop])


def guide_card_what_to_do(guide_text: str, card: str) -> list[tuple[int, str]]:
    """`(step number, step text)` for one guide card's `#### What to do` steps.

    An unnumbered section is one step, so a card that states its instruction as a
    paragraph is not silently exempt from the rule.
    """
    body = guide_card_section_lines(guide_text, card, "what to do")
    steps: list[tuple[int, list[str]]] = []
    for line in body:
        if match := NUMBERED_STEP.match(line):
            steps.append((int(match.group("number")), [match.group("body")]))
        elif steps and line.strip():
            steps[-1][1].append(line.strip())
    if steps:
        return [(number, " ".join(parts)) for number, parts in steps]
    joined = " ".join(line.strip() for line in body if line.strip())
    return [(1, joined)] if joined else []


def required_report_artifacts(step: str) -> list[str]:
    """Every artifact a `What to do` step orders into the implementation report."""
    normalized = " ".join(step.split())
    artifacts: list[str] = []
    for match in REQUIRED_REPORT_ARTIFACT.finditer(normalized):
        sentence_prefix = re.split(r"(?<=[.!?])\s+", normalized[: match.start()])[-1]
        if CONDITIONAL_GUIDE_STEP.match(sentence_prefix):
            continue
        artifact = match.group("artifact").lower()
        if artifact not in NON_ARTIFACT_WORDS and artifact not in artifacts:
            artifacts.append(artifact)
    return artifacts


def _report_halves(text: str) -> tuple[str, str]:
    """The report's reader-visible text outside and inside `## Deviations from plan`."""
    lines = reader_visible_markdown(text).visible
    outside: list[str] = []
    inside: list[str] = []
    target = outside
    for line in lines:
        if line.strip() == DEVIATIONS_HEADING:
            target = inside
            continue
        if line.startswith("## "):
            target = outside
        target.append(line)
    return "\n".join(outside), "\n".join(inside)


def reported_artifact_errors(text: str, *, guides: Mapping[str, str]) -> list[str]:
    """One error per card/step whose required report artifact is neither carried nor
    recorded as a deviation.

    Presence, not a fixed heading, is the condition: the artifact counts wherever the
    report names it outside `## Deviations from plan`. The two halves are disjoint on
    purpose — a deviation entry naming the artifact would otherwise satisfy the presence
    test it exists to substitute for.
    """
    outside, inside = _report_halves(text)
    errors: list[str] = []
    for line in reader_visible_markdown(text).visible:
        if not CARD_RESULTS_ROW.match(line):
            continue
        ref = line.strip("| ").split("`")[1]
        guide_path, _, card = ref.partition("#")
        guide_text = guides.get(guide_path)
        if guide_text is None:
            continue
        for number, step in guide_card_what_to_do(guide_text, card):
            for artifact in required_report_artifacts(step):
                word = re.compile(rf"(?i)\b{re.escape(artifact)}s?\b")
                if word.search(outside):
                    continue
                if any(
                    card in entry and word.search(entry)
                    for entry in inside.splitlines()
                ):
                    continue
                errors.append(
                    f"{ref} step {number} requires `{artifact}` in the "
                    f"implementation report, which the report neither carries nor "
                    f"names in `{DEVIATIONS_HEADING}`"
                )
    return errors


def tracked_guide_texts(*, root: Path = ROOT) -> dict[str, str]:
    """Every tracked guide's text, keyed by its repository-relative path."""
    records = tracked_markdown_records()
    if records is None:
        return {}
    return {
        record: (root / record).read_text(encoding="utf-8")
        for record in records
        if record.startswith("docs/impl-guides/") and (root / record).is_file()
    }


def _canonical_finding_ref(ref: str) -> str:
    """One lifecycle finding identity under either physical artifact root."""
    path, separator, finding = ref.rpartition("#")
    if not separator:
        return ref
    return f"{GUARD._canonical_artifact_path(path)}#{finding}"


def _guide_source_structure(
    text: str,
) -> tuple[set[str], dict[str, set[str]], list[str]]:
    """Guide-level source reports and each card's canonical, soft-wrapped refs."""
    lines = reader_visible_markdown(text).visible
    header_end = next(
        (
            index
            for index, line in enumerate(lines)
            if GUIDE_CARD_HEADING.match(line) or line.startswith("## ")
        ),
        len(lines),
    )
    header_groups = GUARD._card_source_groups(list(lines[:header_end]))
    source_reports: set[str] = set()
    source_errors: list[str] = []
    if not header_groups:
        source_errors.append(
            "guide carries no reader-visible guide-level `**Source:**`"
        )
    for group in header_groups:
        paths = [match.group(0) for match in GUIDE_ARTIFACT_PATH.finditer(group)]
        if not paths:
            source_errors.append(
                "guide-level `**Source:**` names no exact lifecycle report path"
            )
        source_reports.update(GUARD._canonical_artifact_path(path) for path in paths)

    card_sources: dict[str, set[str]] = {}
    starts = [
        index for index, line in enumerate(lines) if GUIDE_CARD_HEADING.match(line)
    ]
    for start in starts:
        match = GUIDE_CARD_HEADING.match(lines[start])
        assert match is not None
        end = next(
            (
                index
                for index in range(start + 1, len(lines))
                if lines[index].startswith(("## ", "### "))
            ),
            len(lines),
        )
        problems: list[str] = []
        card_sources[match.group("card")] = {
            _canonical_finding_ref(ref)
            for ref in GUARD._card_source_refs(list(lines[start:end]), problems)
        }
    return source_reports, card_sources, source_errors


def _guide_deliberate_omissions(text: str) -> set[str]:
    """Exact refs in the dedicated triage paragraph; mentions elsewhere do not count."""
    lines = reader_visible_markdown(text).visible
    bounds = exact_h2_section_bounds(lines, "## Triage notes")
    if bounds is None:
        return set()
    section_start, section_end = bounds
    section_end = next(
        (
            index
            for index in range(section_start + 1, section_end)
            if GUIDE_CARD_HEADING.match(lines[index])
        ),
        section_end,
    )
    refs: set[str] = set()
    for start in range(section_start + 1, section_end):
        line = lines[start]
        if not line.startswith(DELIBERATE_OMISSION_LEAD):
            continue
        paragraph: list[str] = []
        for candidate in lines[start:section_end]:
            if paragraph and not candidate.strip():
                break
            if paragraph and candidate.startswith("#"):
                break
            paragraph.append(candidate)
        refs.update(
            _canonical_finding_ref(ref)
            for ref in GUARD._extract_refs("\n".join(paragraph))
        )
    return refs


def _guide_floor(text: str) -> tuple[str | None, list[str]]:
    """Read the floor from the exact guide field; absence is never guessed as low."""
    lines = reader_visible_markdown(text).visible
    header_end = next(
        (
            index
            for index, line in enumerate(lines)
            if GUIDE_CARD_HEADING.match(line) or line.startswith("## ")
        ),
        len(lines),
    )
    values = [
        match.group("value")
        for line in lines[:header_end]
        if (match := GUIDE_SEVERITY_FILTER_FIELD.match(line))
    ]
    if len(values) != 1:
        return None, [
            "guide must carry exactly one reader-visible `**Severity filter:**` "
            f"field, found {len(values)}; the severity floor is read from that field "
            "and never guessed"
        ]
    floor = values[0].casefold()
    if floor not in GUIDE_SEVERITY_RANK:
        return None, [
            f"guide severity floor `{values[0]}` is not one of critical, medium, low"
        ]
    return floor, []


def _finding_severity_tier(raw: str) -> str | None:
    """Map finding_guard's native finding severity through severity-mapping.md."""
    words = frozenset(re.findall(r"[a-z]+", raw.casefold()))
    if "❌" in raw or words & {"critical", "crit", "high"}:
        return "critical"
    if "⚠" in raw or words & {"medium", "med"} or words == {"exposure"}:
        return "medium"
    if "💡" in raw or "low" in words:
        return "low"
    return None


def _finding_row(text: str, finding: str) -> dict[str, str] | None:
    """One finding's cells keyed by its `## Findings` table's own headings."""
    document = reader_visible_markdown(text)
    headings = [
        index
        for index, line in enumerate(document.visible)
        if line == "## Findings" or line.startswith("## Findings ")
    ]
    if len(headings) != 1:
        return None
    start = headings[0]
    end = next(
        (
            index
            for index in range(start + 1, len(document.visible))
            if document.visible[index].startswith("## ")
        ),
        len(document.visible),
    )
    for match in markdown_table_matches(document, start, end):
        columns = tuple(cell.strip("* `").casefold() for cell in match.table.columns)
        if "id" not in columns:
            continue
        identity_column = columns.index("id")
        rows = [
            row
            for row in match.table.rows
            if identity_column < len(row)
            and row[identity_column].strip("* `") == finding
        ]
        if len(rows) == 1:
            return dict(zip(columns, rows[0], strict=False))
    return None


def _conversion_finding_tier(text: str, finding: str) -> str | None:
    """The P0/P1 × evidence-confidence mapping owned by severity-mapping.md."""
    row = _finding_row(text, finding)
    if row is None:
        return None
    mechanism = row.get("kpi mechanism", "")
    evidence = " ".join(
        row.get(column, "") for column in ("evidence", "reach/confidence")
    )
    lines = reader_visible_markdown(text).visible
    bounds = exact_h2_section_bounds(lines, "## KPI tree and evidence mode")
    context = ""
    if bounds is not None:
        start, end = bounds
        normalized_mechanism = " ".join(mechanism.casefold().split())
        context = " ".join(
            line
            for line in lines[start + 1 : end]
            if finding in line
            or (
                normalized_mechanism
                and normalized_mechanism in " ".join(line.casefold().split())
            )
        )
    kpi_tiers = set(re.findall(r"(?i)\bP([01])\b", f"{mechanism} {context}"))
    strong = re.findall(
        r"\[(?:DATA|OBSERVED|CODE)\]", f"{evidence} {context}", re.IGNORECASE
    )
    weak = re.findall(
        r"\[(?:RESEARCH|HYPOTHESIS)\]", f"{evidence} {context}", re.IGNORECASE
    )
    if len(kpi_tiers) != 1 or bool(strong) == bool(weak):
        return None
    if kpi_tiers == {"0"}:
        return "critical" if strong else "medium"
    return "medium" if strong else "low"


def _legal_finding_is_urgent(text: str, ref: str) -> bool:
    """Whether `## Immediate stop-lines` names this legal finding."""
    lines = reader_visible_markdown(text).visible
    bounds = exact_h2_section_bounds(lines, "## Immediate stop-lines")
    if bounds is None:
        return False
    start, end = bounds
    section = "\n".join(lines[start + 1 : end])
    finding = ref.rsplit("#", 1)[1]
    return ref in {
        _canonical_finding_ref(item) for item in GUARD._extract_refs(section)
    } or bool(
        re.search(rf"(?<![0-9A-Za-z-]){re.escape(finding)}(?![0-9A-Za-z-])", section)
    )


def _finding_filter_tier(ref: str, raw: str, source_text: str | None) -> str | None:
    """Map every review vocabulary, using source-row context where the cell is not one."""
    finding = ref.rsplit("#", 1)[1]
    if finding.startswith("CONV-"):
        return (
            _conversion_finding_tier(source_text, finding)
            if source_text is not None
            else None
        )
    if finding.startswith(("PROD-", "PR-")):
        row = _finding_row(source_text, finding) if source_text is not None else None
        value = row.get("impact/severity", "") if row is not None else ""
        return {
            "high": "critical",
            "medium": "medium",
            "low": "low",
        }.get(value.strip("* `").casefold())
    if finding.startswith("LEG-"):
        if source_text is None:
            return None
        row = _finding_row(source_text, finding)
        exposure = (
            row.get("exposure", "").strip("* `").casefold() if row is not None else ""
        )
        if exposure == "high exposure" or _legal_finding_is_urgent(source_text, ref):
            return "critical"
        if exposure == "exposure":
            return "medium"
        return None
    return _finding_severity_tier(raw)


def _finding_projection_refs(text: str) -> set[str]:
    """Original identities carried by an exact `## Finding projection` table."""
    lines = reader_visible_markdown(text).visible
    bounds = exact_h2_section_bounds(lines, "## Finding projection")
    if bounds is None:
        return set()
    start, end = bounds
    refs: set[str] = set()
    for match in markdown_table_matches(reader_visible_markdown(text), start, end):
        columns = tuple(cell.strip("* `").casefold() for cell in match.table.columns)
        source_columns = [
            index
            for index, column in enumerate(columns)
            if column in {"source finding", "finding"}
        ]
        if len(source_columns) != 1:
            continue
        source_column = source_columns[0]
        for row in match.table.rows:
            if source_column >= len(row):
                continue
            refs.update(
                _canonical_finding_ref(ref)
                for ref in GUARD._extract_refs(row[source_column])
            )
    return refs


def guide_floor_coverage_errors(
    text: str,
    *,
    open_findings: Mapping[str, str],
    source_texts: Mapping[str, str] | None = None,
) -> list[str]:
    """Open source findings at or above this guide's explicit floor need a disposition."""
    floor, errors = _guide_floor(text)
    if floor is None:
        return errors
    source_reports, card_sources, source_errors = _guide_source_structure(text)
    errors.extend(source_errors)
    if source_texts is not None:
        errors.extend(
            f"guide-level `**Source:**` names {report}, which is absent from the "
            "index-authoritative lifecycle corpus"
            for report in sorted(source_reports - set(source_texts))
        )
    projected_refs = {
        ref
        for report in source_reports
        for ref in _finding_projection_refs((source_texts or {}).get(report, ""))
    }
    carded = {ref for sources in card_sources.values() for ref in sources}
    omitted = _guide_deliberate_omissions(text)
    for supplied_ref, raw_severity in sorted(open_findings.items()):
        ref = _canonical_finding_ref(supplied_ref)
        report, _, _finding = ref.rpartition("#")
        if report not in source_reports and ref not in projected_refs:
            continue
        if ref in carded or ref in omitted:
            continue
        tier = _finding_filter_tier(ref, raw_severity, (source_texts or {}).get(report))
        if tier is None:
            errors.append(
                f"{ref} has unmapped severity `{raw_severity}`; refusing to guess "
                f"whether it is below guide floor `{floor}`"
            )
            continue
        if GUIDE_SEVERITY_RANK[tier] > GUIDE_SEVERITY_RANK[floor]:
            continue
        errors.append(
            f"{ref} is open at `{tier}`, at or above guide floor `{floor}`, but is "
            "neither carried by a card `**Source:**` nor named in the deliberate-"
            "omission paragraph"
        )
    return errors


def _guide_closure_claims(text: str) -> set[tuple[str, str]]:
    """Exact `(card, finding)` closure claims anywhere in reader-visible prose."""
    lines = reader_visible_markdown(text).visible
    claims: set[tuple[str, str]] = set()
    visible_text = "\n".join(lines)
    for pattern in (GUIDE_REF_CLOSED_BY_CARD, GUIDE_CARD_CLOSES_REF):
        for match in pattern.finditer(visible_text):
            claims.add(
                (match.group("card"), _canonical_finding_ref(match.group("ref")))
            )

    bounds = exact_h2_section_bounds(lines, "## Triage notes")
    if bounds is not None:
        start, end = bounds
        paragraphs = "\n".join(lines[start + 1 : end]).split("\n\n")
        for paragraph in paragraphs:
            if not GUIDE_LEGACY_CLOSURE_LIST.search(paragraph):
                continue
            tail = paragraph.partition(":")[2]
            for match in GUIDE_REF_BY_CARD.finditer(tail):
                claims.add(
                    (
                        match.group("card"),
                        _canonical_finding_ref(match.group("ref")),
                    )
                )

    starts = [
        index for index, line in enumerate(lines) if GUIDE_CARD_HEADING.match(line)
    ]
    for start in starts:
        card_match = GUIDE_CARD_HEADING.match(lines[start])
        assert card_match is not None
        card = card_match.group("card")
        end = next(
            (
                index
                for index in range(start + 1, len(lines))
                if lines[index].startswith(("## ", "### "))
            ),
            len(lines),
        )
        card_prose = "\n".join(lines[start + 1 : end])
        for pattern in (GUIDE_THIS_CARD_CLOSES_REF, GUIDE_REF_CLOSED_BY_THIS_CARD):
            for match in pattern.finditer(card_prose):
                claims.add((card, _canonical_finding_ref(match.group("ref"))))
    return claims


def guide_prose_closure_errors(text: str) -> list[str]:
    """A prose closure claim is true only when the claimed card carries that source."""
    _source_reports, card_sources, _source_errors = _guide_source_structure(text)
    return [
        f"{card} claims {ref} closed in guide prose, but that card's "
        "`**Source:**` line does not carry it"
        for card, ref in sorted(_guide_closure_claims(text))
        if ref not in card_sources.get(card, set())
    ]


class GuideFindingCoverageTests(unittest.TestCase):
    """OP-05: a guide cannot silently drop an eligible finding or invent closure."""

    REPORT = "docs/audits/operator-findings-20990101-0000-fixture.md"
    OTHER_REPORT = "docs/impl-guides/fixture-verify-report-20990101-0000.md"
    MEDIUM = f"{REPORT}#OP-01"
    CRITICAL = f"{REPORT}#OP-02"
    LOW = f"{REPORT}#OP-03"
    CARRY_ONE = f"{OTHER_REPORT}#IV-01"
    CARRY_TWO = f"{OTHER_REPORT}#IV-02"
    CONVERSION_REPORT = "docs/audits/conversion-review-report-v99.md"
    CONVERSION_LOW = f"{CONVERSION_REPORT}#CONV-01"
    PRODUCT_REPORT = "docs/audits/product-review-report-v99.md"
    PRODUCT_HIGH = f"{PRODUCT_REPORT}#PROD-01"
    LEGAL_REPORT = "docs/audits/legal-review-report-v99.md"
    LEGAL_HIGH = f"{LEGAL_REPORT}#LEG-01"
    PROJECTION_REPORT = "docs/audits/merged-review-report-20990101-0000.md"

    def guide(
        self,
        *,
        floor: str = "medium",
        card_sources: Mapping[str, Sequence[str]] | None = None,
        triage: str = "",
        omissions: Sequence[str] | None = None,
        instructions: Mapping[str, str] | None = None,
        contexts: Mapping[str, str] | None = None,
    ) -> str:
        cards = card_sources or {"IMPL-1": ()}
        triage_lines = [triage] if triage else []
        if omissions is not None:
            triage_lines.append(
                f"{DELIBERATE_OMISSION_LEAD} "
                + ", ".join(f"`{ref}`" for ref in omissions)
            )
        rendered_cards: list[str] = []
        for card, refs in cards.items():
            source = (
                "**Source:** " + ", ".join(f"`{ref}`" for ref in refs) + "\n\n"
                if refs
                else ""
            )
            what_to_do = (instructions or {}).get(card, "Implement the fixture.")
            context = (contexts or {}).get(card)
            rendered_context = f"#### Context\n\n{context}\n\n" if context else ""
            rendered_cards.append(
                f"### {card}: fixture card\n\n{source}"
                f"{rendered_context}#### What to do\n\n1. {what_to_do}\n"
            )
        return (
            "# Implementation Guide — fixture\n\n"
            f"**Source:** `{self.REPORT}`\n"
            f"**Severity filter:** {floor}\n\n"
            "## Triage notes\n\n"
            + "\n\n".join(triage_lines)
            + "\n\n"
            + "\n\n".join(rendered_cards)
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_unnamed_floor_and_above_floor_findings_are_refused(self) -> None:
        guide = self.guide(
            triage=(
                f"An unrelated paragraph names `{self.MEDIUM}` and bare `#OP-02`; "
                "neither is the deliberate-omission paragraph."
            )
        )
        errors = guide_floor_coverage_errors(
            guide,
            open_findings={self.MEDIUM: "medium", self.CRITICAL: "❌ crit."},
        )
        self.assertEqual(len(errors), 2, errors)
        self.assertEqual(
            {self.MEDIUM, self.CRITICAL},
            {
                ref
                for ref in (self.MEDIUM, self.CRITICAL)
                if any(ref in e for e in errors)
            },
            errors,
        )
        wrapped_header = guide.replace(
            f"**Source:** `{self.REPORT}`",
            f"**Source:** `{self.REPORT}`,\n  `{self.OTHER_REPORT}`",
        )
        wrapped_errors = guide_floor_coverage_errors(
            wrapped_header, open_findings={self.CARRY_ONE: "medium"}
        )
        self.assertEqual(len(wrapped_errors), 1, wrapped_errors)
        self.assertIn(self.CARRY_ONE, wrapped_errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_deliberate_omission_passes_and_a_below_floor_finding_is_not_demanded(
        self,
    ) -> None:
        guide = self.guide(
            card_sources={"IMPL-1": (self.CRITICAL,)}, omissions=(self.MEDIUM,)
        )
        self.assertEqual(
            guide_floor_coverage_errors(
                guide,
                open_findings={
                    self.MEDIUM.replace(
                        "docs/audits/", "docs/plumbrule/audits/"
                    ): "⚠️ med.",
                    self.CRITICAL: "critical",
                    self.LOW: "💡 low",
                },
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_no_omission_paragraph_passes_when_every_eligible_finding_is_carded(
        self,
    ) -> None:
        guide = self.guide(card_sources={"IMPL-1": (self.MEDIUM, self.CRITICAL)})
        self.assertEqual(
            guide_floor_coverage_errors(
                guide,
                open_findings={self.MEDIUM: "medium", self.CRITICAL: "high"},
            ),
            [],
        )
        missing_floor = guide.replace("**Severity filter:** medium\n", "")
        self.assertIn(
            "severity floor is read from that field and never guessed",
            guide_floor_coverage_errors(missing_floor, open_findings={})[0],
        )
        misplaced_floor = self.guide(
            contexts={"IMPL-1": "**Severity filter:** low"}
        ).replace("**Severity filter:** medium\n", "", 1)
        self.assertIn(
            "severity floor is read from that field and never guessed",
            guide_floor_coverage_errors(misplaced_floor, open_findings={})[0],
        )
        malformed_source = guide.replace(
            f"**Source:** `{self.REPORT}`", "**Source:** unreadable"
        )
        self.assertIn(
            "names no exact lifecycle report path",
            guide_floor_coverage_errors(malformed_source, open_findings={})[0],
        )
        self.assertIn(
            "absent from the index-authoritative lifecycle corpus",
            guide_floor_coverage_errors(guide, open_findings={}, source_texts={})[0],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_card_body_cannot_masquerade_as_the_omission_paragraph(self) -> None:
        guide = self.guide(
            contexts={"IMPL-1": f"{DELIBERATE_OMISSION_LEAD} `{self.MEDIUM}`"}
        )
        errors = guide_floor_coverage_errors(
            guide, open_findings={self.MEDIUM: "medium"}
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(self.MEDIUM, errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_conversion_p1_hypothesis_is_below_a_medium_floor(self) -> None:
        guide = self.guide().replace(self.REPORT, self.CONVERSION_REPORT)
        source = (
            "## Findings\n\n"
            "| ID | Step | KPI mechanism | Evidence | Reach/confidence |\n"
            "|---|---|---|---|---|\n"
            "| CONV-01 | cart | P1 secondary KPI | [HYPOTHESIS] | low |\n"
        )
        self.assertEqual(
            guide_floor_coverage_errors(
                guide,
                open_findings={self.CONVERSION_LOW: "—"},
                source_texts={self.CONVERSION_REPORT: source},
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_conversion_axes_are_read_from_declared_evidence_and_never_guessed(
        self,
    ) -> None:
        guide = self.guide(floor="critical").replace(
            self.REPORT, self.CONVERSION_REPORT
        )
        source = (
            "## KPI tree and evidence mode\n\n"
            "- `CONV-01` measures a P1 step completion rate from [DATA].\n\n"
            "## Findings\n\n"
            "| ID | Step | KPI mechanism | Evidence | Reach/confidence | Effort |\n"
            "|---|---|---|---|---|---|\n"
            "| CONV-01 | shipping → payment | step completion rate | "
            "analytics funnel | high / high | M |\n"
        )
        inputs = {
            "open_findings": {self.CONVERSION_LOW: "—"},
            "source_texts": {self.CONVERSION_REPORT: source},
        }
        self.assertEqual(guide_floor_coverage_errors(guide, **inputs), [])
        errors = guide_floor_coverage_errors(
            guide.replace(
                "**Severity filter:** critical", "**Severity filter:** medium"
            ),
            **inputs,
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(self.CONVERSION_LOW, errors[0])
        unlabeled_source = source.replace(
            "- `CONV-01` measures a P1 step completion rate from [DATA].\n\n", ""
        )
        unmapped = guide_floor_coverage_errors(
            guide,
            open_findings={self.CONVERSION_LOW: "—"},
            source_texts={self.CONVERSION_REPORT: unlabeled_source},
        )
        self.assertEqual(len(unmapped), 1, unmapped)
        self.assertIn("refusing to guess", unmapped[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_product_and_legal_rows_use_their_own_exact_severity_columns(self) -> None:
        product_guide = self.guide(floor="critical").replace(
            self.REPORT, self.PRODUCT_REPORT
        )
        product_source = (
            "## Findings\n\n"
            "| ID | Kind | Impact/severity | Priority |\n"
            "|---|---|---|---|\n"
            "| PROD-01 | gap | high | P1 |\n"
        )
        product_errors = guide_floor_coverage_errors(
            product_guide,
            open_findings={self.PRODUCT_HIGH: "—"},
            source_texts={self.PRODUCT_REPORT: product_source},
        )
        self.assertEqual(len(product_errors), 1, product_errors)
        self.assertIn(self.PRODUCT_HIGH, product_errors[0])

        legal_guide = self.guide(floor="critical").replace(
            self.REPORT, self.LEGAL_REPORT
        )
        legal_source = (
            "## Findings\n\n"
            "| ID | Market/step | Exposure |\n"
            "|---|---|---|\n"
            "| LEG-01 | EU / payment | high exposure |\n"
        )
        legal_errors = guide_floor_coverage_errors(
            legal_guide,
            open_findings={self.LEGAL_HIGH: "—"},
            source_texts={self.LEGAL_REPORT: legal_source},
        )
        self.assertEqual(len(legal_errors), 1, legal_errors)
        self.assertIn(self.LEGAL_HIGH, legal_errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_projection_source_preserves_the_original_finding_identity(self) -> None:
        guide = self.guide().replace(self.REPORT, self.PROJECTION_REPORT)
        projection = (
            "## Finding projection\n\n"
            "| Source finding | Severity |\n"
            "|---|---|\n"
            f"| `{self.MEDIUM}` | medium |\n"
        )
        source_texts = {
            self.PROJECTION_REPORT: projection,
            self.REPORT: "## Findings\n",
        }
        errors = guide_floor_coverage_errors(
            guide,
            open_findings={self.MEDIUM: "medium"},
            source_texts=source_texts,
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(self.MEDIUM, errors[0])
        carded = self.guide(card_sources={"IMPL-1": (self.MEDIUM,)}).replace(
            self.REPORT, self.PROJECTION_REPORT, 1
        )
        self.assertEqual(
            guide_floor_coverage_errors(
                carded,
                open_findings={self.MEDIUM: "medium"},
                source_texts=source_texts,
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_closure_claims_missing_from_the_claimed_card_sources_are_refused(
        self,
    ) -> None:
        guide = self.guide(
            card_sources={"IMPL-1": (self.MEDIUM,)},
            triage=f"`{self.CARRY_ONE}` is closed by `IMPL-1`.",
            contexts={"IMPL-1": f"This card will close `{self.CARRY_TWO}`."},
        )
        errors = guide_prose_closure_errors(guide)
        self.assertEqual(len(errors), 2, errors)
        self.assertTrue(any(self.CARRY_ONE in error for error in errors), errors)
        self.assertTrue(any(self.CARRY_TWO in error for error in errors), errors)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_closure_claim_carried_by_the_claimed_card_passes(self) -> None:
        guide = self.guide(
            card_sources={"IMPL-1": (self.MEDIUM, self.CARRY_ONE, self.CARRY_TWO)},
            triage=f"`{self.CARRY_ONE}` is closed by `IMPL-1`.",
            instructions={"IMPL-1": f"This also closes `{self.CARRY_TWO}`; cite it."},
        )
        guide = guide.replace(
            f"`{self.MEDIUM}`, `{self.CARRY_ONE}`, `{self.CARRY_TWO}`",
            f"`{self.MEDIUM}`,\n  `{self.CARRY_ONE}`, `{self.CARRY_TWO}`",
        )
        self.assertEqual(guide_prose_closure_errors(guide), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_negated_or_unrelated_closure_language_mints_no_claim(self) -> None:
        guide = self.guide(
            card_sources={"IMPL-1": (self.MEDIUM,)},
            triage=(
                "These refs are closed by cards: "
                f"`{self.CARRY_ONE}` by `IMPL-1` remains open; "
                f"`{self.CARRY_TWO}` was closed elsewhere."
            ),
            contexts={"IMPL-1": f"This card does not close `{self.CARRY_TWO}`."},
        )
        self.assertEqual(guide_prose_closure_errors(guide), [])

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_live_prospective_guide_sweep_is_clean(self) -> None:
        corpus = tracked_report_corpus(
            GUIDE_FINDING_COVERAGE_RULE_COMMIT,
            prefix="docs/",
            role=GUIDE_DOCUMENT_ROLE,
            subtree="docs",
        )
        if corpus is None:
            self.skipTest(
                "no Git work tree, or "
                f"{GUIDE_FINDING_COVERAGE_RULE_COMMIT} does not resolve here"
            )
        post, pre = corpus
        if sweeping_the_whole_corpus():
            self.assertIn(
                GUIDE_FINDING_COVERAGE_BOUNDARY_GUIDE,
                {record for record, _text in pre},
                "the guide role or boundary no longer recognizes the rule's own guide",
            )
        inventory = indexed_report_inventory(
            prefix="docs/",
            role=LIFECYCLE_ARTIFACT_ROLE,
            subtree="docs",
            root=ROOT,
        )
        if inventory is None:
            self.skipTest("the lifecycle index snapshot is unavailable")
        indexed_subjects, indexed_texts = inventory
        worktree_subjects = {
            str(candidate.relative_to(ROOT))
            for artifact_root in GUARD.ARTIFACT_ROOTS
            for candidate in (ROOT / artifact_root).rglob("*.md")
            if candidate.is_file() or candidate.is_symlink()
        }
        self.assertEqual(
            set(indexed_subjects),
            worktree_subjects,
            "finding_guard's filesystem corpus differs from the index-authoritative "
            "guide corpus",
        )
        mismatched = [
            record
            for record, indexed_text in indexed_texts.items()
            if (ROOT / record).is_symlink()
            or not (ROOT / record).is_file()
            or (ROOT / record).read_text(encoding="utf-8") != indexed_text
        ]
        self.assertEqual(
            mismatched,
            [],
            "finding_guard would derive the open set from worktree bytes that differ "
            "from the admitted index snapshot",
        )
        source_texts = {
            GUARD._canonical_artifact_path(record): text
            for record, text in indexed_texts.items()
        }
        analysis = GUARD.analyze(ROOT)
        open_findings = {
            ref: GUARD.finding_severity(analysis, ref)
            for _state, ref, _evidence in GUARD.open_findings(analysis)
        }
        offenders = {
            record: errors
            for record, guide in post
            if (
                errors := [
                    *guide_floor_coverage_errors(
                        guide,
                        open_findings=open_findings,
                        source_texts=source_texts,
                    ),
                    *guide_prose_closure_errors(guide),
                ]
            )
        }
        self.assertEqual(offenders, {}, f"post-rule guides break the rule: {offenders}")


class ReportedArtifactIsCarriedOrDeviatedTests(unittest.TestCase):
    """IV-03: a guide step ordering an artifact into the implementation report is
    reportable — the report carries it, or `## Deviations from plan` names the card and
    the step. See the module comment above `REPORTED_ARTIFACT_RULE_COMMIT` for the
    subject set and the boundary."""

    GUIDE = "docs/impl-guides/fixture-impl-guide-20990101-0000.md"

    def guide(self, *, destination: str = "the implementation report") -> str:
        return (
            "# Fixture guide\n\n"
            "### IMPL-01: enumerate the event classes\n\n"
            "#### What to do\n\n"
            "1. Before writing the condition, enumerate every event class and put\n"
            f"   that table in {destination}.\n"
            "2. Then implement the guard.\n\n"
            "#### Scope\n\n- Files: none\n\n"
            "### IMPL-02: something else\n\n"
            "#### What to do\n\n1. Fix the parser.\n"
        )

    def report(self, *, deviation: str = "", extra: str = "") -> str:
        return (
            "# Implementation Report\n\n"
            "## Card results\n\n"
            f"| `{self.GUIDE}#IMPL-01` | implemented | `abc1234` |\n"
            f"| `{self.GUIDE}#IMPL-02` | implemented | `abc1234` |\n\n"
            f"{extra}"
            "## Deviations from plan\n\n"
            f"{deviation}"
            "\n## Failed / skipped cards\n\nnone\n"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_unreported_required_artifact_is_exactly_one_named_error(self) -> None:
        errors = reported_artifact_errors(
            self.report(), guides={self.GUIDE: self.guide()}
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(f"{self.GUIDE}#IMPL-01", errors[0])
        self.assertIn("step 1", errors[0])
        self.assertIn("`table`", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_recorded_deviation_discharges_the_obligation(self) -> None:
        errors = reported_artifact_errors(
            self.report(
                deviation=(
                    "- `IMPL-01` step 1: the enumeration table is not in this "
                    "report; the classes were read but not transcribed.\n"
                )
            ),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(errors, [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_deviation_that_names_no_card_leaves_the_obligation_open(self) -> None:
        errors = reported_artifact_errors(
            self.report(deviation="- the table was skipped.\n"),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(len(errors), 1, errors)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_carried_artifact_needs_no_particular_heading(self) -> None:
        errors = reported_artifact_errors(
            self.report(extra="## Architectural changes\n\nThe event-class table:\n\n"),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(errors, [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_code_path_destination_raises_no_obligation(self) -> None:
        errors = reported_artifact_errors(
            self.report(),
            guides={self.GUIDE: self.guide(destination="`tools/x.py`")},
        )
        self.assertEqual(errors, [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_conditional_step_raises_no_report_artifact_obligation(self) -> None:
        conditional = (
            "Prefer importing the real reader over parsing its source. If import cost "
            "is prohibitive on this host, record the measured cost and the tradeoff in "
            "the implementation report."
        )
        self.assertEqual(required_report_artifacts(conditional), [])
        self.assertEqual(
            required_report_artifacts(
                "Prefer importing the real reader over parsing its source. Record the "
                "measured cost and the tradeoff in the implementation report."
            ),
            ["tradeoff"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_card_with_no_such_step_yields_no_error(self) -> None:
        guide = "### IMPL-02: something else\n\n#### What to do\n\n1. Fix the parser.\n"
        report = (
            "## Card results\n\n"
            f"| `{self.GUIDE}#IMPL-02` | implemented | `abc1234` |\n\n"
            "## Deviations from plan\n\nnone\n"
        )
        self.assertEqual(
            reported_artifact_errors(report, guides={self.GUIDE: guide}), []
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_committed_corpus_is_scoped_at_the_rule_commit(self) -> None:
        corpus = tracked_report_corpus(
            REPORTED_ARTIFACT_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                "no Git work tree, or "
                f"{REPORTED_ARTIFACT_RULE_COMMIT} does not resolve here"
            )
        post, pre = corpus
        guides = tracked_guide_texts()
        self.assertTrue(guides, "no tracked guide is readable")
        # The pre-rule floors read the **ungated** corpus: they are the parser-drift
        # alarm, a property of the reader rather than of the staged artifact, and a
        # floor over a set narrowed to one staged report is trivially satisfiable.
        # `sweeping_the_whole_corpus` owns that boundary for every sweep in this
        # module.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(pre),
                PRE_RULE_REPORTED_ARTIFACT_REPORT_FLOOR,
                "the pre-boundary implementation-report corpus collapsed, so this "
                "sweep is reading a set it no longer recognises",
            )
            self.assertGreaterEqual(
                sum(
                    1
                    for _record, text in pre
                    if reported_artifact_errors(text, guides=guides)
                ),
                PRE_RULE_REPORTED_ARTIFACT_VIOLATION_FLOOR,
                "the frozen pre-rule set no longer yields the violations measured at "
                "the boundary, so the reader has stopped matching rather than the "
                "corpus having improved",
            )
        offenders = {
            record: errors
            for record, text in post
            if (errors := reported_artifact_errors(text, guides=guides))
        }
        self.assertEqual(
            offenders, {}, f"post-rule reports break the rule: {offenders}"
        )


PROBE_COVERAGE_RULE_COMMIT = (
    # IV-01/IV-02 (`…-1410-verify-report-20260906-1707.md`), repaired in round 11.
    # Round 10 recorded here that "this reader has never been a staged-role gate
    # (`WHOLE_TREE_SCOPE` only, by design)". That was the defect, not the design:
    # the sweep's subject is `tracked_report_corpus(...)`, a set of live tracked
    # paths — the textbook `corpus-sweep` class — so declaring it `whole-tree` kept
    # the staged gate from ever running it. The measured cost was `IV-01`: round
    # 10's own implementation report passed its staged gate recording `DoD 6/6` for
    # a five-bullet card and then reddened the whole tree permanently, on an
    # artifact that is committed and therefore unrepairable.
    #
    # The sweep is now `CORPUS_SWEEP_SCOPE`, so "the first commit at which the
    # staged gate ran this reader over every new artifact of its role" exists from
    # this repair onward, and the boundary is the commit this repair was written
    # against: `8de4a48`, round 10's verification commit. Moving it forward from
    # `37d2668` re-classifies exactly one committed implementation report,
    # `…-1410-impl-report-20260906-1619.md` (added at `5427675`) — `IV-01`'s sole
    # offender — into the pre-rule set, where it is counted in the violation floor
    # below rather than edited. Every report committed or staged after `8de4a48`
    # goes through the staged gate that now runs this class, which is what makes
    # this the last time this class's boundary has to move for this reason.
    "8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21"
)


PRE_RULE_PROBE_COVERAGE_REPORT_FLOOR = 135


PRE_RULE_PROBE_COVERAGE_VIOLATION_FLOOR = 45


PRE_RULE_DOD_FIGURE_VIOLATION_FLOOR = 5


DOD_BULLET = re.compile(r"^\s*[-*] +\[[ xX]\] +(?P<text>\S.*)$")


BACKTICKED_SPAN = re.compile(r"`[^`]*`")


PROBE_WORD = re.compile(r"(?i)\bprob(?:e|es|ed|ing)\b")


DOD_ORDINALS = re.compile(r"(?i)\bDoD\s+(?P<ordinals>\d+(?:\s*(?:,|and)\s*\d+)*)")


NO_PROBE_REASON = re.compile(
    r"(?i)\bno probe owed\b[^\n]*?\bDoD\s+"
    r"(?P<ordinals>\d+(?:\s*(?:,|and)\s*\d+)*)\s*:\s*(?P<reason>\S.*)$"
)


RECORDED_DOD_FIGURE = re.compile(
    r"(?i)\bDoD[ :]+(?P<recorded>\d+)\s*/\s*(?P<total>\d+)"
)


UNATTEMPTED_OUTCOMES = frozenset({"skipped", "blocked"})


def guide_card_dod_bullets(guide_text: str, card: str) -> list[str]:
    """The `#### Definition of Done` bullets of one guide card, in order."""
    bullets: list[str] = []
    for line in guide_card_section_lines(guide_text, card, "definition of done"):
        if match := DOD_BULLET.match(line):
            bullets.append(match.group("text").strip())
        elif bullets and line.strip() and line.startswith((" ", "\t")):
            bullets[-1] = f"{bullets[-1]} {line.strip()}"
    return bullets


def probe_naming_dod_bullets(bullets: Sequence[str]) -> list[int]:
    """The 1-based ordinals of the DoD bullets that name a probe.

    Backticked spans are masked first: a bullet that carries the word only inside a
    quoted example (`--spec probe.json`) names no probe of its own, so quoting cannot
    manufacture an owed row.
    """
    return [
        ordinal
        for ordinal, bullet in enumerate(bullets, 1)
        if PROBE_WORD.search(BACKTICKED_SPAN.sub(" ", bullet))
    ]


def _named_ordinals(text: str) -> set[int]:
    return {
        int(number)
        for match in DOD_ORDINALS.finditer(text)
        for number in re.findall(r"\d+", match.group("ordinals"))
    }


def _card_results_rows(text: str) -> list[tuple[str, str, str]]:
    """`(ref, outcome, whole row)` for every `## Card results` row of *text*."""
    rows: list[tuple[str, str, str]] = []
    for line in reader_visible_markdown(text).visible:
        if not CARD_RESULTS_ROW.match(line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        ref = line.strip("| ").split("`")[1]
        outcome = cells[1].strip("` ").lower() if len(cells) > 1 else ""
        rows.append((ref, outcome, line))
    return rows


def _probe_rows_for(text: str, ref: str, card: str) -> list[str]:
    """The `## Probe results` rows that claim *card*, each joined into one string."""
    table = report_section_table(text, PROBE_RESULTS_HEADING)
    if table is None:
        return []
    claimed: list[str] = []
    for row in table.rows:
        joined = " ".join(row)
        if ref in joined or f"#{card}" in joined:
            claimed.append(joined)
    return claimed


def probe_coverage_errors(text: str, *, guides: Mapping[str, str]) -> list[str]:
    """One error per DoD-named probe an attempted card neither rows nor excuses.

    A row that names the bullets it covers (`DoD 2, 4`) satisfies exactly those, which
    is how one grouped probe covers several bullets without being counted twice; a row
    that names none covers one still-uncovered bullet, in order.
    """
    lines = reader_visible_markdown(text).visible
    errors: list[str] = []
    for ref, outcome, _row in _card_results_rows(text):
        if outcome in UNATTEMPTED_OUTCOMES:
            continue
        guide_path, _, card = ref.partition("#")
        guide_text = guides.get(guide_path)
        if guide_text is None:
            continue
        required = probe_naming_dod_bullets(guide_card_dod_bullets(guide_text, card))
        if not required:
            continue
        uncovered = list(required)
        generic = 0
        for row in _probe_rows_for(text, ref, card):
            named = _named_ordinals(row) & set(uncovered)
            if named:
                uncovered = [ordinal for ordinal in uncovered if ordinal not in named]
            else:
                generic += 1
        for line in lines:
            if line.lstrip().startswith("|") or card not in line:
                continue
            if match := NO_PROBE_REASON.search(line.strip()):
                excused = _named_ordinals(f"DoD {match.group('ordinals')}")
                uncovered = [ordinal for ordinal in uncovered if ordinal not in excused]
        uncovered = uncovered[generic:]
        errors.extend(
            f"{ref} DoD bullet {ordinal} names a probe with neither a "
            f"`{PROBE_RESULTS_HEADING}` row nor a stated no-probe reason"
            for ordinal in uncovered
        )
    return errors


def dod_figure_errors(text: str, *, guides: Mapping[str, str]) -> list[str]:
    """One error per card whose recorded DoD figure exceeds the bullets it evidences.

    The ceiling is the card's own DoD bullet count less the DoD-named probes this
    report leaves uncovered — so a figure above the guide's bullet count errors on its
    own, independently of any probe.
    """
    errors: list[str] = []
    uncovered = probe_coverage_errors(text, guides=guides)
    for ref, outcome, row in _card_results_rows(text):
        if outcome in UNATTEMPTED_OUTCOMES:
            continue
        figure = RECORDED_DOD_FIGURE.search(row)
        if figure is None:
            continue
        guide_path, _, card = ref.partition("#")
        guide_text = guides.get(guide_path)
        if guide_text is None:
            continue
        bullets = guide_card_dod_bullets(guide_text, card)
        if not bullets:
            continue
        evidenced = len(bullets) - sum(
            1 for error in uncovered if error.startswith(f"{ref} DoD bullet ")
        )
        recorded = int(figure.group("recorded"))
        if recorded > evidenced:
            errors.append(
                f"{ref} records DoD {figure.group('recorded')}/"
                f"{figure.group('total')} above the {evidenced} DoD bullets this "
                f"report evidences"
            )
    return errors


class ProbeRowPerDodNamedProbeTests(unittest.TestCase):
    """IV-03: every DoD bullet naming a probe owes one row or one stated reason, and a
    recorded DoD figure may not exceed what is left evidenced. See the module comment
    above `PROBE_COVERAGE_RULE_COMMIT` for the subject set and the boundary."""

    GUIDE = "docs/impl-guides/fixture-impl-guide-20990101-0000.md"

    def guide(self, *, bullets: str | None = None) -> str:
        body = bullets or (
            "- [ ] The revert probe on `tools/x.py` reddens a named test.\n"
            "- [ ] A second probe reddens the shared reader.\n"
            "- [ ] The third probe covers the entry point.\n"
            "- [ ] Ruff and mypy are clean.\n"
        )
        return (
            "# Fixture guide\n\n"
            "### IMPL-01: probe the guard\n\n"
            "#### What to do\n\n1. Implement it.\n\n"
            "#### Definition of Done\n\n"
            f"{body}\n"
            "#### Scope\n\n- Files: none\n\n"
            "### IMPL-02: something else\n\n"
            "#### Definition of Done\n\n- [ ] Ruff is clean.\n"
        )

    def report(
        self, *, probe_rows: str = "", reasons: str = "", dod: str = "DoD 4/4"
    ) -> str:
        return (
            "# Implementation Report\n\n"
            "## Card results\n\n"
            "| Card | Outcome | Evidence |\n"
            "|------|---------|----------|\n"
            f"| `{self.GUIDE}#IMPL-01` | implemented | `abc1234`; {dod} |\n\n"
            f"{reasons}"
            "## Probe results\n\n"
            "| Probe | Card | Target | Payload (old → new) | Command | Verdict "
            "| Reddened (set difference) |\n"
            "|---|---|---|---|---|---|---|\n"
            f"{probe_rows}"
            "\n## Deviations from plan\n\nnone\n"
        )

    def row(self, probe: str, note: str = "") -> str:
        return (
            f"| `{probe}` | `{self.GUIDE}#IMPL-01`{note} | `tools/x.py` | "
            "`probe-payload:v1:abc` | `run-probes` | match | `test_name` |\n"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_three_named_probes_with_one_row_name_the_two_uncovered_bullets(
        self,
    ) -> None:
        errors = probe_coverage_errors(
            self.report(probe_rows=self.row("PROBE-01")),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(len(errors), 2, errors)
        self.assertTrue(all(f"{self.GUIDE}#IMPL-01" in error for error in errors))
        self.assertIn("DoD bullet 2", errors[0])
        self.assertIn("DoD bullet 3", errors[1])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_adding_the_two_rows_clears_it(self) -> None:
        rows = "".join(self.row(f"PROBE-0{index}") for index in (1, 2, 3))
        self.assertEqual(
            probe_coverage_errors(
                self.report(probe_rows=rows), guides={self.GUIDE: self.guide()}
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_one_stated_reason_per_uncovered_bullet_clears_it(self) -> None:
        reasons = (
            f"- No probe owed — `{self.GUIDE}#IMPL-01` DoD 2: the reader has no "
            "falsifiable payload.\n"
            f"- No probe owed — `{self.GUIDE}#IMPL-01` DoD 3: the entry point is "
            "generated.\n\n"
        )
        self.assertEqual(
            probe_coverage_errors(
                self.report(probe_rows=self.row("PROBE-01"), reasons=reasons),
                guides={self.GUIDE: self.guide()},
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_blank_stated_reason_does_not_clear_it(self) -> None:
        reasons = f"- No probe owed — `{self.GUIDE}#IMPL-01` DoD 2, 3: \n\n"
        errors = probe_coverage_errors(
            self.report(probe_rows=self.row("PROBE-01"), reasons=reasons),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(len(errors), 2, errors)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_grouped_row_covers_only_the_bullets_it_names(self) -> None:
        rows = self.row("PROBE-01", note=" DoD 1, 2")
        errors = probe_coverage_errors(
            self.report(probe_rows=rows), guides={self.GUIDE: self.guide()}
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("DoD bullet 3", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_quoted_probe_word_manufactures_no_owed_row(self) -> None:
        bullets = (
            "- [ ] `python3 references/scratch_workspace.py run-probes` is documented.\n"
            "- [ ] Ruff and mypy are clean.\n"
        )
        self.assertEqual(
            probe_coverage_errors(
                self.report(dod="DoD 2/2"),
                guides={self.GUIDE: self.guide(bullets=bullets)},
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_card_with_no_probe_bullet_keeps_an_empty_probe_table_legal(self) -> None:
        bullets = "- [ ] Ruff is clean.\n- [ ] mypy is clean.\n"
        report = self.report(dod="DoD 2/2")
        guides = {self.GUIDE: self.guide(bullets=bullets)}
        self.assertEqual(probe_coverage_errors(report, guides=guides), [])
        self.assertEqual(dod_figure_errors(report, guides=guides), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_unevidenced_probe_bullet_lowers_the_dod_ceiling(self) -> None:
        errors = dod_figure_errors(
            self.report(probe_rows=self.row("PROBE-01"), dod="DoD 4/4"),
            guides={self.GUIDE: self.guide()},
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("above the 2 DoD bullets", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_lowered_figure_passes(self) -> None:
        self.assertEqual(
            dod_figure_errors(
                self.report(probe_rows=self.row("PROBE-01"), dod="DoD 2/4"),
                guides={self.GUIDE: self.guide()},
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_figure_above_the_bullet_count_errors_independently_of_probes(
        self,
    ) -> None:
        bullets = "- [ ] Ruff is clean.\n- [ ] mypy is clean.\n"
        guides = {self.GUIDE: self.guide(bullets=bullets)}
        report = self.report(dod="DoD 3/3")
        self.assertEqual(probe_coverage_errors(report, guides=guides), [])
        errors = dod_figure_errors(report, guides=guides)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("above the 2 DoD bullets", errors[0])

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_committed_corpus_is_scoped_at_the_rule_commit(self) -> None:
        corpus = tracked_report_corpus(
            PROBE_COVERAGE_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                "no Git work tree, or "
                f"{PROBE_COVERAGE_RULE_COMMIT} does not resolve here"
            )
        post, pre = corpus
        guides = tracked_guide_texts()
        self.assertTrue(guides, "no tracked guide is readable")
        # The pre-rule floors read the **ungated** corpus; see the identical guard on
        # `ReportedArtifactIsCarriedOrDeviatedTests` above and
        # `sweeping_the_whole_corpus`.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(pre),
                PRE_RULE_PROBE_COVERAGE_REPORT_FLOOR,
                "the pre-boundary implementation-report corpus collapsed, so this "
                "sweep is reading a set it no longer recognises",
            )
            self.assertGreaterEqual(
                sum(
                    1
                    for _record, text in pre
                    if probe_coverage_errors(text, guides=guides)
                ),
                PRE_RULE_PROBE_COVERAGE_VIOLATION_FLOOR,
                "the frozen pre-rule set no longer yields the uncovered probes "
                "measured at the boundary, so the reader has stopped matching rather "
                "than the corpus having improved",
            )
            self.assertGreaterEqual(
                sum(
                    1 for _record, text in pre if dod_figure_errors(text, guides=guides)
                ),
                PRE_RULE_DOD_FIGURE_VIOLATION_FLOOR,
                "the frozen pre-rule set no longer yields the inflated DoD figures "
                "measured at the boundary, so the figure reader has stopped matching",
            )
        offenders = {
            record: errors
            for record, text in post
            if (
                errors := probe_coverage_errors(text, guides=guides)
                + dod_figure_errors(text, guides=guides)
            )
        }
        self.assertEqual(
            offenders, {}, f"post-rule reports break the rule: {offenders}"
        )


INSTALLATION_RULE_COMMIT = (
    # IV-02 (`…-1410-verify-report-20260906-1707.md`), repaired in round 11: the
    # sibling of `PROBE_COVERAGE_RULE_COMMIT` above — same misdeclared sweep, now
    # `CORPUS_SWEEP_SCOPE`, boundary moved to the same commit for the same reason.
    # Moving it forward from `37d2668` re-classifies exactly one committed
    # implementation report, `…-1410-impl-report-20260906-1619.md`, which does not
    # violate this rule; the move buys the boundary its meaning and strands no live
    # offender.
    "8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21"
)


PRE_RULE_INSTALLATION_REPORT_FLOOR = 135


PRE_RULE_INSTALLATION_VIOLATION_FLOOR = 114


INSTALLATION_FIELD = "Installation"


INSTALLATION_FIELD_LINE = re.compile(rf"^- \*\*{INSTALLATION_FIELD}:\*\*(?P<value>.*)$")


INSTALLATION_TRACKED = re.compile(r"(?i)^tracked\s+(?P<count>\d+)$")


INSTALLATION_FIRST_SEGMENT = re.compile(r"^`(?P<segment>[^`\n]+)`(?:\s|$)")


def _installation_value(text: str) -> str | None:
    """The report's reader-visible `Installation` field value, or None when absent."""
    for line in reader_visible_markdown(text).visible:
        if match := INSTALLATION_FIELD_LINE.match(line.strip()):
            return match.group("value").strip()
    return None


def installation_field_errors(text: str) -> list[str]:
    """Errors for the `Installation` evidence field of one implementation report.

    Three admissible shapes, and nothing else: `not applicable` for a round that changed
    no skill directory; a tracked count paired with one entry per agent whose installed
    count equals it; and, for an agent deliberately skipped (`SKIP_CODEX=1`), that
    agent's skip reason in place of its count. A blank value is not a skip reason — it is
    the unfalsifiable form the field exists to replace — so it errors.
    """
    value = _installation_value(text)
    if value is None:
        return [f"the implementation report carries no `{INSTALLATION_FIELD}` field"]
    first_segment = INSTALLATION_FIRST_SEGMENT.match(value)
    stripped = (
        first_segment.group("segment").strip()
        if first_segment is not None
        else value.strip("` ")
    )
    if not stripped:
        return [f"`{INSTALLATION_FIELD}` records a blank value"]
    if stripped.lower() == "not applicable":
        return []
    items = [item.strip().strip("`").strip() for item in stripped.split(";")]
    tracked_match = INSTALLATION_TRACKED.match(items[0]) if items else None
    if tracked_match is None:
        return [
            f"`{INSTALLATION_FIELD}` records no `tracked N` count, so no agent's "
            "installed count is comparable to anything"
        ]
    tracked = tracked_match.group("count")
    agents = items[1:]
    if not agents:
        return [
            f"`{INSTALLATION_FIELD}` records `tracked {tracked}` and no agent, so the "
            "count it records is compared against nothing"
        ]
    errors: list[str] = []
    for entry in agents:
        agent, _, reading = entry.partition(" ")
        agent = agent.rstrip(":")
        reading = reading.strip()
        if not agent or not reading:
            errors.append(
                f"`{INSTALLATION_FIELD}` entry `{entry}` records no agent and reading"
            )
            continue
        if reading.isdigit() and reading != tracked:
            errors.append(
                f"`{INSTALLATION_FIELD}`: agent `{agent}` reports {reading} installed "
                f"against {tracked} tracked"
            )
    return errors


class InstallationEvidenceFieldTests(unittest.TestCase):
    """IV-02: a post-boundary implementation report records installation, and unequal
    counts error naming the agent. See the module comment above
    `INSTALLATION_RULE_COMMIT` for the subject set and the boundary."""

    def report(self, field: str | None) -> str:
        line = "" if field is None else f"- **{INSTALLATION_FIELD}:** {field}\n"
        return (
            "# Implementation Report\n\n"
            "## Summary\n"
            "- **Result commit:** `abc1234`\n"
            f"{line}"
            "\n## Card results\n\nnone\n"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_unequal_counts_error_once_naming_the_agent(self) -> None:
        errors = installation_field_errors(
            self.report("tracked 29; claude 29; codex 20")
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("`codex`", errors[0])
        self.assertIn("20", errors[0])
        self.assertIn("29", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_equal_counts_produce_no_error(self) -> None:
        self.assertEqual(
            installation_field_errors(self.report("tracked 29; claude 29; codex 29")),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_not_applicable_produces_no_error(self) -> None:
        self.assertEqual(installation_field_errors(self.report("not applicable")), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_only_the_leading_evidence_segment_is_interpreted(self) -> None:
        self.assertEqual(
            installation_field_errors(
                self.report(
                    "`not applicable` — no skill directory was added, renamed or removed"
                )
            ),
            [],
        )
        self.assertEqual(
            installation_field_errors(
                self.report(
                    "`tracked 29; agent 29` — ./install.sh exited 0 and linked both agents"
                )
            ),
            [],
        )
        errors = installation_field_errors(
            self.report(
                "`tracked 29; agent 20` — the explanatory prose is not evidence"
            )
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("`agent`", errors[0])
        self.assertIn("20", errors[0])
        self.assertIn("29", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_omitted_field_is_exactly_one_error(self) -> None:
        errors = installation_field_errors(self.report(None))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(INSTALLATION_FIELD, errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_deliberately_skipped_agent_records_its_reason(self) -> None:
        self.assertEqual(
            installation_field_errors(
                self.report("tracked 29; claude 29; codex skipped (SKIP_CODEX=1)")
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_blank_value_fails(self) -> None:
        errors = installation_field_errors(self.report(""))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("blank", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_count_with_no_agent_is_compared_against_nothing(self) -> None:
        errors = installation_field_errors(self.report("tracked 29"))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("no agent", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_value_that_records_no_tracked_count_errors(self) -> None:
        errors = installation_field_errors(self.report("ran ./install.sh"))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("tracked N", errors[0])

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_committed_corpus_is_scoped_at_the_rule_commit(self) -> None:
        corpus = tracked_report_corpus(
            INSTALLATION_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {INSTALLATION_RULE_COMMIT} does not resolve here"
            )
        post, pre = corpus
        # The pre-rule floors read the **ungated** corpus; see
        # `sweeping_the_whole_corpus`.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(pre),
                PRE_RULE_INSTALLATION_REPORT_FLOOR,
                "the pre-boundary implementation-report corpus collapsed, so this "
                "sweep is reading a set it no longer recognises",
            )
            self.assertGreaterEqual(
                sum(1 for _record, text in pre if installation_field_errors(text)),
                PRE_RULE_INSTALLATION_VIOLATION_FLOOR,
                "the frozen pre-rule set no longer yields the omissions measured at "
                "the boundary, so the reader has stopped matching rather than the "
                "corpus having improved",
            )
        offenders = {
            record: errors
            for record, text in post
            if (errors := installation_field_errors(text))
        }
        self.assertEqual(
            offenders, {}, f"post-rule reports break the rule: {offenders}"
        )


class LiveWaveGateFieldTests(unittest.TestCase):
    """The wave-gate field reader over the live post-rule implementation reports.

    Moved from `tests/test_worker_terminal_record.py`, a module no gate runs (OP-01 of
    `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`): a
    staged report missing its `Wave gate exit status` passed every gate its role selects
    and failed only the whole tree. Here the staged gate narrows the sweep to the staged
    report and keeps its per-report ceiling; the fixture tests stay in that module.
    """

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_live_post_rule_reports_fit_their_per_report_ceiling(self) -> None:
        # Imported here: that module imports the first shard, which imports this one.
        from tests.test_worker_terminal_record import (
            live_wave_gate_field_sweep,
            wave_gate_field_ceiling,
            wave_gate_field_ceiling_failures,
        )

        live = live_wave_gate_field_sweep()
        recorded = wave_gate_field_ceiling()
        # The floors read the ungated corpus; see `sweeping_the_whole_corpus`.
        if sweeping_the_whole_corpus():
            self.assertEqual(len(live), 12)
            self.assertEqual(set(live), set(recorded))
            self.assertEqual(
                trimmed_guide_plan_baseline(recorded, live),
                recorded,
                "every recorded ceiling must still be produced by the live reader",
            )
        self.assertEqual(wave_gate_field_ceiling_failures(live, recorded), [])
