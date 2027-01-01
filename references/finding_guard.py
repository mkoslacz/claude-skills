#!/usr/bin/env python3
"""Validate and derive the review lifecycle from Markdown artifacts."""

from __future__ import annotations

import argparse
import ast
import bisect
import hashlib
import importlib
import importlib.machinery
import json
import math
import multiprocessing
import os
import re
import subprocess
import sys
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass, field, replace
from enum import StrEnum
from functools import lru_cache
from itertools import takewhile
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from tools.cycle_fold import Document, Facts

try:
    from markdown_it import MarkdownIt
    from markdown_it.rules_block.state_block import StateBlock
    from markdown_it.rules_core import StateCore
except ImportError as missing:  # pragma: no cover - measured as a subprocess
    # Loud, once, with the install line — and no fallback. A scanner kept "just
    # for safety" would be a second reading of the same document, which is the
    # entire defect this dependency exists to end.
    print(
        "finding guard: markdown-it-py is required and could not be imported "
        f"({missing}). This checker reads Markdown with an implementation of "
        "CommonMark rather than with a scanner of its own, and there is "
        "deliberately no fallback: two parsing paths would be two behaviours. "
        # `python3 -m pip`, never a bare `pip`: this message is read at the one
        # moment the guard will not start, and a bare `pip` may install into a
        # different interpreter than the `python3` every skill invokes — leaving
        # an operator who followed the instruction exactly with the same failure.
        "Install it with: python3 -m pip install markdown-it-py",
        file=sys.stderr,
    )
    raise SystemExit(1) from missing


# Every way an artifact `_discover` finds can be invisible to Git under the name discovery produced.
# The tuple is the partial-reach message's cause list: a route with no clause, or a clause with no
# route, fails `test_a_partially_reached_corpus_is_refused_and_names_the_gap` (`IV-14`).
PARTIAL_REACH_CAUSES = (
    "a symlinked artifact directory",
    "a filename Git stores in a different Unicode normalisation",
    "an artifact tree Git partially ignores",
)
# `ls-files --stage` prints `<mode> <object> <stage>\t<path>`; `160000` is the
# gitlink mode, and the only way a nested repository is visible without asking
# the filesystem.
GITLINK_MODE = "160000"
# A filter driver name is neutralised as `-c filter.<name>.clean=`, and `-c`
# splits on the FIRST `=`. A name carrying `=`, a control byte, or a newline
# therefore cannot be expressed as one override at all, so it is refused by
# name instead of silently left in charge. `references/scratch_workspace.py`
# refuses the identical shape for the identical reason.
_UNSAFE_FILTER_NAME = re.compile(r"[=\s\x00-\x1f\x7f]")
HANDOFF_FIELDS = {"Source", "Scope", "State", "Evidence", "Next"}
DECISION_HEADING = "## Finding decisions"
# The two roots a lifecycle artifact may physically sit under, with one identity either way. A newly
# entered repository uses `docs/plumbrule/`; one already carrying artifacts under the bare `docs/` keeps
# them, because committed artifacts are immutable. `_canonical_artifact_path` folds the toolkit root onto
# the bare one for identity only, so every path handed to a subprocess stays the real one on disk.
ARTIFACT_KINDS = ("audits", "impl-guides")
TOOLKIT_ROOT = "docs/plumbrule/"
ARTIFACT_ROOTS = tuple(
    f"{prefix}{kind}/" for prefix in ("docs/", TOOLKIT_ROOT) for kind in ARTIFACT_KINDS
)
ARTIFACT_PATHSPECS = tuple(root.rstrip("/") for root in ARTIFACT_ROOTS)
BARE_ARTIFACT_ROOTS = tuple(f"docs/{kind}/" for kind in ARTIFACT_KINDS)
ARTIFACT_PATH_PART = r"docs/(?:plumbrule/)?(?:audits|impl-guides)/"
DECISION_ROOTS = ("docs/audits/", f"{TOOLKIT_ROOT}audits/")
DECISION_ROOT = DECISION_ROOTS[0]
KNOWN_LIMITATION = "known limitation"
DISCHARGE_WORD = "discharged"
LANDED_WORD = "landed"
# The one word that closes nothing: it sets what a planned card is judged by.
NARROWED_WORD = "narrowed"
DECISION_WORDS = {"rejected", DISCHARGE_WORD, LANDED_WORD, NARROWED_WORD}
DECISION_FIELDS = ("confirmed by", "reason", "revisit when")
LANDED_FIELDS = ("delivery commit", "read how", "value at decision")
# `references/inline-repair.md` owns the inline route; `inline_repair_bound` is the
# one definition of its bound, and both `analyze` and the dispatcher read it.
INLINE_REPAIR_TRAILER = "Inline-repair"
INLINE_REPAIR_LINES = 20
INLINE_TEST_REMOVALS = 3
INLINE_REPAIR_FORMAT = (
    f"--format=%H%n%(trailers:key={INLINE_REPAIR_TRAILER},valueonly,unfold)"
)
# A commit-shaped token is not a commit: `defaced` is seven hex characters. The
# resolution below closes that with the *argument* coordinate only — a fixed argv
# through `_git`, never a command read out of a report — which is the half of the
# deleted report-accuracy ledger that was never the hole.
COMMIT_TOKEN = re.compile(r"^[0-9a-f]{7,40}$")
DISCHARGE_FIELD = "convergence evidence"
# The outcomes that say a card actually ran and stopped somewhere short of
# `verified`. `not checked` is deliberately absent: it is an abstention and
# settles nothing, the same reading `_one_card_discharge` and
# `_silent_downgrades` already take of it.
TERMINAL_OUTCOMES = frozenset({"partial", "failed", "blocked"})
# The outcomes a residue card beside a `verified` one may carry in a `discharged`
# row: it ran and stopped short. `blocked` is absent because a card that could
# not run may still converge once it can.
RESIDUE_OUTCOMES = frozenset({"partial", "failed"})
# A guide's own minute stamp, read from the END of the basename. A guide whose
# stem carries an earlier stamp — `operator-findings-20260906-1952-round-12-
# package-impl-guide-20260906-2147.md` has two — must not be ordered by its
# source's stamp, so this anchors rather than searching like `REPORT_STAMP`.
PLAN_STAMP = re.compile(r"-(\d{8})-(\d{4})\.md$")
EFFECT_FIELDS = ("observable", "read how", "value at emission")
# `PR` remains permanent: product-review parses target repositories that may
# still carry `PR-nn` rows, so this vocabulary stays a superset of every class
# ever emitted rather than only the classes emitted by the current toolkit.
FINDING_TOKEN = r"(?:CR|LCR|PROD|PR|UX|CONV|LEG|VAULT|IV|OP|EFF)-\d+"
CARD_TOKEN = r"IMPL-\d+"
FINDING_ID = re.compile(rf"^{FINDING_TOKEN}$")
# The same shape, read case-blind. Identity stays case-SENSITIVE — this pattern
# only separates "a row that meant to be a finding and got the case wrong" from
# prose, so the miss can be named instead of dropped. `ANY_ID` is case-sensitive
# too, so the Handoff `Scope` cross-check saw nothing to complain about either
# and a lowercase row left no trace anywhere (`CR-55`).
FINDING_ID_ANY_CASE = re.compile(rf"^{FINDING_TOKEN}$", re.IGNORECASE)
CARD_ID = re.compile(rf"^{CARD_TOKEN}$")
ANY_ID = re.compile(rf"\b(?:{FINDING_TOKEN}|{CARD_TOKEN})\b")
CARD_HEADING = re.compile(rf"^###\s+({CARD_TOKEN}):")
LEGACY_CARD_HEADING = re.compile(rf"^###\s+({CARD_TOKEN})\s+—\s+.+$")
LEGACY_SOURCE_BULLET = re.compile(r"^-\s+Source:\s*(?P<value>.*?)\s*$")
# A card's planned sources are the `**Source:**` field, never its whole body.
# `**Files:**`, `**Workstream:**` and the prose beneath them are other fields
# on the same soft-wrapped block, so a group ends at the next bold field label
# as well as at a blank line or a `BLOCK_OPENER` — which is what keeps a card
# that *disclaims* a finding in prose from planning it.
CARD_FIELD = re.compile(r"^\*\*[^*\n]+:\*\*")
SOURCE_FIELD = re.compile(r"^\*\*Source:\*\*")
SEVERITY_HEADINGS = frozenset({"sev", "severity"})
# The emitting report's own minute stamp is the only date read: no Git call, filesystem time or clock.
# A path without one prints `—`, and `open` shows the date rather than an age, so the same tree prints
# the same table on any day.
REPORT_STAMP = re.compile(r"-(\d{4})(\d{2})(\d{2})-\d{4}(?=[^/]*\.md$)")
UNKNOWN_CELL = "—"
# CommonMark has three bullet markers and renders them identically; a scanner
# that recognised only `-` read a `*` or `+` Handoff as zero fields, which
# left `Artifact.active` False and dropped the whole artifact — findings
# included — out of the graph (CR-02).
HANDOFF_ITEM = re.compile(r"^[-*+]\s+(Source|Scope|State|Evidence|Next):\s*(.+?)\s*$")
ATTEMPTED_CARD_SUBSET = re.compile(
    r"^\s*-\s+\*\*Attempted card subset:?\*\*\s*(?P<value>.*?)\s*$",
    re.IGNORECASE | re.DOTALL,
)
BACKTICK_REF = re.compile(
    rf"`(?P<path>{ARTIFACT_PATH_PART}[^`]+\.md)#(?P<id>{FINDING_TOKEN}|{CARD_TOKEN})`"
)
PLAIN_REF = re.compile(
    rf"(?P<path>{ARTIFACT_PATH_PART}[^\s,;|)]+\.md)#(?P<id>{FINDING_TOKEN}|{CARD_TOKEN})"
)
GROUPED_REF = re.compile(
    rf"`(?P<path>{ARTIFACT_PATH_PART}[^`]+\.md)#\{{(?P<ids>[^}}]+)\}}`"
)
# The abbreviated form: a source ref repeating only the ID, taking its path from a full ref earlier on
# the same reader-visible line. It is backticked with the `#` against the opening backtick because
# backticks keep prose out of identity. The antecedent may only be a `GROUPED_REF` or `BACKTICK_REF`: a
# bare `PLAIN_REF` would let unbackticked text mint a ref.
CONTINUATION_REF = re.compile(rf"`#(?P<id>{FINDING_TOKEN}|{CARD_TOKEN})`")
# A near-miss ref: `.md#ID` whose leading text is no recognised `docs/audits/` or `docs/impl-guides/`
# path, usually one elided with `…`. `_pattern_refs` rightly does not resolve it, but that silence reads
# as zero refs to a caller checking counts, so this names the cell.
UNREADABLE_REF_LIKE = re.compile(
    rf"(?P<lead>[^\s`]*\.md)#(?P<id>{FINDING_TOKEN}|{CARD_TOKEN})\b"
)
# A physical line that opens a new block rather than continuing the previous one. Antecedent scope is
# the *logical* line, since a `**Source:**` line worth abbreviating is long enough to soft-wrap (four
# committed guides wrap theirs). Fence and indented-code syntax is absent on purpose: the parser has
# decided which lines are code and `_drop_quoted` removed them before this runs, so recognising a fence
# here would be a second fence grammar.
BLOCK_OPENER = re.compile(
    r"^ {0,3}(?:[-*+][ \t]|\d{1,9}[.)][ \t]|#{1,6}(?:[ \t]|$)|>|\|)"
)
# A verification report's executable repair recommendation: a code span in its
# Handoff `Next` or its `## Recommendation` section. Only the exact argument
# shape `/start-impl {guide} {IMPL-n,IMPL-m} [{this report}]` is read; any other
# span is ignored rather than guessed about.
CODE_SPAN = re.compile(r"`([^`]+)`")
REPAIR_CARD_LIST = re.compile(rf"{CARD_TOKEN}(?:,{CARD_TOKEN})*")
RECOMMENDATION_HEADING = "## Recommendation"
# The only finding identity that may license reopening a `verified` card, and
# the residue test that separates a cell naming a card from prose mentioning it.
DOWNGRADE_PREFIX = "IV-"
WORD_CHARACTER = re.compile(r"\w")
# Markup that hides or negates an ID without deleting its characters: an HTML
# comment renders invisibly and a strikethrough renders crossed out. Neither
# is a live reference, so both are removed — marker and content together —
# before a cell is read for naming or for residue.
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
# A delimiter is exactly two tildes. Longer runs are other Markdown syntax (the `~~~` fence literal our
# guides discuss), and a two-character slice of one could pair unrelated code examples across a document
# and erase live rows. The lookarounds keep the multi-line span.
STRIKETHROUGH = re.compile(r"(?<!~)~~(?!~).*?(?<!~)~~(?!~)", re.DOTALL)
# Every heading this module parses for identity. `_swallowed_lifecycle` reads
# the set to tell a report whose content a fence ate from a document that
# simply is not a report; `_finding_sections` reads the pattern.
FINDINGS_HEADING = re.compile(r"## Findings(?: \(.*\))?")
LIFECYCLE_HEADINGS = frozenset(
    {
        "## Handoff",
        "## Card results",
        "## Card verification",
        "## Finding projection",
        DECISION_HEADING,
        "## Expected effects",
    }
)


@dataclass(frozen=True)
class Card:
    key: str
    sources: tuple[str, ...]


@dataclass
class Artifact:
    path: str
    handoff: dict[str, str] = field(default_factory=dict)
    triage: list[list[tuple[str, ...]]] = field(default_factory=list)
    # Agreed and disputed rows, and whether a second model read them at all.
    second_reading: tuple[set[str], set[str], bool] | None = None
    scope_open_refs: set[str] = field(default_factory=set)
    findings: list[str] = field(default_factory=list)
    finding_carries: dict[str, str] = field(default_factory=dict)
    finding_subjects: dict[str, tuple[str, ...]] = field(default_factory=dict)
    carried_ivs: dict[str, frozenset[str]] = field(default_factory=dict)
    # `## Resolved prior IVs`: a prior card-bound IV this repair verification
    # closes by freshly verifying every card it names (ref -> those cards).
    resolved_ivs: dict[str, frozenset[str]] = field(default_factory=dict)
    previous_verification: str | None = None
    # The committed verification report this one restates with only its
    # `Source reports` corrected (`source_reports_restatement`); its rows keep
    # that report's identity. Cleared by `analyze` unless the bytes prove it.
    restates: str | None = None
    downgrade_refs: set[str] = field(default_factory=set)
    cards: list[Card] = field(default_factory=list)
    projections: list[str] = field(default_factory=list)
    severities: dict[str, str] = field(default_factory=dict)
    decisions: list[str] = field(default_factory=list)
    discharges: dict[str, tuple[str, ...]] = field(default_factory=dict)
    landed: dict[str, str] = field(default_factory=dict)
    # Each rejected ref -> whether `Confirmed by` quotes the operator with a date.
    rejected: dict[str, bool] = field(default_factory=dict)
    # Each narrowed ref -> the operator's words, what is done and what stays.
    narrowed: dict[str, tuple[str, str, str]] = field(default_factory=dict)
    effects: list[str] = field(default_factory=list)
    # Every expected-effects row the reader splits into more than four cells,
    # as ref -> count. Carried rather than raised: `guard_changes` is the only
    # caller that knows which artifacts are still editable.
    effect_row_cells: dict[str, int] = field(default_factory=dict)
    results: dict[str, str] = field(default_factory=dict)
    verifications: dict[str, str] = field(default_factory=dict)
    # Every strictly shaped `/start-impl` repair span of a verification report,
    # as (where, named card IDs). Carried rather than raised, for the reason
    # `effect_row_cells` is: only a caller that knows which reports are still
    # editable may refuse on it (`repair_invocation_refusals`).
    repair_invocations: list[tuple[str, tuple[str, ...]]] = field(default_factory=list)
    # ``None`` means this is a legacy/minimal artifact without the full
    # implementation Summary contract.  A present Summary declares the exact
    # attempted-card set, including an explicit empty set.
    attempted_card_subset: set[str] | None = None
    # The declaration's own field problems, carried rather than raised for the
    # reason `effect_row_cells` is: the contract binds only a report that is not
    # committed history (active at HEAD), and only a caller that knows which —
    # `_attempted_card_set_errors`'s readers, enumerated on
    # `effective_attempted_cards` — may refuse on them.
    attempted_card_subset_errors: list[str] = field(default_factory=list)
    not_read_recovery: bool = False
    errors: list[str] = field(default_factory=list)

    @property
    def active(self) -> bool:
        return set(self.handoff) == HANDOFF_FIELDS

    @property
    def ref_path(self) -> str:
        """The path every ref to this artifact resolves to, under either root."""

        return _canonical_artifact_path(self.path)


def _canonical_artifact_path(path: str) -> str:
    """The identity of a lifecycle path, folding the toolkit root onto the bare one.

    Identity only. Nothing here reaches a subprocess, a pathspec or the
    filesystem: those all take the real path, because that is where the file
    actually is. The fold is what makes a citation resolve under either root
    without rewriting a single committed byte — `docs/audits/x.md#OP-01` and
    `docs/plumbrule/audits/x.md#OP-01` are the same finding, and a repository
    carrying both roots names each of its artifacts exactly once.

    Only the two artifact kinds fold. `docs/plumbrule/README.md` is not a
    lifecycle path and must not become `docs/README.md`, which is a real file
    in many projects.
    """

    if not path.startswith(TOOLKIT_ROOT):
        return path
    remainder = path[len(TOOLKIT_ROOT) :]
    if remainder.startswith(tuple(f"{kind}/" for kind in ARTIFACT_KINDS)):
        return f"docs/{remainder}"
    return path


class Compared(NamedTuple):
    """The three quantities a base comparison has, kept apart.

    One number (`reachable`, artifacts Git can see *or* reported changed) fed both the non-vacuity rule
    and the success line; on a healthy tree it measured Git visibility, so a clean tree printed
    `compared 620 of 620 artifacts` while the loop visited zero (`IV-12`). `visited` is what
    `_silent_downgrades` and the immutability loop walked (`changed & current`), `git_visible` what was in
    scope and tracked (`tracked & current`), `discovered` what `_discover` found. The rule reads the union
    of the first two against the third, and the line reports each.
    """

    visited: int
    git_visible: int
    discovered: int


@dataclass
class Analysis:
    artifacts: list[Artifact]
    errors: list[str]
    # What the base comparison visited, what it could see, and how many
    # artifacts exist. `None` until `guard_changes` runs, and that is a fourth
    # state rather than a zero: a run with no base skipped the comparison
    # entirely, which is what the success line must say instead of implying a
    # clean one.
    compared: Compared | None = None
    finding_aliases: dict[str, str] = field(default_factory=dict)
    # Canonical finding -> the repair verification whose `## Resolved prior
    # IVs` row admitted its closure (`resolved_iv_closures`).
    resolved_findings: dict[str, str] = field(default_factory=dict)

    def canonical_finding(self, ref: str) -> str:
        ref = _canonical_artifact_path(ref)
        return self.finding_aliases.get(ref, ref)

    @property
    def findings(self) -> set[str]:
        return {
            self.canonical_finding(f"{artifact.ref_path}#{finding}")
            for artifact in self.artifacts
            if artifact.active
            for finding in artifact.findings
        }

    @property
    def cards(self) -> dict[str, Card]:
        return {
            card.key: Card(
                card.key, tuple(self.canonical_finding(ref) for ref in card.sources)
            )
            for artifact in self.artifacts
            if artifact.active
            for card in artifact.cards
        }

    @property
    def decided(self) -> set[str]:
        return {
            self.canonical_finding(ref)
            for artifact in self.artifacts
            if artifact.active
            for ref in artifact.decisions
            if ref not in artifact.narrowed
        }

    @property
    def narrowings(self) -> dict[str, Narrowing]:
        return {
            self.canonical_finding(ref): narrowing
            for ref, narrowing in narrowings(self.artifacts).items()
        }


class GateId(StrEnum):
    """Closed, code-owned gate identities emitted by the staged planner.

    They are deliberately identities rather than commands. Only
    ``tools/lifecycle_gate_dispatch.py`` turns them into argv; Markdown never
    crosses that boundary.
    """

    LOSSLESS = "lossless"
    FINDING_READER = "markdown-finding-reader"
    FALSIFIABILITY_READER = "markdown-falsifiability-reader"
    GOAL_READER = "markdown-goal-reader"
    LIGHTWEIGHT_READER = "markdown-lightweight-reader"
    REPORT_READER = "markdown-report-reader"
    REVIEW_CYCLE_READER = "markdown-review-cycle-reader"
    RUNTIME_READER = "markdown-runtime-reader"
    PYTHON_INTEGRATION = "python-integration"
    SHELL_INTEGRATION = "shell-integration"
    NODE_INTEGRATION = "node-integration"


class StagedRole(StrEnum):
    SOURCE = "source"
    GUIDE_PACKAGE = "guide-goal-plan"
    IMPLEMENTATION = "implementation"
    VERIFICATION = "verification"
    OUTCOME_DECISION_MERGE = "outcome-decision-merge"
    DOCUMENTATION = "documentation"
    RETAINED_EVIDENCE = "retained-evidence"
    EXECUTABLE = "executable"
    UNKNOWN = "unknown"
    AMBIGUOUS = "ambiguous"


@dataclass(frozen=True)
class StagedPathEvidence:
    path: str
    change: str
    role: StagedRole
    parse_shape: str
    reason: str
    blob: str = ""


@dataclass(frozen=True)
class StagedGatePlan:
    """One stateless reading of the current index and worktree boundary."""

    disposition: str
    gates: tuple[GateId, ...]
    evidence: tuple[StagedPathEvidence, ...]
    reasons: tuple[str, ...] = ()

    @property
    def executable(self) -> bool:
        return self.disposition != "refused" and not self.reasons


_MARKDOWN_FULL = (
    GateId.LOSSLESS,
    GateId.FINDING_READER,
    GateId.FALSIFIABILITY_READER,
    GateId.GOAL_READER,
    GateId.LIGHTWEIGHT_READER,
    GateId.REPORT_READER,
    GateId.REVIEW_CYCLE_READER,
    GateId.RUNTIME_READER,
)
_EXECUTABLE_FULL = (
    GateId.LOSSLESS,
    GateId.PYTHON_INTEGRATION,
    GateId.SHELL_INTEGRATION,
    GateId.NODE_INTEGRATION,
)
_ROLE_GATES: Mapping[StagedRole, tuple[GateId, ...]] = {
    StagedRole.SOURCE: (
        GateId.LOSSLESS,
        GateId.FINDING_READER,
        GateId.LIGHTWEIGHT_READER,
        GateId.REPORT_READER,
    ),
    StagedRole.GUIDE_PACKAGE: (
        GateId.LOSSLESS,
        GateId.FINDING_READER,
        GateId.FALSIFIABILITY_READER,
        GateId.GOAL_READER,
        GateId.LIGHTWEIGHT_READER,
        GateId.REPORT_READER,
        GateId.REVIEW_CYCLE_READER,
        GateId.RUNTIME_READER,
    ),
    # The goal reader's sweep reads every report path (OP-01 of
    # `…-1616-verifier-gate-reuse-effect.md`), so a report role runs it too.
    StagedRole.IMPLEMENTATION: (
        GateId.LOSSLESS,
        GateId.FALSIFIABILITY_READER,
        GateId.FINDING_READER,
        GateId.GOAL_READER,
        GateId.LIGHTWEIGHT_READER,
        GateId.REPORT_READER,
        GateId.RUNTIME_READER,
    ),
    StagedRole.VERIFICATION: (
        GateId.LOSSLESS,
        GateId.FALSIFIABILITY_READER,
        GateId.FINDING_READER,
        GateId.GOAL_READER,
        GateId.LIGHTWEIGHT_READER,
        GateId.REPORT_READER,
        GateId.RUNTIME_READER,
    ),
    StagedRole.OUTCOME_DECISION_MERGE: (
        GateId.LOSSLESS,
        GateId.FINDING_READER,
        GateId.FALSIFIABILITY_READER,
        GateId.GOAL_READER,
        GateId.LIGHTWEIGHT_READER,
        GateId.REPORT_READER,
        GateId.REVIEW_CYCLE_READER,
    ),
    StagedRole.DOCUMENTATION: _MARKDOWN_FULL,
    StagedRole.RETAINED_EVIDENCE: _MARKDOWN_FULL,
    StagedRole.EXECUTABLE: _EXECUTABLE_FULL,
    StagedRole.UNKNOWN: _MARKDOWN_FULL + _EXECUTABLE_FULL[1:],
    StagedRole.AMBIGUOUS: _MARKDOWN_FULL,
}
_GATE_ORDER = tuple(GateId)


class MarkdownReaderRoute(StrEnum):
    """The one Markdown reader revision; the spelling is the CLI's and stays."""

    FULL_NO_CACHE_V2 = "full-no-cache-v2"


# The document is read by an implementation of CommonMark; nothing in this module parses Markdown
# structure. `_visible_lines` collected seven findings across four cycles, each a rule of ours reading a
# code block differently from a renderer, and no line rule supplies the missing container model, so the
# parser owns the question. `PRESET` is pinned by
# `test_the_parser_is_configured_as_the_commonmark_preset` against the library's own preset (`IV-07`), and
# `_BLOCK_ONLY` below is measured against it.
PRESET = "commonmark"
_COMMONMARK = MarkdownIt(PRESET)


def _disable_inline(parser: MarkdownIt) -> None:
    """Turn off the one core rule nothing in this module reads the output of.

    `inline` walks every `inline` token the block pass produced and tokenizes
    its emphasis runs, backtick spans and links into children. `_read_markdown`
    opens none of them: it reads the `map` of the `QUOTED_BLOCKS` tokens and
    `StateBlock`'s line marks, and the block pass has already fixed both by the
    time this rule runs. Measured over the tracked corpus (`CR-08`), the
    discarded half is about half the parse time — paid ~3.5× per artifact, at
    every lifecycle step.

    It takes the parser rather than building one so that the two instances this
    module holds are constructed by the same expression on the same preset, and
    this single named call is the whole of the difference between them.
    `_COMMONMARK` is never passed here: it *is* the preset, pinned as such.
    """
    parser.core.ruler.disable("inline")


# The reader's own parser: a second instance, because disabling a rule on the shared `_COMMONMARK` would
# redden the assertion pinning it to the library's `commonmark`.
# `test_both_parsers_read_every_tracked_document_identically` compares both instances' whole
# `_read_markdown` result over every tracked `*.md`.
_BLOCK_ONLY = MarkdownIt(PRESET)
_disable_inline(_BLOCK_ONLY)

_MARKDOWN_READER_ROUTE = MarkdownReaderRoute.FULL_NO_CACHE_V2


# The block types whose contents CommonMark does **not** parse as Markdown, so no line inside one can
# carry lifecycle identity. The names are the parser's list of such types.
#
# The set once read "the two block types shown as code", false in a reachable way (`IV-02`): an
# `html_block` opening `<pre`, `<script`, `<style`, `<textarea` or `<!--` renders preformatted or
# invisibly, so a `## Card verification` table inside an HTML comment was visible to the guard while the
# renderer emitted no `<h2>`.
#
# **Not inverted, by decision**: deriving quoted-ness from the renderer would mean rendering every document
# twice and mapping HTML back to source lines, a rule of ours about HTML instead of Markdown. Two sweeps
# over every tracked `*.md` hold the set from both sides: a renderer differential fails when a missing type
# leaves quoted text live, and `test_no_line_a_reader_is_shown_is_quoted` fails when a listed type swallows
# a line the parser handed to an `inline` token. `code_block` is the 4-column indented block the retired
# scanner did not model; `html_block` moves 25 lines live to quoted in 4 files, all single-line
# `<!-- start-impl-record-evidence: … -->` markers, and no artifact's parse changes.
QUOTED_BLOCKS = frozenset({"fence", "code_block", "html_block"})
# `_read_markdown`'s second result: line index → first line of the block that
# quotes it.
Quoted = Mapping[int, int]


def _read_markdown(
    content: str, inline_blocks: list[tuple[int, int]] | None = None
) -> tuple[list[str], dict[int, int]]:
    """Split a document into lines and say which of them a reader sees as code.
    Uses markdown-it's line map and quote tokens for absolute document ranges; optional inline ranges come from the same parse."""
    parser = _BLOCK_ONLY
    state = StateCore(content, parser, {})
    _BLOCK_ONLY.core.process(state)
    block = StateBlock(state.src, parser, state.env, [])
    lines = [
        state.src[block.bMarks[index] : block.eMarks[index]]
        for index in range(block.lineMax)
    ]
    quoted: dict[int, int] = {}
    for token in state.tokens:
        if (
            inline_blocks is not None
            and token.type == "inline"
            and token.map is not None
        ):
            inline_blocks.append((token.map[0], token.map[1]))
        if token.type not in QUOTED_BLOCKS or token.map is None:
            continue
        start, end = token.map
        for index in range(start, min(end, len(lines))):
            quoted.setdefault(index, start)
    return lines, quoted


def _mask_reader_invisible(match: re.Match[str]) -> str:
    """Blank one reader-invisible span without moving a later source line."""
    return "".join("\n" if character == "\n" else " " for character in match.group())


