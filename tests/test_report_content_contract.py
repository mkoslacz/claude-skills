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

import base64
import binascii
import functools
import html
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
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Any
from unittest.mock import patch

from markdown_it.rules_block.table import escapedSplit

from tests.contract_support import (
    ROOT,
    active_instruction_markdown,
    contains_vendor_model,
    markdown_blocks,
    section_body,
    tracked_markdown_records,
)
from tests.support import load_guard
from tests.test_runtime_execution_contract import (
    PROBE_RESULTS_HEADING as RUNTIME_PROBE_RESULTS_HEADING,
)
from tests.test_runtime_execution_contract import (
    probe_table as runtime_probe_table,
)
from tools.probe_runner import Probe as RunnerProbe
from tools.probe_runner import validate as runner_validate
from tools.probe_runner import validate_probe_content as runner_validate_probe_content
from tools import durable_projection, protected_runtime_record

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


def _derive_paths_added_before(
    boundary: str, subtree: str, root: Path
) -> set[str] | None:
    """The uncached derivation `paths_added_before` memoises.

    Two Git calls, not one per path: `git log --diff-filter=A -- <path>` costs ~120 ms
    here and the corpus grows every round, so a per-path loop would put seconds into the
    suite. Read as `-z` records for the reason CLAUDE.md documents — a report filename
    holding a space or a non-ASCII character is a measured case, and here it decides
    whether a file is inspected at all. None when there is no work tree or `boundary`
    does not resolve (a shallow clone), so the caller can skip rather than invent an
    answer. A tracked report with no adding commit at all — written and staged but not
    yet committed — is not in the returned set and is therefore in scope, which is the
    one moment the defect is still cheap to fix.
    """
    ancestors = git_output("rev-list", boundary, root=root)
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
    if ancestors is None or log is None:
        return None
    ancestor_commits = set(ancestors.split())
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
        if path.startswith(prefix) and (role is None or role.search(path))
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
    staged = staged_subject_paths() if root.resolve() == ROOT.resolve() else None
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


# --- confirmation-style measurement evidence ------------------------------------------
#
# The operator's own addition to IMPL-1 of the …-2039 guide: "a confirmation that happened
# and was written into no artifact a reader can check" reached the Step 1.6 recurrence gate
# at three prior cycles. Every fix before this one was an instruction to write the
# confirmation down, and every one of the three lost it at integration — the identical
# vocabulary, twice, in two different immutable reports:
# `…-1025-impl-report-20260806-1342.md`'s `IMPL-1`/`IMPL-2`/`IMPL-3` rows ("**nothing
# changed; measurement recorded**") and `…-1517-impl-report-20260806-1857.md`'s `IMPL-9`
# row ("DoD 4/4; measurement only — nothing changed; measurement recorded"). Neither report
# carries a quoted sentence or a command's recorded result anywhere near the claim; both
# assert a confirmation a reader cannot check. This mirrors `NamedModelInReportsTests`
# above on purpose — read that class first — with the same four-vector defense:
#
#   subject set  Every tracked report matching REPORT_ROLE_NAME under docs/impl-guides/
#                that also carries the confirmation-claim vocabulary below — narrowed the
#                same two ways: report-role shape, then presence of the trigger — never a
#                literal list of paths.
#   scope        Not whole-document. Measured directly against both known defective
#                reports while designing this guard: each legitimately quotes *something*
#                unrelated elsewhere in its own many-card round, so a whole-document check
#                false-passes both. `confirmation_claim_scopes` narrows the check to the
#                same table row (a `| ... |` line — the shape both known defects actually
#                are) or the same blank-line-delimited paragraph, so an unrelated card's
#                quote can no longer license this card's unevidenced claim.
#   boundary     A report whose adding commit is an ancestor of
#                CONFIRMATION_EVIDENCE_RULE_COMMIT is outside the class — every measured
#                instance predates the obligation and is committed and immutable, so an
#                ungated sweep would deadlock with no legal repair. OP-03
#                (`…-1336-round-10-boundary-package.md`) moved the boundary forward again,
#                past a third instance (`…-v5-…-impl-report-20260904-0424.md`) a corrected
#                report superseded 15 minutes later in the same round
#                (`…-impl-report-20260904-0445.md`, which carries checkable evidence and
#                stays post-rule) — the first commit after which every remaining post-rule
#                carrier is clean.
#   exception    Deliberately absent, not merely empty. Every known defect is pre-rule;
#                manufacturing a post-rule exception with nothing real to except would be
#                exactly the "fixture merely shaped like the failure" CLAUDE.md already
#                records as a defanging pattern. If a genuine future case needs one — an
#                operator-confirmed "nothing left to measure", the shape IMPL-11/IMPL-13 of
#                the …-1517 guide already use for a bare no-probe-by-design decision — it is
#                added with the exact non-blank, exactly-one-match shape TIER_ROW_EXCEPTIONS
#                enforces above, not a second design invented from scratch.
CONFIRMATION_EVIDENCE_RULE_COMMIT = (
    "fa057b88b4dd84e2b52fd61927abc6fd986907f2"  # 2026-09-04 04:34
)
CONFIRMATION_CLAIM = re.compile(
    r"(?<![\w-])measurement (?:only|recorded)", re.IGNORECASE
)
QUOTED_SENTENCE = re.compile(r'"[^"\n]{15,}"')
# A bare command *mention* with nothing recorded after it is not evidence — the same
# "identified but not resolved" distinction NamedModelInReportsTests draws for a tier row
# that names *the* model without saying which one.
COMMAND_RESULT = re.compile(r"`(?:git|npm|python3|node)\b[^`]*`\s*(?:→|->|:|,)\s*\S")

PRE_RULE_CONFIRMATION_FLOOR = 10
PRE_RULE_CONFIRMATION_SCOPE_FLOOR = 5
POST_RULE_CONFIRMATION_FLOOR = 1


def _probe_results_line_indices(text: str) -> frozenset[int]:
    """Every 0-indexed line of `text` that falls inside its own `## Probe results`
    section.

    IMPL-19 (`…-2350.md#IV-06`): derived from the exact heading
    `tests/test_runtime_execution_contract.py`'s `PROBE_RESULTS_HEADING` names and the
    same to-next-`## `-heading span `probe_table` there already scans internally
    (`lines.index(PROBE_RESULTS_HEADING)` to the next `## ` line) — reused rather than
    re-derived, so this file never carries a second local parser for what marks that
    section. `probe_table` returning `None` (no such heading at all) is the one case
    with no section to exclude; any other return — including the malformed-table `([],
    [])` shape — still means the heading is present, so the whole span is excluded
    regardless of whether the table under it parses cleanly.
    """
    if runtime_probe_table(text) is None:
        return frozenset()
    lines = text.splitlines()
    start = lines.index(RUNTIME_PROBE_RESULTS_HEADING)
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    return frozenset(range(start, end))


def confirmation_claim_scopes(text: str) -> list[str]:
    """Text spans containing a confirmation-style measurement claim.

    The enclosing table row for a `| ... |` line (the shape both measured defects are), or
    the enclosing blank-line-delimited paragraph otherwise. Scoped rather than
    whole-document: a report can legitimately quote something unrelated anywhere else in a
    many-card round, and a whole-document check would let that license an unevidenced claim
    elsewhere in the same file — measured directly against both known defective reports
    while this guard was designed.

    A line inside the report's own `## Probe results` section (see
    `_probe_results_line_indices`) never becomes a scope: a probe row's byte-exact
    `payload_new` can reproduce this exact defect phrasing on purpose, as a target for
    the probe's mutation, and that is not an unevidenced confirmation claim — it is the
    documented lifecycle shape `references/review-lifecycle.md` requires be written with
    no prose around it.
    """
    lines = text.splitlines()
    excluded = _probe_results_line_indices(text)
    paragraphs: list[str] = []
    current: list[str] = []
    for line in lines:
        if line.strip():
            current.append(line)
        elif current:
            paragraphs.append("\n".join(current))
            current = []
    if current:
        paragraphs.append("\n".join(current))
    line_to_paragraph: dict[str, str] = {}
    for paragraph in paragraphs:
        for line in paragraph.splitlines():
            line_to_paragraph.setdefault(line, paragraph)
    scopes: list[str] = []
    for index, line in enumerate(lines):
        if index in excluded:
            continue
        if not CONFIRMATION_CLAIM.search(line):
            continue
        if line.lstrip().startswith("|"):
            scopes.append(line)
        else:
            scopes.append(line_to_paragraph.get(line, line))
    return scopes


def has_checkable_evidence(scope: str) -> bool:
    """Whether `scope` carries a quoted sentence or a command's recorded result.

    Either shape is admissible on its own: the defect this guard names is "no quoted
    sentence **and** no command output", so either one present is evidence present.
    """
    return bool(QUOTED_SENTENCE.search(scope) or COMMAND_RESULT.search(scope))


