#!/usr/bin/env python3
"""Validate and derive the review lifecycle from Markdown artifacts."""

from __future__ import annotations

import argparse
import ast
import bisect
import contextvars
import hashlib
import importlib
import importlib.machinery
import json
import math
import multiprocessing
import os
import re
import stat
import subprocess
import sys
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path, PurePosixPath
from typing import NamedTuple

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


# Every way an artifact `_discover` finds can be invisible to Git under the
# name discovery produced. The tuple *is* the partial-reach message's cause
# list, so a route with no clause here — and a clause with no route — fails
# `test_a_partially_reached_corpus_is_refused_and_names_the_gap` on a count
# rather than waiting for a reader to notice the message is short one cause
# (`IV-14`: the third was reached by that finding's own reproduction and
# misdescribed by the two the message named).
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
# The two roots a lifecycle artifact may physically sit under, and the one
# identity it has either way. A repository the toolkit newly enters puts its
# artifacts under `docs/plumbrule/`, where they stop competing with the
# project's own documentation; a repository that already carries them under the
# bare `docs/` keeps them there, because every committed artifact is immutable
# and a physical move would rewrite the 900 frozen artifacts that cite them.
# Both roots resolve and neither is rewritten: `_canonical_artifact_path` folds
# the toolkit root onto the bare one for *identity only*, so a ref written
# either way names the same finding while every path this module hands to a
# subprocess stays the real one on disk.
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
DISCHARGE_WORD = "discharged"
LANDED_WORD = "landed"
DECISION_WORDS = {"rejected", DISCHARGE_WORD, LANDED_WORD}
DECISION_FIELDS = ("confirmed by", "reason", "revisit when")
LANDED_FIELDS = ("delivery commit", "read how", "value at decision")
# `references/inline-repair.md` owns the inline route; `inline_repair_bound` is the
# one definition of its bound, and both `analyze` and the dispatcher read it.
INLINE_REPAIR_TRAILER = "Inline-repair"
INLINE_REPAIR_LINES = 3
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
# The emitting report's own minute stamp is the only date this module reads: no
# Git call, no filesystem time, no clock. A path without one prints `—` rather
# than a date invented from an mtime a fresh checkout rewrites. `open` shows the
# date rather than a computed age so the same tree prints the same table on any
# day — the operator reads staleness off the column and the run stays testable.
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
# The abbreviated form: a source ref that repeats only the ID, taking its path
# from a full ref earlier on the same reader-visible line. It is deliberately
# backticked with the `#` against the opening backtick, because the safety of
# reading `#ID` as identity at all rests on backticks keeping prose out — the
# corpus spells every unbackticked `#ID` in prose and none of them as a ref.
# For the same reason the antecedent may only be a `GROUPED_REF` or a
# `BACKTICK_REF`: admitting a bare `PLAIN_REF` as the path source would let
# unbackticked text mint a ref after all, which is the accept-what-should-
# refuse direction of the very argument this form relies on.
CONTINUATION_REF = re.compile(rf"`#(?P<id>{FINDING_TOKEN}|{CARD_TOKEN})`")
# A near-miss ref: `.md#ID` whose leading text is not a recognised
# `docs/audits/` or `docs/impl-guides/` path — most often a path elided with
# `…` to shorten a long filename in prose. `_pattern_refs` correctly does not
# resolve it (nothing anywhere names the dropped root), but that silence reads
# as "zero refs, zero problems" to a caller that only checks counts, so the
# operator is handed a much later set-inequality error that never names the
# one cell it could not read. This names it instead.
UNREADABLE_REF_LIKE = re.compile(
    rf"(?P<lead>[^\s`]*\.md)#(?P<id>{FINDING_TOKEN}|{CARD_TOKEN})\b"
)
# A physical line that opens a new block rather than continuing the previous
# one. Antecedent scope is the *logical* line — every physical line a reader
# sees as one — because a `**Source:**` line long enough to be worth
# abbreviating is exactly the line long enough to soft-wrap, and four committed
# guides already wrap theirs. Scoping to the physical line would refuse (or
# worse, silently drop) the shape the abbreviation exists to serve.
#
# Fence and indented-code syntax is deliberately absent: the parser has already
# decided which lines a reader sees as code and `_drop_quoted` has removed
# them before any of this runs, so recognising a fence here would be a second
# fence grammar in the one module that owns none.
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
# A delimiter is exactly two tildes. Longer runs are different Markdown
# syntax (most importantly the `~~~` fence literal our own guides discuss),
# and taking a two-character slice out of one can pair two unrelated code
# examples across an entire document and erase live lifecycle rows between
# them. The lookarounds retain the existing multi-line span while making the
# delimiter boundary explicit.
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
    """The three quantities a base comparison actually has, kept apart.

    One number used to stand for all three — `reachable`, the artifacts Git can
    see *or* reported changed — and it fed both the non-vacuity rule and the
    success line. Because `tracked` is full on any healthy tree that number
    measures **Git visibility**, never what the comparison visited, so a clean
    tree printed `compared 620 of 620 artifacts against the base` while the
    comparison loop visited zero paths (`IV-12`).

    `visited` is what `_silent_downgrades` and the immutability loop actually
    walked (`changed & current`); `git_visible` is what was in scope and
    tracked (`tracked & current`); `discovered` is what `_discover` found. The
    rule still reads the union of the first two against the third — that is a
    real hollow-`ok` route and is kept — but the line now reports each of them.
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
    """The one process-local Markdown reader revision, kept as a named value.

    The memoized revision that once sat beside it was measured and deleted:
    -5.3% parse CPU against +174% peak RSS. The uncached reader is now the sole
    route, so this enum names a fact rather than offering a choice.
    """

    FULL_NO_CACHE_V2 = "full-no-cache-v2"


# The document is read by an implementation of CommonMark. Nothing in this
# module parses Markdown structure any more, and that absence is the point.
#
# `_visible_lines` collected seven findings across four cycles and every one was
# the same shape: a rule of ours reading a code block differently from a
# renderer. Each round replaced one local rule with a better local rule. The
# last of them made the opener test strictly smaller and provably spec-conformant
# on 32 of 32 cases against this very library, and the seventh payload existed
# anyway — because the missing piece was a *container model* (a closer is bounded
# by its containing block, not by its opener), which no line rule supplies. So
# the question is handed to the parser, and afterwards there is no fence-parsing
# code of this repository's own left to be wrong.
# The preset is a name of ours and therefore pinned by an assertion rather than
# by this line: `MarkdownIt()` already *means* `commonmark`, so the spelling
# reddens nothing on its own (`IV-07`). It is exported so an oracle can read it
# instead of restating it, and
# `test_the_parser_is_configured_as_the_commonmark_preset` compares the
# configured parser against the library's own preset, which is the half that
# fails when someone reaches for `gfm-like`, `js-default` or `zero`. That
# comparison is now also what `_BLOCK_ONLY` below is measured against, in
# configuration and over the whole corpus.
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


# The reader's own parser. A second instance rather than a rule disabled on the
# shared one, because disabling a rule on `_COMMONMARK` would (correctly) redden
# the assertion that pins it against the library's `commonmark`, and that pin is
# what every rule in this module rests on. The two are not assumed to agree:
# `test_both_parsers_read_every_tracked_document_identically` runs
# `_read_markdown` over every tracked `*.md` with each instance and compares the
# whole of what it returns, which is the assertion that makes this safe.
_BLOCK_ONLY = MarkdownIt(PRESET)
_disable_inline(_BLOCK_ONLY)

# `_BLOCK_ONLY` is the canonical parser.  Tests (and parser differentials)
# temporarily replace that binding with another parser; the observer below
# counts only reads that actually executed this one, so a differential's reads
# never inflate a canonical parser-call count.
_CANONICAL_BLOCK_ONLY = _BLOCK_ONLY

# The observer is an opt-in count from the process that actually executed
# ``check``.  It is not a cache and not a selector: normal guard output does not
# change.  The exact tagged line is intentionally easy for a later collector to
# remove *and only that line* before it compares semantic guard output.
OPTIMIZATION_OBSERVER_SCHEMA = "optimization-observer-v3"
OPTIMIZATION_OBSERVER_PREFIX = f"{OPTIMIZATION_OBSERVER_SCHEMA} "


@dataclass
class _MarkdownReadObserver:
    canonical_parser_calls: int = 0


_MARKDOWN_READ_OBSERVER: _MarkdownReadObserver | None = None

# The uncached reader is the executed reader, and the only one.  A memoizing
# revision was measured beside it and deleted rather than enabled: -5.3% parse
# CPU bought +174% peak RSS, so retaining the content map was the worse trade
# on the corpus this guard actually reads.
_MARKDOWN_READER_ROUTE = MarkdownReaderRoute.FULL_NO_CACHE_V2


def _observed_reader(
    reader: Callable[..., tuple[list[str], dict[int, int]]],
) -> Callable[..., tuple[list[str], dict[int, int]]]:
    """Count canonical reads for the opt-in observer; retain nothing.

    A parser differential swaps ``_BLOCK_ONLY`` to another object.  Those reads
    still execute, but they are not canonical reads and are therefore not
    counted.
    """

    def observed(
        content: str, *args: object, **kwargs: object
    ) -> tuple[list[str], dict[int, int]]:
        if _BLOCK_ONLY is _CANONICAL_BLOCK_ONLY and _MARKDOWN_READ_OBSERVER is not None:
            _MARKDOWN_READ_OBSERVER.canonical_parser_calls += 1
        return reader(content, *args, **kwargs)

    return observed


def _optimization_observer_line(observer: _MarkdownReadObserver) -> str:
    """Return the one machine-readable line an opt-in D2 arm may emit."""

    payload = {
        "canonical_parser_calls": observer.canonical_parser_calls,
        "schema": OPTIMIZATION_OBSERVER_SCHEMA,
    }
    return OPTIMIZATION_OBSERVER_PREFIX + json.dumps(
        payload, separators=(",", ":"), sort_keys=True
    )


def split_optimization_observer_output(output: str) -> tuple[str, int]:
    """Remove exactly one canonical observer line and return its parser count.

    A D2 collector must retain every ordinary output byte.  In particular, a
    lookalike tag, extra JSON field, non-canonical JSON spelling, or duplicate
    observation refuses normalization rather than becoming ordinary output.
    """

    retained: list[str] = []
    counts: list[int] = []
    # The observer collector is deliberately not another Markdown line model.
    # It only separates physical process-output records, retaining each exact
    # terminator so ordinary output remains byte-for-byte comparable.  CRLF,
    # CR, and LF are the only record endings this protocol accepts.
    lines: list[str] = []
    start = 0
    index = 0
    while index < len(output):
        if output[index] == "\r":
            end = index + 1
            if end < len(output) and output[end] == "\n":
                end += 1
            lines.append(output[start:end])
            start = end
            index = end
        elif output[index] == "\n":
            end = index + 1
            lines.append(output[start:end])
            start = end
            index = end
        else:
            index += 1
    if start < len(output):
        lines.append(output[start:])

    for line in lines:
        body = line.rstrip("\r\n")
        if not body.startswith(OPTIMIZATION_OBSERVER_PREFIX):
            retained.append(line)
            continue
        payload_text = body[len(OPTIMIZATION_OBSERVER_PREFIX) :]
        try:
            payload = json.loads(payload_text)
        except json.JSONDecodeError as error:
            raise ValueError(
                "optimization observer output contains a malformed tagged line"
            ) from error
        if (
            type(payload) is not dict
            or set(payload) != {"canonical_parser_calls", "schema"}
            or payload.get("schema") != OPTIMIZATION_OBSERVER_SCHEMA
            or type(payload.get("canonical_parser_calls")) is not int
            or payload["canonical_parser_calls"] < 0
            or payload_text
            != json.dumps(payload, separators=(",", ":"), sort_keys=True)
        ):
            raise ValueError(
                "optimization observer output contains a malformed tagged line"
            )
        counts.append(payload["canonical_parser_calls"])
    if len(counts) != 1:
        raise ValueError(
            "expected exactly one canonical optimization-observer-v3 line; "
            f"found {len(counts)}"
        )
    return "".join(retained), counts[0]


# The block types whose contents CommonMark does **not** parse as Markdown, so
# no line inside one can carry lifecycle identity. That is the meaning; the
# names are the parser's list of such types, not a judgement of ours.
#
# The set used to say "the two block types CommonMark shows a reader as code",
# which was false in a reachable way (`IV-02`): an `html_block` opening `<pre`,
# `<script`, `<style` or `<textarea` renders preformatted and one opening
# `<!--` renders invisibly, and a `## Card verification` table inside an HTML
# comment was visible to the guard while the renderer emitted no `<h2>` at all
# — a card closed from text no reader is ever shown, in a corpus that already
# carries 25 comment blocks under `docs/impl-guides/`.
#
# **Not inverted, and that is a decision rather than an omission.** Deriving
# quoted-ness from the renderer would mean rendering every document twice and
# mapping HTML back to source lines, which is a rule of ours about HTML instead
# of a rule of ours about Markdown — the same shape one level up. The names
# stay; what changed is that nothing now *asserts* them from memory. Two sweeps
# hold the set from both sides over every tracked `*.md`: a renderer
# differential fails when a type missing here leaves quoted text live, and
# `test_no_line_a_reader_is_shown_is_quoted` fails when a type listed here
# swallows a line the parser handed to an `inline` token. A block type this set
# forgets is a failing test, not a silent closure.
#
# `code_block` is the 4-column indented block, which the retired scanner did
# not model at all. Measured over the 450 tracked `*.md` at this commit,
# `html_block` moves 25 lines live→quoted in 4 files — every one of them a
# single-line `<!-- start-impl-record-evidence: … -->` marker — 0 lines
# quoted→live, and all 364 discovered artifacts parse to byte-identical
# handoffs, findings, downgrade refs, cards, projections, decisions,
# discharges, effects, results, verifications and errors.
QUOTED_BLOCKS = frozenset({"fence", "code_block", "html_block"})
# `_read_markdown`'s second result: line index → first line of the block that
# quotes it.
Quoted = Mapping[int, int]


@_observed_reader
def _read_markdown(
    content: str,
    inline_blocks: list[tuple[int, int]] | None = None,
) -> tuple[list[str], dict[int, int]]:
    """Split a document into lines and say which of them a reader sees as code.

    Both halves come from the parser, because keeping either one locally is
    what the last four cycles did.

    The **line array** is markdown-it's own. `str.splitlines()` breaks on
    U+000B, U+000C, U+001C-U+001E, U+0085, U+2028 and U+2029; CommonMark breaks
    only on `\\n`, `\\r` and `\\r\\n`. A single rendered line therefore became
    several lines to this module, so lifecycle identity could be hidden inside
    a sentence a reviewer reads as prose (`IV-05`). That is not hypothetical
    here: a committed guide in this repository carries a U+2028 and a U+2029
    inside a backtick span, and `splitlines()` reads that one bullet as three
    lines — the whole of the line-model difference over the corpus, 1055 lines
    read as 1053, in one file, identity unchanged. Taking the array from
    `StateBlock`'s own line marks — after the core
    pipeline has normalised `\\r\\n` and `\\r` — leaves no second line model to
    disagree with the first.

    The **quoted** half is the `map` of every `QUOTED_BLOCKS` token: the source
    line range the parser assigned the block, opener and closer included, in
    absolute document lines even for a block nested in a list item or a
    blockquote. The value keeps the block's first line so `_swallowed_lifecycle`
    can name what ate a report's content.

    Both halves are read off `_BLOCK_ONLY`, which is `_COMMONMARK`'s preset with
    the core rule producing neither of them turned off. Nothing here parses less
    Markdown for it: the block structure is the same block structure, measured
    file by file over the whole corpus.

    When requested, `inline_blocks` receives the line ranges of the inline
    tokens produced by this same block pass.

    `setdefault` and `min(end, len(lines))` are both **defensive**, and the
    honest reading is that neither branch has a reachable input here (`IV-17`):
    CommonMark gives these three token types no children, so none of them can
    contain another, and their maps never overlap or run past the last line.
    `test_no_quoted_range_overlaps_or_runs_past_the_document` measures exactly
    that over every tracked `*.md` rather than leaving the claim in prose — so
    a preset or block type that did nest two quoted ranges would fail there
    first, and the outermost-wins rule these two expressions encode would then
    have a subject.
    """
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


def _reader_visible(
    content: str,
) -> tuple[list[str], list[str], dict[int, int]]:
    """One reader-facing representation for every identity-producing parser.

    CommonMark still owns block structure: `_read_markdown` first decides which
    source lines belong to fences, indented code, and HTML blocks, and supplies
    inline-token ranges from that same pass. A backtick run opens a code span
    only when it is not escaped by an odd run of preceding backslashes and the
    next run of the same length closes it inside that inline block. Inside a
    code span, backslashes are literal. HTML comments and strikethrough inside
    the span stay literal. This step masks
    only HTML comments and Markdown strikethrough outside code spans, replacing
    every non-newline character with a space. Joining and splitting uses only
    the `\n` boundaries `StateBlock` already produced, and the equality
    assertion makes preserving source-line positions part of the function's
    contract.

    Every parser below receives this same `visible` line array. A hidden ref
    therefore cannot mint or close state through a table parser while the
    visible ref beside it remains available, and `_naming_mentions` reuses this
    representation instead of maintaining a second masking rule.
    """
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

    It takes **content**, and there is no line-list entry point beside it.
    The retired signature took an already-split list and rejoined it with
    `"\\n"`, which did not re-read the caller's split so much as *replace* it:
    `str.splitlines()` discards the separator it broke on, so each of the eight
    breaks CommonMark does not recognise came back as a real newline and the
    retired line model was fully alive here (`IV-01`, measured 8 for 8 — the
    production path returns `[]` where the helper returned `['## Handoff']`).
    Two entry points were two line models, and the `CR-05` documented-template
    gate read the second one: five Handoff bullets joined by U+2028 reported
    all five fields to that gate while the parser read one field and the
    artifact was INACTIVE, verbatim the failure the gate exists to prevent.

    So the parser owns the split at every entry point, and a caller holding
    lines has to say what document it means before it can ask.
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
    # Naming a *fence* is a fact here, not an assumption, and it is worth
    # stating why: every lifecycle heading is column-anchored, and every line
    # of the other quoting block carries four or more columns of indentation by
    # construction, so an indented code block can never contain one. Measured
    # over the 447 tracked `*.md`: 43 quoted lifecycle headings, all 43 in a
    # fence, 0 lines of any `code_block` starting at column 0 with content.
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

    A cell names a card when what remains after removing every ref and bare
    ID from it carries no word character — so `` `docs/…/guide.md#IMPL-01` ``,
    a bare `IMPL-01`, a grouped `` `docs/…/guide.md#{IMPL-01,IMPL-02}` ``, the
    same wrapped in bold, and any of them with a trailing period or joined by
    punctuation are all naming cells, while `unrelated typo; mentions IMPL-01
    only in passing` is not. Reading the whole row instead let an incidental
    mention anywhere in it license reopening a `verified` card: the regression
    disappeared from `open` and the run exited 0. The residue rule is the
    invariant stated directly — the cell names cards and nothing else — rather
    than a list of the prose shapes seen so far.

    An HTML comment and a strikethrough span are stripped, marker and content
    together, before any of that runs. An ID a rendered reader cannot see
    (`<!-- IMPL-01 -->`) or one shown crossed out (`~~IMPL-01~~`) must not
    license reopening a `verified` card on the strength of characters no
    reader is shown — the same reader-facing principle CR-02 named, applied to
    the naming cell itself rather than to a mention buried in prose. A cell
    naming a card outside the stripped span still licenses via that ref: only
    the hidden or struck span is removed, not the whole cell.

    A naming cell may hold refs, IDs, and punctuation only — no descriptive
    word (see `references/review-lifecycle.md`'s naming-cell rule). `holistic
    / IMPL-4` is therefore prose, not a naming cell, by the same residue test;
    write the bare ref instead.

    Abbreviated refs are deliberately *not* resolved here. An abbreviation
    carries no path of its own, exactly like the bare ID it shortens, so it
    reads as one — which keeps it under `_silent_downgrades`' existing refusal
    when a report's downgrades span more than one guide, where a card ID names
    nothing on its own.
    """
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
    residue = scan.masked
    for bare in ANY_ID.findall(residue):
        residue = residue.replace(bare, " ")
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

    Only a row whose first cell is a valid finding ID creates identity. Of
    those, only an `IV-nn` row — the identity the contract has always required
    for a reopening — feeds the mention set (`downgrade_refs`) that
    `_silent_downgrades` checks, and only from a cell that *is* the card's ref
    or bare ID rather than prose containing it. Any column still counts,
    because committed reports name cards in a Card, Source or Location cell;
    what no longer counts is a Problem cell that mentions the ID in a
    sentence, or a `CR-nn` row that never claimed to be a regression at all.
    Both used to license a silent reopening: `open` derives closure from rows,
    so the downgrade simply vanished. Prose inside `## Findings`, header and
    separator lines, and malformed rows create no identity and carry nothing.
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

    An outcome table in the artifact that *mints* the card records nothing.
    The contract says twice that only an **independent** `verified` outcome
    closes a finding, and until this refusal existed the separation was not
    enforced even at the level of two files: one `docs/impl-guides/guide.md`
    minting `### IMPL-01:` and carrying a `## Card verification` row for it
    closed its source finding, `check` exited 0 and `open` printed `0 / 1`,
    with no implementation report and no second artifact anywhere.

    It is the same refusal `_parse_decisions` already makes, for the same
    reason it makes it. A rejection's "only remaining structural safeguard …
    is that the decision lives in its own artifact instead of the guide that
    plans around it" — and that argument was never applied to the verification
    that closes ordinary work, which is the wider hole of the two. `##
    Card results` is refused symmetrically: a guide that reports implementing
    its own cards is the same collapse one step earlier, and leaving it legal
    would only move the self-judgement to the table nobody thought to check.

    The refused row records no outcome, so the refusal cannot double as the
    closure it refuses — the finding stays open and `check` exits non-zero.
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
            # An abbreviated first cell (`guide.md#IMPL-01`, or a bare `IMPL-01`)
            # matches no ref pattern, so the row would record no outcome and the
            # card would stay open against an immutable report. The only error a
            # reader then sees names the *Handoff* — the block that was written
            # correctly — or, when Scope is abbreviated too, nothing at all.
            # `_parse_decisions` has refused a bare ID by name since it existed;
            # this is that same refusal at the other identity-bearing table. A
            # first cell naming no card ID is a header, a separator or prose, and
            # still creates nothing.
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