def _reader_visible(content: str) -> tuple[list[str], list[str], dict[int, int]]:
    """One reader-facing representation for every identity-producing parser.

    CommonMark still owns block structure: `_read_markdown` decides which lines belong to fences, indented
    code and HTML blocks and supplies inline-token ranges from that pass. A backtick run opens a code span
    only when not escaped by an odd run of backslashes and closed by the next run of the same length inside
    that inline block; inside a span backslashes are literal and HTML comments and strikethrough stay
    literal. This step masks only HTML comments and strikethrough outside code spans, replacing every
    non-newline character with a space, and joins and splits only on the `\n` boundaries `StateBlock`
    produced, so source-line positions are preserved (an equality assertion makes that part of the contract).

    Every parser below receives this same `visible` line array, so a hidden ref cannot mint or close state
    through a table parser while the visible ref beside it remains, and `_naming_mentions` reuses it instead
    of keeping a second masking rule.
    """
    source, visible, quoted = _cached_reader_visible(content)
    # Report preflight restores fenced output in its visible lines.
    raw = source.copy()
    return raw, raw if source is visible else visible.copy(), quoted.copy()


# A map of the whole corpus was measured and deleted: -5.3% CPU for +174% peak RSS.
# Repeated reads of one text cluster together, so the last few texts are enough.
@lru_cache(maxsize=16)
def _cached_reader_visible(content: str) -> tuple[list[str], list[str], dict[int, int]]:
    needs_inline_mask = "<!--" in content or "~~" in content
    inline_blocks: list[tuple[int, int]] | None = [] if needs_inline_mask else None
    source, quoted = _read_markdown(content, inline_blocks)
    if not source:
        return source, source, quoted
    # Remove quoted bytes from the inline-mask subject before looking for
    # `~~`: a tilde fence is block syntax, not a strikethrough delimiter. The
    # parser has already decided that boundary; this representation consumes
    # its answer rather than trying to recognise the fence again.
    subject = [
        " " * len(line) if index in quoted else line
        for index, line in enumerate(source)
    ]
    if not needs_inline_mask:
        return source, subject, quoted
    assert inline_blocks is not None
    masked = list("\n".join(subject))
    line_starts: list[int] = []
    offset = 0
    for line in subject:
        line_starts.append(offset)
        offset += len(line) + 1

    paragraphs: list[tuple[int, int]] = []
    for block_start, block_end in inline_blocks:
        paragraph_start: int | None = None
        for line_index in range(max(block_start, 0), min(block_end, len(source))):
            if line_index in quoted or not source[line_index].strip():
                if paragraph_start is not None:
                    paragraphs.append((paragraph_start, line_index))
                    paragraph_start = None
            elif paragraph_start is None:
                paragraph_start = line_index
        if paragraph_start is not None:
            paragraphs.append((paragraph_start, min(block_end, len(source))))

    for paragraph_start, paragraph_end in paragraphs:
        paragraph = "\n".join(subject[paragraph_start:paragraph_end])
        if "<!--" not in paragraph and "~~" not in paragraph:
            continue
        paragraph_offset = line_starts[paragraph_start]
        code_spans: list[tuple[int, int]] = []
        comment_matches: list[re.Match[str]] = []
        position = 0
        while position < len(paragraph):
            if paragraph[position] == "`":
                backslash_start = position
                while backslash_start > 0 and paragraph[backslash_start - 1] == "\\":
                    backslash_start -= 1
                if (position - backslash_start) % 2:
                    position += 1
                    continue
                run_end = position
                while run_end < len(paragraph) and paragraph[run_end] == "`":
                    run_end += 1
                run_length = run_end - position
                candidate = run_end
                closing_end: int | None = None
                while candidate < len(paragraph):
                    if paragraph[candidate] != "`":
                        candidate += 1
                        continue
                    candidate_end = candidate
                    while (
                        candidate_end < len(paragraph)
                        and paragraph[candidate_end] == "`"
                    ):
                        candidate_end += 1
                    if candidate_end - candidate == run_length:
                        closing_end = candidate_end
                        break
                    candidate = candidate_end
                if closing_end is not None:
                    code_spans.append((position, closing_end))
                    position = closing_end
                else:
                    position = run_end
                continue

            if paragraph.startswith("<!--", position):
                match = HTML_COMMENT.match(paragraph, position)
                if match is not None:
                    comment_matches.append(match)
                    position = match.end()
                else:
                    position += 4
                continue
            position += 1

        strike_subject = list(paragraph)
        for start, end in code_spans:
            for index in range(start, end):
                if strike_subject[index] != "\n":
                    strike_subject[index] = " "

        for match in comment_matches:
            start, end = match.span()
            replacement = list(_mask_reader_invisible(match))
            masked[paragraph_offset + start : paragraph_offset + end] = replacement
            strike_subject[start:end] = replacement

        for match in STRIKETHROUGH.finditer("".join(strike_subject)):
            start, end = match.span()
            masked[paragraph_offset + start : paragraph_offset + end] = list(
                _mask_reader_invisible(match)
            )

    visible = "".join(masked).split("\n")
    assert len(visible) == len(source)
    return source, visible, quoted


def _drop_quoted(lines: list[str], quoted: Quoted) -> list[str]:
    """Keep only the lines a reader is shown as content: quoted text has no identity.

    A document quoting a `## Card verification` table inside a code block would
    otherwise close a real card silently, and quoted findings or Handoff blocks
    would mint identity their author never emitted. Which lines those are is
    `_read_markdown`'s answer, not this function's.
    """
    return [line for index, line in enumerate(lines) if index not in quoted]


def _visible_lines(content: str) -> list[str]:
    """`_drop_quoted` over a document, for a caller that holds one.

    It takes **content**, with no line-list entry point beside it: the retired signature rejoined an
    already-split list with `"\\n"`, and since `str.splitlines()` discards the separator it broke on, each of
    the eight breaks CommonMark does not recognise came back as a real newline (`IV-01`, measured 8 for 8).
    The `CR-05` documented-template gate read that second line model and counted five U+2028-joined Handoff
    bullets as five fields while the parser read one. The parser owns the split at every entry point.
    """
    _source, visible, quoted = _reader_visible(content)
    return _drop_quoted(visible, quoted)


def _is_lifecycle_heading(line: str) -> bool:
    return line in LIFECYCLE_HEADINGS or bool(FINDINGS_HEADING.fullmatch(line))


def _raw_section(lines: list[str], start: int) -> range:
    """The body lines of the heading at `start`, in the **raw** line array.

    Deliberately not `_section`: that one reads the reader-visible array with
    quoted lines already dropped, so a quoted heading is invisible to it and a
    swallowed section would appear to run on into the next live one. Here every
    `## ` line ends the section whether it is quoted or live, because a
    quotation's own content belongs to the quotation and not to the section
    above it.
    """
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("## ")
        ),
        len(lines),
    )
    return range(start + 1, end)


# The half of every refusal that explains the Markdown, shared by all three
# arms so the grammar is stated once and cannot drift between them.
_FENCE_GRAMMAR_ADVICE = (
    "A line of three or more backticks or tildes, indented at most "
    "three columns, opens a fenced code block that runs to a matching closer "
    "or to the end of the file — and the closer belongs to the same "
    "container, so a marker at column 0 does not close a fence opened inside "
    "a list item. Move the real lifecycle sections outside that block, or "
    "stop that line from opening one"
)


def _swallowed_lifecycle(lines: list[str], quoted: Quoted) -> str:
    """Refuse a document that looks like a report and parses to less than it says.

    A prose line beginning with a bare backtick run really does open a fence
    and really does swallow the rest of the file. That is the correct reading —
    a renderer shows the same thing and the document is genuinely malformed
    Markdown. What is not acceptable is the **silence**: the artifact goes
    inactive, its findings never enter the graph, `open` reports nothing and
    `check` exits 0, so the author sees a green run for a report that lost
    every row it wrote (`IV-06`, `IV-13`, and `CR-05`'s class reached by a
    different route).

    Three arms, and the second and third exist because the first was measured
    to be narrower than the silence it was written to end (`IV-03`, `IV-04`).

    1. **Nothing live.** The raw text carries at least one lifecycle heading
       and the parsed text carries none. A document that is simply not a report
       — a README, a note, prose with no lifecycle heading anywhere — has no
       difference and stays silent.
    2. **Headings live, content gone.** Every live lifecycle heading's section
       body is quoted or empty. `IV-04`'s measured shape is a bare fence on the
       line after `## Findings`: the heading survives, every row and the whole
       `## Handoff` do not, and the artifact is INACTIVE — so `analyze`
       suppresses `artifact.errors`, `_validate_scope` never runs, and
       `guard_changes`'s Handoff guard needs a surviving row the fence removed.
       This is the recommendation's own wording, `{live lifecycle headings that
       still carry their section content} == {}`, and it is why the arm reads
       *every* live heading rather than any one of them.
    3. **A section swallowed with the tail of the file.** A lifecycle heading
       that is quoted, never appears live, and has no live non-blank line after
       it anywhere. `IV-03`'s measured shape is `## Expected effects` inside an
       unclosed fence below a live `## Findings`/`## Handoff`: `check` output is
       byte-identical to the healthy control while the entire falsifiable half
       of the report is deleted, because `_parse_effects` returns early on a
       missing heading and `effects` is deliberately outside `_validate_scope`'s
       role precedence.

    **The third arm is deliberately not the recommendation's literal
    heading-set difference**, and the reason is measured rather than argued. A
    strict superset of `{raw lifecycle headings}` over `{live lifecycle
    headings}` refuses exactly one tracked file in this repository, and it is
    not a report: `references/review-lifecycle.md` quotes `## Card results` and
    `## Card verification` as templates it never carries live. What separates
    that file from a swallowed report is not which headings are quoted but
    whether the quotation gave the document back — its fences close and live
    content follows them, while a runaway fence ends the file. So the arm keys
    on the surviving tail, which is the reader-visible statement of the same
    thing and owns no fence grammar of its own.

    **Scope is load-bearing, not incidental.** Measured over 715 tracked
    `*.md` at `8847c12`: 0 of the discoverable artifacts are refused by any
    arm, 15 `SKILL.md` files are refused by the first, and arms two and three
    add nothing on this corpus. Those fifteen document a report template inside
    a fence and, being skills rather than reports, carry no live lifecycle
    heading of their own. What keeps them safe is that `_discover` reaches only
    `docs/audits/` and `docs/impl-guides/`; a template is checked when it is
    *materialised* into a report, where its content is live. Widening this
    predicate beyond discovered artifacts would stop the toolkit on fifteen of
    its own files.
    """
    headings = [
        (index, line) for index, line in enumerate(lines) if _is_lifecycle_heading(line)
    ]
    live = [(index, line) for index, line in headings if index not in quoted]
    swallowed = [(index, line) for index, line in headings if index in quoted]
    # Naming a *fence* is a fact: every lifecycle heading is column-anchored and every line of an indented
    # code block carries four or more columns of indentation, so that block can never contain one. Measured
    # over 447 tracked `*.md`: 43 quoted lifecycle headings, all in a fence.
    if not live:
        if not swallowed:
            return ""
        index, heading = swallowed[0]
        opener = quoted[index]
        return (
            f"lifecycle content is quoted, not live: {heading} sits inside the fence "
            f"opened on line {opener + 1} by {lines[opener].strip()!r}, and no "
            "lifecycle heading survives outside it, so this file emits and closes "
            f"nothing. {_FENCE_GRAMMAR_ADVICE}"
        )

    starved: list[tuple[int, str, int]] = []
    for index, heading in live:
        body = _raw_section(lines, index)
        quoted_body = [line for line in body if line in quoted]
        if quoted_body and not any(
            line not in quoted and lines[line].strip() for line in body
        ):
            starved.append((index, heading, quoted[quoted_body[0]]))
    if len(starved) == len(live):
        opener = min(entry[2] for entry in starved)
        names = ", ".join(sorted({entry[1] for entry in starved}))
        return (
            f"lifecycle content is quoted, not live: {names} survives outside the "
            f"fence opened on line {opener + 1} by {lines[opener].strip()!r} but its "
            "whole section body sits inside it, so every heading this file shows a "
            "reader is empty and it emits and closes nothing. "
            f"{_FENCE_GRAMMAR_ADVICE}"
        )

    live_names = {heading for _index, heading in live}
    for index, heading in swallowed:
        if heading in live_names:
            continue
        if any(
            line not in quoted and lines[line].strip()
            for line in range(index + 1, len(lines))
        ):
            continue
        opener = quoted[index]
        surviving = ", ".join(sorted(live_names))
        return (
            f"lifecycle content is quoted, not live: {heading} sits inside the fence "
            f"opened on line {opener + 1} by {lines[opener].strip()!r} and nothing "
            f"live follows it, so that section is gone while {surviving} still reads "
            f"as live and the file looks healthy. {_FENCE_GRAMMAR_ADVICE}"
        )
    return ""


def _section(lines: list[str], heading: str) -> list[str]:
    start = next((i for i, line in enumerate(lines) if line == heading), None)
    if start is None:
        return []
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    return lines[start + 1 : end]


SUPERSEDED_HEADING = "## Superseded report"
_SUPERSEDES = re.compile(r"This report supersedes `([^`\n]+)`")
# The field's one line, as the template's bullet or a bare field line.
_SOURCE_REPORTS_LINE = re.compile(
    r"(?m)^(?P<lead>(?:- )?\*\*Source reports:\*\* )(?P<value>[^\n]*)$"
)


def restate_source_reports(old: str, old_path: str, value: str) -> str | None:
    """``old`` restated with only its `Source reports` value set to ``value``.

    The one change a committed verification report admits (pragmatic v159
    CR-02): its single `Source reports` line, plus a closing
    `## Superseded report` section naming ``old_path``. None when ``old`` has no
    single such line, already supersedes a report, or already holds ``value``.
    """
    lines = list(_SOURCE_REPORTS_LINE.finditer(old))
    if (
        len(lines) != 1
        or lines[0]["value"] == value
        or re.search(rf"(?m)^{SUPERSEDED_HEADING}$", old) is not None
    ):
        return None
    return (
        old[: lines[0].start("value")] + value + old[lines[0].end("value") :]
    ).rstrip("\n") + (
        f"\n\n{SUPERSEDED_HEADING}\n\nThis report supersedes `{old_path}` for the "
        "same delivery round and attempted card subset. It corrects only its "
        "`Source reports` to the value resume reads for its guide; every verdict, "
        "finding and admission it records is unchanged.\n"
    )


def source_reports_restatement(old: str, new: str, old_path: str) -> bool:
    """``new`` is ``old`` restated by `restate_source_reports`, byte for byte."""
    found = list(_SOURCE_REPORTS_LINE.finditer(new))
    return len(found) == 1 and new == restate_source_reports(
        old, old_path, found[0]["value"]
    )


def _parse_restatement(lines: list[str], artifact: Artifact) -> None:
    """A verification report naming the one verification it supersedes restates it."""
    if "## Card verification" not in lines:
        return
    claims = _SUPERSEDES.findall("\n".join(_section(lines, SUPERSEDED_HEADING)))
    roles = (
        re.findall(r"-(impl-guide|impl-report|verify-report)(?=-)", claims[0])
        if len(claims) == 1
        else []
    )
    if roles[-1:] == ["verify-report"]:
        artifact.restates = _canonical_artifact_path(claims[0])


def _finding_sections(lines: list[str]) -> list[str]:
    collected: list[str] = []
    for index, line in enumerate(lines):
        if not FINDINGS_HEADING.fullmatch(line):
            continue
        end = next(
            (i for i in range(index + 1, len(lines)) if lines[i].startswith("## ")),
            len(lines),
        )
        collected.extend(lines[index + 1 : end])
    return collected


def _cells(line: str) -> list[str]:
    if not line.lstrip().startswith("|"):
        return []
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


_READING_LINE = re.compile(
    r"\*\*Second reading:\*\* ([^\s;<{][^;<{]*); agrees: ([^;]+); repair: ([^;]+)"
)
_READING_LIST = re.compile(
    r"none|`?(?:[^\s,;`]+#)?[A-Z]+-\d+`?(?:, `?(?:[^\s,;`]+#)?[A-Z]+-\d+`?)*"
)


def _parse_triage(lines: list[str], artifact: Artifact) -> None:
    notes = _section(lines, "## Triage notes")
    for index, line in enumerate(notes[:-1]):
        if (
            _cells(line)[:2] == ["Finding", "Basket"]
            and not (index and notes[index - 1].startswith("|"))
            and re.fullmatch(r"\|[-:| ]+\|\s*", notes[index + 1])
        ):
            cells = takewhile(
                lambda row: len(row) >= 2, map(_cells, notes[index + 2 :])
            )
            artifact.triage.append([*map(tuple, cells)])
    said = [line for line in notes if "**Second reading:**" in line]
    match = _READING_LINE.fullmatch(said[0]) if len(said) == 1 else None
    if match and all(_READING_LIST.fullmatch(named) for named in match.groups()[1:]):
        agreed, disputed = (
            {*named.replace("`", "").split(", ")} - {"none"}
            for named in match.groups()[1:]
        )
        by_model = not re.match(r"[\W_]*(?:no|none)\b", match[1].casefold())
        artifact.second_reading = agreed, disputed, by_model


@dataclass(frozen=True)
class _Ref:
    """One matched ref: where it sits, what it names, and its antecedent path.

    `path` is `None` for a `PLAIN_REF`, which resolves nothing for an
    abbreviated ref even though it is itself a ref.
    """

    start: int
    end: int
    refs: tuple[str, ...]
    path: str | None


@dataclass(frozen=True)
class _RefScan:
    refs: tuple[str, ...]
    masked: str
    problems: tuple[str, ...]
    # Every resolved ref in reading order with repeats kept. `refs` is
    # deduplicated, so a rule about repetition — the attempted-card field's —
    # reads this instead of a count `refs` can never show.
    occurrences: tuple[str, ...] = ()


def _logical_lines(text: str) -> tuple[list[int], list[int]]:
    """Physical-line start offsets, and the logical line each one belongs to.

    A soft-wrapped paragraph is one logical line, because that is what a
    reader sees. `BLOCK_OPENER` and a blank line are the only two things that
    start a new one, so a table row, a bullet, a heading and a quote each keep
    their own scope while a wrapped `**Source:**` line stays whole.
    """
    starts: list[int] = []
    logical: list[int] = []
    offset = 0
    index = -1
    previous_blank = True
    for line in text.split("\n"):
        starts.append(offset)
        if not line.strip():
            index += 1
            previous_blank = True
        else:
            if previous_blank or BLOCK_OPENER.match(line):
                index += 1
            previous_blank = False
        logical.append(index)
        offset += len(line) + 1
    return starts, logical


def _pattern_refs(text: str) -> list[_Ref]:
    """Every full ref, most specific pattern first, without double-counting one.

    Overlap is resolved by span rather than by rewriting the subject between
    passes: a `PLAIN_REF` match sitting inside an already-accepted backticked
    span is the same ref, not a second one.
    """
    found: list[_Ref] = []
    taken: list[tuple[int, int]] = []
    for pattern in (GROUPED_REF, BACKTICK_REF, PLAIN_REF):
        for match in pattern.finditer(text):
            start, end = match.span()
            if any(start < other_end and other < end for other, other_end in taken):
                continue
            path = _canonical_artifact_path(match.group("path"))
            if pattern is GROUPED_REF:
                ids = [item.strip() for item in match.group("ids").split(",")]
                refs = tuple(
                    f"{path}#{item}"
                    for item in ids
                    if FINDING_ID.fullmatch(item) or CARD_ID.fullmatch(item)
                )
            else:
                refs = (f"{path}#{match.group('id')}",)
            found.append(_Ref(start, end, refs, None if pattern is PLAIN_REF else path))
            taken.append((start, end))
    return found


def _blank_spans(text: str, spans: list[tuple[int, int]]) -> str:
    """Blank exactly the matched characters, keeping every other offset put.

    Masking used to run `str.replace`, which has no span: a resolvable
    `` `#OP-02` `` on a `**Source:**` line erased a genuinely bare `#OP-02`
    five lines below it too, and `_bare_ids` lost the second one silently.
    Newlines survive so a caller reading lines still reads the same lines.
    """
    if not spans:
        return text
    characters = list(text)
    for start, end in spans:
        for index in range(start, end):
            if characters[index] != "\n":
                characters[index] = " "
    return "".join(characters)


def _scan_refs(text: str, *, continuations: bool = True) -> _RefScan:
    """Resolve every ref in `text`, including abbreviated ones, with spans.

    An abbreviated `` `#CR-02` `` takes the path of the full ref before it on
    its own logical line. Zero antecedents resolves nothing and leaves the
    token a bare ID, which every existing named refusal still catches; two
    different paths is a refusal rather than a guess, reported through
    `problems` so only `_parse_cards` and `_validate_scope` surface it and the
    row parsers do not double-report the same cell.

    `continuations=False` is the naming-cell reading. A card ID is unique only
    within its guide, so `_silent_downgrades` refuses a bare ID in a report
    whose downgrades span more than one guide; an abbreviation is that same
    shorthand and inherits that refusal rather than quietly escaping it.
    """
    matches = _pattern_refs(text)
    refs: list[str] = [ref for match in matches for ref in match.refs]
    spans = [(match.start, match.end) for match in matches]
    problems: list[str] = []
    if continuations:
        starts, logical = _logical_lines(text)
        for match in CONTINUATION_REF.finditer(text):
            start, end = match.span()
            if any(start < other_end and other < end for other, other_end in spans):
                continue
            line = logical[bisect.bisect_right(starts, start) - 1]
            paths = sorted(
                {
                    antecedent.path
                    for antecedent in matches
                    if antecedent.path is not None
                    and antecedent.start < start
                    and logical[bisect.bisect_right(starts, antecedent.start) - 1]
                    == line
                }
            )
            if len(paths) == 1:
                refs.append(f"{paths[0]}#{match.group('id')}")
                spans.append((start, end))
            elif paths:
                problems.append(
                    f"`#{match.group('id')}` abbreviates a ref, but {len(paths)} "
                    f"different report paths precede it on that line "
                    f"({', '.join(paths)}); name the exact `path#ID` ref"
                )
    for match in UNREADABLE_REF_LIKE.finditer(text):
        start, end = match.span()
        if any(start < other_end and other < end for other, other_end in spans):
            continue
        if match.group("lead").startswith(ARTIFACT_ROOTS):
            continue
        problems.append(
            f"`{match.group(0)}` names a path finding_guard cannot resolve — it "
            "does not start with `docs/audits/` or `docs/impl-guides/`; name "
            "the exact `path#ID` ref"
        )
    return _RefScan(
        tuple(dict.fromkeys(refs)),
        _blank_spans(text, spans),
        tuple(problems),
        tuple(refs),
    )


def _extract_refs(text: str, problems: list[str] | None = None) -> list[str]:
    scan = _scan_refs(text)
    if problems is not None:
        problems.extend(scan.problems)
    return list(scan.refs)


def _bare_ids(text: str) -> set[str]:
    return set(ANY_ID.findall(_masked_refs(text)))


def _masked_refs(text: str) -> str:
    return _scan_refs(text).masked


def _naming_mentions(cell: str) -> set[str]:
    """Refs and IDs a table cell *is*, not ones its prose merely contains.
    After hidden spans are removed, only refs, IDs and punctuation may name a card; prose mentions cannot reopen it."""
    stripped = cell.lstrip(" ")
    if (
        "\n" not in cell
        and "\r" not in cell
        and "\t" not in cell
        and "\x00" not in cell
        and "<!--" not in cell
        and "~~" not in cell
        and "<" not in cell
        and not cell.startswith("    ")
        and not stripped.startswith(("```", "~~~", ">", "-", "*", "+"))
        and not (stripped and stripped[0].isdigit())
    ):
        visible = cell
    else:
        _source, visible_lines, quoted = _reader_visible(cell)
        visible = "\n".join(_drop_quoted(visible_lines, quoted))
    scan = _scan_refs(visible, continuations=False)
    residue = ANY_ID.sub(" ", scan.masked)
    if WORD_CHARACTER.search(residue):
        return set()
    return set(scan.refs) | set(ANY_ID.findall(scan.masked))


def _parse_handoff(lines: list[str], artifact: Artifact) -> None:
    indexes = [i for i, line in enumerate(lines) if line == "## Handoff"]
    if not indexes:
        return
    block = lines[indexes[-1] + 1 :]
    for line in block:
        if line.startswith("## "):
            break
        match = HANDOFF_ITEM.match(line)
        if match:
            artifact.handoff[match.group(1)] = match.group(2)
    if artifact.handoff and set(artifact.handoff) != HANDOFF_FIELDS:
        missing = ", ".join(sorted(HANDOFF_FIELDS - set(artifact.handoff)))
        artifact.errors.append(f"incomplete Handoff; missing: {missing}")


def _parse_not_read_recovery(lines: list[str], artifact: Artifact) -> None:
    mode = re.compile(r"(?:- )?\*\*Mode:\*\* `?not-read-recovery`?")
    artifact.not_read_recovery = (
        any(map(mode.fullmatch, lines)) and "## Recovery evidence" in lines
    )


SCOPE_OPEN_MARKER = re.compile(
    r"\b(?:"
    r"(?:consciously|deliberately|intentionally)\s+(?:left|kept|remain(?:s)?|stay(?:s)?)\s+open"
    r"|(?:left|kept|remain(?:s)?|stay(?:s)?)\s+open"
    r"|(?:consciously|deliberately|intentionally)\s+open"
    r")\b",
    re.IGNORECASE,
)


def _scope_open_refs(lines: list[str], scope: str) -> set[str]:
    """Read explicitly open, scope-only finding refs without planning them.

    A guide may carry a source finding in Handoff Scope while stating in its
    own prose that the finding is consciously left open for a successor plan.
    That ref is context, not a card source: permitting it must not make the
    guide plan or close the finding. Only the marker phrases above qualify,
    and an unqualified bare ID is accepted only when it maps to one exact
    finding ref already present in Scope. A scope with no such statement keeps
    the ordinary exact-role mismatch error.
    """
    scope_refs = set(_extract_refs(scope))
    by_id: dict[str, set[str]] = defaultdict(set)
    for ref in scope_refs:
        _path, separator, finding_id = ref.rpartition("#")
        if separator and FINDING_ID.fullmatch(finding_id):
            by_id[finding_id].add(ref)

    allowed: set[str] = set()
    for line in lines:
        if not SCOPE_OPEN_MARKER.search(line):
            continue
        candidates = set(_extract_refs(line))
        for finding_id in _bare_ids(line):
            if len(by_id[finding_id]) == 1:
                candidates.update(by_id[finding_id])
        allowed.update(candidates & scope_refs)
    return allowed


def _parse_findings(lines: list[str], artifact: Artifact) -> None:
    """Collect finding rows plus the cards an `IV-nn` row actually names.

    Only a row whose first cell is a valid finding ID creates identity. Only an `IV-nn` row (the identity a
    reopening requires) feeds `downgrade_refs`, and only from a cell that *is* the card's ref or bare ID, in
    any column; a Problem cell mentioning the ID in a sentence, or a `CR-nn` row, no longer counts, because
    each licensed a silent reopening. Prose in `## Findings`, headers, separators and malformed rows create
    no identity.
    """
    severity_column: int | None = None
    columns: list[str] = []
    case_variants: set[str] = set()
    for line in _finding_sections(lines):
        cells = _cells(line)
        if not cells:
            continue
        if not FINDING_ID.fullmatch(cells[0]):
            if FINDING_ID_ANY_CASE.fullmatch(cells[0]):
                # Scoped to the row's own first cell, deliberately. Widening it
                # to the Handoff `Scope` or to any cell multiplies false-positive
                # surface with no measured benefit, and a false positive on an
                # already-committed, immutable report would refuse forever with
                # no legal repair.
                case_variants.add(cells[0])
            # A header row carries the severity column's position for the rows
            # beneath it. Read from the row's own header rather than a fixed
            # index: an `OP-nn` table heads it `Sev` at index 1 and an `IV-nn`
            # table heads it `Severity` at index 2, so a positional read returns
            # a finding type or an area name as a severity.
            heading = [cell.strip("* `").lower() for cell in cells]
            if heading[0] == "id":
                columns = heading
            if any(name in SEVERITY_HEADINGS for name in heading):
                severity_column = next(
                    index
                    for index, name in enumerate(heading)
                    if name in SEVERITY_HEADINGS
                )
            continue
        artifact.findings.append(cells[0])
        if severity_column is not None and severity_column < len(cells):
            # Carried verbatim and never ordered: `ℹ️ answered` is a real cell in
            # a committed report, and an ordering would have to decide silently
            # whether it sorts above or below `❌ crit.`. Mapping a vocabulary
            # onto the three-tier filter belongs to `references/severity-mapping.md`.
            artifact.severities[cells[0]] = cells[severity_column].strip("* `")
        if not cells[0].startswith(DOWNGRADE_PREFIX):
            continue
        for cell in cells[1:]:
            artifact.downgrade_refs.update(_naming_mentions(cell))
        row = dict(zip(columns, cells, strict=False))
        artifact.finding_subjects[cells[0]] = tuple(
            row.get(name, "") for name in ("type", "source", "location")
        )
        # Compatibility is an explicit identity declaration, not a search for a
        # similar sentence or an equal local number in another report.
        declarations = re.findall(
            r"(?i)\bcarried from\s+(`[^`]+\.md#IV-\d+`)", row.get("problem", "")
        )
        if declarations:
            refs = [ref for value in declarations for ref in _extract_refs(value)]
            if len(refs) != 1:
                artifact.errors.append(f"{cells[0]}: ambiguous carried IV identity")
            else:
                artifact.finding_carries[cells[0]] = refs[0]
    if case_variants:
        # Every offender, derived from the collected set — not a count and not
        # the first one. An author who fixes the row the message names and
        # re-runs must not meet a second message naming the next.
        offenders = sorted(case_variants)
        artifact.errors.append(
            "finding IDs are case-sensitive, so these first cells create no "
            f"identity and nothing else warns: {', '.join(offenders)}; write "
            f"{', '.join(offender.upper() for offender in offenders)}"
        )
    duplicates = sorted(
        finding
        for finding in set(artifact.findings)
        if artifact.findings.count(finding) > 1
    )
    if duplicates:
        artifact.errors.append(f"duplicate finding rows: {', '.join(duplicates)}")