class ConfirmationEvidenceInReportsTests(unittest.TestCase):
    """The operator's addition to IMPL-1 of the …-2039 guide (this round): a
    confirmation-style measurement claim ("measurement only" / "measurement recorded" —
    the exact words this repository's own reports have now used for the identical defect,
    twice, immutably) must carry a quoted sentence or a recorded command result in its own
    row or paragraph. See the module-level comment above `CONFIRMATION_EVIDENCE_RULE_COMMIT`
    for the four-vector defense this mirrors from `NamedModelInReportsTests`.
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
            [record for record, text in post if CONFIRMATION_CLAIM.search(text)],
            [record for record, text in pre if CONFIRMATION_CLAIM.search(text)],
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_confirmation_claim_carries_checkable_evidence(
        self,
    ) -> None:
        post, _ = self.reports()
        # The floors are the ungated parser-drift alarm; see `sweeping_the_whole_corpus`.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(post),
                POST_RULE_CONFIRMATION_FLOOR,
                f"the sweep found {len(post)} post-rule report(s) claiming a confirmation-"
                f"style measurement, below the {POST_RULE_CONFIRMATION_FLOOR} measured — this "
                "report has stopped carrying the phrase or the trigger no longer matches, and "
                "the check below is running on air",
            )
        scopes_checked = 0
        for record in post:
            text = (ROOT / record).read_text(encoding="utf-8")
            scopes = confirmation_claim_scopes(text)
            scopes_checked += len(scopes)
            for index, scope in enumerate(scopes):
                with self.subTest(report=record, occurrence=index):
                    self.assertTrue(
                        has_checkable_evidence(scope),
                        f"{record}: a confirmation-style measurement claim "
                        "('measurement only' / 'measurement recorded') carries neither a "
                        f"quoted sentence nor a recorded command result in its own row or "
                        f"paragraph ({scope[:200]!r})",
                    )
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                scopes_checked,
                POST_RULE_CONFIRMATION_FLOOR,
                f"only {scopes_checked} post-rule confirmation-claim scope(s) found, below "
                f"the {POST_RULE_CONFIRMATION_FLOOR} measured — the scoping function is "
                "matching less than it did and the check above is running on air",
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pre_rule_corpus_is_excluded_and_would_have_failed(self) -> None:
        # Non-vacuity and the boundary gate in one measurement, taken from real artifacts:
        # this card adds no file under docs/impl-guides/ besides its own post-rule report,
        # so the pre-rule set is a stable control. Both measured reports fail every one of
        # their combined scopes, so gating on the boundary is load-bearing rather than
        # decorative — ungated, this sweep would redden two immutable reports with no
        # legal repair available.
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
    def test_the_pre_rule_instances_are_the_two_measured_reports(self) -> None:
        # Names the two reports this rule was written against, so a rename or a move that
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
    def test_the_scope_function_isolates_rows_and_paragraphs(self) -> None:
        table_text = (
            "| card A | implemented | unrelated evidence |\n"
            '| card B | implemented | measurement recorded, "a long enough quoted '
            'sentence right here" |\n'
            "| card C | implemented | measurement only — nothing else on this row |\n"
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
        self.assertEqual(len(prose_scopes), 1, prose_scopes)
        self.assertFalse(
            has_checkable_evidence(prose_scopes[0]),
            "an unrelated paragraph's quote leaked into this paragraph's scope",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_claim_word_inside_a_longer_token_is_not_a_claim(self) -> None:
        compliant = (
            "The stale cache was a non-measurement recorded under warnings, not a "
            "confirmation claim."
        )
        self.assertEqual(confirmation_claim_scopes(compliant), [])

        defective = "The card records measurement recorded with no evidence."
        scopes = confirmation_claim_scopes(defective)
        self.assertEqual(len(scopes), 1, scopes)
        self.assertFalse(has_checkable_evidence(scopes[0]))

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
            "| P1 | target.txt | `GUARD\\n` | `sh probe.sh` | refused | measurement "
            "only — nothing changed; measurement recorded |"
        )
        probe_section = f"## Probe results\n\n{row}\n\n## Handoff\n"
        self.assertEqual(confirmation_claim_scopes(probe_section), [])

        elsewhere = f"## Card results\n\n{row}\n\n## Handoff\n"
        other_scopes = confirmation_claim_scopes(elsewhere)
        self.assertEqual(len(other_scopes), 1, other_scopes)
        self.assertFalse(has_checkable_evidence(other_scopes[0]))


# --- absolute line ranges in `## Expected effects` readers ---------------------------
#
# IMPL-06 (`…-0932.md`): `EFF-02` in
# `outcome-review-latest-changes-review-20260816-2146-20260817-0122.md` found three
# `Read how` cells — `LCR-05`, `LCR-08`, `LCR-09` of
# `docs/audits/latest-changes-review-20260816-2146.md` — pinning an absolute line range
# into `references/scratch_workspace.py` (`sed -n 1100,1140p`, `sed -n 2865,2900p`, a
# literal `2890<=n<=2915` comparison). The same round's own edits moved every subject out
# of its window: one reader produced no output at all, and two returned values
# byte-identical to `Value at emission` while watching unrelated code — a false negative,
# the worse of the two shapes. Neither row can be repaired by re-running it; the report
# is committed and immutable. Mirrors `NamedModelInReportsTests` above on purpose — read
# that class first — with the same four-vector defense:
#
#   subject set  Every tracked `docs/` report carrying an `## Expected effects` table,
#                derived from `tracked_markdown_records()` and
#                `expected_effects_read_how_cells` (which locates the `Read how` column
#                by its own header rather than by a hardcoded index) — never a literal
#                list of report paths.
#   boundary     A report whose adding commit is `LINE_RANGE_RULE_COMMIT` — this round's
#                own base, the guide's own commit — or an ancestor is pre-rule and
#                excluded, the same convention `NamedModelInReportsTests` documents above
#                and for the same reason: those reports are immutable, and an ungated
#                sweep would deadlock against a corpus with no legal repair.
#   exception    Deliberately absent, not merely empty — the same stance
#                `ConfirmationEvidenceInReportsTests` records above. No post-rule report
#                currently violates the rule, so a waiver dict would have nothing real to
#                except; manufacturing one would be exactly the "fixture merely shaped
#                like the failure" CLAUDE.md already records as a defanging pattern. A
#                genuine future case is added with the exact non-blank, exactly-one-
#                match, self-invalidating shape `TIER_ROW_EXCEPTIONS` establishes above,
#                not a second design invented from scratch.
#   remedy       A new defective row is fixed before the report is committed; once
#                committed the report is immutable and only a finding, plus (if ever
#                needed) an exception entry, can carry it forward.
#
# What the rule catches, and what it deliberately lets through: `sed -n N,Mp <file>` and
# a literal `N<=var<=M` line-index comparison both pin two integer literals as an
# inclusive bound into a named file — the two shapes `EFF-02` measured. A symbol-anchored
# reader that locates its subject by name first (`LCR-07`/`LCR-10`'s `i=[n for n,l in
# enumerate(s) if l.startswith('def ...')][0]`, then a window relative to `i`) resolves
# no literal bound and stays admissible — it is what the corrected readings in this
# card's implementation report use. A bare single-line citation
# (`references/x.py:1312`) names a location, not a reading, and matches neither shape —
# the guide's own named edge case.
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
# Narrowed to a repository file, per the card's own wording ("into a repository file") —
# the top-level directories CLAUDE.md's own `## Structure` section names, plus a bare
# `docs/...` report path. Reduces false-positive risk on a comparison chain that happens
# to name no file at all, at essentially no cost against the measured corpus: every real
# hit already names one of these directories somewhere in the same cell.
REPOSITORY_PATH_TOKEN = re.compile(
    r"\b(?:references|tests|tools|design-prototype|docs|brain-memory)/[\w./-]*\w"
)

# Measured at `96e6ce5` (this round's own base) with the functions below: 77 tracked
# reports carry an `## Expected effects` table, and 8 of them would fail the rule above —
# entirely pre-existing `sed -n N,Mp` (and, once, the `N<=n<=M` comparison) readers this
# rule now forbids going forward. Floors, not equalities: the pre-rule set is frozen (a
# commit made today can never be an ancestor of `LINE_RANGE_RULE_COMMIT`), the same
# reasoning `PRE_RULE_REPORT_FLOOR` and `PRE_RULE_CONFIRMATION_FLOOR` record above.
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


# --- basic regular expressions with alternations in `## Expected effects` readers -----
#
# IMPL-47 (`…-1818.md`, from `outcome-review-…-20260826-2246.md#EFF-01`): `OP-05`'s rule
# landed, but the row that was supposed to prove it could not. Its `Read how` selected a
# basic regular expression — `grep -ci` — while its pattern relied on alternation, so the
# reader that renders the cell hands the shell one literal string and the command returns
# `0` on every possible tree. A non-measurement that reads to a third party as "the effect
# did not land". `references/finding_guard.py`'s `_parse_effects` checks a row's identity,
# arity and emptiness and nothing about whether its command can discriminate, so the class
# passes the guard and ships in an immutable report. Corrected, the same reading is
# `grep -cEi`, which returns `1` today and names `references/runtime-execution.md:264`.
#
# Mirrors `AbsoluteLineRangeInExpectedEffectsTests` directly above — read that class
# first — with the same four-vector defense:
#
#   subject set  Every tracked `docs/` report carrying an `## Expected effects` table,
#                read through `expected_effects_reader_rows` so the refusal can name the
#                row's own finding ref, never a literal list of report paths.
#   boundary     `BASIC_REGEX_RULE_COMMIT`, the commit that added the report `EFF-01`
#                measured. Every report already in that commit's tree is pre-rule and
#                excluded; the committed corpus carries 21 such readers, the immutability
#                guard forbids editing any of them, and an ungated sweep would redden the
#                published gate with no legal repair. Chosen in this round and measured:
#                it is the newest adding commit of any violating report, so the post-rule
#                set is 33 reports rather than the empty set a HEAD boundary would give.
#   exception    Deliberately absent, the same stance the class above records: no
#                post-rule report violates the rule, so a waiver dict would have nothing
#                real to except.
#   remedy       `-E` (or `-P`). A new defective row is fixed before its report is
#                committed; afterwards only a finding can carry it forward.
#
# What the rule reads is the *pattern operand*, not every pipe on the line. A shell
# pipeline (`grep -c 'x' f \| wc -l`) is not an alternation and is not refused; a cell
# carrying no `grep` at all is untouched; `egrep` already selects an extended regular
# expression and is admissible, while `fgrep` (fixed strings) can never honour an
# alternation and is refused with the rest. The pipe is read escaped or bare: inside a
# GFM table cell the stored bytes necessarily carry `\|`, and the defect is about what a
# rendering reader hands the shell, which is what the refusal message says.
# The commit that added the report `EFF-01` measured, which is also the newest adding
# commit of any violating report — so every violation is pre-rule, and 33 reports added
# after it are post-rule rather than the empty set a boundary at HEAD would give.
BASIC_REGEX_RULE_COMMIT = "75a6362"
BASIC_REGEX_MEASURED_REPORT = (
    "docs/audits/operator-findings-20260826-1305-admission-and-effort.md"
)
GREP_COMMANDS = frozenset({"grep", "egrep", "fgrep"})
# Long options that select a non-basic dialect, and the ones whose operand is consumed
# rather than being the pattern.
EXTENDED_LONG_OPTIONS = frozenset({"--extended-regexp", "--perl-regexp"})

# Measured at `deba107` over the live corpus with the functions below: 167 tracked
# `docs/` reports carry an `## Expected effects` table, 134 of them are pre-rule and 21
# of those carry at least one refused reader, while 33 are post-rule and none does.
# Floors, not equalities — the pre-rule set is frozen (a commit made today can never be
# an ancestor of `BASIC_REGEX_RULE_COMMIT`) and the post-rule set only grows.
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


# --- the chain-head cell in implementation reports ------------------------------------
#
# IMPL-08 (`…-1751.md#IV-01`): an implementation report's `Previous verification-chain
# head` is required by `start-impl/SKILL.md` and `impl-verify/SKILL.md` to read `none`
# on a first pass, or to name a previous committed verification report **of the same
# guide**. Measured now: of 62 tracked implementation reports, 26 carry the field and 5
# violate the rule — in four of the five the named report is the one whose `IV` produced
# the guide, so authors are recording cycle provenance in a cell the contract reserves
# for chain position. Nothing detected it: `finding_guard.py` does not read the cell, and
# the only tests that mention the field (`test_lightweight_contract.py`,
# `test_skill_behaviour.py`) assert `SKILL.md` template text, never report content.
# Mirrors `NamedModelInReportsTests` and `AbsoluteLineRangeInExpectedEffectsTests` above
# on purpose, with the same four-vector defense:
#
#   subject set  Derived from `tracked_markdown_records()`, narrowed by the
#                `-impl-report-\d{8}-\d{4}\.md$` role-name shape and the
#                `docs/impl-guides/` prefix — never a literal list of report paths. A
#                report carrying no chain-head bullet at all is skipped, not failed: its
#                absence is a different rule this card does not own.
#   boundary     `CHAIN_HEAD_RULE_COMMIT` is tighter than the two boundaries above it.
#                Verified directly (not merely asserted): it is an ancestor of HEAD and
#                leaves zero post-boundary tracked implementation reports today, while its
#                own parent commit already carries one of the five violators (the report
#                measured below), so one commit earlier would strand an immutable
#                violator post-boundary with no legal repair.
#   exception    Deliberately absent, not merely empty — the same stance recorded above
#                `LINE_RANGE_RULE_COMMIT`. The post-rule set is empty today, so a waiver
#                dict would have nothing real to except.
#   remedy       A new violation is fixed before the report is committed; once committed
#                the report is immutable and only a finding can carry it forward.
#
# The contract decision this card makes, stated in code rather than only in prose: the
# field means same-guide chain position **only**. Cycle provenance already has homes
# (`Source report`, the guide's own `Source:`); it does not belong in this cell.
#
# `chain_head_violates` reads the same-guide relation as a **filename-prefix proxy**,
# not the costlier alternative of opening the head-named verification report and reading
# its own `- **Impl guide:**` bullet. Every report in the corpus today has a guide whose
# own filename is a strict prefix of every report and verify-report minted from it, so
# the proxy agrees with that authoritative read everywhere it is checked — including the
# four-of-five parent-report shape, which fails here for the right reason: the parent
# verify report's name is a prefix of *this report's own guide*, not the other way
# round, so it never matches `{this guide's own stem}-verify-report-`. A chain re-rooted
# under a shortened name (CLAUDE.md's own component-length gotcha) would defeat this
# proxy silently; the escape route is a finding against the affected report, never an
# edit to a committed one.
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

# Measured at `0c9b2e4` with the functions below: 26 of the 62 tracked implementation
# reports carry the chain-head bullet — 17 read `none`, 9 name a path, and 5 of those 9
# violate the rule. Floor, not equality, for the reason `PRE_RULE_REPORT_FLOOR` and
# `PRE_RULE_LINE_RANGE_REPORT_FLOOR` record above: the pre-rule set is frozen (a commit
# made today can never be an ancestor of `CHAIN_HEAD_RULE_COMMIT`), so what a floor still
# catches is a parser that quietly stops matching.
PRE_RULE_CHAIN_HEAD_REPORT_FLOOR = 26
PRE_RULE_CHAIN_HEAD_VIOLATION_FLOOR = 5
CHAIN_HEAD_MEASURED_REPORT = (
    "docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-"
    "impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-"
    "impl-report-20260817-1627.md"
)

# --- discharging a committed, unrepairable post-rule violation ------------------------
#
# IMPL-01 (`…-2118.md#IMPL-01`, sources `…-2049.md#IV-01` and `…-2049.md#IV-02`): a
# committed lifecycle artifact is immutable, so a post-rule report that violates the
# rule above can never be brought into conformance, and its failure stands in the
# repository's first published gate for every future round.
# `references/committed-artifact-repair.md` step 1 routes exactly that shape to the
# reader — a gap a still-safe, more permissive grammar could legitimately learn is
# taught to the checker, never repaired in the artifact — and the checker this module
# already ships for it is a reviewed, self-invalidating exception map, never a widened
# predicate. `TIER_ROW_EXCEPTIONS`, `TIER_FIELD_EXCEPTIONS` and
# `COST_VECTOR_EXCEPTIONS` are the three that precede this one, and
# `DIRECT_ADMISSION_EXCEPTIONS` further down is its sibling for the same round's other
# unrepairable subject.
#
# Four properties keep this from becoming the "ignore anything old" the guide names as
# the failure mode to avoid:
#
#   enumerated  The key is one exact repository-relative report path. There is no
#               cutoff date, no age comparison and no path glob, so an artifact absent
#               from this map gets no exemption whatever its date —
#               `test_a_synthesised_post_rule_violator_is_still_caught` measures that
#               on a report dated 2099.
#   exact       `head` and `guide` are whole-field byte equalities against the values
#               the named report actually carries — the strongest of the shapes this
#               module uses, for the reason `COST_VECTOR_EXCEPTIONS` records: an entry
#               cannot silently widen to absorb a second defect, because any edit at
#               all breaks the equality and retires it.
#   bijective   `test_the_recorded_chain_head_exception_still_names_a_live_defect`
#               fails in both directions — an entry the corpus no longer justifies, and
#               a post-rule violator with no entry. Asserted as a bijection rather than
#               iterated, because a loop over an emptied constant runs zero times and
#               passes, which CLAUDE.md already records as a way to defang this shape.
#   pre-rule    Nothing here touches the pre-rule side. `PRE_RULE_CHAIN_HEAD_*` and the
#               `CHAIN_HEAD_MEASURED_REPORT` pin keep reading the raw predicate over the
#               frozen pre-rule corpus, which is what keeps
#               `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` load-
#               bearing rather than a split widened until it proves nothing.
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


# --- Git-residue counts in `Source-integrity evidence` cells --------------------------
#
# IMPL-01 (`…-0341.md#IV-01`): `start-impl/SKILL.md`'s implementation-report template
# mandates a `Source-integrity evidence` cell asking for "status, tracked/untracked
# bytes, index, local/shared Git config, refs, and Git administration before/after" —
# prose, not a reading, and an author who believes the cleanup happened writes that it
# happened. Measured at `0864f06`: one live worktree, one surviving `impl-save/*` tag,
# eight `worktree-wf_*` branches, against `…-impl-report-20260818-0249.md`'s own cell
# asserting none of the three. Nothing detected it: `finding_guard.py` does not read the
# cell, `scratch_workspace.py audit --assert-clean` is scoped to the managed probe root
# and is structurally blind to `.claude/worktrees/`, and no test opened an
# implementation report's integrity claim at all before this class. Mirrors
# `ChainHeadInImplementationReportsTests` above on purpose, with the same four-vector
# defense:
#
#   subject set  Derived from `tracked_markdown_records()`, narrowed by the same
#                `-impl-report-\d{8}-\d{4}\.md$` role-name shape and the
#                `docs/impl-guides/` prefix — never a literal list of report paths. A
#                report carrying no `Source-integrity evidence` bullet at all is
#                skipped, not failed: its absence is a different rule this card does
#                not own.
#   boundary     `SOURCE_INTEGRITY_RULE_COMMIT` is `0864f06`, the commit that added the
#                one report this round measured as violating — not this round's own
#                base. Verified directly (not merely asserted): it is an ancestor of
#                HEAD and leaves zero post-boundary tracked implementation reports
#                today (`git rev-list 0864f06` names `0864f06` itself, so the violator
#                lands pre-rule), while its own parent, `3060a44`, does not carry that
#                report at all (`git ls-tree -r 3060a44 -- docs/impl-guides` has no
#                `impl-report-20260818-0249` entry) — so one commit earlier would
#                strand that same immutable violator post-boundary with no legal
#                repair.
#   exception    Deliberately absent, not merely empty — the same stance
#                `LINE_RANGE_RULE_COMMIT` and `CHAIN_HEAD_RULE_COMMIT` both record
#                above. The post-rule set is empty today, so a waiver dict would have
#                nothing real to except.
#   remedy       A new narrated cell is fixed before the report is committed; once
#                committed the report is immutable and only a finding can carry it
#                forward.
#
# What the predicate catches, and what it deliberately does not: three residue
# categories — worktree, `impl-save/*` tag, `worktree-wf_*` branch — each needs a digit
# paired with a genuine command span (a backtick-quoted span opening with `git`, `npm`,
# `python3`, or `node` — `_RESIDUE_COMMAND_SPAN`'s own shape, `COMMAND_RESULT`'s above)
# within reach of its own keyword. A cell can name a category and even a plausible
# cleanup action ("all eight agent worktrees were removed") and still fail, because
# "eight" removed is not "0 remaining" and no digit sits near the keyword at all in that
# shape. A bare digit next to a backtick span that only quotes the template's own field
# name — `` `impl-save/*` ``, `` `worktree-wf_*` `` — with no command verb inside it is
# *also* still a failure: an earlier, looser `_RESIDUE_COMMAND_SPAN` accepted any
# backtick span as "a command", so a cell reading the template's three field names next
# to three zeroes with no command anywhere in it passed as measured — defeated by the
# guide's own template (IMPL-06). `_measures_category` below requires both a digit and
# that narrower command span, never either alone.
SOURCE_INTEGRITY_RULE_COMMIT = "0864f06"
SOURCE_INTEGRITY_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")
SOURCE_INTEGRITY_FIELD = re.compile(
    r"^(\s*)-\s+\*\*Source-integrity evidence:?\*\*\s*(.*)$", re.IGNORECASE
)

# Measured at `0864f06` with the functions below: 11 tracked implementation reports
# carry a `Source-integrity evidence` bullet, and all 11 would fail the rule above — the
# pre-rule corpus never wrote a paired digit+command for any of the three categories,
# `…-impl-report-20260818-0249.md` included. Floor, not equality, for the reason
# `PRE_RULE_CHAIN_HEAD_REPORT_FLOOR` records above: the pre-rule set is frozen (a commit
# made today can never be an ancestor of `SOURCE_INTEGRITY_RULE_COMMIT`), so what a floor
# still catches is a parser that quietly stops matching.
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
# Requires a command verb inside the backtick span — the module's own `COMMAND_RESULT`
# shape above — not just any backtick-quoted text. A looser `` `[^`]*` `` accepted the
# template's own field-name spans (`` `impl-save/*` ``, `` `worktree-wf_*` ``) as "a
# command", so a cell reading those field names next to three zeroes and no command
# passed as measured (IMPL-06, `…-0341.md#IV-01`'s own repair).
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


# --- IMPL-05: the report's measurable cells as a class, not one at a time -------------
#
# OP-01 (`docs/audits/operator-findings-20260818-1310-report-cell-class.md`):
# `start-impl/SKILL.md`'s implementation-report template mandates 27 `## Summary` cells.
# Five cycles built a guard for one cell each time a fresh verifier found a different
# mandated cell untrue, and nothing ever derived the *set* — so a 28th cell arrives
# unclassified and green by construction. This section is the class guard: every cell
# the live template mandates must carry an explicit `measurable`/`narrative`
# classification, and a cell the classification does not cover is a **named** test
# failure, not a silent pass.
#
# The load-bearing requirement, and the one an earlier design failed: the classification
# must not merely sit *next to* the guard — it must be wired to the *derived* set, so a
# template edit that adds a bullet cannot leave it unclassified and green.
# `test_a_template_edit_adding_an_unclassified_cell_fails_named_and_not_by_sitting_beside`
# below proves this by construction: it mutates an in-memory **copy** of the template
# text (never the file on disk — a sibling card owns `start-impl/SKILL.md` this round),
# reruns the coverage test against that mutated text, and asserts the failure names the
# injected cell.
#
# `mandated_summary_cell_names` is line-anchored the same way
# `awk '/^## Summary$/{f=1;next} /^## /{f=0} f'` is, via `section_body`'s `lines.index`
# boundary — never a `str.index` substring search. Measured while writing both the
# source report and this guide: this exact file's own line 19 mentions
# `` `## Card results` `` inside a sentence ("Record every attempted card in `` `## Card
# results` ``, use exact ..."), well before the real `## Card results` heading at line
# 414, and a substring reader over the raw text returns an empty span there — 0 mandated
# cells from a template that mandates 27.
#
# `CELL_CLASSIFICATION` draws the `measurable`/`narrative` line on one criterion: a
# `measurable` cell's claim can be checked later, at any time, against a **permanent**
# fact — a committed file's existence, a Git object that resolves forever, or the same
# report's own internal self-consistency. A `narrative` cell describes an
# **execution-time** event (a test count, a coverage percentage, a probe's observed
# capacity) that cannot be independently re-derived after the fact without re-running
# history, and re-running today would not reproduce the historical value regardless,
# since the tree has moved on. `Total cards` is exactly the finding's own worked example
# ("`Total cards` must agree with `## Card results`") and is this card's required "at
# least one new cell's checker": `TotalCardsAgreesWithCardResultsInImplementationReportsTests`
# below subsumes it under `measurable` with the same four-vector defense
# `ChainHeadInImplementationReportsTests` and
# `SourceIntegrityGitResidueInImplementationReportsTests` above use, including a real
# (not constructed) pre-rule violator this sweep measured:
# `…-1517-impl-report-20260806-2110.md` writes `Total cards: 1` against 4 `## Card
# results` rows, because that report's one card (`IMPL-1` of its own guide) itself
# re-records four cards of an earlier guide — a real historical mismatch, frozen
# pre-rule, never edited.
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

# Measured at this card's own commit with `awk '/^## Summary$/{f=1;next} /^## /{f=0} f'
# start-impl/SKILL.md | grep -cE '^- [*][*][^:*]+:[*][*]'`: 27. Floor, not equality — the
# template mandating a 28th cell is exactly the event this guard exists to catch, and an
# equality would turn that legitimate growth into a forced failure here instead of the
# real signal, an unclassified name in `unclassified_mandated_cells`.
MANDATED_SUMMARY_CELL_FLOOR = 27

# One entry per cell `mandated_summary_cell_names` derives from the live template today.
# `Previous verification-chain head` and `Source-integrity evidence` are the two cells
# already guarded above; `Total cards` is the new one this card checks. The rest of the
# `measurable` cells are classified, not yet individually checked — CLAUDE.md's own
# review-cycle DoD for this card allows that: "the rest of the measurable cells may
# follow in later work."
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


# --- `Total cards` vs `## Card results`: IMPL-05's required new checked cell ----------
#
# The finding's own worked example of a measurable cell this class guard covers but a
# per-cell guard had not yet checked. Same four-vector defense as
# `ChainHeadInImplementationReportsTests` and
# `SourceIntegrityGitResidueInImplementationReportsTests` above:
#
#   subject set  Derived from `tracked_markdown_records()`, narrowed by the same
#                `-impl-report-\d{8}-\d{4}\.md$` role-name shape. A report carrying no
#                `Total cards` bullet, or one whose value does not open with a number,
#                is skipped — a different rule's subject.
#   boundary     `TOTAL_CARDS_RULE_COMMIT` (`0308401`) is the commit that added the one
#                report this sweep measured as violating
#                (`…-1517-impl-report-20260806-2110.md`), not this round's own base. It
#                is an ancestor of HEAD; moving the boundary one commit earlier would
#                strand that same immutable violator post-boundary with no legal repair.
#   exception    Deliberately absent — the post-rule set is empty today, the same stance
#                the two sibling guards above record.
#   remedy       A new disagreeing cell is fixed before the report is committed; once
#                committed the report is immutable and only a finding can carry it
#                forward.
TOTAL_CARDS_RULE_COMMIT = "0308401"
TOTAL_CARDS_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")
TOTAL_CARDS_FIELD = re.compile(
    r"^(\s*)-\s+\*\*Total cards:?\*\*\s*(.*)$", re.IGNORECASE
)
TOTAL_CARDS_LEADING_NUMBER = re.compile(r"^`?(\d+)`?")
# Anchored on the first table column so a `## Probe results` row is never counted: that
# table's first column is a backtick-quoted `PROBE-nn` id, and the guide-path#IMPL-ref
# sits in its *second* column instead.
CARD_RESULTS_ROW = re.compile(r"^\|\s*`[^`]*#IMPL-[0-9A-Za-z]+`\s*\|")

# Measured with `paths_added_before("0308401")` at this card's own commit: 27 tracked
# implementation reports carry a `Total cards` bullet with a leading number and predate
# the boundary, and exactly 1 of those disagrees with its own `## Card results` row
# count. Floors, not equalities, for the reason `PRE_RULE_CHAIN_HEAD_REPORT_FLOOR`
# records above: the pre-rule set is frozen (a commit made today can never be an
# ancestor of `TOTAL_CARDS_RULE_COMMIT`), so what a floor still catches is a parser that
# quietly stops matching.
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


# --- IMPL-02: the `## Probe results` table a report claiming probes must carry --------
#
# `…-0202.md#IV-02`: the 2235 round's implementation report asserts in prose "43 probes,
# 43 restores verified byte-identical, no `refused`" and carries no `## Probe results`
# table at all. Six cards of that guide required a revert probe in their own Definition
# of done and two required the reddened set to be *recorded*; the evidence was pointed at
# "each workstream's own section of the wave transcript", which is not a committed
# artifact. No third party can re-run, audit or contradict any of the 43, and the
# verification built six probes of its own instead. Nothing detected it: `finding_guard.py`
# does not read the section, and the only tests that mention it
# (`test_lightweight_contract.py`, `test_skill_behaviour.py`) assert the *template* text in
# `start-impl/SKILL.md` — no assertion anywhere opened a report to see whether the table
# that template mandates ever arrived.
#
# Same four-vector defense as `ChainHeadInImplementationReportsTests`,
# `SourceIntegrityGitResidueInImplementationReportsTests` and
# `TotalCardsAgreesWithCardResultsInImplementationReportsTests` above:
#
#   subject set  Derived from `tracked_markdown_records()`, narrowed by the same
#                `-impl-report-\d{8}-\d{4}\.md$` role shape and `docs/impl-guides/`
#                prefix, then narrowed again to the reports that **claim** probe
#                evidence. This historical boundary stays claim-triggered because its
#                immutable predecessors followed the old conditional-table protocol.
#                The later canonical guard enforces today's always-present empty table.
#                Never a literal list of report paths.
#   boundary     `PROBE_TABLE_RULE_COMMIT` is `25eeead`, the commit that added the one
#                report `IV-02` measured, not this round's own base. It is an ancestor of
#                HEAD, and `test_the_boundary_commit_is_minimal_and_cannot_drift_forward`
#                derives — rather than asserts in prose — that its own parent would strand
#                that immutable violator post-boundary with no legal repair. That test is
#                the lock on both directions: moved earlier, the main sweep reddens on an
#                unrepairable report; moved later, no violator is stranded at the parent
#                and the minimality assertion reddens.
#   exception    A real, empty-today waiver map with a **bijection** against the live
#                post-rule violator set, not the "deliberately absent" stance the three
#                siblings take. Emptying it once an entry exists fails, and an entry the
#                corpus no longer justifies fails too; each entry identifies the defect
#                exactly by the header it measured, so a waiver cannot widen to absorb a
#                second defect in the same file.
#   remedy       A new defect is fixed in the report before it is committed — the report
#                is staged, so `tracked_markdown_records()` already sees it while
#                `paths_added_before` does not. Once committed the report is immutable and
#                only a finding plus a waiver entry are legal.
#
# What "claims probe evidence" means, and why every leg is derived rather than typed
# here. Any Probe-table data row is a claim, including a malformed row. Outside that
# table, a claim has three admitted vocabulary shapes:
#
#   1. an **identity** — a `PROBE-<id>` token, whose prefix is read out of the first cell
#      of the template's own example row. A probe identifier exists only because probe
#      rows exist; nothing else in an implementation report is keyed that way.
#   2. the **term the lifecycle contract defines for the artifact**, read out of the
#      `references/review-lifecycle.md` bullet that defines it ("the admissible form is
#      the revert probe:").
#   3. the **outcome word that same contract uses for what a probe produces**, read out of
#      its "the predicted reddened test set" clause.
#
# Neither 2 nor 3 is a phrase this file chose. Both are extracted at read time from the
# contract that owns the vocabulary, so a rename there moves this guard with it and a
# deletion there fails it loudly instead of silently emptying the subject set. Three
# candidate legs were measured against the 71 tracked implementation reports and
# rejected: the bare word "probe", which the report template also spends on
# `Managed-probe capacity evidence` and which therefore appears in every report; the
# mandated column heads `Target` and `Payload`, ordinary enough that 24 and 17 of the 39
# tableless reports use them for something else; and a backticked verdict from the
# template's own `Verdicts:` line, because a report recording that a managed-worktree
# allocation was `refused` claims no probe.
#
# The table is read by its **columns**, never by its heading alone: `IV-02`'s complaint is
# that target, byte-exact payload, command, verdict and reddened set were unavailable to a
# third party, and a heading over a two-column table supplies none of them. Containment
# rather than equality — every mandated label must be present, and a report adding a
# column of its own is not the defect `IV-02` named. Measured pre-rule: 7 committed
# reports carry a four-column `Probe | Card | Verdict | Reddened (set difference)` table,
# which is exactly the shape that drops the payload and the command.
PROBE_TABLE_RULE_COMMIT = "25eeead"
PROBE_TABLE_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")
PROBE_RESULTS_HEADING = "## Probe results"
IMPL_VERIFY_SKILL = ROOT / "impl-verify" / "SKILL.md"
IMPL_GUIDE_SKILL = ROOT / "impl-guide" / "SKILL.md"
LIFECYCLE_CONTRACT = ROOT / "references" / "review-lifecycle.md"
GOAL_LOOP_CONTRACT = ROOT / "references" / "goal-loop.md"
# The fenced implementation-report template, located by its own first line. Anchoring
# there rather than on the first `## Probe results` in the file is load-bearing: the
# skill's Step 4 prose names the same heading while describing managed-probe owners, and
# reading that occurrence would derive the mandated columns from prose that has none.
REPORT_TEMPLATE_ANCHOR = "# Implementation Report — {guide name}"
PROBE_TEMPLATE_ROW = re.compile(r"^\|\s*`([A-Za-z][A-Za-z0-9]*)-[0-9A-Za-z]+`\s*\|")
# The two clauses of `references/review-lifecycle.md` that name the vocabulary. Each is a
# search, never a constant: no match means the contract has moved and the derivation
# refuses instead of returning an empty subject set.
LIFECYCLE_PROBE_TERM = re.compile(r"the admissible form is the ([a-z]+ probe):")
LIFECYCLE_REDDENED_TERM = re.compile(r"the predicted ([a-z]+) test set")
# The `landed` contract is in the second `## Finding decisions` heading: the first
# heading introduces the decision vocabulary and the second is the fenced decision-row
# template whose following bullets carry the structural rules. Search the owning
# artifact rather than typing a copy of that rule here; a moved/deleted heading or bullet
# must fail closed instead of silently selecting an empty subject.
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


# Reader-visible remeasure at the delivery base: 46 pre-rule implementation reports
# claim probe evidence and 25 do not carry every mandated column — 15 with no
# `## Probe results` section, 10 with a narrower table. The former 26th violation claimed
# only through code-literal PROBE IDs. All 25 predate `PROBE_TABLE_RULE_COMMIT`; exact
# Probe/Falsifiability/Card-walk protocol tables carry no prose claim. Floors, not
# equalities, for the reason
# `PRE_RULE_TOTAL_CARDS_REPORT_FLOOR` records above: the pre-rule set is frozen (a commit
# made today can never be an ancestor of `25eeead`), so what a floor still catches is a
# parser — here, a *derivation* — that quietly stops matching.
PRE_RULE_PROBE_CLAIM_REPORT_FLOOR = 46
PRE_RULE_PROBE_TABLE_VIOLATION_FLOOR = 25
PROBE_TABLE_MEASURED_REPORT = (
    "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-"
    "impl-report-20260819-0109.md"
)

# Empty today because the post-rule subject set is empty today, and live the moment it is
# not: `test_every_recorded_probe_waiver_still_names_a_live_defect` asserts the bijection
# in both directions, so emptying this map with a real violator present fails, and an
# entry whose report has become compliant, been renamed, or fallen pre-rule fails too.
# `columns` is the exact header the waived report carries — `none` when it carries no
# `## Probe results` table — so an entry identifies one measured defect rather than
# excusing a file.
PROBE_TABLE_EXCEPTIONS: dict[str, dict[str, str]] = {}

# OP-01 (`docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md`).
# One immutable report claims probe evidence in prose while its `## Probe results` section
# carries no table at all.  It was written before this predicate could see it: the corpus
# sweep narrows to reports added after the rule module last changed, so the defect stayed
# latent until a round changed that module — which is exactly what makes it block *every*
# future rule-module change rather than only the round that found it.  A committed report
# is never edited, so the escape route the module comments name is a finding plus a named
# discharge, not a rewrite.  Both recorded halves must equal the report's current values
# byte-for-byte, so this entry can never widen to whatever that report says next, and the
# bijection test below refuses it the moment the defect stops being live.
EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS: dict[str, dict[str, str]] = {
    (
        "docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-"
        "20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-"
        "20260831-1016.md"
    ): {
        "claims": "reddened",
        "adding_commit": "a9527a2be51e0c517a60711323003c3198f4e0d6",
    },
}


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


@functools.cache
def probe_results_template_section() -> str:
    """The `## Probe results` block of `start-impl/SKILL.md`'s report template."""
    return report_template_section(
        START_IMPL_SKILL, REPORT_TEMPLATE_ANCHOR, PROBE_RESULTS_HEADING
    )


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
    """Visible prose parsed once per original inline block, never re-blocked."""
    document = reader_visible_markdown(text)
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
        if token.map is not None:
            start, end = token.map
            indexes = tuple(range(start, end))
            if any(index in document.quoted for index in indexes):
                continue
            content_lines = content.split("\n")
            if indexes and all(index in hidden_table_lines for index in indexes):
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
        # The report `IV-02` names directly, pinned exactly so a rename or a move that
        # coincidentally left the counts unchanged still reddens here.
        self.assertIn(PROBE_TABLE_MEASURED_REPORT, violating)
        self.assertEqual(
            rendered_probe_columns(dict(pre)[PROBE_TABLE_MEASURED_REPORT]),
            "none",
            "the report IV-02 measured now carries a probe table; it is committed and "
            "immutable, so this can only mean the reader has moved",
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
        # The boundary's own lock, derived rather than argued in a comment. It must be
        # exactly the commit that added the newest violator: one commit earlier strands
        # that immutable report post-boundary with no legal repair (which the main sweep
        # would then redden on), and any later commit strands nothing at its parent and
        # reddens here. Both directions of "move the boundary commit" — one of the four
        # recorded ways this class of guard has been defanged — are closed by the pair.
        self.assertIsNotNone(
            git_output("merge-base", "--is-ancestor", PROBE_TABLE_RULE_COMMIT, "HEAD"),
            f"{PROBE_TABLE_RULE_COMMIT} is not an ancestor of HEAD",
        )
        post, pre = self.reports()
        earlier = paths_added_before(f"{PROBE_TABLE_RULE_COMMIT}^")
        if earlier is None:
            self.skipTest(
                f"{PROBE_TABLE_RULE_COMMIT}^ does not resolve here; the boundary's "
                "minimality cannot be derived"
            )
        stranded = sorted(
            record
            for record, text in pre + post
            if record not in earlier and probe_table_violates(text)
        )
        self.assertNotEqual(
            stranded,
            [],
            f"moving the boundary to {PROBE_TABLE_RULE_COMMIT}^ would strand no "
            "immutable violator, so this boundary is later than the newest defect it "
            "excuses — it must be exactly the commit that added that report",
        )
        self.assertIn(PROBE_TABLE_MEASURED_REPORT, stranded)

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
            f"Every card carries one {noun}.\n\n"
            f"{PROBE_RESULTS_HEADING}\n\n"
            f"| {' | '.join(columns)} |\n"
            f"|{'---|' * len(columns)}\n"
            "| `PROBE-01` | `g.md#IMPL-01` | `x.py` | `a` → `b` | `cmd` | match | "
            "`test_x` |\n"
        )
        narrowed = (
            f"Every card carries one {noun}.\n\n"
            f"{PROBE_RESULTS_HEADING}\n\n"
            f"| {columns[0]} | {columns[-1]} |\n"
            "|---|---|\n"
            "| `PROBE-01` | `test_x` |\n"
        )
        prose_claim = (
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
        self.assertTrue(
            probe_table_violates(later_table),
            "a table under a later heading stood in for the section the report never "
            "wrote",
        )
        self.assertEqual(claims_probe_evidence(no_claim), False)
        self.assertEqual(rendered_probe_columns(prose_claim), "none")
        self.assertEqual(rendered_probe_columns(full), " | ".join(columns))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_weakening_the_claim_derivation_is_visible_on_the_regression_proof(
        self,
    ) -> None:
        # The card's own revert probe, in permanent form: drop the two contract-derived
        # legs so only the `PROBE-<id>` identity survives, and the report `IV-02`
        # measured — which names no probe id — leaves the subject set entirely. Both
        # floors and the pinned report must redden; a guard whose subject set can be
        # narrowed silently is the failure this whole section exists to prevent.
        original = probe_claim_patterns
        globals()["probe_claim_patterns"] = lambda: (probe_identifier_pattern(),)
        try:
            post, pre = ProbeResultsTableInImplementationReportsTests(
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing"
            ).reports()
            self.assertNotIn(PROBE_TABLE_MEASURED_REPORT, dict(pre))
            result = unittest.TestResult()
            ProbeResultsTableInImplementationReportsTests(
                "test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "narrowing the claim derivation to the identity leg left the pre-rule "
                "regression proof green",
            )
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


# --- IMPL-03: the five Goal-tuple labels an implementation report must carry ----------
#
# `…-0202.md#IV-03`: `impl-verify`'s invocation contract requires the guide, the Goal doc
# and the implementation report to agree byte-for-byte on a five-value tuple and to fail
# closed on missing evidence. The 2235 round's report omitted three of the five and
# carried `Runtime profile: default` in place of the last, so only two of five could be
# compared. Nothing present contradicted the package, which is the only reason the
# verification was not blocked — a fail-closed contract that happens not to bite is still
# a contract nobody enforced.
#
# This guard checks the **labels**, never their values. Value agreement is `impl-verify`'s
# own job, and duplicating it here would put two authorities on one rule — the second of
# which would be a test file, silently overriding a skill that can see the Goal package
# and the guide while this file can see neither.
#
# Same four vectors, and it reuses `IMPL-02`'s machinery above rather than re-deriving it:
# `paths_added_before` for the boundary, the same role-name shape for the class, the same
# waiver bijection, and the same boundary-minimality lock.
#
#   subject set  Every tracked `-impl-report-YYYYMMDD-HHMM.md` under `docs/impl-guides/`.
#                Unlike `IMPL-02` there is no second narrowing: the tuple is mandatory for
#                every implementation report the loop produces, so a report carrying none
#                of it is the defect rather than a different rule's subject.
#   boundary     `GOAL_TUPLE_RULE_COMMIT` is `25eeead` — the same commit, because the same
#                report is the newest violator of both rules. Its minimality is derived,
#                not asserted in prose.
#   exception    An empty-today waiver map under the same bijection, each entry naming the
#                exact labels its report is missing.
#   remedy       Fixed in the report before it is committed; afterwards, a finding plus a
#                waiver entry.
#
# The tuple's membership is derived, not typed: `references/goal-loop.md` owns the
# contract and states it in one sentence — "treat … as one five-value tuple" — which is
# parsed for the labels and then cross-checked against that same file's Goal-doc template,
# where each label appears as its own bold field. Two independent readings of one contract
# have to agree before this guard admits a label, so a split that silently produced four
# labels, or six, fails instead of narrowing the rule.
GOAL_TUPLE_RULE_COMMIT = "25eeead"
GOAL_TUPLE_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")
GOAL_TUPLE_DECLARATION = re.compile(r"treat (.+?) as one five-value tuple")
GOAL_TUPLE_SEPARATOR = re.compile(r",\s*(?:and\s+)?")

# Measured at `ea3989d`: 71 tracked implementation reports, 54 of them missing at least
# one Goal-tuple field, all 54 pre-rule. Floors for the reason recorded above; the
# violation floor is what catches a field reader that stops matching a form the corpus
# really uses — the measured report writes its fields as top-level `**Label:**` lines
# rather than as list bullets, and a bullet-only reader scores it 0 of 5 instead of the
# 2 of 5 `IV-03` measured.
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
            "docs/impl-guides/{this plan's own filename stem}-ledger-YYYYMMDD-HHMM.md",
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


# --- IMPL-16/17: the landed decision producer and SHA-resolution contract ------------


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


# --- IMPL-01/02: replayable probe rows and required produced-report sections ---------
#
# `…-verify-report-20260819-2230.md#IV-01/#IV-02`: the report templates taught a human
# `old -> new` summary but published neither byte-reversible payloads nor a guard over
# produced Card-walk/Falsifiability tables.  `tracked_report_corpus` above is the one
# index/Git reader for both repairs.  Immutable predecessors remain measured baseline;
# an index-visible new report is post-rule before its adding commit exists.
PAYLOAD_EVIDENCE_PREFIX = "probe-payload:v1:"
PAYLOAD_EVIDENCE_KEYS = ("after", "before", "new", "old", "target")
PAYLOAD_EVIDENCE_RULE_COMMIT = "0345360d3c87241aa40aea5886496da4530468e3"
# Code lands before its first report can exist. Exactly this clean implementation base
# may therefore have zero post-rule report subjects; after HEAD moves, the stage must
# supply the first. This floor says nothing about payload rows: an empty Probe table is
# a valid subject carrying no probe claim and no replay evidence.
PROBE_CONTRACT_BOOTSTRAP_HEAD = "85b7ff6cc84280f9092f29ecc6ddc139a59c4e8f"
POST_RULE_PROBE_CONTRACT_REPORT_FLOOR = 1
PAYLOAD_BOUNDARY_WITNESS = (
    "docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-"
    "20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954-"
    "verify-report-20260820-1632.md"
)
PRE_RULE_PROBE_CONTRACT_REPORT_FLOOR = 169
# Measured at the delivery base: 56 predecessor reports carry 363 old-form probe rows.
# Floors make both the immutable subject set and the decoder's rejection set load-bearing.
PRE_RULE_NONCANONICAL_PAYLOAD_REPORT_FLOOR = 56
PRE_RULE_NONCANONICAL_PAYLOAD_ROW_FLOOR = 363
IMPLEMENTATION_REPORT_ROLE = re.compile(r"-impl-report-\d{8}-\d{4}\.md$")
VERIFICATION_REPORT_ROLE = re.compile(r"-verify-report-\d{8}-\d{4}\.md$")
VERIFICATION_TEMPLATE_ANCHOR = "# Implementation Verification Report"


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


# --- direct protected admission in produced verification reports --------------------
#
# `04fe5e83…` was the producer-side cutover; `92ec746…` is where the boundary now sits.
# OP-03 (`…-1336-round-10-boundary-package.md`): the staged-role gate's own corpus-sweep
# migration (`4796eeb`) wired this reader into `CORPUS_SWEEP_SCOPE`, but the v6
# verification report it left red (`…-2234-verify-report-20260904-0305.md`) was already
# committed hours earlier that same night. The end of that night (`92ec746`) is the
# first commit after which the staged gate's own narrowing runs over every new
# verification report; every report at or before it is pre-rule baseline. The runtime
# reference owns the live protected-admission procedure. This parser owns only the
# emitted, canonical record that lets a later reader check that procedure's direct
# launch receipt without inventing another state store or full-envelope serialization.
DIRECT_PROTECTED_ADMISSION_REPORT_RULE_COMMIT = (
    "92ec746abbd7912ca9aa45e6875e98bf53686d78"
)
DIRECT_PROTECTED_ADMISSION_REPORT_HEADING = "## Protected independent admission"
DIRECT_PROTECTED_ADMISSION_REPORT_SCHEMA = "direct-protected-admission-v1"
# These three sets have exactly one spelling — the producer's. Re-declaring the members here
# would let a producer-side rename pass this consumer unchanged.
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
PRE_ADMISSION_BLOCKED_MARKER_LABEL = re.compile(
    r"^\s*-\s+\*\*Protected admission", re.IGNORECASE
)
PRE_ADMISSION_COORDINATE_RULE_COMMIT = "1019ec8501ab9a52b78ca3032344688532352cbc"
PRE_ADMISSION_BLOCKED_MISSING_COORDINATE_FIELD = re.compile(
    r"^\s*-\s+\*\*Missing admission coordinate:?\*\*\s*`(?P<key>[^`]+)`\s*$",
    re.IGNORECASE,
)
PRE_ADMISSION_BLOCKED_LAUNCH_CALL_FIELD = re.compile(
    r"^\s*-\s+\*\*Receipt-producing launch call:?\*\*\s*`(?P<call>[^`]+)`\s*$",
    re.IGNORECASE,
)
PRE_ADMISSION_BLOCKED_CARD_EVIDENCE = "Admission facts unavailable."
PRE_ADMISSION_BLOCKED_SAMPLE_CELLS = (
    "not measured — pre-admission blocked",
    "0 — card walk forbidden before semantic verification",
    "—",
    "—",
    "—",
)
PRE_ADMISSION_BLOCKED_HANDOFF_STATE_FIELD = re.compile(
    r"^\s*-\s+State:\s*(?P<value>.*)$", re.IGNORECASE
)
PRE_ADMISSION_BLOCKED_HANDOFF_FIELD = re.compile(
    r"^\s*-\s+(?P<field>Source|Scope|State|Evidence|Next):\s*(?P<value>.+?)\s*$"
)
PRE_ADMISSION_BLOCKED_HANDOFF_FIELDS = (
    "Source",
    "Scope",
    "State",
    "Evidence",
    "Next",
)
PRE_ADMISSION_BLOCKED_HANDOFF_NEXT = "direct protected admission required"
PRE_ADMISSION_BLOCKED_HANDOFF_SOURCE = re.compile(
    r"^`(?:docs/(?:audits|impl-guides)/[^`]+\.md|none)`"
    r"(?:, `(?:docs/(?:audits|impl-guides)/[^`]+\.md|none)`){2}$"
)
PRE_ADMISSION_BLOCKED_IV = re.compile(r"\bIV-[0-9A-Za-z][0-9A-Za-z._-]*\b")
PRE_ADMISSION_BLOCKED_ALLOWED_H2 = frozenset(
    {
        "## Verification moment",
        "## Card verification",
        "## Probe results",
        "## Falsifiability samples",
        "## Handoff",
    }
)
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
    """The one real lower-case JSON fence in the exact direct-admission section.

    `reader_visible_markdown()` deliberately blanks fences, which is right for report
    identity but cannot inspect this payload. The common Markdown parser therefore owns
    the heading and fence maps here; raw source lines are used only to reject prose
    outside parser-recognized fences, never as a second fence grammar.
    """
    source, _visible, _quoted = GUARD._reader_visible(text)
    tokens = TABLE_MARKDOWN.parse(text)
    headings = [
        (index, token)
        for index, token in enumerate(tokens)
        if token.type == "heading_open"
        and token.tag == "h2"
        and token.level == 0
        and token.map is not None
        and token.map[0] < len(source)
        and source[token.map[0]] == DIRECT_PROTECTED_ADMISSION_REPORT_HEADING
        and index + 1 < len(tokens)
        and tokens[index + 1].type == "inline"
        and tokens[index + 1].content == DIRECT_PROTECTED_ADMISSION_REPORT_HEADING[3:]
    ]
    if len(headings) != 1:
        return (
            None,
            [
                "expected exactly one reader-visible "
                f"{DIRECT_PROTECTED_ADMISSION_REPORT_HEADING!r} section, "
                f"found {len(headings)}"
            ],
        )

    heading_index, heading = headings[0]
    assert heading.map is not None
    _heading_start, heading_end = heading.map
    section_end = len(source)
    for token in tokens[heading_index + 1 :]:
        if (
            token.type == "heading_open"
            and token.tag == "h2"
            and token.level == 0
            and token.map is not None
            and token.map[0] >= heading_end
        ):
            section_end = token.map[0]
            break

    fences = [
        token
        for token in tokens
        if token.type == "fence"
        and token.level == 0
        and token.map is not None
        and heading_end <= token.map[0]
        and token.map[1] <= section_end
    ]
    errors: list[str] = []
    if len(fences) != 1:
        errors.append(
            "expected exactly one JSON fence in "
            f"{DIRECT_PROTECTED_ADMISSION_REPORT_HEADING!r}, found {len(fences)}"
        )

    fenced_lines: set[int] = set()
    for fence in fences:
        assert fence.map is not None
        fenced_lines.update(range(fence.map[0], fence.map[1]))
    if any(
        source[index].strip()
        for index in range(heading_end, section_end)
        if index not in fenced_lines
    ):
        errors.append(
            "direct protected-admission section contains prose or content outside "
            "its JSON fence"
        )
    if len(fences) != 1:
        return None, errors

    fence = fences[0]
    if fence.info != "json":
        errors.append("direct protected-admission fence must be lower-case `json`")
    return fence.content, errors


def _parse_current_protected_envelope(text: str) -> Mapping[str, str] | None:
    """Read only already-structured fields from the existing full envelope.

    The full envelope remains runtime-owned prose today. If its one report field is a
    complete JSON object, or if it unambiguously carries all six backticked
    `key=value` clauses, bind the receipt to those facts. Any other representation is
    deliberately unparseable here rather than a new serialization contract.
    """
    values = _section_field_values(
        text, "## Verification moment", PROTECTED_ADMISSION_ENVELOPE_FIELD
    )
    if len(values) != 1:
        return None
    value = values[0].strip()
    candidate = value
    if candidate.startswith("`") and candidate.endswith("`"):
        candidate = candidate[1:-1]
    try:
        decoded = json.loads(
            candidate,
            object_pairs_hook=_duplicate_free_admission_object,
            parse_constant=_reject_admission_json_constant,
        )
    except (json.JSONDecodeError, ValueError):
        decoded = None
    if isinstance(decoded, Mapping):
        bindings = {
            field: decoded.get(field)
            for field in DIRECT_PROTECTED_ADMISSION_ENVELOPE_FIELDS
        }
        if all(_admission_nonempty_text(value) for value in bindings.values()):
            return {field: str(value) for field, value in bindings.items()}

    clauses: dict[str, str] = {}
    for fragment in re.findall(r"`([^`\r\n]+)`", value):
        match = PROTECTED_ADMISSION_ENVELOPE_ASSIGNMENT.fullmatch(fragment.strip())
        if match is None:
            continue
        field = match.group("field")
        clause_value = match.group("value").strip()
        if field in clauses or not clause_value:
            return None
        clauses[field] = clause_value
    return (
        clauses
        if set(clauses) == set(DIRECT_PROTECTED_ADMISSION_ENVELOPE_FIELDS)
        else None
    )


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
) -> list[str]:
    """Delegate direct-record semantics to the production validator."""
    return protected_runtime_record.validate_record(
        record,
        admitted_head=admitted_head,
        full_envelope=full_envelope,
        require_envelope=True,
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


def direct_protected_admission_report_errors(text: str) -> list[str]:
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
        )
    )
    return errors


