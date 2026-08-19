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

import functools
import re
import subprocess
import unittest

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

# IMPL-20 (`…-0902.md#IV-01`): the one content-taking entry point every identity parser
# in this repository consumes, `references/finding_guard.py`'s own `_visible_lines`,
# loaded under a module-registration name unique to this file so importing this module
# never rebinds another suite's `sys.modules` entry — the same shape
# `tests/test_lightweight_contract.py:41,46` and `tests/test_finding_guard.py:26` already
# use.
GUARD = load_guard("report_content_contract")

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
    }
)


def operator_gate_ids(lines: list[str]) -> set[str]:
    """Normalize the normative list and emitted-table wording to five semantic IDs."""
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
TIER_RULE_COMMIT = "cc3ca4d"  # 2026-08-03 16:31, the commit that landed the rule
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
POST_RULE_REPORT_FLOOR = 8
POST_RULE_TIER_ROW_FLOOR = 16
PRE_RULE_REPORT_FLOOR = 8

# Known-defective, committed, and therefore unrepairable. `row` is asserted non-blank and
# a prefix of exactly one row of the report's whole tier field — checked over all rows,
# not merely the defective ones, so an entry cannot silently widen to absorb a *second*
# defect in the same file as the report gains rows (IV-03: `"row": ""` used to satisfy
# `startswith` for every row and heal both red tests without reddening anything —
# `IV-P8`, a green control). `finding` is the canonical OP row that carries the defect
# forward as work.
TIER_ROW_EXCEPTIONS: dict[str, dict[str, str]] = {
    "docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837"
    "-impl-report-20260804-1017.md": {
        "row": "**Integration**",
        "reason": (
            "the self-invented fifth row for the orchestrating session's own labour "
            "resolves the effort half verbatim (`ultracode`) and gives the model half "
            "as a description of a lookup — 'the model this session runs on' — which is "
            "the defect this rule names; the report is committed and immutable, so it "
            "can never be repaired in place"
        ),
        "finding": "docs/audits/operator-findings-20260804-1033.md#OP-02",
    },
}

# A row exception cannot cover a report whose *entire* field names no model: the whole-field
# assertion deliberately catches that older shape before it considers individual rows. There is
# now one real post-rule instance, committed at `c166383` before the content guard was rerun.
# It cannot be repaired in place, so its separately named carry-forward OP records an exact,
# field-scoped exception. This is intentionally a distinct map rather than a boolean added to a
# row waiver: field-level waivers are rarer, semantically different, and must identify the complete
# normalized field byte-for-byte. The paired bijection below rejects both a stale entry and any
# unrecorded whole-field defect; it is not a general "historical report" escape hatch.
CURRENT_IMMUTABLE_FIELD_REPORT = (
    "docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-"
    "semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-"
    "20260808-2208-impl-report-20260808-2233.md"
)
CURRENT_IMMUTABLE_FIELD_FINDING = (
    "docs/audits/operator-findings-20260808-2310-current-immutable-named-model-"
    "carry-forward.md#OP-01"
)
TIER_FIELD_EXCEPTIONS: dict[str, dict[str, str]] = {
    "docs/impl-guides/outcome-review-operator-findings-20260807-1235-"
    "review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702-"
    "verify-report-20260807-1722.md": {
        "field": "- **Reasoning tier applied:** high (implementing tier: high)",
        "reason": (
            "the complete field resolves the tier but names no model; the report was "
            "committed and is immutable, so the exact prospective content guard and "
            "this carry-forward exception are the only legal repair"
        ),
        "finding": (
            "docs/audits/operator-findings-20260808-2003-immutable-named-model-"
            "carry-forward.md#OP-01"
        ),
    },
    CURRENT_IMMUTABLE_FIELD_REPORT: {
        "field": (
            "- **Reasoning tier applied:** Workstream A: high. No execution record "
            "independently names a model or effort, so neither is inferred here."
        ),
        "reason": (
            "the complete field truthfully records unavailable execution metadata in "
            "a committed immutable report; this exact current carry-forward is the "
            "only legal repair and does not waive any future report"
        ),
        "finding": CURRENT_IMMUTABLE_FIELD_FINDING,
    },
}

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


