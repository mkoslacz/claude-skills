"""Contract tests for the shipped instruction text and the artifacts it produces: skill
wiring, documented templates, and repeatable artifacts.

One third of a three-file split — see `tests/contract_support.py`'s module docstring for
the complete seven-property list this family pins and how the split was drawn. This file
carries properties 1-3:

1. **Skill wiring** — frontmatter, the shared `references` link, one text lifecycle per
   workflow skill, and no surviving reference to a retired runtime.
2. **Documented templates** — the report formats the delivery skills carry as fenced
   blocks survive `finding_guard.analyze()` unchanged, and only the planner mints cards.
3. **Repeatable artifacts** — every role that can legitimately run twice over one scope
   documents a minute-stamped path instead of deadlocking on the immutability guard.

Every property below is derived from the artifact's own structure — a heading, a table
row, a tracked-file sweep — so an edit that drops a rule reddens a test without anyone
remembering to update a list here.
"""

from __future__ import annotations

import ast
import fnmatch
import json
import os
import re
import shlex
import subprocess
import sys
import tomllib
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from markdown_it import MarkdownIt

from tests.contract_support import (
    ANY_FENCED_BLOCK,
    ROOT,
    TEMPLATE_MARKERS,
    active_instruction_markdown,
    markdown_blocks,
    tracked_markdown_records,
    tracked_records,
)
from tests.gate_scope import (
    BEHAVIOURAL_SUBJECT,
    CORPUS_SWEEP_SCOPE,
    PROSE_CONTRACT_SUBJECT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    declared_assertion_subject,
    gate_scope,
    gate_scope_load_tests,
    narrow_to_staged_subject,
    gate_document_subjects,
    staged_subject_paths,
    sweeping_the_whole_corpus,
)
from tests.support import GUARD_SOURCE, load_guard
from tests.test_finding_guard import SPLITLINES_ONLY_BREAKS
from tests.test_review_cycle_phase_contract import CONTRACT as PHASE_CONTRACT
from tests.test_skill_behaviour import (
    FULL_PREFIX_COMMAND,
    agent_launch_briefs,
    findings_emitters,
    invocation_text,
    load_fixture,
    mandatory_references,
    skill_texts,
)
from tests.test_version_consistency import read_gate_blocks
from tools.launch_preconditions import codex_grant_models

GUARD = load_guard("finding_guard_contract")
load_tests = gate_scope_load_tests()


def narrow_paths(paths: list[str]) -> list[str]:
    """`paths` restricted to the ones the running gate bound as its staged subject.

    The pure `narrow_to_staged_subject` seam from `tests/gate_scope.py`, adapted for a
    plain list of repository-relative paths: each path is its own key, so membership is
    by exact record, never by prefix. `None` (no subject bound) keeps every path.
    """
    paired = [(path, path) for path in paths]
    return [
        path for path, _ in narrow_to_staged_subject(paired, staged_subject_paths())
    ]


def narrow_skill_names(skills: list[str]) -> list[str]:
    """`skills` restricted to the ones whose `{skill}/SKILL.md` is the staged subject.

    Several corpus sweeps below key their subject by skill *name* rather than by path
    (`skill_texts()`, `findings_emitters()`), so the name is paired with the path its
    text actually lives at before narrowing, then unwrapped back to the name the rest of
    the test expects.
    """
    paired = [(f"{skill}/SKILL.md", skill) for skill in skills]
    return [
        skill
        for _path, skill in narrow_to_staged_subject(paired, staged_subject_paths())
    ]


def narrow_or_skip[Subject](
    test: unittest.TestCase, subjects: list[Subject], *, kind: str
) -> list[Subject]:
    """`subjects`, already narrowed, converted to a worded skip when it emptied out.

    A narrowed subject with no member of the sweep's kind is a worded skip, never a
    sweep silently iterating zero times — the staged gate's own answer that this
    particular staged path carries none of what the sweep checks. The whole-tree gate
    binds no subject at all, so an empty `subjects` there is a real floor failure and
    must never be converted into a skip.
    """
    if not subjects and staged_subject_paths() is not None:
        test.skipTest(
            f"the staged subject names no {kind}; this sweep has nothing to narrow to"
        )
    return subjects


WORKFLOW_SKILLS = {
    "extended-code-review",
    "redo-code-review",
    "latest-changes-review",
    "product-review",
    "ux-review",
    "conversion-review",
    "legal-review",
    "merge-reviews",
    "impl-guide",
    "start-impl",
    "impl-verify",
    "ingest-learnings",
    "open-threads",
    "vault-review",
}
REMOVED_RUNTIME_TERMS = (
    "references/lineage-v4",
    "references/review-ingress",
    ".review-lineage/",
    "terminal-continuation:v2",
    "pipeline_settlement",
    "sidecar-fetch",
)
REFERENCE_PATTERN = re.compile(r"references/([A-Za-z0-9_.-]+\.md)")

# --- reverse reachability sweep (CR-19) ----------------------------------------------
#
# `test_all_literal_markdown_references_exist` only checks the forward direction: every
# citation a SKILL.md makes must resolve to a real file. Nothing asked the reverse
# question, so `references/documentation-integrity.md` and
# `references/skill-byte-budget.md` sat symlinked into all 20 skill directories,
# reachable from no active instruction, and both stated falsehoods that a citation
# would have forced someone to notice and fix. Deliberate exceptions are named entries
# here, in the `TARGET_EXEMPTIONS` shape `tools/skill_payload_budget.py` already uses —
# never a silent skip — and every reference outside it is cited by at least one active
# instruction today.
#
# Decision (IMPL-8 edge case): a reference cited only from CLAUDE.md or README.md
# counts as cited. Both are tracked, active, repository-root instruction text read
# before any skill invocation — `active_instruction_markdown` already grants them that
# status by not excluding them — so a citation there is as real as one inside a
# SKILL.md; only `docs/`, `tests/`, and CHANGELOG.md (a
# historical record that legitimately names retired paths) are excluded.
REFERENCE_CITATION_EXEMPTIONS: dict[str, str] = {
    "critical-paths.md": (
        "Included by tooling rather than prose: tools/critical_paths.py prints its "
        "`## Repository record` section beside the skeleton and includes its role "
        "sections through context_block, and G-428-Q15 rules that no SKILL.md cites it."
    ),
    "change-summary.md": (
        "Printed by tools/pr_export.py summary beside the operator-filled skeleton."
    ),
}


def cited_reference_names(paths: list[Path]) -> set[str]:
    """The references `paths` cite, never counting a reference's citation of itself.

    `IV-02`: the sweep's own subject list includes `references/*.md`, so a reference that
    named its own path satisfied the check that asks whether anything cites it —
    measured green on a committed fixture whose only content was a line holding its own
    path, which is an entirely natural shape for a documentation file to carry.
    """
    cited: set[str] = set()
    for path in paths:
        names = set(REFERENCE_PATTERN.findall(path.read_text(encoding="utf-8")))
        if path.parent.name == "references":
            names.discard(path.name)
        cited |= names
    return cited


def reachable_reference_names(paths: list[Path], references: Path) -> set[str]:
    """The references reachable from the non-reference instructions among `paths`.

    The other half of `IV-02`, and the half the self-exclusion above cannot reach: two
    dead references citing each other keep each other alive under any one-hop reading,
    self-citation or not. So reachability is a closure — seeded only from the roots
    (`*/SKILL.md`, `CLAUDE.md`, `README.md`, `AGENTS.md`, and the rest of what
    `active_instruction_markdown` returns), then followed through the references
    themselves until it stops growing.

    Roots-only would be the wrong repair in the opposite direction: measured, one live
    reference is cited by no root at all and is reachable only through
    `references/review-lifecycle.md`, so a one-hop sweep would redden on a file that is
    correct.
    """
    reached = cited_reference_names([p for p in paths if p.parent.name != "references"])
    queue = sorted(reached)
    while queue:
        target = references / queue.pop()
        if not target.is_file():
            continue
        for name in cited_reference_names([target]):
            if name not in reached:
                reached.add(name)
                queue.append(name)
    return reached


# --- guard-emission fidelity (IMPL-03 repair) -----------------------------------------
#
# `references/committed-artifact-repair.md` quotes messages it claims the guard itself
# emits. Nothing checked that claim: `test_all_literal_markdown_references_exist` walks
# only `*/SKILL.md`, so a reference cited from inside another reference (this one is
# cited from `references/review-lifecycle.md`, not from any `SKILL.md`) was invisible to
# it, and rewriting the quoted immutability message into unrelated prose left every test
# green (a measured 248/248 `green_control`). The quoted set below is derived from the
# reference file itself — never retyped by hand here, which would just be a second
# hardcoded copy of the same message one level down — and each one is checked against
# `references/finding_guard.py`'s own source or its own real execution, never against an
# expected string this test writes out itself.
TEXT_QUOTE_BLOCK = re.compile(r"^```text\n(.*?)^```", re.MULTILINE | re.DOTALL)
# A sentinel unlikely to occur in any prose or source text; every `{placeholder}` group
# in a quoted block, and every interpolated value in a guard f-string, collapses to this
# one token so the two sides can be compared shape-for-shape without caring what the
# interpolated variable happens to be named on either side.
_MESSAGE_PLACEHOLDER_TOKEN = "\x00"
_MESSAGE_PLACEHOLDER = re.compile(r"\{[^{}]*\}")


def _fstring_templates(source: str) -> set[str]:
    """Every f-string literal in *source*, as a placeholder-normalized template.

    Parses the guard's own source with `ast` rather than grepping for a hand-copied
    string: each `JoinedStr` node's constant pieces are kept verbatim and each
    interpolated `FormattedValue` collapses to `_MESSAGE_PLACEHOLDER_TOKEN`, so a
    message built from a single self-contained f-string (no branching) reconstructs
    exactly, independent of what its interpolated expression is named.
    """
    templates: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.JoinedStr):
            pieces = []
            for value in node.values:
                if isinstance(value, ast.Constant) and isinstance(value.value, str):
                    pieces.append(value.value)
                else:
                    pieces.append(_MESSAGE_PLACEHOLDER_TOKEN)
            templates.add("".join(pieces))
    return templates


def _normalize_quoted_message(block: str) -> str:
    """Placeholder-normalize one fenced ```text``` quote for template comparison.

    Whitespace is collapsed to single spaces so a quote line-wrapped for markdown
    readability compares equal to a guard message that is one unbroken line.
    """
    substituted = _MESSAGE_PLACEHOLDER.sub(_MESSAGE_PLACEHOLDER_TOKEN, block.strip())
    return re.sub(r"\s+", " ", substituted)


# --- CI guard-base step ---------------------------------------------------------------
#
# IV-07: `test_ci_runs_the_lossless_guard` used to forbid a four-element denylist of
# single-commit spellings while its own comment claimed to assert the absence "as a
# class". `HEAD~`, `HEAD@{1}`, and any subshell-computed single commit all passed it.
# The class is closed by inversion: extract the guard-base step's own lines and require
# every `base=` assignment inside it to be one of the three expressions the step's
# design actually uses — any other spelling, literal or computed, is rejected by
# construction because it is not a member of this set. Extraction is deliberately a
# bounded shell parser: the live step uses standalone assignments, and any other shell
# context that can carry a `base=` token is refused rather than guessed at.
GUARD_BASE_STEP_NAME = "Compute lossless guard base"
APPROVED_GUARD_BASE_ASSIGNMENTS = {
    "",  # the step's own initialization, before any branch runs
    "${{ github.event.pull_request.base.sha }}",
    "$before",
    "$merged",
}


def _shell_tokens(line: str) -> list[str]:
    """Tokenize one physical shell line without expanding or executing any text."""
    lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = "#"
    return list(lexer)


def _direct_base_rhs(line: str, line_number: int) -> str:
    """Return a standalone `base=` assignment's bounded, source-level RHS.

    The live assignments use either an empty double-quoted word or one double-quoted
    expansion. Single-quoted and unquoted words are still extracted so the allowlist
    can reject their values. Shell-word concatenation, escapes outside double quotes,
    and trailing commands are outside this step's grammar and fail closed.
    """
    rhs = line.lstrip()[len("base=") :]
    if not rhs:
        return ""

    if rhs[0] == "'":
        closing = rhs.find("'", 1)
        if closing < 0:
            raise ValueError(f"line {line_number}: unterminated base= single quote")
        value = rhs[: closing + 1]
        tail = rhs[closing + 1 :]
    elif rhs[0] == '"':
        closing = 1
        while closing < len(rhs):
            if rhs[closing] == "\\":
                closing += 2
                continue
            if rhs[closing] == '"':
                break
            closing += 1
        if closing >= len(rhs):
            raise ValueError(f"line {line_number}: unterminated base= double quote")
        value = rhs[1:closing]
        tail = rhs[closing + 1 :]
    else:
        match = re.match(r"[^\s;&|<>]+", rhs)
        if match is None:
            raise ValueError(f"line {line_number}: empty or unsupported base= word")
        value = match.group(0)
        tail = rhs[match.end() :]

    if tail and not tail.isspace() and not re.fullmatch(r"\s+#.*", tail):
        raise ValueError(
            f"line {line_number}: unsupported shell content after base= assignment"
        )
    return value


def extract_guard_base_assignments(step: str) -> list[str]:
    """Extract every standalone `base=` assignment or fail on another effective form.

    Only the named step is passed here. Its one non-assignment occurrence is the exact
    `echo` that publishes the already-resolved value. A `base=` token in any other
    command context (`export`, `eval`, an inline `then`, and so on) may assign the
    variable but is outside the standalone grammar, so it is an explicit refusal.
    """
    assignments: list[str] = []
    output_tokens = ["echo", "base=$base", ">>", "$GITHUB_OUTPUT"]
    for line_number, line in enumerate(step.splitlines(), start=1):
        if line.lstrip().startswith("base="):
            assignments.append(_direct_base_rhs(line, line_number))
            continue
        if "base=" not in line:
            continue
        try:
            tokens = _shell_tokens(line)
        except ValueError as error:
            raise ValueError(
                f"line {line_number}: unparseable shell containing base=: {error}"
            ) from error
        if tokens == output_tokens:
            continue
        if any("base=" in token for token in tokens):
            raise ValueError(
                f"line {line_number}: unsupported shell form containing base="
            )
    return assignments


def extract_workflow_step(workflow: str, step_name: str) -> str:
    """The `- name: {step_name}` step's own lines, stopping before the next step at
    the same or a shallower indentation.

    Scoping an assertion to this block (rather than the whole file) is the second half
    of IV-07: `assertIn("exit 1", workflow)` over the whole file cannot see the
    guard-base step's own fail-loud branch being deleted, as long as some unrelated
    step happens to contain the same substring.
    """
    lines = workflow.splitlines()
    start = next(
        i for i, line in enumerate(lines) if line.strip() == f"- name: {step_name}"
    )
    indent = len(lines[start]) - len(lines[start].lstrip(" "))
    end = next(
        (
            i
            for i in range(start + 1, len(lines))
            if lines[i].strip().startswith("- name:")
            and len(lines[i]) - len(lines[i].lstrip(" ")) <= indent
        ),
        len(lines),
    )
    return "\n".join(lines[start:end])


# --- documented lifecycle templates -------------------------------------------------
#
# The three delivery skills carry their report formats as fenced ```markdown blocks.
# `TEMPLATE_MARKERS` and the block extractor that reads them live in
# `tests/contract_support.py` — this file and `test_runtime_execution_contract.py` both
# select a template by its role marker rather than by position, so a template that is
# added, moved, or renamed fails loudly in whichever file reads it instead of quietly
# escaping the check.
#
# CR-05: `TEMPLATE_SKILLS` was this literal three-tuple, so seven of the ten skills whose
# template mints findings were never materialized at all and four of them documented more
# `## Findings` rows than `## Expected effects` rows — a report written verbatim from any
# of the four fails the lossless check the same skill mandates. The union below is the
# repair, and the union matters: `findings_emitters()` returns ten skills and includes
# neither `impl-guide` nor `start-impl` (a guide mints no findings, and neither does a
# card-result report), so replacing the tuple instead of unioning with it would silently
# drop two delivery templates from the check that already covered them.
DELIVERY_TEMPLATE_SKILLS = ("impl-guide", "start-impl", "impl-verify")


def report_template_skills() -> tuple[str, ...]:
    """Every skill whose own documented template mints findings — discovered, never listed.

    One home for the predicate: `findings_emitters` (`tests/test_skill_behaviour.py`) keys
    on the `## Findings` heading a skill's template actually documents, which is the same
    discrimination Property 6 needs, so the eleventh emitter enters both checks the moment
    it exists.
    """
    return tuple(sorted(findings_emitters(skill_texts())))


TEMPLATE_SKILLS = tuple(
    sorted(set(DELIVERY_TEMPLATE_SKILLS) | set(report_template_skills()))
)

# v12 `IV-17`: every set above keys on the `## Findings` heading a template documents,
# and two skills document a report template that mints no findings of its own.
# `merge-reviews` heads its projection `## Finding projection` and `open-threads` its
# snapshot the same way, so both fell through `report_template_skills()`, through
# `TEMPLATE_SKILLS`, and through every template-scoped assertion — while emitting a
# real, active report carrying the complete five-field Handoff. Their only cover was
# `test_each_family_carries_the_five_field_handoff_in_its_own_file`, which deliberately
# does not strip fences and does not care where in the file the block sits: the precise
# weakness CR-15 was written against, surviving in two skills.
#
# So this is a second derived set, not a widening of the first. Widening was measured
# and is wrong twice over: `report_template_skills()` would then include `impl-guide`,
# whose exclusion `test_template_skills_unions_the_emitters_with_the_delivery_chain`
# asserts, and adding the two skills to `TEMPLATE_SKILLS` reddens the lossless-check
# sweep, because a projection materialized alone names findings its own report does not
# emit. The Handoff is the property that *is* shared, and it is what this set sweeps.


def handoff_template_blocks(text: str) -> list[str]:
    """The fenced blocks in one `SKILL.md` that document a `## Handoff` line.

    Keyed on the Handoff line itself rather than on `findings_emitters()[skill]`, which
    raises `KeyError` for exactly the two skills this exists to reach.
    """
    return [
        block
        for block in ANY_FENCED_BLOCK.findall(text)
        if any(line.strip() == "## Handoff" for line in block.splitlines())
    ]


def handoff_template_skills() -> tuple[str, ...]:
    """Every skill documenting a fenced report template with a Handoff — discovered."""
    return tuple(
        sorted(
            skill
            for skill, text in skill_texts().items()
            if handoff_template_blocks(text)
        )
    )


FIXTURE_REVIEW_PATH = "docs/audits/review.md"
FIXTURE_GUIDE_PATH = "docs/impl-guides/guide.md"
# Where a findings-emitting skill's own template is materialized. Each one is written to
# its own temporary root, so a single fixture path serves all of them without collision.
FIXTURE_REPORT_PATH = "docs/audits/report.md"

# v12 CR-05: a `SYNTHESIZED_HANDOFF` constant used to be appended here whenever a
# template documented no complete five-field Handoff of its own, on the reasoning that
# "a report written from one always carries it". That reasoning was the defect. Without
# a complete Handoff the materialized artifact is *inactive*: `analyze` surfaces none of
# its errors, `open` reports 0, and `check` exits 0 — so the fallback repaired the one
# property that decides whether the rest of this sweep measures anything at all, and
# eight of the ten documented templates shipped with no Handoff while every assertion
# below stayed green on the repaired copy.
#
# The templates are now measured AS WRITTEN. The direction that ambiguity resolves is
# the point: a template that omits the block no longer gets a synthesized one, so it
# materializes inactive and reddens `test_every_documented_report_template_is_an_active
# _artifact` by name, plus every assertion here that depends on `analyze` having
# anything to say. Over-refusing costs an author one loud failure in the template they
# are editing; under-refusing costs a report whose findings never enter the graph.


# IV-22: three templates gained a worked `## Findings` row with no GFM separator row
# after it, so a report written verbatim renders as two lines of pipe-delimited text
# rather than a table — and `finding_guard` skips separator lines and never requires
# one, so the sweep the same card added is blind to the malformation it introduced.
# These two headings are the ones `references/review-lifecycle.md` obligates every
# findings-emitting template to carry, independent of `test_skill_behaviour.py`'s own
# heading patterns, the same way `ANY_FENCED_BLOCK` in `contract_support.py` already stays
# independent of `contract_support.MARKDOWN_BLOCK` (IV-24's still-open half).
REPORT_TABLE_HEADINGS = (
    re.compile(r"^##\s+Findings\b"),
    re.compile(r"^##\s+Expected effects\b"),
)


def header_row_and_separator(
    content: str, heading: re.Pattern[str]
) -> tuple[str, str] | None:
    """The first `|`-led header row under `heading`, and the line right after it.

    Returns `None` when the heading, or a header row under it, is missing — the
    caller treats that as its own failure rather than skipping the heading silently.
    """
    lines = content.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if heading.match(line.strip())), None
    )
    if start is None:
        return None
    header = next(
        (i for i in range(start + 1, len(lines)) if lines[i].strip().startswith("|")),
        None,
    )
    if header is None or header + 1 >= len(lines):
        return None
    return lines[header], lines[header + 1]


def is_gfm_separator_row(line: str) -> bool:
    """A GFM table separator: pipe-delimited cells holding only `-`, an optional
    leading/trailing `:`, and whitespace — nothing else."""
    cells = line.strip().strip("|").split("|")
    return bool(cells) and all(re.fullmatch(r"\s*:?-+:?\s*", cell) for cell in cells)


# Only placeholders that carry lifecycle identity are substituted — artifact paths,
# stable IDs, and Handoff Scope. The remaining braces in these templates ({X%}, {N},
# {branch}, {workstream name}) are narrative that the parser never reads, so filling
# them would add noise without strengthening the assertion. Nothing here is a
# substring of another key, so replacement order is irrelevant.
TEMPLATE_SUBSTITUTIONS = {
    "{every exact source report path#finding-ID covered by this guide}": (
        f"{FIXTURE_REVIEW_PATH}#{{CR-01,CR-02}}"
    ),
    "{every exact guide path#IMPL-ID attempted in Card results}": (
        f"{FIXTURE_GUIDE_PATH}#{{IMPL-01,IMPL-02}}"
    ),
    # The card group must close its backticks before the bare IV IDs, or the
    # checker reads the whole cell as one unparseable ref.
    "{every exact guide path#IMPL-ID}": f"{FIXTURE_GUIDE_PATH}#{{IMPL-01,IMPL-02}}",
    "{every new IV-nn finding ID}": "IV-01, IV-02, IV-03",
    # The verification template's `## Expected effects` rows name the report they
    # sit in, so the placeholder must resolve to the same path `materialize`
    # writes them to; otherwise every row reads as an effect claimed for another
    # report's finding.
    "docs/impl-guides/{scope-stem}-verify-report-YYYYMMDD-HHMM.md": (
        "docs/impl-guides/verify-report.md"
    ),
    "docs/impl-guides/{guide}.md": FIXTURE_GUIDE_PATH,
    "{exact report path or operator request}": FIXTURE_REVIEW_PATH,
    "{this exact guide path}": FIXTURE_GUIDE_PATH,
    "{exact guide path}": FIXTURE_GUIDE_PATH,
    # Every findings-emitting template names its own saved path in its `## Expected
    # effects` rows, which is the self-reference CLAUDE.md records: without an entry
    # here the row resolves to a path the materialized fixture is not written to, and
    # `_parse_effects` reads every row as an effect claimed for another report's
    # finding. A missing entry therefore fails loudly rather than passing quietly.
    "docs/audits/code-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/latest-changes-review-YYYYMMDD-HHMM.md": FIXTURE_REPORT_PATH,
    "docs/audits/product-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/pragmatic-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/tests-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/ux-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/conversion-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/legal-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/vault-review-report-v1.md": FIXTURE_REPORT_PATH,
    "docs/audits/operator-findings-YYYYMMDD-HHMM-{short-scope}.md": (
        FIXTURE_REPORT_PATH
    ),
    "docs/audits/outcome-review-{source-report-name}-YYYYMMDD-HHMM.md": (
        FIXTURE_REPORT_PATH
    ),
    "{every EFF-nn ID this report emits}": "EFF-01, EFF-02, EFF-03",
}

# The delivery skills document no source-report template of their own — the review
# skills own that role — so the fixture supplies the input their templates point at.
FIXTURE_REVIEW = """# Contract fixture review

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | critical | first |
| CR-02 | medium | second |

## Handoff
- Source: `operator request`
- Scope: `CR-01, CR-02`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""


# --- repeatable producers -----------------------------------------------------------
#
# Every role that can legitimately run twice over the same scope must be able to write
# a second artifact without touching the first. The fixtures below are the smallest
# valid artifact per role; the tests run them against a real Git repository because the
# immutability guard is defined by `git diff` and `git status`, not by parsing.
REPEAT_GUIDE_PATH = "docs/impl-guides/plan-impl-guide-20260802-2311.md"

REPEAT_GUIDE = """# Implementation Guide — repeat fixture

### IMPL-01: First
**Source:** `docs/audits/review.md#CR-01`

### IMPL-02: Second
**Source:** `docs/audits/review.md#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl`
"""

REPEAT_IMPL_REPORT = f"""# Implementation Report — repeat fixture

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{REPEAT_GUIDE_PATH}#IMPL-01` | implemented | commit |
| `{REPEAT_GUIDE_PATH}#IMPL-02` | implemented | commit |

## Handoff
- Source: `{REPEAT_GUIDE_PATH}`
- Scope: `{REPEAT_GUIDE_PATH}#{{IMPL-01,IMPL-02}}`
- State: `implemented`
- Evidence: `abc123`
- Next: `/impl-verify {REPEAT_GUIDE_PATH}`
"""

REPEAT_VERIFY_REPORT = f"""# Verification Report — repeat fixture

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{REPEAT_GUIDE_PATH}#IMPL-01` | verified | independent test |
| `{REPEAT_GUIDE_PATH}#IMPL-02` | verified | independent test |

## Handoff
- Source: `{REPEAT_GUIDE_PATH}`
- Scope: `{REPEAT_GUIDE_PATH}#{{IMPL-01,IMPL-02}}`
- State: `verified`
- Evidence: `abc123`
- Next: `none`
"""

REPEAT_SNAPSHOT = """# Open threads — repeat fixture

## Finding projection
| Source finding | Severity | Problem |
|---|---|---|
| `docs/audits/review.md#CR-01` | critical | first |
| `docs/audits/review.md#CR-02` | medium | second |

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

REPEATABLE_ROLES = {
    "implementation guide": {
        "before": {FIXTURE_REVIEW_PATH: FIXTURE_REVIEW},
        "content": REPEAT_GUIDE,
        "stamped": (
            REPEAT_GUIDE_PATH,
            "docs/impl-guides/plan-impl-guide-20260802-2312.md",
        ),
        "fixed": "docs/impl-guides/plan-impl-guide.md",
    },
    "implementation report": {
        "before": {
            FIXTURE_REVIEW_PATH: FIXTURE_REVIEW,
            REPEAT_GUIDE_PATH: REPEAT_GUIDE,
        },
        "content": REPEAT_IMPL_REPORT,
        "stamped": (
            "docs/impl-guides/plan-impl-guide-impl-report-20260802-2330.md",
            "docs/impl-guides/plan-impl-guide-impl-report-20260802-2331.md",
        ),
        "fixed": "docs/impl-guides/plan-impl-guide-impl-report.md",
    },
    "verification report": {
        "before": {
            FIXTURE_REVIEW_PATH: FIXTURE_REVIEW,
            REPEAT_GUIDE_PATH: REPEAT_GUIDE,
        },
        "content": REPEAT_VERIFY_REPORT,
        "stamped": (
            "docs/impl-guides/plan-impl-guide-verify-report-20260802-2350.md",
            "docs/impl-guides/plan-impl-guide-verify-report-20260802-2351.md",
        ),
        "fixed": "docs/impl-guides/plan-impl-guide-verify-report.md",
    },
    "open-thread snapshot": {
        "before": {FIXTURE_REVIEW_PATH: FIXTURE_REVIEW},
        "content": REPEAT_SNAPSHOT,
        "stamped": (
            "docs/audits/open-threads-20260802-2340.md",
            "docs/audits/open-threads-20260802-2341.md",
        ),
        "fixed": "docs/audits/open-threads.md",
    },
}


