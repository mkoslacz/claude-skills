"""Contract tests read against the content of committed lifecycle reports, plus the
review-cycle termination contract.

One third of a three-file split — see `tests/contract_support.py`'s module docstring for
the complete seven-property list this family pins and how the split was drawn. This file
carries property 7:

7. **Report content** — the named-model rule read out of what a committed implementation
   or verification report's `Reasoning tier applied` field actually says, gated on the
   commit that landed the rule and waived only by a self-invalidating exception.

`ReviewCycleTerminationContractTests` and `SubjectRecurrenceContractTests` sit outside the
numbered properties above — the first predates them, the second spans two skills rather
than one artifact class — and each carries its own docstring below.
"""

from __future__ import annotations

import ast
import fnmatch
import functools
import importlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Any
from unittest.mock import patch

from markdown_it.rules_block.table import escapedSplit

from tests.contract_support import (
    ROOT,
    contains_vendor_model,
    markdown_blocks,
    section_body,
    tracked_markdown_records,
)
from tests.support import load_guard
from tests.test_runtime_execution_contract import artifact_target_root
from tools import report_preflight, review_evidence, round_evidence

# IMPL-20 (`…-0902.md#IV-01`): the one content-taking entry point every identity parser
# in this repository consumes, `references/finding_guard.py`'s own `_visible_lines`,
# loaded under a module-registration name unique to this file so importing this module
# never rebinds another suite's `sys.modules` entry — the same shape
# `tests/test_lightweight_contract.py:41,46` and `tests/test_finding_guard.py:26` already
# use.
GUARD = load_guard("report_content_contract")
TABLE_MARKDOWN = GUARD.MarkdownIt(GUARD.PRESET).enable("table")

# --- which gate runs which test ------------------------------------------------------
#
# OP-01 (`…-1405-staged-gate-runs-whole-modules.md`): the staged-role gate validated one
# staged file by running this whole module, so adding an artifact cost the whole contract
# suite. Measured here at `c466267` over 252 tests carrying 135.9 s of per-test time
# (151.4 s wall clock): 78 tests derive the index-backed report corpus and account for
# 126.3 s of it; the remaining 174 account for 9.6 s. The corpus
# sweeps and the reader-mutation controls answer "is the reader still honest", which is a
# property of the reader and not of the artifact being staged, so they belong on the
# whole-tree gate — which runs this module with no selector and therefore runs all of it.
# Nothing is deleted; their cost was their placement.
#
# Membership is **declared by the test itself** and never inferred from its body. The
# falsifying case is on record: the recorded reading `{'total': 235, 'corpus_sweeps': 73,
# 'reader_controls': 45, 'per_artifact': 151}` at `dceef87` became `{'total': 240,
# 'corpus_sweeps': 67, 'reader_controls': 34, 'per_artifact': 154}` at `de1c060` with no
# test moved — `e8beaf8` put the corpus derivation behind a memoised wrapper under
# another name, and a substring heuristic over the bodies silently reclassified 17 tests
# INTO the per-artifact class, the dangerous direction. A declaration a rename cannot
# move is the whole point.
#
# OP-01 (`…-0559-guards-that-look-alive.md`) then measured what that split left
# behind. The corpus sweeps — the checks whose subject is a *set of report paths* —
# went to the whole-tree gate along with the reader-mutation controls, and only the
# second kind belonged there. A sweep's subject can be restricted; a reader control's
# cannot. So a newly staged report passed its own gate carrying defects only the
# whole-tree run could see, and by the time that run happened the report was committed
# and immutable: in one night the merged-review-v6 implementation report contributed 8
# such failures, its verification report 4, and a superseded repair report 2.
#
# `CORPUS_SWEEP_SCOPE` is the third declared class for exactly that kind, and it is a
# third *class*, never a dual declaration — the exactly-one-class rule below stays
# intact and the census stays readable. It means: the whole corpus in the whole-tree
# gate, and the staged subject alone in the staged gate. Same rules, one subject; the
# 261 s → 123 s `IMPL-15` bought is kept, because narrowing is not re-running.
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

    IMPL-53 repair: this module re-exports 16 `TestCase` subclasses `IMPL-5`'s shard
    split moved into `tests/test_report_content_contract_2.py`, by plain module-level
    assignment, so a `Read how` cell naming them by attribute resolves again and so
    `IV-02`'s own textual predicate — a leading `class`/`def NAME` or a bare `NAME =`/
    `NAME:` assignment line — is satisfied on this file's own source; a `from ... import`
    line would satisfy neither. Default module-loading collects any such name whose
    value is a `TestCase` subclass regardless of where it was actually defined, which
    would run each of those 16 classes twice (once here, once in its own module).
    Dropping every collected test whose class is not natively `__module__ == __name__`
    here, before the `if not requested` early return, keeps a re-exported name
    resolvable for lookup while running it exactly once — in its own module.
    """

    native = unittest.TestSuite()
    for test in flatten_suite(standard_tests):
        if type(test).__module__ == __name__:
            native.addTest(test)
    standard_tests = native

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


# --- review-cycle termination contract -----------------------------------------------
#
# IV-01 (…-1041.md): the round's headline deliverable — the four-element termination
# contract `CLAUDE.md` now records as a convention every future autonomous loop owes —
# shipped falsifiable nowhere. Deleting the whole `## Termination` section, the
# execution/pause boundary, or the operator-gate list each left the suite green
# (`PROBE-IV-D`/`-E`/`-F`). `review-cycle/SKILL.md`'s `## Cycle plan format` section
# echoes two of these same bare heading names (`## Termination`, `## Operator gates`)
# inside a fenced template a few lines further down — that echo is the *emitted plan's*
# format, not this skill's own contract, so the headings below are pinned exactly as
# they read on the skill's own two real sections: `section_body`'s `lines.index` finds
# the first (real) occurrence of the bare `## Termination` heading regardless, and the
# operator-gates heading carries a suffix the template's bare echo does not, which is
# what keeps the lookup off the template if the real section is ever deleted out from
# under it.
REVIEW_CYCLE_SKILL = ROOT / "review-cycle" / "SKILL.md"
TERMINATION_HEADING = "## Termination"
BOUNDARY_HEADING = "## Execution ownership and pause boundary"
OPERATOR_GATES_HEADING = "## Operator gates — the loop stops and asks; it never decides"
TERMINATION_ELEMENT_KEYWORDS = (
    "open set",
    "stall",
    "round bound",
    "severity floor",
    "subject recurrence",
    "why zero is not",
)
# Only a "### <digit>." heading is a numbered termination element; the section's
# sixth, unnumbered "### The four terminators..." heading is a summary table, not
# a sixth element, and is deliberately excluded from the correspondence below.
TERMINATION_NUMBERED_HEADING = re.compile(r"^### \d+\.\s")
OPERATOR_GATE_IDS = frozenset(
    {
        "proposed-decision",
        "version-bump",
        "scope-change",
        "decision-needed-card",
        "non-converging-subject",
        "paperwork-spinning",
    }
)


def operator_gate_ids(lines: list[str]) -> set[str]:
    """Normalize the normative list and emitted-table wording to six semantic IDs."""
    found: set[str] = set()
    for line in lines:
        lowered = " ".join(line.lower().split())
        if "proposed decision" in lowered or "rejected` or `landed" in lowered:
            found.add("proposed-decision")
        if "version bump" in lowered or "changelog.md" in lowered:
            found.add("version-bump")
        if "scope change" in lowered or "outside the exact target lineage" in lowered:
            found.add("scope-change")
        if (
            "decision-needed card" in lowered
            or "marks as needing a decision" in lowered
        ):
            found.add("decision-needed-card")
        if (
            "non-converging subject" in lowered
            or "not converging" in lowered
            or "non-convergence" in lowered
        ):
            found.add("non-converging-subject")
        if "paperwork spinning" in lowered or "paperwork gate" in lowered:
            found.add("paperwork-spinning")
    return found


def _fenced_goal_condition(text: str) -> str:
    start = text.index("## Condition-string template")
    match = re.search(r"```text\n(.*?)\n```", text[start:], re.DOTALL)
    if match is None:
        raise AssertionError("goal-loop condition template is missing")
    return match.group(1)


# --- the named-model rule, read out of report content --------------------------------
#
# OP-02 (…-1033): "resolved to a **named model and a named effort**"
# (`references/runtime-execution.md`, restated in `start-impl/SKILL.md`, asked for by both
# delivery templates) is stated in three places and was enforced in none. Every assertion
# above reads the *prose* of an instruction file or a *label* in a template; not one opens
# a report and reads what a tier row says. A report could therefore name no model at all
# and satisfy the whole suite — which is what happened, at 280/280 green.
#
# This is the first assertion here over the **content of committed lifecycle artifacts**,
# and the next content-level rule will copy it, so the four design choices are written
# down rather than left to be re-derived:
#
#   subject set  Derived from `tracked_markdown_records()` plus the two report-role name
#                shapes `start-impl` and `impl-verify` produce — never a literal list of
#                report paths, which is CLAUDE.md's "a sweep listing only already-clean
#                files". A guide that quotes the field is not a report and has no field
#                bullet of its own, so the role shape and the bullet both have to match.
#   boundary     A report whose adding commit is an ancestor of the commit that landed the
#                rule is outside the class — the same presence-gating convention CLAUDE.md
#                records for `## Expected effects`, and for the same reason: those reports
#                are immutable and predate the obligation, so an ungated sweep deadlocks
#                with no legal repair. Derived from Git, never a list of the 8 paths.
#   exception    A post-boundary report that is *already* defective is also already
#                immutable. It is a recorded exception naming its path, the offending row,
#                the reason and the finding ref — the shape `tools/skill_payload_budget.py`
#                gives `TARGET_EXEMPTIONS`, staleness rule included: an entry the artifact
#                no longer justifies fails the suite instead of lingering.
#   remedy       A *new* defect is fixed in the report before it is committed. Once
#                committed the report is immutable and the only legal moves are a finding
#                plus an exception entry. That asymmetry is the pressure, not a bug.
#
# Three things this deliberately does not check. A report carrying **no field at all** is
# invisible here: `…-verify-report-20260803-2106.md` reviewed exactly that case and called
# a `## Runtime resolution` section carrying every clause "a shape divergence, not a gap",
# so field presence is a separate rule with a live counterexample, not this one. The
# **effort** half is not required to hold a value either: an explicit abstention is legal
# ("not stated by the operator in this turn",
# `…-verify-report-20260804-1041.md`), because the adapter calls an unreadable tier an
# abstention rather than a failure — the defect is a description presented *as* a
# resolution, never a coordinate openly recorded as missing. And a row that **quotes**
# another report's defective row is not itself defective: a verification report is obliged
# to record the implementing tier it read, so reporting "model **not named**" is the honest
# discharge of that obligation. Row granularity is what makes that fall out — the quoting
# row in `…-1041.md` names the models it did read — and if some later report ever quotes
# nothing but an unnamed model, the answer is an exception entry naming that row, not a
# phrase carve-out here, which would double as a bypass for the very defect this catches.
TIER_RULE_COMMIT = "92ec746abbd7912ca9aa45e6875e98bf53686d78"  # 2026-09-04 23:53, the
# staged-role gate's own corpus-sweep migration (`4796eeb`, `fix: run the corpus rules
# in the staged gate, restricted to the staged artifact [OP-01]`) wired this reader into
# `STAGED_ARTIFACT_SCOPE`, but the two v6 reports it left red were already committed
# hours earlier that same day; a masked field-level defect in a same-night delegated-
# runtime report (`6a973ff1`, `Reasoning tier applied` records `unavailable` because
# `codex exec` exposes no per-invocation model/effort selector — a naming, not a
# resolvable defect) sits after both. The end of that night (`92ec746`) is the first
# commit after which the staged gate's own `CORPUS_SWEEP_SCOPE` narrowing runs over
# every new report of this role — `OP-03` of
# `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md`.
REPORT_ROLE_NAME = re.compile(r"-(?:impl-report|verify-report)-\d{8}-\d{4}\.md$")
TIER_FIELD_BULLET = re.compile(
    r"^(\s*)-\s+\*\*Reasoning tier applied:?\*\*", re.IGNORECASE
)
TIER_FIELD_ROW = re.compile(r"^\s+-\s+(.*)$")
# The trigger is **resolution**, not vocabulary. It was `\beffort\b` until `IV-01`/`IV-02`
# of `…-verify-report-20260804-1233.md` measured that keyword wrong in both directions: it
# read `…-1214.md`'s closing summary bullet — which mentions the word and resolves nothing —
# as a tier row and reddened the suite on an immutable report, and it let the exact defect
# it was built for through when one English word was swapped ("at the live **setting** …").
# The retired comment defended the keyword as "the word the rule itself uses for the
# coordinate, never the row's layout". That is the wrong invariant: a synonym is not layout
# either, and the rule is about what a row *resolves*, not about which words it contains.
#
# A resolution puts a tier coordinate next to what it resolved to. Three shapes, any one of
# which makes a row a tier row — layout-independent, because each is anchored on a name or
# on a coordinate word rather than on punctuation or a bold run:
#
#   named        a tier from the calibration vocabulary standing in a resolved position:
#                beside the coordinate word (`tier `standard``, "the `high` tier"), beside a
#                resolution arrow (``standard` → **Sonnet 5**`), or alone in a table cell
#                (`| high |`), which is how the reports that write the whole field as a
#                table resolve one. Anywhere else the name is a mention: "No tier degraded
#                below `standard`'s row" compares against a tier, and the pre-rule shape
#                "**Reasoning tier applied:** standard (Workstream A); no degradation"
#                echoes the planned tier without resolving it to anything — which is why the
#                whole-field check and this row check still see different things.
#   bound        a coordinate word bound to a value carried in markup: "model **Opus 5**",
#                "effort **`xhigh`**". `…-1214.md`'s Integration row resolves a pair while
#                naming no tier at all, and this is the only shape that sees it.
#   identified   a definite reference to a coordinate: "**the model this session runs on**".
#                Definiteness is the claim — naming *the* model asserts the model half is
#                identified, and a description of a lookup is precisely the defect this rule
#                catches. An indefinite mention is not a claim: "no tier degraded for want
#                of a model" resolves nothing.
#
# The model half being a trigger in its own right is what closes the false negative: a row
# may call the effort coordinate whatever it likes and is still read as a resolution.
TIER_VOCABULARY = r"(?:high|standard|economy)"
TIER_COORDINATE = r"(?:tiers?|models?|efforts?)"
# Markup and punctuation only, never a word — that is what separates "tier `standard`" from
# "tier degraded below `standard`" and from "**Reasoning tier applied:** standard".
RESOLVED_ADJACENCY = r"[\s:;,*`'\"()\[\]|—–-]*"
TIER_NAME_RESOLVED = re.compile(
    rf"\btiers?\b{RESOLVED_ADJACENCY}\b{TIER_VOCABULARY}\b"
    rf"|\b{TIER_VOCABULARY}\b{RESOLVED_ADJACENCY}\btiers?\b"
    rf"|\b{TIER_VOCABULARY}\b{RESOLVED_ADJACENCY}→"
    rf"|→{RESOLVED_ADJACENCY}\b{TIER_VOCABULARY}\b"
    rf"|\|{RESOLVED_ADJACENCY}\b{TIER_VOCABULARY}\b{RESOLVED_ADJACENCY}\|",
    re.IGNORECASE,
)
# A factual row may resolve a tier without repeating the word "tier": the
# implementation-report form `Workstream A: high` pairs a named workstream with
# one calibration value.  Keep this structured rather than accepting any
# arbitrary `word: high` phrase, which would turn priority prose into runtime
# metadata.
WORKSTREAM_TIER_RESOLVED = re.compile(
    rf"\bworkstream\s+[a-z0-9][a-z0-9 _-]*\s*:\s*\b{TIER_VOCABULARY}\b",
    re.IGNORECASE,
)
# The whitespace before the marker is load-bearing: it keeps a coordinate word *inside* a
# code span ("carried a per-agent `effort` on all nine cards") from reading as a value bound
# to that coordinate.
COORDINATE_BOUND_TO_VALUE = re.compile(
    rf"\b{TIER_COORDINATE}\b[:=→—–-]{{0,2}}\s+[*`]", re.IGNORECASE
)
COORDINATE_IDENTIFIED = re.compile(
    rf"\b(?:the|this)\s+{TIER_COORDINATE}\b", re.IGNORECASE
)
COMMIT_HASH = re.compile(r"^[0-9a-f]{40}$")

# Measured at `3876624` on a clean tree: 16 reports carry the field as a bullet — 8 added
# before `cc3ca4d`, 8 after — and 16 of the post-rule set's 20 rows resolve an effort.
# (The source report sweeps for the *phrase* and reads 17 = 8 + 9 at its own base
# `902df9b`. Two of those, `…-2106.md` and `…-2104.md`, mention it only in prose — a DoD
# checklist item and a finding row — and carry no field at all, so reading the field there
# gives 15 = 8 + 7; the eighth post-rule field arrived with `…-1041.md` in `18fdad6`, after
# that measurement. The substance is unaffected either way: exactly one defective row
# exists, in the report below.)
# Floors, not equalities: every report added from now on is post-rule by construction, so
# that set only grows and an equality would redden every round. What a floor still catches
# is the failure that matters — a parser that quietly stops matching, which collapses the
# set toward zero and is exactly the "guard that runs against an empty subject set" this
# card exists to close. The pre-rule set cannot grow at all (a commit made today can never
# be an ancestor of `cc3ca4d`), so its floor is also its measured size.
# Re-measured at `c1c6850` under the resolution predicate above: the same 8 + 8 reports, and
# 22 of the post-rule set's 24 rows resolve a tier where the retired keyword read 23. The
# three rows that moved are the whole finding in miniature — the keyword read `…-1214.md`'s
# summary bullet and `…-1833.md`'s model-selection rationale, neither of which resolves a
# tier for anything, and it missed `…-2009.md`'s "tier `standard` → **Sonnet 5 at `high`**",
# a resolution that never says the word. The floor stays at the recorded 16 rather than
# rising to 22, for the reason above: raising it would pin the alarm to today's predicate.
# Lowering it is one of the recorded ways to defang this guard, and refining the predicate
# is not a reason to.
POST_RULE_REPORT_FLOOR = 16
POST_RULE_TIER_ROW_FLOOR = 8
PRE_RULE_REPORT_FLOOR = 229

# Known-defective, committed, and therefore unrepairable. `row` is asserted non-blank and
# a prefix of exactly one row of the report's whole tier field — checked over all rows,
# not merely the defective ones, so an entry cannot silently widen to absorb a *second*
# defect in the same file as the report gains rows (IV-03: `"row": ""` used to satisfy
# `startswith` for every row and heal both red tests without reddening anything —
# `IV-P8`, a green control). `finding` is the canonical OP row that carries the defect
# forward as work.
#
# OP-03 (`…-1336-round-10-boundary-package.md`): `TIER_RULE_COMMIT` moved forward past
# every report this map or `TIER_FIELD_EXCEPTIONS` below named, so each of the three
# named reports (this one, `outcome-review-…-1722.md`, and the `CURRENT_IMMUTABLE_FIELD`
# instance `…-2233.md`) became pre-rule and is now counted, not excepted — the bijection
# `test_the_recorded_exception_still_names_a_live_defect` enforces removed each in the
# same edit that moved the boundary past it. Empty is a real state, not a placeholder:
# the day a post-rule report needs a waiver, both this map and its bijection bite again.
TIER_ROW_EXCEPTIONS: dict[str, dict[str, str]] = {}

# A row exception cannot cover a report whose *entire* field names no model: the whole-field
# assertion deliberately catches that older shape before it considers individual rows. This is
# intentionally a distinct map rather than a boolean added to a row waiver: field-level waivers
# are rarer, semantically different, and must identify the complete normalized field byte-for-byte.
# The paired bijection below rejects both a stale entry and any unrecorded whole-field defect; it
# is not a general "historical report" escape hatch. See `TIER_ROW_EXCEPTIONS` above for why this
# map is empty rather than removed.
TIER_FIELD_EXCEPTIONS: dict[str, dict[str, str]] = {}

# The two rows `IV-01` and `IV-02` measured, named as (report, row prefix) so the fixtures
# below read them out of the committed artifacts instead of transcribing them here. Both
# reports are immutable, so a transcription could only ever drift away from what the guard
# actually reads — and one of these rows is precisely a row a transcription got wrong.
SUMMARY_BULLET_ROW = (
    "docs/impl-guides/merged-review-v1-impl-guide-20260804-1108"
    "-impl-report-20260804-1214.md",
    "No tier degraded, no card resolved off-table",
)
DESCRIBED_MODEL_ROW = (
    "docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837"
    "-impl-report-20260804-1017.md",
    "**Integration**",
)


def git_output(*args: str, root: Path = ROOT) -> str | None:
    """`git` stdout, or None when the command fails (no work tree, unknown commit)."""
    done = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        check=False,
        capture_output=True,
        text=True,
        env={**os.environ, "GIT_NO_REPLACE_OBJECTS": "1"},
    )
    return None if done.returncode else done.stdout


def git_bytes(*args: str, root: Path = ROOT) -> bytes | None:
    """Binary Git stdout with replacement objects disabled, or ``None``."""
    done = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        check=False,
        capture_output=True,
        env={**os.environ, "GIT_NO_REPLACE_OBJECTS": "1"},
    )
    return None if done.returncode else done.stdout


def _derive_path_adding_commits(subtree: str, root: Path) -> dict[str, str] | None:
    """Earliest adding commit per path under ``subtree``, or ``None`` without Git.

    One history walk, never one call per path. Read as ``-z`` records for the reason
    CLAUDE.md documents — a report filename holding a space or a non-ASCII character
    is a measured case, and here it decides both whether a file is inspected and which
    historical ``version.txt`` applies to it.
    """
    log = git_output(
        "log",
        "--diff-filter=A",
        "--format=%H",
        "--name-only",
        "-z",
        "--",
        subtree,
        root=root,
    )
    if log is None:
        return None
    added: dict[str, str] = {}
    commit: str | None = None
    for token in log.split("\0"):
        record = token.strip("\n")
        if not record:
            continue
        if COMMIT_HASH.match(record):
            commit = record
        elif commit is not None:
            # Newest commit first, so the last write for a path is its earliest add.
            added[record] = commit
    return added


@functools.lru_cache(maxsize=16)
def _path_adding_commits_at_head(
    subtree: str, root: str, head: str
) -> tuple[tuple[str, str], ...] | None:
    """Frozen adding-commit map keyed by the history identity that determines it."""
    derived = _derive_path_adding_commits(subtree, Path(root))
    return None if derived is None else tuple(sorted(derived.items()))


def path_adding_commits(
    subtree: str = "docs/impl-guides", *, root: Path = ROOT
) -> dict[str, str] | None:
    """A caller-isolated map of paths to their earliest adding commits."""
    head = git_output("rev-parse", "HEAD", root=root)
    if head is None or not head.strip():
        return _derive_path_adding_commits(subtree, root)
    cached = _path_adding_commits_at_head(subtree, str(root), head.strip())
    return None if cached is None else dict(cached)


def _derive_paths_added_before(
    boundary: str, subtree: str, root: Path
) -> set[str] | None:
    """The uncached derivation `paths_added_before` memoises.

    The ancestry query and shared adding-commit history walk replace a per-path loop,
    which would put seconds into the suite as the corpus grows. None when there is no
    work tree or ``boundary`` does not resolve (a shallow clone), so the caller can
    skip rather than invent an answer. A tracked report with no adding commit at all —
    written and staged but not yet committed — is not in the returned set and is
    therefore in scope, which is the one moment the defect is still cheap to fix.
    """
    ancestors = git_output("rev-list", boundary, root=root)
    added = path_adding_commits(subtree, root=root)
    if ancestors is None or added is None:
        return None
    ancestor_commits = set(ancestors.split())
    return {record for record, sha in added.items() if sha in ancestor_commits}


@functools.lru_cache(maxsize=64)
def _paths_added_at_head(
    boundary: str, subtree: str, root: str, head: str
) -> tuple[str, ...] | None:
    """`_derive_paths_added_before` keyed on everything its answer depends on.

    `head` is deliberately unread in the body: it is the freshness token, not an input
    to the derivation. The value is a frozen tuple rather than a set so that no caller
    can mutate what the next caller receives.
    """
    derived = _derive_paths_added_before(boundary, subtree, Path(root))
    return None if derived is None else tuple(sorted(derived))


def paths_added_before(
    boundary: str, subtree: str = "docs/impl-guides", *, root: Path = ROOT
) -> set[str] | None:
    """Paths under `subtree` whose adding commit is `boundary` or an ancestor.

    Memoised on `(boundary, subtree, root, HEAD)` — OP-01
    (`docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#OP-01`). The
    derivation is a `git log --diff-filter=A` history walk measured at 1.96 s of the
    2.04 s the function costs; it is reached from the 42 `tracked_report_corpus` call
    sites below and from `settled_report_paths`, while the module declares only 14
    distinct `*_RULE_COMMIT` boundaries, so the same walk was repeated dozens of times
    per run to produce at most 14 answers.

    The key is exact rather than a guess at freshness. This function reads history and
    only history — `git rev-list <boundary>` and `git log -- <subtree>` — never the
    index and never the work tree, so its answer is a pure function of the boundary,
    the subtree and the HEAD commit. A commit ID is content-addressed, so an identical
    HEAD is an identical history, and any commit, amend, rebase or checkout moves it
    and misses the cache. That is also why the index state `_indexed_text_snapshot`
    keys on is absent here: staging a report cannot change which commit added a path.

    Revalidating costs one `git rev-parse HEAD` — 0.072 s here — in place of a 2.04 s
    walk, and that ratio is the whole reason this cache is worth having. A Git
    subprocess costs ~72 ms on this host, so a freshness check needing more than one of
    them would cost more than the derivation it guards. `indexed_report_inventory` is
    left uncached for exactly that reason: 0.116 s of its 0.127 s warm cost is the two
    authoritative Git reads it must perform to know the index and HEAD state, so a
    memo keyed on that state would save the 0.011 s that remains.

    When HEAD does not resolve there is no token to key on, so the memo is bypassed and
    the degenerate cases stay byte-identical to the uncached behaviour.

    `subtree` defaults to `docs/impl-guides` for the two existing callers below.
    `AbsoluteLineRangeInExpectedEffectsTests` passes `docs` instead, because its
    subject — an `## Expected effects` table — lives in `docs/audits/` reports too.
    """
    head = git_output("rev-parse", "HEAD", root=root)
    if head is None or not head.strip():
        return _derive_paths_added_before(boundary, subtree, root)
    cached = _paths_added_at_head(boundary, subtree, str(root), head.strip())
    return None if cached is None else set(cached)


def partition_report_corpus(
    records: list[str],
    before: set[str],
    *,
    prefix: str,
    role: re.Pattern[str] | None,
    read_text: Callable[[str], str | None],
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Partition an index inventory around a committed-addition set.

    An index-visible record absent from ``before`` is deliberately post-rule.  Keeping
    this pure seam makes that staged-artifact property testable without changing the
    caller's real index.
    """
    post: list[tuple[str, str]] = []
    pre: list[tuple[str, str]] = []
    for record in records:
        if not record.startswith(prefix):
            continue
        if role is not None and not role.search(record):
            continue
        text = read_text(record)
        if text is None:
            continue
        (pre if record in before else post).append((record, text))
    return post, pre


@dataclass(frozen=True)
class IndexEntry:
    mode: str
    oid: str
    stage: int
    path: str


def parse_index_entries(raw: bytes) -> dict[str, list[IndexEntry]]:
    """Parse `git ls-files --stage -z`; malformed records fail closed."""
    entries: dict[str, list[IndexEntry]] = {}
    for record in (item for item in raw.split(b"\0") if item):
        if b"\t" not in record:
            raise AssertionError("git index emitted a stage record without a path")
        metadata, raw_path = record.split(b"\t", 1)
        fields = metadata.split()
        if len(fields) != 3:
            raise AssertionError("git index emitted malformed stage metadata")
        try:
            path = raw_path.decode("utf-8")
            stage = int(fields[2])
            mode = fields[0].decode("ascii")
            oid = fields[1].decode("ascii")
        except (UnicodeDecodeError, ValueError) as error:
            raise AssertionError("git index stage record is not decodable") from error
        entries.setdefault(path, []).append(IndexEntry(mode, oid, stage, path))
    return entries


def indexed_report_texts(
    subjects: list[str],
    entries: dict[str, list[IndexEntry]],
    read_blob: Callable[[str], bytes],
) -> dict[str, str]:
    """UTF-8 report text from one regular stage-0 blob per subject.

    The working tree is intentionally absent from this interface: overwriting,
    deleting, or replacing a staged report with a symlink cannot change the bytes the
    contract audits.
    """
    texts: dict[str, str] = {}
    for subject in subjects:
        candidates = entries.get(subject, [])
        if (
            len(candidates) != 1
            or candidates[0].stage != 0
            or candidates[0].mode not in ("100644", "100755")
        ):
            raise AssertionError(
                f"{subject}: report must have exactly one regular stage-0 index blob"
            )
        entry = candidates[0]
        try:
            texts[subject] = read_blob(entry.oid).decode("utf-8")
        except UnicodeDecodeError as error:
            raise AssertionError(f"{subject}: staged report is not UTF-8") from error
    return texts


def git_blob_batch(oids: tuple[str, ...], *, root: Path) -> dict[str, bytes]:
    """Read exact Git blobs in one replacement-disabled object transaction."""
    unique = tuple(dict.fromkeys(oids))
    if not unique:
        return {}
    done = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), "cat-file", "--batch"],
        input="".join(f"{oid}\n" for oid in unique).encode("ascii"),
        check=False,
        capture_output=True,
        env={**os.environ, "GIT_NO_REPLACE_OBJECTS": "1"},
    )
    if done.returncode:
        raise AssertionError("Git could not read the staged report blob batch")
    output = done.stdout
    offset = 0
    blobs: dict[str, bytes] = {}
    for expected in unique:
        line_end = output.find(b"\n", offset)
        if line_end < 0:
            raise AssertionError("Git emitted a truncated staged-blob header")
        fields = output[offset:line_end].split()
        if len(fields) != 3:
            raise AssertionError(f"index object {expected} is not a readable blob")
        try:
            actual = fields[0].decode("ascii")
            object_type = fields[1].decode("ascii")
            size = int(fields[2])
        except (UnicodeDecodeError, ValueError) as error:
            raise AssertionError(
                "Git emitted malformed staged-blob metadata"
            ) from error
        content_at = line_end + 1
        content_end = content_at + size
        if (
            actual != expected
            or object_type != "blob"
            or content_end >= len(output)
            or output[content_end : content_end + 1] != b"\n"
        ):
            raise AssertionError(f"index object {expected} is not a readable blob")
        blobs[expected] = output[content_at:content_end]
        offset = content_end + 1
    if offset != len(output):
        raise AssertionError("Git emitted trailing staged-blob batch data")
    return blobs


@functools.lru_cache(maxsize=16)
def _indexed_text_snapshot(
    root: str, subjects: tuple[str, ...], staged: bytes
) -> tuple[tuple[str, str], ...]:
    """Reusable report text keyed by the exact authoritative index snapshot."""
    entries = parse_index_entries(staged)
    selected: list[IndexEntry] = []
    for subject in subjects:
        candidates = entries.get(subject, [])
        if (
            len(candidates) != 1
            or candidates[0].stage != 0
            or candidates[0].mode not in ("100644", "100755")
        ):
            raise AssertionError(
                f"{subject}: report must have exactly one regular stage-0 index blob"
            )
        selected.append(candidates[0])
    blobs = git_blob_batch(tuple(entry.oid for entry in selected), root=Path(root))
    texts = indexed_report_texts(
        subjects=list(subjects), entries=entries, read_blob=blobs.__getitem__
    )
    return tuple((subject, texts[subject]) for subject in subjects)


def running_test_case() -> unittest.TestCase | None:
    """The `TestCase` currently on this stack, or `None` outside a test run."""

    frame: Any = sys._getframe(1)
    while frame is not None:
        candidate = frame.f_locals.get("self")
        if isinstance(candidate, unittest.TestCase):
            return candidate
        frame = frame.f_back
    return None


def assert_staged_blob_reader_is_staged_scoped(
    root: Path, index_only: set[str]
) -> None:
    """A test reading a blob its fixture's HEAD lacks belongs to the staged gate.

    OP-01's fifth rule: the staged-role gate keeps every check that reads the staged
    blob, and moving one to the whole-tree gate must redden rather than pass quietly.
    The subject is a *fixture* repository the test built and staged into — this
    repository's own index is excluded, because a round staging its own report is not
    what any sweep asserts about and would otherwise redden every whole-tree sweep at
    once. Undeclared is not caught here: it already runs in both gates.
    """

    if not index_only or root.resolve() == ROOT.resolve():
        return
    test = running_test_case()
    if test is None:
        return
    declared = frozenset(declared_gate_scopes(test))
    if declared and STAGED_ARTIFACT_SCOPE not in gate_scopes_running(test):
        raise AssertionError(
            f"{test.id()} reads {sorted(index_only)[0]} from a staged fixture blob "
            f"its HEAD does not carry, but declares {sorted(declared)}; a check that "
            f"reads the staged blob belongs to the {STAGED_ARTIFACT_SCOPE} gate"
        )


def indexed_report_inventory(
    *,
    prefix: str,
    role: re.Pattern[str] | None,
    subtree: str,
    root: Path,
) -> tuple[list[str], dict[str, str]] | None:
    """HEAD/index subject union plus authoritative stage-0 blob text."""
    staged = git_bytes("ls-files", "--stage", "-z", "--", subtree, root=root)
    committed = git_bytes(
        "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", subtree, root=root
    )
    if staged is None or committed is None:
        return None
    entries = parse_index_entries(staged)
    try:
        head_paths = {path.decode("utf-8") for path in committed.split(b"\0") if path}
    except UnicodeDecodeError as error:
        raise AssertionError("HEAD contains an undecodable report path") from error
    assert_staged_blob_reader_is_staged_scoped(root, set(entries) - head_paths)
    subjects = sorted(
        path
        for path in head_paths | set(entries)
        if path.startswith(prefix)
        and PurePosixPath(path).suffix == ".md"
        and (role is None or role.search(path))
    )

    snapshot = _indexed_text_snapshot(str(root.resolve()), tuple(subjects), staged)
    return subjects, dict(snapshot)


def tracked_report_corpus(
    boundary: str,
    *,
    prefix: str = "docs/impl-guides/",
    role: re.Pattern[str] | None = REPORT_ROLE_NAME,
    subtree: str = "docs/impl-guides",
    root: Path = ROOT,
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]] | None:
    """Post-boundary and pre-boundary tracked reports as ``(path, text)``.

    The HEAD/index union is inventory authority, each subject's regular stage-0 blob is
    content authority, and history supplies the boundary. A newly staged report is
    therefore post-rule; worktree copies, deletions and symlinks cannot hide its bytes.

    ``None`` means either the tracked inventory or the boundary cannot be derived; a
    caller turns that into its own appropriately worded ``skipTest`` rather than
    inventing a corpus.  Predicates and projections stay with callers so this helper has
    one job and cannot silently narrow a rule's subject class.

    OP-01 (`…-0559-guards-that-look-alive.md`): when a gate binds a staged subject and
    the corpus is this repository's own, both halves are narrowed to it — same rules,
    one subject. Every other state is byte-identical to the behaviour above: no bound
    subject, or a fixture repository (``root`` other than `ROOT`, whose corpus the
    outer gate's subject cannot describe at all, so the eleven staged-artifact checks
    that build their own repository are untouched).

    A bound subject naming nothing this sweep's class can speak about raises
    ``SkipTest`` naming the paths and the class. It is never an empty green sweep.

    The ungated floors are the one thing that must not be narrowed — a floor over a
    set that shrinks to one report is trivially satisfiable, the exact way CLAUDE.md
    already records a guard being defanged. They are also a property of the *reader*
    rather than of the staged artifact, so they run in the gate that has a whole
    corpus and are guarded by `sweeping_the_whole_corpus()` at their call sites.
    """
    target = artifact_target_root()
    root = target if root.resolve() == ROOT.resolve() else root
    inventory = indexed_report_inventory(
        prefix=prefix, role=role, subtree=subtree, root=root
    )
    before = paths_added_before(boundary, subtree=subtree, root=root)
    if inventory is None or before is None:
        return None
    records, texts = inventory

    post, pre = partition_report_corpus(
        records,
        before,
        prefix=prefix,
        role=role,
        read_text=texts.get,
    )
    staged = staged_subject_paths() if root.resolve() == target else None
    if staged is None:
        return post, pre
    narrowed_post = narrow_to_staged_subject(post, staged)
    narrowed_pre = narrow_to_staged_subject(pre, staged)
    if not narrowed_post and not narrowed_pre:
        raise unittest.SkipTest(
            f"staged subject {sorted(staged)} names no report this sweep can speak "
            f"about (prefix {prefix!r}, role "
            f"{None if role is None else role.pattern!r}, subtree {subtree!r}); "
            "skipped rather than passing over an empty set"
        )
    return narrowed_post, narrowed_pre


# --- what a round must re-assert, and what a previous round already settled -----------
#
# OP-03 (`…-0957-delivery-authoring-waste.md`): the report-corpus contracts re-assert
# over the whole immutable corpus on every staged-report gate, to validate the one
# report a round adds. Measured at `383e13d`: `tracked_report_corpus(TIER_RULE_COMMIT)`
# returns 176 post-rule subjects and the payload replay sweep another 23, while the
# round that produced them added 2 reports. A committed report is immutable, so its
# bytes cannot have changed since it passed; the target blob a probe row replays
# against is pinned to that report's own commit and cannot have changed either.
#
# What *can* change is the rule and its parser, and both live in this repository. So
# the sweep is not waste — it is priced per round and useful per rule change. The gate
# below prices it correctly by inverting that: assert per subject over the reports
# added since the rule last changed, and re-assert over the **whole** corpus in the
# round that changes the rule, which is the only round in which re-reading an immutable
# subject can find anything.
#
# Two properties keep this from being a cheap sweep that detects nothing.
#
#   floors      `POST_RULE_REPORT_FLOOR`, `POST_RULE_TIER_ROW_FLOOR` and every
#               pre-rule floor keep reading the **ungated** corpus. They are the
#               parser-drift alarm — the sweep's real product — and moving them onto a
#               set that shrinks to the reports one round added would make them
#               trivially satisfiable, which CLAUDE.md already records as a way to
#               defang a guard. Building the ungated corpus is what the floors cost;
#               measured at 0.03 s of parsing on top of a corpus read the module's
#               other sweeps share, against 11 s of per-subject Git replay the gate
#               removes.
#   full sweep  The boundary only advances when the rule module changes, so a report
#               that somehow escaped its own round's staged-report gate is re-read at
#               the next rule change rather than never. Measured over this history: 68
#               of 1051 commits touch `RULE_MODULE_PATHS`, 13 of the newest 120 — so
#               the whole corpus is still swept regularly, just not to validate a
#               subject that already passed under the same parser.
#
# Everything here fails **open into the full sweep**: an unresolvable boundary, a
# missing work tree, a dirty rule module, or a Git call that cannot answer all return
# `None` and every subject is asserted. A gate that cannot prove a subject is settled
# never claims it.
RULE_MODULE_PATHS = (
    # The rule and its parser.
    "tests/test_report_content_contract.py",
    # `contains_vendor_model`, the template markers, and the tracked-record readers the
    # predicates above are built from.
    "tests/contract_support.py",
    # The CommonMark entry point every identity parser in this repository consumes; a
    # change to `_visible_lines` moves what `reader_visible_markdown` sees.
    "references/finding_guard.py",
)


def rule_module_boundary(*, root: Path = ROOT) -> str | None:
    """The commit at which the current rule module last changed, or ``None``.

    ``None`` means "assert over everything" and is returned for every state in which
    the answer is not provably a settled boundary: a rule-module path that differs from
    `HEAD` in the index or the work tree (this round is changing the rule, which is
    exactly the case the full sweep exists for), a Git call that cannot answer, or a
    tree where those paths have no adding commit at all — a disposable fixture
    repository, which therefore always gets the full sweep.
    """
    dirty = git_output(
        "status", "--porcelain", "-z", "--", *RULE_MODULE_PATHS, root=root
    )
    if dirty is None or dirty.strip("\0").strip():
        return None
    latest = git_output(
        "log", "-1", "--format=%H", "HEAD", "--", *RULE_MODULE_PATHS, root=root
    )
    if latest is None or not COMMIT_HASH.match(latest.strip()):
        return None
    return latest.strip()


def settled_report_paths(
    *, subtree: str = "docs/impl-guides", root: Path = ROOT
) -> frozenset[str] | None:
    """Reports a full sweep already validated under the current rule, or ``None``.

    A report whose adding commit is the rule-module boundary or an ancestor of it was
    in the corpus the last rule-changing round swept whole. ``None`` is the fail-open
    answer described above and is never an empty set: "nothing is settled" and "the
    boundary is unknown" are different states and only the first may narrow anything.
    """
    boundary = rule_module_boundary(root=root)
    if boundary is None:
        return None
    added = paths_added_before(boundary, subtree=subtree, root=root)
    return None if added is None else frozenset(added)


def staged_subject_paths() -> frozenset[str] | None:
    """The staged subject the running gate bound, or ``None`` when none is bound.

    OP-01 (`…-0559-guards-that-look-alive.md`). ``None`` is the whole-tree answer and
    is never an empty set: "no subject is bound" and "the bound subject is empty" are
    different states, and only the first may leave a sweep reading the whole corpus.

    The value is refused rather than obeyed unless it is exactly the shape the
    dispatcher writes: a non-empty JSON array of relative, non-escaping POSIX paths.
    Anything else — malformed JSON, a bare string, an absolute path, a `..` segment,
    a Windows separator, an empty entry — raises here, so a gate launched with a
    hand-written environment fails closed instead of narrowing every sweep onto a
    subject nobody validated. This function cannot re-derive the dispatcher's own
    index validation, so it constrains the shape and says so; the dispatcher remains
    the authority that the paths were staged, tracked and non-foreign.
    """

    raw = os.environ.get(STAGED_SUBJECT_ENVIRONMENT, "").strip()
    if not raw:
        return None
    try:
        decoded = json.loads(raw)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            f"{STAGED_SUBJECT_ENVIRONMENT} is not JSON; the staged subject must be "
            "the JSON array the dispatcher writes"
        ) from error
    if (
        not isinstance(decoded, list)
        or not decoded
        or not all(isinstance(path, str) for path in decoded)
    ):
        raise RuntimeError(
            f"{STAGED_SUBJECT_ENVIRONMENT} must be a non-empty JSON array of "
            f"repository-relative paths; got {decoded!r}"
        )
    for path in decoded:
        parts = PurePosixPath(path).parts
        if (
            not path
            or path != path.strip()
            or "\\" in path
            or PurePosixPath(path).is_absolute()
            or ".." in parts
            or "." in parts
        ):
            raise RuntimeError(
                f"{STAGED_SUBJECT_ENVIRONMENT} names an unsafe subject {path!r}; the "
                "staged subject is a relative path inside the repository"
            )
    return frozenset(decoded)


def sweeping_the_whole_corpus() -> bool:
    """True when this run has a whole corpus to assert a floor over.

    A `corpus-sweep` runs in both gates over two subjects, and its ungated floors —
    `POST_RULE_REPORT_FLOOR` and its siblings — are the parser-drift alarm, a property
    of the reader rather than of the staged artifact. They cannot be narrowed without
    becoming trivially satisfiable, and re-reading the whole 229-report corpus in the
    staged gate to check them would hand back the cost OP-01 is keeping. So they are
    asserted in the gate that has the corpus and skipped in the one that does not; the
    whole-tree gate runs every sweep whole on every push, so no floor is ever lost.
    """

    return staged_subject_paths() is None


def narrow_to_staged_subject[Subject](
    subjects: list[tuple[str, Subject]], staged: frozenset[str] | None
) -> list[tuple[str, Subject]]:
    """`subjects` restricted to the ones `staged` names, in order; ``None`` keeps all.

    The pure seam of OP-01's narrowing, shaped like `narrow_to_unsettled` beside it so
    both directions are testable without a fixture repository. Membership is by exact
    record, never by prefix: `…/a.md.bak` is not narrowed in by a staged `…/a.md`.

    An empty result is a real answer and never a silently green sweep — the caller in
    `tracked_report_corpus` turns it into a worded skip naming the staged paths and
    the subject class the sweep cannot speak about.
    """

    if staged is None:
        return list(subjects)
    return [(record, value) for record, value in subjects if record in staged]


def narrow_to_unsettled[Subject](
    subjects: list[tuple[str, Subject]], settled: frozenset[str] | None
) -> list[tuple[str, Subject]]:
    """`subjects` minus the ones `settled` names, in order; ``None`` keeps them all.

    The pure seam of the gate, so both directions are testable without a fixture
    repository: membership is by exact record, never by prefix, so a report the gate
    cannot name is kept rather than dropped.
    """
    if settled is None:
        return list(subjects)
    return [(record, value) for record, value in subjects if record not in settled]


def waiver_finding_reference(
    test: unittest.TestCase, record: str, finding: str
) -> tuple[str, str]:
    """Parse a waiver's `finding` value into `(finding_path, finding_id)` and assert the
    shape every downstream check in this module depends on: a `#`-id half that is not
    blank.

    IMPL-02 (`…-0528.md#IMPL-02`, source `…-0450.md#IV-02`): `finding.partition("#")` on
    a value carrying no `#` at all yields `finding_id == ""`, and `"" in text` is `True`
    for every file — so a waiver naming a report and no finding passed every downstream
    `assertIn(finding_id, source.read_text(...))` check vacuously. Three guards each
    inlined this exact partition — `NamedModelInReportsTests` (twice, once for
    `TIER_ROW_EXCEPTIONS` and once for `TIER_FIELD_EXCEPTIONS`),
    `ProbeResultsTableInImplementationReportsTests`, and
    `GoalTupleLabelsInImplementationReportsTests` — so the gap was one fix away from
    surviving into a fourth copy. Extracted here so the next copy of this guard inherits
    the fix rather than the gap.
    """
    finding_path, _, finding_id = finding.partition("#")
    test.assertTrue(
        finding_id.strip(),
        f"{record}: {finding!r} names no #-id — a waiver must name a finding",
    )
    return finding_path, finding_id


def declared_finding_rows(text: str, finding_id: str) -> list[str]:
    """`## Findings` table rows of `text` whose id cell is exactly `finding_id`.

    The heading is matched by prefix (`## Findings`, `## Findings (sorted by
    severity)`, `## Findings / Proposals` all qualify), the same tolerance
    `finding_guard.py`'s own corpus already needs — a report carrying no such heading
    at all yields no rows rather than raising, so the caller sees "0 rows", the same
    shape as any other non-match. Table-row identity (`^\\|\\s*<id>\\s*\\|`) within it,
    never substring or prefix.

    IMPL-20 (`…-0902.md#IV-01`): reads `GUARD._visible_lines(text)` rather than
    `text.splitlines()`, so a row that exists only inside a fenced code block or an
    HTML comment declares no identity — the same reader-visible representation every
    identity parser in `references/finding_guard.py` already consumes, rather than a
    second comment/fence stripper invented at this call site. `_visible_lines` drops
    quoted-region lines outright (it does not blank them), so `start`/`end` are
    computed from that same filtered list throughout — never mixed with an index taken
    from the raw text.
    """
    lines = GUARD._visible_lines(text)
    start = next(
        (i for i, line in enumerate(lines) if line.startswith("## Findings")), None
    )
    if start is None:
        return []
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    pattern = re.compile(rf"^\|\s*{re.escape(finding_id)}\s*\|")
    return [line for line in lines[start + 1 : end] if pattern.match(line)]


def assert_finding_identified_uniquely(
    test: unittest.TestCase, record: str, finding_path: str, finding_id: str
) -> str:
    """Assert `finding_id` identifies exactly one declared row of `finding_path`'s own
    `## Findings` table, and return the source report's text.

    IMPL-04 (`…-0723.md#IMPL-04`, source `…-0645.md#IV-02`): `IMPL-02` closed the
    blank-id half of the "unconstrained waiver field" class and left this half open —
    the four call sites each followed `waiver_finding_reference` with a plain
    `assertIn(finding_id, source.read_text(...))`, so an id that merely *prefixes* a
    real finding of the named report passed too. `#CR-3` against a report carrying
    `CR-30`…`CR-39` is the measured case: `"CR-3" in text` is `True` although `CR-3`
    names none of the report's 80 declared findings. Matched here the same two-sided way
    `TIER_ROW_EXCEPTIONS`'s own `row` field precedent already established (non-blank and
    a match against exactly one real row) — a companion every one of the four call sites
    now shares, so no fifth copy of this guard can silently regress back to substring
    matching.
    """
    source = ROOT / finding_path
    test.assertTrue(source.is_file(), f"{record}: {finding_path} does not exist")
    text = source.read_text(encoding="utf-8")
    rows = declared_finding_rows(text, finding_id)
    test.assertEqual(
        len(rows),
        1,
        f"{record}: {finding_id!r} identifies {len(rows)} row(s) of "
        f"{finding_path}'s `## Findings` table, not exactly one — a waiver must name "
        "one finding of the report it cites, not a prefix or substring of one",
    )
    return text


def field_bullet_block(text: str, opener_pattern: re.Pattern[str]) -> list[str] | None:
    """The whole report-metadata field `opener_pattern` opens, or None when absent.

    Read as a block because such a field *is* one: the delivery templates ask for a
    nested bullet list and one row per workstream is normal, so a line-at-a-time read
    sees only the lead-in. The block ends at the first non-blank line indented no
    further than the field's own bullet — the next sibling field, or the next heading.

    Parameterized rather than copied. `IMPL-11` needed the identical block read for the
    `Cost vector` field, and a duplicate parser is the root-cause class the worker
    protocol's Step 1 names first: the two copies would drift, and the field-shape bug
    fixed in one would survive in the other. `opener_pattern` must capture the bullet's
    indent as group 1.
    """
    lines = text.splitlines()
    for start, line in enumerate(lines):
        opener = opener_pattern.match(line)
        if opener is None:
            continue
        indent = len(opener.group(1))
        end = len(lines)
        for offset in range(start + 1, len(lines)):
            following = lines[offset]
            if not following.strip():
                continue
            if len(following) - len(following.lstrip()) <= indent:
                end = offset
                break
        return lines[start:end]
    return None


def tier_field_block(text: str) -> list[str] | None:
    """The whole `Reasoning tier applied` field, or None when the report carries none."""
    return field_bullet_block(text, TIER_FIELD_BULLET)


def tier_rows(block: list[str]) -> list[str]:
    """The field's rows, each joined with the wrapped lines under it and normalized.

    A row is a nested bullet. The field bullet's own lead-in text is deliberately not a
    row: where rows follow it, it introduces them rather than resolving anything — the
    2009 report states there how effort resolved for all nine agents and names no model,
    correctly, because every model is named in the rows below. Where a report writes the
    whole field as one paragraph or as a table there are no nested bullets, and the block
    itself is the single row.
    """
    rows: list[str] = []
    current: list[str] = []
    for line in block[1:]:
        nested = TIER_FIELD_ROW.match(line)
        if nested:
            if current:
                rows.append(" ".join(" ".join(current).split()))
            current = [nested.group(1)]
        elif current:
            current.append(line)
    if current:
        rows.append(" ".join(" ".join(current).split()))
    return rows or [" ".join(" ".join(block).split())]


def names_a_model(text: str) -> bool:
    """Whether `text` names a calibrated model using the shared boundary matcher."""
    return contains_vendor_model(text)


def resolves_a_tier(row: str) -> bool:
    """Whether `row` resolves a tier, as opposed to mentioning one.

    The three shapes are described where they are compiled. A row needs one of them; a
    row carrying none of them states nothing about what anything ran on, and the rule
    that a tier is resolved to a named model and a named effort has nothing to bind to.
    """
    return bool(
        TIER_NAME_RESOLVED.search(row)
        or WORKSTREAM_TIER_RESOLVED.search(row)
        or COORDINATE_BOUND_TO_VALUE.search(row)
        or COORDINATE_IDENTIFIED.search(row)
    )


def rows_resolving_a_tier(rows: list[str]) -> list[str]:
    return [row for row in rows if resolves_a_tier(row)]


def rows_naming_no_model(rows: list[str]) -> list[str]:
    """Rows that resolve a tier and name no model.

    The subject is the *pairing*. A tier resolves to two coordinates, so a row that has
    resolved either half has committed to resolving the model half as well, and a
    description of a lookup is not a name.
    """
    return [row for row in rows_resolving_a_tier(rows) if not names_a_model(row)]


# --- the executable readings for the post-rule subject observable ---------------------
#
# EFF-01 (`…-0957-delivery-authoring-waste-20260825-1418.md`): the expected effect
# recorded `tracked_report_corpus(TIER_RULE_COMMIT)` — the **ungated** corpus — as its
# `Read how`, while its `Observable` named "the post-rule subjects one rule asserts
# over". Those are two different sets by construction: `IMPL-05` of the previous round
# added the gate *on top of* the ungated corpus and deliberately left that corpus
# intact, because the two floors read it. Run verbatim the row therefore reported a
# regression that did not happen — the ungated counts rose from 837/176 to 842/178 with
# the corpus, while the delivered effect was 176 asserted subjects falling to 2.
#
# The repair is two readings, never one. The gated reading is the effect; the ungated
# counts and both floor values are the parser-drift alarm the sweep exists for, and the
# recommendation is explicit that they must stay visible. A single number that hid the
# floors would be a worse artifact than the defective row it replaces, so they are
# separate functions with separate published commands and a test that keeps them apart.
# `…-delivery-authoring-waste.md#OP-03` and its row are untouched.
POST_RULE_GATED_READING_COMMAND = (
    "python3 -c \"import sys; sys.path.insert(0, '.'); from "
    "tests.test_report_content_contract import post_rule_gated_reading; "
    'print(post_rule_gated_reading())"'
)
POST_RULE_FLOOR_READING_COMMAND = (
    "python3 -c \"import sys; sys.path.insert(0, '.'); from "
    "tests.test_report_content_contract import post_rule_floor_reading; "
    'print(post_rule_floor_reading())"'
)


@dataclass(frozen=True)
class TierFieldCorpus:
    """Carriers of the `Reasoning tier applied` field, with the corpus they came from.

    `post_reports` and `pre_reports` are the sizes of the *unfiltered* role corpus on
    each side. They are what distinguishes "the inventory went dark" from "no report
    carries the field any more" — two failures with two different repairs that read
    identically without them.
    """

    post: list[tuple[str, list[str]]]
    pre: list[tuple[str, list[str]]]
    post_reports: int
    pre_reports: int


def tier_field_reports(*, root: Path = ROOT) -> TierFieldCorpus | None:
    """Post-rule and pre-rule `Reasoning tier applied` carriers as `(path, rows)`.

    ``None`` when the corpus or the boundary cannot be derived. One derivation, shared
    by the sweep and by both readings below, so a reading can never drift into
    describing a subject set the assertion does not use — which is the whole of
    `EFF-01`.
    """
    corpus = tracked_report_corpus(TIER_RULE_COMMIT, root=root)
    if corpus is None:
        return None
    post: list[tuple[str, list[str]]] = []
    pre: list[tuple[str, list[str]]] = []
    for source, target in zip(corpus, (post, pre), strict=True):
        for record, text in source:
            block = tier_field_block(text)
            if block is not None:
                target.append((record, tier_rows(block)))
    return TierFieldCorpus(post, pre, len(corpus[0]), len(corpus[1]))


def post_rule_gated_reading(*, root: Path = ROOT) -> str:
    """`N of M` — subjects the sweep still asserts per subject, and the boundary.

    Composed exactly as the live assertion composes it,
    `narrow_to_unsettled(post, settled_report_paths())`, so the reading cannot report a
    set the rule does not use. It names the boundary because the number is meaningless
    without it: a round that changes the rule module has no boundary at all and asserts
    over everything, which is a full sweep rather than a regression.

    Run it with `POST_RULE_GATED_READING_COMMAND`. Read
    `post_rule_floor_reading()` beside it, never instead of it.
    """
    reports = tier_field_reports(root=root)
    if reports is None:
        return (
            "unavailable: no Git work tree, or "
            f"{TIER_RULE_COMMIT} does not resolve here"
        )
    post = reports.post
    boundary = rule_module_boundary(root=root)
    unsettled = narrow_to_unsettled(post, settled_report_paths(root=root))
    where = (
        f"boundary {boundary[:7]}"
        if boundary is not None
        else "no boundary — the rule module differs from HEAD, so the full sweep is "
        "in force"
    )
    return (
        f"{len(unsettled)} of {len(post)} post-rule field carrier(s) are asserted per "
        f"subject ({where})"
    )


def post_rule_floor_reading(*, root: Path = ROOT) -> str:
    """The ungated corpus counts and both floors — the parser-drift alarm, separately.

    Reported apart from the gated reading on purpose: the gated set shrinks to what one
    round added, so a floor moved onto it would be trivially satisfiable, and a reading
    that collapsed the two into one number would hide exactly the value that fires when
    a parser stops matching.

    Run it with `POST_RULE_FLOOR_READING_COMMAND`.
    """
    reports = tier_field_reports(root=root)
    if reports is None:
        return (
            "unavailable: no Git work tree, or "
            f"{TIER_RULE_COMMIT} does not resolve here"
        )
    post = reports.post
    rows = sum(len(rows_resolving_a_tier(carried)) for _record, carried in post)

    def against(measured: int, floor: int) -> str:
        return f"floor {floor}: {'holds' if measured >= floor else 'BREACHED'}"

    return (
        f"ungated post-rule corpus: {reports.post_reports} report(s), {len(post)} "
        f"field carrier(s) ({against(len(post), POST_RULE_REPORT_FLOOR)}), {rows} "
        f"resolving tier row(s) ({against(rows, POST_RULE_TIER_ROW_FLOOR)})"
    )


# --- promoted: broadly used across the whole file, not one topic ---------------


@functools.cache
def report_template_block(skill: Path, anchor: str) -> str:
    """The one fenced report template in ``skill`` carrying ``anchor``."""
    blocks = [block for block in markdown_blocks(skill) if anchor in block]
    if len(blocks) != 1:
        raise AssertionError(
            f"{skill}: expected one report template carrying {anchor!r}, got "
            f"{len(blocks)}"
        )
    return blocks[0]


def exact_h2_section_bounds(
    lines: Sequence[str], heading: str
) -> tuple[int, int] | None:
    """Bounds of one exact level-two section, or ``None`` unless it is unique."""
    starts = [index for index, line in enumerate(lines) if line == heading]
    if len(starts) != 1:
        return None
    start = starts[0]
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("## ")
        ),
        len(lines),
    )
    return start, end


def report_template_section(skill: Path, anchor: str, heading: str) -> str:
    """One exact level-two section from a fenced report template."""
    lines = report_template_block(skill, anchor).splitlines()
    bounds = exact_h2_section_bounds(lines, heading)
    if bounds is None:
        raise AssertionError(
            f"{skill}: expected one {heading!r} in its report template, got "
            f"{sum(line == heading for line in lines)}"
        )
    start, end = bounds
    return "\n".join(lines[start:end])


@dataclass(frozen=True)
class ReportTable:
    columns: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class MarkdownTableMatch:
    """One parser-recognized table and its absolute span in the visible lines."""

    start: int
    end: int
    table: ReportTable


@dataclass(frozen=True)
class ReaderVisibleMarkdown:
    """Guard-decided Markdown lines with quoted blocks retained as blank barriers."""

    visible: tuple[str, ...]
    quoted: frozenset[int]


@functools.lru_cache(maxsize=512)
def reader_visible_markdown(text: str) -> ReaderVisibleMarkdown:
    """One position-preserving reader source for every report-table consumer."""
    _source, visible, quoted = GUARD._reader_visible(text)
    return ReaderVisibleMarkdown(
        visible=tuple(visible),
        quoted=frozenset(quoted),
    )


def markdown_table_cells(row: str) -> tuple[str, ...]:
    """Raw logical cells using markdown-it's splitter without losing ``\\|``."""
    marker = "\0"
    while marker in row:
        marker += "\0"
    protected = row.replace(r"\|", marker)
    cells = escapedSplit(protected.strip())
    if cells and not cells[0]:
        cells.pop(0)
    if cells and not cells[-1]:
        cells.pop()
    return tuple(cell.replace(marker, r"\|").strip() for cell in cells)


def markdown_table_matches(
    document: ReaderVisibleMarkdown, section_start: int, section_end: int
) -> tuple[MarkdownTableMatch, ...]:
    """Every top-level Markdown table in one exact section.

    The table block rule is the recognizer: it admits optional outer pipes and one to
    three leading spaces, rejects code indentation and prose without a delimiter, and
    supplies the exact consumed row span. Raw source rows are split separately with
    that rule's own splitter so short/extra cells are not hidden by renderer padding or
    truncation and entity spellings remain available to payload/path decoders.
    """
    section_lines = document.visible[section_start + 1 : section_end]
    tokens = TABLE_MARKDOWN.parse("\n".join(section_lines))
    blockquote_depth = 0
    matches: list[MarkdownTableMatch] = []
    for token in tokens:
        if token.type == "blockquote_open":
            blockquote_depth += 1
            continue
        if token.type == "blockquote_close":
            blockquote_depth -= 1
            continue
        if (
            token.type != "table_open"
            or token.level != 0
            or blockquote_depth
            or token.map is None
        ):
            continue
        relative_start, relative_end = token.map
        if relative_start + 1 >= relative_end:
            continue
        start = section_start + 1 + relative_start
        end = section_start + 1 + relative_end
        table_lines = document.visible[start:end]
        matches.append(
            MarkdownTableMatch(
                start=start,
                end=end,
                table=ReportTable(
                    columns=markdown_table_cells(table_lines[0]),
                    rows=tuple(markdown_table_cells(row) for row in table_lines[2:]),
                ),
            )
        )
    return tuple(matches)


def markdown_table_match(
    document: ReaderVisibleMarkdown, section_start: int, section_end: int
) -> MarkdownTableMatch | None:
    """The sole top-level Markdown table in one exact section, else ``None``."""
    matches = markdown_table_matches(document, section_start, section_end)
    return matches[0] if len(matches) == 1 else None


@functools.lru_cache(maxsize=1024)
def report_table_match(
    text: str, heading: str
) -> tuple[ReaderVisibleMarkdown, int, int, MarkdownTableMatch] | None:
    """One exact report section and its sole parser-recognized table."""
    document = reader_visible_markdown(text)
    bounds = exact_h2_section_bounds(document.visible, heading)
    if bounds is None:
        return None
    start, end = bounds
    match = markdown_table_match(document, start, end)
    if match is None:
        return None
    return document, start, end, match


def _pipe_outside_inline_code_or_escape(line: str) -> bool:
    r"""Whether ``line`` has a raw table pipe, excluding code spans and ``\|``."""
    index = 0
    while index < len(line):
        if line[index] == "`":
            fence_end = index + 1
            while fence_end < len(line) and line[fence_end] == "`":
                fence_end += 1
            fence = line[index:fence_end]
            search = fence_end
            closing = -1
            while (candidate := line.find(fence, search)) != -1:
                after = candidate + len(fence)
                if (candidate == 0 or line[candidate - 1] != "`") and (
                    after == len(line) or line[after] != "`"
                ):
                    closing = after
                    break
                search = after
            if closing != -1:
                index = closing
                continue
            index = fence_end
            continue
        if line[index] == "|" and (index == 0 or line[index - 1] != "\\"):
            return True
        index += 1
    return False


def detached_table_row_cells(line: str) -> tuple[str, ...] | None:
    """Raw cells for a 0–3-space detached row fragment, not ordinary prose."""
    if not re.fullmatch(r" {0,3}\S(?:.*\S)?[ \t]*", line):
        return None
    if not _pipe_outside_inline_code_or_escape(line):
        return None
    return markdown_table_cells(line)


def has_detached_table_fragment(
    document: ReaderVisibleMarkdown,
    match: MarkdownTableMatch,
    section_end: int,
) -> bool:
    """Whether any unconsumed visible line is a row-shaped table fragment."""
    return any(
        index not in document.quoted and detached_table_row_cells(line) is not None
        for index, line in enumerate(
            document.visible[match.end : section_end], start=match.end
        )
    )


def validated_report_table(match: MarkdownTableMatch | None) -> ReportTable | None:
    """A parser-recognized table whose raw cells retain exact valid cardinality."""
    if match is None:
        return None
    table = match.table
    if not table.columns or any(
        rendered_table_cell_is_blank(cell) for cell in table.columns
    ):
        return None
    if any(
        len(row) != len(table.columns)
        or any(rendered_table_cell_is_blank(cell) for cell in row)
        for row in table.rows
    ):
        return None
    return table


def _inline_reader_text(children: list[Any], *, include_code: bool) -> str:
    """Rendered inline text, with code admitted only for structural cell content."""
    parts: list[str] = []
    for child in children:
        if child.type == "text" or (include_code and child.type == "code_inline"):
            parts.append(child.content)
        elif child.type in ("softbreak", "hardbreak"):
            parts.append("\n")
        elif child.type == "image":
            parts.append(
                _inline_reader_text(child.children or [], include_code=include_code)
            )
    return "".join(parts)


IMPLEMENTATION_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")


VERIFICATION_TEMPLATE_ANCHOR = "# Implementation Verification Report"


def rendered_table_cell_is_blank(cell: str) -> bool:
    """Whether one inline-rendered cell contains only whitespace/format characters.

    Markdown-it performs exactly one context-aware entity decode: entities in prose
    render once, while code-span entities stay literal. The raw cell remains in
    ``ReportTable`` for the payload/path decoders.
    """
    rendered = "".join(
        _inline_reader_text(token.children or [], include_code=True)
        for token in GUARD._COMMONMARK.parseInline(cell)
        if token.type == "inline"
    )
    return all(
        character.isspace() or unicodedata.category(character) == "Cf"
        for character in rendered
    )


def report_section_table(text: str, heading: str) -> ReportTable | None:
    """A live exact heading followed by one readable Markdown table, or ``None``.

    Reader-invisible code fences, comments, and quotations are discarded through the
    lifecycle parser before headings are considered.  A prose mention, a later table,
    a header without its delimiter, or an incomplete row is therefore not a section in
    the mandated form. Header plus delimiter may carry no data rows; any present data
    row must have one nonblank value per mandatory column. Each producer decides whether
    the zero-row form is legal.
    """
    section = report_table_match(text, heading)
    if section is None:
        return None
    document, _start, end, match = section
    if has_detached_table_fragment(document, match, end):
        return None
    return validated_report_table(match)


@functools.cache
def mandated_report_columns(skill: Path, anchor: str, heading: str) -> tuple[str, ...]:
    section = report_template_section(skill, anchor, heading)
    table = report_section_table(section, heading)
    if table is None:
        raise AssertionError(
            f"{skill}: {heading} has no readable required table in its report template"
        )
    return table.columns


def _test_git(root: Path, *args: str) -> str:
    """Run Git in a disposable test repository with deterministic identity."""
    done = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_AUTHOR_NAME": "Report Contract Test",
            "GIT_AUTHOR_EMAIL": "report-contract@example.invalid",
            "GIT_COMMITTER_NAME": "Report Contract Test",
            "GIT_COMMITTER_EMAIL": "report-contract@example.invalid",
        },
    )
    return done.stdout.strip()


def _init_test_git_repository(root: Path) -> str:
    _test_git(root, "init", "-q")
    (root / "README.md").write_text("fixture\n", encoding="utf-8")
    _test_git(root, "add", "README.md")
    _test_git(root, "commit", "-q", "-m", "fixture")
    return _test_git(root, "rev-parse", "HEAD")


COST_VECTOR_RULE_COMMIT = (
    # OP-03 (`…-1336-round-10-boundary-package.md`): moved forward from `2e5e687`
    # past the two 2026-09-04 reports the staged-role gate's own corpus-sweep
    # migration (`4796eeb`) left red (`test_every_post_boundary_report_states_its_
    # prompt_context_number` on `…-v6-…-impl-report-20260904-0152.md`,
    # `test_the_recorded_exception_still_names_a_live_defect` behind it) —
    # committed the same night, hours before that migration wired this reader
    # into `CORPUS_SWEEP_SCOPE`.
    "92ec746abbd7912ca9aa45e6875e98bf53686d78"  # 2026-09-04 23:53
)


COST_VECTOR_FIELD_BULLET = re.compile(r"^(\s*)-\s+\*\*Cost vector:?\*\*", re.IGNORECASE)


COST_REPORT_ROLE_NAME = re.compile(
    r"-(?:impl-report|verify-report)-\d{8}-\d{4}\.md$"
    r"|(?:\A|/)outcome-review-.+-\d{8}-\d{4}\.md$"
)


D2_FIXTURE_PREFIX = "docs/impl-guides/d2-fixtures/"


PROMPT_CONTEXT_DIMENSION = re.compile(r"prompt\s*/\s*context\s+bytes?", re.IGNORECASE)


CONTEXT_BYTE_VALUE = re.compile(r"\d[\d,._]*\s*(?:B\b|bytes?\b)", re.IGNORECASE)


NO_MANDATORY_FAMILY = re.compile(r"\bno\s+mandatory\b", re.IGNORECASE)


def cost_vector_field(text: str) -> str | None:
    """`text`'s whole `Cost vector` field, flattened and stripped of emphasis markup.

    None when the report carries no such field bullet — which is how a report that only
    *quotes* the field inside a table cell falls out of the subject set.
    """
    block = field_bullet_block(text, COST_VECTOR_FIELD_BULLET)
    if block is None:
        return None
    return " ".join(re.sub(r"[*_]", "", " ".join(block)).split())


def cost_vector_defect(field: str) -> str | None:
    """Why `field` fails to state its prompt/context number, or None when it states it.

    The discharge is looked for from the dimension onward rather than anywhere in the
    field, so a byte figure quoted for some other purpose earlier in the row cannot
    satisfy a dimension stated later and left open.
    """
    dimension = PROMPT_CONTEXT_DIMENSION.search(field)
    if dimension is None:
        return "names no prompt/context byte dimension at all"
    discharge = field[dimension.start() :]
    if CONTEXT_BYTE_VALUE.search(discharge) or NO_MANDATORY_FAMILY.search(discharge):
        return None
    return (
        "names the prompt/context byte dimension and states no value for it — a local "
        "count is discharged by its number, never by naming the file that holds it"
    )


def cost_vector_reading(*, root: Path = ROOT) -> str:
    """`N of M` — post-boundary `Cost vector` carriers stating no byte number.

    `M` counts **carriers**, not files: a report that only quotes the dimension carries
    no field bullet and is not a subject, which is the self-contamination the recorded
    substring sweep could not avoid. An underivable corpus reports `unavailable` and
    never a zero — "nothing was counted" and "nothing was defective" are the two states
    this reading exists to keep apart, and the recorded recipe conflated them.

    Run it with `COST_VECTOR_READING_COMMAND`.
    """
    corpus = tracked_report_corpus(
        COST_VECTOR_RULE_COMMIT,
        prefix="docs/",
        role=COST_REPORT_ROLE_NAME,
        subtree="docs",
        root=root,
    )
    if corpus is None:
        return (
            "unavailable: no Git work tree, or "
            f"{COST_VECTOR_RULE_COMMIT} does not resolve here"
        )
    carriers: list[tuple[str, str]] = []
    for record, text in corpus[0]:
        if record.startswith(D2_FIXTURE_PREFIX):
            continue
        field = cost_vector_field(text)
        if field is not None:
            carriers.append((record, field))
    defective = [record for record, field in carriers if cost_vector_defect(field)]
    named = f": {', '.join(defective)}" if defective else ""
    return (
        f"{len(defective)} of {len(carriers)} post-boundary `Cost vector` carrier(s) "
        f"state no prompt/context byte number{named}"
    )


class VendorModelMatcherTests(unittest.TestCase):
    """LCR-07: model evidence and planner neutrality share one token-safe matcher."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_sol_is_named_but_the_same_substring_in_resolve_is_not(self) -> None:
        self.assertTrue(names_a_model("tier `high` -> **Sol** at `ultra`"))
        self.assertFalse(names_a_model("tier `high` -> resolve the live setting"))
        self.assertFalse(names_a_model("console output contains no model name"))


class WaiverFindingReferenceShapeTests(unittest.TestCase):
    """IMPL-02 (`…-0528.md#IMPL-02`, source `…-0450.md#IV-02`) and IMPL-04
    (`…-0723.md#IMPL-04`, source `…-0645.md#IV-02`): the shared waiver-shape helpers
    every waiver loop in this module now calls, tested directly against every half of
    their contract — a blank id (`waiver_finding_reference` alone), a well-formed shape,
    and an id that resolves to no exact finding of the named report
    (`assert_finding_identified_uniquely`, added by IMPL-04)."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_finding_with_no_hash_id_is_rejected_and_a_well_formed_one_is_accepted(
        self,
    ) -> None:
        with (
            self.subTest(finding="no #-id at all"),
            self.assertRaises(AssertionError),
        ):
            waiver_finding_reference(
                self, "record", "docs/audits/code-review-report-v11.md"
            )
        with self.subTest(finding="well-formed report#id reference"):
            finding_path, finding_id = waiver_finding_reference(
                self, "record", "docs/audits/code-review-report-v11.md#CR-999"
            )
            self.assertEqual(finding_path, "docs/audits/code-review-report-v11.md")
            self.assertEqual(finding_id, "CR-999")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_prefix_of_a_real_finding_identifies_none_and_a_real_one_identifies_one(
        self,
    ) -> None:
        # IMPL-04: `code-review-report-v11.md` carries `CR-30`…`CR-39`, so `CR-3` is not
        # one of its 80 declared findings — it zero-pads to `CR-03` — and used to pass
        # every downstream `assertIn(finding_id, source.read_text(...))` check anyway,
        # because `"CR-3" in text` is `True`. This is the measured case from `IV-02`.
        with self.subTest(finding="#CR-3, a prefix of CR-30..CR-39, not a real id"):
            finding_path, finding_id = waiver_finding_reference(
                self, "record", "docs/audits/code-review-report-v11.md#CR-3"
            )
            with self.assertRaises(AssertionError):
                assert_finding_identified_uniquely(
                    self, "record", finding_path, finding_id
                )
        with self.subTest(finding="#CR-02, a real, exactly-one-row id"):
            finding_path, finding_id = waiver_finding_reference(
                self, "record", "docs/audits/code-review-report-v11.md#CR-02"
            )
            text = assert_finding_identified_uniquely(
                self, "record", finding_path, finding_id
            )
            self.assertIn("CR-02", text)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_quoted_row_declares_no_identity_and_a_visible_one_still_does(
        self,
    ) -> None:
        # IMPL-20 (`…-0902.md#IV-01`): `declared_finding_rows` used to read
        # `text.splitlines()` raw, so a `## Findings` row inside a fenced code block or
        # an HTML comment still declared identity — a waiver could then cite a finding
        # the report never actually declares, and a row an author struck out by
        # commenting it out would still satisfy one. Both quoted shapes now return zero
        # rows; the identical row left plainly visible (no fence, no comment) still
        # returns exactly one, so the fix is scoped to quoting rather than blanket.
        fenced = "## Findings\n\n```markdown\n| OP-01 | x |\n```\n\n## Handoff\n"
        hidden = "## Findings\n\n<!--\n| OP-01 | x |\n-->\n\n## Handoff\n"
        control = "## Findings\n\n| OP-01 | x |\n\n## Handoff\n"
        with self.subTest(shape="fenced code block"):
            self.assertEqual(declared_finding_rows(fenced, "OP-01"), [])
        with self.subTest(shape="HTML comment"):
            self.assertEqual(declared_finding_rows(hidden, "OP-01"), [])
        with self.subTest(shape="plainly visible control"):
            rows = declared_finding_rows(control, "OP-01")
            self.assertEqual(len(rows), 1, rows)


class NamedModelInReportsTests(unittest.TestCase):
    """OP-02 (…-1033): the named-model rule, enforced against what a report says.

    See the module-level `TIER_ROW_EXCEPTIONS` section for the subject set, the boundary,
    the exception mechanism, and the three cases it deliberately does not call defects.
    """

    def reports(
        self,
    ) -> tuple[list[tuple[str, list[str]]], list[tuple[str, list[str]]]]:
        """Post-rule and pre-rule reports, each as `(path, rows)`.

        The derivation itself is `tier_field_reports`, shared with the two published
        readings so neither can describe a set this sweep does not assert over.
        """
        reports = tier_field_reports()
        if reports is None:
            self.skipTest(
                f"no Git work tree, or {TIER_RULE_COMMIT} does not resolve here; "
                "the pre-rule boundary cannot be derived"
            )
        return reports.post, reports.pre

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_names_the_model_its_tier_resolved_to(self) -> None:
        post, _ = self.reports()
        # Both floors read the **ungated** corpus, and both are asserted before the
        # per-subject loop below narrows to what this round has not already settled.
        # They are the parser-drift alarm the sweep exists for, so they must keep a
        # subject set that cannot shrink to the reports one round added — and counting
        # them up front preserves the original ordering property: a defect in one
        # report can never make a floor report a second, spurious failure about the
        # parser. In the staged gate `post` IS one report by construction, so the
        # floors belong to the gate that still has a corpus; `sweeping_the_whole_corpus`
        # owns that boundary.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(post),
                POST_RULE_REPORT_FLOOR,
                f"the sweep found {len(post)} post-rule report(s) carrying the field, "
                f"below the {POST_RULE_REPORT_FLOOR} measured — the field shape or the "
                "report naming convention has moved and this guard is reading nothing",
            )
            rows_read = sum(len(rows_resolving_a_tier(rows)) for _record, rows in post)
            self.assertGreaterEqual(
                rows_read,
                POST_RULE_TIER_ROW_FLOOR,
                f"only {rows_read} tier row(s) across {len(post)} report(s) resolve a "
                f"tier, below the {POST_RULE_TIER_ROW_FLOOR} measured — the row parser "
                "is matching less than it did and the check above is running on air",
            )
        for record, rows in narrow_to_unsettled(post, settled_report_paths()):
            row_waiver = TIER_ROW_EXCEPTIONS.get(record)
            field_waiver = TIER_FIELD_EXCEPTIONS.get(record)
            rendered_field = " ".join(rows)
            field_is_exactly_waived = (
                field_waiver is not None and rendered_field == field_waiver["field"]
            )
            with self.subTest(report=record):
                # The whole field names at least one model. This is the pre-rule shape
                # ("standard (Workstream A); no degradation") stated as a rule: such a
                # field resolves no effort anywhere, so the row check below passes over
                # it vacuously. Unwaivable on purpose — a committed report whose entire
                # tier field names no model needs an explicit *field* exception rather
                # than a row waiver. The one real historical instance is constrained
                # below by a complete-field equality and a canonical carry-forward
                # finding; no unlisted report gets this route.
                self.assertTrue(
                    names_a_model(rendered_field) or field_is_exactly_waived,
                    f"{record}: the `Reasoning tier applied` field names no model at "
                    "all; a tier resolves to a named model and a named effort",
                )
                for row in rows_naming_no_model(rows):
                    if field_is_exactly_waived:
                        continue
                    if row_waiver is not None and row.startswith(row_waiver["row"]):
                        continue
                    self.fail(
                        f"{record}: a `Reasoning tier applied` row resolves a tier "
                        "and names no model — a description of a lookup is not a name "
                        f"({row[:180]})"
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_recorded_exception_still_names_a_live_defect(self) -> None:
        # Probe the constant, not just the files: a waiver is only legitimate while the
        # artifact still justifies it, which is the property `stale_exemptions` enforces
        # for `TARGET_EXEMPTIONS`. Asserted as a bijection against the corpus rather than
        # iterated, because a loop over a constant passes every iteration it runs and so
        # stays green on an emptied constant — CLAUDE.md's fourth vacuous-guard instance.
        # Emptying `TIER_ROW_EXCEPTIONS` now fails here (the defect is in an immutable
        # report and can never stop being one), and a report that becomes compliant,
        # renamed, deleted or pre-rule fails here too.
        post, _ = self.reports()
        rows_by_report = dict(post)
        row_justified = {record for record, rows in post if rows_naming_no_model(rows)}
        field_justified = {
            record for record, rows in post if not names_a_model(" ".join(rows))
        }
        self.assertFalse(
            set(TIER_ROW_EXCEPTIONS) & set(TIER_FIELD_EXCEPTIONS),
            "a report must use either an exact row exception or an exact whole-field "
            "exception, never both",
        )
        self.assertEqual(
            sorted(set(TIER_ROW_EXCEPTIONS) - row_justified),
            [],
            "a recorded exception the corpus no longer justifies: its report is "
            "compliant, missing, renamed, or outside the post-rule subject set. Remove "
            "the TIER_ROW_EXCEPTIONS entry",
        )
        self.assertEqual(
            sorted(
                row_justified - set(TIER_ROW_EXCEPTIONS) - set(TIER_FIELD_EXCEPTIONS)
            ),
            [],
            "a committed report carries a defective tier row that no exception "
            "records; fix it before it is committed, or record it with the finding "
            "that carries it forward",
        )
        self.assertEqual(
            sorted(set(TIER_FIELD_EXCEPTIONS) - field_justified),
            [],
            "a recorded whole-field exception the corpus no longer justifies: its "
            "report names a model, is missing, renamed, or outside the post-rule "
            "subject set. Remove the TIER_FIELD_EXCEPTIONS entry",
        )
        self.assertEqual(
            sorted(field_justified - set(TIER_FIELD_EXCEPTIONS)),
            [],
            "a committed report's entire `Reasoning tier applied` field names no "
            "model and no exact field exception records the carry-forward defect",
        )
        for record, waiver in TIER_ROW_EXCEPTIONS.items():
            with self.subTest(report=record):
                # IV-03: `row` used to be checked only with `startswith`, which `""`
                # satisfies for every row (`IV-P8`, a green control). `row` is now
                # asserted non-blank, and a prefix of exactly one row of the report's
                # *whole* tier field — over all rows, not only the defective ones, so
                # a prefix that grows ambiguous as the report gains rows is caught
                # too, not only a prefix that starts out blank.
                self.assertTrue(
                    waiver["row"].strip(), f"{record}: blank waiver row prefix"
                )
                all_rows = rows_by_report[record]
                identified = [row for row in all_rows if row.startswith(waiver["row"])]
                self.assertEqual(
                    len(identified),
                    1,
                    f"{record}: {waiver['row']!r} is a prefix of {len(identified)} "
                    "rows of the field, not exactly one — a waiver must identify one "
                    "row unambiguously",
                )
                defective = rows_naming_no_model(all_rows)
                self.assertTrue(
                    any(row.startswith(waiver["row"]) for row in defective),
                    f"{record}: no defective row starts with {waiver['row']!r}; the "
                    "waiver names a row that is no longer the defect",
                )
                unwaived = [
                    row for row in defective if not row.startswith(waiver["row"])
                ]
                self.assertEqual(
                    unwaived,
                    [],
                    f"{record}: a defect outside the waived row — one entry waives one "
                    f"row, never a file ({unwaived})",
                )
                self.assertTrue(waiver["reason"].strip(), f"{record}: no reason given")
                finding_path, finding_id = waiver_finding_reference(
                    self, record, waiver["finding"]
                )
                assert_finding_identified_uniquely(
                    self, record, finding_path, finding_id
                )
        for record, waiver in TIER_FIELD_EXCEPTIONS.items():
            with self.subTest(report=record):
                self.assertEqual(
                    set(waiver),
                    {"field", "reason", "finding"},
                    f"{record}: whole-field exception has an unexpected shape",
                )
                self.assertTrue(
                    waiver["field"].strip(),
                    f"{record}: blank whole-field exception payload",
                )
                all_rows = rows_by_report[record]
                rendered_field = " ".join(all_rows)
                self.assertEqual(
                    rendered_field,
                    waiver["field"],
                    f"{record}: whole-field exception does not identify the complete "
                    "normalized `Reasoning tier applied` field exactly",
                )
                self.assertFalse(
                    names_a_model(rendered_field),
                    f"{record}: a whole-field exception names a model and is stale",
                )
                self.assertTrue(
                    rows_naming_no_model(all_rows),
                    f"{record}: whole-field exception has no defective resolved row",
                )
                self.assertTrue(waiver["reason"].strip(), f"{record}: no reason given")
                finding_path, finding_id = waiver_finding_reference(
                    self, record, waiver["finding"]
                )
                self.assertTrue(
                    finding_path.startswith("docs/audits/"),
                    f"{record}: {finding_path} is not a source finding report",
                )
                source_text = assert_finding_identified_uniquely(
                    self, record, finding_path, finding_id
                )
                self.assertIn(
                    f"`{waiver['finding']}`",
                    section_body(source_text, "## Expected effects"),
                    f"{record}: {waiver['finding']} has no carry-forward expected "
                    "effect in its source report",
                )
                self.assertIn(
                    finding_id,
                    section_body(source_text, "## Handoff"),
                    f"{record}: {waiver['finding']} is absent from its source "
                    "report Handoff scope",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_is_excluded_and_would_have_failed(self) -> None:
        # Non-vacuity and the boundary gate in one measurement, taken from real
        # artifacts rather than a fixture: this card may add no file under `docs/`, and
        # the pre-rule set is frozen by construction, so it is a stable control. Of the
        # 229 pre-rule reports, 11 name no model anywhere in the field, so the rule
        # above can fail, and gating it on the boundary is load-bearing rather than
        # decorative — ungated, this sweep would redden on 11 immutable reports with no
        # legal repair available.
        _, pre = self.reports()
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_REPORT_FLOOR,
            f"the pre-rule set holds {len(pre)} report(s), below the "
            f"{PRE_RULE_REPORT_FLOOR} measured; that set cannot shrink legally",
        )
        would_fail = [
            record for record, rows in pre if not names_a_model(" ".join(rows))
        ]
        self.assertGreaterEqual(
            len(would_fail),
            1,
            "no pre-rule report would fail the named-model rule, so neither the rule "
            "nor its boundary gate is doing anything measurable",
        )
        # OP-03 (`…-1336-round-10-boundary-package.md`): the rule still needs both
        # levels — at least one pre-rule report resolves no effort anywhere in its
        # field, so the row-level check passes over it in silence and only the
        # whole-field check can see it — but it no longer needs both levels for
        # *every* report. Moving `TIER_RULE_COMMIT` forward folded the reports
        # `TIER_ROW_EXCEPTIONS` and `TIER_FIELD_EXCEPTIONS` used to name, plus the
        # report the row-level rule itself now catches, into the pre-rule set, and
        # each of those also carries a defective row — visible to the row rule as
        # well as the field rule. `invisible_to_the_row_rule` is therefore a
        # non-empty subset of `would_fail`, not an equal set; the prior equality was
        # a property of the narrower 8-report pre-rule set, not of the rule.
        invisible_to_the_row_rule = [
            record
            for record, rows in pre
            if not names_a_model(" ".join(rows)) and not rows_naming_no_model(rows)
        ]
        self.assertLessEqual(
            set(invisible_to_the_row_rule),
            set(would_fail),
            "a report invisible to the row rule must also be a whole-field failure",
        )
        self.assertGreaterEqual(
            len(invisible_to_the_row_rule),
            1,
            "no pre-rule report is caught by the whole-field check alone, so the "
            "row-level check alone would already see everything the rule needs to "
            "and the second level is redundant",
        )

    def measured_row(self, record: str, prefix: str) -> str:
        """The one row of `record`'s tier field that starts with `prefix`."""
        path = ROOT / record
        if not path.is_file():
            self.skipTest(f"{record} is not present in this checkout")
        block = tier_field_block(path.read_text(encoding="utf-8"))
        if block is None:
            self.fail(f"{record} carries no `Reasoning tier applied` field")
        matched = [row for row in tier_rows(block) if row.startswith(prefix)]
        self.assertEqual(
            len(matched),
            1,
            f"{record}: {prefix!r} names {len(matched)} rows, not one; the fixture no "
            "longer identifies the row it was written against",
        )
        return matched[0]

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_summary_bullet_that_resolves_nothing_is_not_a_tier_row(self) -> None:
        # `IV-01`: this bullet is what reddened the suite at `7bb8581`. It is a summary,
        # not a defective tier row, and its report is committed and immutable — so the
        # repair is the predicate and never a waiver, which would record a defect that is
        # not one. The keyword assertion is what stops this fixture from being vacuous:
        # the row does say "effort", in the artifact, while resolving nothing.
        record, prefix = SUMMARY_BULLET_ROW
        row = self.measured_row(record, prefix)
        self.assertRegex(
            row,
            r"\beffort\b",
            "the fixture no longer contains the retired trigger, so it can no longer "
            "show that a mention is not a resolution",
        )
        self.assertFalse(
            resolves_a_tier(row),
            f"{record}: a bullet that degrades no tier and resolves no card is read as "
            f"a tier resolution ({row[:180]})",
        )
        self.assertEqual(rows_naming_no_model([row]), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_row_naming_the_model_only_by_description_is_caught(self) -> None:
        # The defect the rule was built for, read out of the report the waiver names:
        # it identifies the model half and answers with a description of a lookup. If
        # the predicate ever stops seeing it, `TIER_ROW_EXCEPTIONS` goes vacuous and the
        # corpus sweep above quietly stops having a subject.
        record, prefix = DESCRIBED_MODEL_ROW
        row = self.measured_row(record, prefix)
        self.assertFalse(
            names_a_model(row), f"{record}: the fixture row now names a model"
        )
        self.assertEqual(
            rows_naming_no_model([row]),
            [row],
            f"{record}: the row that OP-02 measured is no longer caught",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_row_that_calls_the_effort_half_something_else_is_still_caught(
        self,
    ) -> None:
        # `IV-02`'s false negative, constructed the way the verification constructed it:
        # the same defective row with one English word swapped. The old trigger was that
        # word, so the swap alone bought the row a pass; a predicate about resolution
        # cannot be talked out of it, because the model half is its own trigger.
        record, prefix = DESCRIBED_MODEL_ROW
        row = self.measured_row(record, prefix)
        renamed = row.replace("effort", "setting")
        self.assertNotEqual(renamed, row, "the swap changed nothing in this row")
        self.assertNotRegex(
            renamed,
            r"\beffort\b",
            "the swapped row still carries the retired trigger, so it cannot show that "
            "the predicate no longer depends on it",
        )
        self.assertEqual(
            rows_naming_no_model([renamed]),
            [renamed],
            "a row that describes its model and renames its effort coordinate escapes",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_field_parser_reads_resolution_row_by_row(self) -> None:
        # Both directions through the real pipeline rather than against the regexes: a
        # compliant row, the renamed defect, and a closing summary that mentions the
        # retired trigger. Exactly one of the three is a defect.
        field = (
            "- **Reasoning tier applied:**\n"
            "  - **Workstream A** (IMPL-1) — tier `high` → **Opus 5** at effort\n"
            "    **`xhigh`**, per-agent.\n"
            "  - **Integration** — **the model this session runs on**, at the live\n"
            "    **setting** the operator stated when asked: **`ultracode`**.\n"
            "  - No tier degraded, no card resolved off-table, so no uplift is owed;\n"
            "    `Workflow` resolves effort per agent.\n"
            "- **Agent bases:** as reported.\n"
        )
        block = tier_field_block(field)
        if block is None:
            self.fail("the constructed field is not read as a field at all")
        rows = tier_rows(block)
        self.assertEqual(
            len(rows), 3, f"the field parsed into {len(rows)} rows: {rows}"
        )
        defective = rows_naming_no_model(rows)
        self.assertEqual(
            len(defective),
            1,
            "the row rule reads a number of defects other than the one planted here: "
            f"{defective}",
        )
        self.assertTrue(
            defective[0].startswith("**Integration**"),
            f"the defect it read is not the described-model row ({defective[0][:120]})",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_resolution_is_read_from_the_shape_and_not_from_a_keyword(self) -> None:
        # One assertion per shape, written out rather than iterated over a constant —
        # there is no table here that emptying would silence. No positive row carries
        # the retired keyword and every negative row carries a tier name or a coordinate
        # word, so neither direction can pass by accident.
        self.assertTrue(resolves_a_tier("**A** — tier `standard` → **Sonnet 5**."))
        self.assertTrue(resolves_a_tier("**B** — the `high` tier, first-listed."))
        self.assertTrue(resolves_a_tier("*Round 2* — `economy` → **Haiku 4.5**."))
        self.assertTrue(
            resolves_a_tier(
                "Workstream A: high. No execution record independently names a model."
            )
        )
        self.assertTrue(
            resolves_a_tier("| B R1 | IMPL-1 | high | Opus 5 | per-agent |")
        )
        self.assertTrue(
            resolves_a_tier("*Integration* — model **Opus 5**, at **`max`**")
        )
        self.assertTrue(resolves_a_tier("*Integration* — **the model this run uses**."))
        self.assertFalse(resolves_a_tier("No tier degraded below `standard`'s row."))
        self.assertFalse(resolves_a_tier("No tier degraded for want of a model."))
        self.assertFalse(
            resolves_a_tier(
                "- **Reasoning tier applied:** standard (Workstream A); no degradation"
            )
        )
        self.assertFalse(
            resolves_a_tier("`Workflow` resolves effort per agent, never two tiers.")
        )
        self.assertFalse(resolves_a_tier("Workstream A is high priority."))
        self.assertFalse(resolves_a_tier("High priority for Workstream A."))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_structured_workstream_resolution_is_narrow_and_mutation_visible(
        self,
    ) -> None:
        """A factual workstream-tier row is a resolution, not generic priority prose."""

        target_row = "Workstream A: high. No execution record names a model."
        self.assertTrue(resolves_a_tier(target_row))
        self.assertEqual(rows_naming_no_model([target_row]), [target_row])
        self.assertFalse(resolves_a_tier("Workstream A is high priority."))
        self.assertFalse(resolves_a_tier("High priority for Workstream A."))

        # OP-03 (`…-1336-round-10-boundary-package.md`): this method's own mutation
        # half — blinding `WORKSTREAM_TIER_RESOLVED` and rerunning
        # `test_the_recorded_exception_still_names_a_live_defect` to prove the live
        # corpus would redden — depended entirely on `TIER_FIELD_EXCEPTIONS`'s own
        # per-entry validation of `CURRENT_IMMUTABLE_FIELD_REPORT`'s field, which
        # named exactly this row shape. That entry is gone (see `TIER_ROW_EXCEPTIONS`
        # above): moving `TIER_RULE_COMMIT` forward made its report pre-rule.
        # Emptying `WORKSTREAM_TIER_RESOLVED` now reddens nothing in the live corpus
        # or the (empty) exception maps, so the mutation half is removed rather than
        # kept as a vacuous, always-passing assertion; the parser behaviour above is
        # still pinned directly, and blinding it here is checked against the fixture
        # row alone.
        original = WORKSTREAM_TIER_RESOLVED
        globals()["WORKSTREAM_TIER_RESOLVED"] = re.compile(r"$^")
        try:
            self.assertFalse(rows_naming_no_model([target_row]))
        finally:
            globals()["WORKSTREAM_TIER_RESOLVED"] = original


# --- IMPL-4 / `#OP-04` (round 29): review evidence bound to the reviewed diff ----------
#
# `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-04`: the four
# behavioural rules and the repository-relative comment lens were published and their
# placement tested, while no committed record proved that the real scan and the
# semantic judgments ran against the change under review. `tools/review_evidence.py`
# binds both to one exact Git diff, and this sweep requires that record on every
# applicable report emitted after the boundary below, recomputing it against this
# repository's own Git: a measurement removed while its rule prose stays, a source blob
# that moved, a record copied from another diff, or a truncated judgment each refuse by
# the tool's own named reason. Reports added at or before the boundary are immutable
# legacy and are never re-read for it.
#
# The boundary is the parked round-29 checkpoint — the last commit at which no report
# could carry the section, because the tool did not exist. A brand-new prospective rule
# has an empty post-rule set until its own round's reports land, and an empty set is a
# worded skip here, never a vacuous pass: the reader's honesty is proven by
# `DiffReviewEvidenceBindingTests` over a fixture repository instead of by a floor that
# would read `0` on the day the rule was written.
REVIEW_EVIDENCE_RULE_COMMIT = "2c8dbf64ae1bb2b6b8e8482ba8c4c12705187e51"
# Roles are classified by the artifact's own name shape, never by reading its content:
# implementation and verification reports under the guide root (`REPORT_ROLE_NAME`)
# and the two review reports the code-review skills save under the audit root.
REVIEW_REPORT_ROLE_NAME = re.compile(
    r"(?:code-review-report-v\d+|latest-changes-review-\d{8}-\d{4})\.md$"
)


def review_evidence_defects(text: str, *, root: Path = ROOT) -> list[str]:
    """`#OP-04`: the report's `## Diff review evidence` record, recomputed at ``root``.

    The defect is the tool's own refusal reason, so the sweep names the exact
    failure — no section, tampered or absent measurement, stale blob, copied diff,
    or a generic judgment — rather than a bare "no evidence".
    """
    try:
        review_evidence.validate_report(text, root)
    except review_evidence.ReviewEvidenceError as refused:
        return [str(refused)]
    return []


class DiffReviewEvidenceInReportsTests(unittest.TestCase):
    """`#OP-04`: every post-rule applicable report carries recomputable review evidence."""

    def _assert_corpus(
        self,
        corpus: tuple[list[tuple[str, str]], list[tuple[str, str]]] | None,
        label: str,
    ) -> None:
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {REVIEW_EVIDENCE_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post, _pre = corpus
        if sweeping_the_whole_corpus() and not post:
            self.skipTest(
                f"no {label} report has been added after "
                f"{REVIEW_EVIDENCE_RULE_COMMIT[:7]}; the rule is prospective and this "
                "sweep has no subject yet, which is a skip rather than a pass"
            )
        for record, text in narrow_to_unsettled(post, settled_report_paths()):
            with self.subTest(report=record):
                self.assertEqual(
                    review_evidence_defects(text),
                    [],
                    f"{record}: the report's `## Diff review evidence` record does "
                    "not recompute against this repository's Git",
                )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_implementation_or_verification_report_binds_its_review(
        self,
    ) -> None:
        self._assert_corpus(
            tracked_report_corpus(REVIEW_EVIDENCE_RULE_COMMIT),
            "implementation or verification",
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_review_report_binds_its_review(self) -> None:
        self._assert_corpus(
            tracked_report_corpus(
                REVIEW_EVIDENCE_RULE_COMMIT,
                prefix="docs/audits/",
                role=REVIEW_REPORT_ROLE_NAME,
                subtree="docs/audits",
            ),
            "code-review",
        )


class DiffReviewEvidenceBindingTests(unittest.TestCase):
    """The sweep's reader, proven over a fixture repository in every direction.

    A prospective rule's live post-rule set is empty on the day it lands, so the
    sweep above cannot yet demonstrate that its reader refuses anything. These
    controls drive the same `review_evidence_defects` the sweep calls over a
    disposable repository built by `tests.test_review_evidence`, so removing the
    recomputation, the section extraction, or the judgment checks reddens here by
    name whether or not the live corpus carries a subject.
    """

    def setUp(self) -> None:
        from tests.test_review_evidence import build_repository, valid_record

        self._tmp = tempfile.TemporaryDirectory(prefix="review-evidence-gate-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "repo"
        self.root.mkdir()
        self.base, self.head = build_repository(self.root)
        self.record = valid_record(self.root, self.base, self.head)

    def report(self, record: Mapping[str, Any]) -> str:
        fence = (
            "```json\n" + review_evidence.canonical_json(record).rstrip("\n") + "\n```"
        )
        return (
            "# Implementation Report — fixture\n\n## Summary\n"
            f"- **Result commit:** `{self.head}`\n\n## Diff review evidence\n\n"
            f"{fence}\n\n## Handoff\n- Next: none\n"
        )

    def mutated(self, **changes: Any) -> dict[str, Any]:
        record: dict[str, Any] = json.loads(json.dumps(self.record))
        record.update(changes)
        return record

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_bound_record_is_accepted_and_a_missing_section_is_refused(self) -> None:
        self.assertEqual(
            [], review_evidence_defects(self.report(self.record), root=self.root)
        )
        defects = review_evidence_defects(
            "# Report\n\n## Summary\n- x\n", root=self.root
        )
        self.assertEqual(1, len(defects), defects)
        self.assertIn("## Diff review evidence", defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_measurements_removed_while_rule_prose_stays_are_refused(self) -> None:
        stripped = self.mutated(measurement={"base": self.base, "head": self.head})
        defects = review_evidence_defects(self.report(stripped), root=self.root)
        self.assertEqual(1, len(defects), defects)
        self.assertIn("differs from the Git-backed", defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_moved_source_blob_is_refused(self) -> None:
        record = self.mutated()
        record["measurement"]["changed_source"][0]["head"]["sha256"] = "0" * 64
        defects = review_evidence_defects(self.report(record), root=self.root)
        self.assertEqual(1, len(defects), defects)
        self.assertIn("differs from the Git-backed", defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_record_copied_from_another_diff_is_refused(self) -> None:
        # The other diff is empty, so the copied measurement recomputes but the
        # judgments it was written for cite paths that range never changed.
        copied = self.mutated(
            measurement=review_evidence.measure(self.root, self.head, self.head)
        )
        defects = review_evidence_defects(self.report(copied), root=self.root)
        self.assertEqual(1, len(defects), defects)
        self.assertIn("grounded non-applicability", defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_truncated_judgment_is_refused(self) -> None:
        record = self.mutated()
        record["judgments"][3]["evidence"] = "ok"
        defects = review_evidence_defects(self.report(record), root=self.root)
        self.assertEqual(1, len(defects), defects)
        self.assertIn("grounded evidence", defects[0])


class StagedSubjectNarrowingTests(unittest.TestCase):
    """OP-01 (`…-0559-guards-that-look-alive.md`): a corpus sweep runs in the staged
    gate over the staged artifact alone — same rules, one subject.

    The order below is the order the argument runs in: the pure seam, the environment
    the gate binds it from, the fail-closed directions, and the two states in which
    narrowing must not happen at all — a fixture repository the outer subject cannot
    describe, and a subject outside the sweep's own class, which skips with a worded
    reason rather than passing over an empty set.
    """

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_seam_narrows_by_exact_record_and_keeps_everything_when_unbound(
        self,
    ) -> None:
        subjects = [
            ("docs/impl-guides/a.md", "first"),
            ("docs/impl-guides/a.md.bak", "second"),
        ]
        self.assertEqual(
            narrow_to_staged_subject(subjects, frozenset({"docs/impl-guides/a.md"})),
            [("docs/impl-guides/a.md", "first")],
        )
        # `None` is "no subject is bound" and keeps everything — the whole-tree answer.
        self.assertEqual(narrow_to_staged_subject(subjects, None), subjects)
        # A subject naming nothing in the list is an empty list, and the caller turns
        # that into a worded skip. It is never silently green here.
        self.assertEqual(
            narrow_to_staged_subject(subjects, frozenset({"docs/impl-guides/z.md"})),
            [],
        )
        self.assertEqual(
            narrow_to_staged_subject([], frozenset({"docs/impl-guides/a.md"})), []
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_bound_subject_is_read_from_the_environment_the_dispatcher_writes(
        self,
    ) -> None:
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop(STAGED_SUBJECT_ENVIRONMENT, None)
            self.assertIsNone(staged_subject_paths())
            self.assertTrue(sweeping_the_whole_corpus())
        bound = json.dumps(["docs/impl-guides/a.md", "docs/audits/b.md"])
        with patch.dict(os.environ, {STAGED_SUBJECT_ENVIRONMENT: bound}):
            self.assertEqual(
                staged_subject_paths(),
                frozenset({"docs/impl-guides/a.md", "docs/audits/b.md"}),
            )
            # The floors are the parser-drift alarm and belong to the gate that still
            # has a whole corpus to floor.
            self.assertFalse(sweeping_the_whole_corpus())

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_environment_the_dispatcher_did_not_write_is_refused_not_obeyed(
        self,
    ) -> None:
        for value in (
            "not json",
            '"docs/impl-guides/a.md"',
            "[]",
            "[1]",
            '["/etc/passwd"]',
            '["../outside.md"]',
            '["docs\\\\a.md"]',
            '[" docs/impl-guides/a.md"]',
            '[""]',
        ):
            with (
                self.subTest(value=value),
                patch.dict(os.environ, {STAGED_SUBJECT_ENVIRONMENT: value}),
                self.assertRaises(RuntimeError),
            ):
                staged_subject_paths()

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_fixture_repository_is_never_narrowed_by_the_outer_gates_subject(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            record = "docs/impl-guides/fixture-impl-report-20990101-0000.md"
            path = root / record
            path.parent.mkdir(parents=True)
            path.write_text("# Fixture\n", encoding="utf-8")
            _test_git(root, "add", record)
            bound = json.dumps(["docs/impl-guides/somewhere-else.md"])
            with patch.dict(os.environ, {STAGED_SUBJECT_ENVIRONMENT: bound}):
                try:
                    corpus = tracked_report_corpus(
                        head, role=IMPLEMENTATION_REPORT_ROLE, root=root
                    )
                except unittest.SkipTest as narrowed:
                    # A `skipTest` here would be silent — measured: dropping the
                    # `root == ROOT` guard turned eleven fixture-building checks into
                    # skips and no test failed. The skip is converted to a failure so
                    # that mutation reddens by name.
                    self.fail(
                        "a fixture repository was narrowed by the outer gate's "
                        f"staged subject: {narrowed}"
                    )
            self.assertIsNotNone(corpus)
            assert corpus is not None
            # The outer gate's subject describes this repository's index, never a
            # fixture's, so the fixture keeps every subject it had.
            self.assertEqual(corpus[0], [(record, "# Fixture\n")])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_this_repositorys_corpus_narrows_and_an_out_of_class_subject_skips(
        self,
    ) -> None:
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop(STAGED_SUBJECT_ENVIRONMENT, None)
            whole = tracked_report_corpus(TIER_RULE_COMMIT)
        if whole is None:
            self.skipTest(f"no Git work tree, or {TIER_RULE_COMMIT} does not resolve")
        post, _pre = whole
        if not post:
            self.skipTest("this repository has no post-rule report to narrow to")
        subject = post[0][0]
        with patch.dict(
            os.environ, {STAGED_SUBJECT_ENVIRONMENT: json.dumps([subject])}
        ):
            narrowed = tracked_report_corpus(TIER_RULE_COMMIT)
        self.assertIsNotNone(narrowed)
        assert narrowed is not None
        self.assertEqual(narrowed[0], [post[0]])
        self.assertEqual(narrowed[1], [])
        self.assertLess(len(narrowed[0]), len(post))

        # A subject this sweep's class cannot speak about is a worded skip naming the
        # path and the class, never a sweep that passes over an empty set.
        outside = json.dumps(["docs/audits/operator-findings-20990101-0000.md"])
        with (
            patch.dict(os.environ, {STAGED_SUBJECT_ENVIRONMENT: outside}),
            self.assertRaises(unittest.SkipTest) as raised,
        ):
            tracked_report_corpus(TIER_RULE_COMMIT)
        message = str(raised.exception)
        self.assertIn("docs/audits/operator-findings-20990101-0000.md", message)
        self.assertIn("docs/impl-guides/", message)


class SettledSubjectGateTests(unittest.TestCase):
    """IMPL-05 (`…-1006.md`, source `…-0957-delivery-authoring-waste.md#OP-03`): the
    corpus gate narrows what a round asserts per subject, and never what the floors
    read.

    The order of the four tests below is the order the argument runs in: the pure seam,
    the Git-derived boundary end to end in a fixture repository, the live invariant the
    gate claims about every subject it drops, and finally the property that makes the
    whole thing legitimate rather than merely cheap — a parser made to match nothing
    still fails a floor even when the gate has dropped **every** per-subject subject.
    """

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_seam_keeps_what_it_cannot_name_and_drops_only_exact_records(
        self,
    ) -> None:
        subjects = [("a.md", 1), ("b.md", 2), ("c.md", 3)]
        self.assertEqual(
            narrow_to_unsettled(subjects, frozenset({"a.md", "c.md"})), [("b.md", 2)]
        )
        # `None` is not an empty set: "the boundary is unknown" must keep every
        # subject, while "nothing is settled" happens to keep every subject too. Only
        # the first is a fail-open, and conflating them is how a gate silently stops
        # asserting.
        self.assertEqual(narrow_to_unsettled(subjects, None), subjects)
        self.assertEqual(narrow_to_unsettled(subjects, frozenset()), subjects)
        # Membership is exact, never by prefix or suffix: a settled `a.md` must not
        # take `docs/a.md` or `a.md.bak` with it.
        self.assertEqual(
            narrow_to_unsettled(
                [("docs/a.md", 1), ("a.md.bak", 2)], frozenset({"a.md"})
            ),
            [("docs/a.md", 1), ("a.md.bak", 2)],
        )
        self.assertEqual(narrow_to_unsettled([], frozenset({"a.md"})), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_changed_rule_module_restores_the_full_sweep(self) -> None:
        """The boundary end to end: an older report settles, a newer one does not, and
        touching the rule module puts both back in scope in the same run."""

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            early = "docs/impl-guides/early-impl-report-20260101-0000.md"
            late = "docs/impl-guides/late-impl-report-20260102-0000.md"
            (root / "docs" / "impl-guides").mkdir(parents=True)
            (root / early).write_text("early\n", encoding="utf-8")
            _test_git(root, "add", early)
            _test_git(root, "commit", "-q", "-m", "early report")
            for module in RULE_MODULE_PATHS:
                path = root / module
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("rule\n", encoding="utf-8")
            _test_git(root, "add", *RULE_MODULE_PATHS)
            _test_git(root, "commit", "-q", "-m", "the rule")
            boundary = _test_git(root, "rev-parse", "HEAD")
            (root / late).write_text("late\n", encoding="utf-8")
            _test_git(root, "add", late)
            _test_git(root, "commit", "-q", "-m", "late report")

            self.assertEqual(rule_module_boundary(root=root), boundary)
            subjects = [(early, "early"), (late, "late")]
            settled = settled_report_paths(root=root)
            self.assertEqual(settled, frozenset({early}))
            self.assertEqual(narrow_to_unsettled(subjects, settled), [(late, "late")])

            # The case the full sweep exists for, in both of its shapes: the rule
            # changed in the work tree, and the rule changed in the index.
            changed = root / RULE_MODULE_PATHS[0]
            changed.write_text("rule, differently\n", encoding="utf-8")
            self.assertIsNone(rule_module_boundary(root=root))
            self.assertIsNone(settled_report_paths(root=root))
            self.assertEqual(narrow_to_unsettled(subjects, None), subjects)
            _test_git(root, "add", RULE_MODULE_PATHS[0])
            self.assertIsNone(rule_module_boundary(root=root))

            # And it is the rule module's own content that moved it, not the act of
            # committing: restoring the exact bytes restores the same boundary.
            _test_git(root, "checkout", "HEAD", "--", RULE_MODULE_PATHS[0])
            self.assertEqual(rule_module_boundary(root=root), boundary)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_live_subject_the_gate_drops_was_in_the_tree_the_rule_last_swept(
        self,
    ) -> None:
        """The claim the gate makes about the real corpus, read per record out of the
        boundary commit's own tree.

        Deliberately a different Git derivation than the one the gate uses: the gate
        partitions by adding commit (`git log --diff-filter=A`, then ancestry), and
        this reads whether the record exists in the boundary commit's tree at all. A
        record present there was in the corpus the last rule-changing round swept
        whole; a record absent there has never been read under this parser and must
        still be asserted. Not a count — the corpus grows every round and the boundary
        moves whenever the rule module changes, so the only stable claim is this one.
        """
        boundary = rule_module_boundary()
        if boundary is None:
            self.skipTest(
                "the rule module differs from HEAD here, so the full sweep is in "
                "force and the gate drops nothing to check"
            )
        corpus = tracked_report_corpus(TIER_RULE_COMMIT)
        if corpus is None:
            self.skipTest("the Git report corpus is unavailable")
        post, _ = corpus
        settled = settled_report_paths()
        self.assertIsNotNone(settled)
        kept = {record for record, _text in narrow_to_unsettled(post, settled)}
        dropped = {record for record, _text in post} - kept
        self.assertTrue(
            dropped,
            "the gate dropped no subject at all, so this invariant is unmeasured; a "
            "boundary that resolves and settles nothing is not a history this "
            "repository can produce",
        )
        listed = git_bytes(
            "ls-tree", "-r", "-z", "--name-only", boundary, "--", "docs/impl-guides"
        )
        if listed is None:
            self.skipTest(f"the tree of {boundary} cannot be listed")
        at_boundary = {path.decode("utf-8") for path in listed.split(b"\0") if path}
        self.assertEqual(
            sorted(dropped - at_boundary),
            [],
            "a dropped subject is not in the tree the rule module last changed at, so "
            "no full sweep has ever read it under this parser",
        )
        self.assertEqual(
            sorted(kept & at_boundary),
            [],
            "a subject asserted every round was already in the tree the last full "
            "sweep read; the gate is not narrowing what it claims to",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_parser_matching_nothing_still_fails_a_floor_with_everything_gated(
        self,
    ) -> None:
        """The property that separates this from a cheap sweep that detects nothing.

        The gate is forced to its extreme — every post-rule subject settled, so the
        per-subject loop asserts over nothing at all — and then the run is measured
        three ways. Intact, it passes: that is what proves the floors read the ungated
        corpus, because floors moved onto the gated set would read zero here and fail.
        With the field parser blinded the report floor fires, and with the resolution
        predicates blinded the row floor fires — each on a subject set the gate has
        already emptied.
        """
        corpus = tracked_report_corpus(TIER_RULE_COMMIT)
        if corpus is None:
            self.skipTest("the Git report corpus is unavailable")
        post, _ = corpus
        everything = frozenset(record for record, _text in post)
        # An empty negative lookahead never matches. The field-bullet variant keeps a
        # group 1 because `field_bullet_block` reads the bullet's indent from it: a
        # groupless pattern raises out of the parser instead of letting it match
        # nothing, which would prove the harness broke rather than that a floor fired.
        blinded = re.compile(r"(?!)")
        blinded_with_indent = re.compile(r"()(?!)")
        original_gate = settled_report_paths
        cases: dict[str, tuple[dict[str, object], str | None]] = {
            "intact": ({}, None),
            "field parser blinded": (
                {"TIER_FIELD_BULLET": blinded_with_indent},
                f"below the {POST_RULE_REPORT_FLOOR} measured",
            ),
            "resolution predicates blinded": (
                {
                    "TIER_NAME_RESOLVED": blinded,
                    "WORKSTREAM_TIER_RESOLVED": blinded,
                    "COORDINATE_BOUND_TO_VALUE": blinded,
                    "COORDINATE_IDENTIFIED": blinded,
                },
                f"below the {POST_RULE_TIER_ROW_FLOOR} measured",
            ),
        }
        globals()["settled_report_paths"] = lambda **_kwargs: everything
        try:
            for label, (mutation, expected) in cases.items():
                with self.subTest(mutation=label):
                    restore = {name: globals()[name] for name in mutation}
                    globals().update(mutation)
                    try:
                        result = unittest.TestResult()
                        NamedModelInReportsTests(
                            "test_every_post_rule_report_names_the_model_"
                            "its_tier_resolved_to"
                        ).run(result)
                    finally:
                        globals().update(restore)
                    if expected is None:
                        self.assertTrue(
                            result.wasSuccessful(),
                            "gating every subject away made the sweep fail, so a "
                            "floor is reading the gated set instead of the corpus: "
                            f"{result.failures or result.errors}",
                        )
                        continue
                    self.assertFalse(
                        result.wasSuccessful(),
                        f"{label}: a blinded parser left the sweep green even though "
                        "the floors are supposed to read the whole corpus",
                    )
                    self.assertEqual(
                        result.errors,
                        [],
                        f"{label}: the mutation raised out of the parser instead of "
                        "making it match nothing, so no floor was measured",
                    )
                    self.assertIn(
                        expected,
                        "".join(message for _test, message in result.failures),
                        f"{label}: the sweep failed for some reason other than the "
                        "floor this mutation is supposed to trip",
                    )
        finally:
            globals()["settled_report_paths"] = original_gate


class PostRuleSubjectReadingTests(unittest.TestCase):
    """`IMPL-04`: the two readings re-emitted for `…-1418.md#EFF-01`, run as published.

    The gated reading is the effect; the floor reading is the parser-drift alarm. The
    tests below keep them two values, tie each to the derivation the live assertion
    uses, and drive the pair to the extreme the recorded row could not distinguish — a
    gate that has settled every subject, with a parser that has stopped matching.
    """

    def readings(self) -> TierFieldCorpus:
        reports = tier_field_reports()
        if reports is None:
            self.skipTest("the Git report corpus is unavailable")
        return reports

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_gated_reading_reports_the_set_the_assertion_narrows_to(self) -> None:
        reports = self.readings()
        unsettled = narrow_to_unsettled(reports.post, settled_report_paths())
        self.assertTrue(
            post_rule_gated_reading().startswith(
                f"{len(unsettled)} of {len(reports.post)} post-rule field carrier(s)"
            ),
            f"the gated reading is {post_rule_gated_reading()!r}, which is not the "
            f"{len(unsettled)} subject(s) the sweep asserts over",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_floor_reading_reports_the_ungated_counts_and_both_floors(self) -> None:
        reports = self.readings()
        rows = sum(len(rows_resolving_a_tier(carried)) for _r, carried in reports.post)
        reading = post_rule_floor_reading()
        for value in (
            f"{reports.post_reports} report(s)",
            f"{len(reports.post)} field carrier(s)",
            f"{rows} resolving tier row(s)",
            f"floor {POST_RULE_REPORT_FLOOR}",
            f"floor {POST_RULE_TIER_ROW_FLOOR}",
        ):
            with self.subTest(value=value):
                self.assertIn(value, reading)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_two_readings_are_two_values_and_are_never_collapsed(self) -> None:
        """The recommendation's explicit condition: the floors stay visible.

        A single number reporting the gated count alone would hide the alarm, and a
        single number reporting the ungated one is the defect `EFF-01` measured. So the
        gated reading states no floor, the floor reading states both, and the gated
        subject set is a subset of the ungated one.
        """
        reports = self.readings()
        gated = post_rule_gated_reading()
        floors = post_rule_floor_reading()
        self.assertNotEqual(gated, floors)
        self.assertNotIn("floor", gated)
        self.assertIn(f"floor {POST_RULE_REPORT_FLOOR}", floors)
        self.assertIn(f"floor {POST_RULE_TIER_ROW_FLOOR}", floors)
        self.assertLessEqual(
            len(narrow_to_unsettled(reports.post, settled_report_paths())),
            len(reports.post),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_blinded_parser_still_breaches_a_floor_with_every_subject_gated(
        self,
    ) -> None:
        """The gated reading falling to zero must not silence the alarm beside it.

        `SettledSubjectGateTests` proves this for the sweep; this proves it for the
        published readings, which is where a future `outcome-review` will look. The gate
        is forced to its extreme — every post-rule subject settled — and then each
        parser is blinded in turn: the gated reading reports `0 of N`, and the floor
        reading beside it reports `BREACHED` regardless.
        """
        reports = self.readings()
        everything = frozenset(record for record, _rows in reports.post)
        blinded = re.compile(r"(?!)")
        blinded_with_indent = re.compile(r"()(?!)")
        cases = {
            "field parser blinded": (
                {"TIER_FIELD_BULLET": blinded_with_indent},
                f"floor {POST_RULE_REPORT_FLOOR}: BREACHED",
            ),
            "resolution predicates blinded": (
                {
                    "TIER_NAME_RESOLVED": blinded,
                    "WORKSTREAM_TIER_RESOLVED": blinded,
                    "COORDINATE_BOUND_TO_VALUE": blinded,
                    "COORDINATE_IDENTIFIED": blinded,
                },
                f"floor {POST_RULE_TIER_ROW_FLOOR}: BREACHED",
            ),
        }
        original_gate = settled_report_paths
        globals()["settled_report_paths"] = lambda **_kwargs: everything
        try:
            self.assertTrue(post_rule_gated_reading().startswith("0 of "))
            for label, (mutation, expected) in cases.items():
                with self.subTest(mutation=label):
                    restore = {name: globals()[name] for name in mutation}
                    globals().update(mutation)
                    try:
                        floors = post_rule_floor_reading()
                        gated = post_rule_gated_reading()
                    finally:
                        globals().update(restore)
                    self.assertIn(expected, floors)
                    self.assertTrue(
                        gated.startswith("0 of "),
                        f"{label}: the gated reading was {gated!r}, so the extreme "
                        "this case is measured at was never reached",
                    )
        finally:
            globals()["settled_report_paths"] = original_gate

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_underivable_corpus_reads_unavailable_and_never_zero(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for reading in (
                post_rule_gated_reading(root=root),
                post_rule_floor_reading(root=root),
            ):
                with self.subTest(reading=reading):
                    self.assertTrue(reading.startswith("unavailable"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_documented_commands_print_what_their_readings_return(self) -> None:
        published = {
            POST_RULE_GATED_READING_COMMAND: post_rule_gated_reading,
            POST_RULE_FLOOR_READING_COMMAND: post_rule_floor_reading,
        }
        for command, reading in published.items():
            with self.subTest(command=command):
                argv = shlex.split(command)
                self.assertEqual(argv[0], "python3")
                # The published spelling names `python3`; the run uses this
                # interpreter, so the assertion is about the command rather than about
                # which Python some PATH resolves.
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
                self.assertEqual(completed.stdout.strip(), reading())


REPORT_CELL_RULE_COMMIT = "98ac37b935189a79d9ef22d62a82faf3cee7bb7c"


CONFIRMATION_EVIDENCE_RULE_COMMIT = REPORT_CELL_RULE_COMMIT


CONFIRMATION_CLAIM = re.compile(
    r"(?<![\w-])(?:"
    r"measurement\s+(?:only|recorded)"
    r"|(?:confirm(?:ed|ation)?|verif(?:y|ied|ication))\s+by\s+"
    r"(?:inspection|observation|review)"
    r"|already\s+(?:correct|satisfied|implemented|present|compliant|met|in\s+place)"
    r"|nothing\s+(?:changed|moved)\b[^|\n]{0,120}\bnothing\s+to\s+record"
    r")",
    re.IGNORECASE,
)


UNCHANGED_CONFIRMATION_CLAIM = re.compile(
    r"(?:"
    r"\bno\s+(?:(?:code|file|content|implementation)\s+)?changes?\s+"
    r"(?:(?:was|were|is|are)\s+)?(?:needed|required|necessary)\b"
    r"|\b(?:retained|left|remain(?:s|ed)?)\s+unchanged\b"
    r"|\bunchanged\s+(?:after|on)\s+(?:inspection|observation|review)\b"
    r")",
    re.IGNORECASE,
)


MATERIAL_CHANGE_CLAIM = re.compile(
    r"\b(?:"
    r"added|changed|created|deleted|fixed|implemented|introduced|modified|removed"
    r"|replaced|rewritten|updated"
    r")\b",
    re.IGNORECASE,
)


QUOTED_SENTENCE = re.compile(r'"[^"\n]{15,}"')


COMMAND_RESULT = re.compile(
    r"`(?:bash|git|grep|node|npm|pytest|python3|rg|sh)\b[^`]*`"
    r"\s*(?:→|->|:|,)\s*\S",
    re.IGNORECASE,
)


OBSERVED_RESULT = re.compile(
    r"\b(?:observed|output|result)\s*(?:→|->|:|=)\s*"
    r"(?:`[^`\n]+`|\"[^\"\n]+\"|\[[^\]\n]*\]|\{[^}\n]*\}|-?\d+\b)",
    re.IGNORECASE,
)


PRE_RULE_CONFIRMATION_FLOOR = 4


PRE_RULE_CONFIRMATION_SCOPE_FLOOR = 5


def claims_confirmation(evidence: str) -> bool:
    """Whether one Evidence cell asserts that no repair was needed or observed."""
    if CONFIRMATION_CLAIM.search(evidence):
        return True
    return bool(
        UNCHANGED_CONFIRMATION_CLAIM.search(evidence)
        and MATERIAL_CHANGE_CLAIM.search(evidence) is None
    )


def confirmation_claim_scopes(text: str) -> list[str]:
    """Structured card Evidence cells carrying a confirmation-style claim.

    The existing report-table parser owns the section and column boundaries. Ordinary
    prose and `## Probe results` are outside the subject even when they quote the exact
    claim wording; both `## Card results` and `## Card verification` are admitted.
    """
    return [
        cell.evidence
        for cell in card_evidence_cells(text)
        if claims_confirmation(cell.evidence)
    ]


def has_checkable_evidence(scope: str) -> bool:
    """Whether `scope` carries a quoted sentence or a command's recorded result.

    Either shape is admissible on its own: the defect this guard names is "no quoted
    sentence **and** no command output", so either one present is evidence present.
    """
    return bool(
        QUOTED_SENTENCE.search(scope)
        or COMMAND_RESULT.search(scope)
        or OBSERVED_RESULT.search(scope)
    )


def confirmation_claim_errors(
    text: str, *, record: str | None = None, root: Path = ROOT
) -> list[str]:
    """Unevidenced confirmation claims in structured card Evidence cells."""
    del record, root  # signature parity with the three sibling cell readers
    return [
        f"{cell.reference}: {cell.heading} Evidence claims confirmation but carries "
        "neither a quoted sentence nor a recorded command/observed result"
        for cell in card_evidence_cells(text)
        if claims_confirmation(cell.evidence)
        and not has_checkable_evidence(cell.evidence)
    ]


def _confirmation_fixture(evidence: str, *, heading: str = "## Card results") -> str:
    return "\n".join(
        [
            heading,
            "",
            "| Card | Outcome | Evidence |",
            "|---|---|---|",
            "| `docs/impl-guides/g.md#IMPL-1` | implemented | " + evidence + " |",
            "",
        ]
    )


class ConfirmationEvidenceInReportsTests(unittest.TestCase):
    """A card-cell confirmation must carry its own quoted or observed evidence.

    Round 28 broadens the historical two-phrase trigger to the claim shape and moves
    scoping onto the existing report-table parser. The remeasurement at `98ac37b`
    leaves four pre-rule report carriers and five failing structured cells; ordinary
    prose and Probe-results mutation payloads are no longer subjects.
    """

    def reports(self) -> tuple[list[str], list[str]]:
        """Post-rule and pre-rule report paths carrying the confirmation-claim vocabulary."""
        corpus = tracked_report_corpus(CONFIRMATION_EVIDENCE_RULE_COMMIT)
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {CONFIRMATION_EVIDENCE_RULE_COMMIT} does not "
                "resolve here; the pre-rule boundary cannot be derived"
            )
        post, pre = corpus
        return (
            [record for record, text in post if confirmation_claim_scopes(text)],
            [record for record, text in pre if confirmation_claim_scopes(text)],
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_confirmation_claim_carries_checkable_evidence(
        self,
    ) -> None:
        post, _ = self.reports()
        for record in post:
            text = (ROOT / record).read_text(encoding="utf-8")
            with self.subTest(report=record):
                self.assertEqual(confirmation_claim_errors(text), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_is_excluded_and_would_have_failed(self) -> None:
        # Non-vacuity and the boundary gate in one measurement, taken from real artifacts:
        # The prospective boundary leaves immutable history as a measured control. It
        # contains four structured carriers, five of whose six cells fail the rule.
        _, pre = self.reports()
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_CONFIRMATION_FLOOR,
            f"the pre-rule set holds {len(pre)} report(s), below the "
            f"{PRE_RULE_CONFIRMATION_FLOOR} measured; that set cannot shrink legally",
        )
        would_fail_scopes = 0
        for record in pre:
            text = (ROOT / record).read_text(encoding="utf-8")
            for scope in confirmation_claim_scopes(text):
                if not has_checkable_evidence(scope):
                    would_fail_scopes += 1
        self.assertGreaterEqual(
            would_fail_scopes,
            PRE_RULE_CONFIRMATION_SCOPE_FLOOR,
            f"only {would_fail_scopes} pre-rule scope(s) would fail the confirmation-"
            f"evidence rule, below the {PRE_RULE_CONFIRMATION_SCOPE_FLOOR} measured — "
            "neither the rule nor its boundary gate is doing anything measurable",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_instances_include_the_four_measured_reports(self) -> None:
        # Names the four reports the narrowed reader measures, so a rename or a move that
        # coincidentally kept the pre-rule count and scope count unchanged still reddens
        # here.
        _, pre = self.reports()
        self.assertIn(
            "docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-"
            "verify-report-20260806-0935-impl-guide-20260806-1025-impl-report-"
            "20260806-1342.md",
            pre,
        )
        self.assertIn(
            "docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-"
            "impl-report-20260806-1857.md",
            pre,
        )
        self.assertIn(
            "docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-"
            "impl-report-20260806-2110.md",
            pre,
        )
        self.assertIn(
            "docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-"
            "verify-report-20260903-2044.md",
            pre,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_evidence_predicate_reads_shape_not_keyword(self) -> None:
        # Both directions, constructed rather than read from the live corpus, so the
        # predicate's correctness does not depend on which real reports currently exist —
        # the same non-vacuity shape test_the_field_parser_reads_resolution_row_by_row
        # uses above for the tier-row predicate.
        self.assertTrue(
            has_checkable_evidence(
                'measurement recorded: "The assertion is literal, not derived, and '
                'stands as recorded." (report.md:53)'
            )
        )
        self.assertTrue(
            has_checkable_evidence(
                "measurement only — `git log abc123..HEAD -- report.md` → empty."
            )
        )
        self.assertTrue(
            has_checkable_evidence("confirmed by observation; observed: `unchanged`")
        )
        self.assertFalse(
            has_checkable_evidence(
                "DoD 4/4; measurement only — nothing changed; measurement recorded"
            )
        )
        # A command mention with no recorded result is a mention, not evidence.
        self.assertFalse(
            has_checkable_evidence(
                "measurement recorded, re-checked with `git log abc123..HEAD -- x.md`."
            )
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_scope_function_reads_only_structured_evidence_cells(self) -> None:
        table_text = "\n".join(
            [
                "## Card results",
                "",
                "| Card | Outcome | Evidence |",
                "|---|---|---|",
                "| `docs/impl-guides/g.md#IMPL-1` | implemented | unrelated evidence |",
                '| `docs/impl-guides/g.md#IMPL-2` | implemented | measurement recorded, "a long enough quoted sentence right here" |',
                "| `docs/impl-guides/g.md#IMPL-3` | implemented | measurement only — nothing else on this row |",
                "",
            ]
        )
        scopes = confirmation_claim_scopes(table_text)
        self.assertEqual(len(scopes), 2, scopes)
        self.assertTrue(has_checkable_evidence(scopes[0]))
        self.assertFalse(has_checkable_evidence(scopes[1]))

        prose_text = (
            'Unrelated paragraph with a quote: "a long enough quoted sentence sitting '
            'here".\n\nA different paragraph says measurement only, nothing more, and '
            "carries no quote or command result of its own.\n"
        )
        prose_scopes = confirmation_claim_scopes(prose_text)
        self.assertEqual(prose_scopes, [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_claim_word_inside_a_longer_token_is_not_a_claim(self) -> None:
        compliant = _confirmation_fixture(
            "The stale cache was a non-measurement recorded under warnings."
        )
        self.assertEqual(confirmation_claim_scopes(compliant), [])

        defective = _confirmation_fixture(
            "The card records measurement recorded with no evidence."
        )
        scopes = confirmation_claim_scopes(defective)
        self.assertEqual(len(scopes), 1, scopes)
        self.assertFalse(has_checkable_evidence(scopes[0]))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_equivalent_unchanged_assertions_are_confirmation_claims(self) -> None:
        for evidence in (
            "verified by inspection; no change needed",
            "already correct; retained unchanged",
            "no implementation change was required",
            "the prior behavior remained unchanged",
        ):
            fixture = _confirmation_fixture(evidence)
            with self.subTest(evidence=evidence):
                self.assertEqual(confirmation_claim_scopes(fixture), [evidence])
                errors = confirmation_claim_errors(fixture)
                self.assertEqual(len(errors), 1, errors)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_implemented_change_can_describe_unchanged_adjacent_behavior(
        self,
    ) -> None:
        evidence = (
            "Implemented the card-table parser and retained unrelated prose unchanged."
        )
        fixture = _confirmation_fixture(evidence)
        self.assertEqual(confirmation_claim_scopes(fixture), [])
        self.assertEqual(confirmation_claim_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_probe_results_row_is_excluded_and_the_identical_row_elsewhere_is_not(
        self,
    ) -> None:
        # IMPL-19 (`…-2350.md#IV-06`): a probe row's byte-exact `payload_new` can
        # reproduce this exact defect phrasing on purpose — that is the historical
        # string `references/review-lifecycle.md` requires be written verbatim, not an
        # unevidenced claim. Non-vacuous both ways: the row sitting under
        # `## Probe results` yields no scope at all, while the identical row moved to an
        # unrelated `## ` heading still yields one scope, and that scope still fails
        # `has_checkable_evidence` — proving the exclusion is scoped to the section
        # rather than to the phrase.
        row = (
            "| `docs/impl-guides/g.md#IMPL-1` | implemented | confirmed by inspection; "
            "nothing changed, nothing to record |"
        )
        probe_section = f"## Probe results\n\n{row}\n\n## Handoff\n"
        self.assertEqual(confirmation_claim_scopes(probe_section), [])

        elsewhere = (
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"{row}\n\n## Handoff\n"
        )
        other_scopes = confirmation_claim_scopes(elsewhere)
        self.assertEqual(len(other_scopes), 1, other_scopes)
        self.assertFalse(has_checkable_evidence(other_scopes[0]))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_card_verification_paraphrase_is_refused_and_observed_evidence_is_kept(
        self,
    ) -> None:
        defective = _confirmation_fixture(
            "confirmed by inspection; nothing changed, nothing to record",
            heading="## Card verification",
        )
        self.assertEqual(len(confirmation_claim_errors(defective)), 1)
        observed = _confirmation_fixture(
            "confirmed by inspection; observed: `the exact sentence remained`",
            heading="## Card verification",
        )
        quoted = _confirmation_fixture(
            'confirmed by inspection; "the exact sentence remains present here"',
            heading="## Card verification",
        )
        self.assertEqual(confirmation_claim_errors(observed), [])
        self.assertEqual(confirmation_claim_errors(quoted), [])


LINE_RANGE_RULE_COMMIT = "96e6ce5"  # this round's own base — the guide's own commit


EXPECTED_EFFECTS_HEADING = "## Expected effects"


ABSOLUTE_LINE_RANGE = re.compile(
    # One digit is enough on either bound.  Requiring two on both let
    # `sed -n 5,40p references/scratch_workspace.py` through — a range that drifts for
    # exactly the same reason a four-digit one does, and one a reader is *more* likely to
    # write about the head of a file.  The digit count was never the property; pointing at
    # a line number instead of a symbol is.
    r"sed\s+-n\s+['\"]?\d+\s*,\s*\d+p"
    r"|\b\d+\s*<=\s*\w+\s*<=\s*\d+\b",
    re.IGNORECASE,
)


REPOSITORY_PATH_TOKEN = re.compile(
    r"\b(?:references|tests|tools|design-prototype|docs|brain-memory)/[\w./-]*\w"
)


PRE_RULE_LINE_RANGE_REPORT_FLOOR = 77


PRE_RULE_LINE_RANGE_VIOLATION_FLOOR = 8


LINE_RANGE_MEASURED_REPORT = "docs/audits/latest-changes-review-20260816-2146.md"


def table_row_cells(line: str) -> list[str]:
    """Split one Markdown table row into cells, respecting `\\|`-escaped pipes.

    A naive `line.split("|")` cuts a `Read how` cell in half wherever it carries a
    literal shell pipe written the CommonMark-escaped way — exactly what `LCR-05`'s own
    committed cell does (`grep -n 'clean\\|worktree", "unlock'`).
    """
    stripped = line.strip()
    if not stripped.startswith("|"):
        return []
    body = stripped[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", body)]


def expected_effects_read_how_cells(text: str) -> list[str]:
    """The `Read how` cell of every data row in a report's `## Expected effects` table.

    `[]` when the report carries the heading with no table (a round that emitted no
    findings — "None emitted this round …" is the live shape, measured across 16 reports
    while designing this) or no heading at all. The column is located by its own header
    cell rather than a hardcoded index, so a table that ever reorders its columns is read
    correctly rather than silently misread.
    """
    header, rows = expected_effects_table(text)
    if "Read how" not in header:
        return []
    read_how_index = header.index("Read how")
    return [row[read_how_index] for row in rows if read_how_index < len(row)]


def expected_effects_table(text: str) -> tuple[list[str], list[list[str]]]:
    """`(header cells, data rows)` of a report's `## Expected effects` table.

    One walk, shared by the two column readers below, so a table that reorders its
    columns or carries an escaped pipe is parsed in exactly one place.
    """
    lines = text.splitlines()
    if EXPECTED_EFFECTS_HEADING not in lines:
        return [], []
    body = section_body(text, EXPECTED_EFFECTS_HEADING)
    table_lines = [line for line in body.splitlines() if line.strip().startswith("|")]
    if not table_lines:
        return [], []
    rows: list[list[str]] = []
    for line in table_lines[1:]:
        row = table_row_cells(line)
        if not row or set(row[0]) <= set("-: "):
            continue  # the `|---|---|---|---|` header/body separator row
        rows.append(row)
    return table_row_cells(table_lines[0]), rows


def expected_effects_reader_rows(text: str) -> list[tuple[str, str]]:
    """`(Finding cell, Read how cell)` for every data row of the same table.

    IMPL-47 needs the ref beside the reader: a refusal that names only the report
    leaves a third party grepping the table for the row that failed. Both columns are
    located by their own header cell; a table with no `Finding` header yields `''` for
    that half rather than silently reading a different column.
    """
    header, rows = expected_effects_table(text)
    if "Read how" not in header:
        return []
    read_how_index = header.index("Read how")
    finding_index = header.index("Finding") if "Finding" in header else None
    reader_rows: list[tuple[str, str]] = []
    for row in rows:
        if read_how_index >= len(row):
            continue
        ref = (
            row[finding_index]
            if finding_index is not None and finding_index < len(row)
            else ""
        )
        reader_rows.append((ref, row[read_how_index]))
    return reader_rows


def pins_absolute_line_range(read_how: str) -> bool:
    """Whether a `Read how` cell pins an absolute line range into a repository file."""
    return bool(
        ABSOLUTE_LINE_RANGE.search(read_how) and REPOSITORY_PATH_TOKEN.search(read_how)
    )


class AbsoluteLineRangeInExpectedEffectsTests(unittest.TestCase):
    """IMPL-06 (`…-0932.md`): no `## Expected effects` `Read how` cell in a tracked
    post-rule report may pin an absolute line range into a repository file. See the
    module-level comment above `LINE_RANGE_RULE_COMMIT` for the subject set, the
    boundary, the (deliberately absent) exception mechanism, and the two idioms
    `pins_absolute_line_range` catches.
    """

    def reports(
        self,
    ) -> tuple[list[tuple[str, list[str]]], list[tuple[str, list[str]]]]:
        """Post-rule and pre-rule reports, each as `(path, [Read how cell, ...])`."""
        corpus = tracked_report_corpus(
            LINE_RANGE_RULE_COMMIT, prefix="docs/", role=None, subtree="docs"
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {LINE_RANGE_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, list[str]]] = []
        pre: list[tuple[str, list[str]]] = []
        for source, target in zip(corpus, (post, pre), strict=True):
            for record, text in source:
                cells = expected_effects_read_how_cells(text)
                if cells:
                    target.append((record, cells))
        return post, pre

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_post_rule_read_how_cell_pins_an_absolute_line_range(self) -> None:
        post, _ = self.reports()
        for record, cells in post:
            for index, cell in enumerate(cells):
                with self.subTest(report=record, row=index):
                    self.assertFalse(
                        pins_absolute_line_range(cell),
                        f"{record}: an `## Expected effects` `Read how` cell pins an "
                        f"absolute line range into a repository file ({cell[:180]!r})",
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing(self) -> None:
        # Non-vacuity and the boundary gate in one measurement, taken from real
        # artifacts: this card adds no file under `docs/`, so the pre-rule set is a
        # stable control, frozen the same way `PRE_RULE_REPORT_FLOOR` is above — a
        # commit made today can never be an ancestor of `LINE_RANGE_RULE_COMMIT`.
        post, pre = self.reports()
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_LINE_RANGE_REPORT_FLOOR,
            f"the pre-rule set holds {len(pre)} report(s) carrying an `## Expected "
            f"effects` table, below the {PRE_RULE_LINE_RANGE_REPORT_FLOOR} measured — "
            "that set cannot shrink legally",
        )
        violating = {
            record: [cell for cell in cells if pins_absolute_line_range(cell)]
            for record, cells in pre
        }
        violating = {record: rows for record, rows in violating.items() if rows}
        self.assertGreaterEqual(
            len(violating),
            PRE_RULE_LINE_RANGE_VIOLATION_FLOOR,
            f"only {len(violating)} pre-rule report(s) would fail the "
            f"absolute-line-range rule, below the "
            f"{PRE_RULE_LINE_RANGE_VIOLATION_FLOOR} measured — neither the predicate "
            "nor its boundary gate is doing anything measurable",
        )
        # The report `EFF-02` was written about, named exactly so a rename or a move
        # that coincidentally left the counts unchanged still reddens here.
        self.assertIn(LINE_RANGE_MEASURED_REPORT, violating)
        measured = violating[LINE_RANGE_MEASURED_REPORT]
        self.assertEqual(
            len(measured),
            3,
            f"{LINE_RANGE_MEASURED_REPORT}: expected the three `EFF-02` rows "
            f"(`LCR-05`, `LCR-08`, `LCR-09`), found {len(measured)}",
        )
        self.assertTrue(any("1100,1140" in cell for cell in measured))
        self.assertTrue(any("2865,2900" in cell for cell in measured))
        self.assertTrue(any("2890<=n<=2915" in cell for cell in measured))
        # And none of this leaked into the post-rule set the prospective guard above
        # actually enforces.  The subject is the *violating* rows, never the post-rule
        # set itself: that set grows by every report a later round writes, so asserting
        # it empty forbids the artifacts this contract exists to keep honest.  Measured
        # — the first verification report written after this guard landed reddened here
        # while breaking no rule at all.
        leaked = {
            record: [cell for cell in cells if pins_absolute_line_range(cell)]
            for record, cells in post
        }
        self.assertEqual(
            {record: rows for record, rows in leaked.items() if rows},
            {},
            "a post-rule report pins an absolute line range in a `Read how` cell",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_predicate_reads_the_two_measured_shapes_and_spares_a_location(
        self,
    ) -> None:
        # Both directions, constructed rather than read from the live corpus, so the
        # predicate's correctness does not depend on which real reports currently
        # exist — the same non-vacuity shape `test_the_field_parser_reads_resolution_
        # row_by_row` and `test_the_evidence_predicate_reads_shape_not_keyword` use
        # above for their own predicates.
        self.assertTrue(
            pins_absolute_line_range(
                "`sed -n 1100,1140p references/scratch_workspace.py`"
            )
        )
        self.assertTrue(
            pins_absolute_line_range("`sed -n '95,99p' tools/skill_payload_budget.py`")
        )
        self.assertTrue(
            pins_absolute_line_range(
                "`python3 -c \"...s=pathlib.Path('references/scratch_workspace.py')"
                ".read_text().splitlines();print(sum(1 for n,l in enumerate(s) if "
                "2890<=n<=2915 and 'x' in l))\"`"
            )
        )
        # A symbol-anchored reader — locate the `def` by name, then read within its own
        # body — resolves no literal absolute bound and stays admissible.
        self.assertFalse(
            pins_absolute_line_range(
                "the source row's `python3 -c` reader over "
                "`references/scratch_workspace.py` locating `def _path_metadata` by "
                "name, then counting within its own body"
            )
        )
        # The guide's own named edge case: a single line number in prose names a
        # location, not a reading.
        self.assertFalse(
            pins_absolute_line_range(
                "corroborating reading at `references/finding_guard.py:1312`"
            )
        )
        # A range with no repository file named at all stays out of scope of "into a
        # repository file".
        self.assertFalse(pins_absolute_line_range("retry between 10<=attempt<=20"))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_cell_splitter_respects_escaped_pipes_in_a_reader_cell(self) -> None:
        # `LCR-05`'s own committed cell, reconstructed: a literal `\|` inside the
        # `Read how` cell must not be read as a fourth column boundary.
        row = (
            r"""| `x#LCR-05` | ordering | `sed -n 1100,1140p """
            r"""references/scratch_workspace.py \| grep -n 'clean\|worktree", """
            r""""unlock'` | clean at 8, unlock at 24 |"""
        )
        text = (
            "## Expected effects\n\n"
            "| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n" + row + "\n"
        )
        cells = expected_effects_read_how_cells(text)
        self.assertEqual(len(cells), 1, cells)
        self.assertIn("sed -n 1100,1140p", cells[0])
        self.assertIn("grep -n", cells[0])
        self.assertTrue(pins_absolute_line_range(cells[0]))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_predicate_is_visible_on_the_pre_rule_regression_proof(
        self,
    ) -> None:
        # Proves the pre-rule sweep genuinely depends on the predicate, the same
        # mutation-visibility shape `test_structured_workstream_resolution_is_narrow_
        # and_mutation_visible` uses above: emptying the pattern must redden the test
        # that claims the rule is load-bearing.
        original = ABSOLUTE_LINE_RANGE
        globals()["ABSOLUTE_LINE_RANGE"] = re.compile(r"$^")
        try:
            result = unittest.TestResult()
            AbsoluteLineRangeInExpectedEffectsTests(
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "emptying the absolute-line-range pattern left the pre-rule "
                "regression proof green",
            )
        finally:
            globals()["ABSOLUTE_LINE_RANGE"] = original


BASIC_REGEX_RULE_COMMIT = "75a6362"


BASIC_REGEX_MEASURED_REPORT = (
    "docs/audits/operator-findings-20260826-1305-admission-and-effort.md"
)


GREP_COMMANDS = frozenset({"grep", "egrep", "fgrep"})


EXTENDED_LONG_OPTIONS = frozenset({"--extended-regexp", "--perl-regexp"})


PRE_RULE_BASIC_REGEX_REPORT_FLOOR = 134


PRE_RULE_BASIC_REGEX_VIOLATION_FLOOR = 21


POST_RULE_BASIC_REGEX_REPORT_FLOOR = 33


def shell_pipeline_segments(text: str) -> list[str]:
    """Split a `Read how` cell into shell pipeline segments on *unquoted* pipes.

    Both spellings separate: a bare `|` and the GFM-escaped `\\|` a table cell must use
    for a literal pipe. A pipe inside single or double quotes is part of an operand and
    never a separator, which is exactly what keeps an alternation pattern intact for
    `basic_regex_alternation_patterns` to read.
    """
    segments: list[str] = []
    current = ""
    quote: str | None = None
    index = 0
    while index < len(text):
        char = text[index]
        if quote is not None:
            current += char
            if char == quote:
                quote = None
            index += 1
            continue
        if char in "'\"":
            quote = char
            current += char
            index += 1
            continue
        if char == "\\" and text[index + 1 : index + 2] == "|":
            segments.append(current)
            current = ""
            index += 2
            continue
        if char == "|":
            segments.append(current)
            current = ""
            index += 1
            continue
        current += char
        index += 1
    segments.append(current)
    return segments


def shell_tokens(segment: str) -> list[tuple[str, bool]]:
    """`(unquoted text, starts with a quote)` for every whitespace-separated token.

    The second element is *leading* quotation, not "contains a quote anywhere": an
    option written `--include='*.py'` is still an option, while `'a\\|b'` is an operand.
    Reading it the other way made a quoted option value look like a pattern.
    """
    tokens: list[tuple[str, bool]] = []
    current = ""
    started = False
    leading_quote = False
    quote: str | None = None
    for char in segment:
        if quote is not None:
            if char == quote:
                quote = None
            else:
                current += char
            continue
        if char in "'\"":
            if not started:
                leading_quote = True
            quote = char
            started = True
            continue
        if char.isspace():
            if started:
                tokens.append((current, leading_quote))
            current = ""
            started = False
            leading_quote = False
            continue
        current += char
        started = True
    if started:
        tokens.append((current, leading_quote))
    return tokens


def basic_regex_alternation_patterns(read_how: str) -> list[str]:
    """Every pattern a `Read how` cell hands `grep` as a *basic* regular expression
    while relying on alternation.

    `[]` when the cell invokes no member of the grep family, when the invocation selects
    an extended or Perl dialect, when the pattern comes from a file (`-f`), or when no
    pattern operand carries a pipe at all.
    """
    found: list[str] = []
    for segment in shell_pipeline_segments(read_how.replace("`", " ")):
        tokens = shell_tokens(segment)
        command = next(
            (
                index
                for index, (token, quoted) in enumerate(tokens)
                if not quoted and token.rsplit("/", 1)[-1] in GREP_COMMANDS
            ),
            None,
        )
        if command is None:
            continue
        extended = tokens[command][0].rsplit("/", 1)[-1] == "egrep"
        pattern: str | None = None
        from_file = False
        rest = tokens[command + 1 :]
        index = 0
        while index < len(rest):
            token, quoted = rest[index]
            if quoted or not token.startswith("-") or token == "-":
                if pattern is None:
                    pattern = token
                index += 1
                continue
            if token.startswith("--"):
                if token in EXTENDED_LONG_OPTIONS:
                    extended = True
                if token.startswith("--file"):
                    from_file = True
                if token.startswith("--regexp="):
                    pattern = token.split("=", 1)[1]
                elif token in ("--regexp", "--file") and index + 1 < len(rest):
                    if token == "--regexp":
                        pattern = rest[index + 1][0]
                    index += 2
                    continue
                index += 1
                continue
            flags = token[1:]
            if "E" in flags or "P" in flags:
                extended = True
            if "f" in flags:
                from_file = True
            if flags.endswith(("e", "f")) and index + 1 < len(rest):
                if flags.endswith("e"):
                    pattern = rest[index + 1][0]
                index += 2
                continue
            index += 1
        if from_file or extended or pattern is None:
            continue
        if "|" in pattern:
            found.append(pattern)
    return found


def basic_regex_alternation_rows(text: str) -> list[tuple[str, str]]:
    """`(finding ref, pattern)` for every refused reader in one report's text."""
    return [
        (ref, pattern)
        for ref, cell in expected_effects_reader_rows(text)
        for pattern in basic_regex_alternation_patterns(cell)
    ]


class BasicRegexAlternationInExpectedEffectsTests(unittest.TestCase):
    """IMPL-47 (`…-1818.md`): no `## Expected effects` `Read how` cell in a tracked
    post-rule report may hand a rendering shell a basic regular expression whose pattern
    relies on alternation. See the module-level comment above `BASIC_REGEX_RULE_COMMIT`
    for the subject set, the boundary, the (deliberately absent) exception mechanism and
    the remedy the refusal names.
    """

    def reports(
        self,
    ) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        """Post-rule and pre-rule tracked `docs/` reports as `(path, text)`."""
        corpus = tracked_report_corpus(
            BASIC_REGEX_RULE_COMMIT, prefix="docs/", role=None, subtree="docs"
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {BASIC_REGEX_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post, pre = corpus
        return (
            [(path, text) for path, text in post if expected_effects_reader_rows(text)],
            [(path, text) for path, text in pre if expected_effects_reader_rows(text)],
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_post_rule_read_how_cell_selects_a_basic_regex_alternation(self) -> None:
        post, _ = self.reports()
        for record, text in post:
            for ref, pattern in basic_regex_alternation_rows(text):
                with self.subTest(report=record, finding=ref):
                    self.fail(
                        f"{record}: the `## Expected effects` `Read how` cell of "
                        f"{ref or '(unnamed row)'} selects a basic regular expression "
                        f"while its pattern relies on alternation ({pattern[:120]!r}), "
                        "so a rendering reader hands the shell one literal string and "
                        "the command cannot discriminate — select `-E` (or `-P`)"
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_post_rule_corpus_the_sweep_inspects_is_not_empty(self) -> None:
        # The rule above passes vacuously on an empty post-rule set, and a boundary at
        # HEAD would give exactly that. Measured when the boundary was chosen: 33
        # post-rule reports carry an `## Expected effects` table and none violates.
        post, _ = self.reports()
        self.assertGreaterEqual(
            len(post),
            POST_RULE_BASIC_REGEX_REPORT_FLOOR,
            f"the sweep inspected {len(post)} post-rule report(s) carrying an "
            f"`## Expected effects` table, below the "
            f"{POST_RULE_BASIC_REGEX_REPORT_FLOOR} measured when "
            f"{BASIC_REGEX_RULE_COMMIT} was chosen — a post-rule set that small "
            "cannot show the rule is doing anything",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing(self) -> None:
        # Non-vacuity and the boundary gate in one measurement over real artifacts, the
        # shape `AbsoluteLineRangeInExpectedEffectsTests` establishes above: this card
        # adds no file under `docs/`, and a commit made today can never be an ancestor
        # of `BASIC_REGEX_RULE_COMMIT`, so the pre-rule set is a frozen control.
        post, pre = self.reports()
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_BASIC_REGEX_REPORT_FLOOR,
            f"the pre-rule set holds {len(pre)} report(s) carrying an `## Expected "
            f"effects` table, below the {PRE_RULE_BASIC_REGEX_REPORT_FLOOR} measured — "
            "that set cannot shrink legally",
        )
        violating = {
            record: rows
            for record, text in pre
            if (rows := basic_regex_alternation_rows(text))
        }
        self.assertGreaterEqual(
            len(violating),
            PRE_RULE_BASIC_REGEX_VIOLATION_FLOOR,
            f"only {len(violating)} pre-rule report(s) would fail the basic-regex "
            f"alternation rule, below the {PRE_RULE_BASIC_REGEX_VIOLATION_FLOOR} "
            "measured — neither the predicate nor its boundary gate is doing anything "
            "measurable",
        )
        # The report `EFF-01` was written about, and its exact row, named so that a
        # rename or a move which coincidentally left the counts unchanged still reddens.
        self.assertIn(BASIC_REGEX_MEASURED_REPORT, violating)
        measured = violating[BASIC_REGEX_MEASURED_REPORT]
        self.assertTrue(
            any("OP-05" in ref and "no commit" in pattern for ref, pattern in measured),
            f"{BASIC_REGEX_MEASURED_REPORT}: expected the `OP-05` reader `EFF-01` "
            f"measured, found {measured}",
        )
        # And none of it leaked into the post-rule set the guard above enforces. The
        # subject is the violating rows, never the post-rule set itself — that set grows
        # by every report a later round writes.
        self.assertEqual(
            {
                record: rows
                for record, text in post
                if (rows := basic_regex_alternation_rows(text))
            },
            {},
            "a post-rule report selects a basic regular expression with an alternation "
            "in an `## Expected effects` `Read how` cell",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_predicate_refuses_a_basic_alternation_and_spares_every_other_shape(
        self,
    ) -> None:
        # Constructed rather than read from the live corpus, so the predicate's
        # correctness does not depend on which real reports currently exist.
        self.assertEqual(
            basic_regex_alternation_patterns(
                r"`grep -ci 'intervening\|no commit' references/runtime-execution.md`"
            ),
            [r"intervening\|no commit"],
        )
        # The corrected spelling of the same reading, and its Perl sibling.
        self.assertEqual(
            basic_regex_alternation_patterns(
                "`grep -cEi 'intervening|no commit' references/runtime-execution.md`"
            ),
            [],
        )
        self.assertEqual(
            basic_regex_alternation_patterns(
                "`grep -cP 'intervening|no commit' references/runtime-execution.md`"
            ),
            [],
        )
        self.assertEqual(
            basic_regex_alternation_patterns(
                "`grep --extended-regexp -c 'a|b' references/runtime-execution.md`"
            ),
            [],
        )
        # `egrep` already selects an extended dialect; `fgrep` can never honour an
        # alternation at all, so it is refused with plain `grep`.
        self.assertEqual(
            basic_regex_alternation_patterns("`egrep -c 'a|b' CLAUDE.md`"), []
        )
        self.assertEqual(
            basic_regex_alternation_patterns(r"`fgrep -c 'a\|b' CLAUDE.md`"),
            [r"a\|b"],
        )
        # A pipe that is a shell pipeline between two commands, not an alternation
        # inside the pattern operand — the guide's own named edge case.
        self.assertEqual(
            basic_regex_alternation_patterns(
                r"`grep -c 'no commit' references/runtime-execution.md \| wc -l`"
            ),
            [],
        )
        # A `grep` with no alternation at all, and a cell carrying no `grep` at all.
        self.assertEqual(
            basic_regex_alternation_patterns("`grep -c 'no commit' CLAUDE.md`"), []
        )
        self.assertEqual(
            basic_regex_alternation_patterns(
                "`python3 -c \"print('a|b')\"` over CLAUDE.md"
            ),
            [],
        )
        # An option whose own quoted value precedes the pattern is still an option.
        self.assertEqual(
            basic_regex_alternation_patterns(
                r"`grep -rn --include='*.py' 'def a\|def b' tests`"
            ),
            [r"def a\|def b"],
        )
        # A pattern read from a file has no operand to inspect.
        self.assertEqual(
            basic_regex_alternation_patterns("`grep -cf patterns.txt CLAUDE.md`"), []
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_long_file_form_is_admitted_by_the_from_file_disjunct_alone(self) -> None:
        # IV-28 (`…-1818-…-2044.md`): the first disjunct of the three-term guard in
        # `basic_regex_alternation_patterns` was dead against the suite. (That line is
        # deliberately not quoted here: the finding's own `Read how` replaces it by
        # exact text, and a second copy in a comment would make the recipe ambiguous.)
        # The short `-f` case above consumes its filename and leaves `CLAUDE.md` as the
        # operand, which carries no pipe, so nothing there needs the disjunct. Both long
        # forms do: each leaves a real alternation operand behind, and only `from_file`
        # can refuse it. Measured by recompiling the predicate without that term: each
        # cell below then returns `['a|b']`.
        for cell in (
            "`grep --file=patterns.txt 'a|b' CLAUDE.md`",
            "`grep --file patterns.txt 'a|b' CLAUDE.md`",
        ):
            with self.subTest(cell=cell):
                self.assertEqual(
                    basic_regex_alternation_patterns(cell),
                    [],
                    "a pattern read from a file is not the operand's alternation; "
                    "the `from_file` disjunct is what refuses this cell",
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_synthetic_row_is_refused_post_rule_and_spared_pre_rule(self) -> None:
        # Both directions of the partition through the same pure seam the module's other
        # boundary rules use, so the gate is proved without touching the real index.
        refused = (
            "## Expected effects\n\n"
            "| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            r"| `docs/audits/x.md#OP-05` | the rule | `grep -ci 'a\|b' x.md` | 0 |"
            "\n"
        )
        corrected = refused.replace(r"grep -ci 'a\|b'", "grep -cEi 'a|b'")
        record = "docs/audits/synthetic-20990101-0000.md"
        for text, expected in ((refused, 1), (corrected, 0)):
            with self.subTest(rows=expected):
                post, pre = partition_report_corpus(
                    [record],
                    set(),
                    prefix="docs/",
                    role=None,
                    read_text={record: text}.get,
                )
                self.assertEqual(pre, [])
                self.assertEqual(len(post), 1)
                self.assertEqual(
                    len(basic_regex_alternation_rows(post[0][1])), expected
                )
                # The finding ref the refusal names comes from the row's own column.
                if expected:
                    self.assertEqual(
                        basic_regex_alternation_rows(post[0][1])[0][0],
                        "`docs/audits/x.md#OP-05`",
                    )
        # The same refused report, this time already added before the boundary, is out
        # of scope — which is what makes the committed corpus a legal state.
        post, pre = partition_report_corpus(
            [record],
            {record},
            prefix="docs/",
            role=None,
            read_text={record: refused}.get,
        )
        self.assertEqual(post, [])
        self.assertEqual(len(pre), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_predicate_is_visible_on_the_pre_rule_regression_proof(
        self,
    ) -> None:
        # The mutation-visibility shape the class above uses: neutering the command set
        # must redden the test that claims the rule is load-bearing.
        original = globals()["GREP_COMMANDS"]
        globals()["GREP_COMMANDS"] = frozenset()
        try:
            result = unittest.TestResult()
            BasicRegexAlternationInExpectedEffectsTests(
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "emptying the grep command set left the pre-rule regression proof green",
            )
        finally:
            globals()["GREP_COMMANDS"] = original


CHAIN_HEAD_RULE_COMMIT = "d3109e3"


CHAIN_HEAD_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")


CHAIN_HEAD_FIELD = re.compile(
    r"^(\s*)-\s+\*\*Previous verification-chain head:?\*\*\s*(.*)$", re.IGNORECASE
)


SOURCE_GUIDE_FIELD = re.compile(
    r"^(\s*)-\s+\*\*Source guide:?\*\*\s*(.*)$", re.IGNORECASE
)


CHAIN_HEAD_NONE = re.compile(r"^none\b", re.IGNORECASE)


VERIFICATION_SOURCE_FIELD = re.compile(
    r"^(\s*)\*\*Source:?\*\*\s*(.*)$", re.IGNORECASE | re.MULTILINE
)


SCOPE_STEM_ROLE_GROUP = re.compile(
    r"-(?:impl-guide|impl-report|verify-report)-\d{8}-\d{4}$"
)


_BACKTICK_TOKEN = re.compile(r"`([^`]*)`")


PRE_RULE_CHAIN_HEAD_REPORT_FLOOR = 26


PRE_RULE_CHAIN_HEAD_VIOLATION_FLOOR = 5


CHAIN_HEAD_MEASURED_REPORT = (
    "docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-"
    "impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-"
    "impl-report-20260817-1627.md"
)


CHAIN_HEAD_EXCEPTIONS: dict[str, dict[str, str]] = {
    "docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-"
    "20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-"
    "20260831-1016.md": {
        "head": (
            "`docs/impl-guides/operator-findings-20260830-1244-learning-ingest-"
            "impl-guide-20260830-1406-verify-report-20260830-2318.md`"
        ),
        "guide": (
            "`docs/impl-guides/operator-findings-20260830-1244-learning-ingest-"
            "impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-"
            "20260831-0002.md`"
        ),
        "reason": (
            "the author could not satisfy both rules that bind this field. "
            "`start-impl/SKILL.md`'s repair rule requires `Previous "
            "verification-chain head` to equal that same report's `Verification "
            "feedback`, and this repair round's admitted feedback is the parent "
            "guide's verification report — measured: both fields carry "
            "`…-verify-report-20260830-2318.md` byte-for-byte. That report is the "
            "four-of-five parent shape `test_the_predicate_reads_none_and_the_two_"
            "measured_shapes` already pins: its name is a strict prefix of this "
            "report's own guide rather than a verification report of it, so it can "
            "never match the guide's own stem. No verification report of "
            "`…-iv-guide-20260831-0002.md` existed when this report was written, so "
            "no value satisfied both rules. The report is committed and immutable, "
            "which leaves the reader as the only legal repair"
        ),
        "finding": (
            "docs/impl-guides/operator-findings-20260830-1244-learning-ingest-"
            "impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-"
            "20260831-0002-verify-report-20260831-2049.md#IV-01"
        ),
    },
}


def chain_head_discharged(record: str, head: str, guide: str) -> bool:
    """Whether `record`'s chain-head violation is the exact one a reviewed entry
    discharges.

    Both recorded halves must equal the report's current values byte-for-byte: an
    entry naming a report is never an exemption for whatever that report says next.
    A record absent from `CHAIN_HEAD_EXCEPTIONS` is never discharged, whatever its
    date or path.
    """
    waiver = CHAIN_HEAD_EXCEPTIONS.get(record)
    return waiver is not None and (waiver["head"], waiver["guide"]) == (head, guide)


def _bare_path(value: str) -> str:
    """Strip one layer of Markdown code-span wrapping from a field value.

    Takes only the first backtick-quoted span, never the whole line: measured, one
    committed report's `Source guide` cell continues past its closing backtick
    (", committed at `<sha>`."). A value carrying no code span at all is returned
    with any stray backtick/asterisk/space trimmed from either end instead.
    """
    stripped = value.strip()
    match = _BACKTICK_TOKEN.match(stripped)
    if match:
        return match.group(1).strip()
    return stripped.strip("`* ").strip()


def _first_field_value(text: str, pattern: re.Pattern[str]) -> str | None:
    """The trailing content of the first line in `text` matching `pattern`.

    None when no line matches — the caller's signal to skip a report that carries
    no such bullet at all, rather than to treat it as a violation.
    """
    for line in text.splitlines():
        match = pattern.match(line)
        if match:
            return match.group(2).strip()
    return None


def scope_stem(path: str) -> str:
    """A lifecycle basename reduced to the scope stem both naming rules share.

    `references/review-lifecycle.md` → `## Artifact names` defines the stem as the
    basename with **every** trailing `-{role}-YYYYMMDD-HHMM` group removed, so it is
    invariant across a lineage under either naming rule: a chained
    `a-impl-guide-D-T-verify-report-D-T` and a stem-minted `a-verify-report-D-T` both
    reduce to `a`. Returns the directory-qualified stem, so two identically named
    artifacts in different directories never compare equal.
    """
    if not path.endswith(".md"):
        return path
    stem = path[: -len(".md")]
    while True:
        trimmed = SCOPE_STEM_ROLE_GROUP.sub("", stem, count=1)
        if trimmed == stem:
            return stem
        stem = trimmed


def verification_report_names_guide(head_path: str):
    """A predicate over guide paths derived from the head report's own `Source:` row,
    or `None` when that report cannot be read here.

    `references/review-lifecycle.md` → `## Artifact names` states lineage is carried by
    `**Source:**`, not by a filename. Reading it is therefore the authoritative check and
    the only one that survives a stem-minted name: a scope-stem comparison cannot tell a
    verification of *this* guide from a verification of an **earlier guide in the same
    lineage**, which is a real stale-head violation the filename proxy did catch. When
    the head names no readable tracked file — a historical or prospective path — the
    caller keeps the old prefix proxy rather than passing silently.
    """
    candidate = ROOT / head_path
    try:
        text = candidate.read_text(encoding="utf-8")
    except OSError:
        return None
    source = _first_field_value(text, VERIFICATION_SOURCE_FIELD)
    if source is None:
        # `references/review-lifecycle.md` names TWO carriers of lineage — `**Source:**`
        # and `## Handoff` `Source:` — and a `pre-admission-blocked-v1` report carries only
        # the second, because a verifier blocked before admission writes no standalone
        # header row. Reading one carrier and falling through to the filename proxy made
        # every stem-minted blocked report unciteable as a chain head, which is the same
        # class of gap this predicate was written to close.
        handoff = _section_field_values(text, "## Handoff", HANDOFF_SOURCE_FIELD)
        if len(handoff) != 1:
            return None
        source = handoff[0]
    named = set(_BACKTICK_TOKEN.findall(source))
    if not named:
        return None
    return lambda guide_path: guide_path in named


def chain_head_violates(guide: str, head: str) -> bool:
    """Whether a report's `Previous verification-chain head` value breaks the
    same-guide chain-head contract, given that same report's own `Source guide`
    value.

    `none` — with or without a trailing reason — never violates. Otherwise `head`
    must name a `-verify-report-` path whose **scope stem** equals `guide`'s own, per
    `references/review-lifecycle.md` → `## Artifact names`. That section states lineage
    lives in `**Source:**` and that nothing reads ancestry out of a name, and it mints
    `{scope-stem}-{role}-YYYYMMDD-HHMM.md`; the filename-prefix proxy this predicate used
    before admitted only the chained form and refused every stem-minted head, which is
    `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md#OP-01`.
    Comparing stems admits both shapes while still refusing a head belonging to another
    guide, so the constraint is narrowed to the naming rule rather than retired. A
    `guide` value that is empty or does not end `.md` cannot be resolved to a stem, so
    any path-naming `head` against it is a violation rather than a silent pass.
    """
    head_path = _bare_path(head)
    if CHAIN_HEAD_NONE.match(head_path):
        return False
    guide_path = _bare_path(guide)
    if not guide_path.endswith(".md"):
        return True
    if "-verify-report-" not in head_path:
        return True
    verified = verification_report_names_guide(head_path)
    if verified is not None:
        return not verified(guide_path)
    return not head_path.startswith(f"{guide_path[: -len('.md')]}-verify-report-")


class ChainHeadInImplementationReportsTests(unittest.TestCase):
    """IMPL-08 (`…-1751.md#IV-01`): no tracked post-rule implementation report's
    `Previous verification-chain head` may name anything but `none` or a
    verification report of that report's own guide. See the module-level comment
    above `CHAIN_HEAD_RULE_COMMIT` for the subject set, the boundary, the
    (deliberately absent) exception mechanism, and the filename-prefix proxy
    `chain_head_violates` uses.
    """

    def reports(
        self,
    ) -> tuple[list[tuple[str, str, str]], list[tuple[str, str, str]]]:
        """Post-rule and pre-rule reports, each as `(path, head value, guide
        value)`, for every tracked implementation report carrying a chain-head
        bullet. A report with no such bullet is skipped, never failed.
        """
        corpus = tracked_report_corpus(
            CHAIN_HEAD_RULE_COMMIT, role=CHAIN_HEAD_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {CHAIN_HEAD_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, str, str]] = []
        pre: list[tuple[str, str, str]] = []
        for source, target in zip(corpus, (post, pre), strict=True):
            for record, text in source:
                head_value = _first_field_value(text, CHAIN_HEAD_FIELD)
                if head_value is None:
                    continue  # no chain-head bullet: a different rule owns this
                guide_value = _first_field_value(text, SOURCE_GUIDE_FIELD) or ""
                target.append((record, head_value, guide_value))
        return post, pre

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_post_rule_report_violates_the_chain_head_rule(self) -> None:
        # No longer vacuous, and the prediction the previous version of this comment
        # made came true exactly as written: the first real post-rule subject was the
        # round's own implementation report, and it bit the moment it was staged.
        # What that bite exposed is that the rule had no discharge for a subject it
        # can never stop rejecting — see `CHAIN_HEAD_EXCEPTIONS` above for the route
        # and for what stops it becoming a blanket exemption. Non-vacuity still comes
        # from the frozen pre-rule corpus below and from the mutation probes.
        post, _ = self.reports()
        for record, head, guide in post:
            if chain_head_discharged(record, head, guide):
                continue  # enumerated, reviewed, unrepairable; see the map above
            with self.subTest(report=record):
                self.assertFalse(
                    chain_head_violates(guide, head),
                    f"{record}: `Previous verification-chain head` names "
                    f"something that is not `none` and not a verification "
                    f"report of this report's own guide ({head[:180]!r})",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing(self) -> None:
        post, pre = self.reports()
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_CHAIN_HEAD_REPORT_FLOOR,
            f"the pre-rule set holds {len(pre)} report(s) carrying a chain-head "
            f"bullet, below the {PRE_RULE_CHAIN_HEAD_REPORT_FLOOR} measured — "
            "that set cannot shrink legally",
        )
        violating = {
            record: (head, guide)
            for record, head, guide in pre
            if chain_head_violates(guide, head)
        }
        self.assertGreaterEqual(
            len(violating),
            PRE_RULE_CHAIN_HEAD_VIOLATION_FLOOR,
            f"only {len(violating)} pre-rule report(s) would fail the chain-head "
            f"rule, below the {PRE_RULE_CHAIN_HEAD_VIOLATION_FLOOR} measured — "
            "neither the predicate nor its boundary gate is doing anything "
            "measurable",
        )
        # The report `IV-01` names directly, pinned exactly so a rename or a move
        # that coincidentally left the counts unchanged still reddens here.
        self.assertIn(CHAIN_HEAD_MEASURED_REPORT, violating)
        measured_head, measured_guide = violating[CHAIN_HEAD_MEASURED_REPORT]
        self.assertEqual(
            measured_head,
            "`docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-"
            "and-coverage-impl-guide-20260817-0932-verify-report-20260817-1413.md`",
        )
        self.assertEqual(
            measured_guide,
            "`docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-"
            "and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-"
            "impl-guide-20260817-1522.md`",
        )
        # None of this leaked into the post-rule set the prospective guard above
        # actually enforces. The subject is the *violating* dict, never the
        # post-rule set itself: that set grows by every report a later round
        # writes, so asserting it empty forbids the artifacts this contract exists
        # to keep honest.
        # A discharged subject is excluded here for the same reason it is excluded
        # from the prospective guard above, and only here: the pre-rule reads that
        # make this test load-bearing — both floors and the `CHAIN_HEAD_MEASURED_
        # REPORT` pin — never consult `CHAIN_HEAD_EXCEPTIONS` at all.
        leaked = {
            record: (head, guide)
            for record, head, guide in post
            if chain_head_violates(guide, head)
            and not chain_head_discharged(record, head, guide)
        }
        self.assertEqual(
            leaked,
            {},
            "a post-rule report breaks the same-guide chain-head rule",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_recorded_chain_head_exception_still_names_a_live_defect(self) -> None:
        # Probe the constant against the corpus, not merely alongside it, and as a
        # bijection rather than a loop — the shape `COST_VECTOR_EXCEPTIONS`'s own
        # paired test records, for the same reason: a loop over an emptied constant
        # runs zero times and passes.
        post, _ = self.reports()
        values = {record: (head, guide) for record, head, guide in post}
        justified = {
            record for record, head, guide in post if chain_head_violates(guide, head)
        }
        self.assertEqual(
            sorted(set(CHAIN_HEAD_EXCEPTIONS) - justified),
            [],
            "a recorded exception the corpus no longer justifies: its report is "
            "compliant, missing, renamed, or outside the post-rule subject set. "
            "Remove the CHAIN_HEAD_EXCEPTIONS entry",
        )
        self.assertEqual(
            sorted(justified - set(CHAIN_HEAD_EXCEPTIONS)),
            [],
            "a post-rule implementation report names a chain head that is neither "
            "`none` nor a verification report of its own guide, and no exception "
            "records it; fix the report before it is committed, or record it with "
            "the finding that carries it forward",
        )
        for record, waiver in CHAIN_HEAD_EXCEPTIONS.items():
            with self.subTest(report=record):
                self.assertEqual(
                    set(waiver),
                    {"head", "guide", "reason", "finding"},
                    f"{record}: exception fields are not exact",
                )
                self.assertEqual(
                    values[record],
                    (waiver["head"], waiver["guide"]),
                    f"{record}: the exception's recorded `head`/`guide` are not the "
                    "values the report now carries — exact equalities, so any edit "
                    "at all retires the entry rather than widening it",
                )
                self.assertTrue(waiver["reason"].strip(), f"{record}: no reason given")
                finding_path, finding_id = waiver_finding_reference(
                    self, record, waiver["finding"]
                )
                assert_finding_identified_uniquely(
                    self, record, finding_path, finding_id
                )

    SYNTHESISED_VIOLATOR = (
        "docs/impl-guides/synthesised-impl-guide-20990101-0000-impl-report-"
        "20990101-0000.md",
        "# Implementation Report — synthesised post-cutoff subject\n"
        "\n"
        "## Summary\n"
        "\n"
        "- **Source guide:** `docs/impl-guides/synthesised-impl-guide-"
        "20990101-0000.md`\n"
        "- **Previous verification-chain head:** `docs/impl-guides/other-impl-guide-"
        "20990101-0000-verify-report-20990101-0000.md`\n",
    )

    @staticmethod
    def _post_rule_gate_is_green(record: str, report: str) -> bool:
        """Run the prospective guard against one synthetic post-rule subject.

        Patches `tracked_report_corpus` the way this module's sibling suites already
        do, so the constructed report is the whole post-rule set and nothing depends
        on which real reports currently exist.
        """
        original = globals()["tracked_report_corpus"]
        try:
            globals()["tracked_report_corpus"] = lambda boundary, **kwargs: (
                [(record, report)],
                [],
            )
            result = unittest.TestResult()
            ChainHeadInImplementationReportsTests(
                "test_no_post_rule_report_violates_the_chain_head_rule"
            ).run(result)
            return result.wasSuccessful()
        finally:
            globals()["tracked_report_corpus"] = original

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_both_naming_rules_reach_the_same_guide_and_a_foreign_one_does_not(
        self,
    ) -> None:
        """OP-01 (`…-1733-chain-head-filename-proxy.md`): the chain-head relation is a
        scope-stem comparison, so a stem-minted head and a chained head for one guide
        are both admitted while a head belonging to another guide is still refused.

        All three directions in one test on purpose. Admitting only the stem-minted
        shape would break every committed chained report; admitting any
        `-verify-report-` path would retire the constraint the predicate exists for.
        """
        guide = "docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md"
        stem_minted = (
            "docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md"
        )
        chained = (
            "docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939"
            "-verify-report-20260902-1555.md"
        )
        foreign = "docs/impl-guides/merged-review-v5-verify-report-20260902-1555.md"
        self.assertFalse(
            chain_head_violates(guide, stem_minted),
            "a stem-minted head for its own guide must be admitted",
        )
        self.assertFalse(
            chain_head_violates(guide, chained),
            "a chained head for its own guide must still be admitted",
        )
        self.assertTrue(
            chain_head_violates(guide, foreign),
            "a head whose scope stem belongs to another guide must still be refused",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_pre_admission_blocked_head_is_reachable_through_its_handoff(
        self,
    ) -> None:
        """`references/review-lifecycle.md` names two carriers of lineage — `**Source:**`
        and `## Handoff` `Source:` — and a `pre-admission-blocked-v1` report carries only
        the second, because a verifier blocked before admission writes no standalone
        header row. Reading one carrier and falling through to the filename proxy made
        every stem-minted blocked report unciteable as a chain head.

        Both directions, so the widening cannot become "any verification report".
        """
        guide = "docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md"
        blocked = (
            "docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md"
        )
        foreign = "docs/impl-guides/merged-review-v5-verify-report-20260902-1555.md"
        if not (ROOT / blocked).exists():
            self.skipTest(f"{blocked} is not present in this tree")
        self.assertFalse(
            chain_head_violates(guide, blocked),
            "a blocked report naming its guide only in `## Handoff` must be admitted",
        )
        self.assertTrue(
            chain_head_violates(guide, foreign),
            "reading the second carrier must not admit a head of another guide",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_chain_head_refusal_arms_still_bite(self) -> None:
        """The non-vacuity control for the widening above.

        A predicate that returned `False` unconditionally would pass the admitted half
        of the test above; these are the arms that would then fail.
        """
        guide = "docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md"
        without_marker = (
            "docs/impl-guides/stranded-work-recovery-impl-report-20260902-1500.md"
        )
        self.assertTrue(
            chain_head_violates(guide, without_marker),
            "the right stem without the `-verify-report-` role marker must be refused",
        )
        self.assertTrue(
            chain_head_violates(
                "", without_marker.replace("impl-report", "verify-report")
            ),
            "an empty guide value cannot resolve a stem, so a path-naming head violates",
        )
        self.assertTrue(
            chain_head_violates(
                "notmarkdown", "docs/impl-guides/a-verify-report-20260101-0000.md"
            ),
            "a guide value that is not a `.md` path violates rather than silently passing",
        )
        for none_value in ("none", "none — initial/full attempt"):
            with self.subTest(head=none_value):
                self.assertFalse(
                    chain_head_violates(guide, none_value),
                    "`none`, with or without a trailing reason, never violates",
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_synthesised_post_rule_violator_is_still_caught(self) -> None:
        # The discharge is an enumeration of exact paths, so a report authored after
        # the cutoff — dated 2099 here, precisely so no age comparison could ever
        # excuse it — gets no exemption from it.
        record, report = self.SYNTHESISED_VIOLATOR
        self.assertNotIn(record, CHAIN_HEAD_EXCEPTIONS)
        self.assertFalse(
            self._post_rule_gate_is_green(record, report),
            "a post-cutoff report naming a foreign guide's verification report as "
            "its chain head left the prospective guard green",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_widening_the_discharge_to_that_violator_is_what_would_pass_it(
        self,
    ) -> None:
        # The mutation that proves the test above measures the *enumeration* rather
        # than a predicate that merely happens to be red: name the synthesised report
        # in the map, with its own exact field values, and the guard turns green. If
        # it did not, the discharge route would be doing nothing here and deleting it
        # would be free.
        record, report = self.SYNTHESISED_VIOLATOR
        widened = dict(CHAIN_HEAD_EXCEPTIONS)
        widened[record] = {
            "head": _first_field_value(report, CHAIN_HEAD_FIELD) or "",
            "guide": _first_field_value(report, SOURCE_GUIDE_FIELD) or "",
            "reason": "mutation probe, never a committed entry",
            "finding": "docs/audits/probe.md#OP-01",
        }
        original = dict(CHAIN_HEAD_EXCEPTIONS)
        CHAIN_HEAD_EXCEPTIONS.clear()
        CHAIN_HEAD_EXCEPTIONS.update(widened)
        try:
            self.assertTrue(
                self._post_rule_gate_is_green(record, report),
                "an exact entry naming the violating report and its exact fields "
                "did not discharge it; the discharge route is not the thing "
                "carrying the two committed subjects",
            )
        finally:
            CHAIN_HEAD_EXCEPTIONS.clear()
            CHAIN_HEAD_EXCEPTIONS.update(original)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_changed_chain_head_field_retires_the_discharge(self) -> None:
        # The equality is the whole point of recording both halves: an entry naming a
        # report is not an exemption for whatever that report says next.
        record, report = self.SYNTHESISED_VIOLATOR
        original = dict(CHAIN_HEAD_EXCEPTIONS)
        CHAIN_HEAD_EXCEPTIONS[record] = {
            "head": (_first_field_value(report, CHAIN_HEAD_FIELD) or "") + " (edited)",
            "guide": _first_field_value(report, SOURCE_GUIDE_FIELD) or "",
            "reason": "mutation probe, never a committed entry",
            "finding": "docs/audits/probe.md#OP-01",
        }
        try:
            self.assertFalse(
                self._post_rule_gate_is_green(record, report),
                "an entry whose recorded `head` is not the report's own value still "
                "discharged it; the equality is not being read",
            )
        finally:
            CHAIN_HEAD_EXCEPTIONS.clear()
            CHAIN_HEAD_EXCEPTIONS.update(original)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_emptying_the_discharge_reddens_both_rules_it_carries(self) -> None:
        # The DoD's own falsifiability check: removing an entry must redden the
        # corresponding rule again. Both consumers are probed, because the discharge
        # is read in two places — the prospective guard and the `leaked` half of the
        # load-bearing pre-rule proof — and a fix applied to only one of them would
        # leave the gate red for the same reason it is red today.
        original = dict(CHAIN_HEAD_EXCEPTIONS)
        self.assertTrue(
            original,
            "CHAIN_HEAD_EXCEPTIONS is empty, so this mutation probes nothing; if the "
            "corpus no longer holds a discharged subject the whole route is dead "
            "code and should be removed together with this test",
        )
        CHAIN_HEAD_EXCEPTIONS.clear()
        try:
            for name in (
                "test_no_post_rule_report_violates_the_chain_head_rule",
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing",
            ):
                with self.subTest(rule=name):
                    result = unittest.TestResult()
                    ChainHeadInImplementationReportsTests(name).run(result)
                    self.assertFalse(
                        result.wasSuccessful(),
                        f"{name} stayed green with the discharge emptied, so the "
                        "enumeration is not what is carrying the committed subject",
                    )
        finally:
            CHAIN_HEAD_EXCEPTIONS.clear()
            CHAIN_HEAD_EXCEPTIONS.update(original)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_predicate_reads_none_and_the_two_measured_shapes(self) -> None:
        # Both directions, constructed rather than read from the live corpus, so
        # the predicate's correctness does not depend on which real reports
        # currently exist — the same non-vacuity shape the sibling classes above
        # use for their own predicates.
        guide = "docs/impl-guides/example-impl-guide-20260101-0000.md"
        same_guide_verify = (
            "docs/impl-guides/example-impl-guide-20260101-0000-verify-report-"
            "20260101-0100.md"
        )
        other_guide_verify = (
            "docs/impl-guides/other-report-impl-guide-20260101-0000-verify-report-"
            "20260101-0100.md"
        )
        # The measured four-of-five shape: the guide's own *parent* verify report
        # — the report whose `IV` produced `guide` in the first place — is a
        # strict prefix of `guide`'s own name, never the other way round, so it
        # never matches `guide`'s stem and fails here exactly as it does live.
        parent_verify = "docs/impl-guides/example-verify-report-20260101-0000.md"

        self.assertFalse(chain_head_violates(guide, "none"))
        self.assertFalse(chain_head_violates(guide, "`none`"))
        self.assertFalse(chain_head_violates(guide, f"`{same_guide_verify}`"))
        self.assertTrue(chain_head_violates(guide, f"`{other_guide_verify}`"))
        self.assertTrue(chain_head_violates(guide, f"`{parent_verify}`"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_predicate_is_visible_on_the_pre_rule_regression_proof(
        self,
    ) -> None:
        # Proves the pre-rule sweep genuinely depends on the predicate, the same
        # mutation-visibility shape used above: neutering the predicate so it
        # never flags a violation must redden the test that claims the rule is
        # load-bearing.
        original = chain_head_violates
        globals()["chain_head_violates"] = lambda guide, head: False
        try:
            result = unittest.TestResult()
            ChainHeadInImplementationReportsTests(
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "neutering chain_head_violates left the pre-rule regression "
                "proof green",
            )
        finally:
            globals()["chain_head_violates"] = original


SOURCE_INTEGRITY_RULE_COMMIT = "0864f06"


SOURCE_INTEGRITY_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")


SOURCE_INTEGRITY_FIELD = re.compile(
    r"^(\s*)-\s+\*\*Source-integrity evidence:?\*\*\s*(.*)$", re.IGNORECASE
)


PRE_RULE_SOURCE_INTEGRITY_REPORT_FLOOR = 11


PRE_RULE_SOURCE_INTEGRITY_VIOLATION_FLOOR = 11


SOURCE_INTEGRITY_MEASURED_REPORT = (
    "docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-"
    "impl-report-20260818-0249.md"
)


_RESIDUE_CATEGORIES = (
    ("worktree", re.compile(r"worktrees?\b(?!-wf)", re.IGNORECASE)),
    ("impl-save tag", re.compile(r"impl-save", re.IGNORECASE)),
    ("worktree-wf branch", re.compile(r"worktree-wf|\bwf_", re.IGNORECASE)),
)


_RESIDUE_DIGIT = re.compile(r"\d")


_RESIDUE_COMMAND_SPAN = re.compile(r"`(?:git|npm|python3|node)\b[^`]*`")


_RESIDUE_PROXIMITY_WINDOW = 80


def source_integrity_cell(text: str) -> str | None:
    """The full (possibly wrapped) `Source-integrity evidence` cell, or None when the
    report carries no such bullet at all.

    Read as a block, not a line, the same "field is a block" reason `tier_field_block`
    is: several committed cells wrap onto a 2-space-indented continuation line, exactly
    the shape the mandated template itself uses. A continuation line is any line
    indented deeper than the bullet's own dash; the block ends at the next line no
    deeper than that, a blank line, or end of text.
    """
    lines = text.splitlines()
    for start, line in enumerate(lines):
        opener = SOURCE_INTEGRITY_FIELD.match(line)
        if opener is None:
            continue
        indent = len(opener.group(1))
        parts = [opener.group(2)]
        for later in lines[start + 1 :]:
            if not later.strip():
                break
            depth = len(later) - len(later.lstrip())
            if depth <= indent:
                break
            parts.append(later.strip())
        return " ".join(part for part in parts if part).strip()
    return None


def _measures_category(cell: str, keyword: re.Pattern[str]) -> bool:
    """Whether `cell` pairs `keyword` with both a digit and a genuine command span (a
    backtick-quoted span opening with `git`, `npm`, `python3`, or `node` —
    `_RESIDUE_COMMAND_SPAN`) within `_RESIDUE_PROXIMITY_WINDOW` characters of that
    keyword's own match.

    Both are required. A bare digit with no backtick span anywhere nearby ("0
    worktrees") is unmeasured, and so is a bare digit next to a backtick span that only
    quotes a field name with no command verb inside it — the template's own
    `` `impl-save/*` `` / `` `worktree-wf_*` `` category labels are exactly that shape,
    which is why a cell reading the template's three field names next to three zeroes
    and no command still fails here.
    """
    for match in keyword.finditer(cell):
        start = max(0, match.start() - _RESIDUE_PROXIMITY_WINDOW)
        end = min(len(cell), match.end() + _RESIDUE_PROXIMITY_WINDOW)
        window = cell[start:end]
        if _RESIDUE_DIGIT.search(window) and _RESIDUE_COMMAND_SPAN.search(window):
            return True
    return False


def source_integrity_narrates(cell: str) -> bool:
    """Whether a `Source-integrity evidence` cell fails to measure all three
    Git-residue counts IMPL-01 requires — worktrees beyond the primary checkout,
    `impl-save/*` tags, and `worktree-wf_*` branches — each as a number paired with the
    command that produced it. True the instant any one of the three is missing that
    pairing, so a cell that measures two categories and narrates the third still
    violates.
    """
    return not all(
        _measures_category(cell, pattern) for _, pattern in _RESIDUE_CATEGORIES
    )


class SourceIntegrityGitResidueInImplementationReportsTests(unittest.TestCase):
    """IMPL-01 (`…-0341.md#IV-01`): no tracked post-rule implementation report's
    `Source-integrity evidence` cell may narrate Git-residue cleanliness in prose; each
    of the three residue counts — worktree, `impl-save/*` tag, `worktree-wf_*` branch —
    must be a measured number paired with the command that produced it. See the
    module-level comment above `SOURCE_INTEGRITY_RULE_COMMIT` for the subject set, the
    boundary, the (deliberately absent) exception mechanism, and what
    `source_integrity_narrates` catches.
    """

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        """Post-rule and pre-rule reports, each as `(path, cell text)`, for every
        tracked implementation report carrying a `Source-integrity evidence` bullet. A
        report with no such bullet is skipped, never failed.
        """
        corpus = tracked_report_corpus(
            SOURCE_INTEGRITY_RULE_COMMIT, role=SOURCE_INTEGRITY_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {SOURCE_INTEGRITY_RULE_COMMIT} does not "
                "resolve here; the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, str]] = []
        pre: list[tuple[str, str]] = []
        for source, target in zip(corpus, (post, pre), strict=True):
            for record, text in source:
                cell = source_integrity_cell(text)
                if cell is not None:
                    target.append((record, cell))
        return post, pre

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_post_rule_report_violates_the_source_integrity_rule(self) -> None:
        # Vacuous on the tree committed today — the post-rule set is empty, so all
        # non-vacuity comes from the frozen pre-rule corpus below plus the mutation
        # probe. The first real post-rule subject is this branch's own implementation
        # report, the moment it is staged: `paths_added_before` sees only committed
        # adds while `tracked_markdown_records()` reads `git ls-files`.
        post, _ = self.reports()
        for record, cell in post:
            with self.subTest(report=record):
                self.assertFalse(
                    source_integrity_narrates(cell),
                    f"{record}: `Source-integrity evidence` narrates Git residue "
                    f"instead of measuring it ({cell[:180]!r})",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing(self) -> None:
        post, pre = self.reports()
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_SOURCE_INTEGRITY_REPORT_FLOOR,
            f"the pre-rule set holds {len(pre)} report(s) carrying a "
            f"Source-integrity evidence bullet, below the "
            f"{PRE_RULE_SOURCE_INTEGRITY_REPORT_FLOOR} measured — that set cannot "
            "shrink legally",
        )
        violating = {
            record: cell for record, cell in pre if source_integrity_narrates(cell)
        }
        self.assertGreaterEqual(
            len(violating),
            PRE_RULE_SOURCE_INTEGRITY_VIOLATION_FLOOR,
            f"only {len(violating)} pre-rule report(s) would fail the "
            f"source-integrity rule, below the "
            f"{PRE_RULE_SOURCE_INTEGRITY_VIOLATION_FLOOR} measured — neither the "
            "predicate nor its boundary gate is doing anything measurable",
        )
        # The report `IV-01` names directly, pinned exactly so a rename or a move that
        # coincidentally left the counts unchanged still reddens here.
        self.assertIn(SOURCE_INTEGRITY_MEASURED_REPORT, violating)
        # None of this leaked into the post-rule set the prospective guard above
        # actually enforces. The subject is the *violating* dict, never the post-rule
        # set itself: that set grows by every report a later round writes, so
        # asserting it empty forbids the artifacts this contract exists to keep
        # honest.
        leaked = {
            record: cell for record, cell in post if source_integrity_narrates(cell)
        }
        self.assertEqual(
            leaked,
            {},
            "a post-rule report breaks the source-integrity rule",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_predicate_reads_measured_narrated_and_partial_cells(self) -> None:
        # Constructed rather than read from the live corpus, so the predicate's
        # correctness does not depend on which real reports currently exist — the
        # same non-vacuity shape the sibling classes above use for their own
        # predicates.
        measured = (
            "worktree count beyond the primary checkout: 0 "
            "(`git worktree list --porcelain | wc -l`); `impl-save/*` tag count: 0 "
            "(`git tag -l 'impl-save/*' | wc -l`); `worktree-wf_*` branch count: 0 "
            "(`git branch --list 'worktree-wf_*' | wc -l`)."
        )
        narrated = (
            "All eight agent worktrees were removed and `git worktree prune` run at "
            "each wave boundary; `git worktree list` shows only the primary "
            "checkout. All `impl-save/*` tags were deleted after their commits were "
            "merged."
        )
        # The gap between the measured clause and the two narrated ones has to clear
        # `_RESIDUE_PROXIMITY_WINDOW` on both sides, or the worktree count's own digit
        # and command would still be in reach of the other two keywords and the cell
        # would read as fully measured instead of partially so.
        partial = (
            "worktree count beyond the primary checkout: 0 "
            "(`git worktree list --porcelain | wc -l`). "
            "No numbers accompany the rest of this note, only a plain description of "
            "what happened during cleanup. No numbers accompany the rest of this "
            "note, only a plain description of what happened during cleanup. All "
            "`impl-save/*` tags and `worktree-wf_*` branches were removed."
        )
        # The card's own named edge case (`…-0341.md#IV-01`'s repair, IMPL-06): the
        # guide's own template (`start-impl/SKILL.md`) puts two of the three category
        # names in backticks — `` `impl-save/*` `` and `` `worktree-wf_*` `` — with no
        # command verb inside either span. A cell that reads those field names next to
        # three zeroes and names no command anywhere is exactly the shape that
        # defeated an earlier, looser `_RESIDUE_COMMAND_SPAN` (any backtick span
        # counted as "a command"); this fixture keeps the real backticks rather than
        # stripping them, so it exercises that shape instead of the unrelated
        # no-backticks-at-all case.
        template_field_names_alone = (
            "worktree count beyond the primary checkout: 0; `impl-save/*` tag count: "
            "0; `worktree-wf_*` branch count: 0"
        )

        self.assertFalse(source_integrity_narrates(measured))
        self.assertTrue(source_integrity_narrates(narrated))
        self.assertTrue(source_integrity_narrates(partial))
        self.assertTrue(source_integrity_narrates(template_field_names_alone))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_predicate_is_visible_on_the_pre_rule_regression_proof(
        self,
    ) -> None:
        # Proves the pre-rule sweep genuinely depends on the predicate, the same
        # mutation-visibility shape used above: neutering the predicate so it never
        # flags a violation must redden the test that claims the rule is load-bearing.
        original = source_integrity_narrates
        globals()["source_integrity_narrates"] = lambda cell: False
        try:
            result = unittest.TestResult()
            SourceIntegrityGitResidueInImplementationReportsTests(
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "neutering source_integrity_narrates left the pre-rule regression "
                "proof green",
            )
        finally:
            globals()["source_integrity_narrates"] = original


START_IMPL_SKILL = ROOT / "start-impl" / "SKILL.md"


SUMMARY_CELL_BULLET = re.compile(r"^-\s+\*\*([^:*]+):\*\*")


IMPLEMENTATION_REPORT_SOURCE_TEMPLATE = (
    "**Source:** `{exact guide path}`, "
    "`{exact previous verification-chain head path | `none`}`"
)


IMPLEMENTATION_REPORT_SOURCE_FIELD = re.compile(
    r"^\*\*Source:\*\*\s*(?P<value>.*)$", re.IGNORECASE
)


IMPLEMENTATION_REPORT_SOURCE_PROVENANCE = re.compile(
    r"^`(?P<guide>docs/impl-guides/[^`\r\n]+\.md)`,\s+"
    r"`(?P<head>none|docs/impl-guides/[^`\r\n]+-verify-report-\d{8}-\d{4}\.md)`$"
)


SUMMARY_SOURCE_GUIDE_FIELD = re.compile(
    r"^\s*-\s+\*\*Source guide:?\*\*\s*(?P<value>.*)$", re.IGNORECASE
)


SUMMARY_CHAIN_HEAD_FIELD = re.compile(
    r"^\s*-\s+\*\*Previous verification-chain head:?\*\*\s*(?P<value>.*)$",
    re.IGNORECASE,
)


HANDOFF_SOURCE_FIELD = re.compile(r"^-\s+Source:\s*(?P<value>.*)$", re.IGNORECASE)


EXACT_PROVENANCE_VALUE = re.compile(r"^(?:`(?P<code>[^`\r\n]+)`|(?P<plain>[^`\r\n]+))$")


IMPLEMENTATION_REPORT_SOURCE_RULE_COMMIT = "04fe5e83dd35c2a1f08d2b8f06ae681d6f22632c"


MANDATED_SUMMARY_CELL_FLOOR = 27


CELL_CLASSIFICATION: dict[str, str] = {
    "Source guide": "measurable",
    "Source report": "measurable",
    "Goal doc": "measurable",
    "First guide": "measurable",
    "Parent cycle": "measurable",
    "Severity floor": "measurable",
    "Start profile": "measurable",
    "Invocation mode": "measurable",
    "Verification feedback": "measurable",
    "Previous verification-chain head": "measurable",
    "Newest prior implementation evidence": "measurable",
    "Attempted card subset": "measurable",
    "Worker terminal receipts": "measurable",
    "Integration writer": "measurable",
    "Ownership result": "measurable",
    # The exit status a wave's gate returned when that wave ran. Like the other
    # execution-time cells below, re-running today would not reproduce it: the tree has
    # moved on, and this host's own readings for one unchanged module have spanned
    # 292.3, 158.8, 101.5 and 111.5 seconds. What the status is evidence *of* — that the
    # gate ran and what it said — is exactly the obligation `IV-08` added, and that
    # obligation is enforced by `wave_gate_record_defects` rather than by re-derivation.
    "Wave gate exit status": "narrative",
    # Per-machine state no committed artifact records: the counts cannot be
    # re-derived later on another host, which is the very reason IV-02 exists.
    "Installation": "narrative",
    "Result commit": "measurable",
    "Toolkit version": "measurable",
    "Runtime and workspace mode": "narrative",
    "Reasoning tier applied": "narrative",
    "Agent bases": "measurable",
    "Routing receipt": "measurable",
    "Cost vector": "narrative",
    "Baseline tests": "narrative",
    "Final tests": "narrative",
    "Branch coverage (changed files)": "narrative",
    "Mutation score (changed files)": "narrative",
    "Managed-probe capacity evidence": "narrative",
    "Managed-probe owner closeout": "narrative",
    "Source-integrity evidence": "measurable",
    "Final post-join global audit": "narrative",
    "Total cards": "measurable",
    "Cards merged (shared root cause)": "narrative",
}


def _start_impl_template_text() -> str:
    """The live `start-impl/SKILL.md` text. A bare module-level function, not an
    inlined `.read_text()` call, purely so the construction proof below can swap it
    for an in-memory mutated copy without touching the file on disk — the same
    monkeypatch shape `chain_head_violates` and `source_integrity_narrates` use above.
    """
    return START_IMPL_SKILL.read_text(encoding="utf-8")


def implementation_report_source_provenance(text: str) -> tuple[str, str] | None:
    """The exact guide and prior verification head from one standalone Source field.

    This is deliberately a producer-format reader over a supplied report string, not a
    corpus sweep: immutable implementation reports predate this field and must not be
    retrospectively reclassified by a newly introduced prospective contract.
    """
    values = _reader_visible_field_values(text, IMPLEMENTATION_REPORT_SOURCE_FIELD)
    if len(values) != 1:
        return None
    match = IMPLEMENTATION_REPORT_SOURCE_PROVENANCE.fullmatch(values[0])
    if match is None:
        return None
    return match.group("guide"), match.group("head")


def _reader_visible_field_values(text: str, pattern: re.Pattern[str]) -> list[str]:
    """Values from reader-visible one-line fields matched by ``pattern``."""
    return [
        match.group("value").strip()
        for line in reader_visible_markdown(text).visible
        if (match := pattern.match(line)) is not None
    ]


def _section_field_values(
    text: str, heading: str, pattern: re.Pattern[str]
) -> list[str]:
    """One field's values inside one unique reader-visible level-two section."""
    lines = reader_visible_markdown(text).visible
    starts = [index for index, line in enumerate(lines) if line == heading]
    if len(starts) != 1:
        return []
    start = starts[0]
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("## ")
        ),
        len(lines),
    )
    return [
        match.group("value").strip()
        for line in lines[start + 1 : end]
        if (match := pattern.match(line)) is not None
    ]


def _exact_provenance_value(value: str) -> str | None:
    """One unadorned or one-code-span value, never a path plus narrative prose."""
    match = EXACT_PROVENANCE_VALUE.fullmatch(value.strip())
    if match is None:
        return None
    return (match.group("code") or match.group("plain")).strip()


def implementation_report_source_errors(text: str) -> list[str]:
    """Binding errors for the prospective implementation-report Source contract."""
    source_values = _reader_visible_field_values(
        text, IMPLEMENTATION_REPORT_SOURCE_FIELD
    )
    if len(source_values) != 1:
        return [
            "expected exactly one standalone `Source:` field, "
            f"found {len(source_values)}"
        ]
    source = IMPLEMENTATION_REPORT_SOURCE_PROVENANCE.fullmatch(source_values[0])
    if source is None:
        return [
            "standalone `Source:` must name one exact guide and one exact previous "
            "verification-chain head (or `none`)"
        ]
    guide, head = source.group("guide"), source.group("head")
    errors: list[str] = []
    for label, pattern, expected in (
        ("Summary `Source guide`", SUMMARY_SOURCE_GUIDE_FIELD, guide),
        ("Summary `Previous verification-chain head`", SUMMARY_CHAIN_HEAD_FIELD, head),
    ):
        values = _section_field_values(text, "## Summary", pattern)
        if len(values) != 1:
            errors.append(f"expected exactly one {label} field, found {len(values)}")
        elif _exact_provenance_value(values[0]) != expected:
            errors.append(f"{label} does not equal standalone `Source:`")
    handoff_values = _section_field_values(text, "## Handoff", HANDOFF_SOURCE_FIELD)
    if len(handoff_values) != 1:
        errors.append(
            "expected exactly one `Source:` field inside `## Handoff`, "
            f"found {len(handoff_values)}"
        )
    elif _exact_provenance_value(handoff_values[0]) != guide:
        errors.append("Handoff `Source:` does not equal standalone `Source:` guide")
    return errors


def _implementation_report_source_fixture(guide: str, head: str) -> str:
    """One materialized new implementation-report header with compatible old fields."""
    return "\n".join(
        (
            "# Implementation Report — fixture",
            "",
            "**Delivery round:** 1 of 5",
            f"**Source:** `{guide}`, `{head}`",
            "",
            "## Summary",
            f"- **Source guide:** `{guide}`",
            f"- **Previous verification-chain head:** `{head}`",
            "",
            "## Handoff",
            f"- Source: `{guide}`",
        )
    )


def mandated_summary_cell_names(text: str) -> list[str]:
    """The exact `## Summary` cell names `text` (a `start-impl/SKILL.md`-shaped
    implementation-report template) mandates, in template order.

    Reads `section_body(text, "## Summary")` — line-anchored via `lines.index`, the
    same boundary the module comment above explains — then matches each line against
    `SUMMARY_CELL_BULLET`, mirroring the `awk`/`grep` measurement pattern exactly: a
    continuation line of a wrapped cell (`Reasoning tier applied`,
    `Managed-probe capacity evidence`) does not open with `- **name:**` and is not
    counted twice, same as `awk` counts it once.
    """
    body = section_body(text, "## Summary")
    names: list[str] = []
    for line in body.splitlines():
        match = SUMMARY_CELL_BULLET.match(line)
        if match:
            names.append(match.group(1))
    return names


def unclassified_mandated_cells(text: str) -> list[str]:
    """Mandated `## Summary` cells `text` carries that `CELL_CLASSIFICATION` does not
    cover, in template order. Empty when every mandated cell is classified — the
    fail-closed signal this card exists to add.
    """
    return [
        name
        for name in mandated_summary_cell_names(text)
        if name not in CELL_CLASSIFICATION
    ]


def _mutate_with_unclassified_summary_cell(text: str, name: str) -> str:
    """`text` with one extra `## Summary` bullet named `name` inserted immediately
    after the heading — the construction proof's payload. `name` is deliberately not a
    key of `CELL_CLASSIFICATION`, so the mutated text carries exactly one unclassified
    mandated cell. Operates on the string only; never touches a file.
    """
    lines = text.splitlines()
    insertion = lines.index("## Summary") + 1
    injected = f"- **{name}:** {{a bullet the template does not yet classify}}"
    return "\n".join(lines[:insertion] + [injected] + lines[insertion:])


class ImplementationReportSourceProvenanceTests(unittest.TestCase):
    """New implementation reports carry a standalone authoritative provenance field.

    The assertions are intentionally producer-scoped: the immutable corpus still has
    only legacy `Source guide` and Handoff forms, which remain readable but are not
    subjects of this prospective format contract.
    """

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_template_places_one_standalone_source_immediately_after_delivery_round(
        self,
    ) -> None:
        template = report_template_block(START_IMPL_SKILL, REPORT_TEMPLATE_ANCHOR)
        lines = template.splitlines()
        delivery_round = (
            "**Delivery round:** {N} of {bound} | `none` outside a Review Cycle"
        )
        delivery_index = lines.index(delivery_round)
        self.assertEqual(
            lines[delivery_index + 1],
            IMPLEMENTATION_REPORT_SOURCE_TEMPLATE,
            "the implementation-report template must place the standalone `Source:` "
            "field directly after `Delivery round`, before Summary provenance",
        )
        self.assertEqual(
            lines.count(IMPLEMENTATION_REPORT_SOURCE_TEMPLATE),
            1,
            "the implementation-report template must have exactly one authoritative "
            "top-level `Source:` field",
        )
        self.assertIn(
            "- **Source guide:** {path}",
            report_template_section(
                START_IMPL_SKILL, REPORT_TEMPLATE_ANCHOR, "## Summary"
            ),
            "retain `Source guide:` for readers that consume the existing Summary field",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_source_syntax_carries_initial_and_repair_chain_provenance(self) -> None:
        guide = "docs/impl-guides/example-impl-guide-20260823-1200.md"
        repair_head = (
            "docs/impl-guides/example-impl-guide-20260823-1200-"
            "verify-report-20260823-1300.md"
        )
        self.assertEqual(
            implementation_report_source_provenance(
                _implementation_report_source_fixture(guide, "none")
            ),
            (guide, "none"),
        )
        self.assertEqual(
            implementation_report_source_provenance(
                _implementation_report_source_fixture(guide, repair_head)
            ),
            (guide, repair_head),
        )
        self.assertEqual(
            implementation_report_source_errors(
                _implementation_report_source_fixture(guide, "none")
            ),
            [],
        )
        self.assertIsNone(
            implementation_report_source_provenance(
                _implementation_report_source_fixture(guide, "")
            ),
            "an authoritative Source field without an initial `none` or exact prior "
            "verification-report path is malformed",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_legacy_summary_and_handoff_forms_do_not_satisfy_the_new_field(
        self,
    ) -> None:
        guide = "docs/impl-guides/example-impl-guide-20260823-1200.md"
        legacy = "\n".join(
            (
                "# Implementation Report — historic fixture",
                "",
                "**Delivery round:** 1 of 5",
                "",
                "## Summary",
                f"- **Source guide:** `{guide}`",
                "",
                "## Handoff",
                f"- Source: `{guide}`",
            )
        )
        self.assertIsNone(implementation_report_source_provenance(legacy))


class ImplementationReportSourceBindingTests(unittest.TestCase):
    """Prospective staged implementation reports bind Source to their own metadata."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = tracked_report_corpus(
            IMPLEMENTATION_REPORT_SOURCE_RULE_COMMIT,
            role=CHAIN_HEAD_REPORT_ROLE,
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {IMPLEMENTATION_REPORT_SOURCE_RULE_COMMIT} "
                "does not resolve here; the prospective boundary cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_has_bound_standalone_source(self) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    implementation_report_source_errors(text),
                    [],
                    f"{record}: standalone implementation-report Source provenance "
                    "is missing, ambiguous, or disagrees with Summary/Handoff metadata",
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_staged_corpus_assertion_rejects_omission_and_metadata_mismatches(
        self,
    ) -> None:
        guide = "docs/impl-guides/example-impl-guide-20260823-1200.md"
        other_guide = "docs/impl-guides/other-impl-guide-20260823-1200.md"
        repair_head = (
            "docs/impl-guides/example-impl-guide-20260823-1200-"
            "verify-report-20260823-1300.md"
        )
        other_head = (
            "docs/impl-guides/other-impl-guide-20260823-1200-"
            "verify-report-20260823-1300.md"
        )
        initial = _implementation_report_source_fixture(guide, "none")
        repair = _implementation_report_source_fixture(guide, repair_head)
        source_line = f"**Source:** `{guide}`, `none`"
        cases = {
            "omitted Source": initial.replace(f"{source_line}\n", ""),
            "duplicate Source": initial.replace(
                "\n\n## Summary", f"\n{source_line}\n\n## Summary"
            ),
            "Summary guide mismatch": initial.replace(
                f"- **Source guide:** `{guide}`",
                f"- **Source guide:** `{other_guide}`",
            ),
            "Summary chain-head mismatch": repair.replace(
                f"- **Previous verification-chain head:** `{repair_head}`",
                f"- **Previous verification-chain head:** `{other_head}`",
            ),
            "Handoff guide mismatch": initial.replace(
                f"- Source: `{guide}`", f"- Source: `{other_guide}`"
            ),
            "non-exact Handoff guide": initial.replace(
                f"- Source: `{guide}`", f"- Source: `{guide}`, archival note"
            ),
        }
        original_corpus = globals()["tracked_report_corpus"]
        try:
            for case, text in cases.items():
                calls: list[tuple[str, object | None]] = []

                def staged_corpus(
                    boundary: str,
                    *,
                    _calls: list[tuple[str, object | None]] = calls,
                    _text: str = text,
                    **kwargs: object,
                ) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
                    _calls.append((boundary, kwargs.get("role")))
                    return (
                        [
                            (
                                "docs/impl-guides/example-impl-guide-20260823-1200-"
                                "impl-report-20260823-1400.md",
                                _text,
                            )
                        ],
                        [],
                    )

                globals()["tracked_report_corpus"] = staged_corpus
                with self.subTest(case=case):
                    result = unittest.TestResult()
                    ImplementationReportSourceBindingTests(
                        "test_every_post_rule_report_has_bound_standalone_source"
                    ).run(result)
                    self.assertFalse(
                        result.wasSuccessful(),
                        f"a staged post-rule report with {case} left the source "
                        "binding assertion green",
                    )
                    self.assertEqual(
                        calls,
                        [
                            (
                                IMPLEMENTATION_REPORT_SOURCE_RULE_COMMIT,
                                CHAIN_HEAD_REPORT_ROLE,
                            )
                        ],
                        "the regression proof did not route through the prospective "
                        "staged/corpus reader",
                    )
        finally:
            globals()["tracked_report_corpus"] = original_corpus


class MandatedSummaryCellClassificationTests(unittest.TestCase):
    """IMPL-05 (`…-1310-report-cell-class.md#OP-01`): every `## Summary` cell the live
    `start-impl/SKILL.md` template mandates carries an explicit `measurable`/`narrative`
    classification in `CELL_CLASSIFICATION`, derived from the template itself rather
    than a hardcoded list, and a cell the classification does not cover is a named
    failure. See the module-level comment above `START_IMPL_SKILL` for the
    classification criterion, the line-anchoring defect this replaces, and why
    `Total cards` is the new checked cell."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_derived_mandated_set_meets_the_measured_floor(self) -> None:
        cells = mandated_summary_cell_names(_start_impl_template_text())
        self.assertGreaterEqual(
            len(cells),
            MANDATED_SUMMARY_CELL_FLOOR,
            f"only {len(cells)} mandated `## Summary` cells were derived from the "
            f"live template, below the {MANDATED_SUMMARY_CELL_FLOOR} measured at "
            "this card's own commit — the line-anchored reader stopped matching",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_mandated_cell_carries_a_classification(self) -> None:
        unclassified = unclassified_mandated_cells(_start_impl_template_text())
        self.assertEqual(
            unclassified,
            [],
            "start-impl/SKILL.md's implementation-report template mandates a "
            f"`## Summary` cell with no measurable/narrative classification: "
            f"{unclassified!r}. Add it to CELL_CLASSIFICATION in "
            "tests/test_report_content_contract.py before this template edit ships.",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_classified_cell_names_a_real_value(self) -> None:
        for name, value in CELL_CLASSIFICATION.items():
            with self.subTest(cell=name):
                self.assertIn(value, ("measurable", "narrative"))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_template_edit_adding_an_unclassified_cell_fails_named_and_not_by_sitting_beside(
        self,
    ) -> None:
        # The load-bearing proof: the classification must be wired to the LIVE
        # template, not merely sit next to the guard. This mutates only an in-memory
        # copy of the template text — `start-impl/SKILL.md` on disk is never touched,
        # and a sibling agent owns that file this round.
        injected_name = "Newly Added Probe Ceiling"
        self.assertNotIn(
            injected_name,
            CELL_CLASSIFICATION,
            "the fixture's injected cell name collides with a real classified cell; "
            "pick a name this suite does not already cover",
        )
        original_text = _start_impl_template_text()
        self.assertEqual(
            unclassified_mandated_cells(original_text),
            [],
            "the live template already carries an unclassified cell before the "
            "construction proof even runs; fix that first",
        )
        mutated_text = _mutate_with_unclassified_summary_cell(
            original_text, injected_name
        )
        self.assertIn(
            injected_name,
            unclassified_mandated_cells(mutated_text),
            "adding a bullet to the template's `## Summary` section did not surface "
            "as an unclassified cell — the classification is not wired to the live "
            "template",
        )

        original_provider = globals()["_start_impl_template_text"]
        globals()["_start_impl_template_text"] = lambda: mutated_text
        try:
            result = unittest.TestResult()
            MandatedSummaryCellClassificationTests(
                "test_every_mandated_cell_carries_a_classification"
            ).run(result)
        finally:
            globals()["_start_impl_template_text"] = original_provider

        self.assertFalse(
            result.wasSuccessful(),
            "adding a bullet to the template's `## Summary` section left the "
            "classification-coverage test green — a template edit orphaned a cell "
            "with nothing failing, the exact defect this card exists to close",
        )
        self.assertEqual(len(result.failures), 1)
        self.assertIn(injected_name, result.failures[0][1])


TOTAL_CARDS_RULE_COMMIT = "0308401"


TOTAL_CARDS_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")


TOTAL_CARDS_FIELD = re.compile(
    r"^(\s*)-\s+\*\*Total cards:?\*\*\s*(.*)$", re.IGNORECASE
)


TOTAL_CARDS_LEADING_NUMBER = re.compile(r"^`?(\d+)`?")


CARD_RESULTS_ROW = re.compile(r"^\|\s*`[^`]*#IMPL-[0-9A-Za-z]+`\s*\|")


PRE_RULE_TOTAL_CARDS_REPORT_FLOOR = 27


PRE_RULE_TOTAL_CARDS_VIOLATION_FLOOR = 1


TOTAL_CARDS_MEASURED_REPORT = (
    "docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-"
    "impl-report-20260806-2110.md"
)


def total_cards_value(text: str) -> int | None:
    """The leading integer of a report's `Total cards` cell, or None when the report
    carries no such bullet, or its value does not open with a number — a report
    carrying only prose there (none measured today) is a different rule's subject.
    """
    value = _first_field_value(text, TOTAL_CARDS_FIELD)
    if value is None:
        return None
    match = TOTAL_CARDS_LEADING_NUMBER.match(value.strip())
    return int(match.group(1)) if match else None


def card_results_row_count(text: str) -> int:
    """The number of `## Card results` table rows in `text` — every line whose first
    column is a backtick-quoted `...#IMPL-...` ref. See `CARD_RESULTS_ROW`'s own
    comment for why this cannot double-count a `## Probe results` row."""
    return sum(1 for line in text.splitlines() if CARD_RESULTS_ROW.match(line))


def total_cards_disagrees(text: str) -> bool:
    """Whether `text`'s `Total cards` leading number disagrees with its own `## Card
    results` row count. False when `text` carries no `Total cards` bullet, or one
    without a leading number — a different rule's subject, not this one's."""
    total = total_cards_value(text)
    if total is None:
        return False
    return total != card_results_row_count(text)


class TotalCardsAgreesWithCardResultsInImplementationReportsTests(unittest.TestCase):
    """IMPL-05: no tracked post-rule implementation report's `Total cards` leading
    number may disagree with its own `## Card results` row count. See the
    module-level comment above `TOTAL_CARDS_RULE_COMMIT` for the subject set, the
    boundary, the (deliberately absent) exception mechanism, and the real pre-rule
    violator this sweep measured."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        """Post-rule and pre-rule reports, each as `(path, full report text)`, for
        every tracked implementation report carrying a `Total cards` bullet with a
        leading number. A report without one is skipped, never failed."""
        corpus = tracked_report_corpus(
            TOTAL_CARDS_RULE_COMMIT, role=TOTAL_CARDS_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {TOTAL_CARDS_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post, pre = corpus
        return (
            [entry for entry in post if total_cards_value(entry[1]) is not None],
            [entry for entry in pre if total_cards_value(entry[1]) is not None],
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_post_rule_report_disagrees_with_its_own_card_results_count(
        self,
    ) -> None:
        # Vacuous on the tree committed today; non-vacuity comes from the frozen
        # pre-rule corpus below plus the mutation self-probe. The first real post-rule
        # subject is this branch's own implementation report, the moment it is
        # staged: `paths_added_before` sees only committed adds while
        # `tracked_markdown_records()` reads `git ls-files`.
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertFalse(
                    total_cards_disagrees(text),
                    f"{record}: `Total cards` ({total_cards_value(text)}) "
                    f"disagrees with its own `## Card results` row count "
                    f"({card_results_row_count(text)})",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing(self) -> None:
        post, pre = self.reports()
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_TOTAL_CARDS_REPORT_FLOOR,
            f"the pre-rule set holds {len(pre)} report(s) carrying a Total cards "
            f"bullet, below the {PRE_RULE_TOTAL_CARDS_REPORT_FLOOR} measured — that "
            "set cannot shrink legally",
        )
        violating = {record for record, text in pre if total_cards_disagrees(text)}
        self.assertGreaterEqual(
            len(violating),
            PRE_RULE_TOTAL_CARDS_VIOLATION_FLOOR,
            f"only {len(violating)} pre-rule report(s) would fail the Total-cards "
            f"rule, below the {PRE_RULE_TOTAL_CARDS_VIOLATION_FLOOR} measured — "
            "neither the predicate nor its boundary gate is doing anything "
            "measurable",
        )
        # The measured report named directly, so a rename or a move that
        # coincidentally left the counts unchanged still reddens here.
        self.assertIn(TOTAL_CARDS_MEASURED_REPORT, violating)
        leaked = {record for record, text in post if total_cards_disagrees(text)}
        self.assertEqual(
            leaked,
            set(),
            "a post-rule report breaks the Total-cards agreement rule",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_predicate_reads_agreeing_and_disagreeing_and_absent_cells(
        self,
    ) -> None:
        # Constructed rather than read from the live corpus, so the predicate's
        # correctness does not depend on which real reports currently exist — the
        # same non-vacuity shape the sibling classes above use for their own
        # predicates.
        agreeing = (
            "- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0\n\n"
            "## Card results\n\n"
            "| Card | Outcome | Evidence |\n"
            "|------|---------|----------|\n"
            "| `docs/impl-guides/g.md#IMPL-01` | implemented | `abc123` |\n"
            "| `docs/impl-guides/g.md#IMPL-02` | implemented | `abc123` |\n"
            "| `docs/impl-guides/g.md#IMPL-03` | implemented | `abc123` |\n"
        )
        disagreeing = (
            "- **Total cards:** 1 (`IMPL-1` of the `…-2039` guide, which itself "
            "re-records four cards of `…-1517.md`) | ✅ 1 | ❌ 0 | ⏸️ 0\n\n"
            "## Card results\n\n"
            "| Card | Outcome | Evidence |\n"
            "|------|---------|----------|\n"
            "| `docs/impl-guides/g.md#IMPL-02` | implemented | `abc123` |\n"
            "| `docs/impl-guides/g.md#IMPL-03` | implemented | `abc123` |\n"
            "| `docs/impl-guides/g.md#IMPL-06` | implemented | `abc123` |\n"
            "| `docs/impl-guides/g.md#IMPL-09` | implemented | `abc123` |\n"
        )
        no_bullet = "## Card results\n\n| `docs/impl-guides/g.md#IMPL-01` | implemented | `abc123` |\n"
        prose_only = "- **Total cards:** several, see below\n\n## Card results\n\n"

        self.assertFalse(total_cards_disagrees(agreeing))
        self.assertTrue(total_cards_disagrees(disagreeing))
        self.assertFalse(total_cards_disagrees(no_bullet))
        self.assertFalse(total_cards_disagrees(prose_only))
        self.assertEqual(total_cards_value(disagreeing), 1)
        self.assertEqual(card_results_row_count(disagreeing), 4)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_predicate_is_visible_on_the_pre_rule_regression_proof(
        self,
    ) -> None:
        # Proves the pre-rule sweep genuinely depends on the predicate: neutering it
        # so it never flags a violation must redden the test that claims the rule is
        # load-bearing — the same mutation-visibility shape the sibling classes above
        # use for their own predicates.
        original = total_cards_disagrees
        globals()["total_cards_disagrees"] = lambda text: False
        try:
            result = unittest.TestResult()
            TotalCardsAgreesWithCardResultsInImplementationReportsTests(
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "neutering total_cards_disagrees left the pre-rule regression proof "
                "green",
            )
        finally:
            globals()["total_cards_disagrees"] = original


PROBE_TABLE_RULE_COMMIT = "25eeead"


PROBE_TABLE_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")


PROBE_RESULTS_HEADING = "## Probe results"


IMPL_VERIFY_SKILL = ROOT / "impl-verify" / "SKILL.md"


IMPL_GUIDE_SKILL = ROOT / "impl-guide" / "SKILL.md"


LIFECYCLE_CONTRACT = ROOT / "references" / "review-lifecycle.md"


GOAL_LOOP_CONTRACT = ROOT / "references" / "goal-loop.md"


REPORT_TEMPLATE_ANCHOR = "# Implementation Report — {guide name}"


PROBE_TEMPLATE_ROW = re.compile(r"^\|\s*`([A-Za-z][A-Za-z0-9]*)-[0-9A-Za-z]+`\s*\|")


LIFECYCLE_PROBE_TERM = re.compile(r"the admissible form is the ([a-z]+ probe):")


LIFECYCLE_REDDENED_TERM = re.compile(r"the predicted ([a-z]+) test set")


LANDED_DECISION_HEADING = re.compile(r"^## Finding decisions\s*$", re.MULTILINE)


LANDED_BULLET_START = re.compile(
    r"^-\s+`landed`\s+closes a finding no card planned\b", re.MULTILINE
)


LANDED_READER_ANCHOR = "closes a finding no card planned"


LANDED_READER_WINDOW = 1200


LANDED_READER_PHRASES = (
    "same pass",
    "in the pass",
    "who judges",
    "at the moment",
)


LANDED_CONTENT_SEARCH = re.compile(
    r"`git log -S'<exact string>'` content search for a symbol the fix introduced or removed"
)


LANDED_DIFFERENTIAL_READING = re.compile(
    r"proves the commit differentially by `Read how` at `<commit>\^` and `<commit>` with different values"
)


LANDED_NOT_FOUND = re.compile(
    r"reports `NOT-FOUND` if none, never a plausible wrong SHA"
)


LANDED_SHA_PROVENANCE = re.compile(
    r"SHAs written into artifacts are read from Git, never typed: bare `git rev-parse --verify <40-hex>` "
    r"exits 0 and echoes any well-formed 40-hex string, so a fabricated SHA is shape-valid; use peeled "
    r"`\^\{commit\}` resolution \(`git cat-file -e <sha>\^\{commit\}`\)"
)


LANDED_FALLBACK_PASS = re.compile(
    r"\b(?:a\s+)?(?:later|subsequent|another)\s+"
    r"(?:collection|judging|review|verification|assessment)\s+pass\b",
    re.IGNORECASE,
)


LANDED_EMPTY_TAILS = re.compile(
    r"\b(?:leave|keep|make|set|omit|skip|defer)\s+(?:all\s+)?(?:the\s+)?"
    r"(?:three\s+)?tail\s+(?:cells?|fields?)(?:\s+(?:blank|empty|unfilled|omitted))?\b",
    re.IGNORECASE,
)


LANDED_TYPED_SHA = re.compile(
    r"\b(?:type|write|invent|fabricate|enter|supply|guess)\s+(?:a\s+)?"
    r"(?:plausible|shape[- ]valid|well[- ]formed|valid|guessed)?\s*"
    r"(?:delivery\s+)?(?:commit(?:\s+SHA)?|SHA)\b",
    re.IGNORECASE,
)


IMPL_GUIDE_STEP_ONE = re.compile(
    r"^### Step 1: Parse the source report\s*$", re.MULTILINE
)


IMPL_GUIDE_STEP_TWO = re.compile(r"^### Step 2:\s+", re.MULTILINE)


IMPL_GUIDE_TRIAGE_ITEM_SIX = re.compile(
    r"^6\.\s+\*\*Triage each finding that clears the severity filter above:.*?"
    r"(?=^\d+\.\s|\Z)",
    re.MULTILINE | re.DOTALL,
)


def landed_unit_has_contradictory_fallback(unit: str) -> bool:
    """Detect a later-pass fallback that voids the owned landed decision unit."""
    return bool(
        LANDED_FALLBACK_PASS.search(unit)
        and (LANDED_EMPTY_TAILS.search(unit) or LANDED_TYPED_SHA.search(unit))
    )


def landed_published_reader(text: str) -> bool:
    """Faithfully run EFF-01's immutable 1,200-character source reader."""
    try:
        anchor = text.index(LANDED_READER_ANCHOR)
    except ValueError as error:
        raise AssertionError(
            f"{LIFECYCLE_CONTRACT}: the published landed reader anchor moved"
        ) from error
    bounded = text[anchor : anchor + LANDED_READER_WINDOW]
    return any(phrase in bounded for phrase in LANDED_READER_PHRASES)


def visible_markdown_text(text: str) -> str:
    """Text a Markdown reader sees, excluding comments and fenced payloads."""

    return " ".join(
        child.content
        for token in TABLE_MARKDOWN.parse(text)
        if token.type == "inline"
        for child in token.children or ()
        if child.type in {"text", "code_inline"}
    )


def operative_instruction_text(text: str) -> str:
    """Reader-visible prose that can carry an instruction, never a literal marker."""

    return " ".join(
        child.content
        for token in TABLE_MARKDOWN.parse(text)
        if token.type == "inline"
        for child in token.children or ()
        if child.type == "text"
    )


def markdown_operational_unit_spans(text: str) -> tuple[tuple[int, int], ...]:
    """List items and standalone paragraphs that can carry an active instruction."""

    lines = text.splitlines(keepends=True)
    tokens = TABLE_MARKDOWN.parse(text)
    list_spans = [
        (
            sum(map(len, lines[: token.map[0]])),
            sum(map(len, lines[: token.map[1]])),
        )
        for token in tokens
        if token.type == "list_item_open" and token.map is not None
    ]
    paragraph_spans = [
        (
            sum(map(len, lines[: token.map[0]])),
            sum(map(len, lines[: token.map[1]])),
        )
        for token in tokens
        if token.type == "paragraph_open"
        and token.map is not None
        and not any(
            item_start <= token.map[0] < item_end
            for item_start, item_end in (
                token.map
                for token in tokens
                if token.type == "list_item_open" and token.map
            )
        )
    ]
    return tuple(sorted({*list_spans, *paragraph_spans}))


def landed_normative_unit_spans(
    text: str, phrases: tuple[str, ...]
) -> tuple[tuple[int, int], ...]:
    """All reader-visible operative units that would produce landed tail cells."""

    return tuple(
        (start, end)
        for start, end in markdown_operational_unit_spans(text)
        if (
            (visible := " ".join(visible_markdown_text(text[start:end]).split()))
            and "landed" in visible
            and "three tail cells" in visible
            and any(phrase in visible for phrase in phrases)
        )
    )


def impl_guide_triage_item_six() -> str:
    """Read the acting Step 1/item 6 instruction and fail closed if it moves."""
    text = IMPL_GUIDE_SKILL.read_text(encoding="utf-8")
    step_one = IMPL_GUIDE_STEP_ONE.search(text)
    step_two = IMPL_GUIDE_STEP_TWO.search(text)
    if step_one is None or step_two is None or step_two.start() <= step_one.end():
        raise AssertionError(
            f"{IMPL_GUIDE_SKILL}: Step 1 boundaries are missing or out of order"
        )
    section = text[step_one.end() : step_two.start()]
    matches = list(IMPL_GUIDE_TRIAGE_ITEM_SIX.finditer(section))
    if len(matches) != 1:
        raise AssertionError(
            f"{IMPL_GUIDE_SKILL}: expected one acting Step 1 item 6, found "
            f"{len(matches)}"
        )
    return " ".join(matches[0].group(0).split())


def landed_decision_bullet_span(text: str) -> tuple[int, int]:
    """Locate the owned landed list item and fail closed on a moved anchor."""
    headings = list(LANDED_DECISION_HEADING.finditer(text))
    if len(headings) != 2:
        raise AssertionError(
            f"{LIFECYCLE_CONTRACT}: expected the two decision headings and found "
            f"{len(headings)}; the landed contract's second-heading anchor moved"
        )
    section_start = headings[1].end()
    next_heading = re.search(r"^##\s+", text[section_start:], re.MULTILINE)
    if next_heading is None:
        raise AssertionError(
            f"{LIFECYCLE_CONTRACT}: the second Finding decisions section has no end"
        )
    section_end = section_start + next_heading.start()
    lines = text.splitlines(keepends=True)
    heading_line = text.count("\n", 0, headings[1].start())
    next_heading_line = text.count("\n", 0, section_end)
    tokens = TABLE_MARKDOWN.parse(text)
    matches = [
        token
        for token in tokens
        if token.type == "list_item_open"
        and token.map is not None
        and heading_line < token.map[0] < next_heading_line
        and LANDED_BULLET_START.match(lines[token.map[0]]) is not None
    ]
    if len(matches) != 1:
        raise AssertionError(
            f"{LIFECYCLE_CONTRACT}: the landed bullet after the second heading "
            f"resolved {len(matches)} times; refusing an empty/ambiguous subject"
        )
    start_line, end_line = matches[0].map
    return sum(map(len, lines[:start_line])), sum(map(len, lines[:end_line]))


def landed_decision_bullet(text: str | None = None) -> str:
    """Read the landed contract after the second decision heading, fail closed."""
    if text is None:
        text = LIFECYCLE_CONTRACT.read_text(encoding="utf-8")
    start, end = landed_decision_bullet_span(text)
    return " ".join(text[start:end].split())


def landed_published_reader_matches_owned_unit(text: str) -> bool:
    """Constrain the published reader's match to the anchored landed list item."""
    unit_start, unit_end = landed_decision_bullet_span(text)
    try:
        reader_start = text.index(LANDED_READER_ANCHOR)
    except ValueError as error:
        raise AssertionError(
            f"{LIFECYCLE_CONTRACT}: the published landed reader anchor moved"
        ) from error
    if not unit_start <= reader_start < unit_end:
        raise AssertionError(
            f"{LIFECYCLE_CONTRACT}: the published reader no longer anchors inside "
            "the owned landed list item"
        )
    owned_window = text[
        reader_start : min(reader_start + LANDED_READER_WINDOW, unit_end)
    ]
    raw_matches = {phrase for phrase in LANDED_READER_PHRASES if phrase in owned_window}
    visible = operative_instruction_text(owned_window)
    return bool(raw_matches) and all(phrase in visible for phrase in raw_matches)


PRE_RULE_PROBE_CLAIM_REPORT_FLOOR = 31


PRE_RULE_PROBE_TABLE_VIOLATION_FLOOR = 10


PROBE_TABLE_MEASURED_REPORT = (
    "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-"
    "impl-report-20260819-0109.md"
)


PROBE_TABLE_STRUCTURAL_CONTROL_REPORT = (
    "docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-"
    "impl-report-20260806-2110.md"
)


PROBE_TABLE_EXCEPTIONS: dict[str, dict[str, str]] = {}


# Narrowing the claim source to the report's structural `## Probe results` section
# removes 15 reports and 15 violations whose only matching word lived elsewhere in
# the document.  The remeasurement at `98ac37b` leaves 31 claim carriers and 10
# historical violations, so both floors remain live.  It also discharges the sole
# former exception: that report's empty Probe-results section claims nothing; its
# later ordinary prose merely discusses something that reddened.
EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS: dict[str, dict[str, str]] = {}


def empty_probe_table_claim_discharged(record: str | None, text: str) -> bool:
    """Whether `record`'s empty-table prose claim is the exact one a reviewed entry
    discharges.

    The recorded `claims` value must equal the report's current derived claim spans
    joined verbatim; an entry naming a report is never an exemption for whatever that
    report says next.  A record absent from the constant is never discharged.
    """
    if record is None:
        return False
    waiver = EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS.get(record)
    if waiver is None:
        return False
    return waiver["claims"] == ",".join(probe_evidence_claims(text))


# OP-14 (`…-1003-round-13-package.md`): one post-rule implementation report carries
# fifteen `## Probe results` rows and not one of them is the canonical v1 payload, and
# the sweep that would catch it asserts over an empty set on a clean tree because the
# report is already settled by the time the rule module is unchanged. The exact
# `EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS` precedent, for row-level payload
# violations rather than an empty table: keyed by the exact report path, recording the
# violation strings verbatim and the commit that made the report immutable. Never
# consumed by widening `decode_probe_payload` or relaxing `report_payload_violations`
# themselves — both stay pure structural readers — so a waiver here only ever narrows
# what a *consumer* of their (unwidened) output treats as already-reviewed.
NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS: dict[str, dict[str, str | tuple[str, ...]]] = {
    (
        "docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-"
        "20260904-0424.md"
    ): {
        "violations": (
            "row 1: payload is absent or is not the canonical v1 representation",
            "row 2: payload has an unmatched Markdown code delimiter",
            "row 3: payload is absent or is not the canonical v1 representation",
            "row 4: payload is absent or is not the canonical v1 representation",
            "row 5: payload is absent or is not the canonical v1 representation",
            "row 6: payload is absent or is not the canonical v1 representation",
            "row 7: payload has an unmatched Markdown code delimiter",
            "row 8: payload is absent or is not the canonical v1 representation",
            "row 9: payload is absent or is not the canonical v1 representation",
            "row 10: payload is absent or is not the canonical v1 representation",
            "row 11: payload is absent or is not the canonical v1 representation",
            "row 12: payload is absent or is not the canonical v1 representation",
            "row 13: payload is absent or is not the canonical v1 representation",
            "row 14: payload has an unmatched Markdown code delimiter",
            "row 15: payload has an unmatched Markdown code delimiter",
        ),
        "adding_commit": "fa057b88b4dd84e2b52fd61927abc6fd986907f2",
    },
}


def payload_violations_discharged(record: str | None, violations: list[str]) -> bool:
    """Whether `record`'s current row-level payload `violations` are exactly the ones
    a reviewed entry discharges.

    The recorded `violations` tuple must equal the live list verbatim, in order; an
    entry naming a report is never a waiver for a different violation set. A record
    absent from the constant is never discharged, and neither is a partial match.
    """
    if record is None:
        return False
    waiver = NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS.get(record)
    if waiver is None:
        return False
    recorded = waiver["violations"]
    if not isinstance(recorded, tuple):
        return False
    return recorded == tuple(violations)


@functools.cache
def probe_results_template_section() -> str:
    """The `## Probe results` block of `start-impl/SKILL.md`'s report template."""
    return report_template_section(
        START_IMPL_SKILL, REPORT_TEMPLATE_ANCHOR, PROBE_RESULTS_HEADING
    )


@functools.cache
def mandated_probe_columns() -> tuple[str, ...]:
    """The column labels the report template's `## Probe results` table mandates."""
    table = report_section_table(
        probe_results_template_section(), PROBE_RESULTS_HEADING
    )
    if table is not None:
        return table.columns
    raise AssertionError(
        f"{START_IMPL_SKILL}: the `## Probe results` template carries no table header; "
        "the mandated columns cannot be derived and this guard has no subject"
    )


@functools.cache
def probe_identifier_pattern() -> re.Pattern[str]:
    """`PROBE-<id>`, with the prefix read out of the template row's own first cell."""
    for line in probe_results_template_section().splitlines():
        match = PROBE_TEMPLATE_ROW.match(line)
        if match:
            prefix = re.escape(match.group(1))
            return re.compile(rf"\b{prefix}-[0-9A-Za-z][0-9A-Za-z._-]*\b")
    raise AssertionError(
        f"{START_IMPL_SKILL}: the `## Probe results` template carries no example row, "
        "so the probe-identifier shape cannot be derived"
    )


@functools.cache
def revert_probe_terms() -> tuple[str, str]:
    """The probe noun phrase and its outcome word, read out of the lifecycle contract.

    Both come from the bullets of `references/review-lifecycle.md` that *define* the
    revert probe, normalized through a whitespace join first because a Markdown soft
    wrap splits either clause across two source lines. A clause that no longer resolves
    raises rather than returning a default: this vocabulary is the whole subject set, and
    a silent empty derivation is the failure mode this guard exists to make impossible.
    """
    text = " ".join(LIFECYCLE_CONTRACT.read_text(encoding="utf-8").split())
    noun = LIFECYCLE_PROBE_TERM.search(text)
    outcome = LIFECYCLE_REDDENED_TERM.search(text)
    if noun is None or outcome is None:
        raise AssertionError(
            f"{LIFECYCLE_CONTRACT}: the revert-probe definition no longer carries the "
            "clauses this guard derives its vocabulary from; move the derivation with "
            "the contract rather than typing the words here"
        )
    return noun.group(1), outcome.group(1)


@functools.cache
def probe_claim_patterns() -> tuple[re.Pattern[str], ...]:
    """The three admitted shapes of a probe-evidence claim, each derived at read time."""
    noun, outcome = revert_probe_terms()
    spaced = noun.replace(" ", r"\s+")
    return (
        probe_identifier_pattern(),
        re.compile(rf"\b{spaced}s?\b", re.IGNORECASE),
        re.compile(rf"\b{outcome}\b", re.IGNORECASE),
    )


def without_non_probe_table_text(document: ReaderVisibleMarkdown) -> list[str]:
    """Blank fully valid direct-evidence tables and structurally claimed Probe rows."""
    visible = list(document.visible)
    sections = (
        (PROBE_RESULTS_HEADING, mandated_probe_columns(), True),
        (
            "## Card walk",
            mandated_report_columns(
                START_IMPL_SKILL, REPORT_TEMPLATE_ANCHOR, "## Card walk"
            ),
            False,
        ),
        (
            "## Falsifiability samples",
            mandated_report_columns(
                IMPL_VERIFY_SKILL,
                VERIFICATION_TEMPLATE_ANCHOR,
                "## Falsifiability samples",
            ),
            False,
        ),
    )
    for heading, expected_columns, probe_rows_claim in sections:
        bounds = exact_h2_section_bounds(document.visible, heading)
        if bounds is None:
            continue
        start, end = bounds
        match = markdown_table_match(document, start, end)
        if match is None:
            continue
        if has_detached_table_fragment(document, match, end):
            continue
        table = validated_report_table(match)
        if probe_rows_claim:
            if match.table.columns != expected_columns:
                continue
            table_end = match.end
        elif (
            table is None
            or table.columns != expected_columns
            or (heading == "## Falsifiability samples" and not table.rows)
        ):
            continue
        else:
            table_end = match.end
        for index in range(match.start, table_end):
            visible[index] = ""
    return visible


def masked_inline_block(content: str) -> str:
    """Apply the guard's inline visibility rules to one original Markdown block."""
    for pattern in (GUARD.HTML_COMMENT, GUARD.STRIKETHROUGH):
        content = pattern.sub(GUARD._mask_reader_invisible, content)
    return content


@functools.lru_cache(maxsize=512)
def reader_visible_probe_claim_text(text: str) -> str:
    """Visible claim text structurally inside the report's Probe-results section.

    Parser-recognized rows are still masked because ``probe_results_has_data_row``
    reads them structurally. Detached fragments and ordinary prose remain visible, so
    moving a malformed row outside the table does not make its claim disappear.
    """
    document = reader_visible_markdown(text)
    bounds = exact_h2_section_bounds(document.visible, PROBE_RESULTS_HEADING)
    if bounds is None:
        return ""
    section_start, section_end = bounds
    table_masked = without_non_probe_table_text(document)
    hidden_table_lines = {
        index
        for index, (before, after) in enumerate(
            zip(document.visible, table_masked, strict=True)
        )
        if before != after
    }
    parts: list[str] = []
    blockquote_depth = 0
    environment: dict[str, Any] = {}
    for token in GUARD._COMMONMARK.parse(text, environment):
        if token.type == "blockquote_open":
            blockquote_depth += 1
            continue
        if token.type == "blockquote_close":
            blockquote_depth -= 1
            continue
        if token.type != "inline" or blockquote_depth:
            continue
        content = token.content
        if token.map is None:
            continue
        start, end = token.map
        indexes = tuple(range(start, end))
        if not indexes or not all(
            section_start < index < section_end for index in indexes
        ):
            continue
        if any(index in document.quoted for index in indexes):
            continue
        content_lines = content.split("\n")
        if all(index in hidden_table_lines for index in indexes):
            continue
        if len(content_lines) == len(indexes):
            content = "\n".join(
                "" if index in hidden_table_lines else line
                for index, line in zip(indexes, content_lines, strict=True)
            )
        content = masked_inline_block(content)
        for inline in GUARD._COMMONMARK.parseInline(content, environment):
            if inline.type != "inline":
                continue
            parts.append(_inline_reader_text(inline.children or [], include_code=False))
            parts.append("\n")
    return "".join(parts)


def probe_results_has_data_row(text: str) -> bool:
    """Whether the one Probe table has any row after its header and delimiter."""
    section = report_table_match(text, PROBE_RESULTS_HEADING)
    return section is not None and bool(section[3].table.rows)


def probe_evidence_claims(text: str) -> list[str]:
    """Every span by which `text` claims revert-probe evidence of its own run."""
    found: list[str] = []
    claim_text = reader_visible_probe_claim_text(text)
    for pattern in probe_claim_patterns():
        found.extend(pattern.findall(claim_text))
    return found


def claims_probe_evidence(text: str) -> bool:
    """A data row or one derived prose/identity claim; table scaffolding is neither."""
    section = report_table_match(text, PROBE_RESULTS_HEADING)
    detached_row = section is not None and has_detached_table_fragment(
        section[0], section[3], section[2]
    )
    return (
        probe_results_has_data_row(text)
        or detached_row
        or bool(probe_evidence_claims(text))
    )


def report_probe_columns(text: str) -> tuple[str, ...]:
    """The header cells of `text`'s own `## Probe results` table, `()` when it has none.

    The heading is matched on its stripped line so a trailing space does not hide a real
    table, and the scan stops at the next `## ` heading so a later table cannot stand in
    for a section the report never wrote.
    """
    section = report_table_match(text, PROBE_RESULTS_HEADING)
    return () if section is None else section[3].table.columns


def probe_table_violates(text: str) -> bool:
    """Whether `text` claims probe evidence without carrying every mandated column.

    False for a report that claims none: this predicate guards the immutable historical
    claim-triggered boundary. ``report_payload_violations`` owns the current protocol,
    where every report carries either an empty seven-column table or valid data rows.
    """
    if not claims_probe_evidence(text):
        return False
    carried = report_probe_columns(text)
    return any(column not in carried for column in mandated_probe_columns())


def rendered_probe_columns(text: str) -> str:
    """A report's carried probe columns as one waiver-comparable string."""
    carried = report_probe_columns(text)
    return " | ".join(carried) if carried else "none"


class ProbeResultsTableInImplementationReportsTests(unittest.TestCase):
    """IMPL-02 (`…-0202.md#IV-02`): a tracked post-rule implementation report that claims
    revert-probe evidence must carry the `## Probe results` table its own template
    mandates, with every one of that template's columns.

    What makes a report a subject, and why. The role-name shape
    `-impl-report-YYYYMMDD-HHMM.md` under `docs/impl-guides/` selects the artifact class,
    exactly as `NamedModelInReportsTests` does; a **claim** of probe evidence in that
    report's own text selects this historical obligation. The later canonical guard owns
    the always-present empty-table protocol. Here, a predecessor that says it ran 43 and
    shows none has published an unfalsifiable claim, which is the whole of `IV-02`. The
    claim vocabulary is derived from the two contracts that own it —
    `start-impl/SKILL.md` for the probe-identifier shape and the mandated columns,
    `references/review-lifecycle.md` for the term and its outcome word — so this file
    holds no phrase list of its own to go stale. See the module-level comment above
    `PROBE_TABLE_RULE_COMMIT` for the boundary, the waiver bijection, and the three
    candidate legs that were measured and rejected.
    """

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        """Post-rule and pre-rule reports, each as `(path, full report text)`, for every
        tracked implementation report that claims probe evidence. A report claiming none
        is skipped, never failed."""
        corpus = tracked_report_corpus(
            PROBE_TABLE_RULE_COMMIT, role=PROBE_TABLE_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {PROBE_TABLE_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post, pre = corpus
        return (
            [entry for entry in post if claims_probe_evidence(entry[1])],
            [entry for entry in pre if claims_probe_evidence(entry[1])],
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_post_rule_report_claims_a_probe_without_the_mandated_table(
        self,
    ) -> None:
        # Vacuous on the tree committed today — the post-rule set is empty, so all
        # non-vacuity comes from the frozen pre-rule corpus below plus the two mutation
        # probes. The first real post-rule subject is this round's own implementation
        # report, the moment it is staged: `paths_added_before` sees only committed adds
        # while `tracked_markdown_records()` reads `git ls-files`. That is the intended
        # first bite, not an accident.
        post, _ = self.reports()
        for record, text in post:
            waiver = PROBE_TABLE_EXCEPTIONS.get(record)
            if waiver is not None and waiver.get("columns") == rendered_probe_columns(
                text
            ):
                continue
            with self.subTest(report=record):
                missing = [
                    column
                    for column in mandated_probe_columns()
                    if column not in report_probe_columns(text)
                ]
                self.assertEqual(
                    missing,
                    [],
                    f"{record}: claims revert-probe evidence "
                    f"({sorted(set(probe_evidence_claims(text)))[:4]}) but its "
                    f"`{PROBE_RESULTS_HEADING}` table is missing {missing} — a claim "
                    "no third party can re-run, audit or contradict",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing(self) -> None:
        post, pre = self.reports()
        self.assertGreaterEqual(
            len(pre),
            PRE_RULE_PROBE_CLAIM_REPORT_FLOOR,
            f"the pre-rule set holds {len(pre)} report(s) claiming probe evidence, "
            f"below the {PRE_RULE_PROBE_CLAIM_REPORT_FLOOR} measured — the claim "
            "derivation has stopped matching and this guard is reading nothing",
        )
        violating = {record for record, text in pre if probe_table_violates(text)}
        self.assertGreaterEqual(
            len(violating),
            PRE_RULE_PROBE_TABLE_VIOLATION_FLOOR,
            f"only {len(violating)} pre-rule report(s) would fail the probe-table "
            f"rule, below the {PRE_RULE_PROBE_TABLE_VIOLATION_FLOOR} measured — "
            "neither the derivation nor its boundary gate is doing anything "
            "measurable",
        )
        # A real structural violator is pinned exactly so a rename or move that kept
        # both aggregate counts unchanged would still redden this control.
        self.assertIn(PROBE_TABLE_STRUCTURAL_CONTROL_REPORT, violating)
        self.assertEqual(
            rendered_probe_columns(dict(pre)[PROBE_TABLE_STRUCTURAL_CONTROL_REPORT]),
            "Probe | Card | Target | Payload (old → new) | Command | Verdict | "
            "Predicted reddened (set difference)",
            "the pinned structural control no longer carries the malformed Probe-results "
            "header this reader measures",
        )
        leaked = {record for record, text in post if probe_table_violates(text)}
        self.assertEqual(
            leaked,
            set(PROBE_TABLE_EXCEPTIONS),
            "a post-rule report claims probe evidence without the mandated table and "
            "no waiver records it",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_recorded_probe_waiver_still_names_a_live_defect(self) -> None:
        # A bijection against the corpus, not a loop over the constant: a loop passes
        # every iteration it runs and so stays green on an emptied map, which is one of
        # the four recorded ways this class of guard has been defanged. Empty today
        # because the post-rule violator set is empty today; both directions are live
        # the moment either changes.
        post, _ = self.reports()
        text_by_report = dict(post)
        justified = {record for record, text in post if probe_table_violates(text)}
        self.assertEqual(
            sorted(set(PROBE_TABLE_EXCEPTIONS) - justified),
            [],
            "a recorded waiver the corpus no longer justifies: its report now carries "
            "the mandated columns, is missing, renamed, or outside the post-rule "
            "subject set. Remove the PROBE_TABLE_EXCEPTIONS entry",
        )
        self.assertEqual(
            sorted(justified - set(PROBE_TABLE_EXCEPTIONS)),
            [],
            "a committed report claims probe evidence without the mandated table and "
            "no waiver records the carry-forward defect; fix it before it is "
            "committed, or record it with the finding that carries it forward",
        )
        for record, waiver in PROBE_TABLE_EXCEPTIONS.items():
            with self.subTest(report=record):
                self.assertEqual(
                    set(waiver),
                    {"columns", "reason", "finding"},
                    f"{record}: probe-table waiver has an unexpected shape",
                )
                self.assertTrue(
                    waiver["columns"].strip(),
                    f"{record}: blank waived column record — a waiver must identify "
                    "the header it measured, `none` when there is no table",
                )
                self.assertEqual(
                    waiver["columns"],
                    rendered_probe_columns(text_by_report[record]),
                    f"{record}: the waiver does not identify the report's current "
                    f"`{PROBE_RESULTS_HEADING}` header exactly",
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
        # The old whole-document subject made the boundary's own report its newest
        # violator from prose under `## Revert probes`. With structural Probe-results
        # scope that premise is false, so preserve the historical rule boundary and pin
        # both facts instead of moving it to manufacture a new historical partition.
        self.assertIsNotNone(
            git_output("merge-base", "--is-ancestor", PROBE_TABLE_RULE_COMMIT, "HEAD"),
            f"{PROBE_TABLE_RULE_COMMIT} is not an ancestor of HEAD",
        )
        post, pre = self.reports()
        measured_text = (ROOT / PROBE_TABLE_MEASURED_REPORT).read_text(encoding="utf-8")
        self.assertEqual(probe_evidence_claims(measured_text), [])
        self.assertFalse(
            probe_table_violates(measured_text),
            "discussion outside Probe results became a probe-evidence claim again",
        )
        self.assertTrue(
            probe_table_violates(dict(pre)[PROBE_TABLE_STRUCTURAL_CONTROL_REPORT])
        )
        self.assertEqual(
            {record for record, text in post if probe_table_violates(text)},
            set(PROBE_TABLE_EXCEPTIONS),
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_derivation_is_read_from_the_contracts_that_own_it(self) -> None:
        # The vocabulary is not typed here, so what this asserts is the *shape* of what
        # the two contracts yield, never the words themselves — an assertion listing the
        # words would reintroduce the phrase list the derivation exists to avoid.
        columns = mandated_probe_columns()
        self.assertGreaterEqual(
            len(columns),
            5,
            "the mandated probe table derives fewer than five columns; IV-02's "
            "complaint is precisely that target, payload, command, verdict and "
            "reddened set were unavailable",
        )
        self.assertEqual(
            len(set(columns)), len(columns), f"duplicate columns {columns}"
        )
        noun, outcome = revert_probe_terms()
        self.assertRegex(noun, r"^[a-z]+ probe$")
        self.assertRegex(outcome, r"^[a-z]+$")
        self.assertEqual(len(probe_claim_patterns()), 3)
        identifier = probe_identifier_pattern()
        self.assertTrue(identifier.search("`PROBE-01` | card"))
        self.assertFalse(identifier.search("a probe was run"))
        # Every leg matches something the contracts themselves say, so no leg can be
        # silently emptied by a rename that leaves its regex compiling.
        for pattern in probe_claim_patterns():
            with self.subTest(pattern=pattern.pattern):
                self.assertTrue(
                    pattern.search(
                        f"`PROBE-01` recorded the {noun}'s {outcome} set difference"
                    )
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_predicate_reads_a_claim_a_full_table_and_a_narrowed_one(self) -> None:
        # Constructed rather than read from the live corpus, so the predicate's
        # correctness does not depend on which real reports currently exist — the same
        # non-vacuity shape the sibling classes above use for their own predicates.
        noun, outcome = revert_probe_terms()
        columns = mandated_probe_columns()
        full = (
            f"{PROBE_RESULTS_HEADING}\n\n"
            f"Every card carries one {noun}.\n\n"
            f"| {' | '.join(columns)} |\n"
            f"|{'---|' * len(columns)}\n"
            "| `PROBE-01` | `g.md#IMPL-01` | `x.py` | `a` → `b` | `cmd` | match | "
            "`test_x` |\n"
        )
        narrowed = (
            f"{PROBE_RESULTS_HEADING}\n\n"
            f"Every card carries one {noun}.\n\n"
            f"| {columns[0]} | {columns[-1]} |\n"
            "|---|---|\n"
            "| `PROBE-01` | `test_x` |\n"
        )
        prose_claim = (
            f"{PROBE_RESULTS_HEADING}\n\n"
            f"43 {noun}s, 43 restores verified byte-identical; the {outcome} sets are "
            "in each workstream's own section of the wave transcript.\n"
        )
        no_claim = (
            "- **Total cards:** 3\n\n## Card results\n\n"
            "| `docs/impl-guides/g.md#IMPL-01` | implemented | `abc123` |\n"
        )
        later_table = (
            f"A {noun} ran.\n\n{PROBE_RESULTS_HEADING}\n\n"
            "## Deviations from plan\n\n"
            f"| {' | '.join(columns)} |\n"
        )

        self.assertFalse(probe_table_violates(full))
        self.assertTrue(probe_table_violates(narrowed))
        self.assertTrue(probe_table_violates(prose_claim))
        self.assertFalse(probe_table_violates(no_claim))
        self.assertFalse(
            probe_table_violates(later_table),
            "ordinary prose outside Probe results was mistaken for the report's own "
            "probe-evidence claim",
        )
        self.assertEqual(claims_probe_evidence(no_claim), False)
        self.assertEqual(rendered_probe_columns(prose_claim), "none")
        self.assertEqual(rendered_probe_columns(full), " | ".join(columns))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_probe_claims_keep_inside_prose_and_detached_fragments_but_ignore_outside_discussion(
        self,
    ) -> None:
        noun, outcome = revert_probe_terms()
        inside_prose = (
            f"{PROBE_RESULTS_HEADING}\n\nThe {noun} {outcome} the named test.\n\n"
            "## Follow-up\n"
        )
        detached = (
            f"{PROBE_RESULTS_HEADING}\n\n"
            f"| `PROBE-77` | detached {noun} fragment | {outcome} |\n\n"
            "## Follow-up\n"
        )
        outside = (
            f"The {noun} {outcome} during an earlier run.\n\n"
            f"{PROBE_RESULTS_HEADING}\n\n"
            "Zero rows: this report claims no probe evidence.\n\n"
            "## Follow-up\n"
        )
        self.assertTrue(probe_evidence_claims(inside_prose))
        self.assertTrue(probe_evidence_claims(detached))
        self.assertEqual(probe_evidence_claims(outside), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_former_empty_table_exception_now_has_no_probe_claim(self) -> None:
        record = (
            "docs/impl-guides/operator-findings-20260830-1244-learning-ingest-"
            "impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-"
            "20260831-0002-impl-report-20260831-1016.md"
        )
        text = (ROOT / record).read_text(encoding="utf-8")
        self.assertEqual(probe_evidence_claims(text), [])
        self.assertFalse(claims_probe_evidence(text))
        self.assertNotIn(record, EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_weakening_the_claim_derivation_is_visible_on_the_regression_proof(
        self,
    ) -> None:
        # Drop the two contract-derived prose legs so only `PROBE-<id>` survives. A
        # claim inside the structural section then disappears, proving the noun and
        # outcome legs remain load-bearing without relying on outside-section history.
        noun, outcome = revert_probe_terms()
        fixture = (
            f"{PROBE_RESULTS_HEADING}\n\n"
            f"The {noun} ran and its predicted {outcome} set was recorded.\n"
        )
        self.assertTrue(claims_probe_evidence(fixture))
        self.assertTrue(probe_table_violates(fixture))
        original = probe_claim_patterns
        globals()["probe_claim_patterns"] = lambda: (probe_identifier_pattern(),)
        try:
            self.assertFalse(claims_probe_evidence(fixture))
            self.assertFalse(probe_table_violates(fixture))
        finally:
            globals()["probe_claim_patterns"] = original

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_predicate_is_visible_on_the_regression_proof(self) -> None:
        # The companion mutation the three sibling classes above each carry: neutering
        # the predicate so it never flags a violation must redden the test that claims
        # the rule is load-bearing.
        original = probe_table_violates
        globals()["probe_table_violates"] = lambda text: False
        try:
            result = unittest.TestResult()
            ProbeResultsTableInImplementationReportsTests(
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "neutering probe_table_violates left the pre-rule regression proof "
                "green",
            )
        finally:
            globals()["probe_table_violates"] = original


class CorpusDerivationIsMemoisedTests(unittest.TestCase):
    """`paths_added_before` walks history once per `(boundary, subtree, root, HEAD)`.

    OP-01 (`…-1355-report-sweep-cost.md#OP-01`) measured that walk at 2.04 s against 42
    call sites and 14 distinct boundaries. Each test below passes a `subtree` no other
    caller in this module uses, so it observes its own cache entry: none of them
    depends on what an earlier test warmed, or on the order the suite runs in, and none
    clears the shared cache and makes the rest of the run re-derive.
    """

    BOUNDARY = "HEAD"

    def _count_derivations(self) -> list[tuple[str, str]]:
        """Patch the derivation by name — the way this module's sibling suites already
        patch `tracked_report_corpus` — so the memo above it resolves the counter."""
        calls: list[tuple[str, str]] = []
        original = globals()["_derive_paths_added_before"]

        def counting(boundary: str, subtree: str, root: Path) -> set[str] | None:
            calls.append((boundary, subtree))
            return original(boundary, subtree, root)

        globals()["_derive_paths_added_before"] = counting
        self.addCleanup(
            lambda: globals().__setitem__("_derive_paths_added_before", original)
        )
        return calls

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_repeated_calls_walk_history_once(self) -> None:
        calls = self._count_derivations()
        first = paths_added_before(self.BOUNDARY, subtree="version.txt")
        second = paths_added_before(self.BOUNDARY, subtree="version.txt")
        # Without a resolvable HEAD there is no freshness token, and the documented
        # behaviour is to bypass the memo rather than key on a token that is not there.
        expected = 2 if git_output("rev-parse", "HEAD") is None else 1
        self.assertEqual(
            len(calls),
            expected,
            "the corpus history walk repeated, so every one of OP-01's 42 call sites "
            f"pays the full derivation again: {calls}",
        )
        self.assertEqual(first, second)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_moved_head_is_a_different_key(self) -> None:
        calls = self._count_derivations()
        _paths_added_at_head(self.BOUNDARY, "install.sh", str(ROOT), "a" * 40)
        _paths_added_at_head(self.BOUNDARY, "install.sh", str(ROOT), "b" * 40)
        self.assertEqual(
            len(calls),
            2,
            "two different HEADs shared one cached walk, so the key is not honest "
            "about what the answer depends on and a new commit could go unseen",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_different_subtree_is_a_different_key(self) -> None:
        calls = self._count_derivations()
        paths_added_before(self.BOUNDARY, subtree="README.md")
        paths_added_before(self.BOUNDARY, subtree="AGENTS.md")
        self.assertEqual(
            len(calls),
            2,
            f"two subtrees shared one cached walk, so the memo narrows a rule: {calls}",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_caller_cannot_mutate_the_cached_answer(self) -> None:
        intruder = "docs/impl-guides/not-a-real-report.md"
        first = paths_added_before(self.BOUNDARY, subtree="docs/impl-guides")
        second = paths_added_before(self.BOUNDARY, subtree="docs/impl-guides")
        self.assertEqual(first, second)
        if first is None:
            # No work tree: the derivation is None and there is no cached set for a
            # caller to reach through, so there is nothing to isolate.
            self.assertIsNone(second)
            return
        self.assertIsNot(
            first, second, "two callers received one shared set object from the memo"
        )
        first.add(intruder)
        self.assertNotIn(
            intruder,
            paths_added_before(self.BOUNDARY, subtree="docs/impl-guides") or set(),
            "a caller's mutation reached the memo, so the cache hands out shared state "
            "and one test could silently narrow another's corpus",
        )


class ReportReaderDuplicationIsJustifiedTests(unittest.TestCase):
    """The staged-role gate records why its own pass is independent.

    OP-02 (`…-1355-report-sweep-cost.md#OP-02`): three commands run this module for one
    staged artifact and all three are kept, so the dispatcher carries the justification
    at the invocation that pays for it rather than in a report nobody opens while
    editing that file.
    """

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_report_reader_invocation_carries_its_justification(self) -> None:
        lines = (
            (ROOT / "tools" / "lifecycle_gate_dispatch.py")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        anchors = [i for i, line in enumerate(lines) if "GateId.REPORT_READER:" in line]
        self.assertEqual(
            len(anchors), 1, "the dispatcher must name this gate exactly once"
        )
        comment: list[str] = []
        cursor = anchors[0] - 1
        while cursor >= 0 and lines[cursor].lstrip().startswith("#"):
            comment.append(lines[cursor].lstrip().lstrip("#").strip())
            cursor -= 1
        block = " ".join(reversed(comment))
        for required in (
            "references/protected-delivery-evidence.md",
            "that gate is never reused",
            "operator-findings-20260903-1355-report-sweep-cost.md#OP-02",
        ):
            self.assertIn(
                required,
                block,
                "the duplicate pass must be recorded as deliberate beside the "
                f"invocation that runs it, naming {required!r}",
            )


WHOLE_TREE_RULE_COMMIT = (
    # IV-02 (`…-1410-verify-report-20260906-1707.md`), repaired in round 11: the
    # fourth sweep in this module declared `WHOLE_TREE_SCOPE` over a live tracked-path
    # subject, now `CORPUS_SWEEP_SCOPE`. The boundary moves from `5782123` to the
    # commit this repair was written against, `8de4a48`, on the same derivation as its
    # three siblings above: the class's rule commit is the first commit at which the
    # staged gate ran this reader over every new artifact of its role, which only
    # exists from this repair onward. The move re-classifies 21 committed
    # implementation reports into the pre-rule set; measured at `8de4a48`, none of
    # them violates this rule.
    "8de4a484a8f2dca9f78dc0ec2efd948fcb9caf21"
)


PRE_RULE_WHOLE_TREE_REPORT_FLOOR = 135


PRE_RULE_WHOLE_TREE_VIOLATION_FLOOR = 114


FINAL_TESTS_FIELD = "Final tests"


BASELINE_TESTS_FIELD = "Baseline tests"


FINAL_TESTS_LINE = re.compile(rf"^- \*\*{FINAL_TESTS_FIELD}:\*\*(?P<value>.*)$")


BASELINE_TESTS_LINE = re.compile(rf"^- \*\*{BASELINE_TESTS_FIELD}:\*\*(?P<value>.*)$")


RESULT_COMMIT_FIELD_LINE = re.compile(r"^- \*\*Result commit:\*\*(?P<value>.*)$")


VERIFICATION_COMMIT_FIELD_LINE = re.compile(r"^- \*\*Commit:\*\*(?P<value>.*)$")


MEASUREMENT_COMMIT_SPAN = re.compile(r"`([0-9a-f]{7,40})`")
TEMPLATE_PLACEHOLDER_SPAN = re.compile(r"\{[A-Za-z_][\w .,\-]*\}")


NO_READING_VALUE = re.compile(r"(?i)\b(?:unavailable|not\s+measured|n/?a)\b")


NO_BASELINE_VALUE = re.compile(r"(?i)\b(?:none|not\s+applicable|unknown|absent)\b")


UNCOMMITTED_RESULT = re.compile(r"(?i)\buncommitted\b")


def _report_field_value(text: str, line: re.Pattern[str]) -> str | None:
    """The first reader-visible value of one `- **Label:**` summary field, or None."""
    for visible in reader_visible_markdown(text).visible:
        if match := line.match(visible.strip()):
            return match.group("value").strip()
    return None


def _commit_is_ancestor(candidate: str, descendant: str, *, root: Path) -> bool | None:
    """Whether ``candidate`` is ``descendant`` or one of its ancestors.

    ``None`` for every state in which Git cannot answer — no work tree, an unresolvable
    revision, a Git call that fails — so an unanswerable question never manufactures a
    violation. This reader fails open exactly where the sibling corpus gates do.
    """
    for revision in (candidate, descendant):
        if (
            git_output("rev-parse", "--verify", f"{revision}^{{commit}}", root=root)
            is None
        ):
            return None
    try:
        done = subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "merge-base",
                "--is-ancestor",
                candidate,
                descendant,
            ],
            capture_output=True,
            check=False,
        )
    except OSError:
        return None
    if done.returncode not in (0, 1):
        return None
    return done.returncode == 0


def whole_tree_reading_errors(text: str, *, root: Path = ROOT) -> list[str]:
    """Errors for one implementation report's whole-tree reading precondition."""
    errors: list[str] = []
    final = _report_field_value(text, FINAL_TESTS_LINE)
    if final is None or not final.strip("` "):
        errors.append(
            f"the implementation report carries no whole-tree `{FINAL_TESTS_FIELD}` "
            "reading, so nothing measured this delivery"
        )
        final = None
    elif NO_READING_VALUE.search(final):
        errors.append(
            f"`{FINAL_TESTS_FIELD}` records {final!r}: the whole-tree reading this "
            "report is not admissible without was never taken"
        )
        final = None

    final_commits = MEASUREMENT_COMMIT_SPAN.findall(final) if final else []
    if final is not None and not final_commits:
        errors.append(
            f"`{FINAL_TESTS_FIELD}` names no measurement commit, so the reading it "
            "records is dated to nothing"
        )

    baseline = _report_field_value(text, BASELINE_TESTS_LINE)
    if (
        baseline is not None
        and any(character.isdigit() for character in baseline)
        and not NO_BASELINE_VALUE.search(baseline)
        and not MEASUREMENT_COMMIT_SPAN.search(baseline)
    ):
        errors.append(
            f"`{BASELINE_TESTS_FIELD}` records a figure that names no measurement "
            "commit, so the before-side belongs to no tree"
        )

    result = _report_field_value(text, RESULT_COMMIT_FIELD_LINE)
    result_commits = MEASUREMENT_COMMIT_SPAN.findall(result) if result else []
    if result and not UNCOMMITTED_RESULT.search(result) and result_commits:
        declared = result_commits[0]
        errors.extend(
            f"`{FINAL_TESTS_FIELD}` was measured at `{measured}`, which is neither the "
            f"declared result commit `{declared}` nor an ancestor of it, so it "
            "measured a tree this delivery does not contain"
            for measured in final_commits
            if _commit_is_ancestor(measured, declared, root=root) is False
        )
    return errors


class WholeTreeReadingPreconditionTests(unittest.TestCase):
    """IV-05: a report without a dated whole-tree reading is refused by its reader."""

    def report(
        self,
        *,
        final: str | None = "2392 (+14 new), measured at `5782123`",
        baseline: str
        | None = "2378, `python3 tools/concurrent_test_run.py`, `16aa807`",
        result: str = "`5782123`",
    ) -> str:
        lines = ["# Implementation Report\n", "\n## Summary\n"]
        lines.append(f"- **Result commit:** {result}\n")
        if baseline is not None:
            lines.append(f"- **{BASELINE_TESTS_FIELD}:** {baseline}\n")
        if final is not None:
            lines.append(f"- **{FINAL_TESTS_FIELD}:** {final}\n")
        lines.append("\n## Card results\n\nnone\n")
        return "".join(lines)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_dated_reading_produces_no_error(self) -> None:
        self.assertEqual(whole_tree_reading_errors(self.report()), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_unavailable_is_refused_naming_the_missing_reading(self) -> None:
        errors = whole_tree_reading_errors(self.report(final="unavailable"))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(FINAL_TESTS_FIELD, errors[0])
        self.assertIn("whole-tree reading", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_same_report_is_admitted_once_the_reading_is_added(self) -> None:
        self.assertTrue(whole_tree_reading_errors(self.report(final="unavailable")))
        self.assertEqual(
            whole_tree_reading_errors(
                self.report(final="2392 (+14 new), measured at `5782123`")
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_omitted_field_is_refused(self) -> None:
        errors = whole_tree_reading_errors(self.report(final=None))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("no whole-tree", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_reading_with_no_measurement_commit_is_refused(self) -> None:
        errors = whole_tree_reading_errors(self.report(final="2392 (+14 new)"))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("no measurement commit", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_red_reading_stays_admissible(self) -> None:
        self.assertEqual(
            whole_tree_reading_errors(
                self.report(final="2392 (2 failed), exit 1, measured at `5782123`")
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_baseline_figure_with_no_commit_is_refused(self) -> None:
        errors = whole_tree_reading_errors(
            self.report(baseline="2378, `python3 tools/concurrent_test_run.py`")
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(BASELINE_TESTS_FIELD, errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_unadmitted_baseline_owes_no_commit(self) -> None:
        self.assertEqual(
            whole_tree_reading_errors(
                self.report(baseline="unknown — no baseline was admitted")
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_absent_baseline_owes_no_commit_but_a_figure_still_does(self) -> None:
        self.assertEqual(
            whole_tree_reading_errors(
                self.report(
                    baseline="baseline absent — the guide's baseline probe returned 0"
                )
            ),
            [],
        )
        errors = whole_tree_reading_errors(
            self.report(baseline="baseline recorded as 2378 tests")
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(BASELINE_TESTS_FIELD, errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_measurement_commit_outside_the_result_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base = _init_test_git_repository(root)
            (root / "README.md").write_text("second\n", encoding="utf-8")
            _test_git(root, "commit", "-q", "-a", "-m", "second")
            later = _test_git(root, "rev-parse", "HEAD")
            admitted = whole_tree_reading_errors(
                self.report(final=f"2392, measured at `{base}`", result=f"`{later}`"),
                root=root,
            )
            self.assertEqual(admitted, [], admitted)
            errors = whole_tree_reading_errors(
                self.report(final=f"2392, measured at `{later}`", result=f"`{base}`"),
                root=root,
            )
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("nor an ancestor", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_unresolvable_commit_pair_fails_open(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            self.assertEqual(
                whole_tree_reading_errors(
                    self.report(
                        final="2392, measured at `abcdef1`", result="`fedcba2`"
                    ),
                    root=root,
                ),
                [],
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_start_impl_states_the_precondition_and_the_commit_requirement(
        self,
    ) -> None:
        text = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "This report is not admissible without a whole-tree test reading taken at "
            "its declared result commit",
            text,
            "start-impl/SKILL.md no longer states the report precondition",
        )
        self.assertIn(
            "names the exact measurement commit that figure was read at",
            text,
            "start-impl/SKILL.md no longer requires a measurement commit beside every "
            "figure the report records",
        )
        self.assertIn(
            "never `unavailable`",
            text,
            "the `Final tests` template no longer refuses `unavailable`",
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_committed_corpus_is_scoped_at_the_rule_commit(self) -> None:
        corpus = tracked_report_corpus(
            WHOLE_TREE_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {WHOLE_TREE_RULE_COMMIT} does not resolve here"
            )
        post, pre = corpus
        # The pre-rule floors read the **ungated** corpus; see
        # `sweeping_the_whole_corpus`.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(pre),
                PRE_RULE_WHOLE_TREE_REPORT_FLOOR,
                "the pre-boundary implementation-report corpus collapsed, so this "
                "sweep is reading a set it no longer recognises",
            )
            self.assertGreaterEqual(
                sum(1 for _record, text in pre if whole_tree_reading_errors(text)),
                PRE_RULE_WHOLE_TREE_VIOLATION_FLOOR,
                "the frozen pre-rule set no longer yields the omissions measured at "
                "the boundary, so the reader has stopped matching rather than the "
                "corpus having improved",
            )
        offenders = {
            record: errors
            for record, text in post
            if (errors := whole_tree_reading_errors(text))
        }
        self.assertEqual(
            offenders, {}, f"post-rule reports break the rule: {offenders}"
        )


WHOLE_TREE_FIGURE_PATTERN = re.compile(
    r"\bRan\s+(?P<count>\d+)\s+tests\s+in\s+"
    r"(?P<seconds>\d+(?:\.\d+)?)s\s+across\s+"
    r"(?P<modules>\d+)\s+modules\b"
)


WHOLE_TREE_FIGURE_AGREEMENT_RULE_COMMIT = "29ffd1dc31f33fb0260b31f64227bd8ca5e75cfe"


def whole_tree_figure_agreement_errors(text: str) -> list[str]:
    """Errors when both report locations carry different whole-tree figures."""
    final = _report_field_value(text, FINAL_TESTS_LINE)
    evidence_values = _section_field_values(text, "## Handoff", HANDOFF_EVIDENCE_FIELD)
    if final is None or len(evidence_values) != 1:
        return []

    final_match = WHOLE_TREE_FIGURE_PATTERN.search(final)
    evidence_match = WHOLE_TREE_FIGURE_PATTERN.search(evidence_values[0])
    if final_match is None or evidence_match is None:
        return []

    labels = (
        ("count", "test count"),
        ("seconds", "wall clock"),
        ("modules", "module count"),
    )
    mismatches = [
        f"{label}: Final tests has {final_match.group(name)!r}, "
        f"Handoff Evidence has {evidence_match.group(name)!r}"
        for name, label in labels
        if final_match.group(name) != evidence_match.group(name)
    ]
    if not mismatches:
        return []
    return [
        "the whole-tree figure in `Final tests` disagrees with the Handoff "
        f"`Evidence` figure ({'; '.join(mismatches)})"
    ]


def _whole_tree_figure_agreement_fixture(
    *, final: str | None = None, evidence: str | None = None
) -> str:
    """One report carrying optional whole-tree figures in both locations."""
    lines = ["# Implementation Report — fixture", "", "## Summary"]
    if final is not None:
        lines.append(f"- **Final tests:** {final}")
    lines.extend(("", "## Handoff"))
    if evidence is not None:
        lines.append(f"- Evidence: `{evidence}`")
    return "\n".join(lines)


class WholeTreeFigureAgreementTests(unittest.TestCase):
    """OP-03: one run has one whole-tree figure in both report locations."""

    FIGURE = "Ran 3377 tests in 240.4s across 56 modules (0 failed)"

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_different_test_count_is_refused(self) -> None:
        errors = whole_tree_figure_agreement_errors(
            _whole_tree_figure_agreement_fixture(
                final=self.FIGURE,
                evidence="Ran 3378 tests in 240.4s across 56 modules (0 failed)",
            )
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("test count", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_different_wall_clock_is_refused(self) -> None:
        errors = whole_tree_figure_agreement_errors(
            _whole_tree_figure_agreement_fixture(
                final=self.FIGURE,
                evidence="Ran 3377 tests in 283.7s across 56 modules (0 failed)",
            )
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("wall clock", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_different_module_count_is_refused(self) -> None:
        errors = whole_tree_figure_agreement_errors(
            _whole_tree_figure_agreement_fixture(
                final=self.FIGURE,
                evidence="Ran 3377 tests in 240.4s across 57 modules (0 failed)",
            )
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("module count", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_matching_whole_tree_figures_are_admitted(self) -> None:
        self.assertEqual(
            whole_tree_figure_agreement_errors(
                _whole_tree_figure_agreement_fixture(
                    final=self.FIGURE, evidence=self.FIGURE
                )
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_figure_present_in_only_one_location_is_admitted(self) -> None:
        self.assertEqual(
            whole_tree_figure_agreement_errors(
                _whole_tree_figure_agreement_fixture(final=self.FIGURE)
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_no_whole_tree_figures_are_admitted(self) -> None:
        self.assertEqual(
            whole_tree_figure_agreement_errors(
                _whole_tree_figure_agreement_fixture(final=None, evidence=self.FIGURE)
            ),
            [],
        )


class WholeTreeFigureAgreementBindingTests(unittest.TestCase):
    """Prospective reports agree without sweeping immutable pre-rule offenders."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = tracked_report_corpus(
            WHOLE_TREE_FIGURE_AGREEMENT_RULE_COMMIT,
            role=IMPLEMENTATION_REPORT_ROLE,
        )
        if corpus is None:
            self.skipTest(
                "no Git work tree, or "
                f"{WHOLE_TREE_FIGURE_AGREEMENT_RULE_COMMIT} does not resolve here; "
                "the prospective boundary cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_agrees_on_the_whole_tree_figure(self) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    whole_tree_figure_agreement_errors(text),
                    [],
                    f"{record}: Final tests and Handoff Evidence disagree",
                )


# --- IMPL-53 repair: re-export what IMPL-5's shard split moved -----------------------
#
# `IV-02` (`…-2147-verify-report-20260907-0845.md`): `IMPL-5`'s shard split moved 16
# `TestCase` subclasses plus `encode_probe_payload`, `PAYLOAD_EVIDENCE_RULE_COMMIT` and
# `VERIFICATION_REPORT_ROLE` into `tests/test_report_content_contract_2.py` with no
# re-export, so every committed `Read how` cell naming them on this module by attribute
# raised `AttributeError` instead of measuring. Bound one per line as a plain, top-level
# `NAME = ...` assignment, never a `from ... import`, so `IV-02`'s own textual predicate
# — a leading `class`/`def NAME` or a bare `NAME =`/`NAME:` line — reads each one as
# defined here. `load_tests` above already drops these 16 `TestCase` subclasses from
# this module's own collected suite by their true `__module__`, so re-exporting them
# here for lookup never runs them twice.
#
# The sibling module imports 77 names back from this one, near its own top, so when
# *it* is the process's entry point (`tools/concurrent_test_run.py` runs every module
# in its own subprocess, so this genuinely happens) this module is pulled in as its
# dependency before it has bound anything of its own; grabbing its classes eagerly here
# in that one pass would recurse into a module still mid-import and raise. `sys.modules`
# already holds it, partial, in exactly that pass — nothing further is imported there,
# and each `getattr(..., None)` below reads whatever is actually bound instead of
# raising. Nothing that enters this process through `test_report_content_contract_2`
# directly ever asks *this* module for its own re-exports, so `None` in that one pass is
# never observed.
_shard_2 = sys.modules.get("tests.test_report_content_contract_2")
if _shard_2 is None:
    _shard_2 = importlib.import_module("tests.test_report_content_contract_2")

PAYLOAD_EVIDENCE_RULE_COMMIT = getattr(_shard_2, "PAYLOAD_EVIDENCE_RULE_COMMIT", None)
VERIFICATION_REPORT_ROLE = getattr(_shard_2, "VERIFICATION_REPORT_ROLE", None)
encode_probe_payload = getattr(_shard_2, "encode_probe_payload", None)

# OP-14's own reading names `tests.test_report_content_contract_2` directly (the
# detector it discharges around lives there natively, not here), so it reads the
# waiver constant on *that* module rather than this one. This is the one place the
# direction reverses from every other line in this block: `NONCANONICAL_PAYLOAD_ROW_
# EXCEPTIONS` is defined above, in this module, and pushed onto the already-resolved
# `_shard_2` object so `getattr(that module, "NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS")`
# finds it regardless of which of the two modules a fresh process imports first — the
# same partial-module handling above covers this push exactly as it covers the pulls.
setattr(  # noqa: B010 - a module attribute, not an object with a known stub
    _shard_2, "NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS", NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS
)
CanonicalProbePayloadEvidenceTests = getattr(
    _shard_2, "CanonicalProbePayloadEvidenceTests", None
)
CostVectorReadingTests = getattr(_shard_2, "CostVectorReadingTests", None)
CostVectorStatesItsNumberTests = getattr(
    _shard_2, "CostVectorStatesItsNumberTests", None
)
CycleCostAndProjectionTests = getattr(_shard_2, "CycleCostAndProjectionTests", None)
DeclaredResultCommitGrammarTests = getattr(
    _shard_2, "DeclaredResultCommitGrammarTests", None
)
DirectProtectedAdmissionInVerificationReportsTests = getattr(
    _shard_2, "DirectProtectedAdmissionInVerificationReportsTests", None
)
GoalTupleLabelsInImplementationReportsTests = getattr(
    _shard_2, "GoalTupleLabelsInImplementationReportsTests", None
)
InstallationEvidenceFieldTests = getattr(
    _shard_2, "InstallationEvidenceFieldTests", None
)
IterationLedgerContractTests = getattr(_shard_2, "IterationLedgerContractTests", None)
LandedDecisionContractTests = getattr(_shard_2, "LandedDecisionContractTests", None)
PreAdmissionBlockedVerificationReportsTests = getattr(
    _shard_2, "PreAdmissionBlockedVerificationReportsTests", None
)
ProbeRowPerDodNamedProbeTests = getattr(_shard_2, "ProbeRowPerDodNamedProbeTests", None)
ProducedReportSectionContractTests = getattr(
    _shard_2, "ProducedReportSectionContractTests", None
)
ReportedArtifactIsCarriedOrDeviatedTests = getattr(
    _shard_2, "ReportedArtifactIsCarriedOrDeviatedTests", None
)
RoutingEvidenceContractTests = getattr(_shard_2, "RoutingEvidenceContractTests", None)
SubjectRecurrenceContractTests = getattr(
    _shard_2, "SubjectRecurrenceContractTests", None
)


class ShardTwoReExportTests(unittest.TestCase):
    """IMPL-53: names `IMPL-5`'s shard split moved off this module resolve again here."""

    RE_EXPORTED_NAMES = (
        "PAYLOAD_EVIDENCE_RULE_COMMIT",
        "VERIFICATION_REPORT_ROLE",
        "encode_probe_payload",
        "CanonicalProbePayloadEvidenceTests",
        "CostVectorReadingTests",
        "CostVectorStatesItsNumberTests",
        "CycleCostAndProjectionTests",
        "DeclaredResultCommitGrammarTests",
        "DirectProtectedAdmissionInVerificationReportsTests",
        "GoalTupleLabelsInImplementationReportsTests",
        "InstallationEvidenceFieldTests",
        "IterationLedgerContractTests",
        "LandedDecisionContractTests",
        "PreAdmissionBlockedVerificationReportsTests",
        "ProbeRowPerDodNamedProbeTests",
        "ProducedReportSectionContractTests",
        "ReportedArtifactIsCarriedOrDeviatedTests",
        "RoutingEvidenceContractTests",
        "SubjectRecurrenceContractTests",
    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_moved_name_resolves_by_attribute_on_this_module(self) -> None:
        module = sys.modules[__name__]
        unresolved = sorted(
            name
            for name in self.RE_EXPORTED_NAMES
            if getattr(module, name, None) is None
        )
        self.assertEqual(
            unresolved,
            [],
            "these names IMPL-5's shard split moved no longer resolve on this module",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_re_exported_test_case_does_not_run_twice_under_default_discovery(
        self,
    ) -> None:
        module = sys.modules[__name__]
        classes = {
            name: cls
            for name in self.RE_EXPORTED_NAMES
            if isinstance(cls := getattr(module, name), type)
        }
        self.assertTrue(classes, "no re-exported TestCase survived to check")
        for name, cls in classes.items():
            self.assertNotEqual(
                cls.__module__,
                __name__,
                f"{name} is a re-export here, not a native definition",
            )
        collected = flatten_suite(unittest.TestLoader().loadTestsFromModule(module))
        collected_names = {type(test).__qualname__ for test in collected}
        overlap = collected_names & classes.keys()
        self.assertEqual(
            overlap,
            set(),
            "load_tests failed to drop a re-exported TestCase from this module's own "
            "suite — it would now run twice",
        )


class NoncanonicalPayloadWaiverTests(unittest.TestCase):
    """OP-14: `NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS` names a live defect, and only that.

    The sibling `_2` module owns `report_payload_violations` and the corpus-sweep test
    that consumes it (`test_every_git_derived_post_rule_probe_row_replays_at_its_
    report_commit`); that module is outside this workstream's file boundary this
    round, so this bijection runs here instead, reading `_2`'s detector through the
    same `_shard_2` reflection `ShardTwoReExportTests` already establishes. Asserted
    both directions, exactly the `EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS` precedent
    in `_2`: an entry whose report no longer carries the recorded violations is stale,
    and a report that carries row-level violations with no recorded entry is an
    undischarged live violator. Iterating the constant alone would run zero times on
    an emptied constant and pass, which is the recorded way to defang this shape
    silently — so this sweeps the corpus, never just the constant's own keys.
    """

    def _live_violations(self) -> dict[str, tuple[str, ...]]:
        boundary = PAYLOAD_EVIDENCE_RULE_COMMIT
        if not isinstance(boundary, str) or _shard_2 is None:
            self.skipTest("the shard's payload boundary or module did not resolve")
        violating: dict[str, tuple[str, ...]] = {}
        for role, pattern in (
            ("implementation", IMPLEMENTATION_REPORT_ROLE),
            ("verification", VERIFICATION_REPORT_ROLE),
        ):
            corpus = tracked_report_corpus(boundary, role=pattern)
            if corpus is None:
                self.skipTest("Git report corpus or payload boundary is unavailable")
            post, _pre = corpus
            for record, text in post:
                violations = tuple(
                    _shard_2.report_payload_violations(text, role, record=record)
                )
                if violations:
                    violating[record] = violations
        return violating

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_recorded_probe_waiver_still_names_a_live_defect(self) -> None:
        violating = self._live_violations()
        recorded = set(NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS)
        self.assertEqual(
            sorted(recorded - violating.keys()),
            [],
            "a waiver entry names a report that no longer has row-level payload "
            "violations; remove the entry rather than carrying it",
        )
        self.assertEqual(
            sorted(violating.keys() - recorded),
            [],
            "a report has row-level payload violations with no reviewed waiver "
            "entry; file a finding against it rather than widening the waiver",
        )
        for record, live in violating.items():
            with self.subTest(report=record):
                self.assertTrue(
                    payload_violations_discharged(record, list(live)),
                    "the recorded violations no longer equal the report's own",
                )
        for record, waiver in NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS.items():
            with self.subTest(report=record):
                self.assertNotEqual(
                    waiver["adding_commit"],
                    "",
                    "a waiver must record the commit that made the report immutable",
                )


class ArtifactNamedSymbolResolutionTests(unittest.TestCase):
    """IMPL-24: a future shard split that orphans a committed reading is refused here.

    `IV-02` (`…-2147-verify-report-20260907-0845.md`) measured 45 references across 29
    committed artifacts that stopped resolving when `IMPL-5`'s shard split moved their
    named symbol into `tests/test_report_content_contract_2.py` or
    `tests/test_finding_guard_2.py` with no re-export. `IMPL-53` and this round closed
    every reference that existed at the time; this sweep re-derives the same
    detection over the live corpus every run, so the next split is caught the round
    it ships rather than the round someone happens to re-run the reading by hand.

    Scoped to exactly that defect class, never to every stale reference: a symbol a
    committed artifact names can also simply be gone (deleted code, not moved code —
    measured here against this round's own tree: 11 references across the V3
    shadow-tool cutover, none of them this card's subject and every one already
    unresolved at the shard boundary `0d20b44`, before IMPL-5 existed). Flagging those
    too would make this reader red on arrival for a reason no card here can fix. A
    reference counts only when the name is a *shard-split* orphan: absent from the
    module the artifact names but still present in that module's own `_2` shard, which
    is exactly the shape a split-without-re-export leaves behind.
    """

    _REFERENCE = re.compile(
        r"tests[.]test_(report_content_contract|finding_guard)[.]"
        r"([A-Za-z_][A-Za-z0-9_]*)"
    )
    _IMPORT = re.compile(
        r"from tests[.]test_(report_content_contract|finding_guard) import "
        r"([A-Za-z0-9_, ]+)"
    )
    _SHARD_PATH = {
        "report_content_contract": "tests/test_report_content_contract_2.py",
        "finding_guard": "tests/test_finding_guard_2.py",
    }

    @staticmethod
    def _resolves(module_text: str, name: str) -> bool:
        return bool(
            re.search(r"^(class|def)\s+" + re.escape(name) + r"\b", module_text, re.M)
            or re.search(r"^" + re.escape(name) + r"\s*[:=]", module_text, re.M)
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_a_committed_artifacts_named_symbol_still_resolves_in_its_own_module(
        self,
    ) -> None:
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree to enumerate the artifact corpus")
        candidates = [
            record
            for record in records
            if record.startswith(("docs/audits/", "docs/impl-guides/"))
        ]
        subject = narrow_to_staged_subject(
            [(record, record) for record in candidates], staged_subject_paths()
        )
        module_text = {
            "report_content_contract": ROOT.joinpath(
                "tests/test_report_content_contract.py"
            ).read_text(encoding="utf-8"),
            "finding_guard": ROOT.joinpath("tests/test_finding_guard.py").read_text(
                encoding="utf-8"
            ),
        }
        shard_text = {
            module: ROOT.joinpath(path).read_text(encoding="utf-8")
            for module, path in self._SHARD_PATH.items()
        }
        offenders: dict[str, list[str]] = {}
        for record, _ in subject:
            text = (ROOT / record).read_text(encoding="utf-8", errors="ignore")
            names: set[tuple[str, str]] = set(self._REFERENCE.findall(text))
            for module, group in self._IMPORT.findall(text):
                for symbol in group.split(","):
                    symbol = symbol.strip().split()[0] if symbol.strip() else ""
                    if symbol:
                        names.add((module, symbol))
            for module, symbol in names:
                if self._resolves(module_text[module], symbol):
                    continue
                if self._resolves(shard_text[module], symbol):
                    offenders.setdefault(record, []).append(f"{module}.{symbol}")
        self.assertEqual(
            offenders,
            {},
            "a committed artifact names a symbol that its shard split moved and no "
            "longer resolves in the module it names; re-export it there",
        )


class GateScopeDeclarationTests(unittest.TestCase):
    """Every test in this module says, on itself, which gate runs it."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_test_declares_exactly_one_gate_class(self) -> None:
        undeclared = sorted(
            test.id() for test in module_test_cases() if not declared_gate_scopes(test)
        )
        self.assertEqual(
            undeclared,
            [],
            "these tests declare no gate class; decorate each with "
            f"@gate_scope({STAGED_ARTIFACT_SCOPE!r}), "
            f"@gate_scope({WHOLE_TREE_SCOPE!r}) or "
            f"@gate_scope({CORPUS_SWEEP_SCOPE!r})",
        )
        doubled = {
            test.id(): sorted(declared_gate_scopes(test))
            for test in module_test_cases()
            if len(set(declared_gate_scopes(test))) > 1
        }
        self.assertEqual(
            doubled,
            {},
            "a test declared in both classes is a defect, not a licence to run twice",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_undeclared_test_runs_in_both_gates_and_never_in_neither(self) -> None:
        class Undeclared(unittest.TestCase):
            def test_nothing(self) -> None:  # pragma: no cover - never executed
                pass

        @gate_scope(WHOLE_TREE_SCOPE)
        class Declared(unittest.TestCase):
            def test_nothing(self) -> None:  # pragma: no cover - never executed
                pass

        @gate_scope(CORPUS_SWEEP_SCOPE)
        class Sweep(unittest.TestCase):
            def test_nothing(self) -> None:  # pragma: no cover - never executed
                pass

        self.assertEqual(
            gate_scopes_running(Undeclared("test_nothing")), GATE_SELECTORS
        )
        self.assertEqual(
            gate_scopes_running(Declared("test_nothing")), frozenset({WHOLE_TREE_SCOPE})
        )
        self.assertEqual(declared_gate_scopes(Undeclared("test_nothing")), ())
        # A corpus sweep is one declared class that both gates run — the whole corpus
        # in one, the staged subject in the other. It is never a dual declaration, so
        # the exactly-one-class rule above still holds for it.
        self.assertEqual(
            declared_gate_scopes(Sweep("test_nothing")), (CORPUS_SWEEP_SCOPE,)
        )
        self.assertEqual(gate_scopes_running(Sweep("test_nothing")), GATE_SELECTORS)
        self.assertNotIn(CORPUS_SWEEP_SCOPE, GATE_SELECTORS)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_method_declaration_overrides_its_class_and_an_unknown_name_is_refused(
        self,
    ) -> None:
        @gate_scope(WHOLE_TREE_SCOPE)
        class Mixed(unittest.TestCase):
            def test_inherited(self) -> None:  # pragma: no cover - never executed
                pass

            @gate_scope(STAGED_ARTIFACT_SCOPE)
            def test_own(self) -> None:  # pragma: no cover - never executed
                pass

        self.assertEqual(
            declared_gate_scopes(Mixed("test_inherited")), (WHOLE_TREE_SCOPE,)
        )
        self.assertEqual(
            declared_gate_scopes(Mixed("test_own")), (STAGED_ARTIFACT_SCOPE,)
        )
        with self.assertRaisesRegex(ValueError, "unknown gate scope"):
            gate_scope("per-artifact")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_each_selection_is_its_declared_class_and_no_selection_is_the_whole_module(
        self,
    ) -> None:
        loader = unittest.TestLoader()
        module = sys.modules[__name__]
        everything = {test.id() for test in module_test_cases()}
        selections: dict[str, set[str]] = {}
        for scope in sorted(GATE_SELECTORS):
            with patch.dict(os.environ, {GATE_SCOPE_ENVIRONMENT: scope}):
                selections[scope] = {
                    test.id()
                    for test in flatten_suite(loader.loadTestsFromModule(module))
                }
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop(GATE_SCOPE_ENVIRONMENT, None)
            unselected = {
                test.id() for test in flatten_suite(loader.loadTestsFromModule(module))
            }

        self.assertEqual(
            unselected, everything, "an unset selector must run everything"
        )
        self.assertEqual(
            selections[STAGED_ARTIFACT_SCOPE] | selections[WHOLE_TREE_SCOPE],
            everything,
            "every test lands in at least one gate",
        )
        sweeps = {
            test.id()
            for test in module_test_cases()
            if declared_gate_scopes(test) == (CORPUS_SWEEP_SCOPE,)
        }
        self.assertTrue(sweeps, "the corpus-sweep class is empty")
        self.assertEqual(
            selections[STAGED_ARTIFACT_SCOPE] & selections[WHOLE_TREE_SCOPE],
            sweeps,
            "the only tests both gates run are the declared corpus sweeps, which run "
            "over the whole corpus in one gate and the staged subject in the other",
        )
        for scope, selected in selections.items():
            with self.subTest(scope=scope):
                self.assertTrue(selected, f"the {scope} selection is empty")

        with patch.dict(os.environ, {GATE_SCOPE_ENVIRONMENT: "everything"}):
            with self.assertRaisesRegex(RuntimeError, "names no declared gate class"):
                load_tests(loader, unittest.TestSuite(), None)
            # Through the loader the same refusal is a failing test, never a silent
            # empty selection: `loadTestsFromModule` converts it rather than raising.
            failed = flatten_suite(loader.loadTestsFromModule(module))
            self.assertEqual(len(failed), 1)
            self.assertIn("_FailedTest", type(failed[0]).__name__)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_staged_blob_reader_declared_whole_tree_reddens_by_name(self) -> None:
        # The falsification of OP-01's fifth rule, measured rather than predicted:
        # the same fixture state is read twice and only the whole-tree declaration
        # raises. `ROOT` is deliberately exempt — a round that stages its own report
        # would otherwise redden every whole-tree sweep at once.
        fixture = ROOT / "docs"
        staged_only = {"docs/audits/staged.md"}

        class Reader(unittest.TestCase):
            def runTest(self) -> None:  # pragma: no cover - never executed
                pass

            def read(self) -> None:
                assert_staged_blob_reader_is_staged_scoped(fixture, staged_only)

            def read_this_repository(self) -> None:
                assert_staged_blob_reader_is_staged_scoped(ROOT, staged_only)

        Swept = gate_scope(WHOLE_TREE_SCOPE)(type("Swept", (Reader,), {}))
        Staged = gate_scope(STAGED_ARTIFACT_SCOPE)(type("Staged", (Reader,), {}))

        Staged().read()
        with self.assertRaisesRegex(AssertionError, "belongs to the"):
            Swept().read()
        # This repository's own index is never the subject.
        Swept().read_this_repository()
        # An undeclared reader already runs in both gates, so it is not caught here.
        Reader().read()


NEXT_INVOCATION_RULE_COMMIT = "b7427b6ed7e2b7aa8cd84389a7de7d68d890b9a5"


HANDOFF_NEXT_FIELD = re.compile(r"^-\s+Next:\s*(?P<value>.*)$", re.IGNORECASE)


NEXT_IMPL_VERIFY_INVOCATION = re.compile(
    r"^`/impl-verify\s+(?P<guide>\S+)\s+(?P<report>\S+)`$"
)


def next_invocation_report_path(text: str) -> str | None:
    """The implementation-report path named by one report's `- Next:` `/impl-verify`
    invocation, or None when the line names no such invocation (a different next step,
    an unparsed shape, or no `- Next:` line at all)."""
    values = _section_field_values(text, "## Handoff", HANDOFF_NEXT_FIELD)
    if len(values) != 1:
        return None
    match = NEXT_IMPL_VERIFY_INVOCATION.fullmatch(values[0].strip())
    if match is None:
        return None
    return match.group("report")


def next_invocation_errors(text: str, *, root: Path = ROOT) -> list[str]:
    """Errors for a `- Next:` `/impl-verify` invocation naming a report path absent
    from the tree — the shape `IV-03` measured."""
    report_path = next_invocation_report_path(text)
    if report_path is None or (root / report_path).exists():
        return []
    return [
        f"`- Next:` names `{report_path}`, which does not exist in the tree — a "
        "verifier that follows this handoff fails closed on a path nobody produced"
    ]


def _next_invocation_fixture(guide: str, report: str) -> str:
    """One materialized `## Handoff` section naming one `/impl-verify` invocation."""
    return "\n".join(
        (
            "# Implementation Report — fixture",
            "",
            "## Handoff",
            f"- Source: `{guide}`",
            f"- Next: `/impl-verify {guide} {report}`",
        )
    )


class NextInvocationPathTests(unittest.TestCase):
    """IV-03: a `- Next:` `/impl-verify` invocation names a report path that exists."""

    GUIDE = "docs/impl-guides/example-impl-guide-20260823-1200.md"

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_existing_report_path_produces_no_error(self) -> None:
        self.assertEqual(
            next_invocation_errors(
                _next_invocation_fixture(self.GUIDE, "start-impl/SKILL.md")
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_next_lines_report_path_resolves_or_is_refused_by_name(self) -> None:
        missing = (
            "docs/impl-guides/example-impl-guide-20260823-1200-"
            "impl-report-20260823-1300.md"
        )
        errors = next_invocation_errors(_next_invocation_fixture(self.GUIDE, missing))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(missing, errors[0])
        self.assertIn("does not exist", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_line_naming_no_impl_verify_invocation_is_not_guessed_about(
        self,
    ) -> None:
        text = "\n".join(
            (
                "## Handoff",
                f"- Source: `{self.GUIDE}`",
                f"- Next: `/start-impl {self.GUIDE}`",
            )
        )
        self.assertEqual(next_invocation_errors(text), [])


class NextInvocationPathBindingTests(unittest.TestCase):
    """Prospective staged reports name a `- Next:` path this tree actually carries."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = tracked_report_corpus(
            NEXT_INVOCATION_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {NEXT_INVOCATION_RULE_COMMIT} does not "
                "resolve here; the prospective boundary cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_names_a_next_path_that_exists(self) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    next_invocation_errors(text),
                    [],
                    f"{record}: `- Next:` names a path this tree does not carry",
                )


WAVE_GATE_EVIDENCE_RULE_COMMIT = "b7427b6ed7e2b7aa8cd84389a7de7d68d890b9a5"


WAVE_GATE_EXIT_STATUS_FIELD = re.compile(
    r"^-\s+\*\*Wave gate exit status:\*\*\s*(?P<value>.*)$", re.IGNORECASE
)


HANDOFF_EVIDENCE_FIELD = re.compile(r"^-\s+Evidence:\s*(?P<value>.*)$", re.IGNORECASE)


WAVE_GATE_BLOCKED_ENTRY = re.compile(r"(?i)\bwave\s+\d+\s*:\s*blocked\b")


EVIDENCE_CLAIMS_EVERY_WAVE_GATE_GREEN = re.compile(
    r"(?i)\bwave\s+gates?\b[^.]{0,60}\bexits?\s+0\b"
)


def wave_gate_evidence_errors(text: str) -> list[str]:
    """Errors when a report's Handoff `- Evidence:` line claims every wave gate
    exited clean while the report's own `- **Wave gate exit status:**` field records
    a blocked wave — the contradiction `IV-04` measured."""
    status_values = _section_field_values(
        text, "## Summary", WAVE_GATE_EXIT_STATUS_FIELD
    )
    evidence_values = _section_field_values(text, "## Handoff", HANDOFF_EVIDENCE_FIELD)
    if len(status_values) != 1 or len(evidence_values) != 1:
        return []
    status, evidence = status_values[0], evidence_values[0]
    if WAVE_GATE_BLOCKED_ENTRY.search(status) and (
        EVIDENCE_CLAIMS_EVERY_WAVE_GATE_GREEN.search(evidence)
    ):
        return [
            f"`- Evidence:` claims every wave gate exited clean ({evidence!r}) "
            "while `- **Wave gate exit status:**` records a blocked wave "
            f"({status!r})"
        ]
    return []


def _wave_gate_evidence_fixture(*, status: str, evidence: str) -> str:
    """One materialized report carrying both fields the contradiction compares."""
    return "\n".join(
        (
            "# Implementation Report — fixture",
            "",
            "## Summary",
            f"- **Wave gate exit status:** {status}",
            "",
            "## Handoff",
            f"- Evidence: `{evidence}`",
        )
    )


class WaveGateEvidenceAgreementTests(unittest.TestCase):
    """IV-04: the Handoff Evidence line never upgrades a blocked wave gate."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_blocked_wave_gate_field_contradicting_a_clean_evidence_line_is_refused(
        self,
    ) -> None:
        errors = wave_gate_evidence_errors(
            _wave_gate_evidence_fixture(
                status="wave 1: 0; wave 2: blocked — no managed-probe capacity",
                evidence="both wave gates exit 0 with generated receipts",
            )
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("blocked", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_wave_gate_field_and_evidence_line_agree_when_both_are_clean(
        self,
    ) -> None:
        self.assertEqual(
            wave_gate_evidence_errors(
                _wave_gate_evidence_fixture(
                    status="wave 1: 0; wave 2: 0",
                    evidence="both wave gates exit 0 with generated receipts",
                )
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_blocked_wave_named_honestly_in_evidence_is_admitted(self) -> None:
        self.assertEqual(
            wave_gate_evidence_errors(
                _wave_gate_evidence_fixture(
                    status="wave 1: 0; wave 2: blocked — no managed-probe capacity",
                    evidence=("wave 1 exits 0; wave 2 blocked, no receipt collected"),
                )
            ),
            [],
        )


class WaveGateEvidenceBindingTests(unittest.TestCase):
    """Prospective staged reports never let Evidence upgrade a blocked wave gate."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = tracked_report_corpus(
            WAVE_GATE_EVIDENCE_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {WAVE_GATE_EVIDENCE_RULE_COMMIT} does not "
                "resolve here; the prospective boundary cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_agrees_evidence_with_the_wave_gate_field(
        self,
    ) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    wave_gate_evidence_errors(text),
                    [],
                    f"{record}: Handoff Evidence upgrades a blocked wave gate",
                )


# OP-06 (`operator-findings-20261013-0618-delivery-overhead-cuts.md`): a closing outcome
# may carry a verification report's `## Effect readings` row instead of re-reading it,
# only while the row still matches and no covering card's declared scope changed since
# the commit it was measured at. That comparison is `<commit>` against HEAD, so it holds
# only for a report not yet committed: HEAD moves, and a committed report would redden on
# the next edit of a scope file it was right about. The binding sweep therefore reads
# only reports new to HEAD, and the rule is prospective without a boundary of its own —
# no committed report carries a `reused:` cell.
CLOSING_READING_REUSE_RULE_COMMIT = "76a01deba1e9da80c8e6336f4fdd4c869993990c"


OUTCOME_REPORT_ROLE = re.compile(r"(?:\A|/)outcome-review-.+-\d{8}-\d{4}\.md$")


EFFECT_READINGS_HEADING = "## Effect readings"


EFFECT_READINGS_COLUMNS = ("Finding", "Read how", "Value now", "Measured commit")


CLOSING_REUSE_MARKER = re.compile(r"\breused:", re.IGNORECASE)


CLOSING_REUSE_CITATION = re.compile(
    r"\breused:\s*(?P<report>\S+\.md)\s+at\s+(?P<commit>[0-9a-f]{7,40})\b"
)


IMPL_GUIDE_FIELD = re.compile(
    r"^-\s+\*\*Impl guide:\*\*\s*(?P<value>.*)$", re.IGNORECASE
)


CARD_SOURCE_LINE = re.compile(r"^\*\*Source:\*\*(?P<value>.*)$", re.MULTILINE)


def _plain_cell(cell: str) -> str:
    """A table cell without code-span marks and with whitespace runs collapsed."""
    return " ".join(cell.replace("`", "").split())


def _plain_rows(
    table: ReportTable | None, *required: str
) -> list[dict[str, str]] | None:
    """Each row as a column-to-plain-cell mapping, or None without the columns."""
    if table is None or not set(required) <= set(table.columns):
        return None
    return [
        {
            column: _plain_cell(cell)
            for column, cell in zip(table.columns, row, strict=True)
        }
        for row in table.rows
    ]


def _repo_text(root: Path, relative: str) -> str | None:
    """A repository-relative file's text, or None for an escaping or unreadable path."""
    path = PurePosixPath(relative)
    if not relative or path.is_absolute() or ".." in path.parts:
        return None
    try:
        return (root / relative).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _same_commit(left: str, right: str) -> bool:
    """Equal commit ids, one possibly an abbreviation of at least seven characters."""
    short, full = sorted((left, right), key=len)
    return len(short) >= 7 and full.startswith(short)


def _scope_hit(scope: str, changed: str) -> bool:
    """Whether a changed file lies inside one declared scope entry (file, dir, glob)."""
    directory = scope.rstrip("/")
    return (
        changed == directory
        or changed.startswith(directory + "/")
        or fnmatch.fnmatchcase(changed, scope)
    )


def _card_cites(body: str, ref: str) -> bool:
    """Whether a card's own `**Source:**` line cites exactly this finding ref."""
    cited = re.compile(r"(?<![\w./-])" + re.escape(ref) + r"(?![\w-])")
    return any(cited.search(line) for line in CARD_SOURCE_LINE.findall(body))


def _expected_effect_read_how(ref: str, root: Path) -> str | None:
    """The `Read how` its source report's `## Expected effects` row records."""
    source = _repo_text(root, ref.partition("#")[0])
    rows = _plain_rows(
        None if source is None else report_section_table(source, "## Expected effects"),
        "Finding",
        "Read how",
    )
    return next((row["Read how"] for row in rows or [] if row["Finding"] == ref), None)


def _matching_effect_reading(
    rows: list[dict[str, str]] | None, ref: str, commit: str
) -> dict[str, str] | None:
    """The verification row for this finding measured at the cited commit, if any."""
    return next(
        (
            row
            for row in rows or []
            if row["Finding"] == ref and _same_commit(row["Measured commit"], commit)
        ),
        None,
    )


def _reuse_scope_errors(
    ref: str, verification: str, commit: str, root: Path
) -> list[str]:
    """Errors when a card covering `ref` declares no scope or one changed since `commit`."""
    guides = _section_field_values(
        verification, "## Verification moment", IMPL_GUIDE_FIELD
    )
    guide_path = _plain_cell(guides[0]) if len(guides) == 1 else ""
    guide = _repo_text(root, guide_path)
    if guide is None:
        return [
            f"{ref}: the verification report names no readable `Impl guide`, so no "
            "covering card's declared scope can be read"
        ]
    declared = [
        (card, path)
        for card, body in round_evidence.card_sections(guide).items()
        if _card_cites(body, ref)
        for path in round_evidence.card_scope_paths(body)
    ]
    if not declared:
        return [
            f"{ref}: no card of {guide_path} that cites it declares a scope file, so "
            "an unchanged scope proves nothing"
        ]
    changed = git_output(
        "diff", "--name-only", "--no-renames", "-z", commit, "HEAD", root=root
    )
    if changed is None:
        return [
            f"{ref}: Git cannot compare {commit} with HEAD, so scope change is unproven"
        ]
    files = [name for name in changed.split("\0") if name]
    return [
        f"{ref}: {path} of card {card} changed since {commit} ({hit}), so the "
        "reading is stale and is measured fresh"
        for card, path in declared
        if (hit := next((name for name in files if _scope_hit(path, name)), None))
    ]


def _reused_row_errors(row: dict[str, str], root: Path) -> list[str]:
    """Errors for one `## Measurements` row whose Value now cites a reused reading."""
    ref = row["Finding"]
    citation = CLOSING_REUSE_CITATION.search(row["Value now"])
    if citation is None:
        return [
            f"{ref}: Value now cites `reused:` without "
            "`reused: <verification report> at <commit>`"
        ]
    report, commit = citation["report"], citation["commit"]
    errors: list[str] = []
    if row["Class"] != "achieved":
        errors.append(
            f"{ref}: a reused reading is carried only as `achieved`, not "
            f"{row['Class']!r}"
        )
    source_read_how = _expected_effect_read_how(ref, root)
    if source_read_how is None:
        errors.append(f"{ref}: its source report carries no `## Expected effects` row")
    elif source_read_how != row["Read how"]:
        errors.append(
            f"{ref}: Read how differs from its source row's {source_read_how!r}"
        )
    verification = _repo_text(root, report)
    if verification is None:
        return [*errors, f"{ref}: names {report}, which this tree does not carry"]
    reading = _matching_effect_reading(
        _plain_rows(
            report_section_table(verification, EFFECT_READINGS_HEADING),
            *EFFECT_READINGS_COLUMNS,
        ),
        ref,
        commit,
    )
    if reading is None:
        errors.append(
            f"{ref}: {report} has no `{EFFECT_READINGS_HEADING}` row for it "
            f"measured at {commit}"
        )
    else:
        if reading["Read how"] != row["Read how"]:
            errors.append(
                f"{ref}: Read how differs from the verification row's "
                f"{reading['Read how']!r}"
            )
        carried = CLOSING_REUSE_CITATION.sub("", row["Value now"])
        if re.search(r"\w", carried) and reading["Value now"] not in carried:
            errors.append(
                f"{ref}: Value now differs from the verification row's "
                f"{reading['Value now']!r}"
            )
    return [*errors, *_reuse_scope_errors(ref, verification, commit, root)]


def closing_reading_reuse_errors(text: str, *, root: Path = ROOT) -> list[str]:
    """Errors for every `reused:` row of a closing outcome report's Measurements.

    A row is admitted only as `achieved`, with its Read how equal to its source row's,
    backed by a verification `## Effect readings` row of the same finding, Read how and
    commit, while no file in the declared scope of any card citing the finding as
    Source changed between that commit and HEAD. Rows without `reused:` are not this
    reader's subject.
    """
    rows = _plain_rows(
        report_section_table(text, "## Measurements"),
        "Finding",
        "Class",
        "Value now",
        "Read how",
    )
    return [
        error
        for row in rows or []
        if CLOSING_REUSE_MARKER.search(row["Value now"])
        for error in _reused_row_errors(row, root)
    ]


class ClosingReadingReuseTests(unittest.TestCase):
    """OP-06: a verification's reading is reused at closing only while it stays true."""

    SOURCE = "docs/audits/example-report.md"
    FINDING = f"{SOURCE}#OP-01"
    OTHER_FINDING = f"{SOURCE}#OP-02"
    GUIDE = "docs/impl-guides/example-impl-guide-20261013-1200.md"
    VERIFICATION = "docs/impl-guides/example-impl-guide-20261013-1200-verify-report-20261013-1300.md"
    READ_HOW = "python3 tools/example.py --count"

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory(prefix="closing-reuse-")
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        _init_test_git_repository(self.root)

    def write(self, relative: str, text: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        _test_git(self.root, "add", relative)

    def commit(self, message: str) -> str:
        _test_git(self.root, "commit", "-q", "-m", message)
        return _test_git(self.root, "rev-parse", "HEAD")

    def card(self, number: int, cites: str, scope: str) -> str:
        return (
            f"### IMPL-{number}: card {number}\n\n**Source:** `{cites}`\n\n"
            f"#### Scope\n- Files: {scope}\n- New files: none\n\n"
            "#### Definition of Done\n- [ ] done\n\n"
        )

    def build(
        self,
        *,
        second_card_cites: str | None = None,
        first_card_scope: str = "`src/a.py`",
        reading_read_how: str = READ_HOW,
        reading_finding: str = FINDING,
    ) -> str:
        """Commit the measured tree, then a verification report that measured it."""
        self.write(
            self.SOURCE,
            "# Operator Findings Report — fixture\n\n## Expected effects\n"
            "| Finding | Observable | Read how | Value at emission |\n|---|---|---|---|\n"
            f"| `{self.FINDING}` | the count | `{self.READ_HOW}` | 9 |\n",
        )
        self.write(
            self.GUIDE,
            "# Implementation Guide — fixture\n\n"
            + self.card(1, self.FINDING, first_card_scope)
            + self.card(2, second_card_cites or self.OTHER_FINDING, "`src/b.py`"),
        )
        self.write("src/a.py", "a = 1\n")
        self.write("src/b.py", "b = 1\n")
        measured = self.commit("measured tree")
        self.write(
            self.VERIFICATION,
            "# Implementation Verification Report\n\n## Verification moment\n"
            f"- **Impl guide:** {self.GUIDE}\n\n{EFFECT_READINGS_HEADING}\n\n"
            "| Finding | Read how | Value now | Measured commit |\n|---|---|---|---|\n"
            f"| `{reading_finding}` | `{reading_read_how}` | 5 | `{measured}` |\n",
        )
        self.commit("verification report")
        return measured

    def outcome(
        self,
        commit: str,
        *,
        klass: str = "achieved",
        read_how: str = READ_HOW,
        value: str = "5",
        citation: str | None = None,
    ) -> str:
        cited = citation or f"reused: `{self.VERIFICATION}` at `{commit}`"
        return (
            "# Outcome Review — fixture\n\n## Measurements\n\n"
            "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
            "|---|---|---|---|---|---|\n"
            f"| `{self.FINDING}` | {klass} | the count | 9 | {value} — {cited} | "
            f"`{read_how}` |\n"
        )

    def touch(self, relative: str) -> None:
        self.write(relative, f"{relative} changed\n")
        self.commit(f"edit {relative}")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_reused_verification_reading_with_unchanged_scope_is_admitted(
        self,
    ) -> None:
        measured = self.build()
        self.touch("README.md")
        self.assertEqual(
            closing_reading_reuse_errors(self.outcome(measured), root=self.root), []
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_reused_verification_reading_after_a_scope_change_is_refused(
        self,
    ) -> None:
        measured = self.build()
        draft = self.outcome(measured)
        self.touch("src/a.py")
        errors = closing_reading_reuse_errors(draft, root=self.root)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("src/a.py of card IMPL-1 changed since", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_finding_covered_by_two_cards_is_reusable_while_neither_scope_changed(
        self,
    ) -> None:
        measured = self.build(second_card_cites=self.FINDING)
        draft = self.outcome(measured)
        self.touch("src/unrelated.py")
        self.assertEqual(closing_reading_reuse_errors(draft, root=self.root), [])
        self.touch("src/b.py")
        errors = closing_reading_reuse_errors(draft, root=self.root)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("src/b.py of card IMPL-2 changed since", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_reused_row_with_no_matching_verification_row_is_refused(self) -> None:
        measured = self.build(reading_finding=self.OTHER_FINDING)
        errors = closing_reading_reuse_errors(self.outcome(measured), root=self.root)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("has no `## Effect readings` row", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_verification_row_measured_at_another_commit_is_not_the_cited_one(
        self,
    ) -> None:
        measured = self.build()
        other = "0" * 40
        self.assertNotEqual(measured, other)
        errors = closing_reading_reuse_errors(self.outcome(other), root=self.root)
        self.assertTrue(
            any("has no `## Effect readings` row" in error for error in errors), errors
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_verification_row_with_another_read_how_is_refused(self) -> None:
        measured = self.build(reading_read_how="python3 tools/example.py --other")
        errors = closing_reading_reuse_errors(self.outcome(measured), root=self.root)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("differs from the verification row's", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_read_how_that_is_not_the_source_rows_is_refused(self) -> None:
        measured = self.build()
        errors = closing_reading_reuse_errors(
            self.outcome(measured, read_how="python3 tools/example.py --other"),
            root=self.root,
        )
        self.assertTrue(
            any("differs from its source row's" in error for error in errors), errors
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_value_the_verification_row_did_not_record_is_refused(self) -> None:
        measured = self.build()
        errors = closing_reading_reuse_errors(
            self.outcome(measured, value="7"), root=self.root
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("Value now differs from the verification row's", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_reading_that_is_not_the_effects_target_is_never_carried_as_achieved(
        self,
    ) -> None:
        measured = self.build()
        errors = closing_reading_reuse_errors(
            self.outcome(measured, klass="A"), root=self.root
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("carried only as `achieved`", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_covering_card_declaring_no_scope_file_proves_nothing(self) -> None:
        measured = self.build(first_card_scope="none")
        errors = closing_reading_reuse_errors(self.outcome(measured), root=self.root)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("declares a scope file", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_reused_cell_without_a_report_and_commit_is_refused(self) -> None:
        measured = self.build()
        errors = closing_reading_reuse_errors(
            self.outcome(measured, citation="reused: the verification"),
            root=self.root,
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("without `reused: <verification report> at <commit>`", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_freshly_measured_row_is_not_this_readers_subject(self) -> None:
        draft = self.outcome("0" * 40, citation="`python3 tools/example.py` printed 5")
        self.assertEqual(closing_reading_reuse_errors(draft, root=self.root), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_declared_scope_entry_matches_a_file_a_directory_and_a_glob(self) -> None:
        for scope, changed, expected in (
            ("src/a.py", "src/a.py", True),
            ("src/a.py", "src/ab.py", False),
            ("tools/test/", "tools/test/seam.py", True),
            ("tools/test", "tools/tester.py", False),
            ("*/SKILL.md", "impl-verify/SKILL.md", True),
            ("*/SKILL.md", "impl-verify/README.md", False),
        ):
            with self.subTest(scope=scope, changed=changed):
                self.assertIs(_scope_hit(scope, changed), expected)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_reuse_predicate_matches_only_the_cited_finding_and_commit(
        self,
    ) -> None:
        rows = [
            {"Finding": "a.md#OP-01", "Measured commit": "abcdef1234"},
            {"Finding": "a.md#OP-02", "Measured commit": "1234567890"},
        ]
        self.assertEqual(
            _matching_effect_reading(rows, "a.md#OP-01", "abcdef1"), rows[0]
        )
        self.assertIsNone(_matching_effect_reading(rows, "a.md#OP-01", "1234567"))
        self.assertIsNone(_matching_effect_reading(rows, "a.md#OP-01", "abcdef"))
        self.assertIsNone(_matching_effect_reading(None, "a.md#OP-01", "abcdef1"))


class ClosingReadingReuseBindingTests(unittest.TestCase):
    """A staged closing outcome reuses only what its verification still carries."""

    def outcome_reports(
        self,
    ) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpora = [
            tracked_report_corpus(
                CLOSING_READING_REUSE_RULE_COMMIT,
                prefix=f"{subtree}/",
                role=OUTCOME_REPORT_ROLE,
                subtree=subtree,
            )
            for subtree in ("docs/audits", "docs/plumbrule/audits")
        ]
        if any(corpus is None for corpus in corpora):
            self.skipTest(
                f"no Git work tree, or {CLOSING_READING_REUSE_RULE_COMMIT} does not "
                "resolve here; the prospective boundary cannot be derived"
            )
        post = [row for corpus in corpora if corpus is not None for row in corpus[0]]
        pre = [row for corpus in corpora if corpus is not None for row in corpus[1]]
        return post, pre

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_outcome_corpus_includes_docs_plumbrule_audits(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            boundary = _init_test_git_repository(root)
            report = "docs/plumbrule/audits/outcome-review-fixture-20990101-0000.md"
            path = root / report
            path.parent.mkdir(parents=True)
            path.write_text("# Outcome review fixture\n", encoding="utf-8")
            _test_git(root, "add", report)
            _test_git(root, "commit", "-q", "-m", "add toolkit outcome report")
            corpus = tracked_report_corpus(
                boundary,
                prefix="docs/plumbrule/audits/",
                role=OUTCOME_REPORT_ROLE,
                subtree="docs/plumbrule/audits",
                root=root,
            )
            self.assertIsNotNone(corpus)
            assert corpus is not None
            self.assertEqual([(report, "# Outcome review fixture\n")], corpus[0])

            requested_subtrees: list[tuple[str, str]] = []

            def record_corpus(_boundary, **kwargs):
                requested_subtrees.append((kwargs["prefix"], kwargs["subtree"]))
                return ([], [])

            with patch.object(
                sys.modules[__name__],
                "tracked_report_corpus",
                side_effect=record_corpus,
            ):
                self.outcome_reports()
            self.assertEqual(
                [
                    ("docs/audits/", "docs/audits"),
                    ("docs/plumbrule/audits/", "docs/plumbrule/audits"),
                ],
                requested_subtrees,
            )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_new_outcome_report_reuses_only_what_its_verification_carries(
        self,
    ) -> None:
        post, _ = self.outcome_reports()
        new = [
            (record, text)
            for record, text in post
            if git_output("cat-file", "-e", f"HEAD:{record}") is None
        ]
        if not new:
            self.skipTest(
                "no outcome report is new to HEAD; a committed report is judged when "
                "it is staged, and HEAD moving afterwards is not a defect of it"
            )
        for record, text in new:
            with self.subTest(report=record):
                self.assertEqual(
                    closing_reading_reuse_errors(text),
                    [],
                    f"{record}: a reused reading its verification does not carry",
                )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_outcome_report_committed_before_the_rule_reuses_a_reading(self) -> None:
        _, pre = self.outcome_reports()
        for record, text in pre:
            with self.subTest(report=record):
                self.assertEqual(
                    closing_reading_reuse_errors(text),
                    [],
                    f"{record}: predates the rule and cannot carry a `reused:` cell",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_verification_template_carries_the_effect_readings_columns(
        self,
    ) -> None:
        self.assertEqual(
            mandated_report_columns(
                IMPL_VERIFY_SKILL, VERIFICATION_TEMPLATE_ANCHOR, EFFECT_READINGS_HEADING
            ),
            EFFECT_READINGS_COLUMNS,
        )


TOOLKIT_VERSION_RULE_COMMIT = "b7427b6ed7e2b7aa8cd84389a7de7d68d890b9a5"


TOOLKIT_VERSION_FIELD = re.compile(
    r"^-\s+\*\*Toolkit version:\*\*\s*(?P<value>.*)$", re.IGNORECASE
)


BANNER_VERSION_LINE = re.compile(r"^\*plumbrule v(?P<value>\d+\.\d+\.\d+)\*\s*$")


def _tree_toolkit_version(*, root: Path = ROOT) -> str:
    """The tree's own `version.txt`, the single semver source `CLAUDE.md` names."""
    return (root / "version.txt").read_text(encoding="utf-8").strip()


def toolkit_version_errors(
    text: str, *, record: str | None = None, root: Path = ROOT
) -> list[str]:
    """Errors for a report whose declared/displayed toolkit version is not its own.

    A committed report is immutable, so its authority is ``git show <adding
    commit>:version.txt``. A staged-new report has no adding commit yet and is the one
    case that falls back to the live tree version it is about to ship with.
    """
    expected_version = _tree_toolkit_version(root=root)
    version_origin = "the tree's own"
    if record is not None:
        additions = path_adding_commits(root=root)
        if additions is None:
            return [
                f"{record}: the report's adding commit cannot be derived, so its "
                "toolkit version cannot be checked"
            ]
        adding_commit = additions.get(record)
        if adding_commit is not None:
            committed_version = git_output(
                "show", f"{adding_commit}:version.txt", root=root
            )
            if committed_version is None or not committed_version.strip():
                return [
                    f"{record}: `version.txt` cannot be read at the report's adding "
                    f"commit `{adding_commit}`"
                ]
            expected_version = committed_version.strip()
            version_origin = f"the report's adding commit `{adding_commit}`"
    errors: list[str] = []
    field_values = _section_field_values(text, "## Summary", TOOLKIT_VERSION_FIELD)
    if len(field_values) != 1:
        errors.append(
            "expected exactly one `- **Toolkit version:**` Summary field, found "
            f"{len(field_values)}"
        )
    elif field_values[0].strip("` ") != expected_version:
        errors.append(
            f"`- **Toolkit version:**` records {field_values[0]!r}, not "
            f"{version_origin} `{expected_version}`"
        )
    banners = [
        match.group("value")
        for line in reader_visible_markdown(text).visible
        if (match := BANNER_VERSION_LINE.match(line))
    ]
    if banners and banners[0] != expected_version:
        errors.append(
            f"the banner reads `plumbrule v{banners[0]}`, not {version_origin} "
            f"`{expected_version}`"
        )
    return errors


def _toolkit_version_fixture(*, field: str | None, banner: str | None) -> str:
    """One materialized report carrying an optional banner and Summary field."""
    lines: list[str] = []
    if banner is not None:
        lines.append(f"*plumbrule v{banner}*")
        lines.append("")
    lines.append("# Implementation Report — fixture")
    lines.append("")
    lines.append("## Summary")
    if field is not None:
        lines.append(f"- **Toolkit version:** {field}")
    return "\n".join(lines)


class ToolkitVersionDisplayTests(unittest.TestCase):
    """IV-05: a staged-new report displays the live tree's toolkit version."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_toolkit_version_field_matching_the_tree_produces_no_error(
        self,
    ) -> None:
        version = _tree_toolkit_version()
        self.assertEqual(
            toolkit_version_errors(
                _toolkit_version_fixture(field=version, banner=version)
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_missing_toolkit_version_field_is_refused_by_name(self) -> None:
        version = _tree_toolkit_version()
        errors = toolkit_version_errors(
            _toolkit_version_fixture(field=None, banner=version)
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("Toolkit version", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_stale_banner_is_refused_even_when_the_field_is_correct(self) -> None:
        version = _tree_toolkit_version()
        stale = "12.0.1" if version != "12.0.1" else "12.0.2"
        errors = toolkit_version_errors(
            _toolkit_version_fixture(field=version, banner=stale)
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("banner", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_committed_report_keeps_its_adding_commits_version_after_a_bump(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            (root / "version.txt").write_text("1.0.0\n", encoding="utf-8")
            record = (
                "docs/impl-guides/example-impl-guide-20990101-0000-"
                "impl-report-20990101-0100.md"
            )
            report = _toolkit_version_fixture(field="1.0.0", banner="1.0.0")
            path = root / record
            path.parent.mkdir(parents=True)
            path.write_text(report, encoding="utf-8")
            _test_git(root, "add", "version.txt", record)
            _test_git(root, "commit", "-q", "-m", "add report")
            (root / "version.txt").write_text("2.0.0\n", encoding="utf-8")

            self.assertEqual(
                toolkit_version_errors(report, record=record, root=root), []
            )
            self.assertTrue(
                toolkit_version_errors(report, root=root),
                "the control without report identity must still read the live bump",
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_staged_new_report_falls_back_to_the_live_tree_version(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            (root / "version.txt").write_text("2.0.0\n", encoding="utf-8")
            record = (
                "docs/impl-guides/example-impl-guide-20990101-0000-"
                "impl-report-20990101-0100.md"
            )
            report = _toolkit_version_fixture(field="2.0.0", banner="2.0.0")
            path = root / record
            path.parent.mkdir(parents=True)
            path.write_text(report, encoding="utf-8")
            _test_git(root, "add", record)

            self.assertNotIn(record, path_adding_commits(root=root) or {})
            self.assertEqual(
                toolkit_version_errors(report, record=record, root=root), []
            )


class ToolkitVersionDisplayBindingTests(unittest.TestCase):
    """Reports display the toolkit version at their own adding commit."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = tracked_report_corpus(
            TOOLKIT_VERSION_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {TOOLKIT_VERSION_RULE_COMMIT} does not "
                "resolve here; the prospective boundary cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_displays_its_own_committed_toolkit_version(
        self,
    ) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    toolkit_version_errors(text, record=record),
                    [],
                    f"{record}: the declared or displayed toolkit version is stale",
                )


# --- IMPL-6 (`…-0007`) / OP-05 / F-73, F-74: a report's claims about other artifacts --
#
# Round 15's implementation report asserted two things its own tree contradicted: that
# failure rows `F-64`..`F-70` "were registered" while the register at its adding commit
# ended at `F-63`, and that the guide it deviates from named
# `docs/cycle-state/evidence/round-13/` when that guide's only such literal is
# `round-15`. Measured over the five report-text readers this module already owned,
# falsifying either claim changed the output of **0** of them, while blanking the
# `Final tests:` figure changed exactly **1** — the contract bound the report's test
# reading to the tree and left its register and guide claims entirely unread. Both were
# caught by a human verifier as `IV-01`/`IV-02` instead, and the second was load-bearing:
# the false premise excused not retaining the round's evidence. These two readers resolve
# the claims against the artifacts they name, under the authority split the staged role
# gate already uses — a committed report against its own adding commit, a staged-new one
# against the live tree, so a register that grew afterwards cannot launder the claim.
CLAIM_RESOLUTION_RULE_COMMIT = (
    "0f38834"  # this round's own base — the guide's own commit
)
CLAIM_SECTIONS = ("## Follow-up", "## Deviations from plan")
DEVIATIONS_HEADING = "## Deviations from plan"
FAILURE_REGISTER_PATH = re.compile(
    r"^docs/(?:plumbrule/)?cycle-state/[^/]*failures[^/]*\.md$"
)
FAILURE_REGISTER_ROW = re.compile(r"^\|\s*F-(?P<id>\d+)\s*\|", re.M)
REGISTRATION_CLAIM = re.compile(r"regist", re.IGNORECASE)
FAILURE_ID = re.compile(r"`?F-(?P<id>\d+)`?")
FAILURE_ID_RANGE = re.compile(r"`?F-(?P<low>\d+)`?\s*\.\.\s*`?F-(?P<high>\d+)`?")
# The widest range a claim may expand. A malformed or reversed span names its two
# endpoints and nothing else, so a typo can never demand hundreds of absent rows.
FAILURE_RANGE_SPAN = 100
SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+")
PLAN_ATTRIBUTION = re.compile(r"\b(?:plan|guide)(?:'s)?\b", re.IGNORECASE)
QUOTED_PATH = re.compile(r"`(?P<path>[^`\s]*/[^`\s]*)`")
# `SOURCE_GUIDE_FIELD` above is the module's one reader of that bullet; a second copy
# here shadowed it and broke `_first_field_value`'s `group(2)` in five chain-head tests.
SOURCE_LINE = re.compile(r"^\*\*Source:\*\*")
QUOTED_GUIDE_PATH = re.compile(r"`(?P<path>docs/impl-guides/[^`\s]+\.md)`")


IMPOSSIBILITY_CLAIM = re.compile(
    r"\b(?:"
    r"impossib(?:le|ility)|unreachab(?:le|ility)|unavailab(?:le|ility)"
    r"|unsatisfiable|unmeetable|inaccessible|unattainable"
    r"|can(?:not|['’]t)|can\s+never|could(?:\s+not|n't)"
    r"|no\s+(?:possible|legal|available|supported)\s+(?:way|route|path|option)"
    r"|no\s+way|not\s+(?:possible|reachable|available)"
    r")\b",
    re.IGNORECASE,
)
FALSIFYING_COMMAND = re.compile(
    r"(?:"
    r"(?:falsifying\s+command|falsify(?:ing)?\s+with|re-?test(?:\s+command)?)"
    r"\s*:?\s*`[^`\n]+`"
    r"|`(?:"
    r"(?:python(?:3)?|git|rg|grep|bash|sh|npm|node|pytest|uv)\s+[^`\n]+"
    r"|(?:\.?\.?/)?[\w./-]+\.py\s+[^`\n]+"
    r")`"
    r")",
    re.IGNORECASE,
)
LITERAL_COMMAND_RESULT = re.compile(
    r"(?:"
    r"\b(?:exit(?:ed)?|rc|status|returncode)\s*(?:[:=]|was)?\s*"
    r"(?:`|\*{1,2})?-?\d+(?:`|\*{1,2})?(?!\d)"
    r"|\b(?:stdout|stderr|output|result|prints?|returned|yielded)\s*"
    r"(?:→|->|:|=|was)\s*"
    r"(?:`[^`\n]*`|\"[^\"\n]*\"|'[^'\n]*'|\[[^\]\n]*\]|\{[^}\n]*\}"
    r"|empty\b|none\b|-?\d+\b)"
    r"|(?:→|->)\s*(?:exit\s+(?:`|\*{1,2})?-?\d+(?:`|\*{1,2})?(?!\d)"
    r"|`[^`\n]*`|empty\b|none\b)"
    r")",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class FailureRegisterRow:
    """One F-row plus any contiguous physical continuation lines."""

    row_id: str
    text: str


def failure_register_rows(text: str) -> list[FailureRegisterRow]:
    """All visible F-rows, including rows appended without a repeated table header."""
    rows: list[FailureRegisterRow] = []
    current_id: str | None = None
    current: list[str] = []

    def finish() -> None:
        nonlocal current_id, current
        if current_id is not None:
            rows.append(FailureRegisterRow(current_id, "\n".join(current)))
        current_id, current = None, []

    for line in reader_visible_markdown(text).visible:
        match = FAILURE_REGISTER_ROW.match(line)
        if match:
            finish()
            current_id = f"F-{int(match.group('id'))}"
            current = [line]
            continue
        if current_id is None:
            continue
        if not line.strip() or line.startswith("#") or line.lstrip().startswith("|"):
            finish()
            continue
        current.append(line)
    finish()
    return rows


def changed_failure_register_rows(
    indexed_text: str, head_text: str
) -> list[FailureRegisterRow]:
    """Rows newly added or changed in the index, preserving duplicate occurrences."""
    remaining: dict[str, list[str]] = {}
    for row in failure_register_rows(head_text):
        remaining.setdefault(row.row_id, []).append(row.text)
    changed: list[FailureRegisterRow] = []
    for row in failure_register_rows(indexed_text):
        prior = remaining.get(row.row_id, [])
        if row.text in prior:
            prior.remove(row.text)
        else:
            changed.append(row)
    return changed


def failure_register_claim_errors(row: FailureRegisterRow) -> list[str]:
    """Missing falsification evidence for one row that claims a hard limit."""
    command_spans = tuple(FALSIFYING_COMMAND.finditer(row.text))
    prose = FALSIFYING_COMMAND.sub("", row.text)
    if IMPOSSIBILITY_CLAIM.search(prose) is None:
        return []
    errors: list[str] = []
    if not command_spans:
        errors.append(
            f"{row.row_id}: an impossibility/unreachability/unavailability claim "
            "names no backticked falsifying command"
        )
    # Command source is never its own result. Without masking, a command such as
    # ``python3 -c "print('output: 1')"`` could satisfy the output reader even when
    # the row carries no observed stdout or exit status at all.
    result_subject = FALSIFYING_COMMAND.sub("", row.text)
    if LITERAL_COMMAND_RESULT.search(result_subject) is None:
        errors.append(
            f"{row.row_id}: an impossibility/unreachability/unavailability claim "
            "records no literal command output or exit status"
        )
    return errors


def staged_failure_register_errors(*, root: Path = ROOT) -> list[str]:
    """Errors in only the changed failure-register rows from authoritative index bytes."""
    bound = staged_subject_paths()
    if bound is None:
        return []
    subjects = sorted(path for path in bound if FAILURE_REGISTER_PATH.fullmatch(path))
    if not subjects:
        return []
    staged = git_bytes("ls-files", "--stage", "-z", "--", *subjects, root=root)
    if staged is None:
        return ["failure-register index entries cannot be read"]
    entries = parse_index_entries(staged)
    absent = next(
        (
            path
            for path in subjects
            if not any(entry.stage == 0 for entry in entries.get(path, []))
        ),
        None,
    )
    if absent is not None:
        return [f"{absent} has no stage-0 entry in {root.resolve()}"]
    try:
        selected = [entries[path][0] for path in subjects]
        if any(
            len(entries[path]) != 1
            or entries[path][0].stage != 0
            or entries[path][0].mode not in ("100644", "100755")
            for path in subjects
        ):
            raise AssertionError(
                "failure register must have exactly one regular stage-0 index blob"
            )
        blobs = git_blob_batch(tuple(entry.oid for entry in selected), root=root)
        indexed = indexed_report_texts(subjects, entries, blobs.__getitem__)
    except (AssertionError, IndexError) as error:
        return [str(error)]
    errors: list[str] = []
    for path in subjects:
        raw_head = git_bytes("show", f"HEAD:{path}", root=root)
        head_text = (
            "" if raw_head is None else raw_head.decode("utf-8", errors="replace")
        )
        for row in changed_failure_register_rows(indexed[path], head_text):
            errors.extend(
                f"{path}: {error}" for error in failure_register_claim_errors(row)
            )
    return errors


def _visible_section_lines(text: str, heading: str) -> list[str]:
    """Reader-visible lines under one uniquely-headed level-two section.

    Empty for an absent or repeated heading: a section that is not uniquely identified
    carries no claim this reader can attribute, and inventing one would be worse than
    reading none.
    """
    lines = reader_visible_markdown(text).visible
    starts = [index for index, line in enumerate(lines) if line.strip() == heading]
    if len(starts) != 1:
        return []
    start = starts[0]
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("## ")
        ),
        len(lines),
    )
    return list(lines[start + 1 : end])


def _adding_commit(record: str | None, *, root: Path) -> str | None:
    """The commit that added ``record``, or ``None`` for a staged-new report."""
    if record is None:
        return None
    additions = path_adding_commits(root=root)
    return None if additions is None else additions.get(record)


def _artifact_text(path: str, commit: str | None, *, root: Path) -> str | None:
    """One tracked artifact's text at ``commit``, or from the live tree without one."""
    if commit is None:
        location = root / path
        return (
            location.read_text(encoding="utf-8", errors="replace")
            if location.is_file()
            else None
        )
    raw = git_bytes("show", f"{commit}:{path}", root=root)
    return None if raw is None else raw.decode("utf-8", errors="replace")


def claimed_register_ids(text: str) -> list[int]:
    """The failure-register ids a report asserts as registered, lowest first.

    The claim is what carries the assertion, never a bare mention: only a line of
    `## Follow-up` or `## Deviations from plan` that says something is registered
    contributes, which is exactly the shape of both round-15 sentences ("Seven failure
    rows were registered … (`F-64`..`F-70`)" and "Registered as `F-68`"). Ids are
    compared by integer value because the register's own rows are zero-padded early
    (`F-01`) and bare later (`F-64`).
    """
    claimed: set[int] = set()
    for heading in CLAIM_SECTIONS:
        for line in _visible_section_lines(text, heading):
            if not REGISTRATION_CLAIM.search(line):
                continue
            claimed.update(
                int(match.group("id")) for match in FAILURE_ID.finditer(line)
            )
            for span in FAILURE_ID_RANGE.finditer(line):
                low, high = int(span.group("low")), int(span.group("high"))
                if 0 <= high - low <= FAILURE_RANGE_SPAN:
                    claimed.update(range(low, high + 1))
    return sorted(claimed)


def _failure_register(*, record: str | None, root: Path) -> tuple[str, str] | None:
    """The run's failure-register text and the authority it was read from."""
    commit = _adding_commit(record, root=root)
    register_roots = ("docs/cycle-state/", "docs/plumbrule/cycle-state/")
    if commit is None:
        listing = git_output("ls-files", "--", *register_roots, root=root)
        origin = "the live tree"
    else:
        listing = git_output(
            "ls-tree", "-r", "--name-only", commit, "--", *register_roots, root=root
        )
        origin = f"the report's adding commit `{commit}`"
    if listing is None:
        return None
    texts = [
        found
        for path in listing.splitlines()
        if FAILURE_REGISTER_PATH.match(path.strip())
        and (found := _artifact_text(path.strip(), commit, root=root)) is not None
    ]
    return ("\n".join(texts), origin) if texts else None


def register_claim_errors(
    text: str, *, record: str | None = None, root: Path = ROOT
) -> list[str]:
    """Errors for a report claiming failure rows its own run's register does not carry."""
    claimed = claimed_register_ids(text)
    if not claimed:
        return []
    resolved = _failure_register(record=record, root=root)
    if resolved is None:
        return [
            f"the report claims {[f'F-{number}' for number in claimed]} as "
            "registered, but no failure register under either cycle-state root can be read "
            "to resolve the claim"
        ]
    register, origin = resolved
    carried = {int(row.group("id")) for row in FAILURE_REGISTER_ROW.finditer(register)}
    return [
        f"`F-{number}` is claimed as registered, but the failure register at {origin} "
        "carries no such row"
        for number in claimed
        if number not in carried
    ]


# --- OP-06 / F-79, OP-01 / F-88, IV-01, and round-28 operator item 8 ---------
#
# The three pre-existing cell readers once read only `## Card results`, each from a
# different historical boundary. Round 28 changes their *subject*: the same structured
# Evidence column in a verification report's `## Card verification` table, plus the
# guide command's own literal dict keys. `98ac37b` is the already-existing prospective
# boundary requested for that semantic expansion. Earlier reports remain immutable;
# constructed controls below keep every reader non-vacuous until a new report lands.
CARD_READING_RULE_COMMIT = REPORT_CELL_RULE_COMMIT
CARD_CELL_TERMINATION_RULE_COMMIT = REPORT_CELL_RULE_COMMIT
CARD_RESULT_TRUNCATION_RULE_COMMIT = REPORT_CELL_RULE_COMMIT


CARD_RESULTS_HEADING = "## Card results"
CARD_VERIFICATION_HEADING = "## Card verification"
CARD_EVIDENCE_HEADINGS = (CARD_RESULTS_HEADING, CARD_VERIFICATION_HEADING)
CARD_EVIDENCE_REF = re.compile(
    r"^`?(?P<guide>docs/(?:plumbrule/)?impl-guides/[^#`\s|]+\.md)"
    r"#(?P<card>IMPL-[0-9A-Za-z]+)`?$"
)


@dataclass(frozen=True)
class CardEvidenceCell:
    """One structurally parsed card table Evidence cell."""

    heading: str
    reference: str
    guide: str
    card: str
    evidence: str
    raw_evidence: str
    raw_row: str


def _raw_markdown_table_cells(line: str) -> tuple[str, ...]:
    """Table cells without trimming, for the truncation reader's byte-level suffix."""
    body = line.lstrip()
    if not body.startswith("|"):
        return ()
    body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return tuple(re.split(r"(?<!\\)\|", body))


def card_evidence_cells(text: str) -> list[CardEvidenceCell]:
    """Evidence cells from the two report-role card tables, using one table parser.

    Both the semantic cell and the raw suffix come from the exact row span returned by
    ``report_table_match``. A similarly worded row in Probe results or ordinary prose
    therefore cannot enter any of the four report-cell readers.
    """
    cells: list[CardEvidenceCell] = []
    for heading in CARD_EVIDENCE_HEADINGS:
        section = report_table_match(text, heading)
        if section is None:
            continue
        document, _start, _end, match = section
        columns = tuple(column.casefold() for column in match.table.columns)
        if columns.count("card") != 1 or columns.count("evidence") != 1:
            continue
        card_index = columns.index("card")
        evidence_index = columns.index("evidence")
        raw_rows = document.visible[match.start + 2 : match.end]
        for row, raw_line in zip(match.table.rows, raw_rows, strict=True):
            if max(card_index, evidence_index) >= len(row):
                continue
            reference = row[card_index].strip()
            ref_match = CARD_EVIDENCE_REF.fullmatch(reference)
            raw_cells = _raw_markdown_table_cells(raw_line)
            if ref_match is None or evidence_index >= len(raw_cells):
                continue
            cells.append(
                CardEvidenceCell(
                    heading=heading,
                    reference=reference.strip("` "),
                    guide=ref_match.group("guide"),
                    card=ref_match.group("card"),
                    evidence=row[evidence_index],
                    raw_evidence=raw_cells[evidence_index],
                    raw_row=raw_line,
                )
            )
    return cells


def _mapping_literals(text: str) -> list[Mapping[object, object]]:
    """Non-overlapping parseable mapping literals in prose, in source order."""
    mappings: list[Mapping[object, object]] = []
    cursor = 0
    while (start := text.find("{", cursor)) != -1:
        matched_end: int | None = None
        for end in (
            index for index in range(start + 1, len(text)) if text[index] == "}"
        ):
            try:
                value = ast.literal_eval(text[start : end + 1])
            except (SyntaxError, ValueError):
                continue
            if isinstance(value, Mapping):
                mappings.append(value)
                matched_end = end
                break
        cursor = start + 1 if matched_end is None else matched_end + 1
    return mappings


def _literal_dict_keys(
    expression: ast.AST,
    assignments: Mapping[str, ast.AST],
    resolving: frozenset[str] = frozenset(),
) -> frozenset[str] | None:
    """Complete literal string-key set of one dict expression, if derivable."""
    if isinstance(expression, ast.Name) and expression.id in assignments:
        if expression.id in resolving:
            return None
        return _literal_dict_keys(
            assignments[expression.id], assignments, resolving | {expression.id}
        )
    if isinstance(expression, ast.Dict):
        keys: set[str] = set()
        for key in expression.keys:
            if not isinstance(key, ast.Constant) or not isinstance(key.value, str):
                return None
            keys.add(key.value)
        return frozenset(keys)
    if isinstance(expression, ast.DictComp) and len(expression.generators) == 1:
        generator = expression.generators[0]
        if (
            generator.is_async
            or generator.ifs
            or not isinstance(generator.target, ast.Name)
            or not isinstance(expression.key, ast.Name)
            or expression.key.id != generator.target.id
        ):
            return None
        values = _literal_string_sequence(generator.iter, assignments, resolving)
        return None if values is None else frozenset(values)
    if (
        isinstance(expression, ast.Call)
        and expression.args
        and isinstance(expression.func, ast.Attribute)
        and expression.func.attr == "dumps"
    ):
        return _literal_dict_keys(expression.args[0], assignments, resolving)
    return None


def _literal_string_sequence(
    expression: ast.AST,
    assignments: Mapping[str, ast.AST],
    resolving: frozenset[str] = frozenset(),
) -> tuple[str, ...] | None:
    """A bounded, statically literal string sequence used by a dict comprehension."""
    if isinstance(expression, ast.Name) and expression.id in assignments:
        if expression.id in resolving:
            return None
        return _literal_string_sequence(
            assignments[expression.id], assignments, resolving | {expression.id}
        )
    if not isinstance(expression, (ast.List, ast.Tuple, ast.Set)):
        return None
    values: list[str] = []
    for element in expression.elts:
        if not isinstance(element, ast.Constant) or not isinstance(element.value, str):
            return None
        values.append(element.value)
    return tuple(values)


def _python_printed_dict_key_sets(command: str) -> list[frozenset[str]]:
    """Complete literal key sets printed by one inline ``python -c`` command."""
    try:
        words = shlex.split(command)
    except ValueError:
        return []
    source = next(
        (
            words[index + 2]
            for index, word in enumerate(words[:-2])
            if PurePosixPath(word).name in {"python", "python3"}
            and words[index + 1] == "-c"
        ),
        None,
    )
    if source is None:
        return []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    assignments: dict[str, ast.AST] = {}
    for statement in tree.body:
        if isinstance(statement, (ast.Assign, ast.AnnAssign)) and isinstance(
            statement.value, ast.AST
        ):
            targets = (
                statement.targets
                if isinstance(statement, ast.Assign)
                else [statement.target]
            )
            for target in targets:
                if isinstance(target, ast.Name):
                    assignments[target.id] = statement.value
    key_sets: list[frozenset[str]] = []
    for candidate in ast.walk(tree):
        if (
            isinstance(candidate, ast.Call)
            and isinstance(candidate.func, ast.Name)
            and candidate.func.id == "print"
        ):
            for argument in candidate.args:
                keys = _literal_dict_keys(argument, assignments)
                if keys is not None:
                    key_sets.append(keys)
    return key_sets


def guide_reading_dict_key_sets(
    guide_text: str, card: str
) -> tuple[frozenset[str], ...]:
    """Literal output key sets in a card's Reading-at-guide-time commands."""
    section_reader = getattr(_shard_2, "guide_card_section_lines", None)
    if section_reader is None:
        return ()
    lines = section_reader(guide_text, card, "Reading at guide time")
    key_sets: list[frozenset[str]] = []
    environment: dict[str, Any] = {}
    for line in lines:
        for token in GUARD._COMMONMARK.parseInline(line, environment):
            for child in token.children or ():
                if child.type == "code_inline":
                    key_sets.extend(_python_printed_dict_key_sets(child.content))
    return tuple(key_sets)


def _expected_card_reading_key_sets(
    cell: CardEvidenceCell, *, record: str | None, root: Path
) -> tuple[frozenset[str], ...]:
    commit = _adding_commit(record, root=root)
    guide_text = _artifact_text(cell.guide, commit, root=root)
    return (
        () if guide_text is None else guide_reading_dict_key_sets(guide_text, cell.card)
    )


def report_cell_rules_apply(record: str | None, *, root: Path = ROOT) -> bool:
    """Whether the prospective round-28 cell rules apply to ``record``."""
    if record is None:
        return True
    addition = _adding_commit(record, root=root)
    if addition is None:
        return True
    return _commit_is_ancestor(addition, REPORT_CELL_RULE_COMMIT, root=root) is not True


def card_result_reading_errors(
    text: str, *, record: str | None = None, root: Path = ROOT
) -> list[str]:
    """Errors for a card Evidence cell quoting a re-run reading (a
    mapping literal — an opening brace with a matching closing brace) that names
    no commit equal to this report's own `**Result commit:**` (`OP-06`), or drops
    keys the guide reading command's own printed dict promises.

    Scoped to a cell that quotes a mapping literal, never to every cell: most
    evidence is plain prose with nothing to date, and a report's whole-tree
    reading is already checked by `whole_tree_reading_errors` above. Equality
    is checked cheaply first — one span a literal prefix of the other, the
    shape every abbreviated Git commit already satisfies against its own full
    SHA — and only falls back to `_commit_is_ancestor` to prove a definite
    mismatch; an unresolvable span (a synthetic fixture, a shallow clone) fails
    open rather than manufacture a violation neither side can check, exactly as
    `whole_tree_reading_errors` already does for its own measurement commit.
    """
    cells = card_evidence_cells(text)
    if not cells:
        return []
    declared_field = _report_field_value(text, RESULT_COMMIT_FIELD_LINE)
    if declared_field is None:
        declared_field = _report_field_value(text, VERIFICATION_COMMIT_FIELD_LINE)
    declared_spans = (
        MEASUREMENT_COMMIT_SPAN.findall(declared_field) if declared_field else []
    )
    declared = declared_spans[0] if declared_spans else None
    errors: list[str] = []
    for cell in cells:
        card, evidence = cell.reference, cell.evidence
        masked = TEMPLATE_PLACEHOLDER_SPAN.sub("", evidence)
        open_brace, close_brace = masked.find("{"), masked.rfind("}")
        if open_brace == -1 or close_brace <= open_brace:
            continue
        mappings = _mapping_literals(evidence)
        expected_key_sets = _expected_card_reading_key_sets(
            cell, record=record, root=root
        )
        if expected_key_sets:
            if len(mappings) < len(expected_key_sets):
                errors.append(
                    f"{card}: the Evidence cell carries {len(mappings)} mapping "
                    f"output(s) for {len(expected_key_sets)} complete dict reading(s) "
                    "in the guide"
                )
            for index, (mapping, expected_keys) in enumerate(
                zip(mappings, expected_key_sets, strict=False), start=1
            ):
                carried_keys = frozenset(key for key in mapping if isinstance(key, str))
                if carried_keys == expected_keys:
                    continue
                missing_keys = sorted(expected_keys - carried_keys)
                unexpected_keys = sorted(carried_keys - expected_keys)
                errors.append(
                    f"{card}: mapping output {index} disagrees with the guide "
                    f"reading's complete key set; missing {missing_keys}, unexpected "
                    f"{unexpected_keys}"
                )
        named_spans = MEASUREMENT_COMMIT_SPAN.findall(evidence)
        own = [s for s in named_spans if declared and all(map(str.__eq__, s, declared))]
        named = (own or named_spans or [None])[0]
        if named is None:
            errors.append(
                f"{card}: the Evidence cell quotes a mapping literal but names no "
                "commit, so the reading it copies cannot be dated to any tree"
            )
            continue
        if declared is None:
            errors.append(
                f"{card}: the Evidence cell names `{named}`, but this report's "
                "own result/verification commit field names no commit to check it against"
            )
            continue
        if declared.startswith(named) or named.startswith(declared):
            continue
        if (
            _commit_is_ancestor(named, declared, root=root) is False
            or _commit_is_ancestor(declared, named, root=root) is False
        ):
            errors.append(
                f"{card}: the Evidence cell names `{named}`, which is neither "
                f"this report's own result/verification commit `{declared}` nor equal "
                "to it"
            )
    return errors


def card_result_cell_termination_errors(
    text: str, *, record: str | None = None, root: Path = ROOT
) -> list[str]:
    """Errors for a card Evidence cell that opens a mapping literal and
    never closes it (`OP-01`/`F-88`).

    `card_result_reading_errors` above identifies its subject by a *matched* brace
    pair, so a cell cut before its closing brace falls out of the check entirely —
    deleting one character turned a refused cell into an accepted one, which made
    truncating a defective cell the cheapest way to pass the guard that exists to
    catch exactly that damage. A cut cell does not contain the reading it claims to
    record, so it is refused here in its own right rather than exempted.

    A cell with no brace at all stays unchecked, the same boundary the sibling reader
    draws: most evidence is plain prose with no literal to terminate.
    """
    del record, root  # signature parity with its eight siblings; nothing is resolved
    errors: list[str] = []
    for cell in card_evidence_cells(text):
        card, evidence = cell.reference, cell.evidence
        open_brace, close_brace = evidence.find("{"), evidence.rfind("}")
        if open_brace == -1 or close_brace > open_brace:
            continue
        errors.append(
            f"{card}: the Evidence cell opens a mapping literal and never closes "
            "it, so the reading it claims to copy is cut mid-token and records "
            "nothing about any tree"
        )
    return errors


def card_result_cell_truncation_errors(
    text: str, *, record: str | None = None, root: Path = ROOT
) -> list[str]:
    """Errors for two derived card Evidence truncation signatures (`IV-01`).

    `card_result_cell_termination_errors` above only catches a cell cut *before*
    its closing brace; once the mapping literal happens to close, that check is
    silent even though everything after it — an elision marker, a closing clause
    — was still cut away. The tell is exact and already in the bytes: this
    module's own row template inserts exactly one separator space before the
    closing pipe, so a raw row ending in two or more spaces there carries a
    trailing space inside the cell itself, which is what a fixed-budget cut
    leaves and a completed cell never does.

    Verification reports have a second measured signature: every card row is
    within two source characters of the table's maximum and every row ends before
    sentence punctuation. That is the fixed character-budget shape which clipped
    all ten closure records in the 0805 report and all sixteen in its control.
    Uniform complete sentences and naturally varied prose do not match it.

    A lone cell with no mapping literal stays unchecked. It provides no population
    from which the uniform verification-table signature can be derived.
    """
    del record, root  # signature parity with its nine siblings; nothing is resolved
    errors: list[str] = []
    cells = card_evidence_cells(text)
    verification_cells = [
        cell for cell in cells if cell.heading == CARD_VERIFICATION_HEADING
    ]
    if len(verification_cells) >= 3:
        row_lengths = [len(cell.raw_row) for cell in verification_cells]
        uniform = max(row_lengths) - min(row_lengths) <= 2
        all_end_mid_token = all(
            re.search(
                r"[.!?…](?:[\"'”’)\]}*_`]+)?$",
                cell.raw_row.rstrip().removesuffix("|").rstrip(),
            )
            is None
            for cell in verification_cells
        )
        if uniform and all_end_mid_token:
            errors.extend(
                (
                    f"{cell.reference}: all {len(verification_cells)} Card "
                    "verification rows sit within two source characters of the "
                    "table maximum and end mid-token, the signature of a uniform "
                    "fixed-budget cut"
                )
                for cell in verification_cells
            )

    for cell in cells:
        card, evidence = cell.reference, cell.evidence
        open_brace, close_brace = evidence.find("{"), evidence.rfind("}")
        if open_brace == -1 or close_brace <= open_brace:
            continue
        if not re.search(r"\S {2,}$", cell.raw_evidence):
            continue
        errors.append(
            f"{card}: the Evidence cell closes its mapping literal but ends in "
            "two or more spaces before the row's closing pipe, the residue of "
            "an upstream cut, so the reading it copies is truncated"
        )
    return errors


def deviation_plan_literals(text: str) -> list[str]:
    """The path literals a deviation attributes to the plan or guide, in order.

    Attribution is read per sentence, not per entry: a deviation says several things,
    and only the sentence that names the plan or the guide is asserting what that
    artifact contains. Round 15's Deviation 1 is the fixture case — "The plan's
    Integration step named `docs/cycle-state/evidence/round-13/`".
    """
    literals: list[str] = []
    body = " ".join(_visible_section_lines(text, DEVIATIONS_HEADING))
    for sentence in SENTENCE_BOUNDARY.split(body):
        if not PLAN_ATTRIBUTION.search(re.sub(r"`[^`]*`", "", sentence)):
            continue
        for match in QUOTED_PATH.finditer(sentence):
            if match.group("path") not in literals:
                literals.append(match.group("path"))
    return literals


def _report_guide_path(text: str) -> str | None:
    """The guide a report deviates from: its `Source guide` field, else `**Source:**`."""
    visible = reader_visible_markdown(text).visible
    for line in visible:
        field = SOURCE_GUIDE_FIELD.match(line)
        if field and (match := QUOTED_GUIDE_PATH.search(field.group(2))):
            return match.group("path")
    for line in visible:
        if SOURCE_LINE.match(line.strip()) and (
            match := QUOTED_GUIDE_PATH.search(line)
        ):
            return match.group("path")
    return None


def deviation_guide_claim_errors(
    text: str, *, record: str | None = None, root: Path = ROOT
) -> list[str]:
    """Errors for a deviation quoting a literal the guide it names does not carry."""
    literals = deviation_plan_literals(text)
    if not literals:
        return []
    guide = _report_guide_path(text)
    if guide is None:
        return [
            f"the deviations attribute {literals} to the plan, but the report names no "
            "source guide those literals could be resolved against"
        ]
    commit = _adding_commit(record, root=root)
    origin = "the live tree" if commit is None else f"its adding commit `{commit}`"
    body = _artifact_text(guide, commit, root=root)
    if body is None:
        return [f"the guide `{guide}` cannot be read at {origin} to resolve {literals}"]
    return [
        f"a deviation attributes `{literal}` to the plan, but `{guide}` at {origin} "
        "carries no such literal"
        for literal in literals
        if literal not in body
    ]


def _claim_fixture(*, follow_up: str = "", deviation: str = "", guide: str = "") -> str:
    """One materialized implementation report carrying the claims under test."""
    lines = ["# Implementation Report — fixture", ""]
    if guide:
        lines.extend(["## Summary", f"- **Source guide:** `{guide}`", ""])
    if follow_up:
        lines.extend(["## Follow-up", follow_up, ""])
    if deviation:
        lines.extend([DEVIATIONS_HEADING, deviation, ""])
    return "\n".join(lines)


ROUND15_GUIDE = (
    "docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide"
    "-20260907-1925.md"
)


class RegisterClaimTests(unittest.TestCase):
    """F-73: a registered-row claim resolves against the run's own failure register."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_claimed_row_the_register_does_not_carry_is_refused_by_name(self) -> None:
        errors = register_claim_errors(
            _claim_fixture(
                follow_up="One row was registered while this round ran (`F-641`)."
            )
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("`F-641` is claimed as registered", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_claimed_row_the_register_carries_produces_no_error(self) -> None:
        self.assertEqual(
            register_claim_errors(
                _claim_fixture(follow_up="Registered as `F-01` while this round ran.")
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_range_claim_is_expanded_and_a_bare_mention_is_not_a_claim(self) -> None:
        self.assertEqual(
            claimed_register_ids(
                _claim_fixture(
                    follow_up="Seven failure rows were registered (`F-64`..`F-70`).",
                    deviation="1. **A deviation naming `F-999` without claiming it.**",
                )
            ),
            [64, 65, 66, 67, 68, 69, 70],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_report_claiming_nothing_reads_no_register(self) -> None:
        self.assertEqual(register_claim_errors(_claim_fixture()), [])


class FailureRegisterImpossibilityEvidenceTests(unittest.TestCase):
    """Prospective F-rows support a hard-limit claim with a falsifying measurement."""

    @staticmethod
    def row(reading: str, *, row_id: str = "F-131") -> FailureRegisterRow:
        return FailureRegisterRow(
            row_id,
            f"| {row_id} | guard | property | {reading} | commit `abcdef1` |",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_equivalent_hard_limit_claims_require_both_command_and_literal_result(
        self,
    ) -> None:
        claims = (
            "the route is impossible",
            "the endpoint has unreachability",
            "the capability is unavailable",
            "there is no legal route",
            "the tool cannot complete the operation",
            "the card is unsatisfiable",
        )
        for claim in claims:
            with self.subTest(claim=claim):
                errors = failure_register_claim_errors(self.row(claim))
                self.assertEqual(len(errors), 2, errors)
        measured = self.row(
            "The route is unreachable. Falsifying command: "
            '`python3 -c "print(\'reachable\')"`; stdout: "reachable"; exit 0.'
        )
        self.assertEqual(failure_register_claim_errors(measured), [])
        non_python = self.row(
            "The capability is unavailable. Falsifying command: `make verify`; "
            "stderr: `missing target`; exit 2."
        )
        self.assertEqual(failure_register_claim_errors(non_python), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_missing_command_and_missing_output_are_refused_separately(self) -> None:
        no_command = self.row("The route is impossible; stdout: `reachable`; exit 0.")
        no_output = self.row(
            'The route is impossible; falsify with `python3 -c "print(1)"`.'
        )
        command_errors = failure_register_claim_errors(no_command)
        output_errors = failure_register_claim_errors(no_output)
        self.assertEqual(len(command_errors), 1, command_errors)
        self.assertIn("command", command_errors[0])
        self.assertEqual(len(output_errors), 1, output_errors)
        self.assertIn("output or exit", output_errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_output_wording_inside_the_command_is_not_observed_output(self) -> None:
        row = self.row(
            "The route is unreachable; falsify with "
            "`python3 -c \"print('output: 1')\"`."
        )
        errors = failure_register_claim_errors(row)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("output or exit", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_headerless_and_physically_continued_rows_are_read(self) -> None:
        head = "\n".join(
            [
                "| # | Guard | Property | Reading | Against |",
                "|---|---|---|---|---|",
                "| F-130 | guard | property | measured result | commit |",
                "",
            ]
        )
        indexed = (
            head
            + "\n"
            + "\n".join(
                [
                    "A prose break before a headerless continuation block.",
                    "",
                    "| F-131 | guard | property | The route is unavailable.",
                    "Falsify with `python3 -c \"print('open')\"`; output: `open`; exit 0. | commit |",
                    "",
                ]
            )
        )
        changed = changed_failure_register_rows(indexed, head)
        self.assertEqual([row.row_id for row in changed], ["F-131"])
        self.assertEqual(failure_register_claim_errors(changed[0]), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_staged_index_bytes_win_when_the_worktree_differs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _init_test_git_repository(root)
            record = (
                "docs/cycle-state/review-cycle-delivery-fixture-failures-"
                "20990101-0000.md"
            )
            path = root / record
            path.parent.mkdir(parents=True)
            baseline = "\n".join(
                [
                    "| # | Guard | Property | Reading | Against |",
                    "|---|---|---|---|---|",
                    "| F-130 | guard | property | ordinary observation | commit |",
                    "",
                ]
            )
            invalid = baseline + (
                "| F-131 | guard | property | The route is unavailable; falsify with "
                "`python3 -c \"print('open')\"`. | commit |\n"
            )
            valid = baseline + (
                "| F-131 | guard | property | The route is unavailable; falsify with "
                "`python3 -c \"print('open')\"`; stdout: `open`; exit 0. | commit |\n"
            )
            path.write_text(baseline, encoding="utf-8")
            _test_git(root, "add", record)
            _test_git(root, "commit", "-q", "-m", "register")
            environment = {STAGED_SUBJECT_ENVIRONMENT: json.dumps([record])}

            path.write_text(invalid, encoding="utf-8")
            _test_git(root, "add", record)
            path.write_text(valid, encoding="utf-8")
            with patch.dict(os.environ, environment):
                staged_errors = staged_failure_register_errors(root=root)
            self.assertEqual(len(staged_errors), 1, staged_errors)
            self.assertIn("literal command output", staged_errors[0])

            _test_git(root, "add", record)
            path.write_text(invalid, encoding="utf-8")
            with patch.dict(os.environ, environment):
                self.assertEqual(staged_failure_register_errors(root=root), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_bound_staged_failure_register_rows_carry_falsifying_evidence(self) -> None:
        # This is the gate-connected entry point. The dispatcher binds staged paths;
        # an ordinary whole-tree run has no staged subject and therefore audits no
        # immutable historical row.
        self.assertEqual(
            staged_failure_register_errors(root=artifact_target_root()), []
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_gate_entry_point_reads_the_bound_target_root(self) -> None:
        # OP-29: run the gate-connected test itself under the binding the dispatcher
        # writes for a foreign target. Only that target's index holds the register,
        # so the toolkit's own index can neither pass the valid row nor name the
        # invalid one, and a bound directory that is not the worktree root errors.
        entry_point = (
            "test_bound_staged_failure_register_rows_carry_falsifying_evidence"
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            _init_test_git_repository(root)
            record = (
                "docs/cycle-state/review-cycle-delivery-fixture-failures-"
                "20990101-0000.md"
            )
            path = root / record
            path.parent.mkdir(parents=True)
            baseline = (
                "| # | Guard | Property | Reading | Against |\n"
                "|---|---|---|---|---|\n"
                "| F-130 | guard | property | ordinary observation | commit |\n"
            )
            path.write_text(baseline, encoding="utf-8")
            _test_git(root, "add", record)
            _test_git(root, "commit", "-qm", "register")
            claim = (
                "| F-131 | guard | property | The route is unavailable; falsify with "
                "`python3 -c \"print('open')\"`"
            )
            outcomes: dict[str, tuple[int, int, str]] = {}
            for case, bound, row in (
                ("valid", root, claim + "; stdout: `open`; exit 0. | commit |\n"),
                ("invalid", root, claim + ". | commit |\n"),
                ("not the worktree root", root / "docs", claim + ". | commit |\n"),
            ):
                path.write_text(baseline + row, encoding="utf-8")
                _test_git(root, "add", record)
                environment = {
                    "LIFECYCLE_GATE_TARGET_ROOT": str(bound),
                    STAGED_SUBJECT_ENVIRONMENT: json.dumps([record]),
                }
                result = unittest.TestResult()
                with patch.dict(os.environ, environment):
                    type(self)(entry_point).run(result)
                outcomes[case] = (
                    len(result.failures),
                    len(result.errors),
                    "".join(text for _, text in result.failures + result.errors),
                )
        self.assertEqual(outcomes["valid"][:2], (0, 0), outcomes["valid"][2])
        self.assertEqual(outcomes["invalid"][:2], (1, 0), outcomes["invalid"][2])
        self.assertIn(
            f"{record}: F-131: an impossibility/unreachability/unavailability claim "
            "records no literal command output or exit status",
            outcomes["invalid"][2],
        )
        outside = outcomes["not the worktree root"]
        self.assertEqual(outside[:2], (0, 1), outside[2])
        self.assertIn(
            "LIFECYCLE_GATE_TARGET_ROOT must name the exact Git worktree root",
            outside[2],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_register_absent_from_the_target_index_is_refused_by_name(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            _init_test_git_repository(root)
            record = (
                "docs/cycle-state/review-cycle-delivery-fixture-failures-"
                "20990101-0000.md"
            )
            environment = {STAGED_SUBJECT_ENVIRONMENT: json.dumps([record])}
            with patch.dict(os.environ, environment):
                self.assertEqual(
                    staged_failure_register_errors(root=root),
                    [f"{record} has no stage-0 entry in {root}"],
                )


class DeviationGuideClaimTests(unittest.TestCase):
    """F-74: a literal a deviation attributes to the guide occurs in that guide."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_literal_the_guide_does_not_carry_is_refused_by_name(self) -> None:
        errors = deviation_guide_claim_errors(
            _claim_fixture(
                guide=ROUND15_GUIDE,
                deviation=(
                    "1. **The plan's Integration step named "
                    "`docs/cycle-state/evidence/round-97/`** — carried forward."
                ),
            )
        )
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("`docs/cycle-state/evidence/round-97/`", errors[0])
        self.assertIn(ROUND15_GUIDE, errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_guides_own_literal_produces_no_error(self) -> None:
        self.assertEqual(
            deviation_guide_claim_errors(
                _claim_fixture(
                    guide=ROUND15_GUIDE,
                    deviation=(
                        "1. **The plan's Integration step named "
                        "`docs/cycle-state/evidence/round-15/`** — carried forward."
                    ),
                )
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_sentence_naming_neither_plan_nor_guide_asserts_nothing(self) -> None:
        self.assertEqual(
            deviation_plan_literals(
                _claim_fixture(
                    deviation=(
                        "1. **Two readings were executed from a file** — "
                        "`tests/nowhere/at/all.py` was rewritten in place."
                    )
                )
            ),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_code_span_words_do_not_establish_plan_attribution(self) -> None:
        path_only = (
            "## Deviations from plan\n\n"
            "1. This report supersedes `reports/a-impl-guide-20261022-0956.md` "
            "with no product change.\n"
        )
        prose = (
            "## Deviations from plan\n\n"
            "1. The guide named `docs/cycle-state/evidence/round-13/` for the record.\n"
        )
        self.assertEqual(
            ([], ["docs/cycle-state/evidence/round-13/"]),
            (deviation_plan_literals(path_only), deviation_plan_literals(prose)),
        )


ROUND17_BASE_COMMIT = "020a5f360f6d185d781617f5abd6639f700f828b"


ROUND16_REPORT_ADD_COMMIT = "1645771"
ROUND23_GUIDE = (
    "docs/impl-guides/operator-findings-20260908-1720-round-23-package-"
    "impl-guide-20260908-1745.md"
)


def _card_result_fixture(
    *,
    result_commit: str,
    evidence: str,
    heading: str = CARD_RESULTS_HEADING,
    guide: str = "docs/impl-guides/g.md",
    card: str = "IMPL-1",
) -> str:
    """One materialized report carrying one structured card Evidence row."""
    return "\n".join(
        [
            "# Implementation Report — fixture",
            "",
            "## Summary",
            f"- **Result commit:** {result_commit}",
            "",
            heading,
            "",
            "| Card | Outcome | Evidence |",
            "|------|---------|----------|",
            f"| `{guide}#{card}` | implemented | {evidence} |",
            "",
        ]
    )


def _uniform_card_verification_fixture(
    row_lengths: Sequence[int], endings: Sequence[str]
) -> str:
    """A verification table with exact physical row lengths for clamp controls."""
    if len(row_lengths) != len(endings):
        raise AssertionError("one ending is required for every row length")
    rows: list[str] = []
    for number, (target, ending) in enumerate(
        zip(row_lengths, endings, strict=True), 1
    ):
        prefix = f"| `docs/impl-guides/g.md#IMPL-{number}` | verified | "
        stem = "Independent closure evidence "
        suffix = f"{ending} |"
        padding = target - len(prefix) - len(stem) - len(suffix)
        if padding < 1:
            raise AssertionError("target row is too short for the fixture")
        repeated = ("measured evidence " * ((padding // 18) + 2))[:padding]
        prose_padding = repeated[:-1] + " "
        rows.append(prefix + stem + prose_padding + suffix)
    if [len(row) for row in rows] != list(row_lengths):
        raise AssertionError("fixture did not produce its declared row lengths")
    return "\n".join(
        [
            "# Verification Report — fixture",
            "",
            "## Card verification",
            "",
            "| Card | Outcome | Evidence |",
            "|------|---------|----------|",
            *rows,
            "",
        ]
    )


class CardResultReadingTests(unittest.TestCase):
    """OP-06/F-79: a card Evidence cell's copied reading names this
    report's own Result commit whenever it quotes a mapping literal."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_stamped_mapping_cell_matching_the_result_commit_is_unflagged(
        self,
    ) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence=f"reading re-run: `{'a' * 7}` — {{'x': 1}}",
        )
        self.assertEqual(card_result_reading_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_unstamped_mapping_cell_is_refused_naming_the_card(self) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence="reading re-run: {'x': 1}",
        )
        errors = card_result_reading_errors(fixture)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("docs/impl-guides/g.md#IMPL-1", errors[0])
        self.assertIn("names no commit", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_mapping_cell_stamped_with_a_different_commit_is_refused(self) -> None:
        # The exact shape of round 16's own defect: the cited commit is a real,
        # resolvable ancestor of the declared Result commit, never the commit
        # itself — `6b51f9b` of `9fd7acc`, reproduced here with two of this
        # repository's own immutable commits standing in the same relation.
        fixture = _card_result_fixture(
            result_commit=f"`{ROUND17_BASE_COMMIT}`",
            evidence=f"reading re-run: `{ROUND16_REPORT_ADD_COMMIT}` — {{'x': 1}}",
        )
        errors = card_result_reading_errors(fixture)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("docs/impl-guides/g.md#IMPL-1", errors[0])
        self.assertIn(ROUND16_REPORT_ADD_COMMIT, errors[0])
        self.assertIn(ROUND17_BASE_COMMIT, errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_cell_naming_its_own_commit_after_a_foreign_one_is_unflagged(
        self,
    ) -> None:
        own_span = ROUND17_BASE_COMMIT[:7]
        evidence = (
            f"reading re-run: `{ROUND16_REPORT_ADD_COMMIT}` — {{'x': 1}}; "
            f"independent check at `{own_span}`"
        )
        fixture = _card_result_fixture(
            result_commit=f"`{ROUND17_BASE_COMMIT}`",
            evidence=evidence,
            heading=CARD_VERIFICATION_HEADING,
        )
        self.assertEqual(card_result_reading_errors(fixture), [])

        foreign_only = fixture.replace(f"; independent check at `{own_span}`", "")
        errors = card_result_reading_errors(foreign_only)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(ROUND16_REPORT_ADD_COMMIT, errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_cell_with_no_mapping_literal_is_unchecked(self) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence="reading re-run: ownership_guard_line 794, no braces here",
        )
        self.assertEqual(card_result_reading_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_mapping_cell_with_the_result_commit_field_itself_unstamped_refuses(
        self,
    ) -> None:
        fixture = _card_result_fixture(
            result_commit="uncommitted — measurement only",
            evidence="reading re-run: `abcdef1` — {'x': 1}",
        )
        errors = card_result_reading_errors(fixture)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("names no commit to check it against", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_card_verification_is_read_by_the_same_commit_reader(self) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence="reading re-run: {'x': 1}",
            heading=CARD_VERIFICATION_HEADING,
        )
        self.assertEqual(len(card_result_reading_errors(fixture)), 1)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_partial_output_dict_cannot_stand_for_the_guides_full_key_set(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            guide = root / "docs/impl-guides/g.md"
            guide.parent.mkdir(parents=True)
            guide.write_text(
                "\n".join(
                    [
                        "### IMPL-1: fixture",
                        "",
                        "#### Reading at guide time",
                        "",
                        "- **Read how:** `python3 -c \"print({'alpha': True, "
                        "'beta': False})\"`",
                        "",
                        "#### What to do",
                    ]
                ),
                encoding="utf-8",
            )
            partial = _card_result_fixture(
                result_commit=f"`{'a' * 40}`",
                evidence=f"reading re-run: `{'a' * 7}` — {{'alpha': True}}",
                heading=CARD_VERIFICATION_HEADING,
            )
            errors = card_result_reading_errors(partial, root=root)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("'beta'", errors[0])
            wrong = partial.replace("{'alpha': True}", "{'alpha': True, 'gamma': 3}")
            wrong_errors = card_result_reading_errors(wrong, root=root)
            self.assertEqual(len(wrong_errors), 1, wrong_errors)
            self.assertIn("'beta'", wrong_errors[0])
            self.assertIn("'gamma'", wrong_errors[0])
            full = partial.replace("{'alpha': True}", "{'alpha': True, 'beta': False}")
            self.assertEqual(card_result_reading_errors(full, root=root), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_extra_mappings_after_the_guides_readings_are_unflagged(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            guide = root / "docs/impl-guides/g.md"
            guide.parent.mkdir(parents=True)
            guide.write_text(
                "\n".join(
                    [
                        "### IMPL-1: fixture",
                        "",
                        "#### Reading at guide time",
                        "",
                        "- **Read how:** `python3 -c \"print({'alpha': True})\"`",
                        "",
                        "#### What to do",
                    ]
                ),
                encoding="utf-8",
            )
            named = f"`{'a' * 7}`"
            result_commit = f"`{'a' * 40}`"
            fixture = _card_result_fixture(
                result_commit=result_commit,
                evidence=(
                    f"reading re-run: {named} — "
                    "{'alpha': True}, {'extra': 1}, {'more': 2}"
                ),
                heading=CARD_VERIFICATION_HEADING,
            )
            self.assertEqual(card_result_reading_errors(fixture, root=root), [])

            reordered = fixture.replace(
                "{'alpha': True}, {'extra': 1}, {'more': 2}",
                "{'extra': 1}, {'alpha': True}, {'more': 2}",
            )
            errors = card_result_reading_errors(reordered, root=root)
            self.assertEqual(len(errors), 1, errors)
            self.assertTrue(
                errors[0]
                .split(": ", maxsplit=1)[1]
                .startswith("mapping output 1 disagrees"),
                errors[0],
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_multiple_guide_commands_compare_with_their_corresponding_outputs(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            guide = root / "docs/impl-guides/g.md"
            guide.parent.mkdir(parents=True)
            guide.write_text(
                "\n".join(
                    [
                        "### IMPL-1: fixture",
                        "",
                        "#### Reading at guide time",
                        "",
                        "Source: `python3 -c \"print({'before': 1})\"`",
                        "Corrected: `python3 -c \"print({'after': 2, 'state': 3})\"`",
                        "",
                        "#### What to do",
                    ]
                ),
                encoding="utf-8",
            )
            evidence = (
                f"`{'a' * 7}`; source {{'before': 1}}; corrected "
                "{'after': 2, 'state': 3}"
            )
            fixture = _card_result_fixture(
                result_commit=f"`{'a' * 40}`",
                evidence=evidence,
                heading=CARD_VERIFICATION_HEADING,
            )
            self.assertEqual(card_result_reading_errors(fixture, root=root), [])
            omitted = fixture.replace("{'after': 2, 'state': 3}", "{'after': 2}")
            errors = card_result_reading_errors(omitted, root=root)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("'state'", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_cyclic_command_aliases_are_bounded_and_unread(self) -> None:
        self.assertEqual(
            _python_printed_dict_key_sets('python3 -c "a=b; b=a; print(a)"'),
            [],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_round_23_dict_comprehension_requires_all_five_output_keys(
        self,
    ) -> None:
        guide_text = (ROOT / ROUND23_GUIDE).read_text(encoding="utf-8")
        expected = frozenset(
            {
                "start-impl/SKILL.md",
                "impl-verify/SKILL.md",
                "outcome-review/SKILL.md",
                "tools/round_evidence.py",
                "tools/wave_driver.py",
            }
        )
        self.assertEqual(guide_reading_dict_key_sets(guide_text, "IMPL-6"), (expected,))
        partial = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence=(
                f"reading re-run at `{'a' * 7}`: "
                "{'start-impl/SKILL.md': {'states_ordering': True}, "
                "'impl-verify/SKILL.md': {'states_ordering': True}, "
                "'outcome-review/SKILL.md': {'states_ordering': True}}"
            ),
            heading=CARD_VERIFICATION_HEADING,
            guide=ROUND23_GUIDE,
            card="IMPL-6",
        )
        errors = card_result_reading_errors(partial)
        self.assertEqual(len(errors), 1, errors)
        self.assertEqual(
            errors,
            [
                f"{ROUND23_GUIDE}#IMPL-6: mapping output 1 disagrees with the guide reading's complete "
                "key set; missing ['tools/round_evidence.py', 'tools/wave_driver.py'], "
                "unexpected []"
            ],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_report_cell_rules_begin_after_the_existing_boundary(self) -> None:
        self.assertTrue(report_cell_rules_apply(None))
        self.assertFalse(
            report_cell_rules_apply(
                "docs/impl-guides/operator-findings-20260805-0802-impl-guide-"
                "20260805-0805-verify-report-20260805-1024.md"
            )
        )
        with (
            patch(f"{__name__}._adding_commit", return_value="boundary-or-ancestor"),
            patch(f"{__name__}._commit_is_ancestor", return_value=True),
        ):
            self.assertFalse(report_cell_rules_apply("docs/impl-guides/old.md"))
        with (
            patch(f"{__name__}._adding_commit", return_value="later"),
            patch(f"{__name__}._commit_is_ancestor", return_value=False),
        ):
            self.assertTrue(report_cell_rules_apply("docs/impl-guides/new.md"))


class ClaimResolutionBindingTests(unittest.TestCase):
    """Post-rule implementation reports assert nothing their own tree contradicts."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = tracked_report_corpus(
            CLAIM_RESOLUTION_RULE_COMMIT, role=IMPLEMENTATION_REPORT_ROLE
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {CLAIM_RESOLUTION_RULE_COMMIT} does not "
                "resolve here; the prospective boundary cannot be derived"
            )
        return corpus

    @staticmethod
    def _fixture_git(root: Path, *args: str) -> str:
        completed = subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )
        return completed.stdout.strip()

    def _committed_unadmitted_report_fixture(
        self, root: Path, cards: tuple[str, ...]
    ) -> dict[str, Any]:
        self._fixture_git(root, "init", "--quiet", "--initial-branch=main")
        self._fixture_git(root, "config", "user.email", "reader@example.invalid")
        self._fixture_git(root, "config", "user.name", "Reader")

        guide = "docs/impl-guides/fixture-impl-guide.md"
        card_tag = "[" + ", ".join(cards) + "]"
        guide_lines = ["# Guide", "**Delivery round:** 1 of 50", ""]
        for index, card in enumerate(cards):
            product = f"src/{chr(ord('a') + index)}.py"
            guide_lines.extend(
                [
                    f"### {card}: Fixture",
                    "",
                    "#### Scope",
                    f"- Files: `{product}`",
                    "- New files: none",
                    "- Dependencies: none",
                    "",
                    "#### Definition of Done",
                    "- [ ] fixture card bytes exist",
                    "",
                ]
            )
        guide_path = root / guide
        guide_path.parent.mkdir(parents=True)
        guide_path.write_text("\n".join(guide_lines), encoding="utf-8")
        self._fixture_git(root, "add", "--all")
        self._fixture_git(root, "commit", "--quiet", "--message", f"guide {card_tag}")

        card_paths = [f"src/{chr(ord('a') + index)}.py" for index in range(len(cards))]
        for index, product in enumerate(card_paths):
            path = root / product
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"VALUE = {index + 1}\n", encoding="utf-8")
        self._fixture_git(root, "add", "--all")
        self._fixture_git(
            root, "commit", "--quiet", "--message", f"card bytes {card_tag}"
        )
        product_commit = self._fixture_git(root, "rev-parse", "HEAD")

        report_path = "docs/impl-guides/fixture-impl-report-20260101-1000.md"
        successor_path = "docs/impl-guides/fixture-impl-report-20260101-1100.md"
        facts: dict[str, Any] = {
            "schema": "mechanical-report-v1",
            "role": "implementation",
            "title": "Implementation report",
            "sources": [guide, "none"],
            "delivery_round": "1 of 50",
            "sections": {
                "Summary": {"fields": {"Result commit": f"`{product_commit}`"}},
                "Card results": {
                    "columns": ["Card", "Outcome", "Evidence"],
                    "rows": [
                        [f"`{guide}#{card}`", "implemented", "fixture card bytes"]
                        for card in cards
                    ],
                },
                "Deviations from plan": "none",
            },
            "handoff": {
                "State": "implemented",
                "Evidence": "fixture card bytes",
                "Next": "/impl-verify",
            },
        }
        report_text = report_preflight.render_draft(
            facts, artifact_path=report_path, root=root
        )
        report_file = root / report_path
        report_file.parent.mkdir(parents=True, exist_ok=True)
        report_file.write_text(report_text, encoding="utf-8")
        self._fixture_git(root, "add", "--all")
        self._fixture_git(
            root,
            "commit",
            "--quiet",
            "--message",
            f"implementation report {card_tag}",
        )

        decision = "docs/audits/operator-decisions-fixture.md#UW-01"
        register = root / "docs/audits/operator-decisions-fixture.md"
        register.parent.mkdir(parents=True)
        register.write_text(
            "| Decision | Guide | Cards | Commits | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| UW-01 | {guide} | {', '.join(cards)} | {product_commit} | "
            "lost writer return | Mateusz | approved |\n",
            encoding="utf-8",
        )
        self._fixture_git(root, "add", "--all")
        self._fixture_git(
            root, "commit", "--quiet", "--message", f"approved act {card_tag}"
        )

        deviation_lines = [
            "unadmitted-writer: "
            f"{card} — launch not admitted; decision `{decision}`; commits "
            f"`{product_commit}`; native record none; tier unknown; model unknown; "
            "effort unknown; cost unknown"
            for card in cards
        ]
        bare_refusals = [
            "unadmitted writer: add exactly one deviation line: " + line
            for line in deviation_lines
        ]
        committed_refusals = [
            refusal
            + f"; `{report_path}` is committed history, so carry the line in its "
            "same-attempt successor: the same facts through `round_close.py draft` "
            f"plus `## Superseded report` reading This report supersedes `{report_path}` "
            "for the same delivery round and attempted card subset."
            for refusal in bare_refusals
        ]
        return {
            "guide": guide,
            "report_path": report_path,
            "successor_path": successor_path,
            "report_text": report_text,
            "facts": facts,
            "decision": decision,
            "deviation_lines": deviation_lines,
            "bare_refusals": bare_refusals,
            "committed_refusals": committed_refusals,
        }

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_claims_only_registered_rows(self) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    register_claim_errors(text, record=record),
                    [],
                    f"{record}: a claimed failure row is in no register",
                )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_quotes_its_guides_own_literals(self) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    deviation_guide_claim_errors(text, record=record),
                    [],
                    f"{record}: a deviation attributes a literal to the guide that "
                    "the guide does not carry",
                )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_binds_unadmitted_writer_deviations(self) -> None:
        post, pre = self.reports()
        for record, text in [*post, *pre]:
            with self.subTest(report=record):
                self.assertEqual(
                    report_preflight.unadmitted_writer_errors(
                        text, root=ROOT, artifact_path=record
                    ),
                    [],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_unadmitted_writer_reader_refuses_a_missing_deviation_line(self) -> None:
        with tempfile.TemporaryDirectory(prefix="unadmitted-report-reader-") as raw:
            root = Path(raw)

            def git(*args: str) -> str:
                completed = subprocess.run(
                    ["git", "-C", str(root), *args],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                return completed.stdout.strip()

            git("init", "--quiet", "--initial-branch=main")
            git("config", "user.email", "reader@example.invalid")
            git("config", "user.name", "Reader")
            guide = "docs/impl-guides/fixture-impl-guide.md"
            guide_path = root / guide
            guide_path.parent.mkdir(parents=True)
            guide_path.write_text(
                "# Guide\n\n### IMPL-1: Fixture\n\n#### Scope\n- Files: `src/a.py`\n",
                encoding="utf-8",
            )
            git("add", "--all")
            git("commit", "--quiet", "--message", "guide")
            (root / "src").mkdir()
            (root / "src/a.py").write_text("fixture\n", encoding="utf-8")
            git("add", "--all")
            git("commit", "--quiet", "--message", "card bytes")
            product = git("rev-parse", "HEAD")
            decision = "docs/audits/operator-decisions-fixture.md#UW-01"
            register = root / "docs/audits/operator-decisions-fixture.md"
            register.parent.mkdir(parents=True)
            register.write_text(
                "| Decision | Guide | Cards | Commits | Reason | Operator | Status |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| UW-01 | {guide} | IMPL-1 | {product} | lost writer return | "
                "Mateusz | approved |\n",
                encoding="utf-8",
            )
            git("add", "--all")
            git("commit", "--quiet", "--message", "approved act")
            report_path = "docs/impl-guides/fixture-implementation-report.md"
            digest = "b" * 64
            deviation = (
                "unadmitted-writer: IMPL-1 — launch not admitted; decision "
                f"`{decision}`; commits `{product}`; native record `{digest}`; "
                "tier unknown; model unknown; effort unknown; cost unknown"
            )

            def report(line: str = "") -> str:
                return (
                    "# Implementation report\n\n"
                    f"**Source:** `{guide}`, `none`\n"
                    f"- **Result commit:** `{product}`\n\n"
                    "## Card results\n\n| Card | Outcome | Evidence |\n"
                    "|---|---|---|\n"
                    f"| `{guide}#IMPL-1` | implemented | fixture |\n\n"
                    "## Deviations from plan\n\n" + (f"- {line}\n" if line else "")
                )

            missing = report()
            attempt_base = report_preflight.attempt_base_commit(missing, root)
            self.assertNotEqual(attempt_base, product)
            self.assertTrue(
                report_preflight._commit_is_ancestor(root, attempt_base, product),
                (attempt_base, product),
            )
            guard = report_preflight._guard()
            artifact, _shape = guard._artifact_from_text(report_path, missing)
            self.assertEqual(
                {"IMPL-1"},
                {
                    guard._canonical_artifact_path(ref).rsplit("#", 1)[-1]
                    for ref in guard.effective_attempted_cards(
                        artifact, committed=False
                    )
                },
            )
            self.assertEqual(
                [decision],
                [
                    act["decision"]
                    for act in round_evidence.unadmitted_writer_acts(root, guide=guide)
                ],
            )
            self.assertEqual(
                [
                    "unadmitted writer: add exactly one deviation line: "
                    + deviation.replace(f"`{digest}`", "none")
                ],
                report_preflight.unadmitted_writer_errors(
                    missing, root=root, artifact_path=report_path
                ),
            )
            self.assertEqual(
                [],
                report_preflight.unadmitted_writer_errors(
                    report(deviation), root=root, artifact_path=report_path
                ),
            )
            register.unlink()
            git("add", "--all")
            git("commit", "--quiet", "--message", "remove act")
            self.assertEqual(
                ["unadmitted writer: remove unsupported deviation line: " + deviation],
                report_preflight.unadmitted_writer_errors(
                    report(deviation), root=root, artifact_path=report_path
                ),
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_report_committed_before_its_act_names_the_successor_route(self) -> None:
        with tempfile.TemporaryDirectory(prefix="committed-unadmitted-report-") as raw:
            root = Path(raw)
            fixture = self._committed_unadmitted_report_fixture(root, ("IMPL-1",))
            report_path = fixture["report_path"]
            report_text = fixture["report_text"]
            refusal = fixture["committed_refusals"][0]
            self.assertEqual(
                [refusal],
                report_preflight.unadmitted_writer_errors(
                    report_text, root=root, artifact_path=report_path
                ),
            )

            draft = root / report_path
            command = [
                sys.executable,
                str(Path(report_preflight.__file__).with_name("round_close.py")),
                "preflight",
                "--root",
                str(root),
                "--draft",
                str(draft),
                "--artifact-path",
                report_path,
                "--role",
                "implementation",
            ]
            preflight = subprocess.run(
                command, capture_output=True, text=True, check=False
            )
            self.assertEqual(
                1, preflight.returncode, preflight.stderr + preflight.stdout
            )
            self.assertEqual([refusal], json.loads(preflight.stdout)["errors"])

            readiness = root / "readiness.json"
            readiness.write_text(
                json.dumps(
                    {
                        "admitted_head": self._fixture_git(root, "rev-parse", "HEAD"),
                        "collection": {"receipts": []},
                        "required_readings": [],
                    }
                ),
                encoding="utf-8",
            )
            before_verifier = subprocess.run(
                [*command, "--before-verifier", str(readiness)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                1,
                before_verifier.returncode,
                before_verifier.stderr + before_verifier.stdout,
            )
            self.assertIn(refusal, json.loads(before_verifier.stdout)["errors"])

            successor_facts = {
                **fixture["facts"],
                "sections": {
                    **fixture["facts"]["sections"],
                    "Deviations from plan": "- " + fixture["deviation_lines"][0],
                    "Superseded report": (
                        f"This report supersedes `{report_path}` for the same delivery "
                        "round and attempted card subset."
                    ),
                },
            }
            successor_path = fixture["successor_path"]
            successor = report_preflight.render_draft(
                successor_facts, artifact_path=successor_path, root=root
            )
            self.assertEqual(
                [],
                report_preflight.implementation_readiness_errors(
                    successor, root=root, artifact_path=successor_path
                ),
            )
            successor_file = root / successor_path
            successor_file.write_text(successor, encoding="utf-8")
            self._fixture_git(root, "add", "--all")
            self._fixture_git(
                root,
                "commit",
                "--quiet",
                "--message",
                "same-attempt successor [IMPL-1]",
            )
            from tools import round_close

            self.assertEqual(
                [report_path],
                round_close.attempt_lineage(root, successor, successor_path),
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_missing_line_of_a_committed_report_names_the_successor_route(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory(prefix="committed-unadmitted-report-") as raw:
            root = Path(raw)
            fixture = self._committed_unadmitted_report_fixture(
                root, ("IMPL-1", "IMPL-2")
            )
            self.assertEqual(
                fixture["committed_refusals"],
                report_preflight.unadmitted_writer_errors(
                    fixture["report_text"],
                    root=root,
                    artifact_path=fixture["report_path"],
                ),
            )
            self.assertEqual(
                fixture["bare_refusals"],
                report_preflight.unadmitted_writer_errors(
                    fixture["report_text"],
                    root=root,
                    artifact_path="docs/impl-guides/uncommitted-report.md",
                ),
            )


class CardResultReadingBindingTests(unittest.TestCase):
    """Both report roles added after `98ac37b` stamp complete copied readings."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = tracked_report_corpus(CARD_READING_RULE_COMMIT, role=REPORT_ROLE_NAME)
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {CARD_READING_RULE_COMMIT} does not resolve "
                "here; the prospective boundary cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_stamps_its_own_copied_readings(self) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    card_result_reading_errors(text, record=record),
                    [],
                    f"{record}: a card Evidence cell quotes a mapping "
                    "literal naming no commit equal to this report's own Result "
                    "commit",
                )


class CardResultCellTerminationTests(unittest.TestCase):
    """OP-01/F-88: an Evidence cell that opens a mapping literal closes it."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_unterminated_mapping_cell_is_refused_naming_the_card(self) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence="reading re-run: {'unscoped_paths_by_card': {'IMPL-1': ['a.m",
        )
        errors = card_result_cell_termination_errors(fixture)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("docs/impl-guides/g.md#IMPL-1", errors[0])
        self.assertIn("never closes it", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_terminated_mapping_cell_is_unflagged(self) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence=f"reading re-run: `{'a' * 7}` — {{'x': 1}}",
        )
        self.assertEqual(card_result_cell_termination_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_cell_with_no_mapping_literal_is_still_unchecked(self) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence="reading re-run: ownership_guard_line 794, no braces here",
        )
        self.assertEqual(card_result_cell_termination_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_card_verification_is_read_by_the_same_termination_reader(self) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence="reading re-run: {'open': ['value'",
            heading=CARD_VERIFICATION_HEADING,
        )
        self.assertEqual(len(card_result_cell_termination_errors(fixture)), 1)


class CardResultCellTerminationBindingTests(unittest.TestCase):
    """Both report roles added after `98ac37b` quote mapping literals whole."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = tracked_report_corpus(
            CARD_CELL_TERMINATION_RULE_COMMIT, role=REPORT_ROLE_NAME
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {CARD_CELL_TERMINATION_RULE_COMMIT} does not "
                "resolve here; the prospective boundary cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_terminates_its_mapping_literals(self) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    card_result_cell_termination_errors(text, record=record),
                    [],
                    f"{record}: a card Evidence cell opens a mapping "
                    "literal and never closes it",
                )


class CardResultCellTruncationTests(unittest.TestCase):
    """IV-01: fixed-budget card Evidence truncation is refused."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_cell_ending_in_two_trailing_spaces_is_refused_naming_the_card(
        self,
    ) -> None:
        # The exact shape of round 19's own measured defect: the mapping literal
        # closes cleanly, but the prose after it — an elision marker, a closing
        # clause — was cut away by an upstream fixed-budget elision, leaving the
        # cell's own trailing space to abut the row template's separator space.
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence="reading re-run: {'x': 1} — all ",
        )
        errors = card_result_cell_truncation_errors(fixture)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("docs/impl-guides/g.md#IMPL-1", errors[0])
        self.assertIn("truncated", errors[0])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_cleanly_terminated_mapping_cell_is_unflagged(self) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence=f"reading re-run: `{'a' * 7}` — {{'x': 1}}",
        )
        self.assertEqual(card_result_cell_truncation_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_unterminated_mapping_cell_stays_the_termination_readers_subject(
        self,
    ) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence="reading re-run: {'unscoped_paths_by_card': {'IMPL-1': ['a.m ",
        )
        self.assertEqual(card_result_cell_truncation_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_cell_with_no_mapping_literal_stays_unchecked(self) -> None:
        # Round 17's own `IMPL-8` shape: two trailing spaces with no brace at all.
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence="reading re-run: ownership_guard_line 794, no braces here ",
        )
        self.assertEqual(card_result_cell_truncation_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_card_verification_is_read_by_the_same_truncation_reader(self) -> None:
        fixture = _card_result_fixture(
            result_commit=f"`{'a' * 40}`",
            evidence=f"reading re-run: `{'a' * 7}` — {{'x': 1}} cut ",
            heading=CARD_VERIFICATION_HEADING,
        )
        self.assertEqual(len(card_result_cell_truncation_errors(fixture)), 1)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_uniform_mid_token_verification_rows_are_refused(self) -> None:
        # The measured 0805 shape: all ten physical rows landed at the renderer's
        # 402/403-character ceiling, each with its sole closure record cut mid-word.
        fixture = _uniform_card_verification_fixture(
            [402, 403, 403, 402, 403, 403, 402, 403, 403, 402],
            [
                "packag",
                "exactly a",
                "git sta",
                "untr",
                "res",
                "sym",
                "ar",
                "conta",
                "JAV",
                "termi",
            ],
        )
        errors = card_result_cell_truncation_errors(fixture)
        self.assertEqual(len(errors), 10, errors)
        self.assertTrue(all("uniform fixed-budget cut" in error for error in errors))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_varied_length_mid_word_rows_are_not_a_uniform_cut(self) -> None:
        fixture = _uniform_card_verification_fixture(
            [240, 321, 403], ["first fragmen", "second fragmen", "third fragmen"]
        )
        self.assertEqual(card_result_cell_truncation_errors(fixture), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_uniform_complete_sentences_are_not_a_cut(self) -> None:
        fixture = _uniform_card_verification_fixture(
            [402, 403, 402],
            ["first result.", "second result.", "third result."],
        )
        self.assertEqual(card_result_cell_truncation_errors(fixture), [])


class CardResultCellTruncationBindingTests(unittest.TestCase):
    """Both report roles added after `98ac37b` carry untruncated mapping cells."""

    def reports(self) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        corpus = tracked_report_corpus(
            CARD_RESULT_TRUNCATION_RULE_COMMIT, role=REPORT_ROLE_NAME
        )
        if corpus is None:
            self.skipTest(
                f"no Git work tree, or {CARD_RESULT_TRUNCATION_RULE_COMMIT} does "
                "not resolve here; the prospective boundary cannot be derived"
            )
        return corpus

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_report_quotes_untruncated_mapping_cells(self) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    card_result_cell_truncation_errors(text, record=record),
                    [],
                    f"{record}: a card Evidence cell closes its mapping "
                    "literal but is itself cut short",
                )


if __name__ == "__main__":
    unittest.main()