def _parse_attempted_card_subset(
    lines: list[str],
) -> tuple[set[str] | None, list[str]]:
    """Read the implementation report's attempted-card declaration and its problems.

    A small legacy fixture often contains only ``## Card results`` and is still
    useful to parser tests, so the contract is activated by a real Summary
    section.  Once that section exists, omission, duplication, a repeated ref,
    a finding ref and a path the ref grammar cannot resolve are each a field
    problem rather than an inferred subset.

    The declared set is the resolved card refs and nothing else. A card ID the
    grammar does not resolve — bare, or a `#IMPL-n` with no full ref before it —
    is prose: the toolkit's own reports follow their exact refs with prose that
    repeats those IDs or names a card the round deferred, so it is neither read
    as a card nor refused. A declaration written *only* that way parses to an
    incomplete set, which the three-way equality already refuses.

    The problems are returned, never appended to `Artifact.errors`: the field
    became a contract after reports had been committed with other shapes of it,
    so they bind only a report that is not committed history, and `analyze` —
    which reads every committed report — must stay able to derive the graph from
    them. `_attempted_card_set_errors` is the one place that turns them into a
    refusal.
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
    # A field value that soft-wraps onto the next physical line is still one
    # logical line to a reader — `references/version-display.md`'s
    # display-target rule says so explicitly elsewhere in this toolkit — so
    # every non-blank continuation up to the next block opener joins the
    # start line before the (now `DOTALL`) pattern reads the value back out,
    # rather than losing everything past the first physical line.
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


def _parse_decisions(lines: list[str], artifact: Artifact) -> None:
    """Collect operator-confirmed rejections: the only closure outside `verified`.

    A row closes a finding, so every cell that keeps the closure auditable is
    mandatory — the exact `path#ID` ref, the single word `rejected`, who
    confirmed it, the reason, and the fact that reopens it. Identity comes from
    the first cell, as everywhere else here: a first cell naming no ID at all is
    a header, a separator, or prose, creates nothing, and leaves the finding
    open, which is the safe direction.

    The section is legal only in a report under `docs/audits/`, and that is a
    refusal here rather than a convention stated in the contract. A rejection is
    the toolkit's one closure that never passes through an independent
    `verified` outcome, and its only remaining structural safeguard — beyond "a
    rejection closes only work no active guide plans", which one author holding
    both halves satisfies by simply not writing the card — is that the decision
    lives in its own artifact instead of the guide that plans around it. Left
    unenforced the rule read as mandatory and was not: the identical table under
    `docs/impl-guides/` closed its finding and `check` exited 0, byte for byte
    the same behaviour. The prefix is matched against the artifact's path
    relative to `--root`, never an absolute one, so a decision report in another
    repository or a vault is judged by that root's own `docs/audits/`. A
    misplaced section records no decision at all, so the refusal cannot double
    as the closure it refuses. A bare ID there is refused rather than
    ignored, because `CR-27` names a row in every report that ever emitted one
    and a silent no-op would read as a closure to whoever wrote it. One ref per
    row: a group would spread a single reason and revisit trigger over several
    findings, and the per-finding reasoning is the entire reason this row
    exists. `Revisit when` is checked for presence and never for shape — a
    trigger reopens on reality while a date forces re-litigation on a schedule,
    but no regex separates "when a third party runs the workflow" from "in Q3",
    so the contract states that rule and this parser only refuses an empty
    cell. The vocabulary stays at one word; `duplicate`, `obsolete`, `deferred`,
    and any severity-based auto-close each need their own measured failure
    first. A malformed row records no decision, so a refusal never doubles as a
    closure. Duplicates are counted per artifact like every other row inventory
    in this module: the same finding decided twice across two reports closes it
    once and loses nothing, while twice in one table is an unreviewed copy.

    `discharged` is the vocabulary's second word and the one narrower exception
    to "a rejection closes only work no active guide plans". Measured: a finding
    whose substantive card is independently `verified` while a remaining card's
    DoD names text inside a committed, immutable report can be neither rejected
    (a guide plans it) nor verified (no legal edit satisfies the bullet), so it
    stays open through no defect in the code. The word is separate rather than a
    sixth cell bolted onto `rejected` because intent has to be declared: with one
    word the row's meaning would depend on whether the checker happened to find a
    conflict, and a plain rejection that grew an extra cell would silently gain
    override power over planned work. Declared, the strong word carries a
    mandatory sixth cell naming exact card refs — the verified card that carried
    the finding's substance and every planning card that cannot converge — or
    one, for the sole-planning-card case `_one_card_discharge` settles. Every
    precondition behind it is re-derived in `analyze`, where the cards and their
    outcomes are visible; this parser sees one artifact and can only check the
    row's shape, so it admits any positive count and decides none. Why those
    cards cannot converge is the reason cell's job, and no checker reads it,
    exactly as with `Confirmed by` and `Revisit when`.
    """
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
        artifact.decisions.append(ref)
    duplicates = sorted(
        ref for ref in set(artifact.decisions) if artifact.decisions.count(ref) > 1
    )
    if duplicates:
        artifact.errors.append(f"duplicate decision rows: {', '.join(duplicates)}")


def _parse_effects(lines: list[str], artifact: Artifact) -> None:
    """Collect the observable each finding claims, for a report that opts in.

    A finding says what is wrong and recommends a fix; nothing obliges it to
    say what would be observably different once the fix lands, so every closure
    the toolkit derives is a conformance closure — the card said do X, X exists.
    This table carries the missing falsifiable half: the observable, how to read
    it, and its value at emission, so a later outcome review can re-read the
    same number instead of re-litigating the recommendation. Structure follows
    `## Finding decisions` and for the same reasons — identity comes from the
    first cell, a bare `CR-27` names a row in every report that ever emitted
    one, and one subject per row keeps an observable attached to a single
    finding, because a group would spread one measurement over several. A row
    naming no ID at all is a header, a separator, or prose and creates nothing.

    Two rules are this section's own. The subject must be a finding *this*
    report emits: an expected effect for someone else's finding is a claim
    about a document its author does not own, and it would read as coverage
    while covering nothing here. And the table must be complete — a
    half-filled table is precisely how this obligation decays into ritual, so
    every `## Findings` row in the report needs exactly one row here.

    The whole check is gated on the heading being present, deliberately. Every
    committed report predates this obligation, `check --base HEAD` reads them
    all, and the immutability guard forbids editing them, so an unconditional
    requirement would deadlock with no legal repair. The forcing function for
    new reports lives in the skills and the contract; this parser only refuses
    an opt-in that is not carried through. Presence is read from the
    fence-stripped lines, so the worked example the contract quotes registers
    nothing, exactly as a quoted verification table closes no card.

    `effects` stays out of `_validate_scope`'s role precedence on purpose: a
    source report's Scope lists its own findings as bare IDs, and letting this
    section win that chain would demand exact refs there instead — a Handoff
    change no measured failure asks for.
    """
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
        # More than four cells means a literal bar inside a cell, which CommonMark
        # reads as a column separator: the published `Value at emission` is then a
        # fragment of the `Read how` command and no outcome review can re-read it.
        # The count travels to `guard_changes` instead of erroring here, because
        # every committed report predates this rule and is immutable — only the
        # artifact a run can still edit is refused.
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
    # The swallowed-report error travels on the same unconditional channel as
    # `unreadable`, not on `artifact.errors`, and for the same reason: `analyze`
    # reports `artifact.errors` only for an artifact that is active or carries a
    # Handoff, and a swallowed report is provably neither — `## Handoff` is a
    # lifecycle heading, so if none survives the fence then `_parse_handoff`
    # finds none either. Putting it on `artifact.errors` would file the report of
    # a silence into the one channel that silence suppresses.
    swallowed = _swallowed_lifecycle(raw, quoted)
    if swallowed and errors is not None:
        errors.append(f"{relative}: {swallowed}")
    lines = _drop_quoted(lines, quoted)
    _parse_handoff(lines, artifact)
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

    A committed file→symlink typechange (the `T` this module's `_changed_paths`
    now tracks) makes a guarded artifact's effective content the symlink's
    target — content this checker never reads or guards. Checking
    `path.is_symlink()` here closes the case at discovery, before any base is
    chosen, so both `check` and `open` fail loudly even with no Git history at
    all; a target byte-identical to legitimate content is rejected too, since
    the guard cannot tell a benign symlink from a mutable escape hatch.

    Both artifact roots are walked: the bare `docs/<kind>/` a repository the
    toolkit already lives in keeps, and the `docs/plumbrule/<kind>/` a
    repository it newly enters is born under. A repository carrying both is
    legal and discovers both. What is refused is a *collision* — two files
    whose canonical identity is the same, one under each root — because a ref
    resolves to one finding and two files cannot both be it.

    There is no second, retained-out side. A path-part retention boundary
    (`archive`) and its fixpoint re-admission pass lived here and were removed:
    every route into it is refused by this module's own immutability guard. An
    artifact only reaches an `archive` path by being moved there, and
    `guard_changes` rejects a committed rename of a committed artifact with
    `committed lifecycle artifact is immutable; write a new file` — so the
    boundary's operator instruction ("move a chain across when it is closed")
    could never be carried out, `find docs -type d -name archive` returned
    nothing, and the deferral it bounded could not happen. Nothing here reads
    content, so discovery stays derivable from a fresh clone with no stored
    decision, no manifest and no age input.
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

    `parse_artifact` reports two of its three products through a caller-owned
    list it appends to, and the third — the observer's parser count — through a
    module global. Neither channel crosses a process boundary, so a fan-out has
    to carry all three back as values. Every field is picklable on purpose.
    """

    artifact: Artifact
    errors: tuple[str, ...]
    canonical_parser_calls: int