def _parse_iv_carry(lines: list[str], artifact: Artifact) -> None:
    previous = [
        match[1].strip(" `")
        for line in lines
        if (
            match := re.fullmatch(
                r"- \*\*Previous verification-chain head:\*\*\s*(.+)", line
            )
        )
    ]
    if len(previous) == 1 and previous[0] != "none":
        artifact.previous_verification = _canonical_artifact_path(previous[0])
    for line in _section(lines, "## Carried target IVs"):
        cells = _cells(line)
        if not cells or cells[0].lower() == "finding" or set(cells[0]) <= {"-", ":"}:
            continue
        refs = _extract_refs(cells[0])
        cards = _extract_refs(cells[1]) if len(cells) == 2 else []
        holistic = len(cells) == 2 and cells[1].strip(" `") == "holistic"
        if (
            len(refs) != 1
            or not refs[0].rpartition("#")[2].startswith("IV-")
            or (not cards and not holistic)
            or any(not ref.rpartition("#")[2].startswith("IMPL-") for ref in cards)
            or refs[0] in artifact.carried_ivs
        ):
            artifact.errors.append(
                "Carried target IVs requires unique exact Finding | Card refs"
            )
            continue
        artifact.carried_ivs[refs[0]] = frozenset(cards)
    for line in _section(lines, "## Resolved prior IVs"):
        cells = _cells(line)
        if not cells or cells[0].lower() == "finding" or set(cells[0]) <= {"-", ":"}:
            continue
        refs = _extract_refs(cells[0])
        cards = _extract_refs(cells[1]) if len(cells) == 3 else []
        if (
            len(refs) != 1
            or not refs[0].rpartition("#")[2].startswith("IV-")
            or not cards
            or any(not ref.rpartition("#")[2].startswith("IMPL-") for ref in cards)
            or not cells[2].strip(" `")
            or refs[0] in artifact.resolved_ivs
        ):
            artifact.errors.append(
                "Resolved prior IVs requires unique exact Finding | Cards | Evidence rows"
            )
            continue
        artifact.resolved_ivs[refs[0]] = frozenset(cards)


def resolved_iv_closures(
    artifacts: Sequence[Artifact], aliases: Mapping[str, str]
) -> tuple[dict[str, str], list[str]]:
    """Admit each `## Resolved prior IVs` row, read from Markdown alone.

    A row closes a prior card-bound IV only when the ref is a finding of, or
    carried by, the report's exact `Previous verification-chain head`; its cards
    equal that IV's non-empty bound cards; each is `verified` in this report's
    own card results; and the ref is not also carried here. Returns the closed
    canonical refs with the report that resolved each, plus one error per
    refused row, which closes nothing.
    """
    reports = {artifact.ref_path: artifact for artifact in artifacts if artifact.active}
    closed: dict[str, str] = {}
    errors: list[str] = []
    for path, artifact in reports.items():
        predecessor = reports.get(artifact.previous_verification or "")
        for ref, cards in artifact.resolved_ivs.items():
            source_path, _, identifier = ref.rpartition("#")
            source = reports.get(source_path)
            if predecessor is None:
                bound = None
            elif ref in predecessor.carried_ivs:
                bound = predecessor.carried_ivs[ref]
            elif source is predecessor and identifier in predecessor.findings:
                bound = finding_target_cards(predecessor, identifier)
            else:
                bound = None
            failed = (
                "it is not a finding of, or carried by, the exact previous "
                "verification-chain head"
                if bound is None
                else "its cards must equal the IV's non-empty bound cards"
                if not bound or cards != bound
                else "it is also carried in Carried target IVs"
                if ref in artifact.carried_ivs
                else "every bound card must be verified in this report"
                if any(artifact.verifications.get(card) != "verified" for card in cards)
                else None
            )
            if failed is not None:
                errors.append(f"{path}: resolved prior IV {ref} refused: {failed}")
                continue
            closed[aliases.get(ref, ref)] = artifact.path
    return closed, errors


def finding_identity_aliases(
    artifacts: Sequence[Artifact],
) -> tuple[dict[str, str], list[str]]:
    """Reconcile explicit historical copies without removing their addressability.

    The exact predecessor, same verification guide and same typed row subject
    corroborate each declaration. Numbers and prose similarity confer no identity.
    No carry is closure evidence; downstream planning uses the original ref.
    """
    reports = {artifact.ref_path: artifact for artifact in artifacts if artifact.active}
    direct: dict[str, str] = {}
    errors: list[str] = []
    for path, artifact in reports.items():
        if artifact.restates in reports:
            # A proven restatement (`_prove_restatements`) repeats its
            # predecessor's rows byte for byte: each keeps that report's identity.
            direct.update(
                (f"{path}#{identifier}", f"{artifact.restates}#{identifier}")
                for identifier in artifact.findings
            )
        for identifier, parent in artifact.finding_carries.items():
            parent_path, _, parent_id = parent.rpartition("#")
            previous = reports.get(parent_path)
            subject = artifact.finding_subjects[identifier]
            if (
                previous is None
                or parent_id not in previous.findings
                or artifact.previous_verification != parent_path
                or not artifact.verifications
                or set(artifact.verifications) != set(previous.verifications)
                or not all(subject)
                or subject != previous.finding_subjects.get(parent_id)
            ):
                errors.append(
                    f"{path}#{identifier}: carried IV must name its exact predecessor's same card and subject"
                )
                continue
            direct[f"{path}#{identifier}"] = parent
    aliases: dict[str, str] = {}
    for ref in direct:
        seen: set[str] = set()
        current = ref
        while current in direct and current not in seen:
            seen.add(current)
            current = direct[current]
        if current in seen:
            errors.append(f"{ref}: cyclic carried IV identity")
        else:
            aliases[ref] = current
    for path, artifact in reports.items():
        for ref, cards in artifact.carried_ivs.items():
            source = reports.get(ref.rpartition("#")[0])
            predecessor = reports.get(artifact.previous_verification or "")
            inherited = set(predecessor.carried_ivs) if predecessor else set()
            if predecessor:
                inherited.update(
                    aliases.get(
                        f"{predecessor.ref_path}#{item}",
                        f"{predecessor.ref_path}#{item}",
                    )
                    for item in predecessor.finding_subjects
                )
            named = (
                finding_target_cards(source, ref.rpartition("#")[2])
                if source
                else frozenset()
            )
            if (
                source is None
                or ref.rpartition("#")[2] not in source.findings
                or ref in aliases
                or ref not in inherited
                or cards != named
                or (
                    not cards
                    and (
                        not finding_is_holistic(source, ref.rpartition("#")[2])
                        or predecessor is None
                        or set(artifact.verifications) != set(predecessor.verifications)
                    )
                )
                or not cards <= set(artifact.verifications)
            ):
                errors.append(
                    f"{path}: carried target IV must retain an original ref from the exact predecessor: {ref}"
                )
    return aliases, errors


def _prove_restatements(root: Path, artifacts: Sequence[Artifact]) -> list[str]:
    """Keep a verification's restatement claim only where its bytes prove it.

    The claimed report must be another active verification report, and the
    claimant its exact `restate_source_reports` restatement as both read here;
    anything else keeps the claimant's own identities and is refused.
    """
    reports = {artifact.ref_path: artifact for artifact in artifacts if artifact.active}
    errors: list[str] = []
    for artifact in artifacts:
        if artifact.restates is None or not artifact.active:
            continue
        previous = reports.get(artifact.restates)
        try:
            proven = (
                previous is not None
                and previous is not artifact
                and bool(previous.verifications)
                and source_reports_restatement(
                    (root / previous.path).read_text(encoding="utf-8"),
                    (root / artifact.path).read_text(encoding="utf-8"),
                    previous.path,
                )
            )
        except (OSError, UnicodeDecodeError):
            proven = False
        if not proven:
            errors.append(
                f"{artifact.path}: supersedes `{artifact.restates}` but is not its "
                "restatement with only `Source reports` corrected"
            )
            artifact.restates = None
    return errors


def finding_is_holistic(artifact: Artifact, identifier: str) -> bool:
    """Only an explicit Source=holistic denotes a cycle finding without a card."""
    subject = artifact.finding_subjects.get(identifier, ())
    return len(subject) > 1 and subject[1].strip(" `") == "holistic"


def finding_target_cards(artifact: Artifact, identifier: str) -> frozenset[str]:
    subject = artifact.finding_subjects.get(identifier, ())
    named = _naming_mentions(subject[1]) if len(subject) > 1 else set()
    return frozenset(
        card
        for card in artifact.verifications
        if card in named or card.rpartition("#")[2] in named
    )


def _card_source_groups(segment: list[str]) -> list[str]:
    """Each `**Source:**` field in a card body, with its wrapped continuation.

    A group opens on a `**Source:**` line and runs until the line that ends
    it: a blank line, a `BLOCK_OPENER`, or the next bold field label. The last
    of those three is what separates a *continuation* of the source list from
    the `**Severity/Priority:**` and `**Files:**` fields that share the same
    soft-wrapped block in every guide this repository has written.

    Groups are returned separately rather than joined, so an antecedent path
    on one `**Source:**` line cannot silently resolve an abbreviated `` `#CR-02` ``
    on a different one — the contract scopes that resolution to a single
    logical line, and joining would widen it.
    """
    groups: list[str] = []
    current: list[str] | None = None
    for line in segment:
        if SOURCE_FIELD.match(line):
            if current is not None:
                groups.append("\n".join(current))
            current = [line]
            continue
        if current is None:
            continue
        if not line.strip() or BLOCK_OPENER.match(line) or CARD_FIELD.match(line):
            groups.append("\n".join(current))
            current = None
            continue
        current.append(line)
    if current is not None:
        groups.append("\n".join(current))
    return groups


def _card_source_refs(segment: list[str], problems: list[str]) -> list[str]:
    """The findings a card plans: read from `**Source:**`, not from its prose.

    The contract presents a card's sources as the `**Source:**` bullet and
    every template writes them there, but this parser used to treat every ref
    anywhere in the card body as planned — including one in a sentence that
    explicitly disclaimed it. A single `verified` outcome on that card then
    closed the disclaimed finding, and `open` reported it closed.

    That is the identical over-broad read `_naming_mentions` exists to fix for
    the direction that *reopens* work; this is the same read on the direction
    that closes it, which is the worse of the two. Detection was partial
    rather than absent — `check` first demands the incidental ref appear in
    the guide's Handoff Scope — but a careless author simply adds it there.
    """
    refs: list[str] = []
    for group in _card_source_groups(segment):
        refs.extend(_extract_refs(group, problems))
    return list(dict.fromkeys(refs))


def _legacy_guide_shape(lines: list[str], artifact: Artifact) -> bool:
    if "## Handoff" not in lines or artifact.findings:
        return False
    other_roles = {
        "## Card results",
        "## Card verification",
        "## Finding decisions",
        "## Finding projection",
        "## Expected effects",
    }
    return not any(heading in lines for heading in other_roles)


def _legacy_card_sources(
    segment: list[str], card_id: str, artifact: Artifact
) -> tuple[str, ...]:
    bullets = [
        match
        for line in segment
        if (match := LEGACY_SOURCE_BULLET.match(line)) is not None
    ]
    source_fields = [line for line in segment if SOURCE_FIELD.match(line)]
    if len(bullets) != 1:
        artifact.errors.append(
            f"{card_id}: legacy card requires exactly one - Source: bullet; found {len(bullets)}"
        )
    if source_fields:
        artifact.errors.append(
            f"{card_id}: legacy card cannot combine - Source: and **Source:**"
        )
    if len(bullets) != 1 or source_fields:
        return ()
    ref = BACKTICK_REF.fullmatch(bullets[0].group("value"))
    if ref is None or not FINDING_ID.fullmatch(ref.group("id")):
        artifact.errors.append(
            f"{card_id}: legacy - Source: must be exactly one backticked full finding ref"
        )
        return ()
    return (f"{ref.group('path')}#{ref.group('id')}",)


def _parse_cards(lines: list[str], artifact: Artifact) -> None:
    starts = [i for i, line in enumerate(lines) if CARD_HEADING.match(line)]
    for start in starts:
        match = CARD_HEADING.match(lines[start])
        assert match is not None
        end = next(
            (
                i
                for i in range(start + 1, len(lines))
                if lines[i].startswith("## ") or lines[i].startswith("### ")
            ),
            len(lines),
        )
        problems: list[str] = []
        sources = tuple(
            ref
            for ref in _card_source_refs(lines[start:end], problems)
            if FINDING_ID.fullmatch(ref.rsplit("#", 1)[1])
        )
        card_id = match.group(1)
        for problem in problems:
            artifact.errors.append(f"{card_id}: {problem}")
        if not sources:
            artifact.errors.append(f"{card_id} has no exact source finding reference")
        artifact.cards.append(Card(f"{artifact.ref_path}#{card_id}", sources))
    legacy_starts = [
        i for i, line in enumerate(lines) if LEGACY_CARD_HEADING.match(line)
    ]
    if legacy_starts and _legacy_guide_shape(lines, artifact):
        legacy_ids: list[str] = []
        for start in legacy_starts:
            match = LEGACY_CARD_HEADING.match(lines[start])
            assert match is not None
            legacy_ids.append(match.group(1))
        mixed = bool(starts)
        if mixed:
            artifact.errors.append(
                "mixed card grammars; legacy card IDs: "
                + ", ".join(dict.fromkeys(legacy_ids))
            )
        duplicate_legacy_ids = {
            card_id for card_id in set(legacy_ids) if legacy_ids.count(card_id) > 1
        }
        legacy_cards: list[Card] = []
        for start, card_id in zip(legacy_starts, legacy_ids, strict=True):
            end = next(
                (
                    i
                    for i in range(start + 1, len(lines))
                    if lines[i].startswith("## ") or lines[i].startswith("### ")
                ),
                len(lines),
            )
            sources = _legacy_card_sources(lines[start:end], card_id, artifact)
            if mixed or card_id in duplicate_legacy_ids:
                sources = ()
            legacy_cards.append(Card(f"{artifact.ref_path}#{card_id}", sources))
        artifact.cards.extend(legacy_cards)
    card_ids = [card.key.rsplit("#", 1)[1] for card in artifact.cards]
    duplicates = sorted(card for card in set(card_ids) if card_ids.count(card) > 1)
    if duplicates:
        artifact.errors.append(f"duplicate card headings: {', '.join(duplicates)}")


def _parse_outcomes(
    lines: list[str], artifact: Artifact, heading: str, allowed: set[str]
) -> dict[str, str]:
    """Record one outcome per card, refusing an artifact that judges its own.

    An outcome table in the artifact that *mints* the card records nothing: only an **independent**
    `verified` outcome closes a finding. Before this refusal one `docs/impl-guides/guide.md` minting
    `### IMPL-01:` with a `## Card verification` row closed its source finding with no implementation report
    and no second artifact. It is the refusal `_parse_decisions` already makes (a decision lives in its own
    artifact, not the guide that plans around it), and `## Card results` is refused symmetrically. The
    refused row records no outcome, so the finding stays open and `check` exits non-zero.
    """
    minted = {card.key for card in artifact.cards}
    outcomes: dict[str, str] = {}
    for line in _section(lines, heading):
        cells = _cells(line)
        if len(cells) < 2:
            continue
        refs = [
            ref
            for ref in _extract_refs(cells[0])
            if CARD_ID.fullmatch(ref.rsplit("#", 1)[1])
        ]
        if not refs:
            # An abbreviated first cell (`guide.md#IMPL-01`, a bare `IMPL-01`) matches no ref pattern, so the row
            # would record no outcome and the card would stay open against an immutable report, with an error naming
            # the *Handoff* instead. `_parse_decisions` has refused a bare ID by name since it existed; this is that
            # refusal at the other identity-bearing table. A first cell naming no card ID creates nothing.
            named = sorted(
                token for token in _bare_ids(cells[0]) if CARD_ID.fullmatch(token)
            )
            if named:
                artifact.errors.append(
                    f"{heading}: an abbreviated card ref records no outcome; name "
                    f"the exact `docs/…/guide.md#{named[0]}` ref in row: "
                    f"{line.strip()}"
                )
            continue
        if len(refs) > 1:
            # One card per row, the rule `_parse_decisions` and `_parse_effects`
            # already state. Only `refs[0]` records an outcome, so a first cell
            # naming two cards leaves the second open against an immutable
            # report with nothing said — the identical silent-loss channel the
            # abbreviated ref opened, reopened by the fix for it.
            artifact.errors.append(
                f"{heading}: one card per row, each with its own outcome and "
                f"evidence; row names {', '.join(refs)}"
            )
            continue
        if refs[0] in minted:
            # The producer/consumer separation, enforced. Recording the outcome
            # anyway would let the refusal double as the closure it refuses.
            artifact.errors.append(
                f"{heading}: {artifact.path} mints "
                f"{refs[0].rsplit('#', 1)[1]} and records its own outcome for "
                "it; only an independent artifact judges a card — move this "
                f"row into a separate report that cites {artifact.path}"
            )
            continue
        outcome = cells[1].strip("` ").lower()
        if outcome not in allowed:
            artifact.errors.append(f"{heading}: invalid outcome {outcome!r}")
            continue
        if refs[0] in outcomes:
            artifact.errors.append(f"{heading}: duplicate row for {refs[0]}")
        outcomes[refs[0]] = outcome
    return outcomes


def _parse_repair_invocations(lines: list[str], artifact: Artifact) -> None:
    """Collect a verification report's strictly shaped `/start-impl` repair spans.

    The subject is a code span in Handoff `Next` or in the reader-visible
    `## Recommendation` section whose whitespace-separated tokens are exactly
    `/start-impl`, the one guide of this report's Card verification rows, a
    comma-joined `IMPL-n` list, and optionally this report's own path — each
    path compared by identity, so `docs/plumbrule/…` names `docs/…`. A span of
    any other shape (another guide, another feedback report, `IMPL-1, IMPL-2`
    with a space, a span wrapped across lines) is ignored, never guessed about.
    Nothing is refused here: `repair_invocation_refusals` reads the result.
    """
    guides = {
        _canonical_artifact_path(card_ref.rpartition("#")[0])
        for card_ref in artifact.verifications
    }
    if len(guides) != 1:
        return
    (guide,) = guides
    places = [("Handoff Next", artifact.handoff.get("Next", ""))]
    places.extend(
        (RECOMMENDATION_HEADING, line)
        for line in _section(lines, RECOMMENDATION_HEADING)
    )
    for where, text in places:
        for span in CODE_SPAN.findall(text):
            tokens = span.split()
            if (
                len(tokens) not in (3, 4)
                or tokens[0] != "/start-impl"
                or _canonical_artifact_path(tokens[1]) != guide
                or not REPAIR_CARD_LIST.fullmatch(tokens[2])
                or (
                    len(tokens) == 4
                    and _canonical_artifact_path(tokens[3]) != artifact.ref_path
                )
            ):
                continue
            artifact.repair_invocations.append((where, tuple(tokens[2].split(","))))


def _parse_attempted_card_subset(lines: list[str]) -> tuple[set[str] | None, list[str]]:
    """Read the implementation report's attempted-card declaration and its problems.

    A legacy fixture with only ``## Card results`` stays useful to parser tests, so a real Summary section
    activates the contract; then omission, duplication, a repeated ref, a finding ref and a path the ref
    grammar cannot resolve are field problems, not an inferred subset.

    The declared set is the resolved card refs only: a bare ID, or a `#IMPL-n` with no full ref before it,
    is prose (reports repeat IDs or name a deferred card), so it is neither read nor refused; a declaration
    written only that way parses to an incomplete set the three-way equality refuses.

    The problems are returned, never appended to `Artifact.errors`: reports committed with other shapes of
    the field stay derivable by `analyze`, and `_attempted_card_set_errors` is the one place that turns them
    into a refusal.
    """

    # Review/source reports also use ``## Summary``. The attempted-card
    # contract belongs only to an implementation artifact, identified by its
    # live Card results section; otherwise every ordinary review summary would
    # be misclassified.
    if not any(line == "## Card results" for line in lines):
        return None, []
    summary = _section(lines, "## Summary")
    if not summary:
        return None, []
    match_indices = [
        index for index, line in enumerate(summary) if ATTEMPTED_CARD_SUBSET.match(line)
    ]
    if (
        not any(line.startswith("- **Invocation mode:**") for line in summary)
        and not match_indices
    ):
        return None, []
    if len(match_indices) != 1:
        return set(), [
            "## Summary: implementation report must contain exactly one "
            "Attempted card subset field"
        ]
    # A field value that soft-wraps onto the next physical line is still one logical line
    # (`references/version-display.md`'s display-target rule), so every non-blank continuation up to the next
    # block opener joins the start line before the `DOTALL` pattern reads it.
    index = match_indices[0]
    block_lines = [summary[index]]
    for line in summary[index + 1 :]:
        if not line.strip() or BLOCK_OPENER.match(line):
            break
        block_lines.append(line)
    match = ATTEMPTED_CARD_SUBSET.match("\n".join(block_lines))
    assert match is not None
    value = re.sub(r"\s+", " ", match.group("value")).strip()
    scan = _scan_refs(value)
    problems = [f"Attempted card subset: {problem}" for problem in scan.problems]
    card_refs = {ref for ref in scan.refs if CARD_ID.fullmatch(ref.rsplit("#", 1)[1])}
    if len(card_refs) != len(scan.refs):
        problems.append(
            "Attempted card subset must contain exact implementation card refs only"
        )
    repeated = sorted(
        {ref for ref in scan.occurrences if scan.occurrences.count(ref) > 1}
    )
    if repeated:
        problems.append(
            f"Attempted card subset contains duplicate refs: {', '.join(repeated)}"
        )
    return card_refs, problems


def _parse_projection(lines: list[str], artifact: Artifact) -> None:
    for line in _section(lines, "## Finding projection"):
        cells = _cells(line)
        if not cells:
            continue
        artifact.projections.extend(
            ref
            for ref in _extract_refs(cells[0])
            if FINDING_ID.fullmatch(ref.rsplit("#", 1)[1])
        )
    duplicates = sorted(
        ref for ref in set(artifact.projections) if artifact.projections.count(ref) > 1
    )
    if duplicates:
        artifact.errors.append(f"duplicate projection refs: {', '.join(duplicates)}")


_QUOTE = re.compile(r"[\"“„”«][^\"“„”«»]*\w[^\"“„”«»]*[\"“”»]")
_DATE = re.compile(r"\b(?:\d{4}-\d\d-\d\d|\d{1,2}\.\d\d\.\d{4})\b")


@dataclass(frozen=True)
class Narrowing:
    """The latest agreement to a smaller repair and the last restoration of scope."""

    path: str
    words: str
    agreed: str
    rest: str
    restored: str | None = None
    standing: bool = True


def narrowings(artifacts: Iterable[Artifact]) -> dict[str, Narrowing]:
    """The newest `narrowed` row of each finding, with its last restoration.

    The operator restores the rest the way a known limitation is restored: a triage row
    with the basket `repair` in a later `operator-decisions-*.md` report.
    """
    found: dict[str, Narrowing] = {}
    active = [item for item in artifacts if item.active]
    for artifact in sorted(active, key=lambda item: _plan_stamp(item.path) or ""):
        for ref, (words, agreed, rest) in artifact.narrowed.items():
            ref = _canonical_artifact_path(ref)
            previous = found.get(ref)
            found[ref] = Narrowing(
                artifact.path,
                words,
                agreed,
                rest,
                restored=previous.restored if previous else None,
            )
        if not Path(artifact.path).name.startswith("operator-decisions-"):
            continue
        for row in (row for table in artifact.triage for row in table):
            ref = _canonical_artifact_path(row[0].strip(" `"))
            if _basket(row) == "repair" and ref in found:
                found[ref] = replace(found[ref], restored=artifact.path, standing=False)
    return found


def read_narrowings(root: Path) -> dict[str, Narrowing]:
    """`narrowings` of a repository's decision reports, without reading its graph."""
    artifacts = []
    for under in DECISION_ROOTS:
        for path in sorted((root / under).glob("*.md")):
            text = path.read_text(encoding="utf-8", errors="replace")
            if NARROWED_WORD in text or path.name.startswith("operator-decisions-"):
                name = path.relative_to(root).as_posix()
                artifacts.append(_artifact_from_text(name, text)[0])
    return narrowings(artifacts)


def _parse_decisions(lines: list[str], artifact: Artifact) -> None:
    """Collect operator-confirmed rejections: the only closure outside `verified`.
    Rows require a path#ID, supported decision, confirmer, reason and revisit trigger; discharged rows also name exact card refs."""
    if DECISION_HEADING in lines and not artifact.path.startswith(DECISION_ROOTS):
        artifact.errors.append(
            f"{DECISION_HEADING}: an operator decision report lives under "
            f"{DECISION_ROOT}; {artifact.path} does not, so this section closes "
            f"nothing — move it to a {DECISION_ROOT}operator-decisions-*.md report"
        )
        return
    for line in _section(lines, DECISION_HEADING):
        cells = _cells(line)
        if not cells:
            continue
        refs = _extract_refs(cells[0])
        bare = _bare_ids(cells[0])
        if not refs and not bare:
            continue
        row = line.strip()
        if bare:
            artifact.errors.append(
                "## Finding decisions: a bare ID collides across reports; "
                f"name an exact path#ID ref in row: {row}"
            )
            continue
        if len(refs) > 1:
            artifact.errors.append(
                "## Finding decisions: one decision per row, each with its own "
                f"reason and revisit trigger; row names {', '.join(refs)}"
            )
            continue
        ref = refs[0]
        if len(cells) < 5:
            artifact.errors.append(
                f"## Finding decisions: {ref} row needs five cells "
                "(ref, decision, confirmed by, reason, revisit when)"
            )
            continue
        decision = cells[1].strip("` ").lower()
        if decision not in DECISION_WORDS:
            artifact.errors.append(
                f"## Finding decisions: invalid decision {decision!r} for {ref}"
            )
            continue
        empty = [
            name
            for name, cell in zip(DECISION_FIELDS, cells[2:5], strict=True)
            if not cell.strip("` ")
        ]
        if empty:
            artifact.errors.append(
                f"## Finding decisions: {ref} row has an empty "
                f"{' and '.join(empty)} field"
            )
            continue
        if decision == DISCHARGE_WORD:
            if len(cells) < 6 or not cells[5].strip("` "):
                artifact.errors.append(
                    f"## Finding decisions: {ref} row is {DISCHARGE_WORD} and needs a "
                    f"sixth {DISCHARGE_FIELD} cell naming the verified card that "
                    "carried the finding and every card that cannot converge"
                )
                continue
            cited = [
                cited_ref
                for cited_ref in _extract_refs(cells[5])
                if CARD_ID.fullmatch(cited_ref.rsplit("#", 1)[1])
            ]
            if not cited:
                artifact.errors.append(
                    f"## Finding decisions: {ref} row needs exact card refs in "
                    f"{DISCHARGE_FIELD} — the verified card and every card that "
                    "cannot converge — or one, for a finding a single card plans; "
                    "row names 0"
                )
                continue
            artifact.discharges[ref] = tuple(dict.fromkeys(cited))
        if decision == LANDED_WORD:
            if len(cells) < 8 or not all(cell.strip("` ") for cell in cells[5:8]):
                artifact.errors.append(
                    f"## Finding decisions: {ref} row is {LANDED_WORD} and needs three "
                    f"more cells — {', '.join(LANDED_FIELDS)} — because this closure "
                    "records a fact about the tree that a third party must be able to "
                    "re-read; a reason cell cannot carry one"
                )
                continue
            commits = {
                token
                for token in re.split(r"[^0-9a-zA-Z]+", cells[5])
                if COMMIT_TOKEN.fullmatch(token)
            }
            if len(commits) != 1:
                artifact.errors.append(
                    f"## Finding decisions: {ref} row needs exactly one commit in "
                    f"{LANDED_FIELDS[0]}; row names {len(commits)}"
                )
                continue
            artifact.landed[ref] = commits.pop()
        if decision == "rejected":
            artifact.rejected[ref] = all(
                pattern.search(cells[2]) for pattern in (_QUOTE, _DATE)
            )
        if decision == NARROWED_WORD:
            if not all(pattern.search(cells[2]) for pattern in (_QUOTE, _DATE)):
                artifact.errors.append(
                    f"## Finding decisions: {ref} row is {NARROWED_WORD}, and Confirmed by "
                    "must quote the operator's own words and their date; without them "
                    "the whole finding stays to be done"
                )
                continue
            artifact.narrowed[ref] = (cells[2], cells[3], cells[4])
        artifact.decisions.append(ref)
    duplicates = sorted(
        ref for ref in set(artifact.decisions) if artifact.decisions.count(ref) > 1
    )
    if duplicates:
        artifact.errors.append(f"duplicate decision rows: {', '.join(duplicates)}")