def git_output(*args: str) -> str | None:
    """`git` stdout, or None when the command fails (no work tree, unknown commit)."""
    done = subprocess.run(
        ["git", "-C", str(ROOT), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    return None if done.returncode else done.stdout


def paths_added_before(
    boundary: str, subtree: str = "docs/impl-guides"
) -> set[str] | None:
    """Paths under `subtree` whose adding commit is `boundary` or an ancestor.

    Two Git calls, not one per path: `git log --diff-filter=A -- <path>` costs ~120 ms
    here and the corpus grows every round, so a per-path loop would put seconds into the
    suite. Read as `-z` records for the reason CLAUDE.md documents — a report filename
    holding a space or a non-ASCII character is a measured case, and here it decides
    whether a file is inspected at all. None when there is no work tree or `boundary`
    does not resolve (a shallow clone), so the caller can skip rather than invent an
    answer. A tracked report with no adding commit at all — written and staged but not
    yet committed — is not in the returned set and is therefore in scope, which is the
    one moment the defect is still cheap to fix.

    `subtree` defaults to `docs/impl-guides` for the two existing callers below.
    `AbsoluteLineRangeInExpectedEffectsTests` passes `docs` instead, because its
    subject — an `## Expected effects` table — lives in `docs/audits/` reports too.
    """
    ancestors = git_output("rev-list", boundary)
    log = git_output(
        "log",
        "--diff-filter=A",
        "--format=%H",
        "--name-only",
        "-z",
        "--",
        subtree,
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


def tier_field_block(text: str) -> list[str] | None:
    """The whole `Reasoning tier applied` field, or None when the report carries none.

    Read as a block because the field *is* one: both delivery templates ask for a nested
    bullet list and one row per workstream is normal, so a line-at-a-time read sees only
    the lead-in. The block ends at the first non-blank line indented no further than the
    field's own bullet — the next sibling field, or the next heading.
    """
    lines = text.splitlines()
    for start, line in enumerate(lines):
        opener = TIER_FIELD_BULLET.match(line)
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


class VendorModelMatcherTests(unittest.TestCase):
    """LCR-07: model evidence and planner neutrality share one token-safe matcher."""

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
        """Post-rule and pre-rule reports, each as `(path, rows)`."""
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate committed reports")
        before = paths_added_before(TIER_RULE_COMMIT)
        if before is None:
            self.skipTest(
                f"no Git work tree, or {TIER_RULE_COMMIT} does not resolve here; "
                "the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, list[str]]] = []
        pre: list[tuple[str, list[str]]] = []
        for record in records:
            if not record.startswith("docs/impl-guides/"):
                continue
            if not REPORT_ROLE_NAME.search(record):
                continue
            path = ROOT / record
            if not path.is_file():
                continue
            block = tier_field_block(path.read_text(encoding="utf-8"))
            if block is None:
                continue
            (pre if record in before else post).append((record, tier_rows(block)))
        return post, pre

    def test_every_post_rule_report_names_the_model_its_tier_resolved_to(self) -> None:
        post, _ = self.reports()
        self.assertGreaterEqual(
            len(post),
            POST_RULE_REPORT_FLOOR,
            f"the sweep found {len(post)} post-rule report(s) carrying the field, "
            f"below the {POST_RULE_REPORT_FLOOR} measured — the field shape or the "
            "report naming convention has moved and this guard is reading nothing",
        )
        rows_read = 0
        for record, rows in post:
            row_waiver = TIER_ROW_EXCEPTIONS.get(record)
            field_waiver = TIER_FIELD_EXCEPTIONS.get(record)
            rendered_field = " ".join(rows)
            field_is_exactly_waived = (
                field_waiver is not None and rendered_field == field_waiver["field"]
            )
            # Counted before anything can fail, so a defect in one report cannot make
            # the floor below report a second, spurious failure about the parser.
            rows_read += len(rows_resolving_a_tier(rows))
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
        self.assertGreaterEqual(
            rows_read,
            POST_RULE_TIER_ROW_FLOOR,
            f"only {rows_read} tier row(s) across {len(post)} report(s) resolve a "
            f"tier, below the {POST_RULE_TIER_ROW_FLOOR} measured — the row parser "
            "is matching less than it did and the check above is running on air",
        )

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
                if record == CURRENT_IMMUTABLE_FIELD_REPORT:
                    self.assertEqual(
                        waiver["finding"],
                        CURRENT_IMMUTABLE_FIELD_FINDING,
                        f"{record}: the current field exception must stay bound to its canonical OP",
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

    def test_the_pre_rule_corpus_is_excluded_and_would_have_failed(self) -> None:
        # Non-vacuity and the boundary gate in one measurement, taken from real
        # artifacts rather than a fixture: this card may add no file under `docs/`, and
        # the pre-rule set is frozen by construction, so it is a stable control. Of the
        # 8 pre-rule reports, 7 name no model anywhere in the field ("standard
        # (Workstream A); no degradation"), so the rule above can fail, and gating it on
        # the boundary is load-bearing rather than decorative — ungated, this sweep
        # would redden on 7 immutable reports with no legal repair available.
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
        # And why the rule needs both levels: every one of those reports resolves no
        # effort anywhere in its field, so the row-level check passes over it in silence
        # and only the whole-field check can see it. If that ever stops being true the
        # two levels have converged and one of them is redundant.
        invisible_to_the_row_rule = [
            record
            for record, rows in pre
            if not names_a_model(" ".join(rows)) and not rows_naming_no_model(rows)
        ]
        self.assertEqual(
            sorted(invisible_to_the_row_rule),
            sorted(would_fail),
            "a pre-rule report the whole-field check flags is also caught row by row; "
            "the two levels of the rule are no longer measuring different things",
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

    def test_current_field_exception_is_exact_immutable_and_mutation_resistant(
        self,
    ) -> None:
        """The current carry-forward waives one complete field and canonical OP only."""

        path = ROOT / CURRENT_IMMUTABLE_FIELD_REPORT
        block = tier_field_block(path.read_text(encoding="utf-8"))
        if block is None:
            self.fail(f"{CURRENT_IMMUTABLE_FIELD_REPORT} carries no tier field")
        rendered_field = " ".join(tier_rows(block))
        original = dict(TIER_FIELD_EXCEPTIONS[CURRENT_IMMUTABLE_FIELD_REPORT])
        self.assertEqual(set(original), {"field", "reason", "finding"})
        self.assertEqual(rendered_field, original["field"])
        self.assertEqual(original["finding"], CURRENT_IMMUTABLE_FIELD_FINDING)
        self.assertTrue(rows_naming_no_model(tier_rows(block)))

        unchanged = subprocess.run(
            [
                "git",
                "-C",
                str(ROOT),
                "diff",
                "--exit-code",
                "HEAD",
                "--",
                CURRENT_IMMUTABLE_FIELD_REPORT,
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            unchanged.returncode,
            0,
            "the immutable target report was modified instead of carried forward",
        )

        mutations = {
            "short": {**original, "field": original["field"][:-1]},
            "broad": {**original, "field": original["field"] + " unrelated"},
            "stale": {
                **original,
                "field": original["field"].replace("high", "high → **Opus 5**"),
            },
            "foreign": {
                **original,
                "finding": (
                    "docs/audits/operator-findings-20260808-2003-immutable-named-"
                    "model-carry-forward.md#OP-01"
                ),
            },
            "unbacked": {
                **original,
                "finding": "docs/audits/unbacked-carry-forward.md#OP-01",
            },
        }
        for label, mutated in mutations.items():
            with self.subTest(mutation=label):
                TIER_FIELD_EXCEPTIONS[CURRENT_IMMUTABLE_FIELD_REPORT] = mutated
                try:
                    result = unittest.TestResult()
                    NamedModelInReportsTests(
                        "test_the_recorded_exception_still_names_a_live_defect"
                    ).run(result)
                    self.assertFalse(
                        result.wasSuccessful(),
                        f"{label} exception mutation left the live-defect contract green",
                    )
                finally:
                    TIER_FIELD_EXCEPTIONS[CURRENT_IMMUTABLE_FIELD_REPORT] = original

    def test_structured_workstream_resolution_is_narrow_and_mutation_visible(
        self,
    ) -> None:
        """A factual workstream-tier row is a resolution, not generic priority prose."""

        target_row = "Workstream A: high. No execution record names a model."
        self.assertTrue(resolves_a_tier(target_row))
        self.assertEqual(rows_naming_no_model([target_row]), [target_row])
        self.assertFalse(resolves_a_tier("Workstream A is high priority."))
        self.assertFalse(resolves_a_tier("High priority for Workstream A."))

        original = WORKSTREAM_TIER_RESOLVED
        globals()["WORKSTREAM_TIER_RESOLVED"] = re.compile(r"$^")
        try:
            self.assertFalse(rows_naming_no_model([target_row]))
            result = unittest.TestResult()
            NamedModelInReportsTests(
                "test_the_recorded_exception_still_names_a_live_defect"
            ).run(result)
            self.assertFalse(
                result.wasSuccessful(),
                "removing the structured workstream parser left the live-defect contract green",
            )
        finally:
            globals()["WORKSTREAM_TIER_RESOLVED"] = original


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
#                CONFIRMATION_EVIDENCE_RULE_COMMIT (this round's own base) is outside the
#                class — both measured instances predate the obligation and are committed
#                and immutable, so an ungated sweep would deadlock with no legal repair.
#   exception    Deliberately absent, not merely empty. Both known defects are pre-rule;
#                manufacturing a post-rule exception with nothing real to except would be
#                exactly the "fixture merely shaped like the failure" CLAUDE.md already
#                records as a defanging pattern. If a genuine future case needs one — an
#                operator-confirmed "nothing left to measure", the shape IMPL-11/IMPL-13 of
#                the …-1517 guide already use for a bare no-probe-by-design decision — it is
#                added with the exact non-blank, exactly-one-match shape TIER_ROW_EXCEPTIONS
#                enforces above, not a second design invented from scratch.
CONFIRMATION_EVIDENCE_RULE_COMMIT = "f140905"  # 2026-08-06 20:53, this round's own base
CONFIRMATION_CLAIM = re.compile(r"measurement (?:only|recorded)", re.IGNORECASE)
QUOTED_SENTENCE = re.compile(r'"[^"\n]{15,}"')
# A bare command *mention* with nothing recorded after it is not evidence — the same
# "identified but not resolved" distinction NamedModelInReportsTests draws for a tier row
# that names *the* model without saying which one.
COMMAND_RESULT = re.compile(r"`(?:git|npm|python3|node)\b[^`]*`\s*(?:→|->|:|,)\s*\S")

PRE_RULE_CONFIRMATION_FLOOR = 2
PRE_RULE_CONFIRMATION_SCOPE_FLOOR = 4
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
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate committed reports")
        before = paths_added_before(CONFIRMATION_EVIDENCE_RULE_COMMIT)
        if before is None:
            self.skipTest(
                f"no Git work tree, or {CONFIRMATION_EVIDENCE_RULE_COMMIT} does not "
                "resolve here; the pre-rule boundary cannot be derived"
            )
        post: list[str] = []
        pre: list[str] = []
        for record in records:
            if not record.startswith("docs/impl-guides/"):
                continue
            if not REPORT_ROLE_NAME.search(record):
                continue
            path = ROOT / record
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            if not CONFIRMATION_CLAIM.search(text):
                continue
            (pre if record in before else post).append(record)
        return post, pre

    def test_every_post_rule_confirmation_claim_carries_checkable_evidence(
        self,
    ) -> None:
        post, _ = self.reports()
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
        self.assertGreaterEqual(
            scopes_checked,
            POST_RULE_CONFIRMATION_FLOOR,
            f"only {scopes_checked} post-rule confirmation-claim scope(s) found, below "
            f"the {POST_RULE_CONFIRMATION_FLOOR} measured — the scoping function is "
            "matching less than it did and the check above is running on air",
        )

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
    lines = text.splitlines()
    if EXPECTED_EFFECTS_HEADING not in lines:
        return []
    body = section_body(text, EXPECTED_EFFECTS_HEADING)
    table_lines = [line for line in body.splitlines() if line.strip().startswith("|")]
    if not table_lines:
        return []
    header = table_row_cells(table_lines[0])
    if "Read how" not in header:
        return []
    read_how_index = header.index("Read how")
    cells: list[str] = []
    for line in table_lines[1:]:
        row = table_row_cells(line)
        if not row or set(row[0]) <= set("-: "):
            continue  # the `|---|---|---|---|` header/body separator row
        if read_how_index < len(row):
            cells.append(row[read_how_index])
    return cells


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
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate committed reports")
        before = paths_added_before(LINE_RANGE_RULE_COMMIT, subtree="docs")
        if before is None:
            self.skipTest(
                f"no Git work tree, or {LINE_RANGE_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, list[str]]] = []
        pre: list[tuple[str, list[str]]] = []
        for record in records:
            if not record.startswith("docs/"):
                continue
            path = ROOT / record
            if not path.is_file():
                continue
            cells = expected_effects_read_how_cells(path.read_text(encoding="utf-8"))
            if not cells:
                continue
            (pre if record in before else post).append((record, cells))
        return post, pre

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


def chain_head_violates(guide: str, head: str) -> bool:
    """Whether a report's `Previous verification-chain head` value breaks the
    same-guide chain-head contract, given that same report's own `Source guide`
    value.

    `none` — with or without a trailing reason — never violates. Otherwise `head`
    must name a verification-report path sharing `guide`'s own filename stem: the
    filename-prefix proxy the module comment above `CHAIN_HEAD_RULE_COMMIT`
    explains and bounds. A `guide` value that is empty or does not end `.md`
    cannot be resolved to a stem, so any path-naming `head` against it is a
    violation rather than a silent pass.
    """
    head_path = _bare_path(head)
    if CHAIN_HEAD_NONE.match(head_path):
        return False
    guide_path = _bare_path(guide)
    if not guide_path.endswith(".md"):
        return True
    stem = guide_path[: -len(".md")]
    return not head_path.startswith(f"{stem}-verify-report-")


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
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate committed reports")
        before = paths_added_before(CHAIN_HEAD_RULE_COMMIT)
        if before is None:
            self.skipTest(
                f"no Git work tree, or {CHAIN_HEAD_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, str, str]] = []
        pre: list[tuple[str, str, str]] = []
        for record in records:
            if not record.startswith("docs/impl-guides/"):
                continue
            if not CHAIN_HEAD_REPORT_ROLE.search(record):
                continue
            path = ROOT / record
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            head_value = _first_field_value(text, CHAIN_HEAD_FIELD)
            if head_value is None:
                continue  # no chain-head bullet at all: a different rule owns this
            guide_value = _first_field_value(text, SOURCE_GUIDE_FIELD) or ""
            entry = (record, head_value, guide_value)
            (pre if record in before else post).append(entry)
        return post, pre

    def test_no_post_rule_report_violates_the_chain_head_rule(self) -> None:
        # Vacuous on the tree committed today — the post-rule set is empty, so all
        # non-vacuity comes from the frozen pre-rule corpus below plus the mutation
        # probe. The first real post-rule subject is this round's own
        # implementation report, the moment it is staged: `paths_added_before` sees
        # only committed adds while `tracked_markdown_records()` reads
        # `git ls-files`. That is the intended first bite, not an accident.
        post, _ = self.reports()
        for record, head, guide in post:
            with self.subTest(report=record):
                self.assertFalse(
                    chain_head_violates(guide, head),
                    f"{record}: `Previous verification-chain head` names "
                    f"something that is not `none` and not a verification "
                    f"report of this report's own guide ({head[:180]!r})",
                )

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
        leaked = {
            record: (head, guide)
            for record, head, guide in post
            if chain_head_violates(guide, head)
        }
        self.assertEqual(
            leaked,
            {},
            "a post-rule report breaks the same-guide chain-head rule",
        )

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
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate committed reports")
        before = paths_added_before(SOURCE_INTEGRITY_RULE_COMMIT)
        if before is None:
            self.skipTest(
                f"no Git work tree, or {SOURCE_INTEGRITY_RULE_COMMIT} does not "
                "resolve here; the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, str]] = []
        pre: list[tuple[str, str]] = []
        for record in records:
            if not record.startswith("docs/impl-guides/"):
                continue
            if not SOURCE_INTEGRITY_REPORT_ROLE.search(record):
                continue
            path = ROOT / record
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            cell = source_integrity_cell(text)
            if cell is None:
                continue  # no such bullet at all: a different rule owns this
            entry = (record, cell)
            (pre if record in before else post).append(entry)
        return post, pre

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
    "Result commit": "measurable",
    "Toolkit version": "measurable",
    "Runtime and workspace mode": "narrative",
    "Reasoning tier applied": "narrative",
    "Agent bases": "measurable",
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


class MandatedSummaryCellClassificationTests(unittest.TestCase):
    """IMPL-05 (`…-1310-report-cell-class.md#OP-01`): every `## Summary` cell the live
    `start-impl/SKILL.md` template mandates carries an explicit `measurable`/`narrative`
    classification in `CELL_CLASSIFICATION`, derived from the template itself rather
    than a hardcoded list, and a cell the classification does not cover is a named
    failure. See the module-level comment above `START_IMPL_SKILL` for the
    classification criterion, the line-anchoring defect this replaces, and why
    `Total cards` is the new checked cell."""

    def test_the_derived_mandated_set_meets_the_measured_floor(self) -> None:
        cells = mandated_summary_cell_names(_start_impl_template_text())
        self.assertGreaterEqual(
            len(cells),
            MANDATED_SUMMARY_CELL_FLOOR,
            f"only {len(cells)} mandated `## Summary` cells were derived from the "
            f"live template, below the {MANDATED_SUMMARY_CELL_FLOOR} measured at "
            "this card's own commit — the line-anchored reader stopped matching",
        )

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

    def test_every_classified_cell_names_a_real_value(self) -> None:
        for name, value in CELL_CLASSIFICATION.items():
            with self.subTest(cell=name):
                self.assertIn(value, ("measurable", "narrative"))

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
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate committed reports")
        before = paths_added_before(TOTAL_CARDS_RULE_COMMIT)
        if before is None:
            self.skipTest(
                f"no Git work tree, or {TOTAL_CARDS_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, str]] = []
        pre: list[tuple[str, str]] = []
        for record in records:
            if not record.startswith("docs/impl-guides/"):
                continue
            if not TOTAL_CARDS_REPORT_ROLE.search(record):
                continue
            path = ROOT / record
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            if total_cards_value(text) is None:
                continue  # no bullet, or no leading number: a different rule's subject
            entry = (record, text)
            (pre if record in before else post).append(entry)
        return post, pre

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
#                evidence. A report that ran no probe owes no table and is not a
#                subject — the template says so itself ("omit the whole section when no
#                card specified one — most do not"), so the claim is what creates the
#                obligation. Never a literal list of report paths.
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
# What "claims probe evidence" means, and why every leg of it is derived rather than
# typed here. A claim has three admitted shapes:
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
START_IMPL_SKILL = ROOT / "start-impl" / "SKILL.md"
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

# Measured at `ea3989d` with the functions below: of 71 tracked implementation reports,
# 47 claim probe evidence and 26 of those 47 do not carry every mandated column — 15 with
# no `## Probe results` section at all, 11 with a narrower table. All 26 predate
# `PROBE_TABLE_RULE_COMMIT`. Floors, not equalities, for the reason
# `PRE_RULE_TOTAL_CARDS_REPORT_FLOOR` records above: the pre-rule set is frozen (a commit
# made today can never be an ancestor of `25eeead`), so what a floor still catches is a
# parser — here, a *derivation* — that quietly stops matching.
PRE_RULE_PROBE_CLAIM_REPORT_FLOOR = 47
PRE_RULE_PROBE_TABLE_VIOLATION_FLOOR = 26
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


@functools.cache
def probe_results_template_section() -> str:
    """The `## Probe results` block of `start-impl/SKILL.md`'s report template."""
    text = START_IMPL_SKILL.read_text(encoding="utf-8")
    template_at = text.index(REPORT_TEMPLATE_ANCHOR)
    section_at = text.index(PROBE_RESULTS_HEADING, template_at)
    end_at = text.index("\n## ", section_at + 1)
    return text[section_at:end_at]


def _header_cells(row: str) -> tuple[str, ...]:
    """The cells of one Markdown table row, stripped of the outer pipes."""
    return tuple(cell.strip() for cell in row.strip().strip("|").split("|"))


@functools.cache
def mandated_probe_columns() -> tuple[str, ...]:
    """The column labels the report template's `## Probe results` table mandates."""
    for line in probe_results_template_section().splitlines():
        if line.startswith("|"):
            return _header_cells(line)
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


def probe_evidence_claims(text: str) -> list[str]:
    """Every span by which `text` claims revert-probe evidence of its own run."""
    found: list[str] = []
    for pattern in probe_claim_patterns():
        found.extend(pattern.findall(text))
    return found


def claims_probe_evidence(text: str) -> bool:
    return bool(probe_evidence_claims(text))


def report_probe_columns(text: str) -> tuple[str, ...]:
    """The header cells of `text`'s own `## Probe results` table, `()` when it has none.

    The heading is matched on its stripped line so a trailing space does not hide a real
    table, and the scan stops at the next `## ` heading so a later table cannot stand in
    for a section the report never wrote.
    """
    lines = text.splitlines()
    start = next(
        (
            index
            for index, line in enumerate(lines)
            if line.strip() == PROBE_RESULTS_HEADING
        ),
        None,
    )
    if start is None:
        return ()
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        if line.startswith("|"):
            return _header_cells(line)
    return ()


def probe_table_violates(text: str) -> bool:
    """Whether `text` claims probe evidence without carrying every mandated column.

    False for a report that claims none: the template's own rule is that the section is
    omitted when no card specified a probe, so a report that ran none owes no table.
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
    report's own text selects the obligation. Claiming is the right trigger rather than,
    say, the guide's card set, because the report template makes the section conditional
    in precisely those words — "omit the whole section when no card specified one" — so a
    report that ran no probe is not defective for carrying no table, while one that says
    it ran 43 and shows none has published an unfalsifiable claim, which is the whole of
    `IV-02`. The claim vocabulary is derived from the two contracts that own it —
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
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate committed reports")
        before = paths_added_before(PROBE_TABLE_RULE_COMMIT)
        if before is None:
            self.skipTest(
                f"no Git work tree, or {PROBE_TABLE_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, str]] = []
        pre: list[tuple[str, str]] = []
        for record in records:
            if not record.startswith("docs/impl-guides/"):
                continue
            if not PROBE_TABLE_REPORT_ROLE.search(record):
                continue
            path = ROOT / record
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            if not claims_probe_evidence(text):
                continue  # claimed nothing, owes nothing: not this rule's subject
            (pre if record in before else post).append((record, text))
        return post, pre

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
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate committed reports")
        before = paths_added_before(GOAL_TUPLE_RULE_COMMIT)
        if before is None:
            self.skipTest(
                f"no Git work tree, or {GOAL_TUPLE_RULE_COMMIT} does not resolve "
                "here; the pre-rule boundary cannot be derived"
            )
        post: list[tuple[str, str]] = []
        pre: list[tuple[str, str]] = []
        for record in records:
            if not record.startswith("docs/impl-guides/"):
                continue
            if not GOAL_TUPLE_REPORT_ROLE.search(record):
                continue
            path = ROOT / record
            if not path.is_file():
                continue
            entry = (record, path.read_text(encoding="utf-8"))
            (pre if record in before else post).append(entry)
        return post, pre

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
        self.assertIn("five cycle-governance gates", boundary)
        self.assertIn("pre-package intake gates", boundary)
        self.assertIn("runtime-resolution questions", boundary)

        # Element 3: the normative list, emitted table, and Goal directive carry the
        # same five gates. Removing any single emitted row must change the derived set.
        gates = section_body(text, OPERATOR_GATES_HEADING)
        gate_items = [
            line for line in gates.splitlines() if re.match(r"^\d+\.\s+\*\*", line)
        ]
        self.assertEqual(len(gate_items), 5)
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
        self.assertEqual(len(plan_rows), 5)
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

    def test_the_ledger_heading_no_longer_targets_the_plan_file(self) -> None:
        heading = self.ledger_heading()
        self.assertNotIn(
            "appended as the loop runs",
            heading,
            "the heading still instructs appending to the committed plan file",
        )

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
        r"three or more prior cycles|two prior cycles that each emitted",
        re.IGNORECASE,
    )
    RECURRENCE_ITEM_OPENER = re.compile(
        r"^\d+\.\s+\*\*Count the cycles this finding's subject"
    )
    # Asserted as a set equality against the spans derived from the artifact, both
    # directions — CLAUDE.md's fourth vacuous-guard instance was a guard that only
    # iterated its constant, so emptying the constant left it passing with zero
    # subjects. Trimming this tuple fails; rewording a claim in the skill fails; adding
    # a bold claim to the item without recording it here fails too.
    RECURRENCE_TRIAGE_CLAIMS = frozenset(
        {
            "Count the cycles this finding's subject has already consumed, before it "
            "becomes a card.",
            "Three or more prior cycles, two prior cycles that each emitted a fresh "
            "finding about the subject, or two consecutive cycles that changed only "
            "this lineage's own reports, guides and ledger, stops the loop and asks "
            "the operator whether to continue at all",
            "the subject is not converging",
        }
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
        # A round that only warned still spent the cycle — the second measured case.
        self.assertIn("declined to card it consumed a cycle too, and counts", item)
        # The third arm is a count of paths, not a judgment of worth, and it says so:
        # without these needles the whole definition is non-bold prose the bold-span
        # equality above cannot see — CLAUDE.md's sixth vacuous-guard shape.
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


if __name__ == "__main__":
    unittest.main()