def _has_direct_protected_admission_json(text: str) -> bool:
    """Whether raw, escaped, inline, or fenced JSON claims the direct record."""
    decoder = json.JSONDecoder()
    offset = 0
    while (start := text.find("{", offset)) != -1:
        try:
            value, _end = decoder.raw_decode(text[start:])
        except json.JSONDecodeError:
            offset = start + 1
            continue
        if (
            isinstance(value, Mapping)
            and value.get("schema") == DIRECT_PROTECTED_ADMISSION_REPORT_SCHEMA
        ):
            return True
        offset = start + 1
    return False


def _pre_admission_table_prose_errors(
    document: ReaderVisibleMarkdown, heading: str
) -> list[str]:
    """A blocked table has no narrative channel for a semantic verdict."""
    bounds = exact_h2_section_bounds(document.visible, heading)
    if bounds is None:
        return []
    start, end = bounds
    matches = markdown_table_matches(document, start, end)
    if len(matches) != 1:
        return []
    match = matches[0]
    if any(
        document.visible[index].strip()
        for index in range(start + 1, end)
        if not match.start <= index < match.end
    ):
        return [f"pre-admission blocked {heading[3:]} contains prose outside its table"]
    return []


def _pre_admission_moment_errors(
    document: ReaderVisibleMarkdown,
    *,
    require_missing_coordinate: bool = True,
    require_receipt_call: bool = True,
) -> list[str]:
    """Validate the blocked marker, Commit, and code-owned route coordinates."""
    bounds = exact_h2_section_bounds(document.visible, "## Verification moment")
    if bounds is None:
        return []
    start, end = bounds
    if any(
        line.strip()
        and VERIFICATION_MOMENT_COMMIT_FIELD.match(line) is None
        and PROTECTED_ADMISSION_ENVELOPE_FIELD.match(line) is None
        and PRE_ADMISSION_BLOCKED_MISSING_COORDINATE_FIELD.match(line) is None
        and PRE_ADMISSION_BLOCKED_LAUNCH_CALL_FIELD.match(line) is None
        for line in document.visible[start + 1 : end]
    ):
        errors = [
            "pre-admission blocked Verification moment contains a noncanonical field"
        ]
    else:
        errors = []
    if not require_missing_coordinate:
        return errors
    missing_coordinates = [
        match.group("key")
        for line in document.visible[start + 1 : end]
        if (match := PRE_ADMISSION_BLOCKED_MISSING_COORDINATE_FIELD.match(line))
        is not None
    ]
    if len(missing_coordinates) != 1:
        errors.append(
            "pre-admission blocked Verification moment requires exactly one "
            "Missing admission coordinate field"
        )
    elif missing_coordinates[0] not in (
        DIRECT_PROTECTED_ADMISSION_REPORT_FIELDS
        | DIRECT_PROTECTED_ADMISSION_RECEIPT_FIELDS
    ):
        errors.append(
            "pre-admission blocked Verification moment names an unknown "
            "direct-admission key"
        )
    launch_calls = [
        match.group("call")
        for line in document.visible[start + 1 : end]
        if (match := PRE_ADMISSION_BLOCKED_LAUNCH_CALL_FIELD.match(line)) is not None
    ]
    if require_receipt_call and len(launch_calls) != 1:
        errors.append(
            "pre-admission blocked Verification moment requires exactly one "
            "Receipt-producing launch call field"
        )
    elif require_receipt_call and not launch_calls[0].strip():
        errors.append("pre-admission blocked Verification moment launch call is blank")
    return errors