def _parse_effects(lines: list[str], artifact: Artifact) -> None:
    """Collect the observable each finding claims, for a report that opts in.
    When opted in, each emitted finding needs one complete observable row keyed by its ref; quoted content does not opt in."""
    if "## Expected effects" not in lines:
        return
    for line in _section(lines, "## Expected effects"):
        cells = _cells(line)
        if not cells:
            continue
        refs = _extract_refs(cells[0])
        bare = _bare_ids(cells[0])
        if not refs and not bare:
            continue
        row = line.strip()
        if bare:
            artifact.errors.append(
                "## Expected effects: a bare ID collides across reports; "
                f"name an exact path#ID ref in row: {row}"
            )
            continue
        if len(refs) > 1:
            artifact.errors.append(
                "## Expected effects: one expected effect per row, each with its "
                f"own observable and measurement; row names {', '.join(refs)}"
            )
            continue
        ref = refs[0]
        if len(cells) < 4:
            artifact.errors.append(
                f"## Expected effects: {ref} row needs four cells "
                "(finding, observable, read how, value at emission)"
            )
            continue
        # More than four cells means a literal bar inside a cell, which CommonMark reads as a column separator,
        # leaving `Value at emission` a fragment of the `Read how` command. The count travels to `guard_changes`
        # rather than erroring here, because every committed report predates this rule and is immutable; only an
        # editable artifact is refused.
        if len(cells) > 4:
            artifact.effect_row_cells[ref] = len(cells)
        empty = [
            name
            for name, cell in zip(EFFECT_FIELDS, cells[1:4], strict=True)
            if not cell.strip("` ")
        ]
        if empty:
            artifact.errors.append(
                f"## Expected effects: {ref} row has an empty "
                f"{' and '.join(empty)} field"
            )
            continue
        artifact.effects.append(ref)
    duplicates = sorted(
        ref for ref in set(artifact.effects) if artifact.effects.count(ref) > 1
    )
    if duplicates:
        artifact.errors.append(
            f"## Expected effects: duplicate rows: {', '.join(duplicates)}"
        )
    # A restatement's rows keep the identity of the report it restates.
    owner = artifact.restates or artifact.ref_path
    emitted = {f"{owner}#{finding}" for finding in artifact.findings}
    foreign = sorted(set(artifact.effects) - emitted)
    if foreign:
        artifact.errors.append(
            "## Expected effects: an expected effect belongs to the report that "
            f"emits the finding; {', '.join(foreign)} is emitted elsewhere"
        )
    uncovered = sorted(emitted - set(artifact.effects))
    if uncovered:
        artifact.errors.append(
            "## Expected effects: every emitted finding needs one row; "
            f"missing: {', '.join(uncovered)}"
        )


def parse_artifact(root: Path, path: Path, errors: list[str] | None = None) -> Artifact:
    relative = path.relative_to(root).as_posix()
    artifact = Artifact(relative)
    try:
        # ``Path.read_text`` enables universal-newline translation: byte-distinct
        # LF and CRLF files then become the same string and the candidate cache
        # can reuse a parse after a byte change.  Strict decoding of ``read_bytes``
        # preserves every newline byte in the key while retaining the existing
        # invalid-UTF-8 failure boundary.
        content = path.read_bytes().decode("utf-8")
    except (UnicodeDecodeError, OSError) as e:
        if errors is not None:
            error_type = (
                "not valid UTF-8" if isinstance(e, UnicodeDecodeError) else "unreadable"
            )
            errors.append(f"{relative}: {error_type}")
        return artifact
    raw, lines, quoted = _reader_visible(content)
    # The swallowed-report error travels on the same unconditional channel as `unreadable`, not
    # `artifact.errors`: `analyze` reports those only for an active or Handoff-carrying artifact, and a
    # swallowed report is neither (no `## Handoff` survives the fence).
    swallowed = _swallowed_lifecycle(raw, quoted)
    if swallowed and errors is not None:
        errors.append(f"{relative}: {swallowed}")
    lines = _drop_quoted(lines, quoted)
    _parse_handoff(lines, artifact)
    if "## Triage notes" in content:
        _parse_triage(lines, artifact)
    _parse_not_read_recovery(lines, artifact)
    artifact.scope_open_refs = _scope_open_refs(
        lines, artifact.handoff.get("Scope", "")
    )
    _parse_findings(lines, artifact)
    _parse_iv_carry(lines, artifact)
    _parse_cards(lines, artifact)
    _parse_projection(lines, artifact)
    _parse_decisions(lines, artifact)
    _parse_restatement(lines, artifact)
    _parse_effects(lines, artifact)
    artifact.results = _parse_outcomes(
        lines,
        artifact,
        "## Card results",
        {"implemented", "failed", "skipped", "blocked"},
    )
    artifact.attempted_card_subset, artifact.attempted_card_subset_errors = (
        _parse_attempted_card_subset(lines)
    )
    artifact.verifications = _parse_outcomes(
        lines,
        artifact,
        "## Card verification",
        {"verified", "partial", "failed", "not checked", "blocked"},
    )
    _parse_repair_invocations(lines, artifact)
    return artifact


def _discover(root: Path) -> tuple[list[Path], list[str]]:
    """Enumerate every lifecycle artifact, refusing symlinks.

    A committed file→symlink typechange (the `T` `_changed_paths` tracks) makes a guarded artifact's content
    the symlink's target, which this checker never reads. `path.is_symlink()` closes that at discovery,
    before any base is chosen, so `check` and `open` fail even with no Git history; a benign symlink is
    rejected too, since the guard cannot tell it from a mutable escape hatch.

    Both roots are walked: the bare `docs/<kind>/` and `docs/plumbrule/<kind>/`; a repository carrying both
    discovers both. A *collision* (two files of one canonical identity, one per root) is refused, because a
    ref resolves to one finding.

    There is no retained-out side: the `archive` path-part boundary and its re-admission pass were removed
    because every route into it is refused by the immutability guard (a committed rename is refused as
    immutable), so its "move a chain across when closed" instruction could never be carried out. Nothing
    here reads content, so discovery needs no stored decision, manifest or age.
    """
    paths: list[Path] = []
    errors: list[str] = []
    for directory in (root / spec for spec in ARTIFACT_PATHSPECS):
        if not directory.is_dir():
            continue
        for path in directory.rglob("*.md"):
            relative = path.relative_to(root)
            if path.is_symlink():
                errors.append(
                    f"{relative.as_posix()}: symlinked artifact is not a "
                    "guarded lifecycle document"
                )
                continue
            paths.append(path)
    seen: dict[str, str] = {}
    for found in sorted(paths):
        posix = found.relative_to(root).as_posix()
        identity = _canonical_artifact_path(posix)
        first = seen.setdefault(identity, posix)
        if first != posix:
            errors.append(
                f"{posix}: {first} already holds the identity {identity}; an "
                "artifact resolves under either root, so the same name under both "
                "is one finding claimed by two files — keep one"
            )
    return sorted(paths), sorted(errors)


class _ParsedArtifact(NamedTuple):
    """Everything parsing one artifact produced, and nothing else.

    `parse_artifact` returns the artifact and reports its errors through a
    caller-owned list it appends to. That list does not cross a process
    boundary, so a fan-out has to carry both back as values. Every field is
    picklable on purpose.
    """

    artifact: Artifact
    errors: tuple[str, ...]


def _parse_one(argument: tuple[str, str]) -> _ParsedArtifact:
    """Parse one artifact in isolation, in this process or in a pool child.

    It takes the two paths as strings and returns a tuple of plain values so
    the same function is the serial route *and* the pool's task; a route that
    parsed differently in a child would make the fan-out a second reader of the
    corpus, which is exactly what this module refuses everywhere else.
    """

    root_text, path_text = argument
    errors: list[str] = []
    artifact = parse_artifact(Path(root_text), Path(path_text), errors)
    return _ParsedArtifact(artifact, tuple(errors))


# Below this many artifacts the pool costs more than it saves: a spawned child pays its own interpreter
# start and `markdown_it` import first. The number is a cost route, never a selection: both routes parse
# *every* discovered artifact, and the serial one runs for a small root, which is most of this suite's
# temporary corpora.
_PARALLEL_PARSE_MINIMUM = 64


def _child_can_import_this_module() -> bool:
    """Whether a spawned child can resolve `_parse_one` by name.

    `spawn` pickles a task as module name plus qualname and imports that module in the child. Three cases
    reach here: this file run as a script (re-imported by path, name never looked up); an ordinary
    `references.finding_guard` import, resolved from the inherited `sys.path`; and a file loader that
    registers the module under its own name (`tests/support.py`'s `load_guard`), which no fresh interpreter
    can find. On the third the pool started, every child died with `ModuleNotFoundError`, and the run took
    30.1 s against 20.0 s serially. The resolution deliberately does **not** consult `sys.modules`, where the
    aliased module is registered and would answer for the child.
    """

    if __name__ == "__main__":
        return True
    parent_name, _, child_name = __name__.rpartition(".")
    try:
        search = (
            importlib.import_module(parent_name).__path__ if parent_name else sys.path
        )
        spec = importlib.machinery.PathFinder.find_spec(child_name, search)
    except (ImportError, AttributeError, ValueError):
        return False
    return bool(
        spec and spec.origin and Path(spec.origin).resolve() == Path(__file__).resolve()
    )