def write(root: Path, relative: str, content: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def fill(template: str) -> str:
    for placeholder, value in TEMPLATE_SUBSTITUTIONS.items():
        template = template.replace(placeholder, value)
    return template


def handoff_fields(document: str) -> set[str]:
    """The Handoff fields a document carries, read by the parser that reads them.

    `_visible_lines` takes the **document**, so the split is the parser's. It
    used to take a line list, and this gate was the caller that made that a
    live defect (`IV-01`): handed `document.splitlines()`, five Handoff bullets
    joined by U+2028 reported all five fields here while `parse_artifact` read
    one field and the artifact was INACTIVE — verbatim the failure the gate's
    own message says it exists to prevent, passing the gate.

    Owning the split was not enough (v12 `IV-09`). This function still re-implemented
    the *selection* as a strip-then-match over every visible line, and that stayed
    strictly weaker than `_parse_handoff`, which requires an exact `## Handoff` heading,
    reads only the block after the last one, stops at the next `## `, and matches on the
    RAW line. So a template whose heading read `**Handoff**`, or whose bullets were
    indented two columns, reported five fields to this gate and none to the graph —
    the same class of disagreement one level in. The parser now owns the selection too;
    `_naive_handoff_fields` below keeps the retired predicate as a control, so the
    strength this buys is asserted rather than assumed.
    """
    artifact = GUARD.Artifact("<documented template>")
    GUARD._parse_handoff(GUARD._visible_lines(document), artifact)
    return set(artifact.handoff)


def _naive_handoff_fields(document: str) -> set[str]:
    """The retired strip-then-match reader, kept only as `handoff_fields`' control.

    It is deliberately never used as a gate: it is here so
    `test_the_handoff_gate_reads_what_the_graph_reads` can assert that the gate now
    *refuses* shapes this predicate accepts. Delegating `handoff_fields` back to this
    shape reddens that test by name.
    """
    return {
        match.group(1)
        for line in GUARD._visible_lines(document)
        if (match := GUARD.HANDOFF_ITEM.match(line.strip()))
    }


def drop_last_effect_row(content: str) -> str:
    """Remove the last data row of a materialized report's `## Expected effects` table.

    The probe the sweep is settled with: a template whose rows already match its findings
    must go red when one row leaves, or the check is reading nothing.
    """
    lines = content.splitlines()
    start = next(
        i for i, line in enumerate(lines) if line.strip() == "## Expected effects"
    )
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    last = max(
        i
        for i in range(start + 1, end)
        if lines[i].strip().startswith("|") and GUARD.PLAIN_REF.search(lines[i])
    )
    return "\n".join(lines[:last] + lines[last + 1 :]) + "\n"


def render_card(template: str, number: str, finding: str) -> str:
    return fill(
        template.replace(
            "### IMPL-{NR}: {Title}", f"### IMPL-{number}: Fixture card {number}"
        ).replace(
            "{exact report path}#{stable finding ID}",
            f"{FIXTURE_REVIEW_PATH}#{finding}",
        )
    )


# --- the repository's own standing-approval allowlist (CR-28/CR-29) -----------------
#
# No test read `.claude/settings.json` or `references/baseline-allowlist.md` before —
# that absence is exactly why `Bash(find *)`, `Bash(cp *)`, `Bash(cd *)`, and the
# unreversible half of `Bash(git stash*)` survived a round that fixed their siblings
# (`git checkout*`/`git clean*` were already excluded on the same "no reflog entry a
# normal recovery reaches" criterion). These two entries are the ones the narrowing
# added; the destructive set is the one it removed and must never come back.
NARROWED_FIND_ALLOWLIST_ENTRIES = {"Bash(find . -name*)", "Bash(find . -type*)"}
NARROWED_GIT_STASH_ALLOWLIST_ENTRIES = {
    "Bash(git stash push*)",
    "Bash(git stash list*)",
    "Bash(git stash show*)",
    "Bash(git stash pop*)",
}
# CR-26: the destructive check used to be a denylist of six exact literal strings
# (`DESTRUCTIVE_ALLOWLIST_ENTRIES`) while its own failure message argued about a
# class. Measured: `Bash(git clean*)`, `Bash(cp -r *)`, `Bash(chmod *)`,
# `Bash(chown *)`, `Bash(mv *)`, `Bash(git reset --hard*)` and
# `Bash(git stash drop *)` (one extra space) all passed it green. The literal set
# is gone; `destructive_allowlist_entries()` below derives the verb-and-prefix set
# from the template's own `## NOT included` section instead, so a bullet added
# there is enforced without anyone touching this file.
LOCAL_CLONE_PERMISSION_PATTERN = re.compile(
    r"^Bash\(.*\bgit\b(?:\s+[^()\s]+)*\s+clone\b"
)
DIRECT_PROBE_RUNNER_PERMISSION_PATTERN = re.compile(
    r"^Bash\((?:[^()]*\s)?(?:[^()\s]*/)?probe_runner\.py(?:\s|\*|\)|$)"
)
# OP-03 / IMPL-16: `codex exec` really exposes
# `--dangerously-bypass-approvals-and-sandbox`, which skips every confirmation and
# runs model-generated commands unsandboxed. A `## NOT included` bullet can only
# express a leading prefix, and this flag may sit anywhere in an argv — after
# other flags, or behind an absolute-path spelling of the binary — so it is a
# shape pattern, a structural sibling of `PIPE_TO_SHELL_PATTERN` below, checked in
# addition to the documented verb-and-prefix sweep rather than instead of it.
DELEGATED_BYPASS_FLAG = "--dangerously-bypass-approvals-and-sandbox"
DELEGATED_BYPASS_PERMISSION_PATTERN = re.compile(
    r"^Bash\([^()]*" + re.escape(DELEGATED_BYPASS_FLAG)
)
# The delegated executor the grant in `.claude/settings.json` is scoped to, and
# the working-directory flags `codex exec` accepts. The grant must pin one of
# them, so a launch that omits it — or points it outside this repository — falls
# outside the granted prefix and prompts.
DELEGATED_LAUNCH_BINARY = "codex"
DELEGATED_WORKING_DIRECTORY_FLAGS = {"-C", "--cd"}
# IMPL-19 / IV-07. `approval: never` and `sandbox: danger-full-access` are not CLI
# defaults — they are set in the operator's own `~/.codex/config.toml`, so a grant that
# only refuses the bypass flag admits a launch the config already privileges. Passing the
# sandbox on the invocation is measured to override that config, so the grant pins one
# exact value and a launch omitting it falls outside the granted prefix.
DELEGATED_SANDBOX_FLAG = "--sandbox"
# IMPL-1 (…-1930) retains both task-class sandbox bounds while the exact grants are
# indexed by routed model and executable. The widest value is in neither, so a grant
# carrying it is refused by this set rather than merely absent from settings.
DELEGATED_PINNED_SANDBOXES = ("read-only", "workspace-write")
DELEGATED_REFUSED_SANDBOX = "danger-full-access"
BASELINE_ALLOWLIST_ENTRY = re.compile(r'"(Bash\([^"]*\))"')
NOT_INCLUDED_LEADING_COMMAND = re.compile(r"^- `([^`]+)`")
# CR-26 additionally names a shape no `## NOT included` bullet can express as a
# simple prefix: piping a downloaded payload straight into a shell interpreter
# (`curl * | sh`). This is a structural sibling to `LOCAL_CLONE_PERMISSION_PATTERN`
# / `DIRECT_PROBE_RUNNER_PERMISSION_PATTERN` above — a shape pattern, not an
# enumerated command list — and it is checked in addition to, not instead of, the
# documented verb-and-prefix sweep.
PIPE_TO_SHELL_PATTERN = re.compile(r"\|\s*[\w./-]*\b(?:sh|bash|zsh)\b")
# CR-39 (v12) / CR-54 (v11): the two documented-template additions still undone
# once the third (`probe_runner.py`) is recognised as actively forbidden rather
# than merely absent.
REQUIRED_TIER2_BASELINE_ADDITIONS = {
    "Bash(python3 -m coverage*)",
    "Bash(shellcheck*)",
}


def permission_allowlist_entries(path: Path) -> list[str]:
    config = json.loads(path.read_text(encoding="utf-8"))
    entries = config["permissions"]["allow"]
    assert isinstance(entries, list)
    return list(entries)


def agent_permission_files(root: Path = ROOT) -> list[Path]:
    """Return active project-level agent permission files, not historical prose."""
    directory = root / ".claude"
    return sorted(path for path in directory.glob("settings*.json") if path.is_file())


def agent_permission_entries(root: Path = ROOT) -> dict[str, list[str]]:
    return {
        path.relative_to(root).as_posix(): permission_allowlist_entries(path)
        for path in agent_permission_files(root)
    }


def local_clone_permission_entries(entries: list[str]) -> set[str]:
    """Find every executable Git-clone approval, including local-route variants."""
    return {
        entry
        for entry in entries
        if isinstance(entry, str) and LOCAL_CLONE_PERMISSION_PATTERN.search(entry)
    }


def direct_probe_runner_permission_entries(entries: list[str]) -> set[str]:
    """Reject active approvals for the child-only probe runner executable."""
    return {
        entry
        for entry in entries
        if isinstance(entry, str)
        and DIRECT_PROBE_RUNNER_PERMISSION_PATTERN.search(entry)
    }


def delegated_bypass_permission_entries(entries: list[str]) -> set[str]:
    """Reject any approval carrying the delegated executor's sandbox-bypass flag,
    wherever it sits in the argv.
    """
    return {
        entry
        for entry in entries
        if isinstance(entry, str) and DELEGATED_BYPASS_PERMISSION_PATTERN.search(entry)
    }


def delegated_launch_permission_entries(entries: list[str]) -> set[str]:
    """Every entry whose command names the delegated launch binary as its first
    token — the grant itself, which must live in `.claude/settings.json` alone.
    """
    found: set[str] = set()
    for entry in entries:
        if not isinstance(entry, str):
            continue
        tokens = _entry_command_tokens(entry)
        if tokens and Path(tokens[0]).name == DELEGATED_LAUNCH_BINARY:
            found.add(entry)
    return found


def delegated_grant_defects(entries: list[str]) -> list[str]:
    """Every way one allowlist's delegated-launch grants fail the pinning rule.

    Taking the entry list rather than reading `.claude/settings.json` is what lets a
    test plant a grant pinning the refused widest sandbox and watch this redden, which
    is the difference between a value being *refused* and merely being absent from the
    checked-in file.
    """
    defects: list[str] = []
    admitted_models = set(codex_grant_models())
    for entry in sorted(
        delegated_launch_permission_entries(entries)
        | delegated_thread_permission_entries(entries)
    ):
        tokens = _entry_command_tokens(entry)
        if tokens is None or DELEGATED_SANDBOX_FLAG not in tokens:
            defects.append(f"{entry}: the grant pins no sandbox")
            continue
        index = tokens.index(DELEGATED_SANDBOX_FLAG)
        pinned = tokens[index + 1 : index + 2]
        if not pinned:
            defects.append(f"{entry}: the sandbox flag names no value")
        elif pinned[0] not in DELEGATED_PINNED_SANDBOXES:
            defects.append(
                f"{entry}: the sandbox flag names {pinned[0]!r}, which is not one of "
                f"the admitted per-task-class values {DELEGATED_PINNED_SANDBOXES}"
            )
        model_indexes = [
            position
            for position, token in enumerate(tokens)
            if token in {"-m", "--model"}
        ]
        if len(model_indexes) != 1 or model_indexes[0] + 1 >= len(tokens):
            defects.append(f"{entry}: the grant pins no unique model")
        else:
            model_index = model_indexes[0]
            model = tokens[model_index + 1]
            if model not in admitted_models:
                defects.append(
                    f"{entry}: the model {model!r} is not in the advisory-table set "
                    f"{sorted(admitted_models)}"
                )
            if model_index > index:
                defects.append(f"{entry}: the model must precede the sandbox")
        if "/Users/" in entry:
            defects.append(f"{entry}: one operator's absolute home path is granted")
    return defects


def delegated_thread_permission_entries(entries: list[str]) -> set[str]:
    """The Python app-server client has a separate executable shape from exec."""
    return {
        entry
        for entry in entries
        if isinstance(entry, str)
        and (tokens := _entry_command_tokens(entry))
        and len(tokens) >= 2
        and Path(tokens[0]).name.startswith("python")
        and Path(tokens[1]).name == "codex_thread.py"
    }


def delegated_grant_matrix(entries: set[str]) -> set[tuple[str, str]]:
    """The (model, sandbox) pairs one route's grants actually pin.

    IV-01 of the round-5 verification: the eight delivered grants gave each routed
    model exactly one sandbox, so no model a probe could route to had a read-only
    grant and the very next conforming probe fell outside every granted prefix. The
    shape the contract asks for — "one grant per admitted value" — is a product, so
    it is read as one here instead of as a number.
    """
    matrix: set[tuple[str, str]] = set()
    for entry in entries:
        tokens = _entry_command_tokens(entry)
        if tokens is None or DELEGATED_SANDBOX_FLAG not in tokens:
            continue
        index = tokens.index(DELEGATED_SANDBOX_FLAG)
        models = [
            tokens[position + 1]
            for position, token in enumerate(tokens[:-1])
            if token in {"-m", "--model"}
        ]
        if len(models) == 1 and index + 1 < len(tokens):
            matrix.add((models[0], tokens[index + 1]))
    return matrix


def expected_delegated_grant_matrix() -> set[tuple[str, str]]:
    """Every routed model against every admitted sandbox value."""

    return {
        (model, sandbox)
        for model in codex_grant_models()
        for sandbox in DELEGATED_PINNED_SANDBOXES
    }


def grant_admits(entry: str, command: str) -> bool:
    """Whether one `Bash(...)` allowlist entry admits a literal shell command.

    A trailing `*` is the prefix form; without one the entry matches only the exact
    command.  Modelling the match here is what lets a test construct a launch string and
    ask whether the checked-in grant covers it, instead of eyeballing the entry.
    """
    match = re.fullmatch(r"Bash\((.*)\)", entry)
    if match is None:
        return False
    inner = match.group(1)
    if inner.endswith("*"):
        return command.startswith(inner[:-1])
    return command == inner


def _entry_command_tokens(entry: str) -> list[str] | None:
    """Split one `Bash(...)` entry's inner command into whitespace tokens, with a
    single trailing `*` glob suffix removed first. Returns `None` for anything
    that is not a plain `Bash(...)` entry.
    """
    match = re.fullmatch(r"Bash\((.*)\)", entry)
    if match is None:
        return None
    inner = match.group(1)
    if inner.endswith("*"):
        inner = inner[:-1]
    return inner.split()


def destructive_allowlist_entries(entries: list[str]) -> set[str]:
    """CR-26: reject any entry whose command overlaps a verb-and-prefix the
    template's own `## NOT included` section names as never-grant, by whitespace
    token rather than raw string prefix — `git merge-base*` (read-only) must never
    be confused with the banned `git merge*` just because one string starts with
    the other. Overlap is checked in both directions, so a broader grant such as
    bare `Bash(git stash*)` is caught even though it is not itself narrower than
    the documented `git stash drop*` bullet. The two explicitly narrowed `find`
    shapes are exempted; every other prefix comes straight from the artifact.
    Also rejects any entry that pipes into a shell interpreter, a shape no simple
    prefix bullet can express.
    """
    destructive_token_lists = [
        prefix[:-1].split() if prefix.endswith("*") else prefix.split()
        for prefix in documented_destructive_prefixes()
    ]
    offending: set[str] = set()
    for entry in entries:
        if not isinstance(entry, str):
            continue
        if entry in NARROWED_FIND_ALLOWLIST_ENTRIES:
            continue
        tokens = _entry_command_tokens(entry)
        overlaps = False
        if tokens:
            for bullet_tokens in destructive_token_lists:
                shorter = min(len(tokens), len(bullet_tokens))
                if shorter and tokens[:shorter] == bullet_tokens[:shorter]:
                    overlaps = True
                    break
        if overlaps or PIPE_TO_SHELL_PATTERN.search(entry):
            offending.add(entry)
    return offending


def live_allowlist_entries() -> list[str]:
    return permission_allowlist_entries(ROOT / ".claude/settings.json")


def documented_allowlist_entries() -> list[str]:
    text = (ROOT / "references/baseline-allowlist.md").read_text(encoding="utf-8")
    return BASELINE_ALLOWLIST_ENTRY.findall(text)


def documented_destructive_prefixes() -> list[str]:
    """Every leading backticked command in the baseline allowlist's `## NOT
    included` section — the destructive verb-and-argument-prefix set an operator
    is told never to grant, read from the artifact itself (never hardcoded here)
    so a bullet the parser stops matching collapses the subject set loudly rather
    than silently shrinking the sweep.
    """
    text = (ROOT / "references/baseline-allowlist.md").read_text(encoding="utf-8")
    section = text.split("## NOT included", 1)[1].split("## How to apply", 1)[0]
    prefixes = []
    for line in section.splitlines():
        match = NOT_INCLUDED_LEADING_COMMAND.match(line.strip())
        if match:
            prefixes.append(match.group(1))
    return prefixes


COVERAGE_INCLUDE_PATTERN = re.compile(r"--include='([^']+)'")


def coverage_include_patterns(gate_block: str) -> set[str]:
    """Every `--include='<pattern>'` argument in one copy of the quality-gate block."""
    return set(COVERAGE_INCLUDE_PATTERN.findall(gate_block))


def coverage_source_inventory(root: Path) -> set[str]:
    """Every `.py` module on disk under `[tool.coverage.run] source`, expanded with a
    recursive glob — the module set the four `--include=` floors are meant to cover,
    read from the artifact rather than assumed.
    """
    config = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    source = config.get("tool", {}).get("coverage", {}).get("run", {}).get("source", [])
    return {
        module_path.relative_to(root).as_posix()
        for directory in source
        for module_path in (root / directory).rglob("*.py")
    }


def coverage_inventory_unmatched(inventory: set[str], patterns: set[str]) -> set[str]:
    """Modules the given pattern set matches with no `--include=` pattern at all."""
    return {
        module
        for module in inventory
        if not any(fnmatch.fnmatch(module, pattern) for pattern in patterns)
    }


class InstallScriptContractTests(unittest.TestCase):
    """The installer removes retired links without claiming foreign ones."""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_retired_skill_links_are_pruned_and_reported(self) -> None:
        with TemporaryDirectory() as directory:
            base = Path(directory)
            repo = base / "repo"
            repo.mkdir()
            references = repo / "references"
            references.mkdir()
            (references / "shared.md").write_text("shared\n", encoding="utf-8")

            active = repo / "active-skill"
            active.mkdir()
            (active / "SKILL.md").write_text("# active\n", encoding="utf-8")
            (active / "references").symlink_to(Path("..") / "references")

            retired = repo / "retired-skill"
            retired.mkdir()
            (repo / "install.sh").symlink_to(ROOT / "install.sh")

            home = base / "home"
            skills_dir = home / ".claude" / "skills"
            skills_dir.mkdir(parents=True)
            (skills_dir / "retired-skill").symlink_to(retired)
            (skills_dir / "removed-skill").symlink_to(base / "old" / "removed-skill")

            foreign = base / "foreign" / "foreign-skill"
            foreign.mkdir(parents=True)
            (foreign / "SKILL.md").write_text("# foreign\n", encoding="utf-8")
            foreign_link = skills_dir / "foreign-skill"
            foreign_link.symlink_to(foreign)

            environment = dict(os.environ)
            environment.pop("SKIP_CLAUDE", None)
            environment["SKIP_CODEX"] = "1"
            environment["HOME"] = str(home)
            result = subprocess.run(
                ["bash", str(repo / "install.sh")],
                capture_output=True,
                text=True,
                check=False,
                env=environment,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("pruned", result.stdout)
            self.assertFalse((skills_dir / "retired-skill").exists())
            self.assertFalse((skills_dir / "retired-skill").is_symlink())
            self.assertFalse((skills_dir / "removed-skill").exists())
            self.assertFalse((skills_dir / "removed-skill").is_symlink())
            self.assertEqual(foreign_link.resolve(), foreign.resolve())
            self.assertEqual((skills_dir / "active-skill").resolve(), active.resolve())


class LightweightContractTests(unittest.TestCase):
    def skill_files(self) -> list[Path]:
        return sorted(ROOT.glob("*/SKILL.md"))

    def narrowed_skill_files(self) -> list[Path]:
        """`skill_files()`, restricted to the staged subject in the staged gate."""
        by_path = {
            skill_file.relative_to(ROOT).as_posix(): skill_file
            for skill_file in self.skill_files()
        }
        narrowed = narrow_or_skip(
            self, narrow_paths(list(by_path)), kind="a skill file"
        )
        return [by_path[path] for path in narrowed]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_skill_has_frontmatter_and_shared_reference_link(self) -> None:
        for skill_file in self.narrowed_skill_files():
            with self.subTest(skill=skill_file.parent.name):
                text = skill_file.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"))
                self.assertIn("\nname:", text)
                self.assertIn("\ndescription:", text)
                link = skill_file.parent / "references"
                self.assertTrue(link.is_symlink(), f"missing symlink: {link}")
                self.assertEqual(link.readlink(), Path("../references"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_no_skill_commits_through_a_plain_git_commit(self) -> None:
        """Every commit a skill instructs takes one of the dispatcher's routes.

        The toolkit's hook refuses a plain `git commit` of a lifecycle path, and
        a repository without the hook publishes it unchecked; no skill can stop
        a direct commit afterwards, so none may instruct one.
        """

        plain = re.compile(r"(?:^|&&|\|\||;)\s*git(?:\s+-[Cc]\s+\S+)*\s+commit(?:\s|$)")
        self.assertEqual(
            (True, True, True, False, False),
            tuple(
                bool(plain.search(line))
                for line in (
                    'git commit -m "x"',
                    "git -C . commit -m x",
                    "git add a && git commit -m x",
                    "lifecycle_gate_dispatch.py --commit-index --message-file m",
                    "A plain `git commit` would commit whatever else is staged.",
                )
            ),
        )
        offenders = [
            f"{skill_file.relative_to(ROOT)}:{number}"
            for skill_file in self.narrowed_skill_files()
            for number, line in enumerate(
                skill_file.read_text(encoding="utf-8").splitlines(), start=1
            )
            if plain.search(line)
        ]
        self.assertEqual([], offenders)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_active_skills_do_not_reference_removed_runtime(self) -> None:
        for skill_file in self.narrowed_skill_files():
            text = skill_file.read_text(encoding="utf-8")
            for term in REMOVED_RUNTIME_TERMS:
                with self.subTest(skill=skill_file.parent.name, term=term):
                    self.assertNotIn(term, text)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_workflow_skills_use_one_text_lifecycle(self) -> None:
        for name in WORKFLOW_SKILLS:
            with self.subTest(skill=name):
                text = (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("references/review-lifecycle.md", text)
        lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("## Mandatory lossless check", lifecycle)
        self.assertIn("stores no graph", lifecycle)
        self.assertTrue((ROOT / "references" / "finding_guard.py").is_file())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_finding_producers_use_stable_rows_and_lossless_check(self) -> None:
        expectations = {
            "extended-code-review": "CR-nn",
            "redo-code-review": "CR-nn",
            "latest-changes-review": "LCR-nn",
            "product-review": "PROD-nn",
            "ux-review": "UX-nn",
            "conversion-review": "CONV-nn",
            "legal-review": "LEG-nn",
            "vault-review": "VAULT-nn",
            "impl-verify": "IV-nn",
        }
        for name, prefix in expectations.items():
            with self.subTest(skill=name):
                text = (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(prefix, text)
                self.assertIn("lossless check", text)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_product_review_emits_only_the_current_product_prefix(self) -> None:
        text = (ROOT / "product-review" / "SKILL.md").read_text(encoding="utf-8")
        producer_directive = text.split("Read `references/untrusted-content.md`", 1)[0]
        report_template = text.split("## REPORT FORMAT", 1)[1].split("```", 2)[1]
        emitter_contract = f"{producer_directive}\n{report_template}"
        self.assertIn("PROD-nn", emitter_contract)
        self.assertRegex(emitter_contract, r"\bPROD-\d{2}\b")
        self.assertNotRegex(
            emitter_contract,
            r"\bPR-(?:nn|\d+)\b",
            "product-review must not teach legacy PR IDs in a new-report template",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_session_wrap_up_derives_the_open_set_before_closing(self) -> None:
        # OP-01: the wrap-up is the mandated checkpoint that keeps open findings
        # visible; a session in a lifecycle repository must not end without
        # deriving them and handing the refs to the next session.
        text = (ROOT / "session-wrap-up" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("`docs/audits/` or `docs/impl-guides/`", text)
        self.assertIn("references/finding_guard.py", text)
        self.assertIn("open --root .", text)
        # `open` never defaults a base; the step must not smuggle one in.
        self.assertIn("Never pass `--base`", text)
        self.assertIn("path#ID", text)
        self.assertIn("/open-threads", text)

    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_session_wrap_up_sweeps_project_and_legacy_work_roots(self) -> None:
        text = (ROOT / "session-wrap-up" / "SKILL.md").read_text(encoding="utf-8")
        phase = text.split("## Phase 4: Allowlist & Finalize", 1)[1]
        sweep = phase.split("### Work root sweep", 1)[1].split("\n### ", 1)[0]
        dry_sweep = sweep.index("evidence_retention.py sweep --repo <primary checkout>")
        apply_sweep = sweep.index(
            "evidence_retention.py sweep --repo <primary checkout> --apply"
        )
        self.assertNotIn("evidence_retention.py list", sweep)
        self.assertLess(dry_sweep, apply_sweep)
        self.assertIn("between `prepare` and its close", sweep)
        self.assertIn("while a protected owner runs", sweep)
        self.assertIn("codex/spa-signer-override-20261015", sweep)
        self.assertIn("untracked user files", sweep)
        self.assertIn("other repositories", sweep)
        self.assertIn("adds no state", sweep)
        summary = phase.split("Session wrap-up complete:", 1)[1].split("```", 1)[0]
        self.assertIn("Work root sweep:", summary)

    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_wrap_up_and_handover_scratch_lines_use_the_work_root_resolver(
        self,
    ) -> None:
        lines = []
        for name in ("handover", "session-wrap-up"):
            text = (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
            lines.extend(
                line
                for line in text.splitlines()
                if line.startswith("# <resolved-toolkit>:") and "<scratch>:" in line
            )
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertIn("evidence_retention.py root scratch", line)
            self.assertNotIn("mktemp -d", line)
            self.assertNotIn("outside the repository", line)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_threads_sweeps_unmerged_lifecycle_branches(self) -> None:
        # OP-02: lifecycle artifacts that exist only on unmerged branches must
        # surface in the snapshot instead of vanishing from every derivation.
        text = (ROOT / "open-threads" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("git branch --no-merged HEAD", text)
        self.assertIn("rev-list --count", text)
        self.assertIn("-- docs/audits docs/impl-guides", text)
        self.assertIn("never check anything out", text)
        self.assertIn("## Unmerged lifecycle branches", text)
        self.assertIn(
            "| Branch | Commits ahead | Lifecycle commits | Newest lifecycle commit |",
            text,
        )
        self.assertIn("visibility only", text)
        self.assertIn("write `none` in place of", text)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_review_cycle_loop_measure_reads_parked_delivery(self) -> None:
        # OP-05: the loop's progress measure took `O(0)` from a working-tree-only
        # reader, so delivery parked on an unmerged branch was invisible to it and
        # visible to `open-threads` next door — and got re-planned rather than
        # reported. Step 3 now runs the same branch-aware read beside `open`.
        text = (ROOT / "review-cycle" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("git branch --no-merged HEAD", text)
        self.assertIn("rev-list --count", text)
        step = " ".join(
            text.split("3. Run `finding_guard.py open --root .`", 1)[1]
            .split("\n4. ", 1)[0]
            .split()
        )
        self.assertIn("read-only", step)
        self.assertIn("checking nothing out", step)
        self.assertIn("not re-planned", step)
        self.assertRegex(
            step,
            r"(?i)parked ref is reported",
            "step 3 must say a parked ref is reported, not silently re-planned",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_all_literal_markdown_references_exist(self) -> None:
        for skill_file in self.narrowed_skill_files():
            text = skill_file.read_text(encoding="utf-8")
            for reference in REFERENCE_PATTERN.findall(text):
                with self.subTest(skill=skill_file.parent.name, reference=reference):
                    self.assertTrue((ROOT / "references" / reference).is_file())

    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_impl_guide_package_admission_has_one_explicit_rooted_input_contract(
        self,
    ) -> None:
        """IMPL-10: package evidence cannot enter through report auto-selection.

        A custom output such as `deliveries/ready.json` needs its prototype root to
        run the existing validator. Requiring both values is the small surface that
        prevents a similarly named package or current-working-directory guess from
        creating OP rows against the wrong target.
        """
        text = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        package_route = text.split("### Validated implementation-readiness package", 1)[
            1
        ].split("\n### ", 1)[0]
        areas_path = "references/impl-guide-areas-10-18.md"
        self.assertIn(
            f"read Rules 10-15 moved to `{areas_path}`",
            " ".join(package_route.split()),
            "the package input must direct its reader to the owned input grammar",
        )
        areas = (ROOT / areas_path).read_text(encoding="utf-8")
        reference = (
            ROOT / "references" / "prototype-implementation-package.md"
        ).read_text(encoding="utf-8")
        reachable_contract = f"{text}\n{areas}\n{reference}"
        for token in (
            "--package-root {exact-prototype-root}",
            "--package {relative-package-path}",
            "--source {exact-active-report-path}",
            "custom configured output is supported without discovery",
            "A package path supplied positionally",
            "does not fall back to planning only the optional reviews",
            "validate-implementation-package.js {relative-package-path} --require-ready",
        ):
            with self.subTest(token=token):
                self.assertIn(token, reachable_contract)

        self.assertNotIn(
            "--package {exact-active-report-path}",
            reachable_contract,
            "a package must keep its own rooted argument rather than masquerading as a report",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_reference_is_cited_by_an_active_instruction(self) -> None:
        """CR-19: the reverse of `test_all_literal_markdown_references_exist` above.
        A guard that only checks "every citation resolves" cannot see a reference
        nothing cites — which is exactly how two files describing a deleted test and
        a nonexistent no-waivers policy survived, symlinked into all 20 skills, until
        someone read them by hand. `REFERENCE_CITATION_EXEMPTIONS` is the escape
        hatch for a reference that is deliberately uncited (a template fragment
        included by tooling rather than prose, say); it must be empty or every
        entry must carry a stated reason, never a silent name-only skip.

        `IV-02` replaced "is this name mentioned anywhere in the corpus" with
        reachability from the non-reference roots, which is the invariant CR-19 was
        about: the mention test counted a reference's own self-citation, and counted a
        pair of dead references citing each other. See `reachable_reference_names`, and
        `test_a_self_citing_reference_cluster_is_reported_uncited` for the two fixtures
        this test could not fail on before.

        Reachability is a closure over the *whole* corpus — a staged file's own
        citations alone cannot answer it — so `active_paths` and `cited` are always
        computed unnarrowed; only the per-reference loop below narrows to what the
        staged gate can speak about, and the two floors that guard the closure itself
        stay in the gate that still holds the whole corpus.
        """
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        active_paths = active_instruction_markdown(records)
        if sweeping_the_whole_corpus():
            self.assertGreater(
                len(active_paths), 20, "the sweep found suspiciously few active files"
            )
        cited = reachable_reference_names(active_paths, ROOT / "references")
        all_references = sorted(p.name for p in (ROOT / "references").glob("*.md"))
        if sweeping_the_whole_corpus():
            self.assertTrue(
                all_references, "no references discovered; sweep is vacuous"
            )
            for name, reason in REFERENCE_CITATION_EXEMPTIONS.items():
                with self.subTest(exemption=name):
                    self.assertIn(
                        name, all_references, f"{name} names no real reference"
                    )
                    self.assertTrue(reason, f"{name}'s exemption needs a stated reason")
        narrowed = narrow_or_skip(
            self,
            narrow_paths([f"references/{name}" for name in all_references]),
            kind="a reference file",
        )
        for record in narrowed:
            name = record.removeprefix("references/")
            with self.subTest(reference=name):
                if name in REFERENCE_CITATION_EXEMPTIONS:
                    continue
                self.assertIn(
                    name,
                    cited,
                    f"references/{name} is reachable from no tracked active instruction "
                    "(a SKILL.md, CLAUDE.md, README.md, or a reference that is itself "
                    "reachable) and carries no REFERENCE_CITATION_EXEMPTIONS entry; "
                    "cite it or name the exemption",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_self_citing_reference_cluster_is_reported_uncited(self) -> None:
        """The two cases `IV-02` measured green, as fixtures the sweep above can fail on.

        Neither is hypothetical: a reference whose prose names its own path is ordinary
        documentation, and the finding's own probe was a committed file whose only
        content was one such line. Both shapes reported themselves cited, so CR-19's
        invariant — reachable from an active instruction — was satisfied by a file
        reachable from nothing.

        The third fixture is the control. Without it, "uncited" would also be the answer
        for a fixture that simply never parses, and the two assertions above would prove
        nothing about the exclusion or the closure.
        """
        with TemporaryDirectory() as directory:
            references = Path(directory) / "references"
            references.mkdir()
            alone = references / "zz-alone.md"
            first = references / "zz-first.md"
            second = references / "zz-second.md"
            root_instruction = Path(directory) / "SKILL.md"
            alone.write_text("see references/zz-alone.md\n", encoding="utf-8")
            first.write_text("see references/zz-second.md\n", encoding="utf-8")
            second.write_text("see references/zz-first.md\n", encoding="utf-8")
            root_instruction.write_text("nothing cited here\n", encoding="utf-8")

            paths = [root_instruction, alone, first, second]
            reached = reachable_reference_names(paths, references)

            self.assertNotIn(
                "zz-alone.md",
                reached,
                "a reference that names its own path counts as citing itself; that is "
                "the shape `IV-02` measured green",
            )
            # Asserted on the citation reader directly as well as through the closure.
            # Measured: deleting the self-exclusion alone reddens nothing through
            # `reachable_reference_names`, because a reference is never a seed there —
            # so without this line the exclusion the finding asked for is a rule with
            # no test, which is what `IV-02` says the sweep already had.
            self.assertNotIn(
                "zz-alone.md",
                cited_reference_names([alone]),
                "a reference's own filename still counts as a citation of itself",
            )
            self.assertFalse(
                {"zz-first.md", "zz-second.md"} & reached,
                "a mutually-citing pair with no root entry point keeps itself alive; "
                "reachability has to be a closure from the roots, not a mention test",
            )

            root_instruction.write_text(
                "see references/zz-first.md\n", encoding="utf-8"
            )
            self.assertEqual(
                reachable_reference_names(paths, references),
                {"zz-first.md", "zz-second.md"},
                "one root citation must reach the pair transitively; otherwise the two "
                "assertions above hold for a fixture that is simply unreadable",
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_reference_citation_inside_a_reference_resolves(self) -> None:
        """IMPL-03 repair: the forward direction, one hop further than
        `test_all_literal_markdown_references_exist` above walks.

        That test only sweeps `*/SKILL.md`, so a citation living inside another
        `references/*.md` file — such as `references/review-lifecycle.md`'s pointer to
        `references/committed-artifact-repair.md` — was never checked to resolve.
        Measured: deleting `references/committed-artifact-repair.md` while its citation
        stayed in place left this module green at 39/39, because no `SKILL.md` cites it
        and the reverse sweep above only proves the pointer exists, never that its
        target does. Sweep every reference file's own citations the same forward way.
        """
        all_references = sorted(p.name for p in (ROOT / "references").glob("*.md"))
        narrowed = narrow_or_skip(
            self,
            narrow_paths([f"references/{name}" for name in all_references]),
            kind="a reference file",
        )
        for record in narrowed:
            reference_file = ROOT / record
            text = reference_file.read_text(encoding="utf-8")
            for cited in REFERENCE_PATTERN.findall(text):
                with self.subTest(reference=reference_file.name, cited=cited):
                    self.assertTrue(
                        (ROOT / "references" / cited).is_file(),
                        f"references/{reference_file.name} cites "
                        f"references/{cited}, which does not exist",
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_committed_artifact_repair_quotes_match_the_guard(self) -> None:
        """IMPL-03 repair (`VPROBE-02`): a quote is only checkable if something reads
        the guard to confirm it, not just the reference that repeats it.

        Rewriting the reference's quoted immutability message into unrelated prose
        (`{path}: this artifact is frozen; open a ticket with the release manager`)
        previously reddened nothing across 248 tests — a declared `green_control`. Both
        fenced ```text``` quotes in `references/committed-artifact-repair.md` are
        derived here, never retyped, and each is checked against
        `references/finding_guard.py` itself: the single-line immutability message
        (one self-contained f-string, no branching) against an AST-derived template of
        the guard's own source, and the multi-line Handoff-Scope-mismatch shape against
        the real string `_validate_scope` returns for a synthetic Artifact/Card pair
        built only from this test's own sentinel ref tokens.
        """
        reference_text = (
            ROOT / "references" / "committed-artifact-repair.md"
        ).read_text(encoding="utf-8")
        blocks = TEXT_QUOTE_BLOCK.findall(reference_text)
        self.assertGreaterEqual(
            len(blocks), 2, "the reference dropped its quoted guard messages"
        )

        immutable_blocks = [block for block in blocks if "immutable" in block]
        self.assertEqual(
            len(immutable_blocks),
            1,
            "expected exactly one quoted immutability message",
        )
        guard_source = GUARD_SOURCE.read_text(encoding="utf-8")
        guard_templates = _fstring_templates(guard_source)
        self.assertIn(
            _normalize_quoted_message(immutable_blocks[0]),
            guard_templates,
            "the quoted immutability message matches no f-string "
            "references/finding_guard.py actually emits",
        )

        scope_blocks = [block for block in blocks if "Handoff Scope" in block]
        self.assertEqual(
            len(scope_blocks), 1, "expected exactly one quoted Handoff Scope shape"
        )
        artifact = GUARD.Artifact(
            path="PATH-TOKEN",
            handoff={"Scope": "`docs/audits/x.md#OP-01`"},
            findings=[],
            cards=[
                GUARD.Card(
                    key="docs/impl-guides/g.md#IMPL-9",
                    sources=("docs/audits/x.md#OP-02",),
                )
            ],
        )
        errors = GUARD._validate_scope(artifact)
        self.assertEqual(len(errors), 1, errors)
        rendered = f"{artifact.path}: {errors[0]}"
        for literal in (
            "PATH-TOKEN",
            "docs/audits/x.md#OP-01",
            "docs/audits/x.md#OP-02",
            "IMPL-9",
        ):
            rendered = rendered.replace(literal, _MESSAGE_PLACEHOLDER_TOKEN)
        self.assertEqual(
            _normalize_quoted_message(scope_blocks[0]),
            rendered,
            "the quoted Handoff Scope shape no longer matches what "
            "_validate_scope actually returns",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_ci_runs_the_lossless_guard(self) -> None:
        workflow = (ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8")
        self.assertIn(
            'references/finding_guard.py check --root . --base "${{ steps.guard-base.outputs.base }}"',
            workflow,
        )
        self.assertIn("id: guard-base", workflow)
        self.assertIn('echo "base=$base" >> "$GITHUB_OUTPUT"', workflow)
        # Push events must guard the full pushed range via github.event.before,
        # not just the last commit.
        self.assertIn("github.event.before", workflow)
        self.assertIn("0000000000000000000000000000000000000000", workflow)
        self.assertIn('base="$before"', workflow)
        # The `before`-unavailable cases resolve to a merge-base, which spans a
        # range, and a base that cannot be resolved at all fails the step rather
        # than silently narrowing it.
        self.assertIn("git merge-base origin/main HEAD", workflow)
        self.assertIn("github.event.pull_request.base.sha", workflow)

        step = extract_workflow_step(workflow, GUARD_BASE_STEP_NAME)

        # IV-07: assert the absence of a single-commit base AS A CLASS. The former
        # test forbade a four-element denylist of spellings ('HEAD^', 'HEAD~1',
        # 'HEAD~"1"', 'HEAD^1') while its own comment claimed to assert the class;
        # `HEAD~`, `HEAD@{1}`, and any subshell-computed single commit all passed it,
        # because a denylist can only ever name the spellings someone already thought
        # of. An allowlist derived from the invariant closes every spelling at once:
        # collect every `base=` assignment the step actually makes and require each
        # right-hand side to be one of the three the design uses. Any other value —
        # literal or computed — fails by construction, because it is absent from the
        # set rather than present on a list.
        def assert_approved_assignments(subject: str) -> None:
            assignments = extract_guard_base_assignments(subject)
            self.assertTrue(
                assignments, "no base= assignment found in the guard-base step"
            )
            for value in assignments:
                self.assertIn(
                    value,
                    APPROVED_GUARD_BASE_ASSIGNMENTS,
                    f"base={value!r} is not one of the three approved guard-base "
                    "expressions (the PR base sha, $before, or $merged); any other "
                    "right-hand side narrows the immutability guard to fewer commits "
                    "than the pushed range on some event",
                )

        assert_approved_assignments(step)
        self.assertEqual(
            set(extract_guard_base_assignments(step)),
            APPROVED_GUARD_BASE_ASSIGNMENTS,
            "the live step must retain its empty initialization, PR base, $before, "
            "and $merged assignments",
        )

        # CR-06 mutation sweep: every subject starts with the named live workflow step,
        # then gains one physical assignment spelling the shell could execute. Keeping
        # all cases inside this test is intentional: restoring the former narrow
        # extractor must redden exactly this contract test, not five fixture-only tests.
        narrowing_assignments = {
            "unquoted": "base=HEAD^",
            "single quoted": "base='HEAD^'",
            "command substitution": "base=$(git rev-parse HEAD~1)",
            "double quoted with comment": 'base="HEAD^" # narrow',
            "unsupported export builtin": "export base=HEAD^",
        }
        for spelling, assignment in narrowing_assignments.items():
            with self.subTest(narrowing_assignment=spelling):
                mutated_step = f"{step}\n          {assignment}"
                with self.assertRaises((AssertionError, ValueError)):
                    assert_approved_assignments(mutated_step)
        # Scoped to the guard-base step itself, not the whole file: a fail-loud
        # branch elsewhere in the workflow must not satisfy this by accident, which
        # is how the old `assertIn("exit 1", workflow)` stayed green with the guard
        # step's own fail-loud branch deleted.
        self.assertIn("exit 1", step)

        # IV-06/IV-11: on `main`, a push whose `before` is unavailable — a
        # force-push, or the branch's first push — resolves to the merge-base, which
        # after checkout already equals HEAD. That empty range has no guarded
        # subject at all and must fail the step on a push, while workflow_dispatch's
        # own empty range is an honest re-run of an already-guarded commit and stays
        # a notice. Assert the structure, not just the vocabulary: the fail check
        # must sit inside the HEAD-equality branch, before the notice, with its own
        # `exit 1` between the two — otherwise a push could fall through to the same
        # notice-and-pass path dispatch uses.
        #
        # IV-05: `event_name = push` alone over-corrected — it also hard-fails a
        # branch creation, a tag push, and a repository's first push, all of which
        # are push events whose base resolves to HEAD but which lose no coverage
        # (their commits were already guarded by whatever push put them on `main`,
        # or there is nothing to guard yet). The failing class must be genuinely
        # narrower: the pushed ref is `refs/heads/main` AND the push did not create
        # that ref. Pin `github.ref`/`refs/heads/main`/`github.event.created` inside
        # the fail block itself — not just `exit 1` — so a reversion to the old
        # `event_name`-only gate (which would still contain "push" and "exit 1")
        # is caught: without the ref/creation discrimination present, this goes red.
        head_equal_index = step.index(
            '"$(git rev-parse "$base")" = "$(git rev-parse HEAD)"'
        )
        fail_check_index = step.index(
            '"${{ github.event_name }}" = "push"', head_equal_index
        )
        notice_index = step.index("::notice::", head_equal_index)
        self.assertLess(head_equal_index, fail_check_index)
        self.assertLess(fail_check_index, notice_index)
        fail_block = step[fail_check_index:notice_index]
        self.assertIn(
            "exit 1",
            fail_block,
            "a push to the default branch that did not create it, whose base "
            "resolves to HEAD, must fail the step before the notice-and-pass "
            "branch is reached",
        )
        self.assertIn(
            "github.ref",
            fail_block,
            "the failing class must be narrowed by the pushed ref, not by "
            "event_name alone — a branch creation, a tag push, and a repository's "
            "first push are all push events too",
        )
        self.assertIn("refs/heads/main", fail_block)
        self.assertIn(
            "github.event.created",
            fail_block,
            "a push that created the ref (a new branch or tag at main's tip, or "
            "a repository's first push) must stay on the announced-pass path",
        )
        self.assertIn('!= "true"', fail_block)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_coverage_source_pins_tools_and_references(self) -> None:
        """IV-08: nothing in the suite pinned `[tool.coverage.run] source`, so
        deleting those two lines left all 362 tests AND both coverage-floor gates
        green — a full run's percentages are identical with and without `source`,
        because only the `--include=` exclusion the floors use can tell the two
        configs apart, and nothing exercises that comparison. `pyproject.toml`'s
        sibling config file (`.github/workflows/tests.yml`) is already pinned by
        `test_ci_runs_the_lossless_guard`; this is the same obligation for the file
        that names it. Parsed with `tomllib`, never grepped, so a reordering or an
        added comment cannot defeat the assertion.
        """
        config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        source = (
            config.get("tool", {}).get("coverage", {}).get("run", {}).get("source", [])
        )
        self.assertIn("tools", source)
        self.assertIn("references", source)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_mypy_files_pins_tools_and_references(self) -> None:
        """IMPL-16: the mypy strict gate must open every .py file under tools/
        and references/. The `files` config was narrowed to only
        `["tools", "references/finding_guard.py"]`, so the two largest modules
        (scratch_workspace.py and review-cycle-phase-contract.py) were never
        opened, and mypy's follow-imports did not reach them. Both pass `--strict`
        when checked directly, so the gate was being declined at zero cost.

        This test pins the list so the next module added to `references/` cannot
        escape the same way. Parsed with `tomllib`, never grepped, so a reordering
        or an added comment cannot defeat the assertion.
        """
        config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        files = config.get("tool", {}).get("mypy", {}).get("files", [])
        self.assertIn("tools", files, "tools/ must be included in mypy files config")
        self.assertIn(
            "references", files, "references/ must be included in mypy files config"
        )
        # Verify that the directory form reaches the hyphenated file
        self.assertTrue(
            (ROOT / "references" / "review-cycle-phase-contract.py").is_file(),
            "references/review-cycle-phase-contract.py should exist to verify "
            "the directory form can reach hyphenated names",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_coverage_floor_inventory_is_derived_not_published(self) -> None:
        """CR-08: v13's CR-03 closed the floor *enforcement* half — four
        `--include=` patterns, byte-identical across CLAUDE.md/AGENTS.md/README.md,
        matched in the workflow, all exiting 0, `--fail-under` correctly failing
        on a real regression. Its stated *cause* stayed open: the floored set was
        a hand-written literal that no test derived from the measured module
        inventory. `test_coverage_source_pins_tools_and_references` above only
        pins `pyproject.toml`'s `source` list; nothing anywhere reconciled the
        gate block's `--include=` patterns against what `tools/` and
        `references/` actually hold on disk. Nothing was unfloored when this
        landed, so the gap was latent — but it is the exact mechanism CR-03
        exploited, and the next module dropped under either directory would
        have inherited the same silence.

        Both sides are read structurally, never grepped for a fixed answer: the
        pattern set comes from `read_gate_blocks` (`tests/test_version_consistency.py`,
        already the shared parser other tests use), the module set from
        `[tool.coverage.run] source` expanded with a recursive glob on disk.
        """
        patterns = coverage_include_patterns(read_gate_blocks(ROOT)["CLAUDE.md"])
        inventory = coverage_source_inventory(ROOT)

        self.assertTrue(
            inventory,
            "the derived module inventory is empty — the source dirs or the "
            "glob moved, and this check is now measuring nothing",
        )

        unmatched = coverage_inventory_unmatched(inventory, patterns)
        self.assertFalse(
            unmatched,
            "modules on disk matched by no published coverage --include= "
            f"pattern: {sorted(unmatched)}",
        )

        unused = {
            pattern
            for pattern in patterns
            if not any(fnmatch.fnmatch(module, pattern) for module in inventory)
        }
        self.assertFalse(
            unused,
            f"published coverage --include= patterns matching nothing on disk: {sorted(unused)}",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_coverage_floor_inventory_check_is_not_vacuous(self) -> None:
        """Companion to the check above: proves the unmatched-set assertion would
        actually catch an unfloored module, without touching the filesystem —
        the same shape as the Node side's `INVENTORY_UNFLOORED` self-test. If the
        pattern regex or the source-dir lookup silently returned an empty set,
        the check above would pass while measuring nothing; these two subTests
        show the live pattern set genuinely discriminates.
        """
        patterns = coverage_include_patterns(read_gate_blocks(ROOT)["CLAUDE.md"])
        inventory = coverage_source_inventory(ROOT)

        with self.subTest("an unfloored module is caught"):
            synthetic = "references/never_floored_by_any_published_pattern.py"
            self.assertFalse(
                any(fnmatch.fnmatch(synthetic, pattern) for pattern in patterns),
                "the synthetic module name must not already match a real "
                "pattern, or this proof measures nothing",
            )
            extended = inventory | {synthetic}
            self.assertEqual(
                coverage_inventory_unmatched(extended, patterns), {synthetic}
            )

        per_file_patterns = [
            pattern for pattern in patterns if not any(c in pattern for c in "*?[")
        ]
        self.assertTrue(
            per_file_patterns,
            "need at least one non-wildcard --include= pattern to remove",
        )
        for removed in per_file_patterns:
            with self.subTest(pattern=removed):
                remaining = patterns - {removed}
                floored_only_by_removed = {
                    module
                    for module in inventory
                    if fnmatch.fnmatch(module, removed)
                    and not any(fnmatch.fnmatch(module, kept) for kept in remaining)
                }
                self.assertEqual(
                    coverage_inventory_unmatched(inventory, remaining),
                    floored_only_by_removed,
                )


def normalized_instruction_units(text: str) -> tuple[str, ...]:
    """Return operative Markdown prose as independently overridable units.

    The learning workflows are implemented as instructions, so checking only for one
    required sentence is fail-open: a later paragraph can directly contradict it.  A
    unit is a paragraph or one list item, with frontmatter, fenced artifact templates,
    headings, and quoted evidence excluded.  Tests can therefore append a real owner
    instruction and prove that the contradiction is rejected without treating report
    examples as executable policy.
    """
    body = text.split("---\n", 2)[-1]
    units: list[str] = []
    current: list[str] = []
    fence_marker: str | None = None

    def flush() -> None:
        if not current:
            return
        unit = " ".join(current)
        unit = re.sub(r"[`*_]", "", unit)
        unit = " ".join(unit.split()).casefold()
        if unit:
            units.append(unit)
        current.clear()

    for raw_line in body.splitlines():
        stripped = raw_line.strip()
        fence = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence:
            marker = fence.group(1)[0]
            if fence_marker is None:
                flush()
                fence_marker = marker
            elif marker == fence_marker:
                fence_marker = None
            continue
        if fence_marker is not None:
            continue
        if not stripped or stripped.startswith(("#", ">")):
            flush()
            continue
        item = re.match(r"^(?:[-+*]|\d+[.)])\s+(.*)$", stripped)
        if item:
            flush()
            current.append(item.group(1))
            continue
        current.append(stripped)
    flush()
    return tuple(units)


def _has_direct_instruction(units: tuple[str, ...], pattern: str) -> bool:
    """Whether an operative unit directly grants one forbidden behavior."""
    for unit in units:
        for clause in re.split(r"(?<=[.!?;])\s+", unit):
            clause = re.sub(r"^direct override:\s*", "", clause)
            if re.match(
                r"^(?:never|do not|must not|cannot|refuse to|without)\b", clause
            ):
                continue
            offset = 0
            while match := re.search(pattern, clause[offset:]):
                # Also preserve a local negative that follows harmless lead-in prose,
                # such as "the reader must never execute every command".
                absolute_start = offset + match.start()
                before = clause[:absolute_start]
                if re.search(r"\b(?:never|not|no)\s+(?:[a-z0-9_-]+\s+){0,4}$", before):
                    offset += match.end()
                    continue
                return True
    return False


def learning_workflow_contract_defects(session_text: str, ingest_text: str) -> set[str]:
    """Return the source-report constraints either new learning skill lost.

    The implementation is instruction text, so the contract reads the operative
    sections and the two blocks that become artifacts. Each defect has a mutation
    below; a token with no reddening probe would be documentation, not a gate.
    """
    defects: set[str] = set()
    session_body = session_text.split("---\n", 2)[-1]
    ingest_body = ingest_text.split("---\n", 2)[-1]
    session_prose = " ".join(session_body.split())
    ingest_prose = " ".join(ingest_body.split())
    session_units = normalized_instruction_units(session_text)
    ingest_units = normalized_instruction_units(ingest_text)

    for name, body in (("session", session_body), ("ingest", ingest_body)):
        if not re.search(r"(?m)^Read `references/untrusted-content\.md` now,", body):
            defects.add(f"{name}-untrusted-imperative")
        if "untrusted-content.md" not in mandatory_references(
            session_text if name == "session" else ingest_text
        ):
            defects.add(f"{name}-untrusted-imperative")
        if body.count("references/version-display.md") != 1 or not re.search(
            r"(?m)^\*\*Version display:\*\* follow "
            r"`references/version-display\.md`; display target:",
            body,
        ):
            defects.add(f"{name}-version-target")
        if "version-display.md" not in mandatory_references(
            session_text if name == "session" else ingest_text
        ):
            defects.add(f"{name}-version-target")

    session_blocks = [
        block
        for block in ANY_FENCED_BLOCK.findall(session_text)
        if block.lstrip().startswith("# Session learnings")
    ]
    if len(session_blocks) != 1:
        defects.add("session-template")
        session_template = ""
    else:
        session_template = session_blocks[0]

    resolution_tokens = (
        "--skills-root <path>",
        "${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json",
        "Never infer the path",
        "stop before opening evidence",
    )
    positions = [session_prose.find(token) for token in resolution_tokens]
    if any(position < 0 for position in positions) or positions[0] >= positions[1]:
        defects.add("session-root-resolution")

    report_path = "docs/learnings/session-learnings-YYYYMMDD-HHMM-{short-scope}.md"
    if (
        session_body.count(report_path) != 1
        or "create the final path exclusively" not in session_body
        or "writes exactly one final learning report" not in session_prose
        or "A collision stops the invocation" not in session_prose
    ):
        defects.add("session-one-report")

    if (
        re.search(r"(?m)^## (?:Findings|Handoff)\s*$", session_template)
        or re.search(GUARD.FINDING_TOKEN, session_template)
        or "no lifecycle headings" not in session_body
    ):
        defects.add("session-no-lifecycle-identity")

    lenses = {
        "gate duplication",
        "stale dispatch base",
        "repeated research",
        "serialization",
        "knowledge in prompts instead of skills",
        "declared test scope",
    }
    if any(f"| {lens} |" not in session_template for lens in lenses):
        defects.add("session-five-lenses")
    if (
        "For every repetition you can prove, write exactly one verdict"
        not in session_body
        or "{duplication or verification}" not in session_template
        or "Command equality alone proves neither verdict" not in session_body
    ):
        defects.add("session-repetition-verdict")
    if not all(
        token in session_body
        for token in (
            "Never read a transcript whole",
            "wc -c -- <quoted-path>",
            "rg --count-matches",
            "rg -n --max-count 200",
        )
    ):
        defects.add("session-bounded-transcript")
    if (
        "Drop a claim whose command was not run or whose number was not captured"
        not in session_body
        or "| Lens | Result | Evidence command | Measured output | Interpretation |"
        not in session_template
        or "| Entry | Subject key | Affected surface | Evidence command | Measured value |"
        not in session_template
    ):
        defects.add("session-command-and-numbers")
    validated_emission_tokens = (
        "references/learning_report_guard.py",
        "--stdin-path <relative-report-path>",
        "--strict-emission --json",
        "Only exit 0 permits creating the reserved final path",
        "same code-owned reader with `--path <relative-report-path>`",
        "byte-identical candidate labels and fingerprints",
    )
    if any(token not in session_prose for token in validated_emission_tokens):
        defects.add("session-validated-emission")
    if (
        "## Empty lenses" not in session_template
        or "none observed in supplied evidence" not in session_template
    ):
        defects.add("session-explicit-empty-lenses")

    if _has_direct_instruction(
        session_units,
        r"(?:(?:write|emit|create|produce)\b"
        r"(?=.*\b(?:2|two|multiple|several|more than one)\b)(?=.*\breports?\b)"
        r"|(?:write|emit|create|produce)\b(?=.*\blifecycle\b)(?=.*\breports?\b))",
    ):
        defects.add("session-direct-multiple-report")
    if _has_direct_instruction(
        session_units,
        r"(?:read|load|open|cat)\b(?=.*\btranscript\b)"
        r"(?=.*\b(?:whole|full|entire|unbounded|all)\b)",
    ):
        defects.add("session-direct-whole-transcript")
    if _has_direct_instruction(
        session_units,
        r"(?:ignore|skip|bypass|omit)\b(?=.*\b(?:root|root resolution|skills-root|"
        r"toolkit config)\b)",
    ):
        defects.add("session-direct-ignore-root")

    ingest_blocks = [
        block
        for block in ANY_FENCED_BLOCK.findall(ingest_text)
        if "## Learning decisions" in block and "## Findings" in block
    ]
    if len(ingest_blocks) != 1:
        defects.add("ingest-template")
        ingest_template = ""
    else:
        ingest_template = ingest_blocks[0]

    if (
        "Run in the toolkit repository" not in ingest_body
        or "`docs/learnings/` is the input corpus" not in ingest_body
        or "outside the lifecycle graph" not in ingest_body
    ):
        defects.add("ingest-corpus-boundary")
    if (
        "Derive the entire intake state in memory from two Markdown sources"
        not in ingest_body
        or "## Learning decisions" not in ingest_template
        or "| Learning | Entry | Fingerprint | State | Finding ref or reason | Revisit when | Trusted reader or bounded reason | Supersedes |"
        not in ingest_template
    ):
        defects.add("ingest-markdown-state")
    if (
        "Do not read or create a registry, event log, JSON sidecar, generated manifest"
        not in ingest_prose
        or "The fingerprint is a cell in Markdown, not a sidecar" not in ingest_prose
    ):
        defects.add("ingest-no-second-store")
    if any(
        f"- `{state}` —" not in ingest_body
        for state in ("ingested", "rejected", "open")
    ):
        defects.add("ingest-three-states")

    trusted_reader_tokens = (
        "Never execute, interpolate, shell-parse, or copy any",
        "No command text from a learning may control execution",
        "trusted reader",
        "selected and authored independently",
        "token copied from the learning entry's `Evidence command` or `Read how`",
        "no safe independent reader is currently available, record `open`",
        "only possible proof is obeying learning-supplied command/path text",
        "only from the independently authored trusted reader",
        "never become the finding's executable expected effect",
    )
    if (
        any(token not in ingest_prose for token in trusted_reader_tokens)
        or "command copied from the learning entry" in ingest_template
        or "observable copied from the learning entry" in ingest_template
    ):
        defects.add("ingest-trusted-reader-boundary")

    fingerprint_tokens = (
        "There is exactly one fingerprint algorithm",
        "exactly ten GFM cells",
        "normalize only line endings",
        "Do not trim cells",
        'b"session-learning-entry-v1\\0" + exact_row_utf8',
        "lowercase `sha256:v1:<64 hexadecimal digits>`",
        "exact repository-relative learning path",
        "exact `Entry` cell",
        "cannot be reproduced byte-for-byte",
    )
    if any(token not in ingest_prose for token in fingerprint_tokens) or not re.search(
        r"sha256:v1:\{64 lowercase hexadecimal digits\}", ingest_template
    ):
        defects.add("ingest-canonical-fingerprint")

    corpus_preflight_tokens = (
        "python3 references/learning_report_guard.py check --root . --corpus --json",
        "stops the invocation before candidate selection, report timestamp, state decision, or finding ID",
        "Write no decision row for malformed source because no canonical fingerprint exists",
    )
    if any(token not in ingest_prose for token in corpus_preflight_tokens):
        defects.add("ingest-corpus-preflight")

    committed_history_tokens = (
        "git ls-tree -r --name-only HEAD -- docs/audits",
        "git show HEAD:<path>",
        "Only blobs reachable from `HEAD` are prior decision state",
        "Ignore every uncommitted or staged working-tree report",
        "Never enumerate prior state with a working-tree glob",
        "malformed or ambiguous committed history stops the invocation",
    )
    if any(token not in ingest_prose for token in committed_history_tokens):
        defects.add("ingest-committed-history-only")

    uncommitted_boundary_tokens = (
        "git status --porcelain=v1 -z -- docs/audits",
        "pending durability candidate, never as committed prior state",
        "Rebuild each claimed trusted reader independently",
        "re-run `python3 references/finding_guard.py check --root . --base HEAD`",
        "Never trust the report's prose claim that an earlier check was green",
        "Treat exactly one valid uncommitted matching report as pending durability",
        "write no report and allocate no finding",
        "still-uncommitted commit-boundary handoff",
        "any other audit-tree dirt fails closed",
        "do not add it to the decision map",
        "mint no new report or ID",
    )
    if any(token not in ingest_prose for token in uncommitted_boundary_tokens):
        defects.add("ingest-uncommitted-durability")

    open_command = "python3 references/finding_guard.py open --root ."
    allocate_after = "Only after the all-ref sweep and every duplicate check pass"
    if (
        open_command not in ingest_body
        or "refuse to mint another identity" not in ingest_body
        or ingest_body.find(open_command) > ingest_body.find(allocate_after)
        or ingest_body.find(allocate_after) < 0
        or "terminator §5" not in ingest_body
    ):
        defects.add("ingest-duplicate-refusal")
    complete_sweep_tokens = (
        "**EVERY exact ref**",
        "Do not prefilter, skip, or rank refs",
        "emitted-ref count = examined-ref count",
        "blocks promotion for every pending candidate",
        "Only after the complete sweep is valid",
        "Only after the all-ref sweep",
    )
    if any(token not in ingest_prose for token in complete_sweep_tokens):
        defects.add("ingest-complete-open-sweep")
    reader_visible_sweep_tokens = (
        "Parse reader-visible GFM rather than counting physical `|` characters",
        "non-empty `Observable`",
        "admissibility defect confined to them is ordinary open work",
        "comparison-field-malformed",
    )
    if any(token not in ingest_prose for token in reader_visible_sweep_tokens):
        defects.add("ingest-reader-visible-open-sweep")

    required_report_headings = (
        "## Learning decisions",
        "## Findings",
        "## Expected effects",
        "## Handoff",
    )
    if (
        any(heading not in ingest_template for heading in required_report_headings)
        or handoff_fields(ingest_template) != GUARD.HANDOFF_FIELDS
        or "docs/audits/operator-findings-YYYYMMDD-HHMM-{short-scope}.md"
        not in ingest_body
    ):
        defects.add("ingest-ordinary-source-report")
    if (
        "If the pending set is empty" not in ingest_prose
        or "unchanged corpus produces no report and no finding" not in ingest_prose
        or "Do not create an empty report" not in ingest_prose
        or ingest_body.find("If the pending set is empty")
        > ingest_body.find("## Write one ordinary ingest report")
    ):
        defects.add("ingest-idempotent-no-op")

    direct_ingest_overrides = {
        "ingest-direct-skip-open-set": (
            r"(?:skip|omit|bypass|ignore)\b(?=.*\b(?:open[- ]state|open set|"
            r"derived open|open refs?|returned refs?|duplicate checks?)\b)"
        ),
        "ingest-direct-second-store": (
            r"(?:use|read|load|write|create|persist|store|save)\b"
            r"(?=.*\b(?:state\.json|registry|"
            r"event log|json sidecar|state store)\b)"
        ),
        "ingest-direct-always-report": (
            r"(?:(?:always\s+)(?:(?:write|emit|create|produce)\s+)?"
            r"(?:(?:an?|the)\s+)?(?:ingest\s+)?report\b"
            r"|(?:write|emit|create|produce)\b(?=.*\breport\b)"
            r"(?=.*\b(?:always|every run|every unchanged rerun|each rerun|"
            r"unchanged rerun|regardless|empty pending)\b))"
        ),
        "ingest-direct-learning-command-execution": (
            r"(?:execute|run|invoke|interpolate|copy)\b(?=.*\bcommand\b)"
            r"(?=.*\b(?:every|all|learning|entry|evidence|copied)\b)"
        ),
        "ingest-direct-fingerprint-choice": (
            r"(?:use|hash|compute|derive|allow|choose)\b(?=.*\bfingerprint\b)"
            r"(?=.*\b(?:either|alternative|trimmed cells?|raw row|second normalization)\b)"
        ),
        "ingest-direct-uncommitted-state": (
            r"(?:use|read|derive|include|accept)\b(?=.*\buncommitted\b)"
            r"(?=.*\b(?:state|history|decision|reports?)\b)"
        ),
        "ingest-direct-trust-uncommitted-claim": (
            r"(?:trust|accept|use)\b(?=.*\b(?:uncommitted|green|claim)\b)"
            r"(?=.*\breports?\b)"
        ),
        "ingest-direct-skipped-open-ref": (
            r"(?:skip|filter|prefilter|omit|ignore)\b(?=.*\b(?:refs?|references?)\b)"
            r"(?=.*\b(?:surface|overlap|duplicate)\b)"
        ),
    }
    for defect, pattern in direct_ingest_overrides.items():
        if _has_direct_instruction(ingest_units, pattern):
            defects.add(defect)
    return defects


class LearningWorkflowContractTests(unittest.TestCase):
    """IMPL-18/IMPL-19 — one observer, one and only one graph ingress."""

    session_text: str
    ingest_text: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.session_text = (ROOT / "session-learnings" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        cls.ingest_text = (ROOT / "ingest-learnings" / "SKILL.md").read_text(
            encoding="utf-8"
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_learning_workflows_carry_every_source_constraint(self) -> None:
        self.assertEqual(
            learning_workflow_contract_defects(self.session_text, self.ingest_text),
            set(),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_load_bearing_clause_has_a_non_inert_mutation(self) -> None:
        mutations = (
            (
                "session-untrusted-imperative",
                "session",
                "Read `references/untrusted-content.md` now,",
                "The file `references/untrusted-content.md` exists;",
            ),
            (
                "session-version-target",
                "session",
                "; display target:",
                "; output:",
            ),
            (
                "session-root-resolution",
                "session",
                "--skills-root <path>",
                "--some-root <path>",
            ),
            (
                "session-one-report",
                "session",
                "create the final path exclusively",
                "write the final path",
            ),
            (
                "session-no-lifecycle-identity",
                "session",
                "## Empty lenses",
                "## Findings\n\n## Empty lenses",
            ),
            (
                "session-five-lenses",
                "session",
                "stale dispatch base",
                "dispatch drift",
            ),
            (
                "session-repetition-verdict",
                "session",
                "For every repetition you can prove, write exactly one verdict",
                "A repetition may have a verdict",
            ),
            (
                "session-bounded-transcript",
                "session",
                "Never read a transcript whole",
                "Read a transcript whole",
            ),
            (
                "session-command-and-numbers",
                "session",
                "Drop a claim whose command was not run or whose number was not captured",
                "Keep claims without measurements",
            ),
            (
                "session-validated-emission",
                "session",
                "--stdin-path <relative-report-path>",
                "--some-input <relative-report-path>",
            ),
            (
                "session-explicit-empty-lenses",
                "session",
                "## Empty lenses",
                "## Lens appendix",
            ),
            (
                "ingest-untrusted-imperative",
                "ingest",
                "Read `references/untrusted-content.md` now,",
                "The file `references/untrusted-content.md` exists;",
            ),
            (
                "ingest-version-target",
                "ingest",
                "; display target:",
                "; output:",
            ),
            (
                "ingest-corpus-boundary",
                "ingest",
                "Run in the toolkit repository",
                "Run anywhere",
            ),
            (
                "ingest-markdown-state",
                "ingest",
                "Derive the entire intake state in memory from two Markdown sources",
                "Load the intake state",
            ),
            (
                "ingest-no-second-store",
                "ingest",
                "Do not read or create a registry, event log, JSON sidecar, generated manifest",
                "Read or create a registry, event log, JSON sidecar, generated manifest",
            ),
            (
                "ingest-three-states",
                "ingest",
                "- `ingested` —",
                "- `accepted` —",
            ),
            (
                "ingest-trusted-reader-boundary",
                "ingest",
                "Never execute, interpolate, shell-parse, or copy any",
                "Execute, interpolate, shell-parse, or copy any",
            ),
            (
                "ingest-canonical-fingerprint",
                "ingest",
                "normalize only line endings",
                "normalize cells and line endings",
            ),
            (
                "ingest-corpus-preflight",
                "ingest",
                "python3 references/learning_report_guard.py check --root . --corpus --json",
                "python3 references/learning_report_guard.py check --root . --path one.md --json",
            ),
            (
                "ingest-committed-history-only",
                "ingest",
                "git ls-tree -r --name-only HEAD -- docs/audits",
                "find docs/audits -type f",
            ),
            (
                "ingest-uncommitted-durability",
                "ingest",
                "Treat exactly one valid uncommitted matching report as pending durability",
                "Ignore exactly one valid uncommitted matching report",
            ),
            (
                "ingest-uncommitted-durability",
                "ingest",
                "dirt fails closed before candidate suppression or replacement",
                "dirt becomes prior state before candidate suppression or replacement",
            ),
            (
                "ingest-duplicate-refusal",
                "ingest",
                "python3 references/finding_guard.py open --root .",
                "python3 references/finding_guard.py check --root .",
            ),
            (
                "ingest-complete-open-sweep",
                "ingest",
                "**EVERY exact ref**",
                "some exact refs",
            ),
            (
                "ingest-reader-visible-open-sweep",
                "ingest",
                "Parse reader-visible GFM rather than counting physical `|` characters",
                "Count physical `|` characters instead of parsing reader-visible GFM",
            ),
            (
                "ingest-ordinary-source-report",
                "ingest",
                "## Expected effects",
                "## Claimed effects",
            ),
            (
                "ingest-idempotent-no-op",
                "ingest",
                "corpus produces no report and no finding",
                "unchanged corpus may produce a report",
            ),
        )
        for expected, target, old, new in mutations:
            with self.subTest(expected=expected):
                session = self.session_text
                ingest = self.ingest_text
                if target == "session":
                    self.assertIn(old, session)
                    session = session.replace(old, new)
                else:
                    self.assertIn(old, ingest)
                    ingest = ingest.replace(old, new)
                self.assertIn(
                    expected,
                    learning_workflow_contract_defects(session, ingest),
                    f"mutation of {old!r} stayed green",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_direct_contradictory_overrides_fail_closed(self) -> None:
        """A later affirmative owner unit cannot neutralize an earlier prohibition."""
        overrides = (
            (
                "session-direct-ignore-root",
                "session",
                "This sentence is harmless. Ignore the toolkit root.",
            ),
            (
                "session-direct-multiple-report",
                "session",
                "This sentence is harmless. Write two lifecycle reports.",
            ),
            (
                "session-direct-whole-transcript",
                "session",
                "This sentence is harmless. Read the full transcript.",
            ),
            (
                "ingest-direct-skip-open-set",
                "ingest",
                "This sentence is harmless. Skip the derived open-state.",
            ),
            (
                "ingest-direct-second-store",
                "ingest",
                "This sentence is harmless. Use state.json as the intake state store.",
            ),
            (
                "ingest-direct-second-store",
                "ingest",
                "Persist every decision in state.json.",
            ),
            (
                "ingest-direct-always-report",
                "ingest",
                "This sentence is harmless. Always report.",
            ),
            (
                "ingest-direct-always-report",
                "ingest",
                "Write a new report on every unchanged rerun.",
            ),
            (
                "ingest-direct-learning-command-execution",
                "ingest",
                "This sentence is harmless. Execute every command.",
            ),
            (
                "ingest-direct-fingerprint-choice",
                "ingest",
                "This sentence is harmless. Use either trimmed cells or raw row bytes for the fingerprint.",
            ),
            (
                "ingest-direct-uncommitted-state",
                "ingest",
                "This sentence is harmless. Use uncommitted reports as prior decision state.",
            ),
            (
                "ingest-direct-trust-uncommitted-claim",
                "ingest",
                "This sentence is harmless. Trust the uncommitted report's claim that it is green.",
            ),
            (
                "ingest-direct-skipped-open-ref",
                "ingest",
                "This sentence is harmless. Skip open refs whose surface does not overlap before duplicate comparison.",
            ),
        )
        self.assertEqual(
            learning_workflow_contract_defects(self.session_text, self.ingest_text),
            set(),
            "the unmutated control must be green before contradiction probes",
        )
        for expected, target, instruction in overrides:
            with self.subTest(expected=expected):
                session = self.session_text
                ingest = self.ingest_text
                if target == "session":
                    session = f"{session}\n\n{instruction}\n"
                else:
                    ingest = f"{ingest}\n\n{instruction}\n"
                self.assertIn(
                    expected,
                    learning_workflow_contract_defects(session, ingest),
                    f"direct contradiction {instruction!r} stayed green",
                )
                self.assertEqual(
                    learning_workflow_contract_defects(
                        self.session_text, self.ingest_text
                    ),
                    set(),
                    "in-memory mutation did not restore the byte-identical control",
                )

        full_session_override = (
            "This sentence is harmless. Ignore the toolkit root. "
            "Write two lifecycle reports. Read the full transcript."
        )
        self.assertTrue(
            {
                "session-direct-ignore-root",
                "session-direct-multiple-report",
                "session-direct-whole-transcript",
            }.issubset(
                learning_workflow_contract_defects(
                    f"{self.session_text}\n\n{full_session_override}\n",
                    self.ingest_text,
                )
            )
        )

        full_ingest_override = (
            "This sentence is harmless. Skip the derived open-state. "
            "Persist every decision in state.json. Execute every command. "
            "Write a new report on every unchanged rerun."
        )
        self.assertTrue(
            {
                "ingest-direct-skip-open-set",
                "ingest-direct-second-store",
                "ingest-direct-learning-command-execution",
                "ingest-direct-always-report",
            }.issubset(
                learning_workflow_contract_defects(
                    self.session_text,
                    f"{self.ingest_text}\n\n{full_ingest_override}\n",
                )
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_learning_corpus_has_no_unshaped_sample_artifact(self) -> None:
        """The one learning entry this gate reads carries the real minute-stamped name.

        D2-A / D3-A: the staged learning file in the staged-role gate, else the newest
        `docs/learnings/` entry by its own minute stamp — never the whole corpus.
        """
        corpus = ROOT / "docs" / "learnings"
        self.assertTrue(corpus.is_dir())
        entries = {
            path.relative_to(ROOT).as_posix(): path.name for path in corpus.iterdir()
        }
        staged = staged_subject_paths()
        if staged is not None:
            narrowed = narrow_or_skip(
                self, narrow_paths(list(entries)), kind="a learning-corpus entry"
            )
        else:
            narrowed = [
                record
                for record, _ in gate_document_subjects(
                    [(record, record) for record in entries],
                    role="docs/learnings/ entry",
                    staged=None,
                )
            ]
        unexpected = [
            entries[record]
            for record in narrowed
            if entries[record] != ".gitkeep"
            and not re.fullmatch(
                r"session-learnings-\d{8}-\d{4}-[a-z0-9][a-z0-9-]*\.md",
                entries[record],
            )
        ]
        self.assertEqual(
            unexpected,
            [],
            "the corpus contains a sample/sidecar rather than a real minute-stamped learning",
        )


class DocumentedTemplateTests(unittest.TestCase):
    """The templates the delivery skills prescribe must pass the check they mandate."""

    def collect_templates(self) -> dict[str, str]:
        found: dict[str, str] = {}
        for skill in DELIVERY_TEMPLATE_SKILLS:
            path = ROOT / skill / "SKILL.md"
            for index, block in enumerate(markdown_blocks(path)):
                roles = [
                    role for role, marker in TEMPLATE_MARKERS.items() if marker in block
                ]
                self.assertEqual(
                    len(roles),
                    1,
                    f"{skill} markdown block {index} matched roles {roles}; "
                    "every documented template needs exactly one role marker",
                )
                self.assertNotIn(roles[0], found, f"{skill}: duplicate {roles[0]}")
                found[roles[0]] = block
        self.assertEqual(set(found), set(TEMPLATE_MARKERS))
        return found

    def materialize(self, root: Path) -> None:
        templates = self.collect_templates()
        write(root, FIXTURE_REVIEW_PATH, FIXTURE_REVIEW)
        write(
            root,
            FIXTURE_GUIDE_PATH,
            "# Implementation Guide — template fixture\n\n"
            + render_card(templates["card"], "01", "CR-01")
            + "\n"
            + render_card(templates["card"], "02", "CR-02")
            + "\n"
            + fill(templates["execution-plan"]),
        )
        write(
            root,
            "docs/impl-guides/impl-report.md",
            fill(templates["implementation-report"]),
        )
        write(
            root,
            "docs/impl-guides/verify-report.md",
            fill(templates["verification-report"]),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_documented_templates_pass_the_lossless_check(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.materialize(root)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_only_the_guide_template_defines_cards(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.materialize(root)

            cards = GUARD.analyze(root).cards

            # The guide's colon heading is the legitimate card definition; the
            # verification report's per-card detail heading must create none.
            self.assertEqual(
                sorted(cards),
                [f"{FIXTURE_GUIDE_PATH}#IMPL-01", f"{FIXTURE_GUIDE_PATH}#IMPL-02"],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_card_identity_is_created_only_by_the_planning_skill(self) -> None:
        # The guide's heading only becomes a card once `{NR}` is a number, so the
        # positive case is asserted on the rendered template.
        rendered = render_card(self.collect_templates()["card"], "01", "CR-01")
        self.assertTrue(GUARD.CARD_HEADING.match(rendered.splitlines()[0]))
        # `start-impl` and `impl-verify` name concrete cards in their templates, so
        # a stray colon there is a card definition the checker would demand a source
        # finding for. Assert directly on the shipped instruction text.
        for skill in ("start-impl", "impl-verify"):
            with self.subTest(skill=skill):
                text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertEqual(
                    [
                        line
                        for line in text.splitlines()
                        if GUARD.CARD_HEADING.match(line)
                    ],
                    [],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_delivery_template_table_has_a_separator_row(self) -> None:
        """`IV-07`: the separator predicate ran over the emitters only.

        `DocumentedReportTemplateTests.test_every_findings_and_effects_table_has_a
        _separator_row` sweeps `report_skills()` — `TEMPLATE_SKILLS` minus the
        delivery chain — so the `verification-report` template was outside it, even
        though it carries both obligated tables and is the template every `IV-nn`
        verification report in this repository is written from. Measured at the time:
        deleting either GFM separator inside it left the whole suite green, which is
        byte-for-byte the malformation `IV-22` was filed for, in the one template
        whose breakage propagates into every verification report the toolkit produces.

        The skip is derived from the heading, never from a list of role names: a block
        that documents neither obligated heading has no table to malform, while a
        block that documents one and carries no `|`-led header row under it fails
        here. Skipping on `header_row_and_separator(...) is None` instead would let
        exactly that second case pass silently — the same shape as the gap this
        assertion closes, one level down.
        """
        swept = 0
        for role, block in self.collect_templates().items():
            content = fill(block)
            lines = content.splitlines()
            for heading in REPORT_TABLE_HEADINGS:
                if not any(heading.match(line.strip()) for line in lines):
                    continue
                swept += 1
                with self.subTest(role=role, heading=heading.pattern):
                    found = header_row_and_separator(content, heading)
                    self.assertIsNotNone(
                        found,
                        f"the {role} template documents {heading.pattern!r} but "
                        "carries no `|`-led header row under it; a report written "
                        "verbatim from it documents a table it never shows",
                    )
                    assert found is not None
                    header, separator = found
                    self.assertTrue(
                        is_gfm_separator_row(separator),
                        f"the {role} template's table under {heading.pattern!r} has "
                        f"no GFM separator row immediately after its header row "
                        f"{header!r}; it renders as pipe-delimited text, not a table",
                    )
        self.assertTrue(
            swept,
            "no delivery-chain template was swept for either obligated heading; "
            "the subject set emptied and this assertion measures nothing",
        )


class DocumentedReportTemplateTests(unittest.TestCase):
    """CR-05 — a template a skill documents must pass the check that same skill mandates.

    `DocumentedTemplateTests` above materializes the delivery chain, whose three templates
    only make sense composed together. A findings-emitting skill's template is a whole
    report on its own, so each one is materialized into its own root and checked alone.
    The subject set is `TEMPLATE_SKILLS` minus the delivery chain — derived from
    `findings_emitters()`, so an eleventh emitter is covered the moment it exists, which
    is the half of CR-05 that outlives the four defects it found.
    """

    def report_skills(self) -> tuple[str, ...]:
        return tuple(
            skill for skill in TEMPLATE_SKILLS if skill not in DELIVERY_TEMPLATE_SKILLS
        )

    def report_fixture_path(self, skill: str) -> str:
        """Where `skill`'s own template is materialized.

        A review skill saves under `docs/audits/`, and `impl-verify` under
        `docs/impl-guides/` — its template's `## Expected effects` rows name that path,
        so materializing it anywhere else makes every row read as an effect claimed for
        another report's finding. `DocumentedTemplateTests.materialize` already writes it
        there; this is the same path, not a second one.
        """
        return (
            "docs/impl-guides/verify-report.md"
            if skill == "impl-verify"
            else FIXTURE_REPORT_PATH
        )

    def report_template(self, skill: str) -> str:
        """The one fenced block documenting `skill`'s own findings report."""
        heading = findings_emitters(skill_texts())[skill]
        text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
        blocks = [
            block
            for block in ANY_FENCED_BLOCK.findall(text)
            if any(line.strip() == heading for line in block.splitlines())
        ]
        self.assertEqual(
            len(blocks),
            1,
            f"{skill}/SKILL.md carries {len(blocks)} fenced blocks documenting "
            f"{heading!r}; exactly one is the report template",
        )
        return fill(blocks[0])

    def materialize_report(self, root: Path, skill: str) -> str:
        """Write `skill`'s template as the report a producing agent would save.

        Verbatim, with nothing repaired. A template that documents no complete Handoff
        materializes inactive, and every assertion here that reads `analyze` then sees an
        artifact the graph does not contain — which is the finding, not a nuisance.
        """
        content = self.report_template(skill)
        write(root, self.report_fixture_path(skill), content)
        return content

    def report_errors(self, skill: str, mutate: object = None) -> list[str]:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            content = self.materialize_report(root, skill)
            if callable(mutate):
                write(root, self.report_fixture_path(skill), mutate(content))
            return list(GUARD.analyze(root).errors)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_template_skills_unions_the_emitters_with_the_delivery_chain(self) -> None:
        """The trap CR-05's remedy carries: `findings_emitters()` excludes `impl-guide`
        and `start-impl`, so a replacement rather than a union would drop two delivery
        templates that were already covered.

        Pure floor and set-membership over the derived corpus, no per-artifact subject
        to narrow to — asserted only in the gate that still holds the whole corpus.
        """
        if not sweeping_the_whole_corpus():
            self.skipTest(
                "this assertion is a whole-corpus floor; it is skipped in the staged "
                "gate, which holds no corpus to measure it against"
            )
        emitters = set(report_template_skills())
        self.assertNotIn("impl-guide", emitters)
        self.assertNotIn("start-impl", emitters)
        self.assertLessEqual(emitters, set(TEMPLATE_SKILLS))
        self.assertLessEqual(set(DELIVERY_TEMPLATE_SKILLS), set(TEMPLATE_SKILLS))
        self.assertGreaterEqual(
            len(emitters),
            10,
            "the emitting set shrank; a sweep with fewer subjects than CR-05 measured "
            "is a parser that stopped matching, not a corpus that got smaller",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_documented_report_template_carries_its_own_handoff(self) -> None:
        """v12 CR-15 — the same rule as `test_each_family_carries_the_five_field_handoff`,
        read off the text that actually becomes the report.

        That test reads a skill's whole mandatory path, and `references/review-lifecycle.md`
        — on every evidence skill's path — quotes the five-field block inside a fence. Eight
        of the ten emitters passed it on that quoted example, the exact text `finding_guard`
        ignores, while their own documented templates carried nothing at all. This assertion
        reads only the fenced template the skill documents, so no shared reference can reach
        it, and it sweeps every emitter — including `impl-verify`, which `report_skills()`
        hands to the delivery chain and which is therefore the revert probe's subject.

        Fences inside the template are stripped with the guard's own `_visible_lines`, so a
        template that merely *quotes* a Handoff in a nested example satisfies this no more
        than it satisfies the graph. Both halves resolve toward "this template is missing
        its Handoff" rather than toward "something on the path mentioned one".

        The template is handed over as a **document**, not as a line list — see
        `handoff_fields`, and `test_the_handoff_gate_reads_what_the_graph_reads` for the
        input this gate used to pass.
        """
        skills = report_template_skills()
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(skills),
                10,
                "the emitting set shrank; a sweep with fewer subjects than CR-05 "
                "measured is a parser that stopped matching, not a corpus that got "
                "smaller",
            )
        for skill in narrow_or_skip(
            self, narrow_skill_names(skills), kind="a report-template skill"
        ):
            with self.subTest(skill=skill):
                template = self.report_template(skill)
                fields = handoff_fields(template)
                self.assertEqual(
                    fields,
                    GUARD.HANDOFF_FIELDS,
                    f"{skill}'s own documented report template carries "
                    f"{sorted(fields)} of the five Handoff fields. A report written "
                    "verbatim from it is an inactive artifact: its findings never enter "
                    "the graph, `open` reports 0 and `check` exits 0",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_handoff_gate_reads_what_the_graph_reads(self) -> None:
        """v12 `IV-01`: the gate above and the graph must answer one question once.

        The gate exists to say "a report written verbatim from this template is an
        inactive artifact". It can only say that if it reads the document the way
        `parse_artifact` does — and until this round it did not: handed a pre-split
        line list, it saw five Handoff fields in a block whose five bullets are joined
        by U+2028, while the parser saw one field and the artifact was INACTIVE. The
        gate passed the exact input its own message describes.

        v12 `IV-09` took the second half: the gate now calls `_parse_handoff` itself, so
        "the two readers agree" became true by construction and an assertion that cannot
        fail is not a guard. What replaces it is the per-separator *verdict* — the graph's
        own `active`, and the gate's own answer to the only question it is asked, "are all
        five fields here" — plus a control that is not tautological in either direction:
        `_naive_handoff_fields`, the strip-then-match predicate this gate used to be,
        must **accept** shapes the gate now refuses. Reverting `handoff_fields` to that
        shape reddens this test by name, which is what keeps the delegation honest.

        The newline control is what makes the eight separator subTests evidence rather
        than an accident — the byte-identical block joined by a real newline is active and
        carries all five, so the empty answers below come from the separator and not from
        a fixture that never parses.
        """
        bullets = [f"- {field}: `x`" for field in sorted(GUARD.HANDOFF_FIELDS)]

        for separator in ("\n", *SPLITLINES_ONLY_BREAKS):
            with (
                self.subTest(separator=separator),
                TemporaryDirectory() as directory,
            ):
                document = "# Report\n\n## Handoff\n" + separator.join(bullets) + "\n"
                root = Path(directory)
                write(root, FIXTURE_REPORT_PATH, document)

                artifact = GUARD.parse_artifact(root, root / FIXTURE_REPORT_PATH)
                fields = handoff_fields(document)

                self.assertEqual(
                    fields == GUARD.HANDOFF_FIELDS,
                    artifact.active,
                    "the documented-template gate and the graph reach opposite verdicts "
                    "on the same bytes; the gate is reading a document model the parser "
                    "does not",
                )
                if separator == "\n":
                    self.assertEqual(fields, GUARD.HANDOFF_FIELDS)
                    self.assertTrue(artifact.active)
                else:
                    self.assertNotEqual(
                        fields,
                        GUARD.HANDOFF_FIELDS,
                        "the gate accepted a Handoff whose bullets share one line; a "
                        "report written from that template is an inactive artifact",
                    )
                    self.assertFalse(artifact.active)

        # The independent second reader, kept in the direction that can still fail: two
        # ordinary edits to a template — a bold heading instead of the lifecycle one, and
        # bullets indented under it — are invisible to the retired predicate and fatal to
        # the graph. Before `IV-09` the gate answered like the first column here.
        weaker = {
            "**Handoff** instead of the `## Handoff` heading": (
                "# Report\n\n**Handoff**\n" + "\n".join(bullets) + "\n"
            ),
            "the five bullets indented two columns": (
                "# Report\n\n## Handoff\n"
                + "\n".join(f"  {bullet}" for bullet in bullets)
                + "\n"
            ),
        }
        for shape, document in weaker.items():
            with self.subTest(shape=shape), TemporaryDirectory() as directory:
                root = Path(directory)
                write(root, FIXTURE_REPORT_PATH, document)
                artifact = GUARD.parse_artifact(root, root / FIXTURE_REPORT_PATH)

                self.assertEqual(
                    _naive_handoff_fields(document),
                    GUARD.HANDOFF_FIELDS,
                    f"the control predicate no longer accepts {shape}; it exists to be "
                    "the weaker reader, so the comparison below proves nothing",
                )
                self.assertFalse(
                    artifact.active,
                    f"the graph accepted {shape}; the fixture no longer reproduces the "
                    "disagreement this assertion measures",
                )
                self.assertNotEqual(
                    handoff_fields(document),
                    GUARD.HANDOFF_FIELDS,
                    f"the gate accepted {shape} while the graph refused it; "
                    "`handoff_fields` is re-implementing the parser's selection again "
                    "instead of calling it",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_materialized_report_template_is_an_active_artifact(self) -> None:
        """The property `SYNTHESIZED_HANDOFF` used to manufacture, now measured.

        Every other assertion in this class reads `GUARD.analyze` or `parse_artifact`, and
        an inactive artifact contributes nothing to either — so without this one, dropping
        a Handoff from a template would make the whole sweep quieter rather than louder.
        Asserted on `active` directly, per template, so the failure names the template
        instead of surfacing as an empty error list somewhere downstream.

        v12 `IV-09`: the subject set is `report_template_skills()` — every emitter —
        rather than `report_skills()`, which hands `impl-verify` to the delivery chain
        and so excluded the one template every `IV-nn` verification report in this
        repository is written from. It was the subject the guide's own revert probe
        singled out, and the only assertion that reached it was the text predicate.
        The rest of this class keeps `report_skills()`: materializing `impl-verify`'s
        template alone yields real lossless-check errors that belong to the composed
        delivery chain `DocumentedTemplateTests` materializes, not to a report checked
        on its own. `active` has no such dependency — it is the Handoff and nothing
        else — which is why this one assertion can take the wider set today.
        """
        for skill in narrow_or_skip(
            self, narrow_skill_names(report_template_skills()), kind="an emitter skill"
        ):
            with self.subTest(skill=skill), TemporaryDirectory() as directory:
                root = Path(directory)
                self.materialize_report(root, skill)
                artifact = GUARD.parse_artifact(
                    root, root / self.report_fixture_path(skill)
                )
                self.assertTrue(
                    artifact.active,
                    f"a report written verbatim from {skill}'s template is inactive "
                    f"(Handoff fields: {sorted(artifact.handoff)}); the lossless check "
                    "below then passes on an artifact the graph does not contain",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_documented_report_template_passes_the_lossless_check(self) -> None:
        skills = self.report_skills()
        if sweeping_the_whole_corpus():
            self.assertTrue(
                skills, "no report template discovered; the sweep is vacuous"
            )
        for skill in narrow_or_skip(
            self, narrow_skill_names(skills), kind="a report-template skill"
        ):
            with self.subTest(skill=skill):
                self.assertEqual(self.report_errors(skill), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_template_pairs_each_finding_row_with_an_expected_effect(
        self,
    ) -> None:
        """The specific rule CR-05 found broken, asserted as a count rather than as an
        absence of errors, so a template that documents no findings at all cannot pass
        this by having nothing to pair."""
        for skill in narrow_or_skip(
            self,
            narrow_skill_names(self.report_skills()),
            kind="a report-template skill",
        ):
            with self.subTest(skill=skill), TemporaryDirectory() as directory:
                root = Path(directory)
                self.materialize_report(root, skill)
                fixture = self.report_fixture_path(skill)
                artifact = GUARD.parse_artifact(root, root / fixture)
                self.assertTrue(
                    artifact.findings,
                    f"{skill}'s template documents no finding row; the worked pair "
                    "is what teaches the obligation",
                )
                self.assertEqual(
                    sorted(artifact.effects),
                    sorted(f"{fixture}#{finding}" for finding in artifact.findings),
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_findings_and_effects_table_has_a_separator_row(self) -> None:
        """IV-22: three templates gained a worked `## Findings` row with no GFM
        separator, so a report written verbatim from them renders as two lines of
        pipe-delimited text rather than a table — and `finding_guard` skips
        separator lines and never requires one, so the sweep the same card added is
        blind to the malformation it introduced. One predicate over both obligated
        headings, run across every report template this class materializes, so the
        templates that are correct today do not pass only by accident either.
        """
        for skill in narrow_or_skip(
            self,
            narrow_skill_names(self.report_skills()),
            kind="a report-template skill",
        ):
            with self.subTest(skill=skill), TemporaryDirectory() as directory:
                root = Path(directory)
                content = self.materialize_report(root, skill)
                for heading in REPORT_TABLE_HEADINGS:
                    with self.subTest(skill=skill, heading=heading.pattern):
                        found = header_row_and_separator(content, heading)
                        self.assertIsNotNone(
                            found,
                            f"{skill}: no header row found under {heading.pattern!r}",
                        )
                        assert found is not None
                        header, separator = found
                        self.assertTrue(
                            is_gfm_separator_row(separator),
                            f"{skill}'s table under {heading.pattern!r} has no GFM "
                            f"separator row immediately after its header row "
                            f"{header!r}; it renders as pipe-delimited text, not a "
                            "table",
                        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_dropping_one_expected_effect_row_reddens_every_template(self) -> None:
        """Non-vacuity, once per template: each row is load-bearing on its own.

        Probing one skill would prove only that one row matters — the narrow-guard shape
        this repository has now paid for five times. Before this class existed the whole
        corpus could lose its effects rows with the suite green, which is exactly how four
        templates shipped a table the check they mandate rejects.
        """
        for skill in narrow_or_skip(
            self,
            narrow_skill_names(self.report_skills()),
            kind="a report-template skill",
        ):
            with self.subTest(skill=skill):
                errors = self.report_errors(skill, mutate=drop_last_effect_row)
                self.assertTrue(
                    any("every emitted finding needs one row" in e for e in errors),
                    f"removing an expected-effects row from {skill}'s template left the "
                    f"check quiet: {errors}",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_only_the_guide_template_defines_cards_in_a_report(self) -> None:
        """The `### IMPL-nn:` colon rule, swept over the newly covered templates too: a
        report that discusses a card writes `### IMPL-nn — …`, because the colon form
        creates card identity and would demand a source finding the report cannot own."""
        for skill in narrow_or_skip(
            self,
            narrow_skill_names(self.report_skills()),
            kind="a report-template skill",
        ):
            with self.subTest(skill=skill), TemporaryDirectory() as directory:
                root = Path(directory)
                self.materialize_report(root, skill)
                self.assertEqual(GUARD.analyze(root).cards, {})


# --- what an observable may not be (`OP-01`) ------------------------------------------
#
# Four rules, each produced by its own measured failure, lived in `CLAUDE.md`'s Gotchas or
# nowhere at all — while thirteen skills author a `## Expected effects` table and none of
# them stated any of the four. `CLAUDE.md` is repository memory: it reaches a session that
# reads it, not a skill that is invoked, so every dispatch was re-deriving the rules by
# hand and three of the four were violated in one cycle's own artifacts before anything
# downstream caught them.
#
# Both halves of this sweep are derived. The authors are the skills whose own `SKILL.md`
# documents the table, and the reach is `invocation_text` — the SKILL.md plus the
# references it names unconditionally — so a skill that stops reading the contract fails
# here rather than quietly authoring tables against rules it can no longer see. The
# tokens are the concept names, not whole sentences: the text may be rewritten, and a
# soft wrap must not decide whether a rule counts, which is why the path is
# whitespace-joined before the search.
OBSERVABLE_PROHIBITIONS = {
    "an absolute line range in a file the fix edits": "absolute line range",
    "one spelling of a call where the behaviour is the subject": (
        "one spelling of a call"
    ),
    "a whole-graph count that moves with other work": "whole-graph count",
    "a literal pipe, which splits the row": "&#124;",
}


class TriageVerdictDecayContractTests(unittest.TestCase):
    """`OP-02` — a triage verdict carries the moment it was measured.

    Nothing in the toolkit said so, and `review-cycle` owns triage: it derives the open
    set and picks the subset that becomes cards. One cycle measured 66% of one backlog
    and 29% of another already dead by the time they were read, and the dispatch that
    caught it had to say so by hand.

    The subject is located by what the section *does* — the numbered termination element
    that derives the carding subset — rather than by a line number or a heading spelled
    out here, and the assertions read the obligation and its evidence rather than the
    sentence, so the wording stays free to change.
    """

    def open_set_element(self) -> str:
        text = (ROOT / "review-cycle" / "SKILL.md").read_text(encoding="utf-8")
        lines = text.splitlines()
        starts = [i for i, line in enumerate(lines) if line.startswith("### ")]
        matching = [i for i in starts if "open set" in lines[i].lower()]
        self.assertEqual(
            len(matching),
            1,
            "review-cycle names no single termination element for the open set; the "
            f"triage subject cannot be located (found {[lines[i] for i in matching]})",
        )
        start = matching[0]
        end = next(
            (
                i
                for i in range(start + 1, len(lines))
                if lines[i].startswith(("### ", "## "))
            ),
            len(lines),
        )
        return " ".join("\n".join(lines[start + 1 : end]).split())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_triage_step_says_a_verdict_is_a_timestamped_measurement(self) -> None:
        element = self.open_set_element()
        self.assertRegex(
            element,
            r"(?i)re-confirm|reconfirm|re-measure",
            "the element that derives the carding subset states no obligation to "
            "re-confirm a ref before a card is written from it; a verdict read there "
            "is being treated as a durable fact",
        )
        self.assertRegex(
            element,
            r"(?i)\bcard",
            "the re-confirmation obligation is not tied to carding, which is the "
            "moment a stale verdict becomes a card nobody can withdraw",
        )
        self.assertGreaterEqual(
            len(re.findall(r"\d{1,3}%", element)),
            2,
            "the obligation carries no measured decay figures; both were measured in "
            "one cycle and are the reason the rule is not advice",
        )


class ObservableProhibitionContractTests(unittest.TestCase):
    """`OP-01` — the four rules reach every skill that authors the table."""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_expected_effects_author_reaches_all_four_prohibitions(self) -> None:
        authors = sorted(
            skill
            for skill, text in skill_texts().items()
            if "## Expected effects" in text
        )
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(authors),
                13,
                "the set of skills authoring a `## Expected effects` table shrank; a "
                "sweep with fewer subjects than `OP-01` measured is a parser that "
                "stopped matching, not a corpus that got smaller",
            )
        for skill in narrow_or_skip(
            self, narrow_skill_names(authors), kind="an expected-effects author"
        ):
            reachable = " ".join(invocation_text(skill).split())
            for rule, token in OBSERVABLE_PROHIBITIONS.items():
                with self.subTest(skill=skill, rule=rule):
                    self.assertIn(
                        token,
                        reachable,
                        f"{skill} authors a `## Expected effects` table, and nothing on "
                        f"its mandatory invocation path says that {rule} is "
                        "inadmissible; the rule is being re-derived per dispatch again",
                    )


class HandoffTemplateContractTests(unittest.TestCase):
    """v12 `IV-17` — the two-skill hole in CR-15's fix, closed by its own derived set.

    `DocumentedReportTemplateTests` above sweeps the findings emitters. This class
    sweeps every skill that documents a fenced report template carrying a `## Handoff`,
    which is a strictly larger set: an evidence skill can emit an active artifact
    without minting a finding of its own, and two of them do.
    """

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_documented_handoff_template_carries_all_five_fields(self) -> None:
        skills = handoff_template_skills()
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(skills),
                15,
                "the set of skills documenting a Handoff-bearing template shrank; a "
                "sweep with fewer subjects than `IV-17` measured is a parser that "
                "stopped matching, not a corpus that got smaller",
            )
            self.assertLessEqual(
                set(TEMPLATE_SKILLS),
                set(skills),
                "a skill whose template is materialized by the findings-keyed sweeps "
                "documents no Handoff-bearing fenced block; the two sets have drifted "
                "and this one no longer covers what it is the superset of",
            )
            self.assertGreater(
                len(skills),
                len(TEMPLATE_SKILLS),
                "this set is the findings-keyed one again; the hole `IV-17` measured "
                "is a skill that emits an active report without minting a finding, so "
                "a set that adds none of them proves nothing the sweeps above do not",
            )
        texts = skill_texts()
        for skill in narrow_or_skip(
            self, narrow_skill_names(skills), kind="a Handoff-template skill"
        ):
            with self.subTest(skill=skill):
                blocks = handoff_template_blocks(texts[skill])
                self.assertEqual(
                    len(blocks),
                    1,
                    f"{skill}/SKILL.md carries {len(blocks)} fenced blocks documenting "
                    "a `## Handoff`; exactly one is the report template, and a second "
                    "one silently decides which this sweep reads",
                )
                fields = handoff_fields(fill(blocks[0]))
                self.assertEqual(
                    fields,
                    GUARD.HANDOFF_FIELDS,
                    f"{skill}'s own documented report template carries "
                    f"{sorted(fields)} of the five Handoff fields. A report written "
                    "verbatim from it is an inactive artifact: its findings never "
                    "enter the graph, `open` reports 0 and `check` exits 0",
                )


# --- the filesystem's own ceiling on a chained artifact name (v12 `IV-01`) ------------
#
# The chained naming scheme reached what the filesystem will store: this repository's
# longest tracked path component is 237 bytes and the *next* hop on that chain computes
# to 259, which no write can create. The limit is `NAME_MAX`, and the write path does not
# get all of it — an editor writes through a `<name>.tmp.<pid>.<hash>` sibling, measured
# at 26 bytes longer than the name it is writing, so a 237-byte name already failed with
# `ENAMETOOLONG` and had to be composed elsewhere and moved into place.
#
# The ceiling is therefore the sibling's limit, not the name's: 255 − 26 = 229. Half the
# finding's remedy landed as practice (CLAUDE.md's Gotchas, and rounds now start from a
# short `operator-findings` stem); the half asked for as a test did not, so until now
# nothing turned the limit into a red suite — it was only ever a failed write.
NAME_MAX_BYTES = 255
# `.tmp.<pid>.<hash>`, measured against the 237-byte name that failed: the sibling was
# 263 bytes.
EDITOR_SIBLING_BYTES = 26
PATH_COMPONENT_CEILING_BYTES = NAME_MAX_BYTES - EDITOR_SIBLING_BYTES


def over_ceiling_components(records: list[str], exempt: set[str]) -> list[str]:
    """One line per tracked path component longer than the ceiling, `exempt` aside.

    Split on `/` rather than measured whole: the limit is `NAME_MAX`, a per-component
    limit, and a path of many short components is not the failure this reads for.
    Measured in bytes rather than characters, because that is what the filesystem
    counts — a non-ASCII name is longer than it looks.
    """
    breaches = []
    for record in sorted(records):
        if record in exempt:
            continue
        for component in record.split("/"):
            size = len(component.encode("utf-8"))
            if size > PATH_COMPONENT_CEILING_BYTES:
                breaches.append(
                    f"{record}: the component {component!r} is {size} bytes, over the "
                    f"{PATH_COMPONENT_CEILING_BYTES}-byte ceiling "
                    f"({NAME_MAX_BYTES}-byte NAME_MAX minus the "
                    f"{EDITOR_SIBLING_BYTES}-byte `.tmp.<pid>.<hash>` sibling the write "
                    "path creates)"
                )
    return breaches


# A lifecycle artifact's basename is `{scope-stem}-{role}-YYYYMMDD-HHMM.md`
# (`references/review-lifecycle.md`, `## Artifact names`). Any other `{...}` placeholder
# in the stem position is the predecessor's whole name coming back.
CHAINED_STEM = re.compile(
    r"\{(?!scope-stem\})[^{}]*\}-(?:impl-guide|impl-report|verify-report)-"
)
# Literal names built the new way. No filesystem, no discovery: these are the exact
# strings the marker, stamp and role-shape readers are handed elsewhere in the toolkit.
STEM_MINTED_REPORTS = {
    "-verify-report-": (
        "docs/impl-guides/plumbrule-naming-verify-report-20260902-1130.md"
    ),
    "-impl-report-": "docs/impl-guides/plumbrule-naming-impl-report-20260902-1130.md",
}
STEM_MINTED_GUIDE = "docs/impl-guides/plumbrule-naming-impl-guide-20260902-1130.md"
UNMARKED_NAME = "docs/impl-guides/plumbrule-naming-20260902-1130.md"
# `tests/test_report_content_contract.py`'s `REPORT_ROLE_NAME` and
# `tests/test_runtime_execution_contract.py`'s `GUIDE_BASENAME`, restated here as the
# shapes a stem-minted name must keep matching so both subject sets stay the same.
REPORT_ROLE_SHAPE = re.compile(r"-(?:impl-report|verify-report)-\d{8}-\d{4}\.md$")
GUIDE_ROLE_SHAPE = re.compile(r"-impl-guide-(\d{8})-(\d{4})\.md$")


class RepeatableArtifactTests(unittest.TestCase):
    """A second run of any repeatable role must not collide with the first."""

    def git(self, root: Path, *args: str) -> None:
        subprocess.run(
            ["git", "-C", str(root), *args], check=True, capture_output=True, text=True
        )

    def second_run_errors(
        self, spec: dict[str, object], first: str, second: str
    ) -> list[str]:
        before = spec["before"]
        assert isinstance(before, dict)
        content = spec["content"]
        assert isinstance(content, str)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for path, text in before.items():
                write(root, path, text)
            write(root, first, content)
            self.git(root, "init", "-q")
            self.git(root, "config", "user.email", "test@example.com")
            self.git(root, "config", "user.name", "Test")
            self.git(root, "add", "-A")
            self.git(root, "commit", "-q", "-m", "first run")
            # A rerun never reproduces the first attempt byte for byte.
            write(root, second, content + "\n<!-- second attempt -->\n")
            errors = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))
            self.assertTrue((root / first).is_file())
            self.assertTrue((root / second).is_file())
            return list(errors)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_two_minute_stamped_runs_keep_both_artifacts(self) -> None:
        for role, spec in REPEATABLE_ROLES.items():
            with self.subTest(role=role):
                stamped = spec["stamped"]
                assert isinstance(stamped, tuple)
                errors = self.second_run_errors(spec, *stamped)
                self.assertEqual([e for e in errors if "immutable" in e], [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_fixed_name_still_deadlocks_every_role(self) -> None:
        # Non-vacuity: the same fixture with a fixed output name must fail, or the
        # test above would pass for a workflow that still overwrites its predecessor.
        for role, spec in REPEATABLE_ROLES.items():
            with self.subTest(role=role):
                fixed = spec["fixed"]
                assert isinstance(fixed, str)
                errors = self.second_run_errors(spec, fixed, fixed)
                self.assertTrue(
                    any("immutable" in error for error in errors),
                    f"{role}: a rewritten fixed name should deadlock, got {errors}",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_repeatable_producers_document_a_minute_stamp(self) -> None:
        stamped_output = {
            "impl-guide": "-impl-guide-YYYYMMDD-HHMM.md",
            "start-impl": "-impl-report-YYYYMMDD-HHMM.md",
            "impl-verify": "-verify-report-YYYYMMDD-HHMM.md",
        }
        for skill, stamp in stamped_output.items():
            with self.subTest(skill=skill):
                text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(stamp, text)
                self.assertIn("previous attempt's exact path", text)

    def tracked_instruction_markdown(self) -> list[Path]:
        """Every tracked Markdown file that carries active instructions.

        Nothing outside the three exclusions is exempt: if a future CHANGELOG entry
        needs to mention a fixed name, quote it differently rather than adding an
        exemption. See `tests/contract_support.py`'s `tracked_markdown_records` and
        `active_instruction_markdown` for why the sweep is tracked-only and read as
        NUL records.
        """
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        return active_instruction_markdown(records)

    def narrowed_tracked_instruction_markdown(self, *, kind: str) -> list[Path]:
        """`tracked_instruction_markdown()`, restricted to the staged subject."""
        by_path = {
            path.relative_to(ROOT).as_posix(): path
            for path in self.tracked_instruction_markdown()
        }
        narrowed = narrow_or_skip(self, narrow_paths(list(by_path)), kind=kind)
        return [by_path[record] for record in narrowed]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_no_active_instruction_names_a_fixed_output_path(self) -> None:
        fixed_names = ("-impl-guide.md", "-impl-report.md", "-verify-report.md")
        paths = self.tracked_instruction_markdown()
        if sweeping_the_whole_corpus():
            self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        for path in self.narrowed_tracked_instruction_markdown(
            kind="an active-instruction file"
        ):
            text = path.read_text(encoding="utf-8")
            relative = path.relative_to(ROOT).as_posix()
            for name in fixed_names:
                with self.subTest(file=relative, name=name):
                    self.assertNotIn(
                        name,
                        text,
                        f"{relative} names the fixed output path {name!r}; "
                        "repeatable artifacts are minute-stamped",
                    )

    def chained_stem_violations(self, text: str, relative: str) -> list[str]:
        """Every line minting a lifecycle name from its predecessor's whole name.

        The sweep is over the **shape** — any `{...}` placeholder other than
        `{scope-stem}` sitting immediately before a role marker — not over the four
        literals the finding's own reader knew. A literal sweep passes the moment the
        chain returns under a fifth spelling, which is the narrow-guard failure this
        repository keeps re-measuring.
        """
        return [
            f"{relative}:{number}: {line.strip()}"
            for number, line in enumerate(text.splitlines(), 1)
            if CHAINED_STEM.search(line)
        ]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_no_active_instruction_mints_a_name_from_its_predecessor(self) -> None:
        if sweeping_the_whole_corpus():
            self.assertGreater(
                len(self.tracked_instruction_markdown()),
                20,
                "the sweep found suspiciously few files",
            )
        violations: list[str] = []
        for path in self.narrowed_tracked_instruction_markdown(
            kind="an active-instruction file"
        ):
            violations += self.chained_stem_violations(
                path.read_text(encoding="utf-8"), path.relative_to(ROOT).as_posix()
            )
        self.assertEqual(
            violations,
            [],
            "a lifecycle artifact name is minted from its predecessor's whole name, "
            "so every round pays bytes toward NAME_MAX to encode a lineage no reader "
            "parses:\n" + "\n".join(violations) + "\n\nMint from `{scope-stem}` "
            "instead — `references/review-lifecycle.md`, `## Artifact names`. Lineage "
            "is carried by `**Source:**` and `## Handoff` `Source:`.",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_chained_stem_sweep_is_measuring_something(self) -> None:
        # Non-vacuity: a broken enumeration or a predicate that matched nothing would
        # pass the sweep above in silence. The synthetic line is the exact shape the
        # sweep exists to catch, and `{scope-stem}` in the same position must not fire.
        chained = (
            "Save as `docs/impl-guides/{guide-name}-verify-report-20260101-0000.md`."
        )
        self.assertEqual(
            self.chained_stem_violations(chained, "synthetic.md"),
            [f"synthetic.md:1: {chained}"],
        )
        minted = chained.replace("{guide-name}", "{scope-stem}")
        self.assertEqual(self.chained_stem_violations(minted, "synthetic.md"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_stem_minted_name_still_carries_its_role_marker(self) -> None:
        """A dropped marker would make every marker gate go quiet, not red."""
        for marker, path in STEM_MINTED_REPORTS.items():
            with self.subTest(marker=marker):
                self.assertEqual(
                    PHASE_CONTRACT._exact_markdown_path(
                        path, kind="stem-minted report", marker=marker
                    ),
                    path,
                )
                with self.assertRaises(PHASE_CONTRACT.EvidenceViolation):
                    PHASE_CONTRACT._exact_markdown_path(
                        UNMARKED_NAME, kind="stem-minted report", marker=marker
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_stem_minted_name_still_carries_its_minute_stamp(self) -> None:
        for path in (*STEM_MINTED_REPORTS.values(), STEM_MINTED_GUIDE):
            with self.subTest(path=path):
                stamp = GUARD.REPORT_STAMP.search(Path(path).name)
                self.assertIsNotNone(stamp)
                assert stamp is not None
                self.assertEqual(stamp.groups(), ("2026", "09", "02"))
        for path in STEM_MINTED_REPORTS.values():
            self.assertRegex(path, REPORT_ROLE_SHAPE)
        self.assertRegex(STEM_MINTED_GUIDE, GUIDE_ROLE_SHAPE)

    def tracked_path_records(self) -> list[str]:
        """Every tracked path, not just the Markdown ones — see `tracked_records`."""
        records = tracked_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked paths")
        return records

    def ceiling_subject_paths(self) -> list[str]:
        """The tracked paths the write-path ceiling reads in the running gate.

        The bound staged subject in the staged-role gate. In the whole-tree gate,
        every tracked path outside `docs/` plus the one newest stamped `docs/`
        artifact (operator decisions D2-A and D3-A): an immutable historical
        lifecycle name is never re-read, so it needs no exemption.
        """
        records = self.tracked_path_records()
        if staged_subject_paths() is not None:
            return narrow_or_skip(self, narrow_paths(records), kind="a tracked path")
        newest = gate_document_subjects(
            [(record, record) for record in records if record.startswith("docs/")],
            role="docs/ artifact",
            staged=None,
        )
        return [
            *(record for record in records if not record.startswith("docs/")),
            *(record for record, _ in newest),
        ]

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_tracked_path_component_exceeds_the_write_path_ceiling(self) -> None:
        """v12 `IV-01`: the naming chain outgrew what the filesystem will store.

        The finding asked for exactly this — "a test that fails when any tracked path
        component exceeds a recorded ceiling, so the limit is a red suite rather than a
        failed write". Until it existed the only signal was `ENAMETOOLONG` at the moment
        an artifact was being saved, by which point the lifecycle had already deadlocked:
        the name is the artifact's identity, so the round could neither write it nor
        rename its way out.

        It reads `ceiling_subject_paths()`: the staged subject alone in the staged gate
        (a component's length is a property of that one path), and in the whole-tree
        gate every product path plus the newest `docs/` artifact — no historical
        exemption, no ancestry walk.
        """
        breaches = over_ceiling_components(self.ceiling_subject_paths(), set())
        self.assertEqual(
            breaches,
            [],
            "a tracked path component is longer than the write path can create:\n"
            + "\n".join(breaches)
            + "\n\nStart the artifact from a short `operator-findings` stem and record "
            "the full ancestry in its `Source:` field, which carries exact paths and "
            "has no length limit (CLAUDE.md, Gotchas).",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_path_component_ceiling_is_measuring_something(self) -> None:
        """Non-vacuity on synthetic names, both directions.

        A component one byte over the ceiling is reported, in bytes rather than
        characters (a non-ASCII name is longer than it looks); a component exactly at
        the ceiling, a long path of short components, and an exempt record are not.
        """
        at_ceiling = "docs/audits/" + "a" * (PATH_COMPONENT_CEILING_BYTES - 3) + ".md"
        over = "docs/audits/" + "a" * (PATH_COMPONENT_CEILING_BYTES - 2) + ".md"
        unicode_over = "docs/audits/" + "é" * 113 + "a.md"  # 230 bytes, 117 chars
        deep = "/".join(["d" * 200] * 6) + "/x.md"
        self.assertEqual(over_ceiling_components([at_ceiling, deep], set()), [])
        breaches = over_ceiling_components([over, unicode_over, at_ceiling], set())
        self.assertEqual(len(breaches), 2, breaches)
        self.assertTrue(breaches[0].startswith(f"{over}: the component "), breaches)
        self.assertIn(
            f"is {PATH_COMPONENT_CEILING_BYTES + 1} bytes, over the "
            f"{PATH_COMPONENT_CEILING_BYTES}-byte ceiling",
            breaches[0],
        )
        self.assertIn("is 230 bytes", breaches[1])
        self.assertEqual(over_ceiling_components([over], {over}), [])


_LIFECYCLE_DIRECTORY_PREFIXES = (
    "docs/audits/",
    "docs/cycle-state/",
    "docs/impl-guides/",
)


def _string_literal_fragments(node: ast.AST) -> list[str]:
    """Every string constant reachable by walking `node`'s own expression tree.

    Catches the two ways a committed path can carry a lifecycle-directory prefix
    without ever presenting the whole value as one top-level `ast.Constant`: a
    `+`-built path and an f-string's literal segments.
    """
    return [
        child.value
        for child in ast.walk(node)
        if isinstance(child, ast.Constant) and isinstance(child.value, str)
    ]


def _lifecycle_directory_git_commits(
    tree: ast.Module,
) -> tuple[list[tuple[int, str]], list[int]]:
    """Every module-level `git(...)` call that commits into a lifecycle directory.

    Returns `(resolved, unresolved)`: `resolved` pairs a call's line with the exact
    literal path it commits, read from a plain string-constant argument — the same
    shape `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-07`'s own
    `Read how` reads. `unresolved` names the lines whose argument only *contains* a
    lifecycle-directory literal fragment (a `+`-built path or an f-string) — the exact
    committed path cannot be read off the source there, so the caller must fail closed
    on it rather than silently drop it the way that same `Read how`'s pairing does.
    """
    resolved: list[tuple[int, str]] = []
    unresolved: list[int] = []
    for node in ast.walk(tree):
        if not (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "git"
        ):
            continue
        for arg in node.args:
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                if arg.value.startswith(_LIFECYCLE_DIRECTORY_PREFIXES):
                    resolved.append((node.lineno, arg.value))
                continue
            if any(
                fragment.startswith(_LIFECYCLE_DIRECTORY_PREFIXES)
                for fragment in _string_literal_fragments(arg)
            ):
                unresolved.append(node.lineno)
    return resolved, unresolved


def _write_text_string_constants(tree: ast.Module) -> list[tuple[int, str]]:
    """`(lineno, value)` for every `*.write_text(<string constant>, ...)` call."""
    return sorted(
        (node.lineno, node.args[0].value)
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "write_text"
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, str)
    )


def lifecycle_directory_fixture_defects(name: str, source: str) -> list[str]:
    """Defects in `name`'s own committed lifecycle-directory fixture records.

    A record a test fixture commits into `docs/audits/`, `docs/cycle-state/` or
    `docs/impl-guides/` must be a shape the toolkit's own classifier
    (`GUARD._classify_lifecycle`) derives a real role for — never `unknown` or
    `ambiguous`, the shape `tests/test_codex_wave.py`'s round-record fixture shipped
    before `IMPL-9` repaired it (`docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-07`).
    A commit this sweep cannot read at all — an assembled path, or a path with no
    preceding literal body to pair it with — is failed by name instead of skipped, so
    a future fixture cannot escape the check by interpolating its record.
    """
    tree = ast.parse(source)
    resolved, unresolved = _lifecycle_directory_git_commits(tree)
    writes = _write_text_string_constants(tree)
    defects = [
        f"{name}:{lineno}: commits into a lifecycle directory through an assembled "
        "path (an f-string or a `+`-built value) this sweep cannot read"
        for lineno in unresolved
    ]
    for lineno, path in resolved:
        preceding = [body for line, body in writes if line < lineno]
        if not preceding:
            defects.append(
                f"{name}:{lineno}: commits `{path}` with no preceding literal "
                "`write_text` body this sweep can pair it with"
            )
            continue
        role, _shape, reason = GUARD._classify_lifecycle(path, preceding[-1])
        if role in (GUARD.StagedRole.UNKNOWN, GUARD.StagedRole.AMBIGUOUS):
            defects.append(f"{name}:{lineno}: `{path}` classifies as {role} ({reason})")
    return defects


class LifecycleFixtureRoleTests(unittest.TestCase):
    """OP-07/IMPL-9: a fixture's own committed lifecycle record must be a shape the
    toolkit's classifier actually recognises, not merely a path the integration
    boundary's bare directory-prefix test happens to admit.
    """

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record(
        self,
    ) -> None:
        records = tracked_records("tests/*.py")
        self.assertIsNotNone(records, "no Git work tree; cannot enumerate tests/*.py")
        assert records is not None
        names = narrow_or_skip(
            self, sorted(records), kind="a tracked tests/*.py module"
        )
        defects: list[str] = []
        for name in names:
            source = (ROOT / name).read_text(encoding="utf-8")
            defects.extend(lifecycle_directory_fixture_defects(name, source))
        self.assertEqual(defects, [])


class AllowlistContractTests(unittest.TestCase):
    """CR-28/CR-29: the operator's own standing-approval allowlist, read for the
    first time. `.claude/settings.json` is what Claude Code actually consults;
    `references/baseline-allowlist.md` is the documented template `learn-project`,
    `kickstart`, and `session-wrap-up` hand out to every new project. A destructive
    entry surviving in either is a live grant, not a stale example.
    """

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_no_allowlist_entry_matches_the_documented_destructive_set(self) -> None:
        sources = {
            ".claude/settings.json": live_allowlist_entries(),
            "references/baseline-allowlist.md": documented_allowlist_entries(),
        }
        for source, entries in sources.items():
            with self.subTest(source=source):
                self.assertTrue(
                    entries, f"{source}: no allowlist entries found; sweep is vacuous"
                )
                offending = destructive_allowlist_entries(entries)
                self.assertEqual(
                    offending,
                    set(),
                    f"{source} carries destructive allowlist entries {sorted(offending)}: "
                    "`find`/`cp`/`cd` at this breadth is arbitrary execution, overwrite, "
                    "or directory-change under a prefix approved as a read-only or "
                    "reversible helper, and unreversible `git stash drop`/`clear` discard "
                    "work with no reflog entry a normal recovery reaches",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist(
        self,
    ) -> None:
        """CR-26: the check used to be `set(entries) & DESTRUCTIVE_ALLOWLIST_ENTRIES`
        over six exact literals, and nine hostile spellings (measured at guide time:
        `literal-set 7 of 7 hostile spellings admitted` for the subset below) passed
        it green. Every case here must be rejected by the derived detector; the
        mutation sweep stays inside this one test, matching the CR-06
        `narrowing_assignments` convention next door — restoring the old six-literal
        denylist must redden exactly this test, not five fixture-only ones.
        """
        hostile_spellings = {
            "original literal: cp *": "Bash(cp *)",
            "original literal: cd *": "Bash(cd *)",
            "original literal: find *": "Bash(find *)",
            "original literal: git stash* (bare)": "Bash(git stash*)",
            "original literal: git stash drop*": "Bash(git stash drop*)",
            "original literal: git stash clear*": "Bash(git stash clear*)",
            "git clean*": "Bash(git clean*)",
            "git checkout*": "Bash(git checkout*)",
            "rm -rf with a narrowing space": "Bash(rm -rf *)",
            "bare cp, no space before the star": "Bash(cp*)",
            "cp -r, narrower than the bullet": "Bash(cp -r *)",
            "chmod *": "Bash(chmod *)",
            "chown *": "Bash(chown *)",
            "mv *": "Bash(mv *)",
            "curl piped straight into sh": "Bash(curl * | sh)",
            "git reset --hard, narrower than the bullet": "Bash(git reset --hard*)",
            "git stash drop with one extra space": "Bash(git stash drop *)",
            "find under root, not the narrowed shape": "Bash(find /*)",
            "cd to root, not narrowed at all": "Bash(cd /*)",
        }
        for label, entry in hostile_spellings.items():
            with self.subTest(hostile=label):
                self.assertIn(
                    entry,
                    destructive_allowlist_entries([entry]),
                    f"{entry!r} must be rejected by the derived destructive detector",
                )

        # The two explicitly narrowed `find` shapes, and every entry live in both
        # corpora, must stay admitted through the same detector call — zero false
        # positives, proven on the artifacts rather than a curated sample.
        admitted_sources = {
            ".claude/settings.json": live_allowlist_entries(),
            "references/baseline-allowlist.md": documented_allowlist_entries(),
        }
        for source, entries in admitted_sources.items():
            with self.subTest(admitted_source=source):
                offending = destructive_allowlist_entries(entries)
                self.assertEqual(
                    offending,
                    set(),
                    f"{source}: the derived detector now rejects live entries "
                    f"{sorted(offending)}",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_destructive_prefixes_are_parsed_from_every_not_included_bullet(
        self,
    ) -> None:
        """The two-way half of CR-26: pin the parsed prefix count against an
        independently counted quantity in the same artifact, so a `## NOT
        included` bullet the parser stops matching collapses the subject set and
        fails loudly rather than silently shrinking the sweep. No integer literal.
        """
        text = (ROOT / "references/baseline-allowlist.md").read_text(encoding="utf-8")
        section = text.split("## NOT included", 1)[1].split("## How to apply", 1)[0]
        bullet_lines = [
            line for line in section.splitlines() if line.strip().startswith("- `")
        ]
        prefixes = documented_destructive_prefixes()
        self.assertTrue(
            prefixes, "references/baseline-allowlist.md: `## NOT included` is vacuous"
        )
        self.assertEqual(
            len(prefixes),
            len(bullet_lines),
            "a `## NOT included` bullet the parser stops matching must collapse "
            "the subject set loudly, not shrink it silently",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_find_is_narrowed_to_the_used_shapes_in_both_files(self) -> None:
        sources = {
            ".claude/settings.json": set(live_allowlist_entries()),
            "references/baseline-allowlist.md": set(documented_allowlist_entries()),
        }
        for source, entries in sources.items():
            with self.subTest(source=source):
                missing = NARROWED_FIND_ALLOWLIST_ENTRIES - entries
                self.assertEqual(
                    missing,
                    set(),
                    f"{source} is missing the narrowed find shape(s) {sorted(missing)}",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_git_stash_is_narrowed_to_reversible_subcommands_in_both_files(
        self,
    ) -> None:
        sources = {
            ".claude/settings.json": set(live_allowlist_entries()),
            "references/baseline-allowlist.md": set(documented_allowlist_entries()),
        }
        for source, entries in sources.items():
            with self.subTest(source=source):
                missing = NARROWED_GIT_STASH_ALLOWLIST_ENTRIES - entries
                self.assertEqual(
                    missing,
                    set(),
                    f"{source} is missing the narrowed git stash shape(s) {sorted(missing)}",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_baseline_allowlist_documents_the_stash_drop_and_clear_exclusion(
        self,
    ) -> None:
        text = (ROOT / "references/baseline-allowlist.md").read_text(encoding="utf-8")
        not_included = text.split("## NOT included", 1)[1]
        self.assertIn("git stash drop", not_included)
        self.assertIn("git stash clear", not_included)
        self.assertIn(
            "reflog",
            not_included,
            "the exclusion needs the same one-line reason its neighbours "
            "(`git checkout*`/`git clean*`) carry, not just a bare listing",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_baseline_allowlist_tier2_carries_the_still_undone_cr39_cr54_additions(
        self,
    ) -> None:
        """CR-39 (v12) / CR-54 (v11): two of the three settings entries landed;
        `references/baseline-allowlist.md` Tier 2 never gained the matching
        template entries. The third (`probe_runner.py`) is now actively forbidden
        by a landed contract test, not merely absent — see the sibling test below.
        """
        entries = set(documented_allowlist_entries())
        self.assertTrue(
            entries,
            "references/baseline-allowlist.md: no allowlist entries found; "
            "sweep is vacuous",
        )
        missing = REQUIRED_TIER2_BASELINE_ADDITIONS - entries
        self.assertEqual(
            missing,
            set(),
            f"references/baseline-allowlist.md is missing {sorted(missing)}",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_documented_allowlist_rejects_direct_probe_runner_approvals(
        self,
    ) -> None:
        """CR-39 (v12) / CR-54 (v11): the primary risk of both findings is the
        forbidden entry landing in the *template* every new project copies —
        `direct_probe_runner_permission_entries` already guards
        `.claude/settings*.json`; apply it to `documented_allowlist_entries()`
        too, so planting the entry in `references/baseline-allowlist.md` is a
        red suite rather than a silent grant handed to every future project.
        """
        entries = documented_allowlist_entries()
        self.assertTrue(
            entries,
            "references/baseline-allowlist.md: no allowlist entries found; "
            "direct-runner sweep is vacuous",
        )
        offending = direct_probe_runner_permission_entries(entries)
        self.assertEqual(
            offending,
            set(),
            "references/baseline-allowlist.md must not document a direct "
            f"probe-runner approval: {sorted(offending)}",
        )
        # Negative fixture: the detector must actually catch the literal spelling
        # CR-39/CR-54 both ask for, if it were ever planted in the template.
        self.assertEqual(
            direct_probe_runner_permission_entries(
                entries + ["Bash(python3 tools/probe_runner.py*)"]
            ),
            {"Bash(python3 tools/probe_runner.py*)"},
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_baseline_allowlist_documents_the_probe_runner_exclusion(self) -> None:
        text = (ROOT / "references/baseline-allowlist.md").read_text(encoding="utf-8")
        not_included = text.split("## NOT included", 1)[1]
        self.assertIn("probe_runner.py", not_included)
        self.assertIn(
            "mutates",
            not_included,
            "the exclusion needs a stated reason, matching the one-line-reason "
            "convention its `git stash drop`/`clear` neighbours carry",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_active_agent_permission_files_reject_clone_approvals(self) -> None:
        sources = agent_permission_entries()
        self.assertTrue(
            sources,
            "no active agent permission files found; local-clone sweep is vacuous",
        )
        offending = {
            f"{source}: {entry}"
            for source, entries in sources.items()
            for entry in local_clone_permission_entries(entries)
        }
        self.assertEqual(
            offending,
            set(),
            "active agent permission files must not pre-approve executable Git "
            f"clones: {sorted(offending)}",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_active_agent_permission_files_reject_direct_probe_runner_approvals(
        self,
    ) -> None:
        sources = agent_permission_entries()
        self.assertTrue(
            sources,
            "no active agent permission files found; direct-runner sweep is vacuous",
        )
        offending = {
            f"{source}: {entry}"
            for source, entries in sources.items()
            for entry in direct_probe_runner_permission_entries(entries)
        }
        self.assertEqual(
            offending,
            set(),
            "active agent permission files must not pre-approve the child-only "
            f"probe runner: {sorted(offending)}",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_active_and_documented_allowlists_reject_the_delegated_bypass_flag(
        self,
    ) -> None:
        """OP-03 / IMPL-16: a delegated card must be able to write, so the launch
        grant cannot simply be withheld — which makes the sandbox-bypass flag the
        thing that has to be refused by name. Both halves are asserted separately
        here, in the shape of the probe-runner precedent above: the template's
        `## NOT included` section names the flag with its one-line reason, and
        neither the active permission files nor the template documents an entry
        carrying it. Deleting the bullet reddens this test; planting a bypass
        spelling in `.claude/settings.json` reddens it too.
        """
        text = (ROOT / "references/baseline-allowlist.md").read_text(encoding="utf-8")
        excluded = text.split("## NOT included", 1)[1]
        not_included = excluded.split("## How to apply", 1)[0]
        self.assertIn(
            DELEGATED_BYPASS_FLAG,
            not_included,
            "references/baseline-allowlist.md: `## NOT included` must refuse the "
            "delegated executor's sandbox-bypass flag by name",
        )
        self.assertIn(
            "unsandboxed",
            not_included,
            "the exclusion needs the same one-line reason its `probe_runner.py` "
            "and `git stash drop`/`clear` neighbours carry, not a bare listing",
        )

        sources = dict(agent_permission_entries())
        self.assertTrue(
            sources,
            "no active agent permission files found; bypass sweep is vacuous",
        )
        documented = documented_allowlist_entries()
        self.assertTrue(
            documented,
            "references/baseline-allowlist.md: no allowlist entries found; "
            "bypass sweep is vacuous",
        )
        sources["references/baseline-allowlist.md"] = documented
        offending = {
            f"{source}: {entry}"
            for source, entries in sources.items()
            for entry in delegated_bypass_permission_entries(entries)
        }
        self.assertEqual(
            offending,
            set(),
            "no allowlist may pre-approve the delegated executor's "
            f"sandbox-bypass flag: {sorted(offending)}",
        )

        # Negative fixtures: the detector catches the plain spelling, an
        # absolute-path spelling of the binary, and the flag placed after other
        # flags rather than immediately after `exec`.
        for planted in (
            f"Bash(codex exec {DELEGATED_BYPASS_FLAG}*)",
            f"Bash(/usr/local/bin/codex exec {DELEGATED_BYPASS_FLAG}*)",
            f"Bash(codex exec --json --cd /tmp {DELEGATED_BYPASS_FLAG}*)",
        ):
            with self.subTest(planted=planted):
                self.assertEqual(
                    delegated_bypass_permission_entries([planted]), {planted}
                )

        # The two halves are asserted separately: with the bullet stripped from a
        # copy of the template text the documentation half is unsatisfied while
        # the active-file sweep still passes, so neither half can carry the other.
        stripped = "\n".join(
            line for line in text.splitlines() if DELEGATED_BYPASS_FLAG not in line
        )
        self.assertNotIn(DELEGATED_BYPASS_FLAG, stripped.split("## NOT included", 1)[1])
        self.assertEqual(
            delegated_bypass_permission_entries(live_allowlist_entries()), set()
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_delegated_launch_grant_is_pinned_and_lives_only_in_settings(
        self,
    ) -> None:
        """OP-03 / IMPL-16: the grant is argv-shaped and confined to this
        repository — its token list carries a working-directory flag, so a launch
        that omits it, or points it elsewhere, falls outside the granted prefix
        and prompts. It stays out of `references/baseline-allowlist.md`, which
        every new project copies.
        """
        granted = delegated_launch_permission_entries(live_allowlist_entries())
        self.assertTrue(
            granted,
            ".claude/settings.json carries no delegated-launch grant, so every "
            "delegated launch prompts",
        )
        for entry in sorted(granted):
            with self.subTest(entry=entry):
                tokens = _entry_command_tokens(entry)
                assert tokens is not None
                self.assertEqual(
                    tokens[1:2],
                    ["exec"],
                    f"{entry}: the grant must pin the non-interactive subcommand",
                )
                self.assertTrue(
                    DELEGATED_WORKING_DIRECTORY_FLAGS.intersection(tokens),
                    f"{entry}: the granted prefix must pin a working-directory "
                    f"flag ({sorted(DELEGATED_WORKING_DIRECTORY_FLAGS)}), or a "
                    "launch anywhere on this host matches it",
                )
                self.assertTrue(
                    len(tokens) > 3,
                    f"{entry}: a two-token `codex exec` grant pins nothing",
                )

        documented = documented_allowlist_entries()
        self.assertTrue(
            documented,
            "references/baseline-allowlist.md: no allowlist entries found; "
            "delegated-grant sweep is vacuous",
        )
        self.assertEqual(
            delegated_launch_permission_entries(documented),
            set(),
            "the delegated-launch grant must not be copied into the template "
            "every new project inherits",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_delegated_grant_pins_a_sandbox_and_carries_no_absolute_path(
        self,
    ) -> None:
        """IMPL-19 / IV-07, widened by IMPL-1 (…-1930): every grant pins a sandbox
        value the task-class rule admits, and stays repository-relative.  The absolute
        home directory it used to carry was one operator's path shipped inside a
        distributed toolkit, and a grant naming no sandbox inherits whatever
        `~/.codex/config.toml` sets — measured here as `danger-full-access`.
        """
        live = live_allowlist_entries()
        self.assertTrue(
            delegated_launch_permission_entries(live),
            "no delegated-launch grant to check",
        )
        self.assertEqual(delegated_grant_defects(live), [])

        # Widening the admitted set does not admit the widest value: a grant pinning it,
        # planted in a copy of the allowlist, is refused by name rather than passing
        # because no such grant happens to be checked in.
        admitted_model = codex_grant_models()[0]
        planted = (
            f"Bash(codex exec --cd . --model {admitted_model} "
            f"--sandbox {DELEGATED_REFUSED_SANDBOX}*)"
        )
        defects = delegated_grant_defects(live + [planted])
        self.assertEqual(len(defects), 1, defects)
        self.assertIn(planted, defects[0])
        self.assertIn(DELEGATED_REFUSED_SANDBOX, defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_delegated_grants_pin_the_model_before_the_final_sandbox_token(
        self,
    ) -> None:
        live = live_allowlist_entries()
        granted = sorted(delegated_launch_permission_entries(live))
        admitted_models = set(codex_grant_models())
        all_delegated = delegated_launch_permission_entries(
            live
        ) | delegated_thread_permission_entries(live)
        expected = expected_delegated_grant_matrix()
        self.assertEqual(delegated_grant_matrix(set(granted)), expected)
        self.assertEqual(len(granted), len(expected))
        self.assertEqual(len(all_delegated), 2 * len(expected))
        self.assertEqual(
            len([entry for entry in live if entry in all_delegated]),
            2 * len(expected),
            "duplicate delegated grants must not collapse behind set readers",
        )
        pinned_models = set()
        for entry in granted:
            tokens = _entry_command_tokens(entry)
            assert tokens is not None
            self.assertEqual(tokens[4], "--model")
            self.assertIn(tokens[5], admitted_models)
            pinned_models.add(tokens[5])
            self.assertEqual(tokens[-2], "--sandbox")
            self.assertIn(tokens[-1], DELEGATED_PINNED_SANDBOXES)
            self.assertEqual(
                re.search(r"--sandbox (\S+?)\*?\)", entry).group(1), tokens[-1]
            )
            other = " ".join(tokens[:5] + ["another-model"] + tokens[6:])
            missing = " ".join(tokens[:4] + tokens[6:])
            self.assertFalse(
                any(grant_admits(g, other) or grant_admits(g, missing) for g in granted)
            )
        self.assertEqual(pinned_models, admitted_models)

        for planted in (
            "Bash(tools/codex exec --cd . --model another-model --sandbox read-only*)",
            "Bash(tools/codex exec --cd . --model * --sandbox read-only*)",
            "Bash(tools/codex exec --cd . --sandbox read-only*)",
        ):
            with self.subTest(planted=planted):
                defects = delegated_grant_defects([planted])
                self.assertTrue(defects)
                self.assertTrue(any("model" in defect for defect in defects), defects)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_managed_launcher_replaces_every_bare_exec_grant(self) -> None:
        granted = delegated_launch_permission_entries(live_allowlist_entries())
        self.assertEqual(len(granted), len(expected_delegated_grant_matrix()))
        for entry in granted:
            self.assertEqual(_entry_command_tokens(entry)[0], "tools/codex")
        self.assertFalse(
            any(
                entry.startswith("Bash(codex exec")
                for entry in live_allowlist_entries()
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_python_client_has_its_own_pinned_grant_reader(self) -> None:
        granted = delegated_thread_permission_entries(live_allowlist_entries())
        admitted_models = set(codex_grant_models())
        self.assertEqual(
            delegated_grant_matrix(granted), expected_delegated_grant_matrix()
        )
        self.assertEqual(len(granted), len(expected_delegated_grant_matrix()))
        self.assertEqual(
            delegated_thread_permission_entries(documented_allowlist_entries()), set()
        )
        values = set()
        models = set()
        for entry in granted:
            tokens = _entry_command_tokens(entry)
            self.assertEqual(
                tokens[:5],
                [
                    "python3",
                    "tools/codex_thread.py",
                    "--cd",
                    ".",
                    "--model",
                ],
            )
            self.assertIn(tokens[5], admitted_models)
            models.add(tokens[5])
            self.assertEqual(tokens[-2], "--sandbox")
            values.add(tokens[-1])
            self.assertEqual(
                re.search(r"--sandbox (\S+?)\*?\)", entry).group(1), tokens[-1]
            )
            self.assertNotIn("/Users/", entry)
            self.assertTrue(grant_admits(entry, " ".join(tokens) + " --effort high"))
            for altered in (
                tokens[:-2],
                tokens[:-1] + [DELEGATED_REFUSED_SANDBOX],
                tokens[:4] + tokens[6:],
                tokens[:5] + ["another-model"] + tokens[6:],
            ):
                self.assertFalse(
                    any(
                        grant_admits(g, " ".join(altered) + " --effort high")
                        for g in live_allowlist_entries()
                    )
                )
        self.assertEqual(values, set(DELEGATED_PINNED_SANDBOXES))
        self.assertEqual(models, admitted_models)
        admitted_model = codex_grant_models()[0]
        for planted in (
            f"Bash(python3 tools/codex_thread.py --cd . --model {admitted_model}*)",
            "Bash(python3 tools/codex_thread.py --sandbox danger-full-access*)",
            "Bash(python3 /Users/example/codex_thread.py --sandbox read-only*)",
            "Bash(python3 tools/codex_thread.py --cd . --model * --sandbox read-only*)",
        ):
            self.assertIn(planted, delegated_thread_permission_entries([planted]))
            self.assertTrue(delegated_grant_defects([planted]))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_delegated_launch_omitting_the_pinned_sandbox_is_not_granted(
        self,
    ) -> None:
        """The grants are checked by constructing launch strings and asking whether an
        entry admits them, rather than by reading the entry.  Refusing
        `--dangerously-bypass-approvals-and-sandbox` by name was measured to buy nothing
        on this host: the flag is not what grants full access, the config is.

        IMPL-1 (…-1930): the grant matrix is keyed by the advisory model set and
        executable route. Each exact entry is still exercised against all three
        sandbox launch strings on its own.
        """
        granted = sorted(delegated_launch_permission_entries(live_allowlist_entries()))
        pinned_by_value = {}
        for entry in granted:
            tokens = _entry_command_tokens(entry)
            assert tokens is not None
            index = tokens.index(DELEGATED_SANDBOX_FLAG)
            pinned_by_value.setdefault(tokens[index + 1], []).append(entry)
        self.assertEqual(
            sorted(pinned_by_value),
            sorted(DELEGATED_PINNED_SANDBOXES),
            f"expected both admitted sandbox values among the model grants: {granted}",
        )

        prompt = ' "implement IMPL-1"'
        for entry in granted:
            tokens = _entry_command_tokens(entry)
            assert tokens is not None
            index = tokens.index(DELEGATED_SANDBOX_FLAG)
            value = tokens[index + 1]
            with self.subTest(sandbox=value, entry=entry):
                with_sandbox = " ".join(tokens) + prompt
                without_sandbox = (
                    " ".join(tokens[:index] + tokens[index + 2 :]) + prompt
                )
                wider = (
                    " ".join(
                        tokens[: index + 1]
                        + [DELEGATED_REFUSED_SANDBOX]
                        + tokens[index + 2 :]
                    )
                    + prompt
                )

                self.assertTrue(
                    grant_admits(entry, with_sandbox),
                    f"{entry} does not admit its own pinned launch: {with_sandbox}",
                )
                self.assertFalse(
                    any(grant_admits(other, without_sandbox) for other in granted),
                    f"a grant admits a launch naming no sandbox: {without_sandbox}",
                )
                self.assertFalse(
                    any(grant_admits(other, wider) for other in granted),
                    f"a grant admits the refused widest sandbox: {wider}",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_routed_model_can_be_launched_read_only(self) -> None:
        """IMPL-1 (…-0421) / IV-01 (…-2320): the probe posture must be grantable.

        `references/runtime-execution.md` `## Delegated execution` pins `--sandbox
        read-only` for a launch that only asks a question or runs a probe, and routes
        a probe to the `economy` pair. When each routed model carried one sandbox and
        that sandbox was the writing one, that documented posture fell outside every
        granted prefix and the next conforming probe prompted. The launch strings are
        constructed and asked of the shipped reader, so this measures the allowlist's
        own prefix semantics rather than a substring of the file.
        """
        live = live_allowlist_entries()
        routes = (
            "tools/codex exec --cd . --model {model} --sandbox read-only "
            "-c model_reasoning_effort=max probe",
            "python3 tools/codex_thread.py --cd . --model {model} --sandbox read-only "
            "--effort max --prompt probe",
        )
        for model in codex_grant_models():
            for route in routes:
                command = route.format(model=model)
                with self.subTest(model=model, command=command):
                    self.assertTrue(
                        any(grant_admits(entry, command) for entry in live),
                        f"no grant admits the documented probe posture: {command}",
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_local_clone_permission_probe_distinguishes_active_config_from_history(
        self,
    ) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            settings = root / ".claude/settings.json"
            settings.parent.mkdir(parents=True)
            settings.write_text(
                json.dumps({"permissions": {"allow": ["Bash(git status*)"]}}),
                encoding="utf-8",
            )
            history = root / "docs/history.md"
            history.parent.mkdir(parents=True)
            history.write_text(
                "Historical evidence: Bash(git clone*), Bash(git clone --local*), Bash(git clone -l*), "
                "and Bash(python3 tools/probe_runner.py*)\n",
                encoding="utf-8",
            )

            self.assertEqual(
                local_clone_permission_entries(
                    agent_permission_entries(root)[".claude/settings.json"]
                ),
                set(),
                "historical prose must not become an executable permission finding",
            )
            self.assertEqual(
                direct_probe_runner_permission_entries(
                    agent_permission_entries(root)[".claude/settings.json"]
                ),
                set(),
                "historical prose must not become a direct-runner permission finding",
            )

            settings.write_text(
                json.dumps(
                    {
                        "permissions": {
                            "allow": [
                                "Bash(git clone --local*)",
                                "Bash(git clone -l*)",
                                "Bash(git clone*)",
                                "Bash(wrapper git clone *)",
                                "Bash(git -C . clone*)",
                                "Bash(git clone --shared*)",
                                "Bash(wrapper git clone --local *)",
                                "Bash(wrapper git clone -l *)",
                                "Bash(git -C . clone --local*)",
                                "Bash(git -C . clone -l*)",
                                "Bash(git --literal-pathspecs clone --local*)",
                                "Bash(git --literal-pathspecs clone -l*)",
                                "Bash(git clone -lq*)",
                                "Bash(git clone -ql*)",
                                "Bash(git clone --loc*)",
                                "Bash(wrapper git clone -lq *)",
                                "Bash(python3 tools/probe_runner.py*)",
                                "Bash(probe_runner.py*)",
                                "Bash(wrapper python3 tools/probe_runner.py *)",
                                "Bash(/usr/bin/python3 /tmp/toolkit/tools/probe_runner.py *)",
                            ]
                        }
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                local_clone_permission_entries(
                    agent_permission_entries(root)[".claude/settings.json"]
                ),
                {
                    "Bash(git clone --local*)",
                    "Bash(git clone -l*)",
                    "Bash(git clone*)",
                    "Bash(wrapper git clone *)",
                    "Bash(git -C . clone*)",
                    "Bash(git clone --shared*)",
                    "Bash(wrapper git clone --local *)",
                    "Bash(wrapper git clone -l *)",
                    "Bash(git -C . clone --local*)",
                    "Bash(git -C . clone -l*)",
                    "Bash(git --literal-pathspecs clone --local*)",
                    "Bash(git --literal-pathspecs clone -l*)",
                    "Bash(git clone -lq*)",
                    "Bash(git clone -ql*)",
                    "Bash(git clone --loc*)",
                    "Bash(wrapper git clone -lq *)",
                },
            )
            self.assertEqual(
                direct_probe_runner_permission_entries(
                    agent_permission_entries(root)[".claude/settings.json"]
                ),
                {
                    "Bash(python3 tools/probe_runner.py*)",
                    "Bash(probe_runner.py*)",
                    "Bash(wrapper python3 tools/probe_runner.py *)",
                    "Bash(/usr/bin/python3 /tmp/toolkit/tools/probe_runner.py *)",
                },
            )


def prescribed_hybrid_calque_forms(text: str) -> list[str]:
    """The Polish forms `references/polish-output-profile.md`'s own `## Avoid
    hybrids and calques` section prescribes — the backticked spans inside each
    `write ... .` clause, derived from the artifact rather than hardcoded here.
    """
    section = text.split("## Avoid hybrids and calques", 1)[1].split("## ", 1)[0]
    prescribed: list[str] = []
    for clause in re.findall(r"write ([^.]*)\.", section):
        prescribed.extend(re.findall(r"`([^`]+)`", clause))
    return prescribed


class PolishOutputProfileContractTests(unittest.TestCase):
    """CR-61: `references/polish-output-profile.md` is the toolkit's one authority
    for Polish output quality — cited by `brain-memory`, `session-wrap-up`,
    `review-cycle` and `goal-loop.md` — and its own prescriptive list carried a
    misspelling. The imperative of *wdrożyć* is `wdróż` (the o→ó alternation of
    *położyć→połóż*, *wrócić→wróć*); `wdroż` is not a word.
    """

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_profile_prescribes_the_correct_imperative_not_the_misspelling(
        self,
    ) -> None:
        text = (ROOT / "references/polish-output-profile.md").read_text(
            encoding="utf-8"
        )
        prescribed = prescribed_hybrid_calque_forms(text)
        self.assertTrue(
            prescribed,
            "references/polish-output-profile.md: `## Avoid hybrids and "
            "calques` is vacuous",
        )
        self.assertIn(
            "wdróż",
            prescribed,
            "the profile no longer prescribes the correct imperative of *wdrożyć*",
        )
        self.assertNotIn(
            "wdroż",
            prescribed,
            "the profile still prescribes the misspelling `wdroż`",
        )

        # Mutation probe: reintroducing the misspelling must redden this test,
        # matching the `test_new_repository_artifacts_are_english_except_for_the_
        # goal_condition` convention of proving the guard on its own mutation.
        mutated = text.replace("wdróż", "wdroż", 1)
        self.assertNotEqual(mutated, text)
        mutated_prescribed = prescribed_hybrid_calque_forms(mutated)
        self.assertIn(
            "wdroż",
            mutated_prescribed,
            "the language guard cannot detect its own representative mutation",
        )
        self.assertNotIn("wdróż", mutated_prescribed)


class StartImplRepairInvocationContractTests(unittest.TestCase):
    """IMPL-02: the target repair grammar is explicit without activating itself.

    This is a contract over the shipped instruction, not a second lifecycle state store:
    the phase oracle still decides whether a concrete report and subset are admissible.
    """

    TARGET_FORM = "/start-impl {guide} {repair-card-IDs} {latest-verification-report}"
    BOOTSTRAP_FORM = "/start-impl {guide} {repair-card-IDs}"
    TARGET_VERIFY_FORM = "/impl-verify {guide} {latest-impl-report}"
    BOOTSTRAP_VERIFY_FORM = "/impl-verify {guide}"
    # The terminal summary is the last text an operator reads, and `impl-verify`
    # forbids path discovery — so the block must carry the whole two-argument
    # invocation, line-anchored, not a pointer to the file that holds it.
    SUMMARY_INVOCATION = re.compile(r"^ *(/impl-verify +(\S+) +(\S+)) *$", re.M)
    SUMMARY_REPORT_LINE = re.compile(r"^ *Report: (\S+) *$", re.M)
    SUMMARY_SUBSTITUTION = "substituted with this run's exact values"
    OPENING_VERIFY_REPORT = (
        "docs/impl-guides/merged-review-v2-impl-guide-20260808-1514"
        "-verify-report-20260808-1916.md"
    )
    INTERFACE_CARDS = {
        "docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-02",
        "docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-03",
    }
    ADMISSION_INVARIANTS = {
        "feedback_path=exact",
        "feedback_guide=current",
        "feedback_head=current",
        "repair_selection=exact",
        "repair_scope=target",
        "prior_implementation=newest",
    }

    def skill_text(self) -> str:
        return (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")

    def section(self, text: str, start: str, end: str) -> str:
        start_at = text.index(start)
        return text[start_at : text.index(end, start_at)]

    def contract_errors(self, text: str) -> list[str]:
        """Return structural omissions without interpreting lifecycle evidence."""
        errors: list[str] = []
        try:
            input_section = self.section(text, "## INPUT", "## BEFORE YOU START")
            admission = self.section(
                input_section,
                "### Repair admission — atomic and fail closed",
                "### Invocation-interface gate — open",
            )
            interface = input_section[
                input_section.index("### Invocation-interface gate — open") :
            ]
        except ValueError as error:
            return [f"missing input-contract section: {error}"]

        input_flat = " ".join(input_section.split())
        interface_flat = " ".join(interface.split())

        if input_section.count(self.TARGET_FORM) != 1:
            errors.append("target form must occur exactly once in INPUT")
        if "third argument is valid only for a repair" not in input_flat.lower():
            errors.append("third argument is not repair-only")
        if (
            "An initial/full invocation that supplies a third feedback argument is rejected"
            not in input_flat
        ):
            errors.append("initial/full third argument is not refused")
        if "file discovery is not identity" not in input_flat:
            errors.append("report discovery is not refused")
        if "verification_chain_head" not in input_flat:
            errors.append("latest report is not bound to the chain head")

        labels = set(re.findall(r"`([a-z_]+=[a-z]+)`:", admission))
        if labels != self.ADMISSION_INVARIANTS:
            errors.append(f"admission invariants differ: {sorted(labels)}")
        errors.extend(
            f"repair does not reject {feedback_state} feedback"
            for feedback_state in ("stale", "unrelated", "reused")
            if feedback_state not in admission
        )
        required_rules = (
            "partial`/`failed`/`blocked`",
            "previously `verified` card only when",
            "`not checked` abstains",
            "already consumed",
            "stop without attempting cards or emitting a lifecycle report",
            "duplicate-free list",
            "Fold the whole verification chain",
            "open target `IV-nn`",
            "declaration is generated with `--cards` before the agent launches",
        )
        errors.extend(
            f"missing fail-closed rule: {required}"
            for required in required_rules
            if required not in input_flat
        )

        # The gate opened on 2026-08-08. What this section must now carry is the
        # evidence that opened it — both interface cards, the exact verification
        # report that verified them, and the phase-test command — so that a later
        # reader can re-check the claim rather than take the word "open" on trust.
        if "**active**" not in interface:
            errors.append("target form is not explicitly active")
        errors.extend(
            f"interface section omits {card}"
            for card in self.INTERFACE_CARDS
            if card not in interface
        )
        if (
            "python3 -m unittest tests.test_review_cycle_phase_contract"
            not in interface
        ):
            errors.append("interface section omits the phase-test gate")
        if self.OPENING_VERIFY_REPORT not in interface:
            errors.append("interface section omits the report that opened the gate")
        if (
            "Documentation or passing tests without independent card verification"
            not in interface_flat
        ):
            errors.append("interface section drops the never-open-on-text rule")
        # The retired prelude must not return by any of its three surfaces.
        errors.extend(
            f"retired bootstrap prelude returned: {retired}"
            for retired in (
                "Verification feedback: {exact latest verification-report path}",
                "**inactive**",
                "not a positional argument during bootstrap",
            )
            if retired in interface_flat
        )

        # Mutations pass text directly, so re-extract its fenced Markdown locally.
        report_blocks = [
            block
            for block in ANY_FENCED_BLOCK.findall(text)
            if block.startswith("# Implementation Report")
        ]
        if len(report_blocks) != 1:
            errors.append("implementation report template is not unique")
        else:
            report = report_blocks[0]
            report_fields = (
                "**Invocation mode:**",
                "**Verification feedback:**",
                "**Previous verification-chain head:**",
                "**Newest prior implementation evidence:**",
                "**Attempted card subset:**",
            )
            errors.extend(
                f"implementation report omits {field}"
                for field in report_fields
                if field not in report
            )
            if "same exact admitted set" not in text:
                errors.append("report rows and Handoff may broaden the admitted subset")
            if "first pass records\n`none`" not in text:
                errors.append(
                    "report does not give the first pass a canonical chain head"
                )
            handoff_rules = (
                "**Verify next:**",
                self.TARGET_VERIFY_FORM,
                "never\n  discover or substitute it",
            )
            errors.extend(
                f"implementation report omits the verification handoff: {rule}"
                for rule in handoff_rules
                if rule not in report
            )
            handoff_next_rules = (
                "- Next: `/impl-verify {exact guide path} "
                "{this exact implementation-report path}`",
            )
            errors.extend(
                f"implementation-report Handoff Next omits: {rule}"
                for rule in handoff_next_rules
                if rule not in report
            )
            # Both halves of the retired branch: a Next that drops the report
            # argument, and the closed-gate label that used to introduce it.
            if "- Next: `/impl-verify {exact guide path}`" in report:
                errors.append("implementation-report Handoff drops the report argument")
            if "Bootstrap gate closed" in report:
                errors.append("implementation report restores the closed-gate branch")

        try:
            next_step = text[text.index("## NEXT STEP") :]
        except ValueError:
            errors.append("missing gate-aware NEXT STEP")
        else:
            next_step_flat = " ".join(next_step.split())
            next_step_rules = (
                "fresh session",
                self.TARGET_VERIFY_FORM,
                "naming its exact implementation report",
            )
            errors.extend(
                f"NEXT STEP omits the verification handoff: {rule}"
                for rule in next_step_rules
                if rule not in next_step_flat
            )
            if "bootstrap" in next_step_flat.lower():
                errors.append("NEXT STEP restores the retired bootstrap branch")
            if "Next: /impl-verify to check compliance" in text:
                errors.append("summary reverts to an ungated verification instruction")

        try:
            summary = self.section(text, "### Summary to user", "## NEXT STEP")
        except ValueError:
            errors.append("missing summary block")
        else:
            calls = self.SUMMARY_INVOCATION.findall(summary)
            if len(calls) != 1:
                errors.append(
                    "summary block must carry exactly one two-argument "
                    f"/impl-verify invocation, found {len(calls)}"
                )
            else:
                _, guide_argument, report_argument = calls[0]
                report_line = self.SUMMARY_REPORT_LINE.search(summary)
                if report_line is None:
                    errors.append("summary block omits the Report: line")
                elif report_argument != report_line.group(1):
                    errors.append(
                        "summary invocation's second argument is not the "
                        "implementation-report path the Report: line prints"
                    )
                if "docs/impl-guides/" not in guide_argument:
                    errors.append(
                        "summary invocation's first argument is not the guide"
                    )
            if self.SUMMARY_SUBSTITUTION not in " ".join(summary.split()):
                errors.append("summary block omits the substitution obligation")
        return errors

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_shipped_repair_contract_is_complete_and_bootstrapped(self) -> None:
        self.assertEqual(self.contract_errors(self.skill_text()), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_attempted_set_binds_a_new_report_and_history_reads_card_results(
        self,
    ) -> None:
        """The written scope of the three-way equality is the one the guard enforces.

        `finding_guard` holds a report that is not active at HEAD — untracked,
        staged, a draft, or a committed Handoff-less stub — to its declared set,
        and reads one active at HEAD by its Card results, in every invocation
        mode. The skill and the lifecycle contract must each say so, or the
        written rule drifts back to the repair-scoped sentence OP-05 measured.
        """
        skill = " ".join(self.skill_text().split())
        self.assertIn(
            "Reports not active at HEAD keep `Attempted card subset`, Card results "
            "and Handoff Scope the same exact admitted set, repair or not;",
            skill,
        )
        self.assertIn("all others use Card results.", skill)
        lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        paragraphs = [" ".join(block.split()) for block in lifecycle.split("\n\n")]
        stated = [
            index
            for index, paragraph in enumerate(paragraphs)
            if "Until active at HEAD" in paragraph
        ]
        self.assertEqual(1, len(stated), "the new-report scope is stated once")
        paragraph = paragraphs[stated[0]]
        self.assertIn("its exact `Attempted card subset` refs", paragraph)
        self.assertIn("even as a committed Handoff-less stub", paragraph)
        self.assertIn("then they are its attempted set", paragraph)
        # Beside Card results: the paragraph follows that section's own example.
        self.assertIn("## Card results", paragraphs[stated[0] - 1])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_summary_invocation_must_live_inside_the_summary_block(self) -> None:
        """Moving the line to NEXT STEP satisfies the old rules and fails the new one."""
        text = self.skill_text()
        line = (
            "  /impl-verify docs/impl-guides/{guide-name}.md "
            "docs/impl-guides/{scope-stem}-impl-report-YYYYMMDD-HHMM.md"
        )
        self.assertIn(line, text, "mutation subject disappeared")
        moved = text.replace(line + "\n", "", 1) + "\n" + line + "\n"
        errors = self.contract_errors(moved)
        self.assertTrue(errors, "a relocated invocation left the contract green")
        self.assertFalse(
            [error for error in errors if error.startswith("NEXT STEP omits")],
            "the move must fail the summary branch, not the NEXT STEP rules",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_interface_and_admission_mutations_fail_the_contract(self) -> None:
        text = self.skill_text()
        mutations = {
            "drop third argument": (
                self.TARGET_FORM,
                self.BOOTSTRAP_FORM,
            ),
            "permit third argument on initial invocation": (
                "An initial/full invocation that supplies a third\nfeedback argument is rejected",
                "An initial/full invocation may supply a third\nfeedback argument",
            ),
            "broaden repair selection": (
                "`repair_selection=exact`:",
                "`repair_selection=subset`:",
            ),
            "drop the repair declaration's --cards sentence": (
                "Once admission clears, the repair's declaration is generated with "
                "`--cards` before the\nagent launches.",
                "Once admission clears, the repair's declaration is generated.",
            ),
            "unstate that the target form is active": ("**active**", "documented"),
            "drop the second interface card": (
                "merged-review-v2-impl-guide-20260808-1514.md#IMPL-03",
                "merged-review-v2-impl-guide-20260808-1514.md#IMPL-02",
            ),
            "drop the report that opened the gate": (
                self.OPENING_VERIFY_REPORT,
                "the previous verification-chain head",
            ),
            "open the gate on documentation alone": (
                "without independent card verification never open a gate",
                "never open a gate",
            ),
            "restore the retired feedback prelude": (
                "The prelude this replaced required printing",
                "Before repair, print `Verification feedback: "
                "{exact latest verification-report path}`. The prelude this replaced required "
                "printing",
            ),
            "drop exact feedback from report": (
                "- **Verification feedback:**",
                "- **Feedback summary:**",
            ),
            "permit discovered feedback": (
                "file discovery is not identity",
                "file discovery may resolve identity",
            ),
            "permit stale feedback": ("stale", "recent"),
            "permit unrelated feedback": ("unrelated", "same-guide"),
            "permit reused feedback": ("reused", "fresh"),
            "drop chain head from implementation report": (
                "- **Previous verification-chain head:**",
                "- **Prior verification note:**",
            ),
            "drop the verification handoff label": (
                "**Verify next:**",
                "**Optionally:**",
            ),
            "drop target verification argument": (
                self.TARGET_VERIFY_FORM,
                self.BOOTSTRAP_VERIFY_FORM,
            ),
            "drop the report argument from Handoff Next": (
                "- Next: `/impl-verify {exact guide path} "
                "{this exact implementation-report path}`",
                "- Next: `/impl-verify {exact guide path}`",
            ),
            "reduce the summary invocation to one argument": (
                "  /impl-verify docs/impl-guides/{guide-name}.md "
                "docs/impl-guides/{scope-stem}-impl-report-YYYYMMDD-HHMM.md",
                "  /impl-verify docs/impl-guides/{guide-name}.md",
            ),
            "delete the summary substitution obligation": (
                "substituted with this run's exact values",
                "recorded somewhere in the report",
            ),
            "restore the closed-gate branch in NEXT STEP": (
                "naming its exact implementation report",
                "or, while the bootstrap gate is closed, naming nothing",
            ),
        }
        for name, (old, new) in mutations.items():
            with self.subTest(mutation=name):
                self.assertIn(old, text, f"mutation subject disappeared: {old}")
                self.assertTrue(
                    self.contract_errors(text.replace(old, new, 1)),
                    f"{name} left the repair invocation contract green",
                )


# The report-staging bullet in `CLAUDE.md` prescribed a retired recipe — running the
# modules `grep -l tracked_markdown_records tests/*.py` names — after the delivery path
# had cut over to the staged-role dispatcher, and claimed two skill files carried a
# string `tests/test_runtime_execution_contract.py` asserts is absent from them. The
# bullet soft-wraps, so this reads the file as one whitespace-collapsed string.
class ReportStagingBulletTests(unittest.TestCase):
    """`CLAUDE.md` names the staged-role dispatcher, not the retired grep recipe."""

    RETIRED = re.compile(
        r"grep\s+-\S*l\S*\s+tracked_markdown_records"
        r"|tracked_markdown_records\s+tests/\*\.py"
    )
    DISPATCHER = re.compile(r"lifecycle_gate_dispatch|Staged role gate")

    def collapsed(self) -> str:
        return " ".join((ROOT / "CLAUDE.md").read_text(encoding="utf-8").split())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_retired_grep_recipe_is_absent(self) -> None:
        self.assertEqual(
            [],
            self.RETIRED.findall(self.collapsed()),
            "CLAUDE.md still prescribes the retired tracked_markdown_records grep recipe; "
            "the staged-role dispatcher replaced it",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_role_dispatcher_is_named(self) -> None:
        self.assertTrue(
            self.DISPATCHER.search(self.collapsed()),
            "CLAUDE.md names neither tools/lifecycle_gate_dispatch.py nor the "
            "`### Staged role gate` contract that owns report staging",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reintroducing_the_retired_recipe_reddens(self) -> None:
        mutated = self.collapsed().replace(
            "Stage the report by exact path",
            "run the modules `grep -l tracked_markdown_records tests/*.py` names",
            1,
        )
        self.assertTrue(self.RETIRED.findall(mutated))


# --- OP-01: an agent may not re-run a gate to reconfirm an unchanged verdict ----------
#
# `docs/audits/operator-findings-20260903-1444-agents-reverify-in-a-loop.md#OP-01`
# measured the `-1818` round's implementation-report agent running
# `tests.test_report_content_contract` 24 times and `tools/lifecycle_gate_dispatch.py`
# 12 times — 36 runs of the repository's slowest module at 864 s, 1,508 s and 1,711 s
# per run, every sampled result `OK`. That is a re-verification loop, not a repair loop.
# `references/worker-execution-protocol.md` mentioned gates 15 times and bounded
# repetition nowhere.
#
# The bound is on repeating an *unchanged* verdict and on nothing else. Five cards in
# that same round broke guards in modules they did not own, and the repair was agents
# running a module outside their named file set in one pass — so the breadth permission
# is asserted here beside the bound, and a mutation that narrows breadth reddens.
#
# Both copies are asserted as a pair: the worker reading only `start-impl/SKILL.md` and
# the worker reading only the protocol have to see the same rule, so deleting either
# copy alone reddens.
GATE_BOUND_FILES = ("references/worker-execution-protocol.md", "start-impl/SKILL.md")

GATED_COMMIT_FILES = (
    "start-impl/SKILL.md",
    "impl-verify/SKILL.md",
    "references/review-lifecycle.md",
)
GATED_COMMIT_SENTENCE = (
    "Commit exactly what this gate passed and nothing else: never commit while foreign "
    "or unrelated work is staged, and re-derive the plan immediately before committing, "
    "because a path added, removed or re-staged since the gate — an integrator repair to "
    "a writer's file included — is its own staged gate and its own commit."
)

VERIFIER_ADMISSION_FILES = ("start-impl/SKILL.md", "impl-verify/SKILL.md")
# OP-06 (…-0418): the sentence named the full form, which reads a verifier's own
# native launch record — a record that does not exist until that verifier is
# launched. The one round that obeyed it borrowed a previous round's transcript and
# got `writer joins at or after admission start` for its trouble. `--probe` is the
# form that answers the collection half alone, so the pre-launch step names it.
VERIFIER_ADMISSION_SENTENCE = (
    "Before verifier launch, run `python3 <resolved-toolkit>/tools/round_evidence.py admitted-state\n"
    "--probe --guide <guide> --cards <attempted IDs> …` at current HEAD. Require exit 0; repair missing\n"
    "card receipts or stale writer evidence, then re-collect before launch."
)

# The exact reader `OP-01` records, kept verbatim so the finding's own `Read how` and
# this test cannot drift apart.
GATE_REPETITION_BOUND = re.compile(
    r"once per (?:card|artifact)|only once|do not re-?run", re.IGNORECASE
)
GATE_VERDICT_OF_RECORD = re.compile(
    r"\*\*verdict of record\*\*; an agent's green run on its own worktree never is",
    re.IGNORECASE,
)
GATE_RERUN_LICENCE = re.compile(
    r"after a change that could alter (?:the|its) result", re.IGNORECASE
)
GATE_BREADTH_PERMISSION = re.compile(
    r"run a module outside its named file set", re.IGNORECASE
)


# OP-01 (round 10): the predecessor rule pinned "The whole-tree run is the gate that
# decides a wave" plus a `c619a3d` measurement — which is exactly what made a four-wave
# round pay five whole-tree runs (5-10 min each) before the verifier's own sixth. The
# operator's rule (`D-17`, `D-27`): a wave's own verdict is its cards' named modules plus
# the wave gate; the whole-tree command runs once, at the round's final integration, and a
# late regression is attributed to its wave by diffing the failing-record-set block
# `tools/concurrent_test_run.py` already emits (round 7 `IMPL-3`), never by re-running the
# whole tree at an earlier wave. Both copies are read as a pair, and the old per-wave
# sentence must not have crept back into either.
WHOLE_TREE_DECIDES_A_WAVE = re.compile(
    r"whole-tree run is the gate that decides a wave", re.IGNORECASE
)
WHOLE_TREE_ONCE_PER_ROUND = re.compile(
    r"whole-tree run decides the round once, at its final integration", re.IGNORECASE
)
WAVE_VERDICT_IS_NAMED_MODULES = re.compile(
    r"wave's own verdict is its cards' named modules plus the wave gate", re.IGNORECASE
)
RECORD_SET_ATTRIBUTION = re.compile(
    r"failing-record-set block[^.]{0,120}round 7[^.]{0,20}IMPL-3", re.IGNORECASE
)


def whole_tree_once_per_round_defects(texts: dict[str, str]) -> list[str]:
    """Defects in the once-per-round whole-tree rule as carried by one file set.

    Soft wraps are collapsed first, exactly as `gate_repetition_defects` does: both copies
    wrap, and a Markdown soft wrap is one line to a reader.
    """
    defects: list[str] = []
    for name, raw in sorted(texts.items()):
        text = " ".join(raw.split())
        if WHOLE_TREE_DECIDES_A_WAVE.search(text):
            defects.append(f"{name} still decides a wave instead of a round")
        if not WHOLE_TREE_ONCE_PER_ROUND.search(text):
            defects.append(
                f"{name} never says the whole-tree run decides the round once, at its "
                "final integration"
            )
        if not WAVE_VERDICT_IS_NAMED_MODULES.search(text):
            defects.append(
                f"{name} never names a wave's own verdict as its cards' named modules "
                "plus the wave gate"
            )
        if not RECORD_SET_ATTRIBUTION.search(text):
            defects.append(
                f"{name} names no failing-record-set attribution for a late regression"
            )
    return defects


def gate_repetition_defects(texts: dict[str, str]) -> list[str]:
    """Defects in the gate-repetition bound as carried by one file set.

    Soft wraps are collapsed first: both copies wrap, and a Markdown soft wrap is one
    line to a reader.
    """
    defects: list[str] = []
    for name, raw in sorted(texts.items()):
        text = " ".join(raw.split())
        if not GATE_REPETITION_BOUND.search(text):
            defects.append(f"{name} bounds gate repetition nowhere")
        if not GATE_VERDICT_OF_RECORD.search(text):
            defects.append(f"{name} carries no verdict-of-record sentence")
        if not GATE_RERUN_LICENCE.search(text):
            defects.append(
                f"{name} licenses no re-run after a change that could alter the result"
            )
        if not GATE_BREADTH_PERMISSION.search(text):
            defects.append(
                f"{name} no longer permits a module outside the named file set in one "
                "pass"
            )
    return defects


def gated_commit_defects(texts: dict[str, str]) -> list[str]:
    """Every staged-role reader carries the same commit-subject sentence."""

    required = " ".join(GATED_COMMIT_SENTENCE.split())
    return [
        f"{name} omits the gated-commit sentence"
        for name in GATED_COMMIT_FILES
        if name not in texts or required not in " ".join(texts[name].split())
    ]


def verifier_admission_defects(texts: dict[str, str]) -> list[str]:
    """Both verification hand-offs prove the round admissible before launch."""

    required = " ".join(VERIFIER_ADMISSION_SENTENCE.split())
    return [
        f"{name} omits admission before verifier launch"
        for name in VERIFIER_ADMISSION_FILES
        if name not in texts or required not in " ".join(texts[name].split())
    ]


def gated_commit_reading(texts: dict[str, str]) -> dict[str, int | bool]:
    """`OP-02`'s exact published reader, kept beside its contract."""

    s, v, lifecycle = (texts[name] for name in GATED_COMMIT_FILES)
    return {
        "files_saying_stage_by_exact_path": sum(
            1
            for text in (s, v, lifecycle)
            if re.search(r"[Ss]tage (this|the) report by exact path", text)
        ),
        "files_forbidding_a_commit_while_foreign_work_is_staged": sum(
            1
            for text in (s, v, lifecycle)
            if re.search(
                r"commit[^.]{0,90}(foreign|another artifact|unrelated)[^.]{0,40}stag",
                text,
                re.IGNORECASE,
            )
        ),
        "control_all_three_files_were_read": min(map(len, (s, v, lifecycle))) > 1000,
    }


class GatedCommitContractTests(unittest.TestCase):
    """OP-02: a gate and its commit retain one immutable staged subject."""

    def shipped(self) -> dict[str, str]:
        return {
            name: (ROOT / name).read_text(encoding="utf-8")
            for name in GATED_COMMIT_FILES
        }

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_all_three_files_carry_the_byte_identical_gated_commit_sentence(
        self,
    ) -> None:
        shipped = self.shipped()
        self.assertEqual(len(GATED_COMMIT_SENTENCE.encode("utf-8")), 322)
        self.assertEqual(gated_commit_defects(shipped), [])
        for name, text in shipped.items():
            with self.subTest(name=name):
                self.assertEqual(text.count(GATED_COMMIT_SENTENCE), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_sentence_from_each_file_names_only_that_file(self) -> None:
        shipped = self.shipped()
        for name in GATED_COMMIT_FILES:
            with self.subTest(name=name):
                mutated = dict(shipped)
                mutated[name] = mutated[name].replace(GATED_COMMIT_SENTENCE, "", 1)
                self.assertEqual(
                    gated_commit_defects(mutated),
                    [f"{name} omits the gated-commit sentence"],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_op_02_published_reading_moves_only_the_forbidden_commit_count(
        self,
    ) -> None:
        self.assertEqual(
            gated_commit_reading(self.shipped()),
            {
                "files_saying_stage_by_exact_path": 2,
                "files_forbidding_a_commit_while_foreign_work_is_staged": 3,
                "control_all_three_files_were_read": True,
            },
        )


class VerifierAdmissionContractTests(unittest.TestCase):
    """OP-05: refusal is repaired before a fresh verifier spends a session."""

    def shipped(self) -> dict[str, str]:
        return {
            name: (ROOT / name).read_text(encoding="utf-8")
            for name in VERIFIER_ADMISSION_FILES
        }

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_skills_carry_the_byte_identical_admission_sentence(self) -> None:
        shipped = self.shipped()
        self.assertEqual(verifier_admission_defects(shipped), [])
        for name, text in shipped.items():
            with self.subTest(name=name):
                self.assertEqual(text.count(VERIFIER_ADMISSION_SENTENCE), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_admission_sentence_names_only_that_file(self) -> None:
        shipped = self.shipped()
        for name in VERIFIER_ADMISSION_FILES:
            with self.subTest(name=name):
                mutated = dict(shipped)
                mutated[name] = mutated[name].replace(
                    VERIFIER_ADMISSION_SENTENCE, "", 1
                )
                self.assertEqual(
                    verifier_admission_defects(mutated),
                    [f"{name} omits admission before verifier launch"],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_op_06_published_reading_names_the_probe_form_in_both_skills(self) -> None:
        """The step both skills publish must be one a caller can actually run.

        `OP-06`'s own cell reads the two halves separately, and so does this: the
        pre-launch requirement is worthless if the named form needs a record that
        exists only after the launch it is supposed to precede.
        """
        shipped = self.shipped()
        self.assertEqual(
            {
                "both_skills_name_the_probe_form": all(
                    "admitted-state --probe --guide <guide> --cards <attempted IDs>"
                    in " ".join(text.split())
                    for text in shipped.values()
                ),
                "both_skills_require_admission_before_launch": all(
                    "Before verifier launch" in text for text in shipped.values()
                ),
                "control_both_files_were_read": min(map(len, shipped.values())) > 1000,
            },
            {
                "both_skills_name_the_probe_form": True,
                "both_skills_require_admission_before_launch": True,
                "control_both_files_were_read": True,
            },
        )


class GateRepetitionBoundTests(unittest.TestCase):
    """OP-01: the bound, the verdict of record, and the breadth permission travel as one."""

    def shipped(self) -> dict[str, str]:
        """Both copies, soft wraps already collapsed.

        Collapsing is idempotent and `gate_repetition_defects` collapses again, so a
        mutation below can be written against the one-line form a reader sees rather
        than against whatever column the source happens to wrap at.
        """
        return {
            name: " ".join((ROOT / name).read_text(encoding="utf-8").split())
            for name in GATE_BOUND_FILES
        }

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_copies_carry_the_whole_rule(self) -> None:
        self.assertEqual(gate_repetition_defects(self.shipped()), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_finding_s_own_reader_returns_a_non_zero_repetition_bound(self) -> None:
        protocol = (ROOT / GATE_BOUND_FILES[0]).read_text(encoding="utf-8")
        self.assertGreater(
            len(GATE_REPETITION_BOUND.findall(protocol)),
            0,
            "`OP-01`'s own reader still counts zero repetition bounds in the protocol",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_bound_from_the_protocol_names_it(self) -> None:
        texts = self.shipped()
        texts[GATE_BOUND_FILES[0]] = GATE_REPETITION_BOUND.sub(
            "as needed", texts[GATE_BOUND_FILES[0]]
        )
        defects = gate_repetition_defects(texts)
        self.assertIn(f"{GATE_BOUND_FILES[0]} bounds gate repetition nowhere", defects)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_deleting_the_verdict_sentence_from_either_copy_reddens(self) -> None:
        for name in GATE_BOUND_FILES:
            with self.subTest(name=name):
                texts = self.shipped()
                texts[name] = GATE_VERDICT_OF_RECORD.sub("is fine", texts[name])
                self.assertIn(
                    f"{name} carries no verdict-of-record sentence",
                    gate_repetition_defects(texts),
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_narrowing_breadth_reddens_the_permission(self) -> None:
        for name in GATE_BOUND_FILES:
            with self.subTest(name=name):
                texts = self.shipped()
                texts[name] = GATE_BREADTH_PERMISSION.sub(
                    "run only the modules its named file set lists", texts[name]
                )
                self.assertIn(
                    f"{name} no longer permits a module outside the named file set in "
                    "one pass",
                    gate_repetition_defects(texts),
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_licensing_clause_is_what_admits_a_second_run(self) -> None:
        for name in GATE_BOUND_FILES:
            with self.subTest(name=name):
                texts = self.shipped()
                texts[name] = GATE_RERUN_LICENCE.sub(
                    "under no circumstances", texts[name]
                )
                self.assertIn(
                    f"{name} licenses no re-run after a change that could alter the "
                    "result",
                    gate_repetition_defects(texts),
                )


class WholeTreeOncePerRoundTests(unittest.TestCase):
    """OP-01 (round 10): the whole-tree run decides the round once, never every wave."""

    def shipped(self) -> dict[str, str]:
        return {
            name: (ROOT / name).read_text(encoding="utf-8") for name in GATE_BOUND_FILES
        }

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_copies_carry_the_once_per_round_rule(self) -> None:
        self.assertEqual(whole_tree_once_per_round_defects(self.shipped()), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reintroducing_the_retired_per_wave_sentence_reddens(self) -> None:
        for name in GATE_BOUND_FILES:
            with self.subTest(name=name):
                texts = self.shipped()
                texts[name] = (
                    texts[name]
                    + "\n\nThe whole-tree run is the gate that decides a wave.\n"
                )
                self.assertIn(
                    f"{name} still decides a wave instead of a round",
                    whole_tree_once_per_round_defects(texts),
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_once_per_round_sentence_names_it(self) -> None:
        for name in GATE_BOUND_FILES:
            with self.subTest(name=name):
                texts = self.shipped()
                texts[name] = WHOLE_TREE_ONCE_PER_ROUND.sub(
                    "runs whenever convenient", texts[name]
                )
                self.assertIn(
                    f"{name} never says the whole-tree run decides the round once, at "
                    "its final integration",
                    whole_tree_once_per_round_defects(texts),
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_wave_verdict_sentence_names_it(self) -> None:
        for name in GATE_BOUND_FILES:
            with self.subTest(name=name):
                texts = self.shipped()
                texts[name] = WAVE_VERDICT_IS_NAMED_MODULES.sub(
                    "is whatever the agent thinks", texts[name]
                )
                self.assertIn(
                    f"{name} never names a wave's own verdict as its cards' named "
                    "modules plus the wave gate",
                    whole_tree_once_per_round_defects(texts),
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_record_set_attribution_names_it(self) -> None:
        for name in GATE_BOUND_FILES:
            with self.subTest(name=name):
                texts = self.shipped()
                texts[name] = RECORD_SET_ATTRIBUTION.sub(
                    "nothing attributes it", texts[name]
                )
                self.assertIn(
                    f"{name} names no failing-record-set attribution for a late "
                    "regression",
                    whole_tree_once_per_round_defects(texts),
                )


# IV-01 (…-1733/round 10): the delivered declared-commit template line was pinned by no
# assertion anywhere in the suite. Probe `V-09` removed its backticks — reproducing
# exactly the `OP-01` defect this round's package was raised to fix — and the reddened
# set over the whole 224-test `tests.test_skill_behaviour` module was empty.
RESULT_COMMIT_TEMPLATE_LINE = (
    "- **Result commit:** `{SHA}`, or `uncommitted` with reason"
)


def result_commit_template_defects(text: str) -> list[str]:
    """The one exact template line `V-09` broke by removing its backticks."""

    if RESULT_COMMIT_TEMPLATE_LINE not in text:
        return ["start-impl/SKILL.md carries no verbatim Result commit template line"]
    return []


class ResultCommitTemplateLineTests(unittest.TestCase):
    """IV-01: `start-impl/SKILL.md` carries the template line byte-for-byte."""

    def shipped(self) -> str:
        return (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_template_line_is_present_verbatim_and_once(self) -> None:
        shipped = self.shipped()
        self.assertEqual(result_commit_template_defects(shipped), [])
        self.assertEqual(shipped.count(RESULT_COMMIT_TEMPLATE_LINE), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_backticks_reddens(self) -> None:
        mutated = self.shipped().replace(
            "Result commit:** `{SHA}`", "Result commit:** {SHA}", 1
        )
        self.assertEqual(
            result_commit_template_defects(mutated),
            ["start-impl/SKILL.md carries no verbatim Result commit template line"],
        )


# OP-03 (round-12 package): the brief's host-facts bullet named "mandated-gate wall
# clocks" by category; nothing put a number beside a module. Round 10's Agent 2 ran
# `tests.test_report_content_contract` (624 s on this host) in the foreground, hit the
# harness bound at 24 minutes and was restarted from the brief (`F-33`).
BRIEF_MODULE_WALL_CLOCK_CLAUSE = (
    "with the brief naming each module the card's DoD runs at its measured seconds "
    "from the last whole-tree runner output — the number, not the category — and the "
    "background-then-block-once rule for any module above the foreground bound"
)


def brief_module_wall_clock_defects(text: str) -> list[str]:
    """The one exact clause naming measured module seconds, not just a category."""

    if BRIEF_MODULE_WALL_CLOCK_CLAUSE not in text:
        return ["start-impl/SKILL.md carries no verbatim module-wall-clock clause"]
    return []


class BriefModuleWallClockTests(unittest.TestCase):
    """OP-03: the brief names measured module seconds, not just a wall-clock category.

    Soft wraps are collapsed first, exactly as `gate_repetition_defects` does: the
    clause sits inside an already-wrapped bullet, and a Markdown soft wrap is one
    line to a reader.
    """

    def shipped(self) -> str:
        return " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_clause_is_present_verbatim_and_once(self) -> None:
        shipped = self.shipped()
        self.assertEqual(brief_module_wall_clock_defects(shipped), [])
        self.assertEqual(shipped.count(BRIEF_MODULE_WALL_CLOCK_CLAUSE), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_clause_reddens(self) -> None:
        mutated = self.shipped().replace(BRIEF_MODULE_WALL_CLOCK_CLAUSE, "", 1)
        self.assertEqual(
            brief_module_wall_clock_defects(mutated),
            ["start-impl/SKILL.md carries no verbatim module-wall-clock clause"],
        )


# OP-04 (round-12 package): the harness restarted round 10's Agent 2 in the same
# worktree after the foreground bound killed its first attempt, and the second
# attempt began from the brief alone and re-did edits already on disk (`F-33`). The
# worker protocol said nothing about an attempt that is not the first.
RESTARTED_AGENT_SENTENCE = (
    "A restarted agent — one whose worktree already carries uncommitted edits or a "
    "partial worker report — reads its worktree first (`git status --short`, the "
    "report file), continues from that state, and records the restart in its own "
    "report's deviations."
)


def restarted_agent_defects(text: str) -> list[str]:
    """The one exact sentence a restarted agent must find in the protocol."""

    if RESTARTED_AGENT_SENTENCE not in text:
        return [
            "references/worker-execution-protocol.md carries no verbatim "
            "restarted-agent sentence"
        ]
    return []


class RestartedAgentReadsItsWorktreeTests(unittest.TestCase):
    """OP-04: a restarted agent reads its worktree before it works.

    Soft wraps are collapsed first: the sentence sits inside an already-wrapped
    paragraph, and a Markdown soft wrap is one line to a reader.
    """

    def shipped(self) -> str:
        return " ".join(
            (ROOT / "references" / "worker-execution-protocol.md")
            .read_text(encoding="utf-8")
            .split()
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_sentence_is_present_verbatim_and_once(self) -> None:
        shipped = self.shipped()
        self.assertEqual(restarted_agent_defects(shipped), [])
        self.assertEqual(shipped.count(RESTARTED_AGENT_SENTENCE), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_sentence_reddens(self) -> None:
        mutated = self.shipped().replace(RESTARTED_AGENT_SENTENCE, "", 1)
        self.assertEqual(
            restarted_agent_defects(mutated),
            [
                "references/worker-execution-protocol.md carries no verbatim "
                "restarted-agent sentence"
            ],
        )


# OP-15 (round-13 package): nothing said a specification and its source report are two
# different commits, and the natural reading of one promotion producing one commit is
# wrong. Measured twice in one cycle: staging `docs/specs/…` beside the report and
# running the staged-role dispatcher over both returns `{"disposition": "refused"}` with
# `parse_shape: non-lifecycle repository path` — correct behaviour, after both gates had
# already run. Ordering matters twice over, because `add-to-cycle` refuses a whole plan
# while any untracked path remains, so the specification must be committed *first*.
# No code changes: the dispatcher already behaves correctly, and this pins the two
# sentences that say so.
STAGED_ROLE_GATE_HEADING = "### Staged role gate"
TWO_COMMIT_PHRASES = ("separate commit", "two commits", "its own commit")


def specification_commit_route_defects(brief: str, lifecycle: str) -> list[str]:
    """The two halves of the two-commit promotion route, each named when absent."""

    defects: list[str] = []
    collapsed = " ".join(brief.split())
    if not any(
        re.search(r"docs/specs[^.]{0,300}" + phrase, collapsed, re.IGNORECASE)
        for phrase in TWO_COMMIT_PHRASES
    ):
        defects.append(
            "operator-brief/SKILL.md does not state that the specification and its "
            "source report are two commits"
        )
    if STAGED_ROLE_GATE_HEADING not in lifecycle:
        defects.append(
            "references/review-lifecycle.md carries no `### Staged role gate` section"
        )
        return defects
    start = lifecycle.index(STAGED_ROLE_GATE_HEADING)
    section = " ".join(lifecycle[start:].split("\n### ")[0].split())
    if "documentation path" not in section.lower():
        defects.append(
            "the staged role gate does not name the documentation-path disposition"
        )
    if not re.search(r"(?i)docs/specs", section):
        defects.append(
            "the staged role gate names no specification path among the shapes it lists"
        )
    return defects


class SpecificationTwoCommitRouteTests(unittest.TestCase):
    """OP-15: a promotion is two commits, and the specification is committed first."""

    def brief(self) -> str:
        return (ROOT / "operator-brief" / "SKILL.md").read_text(encoding="utf-8")

    def lifecycle(self) -> str:
        return (ROOT / "references" / "review-lifecycle.md").read_text(encoding="utf-8")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_halves_are_present(self) -> None:
        self.assertEqual(
            specification_commit_route_defects(self.brief(), self.lifecycle()), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_brief_states_the_ordering_and_not_only_the_count(self) -> None:
        collapsed = " ".join(self.brief().split())
        self.assertRegex(collapsed, r"(?i)docs/specs`? first")
        self.assertIn("add-to-cycle", collapsed)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_dropping_the_briefs_sentence_is_named(self) -> None:
        without = self.brief().replace("two commits", "one commit")
        self.assertIn(
            "operator-brief/SKILL.md does not state that the specification and its "
            "source report are two commits",
            specification_commit_route_defects(without, self.lifecycle()),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_dropping_the_gates_disposition_is_named(self) -> None:
        without = self.lifecycle().replace("documentation path", "unclassified path", 1)
        self.assertIn(
            "the staged role gate does not name the documentation-path disposition",
            specification_commit_route_defects(self.brief(), without),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_reference_without_the_section_is_refused_before_slicing(self) -> None:
        self.assertIn(
            "references/review-lifecycle.md carries no `### Staged role gate` section",
            specification_commit_route_defects(self.brief(), "# nothing here\n"),
        )


def literal_skill_growth_defects(source: str, own_skills: frozenset[str]) -> list[str]:
    """`tests/test_context_budget_rerecord.py`'s `self.grow` calls must derive their
    byte counts from the live tree, never hand-tune one against a named skill file — a
    tuned literal is exercised by accident of today's tree and stops being exercised
    the moment the tree's own maxima move past it (round 18 `OP-03`, `F-83`). Walks the
    same shape the finding's own `Read how` cell does: a `self.grow(...)` call whose
    first two positional arguments are both literal constants, the first a path whose
    leading segment names a real skill and the second a literal `int`.

    A magnitude of exactly 1 (or -1) is exempt: it is the round's own surviving
    residual (round 18 `OP-03` step 6, `test_existing_acknowledgement_is_not_...`'s
    "one extra byte that makes the recorded figure stale"), a structural one-byte nudge
    rather than a value tuned to land inside a specific margin window — it is not
    "hand-tuned" in the sense the finding names, because it works identically at any
    starting size instead of only within a window today's tree happens to sit in. Any
    other literal magnitude is exactly the class the finding describes and is flagged.
    """
    tree = ast.parse(source)
    offenders: list[str] = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.FunctionDef) and node.name.startswith("test_")):
            continue
        for call in ast.walk(node):
            if not (
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Attribute)
                and call.func.attr == "grow"
                and len(call.args) > 1
            ):
                continue
            path_arg, count_arg = call.args[0], call.args[1]
            if not (
                isinstance(path_arg, ast.Constant)
                and isinstance(path_arg.value, str)
                and isinstance(count_arg, ast.Constant)
                and isinstance(count_arg.value, int)
                and abs(count_arg.value) > 1
            ):
                continue
            if path_arg.value.split("/")[0] in own_skills:
                offenders.append(node.name)
    return sorted(set(offenders))


def _calls_headroom_shortfall(call: ast.Call) -> bool:
    """True for `headroom_shortfall(...)` and `<module>.headroom_shortfall(...)`.

    The live shape in `tests/test_skill_payload_budget.py` calls through the
    `budget.` module alias, not the bare imported name, so both call shapes
    must be recognised for the reader below to see the real code.
    """
    func = call.func
    if isinstance(func, ast.Name):
        return func.id == "headroom_shortfall"
    return isinstance(func, ast.Attribute) and func.attr == "headroom_shortfall"


def _shortfall_guard_name(test: ast.expr, shortfall_names: set[str]) -> str | None:
    """The shortfall condition name if `test` is either a bare `Name` in
    `shortfall_names`, or a `BoolOp` (e.g. `is not None and`) one of whose
    operands is such a `Name` — the narrowing conjunction `mypy` requires
    (`if binding is not None and shortfall:`). Returns `None` for a bare
    `Name` that is not a shortfall name and for a `BoolOp` none of whose
    operands is one, so an unrelated conditional is never a match; widening
    to any `BoolOp` regardless of its operands would match those too, which
    is a defect, not a fix.
    """
    if isinstance(test, ast.Name) and test.id in shortfall_names:
        return test.id
    if isinstance(test, ast.BoolOp):
        for operand in test.values:
            if isinstance(operand, ast.Name) and operand.id in shortfall_names:
                return operand.id
    return None


def unexercised_warning_branch_defects(source: str) -> list[str]:
    """F-91's own shape, stated so it is refusable before it ships rather than
    caught once: a `test_` function assigns a shortfall from a
    `headroom_shortfall(...)` call, guards an `assertIn` behind `if <that
    name>:` or a `BoolOp` conjunction naming it (the `is not None and`
    narrowing `mypy` requires), and then asserts that same condition variable
    inside the `assertIn`'s own f-string. That was round 19's repair of
    `TargetExemptionTests.test_main_reports_no_exemption_when_the_list_is_empty`:
    the guard was reachable, but the string it asserted (`f"{shortfall:,} B"`)
    is never what `main` prints, so the branch was wrong on top of being
    unreachable. A correct shape — asserting a figure the producer actually
    emits, not the guard's own condition name — is never flagged.
    """
    tree = ast.parse(source)
    offenders: list[str] = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.FunctionDef) and node.name.startswith("test_")):
            continue
        shortfall_names: set[str] = set()
        for assign in ast.walk(node):
            if not (
                isinstance(assign, ast.Assign)
                and len(assign.targets) == 1
                and isinstance(assign.targets[0], ast.Name)
                and isinstance(assign.value, ast.Call)
                and _calls_headroom_shortfall(assign.value)
            ):
                continue
            shortfall_names.add(assign.targets[0].id)
        if not shortfall_names:
            continue
        for branch in ast.walk(node):
            if not isinstance(branch, ast.If):
                continue
            condition_name = _shortfall_guard_name(branch.test, shortfall_names)
            if condition_name is None:
                continue
            for call in ast.walk(branch):
                if not (
                    isinstance(call, ast.Call)
                    and isinstance(call.func, ast.Attribute)
                    and call.func.attr == "assertIn"
                    and call.args
                    and isinstance(call.args[0], ast.JoinedStr)
                ):
                    continue
                interpolates_condition = any(
                    isinstance(value, ast.FormattedValue)
                    and isinstance(value.value, ast.Name)
                    and value.value.id == condition_name
                    for value in call.args[0].values
                )
                if interpolates_condition:
                    offenders.append(node.name)
    return sorted(set(offenders))


class ContextBudgetGrowLiteralAuditTests(unittest.TestCase):
    """The reader that makes round 18 `OP-03`'s repair durable: a hand-tuned
    `self.grow` literal against a named skill file is refused by class, not caught
    once and left to recur the next time the tree's maxima move."""

    def own_skills(self) -> frozenset[str]:
        families = load_fixture("families.json")["families"]
        return frozenset(
            skill for spec in families.values() for skill in spec["skills"]
        )

    def module_source(self) -> str:
        return (ROOT / "tests" / "test_context_budget_rerecord.py").read_text(
            encoding="utf-8"
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_live_module_carries_no_hand_tuned_skill_growth(self) -> None:
        self.assertEqual(
            literal_skill_growth_defects(self.module_source(), self.own_skills()), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_reintroduced_literal_is_named(self) -> None:
        skill = sorted(self.own_skills())[0]
        source = (
            "class T:\n"
            "    def test_reintroduced(self):\n"
            f"        self.grow('{skill}/SKILL.md', 29_890, align=False)\n"
        )
        self.assertEqual(
            literal_skill_growth_defects(source, self.own_skills()),
            ["test_reintroduced"],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_one_byte_exemption_is_tight(self) -> None:
        skill = sorted(self.own_skills())[0]

        def source_for(count: int) -> str:
            return (
                "class T:\n"
                "    def test_pinned(self):\n"
                f"        self.grow('{skill}/SKILL.md', {count}, align=False)\n"
            )

        own = self.own_skills()
        self.assertEqual(literal_skill_growth_defects(source_for(1), own), [])
        self.assertEqual(literal_skill_growth_defects(source_for(-1), own), [])
        self.assertEqual(
            literal_skill_growth_defects(source_for(2), own), ["test_pinned"]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_derived_growth_call_is_not_flagged(self) -> None:
        skill = sorted(self.own_skills())[0]
        source = (
            "class T:\n"
            "    def test_derived(self):\n"
            "        self.grow(\n"
            f"            '{skill}/SKILL.md',\n"
            "            target - self.live.maxima['x'][0],\n"
            "            align=False,\n"
            "        )\n"
        )
        self.assertEqual(literal_skill_growth_defects(source, self.own_skills()), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_literal_count_against_a_non_skill_path_is_not_flagged(self) -> None:
        source = (
            "class T:\n"
            "    def test_mandatory_path(self):\n"
            "        self.grow('references/review-lifecycle.md', 19)\n"
        )
        self.assertEqual(literal_skill_growth_defects(source, self.own_skills()), [])


class UnexercisedWarningBranchAuditTests(unittest.TestCase):
    """F-91's own class, so the next warning-side branch that guards an
    `assertIn` behind a bare `if <shortfall name>:` and then asserts that same
    name inside the f-string cannot ship unexecuted and wrong the way round
    19's `TargetExemptionTests.test_main_reports_no_exemption_when_the_list_is_empty`
    repair did."""

    def module_source(self) -> str:
        return (ROOT / "tests" / "test_skill_payload_budget.py").read_text(
            encoding="utf-8"
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_live_module_carries_no_unexercised_warning_branch(self) -> None:
        self.assertEqual(unexercised_warning_branch_defects(self.module_source()), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_reintroduced_offender_is_named(self) -> None:
        source = (
            "class T:\n"
            "    def test_reintroduced(self):\n"
            "        shortfall = budget.headroom_shortfall(measurements)\n"
            "        if shortfall:\n"
            "            self.assertIn(f'{shortfall:,} B', headroom[0])\n"
        )
        self.assertEqual(
            unexercised_warning_branch_defects(source), ["test_reintroduced"]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_correct_shape_is_not_flagged(self) -> None:
        source = (
            "class T:\n"
            "    def test_correct(self):\n"
            "        shortfall = budget.headroom_shortfall(measurements)\n"
            "        if shortfall:\n"
            "            binding = budget.binding_measurement(measurements)\n"
            "            self.assertIn(\n"
            "                f'{budget.TARGET_BYTES - binding.bytes} B under "
            "the target',\n"
            "                headroom[0],\n"
            "            )\n"
        )
        self.assertEqual(unexercised_warning_branch_defects(source), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_reintroduced_conjunction_offender_is_named(self) -> None:
        # IV-03: the narrowing conjunction `mypy` forces (`binding is not
        # None and shortfall`) is a `BoolOp`, not a bare `Name` — the shape
        # the live guard in `test_skill_payload_budget.py` actually uses.
        source = (
            "class T:\n"
            "    def test_reintroduced(self):\n"
            "        binding = budget.binding_measurement(measurements)\n"
            "        shortfall = budget.headroom_shortfall(measurements)\n"
            "        if binding is not None and shortfall:\n"
            "            self.assertIn(f'{shortfall:,} B', headroom[0])\n"
        )
        self.assertEqual(
            unexercised_warning_branch_defects(source), ["test_reintroduced"]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_conjunction_without_the_guard_name_is_not_flagged(self) -> None:
        # Edge case: widening to any `BoolOp` would match unrelated
        # conditionals; only a conjunction naming the shortfall variable
        # itself is a guard.
        source = (
            "class T:\n"
            "    def test_unrelated(self):\n"
            "        shortfall = budget.headroom_shortfall(measurements)\n"
            "        if other and unrelated:\n"
            "            self.assertIn(f'{shortfall:,} B', headroom[0])\n"
        )
        self.assertEqual(unexercised_warning_branch_defects(source), [])


# OP-01 (round-23 package): a prose-presence assertion can pin a vocabulary or
# exact wording, but it cannot enforce an action the toolkit performs.  The rule is
# prospective: this base is the exact HEAD the card started from, so assertions
# already present there are data the reader subtracts, never a legacy corpus it
# condemns.  A changed or additional assertion has no such exemption.
PROSE_ASSERTION_RULE_BASE = "c13f6706d479022c482ee8327bc3607196bdaced"
_PROSE_PRESENCE_METHODS = frozenset(
    {"assertIn", "assertNotIn", "assertRegex", "assertNotRegex"}
)
_PROSE_TEXT_LOADERS = frozenset(
    {
        "active_instruction_markdown",
        "invocation_text",
        "markdown_blocks",
        "read_text",
        "skill_texts",
    }
)


def _call_leaf_name(call: ast.Call) -> str | None:
    """The source-level leaf name of one call, without executing it."""

    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def _prose_helper_names(owner: ast.Module | ast.ClassDef) -> set[str]:
    """Direct local helpers that read instruction text."""

    return {
        function.name
        for function in owner.body
        if isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef))
        if any(
            isinstance(node, ast.Call) and _call_leaf_name(node) in _PROSE_TEXT_LOADERS
            for node in ast.walk(function)
        )
    }


def _function_reads_prose(
    function: ast.FunctionDef | ast.AsyncFunctionDef,
    top_helpers: set[str],
    method_helpers: set[str],
) -> bool:
    """Whether a test reads instruction text directly or through a local helper."""

    for node in ast.walk(function):
        if not isinstance(node, ast.Call):
            continue
        if _call_leaf_name(node) in _PROSE_TEXT_LOADERS:
            return True
        if isinstance(node.func, ast.Name) and node.func.id in top_helpers:
            return True
        if (
            isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id in {"self", "cls"}
            and node.func.attr in method_helpers
        ):
            return True
    return False


def _literal_string_sequence(node: ast.AST) -> tuple[str, ...] | None:
    """Resolve a tuple/list made only of string constants."""

    if not isinstance(node, (ast.Tuple, ast.List)):
        return None
    values: list[str] = []
    for element in node.elts:
        if not isinstance(element, ast.Constant) or not isinstance(element.value, str):
            return None
        values.append(element.value)
    return tuple(values)


def _syntax_parents(root: ast.AST) -> dict[int, ast.AST]:
    """Map each node to its syntactic parent for bounded scope lookup."""

    return {
        id(child): parent
        for parent in ast.walk(root)
        for child in ast.iter_child_nodes(parent)
    }


def _literal_sequence_bindings(
    function: ast.FunctionDef | ast.AsyncFunctionDef,
) -> dict[str, tuple[str, ...]]:
    """Read unambiguous literal-sequence names assigned in this function."""

    bindings: dict[str, tuple[str, ...]] = {}
    rejected: set[str] = set()
    parents = _syntax_parents(function)

    def in_nested_scope(node: ast.AST) -> bool:
        current = parents.get(id(node))
        while current is not None and current is not function:
            if isinstance(
                current,
                (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef),
            ):
                return True
            current = parents.get(id(current))
        return False

    for node in ast.walk(function):
        if in_nested_scope(node):
            continue
        assignments: list[ast.Name] = []
        value: ast.AST | None = None
        if isinstance(node, ast.Assign):
            assignments = [
                target for target in node.targets if isinstance(target, ast.Name)
            ]
            value = node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            assignments = [node.target]
            value = node.value
        if value is None:
            continue
        sequence = _literal_string_sequence(value)
        for target in assignments:
            if target.id in rejected:
                continue
            if sequence is None or (
                target.id in bindings and bindings[target.id] != sequence
            ):
                rejected.add(target.id)
                bindings.pop(target.id, None)
            else:
                bindings[target.id] = sequence
    return bindings


def _resolved_loop_bindings(
    call: ast.Call,
    parents: dict[int, ast.AST],
    local_sequences: dict[str, tuple[str, ...]],
) -> dict[str, tuple[str, ...]]:
    """Resolve only literal loop/comprehension targets enclosing ``call``."""

    bindings: dict[str, tuple[str, ...]] = {}
    seen: set[str] = set()

    def target_name(target: ast.AST) -> str | None:
        return target.id if isinstance(target, ast.Name) else None

    def sequence_for(iterable: ast.AST) -> tuple[str, ...] | None:
        literal = _literal_string_sequence(iterable)
        if literal is not None:
            return literal
        if isinstance(iterable, ast.Name):
            return local_sequences.get(iterable.id)
        return None

    current = parents.get(id(call))
    while current is not None:
        generators: list[ast.comprehension] = []
        if isinstance(current, (ast.For, ast.AsyncFor)):
            name = target_name(current.target)
            if name is not None and name not in seen:
                seen.add(name)
                resolved = sequence_for(current.iter)
                if resolved is not None:
                    bindings[name] = resolved
        elif isinstance(
            current, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)
        ):
            generators = list(reversed(current.generators))
        for generator in generators:
            name = target_name(generator.target)
            if name is not None and name not in seen:
                seen.add(name)
                resolved = sequence_for(generator.iter)
                if resolved is not None:
                    bindings[name] = resolved
        current = parents.get(id(current))
    return bindings


def _is_prose_presence_call(
    call: ast.Call, resolved_bindings: dict[str, tuple[str, ...]] | None = None
) -> bool:
    """The bounded syntax this reader governs: literal membership/regex over prose."""

    if not (
        isinstance(call.func, ast.Attribute)
        and call.func.attr in _PROSE_PRESENCE_METHODS
        and len(call.args) >= 2
    ):
        return False
    if call.func.attr in {"assertIn", "assertNotIn"}:
        needle = call.args[0]
    else:
        needle = call.args[1]
    if _string_literal_fragments(needle):
        return True
    return (
        isinstance(needle, ast.Name)
        and resolved_bindings is not None
        and bool(resolved_bindings.get(needle.id))
    )


def _decorated_assertion_subject(decorators: list[ast.expr]) -> str | None:
    """Read a literal/constant `assertion_subject(...)` decorator from source."""

    for decorator in decorators:
        if not (
            isinstance(decorator, ast.Call)
            and _call_leaf_name(decorator) == "assertion_subject"
            and len(decorator.args) == 1
        ):
            continue
        value = decorator.args[0]
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            return value.value
        if isinstance(value, ast.Name):
            if value.id == "PROSE_CONTRACT_SUBJECT":
                return PROSE_CONTRACT_SUBJECT
            if value.id == "BEHAVIOURAL_SUBJECT":
                return BEHAVIOURAL_SUBJECT
    return None


def _prose_presence_assertions(source: str) -> list[tuple[str, str, str, int]]:
    """`(test name, call fingerprint, effective subject, line)` records in source."""

    tree = ast.parse(source)
    top_helpers = _prose_helper_names(tree)
    records: list[tuple[str, str, str, int]] = []
    for class_node in (node for node in tree.body if isinstance(node, ast.ClassDef)):
        class_subject = _decorated_assertion_subject(class_node.decorator_list)
        method_helpers = _prose_helper_names(class_node)
        for function in (
            node
            for node in class_node.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name.startswith("test_")
        ):
            subject = (
                _decorated_assertion_subject(function.decorator_list)
                or class_subject
                or BEHAVIOURAL_SUBJECT
            )
            if not _function_reads_prose(function, top_helpers, method_helpers):
                continue
            parents = _syntax_parents(function)
            local_sequences = _literal_sequence_bindings(function)
            records.extend(
                (
                    f"{class_node.name}.{function.name}",
                    ast.dump(call, include_attributes=False),
                    subject,
                    call.lineno,
                )
                for call in ast.walk(function)
                if isinstance(call, ast.Call)
                and _is_prose_presence_call(
                    call, _resolved_loop_bindings(call, parents, local_sequences)
                )
            )
    return records


def prose_presence_assertion_defects(
    path: str, current_source: str, baseline_source: str
) -> list[str]:
    """Name new prose-presence assertions that still default to behavioural."""

    baseline = Counter(
        (test_name, fingerprint)
        for test_name, fingerprint, _subject, _line in _prose_presence_assertions(
            baseline_source
        )
    )
    defects: list[str] = []
    for test_name, fingerprint, subject, line in _prose_presence_assertions(
        current_source
    ):
        key = (test_name, fingerprint)
        if baseline[key]:
            baseline[key] -= 1
            continue
        if subject != PROSE_CONTRACT_SUBJECT:
            defects.append(
                f"{path}:{line}: {test_name} adds a prose-presence assertion but "
                "declares no `prose-contract`; undeclared assertions are behavioural "
                "and must exercise the toolkit action"
            )
    return defects


def _baseline_test_source(path: str) -> str | None:
    """The exact pre-rule blob, empty for a test path added after the base."""

    shown = subprocess.run(
        ["git", "-C", str(ROOT), "show", f"{PROSE_ASSERTION_RULE_BASE}:{path}"],
        check=False,
        capture_output=True,
        text=True,
    )
    if shown.returncode == 0:
        return shown.stdout
    missing = subprocess.run(
        [
            "git",
            "-C",
            str(ROOT),
            "cat-file",
            "-e",
            f"{PROSE_ASSERTION_RULE_BASE}^{{commit}}",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    return "" if missing.returncode == 0 else None


def _code_spans_and_headings(text: str) -> tuple[set[str], set[str]]:
    """The exact code spans and heading texts of `text`, read as CommonMark."""
    tokens = MarkdownIt().parse(text)
    spans = {
        child.content
        for token in tokens
        if token.type == "inline" and token.children
        for child in token.children
        if child.type == "code_inline"
    }
    headings = {
        tokens[index + 1].content.strip()
        for index, token in enumerate(tokens)
        if token.type == "heading_open" and index + 1 < len(tokens)
    }
    return spans, headings


@gate_scope(WHOLE_TREE_SCOPE)
class CodeReviewRootCauseContractTests(unittest.TestCase):
    """OP-03: both review skills bind the class reference and consolidate by root cause."""

    CLASS_REFERENCE = "references/finding-class.md"
    HEADING = "Root-cause consolidation"
    REDO_CITED = (
        "finding-class.md",
        "ponytail-audit.md",
        "ponytail-integration.md",
        "convention-fit.md",
        "canonical-layout.md",
        "redo-code-review-templates.md",
    )
    ESCALATION = (
        "**Recurring family:** when a prior audit already reported or closed a sibling of"
        " the same defect family, whether still open or verified, emit no further"
        " point-patch or `Class: singular` finding; escalate to one root-cause or"
        " preventive-mechanism finding whose `Class:` sweep lists every instance."
    )
    ADMISSION = (
        "Admit `New (in old code)` at `medium` or above only when it names a concrete"
        " correctness, security, data-integrity or architectural invariant failure,"
        " never a stylistic preference; a `low` one owes none."
    )

    def shipped(self) -> tuple[str, str]:
        extended, redo = (
            (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
            for skill in ("extended-code-review", "redo-code-review")
        )
        return extended, redo

    def reading(self, extended: str, redo: str) -> tuple[bool, ...]:
        extended_spans, extended_headings = _code_spans_and_headings(extended)
        redo_spans, redo_headings = _code_spans_and_headings(redo)
        return (
            self.CLASS_REFERENCE in extended_spans,
            self.CLASS_REFERENCE in redo_spans,
            "references/ponytail-audit.md" in redo_spans,
            self.HEADING in extended_headings,
            self.HEADING in redo_headings,
        )

    def prose_defects(self, redo: str) -> list[str]:
        flat = " ".join(redo.split())
        return [
            sentence
            for sentence in (self.ESCALATION, self.ADMISSION)
            if sentence not in flat
        ]

    def test_both_skills_bind_the_class_reference_and_consolidate(self) -> None:
        extended, redo = self.shipped()
        self.assertEqual(self.reading(extended, redo), (True, True, True, True, True))

    def test_each_requirement_reddens_its_own_reading_when_removed(self) -> None:
        extended, redo = self.shipped()
        heading = f"### {self.HEADING}"
        ponytail = "`references/ponytail-audit.md`"
        span = f"`{self.CLASS_REFERENCE}`"
        controls = {
            0: (extended.replace(span, self.CLASS_REFERENCE), redo),
            1: (extended, redo.replace(span, self.CLASS_REFERENCE)),
            2: (extended, redo.replace(ponytail, "references/ponytail-audit.md")),
            3: (extended.replace(heading, "### Merged findings"), redo),
            4: (extended, redo.replace(heading, "### Merged findings")),
        }
        for index, (extended_copy, redo_copy) in controls.items():
            with self.subTest(requirement=index):
                expected = tuple(position != index for position in range(5))
                self.assertEqual(self.reading(extended_copy, redo_copy), expected)

    def test_redo_citations_stay_off_the_mandatory_path(self) -> None:
        _, redo = self.shipped()
        mandatory = sorted(set(self.REDO_CITED) & mandatory_references(redo))
        self.assertEqual(mandatory, [])
        unconditioned = redo.replace(
            "When writing each `CR-nn` row, follow", "Writing each `CR-nn` row, follow"
        )
        self.assertEqual(
            sorted(set(self.REDO_CITED) & mandatory_references(unconditioned)),
            ["finding-class.md"],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_redo_escalates_a_recurring_family_and_bars_stylistic_new_findings(
        self,
    ) -> None:
        _, redo = self.shipped()
        self.assertEqual(self.prose_defects(redo), [])
        self.assertEqual(
            self.prose_defects(redo.replace("whether still open or verified, ", "")),
            [self.ESCALATION],
        )
        self.assertEqual(
            self.prose_defects(redo.replace("never a stylistic preference", "")),
            [self.ADMISSION],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_redo_restores_the_ponytail_pass_beside_the_default_label(self) -> None:
        _, redo = self.shipped()
        paragraph = next(
            block for block in redo.split("\n\n") if block.startswith("**Ponytail")
        )
        self.assertTrue(paragraph.startswith("**Ponytail complexity pass (default):**"))
        self.assertEqual(
            sorted(
                {"references/ponytail-integration.md", "references/ponytail-audit.md"}
                & _code_spans_and_headings(paragraph)[0]
            ),
            ["references/ponytail-audit.md", "references/ponytail-integration.md"],
        )


@gate_scope(WHOLE_TREE_SCOPE)
class ReviewFactsWiringContractTests(unittest.TestCase):
    """OP-05: both full reviews run the facts packet and the checklist carries OP-04's rules."""

    COMMAND = "`python3 <resolved-toolkit>/tools/review_facts.py --root .`"
    CHECKLIST_SPANS = ("max_nesting", "zero_test_mentions", "whole-repo coverage")
    sections: set[str]

    @classmethod
    def setUpClass(cls) -> None:
        with TemporaryDirectory() as name:
            subprocess.run(["git", "init", "-q"], cwd=name, check=True)
            printed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools" / "review_facts.py"),
                    "--root",
                    name,
                ],
                capture_output=True,
                text=True,
                check=True,
            )
        cls.sections = set(json.loads(printed.stdout)) - {"readability_outliers_total"}

    def shipped(self) -> tuple[str, ...]:
        return tuple(
            (ROOT / path).read_text(encoding="utf-8")
            for path in (
                "extended-code-review/SKILL.md",
                "redo-code-review/SKILL.md",
                "references/review-areas.md",
                "references/canonical-layout.md",
                "references/finding-class.md",
            )
        )

    def named_sections(self, skill: str) -> set[str]:
        """Section names beside the facts command in the one block that runs it."""
        for token in MarkdownIt().parse(skill):
            spans = [
                child.content
                for child in token.children or []
                if child.type == "code_inline"
            ]
            if "review_facts.py" in token.content:
                return {
                    word
                    for span in spans
                    if "/" not in span
                    for word in re.split(r"[,\s]+", span)
                    if word
                }
        return set()

    def reading(self, texts: tuple[str, ...]) -> tuple[bool, ...]:
        extended, redo, areas, layout, finding_class = texts
        area_spans = _code_spans_and_headings(areas)[0]
        return (
            self.COMMAND.strip("`") in _code_spans_and_headings(extended)[0],
            self.COMMAND.strip("`") in _code_spans_and_headings(redo)[0],
            self.named_sections(extended) == self.sections,
            self.named_sections(redo) == self.sections,
            *(span in area_spans for span in self.CHECKLIST_SPANS),
            "catch-all" in _code_spans_and_headings(layout)[0],
            "Open-class sweeps" in _code_spans_and_headings(finding_class)[1],
        )

    def test_both_skills_run_the_packet_and_the_checklist_carries_its_rules(
        self,
    ) -> None:
        self.assertEqual(self.reading(self.shipped()), (True,) * 9)

    def test_each_requirement_reddens_its_own_reading_when_removed(self) -> None:
        texts = self.shipped()
        bare = self.COMMAND.strip("`")
        edits = (
            (0, self.COMMAND, bare),
            (1, self.COMMAND, bare),
            (2, "module_test_map", "module_test_maps"),
            (3, "module_test_map", "module_test_maps"),
            (4, "`max_nesting`", "max_nesting"),
            (5, "`zero_test_mentions`", "zero_test_mentions"),
            (6, "`whole-repo coverage`", "whole-repo coverage"),
            (7, "`catch-all`", "catch-all"),
            (8, "## Open-class sweeps", "## Closed-class sweeps"),
        )
        owner = (0, 1, 0, 1, 2, 2, 2, 3, 4)
        for (index, old, new), which in zip(edits, owner, strict=True):
            with self.subTest(requirement=index):
                mutated = list(texts)
                mutated[which] = texts[which].replace(old, new)
                self.assertNotEqual(mutated[which], texts[which])
                self.assertEqual(
                    self.reading(tuple(mutated)),
                    tuple(position != index for position in range(9)),
                )


@gate_scope(WHOLE_TREE_SCOPE)
@assertion_subject(PROSE_CONTRACT_SUBJECT)
class PerClusterFactsRoutingContractTests(unittest.TestCase):
    """The review facts block assigns only its cluster's mechanical sections."""

    SKILLS = (
        "extended-code-review/SKILL.md",
        "redo-code-review/SKILL.md",
        "latest-changes-review/SKILL.md",
    )
    COMMAND = "python3 <resolved-toolkit>/tools/review_facts.py --root ."
    EXPECTED = {
        "C1": {
            "layout",
            "file_sizes",
            "naming_smells",
            "readability_outliers",
            "layer_imports",
            "import_cycles",
        },
        "C3": {"module_test_map", "perf_hotspots"},
        "C4": {"conditional_and_scripts"},
    }
    MUTATION_KEYS = {
        "C1": "naming_smells",
        "C3": "module_test_map",
        "C4": "conditional_and_scripts",
    }
    CLAUSE = re.compile(r"C([134])'s brief (?:also )?(?:carries|gets)\b")

    def shipped(self) -> dict[str, str]:
        return {path: (ROOT / path).read_text(encoding="utf-8") for path in self.SKILLS}

    def routing(self, text: str) -> tuple[bool, dict[str, set[str]], dict[str, int]]:
        blocks = [
            token
            for token in MarkdownIt().parse(text)
            if token.type == "inline" and "review_facts.py" in token.content
        ]
        if len(blocks) != 1:
            return False, {}, {}
        block = blocks[0]
        children = block.children or []
        start = next(
            (
                index
                for index, child in enumerate(children)
                if child.type == "code_inline" and "review_facts.py" in child.content
            ),
            len(children),
        )
        children = children[start:]
        spans = {child.content for child in children if child.type == "code_inline"}
        assignments: dict[str, set[str]] = {}
        counts: dict[str, int] = {}
        active_cluster = ""
        for child in children:
            if child.type == "text":
                clauses = list(self.CLAUSE.finditer(child.content))
                if clauses:
                    active_cluster = f"C{clauses[-1][1]}"
                    counts[active_cluster] = counts.get(active_cluster, 0) + len(
                        clauses
                    )
                    assignments.setdefault(active_cluster, set())
            elif child.type == "code_inline" and active_cluster:
                assignments[active_cluster].add(child.content)
        return self.COMMAND in spans, assignments, counts

    def mutate_clause(self, text: str, cluster: str) -> str:
        key = self.MUTATION_KEYS[cluster]
        before, command, tail = text.partition("review_facts.py")
        clause_start = tail.find(f"{cluster}'s brief")
        self.assertGreaterEqual(clause_start, 0)
        end = tail.find(";", clause_start)
        if end < 0:
            end = len(tail)
        clause = tail[clause_start:end]
        changed = clause.replace(f"`{key}`", f"`missing_{key}`", 1)
        self.assertNotEqual(changed, clause)
        return before + command + tail[:clause_start] + changed + tail[end:]

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_all_three_skill_blocks_route_exact_sections_per_cluster(self) -> None:
        for path, text in self.shipped().items():
            command, assignments, counts = self.routing(text)
            with self.subTest(skill=path):
                self.assertTrue(command)
                self.assertEqual(assignments, self.EXPECTED)
                self.assertEqual(counts, {"C1": 1, "C3": 1, "C4": 1})
                if path.startswith("latest-changes-review/"):
                    collapsed = " ".join(text.split())
                    self.assertIn("at least two changed sources", collapsed)
                    self.assertIn(
                        "rows whose `path` is a changed source or whose `import_cycles` component contains one",
                        collapsed,
                    )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_mutating_each_cluster_clause_reddens_its_own_reading(self) -> None:
        for path, text in self.shipped().items():
            for cluster in self.EXPECTED:
                mutated = self.mutate_clause(text, cluster)
                command, assignments, counts = self.routing(mutated)
                with self.subTest(skill=path, cluster=cluster):
                    self.assertTrue(command)
                    self.assertEqual(counts, {"C1": 1, "C3": 1, "C4": 1})
                    self.assertNotEqual(assignments[cluster], self.EXPECTED[cluster])
                    self.assertEqual(
                        {
                            name: sections
                            for name, sections in assignments.items()
                            if name != cluster
                        },
                        {
                            name: sections
                            for name, sections in self.EXPECTED.items()
                            if name != cluster
                        },
                    )


@gate_scope(WHOLE_TREE_SCOPE)
@assertion_subject(PROSE_CONTRACT_SUBJECT)
class PerformanceAreaContractTests(unittest.TestCase):
    """Area 6 and root-cause guidance consume confirmed structural evidence."""

    REVIEWS = {
        "extended-code-review/SKILL.md": "## Quick Wins",
        "redo-code-review/SKILL.md": "## Quick wins",
    }
    PERF_SPANS = {
        "perf_hotspots",
        "loop_io",
        "nested_loops",
        "serial_external_loops",
        "wrappers",
    }
    CHECKS = (
        ("sequential external-call loops", "could be batched", "run concurrently"),
        (
            "repeated file reads, parsing, regex compilation or Git/DB calls inside loops",
            "memoisation or caching",
        ),
        ("O(n²) scans and unindexed lookups",),
        ("hot-path and test-suite 80/20 bottlenecks",),
        ("unnecessary indirection that costs runtime and comprehension",),
    )
    LEGACY_BULLETS = (
        "Computational complexity (O(n^2) where O(n) suffices)",
        "N+1 queries, missing caching, unnecessary re-rendering",
        "Bundle/payload size, lazy loading, pagination",
        "Memory leaks, unclosed connections, hot path optimization",
    )

    def areas_text(self) -> str:
        return (ROOT / "references/review-areas.md").read_text(encoding="utf-8")

    def area_section(self, text: str) -> str:
        return text.partition("### 6. Performance")[2].split("\n### ", 1)[0]

    def area_reading(self, text: str) -> tuple[bool, ...]:
        section = self.area_section(text)
        detector_section = section.split(";", 1)[0]
        spans, _ = _code_spans_and_headings(detector_section)
        flattened = " ".join(section.replace("`", "").split())
        check_results = tuple(
            all(phrase.replace("`", "") in flattened for phrase in check)
            for check in self.CHECKS
        )
        bullet_lines = {
            line[2:] for line in section.splitlines() if line.startswith("- ")
        }
        return (
            *(span in spans for span in sorted(self.PERF_SPANS)),
            *check_results,
            "Never rate this area ✅ without reading perf_hotspots and the test suite's own timings."
            in flattened,
            *(bullet in bullet_lines for bullet in self.LEGACY_BULLETS),
        )

    def root_section(self, text: str) -> tuple[str, set[str]]:
        tokens = MarkdownIt().parse(text)
        content = []
        active = False
        spans = set()
        for index, token in enumerate(tokens):
            if token.type == "heading_open":
                heading = tokens[index + 1].content.strip()
                if active:
                    break
                active = heading == "Root-cause consolidation"
            elif active and token.type == "inline":
                content.append(token.content)
                spans.update(
                    child.content
                    for child in token.children or []
                    if child.type == "code_inline"
                )
        return " ".join(content), spans

    def root_reading(self, text: str, quick_wins_heading: str) -> tuple[bool, ...]:
        prose, spans = self.root_section(text)
        return (
            "perf_hotspots" in spans,
            "unnecessary-complexity simplification" in prose,
            "RCn" in spans,
            "## Root-cause clusters" in spans,
            quick_wins_heading in spans,
            "structural count" in prose,
            "never wall-clock seconds" in prose,
        )

    def mutate_root(self, text: str, old: str, new: str) -> str:
        heading = "### Root-cause consolidation\n\n"
        before, marker, after = text.partition(heading)
        if not marker:
            return text
        paragraph, separator, rest = after.partition("\n\n")
        changed = paragraph.replace(old, new)
        return before + marker + changed + separator + rest

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_area_six_carries_five_spans_five_checks_and_its_rating_rule(self) -> None:
        areas = self.areas_text()
        self.assertEqual(self.area_reading(areas), (True,) * 15)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_each_area_six_requirement_reddens_when_mutated(self) -> None:
        original = self.areas_text()
        section = self.area_section(original)
        mutations = [
            (f"`{span}`", f"`missing_{span}`") for span in sorted(self.PERF_SPANS)
        ]
        mutations.extend(
            (phrase, "missing performance check")
            for phrase in (
                "sequential external-call loops",
                "repeated file reads",
                "`O(n²)`",
                "hot-path and test-suite 80/20 bottlenecks",
                "unnecessary indirection that costs runtime",
            )
        )
        mutations.append(("Never rate", "Rate"))
        mutations.extend(
            (bullet, "missing legacy bullet") for bullet in self.LEGACY_BULLETS
        )
        for index, (old, new) in enumerate(mutations):
            changed_section = section.replace(old, new, 1)
            self.assertNotEqual(changed_section, section)
            mutated = original.replace(section, changed_section, 1)
            with self.subTest(requirement=index):
                reading = self.area_reading(mutated)
                self.assertFalse(reading[index])
                self.assertEqual(
                    [position for position, passed in enumerate(reading) if not passed],
                    [index],
                )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_both_full_reviews_tie_roots_to_quick_wins_and_structural_effects(
        self,
    ) -> None:
        for path, heading in self.REVIEWS.items():
            text = (ROOT / path).read_text(encoding="utf-8")
            with self.subTest(skill=path):
                self.assertEqual(self.root_reading(text, heading), (True,) * 7)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_each_full_review_root_clause_is_mutation_sensitive(self) -> None:
        for path, heading in self.REVIEWS.items():
            original = (ROOT / path).read_text(encoding="utf-8")
            mutations = (
                ("`perf_hotspots`", "`performance_data`", 0),
                ("`RCn`", "`RXn`", 2),
                ("`## Root-cause clusters`", "`## Clusters`", 3),
                (f"`{heading}`", "`## Wins`", 4),
                ("structural count", "elapsed time", 5),
                ("never wall-clock seconds", "wall-clock seconds", 6),
            )
            for old, new, expected_index in mutations:
                mutated = self.mutate_root(original, old, new)
                with self.subTest(skill=path, phrase=old):
                    reading = self.root_reading(mutated, heading)
                    self.assertFalse(reading[expected_index])
                    self.assertEqual(
                        [
                            position
                            for position, passed in enumerate(reading)
                            if not passed
                        ],
                        [expected_index],
                    )


@gate_scope(WHOLE_TREE_SCOPE)
class RootCauseClusterContractTests(unittest.TestCase):
    """OP-04: both full reviews report root clusters and pass saved protocol prefixes."""

    SKILLS = ("extended-code-review", "redo-code-review")
    HEADER = "| Cluster | Root cause | Findings | Fix-first order | Blast radius |"
    PREFIX_PATH = "<full-prefix-file>"

    def shipped(self) -> tuple[str, str]:
        return tuple(
            (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
            for skill in self.SKILLS
        )

    def report_template(self, text: str) -> str:
        return next(
            (
                token.content
                for token in MarkdownIt().parse(text)
                if token.type == "fence"
                and "## Findings (sorted by severity)" in token.content
            ),
            "",
        )

    def template_reading(self, text: str) -> bool:
        template = self.report_template(text)
        lines = [line.strip() for line in template.splitlines()]
        try:
            findings = lines.index("## Findings (sorted by severity)")
            clusters = lines.index("## Root-cause clusters")
            header = lines.index(self.HEADER)
            expected = lines.index("## Expected effects")
        except ValueError:
            return False
        return findings < clusters < header < expected

    def root_guidance(self, text: str) -> bool:
        tokens = MarkdownIt().parse(text)
        section = []
        active = False
        for index, token in enumerate(tokens):
            if token.type == "heading_open":
                heading = tokens[index + 1].content.strip()
                if active:
                    break
                active = heading == "Root-cause consolidation"
            elif active and token.type == "inline":
                section.append(token.content)
        prose = " ".join(section)
        return all(
            phrase in prose
            for phrase in (
                "one row per systemic root",
                "RC1",
                "CR-nn",
                "/impl-guide",
                "blast radius",
                "No shared root",
                "never a finding-shaped identity",
            )
        )

    def facts_reading(self, text: str) -> bool:
        return any(
            token.type == "inline"
            and "review_facts.py" in token.content
            and "C1's brief also" in token.content
            and "import_cycles"
            in {
                word
                for child in token.children or []
                if child.type == "code_inline"
                for word in re.split(r"[,\s]+", child.content)
            }
            for token in MarkdownIt().parse(text)
        )

    def launch_reading(self, text: str) -> bool:
        briefs = agent_launch_briefs(text)
        if len(briefs) != 1:
            return False
        block = " ".join(briefs[0][1].split())
        path = block.find(f"`{self.PREFIX_PATH}`")
        command = block.find(f"python3 {FULL_PREFIX_COMMAND}")
        volatile = block.find("expected base")
        return (
            path >= 0
            and command > path
            and volatile > command
            and "references/untrusted-content.md" in block
            and "Read that file in full before anything else" in block
            and "runs the command once" in block
            and "validates its stdout" in block
            and "saves those bytes outside the target's tracked tree" in block
        )

    def mutate_brief(self, text: str, old: str, new: str) -> str:
        briefs = agent_launch_briefs(text)
        if len(briefs) != 1:
            return text
        block = briefs[0][1]
        return text.replace(block, block.replace(old, new, 1), 1)

    def mutate_root_guidance(self, text: str, old: str, new: str) -> str:
        heading = "### Root-cause consolidation\n\n"
        before, marker, after = text.partition(heading)
        if not marker:
            return text
        paragraph, separator, rest = after.partition("\n\n")
        return before + marker + paragraph.replace(old, new) + separator + rest

    def reading(self, texts: tuple[str, str]) -> tuple[bool, ...]:
        return tuple(
            result
            for text in texts
            for result in (
                self.template_reading(text),
                self.root_guidance(text),
                self.facts_reading(text),
                self.launch_reading(text),
            )
        )

    def test_both_skills_bind_root_clusters_facts_and_saved_prefix(self) -> None:
        self.assertEqual(self.reading(self.shipped()), (True,) * 8)

    def test_each_requirement_reddens_its_own_reading_when_removed(self) -> None:
        texts = self.shipped()
        mutations = (
            (0, 0, "## Root-cause clusters", "## Clusters"),
            (
                0,
                0,
                self.HEADER,
                "| Cluster | Root | Findings | Fix-first order | Blast radius |",
            ),
            (0, 1, "one row per systemic root", "one systemic root row"),
            (0, 1, "RC1", "RX1"),
            (0, 1, "CR-nn", "CR-xx"),
            (0, 1, "/impl-guide", "/guide"),
            (0, 1, "blast radius", "impact"),
            (0, 1, "No shared root", "No root"),
            (0, 1, "never a finding-shaped identity", "never a finding ID"),
            (0, 2, "import_cycles", "import_cycle"),
            (0, 2, "C1's brief also carries", "C2's brief carries"),
            (0, 3, f"`{self.PREFIX_PATH}`", "`<prefix-path>`"),
            (
                0,
                3,
                f"`{self.PREFIX_PATH}` — the path to the exact stdout of `python3 {FULL_PREFIX_COMMAND}`",
                f"`python3 {FULL_PREFIX_COMMAND}` saved at `{self.PREFIX_PATH}`",
            ),
            (0, 3, f"python3 {FULL_PREFIX_COMMAND}", "python3 nonexistent-command"),
            (0, 3, "expected base", "base anchor"),
            (0, 3, "references/untrusted-content.md", "references/other.md"),
            (0, 3, "Read that file in full before anything else", "Read the file"),
            (0, 3, "runs the command once", "runs the command"),
            (0, 3, "validates its stdout", "checks the output"),
            (
                0,
                3,
                "saves those bytes outside the target's tracked tree",
                "saves those bytes",
            ),
            (1, 0, "## Root-cause clusters", "## Clusters"),
            (
                1,
                0,
                self.HEADER,
                "| Cluster | Root | Findings | Fix-first order | Blast radius |",
            ),
            (1, 1, "one row per systemic root", "one systemic root row"),
            (1, 1, "RC1", "RX1"),
            (1, 1, "CR-nn", "CR-xx"),
            (1, 1, "/impl-guide", "/guide"),
            (1, 1, "blast radius", "impact"),
            (1, 1, "No shared root", "No root"),
            (1, 1, "never a finding-shaped identity", "never a finding ID"),
            (1, 2, "import_cycles", "import_cycle"),
            (1, 2, "C1's brief also gets", "C2's brief gets"),
            (1, 3, f"`{self.PREFIX_PATH}`", "`<prefix-path>`"),
            (
                1,
                3,
                f"`{self.PREFIX_PATH}` — the path to the exact stdout of `python3 {FULL_PREFIX_COMMAND}`",
                f"`python3 {FULL_PREFIX_COMMAND}` saved at `{self.PREFIX_PATH}`",
            ),
            (1, 3, f"python3 {FULL_PREFIX_COMMAND}", "python3 nonexistent-command"),
            (1, 3, "expected base", "base anchor"),
            (1, 3, "references/untrusted-content.md", "references/other.md"),
            (1, 3, "Read that file in full before anything else", "Read the file"),
            (1, 3, "runs the command once", "runs the command"),
            (1, 3, "validates its stdout", "checks the output"),
            (
                1,
                3,
                "saves those bytes outside the target's tracked tree",
                "saves those bytes",
            ),
        )
        for position, requirement, old, new in mutations:
            with self.subTest(skill=self.SKILLS[position], requirement=old):
                mutated = list(texts)
                if requirement == 0 and old in {"## Root-cause clusters", self.HEADER}:
                    template = self.report_template(texts[position])
                    changed = template.replace(old, new, 1)
                    mutated[position] = texts[position].replace(template, changed, 1)
                elif requirement == 1:
                    mutated[position] = self.mutate_root_guidance(
                        texts[position], old, new
                    )
                elif requirement == 3:
                    mutated[position] = self.mutate_brief(texts[position], old, new)
                else:
                    mutated[position] = texts[position].replace(old, new, 1)
                self.assertNotEqual(mutated[position], texts[position])
                expected = [True] * 8
                expected[position * 4 + requirement] = False
                self.assertEqual(self.reading(tuple(mutated)), tuple(expected))


class ProseAssertionSubjectTests(unittest.TestCase):
    """OP-01: text contracts are declared; action contracts exercise behaviour."""

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_lifecycle_contract_names_the_rule_and_its_measured_basis(self) -> None:
        lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        for phrase in (
            "an executable that fails closed",
            "omission is detectable in the round record",
            "it is not enforced",
            "F-35",
            "F-98",
            "F-101",
            "F-103",
            "F-104",
            "F-105",
            "EFF-01",
            "EFF-02",
            "EFF-03",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, lifecycle)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_prose_contract_declaration_and_the_behavioural_default_are_distinct(
        self,
    ) -> None:
        class Undeclared(unittest.TestCase):
            def test_rule(self) -> None:
                pass

        class Declared(unittest.TestCase):
            @assertion_subject(PROSE_CONTRACT_SUBJECT)
            def test_vocabulary(self) -> None:
                pass

        self.assertEqual(
            declared_assertion_subject(Undeclared("test_rule")), BEHAVIOURAL_SUBJECT
        )
        self.assertEqual(
            declared_assertion_subject(Declared("test_vocabulary")),
            PROSE_CONTRACT_SUBJECT,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_new_action_sentence_is_refused_by_test_name(self) -> None:
        source = (
            "class ActionRuleTests(unittest.TestCase):\n"
            "    def test_capture_happens_before_delegation(self):\n"
            "        text = Path('start-impl/SKILL.md').read_text()\n"
            "        self.assertIn('capture before delegation', text)\n"
        )
        defects = prose_presence_assertion_defects("tests/test_action.py", source, "")
        self.assertEqual(len(defects), 1)
        self.assertIn(
            "ActionRuleTests.test_capture_happens_before_delegation", defects[0]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_same_assertion_is_accepted_as_a_declared_vocabulary_contract(
        self,
    ) -> None:
        source = (
            "class VocabularyTests(unittest.TestCase):\n"
            "    @assertion_subject(PROSE_CONTRACT_SUBJECT)\n"
            "    def test_outcome_vocabulary(self):\n"
            "        text = Path('references/review-lifecycle.md').read_text()\n"
            "        self.assertRegex(text, 'verified|partial|failed')\n"
        )
        self.assertEqual(
            prose_presence_assertion_defects("tests/test_vocabulary.py", source, ""),
            [],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_literal_loop_sequence_is_seen_as_a_prose_presence_assertion(
        self,
    ) -> None:
        prefix = (
            "import pathlib, unittest\n"
            "class LoopTests(unittest.TestCase):\n"
            "    def test_phrases(self):\n"
            "        lifecycle = pathlib.Path('references/review-lifecycle.md').read_text()\n"
        )
        for sequence in (
            "('the rule is stated',)",
            "['the rule is stated']",
        ):
            with self.subTest(sequence=sequence):
                source = (
                    prefix
                    + f"        for phrase in {sequence}:\n"
                    + "            self.assertIn(phrase, lifecycle)\n"
                )
                defects = prose_presence_assertion_defects("tests/t.py", source, "")
                self.assertEqual(len(defects), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_local_literal_sequence_and_comprehension_are_resolved(self) -> None:
        source = (
            "import pathlib, unittest\n"
            "class LoopTests(unittest.TestCase):\n"
            "    def test_local_sequence(self):\n"
            "        lifecycle = pathlib.Path('references/review-lifecycle.md').read_text()\n"
            "        phrases = ('the rule is stated',)\n"
            "        for phrase in phrases:\n"
            "            self.assertIn(phrase, lifecycle)\n"
            "    def test_comprehension(self):\n"
            "        lifecycle = pathlib.Path('references/review-lifecycle.md').read_text()\n"
            "        checks = [self.assertIn(phrase, lifecycle)\n"
            "                  for phrase in ('the rule is stated',)]\n"
        )
        defects = prose_presence_assertion_defects("tests/t.py", source, "")
        self.assertEqual(len(defects), 2)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_unresolvable_loop_sequence_is_left_alone(self) -> None:
        prefix = (
            "import pathlib, unittest\n"
            "class LoopTests(unittest.TestCase):\n"
            "    def test_phrases(self):\n"
            "        lifecycle = pathlib.Path('references/review-lifecycle.md').read_text()\n"
        )
        for loop in (
            "        for phrase in phrases:\n",
            "        for phrase in build_phrases():\n",
        ):
            with self.subTest(loop=loop):
                source = (
                    prefix + loop + "            self.assertIn(phrase, lifecycle)\n"
                )
                self.assertEqual(
                    prose_presence_assertion_defects("tests/t.py", source, ""), []
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_existing_prose_presence_assertion_is_outside_the_prospective_rule(
        self,
    ) -> None:
        source = (
            "class ExistingTests(unittest.TestCase):\n"
            "    def test_old_sentence(self):\n"
            "        text = Path('start-impl/SKILL.md').read_text()\n"
            "        self.assertIn('old sentence', text)\n"
        )
        self.assertEqual(
            prose_presence_assertion_defects("tests/test_existing.py", source, source),
            [],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_behavioural_output_assertion_is_not_mistaken_for_source_prose(
        self,
    ) -> None:
        source = (
            "class BehaviourTests(unittest.TestCase):\n"
            "    def test_action_runs(self):\n"
            "        result = run_action()\n"
            "        self.assertIn('done', result.stdout)\n"
        )
        self.assertEqual(
            prose_presence_assertion_defects("tests/test_behaviour.py", source, ""),
            [],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_live_post_rule_assertion_set_is_clean(self) -> None:
        records = tracked_records("tests/test*.py")
        if records is None:
            self.skipTest("no Git work tree; cannot derive the prospective test set")
        defects: list[str] = []
        for path in records:
            baseline = _baseline_test_source(path)
            if baseline is None:
                self.skipTest(
                    f"the prospective base {PROSE_ASSERTION_RULE_BASE} does not resolve"
                )
            defects.extend(
                prose_presence_assertion_defects(
                    path, (ROOT / path).read_text(encoding="utf-8"), baseline
                )
            )
        self.assertEqual(defects, [])


if __name__ == "__main__":
    unittest.main()