def _pre_admission_preamble_errors(document: ReaderVisibleMarkdown) -> list[str]:
    """The report title is not a second, free-form verdict channel."""
    first_h2 = next(
        (
            index
            for index, line in enumerate(document.visible)
            if line.startswith("## ")
        ),
        len(document.visible),
    )
    preamble = [line for line in document.visible[:first_h2] if line.strip()]
    if preamble != [PRE_ADMISSION_BLOCKED_TITLE]:
        return ["pre-admission blocked report preamble is not canonical"]
    return []


def _pre_admission_handoff_errors(
    document: ReaderVisibleMarkdown, blocked_cards: tuple[str, ...]
) -> list[str]:
    """Keep lifecycle Handoff complete without a free-form verdict channel."""
    bounds = exact_h2_section_bounds(document.visible, "## Handoff")
    if bounds is None:
        return []
    start, end = bounds
    fields: list[tuple[str, str]] = []
    for line in document.visible[start + 1 : end]:
        if not line.strip():
            continue
        match = PRE_ADMISSION_BLOCKED_HANDOFF_FIELD.match(line)
        if match is None:
            return ["pre-admission blocked Handoff contains noncanonical content"]
        fields.append((match.group("field"), match.group("value")))
    if tuple(field for field, _value in fields) != PRE_ADMISSION_BLOCKED_HANDOFF_FIELDS:
        return ["pre-admission blocked Handoff fields are not canonical"]
    values = dict(fields)
    errors: list[str] = []
    if values["State"] != "`blocked`":
        errors.append("pre-admission blocked Handoff State is not exactly blocked")
    if values["Evidence"] != PRE_ADMISSION_BLOCKED_MARKER_FIELD:
        errors.append("pre-admission blocked Handoff Evidence is not canonical")
    if values["Next"] != PRE_ADMISSION_BLOCKED_HANDOFF_NEXT:
        errors.append("pre-admission blocked Handoff Next is not canonical")
    if PRE_ADMISSION_BLOCKED_HANDOFF_SOURCE.fullmatch(values["Source"]) is None:
        errors.append("pre-admission blocked Handoff Source is not canonical")
    if values["Scope"] != ", ".join(blocked_cards):
        errors.append("pre-admission blocked Handoff Scope is not canonical")
    return errors