def _parse_corpus(root: Path, discovered: Sequence[Path]) -> list[_ParsedArtifact]:
    """Parse the whole corpus, across processes where that pays for itself.

    Artifacts are independent, so a fan-out only has to preserve result order and output:
    `ProcessPoolExecutor.map` yields in argument order and `_parse_one` is the same function on both routes.
    A pool that cannot start, or whose children die, falls back to the serial route rather than failing the
    run (a host that cannot spawn is no reason to check less); an exception *raised by a parse* is not
    caught, as it would not be serially.

    **A child never opens a pool of its own.** `spawn` re-imports the caller's `__main__` in every child, so
    a caller running `analyze` at module level without an `if __name__ == "__main__":` guard multiplies
    processes (an unguarded probe was still growing at 120 s). `parent_process()` bounds that to one serial
    parse per child; it is not a fix for an unguarded caller.
    """

    arguments = [(str(root), str(path)) for path in discovered]
    workers = min(os.cpu_count() or 1, len(arguments))
    parsed: list[_ParsedArtifact] | None = None
    if (
        len(arguments) >= _PARALLEL_PARSE_MINIMUM
        and workers > 1
        and multiprocessing.parent_process() is None
        and _child_can_import_this_module()
    ):
        try:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                parsed = list(
                    pool.map(
                        _parse_one,
                        arguments,
                        chunksize=max(1, len(arguments) // (workers * 4)),
                    )
                )
        except (OSError, RuntimeError, BrokenProcessPool):
            parsed = None
    if parsed is None:
        parsed = [_parse_one(argument) for argument in arguments]
    return parsed


def _card_ids_by_source(artifact: Artifact) -> dict[str, list[str]]:
    """Every card ID whose own `**Source:**` line names a given finding ref.

    A finding ref alone does not say which card in *this* artifact planned it
    — that is what a scope-mismatch message needs to add for the card-sources
    role, since none of the other four roles has the same gap (a card-results
    or card-verification ref already *is* a card ref, and a projection or
    decision row names a finding directly).
    """
    card_ids: dict[str, list[str]] = {}
    for card in artifact.cards:
        card_id = card.key.rsplit("#", 1)[1]
        for source in card.sources:
            card_ids.setdefault(source, []).append(card_id)
    return {source: sorted(ids) for source, ids in card_ids.items()}


def _scope_ref_mismatch(
    exact_refs: set[str],
    expected_refs: set[str],
    role_singular: str,
    role_plural: str,
    card_ids: dict[str, list[str]],
    allowed_extra_refs: set[str] | None = None,
) -> str:
    """Name the offending refs and the role that does or does not back them.

    Two directions, never conflated, each with its own literal label rather
    than one derived from the other by suffix surgery (`role.rstrip('s')`
    breaks the moment a role's own name already ends in "s", as `## Card
    results` does). A ref Scope names that the winning role does not is an
    over-claim: "Scope names X, which no {role_singular} does" — singular,
    because the claim is a universal negative over every instance of that
    role, not a count of how many are missing. A ref the role backs that Scope
    omits reads "{role_plural} name X, which Scope omits" — plural, because
    the row or line itself is the subject doing the naming. Only the
    card-sources role carries a card ID annotation, since only there does a
    bare finding ref fail to already identify what named it.
    """
    clauses: list[str] = []
    allowed = allowed_extra_refs or set()
    extra = sorted((exact_refs - expected_refs) - allowed)
    if extra:
        clauses.append(f"Scope names {', '.join(extra)}, which no {role_singular} does")
    missing = sorted(expected_refs - exact_refs)
    if missing:
        named = [
            f"{ref} ({', '.join(card_ids[ref])})" if card_ids.get(ref) else ref
            for ref in missing
        ]
        clauses.append(f"{role_plural} name {', '.join(named)}, which Scope omits")
    return "Handoff Scope exact refs differ: " + "; ".join(clauses)


def _is_zero_card_cycle_plan(artifact: Artifact) -> bool:
    """Recognise a cycle plan whose Handoff Scope is planning context only."""

    return artifact.ref_path.startswith(
        "docs/impl-guides/review-cycle-delivery-"
    ) and not any(
        (
            artifact.findings,
            artifact.cards,
            artifact.projections,
            artifact.decisions,
            artifact.effects,
            artifact.results,
            artifact.verifications,
        )
    )


def _attempted_card_set_errors(artifact: Artifact) -> list[str]:
    """Refuse a new implementation report whose attempted-card set is not exact.

    The prospective validator: the declaration's own field problems, then the three sets (`Attempted card
    subset`, Card results and Handoff Scope), which must be identical whatever the invocation. It binds only
    a report that is **not committed history** (untracked, staged-new, a draft, or a Handoff-less stub),
    because a report active at HEAD is immutable and refusing one would leave `check` red with no legal edit
    (the deadlock `_effect_cell_count_errors` names). `analyze` never calls this;
    `effective_attempted_cards` enumerates every caller. The Card results/Handoff Scope pair is also
    `_validate_scope`'s role check, which binds every report.
    """

    attempted = artifact.attempted_card_subset
    if attempted is None:
        return []
    errors = list(artifact.attempted_card_subset_errors)
    results = set(artifact.results)
    scope = {
        ref
        for ref in _extract_refs(artifact.handoff.get("Scope", ""))
        if CARD_ID.fullmatch(ref.rsplit("#", 1)[1])
    }
    if attempted == results == scope:
        return errors
    parts = [
        "Attempted card subset vs Card results: "
        f"attempted-only={sorted(attempted - results)!r}, "
        f"results-only={sorted(results - attempted)!r}",
        "Attempted card subset vs Handoff Scope: "
        f"attempted-only={sorted(attempted - scope)!r}, "
        f"scope-only={sorted(scope - attempted)!r}",
        "Card results vs Handoff Scope: "
        f"results-only={sorted(results - scope)!r}, "
        f"scope-only={sorted(scope - results)!r}",
    ]
    return [
        *errors,
        f"implementation card-set equality failed: {'; '.join(parts)}; "
        "Attempted card subset, Card results, and Handoff Scope must be the same exact set",
    ]


def effective_attempted_cards(artifact: Artifact, *, committed: bool) -> frozenset[str]:
    """The cards an implementation report attempted, read as its caller must.

    A committed report is history: its attempted set is its Card results, the
    one table every shape of it carries — whatever its `Attempted card subset`
    says, in whichever shape it was written (bare IDs, prose, a pathless or an
    elided range, no field at all), and never a scrape of the IDs its prose
    names, which over-selects whenever that prose lists cards it did not run.
    Committed history means active at HEAD (`_active_at_head`), the same
    reading the immutability guard takes; a report that is not — absent from
    HEAD, or there only as an inactive stub — is held to its declared set,
    which `_attempted_card_set_errors` already requires to equal Card results.

    `_artifact_from_text` cannot know which one it parsed, so `committed` is
    trusted context from the caller: a reader of committed blobs is committed by
    construction. Every reader of the contract across `references/*.py` and
    `tools/*.py` — the declared set, its field problems, this helper and the
    prospective validator — is listed here with its behaviour, and
    `test_every_reader_of_the_attempted_contract_is_enumerated` walks both trees'
    AST and fails on a reader this list does not name:

    - `references/finding_guard.py::_attempted_card_set_errors` — strict new:
      the prospective validator itself.
    - `references/finding_guard.py::_attempted_subset_errors` — strict new:
      `check` refuses an active artifact the validator refuses unless it is
      active at HEAD, which is history at any `--base`; with no HEAD at all
      (an unborn repository, a root outside Git) every report is new and none
      is looked up. `open`, `cards` and `closed` reach it only with `--base`,
      through `guard_changes`; base-free they stay lenient derivations.
    - `references/finding_guard.py::_classify_lifecycle` — strict new for a
      staged blob whose path is not active at HEAD (staged-new, or an `M` edit
      of an inactive stub), whose field problems refuse the gate plan like any
      parse failure; committed history for a staged edit of a path active at
      HEAD, which `check`'s immutability guard refuses instead.
    - `references/finding_guard.py::effective_attempted_cards` — this helper.
    - `tools/report_preflight.py::draft_errors` — strict new unless its `root`
      places `artifact_path` active at HEAD: `round_close.py preflight
      --before-verifier` also meets the committed report a re-measurement pass
      reuses, and that one is history; an edit at that path is refused by
      `check`'s immutability guard instead. Without a root it is strict, and a
      git that never answered is an error, never an answer.
    - `tools/report_preflight.py::implementation_readiness_errors` — history
      when `root` places `artifact_path` active at HEAD, otherwise strict new:
      the reader adjudication supplement is owed only for an attempted card.
    - `tools/report_preflight.py::wave_gate_status_errors` — history when
      `root` places `artifact_path` active at HEAD, otherwise strict new: a
      `not attempted` wave is legal only beside a selective attempted set.
    - `tools/report_preflight.py::unadmitted_writer_errors` — history when
      `root` places `artifact_path` active at HEAD, otherwise strict new: the
      `unadmitted-writer` deviation is owed only for an attempted card.
    - `tools/cycle_fold.py` — committed history: attempts and their verification
      read the committed report's attempted set.
    - `tools/wave_driver.py::launch_verify` — committed history: the protected
      verifier's judgment tier is read from the committed report's attempted set.
    - `tools/protected_codex.py::__init__` — committed history: the protected
      Codex verifier's admission derives the judged tier from the committed
      report's attempted set at the admitted head.
    """

    if committed or artifact.attempted_card_subset is None:
        return frozenset(artifact.results)
    return frozenset(artifact.attempted_card_subset)


def _validate_scope(
    artifact: Artifact, finding_keys: set[str] | frozenset[str] = frozenset()
) -> list[str]:
    """Validate the Handoff Scope against finding and card inventories.

    The chain `card_sources or card_results or card_verifications or projections or decisions` takes the
    first non-empty of the five roles as the expected Scope, assuming one role per artifact; a mixed
    artifact would have its later tables exempt. None was measured and all templates enforce one role, so
    no multi-role check is implemented; this is where it would belong.

    A ref mismatch prints `_scope_ref_mismatch`'s set difference and the role owning each half, naming the
    unreadable cell instead of two sorted lists of paths to diff by eye. Scope may abbreviate a ref as a
    card `**Source:**` line may, so this and `_parse_cards` are the two places an unresolvable abbreviation
    is surfaced; reporting it from every row parser would name one cell several times.
    """
    scope = artifact.handoff.get("Scope", "")
    errors: list[str] = []
    exact_refs = set(_extract_refs(scope, errors))
    bare = _bare_ids(scope)
    finding_ids = set(artifact.findings)
    if artifact.not_read_recovery and not (
        artifact.findings
        or artifact.cards
        or artifact.projections
        or artifact.decisions
        or artifact.effects
        or artifact.results
        or artifact.verifications
    ):
        recovery_ids = {ref.rpartition("#")[2] for ref in exact_refs}
        if not exact_refs:
            errors.append("Handoff Scope must contain an exact historical recovery ref")
        errors.extend(
            f"Handoff Scope names missing source finding {ref}"
            for ref in sorted(exact_refs - finding_keys)
        )
        if bare - recovery_ids:
            errors.append(
                "Handoff Scope has IDs outside its exact recovery refs: "
                f"{sorted(bare - recovery_ids)}"
            )
        return errors
    card_sources = {source for card in artifact.cards for source in card.sources}
    roles: list[tuple[set[str], str, str]] = [
        (card_sources, "card **Source:** line", "card **Source:** lines"),
        (set(artifact.results), "## Card results row", "## Card results rows"),
        (
            set(artifact.verifications),
            "## Card verification row",
            "## Card verification rows",
        ),
        (
            set(artifact.projections),
            "## Finding projection row",
            "## Finding projection rows",
        ),
        (
            set(artifact.decisions),
            "## Finding decisions row",
            "## Finding decisions rows",
        ),
    ]
    expected_refs, role_singular, role_plural = next(
        (role for role in roles if role[0]), roles[-1]
    )
    if bare != finding_ids:
        errors.append(
            f"Handoff Scope finding IDs differ: expected {sorted(finding_ids)}, got {sorted(bare)}"
        )
    allowed_extra_refs = set(artifact.scope_open_refs)
    allowed_extra_refs.update(artifact.carried_ivs)
    if set(artifact.carried_ivs) - exact_refs:
        errors.append("Handoff Scope must include every Carried target IV original ref")
    if _is_zero_card_cycle_plan(artifact):
        allowed_extra_refs.update(exact_refs - expected_refs)
    unallowed_extra_refs = (exact_refs - expected_refs) - allowed_extra_refs
    missing_refs = expected_refs - exact_refs
    if unallowed_extra_refs or missing_refs:
        card_ids = (
            _card_ids_by_source(artifact) if expected_refs is card_sources else {}
        )
        errors.append(
            _scope_ref_mismatch(
                exact_refs,
                expected_refs,
                role_singular,
                role_plural,
                card_ids,
                allowed_extra_refs,
            )
        )
    return errors


def _discharge_errors(
    finding: str,
    cited: tuple[str, ...],
    cards: dict[str, Card],
    planned: dict[str, list[str]],
    verified: set[str],
    outcomes: Mapping[str, set[str]],
) -> list[str]:
    """Re-derive every precondition a `discharged` row claims.

    The row asserts two facts, both checked rather than trusted: the finding's planned work already landed,
    and each other named card cannot legally reach `verified`. Each cited ref must be a real card planning
    *this* finding, exactly one must already be `verified`, each other must have run and stopped short
    (`RESIDUE_OUTCOMES`), and every planning card the row does not name must be verified too (one decision
    can foreclose several cards, measured as a 12-card finding). The last rule keeps the carve-out narrower
    than the no-override rule it excepts: a card that could still converge is ordinary open work. A finding
    no guide plans is refused and pointed back at `rejected`. *Why* the named cards cannot converge is the
    author's reason cell.
    """
    errors: list[str] = []
    if finding not in planned:
        return [
            f"{DISCHARGE_WORD} decision on {finding}: no active guide plans it, so "
            "there is no landed work to rest on; an unplanned finding is closed by "
            "`rejected`"
        ]
    errors.extend(
        f"{DISCHARGE_WORD} decision on {finding}: {DISCHARGE_FIELD} names {card_ref}, "
        "which no active guide defines"
        for card_ref in cited
        if card_ref not in cards
    )
    errors.extend(
        f"{DISCHARGE_WORD} decision on {finding}: {DISCHARGE_FIELD} names {card_ref}, "
        "which does not plan this finding"
        for card_ref in cited
        if card_ref in cards and finding not in cards[card_ref].sources
    )
    if errors:
        return errors
    landed = [card_ref for card_ref in cited if card_ref in verified]
    if len(landed) != 1:
        return [
            f"{DISCHARGE_WORD} decision on {finding}: {DISCHARGE_FIELD} must name one "
            "`verified` card carrying the finding's substance and every card that "
            f"cannot converge; {len(landed)} of the {len(cited)} are verified"
        ]
    residue = [card_ref for card_ref in cited if card_ref not in verified]
    for card_ref in residue:
        recorded = outcomes.get(card_ref, set()) - {"not checked"}
        if not recorded or not recorded <= RESIDUE_OUTCOMES:
            state = ", ".join(sorted(recorded)) if recorded else "not checked"
            errors.append(
                f"{DISCHARGE_WORD} decision on {finding}: {card_ref} is {state}, not "
                "`partial` or `failed`, so it is not a card that ran and stopped "
                "short; that is ordinary open work"
            )
    unresolved = sorted(
        card_ref
        for card_ref in planned[finding]
        if card_ref not in verified and card_ref not in residue
    )
    if unresolved:
        errors.append(
            f"{DISCHARGE_WORD} decision on {finding}: {', '.join(unresolved)} is "
            "neither `verified` nor the named card that cannot converge, so the "
            "finding's planned work has not landed; that is ordinary open work"
        )
    return errors


def _one_card_discharge(
    finding: str,
    cited: tuple[str, ...],
    cards: dict[str, Card],
    planned: dict[str, list[str]],
    outcomes: dict[str, set[str]],
) -> list[str]:
    """Admit a one-ref discharge for a finding a single card plans and cannot close.

    The multi-ref rule assumes one card carried the substance beside the cards that cannot converge. A
    finding planned by **one** card whose DoD pinned a value later rounds legitimately moved
    (`…-2115.md#OP-01`: `codex_grants: 2` became 4 across rounds 2-5) has no `verified` card to name, and
    every other decision word refuses it. Both preconditions are re-derived from the graph, not the row: the
    count of cards planning the finding and the sole card's own outcome. `partial` is the one admissible
    state; `failed` and `blocked` are open work, `not checked` is an abstention (so `not checked` then
    `partial` still qualifies, as in `_silent_downgrades`), and `verified` closes the finding without any row.
    """
    (card_ref,) = cited
    if card_ref not in cards:
        return [
            f"{DISCHARGE_WORD} decision on {finding}: {DISCHARGE_FIELD} names "
            f"{card_ref}, which no active guide defines"
        ]
    planning = sorted(planned.get(finding, ()))
    if planning != [card_ref]:
        named = ", ".join(planning) if planning else "no active guide"
        return [
            f"{DISCHARGE_WORD} decision on {finding}: one ref in {DISCHARGE_FIELD} "
            "is admissible only where the graph shows a sole planning card; this "
            f"finding is planned by {named}"
        ]
    recorded = outcomes.get(card_ref, set()) - {"not checked"}
    if recorded != {"partial"}:
        state = ", ".join(sorted(recorded)) if recorded else "not checked"
        return [
            f"{DISCHARGE_WORD} decision on {finding}: the sole planning card "
            f"{card_ref} is {state}, not `partial`, so it is not a card that has "
            "converged as far as it can; that is ordinary open work"
        ]
    return []


def _plan_stamp(guide: str) -> str | None:
    """A guide's own minute stamp as a sortable string, or `None` when it has none."""

    match = PLAN_STAMP.search(guide)
    return f"{match[1]}{match[2]}" if match else None


def _abandoned_findings(
    planned: Mapping[str, list[str]], outcomes: Mapping[str, set[str]]
) -> set[str]:
    """Findings whose every planning card ran, stopped short, and was left there.
    Superseded plans are ignored; each remaining card must be terminal and non-verified, and any verified outcome excludes the finding."""

    abandoned: set[str] = set()
    for finding, card_refs in planned.items():
        if any("verified" in outcomes.get(card_ref, set()) for card_ref in card_refs):
            continue
        stamps = {
            card_ref: _plan_stamp(card_ref.rsplit("#", 1)[0]) for card_ref in card_refs
        }
        dated = [stamp for stamp in stamps.values() if stamp is not None]
        latest = max(dated) if dated else None
        live = [
            card_ref
            for card_ref, stamp in stamps.items()
            if latest is None or stamp is None or stamp >= latest
        ]
        if live and all(
            outcomes.get(card_ref, set()) & TERMINAL_OUTCOMES for card_ref in live
        ):
            abandoned.add(finding)
    return abandoned


def _started_cards(
    root: Path, report: str, ref: str, guide: Artifact
) -> set[str] | None:
    """The cards of ``guide`` a dispatch row or a commit names, or ``None`` unread.

    Read up to the commit whose version of ``report`` first held the row that rejects
    ``ref``, as the parser reads it, so a later cycle's card of the same number changes
    no committed decision. The plan's own commit counts, and so does work that followed
    the plan on a branch this commit did not know. A dispatch row that names no card
    stands for every card of its writers, and one of a joined repair for all.
    """
    toolkit = str(Path(__file__).resolve().parents[1])
    if toolkit not in sys.path:
        sys.path.insert(0, toolkit)

    def lines(*argv: str) -> list[str]:
        shown = _git(root, *argv)
        # `git grep` answers 1 for no match; any other failure proves no start wrong.
        if isinstance(shown, str) or shown.returncode > (argv[0] == "grep"):
            raise LookupError(argv[0])
        return [line for line in shown.stdout.split("\n") if line]

    def versions(path: str) -> list[tuple[str, list[str]]]:
        """Each commit that changed one document, newest first, with the names it used."""
        name = PurePosixPath(path).name
        there = [f":(glob){under}**/{name}" for under in ARTIFACT_ROOTS]
        found: list[tuple[str, list[str]]] = []
        shape = (
            "--full-history",
            "--topo-order",
            "--name-only",
            "--no-renames",
        )
        for line in lines("log", *shape, "--format=%x01%H", "HEAD", "--", *there):
            if line.startswith("\x01"):
                found.append((line[1:], []))
            else:
                found[-1][1].append(line)
        return [version for version in found if version[1]]  # a merge names no path

    def rejects(commit: str, names: list[str]) -> bool:
        for name in names:
            shown = _git(root, "show", "--end-of-options", f"{commit}:{name}")
            if not isinstance(shown, str) and not shown.returncode:
                held = _artifact_from_text(name, shown.stdout)[0]
                return held.active and held.rejected.get(ref, False)
        return False

    def dated() -> str:
        """The first commit of the unbroken run of versions that hold the row."""
        held = takewhile(lambda version: rejects(*version), versions(report))
        return next(reversed([commit for commit, _ in held]), "HEAD")

    try:
        plans = versions(guide.path)
        if not plans:
            return None
        return _cards_started_by(root, dated(), plans[-1][0], guide, lines)
    except LookupError:
        return None


def _cards_started_by(
    root: Path, at: str, planned: str, guide: Artifact, lines: Callable[..., list[str]]
) -> set[str] | None:
    """`_started_cards` between the commit of the plan and ``at``."""
    from tools import tier_honouring

    after = set(lines("rev-list", "--ancestry-path", f"{at}..HEAD"))
    beside = lines("rev-list", "--ancestry-path", "HEAD", f"^{planned}", f"^{at}")
    aside = [commit for commit in beside if commit not in after]
    text = (root / guide.path).read_text(encoding="utf-8")
    cycle = re.findall(
        r"^\*\*(?:First guide|Parent cycle):\*\*.*?([\w.-]+\.md)", text, re.MULTILINE
    )
    names = {PurePosixPath(guide.path).name, *cycle}
    named = [part for name in sorted(names) for part in ("-e", name)]
    ledger = lines("grep", "-h", "-F", *named, at, *aside, "--", "*ledger*.md")
    if not ledger:
        return None
    started: set[str] = set()
    for line in ledger:
        cells = _cells(line)
        if len(cells) != 9 or cells[4] not in {"planned", "repair"}:
            continue
        if _canonical_artifact_path(cells[0].strip("`")) != guide.ref_path:
            continue
        writers, _, own = cells[6].partition(" [")
        if own:
            started.update(re.findall(CARD_TOKEN, own))
        elif cells[1] != "initial":
            return {card.key for card in guide.cards}
        else:
            started.update(
                card
                for agent in tier_honouring.read_plan(text)
                if agent.name in writers.split(",")
                for card in agent.cards
            )
    # A commit of plans, reports and ledgers alone builds no card, whatever it names.
    states = ("docs/cycle-state", f"{TOOLKIT_ROOT}cycle-state", "*ledger*.md")
    kept = (f":(exclude){path}" for path in (*ARTIFACT_PATHSPECS, *states))
    messages = ("log", "--full-history", "--format=%B", at, *aside)
    for line in lines(*messages, "--not", f"{planned}^@", "--", ".", *kept):
        started.update(re.findall(rf"\b{CARD_TOKEN}\b", line.upper()))
    begun = {tier_honouring.normalise_card(card) for card in started}
    return {
        card.key
        for card in guide.cards
        if tier_honouring.normalise_card(card.key.rpartition("#")[2]) in begun
    }


def _unstarted_rejection_refusal(
    root: Path,
    artifact: Artifact,
    ref: str,
    active: Sequence[Artifact],
    cards: Mapping[str, Card],
    planning: Iterable[str],
    outcomes: Mapping[str, set[str]],
) -> str | None:
    """Why the operator's "no" does not close ``ref`` before its cards ran, or ``None``.

    Nobody may have started a card that still plans it, and the operator must have
    rejected everything such a card cites, so no launch takes it up later.
    """
    if not artifact.rejected[ref]:
        return "Confirmed by must quote the operator's words and their date"
    rejected = {name for item in active for name in item.rejected}
    guides = {item.ref_path: item for item in active if item.cards}
    ran = {card for item in active for card in item.results}
    for card in planning:
        if outcomes.get(card, set()) & TERMINAL_OUTCOMES:
            continue
        guide = guides[card.rpartition("#")[0]]
        started = _started_cards(root, artifact.path, ref, guide)
        if started is None:
            return f"no committed ledger shows whether {card} was started"
        if card in started | ran:
            return f"{card} was started: a dispatch row, a commit or a report names it"
        if kept := sorted(set(cards[card].sources) - rejected):
            return f"{card} also plans {', '.join(kept)}"
    return None


def _closed_by_verification(
    card_refs: Iterable[str], outcomes: Mapping[str, set[str]]
) -> bool:
    """Whether some guide's whole planning group of one finding is `verified`.

    `open` reads a finding closed by verification exactly so, and the decision
    conflict reads it too: a `landed` row admitted while the finding's planning
    was abandoned stays admitted once that planning verifies, because the row and
    the verification record one delivery and no planned work is dropped
    (pragmatic v162 CR-01).
    """
    groups: dict[str, list[str]] = defaultdict(list)
    for card_ref in card_refs:
        groups[card_ref.rsplit("#", 1)[0]].append(card_ref)
    return any(
        all("verified" in outcomes.get(card, set()) for card in cards)
        for cards in groups.values()
    )


def _strip_decisions(artifact: Artifact, refused: Iterable[str]) -> None:
    """Drop refused refs from `artifact.decisions` — the one mutation point.

    This is the module's only in-place rewrite of a parsed artifact: **a refusal never doubles as the
    closure it refuses.** A decision row `analyze` turns down (a conflict with a live card, an unresolvable
    or over-bound `landed` delivery commit, failing discharge preconditions) must record no decision, or the
    finding is carried as closed on the strength of the rejected row. It takes an iterable because the
    conflict path refuses a whole set while `landed` and discharge refuse one ref per iteration; order is
    rebuilt in place, never through a set, because `artifact.decisions` is consumed in order.
    """
    dropped = set(refused)
    if not dropped:
        return
    artifact.decisions = [ref for ref in artifact.decisions if ref not in dropped]


_LOWER_CASE_TEST_PATH = re.compile(
    r"(?:\A|/)(?:tests?|__tests__)/|(?:\A|/)test_[^/]*\Z|_test\.[^/]+\Z"
    r"|\.(?:test|spec)\.[^/]+\Z"
)
#: Swift, Java, Kotlin, Scala, C# and Objective-C capitalise the word: `Tests/CoreTests/`,
#: `src/androidTest/`, `ScannerTests.swift`, `ScannerTest.java`. An `ABTests/` is a product.
_INLINE_TEST_PATH = re.compile(
    _LOWER_CASE_TEST_PATH.pattern
    + r"|(?:\A|/)(?:Tests?|[a-z]\w*Test|[\w.-]+(?<!AB)Tests)/"
    r"|\w(?<!AB)Tests\.(?:swift|java|kts?|scala|cs|mm?)\Z"
    r"|\w(?<!AB)Test\.(?:java|kt|scala)\Z"
)
_INLINE_STATE_PATH = re.compile(
    r"docs/(?:plumbrule/)?(?:audits|impl-guides|cycle-state)/"
)
_DEPENDENCY_MANIFEST = re.compile(
    r"(?:\A|/)(?:pyproject\.toml|setup\.(?:py|cfg)|requirements[^/]*\.txt"
    r"|Pipfile(?:\.lock)?|poetry\.lock|uv\.lock|package(?:-lock)?\.json"
    r"|npm-shrinkwrap\.json|yarn\.lock|pnpm-lock\.yaml|composer\.(?:json|lock)"
    r"|Gemfile(?:\.lock)?|go\.(?:mod|sum)|Cargo\.(?:toml|lock)|pubspec\.(?:yaml|lock))\Z"
)


#: The one refusal a list of files answers; `inline_repair_refusal` adds that list.
_UNNAMED = "it changes primary files which the finding's own rows do not name"


def names_path(path: str, text: str, *, tails: bool = False) -> bool:
    """Whether ``text`` names ``path``, or with ``tails`` also by its last parts.

    A last part without an extension (`run`, `check`) is an ordinary word too, so it
    counts only as a whole code span; `./` before a path says nothing.
    """
    parts = path.split("/")
    spelled = ["/".join(parts[at:]) for at in range(len(parts) if tails else 1)]
    if tails and "." not in parts[-1]:
        word = spelled.pop()
        if re.search(rf"`(?:\./)?{re.escape(word)}`", text):
            return True
    either = "|".join(map(re.escape, spelled))
    return bool(
        either and re.search(rf"(?<![\w./-])(?:\./)*(?:{either})(?![\w/-]|\.\w)", text)
    )


def inline_repair_bound(
    numstat: Sequence[tuple[str, str, str]], named: str, section: str = ""
) -> str | None:
    """Why one inline repair's change set exceeds its bound, or ``None``.

    Up to two primary files share the added and removed line budgets;
    the finding must name one of them. A supplementary test may lose at most
    ``INLINE_TEST_REMOVALS`` lines. A named test can be primary when the repair
    changes only tests. Lifecycle artifacts and dependency manifests are excluded.
    ``numstat`` is
    ``(added, removed, path)`` per changed path as Git prints it, so a binary
    path's ``-`` is no number; ``named`` is the text of the finding's own
    `## Findings` and `## Expected effects` rows, or of a card's block; ``section`` is
    what the verifier wrote about that card, where a file name alone is enough.
    A set that stays inside the bound with its capitalised test files counted as
    primary ones passes too: that was the only count until 16.17.0.
    """
    refusal = _bound_refusal(numstat, named, section, _INLINE_TEST_PATH)
    if refusal is None or not _bound_refusal(
        numstat, named, section, _LOWER_CASE_TEST_PATH
    ):
        return None
    return refusal


def _bound_refusal(
    numstat: Sequence[tuple[str, str, str]],
    named: str,
    section: str,
    test_path: re.Pattern[str],
) -> str | None:
    """`inline_repair_bound` with one reading of which changed files are tests."""

    def names(path: str) -> bool:
        return names_path(path, named) or names_path(path, section, tails=True)

    if not numstat:
        return "it changes nothing"
    for _added, _removed, path in numstat:
        if _INLINE_STATE_PATH.match(path) or _DEPENDENCY_MANIFEST.search(path):
            return f"it changes {path}, a lifecycle artifact or dependency manifest"

    tests = [row for row in numstat if test_path.search(row[2])]
    primary = [row for row in numstat if row not in tests]
    if not primary:
        # The test that loses most needs the primary budget, whatever Git's order.
        named_test = max(
            (
                row
                for row in tests
                if names(row[2])
                and all(
                    count.isdigit() and int(count) <= INLINE_REPAIR_LINES
                    for count in row[:2]
                )
            ),
            key=lambda row: int(row[1]),
            default=None,
        )
        if named_test is not None:
            tests.remove(named_test)
            primary.append(named_test)
    if len(tests) > 1 or len(primary) > 2:
        return (
            "it needs more than two primary files or more than one test file; primary: "
            f"{', '.join(row[2] for row in primary) or 'none'}; test: "
            f"{', '.join(row[2] for row in tests) or 'none'}"
        )
    for added, removed, path in tests:
        if (
            not (added.isdigit() and removed.isdigit())
            or int(removed) > INLINE_TEST_REMOVALS
        ):
            return (
                f"it changes {path} without a numeric diff or removes more than "
                f"{INLINE_TEST_REMOVALS} test lines"
            )
    for added, removed, path in primary:
        if not (added.isdigit() and removed.isdigit()):
            return f"it changes {path} without a numeric diff"
    if any(
        sum(int(row[column]) for row in primary) > INLINE_REPAIR_LINES
        for column in (0, 1)
    ):
        return f"its primary files exceed {INLINE_REPAIR_LINES} added or removed lines"
    if primary and not any(names(path) for _, _, path in primary):
        return _UNNAMED
    return None


def finding_rows(
    root: Path, artifacts: Iterable[Artifact], finding_ref: str
) -> tuple[list[str], list[str]]:
    """The cells of ``finding_ref``'s own `## Findings` and `## Expected effects` rows.

    Read from the active report that emits it, through the parser's own visible
    lines; a row that report does not carry is an empty list. A card's row is its
    own block in the guide, and its effect its section in each verification report
    that left it `partial`.
    """
    artifacts = list(artifacts)
    target = _canonical_artifact_path(finding_ref)
    path, _, finding_id = target.rpartition("#")
    source = next(
        (item for item in artifacts if item.active and item.ref_path == path), None
    )
    if source is None:
        return [], []
    try:
        lines = _visible_lines((root / source.path).read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError):
        return [], []
    if CARD_ID.fullmatch(finding_id):

        def block(lines: Iterable[str]) -> list[str]:
            rest = iter(lines)
            for line in rest:
                if re.match(rf"###\s+{finding_id}\b", line):
                    return [
                        line,
                        *takewhile(lambda text: not re.match(r"#{1,3}\s", text), rest),
                    ]
            return []

        said: list[str] = []
        for item in artifacts:
            if item.active and item.verifications.get(target) == "partial":
                try:
                    text = (root / item.path).read_bytes().decode("utf-8")
                except (OSError, UnicodeDecodeError):
                    continue
                said += block(_visible_lines(text))
        return block(lines), said
    finding: list[str] = []
    for line in _finding_sections(lines):
        cells = _cells(line)
        if cells and cells[0] == finding_id:
            finding = cells
            break
    effect: list[str] = []
    for line in _section(lines, "## Expected effects"):
        cells = _cells(line)
        refs = (
            [_canonical_artifact_path(ref) for ref in _extract_refs(cells[0])]
            if cells
            else []
        )
        if refs == [target]:
            effect = cells
            break
    return finding, effect


def _inline_repair_trailers(output: str) -> dict[str, set[str]]:
    """Each commit's `Inline-repair:` refs, from `git log -z INLINE_REPAIR_FORMAT`."""
    carried: dict[str, set[str]] = {}
    for record in output.split("\0"):
        sha, _, values = record.strip("\n").partition("\n")
        refs = {
            _canonical_artifact_path(value.strip())
            for value in values.split("\n")
            if value.strip()
        }
        if sha and refs:
            carried[sha] = refs
    return carried


def inline_repair_refusal(
    root: Path,
    artifacts: Iterable[Artifact],
    finding_ref: str,
    commit: str | None = None,
) -> str | None:
    """Why an inline repair of ``finding_ref`` falls outside its bound, or ``None``.

    ``commit`` is a trailered `landed` delivery commit's full SHA, judged on its
    own changes; without it the staged set is read against ``HEAD``, which is
    what `tools/lifecycle_gate_dispatch.py --inline-repair` checks before it
    commits. Each attempt is judged alone; their number has no limit.
    """
    if commit is None:
        diff = _git(
            root, "diff-index", "--cached", "--numstat", "-z", "--no-renames", "HEAD"
        )
    else:
        diff = _git(
            root,
            "diff-tree",
            "--no-commit-id",
            "--numstat",
            "-r",
            "-z",
            "--no-renames",
            "--root",
            "--end-of-options",
            commit,
        )
    if isinstance(diff, str):
        return diff
    if diff.returncode:
        return f"its change set is unreadable: {diff.stderr.strip()}"
    numstat: list[tuple[str, str, str]] = []
    for record in filter(None, diff.stdout.split("\0")):
        added, _, counted = record.partition("\t")
        removed, _, path = counted.partition("\t")
        numstat.append((added, removed, path))
    finding, effect = finding_rows(root, artifacts, finding_ref)
    named, section = " ".join([*finding, *effect]), ""
    if CARD_ID.fullmatch(finding_ref.rpartition("#")[2]):
        named, section = " ".join(finding), " ".join(effect)
    refusal = inline_repair_bound(numstat, named, section)
    if refusal == _UNNAMED:
        listed = _git(root, "ls-files", "-z")
        tracked = [] if isinstance(listed, str) else listed.stdout.split("\0")
        allowed = [
            path
            for path in tracked
            if path
            and not _INLINE_STATE_PATH.match(path)
            and not _INLINE_TEST_PATH.search(path)
            and (names_path(path, named) or names_path(path, section, tails=True))
        ]
        changed = [row[2] for row in numstat if not _INLINE_TEST_PATH.search(row[2])]
        refusal += (
            f": {', '.join(changed)}; at least one must be among: "
            f"{', '.join(allowed) or 'none, no tracked file is named'}"
        )
    return refusal


def _inline_repair_errors(
    root: Path,
    artifacts: Sequence[Artifact],
    delivered: Sequence[tuple[Artifact, str, str]],
) -> list[str]:
    """Refuse and strip each `landed` row whose `Inline-repair:` commit exceeds its bound.

    One batched trailer read covers every resolved delivery commit, so a commit
    without the trailer — the operator arm, judged exactly as before — costs
    the derivation no Git call of its own.
    """
    if not delivered:
        return []
    shown = _git(
        root,
        "log",
        "--no-walk=unsorted",
        "-z",
        INLINE_REPAIR_FORMAT,
        "--stdin",
        stdin="".join(f"{sha}\n" for _artifact, _ref, sha in delivered),
    )
    if isinstance(shown, str) or shown.returncode:
        reason = shown if isinstance(shown, str) else shown.stderr.strip()
        for artifact, finding_ref, _sha in delivered:
            _strip_decisions(artifact, [finding_ref])
        return [f"{LANDED_WORD} delivery commits' trailers are unreadable: {reason}"]
    carried = _inline_repair_trailers(shown.stdout)
    errors: list[str] = []
    for artifact, finding_ref, sha in delivered:
        refs = carried.get(sha)
        if not refs:
            continue
        if refs != {_canonical_artifact_path(finding_ref)}:
            refusal: str | None = f"its trailer names {', '.join(sorted(refs))}"
        else:
            refusal = inline_repair_refusal(root, artifacts, finding_ref, sha)
        if refusal is None:
            continue
        errors.append(
            f"{artifact.path}: {LANDED_WORD} decision on {finding_ref} names "
            f"{sha[:12]}, an {INLINE_REPAIR_TRAILER} commit outside its bound: "
            f"{refusal}; take the full route"
        )
        _strip_decisions(artifact, [finding_ref])
    return errors


def analyze(root: Path) -> Analysis:
    """Derive the whole lifecycle graph from the artifacts under `root`.

    Parse every discovered artifact, index the active ones, then check what no single artifact can see:
    every card's source finding exists, every outcome, projection and decision names something real, a
    verification covers every card of its guide, and a decision closes only work no active guide plans.

    It also *mutates* what it parsed: a refused decision row is stripped from `artifact.decisions` through
    `_strip_decisions` (the one place), so the refusal cannot double as the closure it refuses.

    It parses the **whole corpus** `_discover` enumerates, with no retained-out side (see `_discover`);
    `_parse_corpus` spreads the parse across processes on a large root, which changes only its cost.

    Returns the artifacts as parsed-and-adjusted plus every error found; writes nothing to disk.
    """
    discovered, discover_errors = _discover(root)
    parsed = _parse_corpus(root, discovered)
    artifacts = [item.artifact for item in parsed]
    parse_errors = [error for item in parsed for error in item.errors]
    parse_errors.extend(_prove_restatements(root, artifacts))
    active = [artifact for artifact in artifacts if artifact.active]
    aliases, identity_errors = finding_identity_aliases(active)
    resolved_findings, resolved_errors = resolved_iv_closures(active, aliases)

    def identity(ref: str) -> str:
        return aliases.get(ref, ref)

    errors = (
        list(discover_errors)
        + parse_errors
        + identity_errors
        + resolved_errors
        + [
            f"{artifact.path}: {error}"
            for artifact in artifacts
            if artifact.active or artifact.handoff
            for error in artifact.errors
        ]
    )
    finding_keys = {
        f"{artifact.ref_path}#{finding}"
        for artifact in active
        for finding in artifact.findings
    }
    cards = {
        card.key: Card(card.key, tuple(identity(ref) for ref in card.sources))
        for artifact in active
        for card in artifact.cards
    }
    planned: dict[str, list[str]] = defaultdict(list)
    for card in cards.values():
        for source in card.sources:
            planned[source].append(card.key)
    verified = {
        card_ref
        for artifact in active
        for card_ref, outcome in artifact.verifications.items()
        if outcome == "verified"
    }
    # Every outcome each card carries anywhere, for both discharge readers. The
    # union is unordered by design, so this is a set per card and not a latest.
    outcomes: dict[str, set[str]] = defaultdict(set)
    for artifact in active:
        for card_ref, outcome in artifact.verifications.items():
            outcomes[card_ref].add(outcome)
    # Findings whose whole planning set ran and stopped short of `verified`. A
    # decision row may close one: the cards are abandoned, not live work.
    abandoned = _abandoned_findings(planned, outcomes)
    # Every `landed` row whose delivery commit resolved, for the one batched
    # inline-repair read after this loop. Resolve all distinct commit tokens in
    # one `cat-file --batch-check` call instead of one `rev-parse` per row.
    delivered: list[tuple[Artifact, str, str]] = []
    landed_batch_error: str | None = None
    landed_resolved: dict[str, str] = {}
    batch_candidates = sorted(
        {
            commit
            for artifact in active
            for commit in artifact.landed.values()
            if commit
            and not any(character.isspace() for character in commit)
            and not commit.startswith("-")
        }
    )
    if batch_candidates:
        resolved_batch = _git(
            root,
            "cat-file",
            "--batch-check=%(objecttype) %(objectname)",
            stdin="".join(f"{commit}^{{commit}}\n" for commit in batch_candidates),
        )
        if isinstance(resolved_batch, str):
            landed_batch_error = resolved_batch
        elif resolved_batch.returncode == 0:
            batch_lines = [line for line in resolved_batch.stdout.split("\n") if line]
            if len(batch_lines) == len(batch_candidates):
                for commit, batch_line in zip(
                    batch_candidates, batch_lines, strict=True
                ):
                    kind, _, full_sha = batch_line.partition(" ")
                    if kind == "commit" and full_sha:
                        landed_resolved[commit] = full_sha
    for artifact in active:
        errors.extend(
            f"{artifact.path}: {error}"
            for error in _validate_scope(artifact, finding_keys)
        )
        for card in artifact.cards:
            errors.extend(
                f"{card.key}: missing source finding {source}"
                for source in card.sources
                if source not in finding_keys
            )
        errors.extend(
            f"{artifact.path}: missing source card {card_ref}"
            for card_ref in (*artifact.results, *artifact.verifications)
            if card_ref not in cards
        )
        errors.extend(
            f"{artifact.path}: missing projected finding {finding_ref}"
            for finding_ref in artifact.projections
            if finding_ref not in finding_keys
        )
        errors.extend(
            f"{artifact.path}: missing decided finding {finding_ref}"
            for finding_ref in artifact.decisions
            if finding_ref not in finding_keys
        )
        # A rejection closes unplanned work. Letting one override a live card would silently drop planned work,
        # so the conflict is an error on both sides. A `discharged` row is the one declared exception, and it buys
        # the exemption only by re-deriving what it claims about the graph. `_abandoned_findings` is a truer
        # reading of the rule's own word, not a second exception: a card every guide left terminal and
        # non-verified is not planned work. A `landed` row agrees with planning `open` reads closed by
        # verification, in either order, so a later `verified` never revokes it; a rejection it contradicts stays.
        conflicted = [
            finding_ref
            for finding_ref in artifact.decisions
            if identity(finding_ref) in planned
            and finding_ref not in artifact.discharges
            and finding_ref not in artifact.narrowed
            and identity(finding_ref) not in abandoned
            and not (
                finding_ref in artifact.landed
                and _closed_by_verification(planned[identity(finding_ref)], outcomes)
            )
        ]
        started = {
            finding_ref: _unstarted_rejection_refusal(
                root,
                artifact,
                finding_ref,
                active,
                cards,
                planned[identity(finding_ref)],
                outcomes,
            )
            for finding_ref in conflicted
            if finding_ref in artifact.rejected
        }
        conflicted = [ref for ref in conflicted if started.get(ref, "") is not None]
        errors.extend(
            f"{artifact.path}: decision on {finding_ref} conflicts with "
            f"{', '.join(sorted(planned[identity(finding_ref)]))}; a rejection closes only "
            "work no active guide plans"
            + (
                f", or cards nobody started: {why}"
                if (why := started.get(finding_ref))
                else ""
            )
            for finding_ref in conflicted
        )
        _strip_decisions(artifact, conflicted)
        for finding_ref, commit in artifact.landed.items():
            if landed_batch_error is not None:
                errors.append(f"{artifact.path}: {landed_batch_error}")
                unresolved_commit = True
            else:
                resolved_sha = landed_resolved.get(commit)
                unresolved_commit = resolved_sha is None
                if resolved_sha is not None:
                    delivered.append((artifact, finding_ref, resolved_sha))
            if not unresolved_commit:
                continue
            errors.append(
                f"{artifact.path}: {LANDED_WORD} decision on {finding_ref} names "
                f"{commit} in {LANDED_FIELDS[0]}, which is not a commit in this "
                "repository; a commit-shaped token is not a commit"
            )
            _strip_decisions(artifact, [finding_ref])
        for finding_ref, cited in artifact.discharges.items():
            refusals = (
                _one_card_discharge(
                    identity(finding_ref), cited, cards, planned, outcomes
                )
                if len(cited) == 1
                else _discharge_errors(
                    identity(finding_ref), cited, cards, planned, verified, outcomes
                )
            )
            if not refusals:
                continue
            errors.extend(f"{artifact.path}: {error}" for error in refusals)
            _strip_decisions(artifact, [finding_ref])
        verification_guides = {
            card_ref.rsplit("#", 1)[0] for card_ref in artifact.verifications
        }
        for guide in verification_guides:
            expected = {
                card_ref for card_ref in cards if card_ref.startswith(f"{guide}#")
            }
            actual = {
                card_ref
                for card_ref in artifact.verifications
                if card_ref.startswith(f"{guide}#")
            }
            if actual != expected:
                errors.append(
                    f"{artifact.path}: Card verification must cover every card in {guide}; "
                    f"expected {sorted(expected)}, got {sorted(actual)}"
                )
    errors.extend(_inline_repair_errors(root, active, delivered))
    return Analysis(
        artifacts, errors, finding_aliases=aliases, resolved_findings=resolved_findings
    )


# Every Git call of this module runs *inside the audited project*, whose configuration and attributes its
# author controls. Git turns several into program execution during operations done purely to read:
# `core.fsmonitor` on index refresh, `core.hooksPath` and `.git/hooks/` on `post-index-change`,
# `filter.<driver>.clean` when a stat-dirty path is re-hashed, and in a partial clone `core.sshCommand` /
# `remote.<name>.uploadpack` on a lazy fetch. All five were measured executing during `check` (CR-01,
# third cycle).
#
# **Deny by default, not a list of known keys**: a list failed twice as Git added surfaces. The two
# entries below close whole classes: `core.hooksPath` covers every hook name and reaches a submodule's
# hooks through `GIT_CONFIG_PARAMETERS`; `GIT_NO_LAZY_FETCH` in `_HOST_GIT_ENVIRONMENT` closes the
# lazy-fetch transport class. What configuration cannot close is *refused* in `guard_changes`: a guarded
# path with a `filter` attribute, a driver name `-c` cannot express, and a nested repository under a
# guarded tree.
#
# `os.devnull` is the portable spelling; the override needs only a value that is not a directory of hook
# scripts, and the refusals above are independent of this line.
_HOST_GIT_CONFIG = ("-c", "core.fsmonitor=false", "-c", f"core.hooksPath={os.devnull}")
_HOST_GIT_ENVIRONMENT = {"GIT_NO_LAZY_FETCH": "1"}


def _git(
    root: Path, *args: str, config: Sequence[str] = (), stdin: str | None = None
) -> subprocess.CompletedProcess[str] | str:
    """Run a git subcommand with a 60-second timeout, insulated from the target repository's executable configuration.
    target repository's executable configuration. Returns process output, timeout text or OS-error text; callers must reject str before reading process fields."""
    environment = {**os.environ, **_HOST_GIT_ENVIRONMENT}
    command = ["git", *_HOST_GIT_CONFIG, *config, "-C", str(root), *args]
    try:
        return subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=60,
            input=stdin,
            shell=False,
            env=environment,
        )
    except subprocess.TimeoutExpired:
        return f"git {args[0]} timed out (60s)"
    except UnicodeDecodeError:
        return f"git {args[0]} returned output that is not valid UTF-8"
    except OSError as e:
        return f"git not found ({e.strerror})"


def _default_base(root: Path) -> tuple[str | None, list[str]]:
    """`HEAD` when the root is a Git work tree that already has a commit.

    Returns the base plus any error that must fail the run, the shape
    `_changed_paths` already uses. Every documented flow passes `--base`
    explicitly, so this only decides what a bare invocation does — and, for
    `_committed_history`, whether any HEAD exists to hold history. Without a
    resolvable `HEAD` there is nothing to compare against and the caller warns
    instead of failing — but a *timed-out* git is not "no HEAD", it is a wedged
    gate. Collapsing the two made a bare `check` print the benign skip warning
    and exit 0 while every guard it names was silently skipped, which is the
    failure the `--root` validation above exists to prevent. A non-zero
    `returncode` from a git that did answer stays "no HEAD".
    """
    inside = _git(root, "rev-parse", "--is-inside-work-tree")
    if isinstance(inside, str):
        return None, [inside]
    if inside.returncode or inside.stdout.strip() != "true":
        return None, []
    head = _git(root, "rev-parse", "--verify", "--quiet", "HEAD")
    if isinstance(head, str):
        return None, [head]
    if head.returncode:
        return None, []
    return "HEAD", []


def _resolve_base(root: Path, base: str) -> tuple[str | None, list[str]]:
    """Resolve an explicit `--base` to the commit object it names, once.

    `_changed_paths` and `_active_at_ref` take `base` as a bare revision for `git diff` / `git show`.
    Resolving it with `git rev-parse --verify` (as `_default_base` does for `HEAD`) proves it a real commit
    before either call site sees it (CR-06). `main`'s leading-dash rejection refuses an option-shaped `--base`
    earlier, but `--end-of-options` keeps this call safe independently of that ordering: a value starting
    with `-` fails as "not a valid object name" instead of being consumed as an option.
    """
    resolved = _git(
        root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}"
    )
    if isinstance(resolved, str):
        return None, [resolved]
    if resolved.returncode:
        return None, [
            f"--base {base!r} does not resolve to a commit: {resolved.stderr.strip()}"
        ]
    return resolved.stdout.strip(), []