def _parse_one(argument: tuple[str, str]) -> _ParsedArtifact:
    """Parse one artifact in isolation, in this process or in a pool child.

    It takes the two paths as strings and returns a tuple of plain values so
    the same function is the serial route *and* the pool's task; a route that
    parsed differently in a child would make the fan-out a second reader of the
    corpus, which is exactly what this module refuses everywhere else.

    The observer is rebound to a fresh instance for the duration and its count
    returned, rather than incremented in place: in a child the module global is
    a different object than the parent's, so counting in place would silently
    lose every read the pool performed. `_parse_corpus` adds the counts back,
    which is what keeps the observer's number identical on both routes.
    """

    global _MARKDOWN_READ_OBSERVER

    root_text, path_text = argument
    observer = _MarkdownReadObserver()
    previous_observer = _MARKDOWN_READ_OBSERVER
    _MARKDOWN_READ_OBSERVER = observer
    errors: list[str] = []
    try:
        artifact = parse_artifact(Path(root_text), Path(path_text), errors)
    finally:
        _MARKDOWN_READ_OBSERVER = previous_observer
    return _ParsedArtifact(artifact, tuple(errors), observer.canonical_parser_calls)


# Below this many artifacts the pool costs more than it saves: on this host a
# spawned child pays its own interpreter start and `markdown_it` import before
# it parses anything, while the corpus this guard actually reads is ~950 files
# whose block tokenisation dominates everything else. The number is a cost
# route, never a selection: both routes parse *every* discovered artifact, and
# the serial one below is what runs for a small root — which is most of this
# suite's own temporary corpora.
_PARALLEL_PARSE_MINIMUM = 64


