"""Contract tests for the shipped instruction text and the artifacts it produces.

Where `test_skill_behaviour.py` measures what one invocation costs and which skill claims
a brief, this module pins the mechanics: the wiring a skill declares, the templates it
documents, and the rules the runtime adapter states. Every property below is derived from
the artifact's own structure — a heading, a table row, a tracked-file sweep — so an edit
that drops a rule reddens a test without anyone remembering to update a list here.

1. **Skill wiring** — frontmatter, the shared `references` link, one text lifecycle per
   workflow skill, and no surviving reference to a retired runtime.
2. **Documented templates** — the report formats the delivery skills carry as fenced
   blocks survive `finding_guard.analyze()` unchanged, and only the planner mints cards.
3. **Repeatable artifacts** — every role that can legitimately run twice over one scope
   documents a minute-stamped path instead of deadlocking on the immutability guard.
4. **Runtime adapter** — every declared runtime gets a tier mapping, every execution path
   its own section, and the three-tier vocabulary reaches planner, executor and verifier.
5. **Tier resolution** — the three invariants that make the adapter's tier rules
   falsifiable: **symmetry**, a tier is two coordinates and every declared runtime's
   Step 2 row resolves both at per-agent granularity; **provenance**, the effort
   coordinate ends with a named value and a named origin, one the chosen call cannot
   carry is a stated decision with a stated outcome, and the report records both
   coordinates and which was inherited; **call selection**, every call that launches a
   sub-agent is enumerated with its own parameter set, the choice of call is itself a
   tier lever, and the retired singular framing stays gone.
6. **One home per rule** — the uplift rule and the effort rule are each stated once
   across every tracked active instruction, and cited rather than restated elsewhere.
7. **Report content** — the named-model rule read out of what a committed implementation
   or verification report's `Reasoning tier applied` field actually says, gated on the
   commit that landed the rule and waived only by a self-invalidating exception.
"""

from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.support import load_guard


ROOT = Path(__file__).resolve().parents[1]

GUARD = load_guard("finding_guard_contract")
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

# --- documented lifecycle templates -------------------------------------------------
#
# The three delivery skills carry their report formats as fenced ```markdown blocks.
# Those blocks are the literal instruction a producing agent follows, so they must
# survive `finding_guard.analyze()` unchanged. Selecting them by a role marker rather
# than by position means a template that is added, moved, or renamed fails loudly here
# instead of quietly escaping the check.
TEMPLATE_SKILLS = ("impl-guide", "start-impl", "impl-verify")
TEMPLATE_MARKERS = {
    "card": "### IMPL-{NR}:",
    "execution-plan": "## Execution plan",
    "implementation-report": "## Card results",
    "verification-report": "## Card verification",
}
MARKDOWN_BLOCK = re.compile(r"^```markdown\n(.*?)^```", re.MULTILINE | re.DOTALL)

FIXTURE_REVIEW_PATH = "docs/audits/review.md"
FIXTURE_GUIDE_PATH = "docs/impl-guides/guide.md"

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
    "docs/impl-guides/{guide-name}-verify-report-YYYYMMDD-HHMM.md": (
        "docs/impl-guides/verify-report.md"
    ),
    "docs/impl-guides/{guide}.md": FIXTURE_GUIDE_PATH,
    "{exact report path or operator request}": FIXTURE_REVIEW_PATH,
    "{this exact guide path}": FIXTURE_GUIDE_PATH,
    "{exact guide path}": FIXTURE_GUIDE_PATH,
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


# --- runtime execution contract -----------------------------------------------------
RUNTIME_REFERENCE = ROOT / "references" / "runtime-execution.md"
RUNTIME_LABELS = {"claude": "Claude Code", "codex": "Codex"}
INSTALL_TARGET = re.compile(r"\$HOME/\.([a-z0-9-]+)/skills")
STEP_ONE_HEADING = "## Step 1 — detect the runtime"
STEP_TWO_HEADING = "## Step 2 — map the reasoning tier"
REPORT_RECORD_HEADING = (
    "## What the implementation report and verification report must record"
)
RUNTIME_REFERENCE_SECTIONS = (
    STEP_ONE_HEADING,
    STEP_TWO_HEADING,
    "## Step 3 — choose the workspace mode",
    "## Isolated workspace",
    "## Shared working directory",
    "## Single-agent sequential fallback",
    "## Mandatory HEAD precondition",
)
# "sol" is deliberately absent: as a bare substring it matches "resolve".
VENDOR_MODEL_NAMES = (
    "opus",
    "sonnet",
    "haiku",
    "fable",
    "gpt-",
    "luna",
    "terra",
    "o3",
    "gemini",
)
STALE_BASE_COMMIT = "8c86eae"

# --- tier-resolution invariants ------------------------------------------------------
#
# IV-01 (…-2106) and IV-02 (…-2104) measured nine deletions across the adapter's tier
# rules at zero reddened tests of 232. Both findings present as "a rule nothing can fail
# on", and a guard keyed on that symptom is a phrase checklist over whatever text happens
# to be there — the shape CLAUDE.md forbids and this repository has shipped four times.
# Decomposed, the two carry three invariants, and the boundary cuts through both:
#
#   S — symmetry.       A tier is two coordinates, and every declared runtime's Step 2 row
#                       resolves both of them at per-agent granularity.
#   P — provenance.     The effort coordinate ends with a named value and a named origin;
#                       one the chosen call cannot carry is a stated decision with a
#                       stated outcome; the report records both coordinates and which was
#                       inherited.
#   C — call selection. Every call that launches a sub-agent is enumerated with its own
#                       parameter set, and the choice of call is itself a tier lever.
#
# S reads the coordinate names out of Step 2's own sentence rather than out of a list
# here, and its rows out of `install.sh`'s runtime set, so adding a fourth runtime,
# dropping one coordinate from a row, or reverting the table to its pre-`IMPL-32`
# three-column form reddens it with no edit to this file. The `economy` row's carve-out
# for a model that rejects `effort` is a calibration row, not a runtime row, and S never
# reads it. C asserts the retired singular framing *absent* as well as the plural framing
# present: a presence-only check passes on a file that carries both.
COORDINATE_SENTENCE = re.compile(
    r"two coordinates — an? ([a-z-]+) and an? ([a-z-]+) — and both resolve per card"
)
SELECTOR_GRANULARITY = "per-agent"
RETIRED_SINGULAR_CALL_FRAMING = "**The agent API.**"