def _pre_admission_findings_errors(text: str) -> list[str]:
    """Reject a visible findings claim while admission has barred semantic work."""
    document = reader_visible_markdown(text)
    starts = [
        index
        for index, line in enumerate(document.visible)
        if line.startswith("## Findings")
    ]
    errors: list[str] = []
    for start in starts:
        end = next(
            (
                index
                for index in range(start + 1, len(document.visible))
                if document.visible[index].startswith("## ")
            ),
            len(document.visible),
        )
        matches = markdown_table_matches(document, start, end)
        if len(matches) > 1:
            errors.append("pre-admission blocked report has multiple Findings tables")
            continue
        table_lines: set[int] = set()
        if matches:
            match = matches[0]
            table_lines.update(range(match.start, match.end))
            if validated_report_table(match) is None:
                errors.append("pre-admission blocked Findings table is malformed")
            elif match.table.rows:
                errors.append("pre-admission blocked report has nonempty Findings")
            if has_detached_table_fragment(document, match, end):
                errors.append("pre-admission blocked Findings table has detached rows")
        if any(
            document.visible[index].strip() and index not in table_lines
            for index in range(start + 1, end)
        ):
            errors.append("pre-admission blocked report has nonempty Findings")
    return errors


def pre_admission_blocked_report_errors(
    text: str,
    *,
    require_missing_coordinate: bool = True,
    require_receipt_call: bool = True,
    expected_card_outcome: str = "not checked",
) -> list[str]:
    """The only truthful report form when direct admission facts are unavailable."""
    errors: list[str] = []
    document = reader_visible_markdown(text)
    visible = document.visible
    errors.extend(_pre_admission_preamble_errors(document))
    marker_values = _reader_visible_field_values(
        text, PROTECTED_ADMISSION_ENVELOPE_FIELD
    )
    moment_marker_values = _section_field_values(
        text, "## Verification moment", PROTECTED_ADMISSION_ENVELOPE_FIELD
    )
    marker_lines = [
        line.strip()
        for line in visible
        if PRE_ADMISSION_BLOCKED_MARKER_LABEL.match(line) is not None
    ]
    if (
        marker_values != [PRE_ADMISSION_BLOCKED_MARKER_FIELD]
        or moment_marker_values != [PRE_ADMISSION_BLOCKED_MARKER_FIELD]
        or marker_lines != [PRE_ADMISSION_BLOCKED_MARKER_LINE]
    ):
        errors.append(
            "pre-admission block must have one exact Protected admission marker in "
            "Verification moment"
        )

    if any(
        line.strip() == DIRECT_PROTECTED_ADMISSION_REPORT_HEADING for line in visible
    ):
        errors.append("pre-admission blocked report contains direct-admission section")
    if _has_direct_protected_admission_json(text):
        errors.append("pre-admission blocked report contains direct-admission JSON")
    unexpected_headings = [
        line
        for line in visible
        if line.startswith("## ") and line not in PRE_ADMISSION_BLOCKED_ALLOWED_H2
    ]
    if unexpected_headings or any(
        re.match(r"^#{3,6}(?:\s|$)", line) is not None for line in visible
    ):
        errors.append("pre-admission blocked report contains a disallowed heading")

    if _verification_report_admitted_head(text) is None:
        errors.append("pre-admission blocked report has no exact full Commit")
    errors.extend(
        _pre_admission_moment_errors(
            document,
            require_missing_coordinate=require_missing_coordinate,
            require_receipt_call=require_receipt_call,
        )
    )

    card_table = report_section_table(text, "## Card verification")
    expected_card_columns = mandated_report_columns(
        IMPL_VERIFY_SKILL, VERIFICATION_TEMPLATE_ANCHOR, "## Card verification"
    )
    blocked_cards: tuple[str, ...] = ()
    if card_table is None or card_table.columns != expected_card_columns:
        errors.append("pre-admission blocked Card verification table is malformed")
    elif not card_table.rows:
        errors.append("pre-admission blocked Card verification table is empty")
    elif any(row[1] != expected_card_outcome for row in card_table.rows):
        errors.append(
            "pre-admission blocked Card verification outcomes are not all "
            f"`{expected_card_outcome}`"
        )
    else:
        blocked_cards = tuple(row[0] for row in card_table.rows)
        if len(set(blocked_cards)) != len(blocked_cards):
            errors.append("pre-admission blocked Card verification has duplicate cards")
        if any(
            row[2] != PRE_ADMISSION_BLOCKED_CARD_EVIDENCE for row in card_table.rows
        ):
            errors.append(
                "pre-admission blocked Card verification Evidence is not canonical"
            )
    errors.extend(_pre_admission_table_prose_errors(document, "## Card verification"))

    handoff_state = _section_field_values(
        text, "## Handoff", PRE_ADMISSION_BLOCKED_HANDOFF_STATE_FIELD
    )
    if handoff_state != ["`blocked`"]:
        errors.append("pre-admission blocked Handoff State is not exactly blocked")
    errors.extend(_pre_admission_handoff_errors(document, blocked_cards))

    probe_table = report_section_table(text, PROBE_RESULTS_HEADING)
    expected_probe_columns = mandated_report_columns(
        IMPL_VERIFY_SKILL, VERIFICATION_TEMPLATE_ANCHOR, PROBE_RESULTS_HEADING
    )
    if probe_table is None or probe_table.columns != expected_probe_columns:
        errors.append("pre-admission blocked Probe results table is malformed")
    elif probe_table.rows:
        errors.append("pre-admission blocked report has Probe results rows")
    elif claims_probe_evidence(text):
        errors.append("pre-admission blocked report claims probe evidence")
    errors.extend(_pre_admission_table_prose_errors(document, PROBE_RESULTS_HEADING))

    samples = report_section_table(text, "## Falsifiability samples")
    expected_sample_columns = mandated_report_columns(
        IMPL_VERIFY_SKILL,
        VERIFICATION_TEMPLATE_ANCHOR,
        "## Falsifiability samples",
    )
    if samples is None or samples.columns != expected_sample_columns:
        errors.append("pre-admission blocked Falsifiability samples table is malformed")
    elif not samples.rows:
        errors.append("pre-admission blocked Falsifiability samples table is empty")
    else:
        sample_cards = tuple(row[0] for row in samples.rows)
        if sample_cards != blocked_cards:
            errors.append(
                "pre-admission blocked Falsifiability samples do not match blocked cards"
            )
        if any(row[1:] != PRE_ADMISSION_BLOCKED_SAMPLE_CELLS for row in samples.rows):
            errors.append(
                "pre-admission blocked Falsifiability samples are not canonical"
            )
    errors.extend(
        _pre_admission_table_prose_errors(document, "## Falsifiability samples")
    )

    if PRE_ADMISSION_BLOCKED_IV.search("\n".join(visible)):
        errors.append("pre-admission blocked report emits IV")
    errors.extend(_pre_admission_findings_errors(text))
    return errors