def _child_can_import_this_module() -> bool:
    """Whether a spawned child can resolve `_parse_one` by name.

    `spawn` pickles a task as its module name plus qualname and imports that
    module in the child. Three cases reach here: this file run as a script,
    where `spawn` re-imports it by path and the name is never looked up; an
    ordinary `references.finding_guard` import, which a child resolves from the
    `sys.path` it inherits; and a file loader that registers this module under
    a name of its own — `tests/support.py`'s `load_guard` does exactly that,
    once per suite — which no fresh interpreter can find.

    Measured before this existed, on the third case over the live corpus: the
    pool started, every child died with `ModuleNotFoundError` and printed its
    traceback, and the run took 30.1 s to reach the answer the serial route
    produces in 20.0 s. The resolution below deliberately does **not** consult
    `sys.modules`, because the aliased module is registered there and would
    answer for the child.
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

    The artifacts are independent of one another — nothing a parse reads comes
    from another artifact — so the only things a fan-out has to preserve are
    result order and output. `ProcessPoolExecutor.map` yields in argument
    order, so the derivation downstream sees the same list it always saw, and
    `_parse_one` is the identical function on both routes.

    A pool that cannot start, or one whose children die, falls back to the
    serial route rather than failing the run: the whole-corpus parse is not
    negotiable, and a host that cannot spawn is not a reason to check less. An
    exception *raised by a parse* is not caught here, because it would not have
    been caught serially either.

    **A child never opens a pool of its own.** `spawn` — the default start
    method on this macOS host — re-imports the caller's `__main__` in every
    child, so a caller that runs `analyze` at module level with no
    `if __name__ == "__main__":` guard would have each child re-run it and open
    its own pool, and so on. Measured while building this: an unguarded probe
    script was still multiplying processes at 120 s and had to be killed, while
    the same derivation through `python3 -c` (no `__file__`, so nothing is
    re-imported) took 5.8 s. `parent_process()` bounds that to one serial parse
    per child instead of an exponential fan-out; the guard is not a fix for an
    unguarded caller, which Python's own documented rule already forbids.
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
    observer = _MARKDOWN_READ_OBSERVER
    if observer is not None:
        observer.canonical_parser_calls += sum(
            item.canonical_parser_calls for item in parsed
        )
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

    The prospective validator: the declaration's own field problems, then the
    three sets — `Attempted card subset`, Card results and Handoff Scope — which
    must be identical whatever the report's invocation. It binds a report that
    is **not committed history** — untracked, staged-new, a draft, or a
    Handoff-less stub committed inactive and completed later — and nothing
    else, because the field became a contract after implementation reports had
    been committed with other shapes of it, and a report active at HEAD is
    immutable: refusing one would leave `check` red with no legal edit, the
    deadlock `_effect_cell_count_errors` names. So `analyze` never calls this;
    `effective_attempted_cards` enumerates every caller and what each one
    decides with it.

    The Card results/Handoff Scope pair is not only checked here: that half is
    `_validate_scope`'s own role check and still binds every report, committed
    or not.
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
    - `tools/round_close.py::resume_machine` — committed history: resume reads
      committed blobs only, and re-measured cards are derived against this set.
    - `tools/wave_driver.py::launch_verify` — committed history: the protected
      verifier's judgment tier is read from the committed report's attempted set.
    - `tools/protected_codex.py::__init__` — committed history: the protected
      Codex verifier's admission derives the judged tier from the committed
      report's attempted set at the admitted head.
    """

    if committed or artifact.attempted_card_subset is None:
        return frozenset(artifact.results)
    return frozenset(artifact.attempted_card_subset)


def _validate_scope(artifact: Artifact) -> list[str]:
    """Validate the Handoff Scope against finding and card inventories.

    The precedence chain `card_sources or card_results or card_verifications or
    projections or decisions` picks the first non-empty of the five roles and uses
    it as the expected Scope — an implicit assumption that an artifact holds one role,
    never more than one. An artifact mixing two roles (e.g., source findings and
    results in the same document) would have its later tables exempt from Scope
    validation. No such artifact has been measured in the wild, and all templates
    enforce single-role structure, so a check that errors on multi-role artifacts
    is deliberately not implemented: when and if a measured case appears, this is
    where that check belongs.

    A ref mismatch used to print two full sorted lists of long paths and leave
    the reader to diff them by eye — the shorter list is not necessarily the
    correctly-written one, and nothing named which table produced either side.
    `_scope_ref_mismatch` replaces that with the set difference and the role
    that owns each half, so the message blames the actual unreadable cell
    instead of whichever side happened to be shorter.

    Scope may abbreviate a ref the same way a card `**Source:**` line may, so
    this is one of the two places an unresolvable abbreviation is surfaced —
    the other being `_parse_cards`. Reporting it from every row parser too
    would name the same cell several times.
    """
    scope = artifact.handoff.get("Scope", "")
    errors: list[str] = []
    exact_refs = set(_extract_refs(scope, errors))
    bare = _bare_ids(scope)
    finding_ids = set(artifact.findings)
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

    The row asserts two facts about the graph, and both are checked here rather
    than trusted: the finding's planned work already landed, and each other
    named card cannot legally reach `verified`. So each cited ref must be a real
    card planning *this* finding, exactly one of them must already carry a
    `verified` outcome, each other one must have run and stopped short
    (`RESIDUE_OUTCOMES`), and every planning card the row does not name must be
    verified too. One operator decision can foreclose several cards of one
    finding — measured as a 12-card finding whose config-split decision left one
    card `failed` and one `partial` — so the row names every such card rather
    than one. The last rule is what keeps the carve-out narrower than the
    no-override rule it excepts: a card that could still converge and simply has
    not been re-verified yet is ordinary open work, and admitting it would turn
    the row into a general escape hatch. A finding no guide plans is refused
    outright and pointed back at `rejected`, which already closes it. What the
    checker cannot read is *why* the named cards cannot converge — that is the
    reason cell, and it is the author's, like every other filled cell here.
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

    The multi-ref rule assumes one card carried the finding's substance beside
    the cards that cannot converge. A finding planned by **one** card whose DoD
    pinned a value later rounds legitimately moved has no `verified` card to
    name, and every other decision word refuses it — `rejected` because an
    active guide plans it, `landed` because a card planned it, and the multi-ref
    `discharged` because no named card is `verified`. Measured as `…-2115.md#OP-01`: `codex_grants: 2`
    became 4 across rounds 2–5, so the card can never reach `verified` and only a
    revert of committed work would make it.

    Both preconditions are re-derived here from the graph and neither is read
    from the row: the count of cards planning the finding, and the sole card's
    own recorded outcome. `partial` is the one admissible state — it says the
    card ran and converged as far as it can. `failed` and `blocked` are ordinary
    open work, `not checked` is an abstention that settles nothing on its own
    (the same reading `_silent_downgrades` takes of it, which is why a card
    recorded `not checked` in one round and `partial` in a later one still
    qualifies), and `verified` closes the finding without any decision row.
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

    Measured as `…-1150-unclosable-finding.md#OP-01`: the operator decided the
    work behind `…-flow-speed-gaps.md#OP-10` should not be done, and no closure
    word could execute that decision. Five cards across five committed,
    immutable guides plan the finding and none ever recorded `verified`, so
    `rejected` was refused for conflicting with planned work, `discharged` wants
    a `verified` card there is none of, `landed` wants a delivery commit for
    work that was never done, and `verified` wants a DoD the operator has
    decided must not be satisfied. The finding was held open in perpetuity by
    its own abandoned cards.

    The repair is to narrow what "actively planned" means rather than to mint a
    fifth decision word. The vocabulary's own rule is that a new word needs a
    measured failure no existing word can carry, and `rejected` carries this one
    exactly — the operator decided against work nothing is still doing — once
    the graph stops calling an abandoned card a live plan. A word would also
    have to be learned, written correctly, and re-derived; this is the same
    `rejected` row with a truer reading of the conflict beneath it.

    Two derivations, both from the graph and neither from the row:

    **Supersession.** A guide planning this finding is superseded when another
    guide *planning the same finding* carries a strictly later minute stamp.
    Lineage is the finding's own planning chain, never age: a newer guide that
    does not plan the finding contributes no stamp and supersedes nothing, and
    an unstamped guide neither supersedes nor is superseded. Superseded cards
    are exempt because the plan for that finding demonstrably moved on; the
    guide that took it over is judged on its own.

    **Terminal, non-verified.** Every card that is *not* superseded must carry
    at least one `TERMINAL_OUTCOMES` outcome. A card with no recorded outcome,
    or only `not checked`, is work still in flight and keeps the finding open —
    which is what makes "a finding with one terminal card and one card in a live
    guide stays open" true.

    A `verified` outcome anywhere disqualifies the finding outright, before
    either derivation: work that landed is closed by the verification, and this
    route may never take it back.

    It narrows the conflict rule, so it reaches `landed` as well as `rejected`.
    That is the same notion in both — what an active guide still plans — and
    carving it to one word would need its own reason. `landed`'s own bar is
    untouched and is the stronger of the two.
    """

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

    This is the module's only in-place rewrite of a parsed artifact, and the
    rule behind it is not visible from any call site: **a refusal never
    doubles as the closure it refuses.** A decision row that `analyze` turns
    down — because it conflicts with a live card, because its `landed`
    delivery commit does not resolve or exceeds its inline-repair bound, or
    because its discharge preconditions do not hold — must record no decision
    at all, or the derivation carries the finding as closed on the strength of
    the row that was just rejected.

    It takes an iterable rather than one ref because the three refusals do not
    have the same shape: the conflict path refuses a whole set at once, while
    the `landed` and discharge paths refuse one ref per iteration of their own
    loop. Order is rebuilt in place and never through a set, because
    `artifact.decisions` is a list whose order is consumed downstream.
    """
    dropped = set(refused)
    if not dropped:
        return
    artifact.decisions = [ref for ref in artifact.decisions if ref not in dropped]