def _status_paths(output: str) -> set[str]:
    """Read `git status --porcelain=v1 -z` records.

    `-z` disables path quoting, so a path holding a space or a non-ASCII
    character survives verbatim. A rename or copy record is followed by one
    extra NUL-separated record carrying the original path; both ends are
    reported — the new file needs the Handoff check, the old one is a
    disappearing committed artifact.
    """
    paths: set[str] = set()
    records = output.split("\0")
    index = 0
    while index < len(records):
        record = records[index]
        index += 1
        if len(record) < 4:
            continue
        paths.add(record[3:])
        if record[0] in "RC" or record[1] in "RC":
            if index < len(records) and records[index]:
                paths.add(records[index])
            index += 1
    return paths


@dataclass(frozen=True)
class _IndexStatus:
    index: str
    worktree: str
    path: str
    source_path: str | None = None


def _porcelain_entries(output: str) -> tuple[_IndexStatus, ...]:
    """Parse ``git status --porcelain=v1 -z`` without line/path guessing."""

    entries: list[_IndexStatus] = []
    records = output.split("\0")
    index = 0
    while index < len(records):
        record = records[index]
        index += 1
        if not record:
            continue
        if len(record) < 4 or record[2] != " ":
            raise ValueError(f"malformed porcelain status record {record!r}")
        staged, worktree, path = record[0], record[1], record[3:]
        source: str | None = None
        if staged in "RC" or worktree in "RC":
            if index >= len(records) or not records[index]:
                raise ValueError(f"rename/copy status for {path!r} omits its source")
            source = records[index]
            index += 1
        entries.append(_IndexStatus(staged, worktree, path, source))
    return tuple(entries)


def _safe_staged_path(path: str) -> str | None:
    """Return a refusal for a path that is not one repository-relative key."""

    if not path or "\0" in path or "\\" in path:
        return "path is empty, NUL-bearing, or not POSIX-normalized"
    parsed = PurePosixPath(path)
    if parsed.is_absolute() or path != parsed.as_posix():
        return "path is absolute or not normalized"
    if any(part in ("", ".", "..") for part in parsed.parts):
        return "path escapes or aliases the repository root"
    return None


def _staged_status(root: Path) -> tuple[tuple[_IndexStatus, ...], list[str]]:
    """Read staged, unstaged, untracked, rename, delete and typechange state."""

    prefix, errors = _worktree_prefix(root)
    if errors:
        return (), errors
    status = _git(
        root, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", "."
    )
    if isinstance(status, str):
        return (), [status]
    if status.returncode:
        return (), [f"cannot read staged/worktree status: {status.stderr.strip()}"]
    try:
        raw = _porcelain_entries(status.stdout)
    except ValueError as error:
        return (), [str(error)]

    def local(path: str) -> str | None:
        if not prefix:
            return path
        return path[len(prefix) :] if path.startswith(prefix) else None

    entries: list[_IndexStatus] = []
    for entry in raw:
        path = local(entry.path)
        source = local(entry.source_path) if entry.source_path is not None else None
        if path is None or (entry.source_path is not None and source is None):
            errors.append(
                f"foreign status path outside --root: {entry.path}"
                + (f" (source {entry.source_path})" if entry.source_path else "")
            )
            continue
        entries.append(_IndexStatus(entry.index, entry.worktree, path, source))
    return tuple(entries), errors


def _index_entry(
    root: Path, path: str
) -> tuple[tuple[str, str, str] | None, str | None]:
    """Return ``(mode, object, stage)`` for one exact index path."""

    listed = _git(root, "ls-files", "--stage", "-z", "--", path)
    if isinstance(listed, str):
        return None, listed
    if listed.returncode:
        return None, f"cannot inspect index entry {path}: {listed.stderr.strip()}"
    records = [record for record in listed.stdout.split("\0") if record]
    exact: list[tuple[str, str, str]] = []
    for record in records:
        header, separator, record_path = record.partition("\t")
        fields = header.split()
        if not separator or len(fields) != 3:
            return None, f"malformed index entry for {path}: {record!r}"
        if record_path == path:
            exact.append((fields[0], fields[1], fields[2]))
    if len(exact) != 1:
        return None, f"index path {path} resolves to {len(exact)} entries"
    return exact[0], None


def _index_text(root: Path, path: str) -> tuple[str | None, str | None]:
    """Read the staged blob, never the worktree copy."""

    shown = _git(root, "show", "--end-of-options", f":{path}")
    if isinstance(shown, str):
        return None, shown
    if shown.returncode:
        return None, f"cannot read staged blob {path}: {shown.stderr.strip()}"
    return shown.stdout, None


def _artifact_from_text(path: str, content: str) -> tuple[Artifact, str]:
    """Use the guard's CommonMark reader to derive only a staged blob's shape."""

    raw, lines, quoted = _reader_visible(content)
    swallowed = _swallowed_lifecycle(raw, quoted)
    lines = _drop_quoted(lines, quoted)
    artifact = Artifact(path)
    _parse_handoff(lines, artifact)
    if "## Triage notes" in content:
        _parse_triage(lines, artifact)
    _parse_not_read_recovery(lines, artifact)
    _parse_findings(lines, artifact)
    _parse_iv_carry(lines, artifact)
    _parse_cards(lines, artifact)
    artifact.attempted_card_subset, artifact.attempted_card_subset_errors = (
        _parse_attempted_card_subset(lines)
    )
    _parse_projection(lines, artifact)
    _parse_decisions(lines, artifact)
    _parse_restatement(lines, artifact)
    _parse_effects(lines, artifact)
    artifact.results = _parse_outcomes(
        lines,
        artifact,
        "## Card results",
        {"implemented", "failed", "skipped", "blocked"},
    )
    artifact.verifications = _parse_outcomes(
        lines,
        artifact,
        "## Card verification",
        {"verified", "partial", "failed", "not checked", "blocked"},
    )
    _parse_repair_invocations(lines, artifact)
    shapes = [
        name
        for name, present in (
            ("handoff", bool(artifact.handoff)),
            ("findings", bool(artifact.findings)),
            ("cards", bool(artifact.cards)),
            ("projection", bool(artifact.projections)),
            ("decisions", bool(artifact.decisions)),
            ("effects", bool(artifact.effects)),
            ("results", bool(artifact.results)),
            ("verifications", bool(artifact.verifications)),
            ("swallowed", bool(swallowed)),
        )
        if present
    ]
    return artifact, "+".join(shapes) or "no lifecycle shape"


def _lifecycle_path(path: str) -> bool:
    return path.endswith(".md") and path.startswith(ARTIFACT_ROOTS)


def _named_lifecycle_role(path: str) -> StagedRole | None:
    name = PurePosixPath(path).name.casefold()
    if "-verify-report-" in name:
        return StagedRole.VERIFICATION
    if "-impl-report-" in name:
        return StagedRole.IMPLEMENTATION
    if name.endswith("-goal.md") or name.startswith("review-cycle-delivery-"):
        return StagedRole.GUIDE_PACKAGE
    if "impl-guide" in name:
        return StagedRole.GUIDE_PACKAGE
    if any(word in name for word in ("outcome", "decision", "merge", "projection")):
        return StagedRole.OUTCOME_DECISION_MERGE
    return None


def _classify_lifecycle(
    path: str, content: str, *, committed: bool = False
) -> tuple[StagedRole, str, str]:
    """Derive a staged blob's role, refusing a blob the reader cannot parse.

    `committed` says the path is committed history: active at HEAD. Its
    attempted-card field is then history and no parse failure — `check`'s
    immutability guard is what refuses the edit — while the field problems of a
    staged-new blob, or of an inactive stub being completed, refuse like any
    other. The default is the strict reading.
    """
    artifact, shape = _artifact_from_text(path, content)
    if artifact.not_read_recovery and not committed:
        raise ValueError("not-read-recovery reports are historical only")
    refusals = [
        *artifact.errors,
        *([] if committed else artifact.attempted_card_subset_errors),
    ]
    if refusals:
        raise ValueError("; ".join(refusals))
    has_cards = bool(artifact.cards)
    has_results = bool(artifact.results)
    has_verifications = bool(artifact.verifications)
    has_decision_shape = bool(artifact.decisions or artifact.projections)
    structural = sum((has_cards, has_results, has_verifications, has_decision_shape))
    if structural > 1:
        return (
            StagedRole.AMBIGUOUS,
            shape,
            "incompatible lifecycle shapes select the full Markdown-reader superset",
        )
    if has_verifications:
        return StagedRole.VERIFICATION, shape, "Card verification shape in staged blob"
    if has_results:
        return StagedRole.IMPLEMENTATION, shape, "Card results shape in staged blob"
    if has_cards:
        return StagedRole.GUIDE_PACKAGE, shape, "card-definition shape in staged blob"
    if has_decision_shape:
        return (
            StagedRole.OUTCOME_DECISION_MERGE,
            shape,
            "decision/projection shape in staged blob",
        )
    named = _named_lifecycle_role(path)
    if named is not None and artifact.handoff:
        return named, shape, "path role corroborated by staged parse shape"
    if artifact.findings:
        if all(finding.startswith("EFF-") for finding in artifact.findings):
            return (
                StagedRole.OUTCOME_DECISION_MERGE,
                shape,
                "effect-finding source shape in staged blob",
            )
        return StagedRole.SOURCE, shape, "finding-source shape in staged blob"
    return (
        StagedRole.UNKNOWN,
        shape,
        "unsupported lifecycle shape selects the full safe superset",
    )


# Suffixes whose bytes a runtime executes or loads as configuration.
_EXECUTABLE_SUFFIXES = frozenset(
    {
        ".cjs",
        ".js",
        ".json",
        ".mjs",
        ".py",
        ".sh",
        ".toml",
        ".ts",
        ".tsx",
        ".yaml",
        ".yml",
    }
)


# A consumer's program languages this toolkit neither runs nor gates. Alone they
# stay `unknown` like the consumer's own source; kept as text they are named.
_PROGRAM_TEXT_SUFFIXES = _EXECUTABLE_SUFFIXES | frozenset(
    {
        ".bash",
        ".c",
        ".cpp",
        ".cs",
        ".dart",
        ".go",
        ".java",
        ".jsx",
        ".kt",
        ".kts",
        ".m",
        ".php",
        ".pl",
        ".rb",
        ".rs",
        ".swift",
        ".zsh",
    }
)


def _named_program(path: str) -> bool:
    """Whether a `.txt` name keeps a program's own suffix (`probe.swift.txt`).

    Asystent's a714ccd committed three `read.py.txt`-shaped programs as
    `unknown`, which the hook never refuses. The reading is path-only, so a
    deletion or a rename source is covered too.
    """

    pure = PurePosixPath(path)
    return (
        pure.suffix.casefold() == ".txt"
        and PurePosixPath(pure.stem).suffix.casefold() in _PROGRAM_TEXT_SUFFIXES
    )


def _fallback_role(path: str) -> StagedRole:
    if _lifecycle_path(path):
        return StagedRole.UNKNOWN
    suffix = PurePosixPath(path).suffix.casefold()
    if suffix == ".md":
        return StagedRole.DOCUMENTATION
    if suffix in _EXECUTABLE_SUFFIXES or _named_program(path):
        return StagedRole.EXECUTABLE
    return StagedRole.UNKNOWN


# `round_close.retain` produces one flat, bounded directory per delivery round;
# older cycles can retain a bounded root JSON, and `observe`/`ledger-init`
# retain the O(0) open set under `round-0/` before
# any round is spent. Neither a docs-wide nor an extension-wide exemption
# describes those producers.
_RETAINED_EVIDENCE_PATH = re.compile(
    r"docs/(?:plumbrule/)?cycle-state/evidence/"
    r"(?:round-(?:0|[1-9][0-9]*)/[A-Za-z0-9][A-Za-z0-9_.-]*\.(?:json|txt|md)|"
    r"[A-Za-z0-9][A-Za-z0-9_.-]*\.json)\Z"
)
_RETAINED_EVIDENCE_BYTES = 256 * 1024
# Any path under an evidence tree, at any depth: reproduction programs live in
# nested directories (`evidence/<topic>/repro/`) the flat round-N branch never
# reads, so an unknown `.txt` there is asked what its staged bytes are.
_EVIDENCE_TREE_PATH = re.compile(r"docs/(?:plumbrule/)?cycle-state/evidence/.+")


def _retained_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value: dict[str, object] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON key {key!r}")
        value[key] = item
    return value


def _retained_json_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON constant {value}")


def _shell_script(content: str) -> bool:
    """A shebang, or a first command only a shell program opens with."""

    stripped = content.lstrip("\ufeff \t\r\n")
    # Shell comments may precede the first command; keep shebangs significant.
    shell_prefix = re.sub(r"\A(?:#(?!!)[^\n]*(?:\n|$)[ \t\r\n]*)+", "", stripped)
    return shell_prefix.startswith("#!") or bool(
        re.match(
            r"(?:set\s+-[A-Za-z]|(?:export|readonly)\s+[A-Za-z_]\w*=|"
            r"(?:echo|printf|exec|eval|source|curl|wget|chmod|rm|cp|mv|mkdir|touch|"
            r"python[0-9.]*|node|bash|sh|zsh|cd|git|npm|npx|pnpm|yarn|make|pytest|"
            r"uv|swift|xcodebuild|flutter|dart|cargo)\s)",
            shell_prefix,
        )
    )


def _retained_script(content: str) -> bool:
    """Conservatively keep recognizable programs out of the data-only class."""

    stripped = content.lstrip("\ufeff \t\r\n")
    # Retained gate output uses this exact one-line exit receipt. It contains
    # only data, although Python also parses it as an assignment.
    if re.fullmatch(r"exit=[0-9]{1,3}\s*", stripped):
        return False
    if _shell_script(stripped):
        return True
    try:
        program = ast.parse(stripped)
    except (SyntaxError, ValueError, RecursionError):
        return False
    # Bare names, constants and literal data are ordinary output. Assignments,
    # imports, control flow, definitions and calls are executable/configuration
    # syntax even when somebody saves them without a shebang as `receipt.txt`.
    return any(
        isinstance(node, ast.Call)
        or (isinstance(node, ast.stmt) and not isinstance(node, (ast.Expr, ast.Pass)))
        for node in ast.walk(program)
    )


def _classify_retained_evidence(
    root: Path, path: str, mode: str, blob: str
) -> tuple[StagedRole, str, str]:
    """Validate staged data without evaluating any retained command or claim."""

    if mode == "100755":
        return StagedRole.EXECUTABLE, "executable mode", "retained path is executable"
    if _named_program(path):
        # Swift or TypeScript bytes match neither script reading below, so the
        # name decides before the content could file the program as data.
        return StagedRole.EXECUTABLE, "program name", "retained path names a program"
    measured = _git(root, "cat-file", "-s", blob)
    if isinstance(measured, str):
        raise ValueError(measured)
    if measured.returncode:
        raise ValueError(f"cannot measure staged blob: {measured.stderr.strip()}")
    size = int(measured.stdout.strip())
    if size < 0 or size > _RETAINED_EVIDENCE_BYTES:
        raise ValueError(
            f"staged evidence exceeds the {_RETAINED_EVIDENCE_BYTES} byte limit"
        )
    content, error = _index_text(root, path)
    if error or content is None:
        raise ValueError(error or "staged evidence is unreadable")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", content):
        raise ValueError("staged evidence contains unsafe control bytes")
    if _retained_script(content):
        return (
            StagedRole.EXECUTABLE,
            "recognized script syntax",
            "retained path contains a script",
        )
    if path.endswith(".json"):
        try:
            value = json.loads(
                content,
                object_pairs_hook=_retained_json_object,
                parse_constant=_retained_json_constant,
            )
        except (ValueError, RecursionError) as json_error:
            raise ValueError(f"invalid retained JSON: {json_error}") from json_error
        if not isinstance(value, (dict, list)):
            raise ValueError("retained JSON must be an object or array")
        pending = [(value, 0)]
        while pending:
            node, depth = pending.pop()
            if depth > 64:
                raise ValueError("retained JSON exceeds 64 nesting levels")
            if isinstance(node, float) and not math.isfinite(node):
                raise ValueError("retained JSON contains a non-finite number")
            if isinstance(node, (dict, list)):
                children = node.values() if isinstance(node, dict) else node
                pending.extend((child, depth + 1) for child in children)
    return (
        StagedRole.RETAINED_EVIDENCE,
        "bounded retained data",
        "validated retained evidence selects Markdown, integrity and lifecycle readers",
    )


def _gates_for_path_role(path: str, role: StagedRole) -> tuple[GateId, ...]:
    if role == StagedRole.UNKNOWN and _lifecycle_path(path):
        return _MARKDOWN_FULL
    return _ROLE_GATES[role]


def _evidence_script(root: Path, path: str) -> bool:
    """Whether an unknown evidence-tree `.txt` holds a recognizable program.

    Unreadable or oversized bytes answer no, which keeps the path `unknown` —
    a role that already selects every integration gate, so nothing is admitted.
    """

    suffix = PurePosixPath(path).suffix.casefold()
    if suffix != ".txt" or not _EVIDENCE_TREE_PATH.fullmatch(path):
        return False
    content, error = _index_text(root, path)
    if error or content is None or len(content) > _RETAINED_EVIDENCE_BYTES:
        return False
    return _retained_script(content)


# The checkout this planner was loaded from, compared by resolved path and never
# by anything a target carries: a target may plant `tools/` and `references/`
# files with exactly this toolkit's names.
_TOOLKIT_CHECKOUT = Path(__file__).resolve().parents[1]


def _ordered_gates(gates: Iterable[GateId], root: Path) -> tuple[GateId, ...]:
    selected = set(gates)
    # This toolkit's own Python integration suite already reads every Markdown
    # contract module, so on this checkout keeping both would duplicate the work.
    # Another repository's integration gate reads none of them: there the
    # role-selected readers stay beside it.
    if GateId.PYTHON_INTEGRATION in selected and root.resolve() == _TOOLKIT_CHECKOUT:
        selected.difference_update(
            gate for gate in GateId if gate.value.startswith("markdown-")
        )
    selected.add(GateId.LOSSLESS)
    return tuple(gate for gate in _GATE_ORDER if gate in selected)


def derive_staged_gate_plan(
    root: Path, requested_paths: Sequence[str] | None = None
) -> StagedGatePlan:
    """Derive a gate plan from the index; execute nothing and persist nothing.

    Every staged lifecycle path is classified by role and selects only the
    gates that role can fail.  The route that read no roles and ran every
    Markdown gate on every path was the control this plan was measured against;
    it is gone, so there is no arm to select and no fallback to take.
    """

    root = root.resolve()
    entries, status_errors = _staged_status(root)
    refusals = list(status_errors)
    for entry in entries:
        refusals.extend(
            f"foreign/unsafe path {path!r}: {error}"
            for path in (entry.path, entry.source_path)
            if path is not None and (error := _safe_staged_path(path))
        )
        if entry.index == "?":
            refusals.append(
                f"untracked path {entry.path}: stage or remove it before planning"
            )
        if entry.worktree not in (" ", "?"):
            refusals.append(
                f"unstaged path {entry.path}: worktree status {entry.worktree!r} "
                "would differ from the staged measurement"
            )

    staged = tuple(entry for entry in entries if entry.index not in (" ", "?"))
    staged_paths = tuple(entry.path for entry in staged)
    if requested_paths is not None:
        requested = tuple(requested_paths)
        if len(set(requested)) != len(requested):
            refusals.append("requested staged paths contain duplicates")
        refusals.extend(
            f"foreign/unsafe requested path {path!r}: {error}"
            for path in requested
            if (error := _safe_staged_path(path))
        )
        missing = sorted(set(requested) - set(staged_paths))
        omitted = sorted(set(staged_paths) - set(requested))
        refusals.extend(
            f"unstaged or foreign requested path {path}: not present in the index change set"
            for path in missing
        )
        if omitted:
            refusals.append(
                "foreign staged work is outside the requested plan: "
                + ", ".join(omitted)
            )
    if not staged:
        refusals.append(
            "no staged paths; a role plan cannot be derived from unstaged state"
        )
    if refusals:
        return StagedGatePlan("refused", (), (), tuple(sorted(set(refusals))))
    # Only a staged `M` lifecycle entry asks HEAD whether it is history, and
    # `HEAD:<path>` resolves from the work-tree root, so the prefix is read once
    # and only when one exists.
    head_prefix = ""
    if any(entry.index == "M" and _lifecycle_path(entry.path) for entry in staged):
        head_prefix, prefix_errors = _worktree_prefix(root)
        if prefix_errors:
            return StagedGatePlan("refused", (), (), tuple(sorted(set(prefix_errors))))

    evidence: list[StagedPathEvidence] = []
    selected_gates: list[GateId] = []
    safe_superset = False
    for entry in staged:
        if entry.index in ("U",) or entry.worktree == "U":
            refusals.append(f"unmerged staged path {entry.path} has no safe gate route")
            continue
        if entry.index == "T":
            refusals.append(
                f"typechanged staged path {entry.path}: parser and executable identity are unsafe"
            )
            continue
        if entry.index == "D":
            role = _fallback_role(entry.path)
            selected_gates.extend(_gates_for_path_role(entry.path, role))
            safe_superset = True
            evidence.append(
                StagedPathEvidence(
                    entry.path,
                    "deleted",
                    role,
                    "index has no blob",
                    "deletion selects the full safe superset for the former path class",
                )
            )
            continue

        index_entry, index_error = _index_entry(root, entry.path)
        if index_error or index_entry is None:
            refusals.append(index_error or f"missing index entry for {entry.path}")
            continue
        mode, _object, stage = index_entry
        if stage != "0" or mode not in ("100644", "100755"):
            refusals.append(
                f"parser-failed {entry.path}: unsupported index mode/stage {mode}/{stage}"
            )
            continue

        if _RETAINED_EVIDENCE_PATH.fullmatch(entry.path):
            try:
                role, shape, reason = _classify_retained_evidence(
                    root, entry.path, mode, _object
                )
            except ValueError as error:
                refusals.append(f"invalid retained evidence {entry.path}: {error}")
                continue
        elif _lifecycle_path(entry.path):
            content, content_error = _index_text(root, entry.path)
            if content_error or content is None:
                refusals.append(
                    f"parser-failed {entry.path}: {content_error or 'staged blob unreadable'}"
                )
                continue
            # The index column is the index-against-HEAD comparison, so `M` is
            # the one status whose path HEAD already carries; `A`, `R` and `C`
            # stage a path HEAD lacks, and those are held to the new contract.
            # HEAD carrying the path is not yet history: only a path active
            # there is, exactly as `check` reads it, so an `M` is asked.
            committed = False
            if entry.index == "M":
                history = _active_at_head(root, head_prefix, entry.path)
                if isinstance(history, str):
                    refusals.append(f"{entry.path}: {history}")
                    continue
                committed = history
            try:
                role, shape, reason = _classify_lifecycle(
                    entry.path, content, committed=committed
                )
            except (
                Exception
            ) as error:  # parser failures are a refusal, never a fallback
                refusals.append(f"parser-failed {entry.path}: {error}")
                continue
        else:
            role = _fallback_role(entry.path)
            shape = "non-lifecycle repository path"
            reason = (
                "recognized executable path selects the full integration block"
                if role == StagedRole.EXECUTABLE
                else "documentation path selects the full Markdown-reader safe superset"
                if role == StagedRole.DOCUMENTATION
                else "unknown path selects the generic full safe superset"
            )
            if role == StagedRole.UNKNOWN and _evidence_script(root, entry.path):
                role = StagedRole.EXECUTABLE
                shape = "evidence text blob"
                reason = "recognized script syntax"
        selected_gates.extend(_gates_for_path_role(entry.path, role))
        if role in (StagedRole.UNKNOWN, StagedRole.AMBIGUOUS, StagedRole.DOCUMENTATION):
            safe_superset = True

        if entry.source_path is not None:
            old_role = _fallback_role(entry.source_path)
            selected_gates.extend(_gates_for_path_role(entry.source_path, old_role))
            safe_superset = True
            reason += (
                f"; {entry.index} from {entry.source_path} adds its full safe superset"
            )
        evidence.append(
            StagedPathEvidence(entry.path, entry.index, role, shape, reason, _object)
        )

    if refusals:
        return StagedGatePlan(
            "refused", (), tuple(evidence), tuple(sorted(set(refusals)))
        )
    return StagedGatePlan(
        "safe-superset" if safe_superset else "exact",
        _ordered_gates(selected_gates, root),
        tuple(evidence),
        (),
    )


def _worktree_prefix(root: Path) -> tuple[str, list[str]]:
    """Where `--root` sits inside the Git work tree, as a path prefix.

    `git diff --name-only` and `git status --porcelain` print **repository-root-relative** paths, while
    `_discover` and `parse_artifact` produce `--root`-relative ones; the namespaces coincide only when
    `--root` is the work-tree root. Below it they never intersect, so the silent-downgrade and Handoff guards
    compared nothing and `check` printed `ok` (v12 `CR-03`) while the immutability guard still fired.

    Normalising was chosen over refusing a non-root `--root`: `open-threads/SKILL.md` runs
    `check --root <root>` for operator-named roots that need not be work-tree roots. The prefix is resolved
    once and every reported path is rewritten into `--root`'s namespace. `--show-prefix` prints `""` at the
    root and `sub/dir/` below it; only the newline is stripped, since a directory name may end in a space.
    """
    prefix = _git(root, "rev-parse", "--show-prefix")
    if isinstance(prefix, str):
        return "", [prefix]
    if prefix.returncode:
        return "", [
            f"cannot locate --root inside the Git work tree: {prefix.stderr.strip()}"
        ]
    return prefix.stdout.rstrip("\n"), []


def _tracked_artifacts(root: Path) -> tuple[set[str], list[str]]:
    """Every lifecycle path Git already tracks under `--root`, **`--root`-relative**.

    Not repo-root-relative: `_git` runs `git -C <root>` and `ls-files` prints
    cwd-relative paths, so this result is *already* in the namespace everything
    downstream reads. It must not be passed through `_under_root`, which owns
    that rule and the measurement behind it.

    The base comparison only ever *visits* changed paths, so on a clean tree it
    visits none — which is indistinguishable, from inside `guard_changes`, from
    a comparison whose two namespaces do not intersect at all. This call
    supplies the missing half: the artifacts Git can see. Together with the
    changed set it answers "how many of the artifacts I discovered is the base
    comparison even able to reach", which is the number `check` reports and the
    number the non-vacuity rule tests.
    """
    listed = _git(root, "ls-files", "-z", "--", *ARTIFACT_PATHSPECS)
    if isinstance(listed, str):
        return set(), [listed]
    if listed.returncode:
        return set(), [f"cannot list tracked artifacts: {listed.stderr.strip()}"]
    return {record for record in listed.stdout.split("\0") if record}, []


def _under_root(paths: set[str], prefix: str) -> set[str]:
    """Rewrite repository-root-relative paths into `--root`'s namespace.

    **Only `git diff` and `git status` output belongs here.** `diff --name-only` and `status --porcelain`
    print repo-root-relative paths whatever `-C` says, while `ls-files` prints cwd-relative ones, so under
    `git -C <root>` the tracked set is already in this namespace; rewriting it stripped the prefix twice,
    dropped every path and hard-failed the non-vacuity rule on a healthy tree (`IV-01`, `IV-03`).

    A path outside the prefix is dropped: `_discover` never saw it, and keeping it would put a path of the
    other namespace into a set every guard reads as `--root`-relative. The calls are pathspec-scoped to
    `<root>/docs/…`, so in practice nothing is dropped; the filter makes that a fact.
    """
    if not prefix:
        return set(paths)
    return {path[len(prefix) :] for path in paths if path.startswith(prefix)}


def _changed_paths(
    root: Path, base: str, config: Sequence[str] = ()
) -> tuple[set[str], list[str]]:
    """Enumerate every artifact path touched since `base`, both rename ends.
    It disables rename and relative rewriting, includes typechanges, and keeps filter overrides local to content-hashing calls."""
    errors: list[str] = []
    changed = _git(
        root,
        "diff",
        "--name-only",
        "-z",
        "--no-renames",
        "--no-relative",
        "--diff-filter=AMDRT",
        "--end-of-options",
        base,
        "--",
        *ARTIFACT_PATHSPECS,
        config=config,
    )
    if isinstance(changed, str):
        return set(), [changed]
    if changed.returncode:
        return set(), [f"cannot compare with {base}: {changed.stderr.strip()}"]
    paths = {record for record in changed.stdout.split("\0") if record}
    status = _git(
        root,
        "status",
        "--porcelain=v1",
        "-z",
        "--untracked-files=all",
        "--",
        *ARTIFACT_PATHSPECS,
        config=config,
    )
    if isinstance(status, str):
        errors.append(status)
    elif status.returncode:
        errors.append(f"cannot read Git status: {status.stderr.strip()}")
    else:
        paths.update(_status_paths(status.stdout))
    return paths, errors


def _active_at_ref(root: Path, base: str, path: str) -> tuple[bool, list[str]]:
    """Was `path` an active lifecycle artifact at `base`?

    Returns the answer plus any error that must fail the run, the shape
    `_default_base` and `_changed_paths` already use. Three outcomes hide
    behind one `git show` and only one of them is a safe "no": the path was
    absent at `base` (git answered, non-zero), the path is there and readable,
    and a *wedged* git that never answered at all. Collapsing the third into
    "not active" disabled the immutability guard in silence — measured on the
    same tree with the same tampered committed artifact, a healthy git exits 1
    with the immutability ERROR and a wedged `git show` exits 0, prints `ok`,
    and leaves stderr empty. A timeout is an error, never an answer; a
    non-zero `returncode` from a git that did answer stays "not active", the
    same line `_default_base` draws.
    """
    shown = _git(root, "show", "--end-of-options", f"{base}:{path}")
    if isinstance(shown, str):
        return False, [shown]
    if shown.returncode:
        return False, []
    artifact = Artifact(path)
    _source, visible, quoted = _reader_visible(shown.stdout)
    _parse_handoff(_drop_quoted(visible, quoted), artifact)
    return artifact.active, []