def selects_pre_admission_blocked_form(text: str) -> bool:
    """Whether a report structurally declares the canonical pre-admission blocked form.

    IMPL-02 (`…-2118.md#IMPL-02`, source `…-2049.md#IV-04`): this selection used to be
    `PRE_ADMISSION_BLOCKED_MARKER in text` — a substring test over the whole file. A
    report that merely *discusses* the blocked disposition in prose, which any report
    explaining why it did **not** block naturally does, was therefore reclassified into
    the blocked branch, failed twenty-odd assertions for the wrong reason, and had its
    perfectly valid direct record never read at all. Measured on the report that
    emitted `IV-04`: one prose word changed and the same bytes went from 0 errors to
    21. Measured on the committed report the sibling `IV-02` names: two innocent prose
    mentions produced 20 blocked-form errors in place of the 3 real ones.

    The canonical form is defined by its own field line, not by a literal appearing in
    a sentence. `references/runtime-execution.md`'s `### Pre-admission blocked
    disposition` places `- **Protected admission:** `pre-admission-blocked-v1`` inside
    the report's `## Verification moment`, and `pre_admission_blocked_report_errors`
    below already validates exactly that field. Read through `_section_field_values`,
    the module's own section-scoped reader, so a mention inside a fenced block, an HTML
    comment, a quoted region, or any other section declares nothing — the same
    reader-visible representation every identity parser here consumes, never a second
    stripper invented at this call site.

    Membership rather than equality of the whole list, so every existing rejection
    survives: a duplicated marker field, or a miscased `- **protected admission:**`
    label, still selects the blocked branch and still fails there on the exact-line
    check, instead of escaping into the direct branch and failing for some other
    reason. The change narrows *where* the marker counts, never *whether* it does.
    """
    return PRE_ADMISSION_BLOCKED_MARKER_FIELD in _section_field_values(
        text, "## Verification moment", PROTECTED_ADMISSION_ENVELOPE_FIELD
    )


def verification_admission_report_errors(
    text: str,
    *,
    require_missing_coordinate: bool = True,
    require_receipt_call: bool = True,
    expected_card_outcome: str = "not checked",
) -> list[str]:
    """Strict direct admission unless the report explicitly selects the blocked form."""
    if selects_pre_admission_blocked_form(text):
        return pre_admission_blocked_report_errors(
            text,
            require_missing_coordinate=require_missing_coordinate,
            require_receipt_call=require_receipt_call,
            expected_card_outcome=expected_card_outcome,
        )
    return direct_protected_admission_report_errors(text)


def _is_verification_report_document(text: str) -> bool:
    """Content, rather than a mutable filename, identifies a verification report."""
    lines = reader_visible_markdown(text).visible
    return "## Verification moment" in lines and "## Card verification" in lines


def direct_protected_admission_report_corpus(
    boundary: str,
    *,
    root: Path = ROOT,
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]] | None:
    """Every post-rule verification report, even under a deliberately wrong path."""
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
            if _is_verification_report_document(text)
        ],
        [
            (record, text)
            for record, text in pre
            if _is_verification_report_document(text)
        ],
    )