_INLINE_TEST_PATH = re.compile(
    r"(?:\A|/)(?:tests?|__tests__)/|(?:\A|/)test_[^/]*\Z|_test\.[^/]+\Z"
    r"|\.(?:test|spec)\.[^/]+\Z"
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


def inline_repair_bound(
    numstat: Sequence[tuple[str, str, str]], named: str
) -> str | None:
    """Why one inline repair's change set exceeds its bound, or ``None``.

    The bound `references/inline-repair.md` states: at most one changed file
    within `INLINE_REPAIR_LINES` added and removed lines that the finding's own
    rows name, plus at most one test file whose change only adds lines, and
    never a lifecycle artifact or a dependency manifest. ``numstat`` is
    ``(added, removed, path)`` per changed path as Git prints it, so a binary
    path's ``-`` is no number; ``named`` is the text of the finding's own
    `## Findings` and `## Expected effects` rows.
    """
    if not numstat:
        return "it changes nothing"
    for _added, _removed, path in numstat:
        if _INLINE_STATE_PATH.match(path) or _DEPENDENCY_MANIFEST.search(path):
            return f"it changes {path}, a lifecycle artifact or dependency manifest"
    tests = [
        row for row in numstat if row[1] == "0" and _INLINE_TEST_PATH.search(row[2])
    ]
    rest = [row for row in numstat if row not in tests]
    if len(tests) > 1 or len(rest) > 1:
        return "it changes more than one file plus one added-only test file"
    for added, removed, path in rest:
        if not (added.isdigit() and removed.isdigit()) or (
            max(int(added), int(removed)) > INLINE_REPAIR_LINES
        ):
            return (
                f"it changes {path} by more than {INLINE_REPAIR_LINES} added or "
                "removed lines"
            )
        if not re.search(rf"(?<![\w./-]){re.escape(path)}(?![\w/-]|\.\w)", named):
            return f"it changes {path}, which the finding's own rows do not name"
    return None


def finding_rows(
    root: Path, artifacts: Iterable[Artifact], finding_ref: str
) -> tuple[list[str], list[str]]:
    """The cells of ``finding_ref``'s own `## Findings` and `## Expected effects` rows.

    Read from the active report that emits it, through the parser's own visible
    lines; a row that report does not carry is an empty list.
    """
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
    commits. Either way, an earlier commit carrying the trailer for the same
    finding makes this a second attempt.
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
    target = _canonical_artifact_path(finding_ref)
    history = _git(
        root,
        "log",
        "-z",
        "--fixed-strings",
        "--regexp-ignore-case",
        f"--grep={target.rpartition('/')[2]}",
        INLINE_REPAIR_FORMAT,
        "--end-of-options",
        commit or "HEAD",
    )
    if isinstance(history, str):
        return history
    if history.returncode:
        return f"its history is unreadable: {history.stderr.strip()}"
    for sha, refs in _inline_repair_trailers(history.stdout).items():
        if sha != commit and target in refs:
            return (
                f"{sha[:12]} already carries {INLINE_REPAIR_TRAILER} for it, so this "
                "is a second attempt"
            )
    finding, effect = finding_rows(root, artifacts, finding_ref)
    return inline_repair_bound(numstat, " ".join([*finding, *effect]))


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

    Parse every discovered artifact, index the active ones, then check what no
    single artifact can see on its own: that every card's source finding
    exists, that every outcome, projection and decision names something real,
    that a verification covers every card in the guide it verifies, and that a
    decision closes only work no active guide plans.

    It also *mutates* what it parsed, which is the one thing about this
    function a caller cannot infer from its signature: a refused decision row
    is stripped from `artifact.decisions` through `_strip_decisions`, so the
    refusal cannot double as the closure it refuses. That rewrite happens at
    exactly one place now; it used to happen at three, each restating the same
    rule in its own inline comment, buried in the module's longest function.

    It parses the **whole corpus**: every artifact `_discover` enumerates, with
    no retained-out side. A path-part retention boundary was tried here and
    removed — see `_discover` — so there is no subset of the committed corpus
    this derivation silently drops. `_parse_corpus` spreads that parse across
    processes on a large root, which changes what it *costs* and nothing else:
    the same artifacts, in the same order, through the same `_parse_one`.

    Returns the artifacts as parsed-and-adjusted, plus every error found. It
    writes nothing to disk and no state anywhere else.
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
            f"{artifact.path}: {error}" for error in _validate_scope(artifact)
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
        # A rejection closes unplanned work. Letting one override a live card
        # would make it a silent way to drop planned work, which is the loss the
        # lifecycle exists to prevent, so the conflict is an error on both sides.
        # A `discharged` row is the one declared exception, and it buys the
        # exemption only by re-deriving below what it claims about the graph.
        # `_abandoned_findings` is not a second exception but a truer reading of
        # the rule's own word: a card every guide left terminal and non-verified
        # is not work an active guide plans. A `landed` row also agrees with
        # planning `open` reads closed by verification, in either order, so a
        # later `verified` never revokes it; a rejection it contradicts stays.
        conflicted = [
            finding_ref
            for finding_ref in artifact.decisions
            if identity(finding_ref) in planned
            and finding_ref not in artifact.discharges
            and identity(finding_ref) not in abandoned
            and not (
                finding_ref in artifact.landed
                and _closed_by_verification(planned[identity(finding_ref)], outcomes)
            )
        ]
        errors.extend(
            f"{artifact.path}: decision on {finding_ref} conflicts with "
            f"{', '.join(sorted(planned[identity(finding_ref)]))}; a rejection closes only "
            "work no active guide plans"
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
        artifacts,
        errors,
        finding_aliases=aliases,
        resolved_findings=resolved_findings,
    )


# Every one of this module's Git calls runs *inside the audited project*, whose
# configuration and attributes the target's author controls. Git turns several
# of those into program execution during operations this module performs purely
# to read: `core.fsmonitor` on any index refresh, `core.hooksPath` and the
# default `.git/hooks/` on `post-index-change`, a `filter.<driver>.clean`
# whenever a stat-dirty path is re-hashed, and — in a partial-clone repository —
# `core.sshCommand` / `remote.<name>.uploadpack` when a missing blob is fetched
# lazily. All five were measured executing during `check` on this machine
# (CR-01, third cycle: v13 closed the `core.fsmonitor` instance alone).
#
# **This is deny-by-default, not a list of the keys that are known to matter.**
# The list is the design that already failed twice: each Git release may add a
# surface, and the previous comment here reasoned that "the executable hook is
# the one thing worth closing" while four other mechanisms were live. So the
# two entries below are *class* closures — `core.hooksPath` covers every hook
# name at once, including the ones a future Git adds, and it reaches a
# submodule's hooks too because `-c` propagates through `GIT_CONFIG_PARAMETERS`
# — and `GIT_NO_LAZY_FETCH` in `_HOST_GIT_ENVIRONMENT` closes the whole
# lazy-fetch transport class without naming a single transport key. What cannot
# be closed by configuration is *refused* instead, in `guard_changes`: a guarded
# path carrying a `filter` attribute, a driver name `-c` cannot express, and a
# nested repository under a guarded tree each end the run by name.
#
# `os.devnull` is the portable spelling (`/dev/null`, `nul` on Windows) and this
# module is not platform-gated. What the override needs is only that the value
# is not a directory holding hook scripts, which is true of the null device on
# both platforms; a platform where it somehow were a real directory would fall
# back to the ambient `core.hooksPath`, which is why the refusals above are
# independent of this line rather than layered on it.
#
# The protected role path has a separate subprocess environment boundary from
# ordinary guard operation.  Its caller-set `GIT_*` can redirect Git to another
# directory, index, object store, or config file, while `PYTHON*` can change a
# hook or helper interpreter.  The role-only context below removes that whole
# surface without silently tightening ordinary operator-facing guard calls or
# their legitimate `safe.directory` configuration.
_HOST_GIT_CONFIG = (
    "-c",
    "core.fsmonitor=false",
    "-c",
    f"core.hooksPath={os.devnull}",
)
_HOST_GIT_ENVIRONMENT = {"GIT_NO_LAZY_FETCH": "1"}
_ROLE_D2_TRUSTED_GIT_EXECUTABLE = Path("/usr/bin/git")


@dataclass(frozen=True)
class _RoleD2ProtectedGitBinding:
    """The dispatcher-verified Git dir and worktree for one role capture."""

    root: Path
    git_dir: Path


_ROLE_D2_PROTECTED_GIT: contextvars.ContextVar[_RoleD2ProtectedGitBinding | None] = (
    contextvars.ContextVar("finding_guard_role_d2_protected_git", default=None)
)


def _role_d2_trusted_git_executable() -> str | None:
    """Return the only Git binary accepted in the protected role context."""

    try:
        metadata = _ROLE_D2_TRUSTED_GIT_EXECUTABLE.lstat()
    except OSError:
        return None
    if (
        not stat.S_ISREG(metadata.st_mode)
        or _ROLE_D2_TRUSTED_GIT_EXECUTABLE.is_symlink()
        or not os.access(_ROLE_D2_TRUSTED_GIT_EXECUTABLE, os.X_OK)
    ):
        return None
    return str(_ROLE_D2_TRUSTED_GIT_EXECUTABLE)


def _role_d2_protected_git_environment() -> dict[str, str]:
    """Return the full environment allowlist for a protected role Git child."""

    return {
        "PATH": "/usr/bin:/bin",
        "LC_ALL": "C",
        "LANG": "C",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ATTR_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_NO_REPLACE_OBJECTS": "1",
    }


@contextmanager
def role_d2_protected_git_context(root: Path, git_dir: Path) -> Iterator[None]:
    """Bind protected planner Git to one dispatcher-verified checkout.

    Ordinary guard callers retain their operator-facing configuration and
    ``safe.directory`` behavior.  The dispatcher passes the exact resolved
    worktree and its normal or linked-worktree Git directory after rejecting a
    local ``core.worktree``/bare mismatch.  A ``ContextVar`` keeps that
    source-owned binding local to the task rather than mutating global state.
    """

    if not isinstance(root, Path) or not isinstance(git_dir, Path):
        raise ValueError("role D2 protected Git binding requires Paths")
    try:
        bound_root = root.resolve(strict=True)
        bound_git_dir = git_dir.resolve(strict=True)
    except OSError as error:
        raise ValueError("role D2 protected Git binding cannot be resolved") from error
    if not bound_root.is_dir() or not bound_git_dir.is_dir():
        raise ValueError("role D2 protected Git binding is not a directory")
    token = _ROLE_D2_PROTECTED_GIT.set(
        _RoleD2ProtectedGitBinding(bound_root, bound_git_dir)
    )
    try:
        yield
    finally:
        _ROLE_D2_PROTECTED_GIT.reset(token)


def _git(
    root: Path,
    *args: str,
    config: Sequence[str] = (),
    stdin: str | None = None,
) -> subprocess.CompletedProcess[str] | str:
    """Run a git subcommand with a 60-second timeout, insulated from the
    target repository's executable configuration.

    `config` carries per-call `-c` overrides that follow `_HOST_GIT_CONFIG`;
    today only the filter neutralisation `guard_changes` computes uses it, and
    it is argv for this one call, never anything written to the target's own
    configuration. `stdin` feeds the process's standard input, which
    `check-attr --stdin` needs because the guarded path list is unbounded and
    argv is not.

    Returns a CompletedProcess on success, a timeout error string on
    TimeoutExpired, or an OSError message string (e.g., when git is not found),
    all routed through the normal error channel.

    THE INVARIANT: no caller may touch `.returncode` or `.stdout` on this
    return value without first ruling out the `str` case — a caller that
    skips the check reads a wedged git as a clean answer, silently disabling
    whichever guard depends on it. Three rounds have each found one unrouted
    call site at a time (the timeout itself, then two sites, then a third),
    so the enumeration now lives here instead of in a report a fourth round
    could not check against:

    - `_default_base`: `rev-parse --is-inside-work-tree`, then
      `rev-parse --verify --quiet HEAD`.
    - `_resolve_base`: `rev-parse --verify --end-of-options <base>^{commit}`.
    - `_worktree_prefix`: `rev-parse --show-prefix`.
    - `_tracked_artifacts`: `ls-files -z -- docs/audits docs/impl-guides`.
    - `_changed_paths`: `diff --name-only … --end-of-options <base> …`, then
      `status --porcelain=v1 …`.
    - `_active_at_ref`: `show --end-of-options <base>:<path>`, once per
      changed artifact at the caller's base (`guard_changes`), and at `HEAD`
      through `_active_at_head`: once per changed artifact that recorded a
      malformed expected-effects row (`_effect_cell_count_errors`), once per
      active artifact whose attempted-card declaration the prospective
      validator refuses (`_attempted_subset_errors`), once per staged `M`
      lifecycle entry (`derive_staged_gate_plan`), and once per refused draft
      given a root (`_committed_history`, for
      `tools/report_preflight.py::draft_errors`, after its own `_default_base`
      and `_worktree_prefix` calls).
    - `analyze`: `cat-file --batch-check=%(objecttype) %(objectname)`, once per
      `analyze` that has `landed` decision rows, resolving their argument
      coordinates in one batch.
    - `_inline_repair_errors`: `log --no-walk=unsorted -z <trailer format>
      --stdin`, once per `analyze` that resolved any `landed` delivery commit.
    - `inline_repair_refusal`: `diff-tree … <commit>` for a trailered delivery
      commit, or `diff-index --cached … HEAD` for the dispatcher's staged set,
      then `log -z --grep=<report#ID> <trailer format> <commit or HEAD>`.
    - `_nested_repositories`: `ls-files -z --stage -- docs/audits docs/impl-guides`.
    - `_committed_verified_card_refs`: after its own `_default_base` calls,
      `ls-tree -r -z --end-of-options <HEAD> -- docs/audits docs/impl-guides`,
      then `cat-file blob <oid>` once per committed artifact whose working-tree
      bytes do not hash to its blob; only when a changed report, or a draft
      given a root, names a `/start-impl` repair.
    - `_declared_filter_drivers`: `config --null --get-regexp <filter key regex>`.
    - `_filter_attributed_paths`: `check-attr -z --stdin filter`.

    Each site binds its result to one name and isinstance-checks that name
    against `str` before doing anything else with it. That shape is not just
    documented: `tests/test_finding_guard.py`'s `git_call_sites` walks this
    module's own AST for every `_git(` call and asserts each one is routed,
    so a sixth site that skips the check fails that test instead of shipping
    silently a fourth time.
    """
    protected = _ROLE_D2_PROTECTED_GIT.get()
    executable = "git"
    environment = {**os.environ, **_HOST_GIT_ENVIRONMENT}
    prefix: tuple[str, ...] = ()
    command: list[str]
    cwd: Path | None = None
    if protected is not None:
        trusted_git = _role_d2_trusted_git_executable()
        if trusted_git is None:
            return "trusted role D2 Git executable is unavailable"
        try:
            actual_root = root.resolve(strict=True)
        except OSError:
            return "protected role D2 Git root cannot be resolved"
        if actual_root != protected.root:
            return "protected role D2 Git root does not match its binding"
        executable = trusted_git
        environment = _role_d2_protected_git_environment()
        prefix = (
            "--no-replace-objects",
            f"--git-dir={protected.git_dir}",
            f"--work-tree={protected.root}",
        )
        command = [executable, *prefix, *_HOST_GIT_CONFIG, *config, *args]
        cwd = protected.root
    else:
        command = [executable, *_HOST_GIT_CONFIG, *config, "-C", str(root), *args]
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
            cwd=cwd,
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

    `_changed_paths` and `_active_at_ref` both take `base` as a bare
    revision argument to `git diff` / `git show`. Resolving it here — via
    `git rev-parse --verify`, the same primitive `_default_base` already
    uses for `HEAD` — proves the value is a real commit before either
    downstream call site ever sees it, so neither is the first place an
    operator-typed string meets a `git` invocation that reads a revision
    positionally (CR-06). `main`'s leading-dash rejection already refuses
    an option-shaped `--base` before this function runs, but
    `--end-of-options` keeps this call's own safety independent of that
    ordering rather than resting on it: a value that still manages to
    start with `-` is read as literal revision text, not an option to
    `rev-parse` itself, and fails as "not a valid object name" instead of
    being silently consumed.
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
        root,
        "status",
        "--porcelain=v1",
        "-z",
        "--untracked-files=all",
        "--",
        ".",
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
# `round_close.py observe --outcome-accounting` produces one bounded root JSON;
# and `observe`/`ledger-init` retain the O(0) open set under `round-0/` before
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
    root: Path,
    requested_paths: Sequence[str] | None = None,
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
        if role in (
            StagedRole.UNKNOWN,
            StagedRole.AMBIGUOUS,
            StagedRole.DOCUMENTATION,
        ):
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

    `git diff --name-only` and `git status --porcelain` both print
    **repository-root-relative** paths, while `_discover` and `parse_artifact`
    produce paths relative to `--root`. The two namespaces are the same string
    only when `--root` *is* the work-tree root. Below it they never intersect,
    so `current.get(path)` was `None` for every changed artifact and
    `artifact.path not in changed` was always true: the silent-downgrade guard
    and the Handoff guard compared nothing and `check` printed `ok` (v12
    `CR-03`), while the immutability guard — which resolves repo-root-relative
    — still fired, so the failure was partial and easy to miss.

    Normalising was chosen over refusing a non-root `--root`. Refusing is
    simpler and would also be loud, but `open-threads/SKILL.md` runs
    `check --root <root>` for each operator-named repository root, which need
    not be a work-tree root, so refusing would retire a shipped flow to fix a
    bookkeeping bug. The prefix is resolved once here and every reported path
    is rewritten into `--root`'s namespace; nothing downstream has to remember
    which namespace it is holding.

    `--show-prefix` prints the empty string at the work-tree root and
    `sub/dir/` below it, always with a trailing slash. Only the newline is
    stripped: a directory name may legitimately end in a space.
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

    **Only `git diff` and `git status` output belongs here.** One tool, two
    conventions, and the next reader will not expect it: `diff --name-only` and
    `status --porcelain` print repo-root-relative paths whatever `-C` says,
    while `ls-files` prints cwd-relative ones — so under `git -C <root>` the
    tracked set is already in this namespace. Rewriting it too stripped the
    prefix a second time and dropped every path, emptying the tracked half of
    the reach set under any `--root` below the work-tree root. On a clean tree
    that half is the *only* input, so a healthy repository hard-failed the
    non-vacuity rule and stopped `open-threads` (`IV-01`, `IV-03`).

    A path outside the prefix is dropped rather than kept: `_discover` never
    saw it, so there is no artifact to compare it against, and keeping it would
    put a path from the other namespace into a set every downstream guard reads
    as `--root`-relative. The `diff`/`status` calls are already pathspec-scoped
    to `<root>/docs/…`, so in practice nothing is dropped — the filter is what
    makes that a fact rather than an assumption.
    """
    if not prefix:
        return set(paths)
    return {path[len(prefix) :] for path in paths if path.startswith(prefix)}


def _changed_paths(
    root: Path, base: str, config: Sequence[str] = ()
) -> tuple[set[str], list[str]]:
    """Enumerate every artifact path touched since `base`, both rename ends.

    `config` carries the filter neutralisation `_declared_filter_drivers`
    computed. These are the only two calls in this module that hash working-tree
    content, so they are the only two that can run a `clean` driver, and the
    overrides ride on them rather than on `_HOST_GIT_CONFIG` — a global override
    would also reach `show`, where a neutralised driver would change what the
    immutability guard reads rather than only what it executes.

    `--no-renames` keeps a committed `git mv` visible as one addition plus one
    deletion: with rename detection active the diff prints only the
    destination, the vanished source never reaches `_active_at_ref`, and a
    committed rename of a committed artifact passes the immutability guard.
    The status side reports rename records with both ends and is parsed as
    such in `_status_paths`.

    `--diff-filter=AMDRT` adds `T` (typechange) to the base set: without it a
    committed file→symlink swap is invisible to this diff, so the swapped
    path never reaches `_active_at_ref` and the artifact's effective content
    becomes the unguarded symlink target — mutable forever with green checks.
    `T` covers both directions (file→symlink and symlink→file); only the
    file→symlink direction is regression-tested, since that is the one that
    defeats the guard. `_discover` separately rejects a symlink still present
    in the worktree, closing the case even before a base is chosen.

    `--no-relative` pins the **namespace**, which `_under_root` assumes and
    could not check. `diff.relative=true` makes this call print paths relative
    to the current directory — `--root` itself, under `git -C <root>` — so
    below the work-tree root every path failed `_under_root`'s prefix test and
    was dropped, the changed set emptied, and the immutability, silent-downgrade
    and Handoff guards visited nothing. The partial-reach rule cannot see that:
    `ls-files` is unaffected, so reach stays at `C == T` by construction
    (`IV-09`, measured `compared 2 of 2`, exit 0, against a control that exits
    1). Pinning it here rather than refusing the config leaves an operator's own
    `diff.relative` preference working everywhere else, and it is the only site
    that needs it — `status --porcelain` ignores `status.relativePaths` and
    always prints repository-root-relative paths.
    """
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

    Closure unions outcomes across reports without ordering, so a later
    `failed`, `partial`, or `blocked` outcome cannot reopen an already closed
    finding on its own. The base comparison supplies the order the union
    lacks: a changed report that downgrades a card an unchanged committed
    report marked `verified` must carry each regression in a `## Findings`
    row — an `IV-nn` row naming the downgraded card in a cell that *is* that
    card's exact `path#IMPL-nn` ref or bare ID, the forms committed reports
    use, in any column. Accepting any finding row at all licensed a second,
    unnamed regression; accepting a mention anywhere in the row licensed a
    report whose only tie to the regression was an incidental ID inside an
    unrelated row's prose, and accepting any finding ID licensed a report
    carrying no `IV-nn` identity at all — every loss is silent, because
    `open` derives closure from rows alone. A card ID is unique only within
    its own guide, so a bare ID stops naming anything once a report's
    downgrades span more than one guide: a single bare `IMPL-1` row would
    license `guideA#IMPL-1` and `guideB#IMPL-1` together, one of the two
    always unnamed. The bare form is
    therefore accepted only for the single-guide case, which is what
    committed reports use today; a report downgrading cards across more than
    one guide must name each by its exact `path#IMPL-nn` ref. `not checked`
    is absent on purpose — abstaining from a check contradicts nothing, and
    demanding a finding there would punish an honest partial-coverage report.
    Only changed artifacts are named, so the error is always fixable in the
    file being written.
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

    The history a `/start-impl` repair recommendation is judged against, with
    one answer for every `--base` and every working tree: the reports
    `_active_at_head` calls immutable, at their committed bytes. It was once
    every active artifact outside `changed`, and `changed` follows `--base`, so
    a base older than the verifying report dropped that report and the same
    inadmissible recommendation passed `check --base HEAD~1` while `--base
    HEAD` and draft preflight refused it
    (`docs/audits/latest-changes-review-20260928-1654.md#LCR-01`).

    Nothing uncommitted is history: an untracked or staged report, or a
    Handoff-less stub committed first and completed since (inactive at HEAD),
    so the report under check never justifies itself. A working-tree edit of a
    committed report cannot rewrite history either: its HEAD blob is read. A
    committed `verified` stays history when a later report re-measures the
    card, because closure is the optimistic union and only an `IV-nn` row
    carries the regression. The same-attempt `## Superseded report` rule names
    implementation reports, which record no `verified` rows, and a verification's
    `Source reports` restatement, whose rows are its original's byte for byte.

    `current` is the caller's parse of the working tree: a file whose bytes
    hash to its HEAD blob reuses that parse, in memory and with no checkout
    filter. A file that matches only once CRLF becomes LF holds the blob's
    exact bytes (an `autocrlf` or `eol=crlf` checkout), so those bytes are
    parsed without asking Git, and skipped when they have no
    `## Card verification` section to verify anything; measured, one
    `cat-file` per such file cost 48 s where reuse cost 0.3 s. Only a file that
    is missing or edited costs a `cat-file`.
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

    Admission (`required_implementation_cards`) selects the latest measured
    partial/failed/blocked rows; the dirty routing set is the cumulative union,
    in which a card a committed report verified stays closed. A report that
    re-measures such a card `partial` beside a still-dirty one therefore has a
    routing set smaller than its admitted repair, and publishing the routing set
    as the command hands the next session a command the contract refuses.
    Measured on Asystent's 1146 head, where replay rendered the routing set
    `{IMPL-122,IMPL-126,IMPL-127}` as the terminal ledger's `repair_cards` and
    the handover then treated it as the repair, against the admitted
    `{IMPL-122,IMPL-126,IMPL-127,IMPL-129}` that report 1146's own command
    named. This rule keeps a report from making the same substitution; replay
    now records admission itself. Every repairable row belongs to the attempt:
    no tool passes declared-scope changes, and a legal chain never lets an
    attempted dirty card abstain, so this report's own rows are that selection. When
    every one of them is a card a committed report verified, nothing is dirty
    and only the target-IV replan may follow.

    Pure over parsed state; the caller scopes it to reports that are not
    committed history, because a committed report is immutable.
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
    root: Path,
    changed: set[str],
    current: dict[str, Artifact],
    prefix: str,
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

    "Can the author still fix it?" has one answer for every `--base`, and it is
    the immutability guard's own: a path *active* at HEAD is immutable history,
    and anything else is still editable — absent from HEAD, or committed only as
    a Handoff-less stub, which `_active_at_ref` reads as inactive and the guard
    therefore lets its author complete. Mere presence at HEAD was wider than
    that rationale: a stub committed first and completed later carried any
    malformed field past both rules. `_effect_cell_count_errors`,
    `_attempted_subset_errors`, `_repair_invocation_errors`,
    `derive_staged_gate_plan` and draft preflight all ask it here, so no two of
    them can drift apart on what "new" means.

    `prefix` is `--root`'s place in the work tree (`_worktree_prefix`), because
    `HEAD:<path>` resolves from the work-tree root. A git that never answered
    returns its error string, never a "not committed": reading silence as absence
    would refuse an immutable artifact, and reading it as presence would wave a
    new one through.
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

    The scope is "not committed history" — not active at HEAD — exactly as
    `_effect_cell_count_errors`'s is and for the same measured reason: `changed`
    is relative to the caller's `--base`, so a base older than a committed report
    would put an immutable file back in scope. HEAD is looked up only for an
    artifact the pure validator already refuses, so a clean corpus costs no Git
    call at all.

    `prefix` is `None` when there is no HEAD at all — an unborn repository or a
    root outside Git, where bare `check` skips the base comparison. Nothing is
    committed there, so every report is new and every refusal stands. `check`
    enforces this, and so do `open`, `cards` and `closed` when given `--base`,
    through `guard_changes`; base-free they stay lenient derivations of whatever
    the artifacts say.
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

    `_parse_effects` records the count and raises nothing, because the rule is
    prospective: measured at this rule's own commit, 63 committed reports carried
    such a row, every one of them immutable, so an unconditional refusal would
    deadlock `check` with no legal repair.

    The scope is therefore **not being active at HEAD** (`_active_at_head`), not
    membership of `changed`, and the difference is not cosmetic: `changed` is
    relative to the caller's `--base`, so a base older than a committed report
    puts that report back in scope and the guard refuses an artifact nobody may
    legally edit. Measured on this repository — `check --base 1f99533^` refused
    `…-0418-boundary-package.md#OP-07`, committed and immutable, over a six-cell
    row, while `--base HEAD` passed. Being active at HEAD answers the only
    question this rule has, "can the author still fix it?", the way the
    immutability guard does and the same way for every base; an inactive stub
    committed first is still being written.

    A bar inside a code span is still a column separator to CommonMark, so the
    subject is the rendered cell count and never a character search: the
    `…-1922.md#OP-05` row published `prior to)[^.]{0,80}(launch` as its value at
    emission, and `outcome-review` then compared a later tree against a fragment
    of the regex that was supposed to read it.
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
        negative_control_key_coverage_defects,
        proxy_reading_defects,
    )

    errors: list[str] = []
    for path in candidates:
        text = (root / path).read_text(encoding="utf-8")
        defects = proxy_reading_defects(text)
        defects.extend(negative_control_key_coverage_defects(text))
        if not defects:
            continue
        history = _active_at_head(root, prefix, path)
        if isinstance(history, str):
            errors.append(f"{path}: {history}")
        elif not history:
            errors.extend(f"{path}: {defect}" for defect in defects)
    return errors


def _reach_error(reachable: set[str], discovered: set[str]) -> list[str]:
    """Refuse a base comparison that reached fewer artifacts than it discovered.

    Fourth instance of the hollow-`ok` class, and the first fix written against
    the *state* rather than one more input. A typo'd `--root` (v10 `CR-20`) and
    an empty `--base` (v11 `CR-07`) were each closed by refusing one specific
    value, which is why there was a third: `--root` below the work-tree root
    reached the same state through a namespace mismatch nobody had enumerated.

    So the rule here is not about any input. It reads the outcome: how many of
    the artifacts `_discover` found could the base comparison see at all —
    tracked by Git, or reported changed after normalisation into `--root`'s
    namespace. Any shortfall means the immutability, silent-downgrade and
    Handoff guards never ran for the rest, while those artifacts still
    contribute findings, cards and outcomes to the graph.

    **The threshold, not the mechanism, is what changed.** Both numbers were
    already computed and already printed on the `ok` line — as `compared 1 of 4
    artifacts against the base`, the wording `IV-12` retired — so a broken
    artifact among the three unreached was an observed state that nothing failed
    on: a green CI gate reading a disclosure no gate read. Two
    routes reach it and neither is exotic: a symlinked `docs/audits` directory,
    which `rglob` follows and Git does not track under that name (`IV-11`), and
    a filename written NFD on macOS while Git stores NFC, so the two strings
    never compare equal (`IV-12`).

    The unreached paths are named because the count alone does not say which
    artifact went unchecked, and with the names in hand each cause is one read
    away.

    Two boundaries this rule deliberately does **not** cross. A repository with
    no artifacts reaches zero of zero legitimately and passes — there is
    nothing for the guards to have missed. And an artifact the current round
    just wrote is untracked, therefore reported by `status --untracked-files=all`,
    therefore in `changed`, therefore reached: measured at `compared 3 of 3`
    both brand-new and staged, so this is not a refusal of every round's own
    new report.

    What it does not buy is a full coverage guarantee, and it is **not** the
    closure of the namespace class — reading it as one is what left that class
    open for two rounds (`IV-12`). It is a floor over the *outcome*, never a
    replacement for pinning each Git namespace at its call site:
    `diff.relative=true` emptied the changed half while `ls-files` kept the
    tracked half full, so reach stayed at `C == T` and this rule could not see
    it at all (`IV-09`/`IV-10`). That one is closed where it lives, in
    `_changed_paths`; the residue — a rewrite that keeps a path it should have
    stripped — is closed by `_namespace_error`, which reads the changed half
    against Git's own output instead of against the tracked half.
    """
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

    `_reach_error` is a floor over the *outcome* and explicitly does not buy
    this: `tracked` holds reach at `C == T` whatever the changed half does, so
    the v12 `CR-03` namespace mismatch reintroduced in-process returns `[]` with
    a full-looking count and exit 0 while the silent-downgrade and immutability
    guards compare nothing (`IV-12`, measured `compared 3 of 3`).

    So this reads the invariant directly instead of a symptom. `_changed_paths`
    prints repository-root-relative paths and is pathspec-scoped to `<root>/docs`,
    and `_under_root` rewrites them into `--root`'s namespace by stripping
    `prefix`. Therefore an artifact is in the visited set **exactly when** its
    repository-root spelling is in the raw output — an identity that holds by
    construction whenever the rewrite is correct, and one this function can
    check without a second Git call. It is not a coverage claim and not a
    threshold: any disagreement means the rewrite dropped or kept a path it
    should not have, and every guard downstream of it is comparing the wrong
    set.

    The one direction it deliberately does not read is a raw path that never
    carried `prefix` at all — `diff.relative=true`'s shape. That is closed at
    its call site by `--no-relative` (`IV-09`/`IV-10`), and reading it here
    would refuse a legitimate tree: a work-tree-root artifact whose path string
    happens to equal a `--root`-relative one is a real, if unusual, layout.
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

    A submodule under `docs/audits/` or `docs/impl-guides/` carries its own
    configuration, and `_HOST_GIT_CONFIG`'s `-c` overrides only reach it
    because Git republishes them through `GIT_CONFIG_PARAMETERS` — a
    propagation rule this module does not own and cannot pin. Measured: a
    submodule-declared `filter.<driver>.clean` executed during the parent's
    own `status` while the guard printed `ok` and exited 0. So the guarded
    trees refuse a nested repository by name rather than recursing into a
    second configuration domain whose surfaces this module would then have to
    enumerate — which is the design this whole file rejects.

    Nothing else changes: a submodule anywhere *else* in the target is not
    the guard's business and is never listed here, because the pathspec is
    the same two directories every other call site uses.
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

    Measured, with the marker cleared *after* fixture setup so the fixture's own
    `git add` cannot forge the result: a driver attached only to **non-guarded**
    paths still executes during this module's `status`, whenever a guarded path
    is stat-dirty at the same time (`src/* filter=pwn` with both `src/…` and
    `docs/audits/…` touched — the ordinary state of every lifecycle round, since
    the round writes its own report). Touching either side alone does not
    reproduce it. That is why the path-attribute refusal in `guard_changes` is
    not sufficient on its own and this neutralisation exists beside it.

    Why it is sound rather than the correctness trap neutralisation usually is:
    disabling a driver makes Git hash the working tree *raw*, so a path whose
    committed blob was produced by that driver reads as modified. For guarded
    paths that would be a fabricated immutability verdict — which is exactly
    why `guard_changes` **refuses** a guarded path carrying a `filter` attribute
    before this config is ever used. By the time a run proceeds, no guarded path
    has a driver, so this changes nothing the guard reads; the only paths it can
    misjudge are ones outside the `docs/audits`/`docs/impl-guides` pathspec,
    whose modified-ness the guard never looks at. It writes nothing: these are
    argv words for one call.

    An empty result is the common case and the `returncode == 1` one: `git
    config --get-regexp` exits 1 when nothing matches, which is "none declared",
    not a failure. The read follows `include.path` like any config read, so a
    target pointing it at a FIFO wedges this call — but every other `_git` call
    in this module already parses the same configuration, so the bound is the
    helper's existing 60-second timeout and the exposure is not new.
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

    `git check-attr` resolves attributes and executes nothing — measured, which
    is what lets it run before the first `diff`/`status` rather than after the
    damage. Paths are fed NUL-delimited on standard input and are
    `--root`-relative, the namespace `_tracked_artifacts` and `_discover` both
    already produce; `git -C <root>` resolves them against `--root`.

    **A `filter` attribute on a guarded path is refused, not neutralised, and
    the refusal is the point of this function.** A clean filter rewrites what
    Git stores, so the committed blob is no longer the artifact — measured with
    a constant-output driver on `docs/audits/*`: `_active_at_ref`'s
    `git show <base>:<path>` read that constant, parsed it as an artifact with
    no Handoff, concluded the path "was not active at base", and skipped the
    immutability guard entirely. A rewritten committed report then printed
    `finding guard: ok` and exited 0, against a control that exits 1 — the exact
    scenario `test_rewriting_a_committed_report_is_refused` exists to catch. The
    information is not recoverable by any reading: the clean side is lossy and
    `git show` can only hand back what was stored. Refusing is therefore the
    only correct answer, and neutralising the driver here would instead
    manufacture a *false* immutability error on every filtered path.

    Scoped to attributes, not to configuration, so an ordinary git-lfs machine
    is untouched: a global `filter.lfs.*` declaration attaches to nothing under
    `docs/audits/**` unless the target's own `.gitattributes` says so, and a
    config-scoped refusal would have failed that machine for no reason.

    The residual this cannot see, stated rather than implied: attributes are
    read from the working tree, so a target that committed a filtered blob and
    then deleted the attribute leaves a base blob no attribute names. Git has no
    way to ask "what were this path's attributes at `<base>`" that does not read
    a tree the same target authored, so that case is out of reach of attribute
    inspection altogether rather than being an omission here.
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
    # Three sets, not one. `visited` is what the loop below walks and what
    # `_silent_downgrades` reads; `git_visible` is what Git can see at all;
    # their union against `current` is what the non-vacuity rule tests. The
    # union used to be all three, and on a healthy tree `git_visible` is full,
    # so the union could never fall below `current` for a reason `visited`
    # alone would have made obvious (`IV-12`).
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
    errors.extend(_attempted_subset_errors(root, current, prefix))
    for path in sorted(changed):
        active, show_errors = _active_at_ref(root, base, f"{prefix}{path}")
        errors.extend(show_errors)
        if active:
            errors.append(
                f"{path}: committed lifecycle artifact is immutable; write a new file"
            )
        artifact = current.get(path)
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


def open_findings(analysis: Analysis) -> list[tuple[str, str, str]]:
    derived = card_evidence(analysis)
    by_finding = derived.by_finding
    attempts = derived.attempts
    verifications = derived.verifications
    attempt_evidence = derived.attempt_evidence
    verification_evidence = derived.verification_evidence
    rows: list[tuple[str, str, str]] = []
    decided = analysis.decided
    for finding in sorted(analysis.findings):
        if finding in decided or finding in analysis.resolved_findings:
            continue
        groups = by_finding.get(finding, {})
        if not groups:
            rows.append(("unplanned", finding, "no guide"))
            continue
        if _closed_by_verification(
            (card for cards in groups.values() for card in cards), verifications
        ):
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
            deciding[analysis.canonical_finding(ref)].append(artifact.path)
    rows: list[tuple[str, str, str]] = []
    for finding in sorted(analysis.findings):
        if finding in decided:
            closers = sorted(set(deciding.get(finding, [])))
        elif finding in analysis.resolved_findings:
            closers = [analysis.resolved_findings[finding]]
        else:
            groups = by_finding.get(finding, {})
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


def _print_open(analysis: Analysis) -> None:
    rows = open_findings(analysis)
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

    Ordered by citing path and then by position in it, so the same corpus names
    the same citation on every run and on every machine. The subject is the
    committed blob rather than the working tree: what cannot be repaired after
    a move is the text Git has already frozen.

    The raw cited path is what matters, never the canonical one — a committed
    ref already written as `docs/plumbrule/audits/x.md` names where the file is
    *going* and the move makes it right, while `docs/audits/x.md` names where it
    is now and the move makes it wrong. Reading the canonical form here would
    conflate the two and refuse the migration it is meant to allow.

    The scan is the raw committed bytes, with no reader-visible masking: a path
    named inside a fenced example goes just as stale as one named in a live row,
    and for an operation that moves files the wider reading is the safe one.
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

    Opt-in and nothing else's business: no skill, no gate and no other command
    in this module calls it, so an ordinary run never moves a file. It is the
    escape for the repository that adopted the toolkit before the toolkit had
    its own root, and it is honest about the repositories it cannot serve —
    every committed lifecycle artifact is immutable, so a committed citation of
    a path that moves can never be repaired, and the migration refuses rather
    than leaving a frozen ref pointing at nothing.

    The whole move is decided first and executed second, so a half-migrated
    corpus is impossible. A destination that is already occupied needs no check
    of its own: the occupying file is an artifact under the toolkit root with
    the moving file's identity, which is exactly the collision `_discover`
    refuses above, and a second check here would only restate it worse.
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
        "command",
        choices=("check", "open", "closed", "cards", "gate-plan", "migrate"),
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
    parser.add_argument(
        "--observer-json",
        action="store_true",
        help=(
            "check only: append one optimization-observer-v3 JSON line with "
            "the canonical Markdown parser-call count"
        ),
    )
    args = parser.parse_args()
    global _MARKDOWN_READER_ROUTE, _MARKDOWN_READ_OBSERVER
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
        # An empty or whitespace-only --base must not silently read as "no
        # base" — that path skips the default-to-HEAD logic below *and* the
        # no-HEAD warning (args.base is not None), producing a fully silent
        # hollow "ok" with every Git-backed guard disabled. Checked before
        # `analyze` runs, mirroring the --root validation above, so a CI step
        # that fails to set its output cannot be mistaken for a clean gate.
        print(
            "ERROR: --base must not be empty or whitespace-only; omit --base "
            "to use the default",
            file=sys.stderr,
        )
        return 1
    if args.base is not None and args.base.startswith("-"):
        # CR-06: an option-shaped --base (e.g. `--output=/tmp/x`) reaches
        # `git diff … <base>` and `git show "{base}:{path}"` with no `--`
        # terminator, so git reads it as an option to itself rather than a
        # revision — measured writing an operator-chosen file via `git
        # diff --output=…` while the guard still printed a hollow "ok".
        # A real Git revision never starts with `-`, so refusing one here
        # is not a functionality loss; checked before `analyze` runs,
        # alongside the --root and empty-`--base` validations above.
        print(
            "ERROR: --base must not start with '-'; a real Git revision "
            "never does, and an option-shaped value can be misread as a "
            "git option instead of a commit",
            file=sys.stderr,
        )
        return 1
    if args.observer_json and args.command != "check":
        print("ERROR: --observer-json is accepted only by check", file=sys.stderr)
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
                "ERROR: migrate moves files and does not accept --base",
                file=sys.stderr,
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
    observer = _MarkdownReadObserver() if args.observer_json else None
    previous_observer = _MARKDOWN_READ_OBSERVER
    _MARKDOWN_READ_OBSERVER = observer
    try:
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
                # No HEAD — an unborn repository or a root outside Git — means
                # nothing is committed, so every report is new. The base
                # comparison has nothing to compare with, but the attempted-card
                # contract is not a comparison and still binds every report here.
                # `open`, `cards` and `closed` never reach this branch: they stay
                # lenient derivations of whatever the artifacts say.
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
            _print_open(analysis)
        elif args.command == "closed":
            # Base-free like `open`, and its exact complement: the closed side of the
            # same tracked set, so a severity floor can be picked against a rate.
            _print_closed(analysis)
        elif args.command == "cards":
            # Base-free, like `open`: this is a derivation of what the artifacts say,
            # never a comparison against a commit.
            _print_cards(analysis)
        else:
            # The open count rides on the one command every lifecycle step already
            # runs, so open work stays visible without a separate checkpoint. The
            # analysis is already built; `open` remains the detailed listing.
            #
            # `ok` is never bare: what the base comparison actually reached is named
            # on the same line, so a run that checked nothing cannot look like a run
            # that checked everything and found nothing. The clause is appended
            # after the closing bracket, leaving the counts inside it byte-stable
            # for anything already reading them.
            #
            # Three numbers rather than one ratio (`IV-12`). `compared N of N
            # artifacts against the base` was true of Git visibility and read as a
            # claim about work done: on a clean tree it said 620 of 620 while the
            # comparison loop visited zero paths. Reporting `visited` *alone* would
            # be the opposite error — an empty repository and an ordinary clean tree
            # would both print 0, which four tests read as legitimate — so it is
            # reported beside the other two, never as a replacement.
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
    finally:
        if observer is not None:
            print(_optimization_observer_line(observer))
        _MARKDOWN_READ_OBSERVER = previous_observer


if __name__ == "__main__":
    raise SystemExit(main())