# IMPL-5 (…-0837): Invariant C guarded the *obligation* to enumerate launch calls, not
# the enumeration itself — deleting the concrete sentence naming them left the suite
# green. Guard the sentence's own shape instead of the host-specific names it uses
# today: a launch call's parameter description opens with "per-agent" wherever the
# obligation above is actually discharged, so a call name is a backtick token
# immediately followed by that phrase. Neither current call name is a literal in this
# file on purpose — a pinned vendor call name is a guard that rots the same way a
# pinned model name would.
LAUNCH_CALL_NAME = re.compile(r"`([A-Za-z][\w-]*)`\s*—\s*per-agent")
NO_EFFORT_MARKER = re.compile(r"\*\*no\*\*\s*`effort`")

# IMPL-8 (2140 round): the verification-tier floor becomes a single cross-artifact grep
# only if the implementation-report and verification-report templates carry an
# identical bold field label. This locates any "…tier applied…" field by its own bold
# markup rather than by a literal label string pinned in this file.
FIELD_LABEL = re.compile(r"\*\*([^*]+?):\*\*")

# --- review-cycle termination contract -----------------------------------------------
#
# IV-01 (…-1041.md): the round's headline deliverable — the four-element termination
# contract `CLAUDE.md` now records as a convention every future autonomous loop owes —
# shipped falsifiable nowhere. Deleting the whole `## Termination` section, the
# no-auto-invoke boundary, or the operator-gate list each left the suite green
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
BOUNDARY_HEADING = "## The boundary: this skill invokes nothing"
OPERATOR_GATES_HEADING = "## Operator gates — the loop stops and asks; it never decides"
TERMINATION_ELEMENT_KEYWORDS = (
    "open set",
    "stall",
    "round bound",
    "severity floor",
    "why zero is not",
)
# Only a "### <digit>." heading is a numbered termination element; the section's
# sixth, unnumbered "### The four terminators..." heading is a summary table, not
# a sixth element, and is deliberately excluded from the correspondence below.
TERMINATION_NUMBERED_HEADING = re.compile(r"^### \d+\.\s")

# --- execution-plan tier notation ---------------------------------------------------
#
# OP-01 (1413, superseding 1410): a bare tier range in an agent line —
# `reasoning: economy → high` — is not a resolvable instruction. The adapter maps one
# tier to one runtime setting, so the executor silently uplifts every cheaper card in the
# bundle. The check is derived from the notation rather than from a list of known guides:
# an agent entry is a `- **Agent …` bullet plus the lines wrapped under it, and its
# `reasoning:` field must name exactly one tier outside parentheses. A parenthetical is
# where a knowingly-kept bundle states its resolved tier, and a rationale paragraph that
# names two tiers in prose is not an agent line at all. An entry with no `reasoning:`
# field is a different rule (a card with no tier defaults to `high`) and is not read here.
#
# Committed guides are immutable, so this can never sweep `docs/impl-guides/`: it reads
# the shipped template and the fixtures below, both of which a future edit can still fix.
TIER_WORDS = ("economy", "standard", "high")
AGENT_ENTRY = re.compile(r"^- \*\*Agent\b")
PARENTHETICAL = re.compile(r"\([^()]*\)")
REASONING_FIELD = re.compile(r"reasoning:\s*(.*)$", re.IGNORECASE)

PLAN_WITH_TIER_RANGE = """## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: Guard** — IMPL-1, IMPL-4 — files: `src/guard/*` —
  complexity: M — reasoning: economy → high
- **Agent 2 — Workstream B: API** — IMPL-2 — files: `src/api/*` — complexity: S —
  reasoning: standard
"""

# Shaped after the worked example IMPL-25 names: tier-first rounds, a wrapped agent
# entry, a knowingly-kept bundle whose resolved tier is stated with the mixture in a
# parenthetical, and a rationale paragraph naming two tiers in prose.
PLAN_TIER_FIRST = """## Execution plan

### Round 1 — `economy` (2 agents, parallel)
- **Agent 1 — Workstream A: Guard** — IMPL-1, IMPL-4 — files: `src/guard/*` —
  complexity: S — reasoning: economy
- **Agent 2 — Workstream B: API** — IMPL-2 — files: `src/api/*` — complexity: S —
  reasoning: economy

### Round 2 — `standard` (1 agent; after Round 1)
- **Agent 3 — Workstream C: Reports** — IMPL-3, IMPL-6 — requires: Workstream A —
  files: `src/reports/*`, `tests/test_reports.py` — complexity: M —
  reasoning: standard (resolved from economy+standard; IMPL-3 pays the uplift, and
  splitting it out would have cost one more round boundary)

Agent 3 is `standard` and not `high` under the file-count rule: the third file is
propagation, not cross-module reasoning.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 2 parallel | 3 | S | economy | none |
| 2 | 1 | 2 | M | standard | Round 1 |
"""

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
# `IV-P8`, a green control). `finding` is the open finding that carries the defect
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


def tracked_markdown_records() -> list[str] | None:
    """Tracked `*.md` paths as NUL records, or None when there is no Git work tree.

    Read as `-z` records for the reason CLAUDE.md documents: line splitting mangles
    paths holding a space or a non-ASCII character, and here that decides whether a
    file is inspected at all. A filesystem walk would also reach ignored agent
    worktrees under `.claude/`, whose stale copies of these same skills still carry
    retired wording.
    """
    listed = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", "*.md"],
        check=False,
        capture_output=True,
        text=True,
    )
    if listed.returncode:
        return None
    return [record for record in listed.stdout.split("\0") if record]


