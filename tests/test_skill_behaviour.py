"""Behavioural evaluation tier for the installed skills.

The contract tests prove parser mechanics and literal wiring. This module measures six
*objective* properties of what the skills would actually do when invoked, across the four
skill families named in `docs/audits/latest-changes-review-20260802-2226.md#LCR-03`:
review, delivery, experience (UX/product/legal/conversion), and memory. (LCR-03 named a
fifth, design, holding the sole design-prototype skill; it left both fixtures when that
skill left the repository (E-05), and the remaining four keep their own ceilings and
history unchanged.)

1. **Routing** — does the right skill claim a task brief, and do siblings stay out of it?
2. **Required evidence** — does the context a skill reads carry the lifecycle evidence the
   guard enforces: stable-ID rows the guard registers, the five-field `## Handoff`, and an
   outcome vocabulary equal to the guard's own allowed sets?
3. **Context cost** — what does one invocation of a family member cost in bytes, counting
   `SKILL.md` plus every reference it names on the mandatory path?
4. **Omission** — does every source finding survive the hop from review report to guide to
   implementation report to verification, and does dropping one show up as still open?
5. **Shared-rule wiring** — does every skill cite the shared version-display rule exactly
   once and name its own display target on that citation, as the rule itself requires?
6. **Expected-effect obligation** — does every skill whose report template documents a
   `## Findings` heading also document the `## Expected effects` section the lifecycle
   requires, and does `outcome-review` still carry the three detection classes with the
   cases actually measured, which are what keep it a measurement rather than a ritual?
7. **Untrusted-content wiring** — does every skill whose procedure instructs reading a path
   the operator did not author carry `references/untrusted-content.md` on its mandatory
   path, so the data-not-commands boundary reaches the reader before the first such read?

Boundary — read this before quoting the tier as evidence
--------------------------------------------------------
This tier **cannot** judge whether a review finds the right defects, whether a card is
well scoped, or whether a report is useful to a human. Those need a model in the loop and
a human-scored golden set; none exists here. What is measured is *structural fitness*:
routing separation between descriptions, presence of the evidence the guard enforces,
per-invocation byte cost, and mechanical retention of finding identity across roles. A
green run means the skills are wired to produce checkable artifacts, not that the content
of those artifacts is any good. Overstating that would be worse than having no tier.

The routing matcher (deterministic, documented, no model)
--------------------------------------------------------
- The corpus is the `description:` frontmatter of every installed skill — the same text a
  runtime uses to choose a skill.
- Tokens are Unicode word runs of at least three characters, lowercased. Polish briefs
  therefore tokenize the same way English ones do.
- A token's weight is `1 / (number of skill descriptions containing it)`. A word every
  description carries ("review") is nearly free; a distinctive one ("funnel", "vault",
  "figma") dominates. This is inverse document frequency over 20 documents, computed in
  the test — no vocabulary is hardcoded.
- A skill's score for a brief is the sum of the weights of the distinct brief tokens its
  description contains. Ranking is by score descending, then skill name, so ties are
  deterministic.
- A skill **claims** a brief when its score is at least `claim_threshold` (0.5) of the top
  score: within a factor of two of the winner is the regime where the choice is a coin
  flip rather than a clear win. Ranking second with a quarter of the winner's score is
  normal topical overlap, not a false positive.
- A brief may declare several expected owners when the ambiguity is genuine; that is an
  explicit per-brief allowance, never a relaxation of the whole assertion.
- A brief may instead be marked `paraphrase: true` (CR-38): built deliberately to avoid the
  expected owner's own description vocabulary rather than echo it, so the suite tests
  robustness to how a user actually writes, not just description separability. When such a
  paraphrase is honestly measured to lose the ranking outright, it carries `known_limit`
  instead of a clean win — the real winner, the expected owner's own score and its ratio to
  the winner, and a non-empty reason — rather than being reworded until it passes, which
  would just re-create the self-confirming suite in a new costume. `known_limit` is a
  recorded, standing failure, not a passing grade: it is re-measured on every run
  (`test_known_limit_briefs_stay_accurately_measured`), so an improvement or a further
  regression cannot drift silently under an unreviewed label. `families.json`'s
  `routing_escalation_trigger` names the concrete condition under which this deterministic
  matcher stops being sufficient evidence and a model-in-the-loop golden set is justified.

The mandatory-path rule for context cost
----------------------------------------
A reference named in `SKILL.md` counts toward the invocation cost unless every mention of
it is conditional. Emphasis markers are stripped before sentence-splitting, so a bold
sentence ending (`.**`) cannot glue the next sentence's condition markers onto an
unconditional mention — that gluing silently dropped latest-changes-review's imperative
review-areas read from the measure. A sentence that opens with the imperative "Read" is an
instruction to read: it counts as mandatory unless that sentence itself carries a
condition marker. Otherwise a mention is conditional when its sentence, its list lead-in,
or its nearest preceding heading contains a condition marker (`if`, `unless`, `only`,
`optional`, `when`, `skip`, `may`, ...), and an unmarked mention counts.

Both error directions remain, which is why the recorded figures are a checked
approximation, not ground truth. The classifier can still **under-count**: a genuinely
mandatory read phrased with a marker word ("read X whenever you begin"), a reference
reached only transitively through another reference, or content a run loads that no
sentence names. It can still **over-count**: an unmarked mention that is optional in
context, or a reference cited as provenance rather than read (impl-guide's
runtime-execution citation is the measured case). The figure is an upper bound only for
the named, directly-cited mandatory path; the fixture records when it was measured.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import json
import platform
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any, NotRequired, TypedDict

from tests.gate_scope import (
    BEHAVIOURAL_SUBJECT,
    PROSE_CONTRACT_SUBJECT,
    assertion_subject,
)
from tests.support import load_guard
from tools import (
    context_budget_rerecord,
    context_packet,
    review_route_plan,
    tier_honouring,
    wave_driver,
)
from tools.round_evidence import (
    FULL_GATE_BOUNDARY,
    FULL_GATE_BOUNDARY_KEYS,
    FULL_GATE_BOUNDARY_SCHEMA,
    LIFECYCLE_ROOTS,
)
from tools.skill_payload_budget import TARGET_BYTES


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "skill-behaviour"
REFERENCES = ROOT / "references"

WORD = re.compile(r"\w+", re.UNICODE)
REFERENCE = re.compile(r"references/([A-Za-z0-9_.-]+\.md)")
AREA_HEADING = re.compile(r"^### (\d{1,2})\.", re.MULTILINE)
AREA_RANGE = re.compile(r"\b(\d{1,2})-(\d{1,2})\b")
EMPHASIS = re.compile(r"\*{1,3}|__")
IMPERATIVE_READ = re.compile(r"^(?:[-*]\s+|\d+\.\s+)?Read\b")
HEADING = re.compile(r"^##\s+\S.*$")
CARD_SHAPE = re.compile(r"^###\s+\S.*$")
LIST_ITEM = re.compile(r"^([-*]|\d+\.)\s")
ID_TOKEN = re.compile(r"\b([A-Z]{2,8})-(nn|NN|\d{1,3})\b")
BACKTICKED = re.compile(r"`([^`]+)`")
MINIMUM_TOKEN = 3
CONDITION_MARKERS = frozenset(
    {
        "if",
        "unless",
        "only",
        "optional",
        "optionally",
        "when",
        "whenever",
        "skip",
        "needed",
        "demand",
        "may",
    }
)


GUARD = load_guard("finding_guard_behaviour")

LCR_11_AUDIT = ROOT / "docs" / "audits" / "latest-changes-review-20260816-0922.md"


class DeliveryRemeasurement(TypedDict):
    previous_ceiling_bytes: NotRequired[int]
    previous_measured_max_bytes: int
    current_measured_max_bytes: int
    delta_bytes: int
    component_deltas: dict[str, int]


DELIVERY_REMEASUREMENT_HISTORY: dict[str, DeliveryRemeasurement] = {
    "LCR-11": {
        "previous_measured_max_bytes": 93_709,
        "current_measured_max_bytes": 94_758,
        "delta_bytes": 1_049,
        "component_deltas": {
            "references/runtime-execution.md": 983,
            "impl-verify/SKILL.md": 66,
        },
    },
    "post-LCR runtime/resume": {
        "previous_measured_max_bytes": 94_758,
        "current_measured_max_bytes": 95_258,
        "delta_bytes": 500,
        "component_deltas": {"post-LCR runtime/resume remediation": 500},
    },
    "CR-33/CR-16": {
        "previous_measured_max_bytes": 95_258,
        "current_measured_max_bytes": 95_966,
        "delta_bytes": 708,
        "component_deltas": {
            "final autonomous-cycle contract consolidation": 633,
            "references/review-lifecycle.md": 82,
            "CR-16 conditional citations of references/severity-mapping.md": 154,
            "review-cycle/SKILL.md's own non-normative-prose trim": -161,
        },
    },
    # IMPL-29: the first transition where the delivery maximum changes hands, so one
    # component is the handover itself. impl-guide sat 50 B *below* review-cycle at the
    # round's base commit, and a maximum-to-maximum delta has to carry that gap or the
    # component arithmetic would not sum to what the two recorded figures differ by.
    "IMPL-29": {
        "previous_measured_max_bytes": 95_966,
        "current_measured_max_bytes": 100_252,
        "delta_bytes": 4_286,
        "component_deltas": {
            "references/review-lifecycle.md": 2_540,
            "references/memory-schema.md": 1_502,
            "references/runtime-execution.md": 302,
            "references/operator-intake-research.md": 10,
            "impl-guide/SKILL.md": -18,
            "the delivery maximum changing hands from review-cycle to impl-guide": -50,
        },
    },
    # IMPL-06 (falsifiable card contract): a single-component transition, and the
    # cleanest possible demonstration of why this file is measured against four
    # families at once — one paragraph in `references/review-lifecycle.md` moves
    # review, delivery, experience and memory by exactly the same 375 B and moves
    # design by nothing at all.
    "IMPL-06": {
        "previous_measured_max_bytes": 100_252,
        "current_measured_max_bytes": 100_627,
        "delta_bytes": 375,
        "component_deltas": {"references/review-lifecycle.md": 375},
    },
    # Wave 2 of the falsifiable card contract: the maximum changes hands a second
    # time, impl-guide -> impl-verify. Only the new maximum's own growth and the gap
    # it had to close appear; impl-guide's +779 B and start-impl's +2,000 B land in
    # neither, because a maximum-to-maximum delta measures the maximum.
    "falsifiable card contract wave 2": {
        "previous_measured_max_bytes": 100_627,
        "current_measured_max_bytes": 102_358,
        "delta_bytes": 1_731,
        "component_deltas": {
            "impl-verify/SKILL.md": 2_422,
            "the delivery maximum changing hands from impl-guide to impl-verify": -691,
        },
    },
    # Cycle A integrates its four serial waves and two new skills. impl-verify stays
    # the maximum, so every component is an actual mandatory-path change rather than
    # a handover offset.
    "Cycle A integration": {
        "previous_measured_max_bytes": 102_358,
        "current_measured_max_bytes": 108_283,
        "delta_bytes": 5_925,
        "component_deltas": {
            "references/review-lifecycle.md": 2_740,
            "references/runtime-execution.md": 2_478,
            "impl-verify/SKILL.md": 512,
            "references/untrusted-content.md": 195,
        },
    },
    # Review Cycle economics B6 changes the maximum from impl-verify to impl-guide.
    # Whole-block detail was first extracted to a conditional on-demand reference and
    # payload trimmed below target; the remaining shared lifecycle/runtime growth is
    # binding, while the handover offset prices the old 948 B gap exactly.
    "Review Cycle economics B6": {
        "previous_ceiling_bytes": 111_000,
        "previous_measured_max_bytes": 108_283,
        "current_measured_max_bytes": 115_952,
        "delta_bytes": 7_669,
        "component_deltas": {
            "impl-guide/SKILL.md": 1_049,
            "references/review-lifecycle.md": 1_398,
            "references/runtime-execution.md": 6_170,
            "the delivery maximum changing hands from impl-verify to impl-guide": -948,
        },
    },
    # Default-optimization B0 adds mandatory V3 shadow-envelope evidence to the two
    # shared references. impl-guide remains the maximum, so the delta is the two files
    # themselves and the existing ceiling stays because the new maximum does not breach it.
    "Default-optimization B0 V3 shadow envelope": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 115_952,
        "current_measured_max_bytes": 122_184,
        "delta_bytes": 6_232,
        "component_deltas": {
            "references/review-lifecycle.md": 786,
            "references/runtime-execution.md": 5_446,
        },
    },
    # B1/B2 adds the V3 reader/gate candidate contract and the compact transport plus
    # grouping procedure. The delivery maximum remains impl-guide and remains below the
    # existing ceiling, so its receipt is another re-measurement, not a re-floor.
    "latest": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 122_184,
        "current_measured_max_bytes": 123_375,
        "delta_bytes": 1_191,
        "component_deltas": {
            "references/review-lifecycle.md": 945,
            "impl-guide/SKILL.md": 246,
        },
    },
}


def delivery_remeasurement_rationale_defects(rationale: str) -> list[str]:
    """Return every delivery history fact a single rationale failed to carry.

    `current_remeasure` and `latest_remeasurement_rationale` are independently
    user-facing evidence. Concatenating them let one silently borrow an old delta from
    the other, so each one must say every retained transition and component itself.
    """
    defects: list[str] = []
    for label, record in DELIVERY_REMEASUREMENT_HISTORY.items():
        previous = record["previous_measured_max_bytes"]
        current = record["current_measured_max_bytes"]
        delta = record["delta_bytes"]
        transition = f"{previous:,} -> {current:,} B"
        # `:+,` (not a literal `+` prefix) so a shrinking round's negative delta
        # renders `-16 B` rather than the double-signed `+-16 B` a bare prefix would
        # produce; every delta measured before IMPL-09/CR-16 happened to be positive,
        # where both spellings agree, which is why this was never a live bug until now.
        delta_literal = f"{delta:+,} B"
        if transition not in rationale:
            defects.append(f"{label}: missing transition {transition}")
        if delta_literal not in rationale:
            defects.append(f"{label}: missing delta {delta_literal}")
        for component, component_delta in record["component_deltas"].items():
            component_literal = f"{component_delta:+,} B"
            component_and_delta = re.compile(
                rf"(?:{re.escape(component)}.{{0,96}}{re.escape(component_literal)}|"
                rf"{re.escape(component_literal)}.{{0,96}}{re.escape(component)})"
            )
            if not component_and_delta.search(rationale):
                defects.append(
                    f"{label}: missing component arithmetic "
                    f"{component} {component_literal}"
                )
    return defects


B0_CONTEXT_REMEASUREMENT_KEYS = {
    "review": "b0_shadow_envelope_remeasurement",
    "delivery": "latest_remeasurement",
    "experience": "b0_shadow_envelope_remeasurement",
    "memory": "b0_shadow_envelope_remeasurement",
}

B2_CONTEXT_REMEASUREMENT_KEYS = dict.fromkeys(
    B0_CONTEXT_REMEASUREMENT_KEYS,
    "b2_transport_grouping_remeasurement",
)

B5_CONTEXT_REMEASUREMENT_KEYS = dict.fromkeys(
    B0_CONTEXT_REMEASUREMENT_KEYS,
    "b5_node_gate_remeasurement",
)

# Arithmetic and adjacent-receipt continuity alone cannot protect historical facts:
# a coordinated rewrite can alter a predecessor and its successor while preserving
# both sums. These maps pin the immutable B0 -> B2 baseline for every family.
B0_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 115_000,
        "previous_measured_max_bytes": 104_490,
        "current_measured_max_bytes": 110_722,
        "delta_bytes": 6_232,
        "component_deltas": {
            "references/review-lifecycle.md": 786,
            "references/runtime-execution.md": 5_446,
        },
    },
    "delivery": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 115_952,
        "current_measured_max_bytes": 122_184,
        "delta_bytes": 6_232,
        "component_deltas": {
            "references/review-lifecycle.md": 786,
            "references/runtime-execution.md": 5_446,
        },
    },
    "experience": {
        "previous_ceiling_bytes": 130_000,
        "previous_measured_max_bytes": 125_326,
        "current_measured_max_bytes": 126_112,
        "delta_bytes": 786,
        "component_deltas": {"references/review-lifecycle.md": 786},
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 76_531,
        "current_measured_max_bytes": 77_317,
        "delta_bytes": 786,
        "component_deltas": {"references/review-lifecycle.md": 786},
    },
}

B2_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 115_000,
        "previous_measured_max_bytes": 110_722,
        "current_measured_max_bytes": 111_914,
        "delta_bytes": 1_192,
        "component_deltas": {
            "references/review-lifecycle.md": 945,
            "redo-code-review/SKILL.md": 247,
        },
    },
    "delivery": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 122_184,
        "current_measured_max_bytes": 123_375,
        "delta_bytes": 1_191,
        "component_deltas": {
            "references/review-lifecycle.md": 945,
            "impl-guide/SKILL.md": 246,
        },
    },
    "experience": {
        "previous_ceiling_bytes": 130_000,
        "previous_measured_max_bytes": 126_112,
        "current_measured_max_bytes": 127_057,
        "delta_bytes": 945,
        "component_deltas": {"references/review-lifecycle.md": 945},
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 77_317,
        "current_measured_max_bytes": 78_429,
        "delta_bytes": 1_112,
        "component_deltas": {
            "references/review-lifecycle.md": 945,
            "vault-review/SKILL.md": 167,
        },
    },
}

# The B5 receipt is intentionally complete rather than a bare ceiling bump.  The
# static component map makes a renamed/moved file fail; the rationale test rejects a
# fabricated trim claim, and the live check below catches later path growth.
B5_CONTEXT_REMEASUREMENT_LABEL = (
    "B5 final deterministic-Node/direct-admission remeasurement (frozen parser-and-"
    "documentation-hardening worktree atop 04fe5e8)"
)

B5_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 115_000,
        "previous_measured_max_bytes": 111_914,
        "current_measured_max_bytes": 139_252,
        "delta_bytes": 27_338,
        "trim_action": "none",
        "component_deltas": {
            "redo-code-review/SKILL.md": 2_729,
            "references/review-areas.md": 1_954,
            "references/review-lifecycle.md": 2_989,
            "references/runtime-execution.md": 19_666,
        },
    },
    "delivery": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 123_375,
        "current_measured_max_bytes": 149_190,
        "delta_bytes": 25_815,
        "trim_action": "none",
        "previous_measured_max_skill": "impl-guide",
        "current_measured_max_skill": "impl-verify",
        "component_deltas": {
            "impl-verify/SKILL.md": 42,
            "references/protected-delivery-evidence.md newly mandatory": 3_415,
            "references/review-lifecycle.md": 2_989,
            "references/runtime-execution.md": 19_666,
            "the delivery maximum changing hands from impl-guide to impl-verify": -297,
        },
    },
    "experience": {
        "previous_ceiling_bytes": 130_000,
        "previous_measured_max_bytes": 127_057,
        "current_measured_max_bytes": 130_046,
        "delta_bytes": 2_989,
        "trim_action": "none",
        "component_deltas": {"references/review-lifecycle.md": 2_989},
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 78_429,
        "current_measured_max_bytes": 81_418,
        "delta_bytes": 2_989,
        "trim_action": "none",
        "component_deltas": {"references/review-lifecycle.md": 2_989},
    },
}

# These three breached families require a trim decision. Their prose is therefore
# not freeform evidence: the closed `trim_action: none` record generates it exactly.
B5_CANONICAL_NO_TRIM_FAMILIES = frozenset({"review", "delivery", "experience"})

# The cutover receipt is the first recorded *fall*, and the first with anything but
# `trim_action: none`. B5 recorded review 111,914 -> 139,252 B and delivery
# 123,375 -> 149,190 B while claiming no trim; the driver was one 21,451 B section of
# `references/runtime-execution.md` on five skills' mandatory path, specifying
# measurements that never ran. Moving it into a conditionally-cited reference is a
# file-content trim, which is why every component below is a real per-file byte
# difference measured against the wave base a5ea9db, not a reclassified citation.
CUTOVER_CONTEXT_REMEASUREMENT_KEYS = dict.fromkeys(
    B0_CONTEXT_REMEASUREMENT_KEYS,
    "cutover_remeasurement",
)

CUTOVER_CONTEXT_REMEASUREMENT_LABEL = (
    "Cutover-and-speed remeasurement (IMPL-01..IMPL-12 and integration, measured "
    "against wave base a5ea9db)"
)

CUTOVER_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 115_000,
        "previous_measured_max_bytes": 139_252,
        "current_measured_max_bytes": 110_112,
        "delta_bytes": -29_140,
        "trim_action": "content moved to a new conditional reference; retired text deleted",
        "component_deltas": {
            "redo-code-review/SKILL.md": -1_828,
            "references/review-areas.md": -401,
            "references/review-lifecycle.md": -5_825,
            "references/runtime-execution.md": -21_086,
        },
    },
    "delivery": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 149_190,
        "current_measured_max_bytes": 122_168,
        "delta_bytes": -27_022,
        "trim_action": "content moved to a new conditional reference; retired text deleted",
        "component_deltas": {
            "references/review-lifecycle.md": -5_825,
            "references/runtime-execution.md": -21_086,
            "impl-verify/SKILL.md": -111,
        },
    },
    "experience": {
        "previous_ceiling_bytes": 130_000,
        "previous_measured_max_bytes": 130_046,
        "current_measured_max_bytes": 124_221,
        "delta_bytes": -5_825,
        "trim_action": "content moved to a new conditional reference; retired text deleted",
        "component_deltas": {"references/review-lifecycle.md": -5_825},
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 81_418,
        "current_measured_max_bytes": 75_523,
        "delta_bytes": -5_895,
        "trim_action": "content moved to a new conditional reference; retired text deleted",
        "component_deltas": {
            "vault-review/SKILL.md": -70,
            "references/review-lifecycle.md": -5_825,
        },
    },
}

# The cutover receipt stopped being the live one when IMPL-03 documented the `—`
# form for a declared green control: one sentence on `impl-verify/SKILL.md`, the
# delivery maximum, is +106 B. A successor receipt rather than an edit of the cutover
# numbers, for the same reason B5 was pinned rather than moved — the cutover's fall is
# a dated measurement, and rewriting it to today's bytes would erase it. The other four
# families measured no movement at all, which is itself the evidence that the sentence
# reached only the delivery path.
GREEN_CONTROL_CONTEXT_REMEASUREMENT_KEYS = dict.fromkeys(
    B0_CONTEXT_REMEASUREMENT_KEYS,
    "green_control_remeasurement",
)

GREEN_CONTROL_CONTEXT_REMEASUREMENT_LABEL = (
    "Green-control documentation remeasurement (IMPL-03, measured against wave "
    "base 86925d2)"
)

GREEN_CONTROL_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 115_000,
        "previous_measured_max_bytes": 110_112,
        "current_measured_max_bytes": 110_112,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
    "delivery": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 122_168,
        "current_measured_max_bytes": 122_274,
        "delta_bytes": 106,
        "trim_action": "none",
        "component_deltas": {"impl-verify/SKILL.md": 106},
    },
    "experience": {
        "previous_ceiling_bytes": 130_000,
        "previous_measured_max_bytes": 124_221,
        "current_measured_max_bytes": 124_221,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 75_523,
        "current_measured_max_bytes": 75_523,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
}

# The admission-and-effort delivery is a successor to the green-control receipt. Keep
# that receipt immutable for the cutover handoff, then record this round's live maxima
# separately so the current measurement does not rewrite dated history.
PIECE1_CONTEXT_REMEASUREMENT_KEYS = dict.fromkeys(
    B0_CONTEXT_REMEASUREMENT_KEYS,
    "piece1_admission_effort_remeasurement",
)

PIECE1_CONTEXT_REMEASUREMENT_LABEL = (
    "Admission-and-effort delivery remeasurement (IMPL-1..IMPL-6, measured against "
    "code commit 55204f9)"
)

PIECE1_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 115_000,
        "previous_measured_max_bytes": 110_112,
        "current_measured_max_bytes": 111_528,
        "delta_bytes": 1_416,
        "trim_action": "none",
        "component_deltas": {"references/runtime-execution.md": 1_416},
    },
    "delivery": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 122_274,
        "current_measured_max_bytes": 123_603,
        "delta_bytes": 1_329,
        "trim_action": "none",
        "component_deltas": {
            "references/runtime-execution.md": 1_416,
            "impl-verify/SKILL.md": -87,
        },
    },
    "experience": {
        "previous_ceiling_bytes": 130_000,
        "previous_measured_max_bytes": 124_221,
        "current_measured_max_bytes": 124_221,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 75_523,
        "current_measured_max_bytes": 75_523,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
}

# This continuation is a successor to the admission-and-effort receipt. Keep every
# prior receipt immutable; the live maximum is recorded in a new receipt below.
CONTINUATION_CONTEXT_REMEASUREMENT_KEYS = dict.fromkeys(
    B0_CONTEXT_REMEASUREMENT_KEYS,
    "continuation_remeasurement",
)

CONTINUATION_CONTEXT_REMEASUREMENT_LABEL = "Continuation gate remeasurement (package unblock, measured against code commit 55204f9)"

CONTINUATION_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 115_000,
        "previous_measured_max_bytes": 111_528,
        "current_measured_max_bytes": 114_696,
        "delta_bytes": 3_168,
        "trim_action": "none",
        "component_deltas": {
            "redo-code-review/SKILL.md": 380,
            "references/memory-schema.md": 37,
            "references/review-lifecycle.md": 635,
            "references/runtime-execution.md": 2_116,
        },
    },
    "delivery": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 123_603,
        "current_measured_max_bytes": 126_457,
        "delta_bytes": 2_854,
        "trim_action": "none",
        "component_deltas": {
            "impl-verify/SKILL.md": 66,
            "references/memory-schema.md": 37,
            "references/review-lifecycle.md": 635,
            "references/runtime-execution.md": 2_116,
        },
    },
    "experience": {
        "previous_ceiling_bytes": 130_000,
        "previous_measured_max_bytes": 124_221,
        "current_measured_max_bytes": 124_856,
        "delta_bytes": 635,
        "trim_action": "none",
        "component_deltas": {"references/review-lifecycle.md": 635},
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 75_523,
        "current_measured_max_bytes": 76_195,
        "delta_bytes": 672,
        "trim_action": "none",
        "component_deltas": {
            "references/memory-schema.md": 37,
            "references/review-lifecycle.md": 635,
        },
    },
}

# The continuation receipt stopped being live when the learning-ingest IV round
# grew references/runtime-execution.md.  Its dated numbers are retained above and
# pinned below; this round records its own successor rather than rewriting them.
IV_ROUND2_CONTEXT_REMEASUREMENT_KEYS = dict.fromkeys(
    B0_CONTEXT_REMEASUREMENT_KEYS,
    "iv_round_2_remeasurement",
)

IV_ROUND2_CONTEXT_REMEASUREMENT_LABEL = "Learning-ingest IV round-2 remeasurement (IMPL-01..IMPL-03, measured against wave base add888b8)"

IV_ROUND2_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 115_000,
        "previous_measured_max_bytes": 114_696,
        "current_measured_max_bytes": 115_828,
        "delta_bytes": 1_132,
        "trim_action": "none",
        "component_deltas": {"references/runtime-execution.md": 1_132},
    },
    "delivery": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 126_457,
        "current_measured_max_bytes": 127_589,
        "delta_bytes": 1_132,
        "trim_action": "none",
        "component_deltas": {"references/runtime-execution.md": 1_132},
    },
    "experience": {
        "previous_ceiling_bytes": 130_000,
        "previous_measured_max_bytes": 124_856,
        "current_measured_max_bytes": 124_856,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 76_195,
        "current_measured_max_bytes": 76_195,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
}

# The IV round-2 receipt stopped being live when merged-review-v4's IMPL-03 gave
# impl-verify/SKILL.md the two backticks its own reader requires.  That edit is the
# whole delivery delta: +2 B on the one file, on the one family whose maximum it is.
# Its dated numbers are retained above and pinned below; this round records its own
# successor rather than rewriting them.
V4_CONTRACTS_CONTEXT_REMEASUREMENT_KEYS = dict.fromkeys(
    B0_CONTEXT_REMEASUREMENT_KEYS,
    "v4_contracts_remeasurement",
)

V4_CONTRACTS_CONTEXT_REMEASUREMENT_LABEL = "Toolkit-contract repair remeasurement (merged-review-v4 IMPL-01..IMPL-03, measured against wave base 3f535f2a)"

V4_CONTRACTS_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 115_000,
        "previous_measured_max_bytes": 115_828,
        "current_measured_max_bytes": 115_828,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
    "delivery": {
        "previous_ceiling_bytes": 128_000,
        "previous_measured_max_bytes": 127_589,
        "current_measured_max_bytes": 127_591,
        "delta_bytes": 2,
        "trim_action": "none",
        "component_deltas": {"impl-verify/SKILL.md": 2},
    },
    "experience": {
        "previous_ceiling_bytes": 130_000,
        "previous_measured_max_bytes": 124_856,
        "current_measured_max_bytes": 124_856,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 76_195,
        "current_measured_max_bytes": 76_195,
        "delta_bytes": 0,
        "trim_action": "none",
        "component_deltas": {},
    },
}


# The v4-contracts receipt stopped being live when the flow-speed recovery rounds
# grew the shared mandatory references. The drift was first opened by 7060814
# "resolve staged gate commands from toolkit root" (+11 B on each of three
# mandatory-path files) and then widened by every recovery chapter that followed,
# including delivery's maximum changing hands from impl-verify to start-impl. The
# v4-contracts numbers are retained above and pinned below; this round records its
# own successor rather than rewriting them.
FLOW_SPEED_CONTEXT_REMEASUREMENT_KEYS = dict.fromkeys(
    B0_CONTEXT_REMEASUREMENT_KEYS,
    "flow_speed_remeasurement",
)

FLOW_SPEED_CONTEXT_REMEASUREMENT_LABEL = (
    "Flow-speed recovery remeasurement (merged-review-v5 IMPL-72, drift opened by "
    "7060814 resolve staged gate commands from toolkit root), carried through "
    "merged-review-v6 waves 1-4 at 710ceca"
)

FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY: dict[str, dict[str, Any]] = {
    "review": {
        "previous_ceiling_bytes": 124_000,
        "previous_measured_max_bytes": 115_828,
        "current_measured_max_bytes": 193_482,
        "delta_bytes": 77_654,
        "trim_action": "none",
        "component_deltas": {
            "redo-code-review/SKILL.md": 886,
            "references/memory-schema.md": 3_404,
            "references/review-areas.md": 1_785,
            "references/review-lifecycle.md": 20_214,
            "references/runtime-execution.md": 49_251,
            "references/artifact-roots.md": 2_011,
            "references/untrusted-content.md": 103,
        },
    },
    "delivery": {
        "previous_ceiling_bytes": 137_000,
        "previous_measured_max_bytes": 127_591,
        "current_measured_max_bytes": 239_998,
        "delta_bytes": 112_407,
        "trim_action": "none",
        "component_deltas": {
            "start-impl/SKILL.md": 19_420,
            "references/gate-depth.md": 2_988,
            "references/memory-schema.md": 3_404,
            "references/review-lifecycle.md": 20_214,
            "references/runtime-execution.md": 49_251,
            "references/worker-execution-protocol.md": 12_009,
            "the delivery maximum changing hands from impl-verify to start-impl": -4_771,
            "references/artifact-roots.md": 2_011,
            "references/ponytail-implementation.md": 1_869,
            "references/ponytail-integration.md": 1_793,
            "references/judgment-routing.md": 3_394,
            "references/untrusted-content.md": 103,
            "impl-verify/SKILL.md": 676,
            "the delivery maximum changing hands from start-impl to impl-verify": -31,
            "references/measurement-corrections.md": 77,
        },
    },
    "experience": {
        "previous_ceiling_bytes": 144_000,
        "previous_measured_max_bytes": 124_856,
        "current_measured_max_bytes": 147_738,
        "delta_bytes": 22_882,
        "trim_action": "none",
        "component_deltas": {
            "references/review-lifecycle.md": 20_214,
            "conversion-review/SKILL.md": 554,
            "references/artifact-roots.md": 2_011,
            "references/untrusted-content.md": 103,
        },
    },
    "memory": {
        "previous_ceiling_bytes": 85_000,
        "previous_measured_max_bytes": 76_195,
        "current_measured_max_bytes": 105_638,
        "delta_bytes": 29_443,
        "trim_action": "none",
        "component_deltas": {
            "vault-review/SKILL.md": 3_711,
            "references/memory-schema.md": 3_404,
            "references/review-lifecycle.md": 20_214,
            "references/artifact-roots.md": 2_011,
            "references/untrusted-content.md": 103,
        },
    },
}


def canonical_piece1_context_rationale(family: str, record: dict[str, Any]) -> str:
    """Render the current admission-and-effort receipt from its measured facts."""
    previous = record["previous_measured_max_bytes"]
    current = record["current_measured_max_bytes"]
    delta = record["delta_bytes"]
    components = record["component_deltas"]
    trim_action = record["trim_action"]
    assert type(previous) is int
    assert type(current) is int
    assert type(delta) is int
    assert isinstance(components, dict)
    assert isinstance(trim_action, str)
    component_text = (
        "; ".join(
            f"{component} {component_delta:+,} B"
            for component, component_delta in components.items()
        )
        or "none"
    )
    return (
        f"{PIECE1_CONTEXT_REMEASUREMENT_LABEL}: {family} {previous:,} -> "
        f"{current:,} B ({delta:+,} B); components: {component_text}; "
        f"trim_action: {trim_action}; no unperformed trim is claimed; mandatory reads "
        "remain measured."
    )


def canonical_continuation_context_rationale(
    family: str, record: dict[str, Any]
) -> str:
    return canonical_piece1_context_rationale(family, record).replace(
        PIECE1_CONTEXT_REMEASUREMENT_LABEL,
        CONTINUATION_CONTEXT_REMEASUREMENT_LABEL,
        1,
    )


def canonical_iv_round_2_context_rationale(family: str, record: dict[str, Any]) -> str:
    return canonical_piece1_context_rationale(family, record).replace(
        PIECE1_CONTEXT_REMEASUREMENT_LABEL,
        IV_ROUND2_CONTEXT_REMEASUREMENT_LABEL,
        1,
    )


def canonical_v4_contracts_context_rationale(
    family: str, record: dict[str, Any]
) -> str:
    return canonical_piece1_context_rationale(family, record).replace(
        PIECE1_CONTEXT_REMEASUREMENT_LABEL,
        V4_CONTRACTS_CONTEXT_REMEASUREMENT_LABEL,
        1,
    )


def canonical_flow_speed_context_rationale(family: str, record: dict[str, Any]) -> str:
    return canonical_piece1_context_rationale(family, record).replace(
        PIECE1_CONTEXT_REMEASUREMENT_LABEL,
        FLOW_SPEED_CONTEXT_REMEASUREMENT_LABEL,
        1,
    )


# The commit the flow-speed receipt measures from: its own `previous_measured_max_bytes`
# are exactly this tree's recorded maxima, which is what makes it this receipt's base
# rather than a commit chosen for the story. Its ceilings are read through Git, so the
# number the receipt records as "the ceiling before me" cannot drift with the chain.
FLOW_SPEED_CONTEXT_REMEASUREMENT_BASE_COMMIT = (
    "dc65288b0b74ebec82b4111d2c9256b99dd17fd0"
)

_FIXTURE_CEILING_CACHE: dict[str, dict[str, int]] = {}


def fixture_ceilings_at_commit(commit: str) -> dict[str, int]:
    """Each family's `ceiling_bytes` as the fixture recorded it at `commit`."""
    cached = _FIXTURE_CEILING_CACHE.get(commit)
    if cached is not None:
        return cached
    result = subprocess.run(
        [
            "git",
            "show",
            f"{commit}:tests/fixtures/skill-behaviour/context-budget.json",
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=30,
        check=True,
    )
    ceilings = {
        family: spec["ceiling_bytes"]
        for family, spec in json.loads(result.stdout)["families"].items()
    }
    _FIXTURE_CEILING_CACHE[commit] = ceilings
    return ceilings


_FIXTURE_MAXIMA_CACHE: dict[str, dict[str, int]] = {}


def fixture_maxima_at_commit(commit: str) -> dict[str, int]:
    """Each family's `measured_max_bytes` as the fixture recorded it at `commit`.

    Two-occurrence WARNING: this mirrors `fixture_ceilings_at_commit` above,
    field name aside; `IV-02`'s repair extends the provenance coupling from
    ceilings to maxima and this is the second occurrence of the same shape.
    """
    cached = _FIXTURE_MAXIMA_CACHE.get(commit)
    if cached is not None:
        return cached
    result = subprocess.run(
        [
            "git",
            "show",
            f"{commit}:tests/fixtures/skill-behaviour/context-budget.json",
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=30,
        check=True,
    )
    maxima = {
        family: spec["measured_max_bytes"]
        for family, spec in json.loads(result.stdout)["families"].items()
    }
    _FIXTURE_MAXIMA_CACHE[commit] = maxima
    return maxima


def context_remeasurement_defects(
    budget: dict[str, Any],
    *,
    keys: dict[str, str],
    require_live_maximum: bool,
    successor_keys: dict[str, str] | None = None,
    successor_ceiling_commit: str | None = None,
) -> list[str]:
    """Validate a context receipt and, when requested, its live continuation.

    `successor_ceiling_commit` is IV-13's repair. Without it, a successor's
    `previous_ceiling_bytes` is checked against the *predecessor's copy* of that
    number, so once one link records a ceiling that is not the one in force, every
    later link copies the error forward and the suite stays green over it: the
    flow-speed receipt carried 115,000 / 128,000 / 130,000 B for `review`,
    `delivery` and `experience` while the ceilings at its own base commit were
    124,000 / 137,000 / 144,000 B. Given a commit, the successor is compared against
    the ceilings that commit's own fixture records, read through Git, which is the
    only source that cannot drift with the chain.
    """
    defects: list[str] = []
    for family, spec in budget.get("families", {}).items():
        key = keys.get(family)
        if key is None:
            defects.append(f"{family}: missing receipt-key declaration")
            continue
        record = spec.get(key)
        if not isinstance(record, dict):
            defects.append(f"{family}: missing {key}")
            continue
        previous = record.get("previous_measured_max_bytes")
        current = record.get("current_measured_max_bytes")
        delta = record.get("delta_bytes")
        previous_ceiling = record.get("previous_ceiling_bytes")
        components = record.get("component_deltas")
        if not all(
            type(value) is int for value in (previous, current, delta, previous_ceiling)
        ):
            defects.append(f"{family}: malformed measurement values")
            continue
        assert type(previous) is int
        assert type(current) is int
        assert type(delta) is int
        assert type(previous_ceiling) is int
        if not isinstance(components, dict) or any(
            not isinstance(name, str) or type(value) is not int
            for name, value in components.items()
        ):
            defects.append(f"{family}: malformed component arithmetic")
            continue
        if current - previous != delta:
            defects.append(f"{family}: transition does not equal delta")
        if sum(components.values()) != delta:
            defects.append(f"{family}: components do not sum to delta")
        # No ceiling is derived here. A ceiling is an ordinary pinned constant: it is
        # checked against the live measurement by `test_every_family_has_a_recorded_
        # ceiling` and `test_no_invocation_exceeds_its_family_ceiling`, and moving one
        # is an operator decision taken outside this test. Deriving the expected
        # ceiling from `current` made the only gate bounding per-invocation cost
        # unable to redden on growth, and its equality also forbade *lowering* a
        # ceiling.
        if require_live_maximum:
            if current != spec.get("measured_max_bytes"):
                defects.append(f"{family}: receipt does not reach recorded maximum")
            skill = spec.get("measured_max_skill")
            if not isinstance(skill, str) or current != invocation_bytes(skill):
                defects.append(f"{family}: receipt does not equal live maximum")
            if "previous_measured_max_skill" in record and (
                record.get("current_measured_max_skill") != skill
                or not isinstance(record.get("previous_measured_max_skill"), str)
                or record.get("previous_measured_max_skill") == skill
            ):
                defects.append(f"{family}: maximum handover fields are invalid")
        if successor_keys is not None:
            successor_key = successor_keys.get(family)
            successor = spec.get(successor_key) if successor_key else None
            if not isinstance(successor, dict):
                defects.append(f"{family}: missing successor receipt {successor_key}")
            elif successor.get("previous_measured_max_bytes") != current:
                defects.append(
                    f"{family}: successor receipt does not continue this receipt"
                )
            elif successor_ceiling_commit is None:
                if successor.get("previous_ceiling_bytes") != previous_ceiling:
                    defects.append(
                        f"{family}: successor receipt does not continue this receipt"
                    )
            else:
                in_force = fixture_ceilings_at_commit(successor_ceiling_commit).get(
                    family
                )
                if successor.get("previous_ceiling_bytes") != in_force:
                    defects.append(
                        f"{family}: successor records "
                        f"{successor.get('previous_ceiling_bytes')!r} as the ceiling "
                        f"before it, but the fixture at {successor_ceiling_commit[:7]} "
                        f"records {in_force!r}. Read the ceiling in force at the "
                        "receipt's own base commit, never the previous receipt's copy "
                        "of it"
                    )
    return defects


def retained_context_remeasurement_history_defects(
    budget: dict[str, Any],
    *,
    keys: dict[str, str],
    expected_history: dict[str, dict[str, Any]],
    label: str,
) -> list[str]:
    """Reject a self-consistent but rewritten immutable historical receipt."""
    defects: list[str] = []
    for family, expected in expected_history.items():
        actual = budget.get("families", {}).get(family, {}).get(keys[family])
        if actual != expected:
            defects.append(f"{family}: {label} receipt does not match retained history")
    return defects


def canonical_b5_no_trim_rationale(family: str, record: dict[str, Any]) -> str:
    """Render the closed no-trim explanation from a B5 receipt's measured facts."""
    previous = record["previous_measured_max_bytes"]
    current = record["current_measured_max_bytes"]
    delta = record["delta_bytes"]
    previous_ceiling = record["previous_ceiling_bytes"]
    components = record["component_deltas"]
    assert type(previous) is int
    assert type(current) is int
    assert type(delta) is int
    assert type(previous_ceiling) is int
    assert isinstance(components, dict)
    assert record["trim_action"] == "none"
    component_text = "; ".join(
        f"{component} {component_delta:+,} B"
        for component, component_delta in components.items()
    )
    # No ratchet tail: templating `current x 1.10 = ..., rounded up to ... B` onto every
    # future receipt is what made a raised ceiling look like arithmetic rather than a
    # decision. The rendered explanation carries the transition, the delta and the
    # components; the ceiling is a pinned constant recorded and argued elsewhere.
    return (
        f"{B5_CONTEXT_REMEASUREMENT_LABEL}: {family} {previous:,} -> "
        f"{current:,} B ({delta:+,} B); components: {component_text}; "
        "trim_action: none; no unperformed trim is claimed; mandatory reads remain "
        "measured."
    )


def b0_context_remeasurement_defects(budget: dict[str, Any]) -> list[str]:
    """Validate retained B0 arithmetic and its exact handoff to the B2 receipt."""
    return [
        *context_remeasurement_defects(
            budget,
            keys=B0_CONTEXT_REMEASUREMENT_KEYS,
            require_live_maximum=False,
            successor_keys=B2_CONTEXT_REMEASUREMENT_KEYS,
        ),
        *retained_context_remeasurement_history_defects(
            budget,
            keys=B0_CONTEXT_REMEASUREMENT_KEYS,
            expected_history=B0_CONTEXT_REMEASUREMENT_HISTORY,
            label="B0",
        ),
    ]


def b2_context_remeasurement_defects(budget: dict[str, Any]) -> list[str]:
    """Validate retained B2 arithmetic and its exact handoff to B5."""
    return [
        *context_remeasurement_defects(
            budget,
            keys=B2_CONTEXT_REMEASUREMENT_KEYS,
            require_live_maximum=False,
            successor_keys=B5_CONTEXT_REMEASUREMENT_KEYS,
        ),
        *retained_context_remeasurement_history_defects(
            budget,
            keys=B2_CONTEXT_REMEASUREMENT_KEYS,
            expected_history=B2_CONTEXT_REMEASUREMENT_HISTORY,
            label="B2",
        ),
    ]


def b5_context_remeasurement_defects(budget: dict[str, Any]) -> list[str]:
    """Validate B5's exact receipt and its handoff to the live cutover receipt.

    B5 stopped being the live receipt when the cutover measured a fall against it.
    Its numbers are a dated measurement, so they are pinned here rather than moved:
    rewriting them to today's bytes would have destroyed the only record of the rise
    this round reversed.
    """
    defects = context_remeasurement_defects(
        budget,
        keys=B5_CONTEXT_REMEASUREMENT_KEYS,
        require_live_maximum=False,
        successor_keys=CUTOVER_CONTEXT_REMEASUREMENT_KEYS,
    )
    for family, expected in B5_CONTEXT_REMEASUREMENT_HISTORY.items():
        actual = (
            budget.get("families", {})
            .get(family, {})
            .get(B5_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        if actual != expected:
            defects.append(f"{family}: B5 receipt does not match measured components")
    return defects


def canonical_cutover_rationale(family: str, record: dict[str, Any]) -> str:
    """Render the cutover explanation from its own measured facts.

    One arm, not two: B5 needed a canonical/free-text split because three of its five
    families were breached and two were not. Every cutover row states the same four
    things, so a single renderer covers all five and there is no family for which the
    prose is unchecked freeform.
    """
    previous = record["previous_measured_max_bytes"]
    current = record["current_measured_max_bytes"]
    delta = record["delta_bytes"]
    components = record["component_deltas"]
    trim_action = record["trim_action"]
    assert type(previous) is int
    assert type(current) is int
    assert type(delta) is int
    assert isinstance(components, dict)
    assert isinstance(trim_action, str)
    component_text = (
        "; ".join(
            f"{component} {component_delta:+,} B"
            for component, component_delta in components.items()
        )
        or "none"
    )
    # No ceiling appears in this rendering, in either direction. A ceiling is a pinned
    # constant argued in the round that moves it; templating one here is what let a
    # raised ceiling read as arithmetic.
    return (
        f"{CUTOVER_CONTEXT_REMEASUREMENT_LABEL}: {family} {previous:,} -> "
        f"{current:,} B ({delta:+,} B); components: {component_text}; "
        f"trim_action: {trim_action}; no unperformed trim is claimed; mandatory reads "
        "remain measured."
    )


def canonical_green_control_rationale(family: str, record: dict[str, Any]) -> str:
    """Render the green-control explanation from its own measured facts.

    Deliberately the same four things in the same order as the cutover rendering: a
    reader comparing two consecutive receipts should be reading one sentence shape,
    and a family that measured no movement says so with `+0 B` and `none` rather than
    being omitted, because an omitted family and an unmeasured one read identically.
    """
    previous = record["previous_measured_max_bytes"]
    current = record["current_measured_max_bytes"]
    delta = record["delta_bytes"]
    components = record["component_deltas"]
    trim_action = record["trim_action"]
    assert type(previous) is int
    assert type(current) is int
    assert type(delta) is int
    assert isinstance(components, dict)
    assert isinstance(trim_action, str)
    component_text = (
        "; ".join(
            f"{component} {component_delta:+,} B"
            for component, component_delta in components.items()
        )
        or "none"
    )
    return (
        f"{GREEN_CONTROL_CONTEXT_REMEASUREMENT_LABEL}: {family} {previous:,} -> "
        f"{current:,} B ({delta:+,} B); components: {component_text}; "
        f"trim_action: {trim_action}; no unperformed trim is claimed; mandatory reads "
        "remain measured."
    )


def cutover_context_remeasurement_defects(budget: dict[str, Any]) -> list[str]:
    """Validate the retained cutover receipt and its handoff to the live successor."""
    defects = context_remeasurement_defects(
        budget,
        keys=CUTOVER_CONTEXT_REMEASUREMENT_KEYS,
        require_live_maximum=False,
        successor_keys=GREEN_CONTROL_CONTEXT_REMEASUREMENT_KEYS,
    )
    for family, expected in CUTOVER_CONTEXT_REMEASUREMENT_HISTORY.items():
        actual = (
            budget.get("families", {})
            .get(family, {})
            .get(CUTOVER_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        if actual != expected:
            defects.append(
                f"{family}: cutover receipt does not match measured components"
            )
    return defects


def cutover_context_remeasurement_rationale_defects(
    budget: dict[str, Any],
) -> list[str]:
    """Keep the human cutover explanation generated by its structured measurement."""
    defects: list[str] = []
    for family in CUTOVER_CONTEXT_REMEASUREMENT_HISTORY:
        record = (
            budget.get("families", {})
            .get(family, {})
            .get(CUTOVER_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        rationale = (
            budget.get("families", {})
            .get(family, {})
            .get("cutover_remeasurement_rationale")
        )
        if not isinstance(rationale, str):
            defects.append(f"{family}: missing cutover rationale")
            continue
        if not isinstance(record, dict):
            defects.append(f"{family}: missing cutover receipt")
            continue
        canonical_values = (
            record.get("previous_measured_max_bytes"),
            record.get("current_measured_max_bytes"),
            record.get("delta_bytes"),
            record.get("previous_ceiling_bytes"),
        )
        components = record.get("component_deltas")
        if (
            not isinstance(record.get("trim_action"), str)
            or not all(type(value) is int for value in canonical_values)
            or not isinstance(components, dict)
            or any(type(value) is not int for value in components.values())
        ):
            defects.append(f"{family}: malformed cutover receipt")
            continue
        if rationale != canonical_cutover_rationale(family, record):
            defects.append(f"{family}: cutover rationale is not its canonical receipt")
    return defects


def green_control_context_remeasurement_defects(budget: dict[str, Any]) -> list[str]:
    """Validate retained green-control history and the current live receipt."""
    defects = context_remeasurement_defects(
        budget,
        keys=GREEN_CONTROL_CONTEXT_REMEASUREMENT_KEYS,
        require_live_maximum=False,
    )
    defects.extend(
        retained_context_remeasurement_history_defects(
            budget,
            keys=GREEN_CONTROL_CONTEXT_REMEASUREMENT_KEYS,
            expected_history=GREEN_CONTROL_CONTEXT_REMEASUREMENT_HISTORY,
            label="green-control",
        )
    )
    for family in GREEN_CONTROL_CONTEXT_REMEASUREMENT_HISTORY:
        record = (
            budget.get("families", {})
            .get(family, {})
            .get(GREEN_CONTROL_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        rationale = (
            budget.get("families", {})
            .get(family, {})
            .get("green_control_remeasurement_rationale")
        )
        if not isinstance(rationale, str):
            defects.append(f"{family}: missing green-control rationale")
            continue
        if not isinstance(record, dict):
            defects.append(f"{family}: missing green-control receipt")
            continue
        if rationale != canonical_green_control_rationale(family, record):
            defects.append(
                f"{family}: green-control rationale is not its canonical receipt"
            )
    defects.extend(
        context_remeasurement_defects(
            budget,
            keys=PIECE1_CONTEXT_REMEASUREMENT_KEYS,
            require_live_maximum=False,
        )
    )
    defects.extend(
        retained_context_remeasurement_history_defects(
            budget,
            keys=PIECE1_CONTEXT_REMEASUREMENT_KEYS,
            expected_history=PIECE1_CONTEXT_REMEASUREMENT_HISTORY,
            label="piece1",
        )
    )
    for family in PIECE1_CONTEXT_REMEASUREMENT_HISTORY:
        record = (
            budget.get("families", {})
            .get(family, {})
            .get(PIECE1_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        rationale = (
            budget.get("families", {})
            .get(family, {})
            .get("piece1_admission_effort_remeasurement_rationale")
        )
        if not isinstance(rationale, str):
            defects.append(f"{family}: missing piece1 rationale")
        elif not isinstance(record, dict):
            defects.append(f"{family}: missing piece1 receipt")
        elif rationale != canonical_piece1_context_rationale(family, record):
            defects.append(f"{family}: piece1 rationale is not its canonical receipt")
    defects.extend(
        context_remeasurement_defects(
            budget,
            keys=CONTINUATION_CONTEXT_REMEASUREMENT_KEYS,
            require_live_maximum=False,
            successor_keys=IV_ROUND2_CONTEXT_REMEASUREMENT_KEYS,
        )
    )
    defects.extend(
        retained_context_remeasurement_history_defects(
            budget,
            keys=CONTINUATION_CONTEXT_REMEASUREMENT_KEYS,
            expected_history=CONTINUATION_CONTEXT_REMEASUREMENT_HISTORY,
            label="continuation",
        )
    )
    for family in CONTINUATION_CONTEXT_REMEASUREMENT_HISTORY:
        record = (
            budget.get("families", {})
            .get(family, {})
            .get(CONTINUATION_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        rationale = (
            budget.get("families", {})
            .get(family, {})
            .get("continuation_remeasurement_rationale")
        )
        if not isinstance(rationale, str):
            defects.append(f"{family}: missing continuation rationale")
        elif not isinstance(record, dict):
            defects.append(f"{family}: missing continuation receipt")
        elif rationale != canonical_continuation_context_rationale(family, record):
            defects.append(
                f"{family}: continuation rationale is not its canonical receipt"
            )
    defects.extend(
        context_remeasurement_defects(
            budget,
            keys=IV_ROUND2_CONTEXT_REMEASUREMENT_KEYS,
            require_live_maximum=False,
            successor_keys=V4_CONTRACTS_CONTEXT_REMEASUREMENT_KEYS,
        )
    )
    defects.extend(
        retained_context_remeasurement_history_defects(
            budget,
            keys=IV_ROUND2_CONTEXT_REMEASUREMENT_KEYS,
            expected_history=IV_ROUND2_CONTEXT_REMEASUREMENT_HISTORY,
            label="IV round-2",
        )
    )
    for family in IV_ROUND2_CONTEXT_REMEASUREMENT_HISTORY:
        record = (
            budget.get("families", {})
            .get(family, {})
            .get(IV_ROUND2_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        rationale = (
            budget.get("families", {})
            .get(family, {})
            .get("iv_round_2_remeasurement_rationale")
        )
        if not isinstance(rationale, str):
            defects.append(f"{family}: missing IV round-2 rationale")
        elif not isinstance(record, dict):
            defects.append(f"{family}: missing IV round-2 receipt")
        elif rationale != canonical_iv_round_2_context_rationale(family, record):
            defects.append(
                f"{family}: IV round-2 rationale is not its canonical receipt"
            )
    defects.extend(
        context_remeasurement_defects(
            budget,
            keys=V4_CONTRACTS_CONTEXT_REMEASUREMENT_KEYS,
            require_live_maximum=False,
            successor_keys=FLOW_SPEED_CONTEXT_REMEASUREMENT_KEYS,
            successor_ceiling_commit=FLOW_SPEED_CONTEXT_REMEASUREMENT_BASE_COMMIT,
        )
    )
    defects.extend(
        retained_context_remeasurement_history_defects(
            budget,
            keys=V4_CONTRACTS_CONTEXT_REMEASUREMENT_KEYS,
            expected_history=V4_CONTRACTS_CONTEXT_REMEASUREMENT_HISTORY,
            label="v4-contracts",
        )
    )
    for family in V4_CONTRACTS_CONTEXT_REMEASUREMENT_HISTORY:
        record = (
            budget.get("families", {})
            .get(family, {})
            .get(V4_CONTRACTS_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        rationale = (
            budget.get("families", {})
            .get(family, {})
            .get("v4_contracts_remeasurement_rationale")
        )
        if not isinstance(rationale, str):
            defects.append(f"{family}: missing v4-contracts rationale")
        elif not isinstance(record, dict):
            defects.append(f"{family}: missing v4-contracts receipt")
        elif rationale != canonical_v4_contracts_context_rationale(family, record):
            defects.append(
                f"{family}: v4-contracts rationale is not its canonical receipt"
            )
    defects.extend(
        context_remeasurement_defects(
            budget,
            keys=FLOW_SPEED_CONTEXT_REMEASUREMENT_KEYS,
            require_live_maximum=True,
        )
    )
    for family in FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY:
        record = (
            budget.get("families", {})
            .get(family, {})
            .get(FLOW_SPEED_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        rationale = (
            budget.get("families", {})
            .get(family, {})
            .get("flow_speed_remeasurement_rationale")
        )
        if not isinstance(rationale, str):
            defects.append(f"{family}: missing flow-speed rationale")
        elif not isinstance(record, dict):
            defects.append(f"{family}: missing flow-speed receipt")
        elif rationale != canonical_flow_speed_context_rationale(family, record):
            defects.append(
                f"{family}: flow-speed rationale is not its canonical receipt"
            )
    return defects


def b5_context_remeasurement_rationale_defects(budget: dict[str, Any]) -> list[str]:
    """Keep the human B5 explanation bound to its structured measurement."""
    defects: list[str] = []
    for family, record in B5_CONTEXT_REMEASUREMENT_HISTORY.items():
        actual_record = (
            budget.get("families", {})
            .get(family, {})
            .get(B5_CONTEXT_REMEASUREMENT_KEYS[family])
        )
        rationale = (
            budget.get("families", {})
            .get(family, {})
            .get("b5_node_gate_remeasurement_rationale")
        )
        if not isinstance(rationale, str):
            defects.append(f"{family}: missing B5 rationale")
            continue
        if family in B5_CANONICAL_NO_TRIM_FAMILIES:
            if not isinstance(actual_record, dict):
                defects.append(f"{family}: missing closed B5 trim receipt")
                continue
            canonical_values = (
                actual_record.get("previous_measured_max_bytes"),
                actual_record.get("current_measured_max_bytes"),
                actual_record.get("delta_bytes"),
                actual_record.get("previous_ceiling_bytes"),
            )
            components = actual_record.get("component_deltas")
            if (
                actual_record.get("trim_action") != "none"
                or not all(type(value) is int for value in canonical_values)
                or not isinstance(components, dict)
                or any(type(value) is not int for value in components.values())
            ):
                defects.append(f"{family}: malformed closed B5 trim receipt")
                continue
            if rationale != canonical_b5_no_trim_rationale(family, actual_record):
                defects.append(
                    f"{family}: B5 no-trim rationale is not its canonical receipt"
                )
            continue
        if B5_CONTEXT_REMEASUREMENT_LABEL not in rationale:
            defects.append(f"{family}: B5 rationale misses measured commit")
        transition = (
            f"{record['previous_measured_max_bytes']:,} -> "
            f"{record['current_measured_max_bytes']:,} B"
        )
        delta = f"{record['delta_bytes']:+,} B"
        if transition not in rationale:
            defects.append(f"{family}: B5 rationale misses {transition}")
        if delta not in rationale:
            defects.append(f"{family}: B5 rationale misses {delta}")
        for component, component_delta in record["component_deltas"].items():
            component_literal = f"{component_delta:+,} B"
            if (
                component
                == "the delivery maximum changing hands from impl-guide to impl-verify"
            ):
                component = "handover from impl-guide to impl-verify"
            component_and_delta = re.compile(
                rf"(?:{re.escape(component)}.{{0,96}}{re.escape(component_literal)}|"
                rf"{re.escape(component_literal)}.{{0,96}}{re.escape(component)})"
            )
            if not component_and_delta.search(rationale):
                defects.append(
                    f"{family}: B5 rationale misses {component} {component_literal}"
                )
        # Arm B keeps only the recorded history it actually reaches: every non-canonical
        # row (`design`, `memory`) is unbreached and says its ceiling stayed. The
        # deleted sibling branch demanded ratchet arithmetic of a future receipt, which
        # is the self-derivation this module no longer performs.
        previous_ceiling = record["previous_ceiling_bytes"]
        if f"{previous_ceiling:,} B ceiling stays" not in rationale:
            defects.append(f"{family}: B5 rationale misses unchanged ceiling")
    return defects


def _json_object_without_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Fail closed: JSON's last-key-wins behavior is not valid fixture metadata."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def load_fixture(name: str) -> dict[str, Any]:
    return json.loads(
        (FIXTURES / name).read_text(encoding="utf-8"),
        object_pairs_hook=_json_object_without_duplicate_keys,
    )


def skill_files() -> dict[str, Path]:
    return {path.parent.name: path for path in sorted(ROOT.glob("*/SKILL.md"))}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def frontmatter_description(text: str) -> str:
    """The `description:` value, folded block or single line."""
    if not text.startswith("---\n"):
        return ""
    front = text.split("---\n", 2)[1]
    lines = front.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if line.startswith("description:")), None
    )
    if start is None:
        return ""
    head = lines[start].split("description:", 1)[1].strip()
    collected = [] if head in {">", "|", ">-", "|-"} else [head]
    for line in lines[start + 1 :]:
        if re.match(r"^[A-Za-z_-]+:", line):
            break
        collected.append(line.strip())
    return " ".join(collected)


def tokens(text: str) -> set[str]:
    """Ranking tokens: short words carry no routing signal and are dropped."""
    return {
        token
        for token in WORD.findall(text.lower())
        if len(token) >= MINIMUM_TOKEN and not token.isdigit()
    }


def all_words(text: str) -> set[str]:
    """Every word, length included: the condition markers contain `if`."""
    return set(WORD.findall(text.lower()))


#: A path in a brief is an argument, not intent. Round 27's root migration took
#: `docs/audits/` out of six descriptions, which left `guides` at frequency 1 —
#: held only by `open-threads` — and a brief naming
#: `docs/impl-guides/checkout-impl-guide.md` then scored `open-threads` at 0.529
#: of the winner purely through that path, over the 0.5 claim threshold (`F-125`).
#: Routing reads what the operator wants done, so the path is removed before
#: tokenising; measured over the whole fixture this leaves `omissions` and
#: `false_claims` at 0 and moves `strongest_competitor_ratio` 0.529 -> 0.482.
PATH_RUN = re.compile(r"[\w.-]*/[\w./-]*")


def rank_skills(brief: str, corpus: dict[str, set[str]]) -> list[tuple[str, float]]:
    """Skills ranked by inverse-description-frequency overlap with the brief."""
    frequency: dict[str, int] = {}
    for words in corpus.values():
        for word in words:
            frequency[word] = frequency.get(word, 0) + 1
    brief_tokens = tokens(PATH_RUN.sub(" ", brief))
    scored = [
        (skill, sum(1.0 / frequency[word] for word in brief_tokens & words))
        for skill, words in corpus.items()
    ]
    scored.sort(key=lambda item: (-item[1], item[0]))
    return scored


def blocks(text: str) -> list[tuple[str, str, str]]:
    """(nearest heading, list lead-in, joined block) for every block of the body."""
    body = text.split("---\n", 2)[2] if text.startswith("---\n") else text
    collected: list[tuple[str, str, str]] = []
    heading = ""
    lead_in = ""
    current: list[str] = []

    def flush() -> None:
        nonlocal current
        if current:
            collected.append((heading, lead_in, " ".join(current)))
            current = []

    for raw in body.splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if line.startswith("#"):
            flush()
            heading, lead_in = line, ""
            continue
        if LIST_ITEM.match(line):
            if current and not LIST_ITEM.match(current[0]):
                joined = " ".join(current)
                if joined.endswith(":"):
                    lead_in = joined
            flush()
            current = [line]
            continue
        current.append(line)
    flush()
    return collected


def mandatory_references(text: str) -> set[str]:
    """Reference file names read on the non-conditional path (see module docstring).

    Emphasis is stripped per block, after the block/list segmentation above, so
    stripping can join sentences only inside one block and never merges list items.
    An imperative "Read X" sentence is judged on its own words alone — an
    instruction to read is mandatory regardless of heading context, unless the
    sentence itself is conditioned.
    """
    unconditional: set[str] = set()
    conditional: set[str] = set()
    for heading, lead_in, block in blocks(text):
        for sentence in re.split(r"(?<=[.!?])\s+", EMPHASIS.sub("", block)):
            names = set(REFERENCE.findall(sentence))
            if not names:
                continue
            if IMPERATIVE_READ.match(sentence.strip()) and not (
                all_words(sentence) & CONDITION_MARKERS
            ):
                unconditional |= names
                continue
            context = all_words(f"{heading} {lead_in} {sentence}")
            target = conditional if context & CONDITION_MARKERS else unconditional
            target |= names
    return unconditional


def invocation_files(skill: str) -> list[Path]:
    path = skill_files()[skill]
    files = [path]
    files.extend(
        REFERENCES / name
        for name in sorted(mandatory_references(read(path)))
        if (REFERENCES / name).is_file()
    )
    return files


def invocation_bytes(skill: str) -> int:
    return sum(len(path.read_bytes()) for path in invocation_files(skill))


def invocation_text(skill: str) -> str:
    return "\n".join(read(path) for path in invocation_files(skill))


def handoff_fields(text: str) -> set[str]:
    """The Handoff field names `text` defines, read exactly as `finding_guard` reads them.

    One home for the predicate, so the three assertions that differ only in WHICH text
    they are handed cannot drift apart in how they match. `HANDOFF_ITEM` comes from the
    guard rather than from a local pattern for the same reason: a field shape the guard
    would not parse must not count as a definition here either.
    """
    return {
        match.group(1)
        for line in text.splitlines()
        if (match := GUARD.HANDOFF_ITEM.match(line.strip()))
    }


def normalize_placeholders(line: str) -> str:
    """`### IMPL-{NR}: {Title}` and `CR-nn` become the concrete IDs a parser sees."""
    return re.sub(r"\b([A-Z]{2,8})-(?:nn|NN|\{[^}]*\})", r"\1-01", line)


def documented_shapes(text: str) -> list[str]:
    """Section and card headings a skill documents, placeholders resolved.

    Both shapes carry lifecycle identity: a `## ` heading opens a table the guard reads,
    and a `### IMPL-nn:` heading is what creates card identity in the first place.
    """
    seen: dict[str, None] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if HEADING.match(stripped) or CARD_SHAPE.match(stripped):
            seen.setdefault(normalize_placeholders(stripped), None)
    return list(seen)


def section(text: str, heading: str) -> list[str]:
    lines = text.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if line.strip() == heading.strip()), None
    )
    if start is None:
        return []
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].strip().startswith("## ")),
        len(lines),
    )
    return lines[start + 1 : end]


def documented_ids(text: str) -> list[str]:
    """Stable IDs a skill documents, with `nn` placeholders normalized to `01`."""
    found: dict[str, None] = {}
    for prefix, suffix in ID_TOKEN.findall(text):
        normalized = f"{prefix}-01" if suffix.lower() == "nn" else f"{prefix}-{suffix}"
        if GUARD.FINDING_ID.fullmatch(normalized) or GUARD.CARD_ID.fullmatch(
            normalized
        ):
            found.setdefault(normalized, None)
    return list(found)


def guard_outcome_vocabularies() -> dict[str, frozenset[str]]:
    """The guard's own allowed outcome sets, read from its source, never copied.

    `parse_artifact` calls `_parse_outcomes(lines, artifact, heading, allowed)` once per
    outcome table. Reading the two literals through the AST keeps this test honest: if the
    guard's vocabulary changes, the expectation changes with it instead of drifting.
    """
    tree = ast.parse(read(REFERENCES / "finding_guard.py"))
    found: dict[str, frozenset[str]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if getattr(node.func, "id", "") != "_parse_outcomes" or len(node.args) < 4:
            continue
        heading, allowed = node.args[2], node.args[3]
        if not isinstance(heading, ast.Constant) or not isinstance(allowed, ast.Set):
            continue
        found[str(heading.value)] = frozenset(
            str(element.value)
            for element in allowed.elts
            if isinstance(element, ast.Constant)
        )
    return found


OUTCOME_VOCABULARIES = guard_outcome_vocabularies()


def documented_outcomes(text: str, heading: str) -> set[str]:
    """Outcome words a skill documents under one lifecycle table heading.

    Two documented shapes carry the vocabulary: the example table rows (second cell of a
    row whose first cell is a card ref) and the `Allowed outcomes:` sentence that follows
    the table. Both are parsed, never assumed.
    """
    found: set[str] = set()
    for line in section(text, heading):
        stripped = line.strip()
        if stripped.startswith("|"):
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            if len(cells) >= 2 and GUARD.PLAIN_REF.search(cells[0]):
                found.add(cells[1].strip("` ").lower())
        if "allowed" in stripped.lower() and "outcome" in stripped.lower():
            found.update(
                value.strip().lower() for value in BACKTICKED.findall(stripped)
            )
    return found


class RoutingTests(unittest.TestCase):
    """Property 1 — omission and false positives over the installed descriptions."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = load_fixture("routing-briefs.json")
        cls.corpus = {
            skill: tokens(frontmatter_description(read(path)))
            for skill, path in skill_files().items()
        }

    def test_every_description_yields_a_usable_token_set(self) -> None:
        for skill, words in self.corpus.items():
            with self.subTest(skill=skill):
                self.assertGreater(len(words), 10, f"{skill} description is too thin")

    def test_raw_duplicate_language_key_is_rejected_before_routing(self) -> None:
        """A later duplicate must not silently overwrite a brief's declared language."""
        duplicate_language = '{"brief":"test","language":"en","language":"pl"}'
        with self.assertRaisesRegex(ValueError, r"duplicate JSON key 'language'"):
            json.loads(
                duplicate_language,
                object_pairs_hook=_json_object_without_duplicate_keys,
            )

    def test_recorded_routing_measurement_equals_the_live_corpus(self) -> None:
        """The fixture's headline is evidence, not an unchecked historical caption."""
        briefs = self.fixture["briefs"]
        threshold = self.fixture["claim_threshold"]
        omissions = 0
        false_claims = 0
        strongest_competitor = 0.0
        for case in briefs:
            ranking = rank_skills(case["brief"], self.corpus)
            winner, top_score = ranking[0]
            known_limit = case.get("known_limit")
            if not known_limit and (winner not in case["expected"] or top_score <= 0):
                omissions += 1
            allowed = set(case["expected"]) | set(case.get("allowances", {}))
            if known_limit:
                allowed.add(known_limit["measured_winner"])
            for skill, score in ranking:
                if skill in allowed:
                    continue
                ratio = score / top_score if top_score else 0.0
                strongest_competitor = max(strongest_competitor, ratio)
                if ratio >= threshold:
                    false_claims += 1

        language_counts = {
            language: sum(case["language"] == language for case in briefs)
            for language in ("en", "pl")
        }
        live = {
            "briefs": len(briefs),
            "single_owner_briefs": sum(len(case["expected"]) == 1 for case in briefs),
            "polish_briefs": language_counts["pl"],
            "language_counts": language_counts,
            "paraphrase_briefs": sum(bool(case.get("paraphrase")) for case in briefs),
            "known_limits": sum(bool(case.get("known_limit")) for case in briefs),
            "omissions": omissions,
            "false_claims": false_claims,
            "strongest_competitor_ratio": round(strongest_competitor, 3),
        }
        recorded = self.fixture["measured"]
        self.assertEqual(
            live,
            {key: recorded[key] for key in live},
            "routing-briefs.json's recorded measurement is stale",
        )

    def test_every_brief_declares_one_supported_language(self) -> None:
        language_rule = self.fixture["language_rule"].casefold()
        self.assertIn("only language classifier", language_rule)
        self.assertIn("non-ascii", language_rule)
        self.assertIn("punctuation", language_rule)
        self.assertIn("never infer", language_rule)
        languages = {case.get("language") for case in self.fixture["briefs"]}
        self.assertEqual(languages, {"en", "pl"})
        self.assertTrue(
            all(case.get("language") in {"en", "pl"} for case in self.fixture["briefs"])
        )

    def test_typographic_punctuation_does_not_classify_a_brief_language(
        self,
    ) -> None:
        punctuation_cases = [
            case for case in self.fixture["briefs"] if "—" in case["brief"]
        ]
        by_language = {
            language: [
                case for case in punctuation_cases if case["language"] == language
            ]
            for language in ("en", "pl")
        }
        self.assertTrue(
            by_language["en"],
            "the corpus needs an English em-dash counterexample",
        )
        self.assertTrue(
            by_language["pl"],
            "the corpus needs a Polish em-dash counterexample",
        )
        self.assertEqual(
            {case["language"] for case in punctuation_cases},
            {"en", "pl"},
            "typographic punctuation must not override explicit language metadata",
        )

    def test_ascii_polish_brief_keeps_its_explicit_language_identity(self) -> None:
        """LCR-10: lack of diacritics is not evidence that a Polish brief is English.

        The original pairing (an ascii-stripped design-prototype brief beside its
        diacritics-carrying twin) left with the `design` family (E-05); this ascii-only
        Polish brief is the corpus's other surviving example of the same property.
        """
        brief = "Na jakim etapie jest plan i ile kart jest zrobione"
        matching = [case for case in self.fixture["briefs"] if case["brief"] == brief]
        self.assertEqual(len(matching), 1)
        self.assertEqual(matching[0]["language"], "pl")

    def test_expected_owner_wins_every_brief(self) -> None:
        """Omission must be zero: the declared owner ranks first on its own brief.

        A brief carrying `known_limit` is the deliberate exception: a paraphrase built to
        avoid the expected owner's own description vocabulary, honestly measured to lose
        the ranking outright. That is a real finding about the description's routing
        evidence (CR-38), not a suite defect, so it is excluded from the miss count here
        and checked instead by `test_known_limit_briefs_stay_accurately_measured`, which
        fails the moment the recorded loser quietly stops matching live measurement.
        """
        misses = []
        for case in self.fixture["briefs"]:
            if case.get("known_limit"):
                continue
            ranking = rank_skills(case["brief"], self.corpus)
            winner, score = ranking[0]
            if winner not in case["expected"] or score <= 0:
                misses.append((case["brief"], case["expected"], ranking[:3]))
        self.assertEqual(misses, [], f"routing omissions: {misses}")

    def test_known_limit_briefs_stay_accurately_measured(self) -> None:
        """A `known_limit` is a recorded, honest routing failure (CR-38's
        anti-self-confirmation case), not a silent exemption. The winner and the
        expected owner's own ratio to it are re-measured on every run, so an
        improvement or a further regression cannot drift silently under an
        unreviewed label — and the reason it is tolerated must actually be written
        down, the same rule an `allowances` entry already carries.
        """
        for case in self.fixture["briefs"]:
            known_limit = case.get("known_limit")
            if not known_limit:
                continue
            with self.subTest(brief=case["brief"]):
                self.assertTrue(
                    str(known_limit.get("reason", "")).strip(),
                    f"known_limit on {case['brief']!r} carries no reason",
                )
                ranking = rank_skills(case["brief"], self.corpus)
                winner, top_score = ranking[0]
                self.assertEqual(
                    winner,
                    known_limit["measured_winner"],
                    "known_limit's recorded winner is stale for "
                    f"{case['brief']!r} — re-measure, and if the expected owner "
                    "now wins, promote this brief out of known_limit entirely "
                    "rather than editing the record to match",
                )
                expected_score = max(
                    (score for skill, score in ranking if skill in case["expected"]),
                    default=0.0,
                )
                ratio = round(expected_score / top_score, 3) if top_score else 0.0
                self.assertEqual(
                    ratio,
                    known_limit["measured_expected_ratio"],
                    f"known_limit's recorded expected-owner ratio is stale for "
                    f"{case['brief']!r}: measured {ratio}, recorded "
                    f"{known_limit['measured_expected_ratio']}",
                )

    def test_every_family_has_a_paraphrase_brief(self) -> None:
        """CR-38: at least one brief per family must be deliberately built to avoid
        the expected owner's own description vocabulary, so the suite tests
        robustness to real phrasing, not just description separability."""
        families = load_fixture("families.json")["families"]
        paraphrased = {
            case["family"] for case in self.fixture["briefs"] if case.get("paraphrase")
        }
        self.assertEqual(
            paraphrased,
            set(families),
            "every family needs at least one brief documented as a paraphrase",
        )

    def test_the_escalation_trigger_is_a_concrete_condition(self) -> None:
        """CR-38 names a missing decision record: when does this deterministic
        matcher stop being sufficient evidence for a model-in-the-loop golden
        set? The written condition must be concrete, not an intention — this
        guards against a placeholder or a hedge word quietly replacing it."""
        trigger = load_fixture("families.json").get("routing_escalation_trigger", "")
        self.assertIsInstance(trigger, str)
        self.assertGreater(
            len(trigger),
            80,
            "routing_escalation_trigger reads like a placeholder, not a condition",
        )
        lowered = trigger.lower()
        for hedge in (
            "when needed",
            "if necessary",
            "as appropriate",
            "tbd",
            "eventually",
        ):
            self.assertNotIn(
                hedge,
                lowered,
                f"routing_escalation_trigger hedges with {hedge!r} instead of "
                "naming a condition",
            )
        self.assertIn(
            "known_limit",
            trigger,
            "routing_escalation_trigger names no checkable mechanism to ground it",
        )

    def test_no_skill_outside_the_expected_set_claims_any_brief(self) -> None:
        """False positives, swept over every skill the brief does not declare.

        A curated forbidden list only catches competitors someone predicted: the
        measured failure was brain-memory claiming the full-code-review brief at
        0.55 through accidental token overlap while the curated suite stayed
        green. The sweep therefore runs over ALL installed skills. An acceptable
        secondary match is a per-brief, named allowance carrying a reason — never
        a global tolerance, which would recreate the curated-list gap.

        A `known_limit` brief's recorded winner is folded into the allowed set the
        same way, for the same reason: it already carries its own non-empty
        reason (asserted in `test_known_limit_briefs_stay_accurately_measured`),
        so this test does not also require a duplicate `allowances` entry for it.
        """
        threshold = self.fixture["claim_threshold"]
        claims = []
        observed_ratio = 0.0
        for case in self.fixture["briefs"]:
            allowances = case.get("allowances", {})
            for skill, reason in allowances.items():
                self.assertIn(
                    skill, self.corpus, f"allowance for unknown skill {skill}"
                )
                self.assertTrue(
                    str(reason).strip(),
                    f"allowance for {skill} on {case['brief']!r} carries no reason",
                )
            known_limit = case.get("known_limit")
            known_winner = {known_limit["measured_winner"]} if known_limit else set()
            allowed = set(case["expected"]) | set(allowances) | known_winner
            ranking = rank_skills(case["brief"], self.corpus)
            top = ranking[0][1]
            for skill, score in ranking:
                if skill in allowed:
                    continue
                ratio = score / top if top else 0.0
                observed_ratio = max(observed_ratio, ratio)
                if ratio >= threshold:
                    claims.append((case["brief"], skill, round(ratio, 3)))
        self.assertEqual(
            claims,
            [],
            f"claims by skills outside expected+allowances: {claims}; strongest "
            f"competitor ratio {observed_ratio:.3f} against a claim threshold of "
            f"{threshold}",
        )

    def test_every_family_has_a_polish_brief(self) -> None:
        """The operator works in Polish daily; each family routes at least one
        Polish brief to its expected owner, so bilingual trigger coverage cannot
        silently regress to English-only."""
        families = load_fixture("families.json")["families"]
        polish = {
            case["family"]
            for case in self.fixture["briefs"]
            if case["language"] == "pl"
        }
        self.assertEqual(
            polish,
            set(families),
            "every family needs at least one brief explicitly labelled pl",
        )

    def test_every_family_and_every_installed_skill_is_accounted_for(self) -> None:
        families = load_fixture("families.json")
        declared = {
            skill
            for family in families["families"].values()
            for skill in family["skills"]
        } | set(families["unassigned"])
        self.assertEqual(
            declared,
            set(skill_files()),
            "every installed skill must be declared in a family or explicitly unassigned",
        )
        covered = {case["family"] for case in self.fixture["briefs"]}
        self.assertEqual(
            covered,
            set(families["families"]),
            "every family needs at least one routing brief",
        )

    def test_every_declared_skill_is_the_expected_winner_of_some_brief(self) -> None:
        """CR-32: `test_every_family_and_every_installed_skill_is_accounted_for`
        above requires every *family* to own a brief, not every *skill* in it — a
        gap invisible to that sweep, since a family can pass with only one of its
        five members ever named `expected`. `merge-reviews` and `open-threads` were
        exactly that: full `review`-family members, declared `evidence_skills`, and
        never once the expected owner of anything, so their descriptions could
        collapse to nonsense with the suite green. A `routing_gaps` entry is the
        family's own escape hatch for a member that is legitimately never routed to
        directly — distinct from `gaps` (which excuses a member from the lifecycle
        evidence sweep, a different obligation) and from `evidence_skills` (whose
        membership this predicate does not consult at all).
        """
        families = load_fixture("families.json")["families"]
        declared = {skill for family in families.values() for skill in family["skills"]}
        owned = {skill for case in self.fixture["briefs"] for skill in case["expected"]}
        routing_gaps = {
            skill for family in families.values() for skill in family["routing_gaps"]
        }
        unrouted = declared - owned - routing_gaps
        self.assertEqual(
            unrouted,
            set(),
            f"declared skills that never win any brief and carry no routing_gaps "
            f"reason: {sorted(unrouted)}",
        )


class RequiredEvidenceTests(unittest.TestCase):
    """Property 2 — the evidence the lifecycle requires, parsed out of the skills."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.families = load_fixture("families.json")["families"]
        cls.directory = tempfile.TemporaryDirectory()
        cls.probe_root = Path(cls.directory.name)
        (cls.probe_root / "docs" / "audits").mkdir(parents=True)
        cls.probes: dict[tuple[str, str], bool] = {}

    @classmethod
    def tearDownClass(cls) -> None:
        cls.directory.cleanup()

    def evidence_skills(self) -> list[tuple[str, str]]:
        return [
            (family, skill)
            for family, spec in self.families.items()
            for skill in spec["evidence_skills"]
        ]

    def guard_registers(self, shape: str, identifier: str) -> bool:
        """True when the guard turns the documented shape into a lifecycle row.

        A `## ` heading is probed with the two documented first-cell forms — a bare ID and
        an exact `path#ID` ref — and, for an outcome table, an outcome the guard allows. A
        `### ` heading is probed on its own, because a card heading creates card identity
        by itself; that is also why a colon-free per-card heading correctly fails to.
        """
        key = (shape, identifier)
        if key in self.probes:
            return self.probes[key]
        if shape.startswith("###"):
            documents = [f"# Probe\n\n{shape}\n"]
        else:
            outcomes = OUTCOME_VOCABULARIES.get(shape)
            second = sorted(outcomes)[0] if outcomes else "note"
            documents = [
                f"# Probe\n\n{shape}\n| A | B | C |\n|---|---|---|\n{row}\n"
                for row in (
                    f"| {identifier} | {second} | evidence |",
                    f"| `docs/audits/probe.md#{identifier}` | {second} | evidence |",
                )
            ]
        path = self.probe_root / "docs" / "audits" / "probe.md"
        registered = False
        for document in documents:
            path.write_text(document, encoding="utf-8")
            artifact = GUARD.parse_artifact(self.probe_root, path)
            registered = registered or bool(
                artifact.findings
                or artifact.projections
                or artifact.results
                or artifact.verifications
                or artifact.cards
            )
        self.probes[key] = registered
        return registered

    def test_every_skill_outside_the_evidence_set_declares_its_gap(self) -> None:
        """A family member with no evidence case must say why, in the fixture."""
        for family, spec in self.families.items():
            for skill in spec["skills"]:
                if skill in spec["evidence_skills"]:
                    continue
                with self.subTest(family=family, skill=skill):
                    self.assertTrue(
                        spec["gaps"].get(skill, "").strip(),
                        f"{skill} is not evidence-checked and states no reason",
                    )

    def test_each_family_documents_rows_the_guard_registers(self) -> None:
        """A skill's own ID vocabulary must be one the lifecycle parser actually reads."""
        for family, skill in self.evidence_skills():
            with self.subTest(family=family, skill=skill):
                text = read(skill_files()[skill])
                identifiers = documented_ids(text)
                self.assertTrue(identifiers, f"{skill} documents no stable ID")
                hits = [
                    (shape, identifier)
                    for shape in documented_shapes(text)
                    for identifier in identifiers
                    if self.guard_registers(shape, identifier)
                ]
                self.assertTrue(
                    hits,
                    f"{skill} documents no lifecycle row the guard registers; "
                    f"IDs {identifiers}",
                )

    def test_each_family_carries_the_five_field_handoff(self) -> None:
        """Half one, unchanged: the contract must be *reachable* on the mandatory path.

        Kept exactly as written, and kept deliberately weak — reaching the definition is a
        real obligation, and a skill that reaches it nowhere is broken. What this half
        cannot see is where it was reached from; that is the next two tests.
        """
        for family, skill in self.evidence_skills():
            with self.subTest(family=family, skill=skill):
                self.assertEqual(
                    handoff_fields(invocation_text(skill)),
                    GUARD.HANDOFF_FIELDS,
                    f"{skill} reaches no complete Handoff definition on its mandatory path",
                )

    def test_each_family_carries_the_five_field_handoff_in_its_own_file(self) -> None:
        """v12 CR-15 — half two: the skill's OWN `SKILL.md`, references excluded.

        The test above reads `invocation_text` — the skill plus every mandatory reference —
        and `references/review-lifecycle.md` sits on all fourteen evidence skills' paths and
        quotes the five-field block inside a fence. Eight skills passed it on that quoted
        example, the exact text `finding_guard` ignores, while their own documented report
        template carried nothing; the test could not fail for v12 CR-05 and its message
        ("reaches no complete Handoff definition") stayed literally true throughout.

        Narrowing the input is what moves the failure mode: a skill that documents no
        Handoff of its own now fails here regardless of what its references say, so the
        ambiguous case ("something on the path mentions one") resolves toward *missing*.
        Fences are NOT stripped here — every one of these skills carries its block inside
        its own documented template fence, which is the text an agent copies. The
        fence-aware half of the rule lives where it can discriminate: `DocumentedReport
        TemplateTests.test_every_documented_report_template_carries_its_own_handoff`
        strips nested fences inside the extracted template.
        """
        for family, skill in self.evidence_skills():
            with self.subTest(family=family, skill=skill):
                fields = handoff_fields(read(skill_files()[skill]))
                self.assertEqual(
                    fields,
                    GUARD.HANDOFF_FIELDS,
                    f"{skill}/SKILL.md itself defines {sorted(fields)} of the five "
                    "Handoff fields. Reaching the definition through a shared reference "
                    "does not put it in the artifact this skill emits: a report written "
                    "from a template with no Handoff is inactive, so its findings never "
                    "enter the graph and `check` exits 0",
                )

    def test_the_own_file_handoff_check_is_not_the_mandatory_path_check(self) -> None:
        """Non-vacuity for the split above — probed, not assumed.

        Delete every Handoff field line from a skill's own text and re-run both predicates
        over the same corpus: the own-file predicate fails, and the mandatory-path
        predicate still passes, because the shared reference supplies a complete block by
        itself. That difference *is* CR-15, measured rather than described, and it is what
        makes the new assertion capable of failing where the old one could not.

        If this ever fails because `references/review-lifecycle.md` stopped carrying the
        quoted block, the mandatory-path test has become meaningful again — re-read CR-15
        before relaxing anything here, because the two halves would then be measuring the
        same thing for a different reason.
        """
        for family, skill in self.evidence_skills():
            with self.subTest(family=family, skill=skill):
                own = read(skill_files()[skill])
                stripped = "\n".join(
                    line
                    for line in own.splitlines()
                    if not GUARD.HANDOFF_ITEM.match(line.strip())
                )
                references = "\n".join(
                    read(path)
                    for path in invocation_files(skill)
                    if path.name != "SKILL.md"
                )
                self.assertNotEqual(
                    handoff_fields(stripped),
                    GUARD.HANDOFF_FIELDS,
                    f"stripping the Handoff lines out of {skill}/SKILL.md left a "
                    "complete definition behind; the strip is not measuring the block",
                )
                self.assertEqual(
                    handoff_fields(f"{stripped}\n{references}"),
                    GUARD.HANDOFF_FIELDS,
                    f"{skill} with no Handoff of its own no longer satisfies the "
                    "mandatory-path test; that test may have stopped being the weaker "
                    "half, so re-derive the split instead of deleting this probe",
                )

    def test_documented_outcomes_stay_inside_the_guard_vocabulary(self) -> None:
        self.assertEqual(
            len(OUTCOME_VOCABULARIES),
            2,
            "expected the guard to define exactly two outcome tables; re-read it",
        )
        for _, skill in self.evidence_skills():
            for heading, allowed in OUTCOME_VOCABULARIES.items():
                documented = documented_outcomes(invocation_text(skill), heading)
                with self.subTest(skill=skill, heading=heading):
                    self.assertLessEqual(
                        documented,
                        set(allowed),
                        f"{skill} documents an outcome the guard rejects under {heading}",
                    )

    def test_the_delivery_family_documents_the_whole_outcome_vocabulary(self) -> None:
        """Every allowed outcome must be reachable from the delivery family's context."""
        delivery = self.families["delivery"]["evidence_skills"]
        for heading, allowed in OUTCOME_VOCABULARIES.items():
            documented: set[str] = set()
            for skill in delivery:
                documented |= documented_outcomes(invocation_text(skill), heading)
            with self.subTest(heading=heading):
                self.assertEqual(documented, set(allowed))


APPEND_VERB = re.compile(r"\b(?:append|appends|appending|add|adds|adding)\b", re.I)
HANDOFF_WORD = re.compile(r"\bHandoff\b")
# Populating the Scope field of a Handoff the template already shows is the correct
# instruction and every review skill carries it; adding the block itself is the defect.
HANDOFF_SCOPE = re.compile(r"\bHandoff\s+Scope\b")


def appended_handoff_instructions(text: str) -> list[str]:
    """Sentences telling an author to append a `## Handoff` to a report.

    Judged per sentence, so a paragraph that happens to contain both words in unrelated
    clauses does not match, and `Handoff Scope` is excluded outright: "put every ID in
    Handoff Scope" fills a field the template already documents, which is the instruction
    that should stay.
    """
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+|\n", text)
        if APPEND_VERB.search(sentence)
        and HANDOFF_WORD.search(sentence)
        and not HANDOFF_SCOPE.search(sentence)
    ]


class HandoffInstructionHomeTests(unittest.TestCase):
    """v12 CR-05's other half: one home for the Handoff, so the two cannot drift.

    `latest-changes-review` was the measured case. Its template omitted the block and
    Step 6 compensated in prose — "Append the five-field Handoff" — which reads as a
    complete instruction and is one edit away from being the only one. The lifecycle
    judges the artifact, not the procedure that produced it, so a template that omits the
    block emits an inactive report however carefully the surrounding prose describes it.
    With the block now IN every emitter's template, a surviving "append it" instruction is
    a second source of truth for the same bytes: the ambiguity resolves toward the
    template, and the prose points at it instead of restating it.
    """

    def test_no_emitter_instructs_appending_a_handoff_its_template_shows(self) -> None:
        emitters = sorted(findings_emitters(skill_texts()))
        self.assertGreaterEqual(
            len(emitters),
            10,
            "the emitting set shrank; a sweep with fewer subjects than CR-05 measured "
            "is a parser that stopped matching, not a corpus that got smaller",
        )
        for skill in emitters:
            with self.subTest(skill=skill):
                found = appended_handoff_instructions(read(skill_files()[skill]))
                self.assertEqual(
                    found,
                    [],
                    f"{skill}/SKILL.md tells the author to append a Handoff: {found}. "
                    "Its documented template already carries one, so this is a second "
                    "home for the same block — point at the template instead",
                )


CLAUDE_CONTEXT = ROOT / "CLAUDE.md"
CONTEXT_BUDGET_GOTCHA_MARKER = (
    "**A mandatory-path file's binding context-budget family is live-derived.**"
)


def _context_budget_gotcha_bullet(text: str) -> str:
    """Return the one CLAUDE.md bullet that owns live binding-family derivation."""
    if text.count(CONTEXT_BUDGET_GOTCHA_MARKER) != 1:
        raise AssertionError(
            "CLAUDE.md must carry exactly one live-derived context-budget gotcha"
        )
    marker = text.index(CONTEXT_BUDGET_GOTCHA_MARKER)
    start = text.rfind("\n- ", 0, marker)
    end = text.find("\n- ", marker)
    if start < 0:
        raise AssertionError("context-budget gotcha is no longer a list item")
    if end < 0:
        end = len(text)
    return text[start + 1 : end]


def context_budget_binding_candidates(target: Path) -> list[tuple[int, str]]:
    """Live (headroom, family) pairs for every family whose invocation reaches target."""
    target = target.resolve()
    families = load_fixture("families.json")["families"]
    budget = load_fixture("context-budget.json")["families"]
    candidates: list[tuple[int, str]] = []
    for family, spec in families.items():
        reached = [
            skill
            for skill in spec["skills"]
            if any(path.resolve() == target for path in invocation_files(skill))
        ]
        if reached:
            candidates.append(
                (
                    budget[family]["ceiling_bytes"]
                    - max(invocation_bytes(skill) for skill in reached),
                    family,
                )
            )
    return sorted(candidates)


def context_budget_gotcha_defects(text: str) -> list[str]:
    """Structural and live-output defects in CLAUDE.md's parameterized command."""
    try:
        gotcha = _context_budget_gotcha_bullet(text)
    except AssertionError as error:
        return [str(error)]

    defects: list[str] = []
    families = set(load_fixture("families.json")["families"])
    literal_winners = sorted(family for family in families if f"`{family}`" in gotcha)
    if literal_winners:
        defects.append(f"gotcha names literal binding families: {literal_winners}")
    defects.extend(
        f"gotcha command omits {required}"
        for required in ("invocation_files", "invocation_bytes", "sys.argv[1]")
        if required not in gotcha
    )

    commands = [
        token for token in BACKTICKED.findall(gotcha) if token.startswith("python3 -c ")
    ]
    if len(commands) != 1:
        defects.append(
            f"gotcha carries {len(commands)} executable commands, expected 1"
        )
        return defects
    try:
        argv = shlex.split(commands[0])
    except ValueError as error:
        defects.append(f"gotcha command is not shell-tokenizable: {error}")
        return defects
    if len(argv) < 4 or argv[:2] != ["python3", "-c"]:
        defects.append(f"gotcha command has the wrong argv shape: {argv}")
        return defects

    target = (ROOT / argv[-1]).resolve()
    expected = context_budget_binding_candidates(target)
    if not expected:
        defects.append(f"gotcha target reaches no family: {argv[-1]}")
        return defects
    try:
        result = subprocess.run(
            argv,
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        defects.append(f"gotcha command did not complete: {error}")
        return defects
    if result.returncode != 0:
        defects.append(
            f"gotcha command exited {result.returncode}: {result.stderr.strip()}"
        )
        return defects
    try:
        observed = ast.literal_eval(result.stdout.strip())
    except (SyntaxError, ValueError) as error:
        defects.append(f"gotcha command output is not a pair: {error}")
        return defects
    if observed != expected[0]:
        defects.append(
            f"gotcha command printed {observed!r}; live tightest pair is {expected[0]!r}"
        )
    return defects


def recorded_ceiling_defects(budget: dict[str, Any]) -> list[str]:
    """The floor a pinned ceiling still owes: real headroom over the live maximum.

    Nothing derives a ceiling any more, so this — together with
    `test_no_invocation_exceeds_its_family_ceiling` — is the whole rule. Written as a
    defects function rather than inline assertions so a probe can redden it on a mutated
    budget and prove the check is alive, instead of asserting a copy of it.
    """
    return [
        f"{family}: ceiling {spec['ceiling_bytes']} B leaves no headroom over the "
        f"{spec['measured_max_bytes']} B measured maximum"
        for family, spec in budget.get("families", {}).items()
        if spec["ceiling_bytes"] <= spec["measured_max_bytes"]
    ]


DELIVERY_ROUND_RECORD = "mandated_delivery_round"
DELIVERY_ROUND_FIELDS = (
    "chain",
    "chain_length",
    "mandatory_path_bytes",
    "distinct_bytes",
)


def mandated_delivery_chain() -> list[str]:
    """The skills `review-cycle`'s `### delivery` section mandates for one round.

    Derived from that section's own arrow sentences rather than from a list kept here,
    so renaming a skill in the chain cannot silently shrink the reading: an unreadable
    chain raises instead of returning an empty sequence that would measure 0 B.
    """
    skills = skill_files()
    lines = read(ROOT / "review-cycle" / "SKILL.md").splitlines()
    start = next(
        (
            i
            for i, line in enumerate(lines)
            if line.startswith("### ") and "`delivery`" in line
        ),
        None,
    )
    if start is None:
        raise ValueError("review-cycle/SKILL.md carries no `### delivery` section")
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("##")),
        len(lines),
    )
    section = "\n".join(lines[start:end])
    chain = list(
        dict.fromkeys(
            name
            for sentence in re.split(r"(?<=[.!?])\s+", section)
            if "→" in sentence
            for name in re.findall(r"/([a-z0-9-]+)", sentence)
            if name in skills
        )
    )
    if not chain:
        raise ValueError(
            "the `### delivery` chain is unreadable: no arrow sentence in that section "
            "names an installed skill. Re-read review-cycle/SKILL.md before recording "
            "a round-level figure - an empty chain would measure 0 B and read like a win"
        )
    return chain


def mandated_delivery_round() -> dict[str, Any]:
    """One mandated `delivery` round's reading, live from the tree.

    `mandatory_path_bytes` counts every invocation's mandatory path separately because
    `start-impl`, `impl-verify` and `outcome-review` each force a fresh session, so a
    shared file is genuinely re-read; `distinct_bytes` is the same reading with each
    file counted once, which is the floor a single session would pay.
    """
    chain = mandated_delivery_chain()
    files = {skill: invocation_files(skill) for skill in chain}
    distinct = {path for paths in files.values() for path in paths}
    return {
        "chain": chain,
        "chain_length": len(chain),
        "mandatory_path_bytes": sum(
            len(path.read_bytes()) for paths in files.values() for path in paths
        ),
        "distinct_bytes": sum(len(path.read_bytes()) for path in distinct),
    }


def mandated_delivery_round_defects(budget: dict[str, Any]) -> list[str]:
    """Where the fixture's recorded `delivery` round diverges from a live re-derivation.

    Equality, never a bound: this figure is a recorded intent, not a ceiling. A round
    whose reading exceeds it fails nothing - what fails is a re-record that was skipped,
    the same reason `test_the_recorded_family_maximum_matches_a_live_remeasure` is an
    equality. Written as a defects function so a mutated copy can redden it.
    """
    recorded = budget.get(DELIVERY_ROUND_RECORD)
    if not isinstance(recorded, dict):
        return [
            f"{DELIVERY_ROUND_RECORD}: context-budget.json records no mandated "
            "delivery round. Record the chain, its length, its mandatory-path total "
            "and its distinct-byte total, with the statement that no ceiling applies"
        ]
    live = mandated_delivery_round()
    defects = [
        f"{DELIVERY_ROUND_RECORD}.{field}: recorded {recorded.get(field)!r}, live "
        f"{live[field]!r}. Re-measure with mandated_delivery_round() and record the "
        "new figure"
        for field in DELIVERY_ROUND_FIELDS
        if recorded.get(field) != live[field]
    ]
    if not str(recorded.get("no_ceiling_applies") or "").strip():
        defects.append(
            f"{DELIVERY_ROUND_RECORD}.no_ceiling_applies: the record must say in words "
            "that no ceiling applies to the round-level figure, so a later reader "
            "cannot mistake a recorded intent for a bound"
        )
    return defects


HEADROOM_ACKNOWLEDGEMENT = "headroom_acknowledgement"
HEADROOM_RULE_FRACTION = "headroom_rule_fraction"
_HEADROOM_FIGURE = re.compile(r"^(\d{1,3}(?:,\d{3})*) B\b(.*)$", re.DOTALL)


def headroom_acknowledgement_defects(budget: dict[str, Any]) -> list[str]:
    """IV-23: the fixture states its headroom rule in prose and nothing reads it, so a
    family can drift to within a rounding error of its pinned ceiling with every budget
    test green. This derives each family's recorded headroom (ceiling minus recorded
    maximum) and requires a family below the fraction to carry a non-empty
    `headroom_acknowledgement` whose leading `NN,NNN B` figure equals that headroom
    exactly, and a family at or above it to carry none — the same shape as
    `stale_exemptions` in tools/skill_payload_budget.py, where a reviewed waiver must
    keep matching the live measurement or be removed. It derives no ceiling: two
    ceilings are deliberately below what the 1.10 rule would give."""
    fraction = budget.get(HEADROOM_RULE_FRACTION)
    if not isinstance(fraction, (int, float)) or not 0 < float(fraction) < 1:
        return [
            f"context-budget.json must carry a numeric {HEADROOM_RULE_FRACTION} "
            "between 0 and 1, carrying the fraction its headroom_rule prose already "
            f"states; it reads {fraction!r}"
        ]
    defects: list[str] = []
    for family, spec in sorted(budget["families"].items()):
        ceiling = spec["ceiling_bytes"]
        headroom = ceiling - spec["measured_max_bytes"]
        share = headroom / ceiling
        recorded = spec.get(HEADROOM_ACKNOWLEDGEMENT)
        if share >= float(fraction):
            if recorded is not None:
                defects.append(
                    f"{family} has {headroom:,} B of headroom "
                    f"({share:.2%} of its {ceiling:,} B ceiling), at or above the "
                    f"recorded {float(fraction):.2%}, but still carries a "
                    f"{HEADROOM_ACKNOWLEDGEMENT}. A stale acknowledgement on a family "
                    "that recovered headroom is a defect, not a harmless leftover: "
                    "remove it"
                )
            continue
        if not isinstance(recorded, str) or not recorded.strip():
            defects.append(
                f"{family} has {headroom:,} B of headroom "
                f"({share:.2%} of its {ceiling:,} B ceiling), below the recorded "
                f"{float(fraction):.2%}, and carries no {HEADROOM_ACKNOWLEDGEMENT}. "
                f'Record one starting "{headroom:,} B" and saying what the next '
                "mandatory-path addition is expected to do. Do not move the ceiling"
            )
            continue
        match = _HEADROOM_FIGURE.match(recorded.strip())
        if match is None:
            defects.append(
                f"{family}'s {HEADROOM_ACKNOWLEDGEMENT} must lead with its headroom in "
                f"the NN,NNN B shape; it reads {recorded.strip()[:60]!r}"
            )
            continue
        figure, rest = match.group(1), match.group(2)
        if int(figure.replace(",", "")) != headroom:
            defects.append(
                f"{family}'s {HEADROOM_ACKNOWLEDGEMENT} leads with {figure} B; its "
                f"recorded headroom is {headroom:,} B "
                f"({ceiling:,} - {spec['measured_max_bytes']:,}). Re-record the "
                "acknowledgement, not the ceiling"
            )
        elif not rest.strip(" \u2014-.:,"):
            defects.append(
                f"{family}'s {HEADROOM_ACKNOWLEDGEMENT} carries a figure and no text; "
                "the figure alone records nothing about what the next mandatory-path "
                "addition is expected to do"
            )
    return defects


MEASURED_AT_COMMIT = "measured_at_commit"
CURRENT_REMEASURE = "current_remeasure"
PROVENANCE_COMMIT = re.compile(r"\b[0-9a-f]{40}\b")
INSTALLED_SKILL_COUNT = re.compile(r"(\d+) installed skills")


def fixture_provenance_defects(budget: dict[str, Any]) -> list[str]:
    """IV-13's third half: the fixture's own provenance had gone stale unread.

    `measured_at_commit` named a 2026-08-26 commit and "29 installed skills" while
    thirty were installed, and `current_remeasure` was dated a week earlier still.
    Nothing read either, so a receipt could be re-recorded without its provenance
    following. Three things are checked, and each is a fact about the tree rather
    than a claim: the commit resolves, its recorded skill count equals the live one,
    and the ceilings the fixture recorded at that commit are still the ceilings in
    force. The third is the coupling — a ceiling that moved after the commit named
    here makes this provenance describe a different fixture, so it must be refreshed
    with the move. `current_remeasure` is required to name the same commit, which is
    what stops one of the pair from being refreshed alone.

    IV-02 extends that third coupling from ceilings to maxima: `apply()`'s own
    `updated_budget()` moves `measured_max_bytes` on every round that grows a
    mandatory-path file, with or without a ceiling move, so a `measured_max_bytes`
    that differs from the value the fixture carried at the named commit describes
    the same drift a moved ceiling does and is refused the same way.
    """
    defects: list[str] = []
    recorded = str(budget.get(MEASURED_AT_COMMIT) or "")
    commits = set(PROVENANCE_COMMIT.findall(recorded))
    if len(commits) != 1:
        return [
            f"{MEASURED_AT_COMMIT} must name exactly one full 40-character commit "
            f"SHA so a reader can resolve it; it names {len(commits)}"
        ]
    commit = commits.pop()
    resolved = subprocess.run(
        ["git", "cat-file", "-e", f"{commit}^{{commit}}"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )
    if resolved.returncode != 0:
        return [
            f"{MEASURED_AT_COMMIT} names {commit[:7]}, which does not resolve in this "
            "repository; a commit typed from memory is not provenance"
        ]
    match = INSTALLED_SKILL_COUNT.search(recorded)
    live_skills = len(list(ROOT.glob("*/SKILL.md")))
    if match is None:
        defects.append(
            f"{MEASURED_AT_COMMIT} must record how many skills were installed when it "
            f"was measured, in the shape 'NN installed skills'; {live_skills} are"
        )
    elif int(match.group(1)) != live_skills:
        defects.append(
            f"{MEASURED_AT_COMMIT} records {match.group(1)} installed skills; "
            f"{live_skills} are installed. Re-measure and re-record the provenance"
        )
    live_ceilings = {
        family: spec["ceiling_bytes"]
        for family, spec in budget.get("families", {}).items()
    }
    live_maxima = {
        family: spec["measured_max_bytes"]
        for family, spec in budget.get("families", {}).items()
    }
    try:
        at_commit = fixture_ceilings_at_commit(commit)
        at_commit_maxima = fixture_maxima_at_commit(commit)
    except subprocess.CalledProcessError:
        return defects + [
            f"{MEASURED_AT_COMMIT} names {commit[:7]}, which carries no "
            "context-budget.json to compare against"
        ]
    moved = sorted(
        family
        for family, ceiling in live_ceilings.items()
        if at_commit.get(family) != ceiling
    )
    if moved:
        defects.append(
            f"{MEASURED_AT_COMMIT} names {commit[:7]}, but {', '.join(moved)} moved "
            f"ceiling since it. Refresh {MEASURED_AT_COMMIT} and {CURRENT_REMEASURE} "
            "with the move; a ceiling that changed under a provenance line makes that "
            "line describe a different fixture"
        )
    # IV-02: the same coupling extended from ceilings to maxima — a
    # `measured_max_bytes` that moved since the named commit makes that
    # provenance line describe a different fixture exactly as a moved ceiling
    # does, and `apply()`'s own `updated_budget()` moves maxima on every round
    # that grows a mandatory-path file, ceiling or no ceiling move.
    moved_maxima = sorted(
        family
        for family, size in live_maxima.items()
        if at_commit_maxima.get(family) != size
    )
    if moved_maxima:
        defects.append(
            f"{MEASURED_AT_COMMIT} names {commit[:7]}, but {', '.join(moved_maxima)} "
            "moved measured_max_bytes since it. Refresh "
            f"{MEASURED_AT_COMMIT} and {CURRENT_REMEASURE} with the move; a "
            "measured_max_bytes that changed under a provenance line makes that line "
            "describe a different fixture"
        )
    if commit not in str(budget.get(CURRENT_REMEASURE) or ""):
        defects.append(
            f"{CURRENT_REMEASURE} does not name {commit[:7]}, the commit "
            f"{MEASURED_AT_COMMIT} was measured at; the pair is refreshed together or "
            "one of them silently describes an older tree"
        )
    return defects


def current_remeasure_component_defects(budget: dict[str, Any]) -> list[str]:
    """IMPL-4: re-derive `current_remeasure`'s own per-file arithmetic.

    `fixture_provenance_defects` above checks the provenance commit, the skill
    count and the ceilings in force; it never reads a figure inside the entry, so
    a claim can credit the wrong file (`F-89`) and every gate stays green. The
    byte derivation is delegated to `tools.context_budget_rerecord`, the module
    that already carries `Measurement.paths` and `measure_commit`, so this reader
    adds no second copy of that arithmetic.
    """
    return context_budget_rerecord.narrative_component_defects(ROOT, budget)


class ContextRemeasureWriterTests(unittest.TestCase):
    """IMPL-4's writer half: the arithmetic is emitted from `Measurement.paths`
    rather than typed. `tools/context_budget_rerecord.py` owns the sandbox that
    exercises this through a full `apply()`; these are the two pure-function
    units its own `apply()`-level tests do not reach in isolation."""

    def test_component_clause_states_every_real_byte_change(self) -> None:
        before = context_budget_rerecord.Measurement(
            maxima={}, paths={"redo-code-review": {"references/x.md": 100}}
        )
        live = context_budget_rerecord.Measurement(
            maxima={},
            paths={"redo-code-review": {"references/x.md": 119, "new/SKILL.md": 5}},
        )
        self.assertEqual(
            context_budget_rerecord.component_clause(before, live),
            "`new/SKILL.md` +5 B (0 -> 5); `references/x.md` +19 B (100 -> 119)",
        )
        unchanged = context_budget_rerecord.Measurement(maxima={}, paths=before.paths)
        self.assertEqual(
            context_budget_rerecord.component_clause(before, unchanged), ""
        )

    def test_regenerate_appends_only_once_head_matches_the_named_provenance(
        self,
    ) -> None:
        before = context_budget_rerecord.Measurement(
            maxima={"review": (100, "x")},
            paths={"x": {"references/x.md": 100}},
        )
        live_matching = context_budget_rerecord.Measurement(
            maxima={"review": (119, "x")},
            paths={"x": {"references/x.md": 119}},
        )
        with tempfile.TemporaryDirectory(prefix="remeasure-writer-test-") as directory:
            root = Path(directory)
            git = context_budget_rerecord.git
            git(root, "init", "-q")
            (root / "seed.txt").write_text("seed")
            git(root, "add", "-A")
            git(
                root,
                "-c",
                "user.email=test@example.com",
                "-c",
                "user.name=test",
                "commit",
                "-q",
                "-m",
                "wave head",
            )
            head = git(root, "rev-parse", "HEAD").decode().strip()

            matching = {
                CURRENT_REMEASURE: "old entry",
                MEASURED_AT_COMMIT: f"placeholder naming {head}",
            }
            self.assertEqual(
                context_budget_rerecord.regenerate_current_remeasure(
                    root, matching, before, live_matching
                ),
                "old entry  ||  `references/x.md` +19 B (100 -> 119)",
            )

            unrelated = {
                CURRENT_REMEASURE: "old entry",
                MEASURED_AT_COMMIT: "placeholder naming " + "0" * 40,
            }
            self.assertEqual(
                context_budget_rerecord.regenerate_current_remeasure(
                    root, unrelated, before, live_matching
                ),
                "old entry",
            )

            no_change = context_budget_rerecord.regenerate_current_remeasure(
                root, matching, before, before
            )
            self.assertEqual(no_change, "old entry")

    def test_provenance_matches_head_discriminates_unresolvable_from_stale(
        self,
    ) -> None:
        """IV-02's writer half: `apply()`'s new maxima-move refusal is built on
        this exact function, so its three states are each proven directly
        rather than only through `apply()`'s own much heavier sandbox (owned
        by `tests/test_context_budget_rerecord.py`, out of this card's scope).
        """
        with tempfile.TemporaryDirectory(prefix="provenance-head-test-") as directory:
            root = Path(directory)
            git = context_budget_rerecord.git
            git(root, "init", "-q")

            # No commit yet: HEAD does not resolve, same as every managed
            # probe or `test_context_budget_rerecord.py` sandbox.
            self.assertIsNone(context_budget_rerecord.head_commit(root))
            self.assertFalse(
                context_budget_rerecord.provenance_matches_head(
                    root, {MEASURED_AT_COMMIT: "placeholder naming " + "0" * 40}
                )
            )

            (root / "seed.txt").write_text("seed")
            git(root, "add", "-A")
            git(
                root,
                "-c",
                "user.email=test@example.com",
                "-c",
                "user.name=test",
                "commit",
                "-q",
                "-m",
                "wave head",
            )
            head = git(root, "rev-parse", "HEAD").decode().strip()
            self.assertEqual(context_budget_rerecord.head_commit(root), head)

            # HEAD resolves and disagrees: the known-stale state IV-02 named.
            self.assertFalse(
                context_budget_rerecord.provenance_matches_head(
                    root, {MEASURED_AT_COMMIT: "placeholder naming " + "0" * 40}
                )
            )
            # HEAD resolves and matches: the well-behaved, human-pre-set state.
            self.assertTrue(
                context_budget_rerecord.provenance_matches_head(
                    root, {MEASURED_AT_COMMIT: f"placeholder naming {head}"}
                )
            )


HEADROOM_RULE = "headroom_rule"


def headroom_rule_floor(measured_max: int, fraction: float) -> int:
    """The smallest ceiling `headroom_rule` admits for a family at `measured_max`."""
    scaled = -(-round(measured_max * (1 + fraction) * 1000) // 1000)
    return -(-scaled // 1_000) * 1_000


def headroom_rule_defects(budget: dict[str, Any]) -> list[str]:
    """IV-12: `headroom_rule` stated an equality nothing read and four ceilings broke.

    The prose said `ceiling = measured_max * 1.10, rounded up to the next 1,000 B`
    while `review`, `delivery`, `experience` and `memory` stood 1.15x to 1.56x above
    their maxima, raised deliberately at `3d8e8bf` by a second derivation the fixture
    never carried. Nothing read the rule, so the divergence was invisible. The rule is
    now a floor and this reads it: a ceiling below `measured_max * (1 + fraction)`
    rounded up to the next 1,000 B is a defect naming its family. It still derives no
    ceiling — a raise above the floor is an operator decision, and this says nothing
    about how far above it may sit.
    """
    fraction = budget.get(HEADROOM_RULE_FRACTION)
    if not isinstance(fraction, (int, float)) or not 0 < float(fraction) < 1:
        return [
            f"context-budget.json must carry a numeric {HEADROOM_RULE_FRACTION} "
            f"for {HEADROOM_RULE} to be readable; it reads {fraction!r}"
        ]
    rule = str(budget.get(HEADROOM_RULE) or "")
    defects = []
    if "ceiling >= measured_max" not in rule:
        defects.append(
            f"{HEADROOM_RULE} must state the floor it is read as "
            "(`ceiling >= measured_max * (1 + headroom_rule_fraction)`); an equality "
            "there is the IV-12 defect, because four recorded ceilings do not meet one"
        )
    for family, spec in sorted(budget["families"].items()):
        floor = headroom_rule_floor(spec["measured_max_bytes"], float(fraction))
        if spec["ceiling_bytes"] < floor:
            defects.append(
                f"{family}: ceiling {spec['ceiling_bytes']:,} B is below the "
                f"{floor:,} B floor {HEADROOM_RULE} states for a "
                f"{spec['measured_max_bytes']:,} B maximum. Re-floor the family or "
                "restate the rule; do not leave the fixture stating a rule it breaks"
            )
    return defects


class ContextCostTests(unittest.TestCase):
    """Property 3 — per-invocation byte cost against the ceilings in the fixture."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.families = load_fixture("families.json")["families"]
        cls.budget = load_fixture("context-budget.json")

    def test_every_family_has_a_recorded_ceiling(self) -> None:
        self.assertEqual(set(self.budget["families"]), set(self.families))
        self.assertEqual(recorded_ceiling_defects(self.budget), [])
        for family, spec in self.budget["families"].items():
            with self.subTest(family=family):
                self.assertTrue(spec["rationale"].strip())

    def test_a_family_below_the_headroom_rule_carries_a_recorded_acknowledgement(
        self,
    ) -> None:
        self.assertEqual(headroom_acknowledgement_defects(self.budget), [])

    def test_the_fixture_provenance_resolves_and_tracks_its_own_ceilings(self) -> None:
        """IV-13: the provenance pair, read rather than recited.

        IV-04: this used to pin the *presence* of one known defect — the live
        fixture's `measured_at_commit` naming round 18's wave head while all
        four families' `measured_max_bytes` had already moved past it at
        round 19's own re-record — so the assertion broke the moment that
        drift was repaired: the F-80/F-91 shape, a test failing *because* the
        repair worked. It now reads a relation instead of the literal `1`,
        derived from `fixture_maxima_at_commit` — the same primitive
        `fixture_provenance_defects` itself calls — rather than from the
        function under test. Only the direction a real repair can produce is
        asserted both ways (no drift -> no defect); the other direction is
        bounded rather than equated, because it is also the direction a
        green-control probe forces the reader itself to answer `[]` without
        touching the fixture, to check this assertion no longer hard-codes
        the drift's presence. Closing the drift itself is still the next
        context-budget re-record (the integration writer's own step,
        `references/worker-execution-protocol.md`'s "Hazards for the
        writers" #2): `measured_at_commit` is deliberately hand-authored
        prose `apply()` never touches, not a field this test repairs.
        """
        commit = PROVENANCE_COMMIT.findall(str(self.budget[MEASURED_AT_COMMIT]))[0]
        at_commit_maxima = fixture_maxima_at_commit(commit)
        live_maxima = {
            family: spec["measured_max_bytes"]
            for family, spec in self.budget["families"].items()
        }
        moved = sorted(
            family
            for family, size in live_maxima.items()
            if at_commit_maxima.get(family) != size
        )
        defects = fixture_provenance_defects(self.budget)
        self.assertLessEqual(len(defects), 1, defects)
        if not moved:
            self.assertEqual(defects, [], defects)
        if defects:
            self.assertIn("moved measured_max_bytes", defects[0])
            for family in moved:
                self.assertIn(family, defects[0])

    def test_a_moved_ceiling_or_a_stale_skill_count_reddens_the_provenance(
        self,
    ) -> None:
        moved = copy.deepcopy(self.budget)
        moved["families"]["review"]["ceiling_bytes"] += 1_000
        defects = fixture_provenance_defects(moved)
        self.assertTrue(any("moved ceiling" in defect for defect in defects), defects)

    def test_a_moved_measured_max_bytes_reddens_the_provenance_too(self) -> None:
        """IV-02: the same coupling, extended from ceilings to maxima."""
        moved = copy.deepcopy(self.budget)
        moved["families"]["review"]["measured_max_bytes"] += 1_000
        defects = fixture_provenance_defects(moved)
        self.assertTrue(
            any(
                "moved measured_max_bytes" in defect and "review" in defect
                for defect in defects
            ),
            defects,
        )

        counted = copy.deepcopy(self.budget)
        live_skills = len(list(ROOT.glob("*/SKILL.md")))
        counted[MEASURED_AT_COMMIT] = re.sub(
            INSTALLED_SKILL_COUNT,
            f"{live_skills + 1} installed skills",
            counted[MEASURED_AT_COMMIT],
            count=1,
        )
        self.assertTrue(
            any(
                "installed skills" in defect
                for defect in fixture_provenance_defects(counted)
            )
        )

        unnamed = copy.deepcopy(self.budget)
        unnamed[CURRENT_REMEASURE] = "no commit here"
        self.assertTrue(
            any(
                CURRENT_REMEASURE in defect
                for defect in fixture_provenance_defects(unnamed)
            )
        )

        typed = copy.deepcopy(self.budget)
        typed[MEASURED_AT_COMMIT] = "measured at 0" + "0" * 39
        (defect,) = fixture_provenance_defects(typed)
        self.assertIn("does not resolve", defect)

    def test_the_newest_current_remeasure_entry_re_derives_clean(self) -> None:
        """IMPL-4: the live fixture's own entry already carries the round-18
        correction (`e766534`), so the re-derivation must pass without a figure
        being edited."""
        self.assertEqual(current_remeasure_component_defects(self.budget), [])

    def test_a_credited_file_swapped_with_the_one_that_actually_moved_reddens(
        self,
    ) -> None:
        """F-89's own shape: invert which of two named files carries the delta.

        The two files and their claimed figures are read from the entry the reader
        actually parses — `component_claims` over the NEWEST `current_remeasure`
        entry; a one-file change adds a measured unchanged control. Hard-coded literals
        made this test silently
        vacuous the first time a round re-recorded: the strings still existed
        further down the accumulated narrative, so `str.replace` succeeded, but the
        reader had moved on to a newer entry and the mutation reached nothing.
        Round 21's re-record is where that was measured.
        """
        claims = context_budget_rerecord.component_claims(
            str(self.budget.get(CURRENT_REMEASURE) or "")
        )
        movers = sorted(
            (path, before, after)
            for path, (before, after) in claims.items()
            if after != before
        )
        self.assertTrue(movers, f"the newest entry claims no moving input: {claims}")
        control = copy.deepcopy(self.budget)
        if len(movers) == 1:
            # A one-file repair is valid. Supply a measured unchanged input as the
            # second control claim, then misattribute the real delta to it below.
            commit = PROVENANCE_COMMIT.findall(str(control[MEASURED_AT_COMMIT]))[0]
            measured = context_budget_rerecord.measure_commit(ROOT, commit)
            path, size = next(
                (path, size)
                for spec in control["families"].values()
                for path, size in sorted(
                    measured.paths[spec["measured_max_skill"]].items()
                )
                if path not in claims
            )
            control[CURRENT_REMEASURE] += f"; `{path}` +0 B ({size:,} -> {size:,})"
            movers.append((path, size, size))
        self.assertEqual(current_remeasure_component_defects(control), [])
        (first, first_before, first_after), (second, second_before, second_after) = (
            movers[0],
            movers[1],
        )
        mutated = copy.deepcopy(control)
        entry = str(mutated[CURRENT_REMEASURE])
        # Swap which file carries which delta, leaving both claims well-formed.
        # Round 29 re-record: the second mover shrank (references/review-areas.md
        # -346 B), so the sign is formatted as the tool writes it, never a literal `+`.
        entry = entry.replace(
            f"`{first}` {first_after - first_before:+,} B "
            f"({first_before:,} -> {first_after:,})",
            f"`{first}` +0 B ({first_after:,} -> {first_after:,})",
        ).replace(
            f"`{second}` {second_after - second_before:+,} B "
            f"({second_before:,} -> {second_after:,})",
            f"`{second}` {first_after - first_before:+,} B "
            f"({second_before:,} -> {second_before + first_after - first_before:,})",
        )
        self.assertNotEqual(
            entry, str(control[CURRENT_REMEASURE]), "the swap reached no claim"
        )
        mutated[CURRENT_REMEASURE] = entry
        defects = current_remeasure_component_defects(mutated)
        self.assertNotEqual(defects, [])
        self.assertTrue(any(first in defect for defect in defects), defects)
        self.assertTrue(any(second in defect for defect in defects), defects)

    def test_every_ceiling_clears_the_floor_its_own_headroom_rule_states(self) -> None:
        """IV-12: the fixture's stated rule, read against the fixture's own numbers."""
        self.assertEqual(headroom_rule_defects(self.budget), [])

    def test_a_ceiling_below_the_stated_floor_names_its_family(self) -> None:
        for family in sorted(self.budget["families"]):
            with self.subTest(family=family):
                mutated = copy.deepcopy(self.budget)
                spec = mutated["families"][family]
                spec["ceiling_bytes"] = (
                    headroom_rule_floor(
                        spec["measured_max_bytes"],
                        float(self.budget[HEADROOM_RULE_FRACTION]),
                    )
                    - 1_000
                )
                defects = [
                    defect
                    for defect in headroom_rule_defects(mutated)
                    if defect.startswith(f"{family}:")
                ]
                self.assertEqual(len(defects), 1, defects)

    def test_restating_the_rule_as_an_equality_reddens_the_reader(self) -> None:
        """The prose half: a rule the recorded ceilings cannot meet is the defect."""
        mutated = copy.deepcopy(self.budget)
        mutated[HEADROOM_RULE] = "ceiling = measured_max * 1.10, rounded up to 1,000 B"
        (defect,) = headroom_rule_defects(mutated)
        self.assertIn(HEADROOM_RULE, defect)

    def test_the_headroom_gate_names_a_family_that_lost_headroom_silently(self) -> None:
        budget = {
            HEADROOM_RULE_FRACTION: 0.10,
            "families": {
                "delivery": {
                    "ceiling_bytes": 100_000,
                    "measured_max_bytes": 93_100,
                }
            },
        }
        (defect,) = headroom_acknowledgement_defects(budget)
        self.assertIn("delivery", defect)
        self.assertIn("6,900 B", defect)
        self.assertIn("6.90%", defect)
        budget["families"]["delivery"][HEADROOM_ACKNOWLEDGEMENT] = (
            "6,900 B — the next mandatory-path addition breaches the ceiling."
        )
        self.assertEqual(headroom_acknowledgement_defects(budget), [])

    def test_the_headroom_gate_names_a_stale_acknowledgement(self) -> None:
        budget = {
            HEADROOM_RULE_FRACTION: 0.10,
            "families": {
                "experience": {
                    "ceiling_bytes": 100_000,
                    "measured_max_bytes": 86_700,
                    HEADROOM_ACKNOWLEDGEMENT: "13,300 B — stale.",
                }
            },
        }
        (defect,) = headroom_acknowledgement_defects(budget)
        self.assertIn("experience", defect)
        self.assertIn("13.30%", defect)
        self.assertIn("remove it", defect)

    def test_the_headroom_gate_compares_the_figure_not_its_presence(self) -> None:
        budget = {
            HEADROOM_RULE_FRACTION: 0.10,
            "families": {
                "memory": {
                    "ceiling_bytes": 100_000,
                    "measured_max_bytes": 93_100,
                    HEADROOM_ACKNOWLEDGEMENT: "6,901 B — off by one byte.",
                }
            },
        }
        (defect,) = headroom_acknowledgement_defects(budget)
        self.assertIn("6,901 B", defect)
        self.assertIn("6,900 B", defect)
        budget["families"]["memory"][HEADROOM_ACKNOWLEDGEMENT] = "6,900 B"
        (defect,) = headroom_acknowledgement_defects(budget)
        self.assertIn("figure and no text", defect)

    def test_the_headroom_gate_refuses_a_fixture_without_a_numeric_fraction(
        self,
    ) -> None:
        (defect,) = headroom_acknowledgement_defects({"families": {}})
        self.assertIn(HEADROOM_RULE_FRACTION, defect)

    def test_no_invocation_exceeds_its_family_ceiling(self) -> None:
        for family, spec in self.families.items():
            ceiling = self.budget["families"][family]["ceiling_bytes"]
            for skill in spec["skills"]:
                measured = invocation_bytes(skill)
                with self.subTest(family=family, skill=skill):
                    self.assertLessEqual(
                        measured,
                        ceiling,
                        f"{skill} reads {measured} B on its mandatory path "
                        f"({[path.name for path in invocation_files(skill)]}); "
                        f"the {family} ceiling is {ceiling} B. Re-measure and record a "
                        "new ceiling with its rationale, or move detail off the "
                        "mandatory path",
                    )

    def test_the_recorded_family_maximum_matches_a_live_remeasure(self) -> None:
        """IV-02: measured_max_bytes/measured_max_skill are re-recorded by hand every
        integration round and were compared to nothing — a stale or wrong figure shipped
        green. Recompute each family's live maximum with invocation_bytes() and require
        byte-exact and skill-exact equality against the fixture, not a floor: this number
        is supposed to be re-recorded whenever a mandatory-path file moves, and an
        equality is what makes a skipped re-record fail loudly instead of shipping a
        stale rationale (see IV2-P14 in the merged-review-v1 round 2 verification)."""
        for family, spec in self.families.items():
            with self.subTest(family=family):
                live = {skill: invocation_bytes(skill) for skill in spec["skills"]}
                live_max_skill = max(live, key=live.__getitem__)
                live_max_bytes = live[live_max_skill]
                recorded = self.budget["families"][family]
                self.assertEqual(
                    live_max_bytes,
                    recorded["measured_max_bytes"],
                    f"{family}'s live invocation maximum is {live_max_bytes} B "
                    f"({live_max_skill}); context-budget.json records "
                    f"{recorded['measured_max_bytes']} B. Re-measure with "
                    "invocation_bytes() and record the new figure with its rationale.",
                )
                self.assertEqual(
                    live_max_skill,
                    recorded["measured_max_skill"],
                    f"{family}'s live invocation maximum is now carried by "
                    f"{live_max_skill} ({live_max_bytes} B), but context-budget.json "
                    f"still records measured_max_skill as "
                    f"{recorded['measured_max_skill']}.",
                )

    def test_the_recorded_mandated_delivery_round_matches_a_live_remeasure(
        self,
    ) -> None:
        """IMPL-42: the ceiling is per invocation, and `review-cycle`'s `### delivery`
        chain mandates four of them in four separate sessions, so the round's mandatory
        reading is a real, larger, deliberately unbounded figure. Recorded as an intent
        and compared by equality — the same shape as the family maximum above — so a
        skipped re-record fails loudly rather than shipping a stale round."""
        if DELIVERY_ROUND_RECORD not in self.budget:
            self.skipTest(
                f"context-budget.json records no {DELIVERY_ROUND_RECORD} yet; those "
                "figures are byte measurements of mandatory-path files, re-recorded in "
                f"one serial integrator step. Live now: {mandated_delivery_round()}"
            )
        self.assertEqual(mandated_delivery_round_defects(self.budget), [])

    def test_the_mandated_delivery_round_check_reddens_on_a_stale_record(self) -> None:
        """The equality above is only worth its line if divergence reddens it, so every
        recorded field is mutated against a live-derived record and required to name
        itself in exactly one defect."""
        live = mandated_delivery_round()
        recorded = dict(
            live,
            no_ceiling_applies=(
                "No ceiling applies to this figure; it is a recorded intent."
            ),
        )
        self.assertEqual(
            mandated_delivery_round_defects({DELIVERY_ROUND_RECORD: recorded}), []
        )
        for field, stale in (
            ("chain", live["chain"][:-1]),
            ("chain_length", live["chain_length"] + 1),
            ("mandatory_path_bytes", live["mandatory_path_bytes"] + 1),
            ("distinct_bytes", live["distinct_bytes"] - 1),
        ):
            with self.subTest(field=field):
                defects = mandated_delivery_round_defects(
                    {DELIVERY_ROUND_RECORD: dict(recorded, **{field: stale})}
                )
                self.assertEqual(len(defects), 1, defects)
                self.assertIn(f"{DELIVERY_ROUND_RECORD}.{field}", defects[0])
        for absent in ({}, {DELIVERY_ROUND_RECORD: "recorded in prose"}):
            with self.subTest(record=absent):
                self.assertEqual(len(mandated_delivery_round_defects(absent)), 1)
        blank = mandated_delivery_round_defects(
            {DELIVERY_ROUND_RECORD: dict(recorded, no_ceiling_applies="   ")}
        )
        self.assertEqual(len(blank), 1, blank)
        self.assertIn("no_ceiling_applies", blank[0])

    def test_the_mandated_delivery_round_is_derived_and_bounds_nothing(self) -> None:
        """The round-level figure is a reading, not a bound: it is derived from the
        chain `review-cycle` actually mandates, and recording one leaves the ceiling
        check — which iterates only `families` — exactly where it was."""
        live = mandated_delivery_round()
        self.assertEqual(live["chain_length"], len(live["chain"]))
        self.assertEqual(live["chain"], mandated_delivery_chain())
        self.assertLessEqual(live["distinct_bytes"], live["mandatory_path_bytes"])
        for skill in live["chain"]:
            with self.subTest(skill=skill):
                self.assertIn(skill, self.families["delivery"]["skills"])
                self.assertEqual(
                    invocation_bytes(skill),
                    sum(len(path.read_bytes()) for path in invocation_files(skill)),
                )
        self.assertEqual(
            recorded_ceiling_defects(
                dict(self.budget, **{DELIVERY_ROUND_RECORD: {"chain_length": 0}})
            ),
            recorded_ceiling_defects(self.budget),
        )

    def test_claude_context_budget_gotcha_derives_the_live_binding_pair(self) -> None:
        text = read(CLAUDE_CONTEXT)
        self.assertEqual(context_budget_gotcha_defects(text), [])
        candidates = context_budget_binding_candidates(
            ROOT / "references" / "review-lifecycle.md"
        )
        self.assertGreaterEqual(
            len(candidates),
            2,
            "review-lifecycle.md no longer reaches enough families to exercise binding",
        )

    def test_wrong_literal_or_live_derivation_reddens_the_gotcha_guard(self) -> None:
        text = read(CLAUDE_CONTEXT)
        family = sorted(load_fixture("families.json")["families"])[0]
        literal = text.replace(
            CONTEXT_BUDGET_GOTCHA_MARKER,
            f"{CONTEXT_BUDGET_GOTCHA_MARKER} `{family}` is binding.",
            1,
        )
        self.assertNotEqual(literal, text)
        self.assertTrue(
            any(
                "literal binding families" in defect
                for defect in context_budget_gotcha_defects(literal)
            )
        )

        wrong_derivation = text.replace(
            "['ceiling_bytes']-max(", "['ceiling_bytes']+max(", 1
        )
        self.assertNotEqual(wrong_derivation, text)
        self.assertTrue(
            any(
                "live tightest pair" in defect
                for defect in context_budget_gotcha_defects(wrong_derivation)
            )
        )

    def test_the_flow_speed_label_names_the_round_that_opened_the_drift(self) -> None:
        """A successor label must say which round moved the floors, not just which plan.

        The drift these receipts close was opened by 7060814 "resolve staged gate
        commands from toolkit root"; a label carrying only this guide's own title
        would leave the cause unnamed in every rendered rationale.
        """
        self.assertIn("7060814", FLOW_SPEED_CONTEXT_REMEASUREMENT_LABEL)
        self.assertIn(
            "resolve staged gate commands from toolkit root",
            FLOW_SPEED_CONTEXT_REMEASUREMENT_LABEL,
        )
        for family, record in FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY.items():
            with self.subTest(family=family):
                self.assertTrue(
                    canonical_flow_speed_context_rationale(family, record).startswith(
                        FLOW_SPEED_CONTEXT_REMEASUREMENT_LABEL
                    )
                )

    def test_the_flow_speed_receipt_continues_the_v4_contracts_receipt(self) -> None:
        """Each new record carries the retained receipt forward instead of rewriting it.

        IV-13: the maximum is carried forward from the predecessor, because a
        transition is by definition measured from where the last one ended. The
        ceiling is not, and reading it from the predecessor's copy is what let three
        families record a ceiling nine to fourteen thousand bytes below the one
        actually in force for as long as the chain ran. It is read from the fixture at
        this receipt's own base commit instead, through Git.
        """
        in_force = fixture_ceilings_at_commit(
            FLOW_SPEED_CONTEXT_REMEASUREMENT_BASE_COMMIT
        )
        for family, record in FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY.items():
            with self.subTest(family=family):
                retained = V4_CONTRACTS_CONTEXT_REMEASUREMENT_HISTORY[family]
                self.assertEqual(
                    record["previous_measured_max_bytes"],
                    retained["current_measured_max_bytes"],
                )
                self.assertEqual(
                    record["previous_ceiling_bytes"],
                    in_force[family],
                    f"{family}'s flow-speed receipt records "
                    f"{record['previous_ceiling_bytes']:,} B as the ceiling before it; "
                    f"the fixture at "
                    f"{FLOW_SPEED_CONTEXT_REMEASUREMENT_BASE_COMMIT[:7]} records "
                    f"{in_force[family]:,} B",
                )
                self.assertEqual(
                    record["current_measured_max_bytes"]
                    - record["previous_measured_max_bytes"],
                    record["delta_bytes"],
                )
                self.assertEqual(
                    sum(record["component_deltas"].values()), record["delta_bytes"]
                )

    def test_the_previous_receipts_stale_ceiling_copy_reddens_the_live_receipt(
        self,
    ) -> None:
        """The falsifying case: the exact number the chain used to carry forward."""
        in_force = fixture_ceilings_at_commit(
            FLOW_SPEED_CONTEXT_REMEASUREMENT_BASE_COMMIT
        )
        for family in ("review", "delivery", "experience"):
            with self.subTest(family=family):
                stale = V4_CONTRACTS_CONTEXT_REMEASUREMENT_HISTORY[family][
                    "previous_ceiling_bytes"
                ]
                self.assertNotEqual(stale, in_force[family])
                mutated = copy.deepcopy(self.budget)
                mutated["families"][family]["flow_speed_remeasurement"][
                    "previous_ceiling_bytes"
                ] = stale
                defects = green_control_context_remeasurement_defects(mutated)
                self.assertTrue(
                    any(
                        family in defect and "base commit" in defect
                        for defect in defects
                    ),
                    defects,
                )

    def test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family(
        self,
    ) -> None:
        """OP-01/OP-02: the module record and the fixture record are one receipt.

        Nothing bound them before. The fixture carried no `flow_speed_remeasurement`
        at all while this constant carried a delivery figure eight re-records out of
        date, so `measured_max_bytes` moved 157,975 -> 163,109 B with the receipt that
        is supposed to explain it never following. An equality here is what makes a
        future drift fail on the round that opens it rather than nineteen waves later.
        """
        for family, record in FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY.items():
            with self.subTest(family=family):
                spec = self.budget["families"][family]
                self.assertEqual(spec["flow_speed_remeasurement"], record)
                self.assertEqual(
                    spec["flow_speed_remeasurement_rationale"],
                    canonical_flow_speed_context_rationale(family, record),
                )
                self.assertEqual(
                    record["current_measured_max_bytes"], spec["measured_max_bytes"]
                )

    def test_flow_speed_receipts_are_mutation_sensitive(self) -> None:
        """The live receipt must redden on a broken transition, component or handover."""
        mutations = (
            lambda budget: budget["families"]["delivery"][
                "flow_speed_remeasurement"
            ].__setitem__("delta_bytes", 30_384),
            lambda budget: budget["families"]["review"]["flow_speed_remeasurement"][
                "component_deltas"
            ].pop("references/review-areas.md"),
            lambda budget: budget["families"]["memory"]["flow_speed_remeasurement"][
                "component_deltas"
            ].__setitem__("vault-review/SKILL.md", 0),
            lambda budget: budget["families"]["delivery"][
                "flow_speed_remeasurement"
            ].__setitem__("previous_measured_max_skill", "impl-guide"),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                mutated = copy.deepcopy(self.budget)
                mutation(mutated)
                self.assertTrue(
                    green_control_context_remeasurement_defects(mutated),
                    "a broken flow-speed transition, component or handover must "
                    "invalidate the live receipt",
                )

    def test_delivery_remeasurement_delta_matches_structured_component_arithmetic(
        self,
    ) -> None:
        """LCR-11: retain the audited history, not merely self-consistent sums."""
        delivery = self.budget["families"]["delivery"]
        records = {
            "latest": delivery["b2_transport_grouping_remeasurement"],
            "Default-optimization B0 V3 shadow envelope": delivery[
                "latest_remeasurement"
            ],
            "Review Cycle economics B6": delivery[
                "review_cycle_economics_b6_remeasurement"
            ],
            "Cycle A integration": delivery["cycle_a_integration_remeasurement"],
            "falsifiable card contract wave 2": delivery[
                "falsifiable_card_contract_wave_2_remeasurement"
            ],
            "IMPL-06": delivery["impl_06_remeasurement"],
            "IMPL-29": delivery["impl_29_remeasurement"],
            "CR-33/CR-16": delivery["cr_33_cr_16_remeasurement"],
            "post-LCR runtime/resume": delivery[
                "post_lcr_runtime_resume_remeasurement"
            ],
            "LCR-11": delivery["lcr_11_remeasurement"],
        }
        for label, expected in DELIVERY_REMEASUREMENT_HISTORY.items():
            with self.subTest(remeasurement=label):
                remeasurement = records[label]
                self.assertEqual(remeasurement, expected)
                previous = expected["previous_measured_max_bytes"]
                current = expected["current_measured_max_bytes"]
                delta = expected["delta_bytes"]
                components = expected["component_deltas"]
                self.assertEqual(current - previous, delta)
                self.assertEqual(sum(components.values()), delta)

        # The live receipt is the chain's last link, not the retained green-control
        # receipt: this round's admission-and-effort edits moved delivery past it, and
        # pinning this to an older receipt would rewrite dated measurement history.
        self.assertEqual(
            delivery["measured_max_bytes"],
            FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY["delivery"][
                "current_measured_max_bytes"
            ],
        )
        # B5 changes the live delivery maximum again, impl-guide -> impl-verify. The
        # retained B2 chain ends at its own historical maximum; B5's separate receipt
        # carries this handover and the live assertion below prevents either record from
        # silently becoming a stale ceiling bump.
        live_max = max(self.families["delivery"]["skills"], key=invocation_bytes)
        self.assertEqual(
            delivery["measured_max_skill"],
            live_max,
            f"the live delivery maximum is {live_max} at "
            f"{invocation_bytes(live_max)} B, while the fixture records "
            f"{delivery['measured_max_skill']}; record the handover with its arithmetic",
        )
        self.assertEqual(
            invocation_bytes(delivery["measured_max_skill"]),
            delivery["measured_max_bytes"],
            "the recorded delivery maximum must still be the live maximum's value",
        )

        audit = read(LCR_11_AUDIT)
        for evidence in (
            "The baseline was 93,709 B, so the actual mandatory-path delta is 1,049 B",
            "`runtime-execution.md` +983 B",
            "`impl-verify/SKILL.md` +66 B",
            "compare 93,709 → 94,758 and component file sizes",
        ):
            with self.subTest(audit_evidence=evidence):
                self.assertIn(evidence, audit)

        # The chain is derived over every consecutive pair in the recorded order, not
        # over two named pairs: a round that inserts a transition between two existing
        # ones (IMPL-29 did) would otherwise leave its own continuity unchecked while
        # the named assertions still passed.
        ordered = list(DELIVERY_REMEASUREMENT_HISTORY.items())
        self.assertGreaterEqual(len(ordered), 3, "the retained history lost records")
        # `strict=False`: the pairing is deliberately one shorter than the history.
        pairs = zip(ordered, ordered[1:], strict=False)
        for (earlier_label, earlier), (later_label, later) in pairs:
            with self.subTest(chain=f"{earlier_label} -> {later_label}"):
                self.assertEqual(
                    later["previous_measured_max_bytes"],
                    earlier["current_measured_max_bytes"],
                    f"the {later_label} record must begin at the {earlier_label} "
                    "maximum",
                )
        self.assertEqual(
            ordered[0][0],
            "LCR-11",
            "the chain must still start at the audited LCR-11 maximum",
        )
        self.assertEqual(ordered[-1][0], "latest")
        rationales = {
            "current remeasure": self.budget["current_remeasure"],
            "delivery latest remeasurement": delivery["latest_remeasurement_rationale"],
        }
        for rationale_name, rationale in rationales.items():
            with self.subTest(rationale=rationale_name):
                self.assertEqual(
                    delivery_remeasurement_rationale_defects(rationale),
                    [],
                    f"{rationale_name} must independently carry every retained "
                    "delivery remeasurement transition and component arithmetic",
                )

        # Mutation control: the other rationale remains clean, but removing a
        # historical transition from either one must fail that one on its own.
        historical_transition = "93,709 -> 94,758 B"
        for rationale_name, rationale in rationales.items():
            mutated = rationale.replace(historical_transition, "history omitted", 1)
            with self.subTest(rationale_mutation=rationale_name):
                self.assertNotEqual(mutated, rationale)
                self.assertTrue(
                    delivery_remeasurement_rationale_defects(mutated),
                    "the mutation must fail independently instead of borrowing the "
                    "transition from the other documented rationale",
                )

    def test_b0_remeasurement_receipts_preserve_arithmetic_and_continuity(self) -> None:
        self.assertEqual(b0_context_remeasurement_defects(self.budget), [])

    def test_b2_remeasurement_receipts_preserve_arithmetic_and_continue_into_b5(
        self,
    ) -> None:
        self.assertEqual(b2_context_remeasurement_defects(self.budget), [])

    def test_b5_remeasurement_receipts_preserve_arithmetic_and_continue_into_cutover(
        self,
    ) -> None:
        self.assertEqual(b5_context_remeasurement_defects(self.budget), [])
        self.assertEqual(b5_context_remeasurement_rationale_defects(self.budget), [])

    def test_cutover_receipts_hand_off_to_the_live_receipt_and_stay_exact(self) -> None:
        self.assertEqual(cutover_context_remeasurement_defects(self.budget), [])
        self.assertEqual(
            cutover_context_remeasurement_rationale_defects(self.budget), []
        )

    def test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic(
        self,
    ) -> None:
        """IMPL-03: the successor receipt, checked against today's bytes.

        The delivery row carries both changed mandatory-path files: runtime-execution.md
        grew 1,416 B while the jointly budgeted impl-verify trim reduced its file by 87 B.
        The review maximum sees only the shared runtime reference; the other families do
        not move. This is a successor receipt, not a rewrite of the retained history.
        """
        self.assertEqual(green_control_context_remeasurement_defects(self.budget), [])
        delivery = self.budget["families"]["delivery"][
            "piece1_admission_effort_remeasurement"
        ]
        self.assertEqual(
            delivery["component_deltas"],
            {"references/runtime-execution.md": 1416, "impl-verify/SKILL.md": -87},
        )
        current = self.budget["families"]["delivery"]["flow_speed_remeasurement"]
        self.assertEqual(
            current["current_measured_max_bytes"],
            invocation_bytes(self.budget["families"]["delivery"]["measured_max_skill"]),
        )

    def test_green_control_receipts_are_mutation_sensitive(self) -> None:
        mutations = (
            lambda budget: budget["families"]["delivery"][
                "green_control_remeasurement"
            ].__setitem__("delta_bytes", 0),
            lambda budget: budget["families"]["delivery"][
                "green_control_remeasurement"
            ]["component_deltas"].__setitem__("impl-verify/SKILL.md", 0),
            lambda budget: budget["families"]["review"][
                "green_control_remeasurement"
            ].__setitem__("current_measured_max_bytes", 110_113),
            lambda budget: budget["families"]["memory"][
                "green_control_remeasurement"
            ].__setitem__("previous_measured_max_bytes", 75_522),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                mutated = copy.deepcopy(self.budget)
                mutation(mutated)
                self.assertTrue(
                    green_control_context_remeasurement_defects(mutated),
                    "changing a green-control transition or component must invalidate "
                    "the live receipt",
                )

        for family in GREEN_CONTROL_CONTEXT_REMEASUREMENT_HISTORY:
            with self.subTest(no_fake_trim_append=family):
                mutated = copy.deepcopy(self.budget)
                rationale = mutated["families"][family][
                    "green_control_remeasurement_rationale"
                ]
                self.assertIn("no unperformed trim is claimed", rationale)
                mutated["families"][family]["green_control_remeasurement_rationale"] = (
                    f"{rationale} A further 500 B trim was performed."
                )
                self.assertTrue(
                    green_control_context_remeasurement_defects(mutated),
                    "an appended fictional trim must reject even while the no-trim "
                    "phrase remains present",
                )

    def test_the_cutover_receipt_records_a_fall_rather_than_rewriting_b5(self) -> None:
        """The half IMPL-01 unblocked, asserted rather than assumed.

        Every family either fell or stayed level, and B5's dated numbers are still
        the ones B5 recorded — the alternative to a successor receipt was editing
        those numbers, which would have erased the rise this round reversed.

        `previous_ceiling_bytes` is the chain's frozen baseline, carried forward
        recorded-against-recorded, not the ceiling in force before this round — so it
        is deliberately not read as one here. Whether a ceiling still leaves headroom
        is `recorded_ceiling_defects`' job, and duplicating it would put a second
        pinned copy of every ceiling in this module.
        """
        for family, record in CUTOVER_CONTEXT_REMEASUREMENT_HISTORY.items():
            with self.subTest(family=family):
                self.assertLessEqual(record["delta_bytes"], 0)
                self.assertEqual(
                    record["previous_measured_max_bytes"],
                    B5_CONTEXT_REMEASUREMENT_HISTORY[family][
                        "current_measured_max_bytes"
                    ],
                )

    def test_the_relocated_contract_is_off_every_mandatory_path(self) -> None:
        """The DoD's structural half: a file-content trim, not a reconditioned citation.

        Reconditioning an existing citation would have dropped the same family
        maximum with no operator turn, which is the recorded evasion this card must
        not take. So the readers of `references/runtime-execution.md` are named
        exactly as they stood before the relocation — the file got smaller, it was
        not reclassified — and the file that received its content is mandatory for
        no skill at all. The reader set is derived from the live classifier and then
        compared, so making one of the five conditional reddens this rather than
        silently shrinking the set.
        """
        relocated = "optimization-shadow-contract.md"
        readers = {
            skill
            for skill in skill_files()
            if "runtime-execution.md"
            in mandatory_references(read(skill_files()[skill]))
        }
        self.assertEqual(
            readers,
            {
                "impl-guide",
                "impl-verify",
                "outcome-review",
                "redo-code-review",
                "start-impl",
            },
        )
        self.assertTrue((REFERENCES / relocated).is_file())
        for skill in skill_files():
            with self.subTest(skill=skill):
                self.assertNotIn(
                    REFERENCES / relocated,
                    invocation_files(skill),
                    f"{relocated} reached {skill}'s mandatory invocation path",
                )

    def test_retained_b0_b2_history_rejects_coordinated_predecessor_rewrite(
        self,
    ) -> None:
        """A relative-only chain accepts this forged rewrite; pinned history must not."""
        mutated = copy.deepcopy(self.budget)
        b0 = mutated["families"]["review"]["b0_shadow_envelope_remeasurement"]
        b2 = mutated["families"]["review"]["b2_transport_grouping_remeasurement"]

        # Keep B0 arithmetic and B0 -> B2 continuity valid.
        b0["previous_measured_max_bytes"] -= 1
        b0["current_measured_max_bytes"] -= 1
        # Keep B2 arithmetic, component sums, and B2 -> B5 continuity valid.
        b2["previous_measured_max_bytes"] -= 1
        b2["delta_bytes"] += 1
        b2["component_deltas"]["references/review-lifecycle.md"] += 1

        self.assertEqual(
            context_remeasurement_defects(
                mutated,
                keys=B0_CONTEXT_REMEASUREMENT_KEYS,
                require_live_maximum=False,
                successor_keys=B2_CONTEXT_REMEASUREMENT_KEYS,
            ),
            [],
            "the probe must remain self-consistent across B0 -> B2 before pinning",
        )
        self.assertEqual(
            context_remeasurement_defects(
                mutated,
                keys=B2_CONTEXT_REMEASUREMENT_KEYS,
                require_live_maximum=False,
                successor_keys=B5_CONTEXT_REMEASUREMENT_KEYS,
            ),
            [],
            "the probe must remain self-consistent across B2 -> B5 before pinning",
        )
        self.assertTrue(
            b0_context_remeasurement_defects(mutated),
            "the immutable B0 literal must reject a coordinated predecessor rewrite",
        )
        self.assertTrue(
            b2_context_remeasurement_defects(mutated),
            "the immutable B2 literal must reject a coordinated predecessor rewrite",
        )

    def test_b0_remeasurement_receipts_are_mutation_sensitive(self) -> None:
        for mutation in (
            lambda budget: budget["families"]["review"][
                "b0_shadow_envelope_remeasurement"
            ].__setitem__("delta_bytes", 0),
            lambda budget: budget["families"]["review"][
                "b0_shadow_envelope_remeasurement"
            ]["component_deltas"].__setitem__("references/runtime-execution.md", 0),
        ):
            with self.subTest(mutation=mutation):
                mutated = copy.deepcopy(self.budget)
                mutation(mutated)
                self.assertTrue(
                    b0_context_remeasurement_defects(mutated),
                    "changing a B0 transition or component must invalidate its receipt",
                )

        for mutation in (
            lambda budget: budget["families"]["review"][
                "b2_transport_grouping_remeasurement"
            ].__setitem__("delta_bytes", 0),
            lambda budget: budget["families"]["review"][
                "b2_transport_grouping_remeasurement"
            ]["component_deltas"].__setitem__("redo-code-review/SKILL.md", 0),
        ):
            with self.subTest(mutation=mutation):
                mutated = copy.deepcopy(self.budget)
                mutation(mutated)
                self.assertTrue(
                    b2_context_remeasurement_defects(mutated),
                    "changing a B2 transition or component must invalidate its receipt",
                )

    def test_a_receipt_does_not_pin_its_family_ceiling(self) -> None:
        """OP-01: the receipt validator derived `ceiling_bytes` from the very bytes it
        bounds, so growth could never redden it — and because the derivation was an
        equality, it forbade *lowering* a ceiling too. A ceiling is now an ordinary
        pinned constant: no receipt check reads it, in either direction."""
        for family in ("review", "memory"):
            for delta in (1_000, -1_000):
                with self.subTest(family=family, ceiling_delta=delta):
                    mutated = copy.deepcopy(self.budget)
                    mutated["families"][family]["ceiling_bytes"] += delta
                    self.assertEqual(
                        cutover_context_remeasurement_defects(mutated),
                        [],
                        "moving a ceiling is an operator decision, not a receipt defect",
                    )
                    self.assertEqual(
                        green_control_context_remeasurement_defects(mutated),
                        [],
                        "the live receipt must not read a ceiling either",
                    )

    def test_a_lowered_ceiling_is_legal_but_one_at_the_maximum_is_not(self) -> None:
        """The two halves IMPL-04 depends on: `review` may be re-floored down to a real
        number, and the floor that survives is the live one — a ceiling at or below the
        family's measured maximum still fails, through the recorded-ceiling test."""
        lowered = copy.deepcopy(self.budget)
        # Strictly between review's measured maximum and its ceiling, derived rather than
        # literal. A hard-coded 120,000 B was chosen when review's maximum was 115,828 B and
        # went stale the moment a measured breach raised the ceiling to 138,000 B over a
        # 125,048 B maximum: the test then failed naming its own probe constant instead of the
        # behaviour under test. The midpoint is always lowered and always clears the maximum.
        review_budget = self.budget["families"]["review"]
        lowered["families"]["review"]["ceiling_bytes"] = (
            review_budget["measured_max_bytes"] + review_budget["ceiling_bytes"]
        ) // 2
        self.assertEqual(
            [
                defect
                for defect in cutover_context_remeasurement_defects(lowered)
                if "headroom" in defect or "ceiling" in defect
            ],
            [],
            "lowering review to 120,000 B must raise no ceiling defect",
        )

        self.assertEqual(
            recorded_ceiling_defects(lowered),
            [],
            "a ceiling between the maximum and the current one still clears it",
        )

        at_maximum = copy.deepcopy(self.budget)
        review = at_maximum["families"]["review"]
        review["ceiling_bytes"] = review["measured_max_bytes"]
        self.assertEqual(
            [defect.split(":")[0] for defect in recorded_ceiling_defects(at_maximum)],
            ["review"],
            "a ceiling equal to the measured maximum must still fail",
        )

    def test_cutover_receipts_are_mutation_sensitive(self) -> None:
        mutations = (
            lambda budget: budget["families"]["review"]["cutover_remeasurement"][
                "component_deltas"
            ].__setitem__("references/runtime-execution.md", 0),
            lambda budget: budget["families"]["delivery"][
                "cutover_remeasurement"
            ].__setitem__("delta_bytes", 0),
            lambda budget: budget["families"]["memory"][
                "cutover_remeasurement"
            ].__setitem__("previous_ceiling_bytes", 84_000),
            lambda budget: budget["families"]["review"][
                "cutover_remeasurement"
            ].__setitem__("trim_action", "none"),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                mutated = copy.deepcopy(self.budget)
                mutation(mutated)
                self.assertTrue(
                    cutover_context_remeasurement_defects(mutated),
                    "changing a cutover component, delta, or ceiling baseline must "
                    "invalidate the exact live receipt",
                )

        fictional_trim_claims = (
            "A further 500 B trim was performed.",
            "We also trimmed 500 B of prose.",
        )
        for family in CUTOVER_CONTEXT_REMEASUREMENT_HISTORY:
            for claim in fictional_trim_claims:
                with self.subTest(no_fake_trim_append=(family, claim)):
                    mutated = copy.deepcopy(self.budget)
                    rationale = mutated["families"][family][
                        "cutover_remeasurement_rationale"
                    ]
                    self.assertIn("no unperformed trim is claimed", rationale)
                    mutated["families"][family]["cutover_remeasurement_rationale"] = (
                        f"{rationale} {claim}"
                    )
                    self.assertTrue(
                        cutover_context_remeasurement_rationale_defects(mutated),
                        "an appended fictional trim must reject even while the "
                        "no-trim phrase remains present",
                    )

    def test_b5_remeasurement_receipts_are_mutation_sensitive(self) -> None:
        mutations = (
            lambda budget: budget["families"]["review"]["b5_node_gate_remeasurement"][
                "component_deltas"
            ].__setitem__("redo-code-review/SKILL.md", 0),
            lambda budget: budget["families"]["delivery"][
                "b5_node_gate_remeasurement"
            ].__setitem__("current_measured_max_skill", "impl-guide"),
            lambda budget: budget["families"]["experience"][
                "b5_node_gate_remeasurement"
            ].__setitem__("previous_ceiling_bytes", 129_000),
            lambda budget: budget["families"]["review"][
                "b5_node_gate_remeasurement"
            ].__setitem__("trim_action", "performed"),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                mutated = copy.deepcopy(self.budget)
                mutation(mutated)
                self.assertTrue(
                    b5_context_remeasurement_defects(mutated),
                    "changing a B5 component, handover, or ceiling baseline must "
                    "invalidate the exact live receipt",
                )

        fictional_trim_claims = (
            "A 500 B trim was performed.",
            "We trimmed 500 B of prose.",
            "A 500 B reduction was made by trimming.",
        )
        for family in B5_CANONICAL_NO_TRIM_FAMILIES:
            for claim in fictional_trim_claims:
                with self.subTest(no_fake_trim_append=(family, claim)):
                    mutated = copy.deepcopy(self.budget)
                    rationale = mutated["families"][family][
                        "b5_node_gate_remeasurement_rationale"
                    ]
                    self.assertIn("no unperformed trim is claimed", rationale)
                    mutated["families"][family][
                        "b5_node_gate_remeasurement_rationale"
                    ] = f"{rationale} {claim}"
                    self.assertTrue(
                        b5_context_remeasurement_rationale_defects(mutated),
                        "an appended fictional trim must reject even while the "
                        "no-trim phrase remains present",
                    )

    def test_the_mandatory_path_excludes_conditional_references(self) -> None:
        """Non-vacuity: the classifier must actually separate the two kinds of mention."""
        text = read(skill_files()["latest-changes-review"])
        mandatory = mandatory_references(text)
        named = set(REFERENCE.findall(text))
        self.assertIn("review-lifecycle.md", mandatory)
        self.assertTrue(
            named - mandatory,
            "latest-changes-review names opt-in references; none was classified "
            "conditional, so the classifier is no longer discriminating",
        )

    def test_latest_changes_counts_its_unconditional_review_areas_read(self) -> None:
        """Direction assertion for the measured CR-05 undercount: the skill's Step 3
        imperatively reads the area checklist on every run, so the measured figure
        must include it — asserted structurally, never as a byte constant."""
        self.assertIn(
            "review-areas.md",
            mandatory_references(read(skill_files()["latest-changes-review"])),
        )

    def test_a_bold_sentence_boundary_does_not_hide_an_imperative_read(self) -> None:
        """The measured miss: `.**` glued the next sentence's condition markers onto
        an unconditional Read mention, reclassifying it as conditional."""
        text = (
            "# Probe\n\n## Step\n\n"
            "**Read `references/review-areas.md` (relative to this skill).** Do NOT "
            "review all areas — only the relevant ones:\n"
        )
        self.assertIn("review-areas.md", mandatory_references(text))

    def test_a_conditioned_mention_stays_conditional(self) -> None:
        text = (
            "# Probe\n\n## Step\n\n"
            "**Only run if** scripts exist (see `references/quality-feedback-loop.md`).\n"
        )
        self.assertEqual(mandatory_references(text), set())

    def test_emphasis_stripping_does_not_merge_list_items(self) -> None:
        """Block/list segmentation stays authoritative above the splitter: one
        item's condition markers must not leak onto its bold sibling."""
        text = (
            "# Probe\n\n## Step\n\n"
            "1. **Read `references/review-areas.md`.**\n"
            "2. Only when asked, read `references/goal-loop.md`.\n"
        )
        self.assertEqual(mandatory_references(text), {"review-areas.md"})


# --- IMPL-12: the reference classification a relocation could otherwise evade --------

# OP-01 records its own evasion: reclassifying a mandatory reference as conditional
# drops a family maximum without any operator turn. IMPL-04's relocation was the
# legitimate move -- a file-content trim into a NEW conditionally-cited reference,
# which leaves this pin green. The move it forbids is reconditioning an EXISTING
# citation to buy the same fall, and that is the entire distinction the pin draws.
#
# The shape is membership, never equality. Each anchored skill must still read the
# reference on its mandatory path; a sixth skill that starts reading one mandatorily
# is not a regression and does not redden the pin, and moving content out of a file
# that stays mandatory leaves it green -- classification is what is pinned, not size.
# No count appears anywhere in it. The classification each anchor is compared against
# is derived live from `mandatory_references`, per the repository's rule that a number
# in an assertion over computed subjects is a regression smell.
CLASSIFICATION_ANCHORS: dict[str, frozenset[str]] = {
    "runtime-execution.md": frozenset(
        {
            "impl-guide",
            "impl-verify",
            "outcome-review",
            "redo-code-review",
            "start-impl",
        }
    ),
    "review-lifecycle.md": frozenset(
        {
            "conversion-review",
            "extended-code-review",
            "impl-guide",
            "impl-verify",
            "ingest-learnings",
            "latest-changes-review",
            "legal-review",
            "merge-reviews",
            "open-threads",
            "operator-brief",
            "outcome-review",
            "pragmatic-review",
            "product-review",
            "progress-status",
            "redo-code-review",
            "review-cycle",
            "start-impl",
            "tests-review",
            "toolkit-help",
            "ux-review",
            "vault-review",
        }
    ),
}

# The two references the card names, and the five readers it names for the first of
# them. Held as subset floors so the pin cannot be defanged by quietly deleting an
# anchor -- the failure mode that empties a guard while every remaining assertion
# still passes -- while a third pinned reference or a sixth mandatory reader may
# still be added without touching these.
PINNED_REFERENCES = frozenset({"runtime-execution.md", "review-lifecycle.md"})
RUNTIME_EXECUTION_MANDATORY_READERS = frozenset(
    {"impl-guide", "impl-verify", "outcome-review", "redo-code-review", "start-impl"}
)


def reference_classification_defects(texts: dict[str, str]) -> list[str]:
    """Anchored citations that no longer sit on their skill's mandatory path.

    `texts` maps skill name to SKILL.md text, so the same predicate reads the live
    tree and a mutated corpus. A skill that is anchored but absent from `texts` is
    itself a defect: a rename must be carried into the anchor rather than silently
    dropping that skill out of the pin's subject set.
    """
    defects: list[str] = []
    for name in sorted(CLASSIFICATION_ANCHORS):
        for skill in sorted(CLASSIFICATION_ANCHORS[name]):
            if skill not in texts:
                defects.append(
                    f"{skill} is anchored for references/{name} but has no SKILL.md"
                )
                continue
            if name not in mandatory_references(texts[skill]):
                defects.append(
                    f"{skill} no longer reads references/{name} on its mandatory path"
                )
    return defects


def live_skill_texts() -> dict[str, str]:
    return {skill: read(path) for skill, path in skill_files().items()}


class ReferenceClassificationPinTests(unittest.TestCase):
    """OP-01's structural half: the classification cannot quietly become conditional."""

    def test_every_anchored_citation_is_still_mandatory(self) -> None:
        self.assertEqual(reference_classification_defects(live_skill_texts()), [])

    def test_reconditioning_any_anchored_citation_reddens_the_pin(self) -> None:
        """Non-vacuity, one subject at a time: the pin must name the skill it lost.

        The replacement text cites the reference behind a condition marker, which is
        exactly the reclassification OP-01 records as its evasion -- not a deletion,
        so the file still names the reference and only its classification moved.
        """
        for name in sorted(CLASSIFICATION_ANCHORS):
            for skill in sorted(CLASSIFICATION_ANCHORS[name]):
                with self.subTest(reference=name, skill=skill):
                    texts = live_skill_texts()
                    # Every OTHER reference this skill anchors stays imperatively
                    # read, so the single defect below is the reconditioning and
                    # not the stub's collateral loss of an unrelated citation.
                    retained = "".join(
                        f"Read `references/{other}`.\n\n"
                        for other in sorted(CLASSIFICATION_ANCHORS)
                        if other != name and skill in CLASSIFICATION_ANCHORS[other]
                    )
                    texts[skill] = (
                        f"# {skill}\n\n## Step\n\n"
                        f"{retained}"
                        f"When you need it, read `references/{name}`.\n"
                    )
                    self.assertIn(name, set(REFERENCE.findall(texts[skill])))
                    self.assertEqual(
                        reference_classification_defects(texts),
                        [
                            f"{skill} no longer reads references/{name} on its "
                            "mandatory path"
                        ],
                    )

    def test_a_sixth_mandatory_reader_does_not_redden_the_pin(self) -> None:
        """The subject set is the anchor, not the live reader set, so growth is free."""
        for name in sorted(CLASSIFICATION_ANCHORS):
            with self.subTest(reference=name):
                texts = live_skill_texts()
                texts["probe-skill"] = (
                    f"# probe\n\n## Step\n\nRead `references/{name}`.\n"
                )
                self.assertIn(name, mandatory_references(texts["probe-skill"]))
                self.assertNotIn("probe-skill", CLASSIFICATION_ANCHORS[name])
                self.assertEqual(reference_classification_defects(texts), [])

    def test_an_anchored_skill_that_vanished_reddens_the_pin(self) -> None:
        for name in sorted(CLASSIFICATION_ANCHORS):
            skill = sorted(CLASSIFICATION_ANCHORS[name])[0]
            with self.subTest(reference=name, skill=skill):
                texts = live_skill_texts()
                del texts[skill]
                self.assertIn(
                    f"{skill} is anchored for references/{name} but has no SKILL.md",
                    reference_classification_defects(texts),
                )

    def test_the_named_anchors_cannot_be_deleted_from_the_pin(self) -> None:
        """Subset floors, so the pin survives additions and refuses subtractions."""
        self.assertLessEqual(PINNED_REFERENCES, set(CLASSIFICATION_ANCHORS))
        self.assertLessEqual(
            RUNTIME_EXECUTION_MANDATORY_READERS,
            CLASSIFICATION_ANCHORS["runtime-execution.md"],
        )
        for name in sorted(CLASSIFICATION_ANCHORS):
            with self.subTest(reference=name):
                self.assertTrue(
                    CLASSIFICATION_ANCHORS[name],
                    f"references/{name} is pinned with no anchored reader",
                )
                self.assertTrue((REFERENCES / name).is_file())
                self.assertLessEqual(
                    CLASSIFICATION_ANCHORS[name],
                    set(skill_files()),
                    f"references/{name} anchors a skill that does not exist",
                )


# --- CR-16: severity-mapping.md's own claims are checked against the skill they name --

SEVERITY_MAPPING = "severity-mapping.md"
SEVERITY_TABLE_ROW = re.compile(
    r"^\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|\s*(?:[^|]+?)\s*\|\s*(?:[^|]+?)\s*\|\s*(?:[^|]+?)\s*\|$"
)


def severity_mapping_claims(text: str) -> list[tuple[str, str]]:
    """(source skill, claimed clause) for every skill named in the `## Table` section.

    A row naming exactly one skill applies its whole `What is actually emitted` cell
    to that skill. A row naming several splits the cell on `;`, and a clause belongs
    to whichever named skill its own words mention — the shape the
    extended-code-review / redo-code-review / latest-changes-review row needs, since
    the finding this class exists for (`CR-16`) is that the three spellings differ and
    one of the three was claimed wrong.
    """
    section = text.split("## Table", 1)[1].split("## Stated rules", 1)[0]
    claims: list[tuple[str, str]] = []
    for line in section.splitlines():
        match = SEVERITY_TABLE_ROW.match(line.strip())
        if not match:
            continue
        source_cell, emitted_cell = match.group(1), match.group(2)
        if not source_cell or set(source_cell) <= {"-"}:
            continue
        if source_cell == "Source skill(s)":
            continue
        skills = [name.strip() for name in source_cell.split(",")]
        if len(skills) == 1:
            claims.append((skills[0], emitted_cell))
            continue
        for clause in emitted_cell.split(";"):
            claims.extend((skill, clause) for skill in skills if skill in clause)
    return claims


# The one backticked token the table uses to point at a file rather than to claim a
# spelling that file must contain — `SKILL.md "Severity levels"` in the vault-review
# row cites where the column lives, not a literal string that row's cell asserts
# vault-review emits.
SEVERITY_MAPPING_NON_CLAIM_TOKENS = frozenset({"SKILL.md"})


def severity_mapping_defects(
    mapping_text: str, skills: dict[str, str]
) -> dict[str, list[str]]:
    """Backticked spellings a claim names that the named skill's own SKILL.md never
    emits, keyed by skill. A row about a skill this repository does not install (none
    today) is silently skipped rather than raised as a defect of the mapping itself."""
    defects: dict[str, list[str]] = {}
    for skill, clause in severity_mapping_claims(mapping_text):
        if skill not in skills:
            continue
        missing = [
            token
            for token in BACKTICKED.findall(clause)
            if token not in skills[skill]
            and token not in SEVERITY_MAPPING_NON_CLAIM_TOKENS
        ]
        if missing:
            defects.setdefault(skill, []).extend(missing)
    return defects


class SeverityMappingAccuracyTests(unittest.TestCase):
    """CR-16: `references/severity-mapping.md`'s own claims must match what the named
    skill actually emits. v12#CR-16 measured one row wrong: the table claimed
    latest-changes-review's Findings template shows the suffixed `❌ crit.` / `⚠️ med.`
    / `💡 low` form, but that skill's template shows the bare `❌` / `⚠️` / `💡` — the
    same table row correctly named extended-code-review's own suffixed form. The check
    is derived from the table itself, not a pinned literal, so a row added later is
    covered the moment it exists.
    """

    def test_every_claimed_spelling_is_emitted_by_its_named_skill(self) -> None:
        text = read(REFERENCES / SEVERITY_MAPPING)
        defects = severity_mapping_defects(text, skill_texts())
        self.assertEqual(defects, {}, str(defects))

    def test_the_three_way_row_yields_a_per_skill_claim_for_each_of_its_three_skills(
        self,
    ) -> None:
        """Non-vacuity: the parser must actually split the multi-skill row into
        per-skill clauses, or the accuracy check above has nothing to compare."""
        text = read(REFERENCES / SEVERITY_MAPPING)
        claims = severity_mapping_claims(text)
        named = {skill for skill, _ in claims}
        for skill in (
            "extended-code-review",
            "redo-code-review",
            "latest-changes-review",
        ):
            with self.subTest(skill=skill):
                self.assertIn(skill, named)

    def test_reintroducing_the_measured_defect_reddens_the_sweep(self) -> None:
        """CR-16's own measured mistake: claiming the crit./med./low suffix for
        latest-changes-review, whose template never emits it."""
        text = read(REFERENCES / SEVERITY_MAPPING)
        mutated = text.replace(
            "latest-changes-review shows the bare `❌` / `⚠️` / `💡`",
            "latest-changes-review shows `❌ crit.` / `⚠️ med.` / `💡 low`",
        )
        self.assertNotEqual(mutated, text)
        defects = severity_mapping_defects(mutated, skill_texts())
        self.assertIn("latest-changes-review", defects)


class ReviewCycleSeverityMappingCitationTests(unittest.TestCase):
    """CR-16: `review-cycle` names `references/severity-mapping.md` from both the
    places its own success terminator needs it — the `### 4. Severity floor` section
    and the Steps row 5 re-plan invocation's surrounding text — and both mentions stay
    conditional: `review-cycle` had only 27 B of `delivery`-family headroom and 46 B of
    payload-target headroom when this card started, nowhere near the 19.7 KB (now
    smaller) `references/runtime-execution.md` cost an unconditional citation would
    have shown was survivable here, let alone this file's own ~4.4 KB.
    """

    def review_cycle_text(self) -> str:
        return read(skill_files()["review-cycle"])

    def test_both_named_locations_cite_the_mapping(self) -> None:
        text = self.review_cycle_text()
        severity_floor = section(text, "### 4. Severity floor")
        self.assertTrue(
            severity_floor, "review-cycle/SKILL.md lost its Severity floor section"
        )
        self.assertIn(
            f"references/{SEVERITY_MAPPING}",
            "\n".join(severity_floor),
            "the Severity floor section no longer cites references/severity-mapping.md",
        )
        steps_area = text.split("| 6 | code re-review", 1)[1]
        self.assertIn(
            f"references/{SEVERITY_MAPPING}",
            steps_area[:600],
            "the text surrounding the Steps table's row 5 no longer cites "
            "references/severity-mapping.md",
        )

    def test_the_citation_stays_off_the_mandatory_path(self) -> None:
        text = self.review_cycle_text()
        self.assertNotIn(SEVERITY_MAPPING, mandatory_references(text))
        self.assertNotIn(
            REFERENCES / SEVERITY_MAPPING, invocation_files("review-cycle")
        )


class RuntimeExecutionLaunchPreconditionsCitationTests(unittest.TestCase):
    """CR-57: `references/runtime-execution.md` names the executable check —
    `tools/launch_preconditions.py` — from inside both prose rules it makes
    executable: `## Shared working directory` rule 1's disjoint-ownership check,
    and `## Mandatory HEAD precondition`'s base-match/fast-forward-recovery check.
    """

    LAUNCH_PRECONDITIONS_TOOL = "tools/launch_preconditions.py"

    def runtime_text(self) -> str:
        return read(REFERENCES / "runtime-execution.md")

    def test_both_sections_cite_the_tool_by_exact_path(self) -> None:
        text = self.runtime_text()
        shared = section(text, "## Shared working directory")
        self.assertTrue(
            shared, "runtime-execution.md lost its Shared working directory section"
        )
        self.assertIn(
            f"`{self.LAUNCH_PRECONDITIONS_TOOL}`",
            "\n".join(shared),
            "Shared working directory no longer cites tools/launch_preconditions.py",
        )
        precondition = section(text, "## Mandatory HEAD precondition")
        self.assertTrue(
            precondition,
            "runtime-execution.md lost its Mandatory HEAD precondition section",
        )
        self.assertIn(
            f"`{self.LAUNCH_PRECONDITIONS_TOOL}`",
            "\n".join(precondition),
            "Mandatory HEAD precondition no longer cites tools/launch_preconditions.py",
        )

    def test_the_cited_tool_actually_exists(self) -> None:
        self.assertTrue(
            (ROOT / self.LAUNCH_PRECONDITIONS_TOOL).is_file(),
            "runtime-execution.md cites a tool path that does not exist on disk",
        )


class AreaClusterTests(unittest.TestCase):
    """The area-cluster split has one home and no review skill drifts from it.

    `references/review-areas.md` owns both the area inventory (its `### {n}.`
    headings) and the canonical cluster split; N derives from those headings, never
    from a constant, so adding an area moves every assertion with it. Any hyphenated
    range on an area-mentioning line of the three review skills — tables and prose
    examples alike — must start and end on cluster boundaries: a range that stops one
    short of the last area ends inside the LLM cluster and silently drops the rest,
    which is exactly the measured drift this class exists to catch. Lines that do not
    mention areas are out of scope, so unrelated spans like "3-5 sentences" never trip it.
    """

    REVIEW_SKILLS = (
        "extended-code-review",
        "redo-code-review",
        "latest-changes-review",
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.areas_text = read(REFERENCES / "review-areas.md")
        cls.area_numbers = sorted(
            int(match.group(1)) for match in AREA_HEADING.finditer(cls.areas_text)
        )
        cls.area_count = cls.area_numbers[-1] if cls.area_numbers else 0
        cls.clusters = [
            (int(match.group(1)), int(match.group(2)))
            for line in section(cls.areas_text, "## Canonical cluster split")
            for match in AREA_RANGE.finditer(line)
        ]

    @staticmethod
    def area_ranges(text: str) -> list[tuple[int, int]]:
        """Every hyphenated range on a line that talks about areas."""
        return [
            (int(match.group(1)), int(match.group(2)))
            for line in text.splitlines()
            if "area" in line.lower()
            for match in AREA_RANGE.finditer(line)
        ]

    def test_the_area_inventory_is_contiguous(self) -> None:
        self.assertGreater(self.area_count, 0, "review-areas.md lists no areas")
        self.assertEqual(
            self.area_numbers,
            list(range(1, self.area_count + 1)),
            "review-areas.md area headings must run 1..N without a gap",
        )

    def test_the_canonical_split_tiles_every_area(self) -> None:
        self.assertTrue(
            self.clusters, "review-areas.md lost its canonical cluster split"
        )
        expected_start = 1
        for start, end in self.clusters:
            self.assertEqual(start, expected_start, f"cluster gap before {start}-{end}")
            self.assertLessEqual(start, end, f"inverted cluster {start}-{end}")
            expected_start = end + 1
        self.assertEqual(
            expected_start - 1,
            self.area_count,
            f"the split ends at {expected_start - 1} but the checklist defines "
            f"{self.area_count} areas — the last cluster silently drops areas",
        )

    def test_every_documented_area_range_aligns_with_the_split(self) -> None:
        starts = {start for start, _ in self.clusters}
        ends = {end for _, end in self.clusters}
        documents = {skill: read(skill_files()[skill]) for skill in self.REVIEW_SKILLS}
        documents["references/review-areas.md"] = self.areas_text
        for name, text in documents.items():
            ranges = self.area_ranges(text)
            for start, end in ranges:
                with self.subTest(document=name, range=f"{start}-{end}"):
                    self.assertIn(
                        start,
                        starts,
                        f"{name} documents areas {start}-{end}, which starts inside "
                        "a canonical cluster",
                    )
                    self.assertIn(
                        end,
                        ends,
                        f"{name} documents areas {start}-{end}, which ends inside a "
                        "canonical cluster — the rest of that cluster is silently "
                        "dropped",
                    )


CODE_CLUSTER_ASSIGNMENT = re.compile(r"`(C[1-5])` covers areas (\d{1,2})-(\d{1,2})")
CODE_LENS_CONSUMERS = (
    "extended-code-review",
    "redo-code-review",
    "latest-changes-review",
)
SEMANTIC_FANOUT_CONSUMERS = (
    "extended-code-review",
    "redo-code-review",
    "learn-project",
    "vault-review",
)
FULL_PREFIX_COMMAND = (
    "<resolved-toolkit>/tools/context_packet.py full-prefix "
    "--toolkit-root <resolved-toolkit>"
)
FANOUT_VOLATILE_ANCHORS = {
    "extended-code-review": "expected base",
    "redo-code-review": "expected base",
    "learn-project": "expected base",
    "vault-review": "vault/bot-workspace paths",
}


def worker_prefix_order_defect(brief: str, volatile_anchor: str) -> str | None:
    collapsed = " ".join(brief.split())
    prefix = collapsed.find(FULL_PREFIX_COMMAND)
    volatile = collapsed.find(volatile_anchor)
    if prefix < 0 or volatile < 0:
        return "worker brief lost its prefix or volatile anchor"
    if prefix > volatile:
        return "worker protocol prefix follows volatile task data"
    return None


def non_code_semantic_authority_defects(consumers: dict[str, str]) -> list[str]:
    """Protect semantic discovery/vault decisions without importing code lenses."""
    defects: list[str] = []
    required = {
        "learn-project": (
            "exact raw observations only",
            "`injection_attempts[]`",
            "semantic work at the resolved judgment floor",
            "Protected synthesis reopens contradictory source evidence",
            "alone owns reconciliation, security/injection meaning, promoted facts",
            "generated CLAUDE.md",
            "no D2 cutover or default claim",
        ),
        "vault-review": (
            "exact logs only",
            "cannot rate an area or issue findings, clean/security, deduplication, root-cause",
            "Protected synthesis reopens cross-area conflicts and owns those decisions and the report",
            "at the resolved judgment floor",
            "no candidate route is a D2 cutover/default claim",
        ),
    }
    for skill, phrases in required.items():
        collapsed = " ".join(consumers[skill].split())
        defects.extend(
            f"{skill} lost semantic authority phrase {phrase!r}"
            for phrase in phrases
            if phrase not in collapsed
        )
    return defects


def review_cluster_contract_defects(
    reference: str, consumers: dict[str, str]
) -> list[str]:
    """Return structural gaps in the ephemeral, fail-full code-lens policy."""
    defects: list[str] = []
    assignments = {
        cluster: (int(start), int(end))
        for cluster, start, end in CODE_CLUSTER_ASSIGNMENT.findall(reference)
    }
    expected = {
        "C1": (1, 4),
        "C2": (5, 8),
        "C3": (9, 13),
        "C4": (14, 17),
        "C5": (18, 24),
    }
    missing = sorted(set(expected) - set(assignments))
    if missing:
        defects.append(f"missing cluster assignments: {', '.join(missing)}")
    for cluster, area_range in expected.items():
        if cluster in assignments and assignments[cluster] != area_range:
            defects.append(
                f"{cluster} maps to {assignments[cluster]}, expected {area_range}"
            )

    policy = " ".join(
        "\n".join(section(reference, "## Code-lens source routing")).split()
    )
    coverage_phrases = (
        "every selected source",
        "non-empty route",
        "live only in the current run",
        "no supported assignment",
        "assignment unknown",
    )
    defects.extend(
        f"source coverage policy lost {phrase!r}"
        for phrase in coverage_phrases
        if phrase not in policy.lower()
    )
    sensitive = (
        "security/authentication/authorization/secrets",
        "data/schema/migration",
        "build/CI/deploy/lockfile",
    )
    if not all(token in policy for token in sensitive) or not re.search(
        r"Ambiguity involving .*? takes `FULL`", policy
    ):
        defects.append("sensitive ambiguity no longer routes to FULL")
    authority_phrases = (
        "protected synthesis at the resolved judgment floor",
        "reopens cross-cluster hotspots",
        "owns findings, clean/security meaning, deduplication, root-cause claims",
        "emits no finding, clean/security verdict, deduplication, root-cause conclusion",
        "These rows are the route",
        "never a semantic verdict",
        "it never replaces the checklist coverage the cluster it names carries",
    )
    defects.extend(
        f"authority boundary lost {phrase!r}"
        for phrase in authority_phrases
        if phrase not in policy
    )

    # No source may vanish because its lens was unclear, and no refusal may be
    # read as permission to review less: these are the two ends the deleted
    # whole-plan full fallback used to hold, and each consumer states its own.
    no_loss_phrases = {
        "extended-code-review": (
            "launch one protected semantic agent per canonical cluster the plan populates",
            "its cluster's source set plus its cluster checklist",
            "A refused plan is fixed and re-run; it is not a licence to review less",
        ),
        "redo-code-review": (
            "full route launches one protected semantic agent per canonical cluster",
            "full codebase source set and that cluster's checklist",
            "A refused plan is corrected and re-run; a refusal is never a licence to review less",
        ),
        "latest-changes-review": (
            "no changed source disappears because its lens is unclear",
            "Every changed source still receives mandatory C1 and C2 coverage",
            "A refusal is never a licence to review less",
        ),
    }
    for skill in CODE_LENS_CONSUMERS:
        collapsed = " ".join(consumers[skill].split())
        if "Code-lens source routing" not in collapsed:
            defects.append(f"{skill} does not consume code-lens routing")
        if "the resolved judgment floor" not in collapsed or not re.search(
            r"protected (?:synthesis|reviewer|authority)", collapsed, re.I
        ):
            defects.append(f"{skill} lost protected semantic ownership")
        defects.extend(
            f"{skill} lost no-loss route phrase {phrase!r}"
            for phrase in no_loss_phrases[skill]
            if phrase not in collapsed
        )
    return defects


class ReviewClusterCoverageTests(unittest.TestCase):
    """IMPL-06: every code source is assigned, with ambiguity failing full."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.reference = read(REFERENCES / "review-areas.md")
        cls.skills = {name: read(path) for name, path in skill_files().items()}

    def test_five_assignments_and_all_code_lenses_are_wired(self) -> None:
        self.assertEqual(
            review_cluster_contract_defects(self.reference, self.skills), []
        )

    def test_deleting_one_assignment_names_the_missing_cluster(self) -> None:
        mutated = self.reference.replace("`C3` covers", "`BROKEN` covers", 1)
        defects = review_cluster_contract_defects(mutated, self.skills)
        self.assertTrue(
            any("missing cluster assignments: C3" in defect for defect in defects),
            defects,
        )

    def test_sensitive_ambiguity_cannot_be_cheaply_assigned(self) -> None:
        mutated = self.reference.replace("also takes `FULL`", "instead takes `C2`", 1)
        defects = review_cluster_contract_defects(mutated, self.skills)
        self.assertIn("sensitive ambiguity no longer routes to FULL", defects)

    def test_protected_ownership_is_load_bearing(self) -> None:
        mutated = self.reference.replace(
            "protected synthesis at the resolved judgment floor",
            "economy synthesis at the `economy` floor",
            1,
        )
        defects = review_cluster_contract_defects(mutated, self.skills)
        self.assertTrue(
            any("authority boundary lost" in defect for defect in defects), defects
        )

    def test_the_no_loss_route_boundary_is_load_bearing(self) -> None:
        mutated_reference = self.reference.replace(
            "These rows are the route",
            "These rows are shadow evidence",
            1,
        )
        self.assertNotEqual(mutated_reference, self.reference)
        self.assertTrue(
            any(
                "authority boundary lost" in defect
                for defect in review_cluster_contract_defects(
                    mutated_reference, self.skills
                )
            )
        )
        mutations = {
            "extended-code-review": "it is not a licence to review less",
            "redo-code-review": "a refusal is\nnever a licence to review less",
            "latest-changes-review": "A refusal is never a licence to review less",
        }
        for skill, phrase in mutations.items():
            consumers = dict(self.skills)
            consumers[skill] = consumers[skill].replace(
                phrase, "the review is skipped", 1
            )
            with self.subTest(skill=skill):
                self.assertNotEqual(consumers[skill], self.skills[skill], skill)
                defects = review_cluster_contract_defects(self.reference, consumers)
                self.assertTrue(
                    any(
                        defect.startswith(f"{skill} lost no-loss route phrase")
                        for defect in defects
                    ),
                    defects,
                )

    def test_non_code_consumers_keep_their_own_domain_inputs(self) -> None:
        self.assertNotIn("references/review-areas.md", self.skills["learn-project"])
        self.assertNotIn("references/review-areas.md", self.skills["vault-review"])
        for area_file in (
            "vault-review-areas-01-06.md",
            "vault-review-areas-07-10.md",
            "vault-review-areas-11-13.md",
            "vault-review-areas-14-16.md",
            "vault-review-areas-17-20.md",
        ):
            self.assertIn(area_file, self.skills["vault-review"])

    def test_non_code_semantic_authority_is_load_bearing(self) -> None:
        self.assertEqual(non_code_semantic_authority_defects(self.skills), [])
        for skill in ("learn-project", "vault-review"):
            mutated = dict(self.skills)
            mutated[skill] = mutated[skill].replace(
                "Protected synthesis", "Economy synthesis", 1
            )
            with self.subTest(skill=skill):
                defects = non_code_semantic_authority_defects(mutated)
                self.assertTrue(
                    any(defect.startswith(f"{skill} lost") for defect in defects),
                    defects,
                )

    def test_every_semantic_fanout_uses_the_canonical_full_prefix(self) -> None:
        for skill in SEMANTIC_FANOUT_CONSUMERS:
            briefs = agent_launch_briefs(self.skills[skill])
            self.assertTrue(briefs, f"{skill} has no derived launch brief")
            for line, brief in briefs:
                collapsed = " ".join(brief.split())
                with self.subTest(skill=skill, line=line):
                    self.assertIsNone(
                        worker_prefix_order_defect(
                            brief, FANOUT_VOLATILE_ANCHORS[skill]
                        )
                    )
                    self.assertIn("references/untrusted-content.md", collapsed)

    def test_moving_the_prefix_after_volatile_data_reddens_each_launcher(self) -> None:
        for skill in SEMANTIC_FANOUT_CONSUMERS:
            brief = agent_launch_briefs(self.skills[skill])[0][1]
            anchor = FANOUT_VOLATILE_ANCHORS[skill]
            collapsed = " ".join(brief.split())
            mutated = collapsed.replace(FULL_PREFIX_COMMAND, "PREFIX-SLOT", 1)
            mutated = mutated.replace(anchor, FULL_PREFIX_COMMAND, 1)
            mutated = mutated.replace("PREFIX-SLOT", anchor, 1)
            with self.subTest(skill=skill):
                self.assertEqual(
                    worker_prefix_order_defect(mutated, anchor),
                    "worker protocol prefix follows volatile task data",
                )


def extended_route_candidate_defects(reference: str, extended: str) -> list[str]:
    """Return default/authority drift for the one extended route."""
    defects: list[str] = []
    collapsed_reference = " ".join(reference.split())
    collapsed_extended = " ".join(extended.split())
    reference_requirements = (
        "tools/review_route_plan.py",
        "there is no `route` key",
        "refused by name rather than aliased to the surviving behaviour",
        "**refuses** the plan",
        "no command, finding, clean/security, deduplication, root-cause, or lifecycle verdict",
        "A valid row classified `unknown`, `ambiguous`, or `sensitive` expands only that row",
    )
    defects.extend(
        f"review-area route-plan contract lost {phrase!r}"
        for phrase in reference_requirements
        if phrase not in collapsed_reference
    )
    extended_requirements = (
        "The rows are the route",
        'consumer: "extended"',
        "planner is routes-and-bytes evidence only",
        "it never launches a review or owns a semantic result",
        "A structural error refuses the plan rather than expanding every source to every cluster",
        "Protected synthesis keeps and reopens the complete original bytes",
        "A refused plan is fixed and re-run; it is not a licence to review less",
    )
    defects.extend(
        f"extended route-plan contract lost {phrase!r}"
        for phrase in extended_requirements
        if phrase not in collapsed_extended
    )
    return defects


def redo_route_candidate_defects(redo: str) -> list[str]:
    """Return selector or fresh-first drift for redo's one route."""
    collapsed = " ".join(redo.split())
    requirements = (
        'consumer: "redo"',
        "The planner is routes-and-bytes evidence only; it never launches a review or owns a semantic result",
        "there is no `route` key to supply",
        "Every planned source remains available in its original bytes to protected synthesis",
        "**refuses** the plan rather than widening every source to every cluster",
        "one brief per cluster rather than per source-cluster pair",
        "must omit that path and every prior-audit byte, ID, finding, statistic, and audited commit from route construction and every semantic worker brief",
        "The route therefore sees current-tree rows only",
        "A refused plan is corrected and re-run; a refusal is never a licence to review less",
        "Only protected synthesis after the freeze may read the prior report and apply the complete ten-status taxonomy",
    )
    return [
        f"redo route-plan contract lost {phrase!r}"
        for phrase in requirements
        if phrase not in collapsed
    ]


def latest_route_candidate_defects(latest: str) -> list[str]:
    """Return selector, coverage, or minimum-scope drift for latest's one route."""
    collapsed = " ".join(latest.split())
    requirements = (
        'consumer: "latest"',
        "The planner is routes-and-bytes evidence only; it never launches a review or owns a semantic result",
        "there is no `route` key to supply",
        "A `latest` plan needs at least two changed sources",
        "canonical non-empty cluster briefs with ordered path/digest rows: one brief per cluster, never one per source-cluster pair",
        "Every changed source still receives mandatory C1 and C2 coverage plus its valid route-specific clusters",
        "An unknown, ambiguous, or sensitive source expands to C1 through C5",
        "complete original bytes for every changed source",
        "A one-source scope or an invalid or malformed plan is **refused**, not silently widened to every cluster",
        "A refusal is never a licence to review less",
    )
    return [
        f"latest route-plan contract lost {phrase!r}"
        for phrase in requirements
        if phrase not in collapsed
    ]


class DefaultOptimizationAdmissionTests(unittest.TestCase):
    """OP-02: one route per review consumer, and a refusal where a control was."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.reference = read(REFERENCES / "review-areas.md")
        cls.extended = read(skill_files()["extended-code-review"])
        cls.redo = read(skill_files()["redo-code-review"])
        cls.latest = read(skill_files()["latest-changes-review"])

    def test_no_review_route_literal_survives_in_the_planner_or_its_skills(
        self,
    ) -> None:
        retired = (
            "full-extended-review-v2",
            "candidate-extended-review-route-v3",
            "full-redo-review-v2",
            "candidate-redo-review-route-v3",
            "full-latest-review-v2",
            "candidate-latest-review-route-v3",
            "full-fallback",
        )
        sources = {
            "planner": (ROOT / "tools" / "review_route_plan.py").read_text(
                encoding="utf-8"
            ),
            "review-areas": self.reference,
            "extended": self.extended,
            "redo": self.redo,
            "latest": self.latest,
        }
        for name, text in sources.items():
            for literal in retired:
                with self.subTest(source=name, literal=literal):
                    self.assertNotIn(literal, text)
        self.assertEqual(
            sorted(review_route_plan.CLOSED_CONSUMERS),
            ["extended", "latest", "redo"],
        )
        self.assertFalse(hasattr(review_route_plan, "CONSUMER_ROUTES"))

    def test_extended_routes_from_its_own_rows_and_refuses_a_bad_inventory(
        self,
    ) -> None:
        self.assertEqual(
            extended_route_candidate_defects(self.reference, self.extended), []
        )

    def test_extended_route_and_protected_synthesis_are_load_bearing(self) -> None:
        extended_mutations = {
            "refusal": (
                "A structural error refuses the plan rather than expanding every source",
                "A structural error expands every source",
            ),
            "authority": (
                "Protected synthesis keeps and reopens",
                "Economy scouting keeps and reopens",
            ),
            "no-licence": (
                "it is not a licence to review less",
                "it means the review is skipped",
            ),
        }
        for label, (old, new) in extended_mutations.items():
            with self.subTest(label=label):
                mutated = self.extended.replace(old, new, 1)
                self.assertNotEqual(mutated, self.extended, label)
                self.assertTrue(
                    extended_route_candidate_defects(self.reference, mutated)
                )
        reference_mutated = self.reference.replace(
            "there is no `route` key", "the `route` key selects an arm", 1
        )
        self.assertNotEqual(reference_mutated, self.reference)
        self.assertTrue(
            extended_route_candidate_defects(reference_mutated, self.extended)
        )

    def test_redo_routes_from_its_own_rows_and_refuses_a_bad_inventory(self) -> None:
        self.assertEqual(redo_route_candidate_defects(self.redo), [])

    def test_redo_route_prior_boundary_and_refusal_are_load_bearing(self) -> None:
        mutations = {
            "route key": (
                "there is no `route` key to supply",
                "a `route` key selects the arm",
            ),
            "prior input": (
                "from route construction and every semantic worker brief",
                "in route construction and every semantic worker brief",
            ),
            "refusal": (
                "**refuses** the plan rather than widening every source",
                "widens every source",
            ),
            "receipt pairing": (
                "one brief per",
                "one brief per source-cluster pair and per",
            ),
            "no-licence": (
                "a refusal is\nnever a licence to review less",
                "a refusal ends the review",
            ),
        }
        for label, (old, new) in mutations.items():
            with self.subTest(label=label):
                mutated = self.redo.replace(old, new, 1)
                self.assertNotEqual(mutated, self.redo, label)
                self.assertTrue(redo_route_candidate_defects(mutated))

    def test_latest_routes_from_its_own_rows_and_refuses_a_bad_inventory(self) -> None:
        self.assertEqual(latest_route_candidate_defects(self.latest), [])

    def test_latest_minimum_scope_and_coverage_are_load_bearing(self) -> None:
        mutations = {
            "route key": (
                "there is no `route` key to supply",
                "a `route` key selects the arm",
            ),
            "minimum source count": (
                "A `latest` plan needs at least two changed sources",
                "A `latest` plan needs one changed source",
            ),
            "mandatory coverage": (
                "Every changed source still receives mandatory C1 and C2 coverage",
                "Every changed source receives",
            ),
            "unsafe expansion": (
                "An unknown, ambiguous, or sensitive source expands to C1 through C5",
                "An unknown source keeps its narrow assignment",
            ),
            "brief multiplicity": (
                "one brief per cluster, never one per source-cluster pair",
                "one brief per source-cluster pair",
            ),
            "refusal": (
                "is **refused**, not silently widened to every cluster",
                "is widened to every cluster",
            ),
            "no-licence": (
                "A refusal is never a licence to review less",
                "A refusal means the review is skipped",
            ),
        }
        for label, (old, new) in mutations.items():
            with self.subTest(label=label):
                mutated = self.latest.replace(old, new, 1)
                self.assertNotEqual(mutated, self.latest, label)
                self.assertTrue(latest_route_candidate_defects(mutated))


REDO_TAXONOMY = frozenset(
    {
        "PERSISTS",
        "WORSENED",
        "IMPROVED",
        "NOT OBSERVED AT THIS REF",
        "REMOVED WITH CODE",
        "VERIFIED RESOLVED",
        "REGRESSION",
        "NEW (in new code)",
        "NEW (in old code)",
        "ADOPTED",
    }
)
PRIOR_AUDIT_OPEN = "Open and read the previous audit in FULL only now"
FRESH_FINDING_FREEZE = "Freeze the fresh finding set"


def redo_fresh_first_defects(text: str) -> list[str]:
    """Return violations of redo's no-prior-content-before-freeze boundary."""
    defects: list[str] = []
    freeze = text.find(FRESH_FINDING_FREEZE)
    prior_open = text.find(PRIOR_AUDIT_OPEN)
    if freeze < 0:
        defects.append("fresh finding freeze is absent")
    if prior_open < 0:
        defects.append("guarded prior-audit read is absent")
    elif freeze < 0 or prior_open < freeze:
        defects.append("prior audit content is exposed before fresh findings freeze")

    collapsed = " ".join(text.split())
    authority_phrases = (
        "Do not open, grep, packetize, summarize, or read its content",
        "A miss invalidates `clean`, records the miss, and triggers one fresh stronger semantic review",
        "candidate prior-ID matches as evidence only",
        "candidate match cannot delete or suppress a frozen current finding",
        "Protected synthesis at the resolved judgment floor",
    )
    defects.extend(
        f"fresh-first authority lost {phrase!r}"
        for phrase in authority_phrases
        if phrase not in collapsed
    )
    defects.extend(
        f"comparison taxonomy lost {status}"
        for status in REDO_TAXONOMY
        if f"**{status}**" not in text
    )
    return defects


class RedoFreshFirstTests(unittest.TestCase):
    """IMPL-06: prior evidence can annotate, never anchor or erase fresh work."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.redo = read(skill_files()["redo-code-review"])

    def test_fresh_first_gate_and_complete_taxonomy_are_present(self) -> None:
        self.assertEqual(redo_fresh_first_defects(self.redo), [])

    def test_exposing_prior_content_before_freeze_reddens(self) -> None:
        mutated = self.redo.replace(
            FRESH_FINDING_FREEZE,
            f"{PRIOR_AUDIT_OPEN}.\n\n{FRESH_FINDING_FREEZE}",
            1,
        )
        self.assertIn(
            "prior audit content is exposed before fresh findings freeze",
            redo_fresh_first_defects(mutated),
        )

    def test_a_candidate_match_cannot_erase_a_fresh_finding(self) -> None:
        mutated = self.redo.replace(
            "cannot delete or suppress a frozen current finding",
            "may replace a frozen current finding",
            1,
        )
        self.assertTrue(
            any(
                "candidate match cannot delete" in defect
                for defect in redo_fresh_first_defects(mutated)
            )
        )

    def test_seeded_miss_and_protected_ownership_are_load_bearing(self) -> None:
        for before, after in (
            ("A miss invalidates `clean`", "A miss preserves `clean`"),
            (
                "Protected\nsynthesis at the resolved judgment floor",
                "Economy\n`economy` synthesis",
            ),
        ):
            with self.subTest(before=before):
                defects = redo_fresh_first_defects(self.redo.replace(before, after, 1))
                self.assertTrue(
                    any("fresh-first authority lost" in defect for defect in defects),
                    defects,
                )


# --- CR-19: every file-split review-area family gets AreaClusterTests' own guard ----
# AreaClusterTests above is the code family's own mechanism, keyed to
# review-areas.md's single-file canonical cluster split. ux-review (18 areas / 4
# files), conversion-review (28 / 5) and legal-review (24 / 6) declare the identical
# file -> range split and got no such check at all: an off-by-one in any declared
# range — the exact drift AreaClusterTests exists to catch for the code family —
# silently drops areas from the review with the suite green, because nothing under
# tests/ mentioned these 15 reference files at all. The family table below is derived
# from filenames on disk, not listed, so a references/foo-review-areas-01-03.md added
# later brings foo under the sweep with no test edit.

REVIEW_AREA_FAMILY_FILE = re.compile(r"^([a-z]+)-review-areas-\d{2}-\d{2}\.md$")
FAMILY_FILE_RANGE = re.compile(r"-areas-(\d{2})-(\d{2})\.md$")
# Heading depth is inconsistent across families (`###` in ux, `####` in
# conversion/legal), so both are matched and the *found* depth is read back rather
# than assumed — a family that later mixed depths would otherwise pass silently.
AREA_HEADING_ANY_DEPTH = re.compile(r"^(#{3,4}) (\d{1,2})\.", re.MULTILINE)
# ux/conversion/legal SKILL.md all declare their ranges with an EN DASH (–), not
# a hyphen; AREA_RANGE above is ASCII-only by design for the code family's prose
# examples, so reusing it here would silently return zero ranges for all three and
# pass green while measuring nothing — the exact trap CR-19's own finding named. The
# trailing `(?!\.md)` keeps the same declaration line's own filename
# (`ux-review-areas-01-04.md`) from being read as a second, zero-padded range: every
# family's filename range is immediately followed by `.md`, the human-readable range
# immediately before it never is.
DECLARED_AREA_RANGE = re.compile(r"\b(\d{1,2})[-–](\d{1,2})\b(?!\.md)")
FRONTMATTER_AREA_COUNT = re.compile(r"Defaults to all (\d+) areas")
# A family name `REVIEW_AREA_FAMILY_FILE` can express is one lowercase token, so this
# is the same derivation read from the skill side: `ux-review` -> `ux`, while
# `extended-code-review` and `redo-code-review` do not match and are not subjects.
SINGLE_TOKEN_REVIEW_SKILL = re.compile(r"^([a-z]+)-review$")


def review_area_families() -> dict[str, list[Path]]:
    """{family: [area files]} derived from references/*-review-areas-*.md filenames."""
    families: dict[str, list[Path]] = {}
    for path in sorted(REFERENCES.glob("*-review-areas-*.md")):
        match = REVIEW_AREA_FAMILY_FILE.match(path.name)
        if match:
            families.setdefault(match.group(1), []).append(path)
    return families


def file_heading_numbers(text: str) -> tuple[str, list[int]]:
    """(heading marker actually used, area numbers found) for one area file."""
    matches = AREA_HEADING_ANY_DEPTH.findall(text)
    markers = {marker for marker, _ in matches}
    marker = next(iter(markers)) if len(markers) == 1 else ""
    return marker, [int(number) for _, number in matches]


def declared_area_ranges(text: str) -> list[tuple[int, int]]:
    """Every `start-end` or `start–end` pair on a line that mentions an area file."""
    return [
        (int(match.group(1)), int(match.group(2)))
        for line in text.splitlines()
        if "area" in line.lower()
        for match in DECLARED_AREA_RANGE.finditer(line)
    ]


class ReviewAreaFamilyFileTests(unittest.TestCase):
    """CR-19: generalises AreaClusterTests' guard to every review-area family split
    across `references/{family}-review-areas-*.md` files, keyed by the filenames on
    disk rather than a hardcoded family list.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.families = review_area_families()

    def test_a_family_is_actually_derived(self) -> None:
        """Vacuity guard: an empty family table would make every per-family
        assertion below vacuously true, proving nothing."""
        self.assertTrue(
            self.families,
            "review_area_families() found no references/*-review-areas-*.md files",
        )

    def test_each_familys_headings_run_contiguously_across_its_files(self) -> None:
        for family, paths in self.families.items():
            with self.subTest(family=family):
                numbers: list[int] = []
                markers: set[str] = set()
                for path in paths:
                    marker, found = file_heading_numbers(read(path))
                    self.assertTrue(
                        found, f"{path.name} declares no numbered area headings"
                    )
                    self.assertNotEqual(
                        marker,
                        "",
                        f"{path.name} mixes heading depths on its own area headings",
                    )
                    markers.add(marker)
                    numbers.extend(found)
                self.assertEqual(
                    len(markers),
                    1,
                    f"{family}'s area files use more than one heading depth: "
                    f"{sorted(markers)}",
                )
                self.assertEqual(
                    sorted(numbers),
                    list(range(1, len(numbers) + 1)),
                    f"{family}'s area headings across its files are not a "
                    "contiguous 1..N run with no gap and no duplicate",
                )

    def test_each_files_own_heading_range_matches_its_filename_range(self) -> None:
        for family, paths in self.families.items():
            for path in paths:
                with self.subTest(family=family, file=path.name):
                    match = FAMILY_FILE_RANGE.search(path.name)
                    assert match is not None
                    declared = (int(match.group(1)), int(match.group(2)))
                    _, found = file_heading_numbers(read(path))
                    self.assertTrue(found, f"{path.name} declares no area headings")
                    self.assertEqual(
                        (min(found), max(found)),
                        declared,
                        f"{path.name}'s own heading range does not match the range "
                        "its filename declares — a heading moved between files",
                    )

    def test_each_skills_declared_ranges_tile_its_family_exactly(self) -> None:
        for family, paths in self.families.items():
            skill = f"{family}-review"
            with self.subTest(family=family, skill=skill):
                self.assertIn(
                    skill,
                    skill_files(),
                    f"no installed skill named {skill} for derived family {family}",
                )
                area_count = max(
                    number
                    for path in paths
                    for number in file_heading_numbers(read(path))[1]
                )
                text = read(skill_files()[skill])
                ranges = sorted(declared_area_ranges(text))
                self.assertTrue(
                    ranges, f"{skill}/SKILL.md declares no start-end area ranges"
                )
                expected_start = 1
                for start, end in ranges:
                    self.assertEqual(
                        start,
                        expected_start,
                        f"{skill} declares {start}-{end}, leaving a gap or overlap "
                        f"before it",
                    )
                    self.assertLessEqual(
                        start, end, f"{skill} declares an inverted range {start}-{end}"
                    )
                    expected_start = end + 1
                self.assertEqual(
                    expected_start - 1,
                    area_count,
                    f"{skill}'s declared ranges end at {expected_start - 1} but its "
                    f"own area files define {area_count} areas — the last declared "
                    "range silently drops the rest",
                )

    def test_each_skills_frontmatter_area_count_matches_its_family(self) -> None:
        for family, paths in self.families.items():
            skill = f"{family}-review"
            with self.subTest(family=family, skill=skill):
                area_count = max(
                    number
                    for path in paths
                    for number in file_heading_numbers(read(path))[1]
                )
                text = read(skill_files()[skill])
                match = FRONTMATTER_AREA_COUNT.search(text)
                self.assertIsNotNone(
                    match, f"{skill}/SKILL.md's frontmatter states no area count"
                )
                assert match is not None
                self.assertEqual(int(match.group(1)), area_count)

    def test_narrowing_one_declared_range_reddens_the_tiling_check(self) -> None:
        """The revert probe this card's DoD asks for, run in-process: shrinking one
        family's last declared range by one area must fail the tiling check for
        that family alone."""
        for family in self.families:
            skill = f"{family}-review"
            with self.subTest(family=family):
                text = read(skill_files()[skill])
                ranges = sorted(declared_area_ranges(text))
                last_start, last_end = ranges[-1]
                narrowed = re.sub(
                    rf"\b{last_start}[-–]{last_end}\b",
                    f"{last_start}-{last_end - 1}",
                    text,
                    count=1,
                )
                self.assertNotEqual(narrowed, text)
                narrowed_ranges = sorted(declared_area_ranges(narrowed))
                self.assertNotEqual(narrowed_ranges, ranges)


class ReviewAreaSplitCompletenessTests(unittest.TestCase):
    """IV-15: a multi-area review skill keeps its per-area checklist in its family's
    `references/{family}-review-areas-{NN}-{NN}.md` files, never inline in SKILL.md.

    This replaces the exclusion class that recorded `vault-review` as the one family
    deliberately left inline. That reason had stopped being true: the skill carried
    12,023 B of checklist — 40% of its SKILL.md — on every invocation, four other
    multi-area review skills had already split theirs, and the exemption entry that
    covered the overflow claimed there was "no equivalent restatement left to cut".
    Both assertions below derive their subject set, so the family that splits next is
    covered the moment its files exist and no skill is named here at all.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.families = review_area_families()
        # A single-token family name is what `REVIEW_AREA_FAMILY_FILE` can express, and
        # a frontmatter area count is what makes a skill multi-area. `extended-code-review`
        # and `redo-code-review` state an area count too and are excluded by the name
        # shape alone — correctly: their inventory is the shared
        # `references/review-areas.md`, which is a different mechanism with its own
        # guard in `AreaClusterTests`.
        cls.multi_area = {
            match.group(1): skill
            for skill, path in skill_files().items()
            if (match := SINGLE_TOKEN_REVIEW_SKILL.match(skill))
            and FRONTMATTER_AREA_COUNT.search(read(path))
        }

    def test_the_multi_area_subject_set_is_actually_derived(self) -> None:
        """Vacuity guard: an empty subject set makes both assertions below silent."""
        self.assertTrue(
            self.multi_area,
            "no `{family}-review` skill states a frontmatter area count; the "
            "derivation below measures nothing",
        )

    def test_every_multi_area_review_skill_is_a_derived_family(self) -> None:
        for family, skill in sorted(self.multi_area.items()):
            with self.subTest(family=family, skill=skill):
                self.assertIn(
                    family,
                    self.families,
                    f"{skill} states a frontmatter area count but has no "
                    f"references/{family}-review-areas-*.md files; its per-area "
                    "checklist is inline on every invocation",
                )

    def test_no_multi_area_skill_restates_its_checklist_inline(self) -> None:
        for family, skill in sorted(self.multi_area.items()):
            paths = self.families.get(family, [])
            if not paths:
                continue
            area_count = max(
                number
                for path in paths
                for number in file_heading_numbers(read(path))[1]
            )
            inline = AREA_HEADING_ANY_DEPTH.findall(read(skill_files()[skill]))
            with self.subTest(family=family, skill=skill):
                self.assertLess(
                    len(inline),
                    area_count,
                    f"{skill}/SKILL.md carries {len(inline)} numbered area headings "
                    f"against a family of {area_count} areas — the checklist the area "
                    "files hold is restated inline, which is what IV-15 measured",
                )

    def test_re_inlining_a_familys_checklist_reddens_the_inline_guard(self) -> None:
        """Non-vacuity, run against the real files rather than a fixture: appending a
        family's own area files back into its SKILL.md text must break the assertion
        above for that family."""
        for family, skill in sorted(self.multi_area.items()):
            paths = self.families.get(family, [])
            if not paths:
                continue
            area_count = max(
                number
                for path in paths
                for number in file_heading_numbers(read(path))[1]
            )
            re_inlined = "\n".join(
                [read(skill_files()[skill])] + [read(path) for path in paths]
            )
            with self.subTest(family=family, skill=skill):
                self.assertGreaterEqual(
                    len(AREA_HEADING_ANY_DEPTH.findall(re_inlined)),
                    area_count,
                )


class OmissionTests(unittest.TestCase):
    """Property 4 — finding identity survives every hop of a real fixture chain.

    The chain is three source reports from three families (code review, UX review, vault
    review), one guide planning all four of their findings, one implementation report and
    one verification. The last source finding is the one the omission case drops.
    """

    CHAIN = FIXTURES / "lifecycle-chain"
    DROPPED_FINDING = "docs/audits/vault-review-20260802-1220.md#VAULT-01"
    DROPPED_CARD = "IMPL-04"
    SCOPE_REF = f", `{DROPPED_FINDING}`"
    # The fixture chain's own guide, named exactly rather than globbed: IV-01
    # measured that a wildcard `.glob("*impl-guide*.md")` narrowed to one result
    # by `next(...)` is a lifecycle-glob-selector offense whatever it filters
    # by, and this chain carries exactly one guide under `docs/impl-guides`.
    GUIDE_FILENAME = "closure-impl-guide-20260802-1230.md"

    def guide_of(self, analysis: Any) -> Any:
        return next(artifact for artifact in analysis.artifacts if artifact.cards)

    def test_the_chain_is_internally_lossless(self) -> None:
        analysis = GUARD.analyze(self.CHAIN)

        self.assertEqual(analysis.errors, [])
        self.assertEqual(GUARD.open_findings(analysis), [])

    def test_every_source_finding_reaches_the_downstream_scope(self) -> None:
        analysis = GUARD.analyze(self.CHAIN)
        guide = self.guide_of(analysis)
        cards = {card.key for card in guide.cards}

        self.assertEqual(
            {source for card in guide.cards for source in card.sources},
            analysis.findings,
            "a source finding lost its card between review and guide",
        )
        self.assertEqual(
            set(GUARD._extract_refs(guide.handoff["Scope"])),
            analysis.findings,
            "a source finding is missing from the guide's Handoff Scope",
        )
        for artifact in analysis.artifacts:
            if artifact.results:
                self.assertEqual(set(artifact.results), cards)
                self.assertEqual(
                    set(GUARD._extract_refs(artifact.handoff["Scope"])), cards
                )
            if artifact.verifications:
                self.assertEqual(set(artifact.verifications), cards)
                self.assertEqual(
                    set(GUARD._extract_refs(artifact.handoff["Scope"])), cards
                )

    def test_a_finding_left_out_of_the_guide_stays_open(self) -> None:
        """An unplanned finding must surface as open, never as quietly resolved."""
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_chain(Path(directory))
            guide = root / "docs/impl-guides" / self.GUIDE_FILENAME
            text = read(guide)
            card = re.search(
                rf"### {self.DROPPED_CARD}:.*?(?=\n### |\n## )", text, re.DOTALL
            )
            assert card is not None
            guide.write_text(
                text.replace(card.group(0), "").replace(self.SCOPE_REF, ""),
                encoding="utf-8",
            )
            self.drop_card_rows(root, self.DROPPED_CARD)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                GUARD.open_findings(analysis),
                [("unplanned", self.DROPPED_FINDING, "no guide")],
            )

    def test_dropping_a_scope_ref_is_rejected_rather_than_ignored(self) -> None:
        """Non-vacuity: the Scope rule is enforced, so the chain above proves something."""
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_chain(Path(directory))
            guide = root / "docs/impl-guides" / self.GUIDE_FILENAME
            guide.write_text(read(guide).replace(self.SCOPE_REF, ""), encoding="utf-8")

            errors = GUARD.analyze(root).errors

            self.assertTrue(
                any("Scope exact refs differ" in error for error in errors), errors
            )

    def copy_chain(self, root: Path) -> Path:
        for source in sorted(self.CHAIN.rglob("*.md")):
            target = root / source.relative_to(self.CHAIN)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(read(source), encoding="utf-8")
        return root

    def drop_card_rows(self, root: Path, card: str) -> None:
        """Remove one card's rows from the downstream reports, Scope included."""
        for path in sorted((root / "docs/impl-guides").glob("*.md")):
            text = read(path)
            if f"#{card}`" not in text:
                continue
            kept = [
                line
                for line in text.splitlines()
                if not (line.startswith("|") and f"#{card}`" in line)
            ]
            path.write_text(
                "\n".join(kept).replace(f",{card}}}", "}") + "\n", encoding="utf-8"
            )


# --- Property 5: shared-rule wiring -------------------------------------------------
# One self-contained block — constants, helpers, tests — for the version-display rule.

VERSION_DISPLAY_REF = re.compile(r"references/version-display\.md")
DISPLAY_TARGET = re.compile(r"display target\s*:\**\s*\S", re.IGNORECASE)
TARGET_LABEL = re.compile(r"display target\s*:.*", re.IGNORECASE)


def skill_texts(root: Path = ROOT) -> dict[str, str]:
    """Every `*/SKILL.md` under `root`, keyed by skill name — discovered, never listed."""
    return {path.parent.name: read(path) for path in sorted(root.glob("*/SKILL.md"))}


def citation_paragraphs(
    text: str, reference: re.Pattern[str]
) -> list[tuple[int, str, str]]:
    """(1-based line number, citing line, whole paragraph) for each line naming `reference`.

    The window is the Markdown paragraph holding the citing line rather than the raw
    line, because a soft wrap renders as one line: where an author breaks a citation
    must not decide whether the rule holds. `design-prototype` writes its target on the
    source line under the citation and is the measured case for that.
    """
    lines = text.splitlines()
    found: list[tuple[int, str, str]] = []
    for index, line in enumerate(lines):
        if not reference.search(line):
            continue
        start, end = index, index
        while start > 0 and lines[start - 1].strip():
            start -= 1
        while end + 1 < len(lines) and lines[end + 1].strip():
            end += 1
        found.append((index + 1, line.strip(), "\n".join(lines[start : end + 1])))
    return found


def version_display_defects(skills: dict[str, str]) -> dict[str, str]:
    """One message per skill whose version-display wiring the shared rule would reject.

    Derived from the citation, never from a list of today's skills: the sweep judges
    whatever `skill_texts` discovers, so a skill added tomorrow is covered the moment it
    exists. `references/version-display.md` calls itself a "Shared procedure for every
    skill" and requires each one to name "its own target on the line that cites this
    file", so both halves are checked — exactly one citation, and a target on it.
    """
    defects: dict[str, str] = {}
    for skill, text in sorted(skills.items()):
        citations = citation_paragraphs(text, VERSION_DISPLAY_REF)
        if len(citations) != 1:
            defects[skill] = (
                f"{skill}/SKILL.md cites references/version-display.md "
                f"{len(citations)} time(s); the shared rule needs exactly one citation "
                "per skill so it keeps one home"
            )
            continue
        number, line, paragraph = citations[0]
        if not DISPLAY_TARGET.search(paragraph):
            defects[skill] = (
                f"{skill}/SKILL.md:{number} cites references/version-display.md "
                f"without naming a display target: {line!r}. "
                "version-display.md:14-15 requires each skill to name its own target "
                "on the line that cites the file"
            )
    return defects


class SharedRuleWiringTests(unittest.TestCase):
    """Property 5 — every skill wires the shared version-display rule as the rule demands.

    `CR-06` found one runtime rule living in three diverging forms; `IV-01` measured the
    four skills that cited the extracted reference while naming no display target, which
    left the rule under-specified for them at run time. Nothing here enumerates skills:
    the sweep starts from the citation and reads whatever the glob finds, because the
    failure mode this repository keeps paying for is a guard narrower than its invariant.
    """

    def test_every_skill_cites_the_version_display_rule_exactly_once(self) -> None:
        texts = skill_texts()
        self.assertTrue(texts, "no SKILL.md discovered; the sweep would be vacuous")
        for skill, text in sorted(texts.items()):
            with self.subTest(skill=skill):
                citations = citation_paragraphs(text, VERSION_DISPLAY_REF)
                self.assertEqual(
                    len(citations),
                    1,
                    f"{skill}/SKILL.md names references/version-display.md on "
                    f"{[number for number, _, _ in citations]}; the shared procedure "
                    "belongs to every skill exactly once",
                )

    def test_every_version_display_citation_names_a_display_target(self) -> None:
        defects = version_display_defects(skill_texts())
        self.assertEqual(defects, {}, "\n".join(defects.values()))

    def test_dropping_any_one_target_reddens_the_sweep(self) -> None:
        """Non-vacuity, once per skill: every citation carries the rule, not just one.

        Probing a single skill would prove only that one line is load-bearing — the
        narrow-guard shape twice recorded in this repository's Gotchas. The four skills
        `IV-01` named are covered here by construction, along with the other fourteen.
        """
        texts = skill_texts()
        for skill in sorted(texts):
            with self.subTest(skill=skill):
                probed = dict(texts)
                probed[skill] = TARGET_LABEL.sub("", texts[skill])
                self.assertEqual(
                    set(version_display_defects(probed)),
                    {skill},
                    f"removing the display target from {skill} left the sweep quiet, "
                    "or moved another skill with it",
                )

    def test_a_skill_that_skips_or_repeats_the_citation_is_flagged(self) -> None:
        """The other half of the rule: one home per skill, never zero and never two."""
        cases = {
            "silent": "# Probe\n\nDisplay the toolkit version somewhere.\n",
            "twice": (
                "# Probe\n\n"
                "**Version display:** follow `references/version-display.md`; "
                "display target: `**Toolkit version:**` in the report metadata.\n\n"
                "Also follow `references/version-display.md`; "
                "display target: `**Toolkit version:**` at the start of output.\n"
            ),
        }
        for skill, text in cases.items():
            with self.subTest(skill=skill):
                defect = version_display_defects({skill: text}).get(skill, "")
                self.assertIn("exactly one citation", defect)

    def test_a_target_written_above_the_citation_still_counts(self) -> None:
        """The window is the paragraph, so the author's line breaks stay cosmetic."""
        text = (
            "# Probe\n\n"
            "**Display target:** `**Toolkit version:**` in the report metadata.\n"
            "**Version display:** follow `references/version-display.md`.\n"
        )
        self.assertEqual(version_display_defects({"probe": text}), {})

    def test_a_new_skill_citing_the_rule_without_a_target_reddens_the_sweep(
        self,
    ) -> None:
        """The DoD's non-vacuity case, run through discovery rather than a written list:
        a twentieth skill dropped next to the real ones must be caught unaided."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for skill, text in skill_texts().items():
                (root / skill).mkdir()
                (root / skill / "SKILL.md").write_text(text, encoding="utf-8")
            scratch = root / "scratch-review"
            scratch.mkdir()
            (scratch / "SKILL.md").write_text(
                "---\n"
                "name: scratch-review\n"
                "description: probe\n"
                "---\n"
                "\n"
                "# Scratch Review\n"
                "\n"
                "Follow `references/version-display.md` and "
                "`references/review-lifecycle.md`.\n",
                encoding="utf-8",
            )

            defects = version_display_defects(skill_texts(root))

            self.assertEqual(set(defects), {"scratch-review"})
            self.assertIn("scratch-review/SKILL.md:8", defects["scratch-review"])


# --- Property 6: expected-effect obligation ------------------------------------------
# One self-contained block — constants, helpers, tests — for the obligation
# `references/review-lifecycle.md` puts on every report that mints findings, and for the
# substance of the one skill that measures whether an effect landed.

FINDINGS_SHAPE = re.compile(r"^##\s+Findings\b")
EXPECTED_EFFECTS_SHAPE = re.compile(r"^##\s+Expected effects\b")
EFFECTS_HEADING_LINE = re.compile(r"^##[ \t]+Expected effects\b.*$", re.MULTILINE)

OUTCOME_SKILL = "outcome-review"
DETECTION_CLASSES_HEADING = "## Detection classes"
CLASS_HEADING = re.compile(r"^###\s+Class\s+(\S+)")
MEASURED_CASES = {"A": "CR-38", "B": "OP-03", "C": "CR-39"}


def findings_emitters(skills: dict[str, str]) -> dict[str, str]:
    """Skill -> the `## Findings` heading its report template documents.

    Keyed on a heading `documented_shapes` reads, never on the words appearing somewhere
    in the file. That is the correct discrimination in three directions the lifecycle
    cares about: `merge-reviews` and `open-threads` document `## Finding projection` and
    mint no finding, so they carry no obligation; `impl-guide` and `start-impl` document
    cards and card results, so they document neither shape; and a skill that merely
    mentions `## Findings` mid-sentence has documented no template at all. Matching is
    case-sensitive because the guard's own literal is, so a heading it would not parse is
    a heading this sweep must not accept either.
    """
    found: dict[str, str] = {}
    for skill, text in sorted(skills.items()):
        heading = next(
            (shape for shape in documented_shapes(text) if FINDINGS_SHAPE.match(shape)),
            None,
        )
        if heading is not None:
            found[skill] = heading
    return found


def expected_effect_defects(skills: dict[str, str]) -> dict[str, str]:
    """One message per skill whose findings template carries no expected-effects section.

    Derived from the template, never from a list of today's emitting skills: the sweep
    judges whatever `skill_texts` discovers, so a skill added tomorrow is covered the
    moment it exists. This is the `IMPL-24` shape written as a guard — a citation of the
    lifecycle can survive intact while the obligation it carries quietly does not, and
    nothing downstream can tell the difference, because a report emitted from a template
    with no `## Expected effects` section is a report `outcome-review` can only classify
    as defective after the fact.
    """
    defects: dict[str, str] = {}
    for skill, heading in findings_emitters(skills).items():
        shapes = documented_shapes(skills[skill])
        if any(EXPECTED_EFFECTS_SHAPE.match(shape) for shape in shapes):
            continue
        defects[skill] = (
            f"{skill}/SKILL.md documents {heading!r} and no '## Expected effects' "
            "heading; review-lifecycle.md binds one expected-effect row to every emitted "
            "finding, so reports written from this template mint findings with nothing "
            "falsifiable attached and close on conformance alone"
        )
    return defects


def subsection_blocks(
    text: str, heading: str, pattern: re.Pattern[str]
) -> dict[str, tuple[str, list[str]]]:
    """key -> (the `### ` heading line as written, its body lines) under one `## ` heading.

    The one traversal `detection_classes` and `subsections` both need. They had been two
    near-copies with subtly different bodies — one normalizing whitespace and stripping
    emphasis, one not — which is the split that lets a document satisfy one sweep and
    escape the other (`…-verify-report-20260804-2256.md#IV-24`). The difference that is
    real is what each caller does with a block, so that is what stays at the call sites;
    the walk itself is shared.

    `section` ends at the next `## ` heading, so `### ` subsections stay inside it and the
    surrounding procedure stays out. Losing the parent heading, or a subsection under it,
    drops the corresponding key rather than passing quietly.
    """
    collected: dict[str, tuple[str, list[str]]] = {}
    current: str | None = None
    for line in section(text, heading):
        match = pattern.match(line.strip())
        if match:
            current = match.group(1)
            collected.setdefault(current, (line, []))
            continue
        if current is not None:
            collected[current][1].append(line)
    return collected


def detection_classes(text: str) -> dict[str, tuple[str, str]]:
    """Class -> (its `### Class X` heading line, its body) under `## Detection classes`."""
    return {
        name: (heading, "\n".join(body))
        for name, (heading, body) in subsection_blocks(
            text, DETECTION_CLASSES_HEADING, CLASS_HEADING
        ).items()
    }


def detection_class_bodies(text: str) -> dict[str, str]:
    return {name: body for name, (_, body) in detection_classes(text).items()}


def detection_class_defects(text: str) -> dict[str, str]:
    """One message per detection class `outcome-review` no longer carries with its case.

    Case identifiers, not sentences: pinning the prose verbatim would block legitimate
    editing while proving nothing about the content. `CR-38`, `OP-03`, and `CR-39` are
    the three closures `OP-01` actually measured, one per class, and they are what makes
    each class a demonstrated detection rather than a category name.
    """
    bodies = detection_class_bodies(text)
    defects: dict[str, str] = {}
    for name, case in sorted(MEASURED_CASES.items()):
        if name not in bodies:
            defects[name] = (
                f"{OUTCOME_SKILL}/SKILL.md documents no '### Class {name}' under "
                f"'{DETECTION_CLASSES_HEADING}'; without it the skill names an outcome "
                "vocabulary it cannot demonstrate"
            )
            continue
        if case not in bodies[name]:
            defects[name] = (
                f"{OUTCOME_SKILL}/SKILL.md class {name} no longer names its measured "
                f"case {case}; the worked case is the evidence that the class detects "
                "something real, and OP-01 measured exactly these three"
            )
    return defects


class ExpectedEffectWiringTests(unittest.TestCase):
    """Property 6 — the expected-effect obligation reaches every skill that mints findings.

    `OP-01` named the risk before the obligation shipped: an expected-effect field is the
    kind of rule that decays into ritual. Two decay paths are guarded here. A skill added
    later can ship a `## Findings` template with no `## Expected effects` section — the
    `IMPL-24` shape, where the citation survived and the obligation it carried did not —
    so the sweep starts from whatever `skill_texts` discovers rather than from a written
    list. And `outcome-review`'s three detection classes with their measured cases are the
    anti-ritual substance of the whole change; an ordinary editorial round could trim them
    out and, without the pin below, nothing would notice.
    """

    def test_every_findings_emitting_skill_documents_expected_effects(self) -> None:
        texts = skill_texts()
        self.assertTrue(texts, "no SKILL.md discovered; the sweep would be vacuous")
        defects = expected_effect_defects(texts)
        self.assertEqual(defects, {}, "\n".join(defects.values()))

    def test_dropping_the_section_from_any_one_emitter_reddens_the_sweep(self) -> None:
        """Non-vacuity, once per emitting skill: every section carries the rule.

        Probing a single skill would prove only that one heading is load-bearing — the
        narrow-guard shape this repository has now paid for three times. Looping the whole
        discovered set is also what makes a literal list unnecessary: if the predicate ever
        stopped seeing skill X, X's own probe would leave the sweep quiet and go red here.
        """
        texts = skill_texts()
        emitters = findings_emitters(texts)
        self.assertIn(
            OUTCOME_SKILL,
            emitters,
            "the skill that measures effect must itself emit findings; an empty or "
            "shrunken emitting set would make the sweep above pass with no subjects",
        )
        for skill in sorted(emitters):
            with self.subTest(skill=skill):
                probed = dict(texts)
                probed[skill] = EFFECTS_HEADING_LINE.sub("", texts[skill])
                self.assertEqual(
                    set(expected_effect_defects(probed)),
                    {skill},
                    f"removing the expected-effects heading from {skill} left the sweep "
                    "quiet, or moved another skill with it",
                )

    def test_the_predicate_separates_a_compliant_probe_from_a_bare_findings_one(
        self,
    ) -> None:
        """The discrimination itself, on documents small enough to read at a glance."""
        bare = "# Probe\n\n## Findings\n\n| ID | Severity |\n|---|---|\n"
        complete = (
            bare + "\n## Expected effects\n\n| Finding | Observable |\n|---|---|\n"
        )
        self.assertIn("bare", expected_effect_defects({"bare": bare}))
        self.assertEqual(expected_effect_defects({"complete": complete}), {})

    def test_a_projection_only_skill_is_never_asked_for_expected_effects(self) -> None:
        """`## Finding projection` mints nothing, so the obligation must not reach it."""
        emitters = findings_emitters(skill_texts())
        for skill in ("merge-reviews", "open-threads"):
            with self.subTest(skill=skill):
                self.assertNotIn(skill, emitters)
        projection = "# Probe\n\n## Finding projection\n\n| ID | Source |\n|---|---|\n"
        self.assertEqual(expected_effect_defects({"projection": projection}), {})

    def test_a_card_only_skill_is_never_asked_for_expected_effects(self) -> None:
        """`impl-guide` and `start-impl` document cards and card results, not findings, in the
        template each writes about *itself*. This does not contradict CR-31's fix: `impl-guide`
        Step 1.1 separately instructs saving a *different* report (`operator-findings-*.md`) that
        does mint findings, and `OperatorFindingsEffectsObligationTests` below keys the effects
        obligation on that instructed report rather than on this heading-based predicate."""
        emitters = findings_emitters(skill_texts())
        for skill in ("impl-guide", "start-impl"):
            with self.subTest(skill=skill):
                self.assertNotIn(skill, emitters)

    def test_a_prose_mention_of_the_heading_creates_no_obligation(self) -> None:
        """`documented_shapes` reads headings, which is the right discrimination: naming
        the section inside a sentence documents no template and binds nothing."""
        prose = (
            "# Probe\n\n"
            "A merge report reads the `## Findings` rows of every source report and "
            "restates them; it emits none of its own.\n"
        )
        self.assertEqual(findings_emitters({"prose": prose}), {})
        self.assertEqual(expected_effect_defects({"prose": prose}), {})

    def test_an_expected_effect_table_column_cannot_stand_in_for_the_section(
        self,
    ) -> None:
        """`vault-review` has a bot-config table column literally headed `Expected effect`
        — an unrelated concept. A substring predicate would read it as compliance; a
        heading predicate does not, and this asserts the difference on the real file."""
        text = read(skill_files()["vault-review"])
        self.assertIn("| Expected effect |", text)
        probed = EFFECTS_HEADING_LINE.sub("", text)
        self.assertIn("Expected effect", probed)
        self.assertIn("vault-review", expected_effect_defects({"vault-review": probed}))

    def test_outcome_review_keeps_every_detection_class_and_its_measured_case(
        self,
    ) -> None:
        """The pin's own subject set is checked against disk before the pin is applied.

        `detection_class_defects` iterates `MEASURED_CASES`, so emptying or shrinking that
        constant would leave it with nothing to report and the pin would pass with zero
        subjects — the "sweep listing only already-clean files" shape, moved into a
        constant. An adversarial probe found exactly that hole here, so the class set is
        derived from the file and compared both ways: a class trimmed out fails, and a
        class added without recording the case it detected fails too, which is the
        pressure this round exists to apply.
        """
        text = read(skill_files()[OUTCOME_SKILL])
        self.assertEqual(
            set(detection_classes(text)),
            set(MEASURED_CASES),
            f"the detection classes under '{DETECTION_CLASSES_HEADING}' and the classes "
            "pinned with a measured case have diverged; every class needs the closure it "
            "was demonstrated on, or it is a category name with nothing behind it",
        )
        defects = detection_class_defects(text)
        self.assertEqual(defects, {}, "\n".join(defects.values()))

    def test_dropping_any_one_detection_class_reddens_the_substance_sweep(self) -> None:
        """Non-vacuity for the pin, once per class: each heading is load-bearing alone."""
        text = read(skill_files()[OUTCOME_SKILL])
        classes = detection_classes(text)
        for name in sorted(MEASURED_CASES):
            with self.subTest(detection_class=name):
                self.assertIn(name, classes, f"nothing to probe: class {name} is gone")
                probed = text.replace(f"{classes[name][0]}\n", "")
                self.assertEqual(
                    set(detection_class_defects(probed)),
                    {name},
                    f"removing '### Class {name}' left the substance sweep quiet, or "
                    "moved another class with it",
                )

    def test_dropping_any_one_measured_case_reddens_the_substance_sweep(self) -> None:
        """The other half: a class kept as a category name with its case paraphrased away
        is the exact ritual `OP-01` warned the obligation would decay into."""
        text = read(skill_files()[OUTCOME_SKILL])
        bodies = detection_class_bodies(text)
        for name, case in sorted(MEASURED_CASES.items()):
            with self.subTest(detection_class=name, case=case):
                self.assertIn(name, bodies, f"nothing to probe: class {name} is gone")
                probed = text.replace(
                    bodies[name], bodies[name].replace(case, "{a ref}")
                )
                self.assertEqual(
                    set(detection_class_defects(probed)),
                    {name},
                    f"class {name} passed the pin with {case} paraphrased away",
                )


class ImplVerifyExpectedEffectReadHowContractTests(unittest.TestCase):
    """Prospective contract for self-contained IV measurements in the live template."""

    MARKDOWN_BLOCK = re.compile(r"```markdown\n(.*?)\n```", re.DOTALL)
    COMMAND = re.compile(
        r"`(?:[A-Z][A-Z0-9_]*=[^` ]+\s+)*(?:python3|python|npm|npx|node|pytest|"
        r"bash|sh|cargo|go|make)\b[^`]*`"
    )
    MANUAL_OBSERVATION = re.compile(
        r"^Manual observation — [^:]+: .*\bindependent verifier\b.*\breads?\b",
        re.IGNORECASE,
    )
    VAGUE = re.compile(
        r"\b(?:run|read|check|inspect) (?:that|this) (?:test|contract|result|output)\b",
        re.IGNORECASE,
    )

    @classmethod
    def _template(cls) -> str:
        text = read(skill_files()["impl-verify"])
        templates = [
            block
            for block in cls.MARKDOWN_BLOCK.findall(text)
            if any(FINDINGS_SHAPE.match(line) for line in block.splitlines())
            and any(EXPECTED_EFFECTS_SHAPE.match(line) for line in block.splitlines())
            and "## Handoff" in {line.strip() for line in block.splitlines()}
        ]
        if len(templates) != 1:
            raise AssertionError(
                "impl-verify/SKILL.md must carry exactly one fenced report template with "
                "Findings, Expected effects, and Handoff sections"
            )
        return templates[0]

    @staticmethod
    def _effects_table(template: str) -> tuple[list[str], list[dict[str, str]]]:
        lines = section(template, "## Expected effects")
        table = [line.strip() for line in lines if line.strip().startswith("|")]
        if len(table) < 3:
            return [], []

        def split(line: str) -> list[str]:
            return [cell.strip() for cell in line.strip("|").split("|")]

        header = split(table[0])
        rows = [dict(zip(header, split(line), strict=True)) for line in table[2:]]
        return header, rows

    @classmethod
    def _defects(cls, template: str) -> dict[str, str]:
        header, rows = cls._effects_table(template)
        if header != ["Finding", "Observable", "Read how", "Value at emission"]:
            return {"table": "Expected effects must keep its four-column shape"}
        defects: dict[str, str] = {}
        for row in rows:
            finding = row["Finding"].rsplit("#", 1)[-1].rstrip("`")
            read_how = row["Read how"]
            exact_command = bool(cls.COMMAND.search(read_how))
            named_manual = bool(cls.MANUAL_OBSERVATION.search(read_how))
            reasons: list[str] = []
            if cls.VAGUE.search(read_how) or not (exact_command or named_manual):
                reasons.append("no exact command or named manual observation")
            if "fresh disposable root" in row["Observable"].lower() and not (
                "Create a fresh disposable root from" in read_how
                and "tests/fixtures/" in read_how
            ):
                reasons.append("missing exact fresh root/fixture setup")
            if reasons:
                defects[finding] = "; ".join(reasons)
        return defects

    def test_live_template_and_semantic_mutations(self) -> None:
        template = self._template()
        header, rows = self._effects_table(template)
        self.assertEqual(
            header, ["Finding", "Observable", "Read how", "Value at emission"]
        )
        self.assertEqual(self._defects(template), {})
        self.assertTrue(any(self.COMMAND.search(row["Read how"]) for row in rows))
        self.assertTrue(
            any(
                self.MANUAL_OBSERVATION.search(row["Read how"])
                and not self.COMMAND.search(row["Read how"])
                for row in rows
            )
        )

        command = "`npm test -- tests/users.validation.test.ts`"
        vague = template.replace(command, "Run that test", 1)
        self.assertEqual(set(self._defects(vague)), {"IV-01"})

        setup = "Create a fresh disposable root from `tests/fixtures/auth-root`, then "
        missing_setup = template.replace(setup, "In the existing checkout, ", 1)
        self.assertEqual(set(self._defects(missing_setup)), {"IV-03"})

        wording_control = template.replace(
            "record both values.", "record both values!", 1
        )
        self.assertNotEqual(wording_control, template)
        self.assertEqual(self._defects(wording_control), {})


# --- OP-03: historical Class-B measurements must have a convergent repair locus -----

CLASS_B_HEADING = "### Class B — closed correctly, observable unchanged"
LEGACY_EFF_HEADING = "## Legacy historical-only EFF handoff"
LEGACY_EFFECT_REPORT = (
    "docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md"
)
PROSPECTIVE_CARD = (
    "docs/impl-guides/"
    "operator-findings-20260807-1423-design-prototype-comment-controls-"
    "impl-guide-20260807-1423.md#IMPL-03"
)
PROSPECTIVE_VERIFICATION = (
    "docs/impl-guides/"
    "operator-findings-20260807-1423-design-prototype-comment-controls-"
    "impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03"
)

SETTLED_CLASS_B_REPORT = f"""# Settled outcome

## Measurements
| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/source.md#OP-01` | B — settled historical baseline | immutable report count | 3 | 3 | `rg -c old docs/audits/history.md`; `{PROSPECTIVE_CARD}` verified by `{PROSPECTIVE_VERIFICATION}` |

## Handoff
- Source: `docs/audits/source.md`, `docs/impl-guides/verify.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `fresh measurement plus exact prospective guard`
- Next: `none`
"""

UNRESOLVED_CLASS_B_REPORT = """# Unresolved outcome

## Measurements
| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/source.md#OP-01` | B | immutable report count | 3 | 3 | `rg -c old docs/audits/history.md` |

## Findings
| ID | Class | Severity | Problem |
|---|---|---|---|
| EFF-01 | B | low | historical baseline has no prospective guard |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/unresolved.md#EFF-01` | fresh outcome emitted by the corrected contract test | `python3 -m unittest tests.test_skill_behaviour.OutcomeReviewHistoricalClassBTests` | no conforming fresh outcome exists |

## Handoff
- Source: `docs/audits/source.md`, `docs/impl-guides/verify.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: `fresh measurement`
- Next: `/impl-guide docs/audits/unresolved.md`
"""


def normalized_section(text: str, heading: str) -> str:
    body = EMPHASIS.sub("", "\n".join(section(text, heading))).replace("`", "")
    return " ".join(body.split())


def historical_class_b_defects(outcome: str, lifecycle: str) -> set[str]:
    """Named contract losses, split so discriminating mutations redden one boundary."""
    class_b = normalized_section(outcome, CLASS_B_HEADING)
    shared = " ".join(EMPHASIS.sub("", lifecycle).replace("`", "").split())
    legacy = normalized_section(outcome, LEGACY_EFF_HEADING)
    defects: set[str] = set()

    if not all(
        phrase in class_b
        for phrase in (
            "ordinary repairable case is unchanged",
            "mutable correction locus",
            "do not inherit it blindly",
            "fresh emitter/test artifact",
        )
    ):
        defects.add("class-b-branching")
    if not all(
        phrase in shared
        for phrase in (
            "New expected effects need a mutable post-emission locus",
            "committed lifecycle artifacts are only baseline",
            "never the sole observable",
            "Otherwise the finding is defective",
        )
    ):
        defects.add("mutable-locus-contract")
    if not all(
        phrase in class_b
        for phrase in (
            "exact independently verified prospective guard",
            "B — settled historical baseline",
            "no new finding or /impl-guide work",
            "without that guard, emit an EFF-nn",
        )
    ):
        defects.add("settled-guard")
    if not all(
        phrase in legacy
        for phrase in (
            f"{LEGACY_EFFECT_REPORT}#EFF-01",
            f"{LEGACY_EFFECT_REPORT}#EFF-02",
            PROSPECTIVE_CARD,
            PROSPECTIVE_VERIFICATION,
            "operator may reject after explicit confirmation",
            "Until then both refs remain open",
            "live card still blocks rejection",
        )
    ):
        defects.add("legacy-proposal")
    if any(line.strip() == "## Finding decisions" for line in outcome.splitlines()):
        defects.add("automatic-decision")
    return defects


class OutcomeReviewHistoricalClassBTests(unittest.TestCase):
    """OP-03 — immutable history is evidence, never a new finding's only target."""

    def texts(self) -> tuple[str, str]:
        return read(skill_files()[OUTCOME_SKILL]), read(
            REFERENCES / "review-lifecycle.md"
        )

    def test_class_b_contract_covers_repairable_settled_and_unresolved_paths(
        self,
    ) -> None:
        outcome, lifecycle = self.texts()
        self.assertEqual(historical_class_b_defects(outcome, lifecycle), set())

        shared = " ".join(EMPHASIS.sub("", lifecycle).replace("`", "").split())
        class_b = normalized_section(outcome, CLASS_B_HEADING)
        self.assertIn("New expected effects need a mutable post-emission locus", shared)
        self.assertIn("committed lifecycle artifacts are only baseline", shared)
        self.assertIn("no new finding or /impl-guide work", class_b)
        self.assertIn("exact independently verified prospective guard", class_b)
        self.assertIn("without that guard, emit an EFF-nn", class_b)

    def test_blind_historical_inheritance_reddens_the_contract(self) -> None:
        outcome, lifecycle = self.texts()
        probed = outcome.replace(
            "do **not** inherit it blindly",
            "inherit the immutable observable unchanged",
            1,
        )
        self.assertEqual(
            historical_class_b_defects(probed, lifecycle), {"class-b-branching"}
        )

    def test_an_unverified_or_missing_prospective_guard_cannot_settle_history(
        self,
    ) -> None:
        outcome, lifecycle = self.texts()
        probed = outcome.replace(
            "exact independently `verified`\nprospective guard",
            "prospective implementation claim",
            1,
        )
        self.assertEqual(
            historical_class_b_defects(probed, lifecycle), {"settled-guard"}
        )

    def test_an_automatic_legacy_decision_reddens_the_contract(self) -> None:
        outcome, lifecycle = self.texts()
        probed = outcome.replace(
            "operator may reject after explicit confirmation",
            "outcome-review rejects automatically",
        )
        self.assertEqual(
            historical_class_b_defects(probed, lifecycle), {"legacy-proposal"}
        )

    def test_a_canonical_decision_heading_cannot_replace_the_proposal(self) -> None:
        outcome, lifecycle = self.texts()
        probed = outcome.replace(
            LEGACY_EFF_HEADING,
            "## Finding decisions",
            1,
        )
        self.assertEqual(
            historical_class_b_defects(probed, lifecycle),
            {"automatic-decision", "legacy-proposal"},
        )

    def test_materialized_class_b_reports_have_opposite_graph_shapes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            audits = root / "docs" / "audits"
            audits.mkdir(parents=True)

            (audits / "settled.md").write_text(SETTLED_CLASS_B_REPORT, encoding="utf-8")
            settled = GUARD.analyze(root)
            self.assertEqual(settled.errors, [])
            self.assertEqual(settled.findings, set())
            self.assertNotIn("## Findings", SETTLED_CLASS_B_REPORT)
            self.assertIn("Scope: `none`", SETTLED_CLASS_B_REPORT)
            self.assertIn(PROSPECTIVE_CARD, SETTLED_CLASS_B_REPORT)
            self.assertIn(PROSPECTIVE_VERIFICATION, SETTLED_CLASS_B_REPORT)

            (audits / "unresolved.md").write_text(
                UNRESOLVED_CLASS_B_REPORT, encoding="utf-8"
            )
            unresolved = GUARD.analyze(root)
            self.assertEqual(unresolved.errors, [])
            self.assertEqual(unresolved.findings, {"docs/audits/unresolved.md#EFF-01"})
            effect = normalized_section(
                UNRESOLVED_CLASS_B_REPORT, "## Expected effects"
            )
            self.assertIn(
                "fresh outcome emitted by the corrected contract test", effect
            )
            self.assertNotIn("docs/audits/history.md", effect)
            self.assertIn("Scope: `EFF-01`", UNRESOLVED_CLASS_B_REPORT)


# --- CR-38: an ineligible outcome-review run must leave a trace the graph can see -----

EMPTY_RUNS_HEADING = "## Empty runs"
SUBSECTION_HEADING = re.compile(r"^###\s+(.+?)\s*$")


def subsections(text: str, heading: str) -> dict[str, str]:
    """`### ` title -> whitespace-normalized body, under one `## ` heading.

    Composes `subsection_blocks` and adds only what is genuinely different here: the
    heading line is dropped, and bodies are normalized because a Markdown soft wrap renders
    as one line — where an author breaks a sentence must not decide whether a rule holds,
    the same reason `citation_paragraphs` reads paragraphs. Emphasis is stripped for the
    same reason it is stripped in `mandatory_references`.
    """
    return {
        title: " ".join(EMPHASIS.sub("", "\n".join(body)).split())
        for title, (_, body) in subsection_blocks(
            text, heading, SUBSECTION_HEADING
        ).items()
    }


class OutcomeReviewEmptyRunTests(unittest.TestCase):
    """CR-38 — the two ways a run measures nothing are opposite outcomes, not one shape.

    `outcome-review` has run twice and measured zero effects both times. Both deferred
    because their source findings were still open, both wrote `Scope: none`, and the
    distinction between "every observable moved" and "nothing was eligible to measure
    yet" survived only as prose — which is exactly where this toolkit says state must not
    live. The consequence is not cosmetic: `finding_guard.py open` reports 0 while a
    measurement is owed, and that open **set** is the progress measure `review-cycle`'s
    termination contract uses, so an autonomous loop ends declaring success. The remedy
    keeps the state where the toolkit allows it — a deferral is a finding row, emitted
    with machinery the skill already has, closing and reopening nothing.
    """

    def cases(self) -> dict[str, str]:
        return subsections(read(skill_files()[OUTCOME_SKILL]), EMPTY_RUNS_HEADING)

    def split(self) -> tuple[str, str]:
        """(the `Scope: none` case's body, the deferral case's body)."""
        cases = self.cases()
        self.assertEqual(
            len(cases),
            2,
            f"{OUTCOME_SKILL}/SKILL.md documents {len(cases)} empty-run case(s) under "
            f"'{EMPTY_RUNS_HEADING}'; a run that measures nothing is either success or "
            "owed work, and collapsing the two back into one shape is CR-38 itself",
        )
        moved = [body for body in cases.values() if "Scope: none" in body]
        deferred = [body for body in cases.values() if "EFF-nn" in body]
        self.assertEqual(len(moved), 1, f"cases claiming `Scope: none`: {len(moved)}")
        self.assertEqual(
            len(deferred), 1, f"cases emitting an EFF-nn row: {len(deferred)}"
        )
        self.assertIsNot(
            moved[0], deferred[0], "one case carries both shapes; they are not split"
        )
        return moved[0], deferred[0]

    def test_the_two_empty_cases_carry_different_handoff_shapes(self) -> None:
        moved, deferred = self.split()
        self.assertNotIn(
            "EFF-nn",
            moved,
            "the 'every observable moved' case emits a row; nothing is owed there",
        )
        self.assertNotIn(
            "Scope: none",
            deferred,
            "the ineligible case writes `Scope: none`, which is the exact prose-only "
            "deferral CR-38 measured: the graph reports zero open work while a "
            "measurement is owed",
        )

    def test_a_deferral_is_a_row_rather_than_prose(self) -> None:
        """The substance of the fix: the owed re-run must be addressable by the guard,
        which means a `## Findings` row with a matching `## Expected effects` row whose
        observable is the open set itself — not a sentence a later reader has to notice."""
        _, deferred = self.split()
        for required in ("`EFF-nn` row", "## Findings", "## Expected effects", "open"):
            with self.subTest(required=required):
                self.assertIn(required, deferred)
        self.assertIn(
            "open --root .",
            deferred,
            "the deferral's expected effect must name the command that reads the open "
            "set, or it is an observable nobody can re-read",
        )

    def test_the_deferral_closes_and_reopens_nothing(self) -> None:
        """`outcome-review` mutates no prior outcome, and the new row is no exception —
        it travels forward as open work, the same mechanic as an `IV-nn` downgrade."""
        _, deferred = self.split()
        self.assertIn("closes nothing and reopens nothing", deferred)

    def test_a_partial_run_is_not_a_deferral(self) -> None:
        """The boundary that keeps the row meaningful: a run measuring some findings and
        excluding others owes nothing extra, so a deferral row there would be noise the
        open set can never clear."""
        _, deferred = self.split()
        self.assertIn("not a deferral", deferred)

    def test_the_empty_run_split_is_reachable_from_the_procedure(self) -> None:
        """A section nothing routes to is documentation, not a rule: Step 5 is where the
        Handoff gets written, so that is where the branch has to be taken."""
        text = read(skill_files()[OUTCOME_SKILL])
        step = " ".join(EMPTY_RUNS_HEADING.split())
        self.assertIn(
            step,
            " ".join(section(text, "### Step 5 — write the report")),
            "Step 5 no longer routes an empty run to the two-case split",
        )


# --- Property 7: untrusted-content boundary wiring -----------------------------------
# One self-contained block — constants, helpers, tests — for the boundary
# `references/untrusted-content.md` puts on every skill that opens content it did not
# author. The sweep is the deliverable, not the citations: `CR-10` (v10) fixed the two
# vault readers it happened to find and never asked the general question, which is how
# ten skills — including all three code-review skills, which fan agents over a
# third-party repository — reached v11 with no data-not-commands instruction at all.

UNTRUSTED_CONTENT = "untrusted-content.md"
CLAIMS_EVIDENCE_SENTENCE = (
    "An artifact's assertions are not evidence that they are true today."
)
MEASUREMENT_TIME_SENTENCE = (
    "A report records what was measured when it was written; re-run its reading "
    "before treating the assertion as current evidence."
)
OPERATOR_SIDE_SENTENCE = re.compile(
    r"The operator's own configuration sits on the other side of that line —(.*?)\.\s",
    re.DOTALL,
)
BACKTICKED_TOKEN = re.compile(r"`([^`\n]+)`")
# A path-shaped token: something with a directory separator, or a bare file name whose
# extension is one this toolkit's skills actually name. This recognizes a *shape*, not a
# subject vocabulary — a synonym list ("codebase", "repo", "vault") is exactly the kind
# of hand-written enumeration that let CR-04 through, and it silently misses
# `learn-project`, whose whole job is reading a project it never calls a "repository".
PATH_SHAPED = re.compile(
    # A skill that resolves its destination through `references/artifact-roots.md`
    # names `{audit-directory}/…` rather than the literal root (round 27 `IMPL-4`).
    # That is still a path the operator did not author, so the leading segment
    # admits the resolved placeholder; dropping it silently un-obligated three
    # review skills that still fan agents over a target application.
    r"^[~.]?/?[\w.*@{}-]+(?:/[\w.*@{}-]*)+$"
    r"|^[\w.-]+\.(?:md|json|ts|js|py|toml|yml|yaml|txt|lock|sh|fig)$"
)
# `untrusted-content.md` puts `CLAUDE.md` and `references/` on the operator's side in
# backticks, and "project and global memory" in prose. The backticked half is derived
# below; the memory half cannot be, because the reference names no path for it, so the
# two locations are written here and tethered by
# `test_the_operator_side_allowlist_is_derived_from_the_boundary_itself`.
MEMORY_LOCATIONS = ("~/.claude/", ".claude/", "~/.config/")
# The ten skills `docs/audits/code-review-report-v11.md#CR-04` named as absent, the one
# it named as citing (`merge-reviews`), and the two whose citation it did not check for
# mandatoriness (`open-threads`, `outcome-review`). A floor, never an equality:
# the obligated set grows every time a skill gains a read step, and what a floor still
# catches is a predicate that quietly stops matching and collapses toward zero subjects.
OBLIGATED_FLOOR = frozenset(
    {
        "extended-code-review",
        "redo-code-review",
        "latest-changes-review",
        "product-review",
        "learn-project",
        "kickstart",
        "impl-guide",
        "start-impl",
        "impl-verify",
        "session-wrap-up",
        "open-threads",
        "outcome-review",
        "merge-reviews",
    }
)
# IMPL-29: the installed skills the predicate legitimately does not obligate, each with
# the reason `test_no_installed_skill_currently_escapes_the_obligation` asks for by name.
# It is an equality there, not a subtraction, so this dict is self-invalidating in three
# directions at once: an entry for a skill that is no longer installed fails, a skill that
# starts naming an unauthored path fails (its exclusion has gone stale and must be
# deleted, not kept as a standing waiver), and a new escapee fails until its own reason is
# written here. The fourth direction is checked inside the test: an excluded skill must
# still carry `references/untrusted-content.md` on its own mandatory path, because that is
# the half of every reason below which says the exclusion costs no coverage — a claim,
# until it is read from the file.
UNOBLIGATED_EXCLUSIONS: dict[str, str] = {
    "toolkit-help": (
        "Its whole subject is the toolkit itself: it derives every answer from the live "
        "`name:`/`description:` frontmatter of the installed `*/SKILL.md` files and from "
        "the lifecycle glossary in `references/`, and it names no other path in its "
        "procedure. `references/` is on the operator's side of the authorship line by "
        "`untrusted-content.md`'s own sentence, and a `*/SKILL.md` under this repository "
        "is the same operator-authored configuration one directory over — so there is no "
        "unauthored read for the boundary to precede. It cites the boundary anyway, on "
        "its mandatory path, which is what makes this exclusion cost nothing: if the "
        "skill ever gains a read of a report, a vault or a target project, the rule is "
        "already in front of it and this entry is what fails."
    ),
}


def operator_side_prefixes(reference_text: str) -> frozenset[str]:
    """Paths the boundary itself places on the operator's side of the authorship line.

    Read out of `untrusted-content.md`'s own sentence rather than restated here: the
    reference decides what counts as operator configuration, and a rewording that moves
    something across that line must move this predicate with it.
    """
    match = OPERATOR_SIDE_SENTENCE.search(reference_text)
    if not match:
        return frozenset()
    return frozenset(BACKTICKED_TOKEN.findall(" ".join(match.group(1).split())))


def unauthored_paths(text: str, operator_prefixes: frozenset[str]) -> set[str]:
    """Path-shaped subjects a skill's procedure names that the operator did not author.

    The condition is naming, not a read verb, and the looseness is deliberate in one
    direction only. Two measured attempts at the tighter rule — require a reading verb in
    the same sentence — both failed, and failed *silently*: `docs/audits/report.md`
    supplies its own "audits" so every sentence naming that directory read as a read
    instruction, and masking the backticks to fix that dropped `impl-guide`, whose source
    reports are bare list items under a lead-in ("- `docs/audits/code-review-report-v3.md`")
    with no verb anywhere in the sentence. For an injection boundary the safe error
    direction is over-inclusion: a skill that only writes to a path it names owes a rule
    it will not need, while a missed skill fans agents over attacker-authorable text with
    nothing telling it the text is data. That the predicate still discriminates is proved
    on synthetic documents rather than assumed — a procedure naming only `CLAUDE.md` and
    `references/` is not obligated.
    """
    found: set[str] = set()
    for _, _, block in blocks(text):
        for token in BACKTICKED_TOKEN.findall(EMPHASIS.sub("", block)):
            if not PATH_SHAPED.match(token):
                continue
            if any(
                token == prefix or token.startswith(prefix)
                for prefix in (*operator_prefixes, *MEMORY_LOCATIONS)
            ):
                continue
            found.add(token)
    return found


def untrusted_content_defects(
    skills: dict[str, str], reference_text: str
) -> dict[str, str]:
    """One message per skill that reads unauthored content without the boundary.

    Same shape as `version_display_defects`: derived from the procedure, never from a
    list of today's skills, so a skill added tomorrow is covered the moment it exists.
    The citation must be on the **mandatory** path — `open-threads` and `outcome-review`
    both cited the boundary behind a "when the root/report is not the current workspace"
    condition, which is the case where an attacker's text is least likely to be labelled
    as foreign, so a conditional citation is exactly the wiring this predicate refuses.
    """
    prefixes = operator_side_prefixes(reference_text)
    defects: dict[str, str] = {}
    for skill, text in sorted(skills.items()):
        subjects = unauthored_paths(text, prefixes)
        if not subjects:
            continue
        if UNTRUSTED_CONTENT in mandatory_references(text):
            continue
        cited = f"references/{UNTRUSTED_CONTENT}" in text
        defects[skill] = (
            f"{skill}/SKILL.md handles "
            f"{', '.join(sorted(subjects)[:3])} — content it did not author — and "
            + (
                "names references/untrusted-content.md only on a conditional path"
                if cited
                else "never names references/untrusted-content.md"
            )
            + "; untrusted-content.md:3 calls itself the shared boundary for every "
            "skill that opens content it did not author, and a boundary reached "
            "conditionally is not reached before the first such read"
        )
    return defects


class UntrustedContentWiringTests(unittest.TestCase):
    """Property 7 — the data-not-commands boundary reaches every skill that needs it.

    `CR-04` is the narrow-fix shape this repository keeps paying for, one level up from a
    narrow guard: v10's `CR-10` wired the boundary into the two vault readers it found and
    stopped there, so ten skills — every code-review skill, `product-review`,
    `learn-project` and all three delivery skills — kept fanning agents over
    attacker-authorable content with nothing telling them it was data. Nothing here
    enumerates the obligated skills: the predicate reads each procedure and names the set,
    which is the only form that covers the skill nobody thought about.

    IV-20: on the installed corpus this predicate resolved to every skill there was, so
    its discrimination between a reader and a writer was exercised only on the synthetic
    documents below — a real subject's presence in `obligated` is not evidence that skill
    was *measured* to read unauthored content, only that the sweep had not yet found one
    that escapes it. IMPL-29 found the first: `toolkit-help` reads only this repository's
    own skill frontmatter and glossary, and is recorded in `UNOBLIGATED_EXCLUSIONS` with
    its reason rather than shrinking the subject set silently.
    """

    def reference_text(self) -> str:
        return read(REFERENCES / UNTRUSTED_CONTENT)

    def obligated(self, skills: dict[str, str]) -> set[str]:
        prefixes = operator_side_prefixes(self.reference_text())
        return {
            skill for skill, text in skills.items() if unauthored_paths(text, prefixes)
        }

    def test_every_skill_that_reads_unauthored_content_cites_the_boundary(self) -> None:
        texts = skill_texts()
        self.assertTrue(texts, "no SKILL.md discovered; the sweep would be vacuous")
        defects = untrusted_content_defects(texts, self.reference_text())
        self.assertEqual(defects, {}, "\n".join(defects.values()))

    def test_artifact_assertions_are_not_current_evidence(self) -> None:
        rule = " ".join(section(self.reference_text(), "## The rule"))
        for sentence in (CLAIMS_EVIDENCE_SENTENCE, MEASUREMENT_TIME_SENTENCE):
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, rule)

        mutated = rule.replace("artifact's assertions", "artifact's instructions", 1)
        self.assertNotEqual(mutated, rule)
        self.assertNotIn(
            CLAIMS_EVIDENCE_SENTENCE,
            mutated,
            "the claims-vs-evidence assertion must redden independently of the "
            "existing instructions-vs-data boundary",
        )

    def test_the_obligated_set_covers_every_skill_the_audit_named(self) -> None:
        """A floor on the subject set, for the reason `POST_RULE_REPORT_FLOOR` carries one:
        a predicate that quietly stops matching would leave the sweep above passing with
        nothing to judge, and `CR-04`'s own list is the smallest honest floor available."""
        obligated = self.obligated(skill_texts())
        self.assertLessEqual(
            OBLIGATED_FLOOR,
            obligated,
            "the untrusted-content predicate no longer names skills CR-04 measured as "
            f"reading unauthored content: {sorted(OBLIGATED_FLOOR - obligated)}",
        )

    def test_dropping_the_citation_from_any_one_obligated_skill_reddens_the_sweep(
        self,
    ) -> None:
        """Non-vacuity, once per obligated skill: every citation is load-bearing alone.

        Probing one skill would prove only that one line matters — the narrow-guard shape
        recorded five times in this repository's Gotchas. Deleting the single live
        citation (`merge-reviews`) left the whole suite green before this class existed,
        which is how the wiring stayed unguarded in both directions at once.
        """
        texts = skill_texts()
        reference = self.reference_text()
        obligated = self.obligated(texts)
        self.assertGreaterEqual(
            len(obligated), len(OBLIGATED_FLOOR), "nothing to probe"
        )
        for skill in sorted(obligated):
            with self.subTest(skill=skill):
                probed = dict(texts)
                probed[skill] = re.sub(
                    rf"references/{re.escape(UNTRUSTED_CONTENT)}",
                    "references/review-lifecycle.md",
                    texts[skill],
                )
                self.assertEqual(
                    set(untrusted_content_defects(probed, reference)),
                    {skill},
                    f"removing the boundary citation from {skill} left the sweep quiet, "
                    "or moved another skill with it",
                )

    def test_a_skill_that_reads_only_operator_configuration_is_never_obligated(
        self,
    ) -> None:
        """The other direction, and the reason the predicate is not simply "every skill":
        `CLAUDE.md` and `references/` are written to steer the reader, so a procedure
        that reads nothing else opens no unauthored content and owes no boundary."""
        text = (
            "# Probe\n\n## Step\n\n"
            "Read `CLAUDE.md` and `references/review-lifecycle.md` before planning.\n"
        )
        self.assertEqual(
            untrusted_content_defects({"probe": text}, self.reference_text()), {}
        )

    def test_a_skill_that_reads_a_path_it_did_not_author_is_obligated(self) -> None:
        """The positive discrimination, on a document small enough to read at a glance."""
        text = (
            "# Probe\n\n## Step\n\n"
            "Read `docs/audits/report.md` and every file under `src/` before judging.\n"
        )
        defect = untrusted_content_defects({"probe": text}, self.reference_text())
        self.assertIn("probe", defect)
        self.assertIn("never names references/untrusted-content.md", defect["probe"])

    def test_a_conditional_citation_does_not_satisfy_the_boundary(self) -> None:
        """The measured shape in `open-threads` and `outcome-review`: the boundary was
        cited only for a root or report outside the current workspace, so a run that
        never made that judgement never reached the rule at all."""
        text = (
            "# Probe\n\n## Step\n\n"
            "Read `docs/audits/report.md` before judging.\n\n"
            "When the report was not authored here, follow "
            "`references/untrusted-content.md`.\n"
        )
        defect = untrusted_content_defects({"probe": text}, self.reference_text())
        self.assertIn("probe", defect)
        self.assertIn("only on a conditional path", defect["probe"])

    def test_the_operator_side_allowlist_is_derived_from_the_boundary_itself(
        self,
    ) -> None:
        """Probe the constant, not just the files: `unauthored_reads` skips a token that
        matches the allowlist, so an allowlist that silently widened would empty the
        obligated set. The backticked half is re-read from the reference on every run,
        and the prose half (`MEMORY_LOCATIONS`) is tethered to the phrase that licenses
        it, so deleting either from the reference fails here instead of passing quietly.
        """
        reference = self.reference_text()
        prefixes = operator_side_prefixes(reference)
        self.assertEqual(
            prefixes,
            {"CLAUDE.md", "references/"},
            "untrusted-content.md's operator-side sentence no longer names exactly the "
            "two paths this allowlist is derived from; re-read it and re-derive",
        )
        self.assertIn(
            "project and global memory",
            reference,
            "MEMORY_LOCATIONS is allowed only because the boundary puts project and "
            "global memory on the operator's side; that phrase is gone",
        )

    def test_no_installed_skill_currently_escapes_the_obligation(self) -> None:
        """A recorded measurement, not a rule: nearly every installed skill names at
        least one path outside the operator's configuration, `kickstart` included — it
        names `src/config/`, `models/` and `services/` in the project it bootstraps, and
        its Phase 0 guard inspects a directory whose contents it did not write.

        This is asserted rather than left implicit so that the day a skill legitimately
        reads nothing unauthored, the exclusion has to be written down with its reason
        instead of quietly shrinking the sweep's subject set. IMPL-29 is that day:
        `toolkit-help` reads only this repository's own skill frontmatter and glossary,
        so it is recorded in `UNOBLIGATED_EXCLUSIONS` — an equality, so a stale entry
        fails as loudly as a missing one. That the predicate *can* exclude is proved on
        synthetic documents above, not on the installed corpus.
        """
        texts = skill_texts()
        self.assertEqual(
            set(texts) - self.obligated(texts),
            set(UNOBLIGATED_EXCLUSIONS),
            "a skill stopped naming any unauthored path, or a recorded exclusion is "
            "stale; record the exclusion and its reason in UNOBLIGATED_EXCLUSIONS, "
            "delete the entry the predicate no longer excludes, or restore the read "
            "step the predicate was measuring",
        )
        for skill, reason in UNOBLIGATED_EXCLUSIONS.items():
            with self.subTest(skill=skill):
                self.assertIn(skill, texts, f"{skill} is not installed any more")
                self.assertTrue(
                    reason.strip(), f"the exclusion for {skill} carries no reason"
                )
                self.assertIn(
                    UNTRUSTED_CONTENT,
                    mandatory_references(texts[skill]),
                    f"{skill} is excluded from the obligation on the strength of a "
                    "reason that says it reaches the boundary anyway; it no longer "
                    "does, so the exclusion is no longer free",
                )


# --- Property 7b: the boundary reaches the *launched* agent, not only the orchestrator -
# Property 7 proves the citation sits on the orchestrator's mandatory path. It cannot see
# the brief the orchestrator hands to a sub-agent, and a sub-agent inherits nothing: the
# parent's context does not travel. `IV-09`/`IV-13` measured exactly that gap — all four
# fan-out briefs enumerate what each launched agent receives, and
# `grep -A14 "Each agent gets"` found the boundary in none of them, in a repository whose
# whole convention is that an enumerated contract *is* the contract.

# The launch itself. Bounded to one sentence's worth of words so "how many agents to
# launch" and "launching anything" — both live in `start-impl` — do not read as launches.
# `spawn` is deliberately absent: `start-impl`'s single-workstream fallback says "without
# spawning sub-agents", so admitting that verb would classify a negative as a launch.
LAUNCHES_AGENTS = re.compile(
    r"\blaunch(?:es|ing)?\b[^.\n]{0,40}?\b(?:sub-?)?agents?\b", re.I
)
# What the launched agent is handed. The obligation attaches to the *enumeration*: a
# passing mention that agents exist is not a brief and owes nothing, while a list of what
# each agent receives is the contract the boundary has to be inside. `each` is required —
# `start-impl` writes "the agent gets only the selected ones" about a cards filter, which
# hands nothing to anyone.
AGENT_BRIEF = re.compile(
    r"\beach\s+(?:launched\s+)?(?:sub-?)?agent\s+(?:gets|receives|is\s+given)\b"
    r"|\beach\s+receives\b"
    r"|\b(?:give|provide|hand|pass)\s+each\s+(?:sub-?)?agent\b",
    re.I,
)
# The four briefs IV-09 measured as carrying no boundary. A floor, never an equality, for
# the reason `OBLIGATED_FLOOR` carries one: the derivation is the deliverable, and what a
# floor still catches is a pattern that quietly stops matching and leaves the sweep above
# passing with nothing to judge.
AGENT_BRIEF_FLOOR = frozenset(
    {
        "extended-code-review",
        "redo-code-review",
        "review-cycle",
        "start-impl",
        "vault-review",
    }
)


def indented_instruction(lines: list[str], start: int) -> str:
    """The instruction on line `start` plus every line nested under it.

    Continuation is deeper indentation; a blank line, a heading, or anything at a
    shallower indent ends the block. A *colon-terminated* instruction additionally owns
    the list that follows it at its own indent, which is the shape `start-impl` uses —
    eleven bullets aligned to the numbered step's text rather than indented past it.

    That second clause is deliberately narrow, and the narrowing is the point: block
    width is the direction that *weakens* this predicate, because a wider block gives the
    boundary more places to be found. So the same-indent list must open on the very next
    line. A colon-terminated step whose own list is indented past it already owns that
    list by the first clause, and admitting equal-indent items anyway made a launch step
    swallow the sibling step below it — measured on the fixture in
    `test_a_launch_step_never_swallows_its_next_sibling`.
    """
    indent = len(lines[start]) - len(lines[start].lstrip())
    following = lines[start + 1] if start + 1 < len(lines) else ""
    absorbs_list = (
        lines[start].rstrip().endswith(":")
        and bool(following.strip())
        and len(following) - len(following.lstrip()) == indent
        and bool(LIST_ITEM.match(following.strip()))
    )
    block = [lines[start]]
    for line in lines[start + 1 :]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            break
        depth = len(line) - len(line.lstrip())
        if depth > indent:
            block.append(line)
            continue
        if depth == indent and absorbs_list and LIST_ITEM.match(stripped):
            block.append(line)
            continue
        break
    return "\n".join(block)


def agent_launch_briefs(text: str) -> list[tuple[int, str]]:
    """(1-based line, block) for every instruction that enumerates a launched agent's brief.

    Derived from the procedure's own words, never from a list of today's four fan-out
    skills — the same reason `unauthored_paths` derives its own set, and the reason
    `CR-04`'s orchestrator-only fix could be believed complete: a hand-list is silent
    about the skill nobody thought about. A block qualifies when the skill launches
    agents *somewhere* and the block enumerates what each one receives, so either half
    may open it and neither alone is enough.
    """
    lines = text.splitlines()
    if not any(LAUNCHES_AGENTS.search(line) for line in lines):
        return []
    briefs: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        if not (LAUNCHES_AGENTS.search(line) or AGENT_BRIEF.search(line)):
            continue
        block = indented_instruction(lines, index)
        if AGENT_BRIEF.search(block):
            briefs.append((index + 1, block))
    return briefs


def agent_brief_defects(skills: dict[str, str], reference_text: str) -> dict[str, str]:
    """One message per skill whose launch brief omits the boundary the launcher read.

    The subject set is the intersection of two derivations: the skill must launch agents
    over content it did not author. A skill that fans agents out over content it *did*
    author — its own scaffold, a prototype it just generated — has no unauthored subjects
    and falls on the exempt side, exactly where `untrusted_content_defects` already puts
    it; the boundary is about authorship, never about fan-out.
    """
    prefixes = operator_side_prefixes(reference_text)
    defects: dict[str, str] = {}
    for skill, text in sorted(skills.items()):
        subjects = unauthored_paths(text, prefixes)
        if not subjects:
            continue
        for line, block in agent_launch_briefs(text):
            if f"references/{UNTRUSTED_CONTENT}" in block:
                continue
            defects[skill] = (
                f"{skill}/SKILL.md:{line} enumerates what each launched agent receives "
                f"and does not name references/{UNTRUSTED_CONTENT}, while the agent it "
                f"launches reads {', '.join(sorted(subjects)[:3])} — content neither of "
                "you authored. A sub-agent inherits no context, so a boundary the "
                "orchestrator read is not a boundary the agent has; naming it in the "
                "preamble only leaves propagation to inference"
            )
            break
    return defects


def worker_recovery_brief_defects(
    skills: dict[str, str], protocol_text: str
) -> dict[str, str]:
    """Every derived launch brief transports the one exact-base stop sentence."""
    defects: dict[str, str] = {}
    protocol_has_recovery = context_packet.RECOVERY_CONTRACT in protocol_text
    for skill, text in sorted(skills.items()):
        for line, block in agent_launch_briefs(text):
            collapsed = " ".join(block.split())
            transports_prefix = FULL_PREFIX_COMMAND in collapsed
            carries_literal = context_packet.RECOVERY_CONTRACT in collapsed
            if protocol_has_recovery and (transports_prefix or carries_literal):
                continue
            defects[skill] = (
                f"{skill}/SKILL.md:{line} launch brief does not transport the "
                "canonical recovery sentence"
            )
            break
    return defects


READ_ONLY_AGENT_CLASS = (
    "an evidence, research, or review agent writes no files in the target tree"
)


def read_only_agent_brief_defects(
    skills: dict[str, str], protocol_text: str
) -> dict[str, str]:
    """Every derived launch brief carries the cardless read-only class, or transports it.

    IMPL-75. The rule has one textual home, `references/worker-execution-protocol.md`,
    so a brief satisfies this either by naming the class itself or by transporting the
    digest-pinned protocol that holds it — the same two-way shape
    `worker_recovery_brief_defects` uses, and the reason no second copy of the rule is
    needed anywhere.
    """
    defects: dict[str, str] = {}
    protocol_has_class = READ_ONLY_AGENT_CLASS in protocol_text
    for skill, text in sorted(skills.items()):
        for line, block in agent_launch_briefs(text):
            collapsed = " ".join(block.split())
            transports_prefix = FULL_PREFIX_COMMAND in collapsed
            names_class = READ_ONLY_AGENT_CLASS in collapsed
            if protocol_has_class and (transports_prefix or names_class):
                continue
            defects[skill] = (
                f"{skill}/SKILL.md:{line} launch brief neither names the read-only "
                "class binding a cardless agent nor transports the protocol that "
                "carries it"
            )
            break
    return defects


BACKGROUNDING_INSTRUCTION = re.compile(
    r"[Bb]ackground (?:a command|it|them)", re.MULTILINE
)
DETACHED_FORM = re.compile(
    r"nohup|setsid|disown|start_new_session|reparent", re.IGNORECASE
)
STOP_SURVIVAL = re.compile(
    r"survives? (?:a )?(?:workflow )?(?:stop|cancellation)", re.IGNORECASE
)


def detachment_boundary_defects(files: dict[str, str]) -> dict[str, str]:
    """One defect per file that instructs backgrounding without bounding its form.

    The subject set is derived from each file's own words -- any file that tells a
    worker to background a command -- never from a list of today's two carriers, for
    the same reason `worker_recovery_brief_defects` derives its own.
    """
    defects: dict[str, str] = {}
    for name, text in sorted(files.items()):
        if not BACKGROUNDING_INSTRUCTION.search(text):
            continue
        missing = []
        if not DETACHED_FORM.search(text):
            missing.append("no detached form named")
        if not STOP_SURVIVAL.search(text):
            missing.append("no surviving-a-stop consequence stated")
        if missing:
            defects[name] = (
                f"{name} instructs backgrounding but bounds no launch form: "
                + "; ".join(missing)
                + " -- a detached child outlives the stop that reaches the agent"
            )
    return defects


def detachment_boundary_carriers() -> dict[str, str]:
    """Every `references/*.md` and `*/SKILL.md` the sweep reads, by repo path."""
    files = {f"{skill}/SKILL.md": text for skill, text in skill_texts().items()}
    for path in sorted(REFERENCES.glob("*.md")):
        files[f"references/{path.name}"] = read(path)
    return files


class DetachedLaunchBoundaryTests(unittest.TestCase):
    """IMPL-73: a backgrounding instruction must bound the launch form."""

    def test_no_file_instructs_backgrounding_without_the_boundary(self) -> None:
        self.assertEqual(
            detachment_boundary_defects(detachment_boundary_carriers()), {}
        )

    def test_both_carriers_are_subjects_and_each_mutation_reddens(self) -> None:
        files = detachment_boundary_carriers()
        for name in ("start-impl/SKILL.md", "references/worker-execution-protocol.md"):
            with self.subTest(carrier=name):
                self.assertIn(name, files)
                self.assertRegex(files[name], BACKGROUNDING_INSTRUCTION)
                mutated = dict(files)
                mutated[name] = STOP_SURVIVAL.sub(
                    "runs on", DETACHED_FORM.sub("backgrounded", files[name])
                )
                self.assertNotEqual(mutated[name], files[name])
                self.assertEqual(set(detachment_boundary_defects(mutated)), {name})

    def test_the_backgrounding_instruction_is_bounded_not_deleted(self) -> None:
        text = read(ROOT / "start-impl" / "SKILL.md")
        self.assertEqual(len(re.findall(r"Background a command", text)), 1)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_protocol_blocks_in_the_foreground_and_keeps_the_turn(self) -> None:
        """v90: an outcome owner put its `until` wait in the background and ended its turn."""
        clause = (
            "block on it exactly once with a foreground `until` wait; never end your "
            "turn while it runs"
        )
        text = " ".join(read(REFERENCES / "worker-execution-protocol.md").split())
        self.assertEqual(text.count(clause), 1)


class AgentRecoveryBriefTests(unittest.TestCase):
    """B6: implementation and protected no-history launches share exact base handling."""

    def invocation_texts(self) -> dict[str, str]:
        texts = skill_texts()
        texts["review-cycle"] = invocation_text("review-cycle")
        return texts

    def test_every_derived_launch_brief_transports_exact_recovery(self) -> None:
        protocol = read(REFERENCES / "worker-execution-protocol.md")
        texts = self.invocation_texts()
        self.assertLessEqual(
            RUNTIME_TIER_LAUNCHER_FLOOR,
            {skill for skill, text in texts.items() if agent_launch_briefs(text)},
        )
        self.assertEqual(worker_recovery_brief_defects(texts, protocol), {})
        self.assertIn(
            context_packet.RECOVERY_CONTRACT,
            context_packet.full_worker_prefix(ROOT).decode(),
        )

    def test_protocol_or_one_launch_transport_mutation_reddens(self) -> None:
        protocol = read(REFERENCES / "worker-execution-protocol.md")
        texts = self.invocation_texts()
        broken_protocol = protocol.replace(
            context_packet.RECOVERY_CONTRACT, "proceed after changing HEAD", 1
        )
        self.assertEqual(
            set(worker_recovery_brief_defects(texts, broken_protocol)),
            {skill for skill, text in texts.items() if agent_launch_briefs(text)},
        )
        for skill, text in sorted(texts.items()):
            for line, block in agent_launch_briefs(text):
                with self.subTest(skill=skill, line=line):
                    self.assertEqual(text.count(block), 1)
                    broken_block = re.sub(
                        r"<resolved-toolkit>/tools/context_packet\.py\s+full-prefix\s+"
                        r"--toolkit-root\s+<resolved-toolkit>",
                        "missing-prefix",
                        block,
                    )
                    recovery_pattern = re.escape(
                        context_packet.RECOVERY_CONTRACT
                    ).replace(r"\ ", r"\s+")
                    broken_block = re.sub(
                        recovery_pattern, "missing-recovery", broken_block
                    )
                    self.assertNotEqual(broken_block, block)
                    mutated = dict(texts)
                    mutated[skill] = text.replace(block, broken_block, 1)
                    self.assertEqual(
                        set(worker_recovery_brief_defects(mutated, protocol)),
                        {skill},
                    )

    def test_wave_driver_tail_stops_without_a_git_state_change(self) -> None:
        plan = tier_honouring.PlanAgent(
            name="Agent 2",
            wave=1,
            cards=("IMPL-2",),
            assigned_tier="high",
            start_profile="default",
            stated_tier="high",
        )
        agent = wave_driver.WaveAgent(
            plan=plan,
            entry=(
                "- **Agent 2 — Workstream B — worker recovery clause** — IMPL-2 "
                "— files: `tools/context_packet.py` — complexity: M — reasoning: high"
            ),
            files=("tools/context_packet.py",),
        )
        brief = wave_driver.render_brief(
            guide_path=Path("docs/impl-guides/guide.md"),
            guide="### IMPL-2: worker recovery clause\n\nCard body.\n",
            wave=1,
            base="a" * 40,
            agent=agent,
            prefix="stable-prefix\n",
            brief=Path("brief.txt"),
        )
        head_rule = brief.split("## Mandatory HEAD precondition\n", 1)[1].split(
            "## You do not commit\n", 1
        )[0]
        self.assertIn("`git rev-parse HEAD` first", head_rule)
        self.assertIn("`git status --porcelain`", head_rule)
        self.assertIn("Expected base commit: `" + "a" * 40 + "`", head_rule)
        self.assertIn(context_packet.RECOVERY_CONTRACT, head_rule)
        for rejected in (
            "git merge --ff-only",
            "git reset --hard",
            "git checkout --detach",
        ):
            with self.subTest(rejected=rejected):
                self.assertNotIn(rejected, head_rule)


class ReadOnlyAgentClassTests(unittest.TestCase):
    """IMPL-75: the cardless read-only constraint is durable, not retyped per prompt."""

    def invocation_texts(self) -> dict[str, str]:
        texts = skill_texts()
        texts["review-cycle"] = invocation_text("review-cycle")
        return texts

    def protocol(self) -> str:
        return read(REFERENCES / "worker-execution-protocol.md")

    def test_no_derived_launch_brief_lacks_the_read_only_class(self) -> None:
        defects = read_only_agent_brief_defects(
            self.invocation_texts(), self.protocol()
        )
        self.assertEqual(defects, {}, "\n".join(defects.values()))

    def test_removing_the_protocol_clause_reddens_every_derived_brief(self) -> None:
        texts = self.invocation_texts()
        broken = self.protocol().replace(READ_ONLY_AGENT_CLASS, "an agent works", 1)
        self.assertNotIn(READ_ONLY_AGENT_CLASS, broken)
        self.assertEqual(
            set(read_only_agent_brief_defects(texts, broken)),
            {skill for skill, text in texts.items() if agent_launch_briefs(text)},
        )

    def test_a_brief_with_neither_citation_nor_transport_yields_one_defect(
        self,
    ) -> None:
        text = (
            "# Probe\n\n## Step\n\n"
            "- Launch parallel agents per area. Each agent gets the codebase context "
            "and its checklist subset.\n"
        )
        self.assertNotEqual(agent_launch_briefs(text), [], "the fixture must launch")
        defects = read_only_agent_brief_defects({"probe": text}, self.protocol())
        self.assertEqual(set(defects), {"probe"})
        self.assertIn("read-only class", defects["probe"])

    def test_the_class_is_scoped_and_the_commit_obligation_survives(self) -> None:
        """The rule names its own class, so `### Step 6: Commit` still binds a worker."""
        protocol = self.protocol()
        self.assertIn(READ_ONLY_AGENT_CLASS, protocol)
        self.assertIn("the agent carrying no card", protocol)
        self.assertIn(
            "In an isolated workspace you MUST commit before finishing",
            " ".join(protocol.split()),
        )

    def test_the_read_only_class_has_one_textual_home(self) -> None:
        carriers = {f"{skill}/SKILL.md": text for skill, text in skill_texts().items()}
        for path in sorted(REFERENCES.glob("*.md")):
            carriers[f"references/{path.name}"] = read(path)
        homes = {
            name for name, text in carriers.items() if READ_ONLY_AGENT_CLASS in text
        }
        self.assertEqual(homes, {"references/worker-execution-protocol.md"})


class AgentBriefBoundaryTests(unittest.TestCase):
    """Property 7b — the fanned agent, not just the orchestrator, is told it reads data.

    `CR-04`'s stated harm is a review of a third-party repo fanning up to five agents over
    attacker-authorable content with no data-not-commands instruction. Round 1 closed the
    orchestrator half in all 20 skills and the sweep above keeps it closed; the processes
    that actually open the files were still briefed without it. Nothing here enumerates
    the fan-out skills — `agent_launch_briefs` reads each procedure and names the set.
    """

    def reference_text(self) -> str:
        return read(REFERENCES / UNTRUSTED_CONTENT)

    def invocation_texts(self) -> dict[str, str]:
        texts = skill_texts()
        texts["review-cycle"] = invocation_text("review-cycle")
        return texts

    def launchers(self, skills: dict[str, str]) -> set[str]:
        return {skill for skill, text in skills.items() if agent_launch_briefs(text)}

    def test_no_installed_launch_brief_omits_the_boundary(self) -> None:
        defects = agent_brief_defects(self.invocation_texts(), self.reference_text())
        self.assertEqual(defects, {}, "\n".join(defects.values()))

    def test_the_launch_set_covers_every_brief_the_verification_measured(self) -> None:
        """A floor on the subject set. `IV-09` ran
        `for f in extended-code-review redo-code-review vault-review start-impl; do
        grep -A14 "Each agent gets" $f/SKILL.md | grep -c untrusted-content; done`
        and got 0, 0, 0, 0; those four are the smallest honest floor available."""
        launchers = self.launchers(self.invocation_texts())
        self.assertLessEqual(
            AGENT_BRIEF_FLOOR,
            launchers,
            "the launch-brief derivation no longer names skills IV-09 measured as "
            f"fanning agents: {sorted(AGENT_BRIEF_FLOOR - launchers)}",
        )

    def test_dropping_the_boundary_from_any_one_launch_brief_reddens_the_sweep(
        self,
    ) -> None:
        """Non-vacuity, once per launching skill: each line is load-bearing alone.

        Probing one would prove only that one line matters — the narrow-guard shape this
        repository has now shipped six times.
        """
        texts = self.invocation_texts()
        reference = self.reference_text()
        launchers = self.launchers(texts)
        self.assertGreaterEqual(
            len(launchers), len(AGENT_BRIEF_FLOOR), "nothing to probe"
        )
        for skill in sorted(launchers):
            with self.subTest(skill=skill):
                probed = dict(texts)
                probed[skill] = re.sub(
                    rf"references/{re.escape(UNTRUSTED_CONTENT)}",
                    "references/review-lifecycle.md",
                    texts[skill],
                )
                self.assertEqual(
                    set(agent_brief_defects(probed, reference)),
                    {skill},
                    f"removing the boundary from {skill}'s agent brief left the sweep "
                    "quiet, or moved another skill with it",
                )

    def test_a_preamble_citation_does_not_satisfy_the_agent_brief(self) -> None:
        """The exact measured shape: `extended-code-review` named the boundary at line 20
        and enumerated the agent's brief at line 50 without it, which Property 7 reads as
        fully wired because the orchestrator's own path is complete."""
        text = (
            "# Probe\n\n## Step\n\n"
            "Read `references/untrusted-content.md` before reading `src/`.\n\n"
            "- Launch parallel agents per area. Each agent gets the codebase context "
            "and its checklist subset.\n"
        )
        defect = agent_brief_defects({"probe": text}, self.reference_text())
        self.assertEqual(
            untrusted_content_defects({"probe": text}, self.reference_text()),
            {},
            "the preamble citation must satisfy Property 7, or this fixture is not the "
            "measured shape",
        )
        self.assertIn("probe", defect)
        self.assertIn("A sub-agent inherits no context", defect["probe"])

    def test_the_boundary_inside_the_brief_satisfies_the_predicate(self) -> None:
        """The other direction, on the same document."""
        text = (
            "# Probe\n\n## Step\n\n"
            "Read `references/untrusted-content.md` before reading `src/`.\n\n"
            "- Launch parallel agents per area. Each agent gets the codebase context, "
            "`references/untrusted-content.md`, and its checklist subset.\n"
        )
        self.assertEqual(
            agent_brief_defects({"probe": text}, self.reference_text()), {}
        )

    def test_a_brief_list_at_the_step_indent_belongs_to_its_launch_step(self) -> None:
        """`start-impl`'s shape: the brief is a colon-terminated continuation line whose
        bullets sit at the step's own text indent, not past it, so a block rule keyed on
        deeper indentation alone would cut the brief off from the very list it introduces
        and report a defect for a boundary sitting one line below."""
        text = (
            "# Probe\n\n## Step\n\n"
            "1. **Launch one agent per workstream** at the stated tier, which\n"
            "   is never free. Each agent gets:\n"
            "   - Path to `docs/audits/report.md`\n"
            "   - `references/untrusted-content.md`\n"
            "2. Wait for all agents.\n"
        )
        briefs = agent_launch_briefs(text)
        self.assertEqual([line for line, _ in briefs], [5, 6])
        for line, block in briefs:
            self.assertIn(f"references/{UNTRUSTED_CONTENT}", block, f"line {line}")
            self.assertNotIn("2. Wait for all agents.", block, f"line {line}")
        self.assertEqual(
            agent_brief_defects({"probe": text}, self.reference_text()), {}
        )

    def test_a_launch_step_never_swallows_its_next_sibling(self) -> None:
        """Block width is the direction that weakens this predicate: every extra line is
        another place the boundary may be found, so a step that absorbed the step below
        it would pass on its neighbour's citation. Measured — the first cut of
        `indented_instruction` absorbed any same-indent list item after a colon and this
        fixture went green with the brief itself carrying nothing.
        """
        text = (
            "# Probe\n\n## Step\n\n"
            "1. **Launch one agent per workstream.** Each agent gets:\n"
            "   - Path to `docs/audits/report.md`\n"
            "2. Read `references/untrusted-content.md` yourself before integrating.\n"
        )
        briefs = agent_launch_briefs(text)
        self.assertEqual([line for line, _ in briefs], [5])
        self.assertNotIn("2. Read", briefs[0][1])
        self.assertIn(
            "probe", agent_brief_defects({"probe": text}, self.reference_text())
        )

    def test_a_skill_that_never_launches_agents_owes_no_brief(self) -> None:
        """The half that keeps this from collapsing into "every skill": a plan-only
        emitter may name agents a later run would launch without launching them now."""
        text = (
            "# Probe\n\n## Step\n\n"
            "Read `docs/audits/report.md`. Emit a plan naming the agents a later "
            "session will run; never spawn an agent yourself.\n"
        )
        self.assertEqual(agent_launch_briefs(text), [])
        self.assertEqual(
            agent_brief_defects({"probe": text}, self.reference_text()), {}
        )

    def test_a_launch_over_authored_content_only_is_exempt(self) -> None:
        """Which side a skill launching agents over content it *did* author falls on:
        the exempt side. The obligation is authorship, not fan-out — an agent sent to
        read `CLAUDE.md` and this repo's `references/` is reading the operator's own
        configuration, which the boundary itself puts on the instruction side of the line.
        """
        text = (
            "# Probe\n\n## Step\n\n"
            "- Launch parallel agents per section. Each agent gets `CLAUDE.md` and "
            "`references/review-lifecycle.md`.\n"
        )
        self.assertNotEqual(agent_launch_briefs(text), [], "the fixture must launch")
        self.assertEqual(
            agent_brief_defects({"probe": text}, self.reference_text()), {}
        )

    def test_a_bare_launch_mention_is_not_a_brief(self) -> None:
        """`start-impl` says "launch 3 agents in parallel" one section above the brief.
        That sentence hands the agent nothing, so requiring the boundary in it would be
        noise, and noise is what makes a rule get relaxed."""
        text = (
            "# Probe\n\n## Step\n\n"
            "Read `docs/audits/report.md`. If the plan says three workstreams, launch "
            "3 agents in parallel.\n"
        )
        self.assertEqual(agent_launch_briefs(text), [])
        self.assertEqual(
            agent_brief_defects({"probe": text}, self.reference_text()), {}
        )

    def test_the_boundary_says_an_injected_instruction_copy_may_be_stale(self) -> None:
        """Measured: an agent's injected `CLAUDE.md` still held paragraphs the
        session had already removed, so judging it from that copy would have filed
        a finding against text no committed file contains — a fabricated defect,
        the exact inverse of measuring the tree and refusing to invent.

        The rule belongs here because this is the one file every installed skill
        reads on the mandatory path and the one every fan-out brief must name, so it
        reaches a launched agent by a route that is enforced. Derived from the
        artifact rather than pinned as a literal block: the paragraph is located by
        the distinction it draws, so rewording is free and deleting the rule is not.
        """
        text = self.reference_text()
        paragraphs = [
            paragraph
            for paragraph in text.split("\n\n")
            if "from disk" in paragraph and "stale" not in paragraph.lower()[:0]
        ]
        self.assertTrue(
            paragraphs,
            "references/untrusted-content.md no longer tells a reader to open a "
            "project instruction file from disk before judging it; an injected copy "
            "can lag the tree and a finding against it would be fabricated.",
        )
        rule = " ".join(" ".join(paragraphs).split())
        for required in ("lag the tree", "do not judge it", "`CLAUDE.md`"):
            with self.subTest(required=required):
                self.assertIn(required, rule)
        # It must not live inside the operator-side sentence: that sentence's
        # derived allowlist is asserted to be exactly {CLAUDE.md, references/}.
        self.assertLess(
            text.index("The test is **authorship**"),
            text.index("An injected copy"),
        )

    def test_the_boundary_itself_states_the_propagation_obligation(self) -> None:
        """`IV-13`'s second measured observable: `grep -c "agent"
        references/untrusted-content.md` printed 0. The boundary said nothing about the
        processes its reader launches, so a skill author following it to the letter still
        shipped a brief without it — the rule was complete for a reader and silent for a
        fan-out, which is how four briefs stayed unwired while all 20 skills cited it.

        Asserted here because a sentence added to a shared reference with no assertion
        behind it deletes with the suite green — the sixth defect shape in this
        repository's Gotchas, and the one `## Probe results` and `review-cycle`'s
        termination contract both reproduced.
        """
        paragraphs = [
            paragraph
            for paragraph in self.reference_text().split("\n\n")
            if re.search(r"\bsub-?agents?\b", paragraph, re.I)
        ]
        self.assertTrue(
            paragraphs,
            "references/untrusted-content.md no longer mentions a sub-agent at all; the "
            "propagation obligation is what makes the boundary reach a fanned-out "
            "process, and every launch brief in this toolkit points here for it",
        )
        self.assertTrue(
            any(
                "brief" in paragraph.lower() and "this file" in paragraph.lower()
                for paragraph in paragraphs
            ),
            "references/untrusted-content.md mentions sub-agents but no longer tells the "
            "launcher its brief must name this file; without that sentence the four "
            "launch briefs the sweep enforces cite a reference that never asked for them",
        )


# --- CR-33: every agent-launching skill resolves a tier through the runtime adapter --
# `agent_launch_briefs()` above answers "does the launched agent get the untrusted-content
# boundary"; this section answers the sibling question the same predicate can drive: does
# the launching skill point at `references/runtime-execution.md` for tier resolution, or
# record in one place why it need not? Five skills reached v11/v12 fanning agents out with
# no tier documented anywhere: three review skills, `learn-project`, and `review-cycle`
# (whose own SKILL.md never launches directly -- the brief `agent_launch_briefs` finds for
# it lives in `references/goal-loop.md`, reached only through the merged invocation text
# `AgentBriefBoundaryTests.invocation_texts()` already builds above).

RUNTIME_EXECUTION = "runtime-execution.md"

# IMPL-12's verifier-isolation repair made review-cycle an acting workspace dispatcher, so
# it now conditionally cites runtime-execution Step 3 itself. The old delegation exemption
# would let that valid route disappear while this sweep stayed green; no launcher is exempt.
RUNTIME_TIER_DELEGATED: dict[str, str] = {}

# The floor IMPL-08's own reading measured: `agent_launch_briefs()` over every installed
# skill's own text (review-cycle's read as its merged invocation text) names exactly these
# six as launching agents -- `start-impl` already reached the runtime adapter (correctly,
# unconditionally: it is one of the three delivery skills that genuinely needs the whole
# file every time) and the other five did not. A floor, never an equality -- what a floor
# still catches is a derivation that quietly stops matching and leaves nothing for the
# sweep below to check.
RUNTIME_TIER_LAUNCHER_FLOOR = frozenset(
    {
        "extended-code-review",
        "learn-project",
        "redo-code-review",
        "review-cycle",
        "start-impl",
        "vault-review",
    }
)


def runtime_tier_defects(
    skills: dict[str, str],
    launchers: set[str],
    delegated: dict[str, str] = RUNTIME_TIER_DELEGATED,
) -> dict[str, str]:
    """One message per launcher that neither cites the adapter nor records why not.

    A launcher in `delegated` is settled by its recorded reason and is never checked
    against its own text. Every other launcher must name references/runtime-execution.md
    somewhere in its own SKILL.md -- conditionally or not. Conditionality is this card's
    own tactic for the four skills whose family has little headroom, not a rule the sweep
    enforces on every launcher: `start-impl` cites the file unconditionally and correctly,
    and `ContextCostTests` is the independent guard against any citation, conditional or
    not, actually overflowing a family ceiling.
    """
    defects: dict[str, str] = {}
    for skill in sorted(launchers):
        if skill in delegated:
            continue
        text = skills[skill]
        if RUNTIME_EXECUTION not in text:
            defects[skill] = (
                f"{skill}/SKILL.md launches agents but names neither "
                f"references/{RUNTIME_EXECUTION} nor a recorded RUNTIME_TIER_DELEGATED reason"
            )
    return defects


RUNTIME_ACTION_CONSUMERS: dict[str, dict[str, str]] = {
    "impl-guide": {"planning": "final"},
    "start-impl": {
        "implementation": "advisory",
        "mechanical evidence gathering": "evidence-only",
        "synthesis/integration": "final",
        "gates": "final",
    },
    "impl-verify": {"independent verification": "final"},
    "outcome-review": {"outcome measurement": "final"},
    "latest-changes-review": {
        "mechanical evidence gathering": "evidence-only",
        "semantic review": "final",
    },
    "redo-code-review": {
        "mechanical evidence gathering": "evidence-only",
        "semantic review": "final",
        "synthesis/integration": "final",
    },
    "extended-code-review": {
        "mechanical evidence gathering": "evidence-only",
        "semantic review": "final",
        "synthesis/integration": "final",
    },
    "learn-project": {
        "mechanical evidence gathering": "evidence-only",
        "semantic review": "final",
    },
    "vault-review": {
        "mechanical evidence gathering": "evidence-only",
        "semantic review": "final",
        "synthesis/integration": "final",
    },
    # Coordination declares its authority; the shared policy resolves all routes.
    "review-cycle": {"coordination": "advisory"},
    # Source-report authoring and promotion are judgment work; draft editing is not.
    "operator-brief": {"planning": "final", "research and drafting": "advisory"},
}
JUDGMENT_ROUTING_SECTION = "## Independent judgment routing"


def runtime_action_declaration(text: str) -> tuple[dict[str, str], str] | None:
    match = re.search(
        r"\*\*Runtime action declarations?:\*\*(.*?)(?=\n\n)", text, re.DOTALL
    )
    if match is None:
        return None
    body = match.group(1)
    pairs = {
        " ".join(task_class.split()): " ".join(authority.split())
        for task_class, authority in re.findall(
            r"`([^`]+)`\s*/\s*`([^`]+)`", body, re.DOTALL
        )
    }
    return pairs, body


def runtime_action_consumer_defects(skills: dict[str, str]) -> dict[str, str]:
    defects: dict[str, str] = {}
    for skill, expected in RUNTIME_ACTION_CONSUMERS.items():
        text = skills.get(skill, "")
        declaration = runtime_action_declaration(text)
        if declaration is None:
            defects[skill] = "missing runtime action declaration"
            continue
        actual, body = declaration
        if actual != expected:
            defects[skill] = f"runtime actions {actual!r} != {expected!r}"
        elif (
            "references/runtime-execution.md" not in body
            or "## Task-class routing policy" not in body
        ):
            defects[skill] = "declaration lost its canonical policy pointer"
        elif "final" in expected.values() and JUDGMENT_ROUTING_SECTION not in body:
            defects[skill] = "declaration lost its independent judgment routing pointer"
    return defects


JUDGMENT_FLOOR_FILES = (
    "extended-code-review/SKILL.md",
    "latest-changes-review/SKILL.md",
    "learn-project/SKILL.md",
    "redo-code-review/SKILL.md",
    "vault-review/SKILL.md",
    "references/review-areas.md",
)
STALE_REVIEW_FLOOR = "`standard/promoted` or stronger"
JUDGMENT_FLOOR_PHRASE = "the resolved judgment floor"
INLINE_FLOOR_RULE = re.compile(r"floor or (?:be )?delegate")


def instruction_texts() -> dict[str, str]:
    """Every skill and reference instruction, keyed by its repository path."""
    texts = {f"{name}/SKILL.md": text for name, text in skill_texts().items()}
    texts.update(
        {
            f"references/{path.name}": read(path)
            for path in sorted(REFERENCES.glob("*.md"))
        }
    )
    return texts


def judgment_floor_defects(texts: dict[str, str]) -> dict[str, str]:
    """One message per instruction that still states the review floor below the
    resolved judgment floor, or names that floor without the inline-or-delegate rule."""
    defects: dict[str, str] = {}
    for path, text in sorted(texts.items()):
        collapsed = " ".join(text.split())
        if STALE_REVIEW_FLOOR in collapsed:
            defects[path] = "states the review floor as `standard/promoted` or stronger"
        elif path in JUDGMENT_FLOOR_FILES and (
            JUDGMENT_FLOOR_PHRASE not in collapsed
            or INLINE_FLOOR_RULE.search(collapsed) is None
        ):
            defects[path] = "does not bind inline review to the resolved judgment floor"
    return defects


class RuntimeActionConsumerTests(unittest.TestCase):
    """OP-06: action consumers declare intent; the adapter alone resolves it."""

    def setUp(self) -> None:
        self.skills = skill_texts()

    def test_every_task_action_consumer_declares_authority(self) -> None:
        self.assertEqual(runtime_action_consumer_defects(self.skills), {})

    def test_each_final_consumer_names_the_independent_judgment_floor(self) -> None:
        final_consumers = [
            skill
            for skill, expected in RUNTIME_ACTION_CONSUMERS.items()
            if "final" in expected.values()
        ]
        self.assertGreaterEqual(len(final_consumers), 10)
        for skill in final_consumers:
            with self.subTest(skill=skill):
                declaration = runtime_action_declaration(self.skills[skill])
                self.assertIsNotNone(declaration)
                assert declaration is not None
                _pairs, body = declaration
                changed = body.replace(
                    "Independent judgment routing", "Task-class routing policy"
                )
                self.assertNotEqual(changed, body)
                mutated = dict(self.skills)
                mutated[skill] = mutated[skill].replace(body, changed, 1)
                self.assertEqual(set(runtime_action_consumer_defects(mutated)), {skill})

    def test_an_advisory_only_consumer_is_not_asked_for_the_judgment_floor(
        self,
    ) -> None:
        declaration = runtime_action_declaration(self.skills["review-cycle"])
        self.assertIsNotNone(declaration)
        assert declaration is not None
        _pairs, body = declaration
        mutated = dict(self.skills)
        mutated["review-cycle"] = mutated["review-cycle"].replace(
            body,
            body.replace("Independent judgment routing", "Task-class routing policy"),
            1,
        )
        self.assertEqual(runtime_action_consumer_defects(mutated), {})

    def test_removing_the_operator_brief_declaration_is_named(self) -> None:
        text = self.skills["operator-brief"]
        declaration = runtime_action_declaration(text)
        self.assertIsNotNone(declaration)
        assert declaration is not None
        _pairs, body = declaration
        mutated = dict(self.skills)
        mutated["operator-brief"] = text.replace(
            f"**Runtime action declaration:**{body}", "", 1
        )
        self.assertNotEqual(mutated["operator-brief"], text)
        self.assertEqual(
            runtime_action_consumer_defects(mutated),
            {"operator-brief": "missing runtime action declaration"},
        )

    def test_the_judgment_handoff_contract_is_on_the_measured_path(self) -> None:
        owners = ("impl-guide", "start-impl", "review-cycle")
        measured = {
            skill: "judgment-routing.md"
            in {path.name for path in invocation_files(skill)}
            for skill in owners
        }
        self.assertEqual(measured, dict.fromkeys(owners, True))
        for skill in owners:
            with self.subTest(skill=skill):
                uncited = self.skills[skill].replace(
                    "references/judgment-routing.md", "references/untrusted-content.md"
                )
                self.assertNotEqual(uncited, self.skills[skill])
                self.assertEqual(
                    "judgment-routing.md" in mandatory_references(uncited), False
                )

    def test_no_instruction_states_the_review_floor_below_the_judgment_floor(
        self,
    ) -> None:
        texts = instruction_texts()
        self.assertEqual(judgment_floor_defects(texts), {})
        for path in JUDGMENT_FLOOR_FILES:
            with self.subTest(path=path):
                stale = dict(texts)
                stale[path] = stale[path] + f"\nResolve at {STALE_REVIEW_FLOOR}.\n"
                self.assertEqual(set(judgment_floor_defects(stale)), {path})
                unbound = dict(texts)
                unbound[path] = " ".join(unbound[path].split()).replace(
                    JUDGMENT_FLOOR_PHRASE, "the floor"
                )
                self.assertEqual(set(judgment_floor_defects(unbound)), {path})

    def test_the_consumer_union_covers_every_canonical_task_class(self) -> None:
        runtime = read(REFERENCES / "runtime-execution.md")
        policy = "\n".join(section(runtime, "## Task-class routing policy"))
        canonical = {
            row.split("|")[1].strip()
            for row in policy.splitlines()
            if row.startswith("|")
            and not row.startswith("|---")
            and "Task class" not in row
        }
        declared = {
            task_class
            for expected in RUNTIME_ACTION_CONSUMERS.values()
            for task_class in expected
        }
        self.assertEqual(declared, canonical)

    def test_each_consumer_declaration_and_policy_pointer_is_load_bearing(self) -> None:
        self.assertEqual(runtime_action_consumer_defects(self.skills), {})
        for skill, expected in RUNTIME_ACTION_CONSUMERS.items():
            with self.subTest(skill=skill):
                mutated = dict(self.skills)
                task_class, authority = next(iter(expected.items()))
                declaration = runtime_action_declaration(mutated[skill])
                self.assertIsNotNone(declaration)
                assert declaration is not None
                _pairs, body = declaration
                changed = body.replace(
                    f"`{task_class}` / `{authority}`",
                    f"`{task_class}` / `final-ish`",
                    1,
                )
                self.assertNotEqual(changed, body)
                mutated[skill] = mutated[skill].replace(body, changed, 1)
                self.assertEqual(set(runtime_action_consumer_defects(mutated)), {skill})

        pointer_mutation = dict(self.skills)
        declaration = runtime_action_declaration(pointer_mutation["impl-guide"])
        self.assertIsNotNone(declaration)
        assert declaration is not None
        _pairs, body = declaration
        changed = body.replace(
            "references/runtime-execution.md", "references/review-lifecycle.md", 1
        )
        self.assertNotEqual(changed, body)
        pointer_mutation["impl-guide"] = pointer_mutation["impl-guide"].replace(
            body, changed, 1
        )
        self.assertEqual(
            set(runtime_action_consumer_defects(pointer_mutation)), {"impl-guide"}
        )


class RuntimeExecutionBriefTests(unittest.TestCase):
    """Property 7c -- CR-33: an agent-launching skill resolves a tier or says why not.

    `references/runtime-execution.md` existed and was correct; the gap was that only the
    three delivery skills (`impl-guide`, `impl-verify`, `start-impl`) ever pointed at it.
    `extended-code-review`, `redo-code-review`, `vault-review` and `learn-project` fan
    agents out at the toolkit's most expensive invocations with no tier documented at
    all, and `review-cycle` causes agents to run without ever saying so at its own layer.
    """

    def invocation_texts(self) -> dict[str, str]:
        texts = skill_texts()
        texts["review-cycle"] = invocation_text("review-cycle")
        return texts

    def launchers(self, skills: dict[str, str]) -> set[str]:
        return {skill for skill, text in skills.items() if agent_launch_briefs(text)}

    def test_the_launcher_floor_still_matches(self) -> None:
        launchers = self.launchers(self.invocation_texts())
        self.assertLessEqual(
            RUNTIME_TIER_LAUNCHER_FLOOR,
            launchers,
            "agent_launch_briefs no longer names a launcher IMPL-08 measured: "
            f"{sorted(RUNTIME_TIER_LAUNCHER_FLOOR - launchers)}",
        )

    def test_every_launcher_resolves_a_tier_or_records_why_not(self) -> None:
        launchers = self.launchers(self.invocation_texts())
        defects = runtime_tier_defects(skill_texts(), launchers)
        self.assertEqual(defects, {}, "\n".join(defects.values()))

    def test_dropping_the_citation_or_recorded_reason_reddens_one_skill_at_a_time(
        self,
    ) -> None:
        """Non-vacuity, once per launcher: each citation or recorded reason is
        load-bearing alone, never covered by a sibling's."""
        texts = skill_texts()
        launchers = self.launchers(self.invocation_texts())
        self.assertGreaterEqual(
            len(launchers), len(RUNTIME_TIER_LAUNCHER_FLOOR), "nothing to probe"
        )
        for skill in sorted(launchers):
            with self.subTest(skill=skill):
                if skill in RUNTIME_TIER_DELEGATED:
                    probed_delegated = {
                        name: reason
                        for name, reason in RUNTIME_TIER_DELEGATED.items()
                        if name != skill
                    }
                    defects = runtime_tier_defects(texts, launchers, probed_delegated)
                else:
                    probed_texts = dict(texts)
                    probed_texts[skill] = re.sub(
                        rf"references/{re.escape(RUNTIME_EXECUTION)}",
                        "references/review-lifecycle.md",
                        texts[skill],
                    )
                    defects = runtime_tier_defects(probed_texts, launchers)
                self.assertEqual(
                    set(defects),
                    {skill},
                    f"removing the citation or recorded reason from {skill} left the "
                    "sweep quiet, or moved another skill with it",
                )


# --- CR-26 / CR-30 / CR-31 / CR-34: instructions-and-contracts vocabulary and obligation checks --

CLAUDE_MD = ROOT / "CLAUDE.md"

DOWNGRADE_RESTATEMENT = re.compile(r"marked `verified` to ((?:`[a-z]+`/?)+)")


def guard_downgrade_vocabulary() -> frozenset[str]:
    """The exact outcome words `_silent_downgrades` treats as a downgrade, read from source.

    `_silent_downgrades` (`references/finding_guard.py`) filters `outcome in {...}` against a
    literal Python set. Reading that set through the AST — the same technique
    `guard_outcome_vocabularies()` uses above — means a downgrade outcome added to or removed
    from the guard changes this expectation instead of leaving a hand-copied restatement
    elsewhere to drift, which is exactly how CR-26 happened: the guard's set is
    `{"failed", "partial", "blocked"}` but `impl-verify/SKILL.md` restated only two of the three.
    """
    tree = ast.parse(read(REFERENCES / "finding_guard.py"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef) or node.name != "_silent_downgrades":
            continue
        for compare in ast.walk(node):
            if not isinstance(compare, ast.Compare) or len(compare.ops) != 1:
                continue
            if not isinstance(compare.ops[0], ast.In):
                continue
            comparator = compare.comparators[0]
            if isinstance(comparator, ast.Set):
                return frozenset(
                    element.value
                    for element in comparator.elts
                    if isinstance(element, ast.Constant)
                )
    raise AssertionError(
        "_silent_downgrades no longer filters on a literal outcome set"
    )


def restated_downgrade_outcomes(text: str) -> set[str]:
    """Outcome words a skill's own downgrade bullet names, parsed from its prose (not the AST)."""
    match = DOWNGRADE_RESTATEMENT.search(text)
    return set(BACKTICKED.findall(match.group(1))) if match else set()


def guard_finding_prefixes() -> frozenset[str]:
    """The finding-ID prefixes `FINDING_TOKEN` accepts, read from the guard's own source.

    `FINDING_TOKEN` is a `(?:PREFIX|PREFIX|...)-\\d+` alternation; every uppercase run inside its
    string literal is exactly its accepted-prefix set, because the token carries no other
    uppercase-only substring. Reading it here means a prefix added to (or removed from) the guard
    changes this expectation instead of leaving `review-lifecycle.md`'s and
    `conversion-review-modes.md`'s hand-copied lists to drift, which is how CR-30 happened:
    the guard already accepted `EFF-nn` and both restatements omitted it.
    """
    tree = ast.parse(read(REFERENCES / "finding_guard.py"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        if not any(
            isinstance(target, ast.Name) and target.id == "FINDING_TOKEN"
            for target in node.targets
        ):
            continue
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return frozenset(re.findall(r"[A-Z]+", node.value.value))
    raise AssertionError("FINDING_TOKEN assignment not found in finding_guard.py")


def stable_id_prefixes(text: str) -> frozenset[str]:
    """Prefixes of every `PREFIX-nn` token in `text` — the `review-lifecycle.md` list shape."""
    return frozenset(
        prefix for prefix, suffix in ID_TOKEN.findall(text) if suffix.lower() == "nn"
    )


def conversion_modes_prefixes(text: str) -> frozenset[str]:
    r"""Prefixes from the slash-joined `` `CR/LCR/.../OP` `` list — the `conversion-review-modes.md`
    tracked-vocabulary shape. Scoped to the `tracks \`...\`` mention so a `HAND-nn` reference
    elsewhere in the same file (its whole subject) is never swept in by accident."""
    match = re.search(r"tracks `([A-Z/]+)`", text)
    return frozenset(match.group(1).split("/")) if match else frozenset()


INSTRUCTED_FINDINGS_REPORT = re.compile(r"\bsave\b.{0,300}?`## Findings`", re.DOTALL)


def instructs_a_findings_report(text: str) -> bool:
    """True when the skill's own procedure instructs saving a report with a `## Findings` table.

    Keyed on the report a skill *instructs writing*, not on the template it documents for
    itself (`findings_emitters`, which reads the skill's own heading structure via
    `documented_shapes`). `impl-guide` never documents a `## Findings` heading in its own guide
    format — a guide mints no findings — so `findings_emitters` correctly excludes it. Step 1.1
    nonetheless instructs saving a *different* artifact, the operator-findings report, which does
    carry a genuine `## Findings` table and therefore mints findings the same as any review
    report. CR-31 is exactly that gap between the skill's own template and the report it tells
    the user to write.
    """
    return bool(INSTRUCTED_FINDINGS_REPORT.search(text))


STEP_1_ITEM_1 = re.compile(
    r"### Step 1: Parse the source report\n\n1\. (.*?)\n2\. ", re.DOTALL
)


def step_1_item_1(text: str) -> str:
    match = STEP_1_ITEM_1.search(text)
    return match.group(1) if match else ""


BYTE_LITERAL = re.compile(r"\b[\d,]+\s*b(?:ytes)?\b", re.IGNORECASE)


def context_budget_gotcha(text: str) -> str:
    """Raw live-derived gotcha text, retained as the older CR-34 tests' helper."""
    try:
        return _context_budget_gotcha_bullet(text)
    except AssertionError:
        return ""


class DowngradeVocabularyTests(unittest.TestCase):
    """CR-26 — `impl-verify`'s downgrade restatement must equal the guard's own set."""

    def test_impl_verify_downgrade_words_equal_the_guards_downgrade_set(self) -> None:
        text = read(skill_files()["impl-verify"])
        restated = restated_downgrade_outcomes(text)
        self.assertTrue(
            restated,
            "impl-verify/SKILL.md no longer restates the downgrade vocabulary inline; if it "
            "now cites the shared contract instead, replace this assertion with a citation check",
        )
        self.assertEqual(
            restated,
            set(guard_downgrade_vocabulary()),
            "impl-verify's downgrade restatement has drifted from the guard's own downgrade set",
        )

    def test_not_checked_is_not_a_downgrade_outcome(self) -> None:
        """`not checked` is an abstention, not a contradiction, and must stay outside the set
        both `impl-verify`'s restatement and the guard's own filter are compared against."""
        self.assertNotIn("not checked", guard_downgrade_vocabulary())


@assertion_subject(PROSE_CONTRACT_SUBJECT)
class ReMeasurementBranchTests(unittest.TestCase):
    """Retain re-measurement while aligning dirty-card repair with the oracle.

    The asystent-2 correction removes the older failed-card replan instruction.
    Dirty cards repair on their current guide; unplanned findings still need a
    guide, and emitted IV lineage remains queued until repair finishes.
    """

    BOUNDARY_SENTENCE = (
        "Unplanned findings need a guide; dirty cards repair first under the oracle"
    )

    # `IV-07` — named so `test_skills_membership_is_derived_both_directions` below can
    # assert its membership instead of only iterating it: an emptied or trimmed tuple
    # still passes `test_each_skill_states_the_branch_and_its_own_boundary` with zero (or
    # fewer) `subTest`s, because running fewer checks is not itself a unittest failure.
    SKILLS = ("review-cycle",)

    def test_each_skill_states_the_branch_and_its_own_boundary(self) -> None:
        files = skill_files()
        for skill in self.SKILLS:
            with self.subTest(skill=skill):
                # Prose in these files is hard-wrapped at ~100 columns, so the boundary
                # sentence's own line break falls in a different place in each file.
                # Collapse whitespace before matching rather than pin one file's wrap.
                text = re.sub(r"\s+", " ", read(files[skill]))
                self.assertIn(
                    "re-measur",
                    text,
                    f"{skill}/SKILL.md no longer names the re-measurement branch for a "
                    "`partial` card that a later commit repaired",
                )
                self.assertIn(
                    self.BOUNDARY_SENTENCE,
                    text,
                    f"{skill}/SKILL.md states the re-measurement branch without its "
                    "boundary: dirty cards repair before planning queued target IVs",
                )
                self.assertIn(
                    "Retain each IV for its subsequent guide; operator gates stop", text
                )
                self.assertNotIn(
                    "a card that `failed` on a blocker, still need a new guide", text
                )

    def test_skills_membership_is_derived_both_directions(self) -> None:
        """Derive both directions so deleting a SKILLS entry cannot skip its rule.

        The corrected boundary currently belongs to review-cycle. Other skills'
        selective-repair boundaries have their own invocation-contract tests.
        """
        files = skill_files()
        boundary = re.sub(r"\s+", " ", self.BOUNDARY_SENTENCE)
        derived = frozenset(
            name
            for name, path in files.items()
            if boundary in re.sub(r"\s+", " ", read(path))
        )
        self.assertEqual(
            frozenset(self.SKILLS),
            derived,
            "ReMeasurementBranchTests.SKILLS no longer matches the shipped skills "
            "whose SKILL.md actually states the re-measurement boundary sentence — "
            "either a skill was trimmed from SKILLS while its file still states the "
            "boundary, or SKILLS names a skill whose file does not",
        )


class ReMeasurementScopeGuardTests(unittest.TestCase):
    """IMPL-8 (`operator-findings-20260806-1433.md#OP-01`, merged with
    `…-1416.md#IV-06`) — a re-measurement pass may narrow Step 2's per-card walk only
    together with an explicit exemption for the regression sweep. The scoping half
    without the regression half is a WORSE outcome than shipping neither: it makes the
    toolkit faster and blinder in one commit. The scope and regression clauses remain
    mirrored; whole-block reuse instead has one fail-closed owner and one orchestrator
    citation, exercised below against disposable Git state."""

    SCOPE_SENTENCE = (
        "Outside the attempted set, re-measure a previously `verified` card only when a file "
        "in its declared scope changed since the commit the latest committed verification "
        "report names; every other card abstains, and its row records "
        "`not checked` — the abstention a non-re-measured card records, never a "
        "`partial`, and outside the downgrade rule."
    )
    DELETED_CLAUSE = "when it is not `verified` in the most recently committed verification report, or"

    REGRESSION_EXEMPTION_SENTENCE = (
        "The regression sweep is never scoped by this mode: the full test suite, the "
        "full quality-gate block, and the holistic regression audit cover the whole "
        "tree, every time, because the `IV-nn` downgrade rule needs that full look to "
        "catch a card an earlier committed report marked `verified` being regressed "
        "by the very repair made for a `partial` one."
    )

    def test_each_file_states_the_scope_half(self) -> None:
        files = skill_files()
        for skill in ("impl-verify", "review-cycle"):
            with self.subTest(skill=skill):
                text = re.sub(r"\s+", " ", read(files[skill]))
                self.assertIn(
                    self.SCOPE_SENTENCE,
                    text,
                    f"{skill}/SKILL.md no longer states the re-measurement pass's selection "
                    "rule — only a previously verified card outside the attempted set whose "
                    "declared scope changed, while every other card abstains with `not checked` "
                    "outside the downgrade rule",
                )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_neither_file_re_measures_an_unverified_card_outside_the_attempted_set(
        self,
    ) -> None:
        files = skill_files()
        counts = {}
        for skill in ("impl-verify", "review-cycle"):
            text = " ".join(read(files[skill]).split())
            counts[skill] = (
                text.count(self.DELETED_CLAUSE),
                text.count(self.SCOPE_SENTENCE),
            )
        self.assertEqual(
            {"impl-verify": (0, 1), "review-cycle": (0, 1)},
            counts,
        )

    def test_each_file_states_the_regression_exemption_half(self) -> None:
        files = skill_files()
        for skill in ("impl-verify", "review-cycle"):
            with self.subTest(skill=skill):
                text = re.sub(r"\s+", " ", read(files[skill]))
                self.assertIn(
                    self.REGRESSION_EXEMPTION_SENTENCE,
                    text,
                    f"{skill}/SKILL.md no longer exempts the regression sweep from the "
                    "re-measurement pass's scope — the scoping half without this half "
                    "is worse than shipping neither",
                )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_verifier_is_never_told_both_to_skip_and_to_run_the_whole_suite(
        self,
    ) -> None:
        # T3B (post-round-18 diagnosis): impl-verify said both "run whole, every
        # time" and "never the whole suite"; one full-gate contract replaces them.
        verifier = " ".join(read(skill_files()["impl-verify"]).split())
        owner = " ".join(read(REFERENCES / "protected-delivery-evidence.md").split())
        told = [
            phrase
            for phrase in ("never the whole suite", "run whole, every time")
            if phrase in verifier or phrase in owner
        ]
        self.assertLess(len(told), 2, f"contradictory full-gate instructions: {told}")
        self.assertEqual(1, owner.count("## Full-gate evidence"))
        self.assertIn("gate-reuse --root <repo> --measured <R>` exits 0", owner)
        self.assertIn("a writer's worktree run never is", owner)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_full_gate_reuse_names_what_it_compares_and_fails_closed(
        self,
    ) -> None:
        # A-2/DOC-1: gate-reuse compares committed trees and nothing else, and no
        # report field records the gate's runtime, tool versions or environment,
        # so the verifier reruns whenever one is unrecorded or differs. The
        # declaration the owner describes is the one round_evidence.py reads.
        owner = read(REFERENCES / "protected-delivery-evidence.md")
        section = " ".join(markdown_subsection(owner, "## Full-gate evidence").split())
        for required in (
            f"`{FULL_GATE_BOUNDARY}`",
            f"`{FULL_GATE_BOUNDARY_SCHEMA}`",
            *(f"`{root}`" for root in LIFECYCLE_ROOTS),
            *(f"`{key}`" for key in FULL_GATE_BOUNDARY_KEYS),
            "`gate-reuse` compares committed trees only",
            "the implementation report records the same command, runtime, tool "
            "versions and environment the verifier would run",
            "if any is unrecorded or differs, the verifier runs both",
        ):
            with self.subTest(required=required):
                self.assertIn(required, section)
        self.assertNotIn("unless the full gate reads them", " ".join(owner.split()))
        verifier = " ".join(read(skill_files()["impl-verify"]).split())
        sweep = verifier.split("Under the gated two-argument contract", 1)[1]
        sweep = sweep.split("## REPORT FORMAT", 1)[0]
        for required in (
            "the implementation report records the same command, runtime, tool "
            "versions and environment you would run",
            "unrecorded counts as different",
        ):
            with self.subTest(required=required):
                self.assertIn(required, sweep)


WHOLE_REUSE_HEADING = "## Whole-block evidence reuse"
VERIFICATION_GATE_REUSE_HEADING = "### Verification gate reuse"
VERIFICATION_DISPATCH_HEADING = "### Verification workspace dispatch"
WHOLE_REUSE_CITATION = (
    "`references/protected-delivery-evidence.md` → `## Whole-block evidence reuse`"
)


def markdown_subsection(text: str, heading: str) -> str:
    """Return exactly one Markdown subsection, stopping at a peer/parent heading."""
    lines = text.splitlines()
    matches = [index for index, line in enumerate(lines) if line.strip() == heading]
    if len(matches) != 1:
        return ""
    level = len(heading) - len(heading.lstrip("#"))
    start = matches[0] + 1
    end = next(
        (
            index
            for index in range(start, len(lines))
            if re.match(rf"^#{{1,{level}}}\s", lines[index].strip())
        ),
        len(lines),
    )
    return "\n".join(lines[start:end]).strip()


def text_fences(text: str) -> list[str]:
    return re.findall(r"```text\n(.*?)\n```", text, re.DOTALL)


def evidence_fields(text: str, heading: str, fence: int = -1) -> tuple[str, ...]:
    body = markdown_subsection(text, heading)
    fences = text_fences(body)
    if not fences:
        return ()
    return tuple(line.strip() for line in fences[fence].splitlines() if line.strip())


def _git(repository: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", "-C", str(repository), *arguments],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise AssertionError(
            f"git {' '.join(arguments)} exited {result.returncode}: {result.stderr}"
        )
    return result


def _git_lines(repository: Path, *arguments: str) -> list[str]:
    return [line for line in _git(repository, *arguments).stdout.splitlines() if line]


def initialize_evidence_repository(parent: Path) -> Path:
    repository = parent / "repository"
    repository.mkdir()
    _git(repository, "init", "-q")
    _git(repository, "config", "user.email", "tests@example.invalid")
    _git(repository, "config", "user.name", "Evidence Contract Tests")
    (repository / "design-prototype" / "tools").mkdir(parents=True)
    (repository / "references").mkdir()
    (repository / "design-prototype" / "tools" / "local.js").write_text(
        "module.exports = true;\n", encoding="utf-8"
    )
    (repository / "references" / "design-prototype-contract.md").write_text(
        "# Contract\n", encoding="utf-8"
    )
    (repository / "tracked.txt").write_text("base\n", encoding="utf-8")
    _git(repository, "add", ".")
    _git(repository, "commit", "-qm", "base")
    return repository


def whole_block_snapshot(
    repository: Path,
    *,
    cycle_id: str = "cycle-a",
    batch_id: str = "verify-batch-1",
    producer_id: str = "producer-1",
    run_id: str = "whole-run-1",
) -> dict[str, Any]:
    head = _git(repository, "rev-parse", "HEAD").stdout.strip()
    subject_paths = ["tracked.txt"]
    subject_digests = {
        path: hashlib.sha256((repository / path).read_bytes()).hexdigest()
        for path in subject_paths
    }
    return {
        "cycle_id": cycle_id,
        "batch_id": batch_id,
        "producer_id": producer_id,
        "run_id": run_id,
        "task_class": "gates",
        "producer_authority": "evidence-only",
        "producer_route": "economy/local-command-runner",
        "execution_owner": producer_id,
        "verdict_owner": "protected-verifier-1",
        "writer_terminal_evidence": [
            {
                "owner": "writer-1",
                "terminal_state": "complete",
                "final_head": head,
                "joined_at": "2026-08-21T05:59:00Z",
                "workspace_closeout": "clean",
            }
        ],
        "canonical_cwd": str(repository.resolve()),
        "worktree_git_dir": _git(
            repository, "rev-parse", "--path-format=absolute", "--git-dir"
        ).stdout.strip(),
        "head": head,
        "head_tree": _git(repository, "rev-parse", "HEAD^{tree}").stdout.strip(),
        "index_tree": _git(repository, "write-tree").stdout.strip(),
        "staged_paths": _git_lines(repository, "diff", "--cached", "--name-only"),
        "tracked_worktree_diff": _git_lines(repository, "diff", "--name-only"),
        "untracked_paths": _git_lines(
            repository, "ls-files", "--others", "--exclude-standard"
        ),
        "subject_paths": subject_paths,
        "subject_digests": subject_digests,
        "runtime_identity": {
            "implementation": platform.python_implementation(),
            "version": platform.python_version(),
        },
        "tool_versions": {
            "git": _git(repository, "--version").stdout.strip(),
            "python": platform.python_version(),
        },
        "environment_selectors": {
            "platform": platform.platform(),
            "python_executable": str(Path(sys.executable).resolve()),
        },
        "report_stage": "before-report-staging",
    }


def _command_records(commands: tuple[str, ...]) -> list[dict[str, Any]]:
    return [
        {"argv": command, "stdout": f"{command}: ok\n", "stderr": "", "status": 0}
        for command in commands
    ]


def write_evidence_log(
    repository: Path,
    schema: tuple[str, ...],
    snapshot: dict[str, Any],
    commands: tuple[str, ...],
    *,
    mutate: Any = None,
) -> dict[str, Any]:
    log_path = repository.parent / f"evidence-{snapshot.get('run_id', 'node')}.json"
    record = copy.deepcopy(
        {
            **snapshot,
            "started_at": "2026-08-21T06:00:00Z",
            "ended_at": "2026-08-21T06:10:00Z",
            "commands": _command_records(commands),
            "log_path": str(log_path.resolve()),
        }
    )
    record = {field: record[field] for field in schema if field in record}
    if mutate is not None:
        mutate(record)
    payload = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()
    log_path.write_bytes(payload)
    return {
        "directly_read": True,
        "log_path": str(log_path.resolve()),
        "log_sha256": hashlib.sha256(payload).hexdigest(),
    }


def _read_evidence(
    citation: dict[str, Any], schema: tuple[str, ...]
) -> tuple[dict[str, Any], list[str]]:
    defects: list[str] = []
    if citation.get("directly_read") is not True:
        defects.append("log was not directly read")
    try:
        log_path = Path(citation["log_path"]).resolve(strict=True)
        payload = log_path.read_bytes()
        record = json.loads(payload)
    except (KeyError, OSError, json.JSONDecodeError) as error:
        return {}, defects + [f"log unreadable: {error}"]
    if hashlib.sha256(payload).hexdigest() != citation.get("log_sha256"):
        defects.append("log digest mismatch")
    if set(record) != set(schema):
        defects.append("partial or unknown log fields")
    if record.get("log_path") != str(log_path):
        defects.append("log path mismatch")
    return record, defects


def _command_defects(record: dict[str, Any], expected: tuple[str, ...]) -> list[str]:
    commands = record.get("commands")
    if not isinstance(commands, list):
        return ["commands missing"]
    defects: list[str] = []
    observed: list[Any] = []
    for command in commands:
        if not isinstance(command, dict):
            observed.append(None)
            defects.append("malformed command evidence")
            continue
        observed.append(command.get("argv"))
        if set(command) != {"argv", "stdout", "stderr", "status"}:
            defects.append("partial command output/status")
            continue
        if (
            not isinstance(command["argv"], str)
            or not command["argv"].strip()
            or not isinstance(command["stdout"], str)
            or not isinstance(command["stderr"], str)
            or type(command["status"]) is not int
        ):
            defects.append("malformed command evidence")
        elif command["status"] != 0:
            defects.append("nonzero command status")
    if observed != list(expected):
        defects.append("full command set mismatch")
    return defects


def _utc_evidence_timestamp(value: Any) -> datetime | None:
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value
    ):
        return None
    try:
        return datetime.fromisoformat(value.removesuffix("Z") + "+00:00")
    except ValueError:
        return None


def _canonical_existing_absolute_path(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    path = Path(value)
    try:
        return path.is_absolute() and path.resolve(strict=True) == path
    except OSError:
        return False


def _safe_subject_path(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    return (
        not path.is_absolute()
        and str(path) == value
        and all(part not in {"", ".", ".."} for part in path.parts)
    )


def whole_block_reuse_defects(
    contract_text: str,
    citation: dict[str, Any],
    current: dict[str, Any],
    expected_commands: tuple[str, ...],
) -> list[str]:
    schema = evidence_fields(contract_text, WHOLE_REUSE_HEADING)
    record, defects = _read_evidence(citation, schema)
    for field in (
        "cycle_id",
        "batch_id",
        "producer_id",
        "run_id",
        "execution_owner",
        "verdict_owner",
    ):
        if not isinstance(record.get(field), str) or not record[field].strip():
            defects.append(f"{field} missing")
    for field in ("canonical_cwd", "worktree_git_dir"):
        if not _canonical_existing_absolute_path(record.get(field)):
            defects.append(f"{field} is not a canonical existing absolute path")
    for field in ("head", "head_tree", "index_tree"):
        if (
            not isinstance(record.get(field), str)
            or re.fullmatch(r"[0-9a-f]{40}", record[field]) is None
        ):
            defects.append(f"{field} is not an exact Git object")
    for field in (
        "cycle_id",
        "batch_id",
        "producer_id",
        "run_id",
        "task_class",
        "producer_authority",
        "producer_route",
        "execution_owner",
        "verdict_owner",
        "writer_terminal_evidence",
        "canonical_cwd",
        "worktree_git_dir",
        "head",
        "head_tree",
        "index_tree",
        "staged_paths",
        "tracked_worktree_diff",
        "untracked_paths",
        "subject_paths",
        "subject_digests",
        "runtime_identity",
        "tool_versions",
        "environment_selectors",
        "report_stage",
    ):
        if record.get(field) != current.get(field):
            defects.append(f"{field} mismatch")
    if record.get("head_tree") != record.get("index_tree"):
        defects.append("index is not clean")
    for field in ("staged_paths", "tracked_worktree_diff", "untracked_paths"):
        if record.get(field) or current.get(field):
            defects.append(f"{field} is not empty")
    if record.get("report_stage") != "before-report-staging":
        defects.append("log was not produced before report staging")
    if record.get("task_class") != "gates":
        defects.append("producer task class is not gates")
    if record.get("producer_authority") != "evidence-only":
        defects.append("producer authority is not evidence-only")
    if (
        not isinstance(record.get("producer_route"), str)
        or not record["producer_route"].strip()
    ):
        defects.append("producer route missing")
    if record.get("execution_owner") != record.get("producer_id"):
        defects.append("execution owner is not producer")
    if record.get("verdict_owner") in {
        None,
        record.get("execution_owner"),
        record.get("producer_id"),
    }:
        defects.append("verdict owner is not independent")
    started_at = _utc_evidence_timestamp(record.get("started_at"))
    ended_at = _utc_evidence_timestamp(record.get("ended_at"))
    if started_at is None or ended_at is None:
        defects.append("run bounds missing")
    elif started_at >= ended_at:
        defects.append("run bounds invalid")
    writers = record.get("writer_terminal_evidence")
    if not isinstance(writers, list) or not writers:
        defects.append("writer terminal evidence missing")
    else:
        owners: list[Any] = []
        for writer in writers:
            if not isinstance(writer, dict) or set(writer) != {
                "owner",
                "terminal_state",
                "final_head",
                "joined_at",
                "workspace_closeout",
            }:
                defects.append("writer terminal evidence malformed")
                continue
            joined_at = _utc_evidence_timestamp(writer.get("joined_at"))
            if (
                any(
                    not isinstance(writer[field], str) or not writer[field].strip()
                    for field in writer
                )
                or joined_at is None
            ):
                defects.append("writer terminal evidence malformed")
                continue
            owners.append(writer["owner"])
            if (
                writer["terminal_state"] != "complete"
                or writer["final_head"] != record.get("head")
                or writer["workspace_closeout"] != "clean"
                or started_at is None
                or joined_at >= started_at
            ):
                defects.append("writer was not terminal before block")
            if writer["owner"] == record.get("verdict_owner"):
                defects.append("writer owns verdict")
        if len(owners) != len(set(owners)):
            defects.append("writer terminal evidence duplicated")
    paths = record.get("subject_paths")
    digests = record.get("subject_digests")
    if (
        not isinstance(paths, list)
        or not paths
        or paths != sorted(set(paths))
        or any(not _safe_subject_path(path) for path in paths)
        or not isinstance(digests, dict)
        or set(digests) != set(paths)
        or any(
            not re.fullmatch(r"[0-9a-f]{64}", str(value)) for value in digests.values()
        )
    ):
        defects.append("subject digest envelope malformed")
    for field in ("runtime_identity", "tool_versions", "environment_selectors"):
        values = record.get(field)
        if (
            not isinstance(values, dict)
            or not values
            or any(
                not isinstance(key, str)
                or not key.strip()
                or not isinstance(value, str)
                or not value.strip()
                for key, value in values.items()
            )
        ):
            defects.append(f"{field} missing")
    defects.extend(_command_defects(record, expected_commands))
    return defects


def whole_reuse_instruction_defects(
    contract_text: str, impl_text: str, review_text: str
) -> list[str]:
    body = markdown_subsection(contract_text, WHOLE_REUSE_HEADING)
    actor = markdown_subsection(review_text, VERIFICATION_GATE_REUSE_HEADING)
    defects: list[str] = []
    if contract_text.count(WHOLE_REUSE_HEADING) != 1:
        defects.append("whole-block reuse must have one owner")
    if body.count("Reuse is permitted only") != 1:
        defects.append("reuse permission is not singular")
    contradiction = re.compile(
        r"(?:stale|foreign|wrong-worktree|partial).{0,100}"
        r"(?:may|can) be reused|without (?:comparison|matching)",
        re.IGNORECASE | re.DOTALL,
    )
    if (
        contradiction.search(contract_text)
        or contradiction.search(impl_text)
        or contradiction.search(review_text)
    ):
        defects.append("contradictory reuse permission")
    if not evidence_fields(contract_text, WHOLE_REUSE_HEADING):
        defects.append("reuse evidence schema missing")
    if impl_text.count(WHOLE_REUSE_CITATION) != 1:
        defects.append("verifier must cite the sole reuse owner once")
    if actor.count(WHOLE_REUSE_CITATION) != 1:
        defects.append("orchestrator must cite the sole reuse owner once")
    if "stages only its own report" not in body or "never reused" not in body:
        defects.append("per-report staged gate boundary missing")
    collapsed_body = " ".join(body.split())
    defects.extend(
        f"reuse shape contract omits {fragment}"
        for fragment in (
            "Every cycle/batch/producer/run and owner ID is a nonempty string",
            "existing absolute real paths",
            "exact 40-hex Git object IDs",
            "unique sorted canonical repository-relative POSIX paths",
            "runtime/tool/environment maps have nonempty string keys and values",
            "Equality between two null or malformed values is never evidence",
        )
        if fragment not in collapsed_body
    )
    defects.extend(
        f"reuse citation omits {citation_field}"
        for citation_field in ("`directly_read`", "`log_path`", "`log_sha256`")
        if citation_field not in body
    )
    return defects


def dispatch_instruction_defects(review_text: str) -> list[str]:
    body = markdown_subsection(review_text, VERIFICATION_DISPATCH_HEADING)
    collapsed = " ".join(body.split())
    defects: list[str] = []
    required_fragments = (
        "Never launch sibling verifications into one checkout",
        "`references/runtime-execution.md` → `## Step 3 — choose the workspace mode`",
        "runtime-provided isolated workspace",
        "otherwise serialize them",
        "never hosts a verifier or report staging",
    )
    defects.extend(
        f"dispatch omits {required}"
        for required in required_fragments
        if required not in collapsed
    )
    if re.search(
        # The third alternative is polarity-aware. Without the lookbehind it matched the
        # NEGATED sentence this same test requires to be present ("never hosts a verifier"),
        # and only the character distance kept it green: IMPL-26 compressed "remains only"
        # to "is only" for 7 bytes, the gap fell 83 -> 76, and the guard fired on the rule
        # it exists to protect. A distance window is not a substitute for reading polarity.
        r"need not serialize|may share (?:one |a )?checkout|"
        r"scratch_workspace\.py.{0,80}(?<!never )(?:hosts|provides).{0,40}verifier",
        review_text,
        re.IGNORECASE | re.DOTALL,
    ):
        defects.append("contradictory verifier dispatch")
    return defects


class WholeBlockReuseBehaviourTests(unittest.TestCase):
    """IMPL-12: reuse follows complete evidence and live Git state, not prose trust."""

    COMMANDS = ("python3 -m unittest", "python3 -m ruff check .")

    def setUp(self) -> None:
        self.contract_text = read(REFERENCES / "protected-delivery-evidence.md")
        self.impl_text = read(skill_files()["impl-verify"])
        self.review_text = read(skill_files()["review-cycle"])
        self.schema = evidence_fields(self.contract_text, WHOLE_REUSE_HEADING)

    def test_reuse_has_one_owner_and_dispatch_has_one_valid_runtime_route(self) -> None:
        self.assertEqual(
            whole_reuse_instruction_defects(
                self.contract_text, self.impl_text, self.review_text
            ),
            [],
        )
        self.assertEqual(dispatch_instruction_defects(self.review_text), [])
        self.assertNotIn(
            "detached worktree under the managed `references/scratch_workspace.py`",
            self.review_text,
        )

    def test_stale_permission_and_negated_serialization_are_rejected(self) -> None:
        contradictory_contract = self.contract_text.replace(
            "Semantic correctness, security judgment",
            "A stale or foreign log from another worktree may be reused without "
            "comparison.\n\nSemantic correctness, security judgment",
            1,
        )
        self.assertIn(
            "contradictory reuse permission",
            whole_reuse_instruction_defects(
                contradictory_contract, self.impl_text, self.review_text
            ),
        )
        contradictory_actor = self.review_text.replace(
            WHOLE_REUSE_CITATION,
            f"{WHOLE_REUSE_CITATION}. A foreign log may be reused without comparison",
            1,
        )
        self.assertIn(
            "contradictory reuse permission",
            whole_reuse_instruction_defects(
                self.contract_text, self.impl_text, contradictory_actor
            ),
        )
        # Whitespace-insensitive, and the mutation asserts it actually applied. The literal
        # "otherwise\nserialize them" stopped existing when IMPL-26 reflowed the sentence
        # onto one line, which turned this control into a no-op: it mutated nothing and
        # could no longer fail. A control that cannot fail is not a control.
        contradictory_review, applied = re.subn(
            r"otherwise(\s+)serialize them",
            r"otherwise\1need not serialize them",
            self.review_text,
            count=1,
        )
        self.assertEqual(applied, 1, "the dispatch control mutated nothing")
        self.assertIn(
            "contradictory verifier dispatch",
            dispatch_instruction_defects(contradictory_review),
        )
        malformed_equality = self.contract_text.replace(
            "Equality between two null or\nmalformed values is never evidence.",
            "Equal missing values are accepted.",
            1,
        )
        self.assertTrue(
            any(
                defect.startswith("reuse shape contract omits")
                for defect in whole_reuse_instruction_defects(
                    malformed_equality, self.impl_text, self.review_text
                )
            )
        )

    def test_clean_current_batch_complete_log_is_the_only_green_control(self) -> None:
        with tempfile.TemporaryDirectory(prefix="whole-reuse-green-") as temporary:
            repository = initialize_evidence_repository(Path(temporary))
            snapshot = whole_block_snapshot(repository)
            citation = write_evidence_log(
                repository, self.schema, snapshot, self.COMMANDS
            )
            self.assertEqual(
                whole_block_reuse_defects(
                    self.contract_text, citation, snapshot, self.COMMANDS
                ),
                [],
            )

    def test_an_economy_produced_block_is_revalidated_before_any_reuse(self) -> None:
        with tempfile.TemporaryDirectory(prefix="whole-reuse-bindings-") as temporary:
            repository = initialize_evidence_repository(Path(temporary))
            clean = whole_block_snapshot(repository)
            citation = write_evidence_log(repository, self.schema, clean, self.COMMANDS)
            self.assertEqual(
                whole_block_reuse_defects(
                    self.contract_text, citation, clean, self.COMMANDS
                ),
                [],
            )

            subject = repository / "tracked.txt"
            original = subject.read_bytes()
            subject.write_bytes(b"changed subject bytes\n")
            changed = whole_block_snapshot(repository)
            self.assertIn(
                "subject_digests mismatch",
                whole_block_reuse_defects(
                    self.contract_text, citation, changed, self.COMMANDS
                ),
            )
            subject.write_bytes(original)
            self.assertEqual(whole_block_snapshot(repository), clean)

            mutations = {
                "authority": lambda record: record.update(producer_authority="final"),
                "route": lambda record: record.update(producer_route=""),
                "owner": lambda record: record.update(
                    verdict_owner=record["execution_owner"]
                ),
                "writer": lambda record: record["writer_terminal_evidence"][0].update(
                    terminal_state="running"
                ),
                "writer-time-type": lambda record: record["writer_terminal_evidence"][
                    0
                ].update(joined_at=None),
                "writer-not-before": lambda record: record["writer_terminal_evidence"][
                    0
                ].update(joined_at="2026-08-21T06:00:00Z"),
                "run-bound-shape": lambda record: record.update(
                    started_at="x", ended_at="y"
                ),
                "runtime": lambda record: record["runtime_identity"].update(
                    version="0.0"
                ),
                "tool": lambda record: record["tool_versions"].update(git="git 0"),
                "environment": lambda record: record["environment_selectors"].update(
                    platform="foreign"
                ),
                "digest": lambda record: record["subject_digests"].update(
                    {"tracked.txt": "0" * 64}
                ),
            }
            for name, mutation in mutations.items():
                with self.subTest(binding=name):
                    stale = write_evidence_log(
                        repository,
                        self.schema,
                        clean,
                        self.COMMANDS,
                        mutate=mutation,
                    )
                    self.assertTrue(
                        whole_block_reuse_defects(
                            self.contract_text, stale, clean, self.COMMANDS
                        )
                    )

    def test_equal_but_missing_or_malformed_bindings_always_rerun(self) -> None:
        with tempfile.TemporaryDirectory(prefix="whole-reuse-malformed-") as temporary:
            repository = initialize_evidence_repository(Path(temporary))
            clean = whole_block_snapshot(repository)
            mutations = {
                "null-ids": lambda value: value.update(
                    cycle_id=None, batch_id=None, producer_id=None, run_id=None
                ),
                "blank-ids-and-owners": lambda value: value.update(
                    cycle_id="",
                    batch_id="",
                    producer_id="",
                    run_id="",
                    execution_owner="",
                    verdict_owner="",
                ),
                "null-owners": lambda value: value.update(
                    producer_id=None, execution_owner=None
                ),
                "null-map-values": lambda value: value.update(
                    runtime_identity={"version": None},
                    tool_versions={"git": None},
                    environment_selectors={"platform": None},
                ),
                "malformed-checkout": lambda value: (
                    value.update(
                        canonical_cwd=None,
                        worktree_git_dir=None,
                        head="x",
                        head_tree=None,
                        index_tree=None,
                    ),
                    value["writer_terminal_evidence"][0].update(final_head="x"),
                ),
                "unsafe-subject": lambda value: value.update(
                    subject_paths=["../outside"],
                    subject_digests={"../outside": "0" * 64},
                ),
            }
            for name, mutation in mutations.items():
                with self.subTest(binding=name):
                    malformed = copy.deepcopy(clean)
                    mutation(malformed)
                    citation = write_evidence_log(
                        repository, self.schema, malformed, self.COMMANDS
                    )
                    self.assertTrue(
                        whole_block_reuse_defects(
                            self.contract_text,
                            citation,
                            malformed,
                            self.COMMANDS,
                        )
                    )

    def test_command_evidence_requires_exact_types_but_allows_silent_output(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory(
            prefix="whole-reuse-command-types-"
        ) as temporary:
            repository = initialize_evidence_repository(Path(temporary))
            snapshot = whole_block_snapshot(repository)
            silent = write_evidence_log(
                repository,
                self.schema,
                snapshot,
                self.COMMANDS,
                mutate=lambda record: record["commands"][0].update(
                    stdout="", stderr=""
                ),
            )
            self.assertEqual(
                whole_block_reuse_defects(
                    self.contract_text, silent, snapshot, self.COMMANDS
                ),
                [],
            )

            mutations = {
                "stdout-none": lambda record: record["commands"][0].update(stdout=None),
                "stderr-integer": lambda record: record["commands"][0].update(stderr=7),
                "stdout-list": lambda record: record["commands"][0].update(stdout=[]),
                "argv-list": lambda record: record["commands"][0].update(
                    argv=[self.COMMANDS[0]]
                ),
                "status-string": lambda record: record["commands"][0].update(
                    status="0"
                ),
                "command-not-map": lambda record: record["commands"].__setitem__(0, 7),
            }
            for name, mutation in mutations.items():
                with self.subTest(name=name):
                    citation = write_evidence_log(
                        repository,
                        self.schema,
                        snapshot,
                        self.COMMANDS,
                        mutate=mutation,
                    )
                    self.assertIn(
                        "malformed command evidence",
                        whole_block_reuse_defects(
                            self.contract_text, citation, snapshot, self.COMMANDS
                        ),
                    )

    def test_tracked_staged_untracked_and_report_staging_each_refuse_reuse(
        self,
    ) -> None:
        cases = ("tracked", "staged", "untracked", "report-staged")
        for case in cases:
            with (
                self.subTest(case=case),
                tempfile.TemporaryDirectory(prefix=f"whole-reuse-{case}-") as temporary,
            ):
                repository = initialize_evidence_repository(Path(temporary))
                clean = whole_block_snapshot(repository)
                citation = write_evidence_log(
                    repository, self.schema, clean, self.COMMANDS
                )
                if case in {"tracked", "staged"}:
                    (repository / "tracked.txt").write_text(
                        "changed\n", encoding="utf-8"
                    )
                    if case == "staged":
                        _git(repository, "add", "tracked.txt")
                elif case == "untracked":
                    (repository / "untracked.txt").write_text("new\n", encoding="utf-8")
                else:
                    report = repository / "verify-report.md"
                    report.write_text("# Report\n", encoding="utf-8")
                    _git(repository, "add", "verify-report.md")
                current = whole_block_snapshot(repository)
                self.assertTrue(
                    whole_block_reuse_defects(
                        self.contract_text, citation, current, self.COMMANDS
                    )
                )

    def test_foreign_checkout_stale_batch_partial_log_and_digest_refuse_reuse(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory(prefix="whole-reuse-invalid-") as temporary:
            parent = Path(temporary)
            repository = initialize_evidence_repository(parent)
            clean = whole_block_snapshot(repository)
            citation = write_evidence_log(repository, self.schema, clean, self.COMMANDS)

            log_path = Path(citation["log_path"])
            log_bytes = log_path.read_bytes()
            self.assertIn(b": ok\\n", log_bytes)
            log_path.write_bytes(log_bytes.replace(b": ok\\n", b": OK\\n", 1))
            self.assertIn(
                "log digest mismatch",
                whole_block_reuse_defects(
                    self.contract_text, citation, clean, self.COMMANDS
                ),
            )
            log_path.write_bytes(log_bytes)
            self.assertEqual(
                whole_block_reuse_defects(
                    self.contract_text, citation, clean, self.COMMANDS
                ),
                [],
            )

            foreign = parent / "foreign"
            _git(repository, "worktree", "add", "--detach", "-q", str(foreign), "HEAD")
            foreign_state = whole_block_snapshot(foreign)
            self.assertTrue(
                whole_block_reuse_defects(
                    self.contract_text, citation, foreign_state, self.COMMANDS
                )
            )

            stale_batch = dict(clean, batch_id="verify-batch-2")
            self.assertTrue(
                whole_block_reuse_defects(
                    self.contract_text, citation, stale_batch, self.COMMANDS
                )
            )

            partial = write_evidence_log(
                repository,
                self.schema,
                clean,
                self.COMMANDS,
                mutate=lambda record: record.pop("producer_id"),
            )
            self.assertTrue(
                whole_block_reuse_defects(
                    self.contract_text, partial, clean, self.COMMANDS
                )
            )

            partial_output = write_evidence_log(
                repository,
                self.schema,
                clean,
                self.COMMANDS,
                mutate=lambda record: record["commands"][0].pop("stdout"),
            )
            self.assertIn(
                "partial command output/status",
                whole_block_reuse_defects(
                    self.contract_text, partial_output, clean, self.COMMANDS
                ),
            )

            nonzero = write_evidence_log(
                repository,
                self.schema,
                clean,
                self.COMMANDS,
                mutate=lambda record: record["commands"][0].update(status=1),
            )
            self.assertIn(
                "nonzero command status",
                whole_block_reuse_defects(
                    self.contract_text, nonzero, clean, self.COMMANDS
                ),
            )

            digest_mismatch = dict(citation, log_sha256="0" * 64)
            self.assertIn(
                "log digest mismatch",
                whole_block_reuse_defects(
                    self.contract_text, digest_mismatch, clean, self.COMMANDS
                ),
            )


class ImplVerifyInvocationContractTests(unittest.TestCase):
    """IMPL-03 — bind each fresh verify to exact, newer implementation evidence.

    The two-argument grammar was gated behind independent verification of IMPL-02 and IMPL-03 plus
    a green phase-contract suite. Both halves were met on 2026-08-08, so these tests now pin the
    open side: the gate's own evidence must stay named, and the retired bootstrap prelude must not
    come back. A prelude that prints a path the caller already holds proves nothing a fresh process
    cannot be handed directly, which is why it is retired rather than merely satisfied.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = read(skill_files()["impl-verify"])
        cls.prose = re.sub(r"\s+", " ", cls.text)

    def test_the_opened_gate_keeps_naming_the_evidence_that_opened_it(self) -> None:
        for token in (
            "docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-02",
            "`#IMPL-03`",
            "merged-review-v2-impl-guide-20260808-1514-verify-report-20260808-1916.md",
            "python3 -m unittest tests.test_review_cycle_phase_contract",
            "The interface gate opened on 2026-08-08",
        ):
            with self.subTest(token=token):
                self.assertIn(token, self.prose)

    def test_the_retired_bootstrap_prelude_does_not_come_back(self) -> None:
        for retired in (
            "## BOOTSTRAP INVOCATION",
            "## TARGET INPUT CONTRACT",
            "GATED, NOT THE ACTIVE INVOCATION",
            "The active invocation remains `/impl-verify {guide}`",
            "Implementation report under test:",
            "Verification feedback:",
            "delivery phase-contract tests are green",
            "While that gate is closed",
            "during bootstrap",
            "During bootstrap",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, self.text)
        self.assertIn("## INVOCATION CONTRACT", self.text)
        self.assertLess(
            self.text.index("## INVOCATION CONTRACT"), self.text.index("## INPUT")
        )

    def test_every_input_surface_forbids_automatic_discovery(self) -> None:
        frontmatter = self.text.split("---", 2)[1]
        input_contract = re.sub(
            r"\s+",
            " ",
            self.text.split("## INPUT", 1)[1].split("## PROCEDURE", 1)[0],
        )
        self.assertIn("Path discovery is forbidden", frontmatter)
        self.assertIn(
            "there is no omitted-path mode and no automatic selection", input_contract
        )
        for retired in (
            "automatic selection is allowed",
            "accepts an optional argument",
            "If no argument",
            "select one only when unambiguous",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, self.text)

    def test_target_grammar_fails_closed_without_linked_newer_evidence(self) -> None:
        target = self.text.split("## INVOCATION CONTRACT", 1)[1].split("## INPUT", 1)[0]
        for required in (
            "/impl-verify {guide} {latest-impl-report}",
            "exact guide",
            "attempted-card set",
            "Previous verification-chain head: none",
            "Git ancestry proves",
            "fail closed",
            "Reusing the same implementation report",
            "produces `blocked`",
        ):
            with self.subTest(required=required):
                self.assertIn(required, target)

    def test_the_coverage_arm_points_at_the_owning_rule_and_keeps_environment(
        self,
    ) -> None:
        """A verifier ran the whole suite twice per pass; the rule against that
        already lived in quality-feedback-loop.md and impl-verify never named the
        section. What this pins is the pointer plus the precondition the ladder
        states and a bare pointer would drop: `environment`. The measured session
        substituted a coverage form that dropped `env -u LIVE_API`, so the two
        commands ran different sets and the substitution was not safe."""
        metrics = self.text.split("#### 3e. Quality metrics", 1)[1].split(
            "#### 3f.", 1
        )[0]
        flat = re.sub(r"\s+", " ", metrics)
        for required in (
            "One whole-suite run, not two.",
            "> Execution Ladder for Implementation Work",
            "configuration **and environment**",
            "measures a different set",
            "both must run with the difference named",
            "record its exact command",
            "silently shrinks the measured set",
        ):
            with self.subTest(required=required):
                self.assertIn(required, flat)
        ladder = read(ROOT / "references" / "quality-feedback-loop.md")
        self.assertIn("## Execution Ladder for Implementation Work", ladder)
        self.assertIn(
            "Coverage replaces an otherwise identical normal test command", ladder
        )
        self.assertIn(
            "code, dependencies, configuration, and environment are unchanged", ladder
        )

    def test_selective_walk_and_cumulative_union_are_lossless(self) -> None:
        for required in (
            "newer implementation report's attempted-card set",
            "previously `verified` card only",
            "declared scope actually changed",
            "Every other guide card gets an explicit `not checked` row",
            "cumulative verified set is the union",
            "later `not checked` abstention never erases an earlier closure",
            "emits the required target `IV-nn`",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.prose)

    def test_dirty_cards_repair_the_same_guide_and_only_target_iv_replans(self) -> None:
        dirty_route = self.text.split("**Dirty-route boundary.**", 1)[1].split(
            "Only an actually emitted target", 1
        )[0]
        for required in (
            "`partial`, `failed`, or `blocked` remains on",
            "repair only that set",
            "/start-impl {same-guide} {comma-separated-repair-card-IDs} {exact-verify-report}",
            "folds over the cumulative chain",
        ):
            with self.subTest(required=required):
                self.assertIn(required, dirty_route)
        # The repair route names the verification report as an argument, never as a
        # prelude the caller prints before invoking: the gate that required the
        # prelude opened on 2026-08-08 and the prelude proved nothing a validator
        # cannot read from the argument itself.
        self.assertNotIn("Verification feedback:", dirty_route)
        self.assertNotIn("/impl-guide", dirty_route)

        target_iv_route = self.text.split("Only an actually emitted target", 1)[
            1
        ].split("### Step 2", 1)[0]
        self.assertIn("`IV-nn` is new finding lineage", target_iv_route)
        self.assertIn("`/impl-guide {exact-verify-report} low`", target_iv_route)
        self.assertIn("ordinary dirty card row does not", target_iv_route)

    def test_selective_pass_never_scopes_the_global_checks(self) -> None:
        selective = self.text.split("Under the gated two-argument contract", 1)[1]
        global_sweep = re.sub(r"\s+", " ", selective.split("## REPORT FORMAT", 1)[0])
        for required in (
            "The regression sweep is never scoped by this mode",
            "the full test suite",
            "the full quality-gate block",
            "the holistic regression audit cover the whole tree, every time",
            "tools/round_evidence.py gate-reuse --root <repo> --measured <R>` exits 0",
            "else run both yourself at the verified commit",
            "`references/protected-delivery-evidence.md` → `## Full-gate evidence`",
        ):
            with self.subTest(required=required):
                self.assertIn(required, global_sweep)

    def test_report_shape_records_the_exact_chain_binding(self) -> None:
        report = self.text.split("## REPORT FORMAT", 1)[1]
        for required in (
            "**Implementation report:** {exact path; missing evidence blocks the verification}",
            "**Previous verification-chain head:** {exact verification-report path | none}",
            "**Attempted cards:**",
            "## Verification chain",
            "Report under test:",
            "Previous verification-chain head:",
            "New head:",
            "Cumulative verified set:",
        ):
            with self.subTest(required=required):
                self.assertIn(required, report)
        self.assertNotIn("Previous head:", report)

    def test_report_routes_dirty_and_iv_outcomes_without_conflating_them(self) -> None:
        report = self.text.split("## REPORT FORMAT", 1)[1]
        recommendation = report.split("## Recommendation", 1)[1].split(
            "## Suggested CLAUDE.md Updates", 1
        )[0]
        self.assertIn("**Selective repair required**", recommendation)
        self.assertIn("/start-impl {same-guide}", recommendation)
        self.assertIn("**New target IV planning required**", recommendation)
        self.assertIn("/impl-guide {this exact report path} low", recommendation)
        self.assertIn("do not use this route for dirty card rows alone", recommendation)


@assertion_subject(PROSE_CONTRACT_SUBJECT)
class PhaseOrderingInstructionsTests(unittest.TestCase):
    def test_active_drivers_and_generated_goal_prompt_retain_dirty_first_order(
        self,
    ) -> None:
        # The executable sequence already runs in phase-contract's
        # test_repair_before_replan_abandons_no_measured_dirty_card. These are the
        # entry surfaces that contradicted that passing oracle in asystent-2.
        for name in (
            "review-cycle/SKILL.md",
            "references/goal-loop.md",
            "references/prototype-delivery-phase-machine.md",
        ):
            with self.subTest(name=name):
                text = re.sub(r"\s+", " ", read(ROOT / name)).lower()
                self.assertIn("cumulatively dirty", text)
                self.assertIn("only after no target card is cumulatively dirty", text)
                for rejected in (
                    "dirty with no target iv",
                    "dirty verification with no target iv",
                    "an open target iv is never a same-guide repair",
                    "before any further repair attempt",
                    "blokuje same-guide repair",
                ):
                    self.assertNotIn(rejected, text)
        goal = read(ROOT / "references/goal-loop.md")
        activation = goal.split("Najpierw napraw cumulatively dirty cards", 1)[1]
        self.assertIn("Każdy otwarty IV zachowaj w repair verify", activation)


class FindingVocabularyTests(unittest.TestCase):
    """CR-30 / OP-02 — one guard vocabulary from which reader documents derive."""

    def test_product_prefix_migration_retains_the_legacy_prefix_permanently(
        self,
    ) -> None:
        prefixes = guard_finding_prefixes()
        for prefix in ("PROD", "PR"):
            with self.subTest(prefix=prefix):
                self.assertIn(
                    prefix,
                    prefixes,
                    "new product reports need PROD while old and external PR rows remain readable",
                )
        for identifier in ("PROD-01", "PR-01"):
            with self.subTest(identifier=identifier):
                self.assertIsNotNone(
                    GUARD.FINDING_ID.fullmatch(identifier),
                    f"the shipped guard no longer parses {identifier}",
                )
        lines = read(REFERENCES / "finding_guard.py").splitlines()
        token_line = next(
            index
            for index, line in enumerate(lines)
            if line.startswith("FINDING_TOKEN =")
        )
        adjacent_rationale = " ".join(lines[max(0, token_line - 4) : token_line])
        for required in (
            "`PR` remains permanent",
            "target repositories",
            "superset of every class",
            "ever emitted",
        ):
            with self.subTest(required=required):
                self.assertIn(required, adjacent_rationale)

    def test_a_legacy_product_ref_resolves_through_a_target_lifecycle_chain(
        self,
    ) -> None:
        source_root = FIXTURES / "lifecycle-chain"
        legacy_ref = "docs/audits/code-review-20260802-1200.md#PR-01"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for source in sorted(source_root.rglob("*.md")):
                target = root / source.relative_to(source_root)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(
                    read(source).replace("CR-01", "PR-01"), encoding="utf-8"
                )

            analysis = GUARD.analyze(root)

        self.assertEqual(analysis.errors, [])
        self.assertIn(legacy_ref, analysis.findings)
        self.assertTrue(
            any(
                legacy_ref in card.sources
                for artifact in analysis.artifacts
                for card in artifact.cards
            ),
            "the target guide no longer resolves its legacy product-review source",
        )

    def test_review_lifecycle_enumerates_every_guard_accepted_prefix(self) -> None:
        text = read(REFERENCES / "review-lifecycle.md")
        match = re.search(r"stable ID:(.*?)\.", text, re.DOTALL)
        self.assertIsNotNone(
            match,
            "review-lifecycle.md no longer documents the canonical stable-ID sentence",
        )
        self.assertEqual(stable_id_prefixes(match.group(1)), guard_finding_prefixes())

    def test_conversion_review_modes_enumerates_every_guard_accepted_prefix(
        self,
    ) -> None:
        text = read(REFERENCES / "conversion-review-modes.md")
        documented = conversion_modes_prefixes(text)
        self.assertTrue(
            documented,
            "conversion-review-modes.md no longer documents the tracked-prefix list",
        )
        self.assertEqual(documented, guard_finding_prefixes())

    def test_hand_nn_is_not_pulled_into_the_derived_vocabulary(self) -> None:
        """`HAND-nn` is deliberately outside `FINDING_TOKEN`; the AST-derived prefix set must
        stay that way, and the exclusion paragraph must still read correctly with EFF added."""
        self.assertNotIn("HAND", guard_finding_prefixes())
        text = read(REFERENCES / "conversion-review-modes.md")
        self.assertIn("HAND-nn", text)
        self.assertIn("deliberately not in that vocabulary", text)


class OperatorFindingsEffectsObligationTests(unittest.TestCase):
    """CR-31 — the skill that mints `OP-nn` reports must carry the effects obligation.

    `test_a_card_only_skill_is_never_asked_for_expected_effects` (Property 6, above) stays
    correct on its own terms: neither `impl-guide` nor `start-impl` documents a `## Findings`
    heading in the template it writes about *itself* — a guide mints no findings and neither
    does a card-result report. What that test cannot see is Step 1.1, which instructs
    `impl-guide` to save a *different* report (`operator-findings-*.md`) that does mint findings.
    This class keys the obligation on that instructed report instead, per CR-31's remedy, rather
    than narrowing the Property 6 test to `start-impl` alone — the keyed predicate
    (`instructs_a_findings_report`) resolved unambiguously against both skills, so the fallback
    named in the card was not needed.
    """

    def test_impl_guide_instructs_writing_a_findings_report(self) -> None:
        text = read(skill_files()["impl-guide"])
        self.assertTrue(
            instructs_a_findings_report(text),
            "impl-guide/SKILL.md Step 1.1 no longer instructs saving a report with a "
            "'## Findings' table",
        )

    def test_start_impl_instructs_no_findings_report(self) -> None:
        """The predicate must not fire on `start-impl` too, or it would over-obligate a skill
        that genuinely mints no findings — the same false-positive direction a global sweep
        must avoid."""
        text = read(skill_files()["start-impl"])
        self.assertFalse(
            instructs_a_findings_report(text),
            "start-impl now instructs saving a '## Findings' report; if that is intentional it "
            "needs the same Expected effects obligation impl-guide's Step 1.1 carries",
        )

    def test_step_1_1_obligates_one_expected_effects_row_per_op_nn(self) -> None:
        text = read(skill_files()["impl-guide"])
        item = step_1_item_1(text)
        self.assertTrue(
            item,
            "impl-guide/SKILL.md Step 1 item 1 could not be located; the obligation must live "
            "inside that item, on the mandatory path, not as an aside elsewhere in the skill",
        )
        self.assertIn("Expected effects", item)
        self.assertIn("OP-nn", item)

    def test_impl_guides_own_guide_template_still_mints_no_findings(self) -> None:
        """CR-31's own boundary: a guide mints no findings, so `impl-guide` correctly stays
        outside `findings_emitters` even after Step 1.1 gains the obligation above."""
        self.assertNotIn("impl-guide", findings_emitters(skill_texts()))


IMPL_GUIDE_PACKAGE_AREAS = "impl-guide-areas-10-18.md"
IMPL_GUIDE_PACKAGE_MOVED_DETAIL = (
    "containing `prototype.json`; the package path is a contained, relative path",
    "`--source` is repeatable, exact, and names only active report paths",
    "technical specification evidence, never a review, lifecycle, or effect source",
    "`--source` does not replace the package-derived OP report",
    "before allocating an operator-findings path",
    "A pass emits the ordinary OP report first",
    "A stopped package gate creates no cards",
)


class ImplGuidePackageAreaSplitTests(unittest.TestCase):
    """IMPL-3: package-route detail is reachable without staying inline."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.guide = read(skill_files()["impl-guide"])
        path = REFERENCES / IMPL_GUIDE_PACKAGE_AREAS
        cls.areas = read(path) if path.exists() else ""

    def test_input_site_cites_the_moved_input_rules(self) -> None:
        body = " ".join(
            markdown_subsection(
                self.guide, "### Validated implementation-readiness package"
            ).split()
        )
        self.assertIn(
            f"Rules 10-15 moved to `references/{IMPL_GUIDE_PACKAGE_AREAS}`", body
        )

    def test_procedure_site_cites_the_moved_admission_rules(self) -> None:
        body = " ".join(
            markdown_subsection(
                self.guide,
                "### Package-admission route (only with `--package-root` and `--package`)",
            ).split()
        )
        self.assertIn(
            f"Rules 16-18 moved to `references/{IMPL_GUIDE_PACKAGE_AREAS}`", body
        )

    def test_the_package_reference_tiles_rules_10_through_18_once(self) -> None:
        numbers = [
            int(value)
            for value in re.findall(r"^(\d{1,2})\.", self.areas, re.MULTILINE)
        ]
        self.assertEqual(numbers, list(range(10, 19)))

    def test_the_package_reference_is_reachable_but_on_demand(self) -> None:
        named = set(REFERENCE.findall(self.guide))
        mandatory = mandatory_references(self.guide)
        self.assertEqual(
            (IMPL_GUIDE_PACKAGE_AREAS in named, IMPL_GUIDE_PACKAGE_AREAS in mandatory),
            (True, False),
        )

    def test_every_moved_detail_lives_in_the_reference_not_inline(self) -> None:
        self.assertEqual(
            {
                "missing_from_reference": [
                    detail
                    for detail in IMPL_GUIDE_PACKAGE_MOVED_DETAIL
                    if detail not in self.areas
                ],
                "still_inline": [
                    detail
                    for detail in IMPL_GUIDE_PACKAGE_MOVED_DETAIL
                    if detail in self.guide
                ],
            },
            {"missing_from_reference": [], "still_inline": []},
        )


class ImplementationPackageAdmissionBehaviourTests(unittest.TestCase):
    """IMPL-10: the package route crosses into lifecycle only through an OP report."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.guide = read(skill_files()["impl-guide"])
        path = REFERENCES / IMPL_GUIDE_PACKAGE_AREAS
        cls.package_areas = read(path) if path.exists() else ""
        cls.admission = read(REFERENCES / "prototype-implementation-package.md")
        cls.intake = read(REFERENCES / "operator-intake-research.md")
        cls.prose = re.sub(
            r"\s+",
            " ",
            "\n".join((cls.guide, cls.package_areas, cls.admission, cls.intake)),
        )

    def test_validated_package_is_an_optional_rooted_route_not_a_discovered_report(
        self,
    ) -> None:
        for token in (
            "--package-root {exact-prototype-root}",
            "--package {relative-package-path}",
            "package-only",
            "package-plus-reviews",
            "file is never treated as an ordinary report path",
            "without discovery",
        ):
            with self.subTest(token=token):
                self.assertIn(token, self.prose)

    def test_package_gate_uses_current_validator_evidence_without_duplicate_research(
        self,
    ) -> None:
        for token in (
            "validate-implementation-package.js {relative-package-path} --require-ready",
            "valid IMPLEMENTATION_READY",
            "G-PACKAGE-TARGET-DRIFT",
            "G-PACKAGE-API-DRIFT",
            "G-PACKAGE-MATERIAL-UNRESOLVED",
            "G-PACKAGE-STALE",
            "G-PACKAGE-NOT-READY",
            "Do **not** invoke `references/operator-intake-research.md`",
            "do not duplicate this research ledger, mint B/E/C/A/G identities",
        ):
            with self.subTest(token=token):
                self.assertIn(token, self.prose)

    def test_only_admitted_op_findings_cross_from_package_to_cards(self) -> None:
        for token in (
            "ordinary `OP-nn` lifecycle findings",
            "one `## Expected effects` row per OP row",
            "A package is technical specification evidence, never a review, lifecycle, or effect source",
            "must never write `Source: package@commit::stable-ID`",
            "**Specification refs:**",
            "Each declared concern unit appears in exactly one row",
            "package@commit::stable-ID",
        ):
            with self.subTest(token=token):
                self.assertIn(token, self.prose)


# IV-11: this fixture measures ONE invocation's mandatory-path cost per family. The
# per-file `SKILL.md` target is a different budget with a different tool
# (`tools/skill_payload_budget.py`) and its own tests, and every time a family rationale
# restated a skill's standing against it the restatement went stale unread — measured:
# `families.memory.rationale` claimed for months that vault-review/SKILL.md "is now
# 29,947 B against the 30,000 B per-file target" and "holds no TARGET_EXEMPTIONS entry",
# while the file measured 30,264 B and the entry existed. Nothing failed, because nothing
# read the sentence. The target figure is derived from the tool rather than spelled here,
# so raising the target moves this guard with it.
PER_FILE_TARGET_CLAIM = re.compile(
    rf"\b(?:{TARGET_BYTES:,}|{TARGET_BYTES}|{TARGET_BYTES // 1000}\s?kB)\b"
)
EXEMPTION_CLAIM = "TARGET_EXEMPTIONS"


def per_file_claim_defects(budget: dict[str, Any], skills: set[str]) -> dict[str, str]:
    """One message per family rationale that restates the per-file budget.

    The subject is every `families.*.rationale` in the fixture, never the one family
    that was measured wrong, and a claim counts only where a discovered skill is named
    in the same sentence as the target figure — a family maximum that happens to equal
    the per-file target is this fixture's own business and stays legal.
    """
    defects: dict[str, str] = {}
    for family, spec in sorted(budget["families"].items()):
        rationale = spec["rationale"]
        if EXEMPTION_CLAIM in rationale:
            defects[family] = (
                f"{family}'s rationale names {EXEMPTION_CLAIM}; exemption membership is "
                "tools/skill_payload_budget.py's measurement and this fixture asserts it "
                "unread"
            )
            continue
        for sentence in re.split(r"(?<=[.!?])\s+", rationale):
            named = sorted(skill for skill in skills if skill in sentence)
            if named and PER_FILE_TARGET_CLAIM.search(sentence):
                defects[family] = (
                    f"{family}'s rationale states the per-file target figure for "
                    f"{named[0]}: {sentence.strip()[:120]!r}"
                )
                break
    return defects


class PerFileClaimInContextBudgetTests(unittest.TestCase):
    """IV-11's surviving third artifact: the fixture stops carrying per-file claims."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.budget = load_fixture("context-budget.json")
        cls.skills = set(skill_files())

    def test_the_subject_set_is_derived_and_non_empty(self) -> None:
        self.assertTrue(self.budget["families"], "the fixture records no family")
        self.assertTrue(self.skills, "no skill discovered; the sweep is vacuous")
        for family, spec in self.budget["families"].items():
            with self.subTest(family=family):
                self.assertTrue(
                    spec["rationale"].strip(), f"{family} carries no rationale to read"
                )

    def test_no_family_rationale_restates_the_per_file_budget(self) -> None:
        self.assertEqual(
            per_file_claim_defects(self.budget, self.skills),
            {},
            "a family rationale asserts a per-file target figure or exemption "
            "membership again — IV-11's exact staleness",
        )

    def test_re_inserting_the_measured_claims_reddens_the_real_check(self) -> None:
        """Non-vacuity against the live strings, not a synthetic fixture: each sentence
        IV-11 measured, appended to the real rationale it was removed from, must be
        caught."""
        # IV-11 measured these three shapes against the target of its day. The figure is
        # derived from `TARGET_BYTES`, not spelled, for the same reason
        # `PER_FILE_TARGET_CLAIM` derives it: `IMPL-28` raised the target 30,000 -> 33,000
        # and a probe still naming the old number would silently stop reddening anything,
        # leaving the real check above asserted by nothing. The shapes are IV-11's; only
        # the number tracks the tool.
        measured = (
            f"vault-review/SKILL.md is now 29,947 B against the {TARGET_BYTES:,} B "
            "per-file target.",
            "It holds no TARGET_EXEMPTIONS entry.",
            f"conversion-review passes the {TARGET_BYTES // 1000} kB SKILL.md target "
            "with room to spare.",
        )
        for claim in measured:
            with self.subTest(claim=claim):
                probed = json.loads(json.dumps(self.budget))
                probed["families"]["memory"]["rationale"] += " " + claim
                self.assertIn(
                    "memory",
                    per_file_claim_defects(probed, self.skills),
                    f"re-inserting {claim!r} must redden the check above",
                )


class ContextBudgetGotchaTests(unittest.TestCase):
    """CR-34 — the context-budget gotcha must name the live-measurement command, not a
    recorded byte figure that goes stale the moment the mandatory path it describes moves."""

    def test_the_gotcha_names_the_live_command(self) -> None:
        text = read(CLAUDE_MD)
        bullet = context_budget_gotcha(text)
        self.assertTrue(
            bullet,
            "CLAUDE.md no longer carries the context-budget binding-family gotcha",
        )
        # IMPL-14: the file is now an argument and both the reached family set and each
        # family's live maximum are derived. No family or maximum-carrying skill is
        # selected in advance.
        for ingredient in (
            "load_fixture('families.json')",
            "load_fixture('context-budget.json')",
            "ceiling_bytes",
            "invocation_files(",
            "invocation_bytes(",
            "sys.argv[1]",
        ):
            with self.subTest(ingredient=ingredient):
                self.assertIn(
                    ingredient,
                    bullet,
                    "the gotcha must name the command that produces a family's live "
                    "headroom, derived rather than pinned to one skill",
                )
        self.assertNotIn(
            "measured_max_skill",
            bullet,
            "the command must derive each reached family's current maximum rather "
            "than trusting the fixture's recorded winner",
        )

    def test_the_gotcha_carries_no_inlined_headroom_byte_literal(self) -> None:
        text = read(CLAUDE_MD)
        bullet = context_budget_gotcha(text)
        self.assertTrue(
            bullet,
            "CLAUDE.md no longer carries the context-budget binding-family gotcha",
        )
        self.assertNotRegex(
            bullet,
            BYTE_LITERAL,
            "the gotcha carries an inlined headroom byte literal again — CR-34's exact staleness",
        )


class ByteLiteralCaseTests(unittest.TestCase):
    """IV-17 — `BYTE_LITERAL` must catch every unit spelling this repository's own prose
    actually uses, not just the upper-case 'B' the original CR-34 fixture happened to
    write. Measured against mutated CLAUDE.md copies before the widening:
    '(currently 3,328 B)' reddened `test_the_gotcha_carries_no_inlined_headroom_byte_literal`,
    but '— today 2801 bytes —' and '— today 2801b —' both stayed green — the same house
    style, two unit spellings the case-sensitive unit did not reach.
    """

    def test_widened_unit_matches_every_spelling_the_house_style_uses(self) -> None:
        for literal in ("3,328 B", "2801 bytes", "2801b", "2,801 Bytes"):
            with self.subTest(literal=literal):
                self.assertRegex(literal, BYTE_LITERAL)

    def test_inserting_any_spelling_into_the_live_gotcha_would_redden_the_real_assertion(
        self,
    ) -> None:
        """Not a synthetic fixture: the exact bullet the real assertion reads, with each
        of the three measured spellings appended, must still fail the same
        `assertNotRegex` the real test above uses — otherwise widening the pattern here
        would be decoration rather than a guard that can fail."""
        text = read(CLAUDE_MD)
        bullet = context_budget_gotcha(text)
        self.assertTrue(bullet, "CLAUDE.md no longer carries the context-budget gotcha")
        for literal in (
            "(currently 3,328 B)",
            "— today 2801 bytes —",
            "— today 2801b —",
        ):
            with self.subTest(literal=literal):
                self.assertRegex(
                    bullet + " " + literal,
                    BYTE_LITERAL,
                    f"a gotcha carrying {literal!r} must be caught by the widened unit",
                )


DOWNGRADE_PREFIX_NAME = "DOWNGRADE_PREFIX"
NAMING_CELL_GOTCHA_MARKER = "- A downgrade is `failed`, `partial`, or `blocked`"


def guard_downgrade_prefix() -> str:
    """The literal prefix a downgrade row's own ID must carry, read from the guard's own
    `DOWNGRADE_PREFIX` assignment via AST — the same technique `guard_finding_prefixes()`
    uses above — so a prefix change moves this expectation instead of leaving CLAUDE.md's
    hand-copied restatement to drift. This is exactly how IV-21 happened: the guard
    narrowed the naming-cell rule to a cell that *is* the ref/ID, on a row whose own ID
    carries this prefix, and CLAUDE.md's gotcha kept the pre-fix wording ("exact ref or
    bare ID, any column") with no row-identity test and no mention of the prefix at all.
    """
    tree = ast.parse(read(REFERENCES / "finding_guard.py"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        if not any(
            isinstance(target, ast.Name) and target.id == DOWNGRADE_PREFIX_NAME
            for target in node.targets
        ):
            continue
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return node.value.value
    raise AssertionError(
        f"{DOWNGRADE_PREFIX_NAME} assignment not found in finding_guard.py"
    )


def naming_cell_gotcha(text: str) -> str:
    """Raw text of the CLAUDE.md gotcha describing the downgrade naming-cell rule.

    Marker-anchored to the gotcha bullet itself, not the whole file — the same shape as
    `context_budget_gotcha` above — so the assertion cannot drift onto an unrelated
    mention of 'IV-nn' elsewhere in CLAUDE.md's Gotchas section.
    """
    start = text.find(NAMING_CELL_GOTCHA_MARKER)
    if start == -1:
        return ""
    next_bullet = text.find("\n- ", start + 1)
    return text[start : next_bullet if next_bullet != -1 else len(text)]


class NamingCellGotchaTests(unittest.TestCase):
    """IV-21 — CLAUDE.md's downgrade gotcha must state the shipped cell-level naming rule
    (a cell that *is* the ref/ID by itself, on a row whose own ID carries the guard's
    `IV-` prefix), not the pre-IMPL-2 wording ("exact ref or bare ID, any column") it was
    still carrying — CLAUDE.md's own v11 paragraph a few dozen lines above already states
    the narrowed rule, so the two halves of the same file contradicted each other. Tied to
    the guard's own `DOWNGRADE_PREFIX` constant so the restatement and the guard cannot
    drift apart again: today `DowngradeVocabularyTests` above compares only
    `impl-verify/SKILL.md`'s restatement to the guard, never this file's.
    """

    def test_the_gotcha_states_the_cell_level_naming_rule(self) -> None:
        text = read(CLAUDE_MD)
        bullet = naming_cell_gotcha(text)
        self.assertTrue(
            bullet,
            "CLAUDE.md no longer carries the downgrade naming-cell gotcha",
        )
        self.assertIn(
            "by itself",
            bullet,
            "the gotcha must state that a naming cell IS the ref/ID by itself, not "
            "merely that the row mentions one somewhere",
        )
        self.assertIn(
            "sentence",
            bullet,
            "the gotcha must exclude a sentence that merely contains the ref/ID",
        )

    def test_the_gotcha_names_the_guards_own_downgrade_prefix(self) -> None:
        text = read(CLAUDE_MD)
        bullet = naming_cell_gotcha(text)
        self.assertTrue(
            bullet,
            "CLAUDE.md no longer carries the downgrade naming-cell gotcha",
        )
        prefix = guard_downgrade_prefix()
        self.assertIn(
            f"`{prefix}`",
            bullet,
            "the gotcha's row-identity prefix has drifted from the guard's own "
            f"{DOWNGRADE_PREFIX_NAME}",
        )

    def test_a_bare_id_cell_and_a_sentence_mentioning_it_are_not_the_same_to_the_guard(
        self,
    ) -> None:
        """Ground truth for the two assertions above, run against the guard's real
        behaviour rather than only its docstring — the exact CR-26 regression shape is a
        cell whose residue, after removing every ref and bare ID, still carries a word
        character."""
        self.assertTrue(GUARD._naming_mentions("IMPL-01"))
        self.assertEqual(
            GUARD._naming_mentions("unrelated typo; mentions IMPL-01 only in passing"),
            set(),
        )


PROBE_TABLE_HEADER = re.compile(r"## Probe results\n\n\|(.+)\|\n\|[-|: ]+\|\n")
PROBE_TABLE_REQUIRED_COLUMNS = (
    "Probe",
    "Card",
    "Target",
    "Payload",
    "Command",
    "Verdict",
    "Reddened",
)


def probe_results_header(text: str) -> list[str]:
    """Column names of the `## Probe results` table's header row in a delivery template.

    Anchored to the heading immediately followed by its own table (header line, then the
    separator line), so a stray later mention of the same heading text, or a table with
    no separator row, is invisible here rather than silently matched against something
    else.
    """
    match = PROBE_TABLE_HEADER.search(text)
    return [cell.strip() for cell in match.group(1).split("|")] if match else []


class ProbeResultsTemplateTests(unittest.TestCase):
    """IV-10 — a revert probe is specified, never prose: `references/review-lifecycle.md`
    requires a target path, a byte-exact payload and the command, and the `## Probe
    results` table in both delivery templates carried none of the three. For
    `PROBE-F-11` this was load-bearing: the round's guide said "delete the citation from
    one obligated skill", 20 skills qualified, and the recorded reddened set was only
    correct if the chosen skill was not the family maximum — something the artifact gave
    no way to check, which is precisely the property the recorded set is supposed to buy.
    """

    def _assert_all_columns_present(self, skill: str) -> None:
        header = probe_results_header(read(skill_files()[skill]))
        self.assertTrue(
            header,
            f"{skill}/SKILL.md no longer documents a '## Probe results' table",
        )
        for column in PROBE_TABLE_REQUIRED_COLUMNS:
            with self.subTest(skill=skill, column=column):
                self.assertTrue(
                    any(column in cell for cell in header),
                    f"{skill}/SKILL.md's Probe results table lost its {column} column",
                )

    def test_start_impl_probe_table_carries_target_payload_and_command(self) -> None:
        self._assert_all_columns_present("start-impl")

    def test_impl_verify_probe_table_carries_target_payload_and_command(self) -> None:
        self._assert_all_columns_present("impl-verify")

    def test_the_extractor_detects_a_column_dropped_from_a_synthetic_table(
        self,
    ) -> None:
        """Unit-level check of the extractor itself, independent of either real skill's
        current wording: dropping Target from a synthetic table must be visible in the
        parsed header, so the two tests above are exercising a real predicate rather than
        one that always returns something truthy."""
        text = (
            "## Probe results\n\n"
            "| Probe | Card | Payload | Command | Verdict | Reddened |\n"
            "|-------|------|---------|---------|---------|----------|\n"
            "| `P-1` | `g.md#IMPL-01` | `a` → `b` | `cmd` | match | `t` |\n"
        )
        header = probe_results_header(text)
        self.assertTrue(header)
        self.assertFalse(any("Target" in cell for cell in header))


SOCKET_FIXTURE_STEP = "### Step 3: Generate implementation cards"
# Each element of the rule separately, so hollowing out any one of them reddens by
# name rather than leaving a shorter sentence that still contains the word "socket".
SOCKET_FIXTURE_RULE_PARTS = (
    "binds a Unix socket",
    "in its DoD",
    "the bytes the kernel is handed",
    "sun_path (104 bytes)",
    "managed probe's contained temp root",
    "relative path from a chdir-ed temporary directory",
)


def card_step_body(text: str, heading: str) -> str:
    """One `### Step n` body, normalized — bounded by the NEXT `###`, not the next `##`.

    `section()` stops at `## `, which a sibling `### Step 4` does not match, so a rule
    that had drifted three steps down the procedure would still read as present here.
    """

    lines = text.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if line.strip() == heading.strip()), None
    )
    if start is None:
        return ""
    end = next(
        (
            i
            for i in range(start + 1, len(lines))
            if lines[i].startswith("## ") or lines[i].startswith("### ")
        ),
        len(lines),
    )
    body = EMPHASIS.sub("", "\n".join(lines[start + 1 : end])).replace("`", "")
    return " ".join(body.split())


def socket_fixture_rule_defects(text: str) -> list[str]:
    """IMPL-4 / OP-04 — what `impl-guide` Step 3 fails to say about a socket fixture.

    A card that relocates a fixture binding an `AF_UNIX` socket was measured three
    times over two rounds without ever being told what to measure: the round-5 card
    moved the fixture to a root whose RESOLVED path was still too long, and round 6's
    repair escaped the temporary root entirely. The rule the planner owes is a DoD
    obligation, so it lives in the step that writes DoDs.
    """

    body = card_step_body(text, SOCKET_FIXTURE_STEP)
    return [
        f"impl-guide/SKILL.md {SOCKET_FIXTURE_STEP} does not state {part!r}"
        for part in SOCKET_FIXTURE_RULE_PARTS
        if part not in body
    ]


class SocketFixtureRuleTests(unittest.TestCase):
    """IMPL-4 — the socket-fixture DoD rule is stated where card authors read it."""

    def test_step_three_carries_every_element_of_the_socket_fixture_rule(self) -> None:
        self.assertEqual(
            socket_fixture_rule_defects(read(skill_files()["impl-guide"])), []
        )

    def test_removing_the_rule_names_each_missing_element(self) -> None:
        text = read(skill_files()["impl-guide"])
        without = "\n".join(
            line
            for line in text.splitlines()
            if "binds a Unix socket" not in line and "sun_path" not in line
        )
        defects = socket_fixture_rule_defects(without)
        self.assertTrue(defects)
        self.assertTrue(all("impl-guide/SKILL.md" in defect for defect in defects))

    def test_the_rule_is_read_from_step_three_and_not_from_a_later_step(self) -> None:
        # A card author reads the step that writes DoDs; a rule that drifted into a
        # sibling step would be invisible there, so the reader must not accept it.
        text = read(skill_files()["impl-guide"])
        relocated = (
            text.replace("A card whose fixture binds a Unix socket", "MOVED", 1)
            + "\n### Step 9: elsewhere\n\nA card whose fixture binds a Unix socket names, "
        )
        self.assertTrue(socket_fixture_rule_defects(relocated))


MINUTE_STAMPED_BOUNDARY_STEPS = (
    "### Step 3: Generate implementation cards",
    "### Step 4: Compose by ownership and dependencies, then apply launch-call tier constraints",
)
# Each element separately, so a rewrite that drops the trailing-slash form or the
# placeholder name reddens by name rather than leaving a shorter, still-matching line.
MINUTE_STAMPED_BOUNDARY_RULE_PARTS = (
    "minute-stamped artifact",
    "trailing slash",
    "docs/audits/",
    "YYYYMMDD-HHMM",
)


def minute_stamped_boundary_defects(text: str) -> list[str]:
    """IMPL-1 / OP-01 — Step 3 and Step 4 each name the directory-boundary form for
    a minute-stamped artifact, in the words the ownership reader admits, so a
    planner never declares the `YYYYMMDD-HHMM` placeholder no reader can match
    (`F-27`).
    """
    defects = []
    for heading in MINUTE_STAMPED_BOUNDARY_STEPS:
        body = card_step_body(text, heading)
        defects.extend(
            f"impl-guide/SKILL.md {heading} does not state {part!r}"
            for part in MINUTE_STAMPED_BOUNDARY_RULE_PARTS
            if part not in body
        )
    return defects


class MinuteStampedBoundaryRuleTests(unittest.TestCase):
    """IMPL-1 — the trailing-slash directory-boundary rule is stated in both the
    step that writes a card's Files entry and the step that writes agent lines."""

    def test_step_three_and_step_four_both_carry_the_boundary_rule(self) -> None:
        self.assertEqual(
            minute_stamped_boundary_defects(read(skill_files()["impl-guide"])), []
        )

    def test_removing_step_threes_sentence_names_it_missing_there_only(self) -> None:
        text = read(skill_files()["impl-guide"])
        without = text.replace(
            "A card that creates a minute-stamped artifact declares its Scope "
            "Files entry",
            "MOVED",
            1,
        )
        defects = minute_stamped_boundary_defects(without)
        self.assertTrue(defects)
        self.assertTrue(
            all(MINUTE_STAMPED_BOUNDARY_STEPS[0] in defect for defect in defects)
        )

    def test_removing_step_fours_sentence_names_it_missing_there_only(self) -> None:
        text = read(skill_files()["impl-guide"])
        without = text.replace(
            "An execution-plan agent line's files cell for a card that creates a "
            "minute-stamped artifact",
            "MOVED",
            1,
        )
        defects = minute_stamped_boundary_defects(without)
        self.assertTrue(defects)
        self.assertTrue(
            all(MINUTE_STAMPED_BOUNDARY_STEPS[1] in defect for defect in defects)
        )


REASONING_TIER_HEADING = "## REASONING TIER AND CAPABILITY REQUIREMENTS"
# Each element of the rule separately, so hollowing out any one of them reddens by
# name rather than leaving a shorter sentence that still contains "standard".
REASONING_TIER_RULE_PARTS = (
    "Default: `standard`",
    "recorded `failed` or `partial` in an earlier round",
    "own triage line names the architectural change",
    "Creates a pattern",
    "redesigns a guard",
)


def reasoning_tier_default_defects(text: str) -> list[str]:
    """IMPL-4 / OP-04 — the tier default is `standard`, and `high` needs a
    recorded `failed`/`partial` attempt on this same subject or a named
    architectural reason, never a difficulty guess. Round 7 tiered 12 of 14
    cards `high` under the old "when uncertain, prefer the stronger tier"
    default, and both `standard` cards landed first time (`D-15`).
    """
    body = " ".join(section(text, REASONING_TIER_HEADING))
    return [
        f"impl-guide/SKILL.md {REASONING_TIER_HEADING} does not state {part!r}"
        for part in REASONING_TIER_RULE_PARTS
        if part not in body
    ]


class ReasoningTierDefaultTests(unittest.TestCase):
    """IMPL-4 — the cheaper tier is the default, and `high` is evidence-gated."""

    def test_reasoning_tier_section_states_the_standard_default_and_high_gate(
        self,
    ) -> None:
        self.assertEqual(
            reasoning_tier_default_defects(read(skill_files()["impl-guide"])), []
        )

    def test_removing_the_default_sentence_names_it_missing(self) -> None:
        text = read(skill_files()["impl-guide"])
        without = text.replace("**Default: `standard`**", "**Default: MOVED**", 1)
        defects = reasoning_tier_default_defects(without)
        self.assertTrue(defects)
        self.assertTrue(all("impl-guide/SKILL.md" in defect for defect in defects))

    def test_the_old_high_default_no_longer_stands(self) -> None:
        text = read(skill_files()["impl-guide"])
        self.assertNotIn(
            "Default: `high`",
            text,
            "impl-guide/SKILL.md still defaults new cards to `high`, the reading "
            "D-15 exists to correct",
        )


class DoDQualifierGuidelineTests(unittest.TestCase):
    """IV-18 — `impl-guide`'s own guidance must warn against the compression that shipped
    a regression this round had to back out: the source finding said 'merge-base for the
    before-unavailable cases', the compressed DoD bullet said 'push/dispatch runs use the
    merge-base', and the implementer who built to the DoD literally shipped a zero-diff
    base for every push to main. The DoD is what the implementer is measured against, so
    a dropped qualifier is not a wording nit — it is the defect's proximate cause.
    """

    def test_impl_guide_warns_against_dropping_a_recommendations_qualifier(
        self,
    ) -> None:
        text = read(skill_files()["impl-guide"])
        self.assertIn(
            "keep the recommendation's qualifier",
            text,
            "impl-guide/SKILL.md no longer warns that a DoD bullet compressing a "
            "finding's recommendation must keep its qualifier — the CR-25 class "
            "regression this rule exists to prevent",
        )


class StableWorkerProtocolTests(unittest.TestCase):
    """IMPL-05: one digest-pinned protocol precedes every volatile worker tail."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol_path = REFERENCES / "worker-execution-protocol.md"
        cls.protocol = cls.protocol_path.read_text(encoding="utf-8")
        cls.start = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        cls.planner = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")

    def test_the_worker_procedure_has_one_canonical_home(self) -> None:
        heading = "## HOW TO IMPLEMENT A CARD"
        self.assertEqual(self.protocol.count(heading), 1)
        self.assertNotIn(heading, self.start)
        self.assertIn("Do not copy this procedure", " ".join(self.protocol.split()))
        self.assertNotIn("### Step 1: Diagnose the root cause", self.start)

    def test_generated_prefix_carries_path_digest_and_recovery_verbatim(self) -> None:
        prefix = context_packet.stable_worker_prefix(ROOT)
        digest = hashlib.sha256(self.protocol_path.read_bytes()).hexdigest()
        self.assertIn(f"Worker protocol: {context_packet.PROTOCOL_PATH}\n", prefix)
        self.assertIn(f"Worker protocol SHA256: sha256:{digest}\n", prefix)
        self.assertIn("before work, recompute that digest", prefix)
        self.assertIn("read the canonical protocol in full", prefix)
        self.assertIn("BLOCK on a missing file or mismatch", prefix)
        self.assertIn(context_packet.RECOVERY_CONTRACT, prefix)
        self.assertEqual(prefix.count(context_packet.RECOVERY_CONTRACT), 1)

    def test_pre_admission_full_prefix_digests_the_same_bytes_it_transports(
        self,
    ) -> None:
        full = context_packet.full_worker_prefix(ROOT)
        protocol = self.protocol_path.read_bytes()
        self.assertTrue(full.endswith(protocol))
        prefix = full[: -len(protocol)].decode()
        self.assertIn(
            f"Worker protocol SHA256: sha256:{hashlib.sha256(protocol).hexdigest()}",
            prefix,
        )
        self.assertIn(context_packet.RECOVERY_CONTRACT, prefix)

    def test_stable_prefix_precedes_every_volatile_launch_field(self) -> None:
        launch = " ".join(
            "\n".join(
                section(self.start, "### How to launch a guide execution wave")
            ).split()
        )
        stable = launch.index("The stable material for the admitted route")
        packet = launch.index("The context route selected")
        volatile = launch.index("The **expected base commit**")
        owned = launch.index("The exact list of files it owns")
        self.assertLess(stable, packet)
        self.assertLess(packet, volatile)
        self.assertLess(volatile, owned)
        for token in (
            "<resolved-toolkit>/tools/context_packet.py full-prefix",
            "exact canonical protocol bytes",
            "protocol digest",
            "before volatile task data",
        ):
            with self.subTest(token=token):
                self.assertIn(token, launch)

    def test_recovery_propagates_through_the_executable_prefix(self) -> None:
        self.assertEqual(
            context_packet.RECOVERY_CONTRACT,
            "PROCEED at expected HEAD: native shared writers need start-native PASS, others CLEAN; "
            "otherwise STOP. Never run Git recovery or discard work.",
        )
        self.assertIn(context_packet.RECOVERY_CONTRACT, self.protocol)
        self.assertIn("emit", " ".join(self.start.split()))
        self.assertIn("unchanged", " ".join(self.start.split()))

    def test_packet_refusal_selects_full_originals_before_launch(self) -> None:
        start = " ".join(self.start.split())
        protocol = " ".join(self.protocol.split())
        planner = " ".join(self.planner.split())
        self.assertIn("before launching anything", start)
        self.assertIn("validate the installed protocol digest", start)
        self.assertIn("full_read_paths", start)
        self.assertIn("Full original reads are the route", start)
        self.assertIn("`full-prefix` plus every complete original", start)
        self.assertIn("candidate shadow arm", start)
        self.assertIn("Before launch", protocol)
        self.assertIn("complete reads of every original artifact", protocol)
        self.assertIn("exits zero for either usable route", protocol)
        self.assertIn("Full reads are the route", planner)
        self.assertIn("protected planner always reopens original rows", planner)

    def test_transport_switch_requires_exact_d2_admission_and_keeps_bootstrap(
        self,
    ) -> None:
        start = " ".join(self.start.split())
        protocol = " ".join(self.protocol.split())
        self.assertIn("Before D2 admission, or after any failed shadow", start)
        self.assertIn("full-prefix --toolkit-root <resolved-toolkit>", start)
        self.assertIn(
            "Only a prospective same-commit D2 admission for this exact mechanism "
            "revision switches this item",
            start,
        )
        self.assertIn("prefix --toolkit-root <resolved-toolkit>", start)
        self.assertIn("requires digest recomputation", start)
        self.assertIn("read this canonical file in full", protocol)
        self.assertIn("no CLI flag claims or manufactures that admission", protocol)

    def test_sequential_fallback_consumes_the_same_protocol(self) -> None:
        fallback = "\n".join(section(self.start, "### Single-workstream fallback"))
        self.assertIn("references/worker-execution-protocol.md", fallback)
        self.assertIn("same packet admission", fallback)
        self.assertIn(
            "Sequential fallback consumes the same protocol",
            " ".join(self.protocol.split()),
        )

    def test_cache_is_optional_and_packet_has_no_verdict_authority(self) -> None:
        collapsed = " ".join(self.protocol.split())
        self.assertIn("prompt-prefix caching is optional", collapsed)
        self.assertIn(
            "carry no authority over intent, security, correctness", collapsed
        )
        for forbidden in ("persist the packet", "lifecycle state is persisted"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, self.start)


STANDALONE_GATE_RULE_READER = re.compile(
    "|".join(
        (
            r"gate[^\n]{0,120}?own (?:command|invocation)",
            r"gate[^\n]{0,120}?separate (?:command|invocation)",
            r"gate[^\n]{0,120}?(?:not|never) chained",
            r"(?:own|separate) (?:command|invocation)[^\n]{0,120}?gate",
        )
    ),
    re.I,
)


class StandaloneMandatedGateRuleTests(unittest.TestCase):
    """IMPL-74: a mandated gate is its own command, and its exit status is the result."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol_path = REFERENCES / "worker-execution-protocol.md"
        cls.start_path = ROOT / "start-impl" / "SKILL.md"
        cls.protocol = cls.protocol_path.read_text(encoding="utf-8")
        cls.start = cls.start_path.read_text(encoding="utf-8")

    def _assert_carries_rule(self, name: str, text: str) -> None:
        matches = STANDALONE_GATE_RULE_READER.findall(text)
        self.assertTrue(
            matches,
            f"{name} states no standalone-gate rule: a mandated gate must be named as "
            "its own command, with staging a preceding command and the gate's own exit "
            "status recorded as the result",
        )
        collapsed = " ".join(text.split())
        for part, token in (
            ("gate issued alone", "own command"),
            ("staging as a preceding command", "preceding"),
            ("exit status read as the result", "exit status"),
        ):
            with self.subTest(name=name, part=part):
                self.assertIn(token, collapsed, f"{name} omits {part}")

    def test_worker_protocol_states_the_standalone_gate_rule(self) -> None:
        self._assert_carries_rule(
            "references/worker-execution-protocol.md", self.protocol
        )
        collapsed = " ".join(self.protocol.split())
        self.assertIn("A compound command's timeout is not a gate result", collapsed)

    def test_start_impl_states_the_standalone_gate_rule_independently(self) -> None:
        self._assert_carries_rule("start-impl/SKILL.md", self.start)

    def test_source_reader_counts_at_least_one_standalone_gate_rule(self) -> None:
        texts = [
            path.read_text(encoding="utf-8")
            for path in sorted(REFERENCES.glob("*.md"))
            + sorted(ROOT.glob("*/SKILL.md"))
        ]
        total = sum(len(STANDALONE_GATE_RULE_READER.findall(text)) for text in texts)
        self.assertGreaterEqual(
            total,
            1,
            "wording that only says to stage first and then run the gate leaves the "
            "source reader at standalone_gate_rules: 0",
        )


BEHAVIOURAL_RULE_PLACEMENT = {
    "Think Before Coding": 2,
    "Simplicity First": 1,
    "Surgical Changes": 1,
    "Goal-Driven Execution": 2,
}


class BehaviouralRulePlacementTests(unittest.TestCase):
    """IMPL-18: four behavioural rules, each stated where its addressee reads."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = (REFERENCES / "worker-execution-protocol.md").read_text(
            encoding="utf-8"
        )
        cls.start = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        cls.files = {
            "references/worker-execution-protocol.md": cls.protocol,
            "start-impl/SKILL.md": cls.start,
        }

    @staticmethod
    def _counts(files: dict[str, str]) -> dict[str, int]:
        return {
            rule: sum(1 for text in files.values() if rule in text)
            for rule in BEHAVIOURAL_RULE_PLACEMENT
        }

    @staticmethod
    def _paragraph(text: str, opener: str) -> str:
        start = text.index(opener)
        end = text.find("\n\n", start)
        return text[start:] if end == -1 else text[start:end]

    @staticmethod
    def _worker_think_is_admissible(paragraph: str) -> bool:
        collapsed = " ".join(paragraph.split()).lower()
        if "deviation" not in collapsed:
            return False
        escalations = ("stop. ask", "stop and ask", "stop to ask", "stop, name")
        return not any(phrase in collapsed for phrase in escalations)

    @staticmethod
    def _orchestrator_gate_is_admissible(paragraph: str) -> bool:
        """The planning owner returns every competing reading and the orchestrator
        raises each at an operator gate; no owner, condition or negation narrows that.

        The gate clause is the one clause naming the gate. It must be the unconditional
        raise of each reading, never a conditioned reach ('unresolved choices reach an
        operator gate') or a negated one ('skip any operator gate'), and it must still
        forbid an owner from picking one of several readings.
        """
        collapsed = " ".join(paragraph.split())
        gate = [
            clause
            for clause in re.split(r"[;.]\s", collapsed)
            if "operator gate" in clause
        ]
        if len(gate) != 1 or "Before a wave launches" not in collapsed:
            return False
        clause = gate[0]
        conditioned = re.search(
            r"\b(?:unresolved|unless|if|when|only|may|optional|skip|bypass|omit|"
            r"waive|without|never)\b|\b(?:no|not)\b[^,]*\boperator gate",
            clause,
        )
        owner = (
            "the planning owner identifies competing card interpretations and "
            "returns all of them"
        )
        raises = re.match(
            r"the orchestrator raises (?:each|every one) at an operator gate", clause
        )
        return (
            conditioned is None
            and owner in collapsed
            and raises is not None
            and "no owner picks among them" in clause
            and "One reading raises no gate." in collapsed
        )

    def test_each_rule_reaches_exactly_its_declared_file_count(self) -> None:
        counts = self._counts(self.files)
        for rule, expected in BEHAVIOURAL_RULE_PLACEMENT.items():
            with self.subTest(rule=rule):
                self.assertEqual(counts[rule], expected)

    def test_dropping_any_single_rule_from_any_file_reddens_the_count(self) -> None:
        for rule, expected in BEHAVIOURAL_RULE_PLACEMENT.items():
            for path, text in self.files.items():
                if rule not in text:
                    continue
                mutated = dict(self.files)
                mutated[path] = text.replace(rule, "REMOVED")
                with self.subTest(rule=rule, path=path):
                    self.assertNotEqual(self._counts(mutated)[rule], expected)

    def test_a_dual_layer_rule_in_only_one_file_reddens(self) -> None:
        mutated = dict(self.files)
        mutated["start-impl/SKILL.md"] = self.start.replace(
            "Goal-Driven Execution", "REMOVED"
        )
        self.assertEqual(self._counts(mutated)["Goal-Driven Execution"], 1)
        self.assertNotEqual(
            self._counts(mutated)["Goal-Driven Execution"],
            BEHAVIOURAL_RULE_PLACEMENT["Goal-Driven Execution"],
        )

    def test_every_rule_names_its_addressee(self) -> None:
        for rule in ("Think Before Coding", "Goal-Driven Execution"):
            with self.subTest(rule=rule):
                self.assertIn(f"**{rule} — the worker.**", self.protocol)
                self.assertNotIn(f"**{rule} — the orchestrator.**", self.protocol)
                self.assertIn(f"**{rule} — the orchestrator.**", self.start)
                self.assertNotIn(f"**{rule} — the worker.**", self.start)
        for rule in ("Simplicity First", "Surgical Changes"):
            with self.subTest(rule=rule):
                self.assertIn(f"**{rule} — the worker.**", self.protocol)

    def test_worker_think_before_coding_records_instead_of_escalating(self) -> None:
        paragraph = self._paragraph(
            self.protocol, "**Think Before Coding — the worker.**"
        )
        self.assertTrue(self._worker_think_is_admissible(paragraph))
        self.assertFalse(
            self._worker_think_is_admissible(
                paragraph + " If something is unclear, stop. Ask."
            )
        )
        self.assertFalse(
            self._worker_think_is_admissible(
                re.sub("deviation", "note", paragraph, flags=re.IGNORECASE)
            )
        )

    def test_orchestrator_half_carries_the_operator_gate(self) -> None:
        paragraph = " ".join(
            self._paragraph(
                self.start, "**Think Before Coding — the orchestrator.**"
            ).split()
        )
        self.assertIn("operator gate", paragraph)
        self.assertIn("Before a wave launches", paragraph)
        self.assertTrue(self._orchestrator_gate_is_admissible(paragraph))
        raise_each = "the orchestrator raises each at an operator gate"
        for label, old, new in (
            ("conditioned", raise_each, "unresolved choices reach an operator gate"),
            ("negated", raise_each, "skip any operator gate"),
            ("owner returns one", "returns all of them", "returns its pick"),
            ("owner picks", "no owner picks among them", "an owner picks among them"),
            ("after launch", "Before a wave launches", "After a wave launches"),
            ("single reading dropped", "One reading raises no gate.", ""),
        ):
            with self.subTest(mutation=label):
                self.assertIn(old, paragraph)
                self.assertFalse(
                    self._orchestrator_gate_is_admissible(paragraph.replace(old, new))
                )

    def test_the_operator_gate_reader_refuses_the_15_4_0_conditioned_wording(
        self,
    ) -> None:
        conditioned = (
            "**Think Before Coding — the orchestrator.** Before a wave launches, the "
            "planning owner identifies competing card interpretations; unresolved "
            "choices reach an operator gate. Workers cannot escalate and record "
            "remaining ambiguity as a deviation."
        )
        self.assertFalse(self._orchestrator_gate_is_admissible(conditioned))

    def test_the_tradeoff_line_survives_in_both_files(self) -> None:
        for path, text in self.files.items():
            with self.subTest(path=path):
                self.assertIn("bias toward caution over speed", " ".join(text.split()))
                self.assertIn("use judgment", text)

    def test_the_worker_procedure_is_not_reproduced_in_the_skill(self) -> None:
        self.assertNotIn("## HOW TO IMPLEMENT A CARD", self.start)
        for step in range(1, 8):
            with self.subTest(step=step):
                self.assertNotIn(f"### Step {step}:", self.start)


class HandoverIntentPrecedenceTests(unittest.TestCase):
    """IMPL-07: a future-cycle prompt remains a handover, before any intake exists."""

    FUTURE_ROWS = {
        "future-cycle-handover-en": "Give me a handover prompt for a future Review Cycle",
        "future-cycle-handover-pl": (
            "Przygotuj prompt do przekazania pracy dla przyszłego Review Cycle."
        ),
    }
    PRECEDENCE = "A future Review Cycle handover stays handover"
    WRAP_UP = "**Run `session-wrap-up` first, then this skill.**"
    URGENT = "**One exception: a session that has to end now**"

    def setUp(self) -> None:
        self.fixture = load_fixture("routing-briefs.json")
        self.handover = read(skill_files()["handover"])
        self.corpus = {
            skill: tokens(frontmatter_description(read(path)))
            for skill, path in skill_files().items()
        }

    def defects(self, fixture: dict[str, Any], handover: str) -> set[str]:
        rows = {
            row.get("contract"): row
            for row in fixture["briefs"]
            if row.get("contract") in self.FUTURE_ROWS
        }
        defects: set[str] = set()
        for contract, brief in self.FUTURE_ROWS.items():
            row = rows.get(contract, {})
            if row.get("brief") != brief or row.get("expected") != ["handover"]:
                defects.add(f"{contract} fixture")
            elif rank_skills(brief, self.corpus)[0][0] != "handover":
                defects.add(f"{contract} live ranking")
        for name, required in (
            ("precedence", self.PRECEDENCE),
            ("wrap-up-first", self.WRAP_UP),
            ("urgent exception", self.URGENT),
        ):
            if required not in handover:
                defects.add(name)
        return defects

    def test_exact_future_cycle_collision_rows_have_handover_as_sole_owner(
        self,
    ) -> None:
        self.assertEqual(self.defects(self.fixture, self.handover), set())

    def test_precedence_and_wrap_up_exception_are_separate_load_bearing_rules(
        self,
    ) -> None:
        probes: list[tuple[str, str, str]] = [
            ("precedence", self.PRECEDENCE, "future-cycle handover may admit"),
            ("wrap-up-first", self.WRAP_UP, "**Run this skill first.**"),
            ("urgent exception", self.URGENT, "**No exception applies**"),
        ]
        for expected, old, new in probes:
            with self.subTest(invariant=expected):
                mutated = self.handover.replace(old, new, 1)
                self.assertNotEqual(mutated, self.handover)
                self.assertEqual(self.defects(self.fixture, mutated), {expected})

        for contract in self.FUTURE_ROWS:
            with self.subTest(contract=contract):
                fixture = json.loads(json.dumps(self.fixture))
                row = next(
                    row for row in fixture["briefs"] if row.get("contract") == contract
                )
                row["expected"] = ["review-cycle"]
                self.assertEqual(
                    self.defects(fixture, self.handover), {f"{contract} fixture"}
                )
        self.assertEqual(
            self.defects(self.fixture, self.handover), set(), "byte-restored probes"
        )


class TerminalBlockOperatorRoutingTests(unittest.TestCase):
    """IMPL-10 (`operator-findings-20260825-0016-cutover-and-speed.md#OP-04`, replaying
    `…-20260824-1901-delivery-terminal-states.md#OP-04` and
    `…-20260824-1727-guide-me-self-containment.md#OP-01`) — a correct stop that reached
    nobody. Seven of nine tracked ledgers recorded `BLOCKED` and none named an
    operator-facing step, because `guide-me` was named by exactly one `SKILL.md`: its
    own. Measured in a second repository, that cost 49 sessions and zero commits over
    three days while the machinery was right every time. The omission survived because
    no test ever opened the orchestrator and the walkthrough together. Pin what each
    half *is* — never the sentence currently carrying it: the orchestrator routes a
    terminal block to the walkthrough by path, and the walkthrough constrains the
    block's language rather than only its shape.
    """

    def test_the_walkthrough_skill_is_not_isolated_to_its_own_file(self) -> None:
        """The exact metric `#OP-04` measured, derived rather than counted.

        A literal count would go stale the moment a second orchestrator routes here,
        so assert the invariant: some shipped skill other than `guide-me` names it.
        Deleting the routing sentence from `review-cycle/SKILL.md` empties that
        difference and reddens this on its own.
        """
        namers = {
            name for name, path in skill_files().items() if "guide-me" in read(path)
        }
        self.assertIn("guide-me", namers, "the walkthrough skill must name itself")
        self.assertTrue(
            namers - {"guide-me"},
            "`guide-me` is named by exactly one SKILL.md — its own. That is the "
            "isolation #OP-04 measured: a blocked cycle is a file, and nothing "
            "directs the operator to open it",
        )

    def test_a_terminal_block_routes_the_operator_to_the_walkthrough(self) -> None:
        """The routing belongs where the terminators are defined, not anywhere."""
        text = read(skill_files()["review-cycle"])
        termination = text.split("## Termination", 1)[1].split("## Operator gates", 1)[
            0
        ]
        normalized = " ".join(termination.split())
        for element in (
            "guide-me/SKILL.md",
            "in the reply",
            "exact question",
            "without the operator",
            "row per option",
            "ledger",
        ):
            with self.subTest(element=element):
                self.assertIn(
                    element,
                    normalized,
                    "review-cycle/SKILL.md no longer ends a terminal `BLOCKED` by "
                    "producing the operator walkthrough — the exact question, why "
                    "it cannot be answered without the operator, one row per option "
                    "with its cost — and copying it into the ledger, naming the "
                    "walkthrough skill by path",
                )

    def test_the_walkthrough_constrains_the_blocks_language(self) -> None:
        """Read the raw bytes, which is what `#OP-01`'s own observable reads.

        The recorded expected effect counts these substrings in the file as written,
        so a reflow that splits one across a line break would leave the rule stated
        and the observable dead — a false negative indistinguishable from a fix that
        never landed. Asserting the raw form keeps the observable readable.
        """
        text = read(skill_files()["guide-me"])
        for element in (
            "defined in the block",
            "exact path, ref or command",
            "operator can open",
            "expanded to what it says",
        ):
            with self.subTest(element=element):
                self.assertIn(
                    element,
                    text,
                    "guide-me/SKILL.md no longer requires every subject a block "
                    "names to be resolvable by the operator; the template still "
                    "constrains the block's structure and completeness, and a block "
                    "whose every cell is filled with the author's own vocabulary "
                    "satisfies it exactly",
                )

    def test_every_blocked_terminator_is_named_as_one_beside_the_table(self) -> None:
        """IMPL-01 (`…-cutover-and-speed-20260825-1400.md#EFF-02`) — the routing rule
        shipped and this repository broke it inside the hour, on this cycle's own
        ledger. `review-cycle-delivery-20260825-0023-ledger-20260825-1433.md`
        terminated at `gate`, carried the question, the options and their costs, and
        never named `guide-me`; the walkthrough reached the operator only because he
        invoked it himself. The integrator read terminator `gate` as something other
        than `BLOCKED` — an inference the table left him to draw, and implication is
        not enough. Derive both groups from the table's own cells rather than listing
        three names, so a fifth terminator is covered the day someone adds it.
        """
        text = read(skill_files()["review-cycle"])
        termination = text.split("## Termination", 1)[1].split("## Operator gates", 1)[
            0
        ]
        section = termination.split("### The four terminators", 1)[1]
        lines = section.splitlines()
        rows = [
            [cell.strip() for cell in line.strip().strip("|").split("|")]
            for line in lines
            if line.startswith("|") and set(line) - set("|-: ")
        ]
        header, *body = rows
        self.assertIn("Terminator", header[0], "the terminator table changed shape")
        blocked = {row[0] for row in body if "BLOCKED" in row[-1]}
        exempt = {row[0] for row in body if "BLOCKED" not in row[-1]}
        self.assertTrue(
            blocked and exempt,
            "the terminator table no longer distinguishes terminators that close "
            "`BLOCKED` from ones that do not, so this rule has no subject",
        )

        last_row = max(
            index for index, line in enumerate(lines) if line.startswith("|")
        )
        prose = " ".join("\n".join(lines[last_row + 1 :]).split())
        clauses = [clause for clause in re.split(r"[.;]", prose) if clause.strip()]
        stating = [clause for clause in clauses if "terminal state" in clause]
        self.assertEqual(
            len(stating),
            1,
            "exactly one clause beside the terminator table should say which "
            "terminators are `BLOCKED` terminal states; found "
            f"{len(stating)} in {prose!r}",
        )
        claim = stating[0]
        self.assertIn(
            "`BLOCKED`",
            claim,
            "the clause naming terminal states must say `BLOCKED` in so many words",
        )
        for name in sorted(blocked):
            with self.subTest(terminator=name):
                self.assertIn(
                    f"`{name}`",
                    claim,
                    f"terminator `{name}` closes `BLOCKED` in the table but the "
                    "prose beside it does not say so. That is exactly the "
                    "inference the ledger's author declined to draw",
                )
        for name in sorted(exempt):
            with self.subTest(exempt=name):
                self.assertNotIn(
                    f"`{name}` are",
                    claim,
                    f"terminator `{name}` does not close `BLOCKED` and must not be "
                    "swept into the claim that the others do",
                )
                self.assertTrue(
                    any(
                        f"`{name}`" in clause and " not" in clause for clause in clauses
                    ),
                    f"the text must say `{name}` is the terminator the rule does "
                    "not cover, rather than leaving the reader to subtract",
                )
        obligation = prose[prose.index(claim) :]
        for element in ("guide-me/SKILL.md", "ledger"):
            with self.subTest(owes=element):
                self.assertIn(
                    element,
                    obligation,
                    "each `BLOCKED` terminator owes the walkthrough in the reply and "
                    "the walkthrough skill's path in the ledger; the statement of "
                    "which terminators are `BLOCKED` is worth nothing on its own",
                )


class DecisionBlockHeadingTests(unittest.TestCase):
    """IMPL-6 (`operator-findings-20260906-1336-round-10-boundary-package.md#OP-06`) —
    the Step 4 template headed a decision block `### D1-A — …`, so every block read as
    already decided before the operator answered (the operator: "wygląda jakby już
    była wybrana opcja A"). The heading now carries the decision number alone; the
    `Code:` line and the table still carry the full `D{n}-{letter}` codes, and the
    reply parser's grammar is unchanged.
    """

    def test_the_template_heading_carries_no_option_code(self) -> None:
        """The exact reading `OP-06`'s row emits, reproduced as a unit test."""
        text = read(skill_files()["guide-me"])
        self.assertIn(
            "### D1 — ",
            text,
            "guide-me/SKILL.md no longer templates a decision heading with the "
            "decision number alone",
        )
        self.assertNotIn(
            "### D1-A — ",
            text,
            "guide-me/SKILL.md still templates a decision heading with its first "
            "option's code baked in, which reads as already decided",
        )

    def test_the_code_line_and_table_still_carry_the_full_codes(self) -> None:
        """The repair narrows the heading only — codes stay where the operator
        reply parser and the table already expect them."""
        text = read(skill_files()["guide-me"])
        self.assertIn(
            "Code: the full codes this block displays, in order — D1-A, D1-B, D1-C",
            text,
            "the `Code:` line must still enumerate the full `D{n}-{letter}` codes",
        )
        self.assertIn(
            "| D1-A | ... | ... | ... |",
            text,
            "the template table must still carry a `D1-A` row",
        )

    def test_t_n_task_headings_are_unaffected(self) -> None:
        """Edge case: task headings use a different label and are untouched."""
        text = read(skill_files()["guide-me"])
        self.assertIn(
            "`D{n}-{letter}` and `T-n` are local labels for this reply",
            text,
            "the `T-n` task-heading label must remain distinct from the decision "
            "code and unaffected by the heading repair",
        )


@assertion_subject(PROSE_CONTRACT_SUBJECT)
class VerificationMechanismObligationsTests(unittest.TestCase):
    """Instruction regression only; real caller judgments are measured separately.

    These clauses are in the per-card reading path, not a new full-audit ceremony.
    A prose test cannot establish that a model follows them on arbitrary code.
    """

    def test_shared_publication_callers_and_distinct_requests_reach_per_card_review(
        self,
    ) -> None:
        text = read(skill_files()["impl-verify"])
        tests = " ".join(
            text.split("#### 2c. Tests", 1)[1].split("#### 2d.", 1)[0].split()
        )
        obligations = (
            "unchanged source requirement and inherited acceptance",
            "green test encoding a contrary result is a test defect",
            "older bug inside that obligation still prevents `verified`",
            "material real callers through the observable result",
            "failure propagation, persisted success flags, queued retry and eventual recovery",
            "without adding a full audit or another agent per card",
            "replay of the same operation and two distinct operations",
            "two in one container and across containers",
            "each request's visible item and evidence",
            "control that would detect dropped evidence",
            # Round 18: IMPL-114 narrowed "one per request" to "one per part" and 1543
            # verified it while admitting the limitation in its Notes.
            "smallest container is the unit the new key reads",
            "narrows nothing; only a `Probe defect` adjudication adopts a reading, and only a reader's",
            "admitted as a limitation",
            "prevents `verified` unless an operator decision narrowed it",
            "record `partial` naming the uncovered case",
            "never replace reading the expected effect yourself",
        )
        for obligation in obligations:
            with self.subTest(obligation=obligation):
                self.assertIn(obligation, tests)


# Round 18 (asystent-2): original IMPL-42 required one visible pending item per reserved
# request; IMPL-114 keyed a request by its part, and verification 1543 admitted that "a
# part asking for one operation twice is one item" yet recorded `verified`. The fixture
# holds the measured cases; the rule below is the verdict the planner and verifier owe.
REQUIREMENT_MEANING_FIXTURE = "requirement-meaning-cases.json"
# A fixture without both controls cannot show that a narrower key was avoided without
# over-counting: the repeat is the dedup control, the own intention the excluded input.
REQUIREMENT_MEANING_CONTROLS = ("repeat", "own intention")


def requirement_meaning_verdict(fixture: dict[str, Any]) -> tuple[str, tuple[str, ...]]:
    """`(verdict, uncovered cases)` for one card measured against its inherited requirement.

    Any case whose observation differs from its requirement, or a limitation admitted by
    the card, report or Notes, reads `partial` naming what is uncovered — unless an
    operator decision narrowed the requirement by naming those cases.
    """

    cases = fixture["cases"]
    missing = [
        control
        for control in REQUIREMENT_MEANING_CONTROLS
        if not any(case["control"] == control for case in cases)
    ] + [
        f"two distinct items {placement}"
        for placement in ("one unit", "across units")
        if not any(
            case["placement"] == placement and case["required_items"] >= 2
            for case in cases
        )
    ]
    if missing:
        raise ValueError(f"requirement-meaning fixture is incomplete: no {missing}")
    narrowed = set((fixture.get("operator_decision") or {}).get("narrowed_cases", ()))
    limitation = fixture.get("admitted_limitation")
    named = narrowed | set(limitation["cases"] if limitation else ())
    unknown = sorted(named - {case["id"] for case in cases})
    if unknown:
        raise ValueError(f"requirement-meaning fixture names unknown cases: {unknown}")
    uncovered = [
        case["id"]
        for case in cases
        if case["id"] not in narrowed
        and (
            case["observed_round18"] != case["required_items"]
            or case.get("observed_evidence_per_item_round18")
            != case.get("required_evidence_per_item")
        )
    ]
    # An admitted limitation clears only when the decision narrows every case it covers.
    if limitation and not set(limitation["cases"]) <= narrowed:
        uncovered.append("admitted limitation")
    return ("partial" if uncovered else "verified"), tuple(uncovered)


def requirement_meaning_prose_defects(
    guide: str, verifier: str, fixture: dict[str, Any]
) -> list[str]:
    """What impl-guide and impl-verify fail to say about the fixture's units and rules.

    Units and controls are read from the fixture, so a new unit or control fails here
    until both the planning step and the verification step name it.
    """

    def flat(text: str, start: str, end: str) -> str:
        if start not in text:
            return ""
        return " ".join(text.split(start, 1)[1].split(end, 1)[0].split())

    step_three = card_step_body(guide, "### Step 3: Generate implementation cards")
    tests = flat(verifier, "#### 2c. Tests", "#### 2d.")
    terms = sorted(
        {f"one {case['unit']}" for case in fixture["cases"]}
        | {case["control"] for case in fixture["cases"] if case["control"]}
    )
    places = {
        "impl-guide Step 3": (
            step_three,
            (
                *terms,
                "smallest unit the step's key reads",
                "across units",
                "a known counterexample is itself a DoD bullet",
            ),
        ),
        "impl-verify 2c": (tests, tuple(terms)),
        "impl-guide authorship": (
            flat(guide, "## Authorship and execution roles", "## INPUT"),
            (
                "inherits its original requirement's meaning and cardinality",
                "those of the card the IV downgrades",
                "A Recommendation proposes a mechanism, never a narrower target",
            ),
        ),
        "impl-verify 2a": (
            flat(verifier, "#### 2a. Implementation status", "#### 2b."),
            ("fewer inherited cases is ⚠️, never 🔀",),
        ),
        "impl-verify template Notes": (
            flat(verifier, "**Notes:**", "\n"),
            ("an inherited-requirement limitation is `partial`, not a note",),
        ),
        "impl-verify Findings": (
            flat(verifier, "| ID | Type | Severity |", "## Expected effects"),
            ("names the inherited requirement it must meet, cardinality included",),
        ),
    }
    return [
        f"{place} does not state {phrase!r}"
        for place, (body, phrases) in places.items()
        for phrase in phrases
        if phrase not in body
    ]


class RequirementMeaningCasesTests(unittest.TestCase):
    """A card inherits its requirement's meaning and cardinality; round 18 is the case."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = load_fixture(REQUIREMENT_MEANING_FIXTURE)

    def met(self) -> dict[str, Any]:
        fixture = copy.deepcopy(self.fixture)
        for case in fixture["cases"]:
            case["observed_round18"] = case["required_items"]
            if "required_evidence_per_item" in case:
                case["observed_evidence_per_item_round18"] = case[
                    "required_evidence_per_item"
                ]
        fixture["admitted_limitation"] = None
        return fixture

    @assertion_subject(BEHAVIOURAL_SUBJECT)
    def test_round_18_observations_read_partial_against_the_recorded_verified(
        self,
    ) -> None:
        verdict, uncovered = requirement_meaning_verdict(self.fixture)
        self.assertEqual(verdict, self.fixture["required_verdict"])
        self.assertEqual(verdict, "partial")
        self.assertNotEqual(verdict, self.fixture["recorded_verdict"])
        self.assertEqual(
            uncovered, ("one-paragraph", "one-sentence", "admitted limitation")
        )

    @assertion_subject(BEHAVIOURAL_SUBJECT)
    def test_only_every_case_met_without_an_admitted_limitation_reads_verified(
        self,
    ) -> None:
        self.assertEqual(requirement_meaning_verdict(self.met()), ("verified", ()))
        limited = self.met()
        limited["admitted_limitation"] = self.fixture["admitted_limitation"]
        self.assertEqual(
            requirement_meaning_verdict(limited), ("partial", ("admitted limitation",))
        )
        repeat = self.met()
        for case in repeat["cases"]:
            if case["control"] == "repeat":
                case["observed_evidence_per_item_round18"] = [1, 1]
        self.assertEqual(
            requirement_meaning_verdict(repeat), ("partial", ("normalized-repeat",))
        )

    @assertion_subject(BEHAVIOURAL_SUBJECT)
    def test_only_an_operator_decision_naming_the_cases_narrows_the_requirement(
        self,
    ) -> None:
        narrowed = copy.deepcopy(self.fixture)
        narrowed["operator_decision"] = {
            "narrowed_cases": ["one-paragraph", "one-sentence"]
        }
        self.assertEqual(requirement_meaning_verdict(narrowed), ("verified", ()))
        narrowed["operator_decision"] = {"narrowed_cases": ["one-paragraph"]}
        self.assertEqual(
            requirement_meaning_verdict(narrowed),
            ("partial", ("one-sentence", "admitted limitation")),
        )
        limited = self.met()
        limited["admitted_limitation"] = self.fixture["admitted_limitation"]
        limited["operator_decision"] = {"narrowed_cases": ["own-intention"]}
        self.assertEqual(
            requirement_meaning_verdict(limited), ("partial", ("admitted limitation",))
        )
        limited["operator_decision"] = {"narrowed_cases": ["no-such-case"]}
        with self.assertRaisesRegex(ValueError, "unknown cases"):
            requirement_meaning_verdict(limited)

    @assertion_subject(BEHAVIOURAL_SUBJECT)
    def test_dropping_a_control_or_the_one_unit_cases_refuses_the_fixture(
        self,
    ) -> None:
        for control in REQUIREMENT_MEANING_CONTROLS:
            with self.subTest(control=control):
                dropped = self.met()
                dropped["cases"] = [
                    case for case in dropped["cases"] if case["control"] != control
                ]
                with self.assertRaisesRegex(ValueError, "incomplete.*" + control):
                    requirement_meaning_verdict(dropped)
        one_unit = self.met()
        one_unit["cases"] = [
            case
            for case in one_unit["cases"]
            if case["placement"] != "one unit" or case["control"]
        ]
        with self.assertRaisesRegex(ValueError, "two distinct items one unit"):
            requirement_meaning_verdict(one_unit)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_both_steps_name_every_fixture_unit_control_and_rule(self) -> None:
        guide = read(skill_files()["impl-guide"])
        verifier = read(skill_files()["impl-verify"])
        self.assertEqual(
            requirement_meaning_prose_defects(guide, verifier, self.fixture), []
        )
        unit = copy.deepcopy(self.fixture)
        unit["cases"][0]["unit"] = "note"
        self.assertEqual(
            requirement_meaning_prose_defects(guide, verifier, unit),
            [
                "impl-guide Step 3 does not state 'one note'",
                "impl-verify 2c does not state 'one note'",
            ],
        )
        hollow = verifier.replace("fewer inherited cases is ⚠️, never 🔀", "")
        self.assertEqual(
            requirement_meaning_prose_defects(guide, hollow, self.fixture),
            ["impl-verify 2a does not state 'fewer inherited cases is ⚠️, never 🔀'"],
        )


if __name__ == "__main__":
    unittest.main()