def _silent_downgrades(
    changed: set[str], current: dict[str, Artifact], analysis: Analysis
) -> list[str]:
    """Reject a downgrade of a committed-`verified` card no finding row names.

    Closure unions outcomes without ordering, so a later `failed`, `partial` or `blocked` cannot reopen a
    closed finding alone. The base comparison supplies the order: a changed report that downgrades a card an
    unchanged committed report marked `verified` must carry each regression in a `## Findings` row, an
    `IV-nn` row naming the card in a cell that *is* its exact `path#IMPL-nn` ref or bare ID, in any column.
    Accepting any finding row, a mention anywhere in a row, or any finding ID each licensed an unnamed
    regression, and every loss is silent because `open` derives closure from rows alone. A card ID is unique
    only within its guide, so the bare form is accepted only for the single-guide case (committed reports use
    it); a report downgrading across more than one guide names each by exact ref. `not checked` is absent on
    purpose: abstaining contradicts nothing. Only changed artifacts are named, so the error is always fixable
    in the file being written.
    """
    closed = _verified_card_refs(
        artifact for artifact in analysis.artifacts if artifact.path not in changed
    )
    errors: list[str] = []
    for path in sorted(changed):
        artifact = current.get(path)
        if artifact is None or not artifact.active:
            continue
        downgraded = sorted(
            card_ref
            for card_ref, outcome in artifact.verifications.items()
            if outcome in {"failed", "partial", "blocked"} and card_ref in closed
        )
        multi_guide = len({card_ref.rsplit("#", 1)[0] for card_ref in downgraded}) > 1
        for card_ref in downgraded:
            if card_ref in artifact.downgrade_refs:
                continue
            if (
                not multi_guide
                and card_ref.rsplit("#", 1)[1] in artifact.downgrade_refs
            ):
                continue
            suffix = (
                " by exact ref — a bare ID collides across the guides this "
                "report downgrades"
                if multi_guide
                else ""
            )
            errors.append(
                f"{path}: downgrades verified {card_ref}; reopening a "
                f"verified card requires an IV finding row naming it{suffix}"
            )
    return errors


def _verified_card_refs(artifacts: Iterable[Artifact]) -> set[str]:
    """Card refs an active artifact among `artifacts` marked `verified`.

    The caller chooses which artifacts count as committed: `_silent_downgrades`
    passes every one outside its `changed` set, and
    `_committed_verified_card_refs` the reports active at HEAD, at their
    committed bytes, for both the guard's and draft preflight's repair rule.
    """
    return {
        card_ref
        for artifact in artifacts
        if artifact.active
        for card_ref, outcome in artifact.verifications.items()
        if outcome == "verified"
    }


def _committed_verified_card_refs(
    root: Path, current: Mapping[str, Artifact]
) -> tuple[set[str], list[str]]:
    """Card refs a report active at HEAD marked `verified`, read at HEAD.

    The history a `/start-impl` repair recommendation is judged against, one answer for every `--base` and
    working tree: the reports `_active_at_head` calls immutable, at their committed bytes. It was once every
    active artifact outside `changed`, so a base older than the verifying report passed an inadmissible
    recommendation that `--base HEAD` and draft preflight refused
    (`docs/audits/latest-changes-review-20260928-1654.md#LCR-01`).

    Nothing uncommitted is history (untracked, staged, or a Handoff-less stub since completed), and a
    working-tree edit of a committed report cannot rewrite it: its HEAD blob is read. A committed `verified`
    stays history when a later report re-measures the card, because closure is the optimistic union and only
    an `IV-nn` row carries the regression. The `## Superseded report` rule names implementation reports,
    which record no `verified` rows, and a verification's `Source reports` restatement repeats its original's
    rows byte for byte.

    `current` is the caller's parse of the working tree: a file whose bytes hash to its HEAD blob reuses that
    parse, and one matching only after CRLF becomes LF parses those exact bytes without Git, skipped when it
    has no `## Card verification` section (one `cat-file` per such file cost 48 s against 0.3 s). Only a
    missing or edited file costs a `cat-file`.
    """
    head, errors = _default_base(root)
    if errors or head is None:
        return set(), errors
    listed = _git(
        root, "ls-tree", "-r", "-z", "--end-of-options", head, "--", *ARTIFACT_PATHSPECS
    )
    if isinstance(listed, str):
        return set(), [listed]
    if listed.returncode:
        return set(), [f"cannot list committed artifacts: {listed.stderr.strip()}"]
    history: list[Artifact] = []
    for record in listed.stdout.split("\0"):
        entry, _, path = record.partition("\t")
        fields = entry.split()
        if len(fields) != 3 or fields[1] != "blob" or not path.endswith(".md"):
            continue
        oid = fields[2]
        parsed = current.get(path)
        try:
            data: bytes | None = (root / path).read_bytes()
        except OSError:
            data = None
        if data is not None and parsed is not None and _blob_id(data, oid) == oid:
            history.append(parsed)
            continue
        committed = None if data is None else data.replace(b"\r\n", b"\n")
        if committed is not None and _blob_id(committed, oid) == oid:
            if b"## Card verification" not in committed:
                continue
            try:
                history.append(_artifact_from_text(path, committed.decode("utf-8"))[0])
                continue
            except UnicodeDecodeError:
                pass
        blob = _git(root, "cat-file", "blob", oid)
        if isinstance(blob, str):
            return set(), [blob]
        if blob.returncode:
            return set(), [f"cannot read committed {path}: {blob.stderr.strip()}"]
        history.append(_artifact_from_text(path, blob.stdout)[0])
    return _verified_card_refs(history), []


def _blob_id(data: bytes, oid: str) -> str:
    """Git's object id for `data`, in `oid`'s hash format."""
    digest = hashlib.sha256 if len(oid) == 64 else hashlib.sha1
    return digest(b"blob %d\0" % len(data) + data).hexdigest()


def repair_invocation_refusals(
    artifact: Artifact, committed_verified: set[str]
) -> list[str]:
    """Refuse a `/start-impl` repair the phase contract's admission would refuse.

    Admission (`required_implementation_cards`) selects the latest measured partial/failed/blocked rows; the
    dirty routing set is the cumulative union, in which a card a committed report verified stays closed. A
    report re-measuring such a card `partial` beside a still-dirty one has a routing set smaller than its
    admitted repair, so publishing it as the command hands the next session one the contract refuses
    (Asystent's 1146 head: replay rendered `{IMPL-122,IMPL-126,IMPL-127}` against the admitted set that adds
    `IMPL-129`). Every repairable row belongs to the attempt, so this report's own rows are that selection;
    when all are cards a committed report verified, nothing is dirty and only the target-IV replan may follow.

    Pure over parsed state; the caller scopes it to reports that are not committed history.
    """
    if not artifact.repair_invocations:
        return []
    own = {
        card_ref
        for card_ref, outcome in artifact.verifications.items()
        if outcome in TERMINAL_OUTCOMES
    }
    own_ids = {card_ref.rpartition("#")[2] for card_ref in own}
    closed = {_canonical_artifact_path(card_ref) for card_ref in committed_verified}

    def shown(ids: Iterable[str]) -> str:
        return "{" + ", ".join(sorted(ids)) + "}"

    errors: list[str] = []
    for where, named in artifact.repair_invocations:
        prefix = (
            f"{artifact.path}: `/start-impl` repair in {where} names {shown(named)}"
        )
        if not own:
            errors.append(
                f"{prefix}, but no card of this report is partial, failed or "
                "blocked, so no same-guide repair is admissible"
            )
        elif {_canonical_artifact_path(card_ref) for card_ref in own} <= closed:
            errors.append(
                f"{prefix}, but `/start-impl` is not admissible: every "
                f"partial/failed/blocked row of this report {shown(own_ids)} is a "
                "card a committed report verified, so no card is dirty and the "
                f"open target IVs require `/impl-guide {artifact.path} <floor>` first"
            )
        elif set(named) != own_ids:
            missing = sorted(own_ids - set(named))
            unexpected = sorted(set(named) - own_ids)
            detail = "; ".join(
                part
                for part in (
                    f"missing {', '.join(missing)}" if missing else "",
                    f"unexpected {', '.join(unexpected)}" if unexpected else "",
                )
                if part
            )
            errors.append(
                f"{prefix}, but the admitted same-guide repair is exactly this "
                f"report's partial/failed/blocked rows {shown(own_ids)} (phase "
                f"contract required_implementation_cards); {detail}"
            )
    return errors


def _repair_invocation_errors(
    root: Path, changed: set[str], current: dict[str, Artifact], prefix: str
) -> list[str]:
    """`repair_invocation_refusals` over changed reports that are not history.

    `changed` only selects the reports to check. Prospective, scoped exactly
    as `_effect_cell_count_errors` is: a report active at HEAD is immutable,
    so refusing its recommendation would leave no legal repair. The history
    it is judged against is `_committed_verified_card_refs`, read at HEAD and
    only when some changed report names a repair; HEAD is asked about the
    report itself only when the pure rule refuses it.
    """
    candidates = [
        path
        for path in sorted(changed)
        if (artifact := current.get(path)) is not None
        and artifact.active
        and artifact.repair_invocations
    ]
    if not candidates:
        return []
    committed_verified, errors = _committed_verified_card_refs(root, current)
    if errors:
        return errors
    for path in candidates:
        refusals = repair_invocation_refusals(current[path], committed_verified)
        if not refusals:
            continue
        history = _active_at_head(root, prefix, path)
        if isinstance(history, str):
            errors.append(f"{path}: {history}")
            continue
        if history:
            continue
        errors.extend(refusals)
    return errors


def _active_at_head(root: Path, prefix: str, path: str) -> bool | str:
    """Whether `path` is committed history — the prospective rules' one scope.

    "Can the author still fix it?" has one answer for every `--base`, the immutability guard's own: a path
    *active* at HEAD is immutable history; anything else is editable, absent from HEAD or committed only as a
    Handoff-less stub, which `_active_at_ref` reads as inactive. Mere presence at HEAD was wider, and let a
    stub completed later carry a malformed field past both rules. `_effect_cell_count_errors`,
    `_attempted_subset_errors`, `_repair_invocation_errors`, `derive_staged_gate_plan` and draft preflight
    all ask it, so none can drift on what "new" means.

    `prefix` is `--root`'s place in the work tree (`_worktree_prefix`), since `HEAD:<path>` resolves from its
    root. A git that never answered returns its error string, never "not committed": silence as absence would
    refuse an immutable artifact, and as presence would wave a new one through.
    """

    active, errors = _active_at_ref(root, "HEAD", f"{prefix}{path}")
    return "; ".join(errors) if errors else active


def _committed_history(root: Path, path: str) -> bool | str:
    """`_active_at_head` for a caller holding only `--root` and a root-relative path.

    Draft preflight is that caller. The prefix is resolved the way
    `guard_changes` resolves it, and without a resolvable HEAD — an unborn
    repository or a root outside Git — nothing is committed, so the answer is
    "not history", the line `_default_base` draws. A git that never answered is
    its error string, never an answer.

    The path decides, not a comparison of the checked text with the committed
    blob: checkout conversions (`eol`, `ident`) and a locale-decoded Git read
    would make clean committed bytes compare unequal. Other bytes at a committed
    path are an edit of an immutable report, which `check`'s immutability guard
    refuses at commit, and `--before-verifier` binds the bytes to HEAD itself.
    """

    head, errors = _default_base(root)
    if errors or head is None:
        return "; ".join(errors) if errors else False
    prefix, errors = _worktree_prefix(root)
    if errors:
        return "; ".join(errors)
    return _active_at_head(root, prefix, path)


def _attempted_subset_errors(
    root: Path, current: dict[str, Artifact], prefix: str | None
) -> list[str]:
    """Refuse a new implementation report whose attempted-card set is not exact.

    The scope is "not committed history" (not active at HEAD), as `_effect_cell_count_errors`'s is and for
    the same reason: `changed` follows `--base`, so a base older than a committed report would put an
    immutable file back in scope. HEAD is looked up only for an artifact the pure validator already refuses,
    so a clean corpus costs no Git call.

    `prefix` is `None` when there is no HEAD (an unborn repository or a root outside Git): nothing is
    committed, so every report is new and every refusal stands. `check`, and `open`, `cards` and `closed`
    given `--base`, enforce this through `guard_changes`; base-free they stay lenient derivations.
    """

    errors: list[str] = []
    for path, artifact in sorted(current.items()):
        if not artifact.active:
            continue
        refusals = _attempted_card_set_errors(artifact)
        if not refusals:
            continue
        if prefix is not None:
            history = _active_at_head(root, prefix, path)
            if isinstance(history, str):
                errors.append(f"{path}: {history}")
                continue
            if history:
                continue
        errors.extend(f"{path}: {refusal}" for refusal in refusals)
    return errors


def _effect_cell_count_errors(
    root: Path, changed: set[str], current: dict[str, Artifact], prefix: str
) -> list[str]:
    """Refuse an expected-effects row the reader does not split into four cells.

    `_parse_effects` records the count and raises nothing, because the rule is prospective: 63 committed
    reports carried such a row at this rule's commit, all immutable, so an unconditional refusal would
    deadlock `check` with no legal repair.

    The scope is **not being active at HEAD** (`_active_at_head`), not membership of `changed`: `changed`
    follows `--base`, so a base older than a committed report put it back in scope (`check --base 1f99533^`
    refused `…-0418-boundary-package.md#OP-07` over a six-cell row, while `--base HEAD` passed). Being active
    at HEAD answers "can the author still fix it?" the way the immutability guard does, for every base; an
    inactive stub is still being written.

    A bar inside a code span is still a column separator to CommonMark, so the subject is the rendered cell
    count, never a character search: the `…-1922.md#OP-05` row published `prior to)[^.]{0,80}(launch` as its
    value at emission, a fragment of the regex meant to read it.
    """
    errors: list[str] = []
    for path in sorted(changed):
        artifact = current.get(path)
        if artifact is None or not artifact.active or not artifact.effect_row_cells:
            continue
        history = _active_at_head(root, prefix, path)
        if isinstance(history, str):
            errors.append(f"{path}: {history}")
            continue
        if history:
            continue
        errors.extend(
            f"{path}: ## Expected effects: {ref} row splits into {count} cells, "
            "not four; a literal bar inside a cell separates columns, so the "
            "published value at emission is a fragment nobody can re-read — "
            "write the alternation without a bar"
            for ref, count in sorted(artifact.effect_row_cells.items())
        )
    return errors


def _proxy_reading_errors(
    root: Path, changed: set[str], current: dict[str, Artifact], prefix: str
) -> list[str]:
    """Refuse expected-effects rows with undeclared proxies or weak negative controls.

    Prospective, scoped exactly as `_effect_cell_count_errors` is: a report
    active at HEAD is immutable, and committed reports carry such rows, so only
    one its author can still edit is read. A consumer's staged gate runs only
    the lossless check, so this is the refusal that reaches it before commit.

    The reader lives in `tools/`, which this module may not import at load —
    `tools/report_preflight.py` loads this guard — and `python3
    references/finding_guard.py` runs with `references/` alone on `sys.path`.
    The import therefore waits for a candidate and brings the toolkit root.
    """
    candidates = [
        path
        for path in sorted(changed)
        if (artifact := current.get(path)) is not None
        and artifact.active
        and artifact.effects
    ]
    if not candidates:
        return []
    toolkit = str(Path(__file__).resolve().parents[1])
    if toolkit not in sys.path:
        sys.path.insert(0, toolkit)
    from tools.report_preflight import (
        negative_control_identity_defects,
        negative_control_key_coverage_defects,
        proxy_reading_defects,
    )

    errors: list[str] = []
    for path in candidates:
        text = (root / path).read_text(encoding="utf-8")
        defects = proxy_reading_defects(text)
        defects.extend(negative_control_key_coverage_defects(text))
        defects.extend(negative_control_identity_defects(text))
        if not defects:
            continue
        history = _active_at_head(root, prefix, path)
        if isinstance(history, str):
            errors.append(f"{path}: {history}")
        elif not history:
            errors.extend(f"{path}: {defect}" for defect in defects)
    return errors


def _triage_defects(
    path: str, text: str, artifact: Artifact, findings: set[str]
) -> list[str]:
    """A triage table that would be read otherwise than its author meant."""
    rows = [row for table in artifact.triage for row in table]
    if _canonical_artifact_path(path).startswith(DECISION_ROOT):
        named = Path(path).name.startswith("operator-decisions-")
        if (
            named
            and not rows
            and re.search(r"(?im)^(?:#+ .*triage|\|.*\bbasket\b)", text)
        ):
            return [
                "its triage table holds no readable row and restores nothing; copy the "
                "form in `references/review-lifecycle.md` `## Finding decisions`"
            ]
        return [
            f"the triage row of {row[0]} restores nothing: name an emitted finding as "
            "`path#ID`, with the basket `repair`, in an `operator-decisions-*.md` report"
            for row in rows
            if not named
            or _basket(row) != "repair"
            or _canonical_artifact_path(row[0].strip(" `")) not in findings
        ]
    rejected = {
        _canonical_artifact_path(row[0].strip(" `*"))
        for row in rows
        if _basket(row) == KNOWN_LIMITATION
    }
    if artifact.second_reading:
        agrees, repairs, by_model = artifact.second_reading
        if by_model and len(artifact.triage) > 2:
            return ["a triage has one table and at most a second, final one"]
        said = {*map(_canonical_artifact_path, agrees | repairs)}
        names = [ref.rpartition("#")[2] for ref in rejected]
        bare = {ref.rpartition("#")[2] for ref in said}
        return [
            f"the `**Second reading:**` line does not name {ref}: list it under "
            "`agrees` or `repair`, as the second model answered"
            for ref in sorted(rejected - said)
            if by_model
            and (
                (name := ref.rpartition("#")[2]) not in (said if "#" in ref else bare)
                or names.count(name) > 1
            )
        ]
    if not rejected:
        return []
    return [
        "`known limitation` without a readable second reading; run "
        "`references/judgment-routing.md` `## Triage before a plan` and write its "
        "`**Second reading:**` line once, below the table"
    ]


def _guide_reading_errors(
    root: Path, changed: set[str], current: dict[str, Artifact], prefix: str
) -> list[str]:
    """Refuse a new guide card whose `#### Reading at guide time` yields no reading.

    `final_readings` reads the same block hours later at `close-round --final` and
    refuses a selected card without one, so a guide that passed this check could
    still stop the close. A Definition of Done `reading:` command also counts, and
    a card with no such section is not read. Prospective, scoped exactly as
    `_proxy_reading_errors` is: committed guides predate the lead patterns and
    carry blocks today's reader cannot parse, so only one its author can still
    edit is read. The reader lives in `tools/report_preflight.py`, imported
    lazily for the reason `_proxy_reading_errors` gives.
    """
    candidates = sorted(changed & set(current))
    if not candidates:
        return []
    toolkit = str(Path(__file__).resolve().parents[1])
    if toolkit not in sys.path:
        sys.path.insert(0, toolkit)
    from tools.report_preflight import GUIDE_READING_SHAPES, unrecognised_reading_cards

    errors: list[str] = []
    findings = {
        _canonical_artifact_path(f"{path}#{name}")
        for path, artifact in current.items()
        for name in artifact.findings
    }
    for path in candidates:
        text = (root / path).read_text(encoding="utf-8")
        cards = unrecognised_reading_cards(text) if current[path].cards else []
        unread = _triage_defects(path, text, current[path], findings)
        if not cards and not unread:
            continue
        history = _active_at_head(root, prefix, path)
        if isinstance(history, str):
            errors.append(f"{path}: {history}")
        elif not history:
            errors.extend(f"{path}: {defect}" for defect in unread)
            errors.extend(
                f"{path}: card {card} has a `#### Reading at guide time` block that "
                f"yields no reading, so the final close would refuse it; "
                f"{GUIDE_READING_SHAPES}"
                for card in cards
            )
    return errors


def _reach_error(reachable: set[str], discovered: set[str]) -> list[str]:
    """Refuse a base comparison that reached fewer artifacts than it discovered.
    It allows zero-of-zero but refuses any shortfall; namespace mismatches that preserve counts belong to _namespace_error."""
    unreached = sorted(discovered - reachable)
    if not unreached:
        return []
    if not reachable:
        return [
            f"the base comparison reached none of the {len(discovered)} lifecycle "
            "artifacts under --root, so the immutability, silent-downgrade and "
            "Handoff guards all compared an empty set; the artifacts are "
            "invisible to Git here (ignored, or --root is not inside the work "
            f"tree this base belongs to): {', '.join(unreached)}"
        ]
    causes = f"{', '.join(PARTIAL_REACH_CAUSES[:-1])}, or {PARTIAL_REACH_CAUSES[-1]}"
    return [
        f"the base comparison reached only {len(reachable)} of the "
        f"{len(discovered)} lifecycle artifacts under --root; the immutability, "
        "silent-downgrade and Handoff guards never ran for the rest, which are "
        "in the graph and unguarded — Git cannot see them under the name "
        f"discovery found ({causes}): {', '.join(unreached)}"
    ]


def _namespace_error(
    discovered: set[str], raw_changed: set[str], visited: set[str], prefix: str
) -> list[str]:
    """Refuse a changed set the `--root` rewrite lost artifacts out of.

    `_reach_error` is a floor over the *outcome* and does not buy this: `tracked` holds reach at `C == T`
    whatever the changed half does, so the v12 `CR-03` namespace mismatch reintroduced in-process returned
    `[]` with a full-looking count and exit 0 (`IV-12`, measured `compared 3 of 3`).

    So this reads the invariant, not a symptom. `_changed_paths` prints repo-root-relative paths
    pathspec-scoped to `<root>/docs` and `_under_root` strips `prefix`, so an artifact is in the visited set
    **exactly when** its repo-root spelling is in the raw output, an identity that holds by construction
    whenever the rewrite is correct and needs no second Git call. It is not a coverage claim or a threshold:
    any disagreement means the rewrite dropped or kept a path it should not.

    It deliberately does not read a raw path that never carried `prefix` (`diff.relative=true`'s shape),
    closed at its call site by `--no-relative` (`IV-09`/`IV-10`): reading it here would refuse a legitimate
    work-tree-root artifact whose path equals a `--root`-relative one.
    """
    if not prefix:
        # `_under_root` is the identity here, so the invariant is vacuous
        # rather than true — saying so beats an assertion that cannot fail.
        return []
    expected = {path for path in discovered if f"{prefix}{path}" in raw_changed}
    if expected == visited:
        return []
    lost = sorted(expected - visited)
    kept = sorted(visited - expected)
    return [
        "the changed set is not in --root's namespace, so the immutability, "
        "silent-downgrade and Handoff guards visited the wrong paths: Git "
        f"reported {len(expected)} of the {len(discovered)} discovered "
        f"artifacts changed and the comparison visited {len(visited)}"
        + (f"; dropped: {', '.join(lost)}" if lost else "")
        + (f"; invented: {', '.join(kept)}" if kept else "")
    ]


def _nested_repositories(root: Path) -> tuple[list[str], list[str]]:
    """Gitlinks Git tracks under the guarded trees, `--root`-relative.

    A submodule under `docs/audits/` or `docs/impl-guides/` carries its own configuration, and
    `_HOST_GIT_CONFIG`'s `-c` overrides reach it only through Git's `GIT_CONFIG_PARAMETERS` republication,
    which this module does not own. Measured: a submodule-declared `filter.<driver>.clean` executed during the
    parent's `status` while the guard printed `ok`. The guarded trees therefore refuse a nested repository by
    name rather than enumerate a second configuration domain. A submodule elsewhere in the target is not the
    guard's business and is never listed (the pathspec is the same two directories every call uses).
    """
    listed = _git(root, "ls-files", "-z", "--stage", "--", *ARTIFACT_PATHSPECS)
    if isinstance(listed, str):
        return [], [listed]
    if listed.returncode:
        return [], [f"cannot list tracked artifacts: {listed.stderr.strip()}"]
    nested: list[str] = []
    for record in listed.stdout.split("\0"):
        if not record:
            continue
        meta, _, path = record.partition("\t")
        if meta.split(" ", 1)[0] == GITLINK_MODE and path:
            nested.append(path)
    return sorted(nested), []


def _declared_filter_drivers(root: Path) -> tuple[tuple[str, ...], list[str]]:
    """Per-call `-c` overrides that disable every checkout filter the target declares.

    Measured with the marker cleared *after* fixture setup: a driver attached only to **non-guarded** paths
    still executes during this module's `status` whenever a guarded path is stat-dirty at the same time
    (`src/* filter=pwn` with both `src/…` and `docs/audits/…` touched, the ordinary state of every lifecycle
    round). That is why the path-attribute refusal in `guard_changes` is not sufficient alone.

    It is sound rather than a correctness trap: disabling a driver makes Git hash the working tree *raw*,
    which would fabricate an immutability verdict for a guarded path, which is why `guard_changes`
    **refuses** a guarded path carrying a `filter` attribute first. By the time a run proceeds no guarded
    path has a driver, so this changes nothing the guard reads; it only affects paths outside the
    `docs/audits`/`docs/impl-guides` pathspec. It writes nothing: the result is argv words for one call.

    An empty result is the common case and the `returncode == 1` one (`git config --get-regexp` exits 1 for
    no match, "none declared"). The read follows `include.path` like any config read, so a FIFO target wedges
    it, but every other `_git` call parses the same configuration and the helper's 60-second timeout is the
    bound.
    """
    listed = _git(
        root,
        "config",
        "--null",
        "--get-regexp",
        r"^filter\..*\.(clean|smudge|process)$",
    )
    if isinstance(listed, str):
        return (), [listed]
    if listed.returncode == 1:
        return (), []
    if listed.returncode:
        return (), [f"cannot read the target's filter drivers: {listed.stderr.strip()}"]
    names: list[str] = []
    errors: list[str] = []
    for record in listed.stdout.split("\0"):
        if not record:
            continue
        key = record.split("\n", 1)[0]
        name = key[len("filter.") :].rsplit(".", 1)[0]
        if not name or len(name) > 128 or _UNSAFE_FILTER_NAME.search(name):
            # `-c` splits on the first `=`, so `filter.pwn=x.clean=` sets the key
            # `filter.pwn` and leaves the real driver live. A name Git accepts but
            # `-c` cannot express is refused by name rather than passed through as
            # a neutralisation that silently did nothing.
            errors.append(
                f"the target declares a checkout filter this guard cannot "
                f"neutralize per command: {name!r} (from {key!r})"
            )
            continue
        if name not in names:
            names.append(name)
    arguments: list[str] = []
    for name in names:
        arguments.extend(
            (
                "-c",
                f"filter.{name}.process=",
                "-c",
                f"filter.{name}.clean=",
                "-c",
                f"filter.{name}.smudge=",
                "-c",
                f"filter.{name}.required=false",
            )
        )
    return tuple(arguments), errors


def _filter_attributed_paths(
    root: Path, paths: Sequence[str]
) -> tuple[list[tuple[str, str]], list[str]]:
    """Guarded paths whose `filter` attribute makes this guard's reading unsound.

    `git check-attr` resolves attributes and executes nothing, so it can run before the first
    `diff`/`status`. Paths are fed NUL-delimited on standard input and are `--root`-relative, the namespace
    `_tracked_artifacts` and `_discover` produce.

    **A `filter` attribute on a guarded path is refused, not neutralised.** A clean filter rewrites what Git
    stores, so the committed blob is no longer the artifact: with a constant-output driver on
    `docs/audits/*`, `_active_at_ref` read that constant as an artifact with no Handoff, concluded the path
    "was not active at base" and skipped the immutability guard, so a rewritten committed report printed
    `finding guard: ok` (`test_rewriting_a_committed_report_is_refused`). The clean side is lossy and
    `git show` can only return what was stored, so refusing is the only correct answer; neutralising would
    manufacture a *false* immutability error on every filtered path.

    Scoped to attributes, not configuration, so an ordinary git-lfs machine is untouched (a global
    `filter.lfs.*` attaches to nothing under `docs/audits/**` unless the target's `.gitattributes` says so).

    Out of reach, stated rather than implied: attributes are read from the working tree, so a target that
    committed a filtered blob and then deleted the attribute leaves a base blob no attribute names, and Git
    cannot ask what a path's attributes were at `<base>` without reading a tree the target authored.
    """
    if not paths:
        return [], []
    resolved = _git(
        root, "check-attr", "-z", "--stdin", "filter", stdin="\0".join(paths)
    )
    if isinstance(resolved, str):
        return [], [resolved]
    if resolved.returncode:
        return [], [f"cannot resolve path attributes: {resolved.stderr.strip()}"]
    records = [record for record in resolved.stdout.split("\0") if record != ""]
    attributed: list[tuple[str, str]] = []
    for index in range(0, len(records) - 2, 3):
        path, _attribute, value = records[index : index + 3]
        if value not in ("unspecified", "unset"):
            attributed.append((path, value))
    return attributed, []