def active_instruction_markdown(records: list[str]) -> list[Path]:
    """The tracked Markdown that carries active instructions.

    The exemption is a class, not a directory list: a historical record legitimately
    names retired paths and quotes replaced wording, because describing what changed
    means naming the thing that changed. `docs/` holds committed lifecycle artifacts,
    `CHANGELOG.md` holds the same class at the repository root, `tests/` holds those
    patterns as fixture constants, and the lineage archive is inert history.

    `CHANGELOG.md` was added after this sweep flagged a 5.7.0 entry describing the
    `max()` rule it had just retired — the filter had the concept right in its prose
    and enumerated locations in its code, which is this repository's recorded
    narrow-guard failure in miniature. Nothing outside the class is exempt: a real
    fourth home in any skill or reference still reddens the sweep.
    """
    excluded_prefixes = ("docs/", "tests/", ".review-lineage-archive/")
    excluded_files = ("CHANGELOG.md",)
    return [
        ROOT / record
        for record in records
        if not record.startswith(excluded_prefixes)
        and record not in excluded_files
        and (ROOT / record).is_file()
    ]


def agent_entries(plan: str) -> list[str]:
    """Each `- **Agent …` bullet joined with the lines wrapped under it."""
    entries: list[str] = []
    collecting = False
    for line in plan.splitlines():
        if AGENT_ENTRY.match(line):
            entries.append(line.strip())
            collecting = True
        elif collecting and line.startswith(" ") and line.strip():
            entries[-1] += " " + line.strip()
        else:
            collecting = False
    return entries


def bare_tier_ranges(plan: str) -> list[str]:
    """Agent entries whose `reasoning:` field does not resolve to a single tier."""
    defects = []
    for entry in agent_entries(plan):
        field = REASONING_FIELD.search(entry)
        if field is None:
            continue
        stated = PARENTHETICAL.sub(" ", field.group(1))
        named = [word for word in TIER_WORDS if re.search(rf"\b{word}\b", stated)]
        if len(named) != 1:
            defects.append(entry)
    return defects