def pre_admission_coordinate_report_corpus(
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
    record: str, text: str, *, root: Path = ROOT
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
    )


def direct_protected_admission_corpus_errors(
    record: str,
    text: str,
    *,
    root: Path = ROOT,
) -> list[str]:
    """Admission-form errors plus the real Git identity of its staged report HEAD."""
    errors = pre_admission_coordinate_report_errors(record, text, root=root)
    admitted_head = _verification_report_admitted_head(text)
    if admitted_head is not None and (
        commit_error := report_commit_error(record, admitted_head, root=root)
    ):
        errors.append(f"direct-admission Commit is not legitimate: {commit_error}")
    return errors


# The sibling of `CHAIN_HEAD_EXCEPTIONS` for this rule's own committed, unrepairable
# subject; that block carries the full reasoning, the four properties, and the reference
# route (`references/committed-artifact-repair.md` step 1) all of which apply here
# unchanged. `admission` is the exact, complete reader-visible `Protected admission`
# field the named report carries — the whole-field byte equality
# `TIER_FIELD_EXCEPTIONS` and `COST_VECTOR_EXCEPTIONS` both use, so any edit at all
# retires the entry rather than widening it. The subject discharged is the report, not
# a field, because this rule's subject *is* the whole report.
#
# OP-03 (`…-1336-round-10-boundary-package.md`): `DIRECT_PROTECTED_ADMISSION_REPORT_
# RULE_COMMIT` moved forward past the one report this map named
# (`…-20260830-1244-…-verify-report-20260830-2318.md`), so it became pre-rule and is now
# counted, not excepted — `test_the_recorded_admission_exception_still_names_a_live_
# defect`'s bijection removed the entry in the same edit that moved the boundary past
# it. Empty is a real state, not a placeholder: the day a post-rule report needs a
# waiver, this map and its bijection bite again.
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


# IMPL-64 (`…-1818.md#IMPL-64`, source `…-learning-ingest.md#OP-18`): one canonical
# `pre-admission-blocked-v1` body on disk, read by this module and by
# `tests/test_finding_guard.py`. A tracked file rather than a builder is what lets the
# lossless guard analyse the same bytes this validator admits: a constructed `Artifact`
# proves nothing about the report a verifier actually writes.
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


def report_payload_violations(
    text: str,
    role: str,
    *,
    record: str | None = None,
    root: Path = ROOT,
    blob_reader: Callable[[str, str], bytes] | None = None,
) -> list[str]:
    """Every reason a produced report's probe rows are not independently replayable."""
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
            ]
        return ["required Probe results table is missing or malformed"]
    required = mandated_report_columns(skill, anchor, PROBE_RESULTS_HEADING)
    if table.columns != required:
        return [
            "Probe results columns must exactly equal the mandated tuple; "
            f"expected {required!r}, got {table.columns!r}"
        ]
    if not table.rows:
        if claims_probe_evidence(text) and not empty_probe_table_claim_discharged(
            record, text
        ):
            return [
                "report claims probe evidence but its Probe results table has no row"
            ]
        return []
    target_index = table.columns.index("Target")
    payload_index = table.columns.index("Payload (old → new)")
    try:
        commit = report_result_commit(text, role)
    except ValueError as error:
        return [str(error)]
    if record is not None and (
        commit_error := report_commit_error(record, commit, root=root)
    ):
        return [commit_error]
    read_blob: Callable[[str, str], bytes]
    if blob_reader is None:

        def git_blob(sha: str, path: str) -> bytes:
            return git_regular_file_blob(sha, path, root=root)

        read_blob = git_blob
    else:
        read_blob = blob_reader
    violations: list[str] = []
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