def guard_changes(root: Path, base: str, analysis: Analysis) -> list[str]:
    prefix, errors = _worktree_prefix(root)
    current = {artifact.path: artifact for artifact in analysis.artifacts}
    # Everything up to the first `diff`/`status` is chosen to execute nothing in
    # the target: `rev-parse`, `ls-files`, `config` and `check-attr` all read.
    # `diff` and `status` are the calls that hash working-tree content, so the
    # refusals below have to be settled first or they arrive after the program
    # they exist to prevent has already run.
    tracked, tracked_errors = _tracked_artifacts(root)
    errors.extend(tracked_errors)
    nested, nested_errors = _nested_repositories(root)
    errors.extend(nested_errors)
    errors.extend(
        f"{path}: a nested Git repository under a guarded tree brings "
        "configuration this guard cannot reach; move it outside "
        f"{' and '.join(ARTIFACT_ROOTS)}"
        for path in nested
    )
    filter_config, filter_errors = _declared_filter_drivers(root)
    errors.extend(filter_errors)
    attributed, attribute_errors = _filter_attributed_paths(
        root, sorted(set(tracked) | set(current))
    )
    errors.extend(attribute_errors)
    errors.extend(
        f"{path}: guarded path declares the checkout filter {driver!r}, so what "
        "Git stores is not the artifact and this guard's own reading of it "
        "would be filter-dependent; remove the attribute for this path"
        for path, driver in attributed
    )
    if errors:
        # Fail closed *before* hashing anything. Continuing would run the very
        # driver the refusal names, and would report an immutability verdict
        # derived from a blob the driver rewrote.
        return errors
    raw_changed, changed_errors = _changed_paths(root, base, config=filter_config)
    errors.extend(changed_errors)
    # Only `raw_changed` is repo-root-relative; `tracked` already is not.
    changed = _under_root(raw_changed, prefix)
    # Three sets: `visited` is what the loop below walks and `_silent_downgrades` reads; `git_visible` is
    # what Git can see; their union against `current` is what the non-vacuity rule tests. The union once held
    # all three, and on a healthy tree `git_visible` is full, so it could never fall below `current`
    # (`IV-12`).
    visited = set(current) & changed
    git_visible = set(current) & tracked
    reachable = visited | git_visible
    analysis.compared = Compared(len(visited), len(git_visible), len(current))
    errors.extend(_namespace_error(set(current), raw_changed, visited, prefix))
    errors.extend(_reach_error(reachable, set(current)))
    errors.extend(_silent_downgrades(changed, current, analysis))
    errors.extend(_repair_invocation_errors(root, changed, current, prefix))
    errors.extend(_effect_cell_count_errors(root, changed, current, prefix))
    errors.extend(_proxy_reading_errors(root, changed, current, prefix))
    errors.extend(_guide_reading_errors(root, changed, current, prefix))
    errors.extend(_attempted_subset_errors(root, current, prefix))
    for path in sorted(changed):
        active, show_errors = _active_at_ref(root, base, f"{prefix}{path}")
        errors.extend(show_errors)
        artifact = current.get(path)
        if artifact and artifact.not_read_recovery and not active:
            errors.append(f"{path}: not-read-recovery reports are historical only")
        if active:
            errors.append(
                f"{path}: committed lifecycle artifact is immutable; write a new file"
            )
        if artifact and artifact.cards and _active_at_head(root, prefix, path) is False:
            toolkit = str(Path(__file__).resolve().parents[1])
            if toolkit not in sys.path:
                sys.path.insert(0, toolkit)
            from tools import round_close

            text = (root / path).read_text(encoding="utf-8")
            errors.extend(
                f"{path}: {error}"
                for error in round_close.prospective_replan_errors(
                    root, path, text=text, budget_amendments=None
                )
            )
        if artifact and not active and artifact.finding_carries:
            errors.append(
                f"{path}: new reports must use Carried target IVs with original refs; re-emission creates no new task"
            )
        if (
            artifact
            and (
                artifact.findings
                or artifact.cards
                or artifact.projections
                or artifact.decisions
                or artifact.effects
                or artifact.results
                or artifact.verifications
            )
            and not artifact.active
        ):
            errors.append(f"{path}: lifecycle rows require a complete Handoff")
    return errors


def finding_dated(finding_ref: str) -> str:
    """The emitting report's own stamp, as `YYYY-MM-DD`, or `—` when it has none."""

    match = REPORT_STAMP.search(finding_ref.rsplit("#", 1)[0])
    return f"{match[1]}-{match[2]}-{match[3]}" if match else UNKNOWN_CELL


def finding_severity(analysis: Analysis, finding_ref: str) -> str:
    """The severity the emitting report gave the row, verbatim, or `—`."""

    path, _, finding = finding_ref.rpartition("#")
    for artifact in analysis.artifacts:
        if artifact.ref_path == path and artifact.active:
            return artifact.severities.get(finding) or UNKNOWN_CELL
    return UNKNOWN_CELL


@dataclass(frozen=True)
class CardEvidence:
    """Every per-card reading the two listings need, derived once.

    `open_findings` and `card_states` read the same maps, and the whole
    point of `cards` living in this module is that it is not a second derivation of
    what the guard already computes. Building them here means a change to how an
    outcome is read moves both listings together or neither.
    """

    by_finding: dict[str, dict[str, list[str]]]
    attempts: dict[str, set[str]]
    verifications: dict[str, set[str]]
    attempt_evidence: dict[str, list[str]]
    verification_evidence: dict[str, list[str]]


def card_evidence(analysis: Analysis) -> CardEvidence:
    by_finding: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    attempts: dict[str, set[str]] = defaultdict(set)
    verifications: dict[str, set[str]] = defaultdict(set)
    attempt_evidence: dict[str, list[str]] = defaultdict(list)
    verification_evidence: dict[str, list[str]] = defaultdict(list)
    for artifact in analysis.artifacts:
        if not artifact.active:
            continue
        for card in artifact.cards:
            guide = card.key.rsplit("#", 1)[0]
            for source in card.sources:
                by_finding[analysis.canonical_finding(source)][guide].append(card.key)
        for card_ref, outcome in artifact.results.items():
            attempts[card_ref].add(outcome)
            attempt_evidence[card_ref].append(f"{artifact.path}:{outcome}")
        for card_ref, outcome in artifact.verifications.items():
            verifications[card_ref].add(outcome)
            verification_evidence[card_ref].append(f"{artifact.path}:{outcome}")
    return CardEvidence(
        by_finding, attempts, verifications, attempt_evidence, verification_evidence
    )


def card_states(analysis: Analysis) -> list[tuple[str, str, str, str]]:
    """One row per planned card: its ref, union outcome, attempts, verifications.

    The union is the optimistic one the lifecycle already defines — `verified` closes
    a card even when another report assigns it something worse, because the union has
    no ordering. The raw attempt and verification readings ride beside it verbatim, so
    a reader sees the disagreement the union collapses instead of only its result.
    """

    derived = card_evidence(analysis)
    rows: list[tuple[str, str, str, str]] = []
    for card_ref in sorted(analysis.cards):
        attempted = derived.attempts.get(card_ref, set())
        verified = derived.verifications.get(card_ref, set())
        if "verified" in verified:
            state = "verified"
        elif verified:
            state = "verification open"
        elif attempted:
            state = "not verified"
        else:
            state = "not attempted"
        rows.append(
            (
                card_ref,
                state,
                ", ".join(sorted(attempted)) or UNKNOWN_CELL,
                ", ".join(sorted(verified)) or UNKNOWN_CELL,
            )
        )
    return rows


def _print_cards(analysis: Analysis) -> None:
    rows = card_states(analysis)
    closed = sum(1 for _, state, _, _ in rows if state == "verified")
    print(f"cards: {len(rows)} / {closed} verified")
    print("| Card | Outcome | Attempted | Verified |")
    print("|---|---|---|---|")
    for card_ref, state, attempted, verified in rows:
        print(f"| `{card_ref}` | {state} | {attempted} | {verified} |")


def _basket(row: tuple[str, ...]) -> str:
    return row[1].strip(" `*").casefold()


def known_limitations(
    facts: Facts, guides: Iterable[str] | None = None
) -> dict[str, str]:
    """Findings a guide's triage left without a card: the second model agreed or the
    row was judged again, and it stood in the first active version and still stands."""
    candidates = [
        guide
        for ref in (facts.documents if guides is None else guides)
        if ref.startswith("docs/impl-guides/")
        and (guide := facts.documents[ref]).artifact.active
        and guide.artifact.triage
        and ref in facts.history
        and (guide.artifact.cards or "## Cards" in _visible_lines(guide.text))
    ]
    if not candidates or not facts.as_written:
        return {}
    from tools.round_close import _source_tuples

    analysis: Analysis = facts.analysis
    identity = analysis.canonical_finding
    excluded = set(analysis.decided) | {
        identity(ref) for card in analysis.cards.values() for ref in card.sources
    }
    excluded.update(
        identity(row[0].strip(" `"))
        for path in facts.history
        if path.startswith(DECISION_ROOT)
        and Path(path).name.startswith("operator-decisions-")
        for _, decision in facts.first_versions(path)
        for table in decision.artifact.triage
        for row in table
        if _basket(row) == "repair"
    )
    eligible = analysis.findings - excluded

    def named(guide: Document, cell: str) -> str | None:
        ref = cell.strip(" `*")
        if FINDING_ID.fullmatch(ref):
            sources = {
                _canonical_artifact_path(entry.partition("#")[0])
                for said in _source_tuples(guide.text)
                for entry in said
            }
            # A named report that is missing may hold the same ID.
            holders = [
                source
                for source in sources
                if source.startswith((DECISION_ROOT, "docs/impl-guides/"))
                and (
                    source not in facts.documents
                    or ref in facts.documents[source].artifact.findings
                )
            ]
            if len(holders) != 1:
                return None
            ref = f"{holders[0]}#{ref}"
        return identity(ref)

    def verdicts(guide: Document) -> dict[str, tuple[tuple[str, ...], bool]]:
        rows: dict[str, tuple[tuple[str, ...], bool]] = {}
        agrees, repairs, by_model = guide.artifact.second_reading or (
            set[str](),
            set[str](),
            False,
        )
        disputed = {named(guide, cell) for cell in repairs}
        agreed = {named(guide, cell) for cell in agrees} - disputed
        tables = guide.artifact.triage
        for table in tables:
            earlier = set(rows)
            for row in table:
                if ref := named(guide, row[0]):
                    # Only a disputed row is judged again, once: the second table is final.
                    again = ref in earlier and ref in disputed and len(tables) == 2
                    rows[ref] = row, by_model and (again or ref in agreed)
        return rows

    limited: dict[str, str] = {}
    for guide in sorted(candidates, key=lambda item: facts.order(item.ref)):
        first = facts.placing(guide.ref)[0]
        initial = verdicts(first)
        for ref, (row, confirmed) in verdicts(guide).items():
            limited.pop(ref, None)
            if (
                confirmed
                and ref in eligible
                and (row, confirmed) == initial.get(ref)
                and _basket(row) == KNOWN_LIMITATION
                and not ref.rpartition("#")[2].startswith(("OP-", "IV-", "EFF-"))
            ):
                limited[ref] = guide.path
    return limited


def _standing_groups(
    groups: dict[str, list[str]], narrowing: Narrowing | None
) -> dict[str, list[str]]:
    """The planning that still answers for a finding.

    A plan older than the decision that restored the rest was judged by the smaller
    repair, so its verdict says nothing about that rest.
    """
    if narrowing is None or narrowing.restored is None:
        return groups
    restored = _plan_stamp(narrowing.restored) or ""
    return {
        guide: cards
        for guide, cards in groups.items()
        if (_plan_stamp(guide) or "") > restored
    }


def open_findings(
    analysis: Analysis, *, root: Path | None = None
) -> list[tuple[str, str, str]]:
    limitations: dict[str, str] = {}
    if root is not None and any(
        artifact.active and artifact.second_reading for artifact in analysis.artifacts
    ):
        toolkit = str(Path(__file__).resolve().parents[1])
        if toolkit not in sys.path:
            sys.path.insert(0, toolkit)
        from tools import cycle_fold, round_close

        try:
            facts = cycle_fold.read(root)
        except (round_close.RoundCloseError, OSError):
            pass
        else:
            limitations = known_limitations(facts)
    derived = card_evidence(analysis)
    by_finding = derived.by_finding
    attempts = derived.attempts
    verifications = derived.verifications
    attempt_evidence = derived.attempt_evidence
    verification_evidence = derived.verification_evidence
    rows: list[tuple[str, str, str]] = []
    decided = analysis.decided
    narrowed = analysis.narrowings
    for finding in sorted(analysis.findings):
        if finding in decided or finding in analysis.resolved_findings:
            continue
        groups = _standing_groups(by_finding.get(finding, {}), narrowed.get(finding))
        if not groups and finding in by_finding:
            rows.append(
                ("unplanned", finding, f"restored by {narrowed[finding].restored}")
            )
            continue
        if not groups:
            guide = limitations.get(finding)
            rows.append(
                (KNOWN_LIMITATION, finding, guide)
                if guide
                else ("unplanned", finding, "no guide")
            )
            continue
        if _closed_by_verification(
            (card for cards in groups.values() for card in cards), verifications
        ):
            # Its card is done; only a listing for a reader names what was left.
            rest = narrowed.get(finding)
            if root is not None and rest is not None and rest.standing:
                rows.append((KNOWN_LIMITATION, finding, rest.path))
            continue
        cards = [card for group in groups.values() for card in group]
        outcomes = {
            outcome for card in cards for outcome in verifications.get(card, set())
        }
        if outcomes & {"failed", "partial", "blocked", "not checked"}:
            state = "verification open"
            evidence = sorted(
                item for card in cards for item in verification_evidence.get(card, [])
            )
        elif any(card in attempts for card in cards):
            state = "not verified"
            evidence = sorted(
                item for card in cards for item in attempt_evidence.get(card, [])
            )
        else:
            state = "not attempted"
            evidence = sorted(cards)
        rows.append((state, finding, ", ".join(evidence)))
    return rows


def closed_findings(analysis: Analysis) -> list[tuple[str, str, str]]:
    """One row per closed finding: its closing date, its ref, and what closed it.

    The exact complement of `open_findings` over `analysis.findings`, derived from
    the same `card_evidence` maps and the same `decided` set, so membership in the
    two listings is mutually exclusive and jointly exhaustive by construction rather
    than by a second reading of what closure means.

    The closing artifact was always in hand and never dated: a decided finding is
    dated from the deciding report's own path stamp, a fully verified one from the
    earliest-stamped verification artifact that assigns `verified` — never from a
    report carrying a worse outcome for the same card. Like `open`, this closes and
    expires nothing, and reads no clock, no `mtime`, and no Git call, so the same
    tree prints the same rows on any day.
    """

    derived = card_evidence(analysis)
    by_finding = derived.by_finding
    verifications = derived.verifications
    verification_evidence = derived.verification_evidence
    decided = analysis.decided
    deciding: dict[str, list[str]] = defaultdict(list)
    for artifact in analysis.artifacts:
        if not artifact.active:
            continue
        for ref in artifact.decisions:
            if ref in artifact.narrowed:
                continue
            deciding[analysis.canonical_finding(ref)].append(artifact.path)
    rows: list[tuple[str, str, str]] = []
    narrowed = analysis.narrowings
    for finding in sorted(analysis.findings):
        if finding in decided:
            closers = sorted(set(deciding.get(finding, [])))
        elif finding in analysis.resolved_findings:
            closers = [analysis.resolved_findings[finding]]
        else:
            groups = _standing_groups(
                by_finding.get(finding, {}), narrowed.get(finding)
            )
            landed = [
                cards
                for cards in groups.values()
                if cards
                and all("verified" in verifications.get(card, set()) for card in cards)
            ]
            if not landed:
                continue
            closers = sorted(
                {
                    item.rpartition(":")[0]
                    for cards in landed
                    for card in cards
                    for item in verification_evidence.get(card, [])
                    if item.rpartition(":")[2] == "verified"
                }
            )
        if not closers:
            continue
        closed_by = min(closers, key=lambda path: (finding_dated(path), path))
        rows.append((finding_dated(closed_by), finding, closed_by))
    return rows


def _closure_dates(analysis: Analysis) -> list[str]:
    return [date for date, _, _ in closed_findings(analysis) if date != UNKNOWN_CELL]


def _emission_dates(analysis: Analysis) -> list[str]:
    return [
        date
        for date in (
            finding_dated(finding) for _, finding, _ in open_findings(analysis)
        )
        if date != UNKNOWN_CELL
    ]


def _print_closed(analysis: Analysis) -> None:
    rows = closed_findings(analysis)
    print(f"closed findings: {len(rows)} / {len(analysis.findings)}")
    print("| Emitted | Closed | Severity | Finding | Closed by |")
    print("|---|---|---|---|---|")
    dated: list[str] = []
    for date, finding, closed_by in rows:
        emitted = finding_dated(finding)
        if date != UNKNOWN_CELL:
            dated.append(date)
        severity = finding_severity(analysis, finding)
        print(f"| {emitted} | {date} | {severity} | `{finding}` | {closed_by} |")
    # The closure-side triage line, under the same constraints its emission-side
    # sibling records for itself: no clock, no `mtime`, no Git call, no ordering of
    # severities, and no closure or expiry of anything it prints.
    if dated:
        print(
            f"oldest closed: {min(dated)}; newest: {max(dated)}; "
            f"closed on {len(set(dated))} distinct days"
        )
    _print_emission_pair(analysis)


def _print_emission_pair(analysis: Analysis) -> None:
    """The emission half, printed beside a closure listing."""

    emitted = _emission_dates(analysis)
    if emitted:
        print(
            f"still open: oldest emitted {min(emitted)}; newest: {max(emitted)}; "
            f"emitted on {len(set(emitted))} distinct days"
        )


def _print_closure_pair(analysis: Analysis) -> None:
    """The closure half, printed beside an emission listing."""

    dates = _closure_dates(analysis)
    if dates:
        print(
            f"already closed: oldest closed {min(dates)}; newest: {max(dates)}; "
            f"closed on {len(set(dates))} distinct days"
        )


def _print_open(analysis: Analysis, root: Path) -> None:
    rows = open_findings(analysis, root=root)
    print(f"open findings: {len(rows)} / {len(analysis.findings)}")
    print("| State | Emitted | Severity | Finding | Evidence |")
    print("|---|---|---|---|---|")
    dated: list[str] = []
    for state, finding, evidence in rows:
        emitted = finding_dated(finding)
        if emitted != UNKNOWN_CELL:
            dated.append(emitted)
        severity = finding_severity(analysis, finding)
        print(f"| {state} | {emitted} | {severity} | `{finding}` | {evidence} |")
    # The triage line. It closes nothing and expires nothing — an age-based or
    # severity-based auto-close needs its own measured failure first, and this is
    # the display that makes one visible rather than the closure that pre-empts it.
    if dated:
        print(
            f"oldest open: {min(dated)}; newest: {max(dated)}; "
            f"emitted on {len(set(dated))} distinct days"
        )
    _print_closure_pair(analysis)


def _print_gate_plan(plan: StagedGatePlan) -> None:
    """Machine-readable evidence only; this output is never an execution input."""

    print(
        json.dumps(
            {
                "disposition": plan.disposition,
                "gates": [gate.value for gate in plan.gates],
                "paths": [
                    {
                        "path": item.path,
                        "change": item.change,
                        "role": item.role.value,
                        "parse_shape": item.parse_shape,
                        "reason": item.reason,
                    }
                    for item in plan.evidence
                ],
                "reasons": list(plan.reasons),
            },
            sort_keys=True,
        )
    )


class Migration(NamedTuple):
    """What `migrate` would do, and the first thing that stops it.

    `moved` is empty whenever `refusals` is not: the whole move is decided
    before the first rename, because a half-migrated corpus is worse than an
    unmigrated one.
    """

    moved: tuple[tuple[str, str], ...]
    refusals: tuple[str, ...]


def _committed_artifacts(root: Path) -> tuple[list[str], list[str]]:
    """Lifecycle artifact paths the repository holds at HEAD, `--root`-relative.

    No HEAD is not an error here: a repository with no commit has no committed
    citation to break, which is precisely the repository this migration exists
    to serve.
    """

    head = _git(root, "rev-parse", "--verify", "--quiet", "--end-of-options", "HEAD")
    if isinstance(head, str):
        return [], [head]
    if head.returncode:
        return [], []
    listed = _git(
        root,
        "ls-tree",
        "-r",
        "--name-only",
        "-z",
        "--full-tree",
        "--end-of-options",
        "HEAD",
        "--",
        *ARTIFACT_PATHSPECS,
    )
    if isinstance(listed, str):
        return [], [listed]
    if listed.returncode:
        return [], [f"cannot list committed artifacts: {listed.stderr.strip()}"]
    return [record for record in listed.stdout.split("\0") if record], []


def _first_committed_citation(
    root: Path, committed: Sequence[str], moving: set[str]
) -> tuple[str | None, list[str]]:
    """The first committed ref naming a path this migration would move.

    Ordered by citing path then position, so the same corpus names the same citation on every machine. The
    subject is the committed blob, since what cannot be repaired after a move is the text Git has frozen. The
    raw cited path matters, never the canonical one: a ref already written `docs/plumbrule/audits/x.md` names
    where the file is *going* and is right after the move, while `docs/audits/x.md` becomes wrong. The scan is
    the raw committed bytes with no reader-visible masking, since a path in a fenced example goes just as
    stale and the wider reading is safe for an operation that moves files.
    """

    errors: list[str] = []
    for citing in sorted(committed):
        blob = _git(root, "show", "--end-of-options", f"HEAD:{citing}")
        if isinstance(blob, str):
            errors.append(blob)
            continue
        if blob.returncode:
            errors.append(f"cannot read {citing} at HEAD: {blob.stderr.strip()}")
            continue
        found = sorted(
            (match.start(), match.group("path"), match.group(0))
            for pattern in (GROUPED_REF, BACKTICK_REF, PLAIN_REF)
            for match in pattern.finditer(blob.stdout)
            if match.group("path") in moving
        )
        if found:
            return f"{citing} cites {found[0][2]}", errors
    return None, errors


def migrate_to_toolkit_root(root: Path) -> Migration:
    """Move this repository's artifacts under `docs/plumbrule/`, or say why not.

    Opt-in: no skill, gate or other command calls it, so an ordinary run never moves a file. It serves a
    repository that adopted the toolkit before it had its own root, and refuses when it cannot: every
    committed lifecycle artifact is immutable, so a committed citation of a moving path could never be
    repaired. The whole move is decided first and executed second, so a half-migrated corpus is impossible.
    An occupied destination needs no check of its own: the occupant is the collision `_discover` already
    refuses.
    """

    discovered, discover_errors = _discover(root)
    if discover_errors:
        return Migration((), tuple(discover_errors))
    moving = sorted(
        relative
        for relative in (path.relative_to(root).as_posix() for path in discovered)
        if relative.startswith(BARE_ARTIFACT_ROOTS)
    )
    if not moving:
        return Migration((), ())
    committed, listing_errors = _committed_artifacts(root)
    if listing_errors:
        return Migration((), tuple(listing_errors))
    citation, scan_errors = _first_committed_citation(root, committed, set(moving))
    if scan_errors:
        return Migration((), tuple(scan_errors))
    if citation is not None:
        return Migration(
            (),
            (
                f"a committed citation would be rewritten: {citation}. Every "
                "committed lifecycle artifact is immutable, so that ref can never "
                "be repaired; this repository keeps its existing root and both "
                "roots resolve",
            ),
        )
    planned = tuple(
        (relative, f"{TOOLKIT_ROOT}{relative[len('docs/') :]}") for relative in moving
    )
    for source, destination in planned:
        target = root / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        (root / source).rename(target)
    return Migration(planned, ())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", choices=("check", "open", "closed", "cards", "gate-plan", "migrate")
    )
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--path",
        action="append",
        dest="paths",
        help="exact repository-relative staged path; gate-plan only, repeatable",
    )
    parser.add_argument(
        "--base",
        help=(
            "commit to compare against; also rejects edits/deletions of committed "
            "artifacts. `check` defaults to HEAD inside a Git work tree"
        ),
    )
    parser.add_argument(
        "--reader-route",
        choices=tuple(route.value for route in MarkdownReaderRoute),
        default=MarkdownReaderRoute.FULL_NO_CACHE_V2.value,
        help=(
            "the one process-local reader revision; a retired value is rejected "
            "by name rather than aliased to it"
        ),
    )
    args = parser.parse_args()
    global _MARKDOWN_READER_ROUTE
    _MARKDOWN_READER_ROUTE = MarkdownReaderRoute(args.reader_route)
    root = args.root.resolve()
    if not root.is_dir():
        # A typo'd --root must not silently fall through to the no-HEAD warning
        # path and report a hollow "ok (0 findings, 0 cards)" — checked before
        # `analyze` runs, for both `check` and `open`, so CI cannot mistake a
        # broken gate for a clean one.
        print(f"ERROR: --root {root} is not an existing directory", file=sys.stderr)
        return 1
    if args.base is not None and not args.base.strip():
        # An empty or whitespace-only --base must not read as "no base": that skips the default-to-HEAD logic and
        # the no-HEAD warning, giving a silent hollow "ok" with every Git-backed guard disabled. Checked before
        # `analyze`, like the --root validation above.
        print(
            "ERROR: --base must not be empty or whitespace-only; omit --base "
            "to use the default",
            file=sys.stderr,
        )
        return 1
    if args.base is not None and args.base.startswith("-"):
        # CR-06: an option-shaped --base (`--output=/tmp/x`) reaches `git diff … <base>` and
        # `git show "{base}:{path}"` with no `--` terminator, so git reads it as its own option (measured writing
        # a chosen file via `git diff --output=…`). A real revision never starts with `-`; checked before
        # `analyze`, beside the --root and empty-`--base` validations.
        print(
            "ERROR: --base must not start with '-'; a real Git revision "
            "never does, and an option-shaped value can be misread as a "
            "git option instead of a commit",
            file=sys.stderr,
        )
        return 1
    if args.command == "gate-plan":
        if args.base is not None:
            print(
                "ERROR: gate-plan reads the index and does not accept --base",
                file=sys.stderr,
            )
            return 1
        plan = derive_staged_gate_plan(root, args.paths)
        _print_gate_plan(plan)
        return 0 if plan.executable else 1
    if args.paths:
        print("ERROR: --path is accepted only by gate-plan", file=sys.stderr)
        return 1
    if args.command == "migrate":
        if args.base is not None:
            print(
                "ERROR: migrate moves files and does not accept --base", file=sys.stderr
            )
            return 1
        migration = migrate_to_toolkit_root(root)
        if migration.refusals:
            for refusal in migration.refusals:
                print(f"ERROR: {refusal}", file=sys.stderr)
            return 1
        for source, destination in migration.moved:
            print(f"{source} -> {destination}")
        print(
            f"finding guard: migrated {len(migration.moved)} artifacts to "
            f"{TOOLKIT_ROOT}; stage the moves and commit them yourself"
        )
        return 0
    analysis = analyze(root)
    errors = list(analysis.errors)
    base = args.base
    if base is not None:
        # Resolve once, here, before `base` ever reaches a call site that
        # takes it as a bare revision argument (`_changed_paths`'s `diff`,
        # `_active_at_ref`'s `show`). Proving it is a real commit up front
        # means neither of those is the first place an operator-typed
        # string meets a `git` invocation that treats it positionally.
        base, resolve_errors = _resolve_base(root, base)
        errors.extend(resolve_errors)
    elif args.command == "check":
        base, base_errors = _default_base(root)
        errors.extend(base_errors)
        if base is None and not base_errors:
            # No HEAD (an unborn repository or a root outside Git) means nothing is committed, so every report is
            # new. The base comparison has nothing to compare, but the attempted-card contract is not a comparison
            # and still binds every report here. `open`, `cards` and `closed` never reach this branch.
            errors.extend(
                _attempted_subset_errors(
                    root,
                    {artifact.path: artifact for artifact in analysis.artifacts},
                    None,
                )
            )
            print(
                "warning: no Git HEAD to compare with; the base comparison's "
                "immutability, silent-downgrade, Handoff, carried-IV and "
                "expected-effects cell guards were skipped; the attempted-card "
                "contract was applied to every report",
                file=sys.stderr,
            )
    if base:
        errors.extend(guard_changes(root, base, analysis))
    if errors:
        for error in sorted(set(errors)):
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if args.command == "open":
        _print_open(analysis, root)
    elif args.command == "closed":
        # Base-free like `open`, and its exact complement: the closed side of the
        # same tracked set, so a severity floor can be picked against a rate.
        _print_closed(analysis)
    elif args.command == "cards":
        # Base-free, like `open`: this is a derivation of what the artifacts say,
        # never a comparison against a commit.
        _print_cards(analysis)
    else:
        # The open count rides on the one command every lifecycle step already runs, so open work stays visible
        # without a separate checkpoint; `open` remains the detailed listing.
        #
        # `ok` is never bare: what the base comparison reached is named on the same line, so a run that checked
        # nothing cannot look like one that found nothing. The clause follows the closing bracket, leaving the
        # counts inside it byte-stable.
        #
        # Three numbers rather than one ratio (`IV-12`): `compared N of N artifacts` was true of Git visibility
        # but read as work done (620 of 620 while zero paths were visited). `visited` alone would make an empty
        # repository and a clean tree both print 0, which four tests read as legitimate, so it is reported beside
        # the other two.
        if analysis.compared is None:
            reach = "; base comparison skipped"
        else:
            reach = (
                f"; {analysis.compared.discovered} artifacts in scope, "
                f"{analysis.compared.git_visible} Git-visible, "
                f"{analysis.compared.visited} changed since the base"
            )
        print(
            f"finding guard: ok ({len(analysis.findings)} findings, "
            f"{len(analysis.cards)} cards, {len(open_findings(analysis))} open)"
            f"{reach}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