def git_output(*args: str) -> str | None:
    """`git` stdout, or None when the command fails (no work tree, unknown commit)."""
    done = subprocess.run(
        ["git", "-C", str(ROOT), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    return None if done.returncode else done.stdout


def paths_added_before(boundary: str) -> set[str] | None:
    """Paths under `docs/impl-guides/` whose adding commit is `boundary` or an ancestor.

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
    ancestors = git_output("rev-list", boundary)
    log = git_output(
        "log",
        "--diff-filter=A",
        "--format=%H",
        "--name-only",
        "-z",
        "--",
        "docs/impl-guides",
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
    """Whether `text` names a model, in the vocabulary the adapter tests already use.

    `VENDOR_MODEL_NAMES` is reused rather than forked: a second list of model names would
    drift from the one the vendor-neutrality sweeps read, and then two tests would
    disagree about what a model name is. It has one known blind spot, recorded at its own
    definition — `sol` is absent because as a bare substring it matches "resolve", and a
    tier row is full of that word. A report resolving to that model would therefore read
    as naming none. The answer then is to give the shared tuple a form that can hold the
    name (a word-boundary pattern, since its other readers match substrings against whole
    documents), never a private vocabulary here.
    """
    lowered = text.lower()
    return any(vendor_name in lowered for vendor_name in VENDOR_MODEL_NAMES)


def resolves_a_tier(row: str) -> bool:
    """Whether `row` resolves a tier, as opposed to mentioning one.

    The three shapes are described where they are compiled. A row needs one of them; a
    row carrying none of them states nothing about what anything ran on, and the rule
    that a tier is resolved to a named model and a named effort has nothing to bind to.
    """
    return bool(
        TIER_NAME_RESOLVED.search(row)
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


def section_body(text: str, heading: str) -> str:
    lines = text.splitlines()
    start = lines.index(heading)
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def table_rows(body: str) -> dict[str, str]:
    """Markdown rows in `body`, keyed by first cell, valued by the rest joined.

    Separator rows are dropped and the remaining cells are joined, so a two-column and a
    three-column table read the same way: the caller asks what a row *says*, never which
    column said it. That is what lets one assertion span a table shape that changed.
    """
    rows: dict[str, str] = {}
    for line in body.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or all(set(cell) <= {"-", ":"} for cell in cells):
            continue
        rows[cells[0]] = " ".join(cells[1:])
    return rows


def write(root: Path, relative: str, content: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def markdown_blocks(path: Path) -> list[str]:
    return MARKDOWN_BLOCK.findall(path.read_text(encoding="utf-8"))


def fill(template: str) -> str:
    for placeholder, value in TEMPLATE_SUBSTITUTIONS.items():
        template = template.replace(placeholder, value)
    return template


def render_card(template: str, number: str, finding: str) -> str:
    return fill(
        template.replace(
            "### IMPL-{NR}: {Title}", f"### IMPL-{number}: Fixture card {number}"
        ).replace(
            "{exact report path}#{stable finding ID}",
            f"{FIXTURE_REVIEW_PATH}#{finding}",
        )
    )


class LightweightContractTests(unittest.TestCase):
    def skill_files(self) -> list[Path]:
        return sorted(ROOT.glob("*/SKILL.md"))

    def test_every_skill_has_frontmatter_and_shared_reference_link(self) -> None:
        for skill_file in self.skill_files():
            with self.subTest(skill=skill_file.parent.name):
                text = skill_file.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"))
                self.assertIn("\nname:", text)
                self.assertIn("\ndescription:", text)
                link = skill_file.parent / "references"
                self.assertTrue(link.is_symlink(), f"missing symlink: {link}")
                self.assertEqual(link.readlink(), Path("../references"))

    def test_active_skills_do_not_reference_removed_runtime(self) -> None:
        for skill_file in self.skill_files():
            text = skill_file.read_text(encoding="utf-8")
            for term in REMOVED_RUNTIME_TERMS:
                with self.subTest(skill=skill_file.parent.name, term=term):
                    self.assertNotIn(term, text)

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

    def test_finding_producers_use_stable_rows_and_lossless_check(self) -> None:
        expectations = {
            "extended-code-review": "CR-nn",
            "redo-code-review": "CR-nn",
            "latest-changes-review": "LCR-nn",
            "product-review": "PR-nn",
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

    def test_all_literal_markdown_references_exist(self) -> None:
        for skill_file in self.skill_files():
            text = skill_file.read_text(encoding="utf-8")
            for reference in REFERENCE_PATTERN.findall(text):
                with self.subTest(skill=skill_file.parent.name, reference=reference):
                    self.assertTrue((ROOT / "references" / reference).is_file())

    def test_ci_runs_the_lossless_guard(self) -> None:
        workflow = (ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8")
        self.assertIn(
            'references/finding_guard.py check --root . --base "${{ steps.guard-base.outputs.base }}"',
            workflow,
        )
        self.assertIn("id: guard-base", workflow)
        self.assertIn('echo "base=$base" >> "$GITHUB_OUTPUT"', workflow)
        # Push events must guard the full pushed range via github.event.before,
        # not just the last commit — falling back to HEAD^ on branch creation
        # (all-zero before) or an unreachable before (force push).
        self.assertIn("github.event.before", workflow)
        self.assertIn("0000000000000000000000000000000000000000", workflow)
        self.assertIn('base="$before"', workflow)
        self.assertIn('base="HEAD^"', workflow)


class DocumentedTemplateTests(unittest.TestCase):
    """The templates the delivery skills prescribe must pass the check they mandate."""

    def collect_templates(self) -> dict[str, str]:
        found: dict[str, str] = {}
        for skill in TEMPLATE_SKILLS:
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

    def test_documented_templates_pass_the_lossless_check(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.materialize(root)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])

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

    def test_two_minute_stamped_runs_keep_both_artifacts(self) -> None:
        for role, spec in REPEATABLE_ROLES.items():
            with self.subTest(role=role):
                stamped = spec["stamped"]
                assert isinstance(stamped, tuple)
                errors = self.second_run_errors(spec, *stamped)
                self.assertEqual([e for e in errors if "immutable" in e], [])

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
        exemption. See the module-level helpers for why the sweep is tracked-only
        and read as NUL records.
        """
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        return active_instruction_markdown(records)

    def test_no_active_instruction_names_a_fixed_output_path(self) -> None:
        fixed_names = ("-impl-guide.md", "-impl-report.md", "-verify-report.md")
        paths = self.tracked_instruction_markdown()
        self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        for path in paths:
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


class RuntimeExecutionContractTests(unittest.TestCase):
    """The planning and execution contract must be expressible in every declared runtime."""

    def runtime_reference(self) -> str:
        return RUNTIME_REFERENCE.read_text(encoding="utf-8")

    def declared_runtimes(self) -> dict[str, str]:
        # Derived from what `install.sh` actually installs into, so a new runtime
        # cannot be added to the toolkit without also being answered here. The two
        # sets are compared **both ways** on purpose: every assertion below iterates
        # this mapping, so a one-way check would let `RUNTIME_LABELS` be trimmed to
        # nothing and leave those assertions passing with zero subjects — CLAUDE.md's
        # fourth vacuous-guard instance, a guard that iterates a constant. Trimming a
        # label now fails, and an install target with no label fails too.
        installs = (ROOT / "install.sh").read_text(encoding="utf-8")
        targets = set(INSTALL_TARGET.findall(installs))
        self.assertEqual(
            targets,
            set(RUNTIME_LABELS),
            "install.sh's install targets and RUNTIME_LABELS have diverged",
        )
        return dict(RUNTIME_LABELS)

    def test_the_runtime_adapter_exists_and_is_reachable(self) -> None:
        self.assertTrue(RUNTIME_REFERENCE.is_file())
        start_impl = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/runtime-execution.md", start_impl)

    def test_every_declared_runtime_gets_a_tier_mapping(self) -> None:
        reference = self.runtime_reference()
        for directory, label in self.declared_runtimes().items():
            with self.subTest(runtime=directory):
                rows = [
                    line
                    for line in reference.splitlines()
                    if line.startswith("|") and label in line
                ]
                self.assertTrue(rows, f"{label} has no tier-mapping row")

    def test_the_adapter_covers_every_execution_path(self) -> None:
        # Structural, not literal: each path is a section of its own, so deleting
        # one from the reference turns this red.
        headings = {
            line.strip()
            for line in self.runtime_reference().splitlines()
            if line.startswith("## ")
        }
        for required in RUNTIME_REFERENCE_SECTIONS:
            with self.subTest(section=required):
                self.assertIn(required, headings)

    def advisory_heading(self, reference: str) -> str | None:
        return next(
            (
                line
                for line in reference.splitlines()
                if line.startswith("## Advisory calibration (measured ")
            ),
            None,
        )

    def test_the_adapter_resolves_tiers_against_the_live_environment(self) -> None:
        reference = self.runtime_reference()
        # A hardcoded model list is exactly what LCR-01 was about; the mapping
        # rules must enumerate what the session exposes. The dated advisory
        # calibration table is the one deliberate, self-declared exception
        # (OP-02) — vendor names may appear there and nowhere else.
        heading = self.advisory_heading(reference)
        outside = (
            reference
            if heading is None
            else reference.replace(section_body(reference, heading), "")
        )
        for vendor_name in VENDOR_MODEL_NAMES:
            with self.subTest(term=vendor_name):
                self.assertNotIn(vendor_name, outside.lower())
        self.assertIn("run time", reference)

    def test_the_adapter_calibrates_three_tiers_with_a_dated_table(self) -> None:
        # OP-02: the vocabulary gains `economy`, and the calibration is dated
        # advisory that never overrides what the runtime enumerates.
        reference = self.runtime_reference()
        self.assertIn("high | standard | economy", reference)
        heading = self.advisory_heading(reference)
        self.assertIsNotNone(heading, "dated advisory calibration section missing")
        body = section_body(reference, str(heading))
        self.assertIn("Claude family", body)
        self.assertIn("GPT-5.6 family", body)
        self.assertIn("no `effort` parameter; sending one errors", body)
        self.assertIn("Pareto frontier", body)
        self.assertIn("enumerated", body)
        self.assertIn("always win", body)

    def test_delivery_skills_speak_the_three_tier_vocabulary(self) -> None:
        # OP-02: cards are authored, executed, and verified by three skills;
        # any one of them missing the vocabulary makes the tier dead text.
        planner = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("**Reasoning tier:** {high OR standard OR economy}", planner)
        self.assertIn("Assign `economy` only when ALL", planner)
        executor = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("advisory calibration", executor)
        self.assertIn(
            "never send `effort` to a model that rejects it", " ".join(executor.split())
        )
        verifier = (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("at least as strong as the tier", verifier)
        self.assertIn("never `economy`", verifier)

    def test_the_adapter_states_the_verification_tier_floor(self) -> None:
        # OP-02: the citation in impl-verify/SKILL.md must resolve to real text here,
        # not just to the file that owns tier resolution in general. Normalized before
        # matching so this pins the rule, not its physical line break (IMPL-7).
        reference = " ".join(self.runtime_reference().split())
        self.assertIn(
            "A verification card resolves at a tier at least as strong as the tier the "
            "card it verifies was implemented at",
            reference,
        )

    def implementation_report_template(self) -> str:
        blocks = [
            block
            for block in markdown_blocks(ROOT / "start-impl" / "SKILL.md")
            if TEMPLATE_MARKERS["implementation-report"] in block
        ]
        self.assertEqual(len(blocks), 1, "one implementation-report template, no more")
        return " ".join(blocks[0].split())

    def verification_report_template(self) -> str:
        blocks = [
            block
            for block in markdown_blocks(ROOT / "impl-verify" / "SKILL.md")
            if TEMPLATE_MARKERS["verification-report"] in block
        ]
        self.assertEqual(len(blocks), 1, "one verification-report template, no more")
        return " ".join(blocks[0].split())

    def test_the_reasoning_tier_applied_label_matches_across_both_templates(
        self,
    ) -> None:
        # IMPL-8: the verification-tier floor is checkable from the two artifacts only
        # if both templates name the same field. Both labels are extracted from the
        # templates' own bold markup, not hardcoded here, so the comparison fails the
        # instant either template's field is removed or reworded independently of the
        # other.
        implementation = self.implementation_report_template()
        verification = self.verification_report_template()
        impl_labels = [
            label
            for label in FIELD_LABEL.findall(implementation)
            if "tier applied" in label.lower()
        ]
        verify_labels = [
            label
            for label in FIELD_LABEL.findall(verification)
            if "tier applied" in label.lower()
        ]
        self.assertEqual(len(impl_labels), 1, implementation)
        self.assertEqual(len(verify_labels), 1, verification)
        self.assertEqual(impl_labels[0], verify_labels[0])

    def test_every_runtime_row_resolves_both_coordinates_per_agent(self) -> None:
        # S. Structural on purpose: the coordinate names come out of Step 2's own
        # sentence and the row set out of `install.sh`, so this cannot be satisfied by
        # a phrase that happens to sit in the file, and it reddens on a new runtime,
        # a dropped coordinate, or the pre-`IMPL-32` three-column table with no edit here.
        step_two = section_body(self.runtime_reference(), STEP_TWO_HEADING)
        named = COORDINATE_SENTENCE.search(" ".join(step_two.split()))
        if named is None:
            self.fail(
                "Step 2 no longer states which two coordinates a tier resolves to"
            )
        coordinates = list(named.groups())
        rows = table_rows(step_two)
        for directory, label in self.declared_runtimes().items():
            with self.subTest(runtime=directory):
                self.assertIn(label, rows, f"{label} has no Step 2 coordinate row")
                cell = " ".join(rows[label].split()).lower()
                for coordinate in coordinates:
                    with self.subTest(coordinate=coordinate):
                        self.assertIn(
                            coordinate, cell, f"{label} drops the {coordinate} half"
                        )
                self.assertIn(
                    SELECTOR_GRANULARITY, cell, f"{label} resolves neither coordinate"
                )

    def test_the_inherited_effort_is_a_resolution_the_orchestrator_owns(self) -> None:
        # P. The rule, its carve-out, where the value comes from (OP-01), what happens
        # when it cannot be observed, and the prohibition that keeps a missing effort
        # from being repaired with a different model (OP-03).
        reference = " ".join(self.runtime_reference().split())
        self.assertIn(
            "An inherited effort is a resolution decision, not a degradation.",
            reference,
        )
        self.assertIn(
            "one that rejects `effort` never acquires an implied value", reference
        )
        self.assertIn("the one the session is actually running at", reference)
        self.assertIn("~/.claude/settings.json", reference)
        self.assertIn("**ask the operator** before launching", reference)
        self.assertIn("stays missing and is recorded", reference)
        self.assertIn("never licenses substituting a different model", reference)

    def test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model(
        self,
    ) -> None:
        # OP-01: told to ask the operator for the live effort, the adapter carried no
        # branch for an answer outside the chosen call's effort scale — the one
        # measured run wrote the raw answer into the effort half and left the model
        # half a description.
        # IV-05: the original four pins here were 437 of the addition's 470 bytes
        # verbatim (93%) — the whole paragraph, not the distinguishing clause the
        # card asked for. Each pin below is instead the shortest label no other
        # sentence in the file could satisfy, and uniqueness is asserted rather than
        # assumed — a fragment that also matches a second sentence is not a pin.
        reference = " ".join(self.runtime_reference().split())
        off_scale_labels = (
            "is not a resolution",
            "named explicitly as **off-scale**",
            "resolves to the strongest available option",
            "never folded into the model half",
        )
        for label in off_scale_labels:
            with self.subTest(label=label):
                occurrences = reference.count(label)
                self.assertEqual(
                    occurrences,
                    1,
                    f"{label!r} matches {occurrences} places in "
                    "references/runtime-execution.md, not one — it no longer pins "
                    "a single sentence",
                )

    def test_the_effort_coordinate_resolves_per_card_or_states_its_fallback(
        self,
    ) -> None:
        # P. Both Step 2 effort rules, and both halves of the second one — the
        # single-tier exemption `start-impl`'s copy silently lost, and the off-table
        # outcome that keeps an unexpressible tier a stated result rather than a stop.
        step_two = " ".join(
            section_body(self.runtime_reference(), STEP_TWO_HEADING).split()
        )
        self.assertIn(
            "A call that accepts a per-agent effort resolves the effort from the "
            "card's tier",
            step_two,
        )
        self.assertIn(
            "Never a model picked per card against an effort picked per round", step_two
        )
        self.assertIn(
            "One session-wide effort is a constraint to check, not a default to accept.",
            step_two,
        )
        self.assertIn("a single-tier round needs no check", step_two)
        self.assertIn("name which cards resolve off-table and to what", step_two)

    def test_a_failed_card_escalates_one_step_and_the_report_records_it(self) -> None:
        # P. OP-04. A failure is the strongest evidence a card is harder than its tier
        # assumed, so it is a named escalation reason — bounded to one step per round,
        # and recorded, or the escalation is indistinguishable from a free upgrade.
        reference = " ".join(self.runtime_reference().split())
        self.assertIn("A card that fails is re-attempted one step up, once.", reference)
        self.assertIn("One step per card per round, never a retry loop", reference)
        self.assertIn("stays `failed` and is reported", reference)
        self.assertIn(
            "a prior attempt at this tier produced a `failed` outcome",
            reference.lower(),
        )
        self.assertIn("the failure as the escalation reason", reference)
        # IMPL-6 (…-0837): the ladder above says a failed card's step is the next
        # tier while one exists; the calibration table's own prior-failure reason
        # used to buy the within-row alternative in every row, including `standard`
        # — two different answers for the same failed `standard` card, with the
        # `standard`-row half of the escalation clause never reachable. Scope the
        # clause to the one row where the ladder's step *is* within-row: `high`,
        # where no further tier exists — and pin the `economy` row's alternative to
        # the same scoping so the two rules cannot drift apart in either direction.
        self.assertIn(
            "**and only at `high`**: below `high` the ladder's own tier step "
            "already carries a failed card to the next tier, so a prior failure "
            "there is the escalation itself, never a within-row reason — the same "
            "scoping applies to the `economy` row's alternative.",
            reference,
        )

    def test_the_report_records_both_coordinates_and_which_was_inherited(self) -> None:
        # P. The adapter states the obligation; `start-impl`'s template is where it is
        # actually filled in, so both must ask for the same two named coordinates. The
        # template is selected by its role marker, not by position.
        record = " ".join(
            section_body(self.runtime_reference(), REPORT_RECORD_HEADING).split()
        )
        self.assertIn("resolved to a **named model and a named effort**", record)
        self.assertIn(
            "whether that effort was per-agent or inherited — never the word "
            '"inherited" alone',
            record,
        )
        template = self.implementation_report_template()
        self.assertIn("the model and effort it resolved to — both named", template)
        self.assertIn('never the word "inherited" on its own', template)
        self.assertIn(
            "whether that effort was per-agent or came from the orchestrating session",
            template,
        )
        # IMPL-8 (…-0837): the record *heading* above is already guarded elsewhere —
        # reverting it reddens two other tests — so a guard here would duplicate that
        # one and still pass on a file whose list is empty underneath it. The gap is
        # the verification-report list item itself, the line that makes
        # `impl-verify`'s citation to this section resolve; assert it directly.
        self.assertIn(
            "a verification report additionally records the implementing tier it "
            "read from the implementation report",
            record,
        )
        self.assertIn("an unreadable tier is an abstention, not a failure", record)

    def test_start_impl_states_its_own_resolved_tier_before_launching(self) -> None:
        # P. The orchestrating session's own effort is the effort half of every agent a
        # call without an effort parameter launches, so the executor must resolve and
        # state it — and cite the rule rather than restate it (IV-01, …-2104).
        executor = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "**State your own resolved model and effort before launching**", executor
        )
        self.assertIn("run the pre-launch session-wide-effort check", executor)
        self.assertIn("`references/runtime-execution.md` Step 2", executor)
        # IMPL-8 (…-0837): the other unguarded line the 2140 round added to make a
        # citation resolve — the failed-vs-impossible distinction under "When you're
        # stuck" that keeps an impossible card from ever escalating and a merely
        # hard one bounded to one re-attempt. Deleting either half left the suite
        # green.
        self.assertIn(
            "An impossible card is not a hard card and never escalates.", executor
        )
        self.assertIn(
            "Card failed at its tier but is not impossible → re-attempt it "
            "one step up, once, per `references/runtime-execution.md` Step 2",
            executor,
        )

    def test_start_impl_announces_round_place_and_reprints_progress_at_boundaries(
        self,
    ) -> None:
        # IMPL-7 (…-0837): both landed outside any card and neither was guarded —
        # deleting either left the suite green while paying +340 B on the delivery
        # family's mandatory path. One assertion covers both halves; the two are
        # probed separately, because a single probe covering both cannot show that
        # either half alone is guarded. The exact progress-line punctuation is
        # deliberately not pinned — the skill shows an example, and pinning it would
        # block legitimate editing of that example.
        executor = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "**state the round's place in the whole plan before launching "
            "anything** — cards done of total, round N of M, and this round's "
            "agents with their card IDs.",
            executor,
        )
        self.assertIn(
            "After completing each card (or merged group), and again at every "
            "round boundary, print:",
            executor,
        )

    def test_start_impl_stages_its_own_report_before_re_running_gates(self) -> None:
        # IV-06: the previous round ran its gate block, then wrote and committed its
        # report, and nothing re-ran — `tracked_markdown_records()` reads
        # `git ls-files`, so an unstaged report is invisible to that content-level
        # gate and a defect inside the report itself ships uncaught. Two sentences —
        # the ordering rule and its one-line generalization — probed separately per
        # the convention above, because one probe covering both cannot show that
        # either half alone is guarded.
        executor = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "Before this report is committed, stage it (`git add`) and re-run the "
            "full test suite with it staged",
            executor,
        )
        self.assertIn(
            "Any gate whose input includes the round's own artifacts is measured "
            "with those artifacts staged, never only before they exist on disk.",
            executor,
        )

    def test_impl_verify_stages_its_own_report_before_re_running_gates(self) -> None:
        # IMPL-4 item 4 (…-1246 guide): `REPORT_ROLE_NAME` matches `-verify-report-`
        # exactly as it matches `-impl-report-`, so a committed verify-report is as
        # much a subject of `NamedModelInReportsTests` as an implementation report —
        # and impl-verify's own template carries the same "Reasoning tier applied"
        # field and a "Tests passing: N / N" dashboard row that can only be filled by
        # running the suite before the report exists. Same asymmetry IV-06 found,
        # same rule, reused verbatim rather than reformulated.
        verifier = " ".join(
            (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "Before this report is committed, stage it (`git add`) and re-run the "
            "full test suite with it staged",
            verifier,
        )
        self.assertIn(
            "Any gate whose input includes the round's own artifacts is measured "
            "with those artifacts staged, never only before they exist on disk.",
            verifier,
        )

    def test_step_one_detects_a_tier_lever_per_launch_call(self) -> None:
        # C, two-sided. The enumeration is plural and per call, and the retired singular
        # framing is asserted *absent*: a presence-only check stays green on a file that
        # carries both. The parameter set is all three selectors, not just isolation —
        # the host-specific call names are deliberately not pinned, because a pinned
        # trigger word is a guard that rots.
        step_one = " ".join(
            section_body(self.runtime_reference(), STEP_ONE_HEADING).split()
        )
        self.assertIn("**Every call that launches a sub-agent**", step_one)
        self.assertNotIn(RETIRED_SINGULAR_CALL_FRAMING, step_one)
        self.assertIn("Enumerate them and record, per call", step_one)
        self.assertIn("The choice of call is itself a tier-resolution lever", step_one)
        self.assertIn("**workspace-isolation**", step_one)
        self.assertIn("**per-agent model**", step_one)
        self.assertIn("**per-agent reasoning-effort**", step_one)
        # IMPL-5 (…-0837): the obligation above is guarded, but the concrete
        # enumeration OP-02 actually measured was not — deleting it left the suite
        # green. Count the launch calls the section's own body names, structurally,
        # rather than matching a phrase: a call name is a backtick token directly
        # followed by "per-agent" wherever its parameter set is spelled out. A
        # future runtime that legitimately exposes exactly one launch call would
        # falsify "at least two" here — accepted because this assertion pins the
        # currently-shipped, currently-measured claim (OP-02), not a permanent
        # property of every possible runtime; the obligation half above still holds
        # regardless of call count.
        call_names = LAUNCH_CALL_NAME.findall(step_one)
        self.assertGreaterEqual(
            len(call_names),
            2,
            f"Step 1 names fewer than two launch calls: {call_names}",
        )
        self.assertEqual(
            len(call_names),
            len(set(call_names)),
            f"a launch call name is enumerated more than once: {call_names}",
        )
        self.assertRegex(
            step_one,
            NO_EFFORT_MARKER,
            "no enumerated launch call is recorded as carrying no effort parameter",
        )

    def test_the_launch_call_is_chosen_by_rule_and_recorded(self) -> None:
        # C. Enumerating the calls is worthless if the choice between them is silent:
        # Step 2 carries the three-branch rule, including the branch that asks for
        # nothing, and the report names which call was used and why.
        reference = self.runtime_reference()
        step_two = " ".join(section_body(reference, STEP_TWO_HEADING).split())
        self.assertIn(
            "**Choosing between launch calls is part of the mapping.**", step_two
        )
        self.assertIn(
            "no opt-in and the plan spans **more than one tier** → **stop and ask**",
            step_two,
        )
        self.assertIn(
            "the round is single-tier → proceed on the simpler call and "
            "**ask for nothing**",
            step_two,
        )
        self.assertIn("The opt-in is per turn", step_two)
        record = " ".join(section_body(reference, REPORT_RECORD_HEADING).split())
        self.assertIn("which sub-agent launch call was used, and why", record)

    def test_cards_and_execution_plans_carry_no_vendor_model_name(self) -> None:
        planner = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        for vendor_name in VENDOR_MODEL_NAMES:
            with self.subTest(term=vendor_name):
                self.assertNotIn(vendor_name, planner.lower())
        self.assertIn("**Reasoning tier:**", planner)
        self.assertIn("**Requires:**", planner)
        self.assertIn("| Reasoning |", planner)

    def test_the_shared_directory_path_is_a_first_class_option(self) -> None:
        reference = self.runtime_reference()
        shared = section_body(reference, "## Shared working directory")
        # Disjoint ownership plus serialized integration is what makes a runtime
        # without isolation safe; both halves must survive an edit of this file.
        self.assertIn("disjoint", shared.lower())
        self.assertIn("serially", shared.lower())
        self.assertIn("first-class", shared.lower())

    def test_the_head_precondition_is_mandatory_and_evidenced(self) -> None:
        precondition = section_body(
            self.runtime_reference(), "## Mandatory HEAD precondition"
        )
        self.assertIn("rev-parse HEAD", precondition)
        # The incident that made this mandatory rather than advisory.
        self.assertIn(STALE_BASE_COMMIT, precondition)


class ReviewCycleTerminationContractTests(unittest.TestCase):
    """IV-01 (…-1041.md): `review-cycle/SKILL.md`'s termination contract, no-auto-invoke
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

        # Element 2: the no-auto-invoke boundary stated.
        boundary = section_body(text, BOUNDARY_HEADING)
        self.assertIn("the harness is the invoker", boundary)

        # Element 3: the operator-gate list non-empty.
        gates = section_body(text, OPERATOR_GATES_HEADING)
        gate_items = [
            line for line in gates.splitlines() if re.match(r"^\d+\.\s+\*\*", line)
        ]
        self.assertGreaterEqual(len(gate_items), 1, "the operator-gate list is empty")


class ExecutionPlanTierTests(unittest.TestCase):
    """Tier assigns rounds, an agent line resolves to one tier, and the two rules that
    resolve a knowingly-kept mixture and an inherited effort each live in one place."""

    def planner(self) -> str:
        return (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")

    def execution_plan_template(self) -> str:
        blocks = [
            block
            for block in markdown_blocks(ROOT / "impl-guide" / "SKILL.md")
            if TEMPLATE_MARKERS["execution-plan"] in block
        ]
        self.assertEqual(len(blocks), 1, "one execution-plan template, no more")
        return blocks[0]

    def test_a_bare_tier_range_in_an_agent_line_is_a_plan_defect(self) -> None:
        defects = bare_tier_ranges(PLAN_WITH_TIER_RANGE)
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("Workstream A", defects[0])

    def test_a_tier_first_plan_carries_no_bare_range(self) -> None:
        # Non-vacuity: the fixture must actually contain agent lines, or "no
        # defects" would be true of any text at all.
        self.assertEqual(len(agent_entries(PLAN_TIER_FIRST)), 3)
        self.assertEqual(bare_tier_ranges(PLAN_TIER_FIRST), [])

    def test_the_shipped_plan_template_resolves_one_tier_per_agent(self) -> None:
        template = self.execution_plan_template()
        self.assertTrue(agent_entries(template), "the template shows no agent line")
        self.assertEqual(bare_tier_ranges(template), [])
        # Tier-first means the template demonstrates the ordering, not just the absence
        # of a range: a reader copies this block.
        for tier in TIER_WORDS:
            with self.subTest(tier=tier):
                self.assertIn(f"reasoning: {tier}", template)

    def test_the_planner_composes_rounds_by_tier_then_by_ownership(self) -> None:
        planner = " ".join(self.planner().split())
        self.assertIn("Tier is a **round-assignment key**", planner)
        self.assertIn("one tier per round, cheapest first", planner)
        self.assertIn("A bare tier range in an agent line is a plan defect", planner)

    def test_the_planner_costs_a_kept_bundle_in_round_boundaries(self) -> None:
        planner = " ".join(self.planner().split())
        self.assertIn("extra round boundary", planner)
        self.assertIn("names the cards paying the uplift", planner)
        # The escape clause OP-01 (1413) removed: ownership never forces the mixture.
        self.assertIn("may **not** cite file ownership as the reason", planner)

    def test_the_uplift_rule_has_exactly_one_home(self) -> None:
        # Planner, adapter and executor must agree with one statement and two
        # citations. Derived from the invariant, so a fourth home anywhere in the
        # active instructions reddens this — not only in the three files the cards
        # happened to touch.
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(records)
        self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        wording = re.compile(r"max\(\)|take the highest", re.IGNORECASE)
        homes = sorted(
            path.relative_to(ROOT).as_posix()
            for path in paths
            if wording.search(path.read_text(encoding="utf-8"))
        )
        self.assertEqual(homes, ["references/runtime-execution.md"])

    def test_the_effort_rule_has_exactly_one_home(self) -> None:
        # IV-01. The adapter *states* how the effort coordinate resolves; `start-impl`
        # *acts* on it. Two touchpoints are legitimate, two statements are not — and the
        # copies had already diverged, the adapter exempting a single-tier round where
        # the restatement did not. So the needle is the rule's normative wording, never
        # its topic: "effort" belongs in both files by design, and a topic-keyed guard
        # would assert something false. Same sweep as the uplift rule above and for the
        # same reason — a second statement anywhere in the active instructions reddens
        # this, not only in the file this card happened to touch.
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(records)
        self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        wording = re.compile(
            r"inherited effort is a resolution decision|the effort half of every agent",
            re.IGNORECASE,
        )
        homes = sorted(
            path.relative_to(ROOT).as_posix()
            for path in paths
            # Normalized: the statement wraps mid-phrase in the adapter as shipped, so
            # matching raw text would pin a line break rather than the rule (IMPL-7).
            if wording.search(" ".join(path.read_text(encoding="utf-8").split()))
        )
        self.assertEqual(homes, ["references/runtime-execution.md"])

    def test_the_adapter_owns_the_kept_bundle_resolution(self) -> None:
        reference = " ".join(RUNTIME_REFERENCE.read_text(encoding="utf-8").split())
        self.assertIn("runs at the strongest tier among its cards", reference)
        self.assertIn("the round boundary the split would have cost", reference)

    def test_planner_and_executor_cite_the_adapter_for_a_kept_bundle(self) -> None:
        # The two citations. Each must reach the section that carries the statement,
        # not just the file that owns tier resolution in general.
        for skill in ("impl-guide", "start-impl"):
            with self.subTest(skill=skill):
                text = " ".join(
                    (ROOT / skill / "SKILL.md").read_text(encoding="utf-8").split()
                )
                self.assertIn("mixed bundle", text)
                self.assertIn("`references/runtime-execution.md` Step 2", text)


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
            waiver = TIER_ROW_EXCEPTIONS.get(record)
            # Counted before anything can fail, so a defect in one report cannot make
            # the floor below report a second, spurious failure about the parser.
            rows_read += len(rows_resolving_a_tier(rows))
            with self.subTest(report=record):
                # The whole field names at least one model. This is the pre-rule shape
                # ("standard (Workstream A); no degradation") stated as a rule: such a
                # field resolves no effort anywhere, so the row check below passes over
                # it vacuously. Unwaivable on purpose — a committed report whose entire
                # tier field names no model would need a second exception shape, and
                # inventing one before it exists would only weaken this.
                self.assertTrue(
                    names_a_model(" ".join(rows)),
                    f"{record}: the `Reasoning tier applied` field names no model at "
                    "all; a tier resolves to a named model and a named effort",
                )
                for row in rows_naming_no_model(rows):
                    if waiver is not None and row.startswith(waiver["row"]):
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
        justified = {record for record, rows in post if rows_naming_no_model(rows)}
        self.assertEqual(
            sorted(set(TIER_ROW_EXCEPTIONS) - justified),
            [],
            "a recorded exception the corpus no longer justifies: its report is "
            "compliant, missing, renamed, or outside the post-rule subject set. Remove "
            "the TIER_ROW_EXCEPTIONS entry",
        )
        self.assertEqual(
            sorted(justified - set(TIER_ROW_EXCEPTIONS)),
            [],
            "a committed report carries a defective tier row that no exception "
            "records; fix it before it is committed, or record it with the finding "
            "that carries it forward",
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
                finding_path, _, finding_id = waiver["finding"].partition("#")
                source = ROOT / finding_path
                self.assertTrue(
                    source.is_file(), f"{record}: {finding_path} does not exist"
                )
                self.assertIn(
                    finding_id,
                    source.read_text(encoding="utf-8"),
                    f"{record}: {finding_path} carries no {finding_id} row",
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


if __name__ == "__main__":
    unittest.main()