# --- the declared result commit's grammar -------------------------------------
#
# Both published report templates printed the declared SHA unbackticked, so an
# author following either produced a report the backtick-only reader refused.
# The two reports below did exactly that, and they are committed lifecycle
# artifacts and therefore immutable — which is what makes this a reader gap
# rather than an authoring defect, and what fixes each expected value to the
# exact SHA the artifact already carries. They are named by exact path on
# purpose: a scan of the corpus for "some report with a bare commit" would pass
# vacuously the day none is left, and this pair is the only committed place
# where each role's own label appears bare.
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
            report = f"{claim}\n\n{_empty_probe_report()}"
            self.assertTrue(claims_probe_evidence(report))
            for role in REPORT_COMMIT_LABEL:
                with self.subTest(claim=claim, role=role):
                    self.assertEqual(report_payload_violations(report, role), expected)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = _init_test_git_repository(root)
            record = "docs/impl-guides/staged-impl-report-20990101-0000.md"
            report = f"PROBE&#45;77 was recorded.\n\n{_empty_probe_report()}"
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
            report = f"{hidden}\n\n{_empty_probe_report()}"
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
        self.assertTrue(claims_probe_evidence(malformed))
        self.assertNotEqual(report_payload_violations(malformed, "verification"), [])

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
                    self.assertTrue(claims_probe_evidence(report))
                    self.assertEqual(
                        report_payload_violations(report, contract.role),
                        [
                            "report claims probe evidence but its Probe results "
                            "table has no row"
                        ],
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
                self.assertEqual(
                    report_payload_violations(text, role, record=record), []
                )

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


# IMPL-63 (`…-1818.md`, from `operator-findings-20260830-1244-learning-ingest.md#OP-17`):
# derived from the producer, never a hand-typed twin. A local literal left the documented
# eight-line fence asserted against a copy, so renaming a producer field — `cost_vector`
# included — kept the schema assertion green while the documented shape became false.
# Same derivation as IMPL-62's admission field sets above.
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


# `IMPL-11` (`…-impl-guide-20260825-0026.md#IMPL-11`, sources
# `…-20260825-0016-cutover-and-speed.md#OP-05`,
# `…-20260824-1901-delivery-terminal-states.md#OP-02` and `#OP-03`): the one
# operator-facing cost field is mandatory, was checked, and was empty in every artifact
# carrying it. `routing_evidence_contract_defects` above opens the four `SKILL.md`
# templates that *define* the row and never a report that carries one, so it passed
# while every real field omitted the prompt/context dimension entirely. The measured
# consequence: the round's first implementation report named, by exact path, the fixture
# in which a 74,513 → 104,490 B regression had been committed twenty minutes earlier,
# and declined to read it. This is the shape CLAUDE.md already records — a rule about
# what a *report* says needs an assertion that opens a report — and the template check
# is deliberately kept rather than replaced: it enforces a different rule (that the
# templates define the field), and deleting it would trade one gap for another.
#
# The subject set is derived, never listed:
#
#   inventory   `tracked_report_corpus` docs-wide, because the specification's
#               acceptance names three roles — implementation, verification and outcome
#               reports — and outcome reports live under `docs/audits/`.
#               `COST_REPORT_ROLE_NAME` narrows to exactly those roles by name shape.
#   shape       the report must carry a real `Cost vector` **field bullet**. A whole-file
#               substring sweep is the wrong shape to inherit, and this corpus proves it:
#               the finding report and this package's own guide each quote both strings
#               inside `## Findings` table cells while *describing* the rule, so a
#               substring sweep counts them as carriers and would demand they state a
#               number they have no business stating. Reading the bullet excludes them
#               by shape rather than by name.
#   boundary    `COST_VECTOR_RULE_COMMIT`, the promotion commit, by ancestry derivation
#               and never by a path list. The pre-boundary reports are immutable, so an
#               ungated sweep would deadlock with no legal repair available.
#   exclusion   `docs/impl-guides/d2-fixtures/` holds a file named exactly like an
#               implementation report and pinned byte-exactly by the D2 role fixtures.
#               It carries the field and states no number, so leaving it in would
#               deadlock the sweep the same way. `test_the_pinned_d2_fixture_is_excluded`
#               below keeps that exclusion honest instead of silent.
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
# A number carrying a byte unit, never a bare digit. A `Cost vector` also states
# launches, retries and wall-clock seconds, so a bare-digit test would read any of those
# as the context measurement and discharge the dimension on an unrelated number.
CONTEXT_BYTE_VALUE = re.compile(r"\d[\d,._]*\s*(?:B\b|bytes?\b)", re.IGNORECASE)
# The honest zero. A round touching no mandatory invocation path has no byte count to
# state and says so; CLAUDE.md's budget one-liner derives that live, which is what makes
# it a measurement rather than an excuse. Anchored on "no mandatory" rather than on a
# bare "no", so "no scalar score was calculated" — the exact wording of the measured
# defect, which declines to read a file it names — does not discharge anything.
NO_MANDATORY_FAMILY = re.compile(r"\bno\s+mandatory\b", re.IGNORECASE)

# Floors, not equalities, for the reason `POST_RULE_REPORT_FLOOR` records: the
# post-boundary set grows every round, so an equality would redden every round. What a
# floor still catches is the failure that matters — a parser that quietly stops matching
# and leaves the check running on an empty subject set. Both floors below are measured
# on the pre-boundary side precisely because that side cannot grow (a commit made today
# can never be an ancestor of the boundary) and cannot legally shrink (its reports are
# immutable), so each is simultaneously a floor and the measured size.
#
# There is deliberately no post-boundary floor. At `3c9ee36` the post-boundary subject
# set is empty — this package's own reports are not written yet — so any positive floor
# would be a guard asserting the future. The two floors below are what keep the
# derivation alive until that set fills, and `CostVectorPredicateTests` is what keeps
# the *rule* non-vacuous today: it exercises the predicate against synthetic reports
# rather than waiting for a real one to violate it.
COST_VECTOR_CORPUS_FLOOR = 233
COST_VECTOR_PRE_BOUNDARY_CARRIER_FLOOR = 16

# Empty by construction, and empty is the honest state: no post-boundary report exists
# yet, so there is nothing to waive. `test_the_recorded_exception_still_names_a_live_defect`
# makes any future entry self-invalidating — an entry whose report has become compliant,
# been renamed, or fallen outside the post-boundary set fails there. `field` is an exact
# whole-field equality rather than a prefix, which is the strongest of the shapes this
# module already uses: a waiver cannot silently widen to absorb a second defect as the
# report gains text, because any edit at all breaks the equality.
COST_VECTOR_EXCEPTIONS: dict[str, dict[str, str]] = {}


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


# --- the executable reading for the prompt/context observable -------------------------
#
# EFF-03 (`…-0016-cutover-and-speed-20260825-1400.md`): the expected effect recorded a
# **case-sensitive whole-file substring sweep** for `prompt/context byte` as its `Read
# how`. Run verbatim against the delivered tree it reported four of five post-boundary
# reports omitting a number none of them omits — the label ships as `**Prompt/context
# bytes**` — and a whole-file sweep additionally counts every report that merely
# *quotes* the string in a `## Findings` cell, which is how that census drifted from
# `15 of 15` to `15 of 16` by self-contamination.
#
# The predicate this module already ships gets all three right: it is case-insensitive,
# it reads the `Cost vector` field bullet rather than the whole file, and it requires a
# number carrying a byte unit after the dimension. The corrected observable is therefore
# not a new recipe — it is that predicate, given one durable executable spelling here so
# a later `outcome-review` reads it instead of re-deriving a substring sweep. The closed
# finding and its expected-effect row are untouched: this is a re-emission beside them,
# never an edit of them.
COST_VECTOR_READING_COMMAND = (
    "python3 -c \"import sys; sys.path.insert(0, '.'); from "
    "tests.test_report_content_contract import cost_vector_reading; "
    'print(cost_vector_reading())"'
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


# --- IV-03: a guide step naming a required report artifact is reportable --------------
#
# `IV-03` measured the failure whole: `IMPL-1`'s step 1 ordered an enumeration of every
# event class into the implementation report, the report carried no such enumeration and
# no `## Deviations from plan` entry for it, and the card was recorded `implemented` with
# "every DoD met". Nothing related the guide's step to either the report's content or its
# deviations, so the omission was found only because a verifier re-read the guide's prose.
#
# `start-impl/SKILL.md`'s implementation-report template now carries the obligation, and
# `tests/test_falsifiable_card_contract.py` resolves the section it names. This is the
# cross-artifact half: for every card a report attempts, the guide card's `#### What to
# do` is read, and a step that names an artifact the *implementation report* must carry
# obliges the report to hold that artifact or to name it in `## Deviations from plan`.
#
# Boundary, exactly as `pre_admission_coordinate_report_corpus` scopes the pre-admission
# fields: the rule applies to reports whose adding commit is this round's own base or
# later. A committed report written before the obligation existed is not retroactively
# invalidated, while a report staged in this or any later round is post-rule the moment
# it is staged (`tracked_report_corpus`'s HEAD/index union is the inventory authority).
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

# Measured at that base over `tracked_report_corpus(REPORTED_ARTIFACT_RULE_COMMIT,
# role=IMPLEMENTATION_REPORT_ROLE)`: 135 pre-rule implementation reports, 3 of them
# violating. A floor rather than an equality, for the reason the sibling pre-rule floors
# record: the pre-rule set is frozen, so what the floor still catches is a parser that
# quietly stops matching.
PRE_RULE_REPORTED_ARTIFACT_REPORT_FLOOR = 135
PRE_RULE_REPORTED_ARTIFACT_VIOLATION_FLOOR = 3

# `#### What to do` is the guide-card heading `impl-guide` documents; the card block runs
# from its own `### IMPL-nn` heading to the next one.
GUIDE_CARD_HEADING = re.compile(r"^### (?P<card>IMPL-[0-9A-Za-z]+)\b")
GUIDE_SUBHEADING = re.compile(r"^#### +(?P<heading>\S.*?)\s*$")
NUMBERED_STEP = re.compile(r"^(?P<number>\d+)\. +(?P<body>\S.*)$")

# The destination that raises the obligation is the implementation report itself. A step
# naming a code path ("put that table in `tools/x.py`") cannot match, which is the card's
# own first edge case.
REQUIRED_REPORT_ARTIFACT = re.compile(
    r"(?i)\b(?P<artifact>[a-z][a-z-]{2,})\s+(?:in|into)\s+the\s+implementation report\b"
)
CONDITIONAL_GUIDE_STEP = re.compile(r"(?i)^(?:if|unless|when)\b")
# Words that reach the capture group as grammar rather than as the artifact being
# ordered ("record it in the implementation report", "pick one and say in the
# implementation report"). A pronoun, a determiner or a bare verb names nothing a reader
# could look for, so such a step raises no obligation instead of an unfalsifiable one.
# Measured over the 112 pre-boundary implementation reports at `b75bee0`: without this
# set the sweep reads 5 offending reports, 2 of them on bare verbs; with it, the 3 that
# remain are real omissions of the exact IV-03 shape ("note the observation in the
# implementation report", "record the residual …", "say why …"), all in immutable
# pre-boundary reports this rule deliberately does not reach.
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


# --- IV-03: one probe row per DoD-named probe, and a ceiling on the DoD figure --------
#
# `IV-03` counted the gap rather than describing it: the guide's DoD bullets named
# eleven revert probes across seven cards, the round's implementation report recorded
# five `## Probe results` rows, and the three cards whose probes were specified in no
# artifact at all were still recorded at 6/6 DoD. The Card-walk table already owed one
# row per attempted bullet; the probe table owed nothing to the bullets that named it,
# and the `## Card results` DoD figure was related to nothing a reader could check.
#
# `start-impl/SKILL.md`'s implementation-report template now carries both rules and
# `tests/test_falsifiable_card_contract.py` resolves the sections they name. This is
# the cross-artifact half: for every card a report attempts, the guide card's `####
# Definition of Done` is read, each bullet naming a probe owes one probe row or one
# stated no-probe reason, and the recorded DoD figure may not exceed what remains
# evidenced.
#
# Boundary, exactly as `REPORTED_ARTIFACT_RULE_COMMIT` scopes its sibling rule: the
# rule applies to reports whose adding commit is this round's own base or later, so a
# report written before the rule existed is not retroactively invalidated, while a
# report staged in this or any later round is post-rule the moment it is staged.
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

# Measured at that base over `tracked_report_corpus(PROBE_COVERAGE_RULE_COMMIT,
# role=IMPLEMENTATION_REPORT_ROLE)`. Floors, not equalities, for the reason every
# sibling pre-rule floor records: the pre-rule set is frozen, so what a floor still
# catches is a parser that quietly stops matching.
#
# Measured at `a5f2692`: 113 pre-rule implementation reports, 41 of them leaving a
# DoD-named probe with neither a row nor a reason, and 3 recording a DoD figure above
# what they evidence. `IV-03`'s own subject
# (`…-impl-guide-20260806-2039-impl-report-20260806-2318.md`) is among both sets, at 3
# uncovered probes and 3 inflated figures — the finding reproduces against its own
# artifact, which is what makes these floors a reader test rather than a tally.
#
# Re-measured at `8de4a48` after the boundary moved: 135 pre-rule implementation
# reports, 45 leaving a DoD-named probe uncovered, and 5 recording a DoD figure above
# what they evidence — the fifth being `IV-01`'s offender, which the moved boundary
# folds into this frozen control instead of leaving it an unrepairable post-rule
# failure.
PRE_RULE_PROBE_COVERAGE_REPORT_FLOOR = 135
PRE_RULE_PROBE_COVERAGE_VIOLATION_FLOOR = 45
PRE_RULE_DOD_FIGURE_VIOLATION_FLOOR = 5

# A DoD bullet is the guide's own checkbox item; a wrapped bullet continues on the
# following indented lines.
DOD_BULLET = re.compile(r"^\s*[-*] +\[[ xX]\] +(?P<text>\S.*)$")
BACKTICKED_SPAN = re.compile(r"`[^`]*`")
PROBE_WORD = re.compile(r"(?i)\bprob(?:e|es|ed|ing)\b")
# How a row or a reason line names the DoD bullets it covers: `DoD 2`, `DoD 2, 4`.
DOD_ORDINALS = re.compile(r"(?i)\bDoD\s+(?P<ordinals>\d+(?:\s*(?:,|and)\s*\d+)*)")
# The stated no-probe reason, whose reason half must not be blank — an empty reason
# fails the same way an empty `allowances` reason does.
NO_PROBE_REASON = re.compile(
    r"(?i)\bno probe owed\b[^\n]*?\bDoD\s+"
    r"(?P<ordinals>\d+(?:\s*(?:,|and)\s*\d+)*)\s*:\s*(?P<reason>\S.*)$"
)
# The recorded DoD figure as `## Card results` carries it: `DoD 5/6`.
RECORDED_DOD_FIGURE = re.compile(
    r"(?i)\bDoD[ :]+(?P<recorded>\d+)\s*/\s*(?P<total>\d+)"
)
# Outcomes that are not attempts, and therefore owe neither probe rows nor a figure.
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


# --- IV-02: installation is part of the delivery's final check and its report ---------
#
# `IV-02` measured a round that shipped seven tracked skills invocable in neither agent:
# `./install.sh` was never run, and nothing in the delivery path asked. The counts are
# per-machine state no committed artifact records, so nothing keeps them equal and
# nothing notices when they diverge. `start-impl/SKILL.md`'s `### Final check` now states
# the obligation and its `## Summary` template carries the field;
# `tests/test_falsifiable_card_contract.py` resolves the sentence against the field. This
# is the content half: the field has to be there, and when it records counts they have to
# agree.
#
# Boundary, exactly as `pre_admission_coordinate_report_corpus` scopes the pre-admission
# fields and `REPORTED_ARTIFACT_RULE_COMMIT` scopes the sibling rule: reports whose adding
# commit is this round's own base or later. A committed report written before the field
# existed is not retroactively invalidated, while a report staged in this or any later
# round is post-rule the moment it is staged.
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

# Measured at that base over `tracked_report_corpus(INSTALLATION_RULE_COMMIT,
# role=IMPLEMENTATION_REPORT_ROLE)`: 135 pre-rule implementation reports, 114 of them
# violating. A floor rather than an equality, for the reason the sibling pre-rule floors
# record: the pre-rule set is frozen, so what the floor still catches is a parser that
# quietly stops matching.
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


# --- OP-01/OP-02: what one sweep costs, and why it still runs three times -------------
#
# `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md`.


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


# --- IV-05: the whole-tree reading is a precondition of the report, not a card ---------
#
# `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044
# .md#IV-05` measured an 82-file, +15,003/-500-line, 98-commit round that shipped
# `Final tests: unavailable` and four of five coverage floors `unavailable`. The
# obligation lived in one card's DoD (`IMPL-66` item 9) and that card's `## Deviations
# from plan` item 8 deferred it; two regressions (`#IV-03`, `#IV-04`) shipped precisely
# because nobody looked. A card can be deferred, so the obligation moved out of any card
# and into the report's own preconditions in `start-impl/SKILL.md`. This is the reader
# half.
#
# Two things are refused, and nothing wider. A `Final tests` figure that records no
# reading — absent, blank, or `unavailable` — and a figure whose named measurement commit
# is not the declared result commit or an ancestor of it, which measured a tree this
# delivery does not contain. A red reading stays admissible: the precondition is that the
# reading exists and names where it was taken, never that it was green.
#
# Boundary, exactly as `INSTALLATION_RULE_COMMIT` scopes its sibling rule: reports whose
# adding commit is this round's own base or later. A report committed before the
# precondition existed is not retroactively invalidated; one staged in this or any later
# round is post-rule the moment it is staged.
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

# Measured at that base over `tracked_report_corpus(WHOLE_TREE_RULE_COMMIT,
# role=IMPLEMENTATION_REPORT_ROLE)`: 135 pre-rule implementation reports, 114 of them
# violating. Floors rather than equalities, for the reason every sibling pre-rule floor
# records: the pre-rule set is frozen, so what a floor still catches is a parser that
# has quietly stopped matching.
PRE_RULE_WHOLE_TREE_REPORT_FLOOR = 135
PRE_RULE_WHOLE_TREE_VIOLATION_FLOOR = 114

FINAL_TESTS_FIELD = "Final tests"
BASELINE_TESTS_FIELD = "Baseline tests"
FINAL_TESTS_LINE = re.compile(rf"^- \*\*{FINAL_TESTS_FIELD}:\*\*(?P<value>.*)$")
BASELINE_TESTS_LINE = re.compile(rf"^- \*\*{BASELINE_TESTS_FIELD}:\*\*(?P<value>.*)$")
RESULT_COMMIT_FIELD_LINE = re.compile(r"^- \*\*Result commit:\*\*(?P<value>.*)$")
# A measurement commit is named, never inferred: only a code span whose whole content is
# lowercase hex of commit length counts. A bare hex-looking run inside prose — a test
# count, a duration — can never be promoted into evidence by this reader.
MEASUREMENT_COMMIT_SPAN = re.compile(r"`([0-9a-f]{7,40})`")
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


# --- IV-03 (`…-1410-verify-report-20260906-1707.md`): a `- Next:` invocation names a --
# --- report path nothing produced ------------------------------------------------------
#
# The round-10 implementation report's `- Next:` line named
# `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-
# 20260906-0836-impl-report-20260906-1619.md` — the round-8 stem carrying round 10's own
# minute stamp, a path nothing produced. A verifier who follows the Handoff's own next
# step fails closed on a nonexistent path, and `impl-verify`'s input contract forbids
# discovering a replacement.
#
# Boundary: reports committed at or after this repair's own base — the first commit at
# which this reader exists. The cited row is immutable and stays exactly as it read.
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


# --- IV-04 (`…-1410-verify-report-20260906-1707.md`): the Handoff summary upgrades a ---
# --- blocked wave ------------------------------------------------------------------------
#
# The `- Evidence:` line claimed "both wave gates exit 0 with generated receipts" while
# the same report's own `- **Wave gate exit status:**` field recorded `wave 1: 0; wave
# 2: blocked — …` with no collection for wave 2. A reader who trusts the Handoff summary
# is told the round's gate evidence is complete when the report's own field says half of
# it is the blocked form.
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


# --- IV-05 (`…-1410-verify-report-20260906-1707.md`): a stale toolkit-version display --
#
# The report carried no `- **Toolkit version:**` field — the display target
# `start-impl/SKILL.md`'s own `references/version-display.md` citation names — and its
# banner read `*plumbrule v12.0.1*` while `version.txt` read `13.0.0` at the guide base,
# the result commit, and the report's own commit alike. Nothing in the suite read a
# produced report's version display, so the stale banner recurred across recent reports.
TOOLKIT_VERSION_RULE_COMMIT = "b7427b6ed7e2b7aa8cd84389a7de7d68d890b9a5"
TOOLKIT_VERSION_FIELD = re.compile(
    r"^-\s+\*\*Toolkit version:\*\*\s*(?P<value>.*)$", re.IGNORECASE
)
BANNER_VERSION_LINE = re.compile(r"^\*plumbrule v(?P<value>\d+\.\d+\.\d+)\*\s*$")


def _tree_toolkit_version(*, root: Path = ROOT) -> str:
    """The tree's own `version.txt`, the single semver source `CLAUDE.md` names."""
    return (root / "version.txt").read_text(encoding="utf-8").strip()


def toolkit_version_errors(text: str, *, root: Path = ROOT) -> list[str]:
    """Errors for a produced report whose declared or displayed toolkit version is
    not the tree's own — a missing `- **Toolkit version:**` field or a stale banner,
    the shape `IV-05` measured."""
    tree_version = _tree_toolkit_version(root=root)
    errors: list[str] = []
    field_values = _section_field_values(text, "## Summary", TOOLKIT_VERSION_FIELD)
    if len(field_values) != 1:
        errors.append(
            "expected exactly one `- **Toolkit version:**` Summary field, found "
            f"{len(field_values)}"
        )
    elif field_values[0].strip("` ") != tree_version:
        errors.append(
            f"`- **Toolkit version:**` records {field_values[0]!r}, not the tree's "
            f"own `{tree_version}`"
        )
    banners = [
        match.group("value")
        for line in reader_visible_markdown(text).visible
        if (match := BANNER_VERSION_LINE.match(line))
    ]
    if banners and banners[0] != tree_version:
        errors.append(
            f"the banner reads `plumbrule v{banners[0]}`, not the tree's own "
            f"`{tree_version}`"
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
    """IV-05: a produced report's declared and displayed version is the tree's own."""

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


class ToolkitVersionDisplayBindingTests(unittest.TestCase):
    """Prospective staged reports display the tree's own toolkit version."""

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
    def test_every_post_rule_report_displays_the_trees_own_toolkit_version(
        self,
    ) -> None:
        post, _ = self.reports()
        for record, text in post:
            with self.subTest(report=record):
                self.assertEqual(
                    toolkit_version_errors(text),
                    [],
                    f"{record}: the declared or displayed toolkit version is stale",
                )


if __name__ == "__main__":
    unittest.main()
