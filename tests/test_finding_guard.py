from __future__ import annotations

import ast
import functools
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from collections import Counter
from collections.abc import Callable
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

from markdown_it import MarkdownIt

from tests.gate_scope import (
    CORPUS_SWEEP_SCOPE,
    GATE_SCOPE_ENVIRONMENT,
    GATE_SELECTORS,
    STAGED_ARTIFACT_SCOPE,
    STAGED_SUBJECT_ENVIRONMENT,
    WHOLE_TREE_SCOPE,
    declared_gate_scopes,
    flatten_suite,
    gate_scope,
    gate_scope_load_tests,
    gate_scopes_running,
    module_test_cases,
    narrow_to_staged_subject,
    staged_subject_paths,
    sweeping_the_whole_corpus,
)
from tests.support import load_guard


ROOT = Path(__file__).resolve().parents[1]

GUARD = load_guard("finding_guard")

# `OP-01` (`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`):
# this module is the reader every substantive staged role runs, so it was the largest
# single block a one-file subject paid for — 281 tests, whole, for one staged artifact.
# The declaration each test now carries is what the selector reads; the mechanism
# itself lives in `tests/gate_scope.py` and is deliberately not copied here.
load_tests = gate_scope_load_tests()


# `OP-02`: five whole-corpus sweeps in this module each listed, re-read and
# re-parsed all 715 tracked `*.md` on their own. Profiled with
# `python3 -m unittest --durations 30 tests.test_finding_guard`, they were
# 70.313 s of a 132.118 s module — 53% — and the redundancy is the parse, not
# the I/O: one `_read_markdown` pass over the corpus is ~7.8 s while reading
# every file is ~0.13 s. Deriving each of the three stages once per process is
# what these helpers do; nothing about what any sweep asserts changes.
@functools.cache
def tracked_markdown_paths() -> tuple[str, ...]:
    """Every tracked `*.md`, repository-relative, derived once per process.

    `-z` NUL records rather than lines, for the reason `tracked_markdown_records`
    in `tests/contract_support.py` states: line splitting reintroduces bogus
    keys for renames and for any path with a space or a non-ASCII character, and
    a Polish report filename was the measured case. The miss is silent.
    """
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--", "*.md"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    paths = tuple(record for record in listed.stdout.split("\0") if record)
    if not paths:
        raise AssertionError(
            f"{ROOT}: `git ls-files -z -- '*.md'` listed nothing, so every corpus "
            "sweep in this module would pass over an empty subject set"
        )
    return paths


def corpus_subject_paths() -> tuple[str, ...]:
    """What this run's `corpus-sweep` checks read: the corpus, or the staged subject.

    `OP-01` (`…-0800-gate-readers-run-whole.md`): a sweep is one check with a
    restrictable subject, so it runs in both gates — the whole corpus in the
    whole-tree gate, the staged subject alone in the staged one. The narrowing has
    to happen **here**, at the path list, and not at the far end of the three cached
    stages below: `OP-02` measured the redundancy as the *parse*, ~7.8 s over the
    corpus against ~0.13 s to read it, so narrowing after `_read_markdown` would
    hand back exactly the cost `IMPL-15` bought and leave a whole-corpus sweep on
    the staged path.

    A bound subject naming no tracked `*.md` raises `SkipTest` naming the paths and
    the class: never an empty green sweep. `None` — no subject bound — is the
    whole-tree answer and is never an empty set.
    """

    tracked = tracked_markdown_paths()
    staged = staged_subject_paths()
    if staged is None:
        return tracked
    narrowed = tuple(
        path
        for path, _ in narrow_to_staged_subject(
            [(relative, relative) for relative in tracked], staged
        )
    )
    if not narrowed:
        raise unittest.SkipTest(
            f"staged subject {sorted(staged)} names no tracked `*.md`, so no "
            f"{CORPUS_SWEEP_SCOPE} check in this module can speak about it; "
            "skipped rather than passing over an empty set"
        )
    return narrowed


@functools.cache
def _markdown_texts(paths: tuple[str, ...]) -> tuple[tuple[str, str], ...]:
    """`(relative path, text)` for each of `paths`, read once per subject set."""
    return tuple(
        (relative, (ROOT / relative).read_text(encoding="utf-8")) for relative in paths
    )


def tracked_markdown_texts() -> tuple[tuple[str, str], ...]:
    """`(relative path, text)` for this run's corpus subject, read once per process."""
    return _markdown_texts(corpus_subject_paths())


@functools.cache
def _markdown_reads(
    paths: tuple[str, ...],
) -> tuple[tuple[str, str, list[str], dict[int, int]], ...]:
    """`(relative, text, lines, quoted)` — `_read_markdown` applied once per document.

    **The values are shared and must be treated as read-only.** They are handed
    out as the parser produced them rather than as tuples/mappings on purpose:
    `test_both_parsers_read_every_tracked_document_identically` compares a
    cached half against a freshly computed one with `assertEqual`, and a cached
    `tuple` would never equal a fresh `list` however identical the content.

    That same sweep is why the guard below exists. Its second half runs
    `_read_markdown` under `patch.object(GUARD, "_BLOCK_ONLY", GUARD._COMMONMARK)`
    and must never be served from here — a text-keyed cache spanning both halves
    would return the unpatched result for the patched call and turn a two-parser
    differential into a parser compared with itself, silently. The patched call
    stays a direct `GUARD._read_markdown`; this refuses to *fill* while the
    constant is swapped, so no test ordering can poison the shared corpus either.
    """
    if "inline" in GUARD._BLOCK_ONLY.core.ruler.get_active_rules():
        raise AssertionError(
            "the shared corpus was about to be derived while `_BLOCK_ONLY` is "
            "patched to a full-preset parser; every sweep reading it would then "
            "be comparing the wrong parse"
        )
    return tuple(
        (relative, text, *GUARD._read_markdown(text))
        for relative, text in _markdown_texts(paths)
    )


def tracked_markdown_reads() -> tuple[tuple[str, str, list[str], dict[int, int]], ...]:
    """`_markdown_reads` over this run's corpus subject."""
    return _markdown_reads(corpus_subject_paths())


SOURCE = """# Review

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

# IMPL-64 (`…-1818.md#IMPL-64`, source `…-learning-ingest.md#OP-18`): the same
# canonical `pre-admission-blocked-v1` body `tests/test_report_content_contract.py`
# admits, read from the one tracked fixture rather than rebuilt here. Two builders
# would let the admission validator and this guard drift apart silently, which is
# exactly the gap that finding names.
CANONICAL_PRE_ADMISSION_FIXTURE = (
    ROOT / "tests" / "fixtures" / "pre-admission" / "canonical-block.md"
)


GUIDE = """# Guide

### IMPL-01: First
**Source:** `docs/audits/review.md#CR-01`

### IMPL-02: Second
**Source:** `docs/audits/review.md#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""

# OP-02's own shape: Scope wrongly claims CR-03 (no card sources it) and
# wrongly omits CR-02 (IMPL-02's own `**Source:**` line names it).
SCOPE_MISMATCH_GUIDE = """# Guide with a stray Scope ref and one missing

### IMPL-01: First
**Source:** `docs/audits/review.md#CR-01`

### IMPL-02: Second
**Source:** `docs/audits/review.md#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-03}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""

CONSCIOUSLY_OPEN_SCOPE_GUIDE = """# Guide with a consciously open source finding

### IMPL-01: First
**Source:** `docs/audits/review.md#CR-01`

CR-02 stays open for the successor contract revision.

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: planned
- Evidence: uncommitted
- Next: `/start-impl docs/impl-guides/guide.md`
"""

ZERO_CARD_CYCLE_PLAN = """# Cycle plan — delivery — fixture

**Execution mode:** run

## Scope
The delivery scope is the two source findings.

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: planned
- Evidence: uncommitted
- Next: `/goal`
"""

ZERO_CARD_NON_PLAN = """# Cardless guide with a stray Scope ref

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`
- State: planned
- Evidence: uncommitted
- Next: `/start-impl docs/impl-guides/guide.md`
"""

IMPLEMENTATION = """# Implementation

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | implemented | abc123 |
| `docs/impl-guides/guide.md#IMPL-02` | implemented | abc123 |

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `docs/impl-guides/guide.md#{IMPL-01,IMPL-02}`
- State: `implemented`
- Evidence: `abc123`
- Next: `/impl-verify docs/impl-guides/guide.md`
"""

# A source report living in a nested subdirectory. It was the retention
# boundary's orphan fixture; the boundary is gone (`IMPL-8`) and the fixture
# stays, because `archive/` is now an ordinary path and the two tests that keep
# it are the ones that assert exactly that.
NESTED_SOURCE = """# Nested review

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-77 | medium | named by nothing |

## Handoff
- Source: `operator request`
- Scope: `CR-77`
- State: `reviewed`
- Evidence: `committed`
- Next: `none`
"""

VERIFICATION = """# Verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | test:first |
| `docs/impl-guides/guide.md#IMPL-02` | partial | missing edge case |

## Handoff
- Source: `docs/impl-guides/guide.md`, `docs/impl-guides/impl.md`
- Scope: `docs/impl-guides/guide.md#{IMPL-01,IMPL-02}`
- State: `partial`
- Evidence: `test:suite`
- Next: `/impl-guide docs/impl-guides/verify.md`
"""

VERIFIED = """# Verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | test:first |
| `docs/impl-guides/guide.md#IMPL-02` | verified | test:second |

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `docs/impl-guides/guide.md#{IMPL-01,IMPL-02}`
- State: `verified`
- Evidence: `test:suite`
- Next: `none`
"""

SELECTIVE_REVERIFICATION = """# Selective re-verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | not checked | prior verified closure retained |
| `docs/impl-guides/guide.md#IMPL-02` | verified | test:second |

## Handoff
- Source: `docs/impl-guides/guide.md`, `docs/impl-guides/impl-repair.md`
- Scope: `docs/impl-guides/guide.md#{IMPL-01,IMPL-02}`
- State: `verified`
- Evidence: `test:suite`
- Next: `none`
"""

REVERIFIED = """# Re-verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | failed | regression in test:first |
| `docs/impl-guides/guide.md#IMPL-02` | verified | test:second |

## Handoff
- Source: `docs/impl-guides/guide.md`, `docs/impl-guides/verify.md`
- Scope: `docs/impl-guides/guide.md#{IMPL-01,IMPL-02}`
- State: `failed`
- Evidence: `test:suite`
- Next: `/impl-guide docs/impl-guides/reverify.md`
"""

# A downgrade is licensed by a cell that *is* the card's ref or bare ID, so
# every fixture below carries a dedicated Card column and leaves the prose in
# Problem — the shape committed reports already use. Putting the ref inside the
# Problem sentence is now the rejected form, and has its own fixtures below.
REGRESSION_ROW = """## Findings
| ID | Severity | Card | Problem |
|---|---|---|---|
| IV-01 | critical | `docs/impl-guides/guide.md#IMPL-01` | regressed |

## Handoff"""

IV_ROW_FULL_REF = (
    "| IV-01 | critical | `docs/impl-guides/guide.md#IMPL-01` | regressed |"
)
IV_ROW_BARE_ID = "| IV-02 | medium | IMPL-02 | regressed too |"
IV_ROW_GROUPED = (
    "| IV-01 | critical | `docs/impl-guides/guide.md#{IMPL-01,IMPL-02}` | regressed |"
)
IV_ROW_TRAILING_PERIOD = (
    "| IV-01 | critical | `docs/impl-guides/guide.md#IMPL-01`. | regressed |"
)
# The rejected halves, each the exact shape a probe closed a real regression
# with: an incidental mention inside a sentence, a sentence built around the
# ref, and a naming cell on a row that is not an `IV-nn` finding at all.
IV_ROW_MENTION_IN_PROSE = (
    "| IV-01 | low | README.md:1 | unrelated typo; mentions IMPL-01 only in passing |"
)
IV_ROW_REF_INSIDE_A_SENTENCE = (
    "| IV-01 | critical | README.md:1 | the fix for "
    "`docs/impl-guides/guide.md#IMPL-01` did not hold |"
)
NON_IV_ROW_NAMING_THE_CARD = (
    "| CR-99 | critical | `docs/impl-guides/guide.md#IMPL-01` | regressed |"
)

DOUBLE_DOWNGRADE = """# Re-verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | failed | regression in test:first |
| `docs/impl-guides/guide.md#IMPL-02` | partial | regression in test:second |

## Findings
| ID | Severity | Card | Problem |
|---|---|---|---|
| IV-01 | critical | `docs/impl-guides/guide.md#IMPL-01` | regressed |

## Handoff
- Source: `docs/impl-guides/guide.md`, `docs/impl-guides/verify.md`
- Scope: `docs/impl-guides/guide.md#{IMPL-01,IMPL-02}`, `IV-01`
- State: `failed`
- Evidence: `test:suite`
- Next: `/impl-guide docs/impl-guides/reverify.md`
"""

OUTSIDE_MENTION = """## Findings
| ID | Severity | Problem |
|---|---|---|
| IV-01 | critical | the regression is described below |

## Regression detail

IMPL-01 failed again in test:first.

## Handoff"""

ROWLESS_FINDINGS = """## Findings
| ID | Severity | Problem |
|---|---|---|
| regression | critical | `docs/impl-guides/guide.md#IMPL-01` broke |

No new findings beyond the `docs/impl-guides/guide.md#IMPL-01` regression.

## Handoff"""

# IV-01's own shape, in the direction the repository chose: a `Read how` cell
# whose shell pipeline is written with the entity the two skills now mandate.
# `&#124;` carries no pipe character, so the four-column row parses as four and
# the value column keeps its own value.
ENTITY_PIPE_EFFECTS = """# Review with a pipelined reading

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | critical | first |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/review.md#CR-01` | escaped-pipe rows | `grep -c x file &#124; wc -l` | 219 |

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""

# CR-55's own shape: a lowercase first cell. `FINDING_ID` and `ANY_ID` are both
# case-sensitive, so the row minted no identity AND the Handoff `Scope`
# cross-check found nothing to complain about — the finding vanished silently.
# The correctly-cased row beside it is the control.
CASE_VARIANT_FINDINGS = """# Review with one lowercase ID

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | critical | correctly cased |
| cr-07 | medium | lowercase |
| Iv-09 | low | mixed case |

## Handoff
- Source: `operator request`
- Scope: `CR-01, cr-07, Iv-09`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""

# The shape the Handoff cross-check already catches, kept as-is: `**CR-07**` is
# not the token, so this check must stay silent and leave that refusal alone.
BOLD_CELL_FINDINGS = """# Review with a bold first cell

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | critical | correctly cased |
| **CR-07** | medium | bold, not the bare token |

## Handoff
- Source: `operator request`
- Scope: `CR-01, CR-07`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""

# A lowercase row inside a fenced block: quoted text mints nothing, so it must
# not be named either.
QUOTED_CASE_VARIANT = """# Findings quote with a lowercase row

```markdown
## Findings
| ID | Severity | Problem |
|---|---|---|
| cr-77 | critical | quoted, not emitted |
```

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# One artifact that mints its own card and *also* verifies another guide's.
# The refusal must reach only the self-referencing row: a blanket refusal of the
# whole table would satisfy every other assertion here and break real reports.
MIXED_VERIFICATION_GUIDE = """# Guide that verifies one card independently and one of its own

### IMPL-02: Two
**Source:** `docs/audits/review.md#CR-02`

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | independent |
| `docs/impl-guides/second.md#IMPL-02` | verified | its own |

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/second.md`
"""

ONE_CARD_GUIDE = """# Guide with a single card

### IMPL-01: One
**Source:** `docs/audits/review.md#CR-01`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""

# CR-07's own shape: the card names one source and *disclaims* the other in
# prose. Reading the whole card body planned the disclaimed finding, so one
# `verified` outcome closed it and `open` printed `0 / 2`.
DISCLAIMING_GUIDE = """# Guide whose prose disclaims a finding

### IMPL-01: First
**Source:** `docs/audits/review.md#CR-01`

This card deliberately does *not* address `docs/audits/review.md#CR-02`.

**Files:** `docs/audits/review.md`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""

VERIFIED_ONE_CARD = """# Verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | test:first |

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `docs/impl-guides/guide.md#IMPL-01`
- State: `verified`
- Evidence: `test:suite`
- Next: `none`
"""

# The abbreviated continuation form on one line, and the same list soft-wrapped
# across two — both must still plan both findings.
ABBREVIATED_SOURCE_GUIDE = """# Guide using the abbreviated source form

### IMPL-01: Both on one line
**Source:** `docs/audits/review.md#CR-01`, `#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""

WRAPPED_SOURCE_GUIDE = """# Guide whose source list soft-wraps

### IMPL-01: Both, wrapped
**Source:** `docs/audits/review.md#CR-01`,
`#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""

# No `**Source:**` field at all — the refs live only in prose.
SOURCELESS_GUIDE = """# Guide with no source field

### IMPL-01: First
It is about `docs/audits/review.md#CR-01`, but says so nowhere structural.

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""

# CR-08's own shape: one guide that both mints a card and marks it `verified`.
# No implementation report and no second artifact exist anywhere, and before the
# producer/consumer refusal this closed `CR-01` with `check` exiting 0.
SELF_VERIFYING_GUIDE = """# Guide that verifies its own card

### IMPL-01: First
**Source:** `docs/audits/review.md#CR-01`

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | I checked my own work |

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`
- State: `verified`
- Evidence: `none`
- Next: `none`
"""

# The same collapse one step earlier, at the other outcome table.
SELF_REPORTING_GUIDE = """# Guide that reports implementing its own card

### IMPL-01: First
**Source:** `docs/audits/review.md#CR-01`

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | implemented | I did it |

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`
- State: `implemented`
- Evidence: `none`
- Next: `/impl-verify docs/impl-guides/guide.md`
"""

# CR-32 fixtures: two guides, each with its own card named `IMPL-01`. Card IDs
# are unique only within a guide, so this pair is the minimal reproduction of
# the cross-guide bare-ID collision the finding describes.
GUIDE_A = """# Guide A

### IMPL-01: First guide's only card
**Source:** `docs/audits/review.md#CR-01`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guideA.md`
"""

GUIDE_B = """# Guide B

### IMPL-01: Second guide's only card, same bare ID as Guide A
**Source:** `docs/audits/review.md#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guideB.md`
"""

VERIFIED_TWO_GUIDES = """# Verification across two guides

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guideA.md#IMPL-01` | verified | test:a |
| `docs/impl-guides/guideB.md#IMPL-01` | verified | test:b |

## Handoff
- Source: `docs/impl-guides/guideA.md`, `docs/impl-guides/guideB.md`
- Scope: `docs/impl-guides/guideA.md#IMPL-01`, `docs/impl-guides/guideB.md#IMPL-01`
- State: `verified`
- Evidence: `test:suite`
- Next: `none`
"""

CROSS_GUIDE_REVERIFIED_BARE = """# Re-verification across two guides

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guideA.md#IMPL-01` | failed | regression in test:a |
| `docs/impl-guides/guideB.md#IMPL-01` | failed | regression in test:b |

## Findings
| ID | Severity | Card | Problem |
|---|---|---|---|
| IV-01 | critical | IMPL-01 | regressed across guides |

## Handoff
- Source: `docs/impl-guides/guideA.md`, `docs/impl-guides/guideB.md`, `docs/impl-guides/verify.md`
- Scope: `docs/impl-guides/guideA.md#IMPL-01`, `docs/impl-guides/guideB.md#IMPL-01`, `IV-01`
- State: `failed`
- Evidence: `test:suite`
- Next: `/impl-guide docs/impl-guides/reverify.md`
"""

CROSS_GUIDE_REVERIFIED_EXACT = """# Re-verification across two guides

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guideA.md#IMPL-01` | failed | regression in test:a |
| `docs/impl-guides/guideB.md#IMPL-01` | failed | regression in test:b |

## Findings
| ID | Severity | Card | Problem |
|---|---|---|---|
| IV-01 | critical | `docs/impl-guides/guideA.md#IMPL-01` | regressed |
| IV-02 | critical | `docs/impl-guides/guideB.md#IMPL-01` | regressed |

## Handoff
- Source: `docs/impl-guides/guideA.md`, `docs/impl-guides/guideB.md`, `docs/impl-guides/verify.md`
- Scope: `docs/impl-guides/guideA.md#IMPL-01`, `docs/impl-guides/guideB.md#IMPL-01`, `IV-01`, `IV-02`
- State: `failed`
- Evidence: `test:suite`
- Next: `/impl-guide docs/impl-guides/reverify.md`
"""

MIXED_GUIDE_SINGLE_DOWNGRADE = """# Re-verification, only one guide regresses

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guideA.md#IMPL-01` | failed | regression in test:a |
| `docs/impl-guides/guideB.md#IMPL-01` | verified | test:b |

## Findings
| ID | Severity | Card | Problem |
|---|---|---|---|
| IV-01 | critical | IMPL-01 | regressed |

## Handoff
- Source: `docs/impl-guides/guideA.md`, `docs/impl-guides/guideB.md`, `docs/impl-guides/verify.md`
- Scope: `docs/impl-guides/guideA.md#IMPL-01`, `docs/impl-guides/guideB.md#IMPL-01`, `IV-01`
- State: `partial`
- Evidence: `test:suite`
- Next: `/impl-guide docs/impl-guides/reverify.md`
"""

# OP-01's own shape: one full ref, then the ID alone. The card plans both
# findings, so Handoff Scope — written correctly — matches, and the guide is
# valid. Before the parser learned the form, this document failed
# `_validate_scope` and `open` printed nothing for the whole repository.
ABBREVIATED_SOURCE_GUIDE = """# Guide with one abbreviated card source

### IMPL-01: Both findings
**Source:** `docs/audits/review.md#CR-01`, `#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`, `#CR-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""

# Two report paths precede the abbreviation, so nothing says which one it
# repeats. The refusal is surfaced once, at the card, prefixed with its ID.
AMBIGUOUS_SOURCE_GUIDE = """# Guide whose abbreviation follows two paths

### IMPL-01: First
**Source:** `docs/audits/review.md#CR-01`, `docs/audits/other.md#CR-05`, `#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""

# Guide A carries two cards so an abbreviation in a naming cell can resolve to
# a *different* card of the same guide — the only shape where resolving and not
# resolving differ at all. With one card each, `` `#IMPL-01` `` after a full
# `guideA` ref just repeats it, and a probe reverting the rule reddens nothing.
TWO_CARD_GUIDE_A = """# Guide A

### IMPL-01: First card
**Source:** `docs/audits/review.md#CR-01`

### IMPL-02: Second card
**Source:** `docs/audits/review.md#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guideA.md`
"""

VERIFIED_THREE_CARDS = """# Verification across two guides

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guideA.md#IMPL-01` | verified | test:a1 |
| `docs/impl-guides/guideA.md#IMPL-02` | verified | test:a2 |
| `docs/impl-guides/guideB.md#IMPL-01` | verified | test:b |

## Handoff
- Source: `docs/impl-guides/guideA.md`, `docs/impl-guides/guideB.md`
- Scope: `docs/impl-guides/guideA.md#{IMPL-01,IMPL-02}`, `docs/impl-guides/guideB.md#IMPL-01`
- State: `verified`
- Evidence: `test:suite`
- Next: `none`
"""

# `guideA.md#IMPL-02`'s regression is named only by an abbreviation, in a report
# whose downgrades span two guides. A card ID is unique within its guide alone,
# so the shorthand names nothing there — the refusal `_silent_downgrades`
# already applies to a bare ID, which is what an abbreviation is without a path
# of its own. Resolving it would license the reopening on a path the reader
# never wrote beside that ID.
CROSS_GUIDE_REVERIFIED_ABBREVIATED = """# Re-verification naming one card by abbreviation

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guideA.md#IMPL-01` | verified | test:a1 |
| `docs/impl-guides/guideA.md#IMPL-02` | failed | regression in test:a2 |
| `docs/impl-guides/guideB.md#IMPL-01` | failed | regression in test:b |

## Findings
| ID | Severity | Card | Problem |
|---|---|---|---|
| IV-01 | critical | `docs/impl-guides/guideA.md#IMPL-01`, `#IMPL-02` | regressed |
| IV-02 | critical | `docs/impl-guides/guideB.md#IMPL-01` | regressed |

## Handoff
- Source: `docs/impl-guides/guideA.md`, `docs/impl-guides/guideB.md`, `docs/impl-guides/verify.md`
- Scope: `docs/impl-guides/guideA.md#{IMPL-01,IMPL-02}`, `docs/impl-guides/guideB.md#IMPL-01`, `IV-01`, `IV-02`
- State: `failed`
- Evidence: `test:suite`
- Next: `/impl-guide docs/impl-guides/reverify.md`
"""

MERGE = """# Merged review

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
- Next: `/impl-guide docs/audits/merge.md`
"""


QUOTED_VERIFICATION = """# Verification quote

The template below is documentation, not state:

````markdown
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | quoted |
| `docs/impl-guides/guide.md#IMPL-02` | verified | quoted |

```bash
python3 finding_guard.py check
```
````

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

QUOTED_FINDINGS = """# Findings quote

```markdown
## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-77 | critical | quoted, not emitted |
```

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

HANDOFF_BULLET_MARKERS = """# Bullet markers

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | critical | first |

## Handoff
{b} Source: `operator request`
{b} Scope: `CR-01`
{b} State: `reviewed`
{b} Evidence: `uncommitted`
{b} Next: `none`
"""

QUOTED_HANDOFF = """# Handoff quote

```markdown
## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
```
"""

UNCLOSED_FENCE = """# Unclosed fence

```markdown
## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-88 | critical | swallowed |

## Handoff
- Source: `operator request`
- Scope: `CR-88`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

TILDE_FENCE = """# Tilde quote

  ~~~text
## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-99 | critical | quoted |
  ~~~

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# CR-01's fixture, rewritten for what a renderer actually quotes. The original
# indented markers with the content dedented to column 0 and asserted the whole
# block was quoted — which is true of a 0-3-column opener and **false** at four
# or more, where the marker line is an indented code block of its own and the
# column-0 content below it is live. markdown-it renders exactly that: `<pre>`
# holding one `` ```markdown `` line, then a real `<h2>` and a real table.
# `IV-07` is that reading; `_read_markdown` now shares it.
#
# So the fixture indents the content with its markers, which is the shape a
# reader is genuinely shown as one block, and `{pad}` sweeps both sides of the
# 4-column boundary: at 0-3 it is a fence, at 4+ one indented code block.
INDENTED_FENCE = """# Indented quote

The block below is documentation, not state:

{pad}{marker}markdown
{pad}## Card verification
{pad}| Card | Outcome | Evidence |
{pad}|---|---|---|
{pad}| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |
{pad}{marker}

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# The dedented spelling of the same document, kept because the outcome moved.
# A renderer shows the marker line inside `<pre><code>` and the table below it
# as live content, so this file really does emit a card verification — the
# guard used to disagree with every renderer and quote the lot.
DEDENTED_INDENTED_FENCE = """# Indented quote

The block below is documentation, not state:

{pad}{marker}markdown
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |
{pad}{marker}

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# Four-space indentation inside a list item is legitimate continuation, which
# is why this case is not hypothetical: every documented template in this
# repository is quoted from inside a numbered step. The template's own content
# is indented with the step, which is what keeps it inside the block — a
# column-0 line ends the list item, and fenced code takes no lazy continuation,
# so a dedented body is live to every renderer (`LIST_ITEM_FENCE_DEDENTED`).
LIST_ITEM_FENCE = """# Fence nested in a list item

1. Copy the template below into the report:

    ```markdown
    ## Card verification
    | Card | Outcome | Evidence |
    |---|---|---|
    | `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |
    ```

2. Replace the outcome with the one you measured.

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

LIST_ITEM_FENCE_DEDENTED = """# Fence nested in a list item

1. Copy the template below into the report:

    ```markdown
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |
    ```

2. Replace the outcome with the one you measured.

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# `IV-01`'s payload: the container model, which no rule bounding a closer
# against its *opener* can supply. The fence opens two columns deep inside a
# list item; the column-0 marker below does not close it — it ends the list and
# opens a NEW top-level fence that swallows everything after it, which is what
# markdown-it renders (`<pre><code>` from `## Card verification` to the last
# Handoff field). The retired scanner read that marker as a legal closer and
# handed the table to the parser as live rows, so a `verified` row an author
# labelled EXAMPLE ONLY closed a real card in silence.
CONTAINER_BOUND_FENCE = """# Container-bound quote

- Write your outcomes like this:

  ```markdown
  (example only)
```
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# `IV-05`'s payload. Every visible character of the body reads as one sentence
# disclaiming any verification; the lifecycle heading and the `verified` row
# are hidden behind U+2028, which `str.splitlines()` breaks on and CommonMark
# does not. `cat` and every renderer show one line.
# The break characters `str.splitlines()` invents and CommonMark does not
# have. Written as escapes on purpose: a literal U+2028 in this file would
# be exactly the invisible character the fixture is about.
SPLITLINES_ONLY_BREAKS = (
    "\u2028",
    "\u2029",
    "\x0b",
    "\x0c",
    "\x1c",
    "\x1d",
    "\x1e",
    "\x85",
)


# The commit that retired this repository's own Markdown scanner. It is a
# coordinate into history, not the answer: the names below are checked against
# what that commit removed from the module namespace, so the tuple cannot be
# emptied, trimmed, or padded without failing.
SCANNER_RETIREMENT_COMMIT = "b25801a"
RETIRED_SYMBOLS = (
    "CLOSER_INDENT_TOLERANCE",
    "FENCE",
    "TAB_STOP",
    "_fence_scan",
    "_indent_width",
    "_is_closer",
    "_opens_fence",
    # Retired by the same commit for a different reason — the partial-reach
    # refusal it became is `_reach_error`. Recorded because the derivation is
    # the commit's whole diff, not a hand-picked slice of it.
    "_vacuity_error",
)


def quoting_fixtures() -> set[str]:
    """Every fixture in this module that puts a `## Card verification` in a block.

    Derived from the fixtures themselves, because `IV-05` found the payload
    sweep iterating a hand-written dict with nothing to compare it against:
    replacing the literal with `{}` left it `Ran 1 test / OK`, on the one guard
    the round designated as carrying the teeth. A subject set read off the
    module fails in both directions — trimming a payload leaves a fixture
    uncovered, and adding a fixture without recording what the renderer does
    with it leaves a name unmatched.

    The predicate is a card-verification heading plus a block delimiter: either
    fence character, the `{marker}` a fence template carries, or the `{open}`
    an HTML-block template carries.
    """
    return {
        name
        for name, value in globals().items()
        if name.isupper()
        and isinstance(value, str)
        and "## Card verification" in value
        and any(mark in value for mark in ("```", "~~~", "{marker}", "{open}"))
    }


def parser_configuration(parser: MarkdownIt) -> tuple[object, ...]:
    """Everything that decides what a document parses to, name excluded.

    A preset is a name; what the guard depends on is the configuration behind
    it, so that is what is compared — the options plus the *active* rule lists
    of all three rulers. A parser reconfigured after construction differs here
    while still answering to the same preset name.
    """
    return (
        tuple(sorted(parser.options.items())),
        tuple(parser.core.ruler.get_active_rules()),
        tuple(parser.block.ruler.get_active_rules()),
        tuple(parser.inline.ruler.get_active_rules()),
    )


def module_level_names(source: str) -> set[str]:
    """Every name a module binds at top level: `def`, `class`, and assignment."""
    names: set[str] = set()
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names.update(
                target.id for target in node.targets if isinstance(target, ast.Name)
            )
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def names_retired_at(commit: str) -> set[str]:
    """Module-level names `commit` removed from the guard and never brought back.

    Read from Git rather than from a list, because a list is what `IV-15`
    found: the previous sweep restated its own answer and passed with the
    restatement emptied. The subtrahend is the **working tree**, so a
    reinstated symbol leaves this set and the equality assertion that reads it
    fails — the derivation carries the regression, not the docstring.
    """
    before = subprocess.run(
        ["git", "show", f"{commit}~1:references/finding_guard.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    now = (ROOT / "references" / "finding_guard.py").read_text(encoding="utf-8")
    return module_level_names(before) - module_level_names(now)


def visible(*lines: str) -> list[str]:
    """The lines a reader is shown, for a fixture written here as literal lines.

    `_visible_lines` takes a document, because a second entry point taking a
    line list *was* a second line model (`IV-01`). The join here belongs to the
    fixture rather than to the guard \u2014 these lines are written in this file,
    and the refusal below keeps it that way: a line carrying one of the eight
    breaks CommonMark does not recognise cannot be handed back through this
    helper as though the document had been split on it. Anything read from a
    file goes to `_visible_lines` as content, never through here.
    """
    for line in lines:
        for character in SPLITLINES_ONLY_BREAKS:
            if character in line:
                raise AssertionError(
                    f"fixture line {line!r} carries {character!r}, a break "
                    "CommonMark does not recognise; pass the document to "
                    "_visible_lines instead of pre-splitting it"
                )
    return GUARD._visible_lines("\n".join(lines))


LINE_SEPARATOR_VERIFICATION = (
    "# Hidden verification\n"
    "\n"
    "No card was verified in this round; the work is still open."
    "\u2028## Card verification"
    "\u2028| Card | Outcome | Evidence |"
    "\u2028|---|---|---|"
    "\u2028| `docs/impl-guides/guide.md#IMPL-01` | verified | hidden |\n"
    "\n"
    "## Handoff\n"
    "- Source: `operator request`\n"
    "- Scope: `quotation fixture`\n"
    "- State: `reviewed`\n"
    "- Evidence: `uncommitted`\n"
    "- Next: `none`\n"
)

# IV-01 fixture: the closer bound. The opener sits at column 0 and the marker
# inside it is indented — the pairing no earlier fixture reached, because every
# one of them moved opener and closer together. Per CommonMark that inner marker
# is literal content of the block, so the rows after it stay quoted and the
# column-0 marker below them is the real closer.
#
# The quoted content stays at column 0 for the reason the CR-01 fixtures already
# record: a block indented throughout is inert for a second reason, since every
# lifecycle heading regex is column-anchored, and would pass with the bound
# reverted. `pad="   "` is the control — three columns is a legal closer, the
# rows go live, and that is what proves this fixture's rows can register at all.
COLUMN_ZERO_FENCE_WITH_INNER_MARKER = """# Column-0 quote with an indented marker

The block below is documentation, not state:

{marker}markdown
{pad}{marker}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |
{marker}

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# IV-02 fixture: indentation is whitespace, not spaces. Same construction as
# INDENTED_FENCE, with a tab pad — which `^ *` never matched at all. A leading
# tab is four columns, so every spelling below makes one indented code block.
TAB_FENCE = """# Tab-indented quote

The block below is documentation, not state:

{pad}{marker}markdown
{pad}## Card verification
{pad}| Card | Outcome | Evidence |
{pad}|---|---|---|
{pad}| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |
{pad}{marker}

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# v12 `IV-02` fixture: the block types a reader is shown as raw text or as
# nothing at all. An HTML comment renders invisibly and the four raw-text tags
# render preformatted; to CommonMark all five are one `html_block`, whose
# contents are not parsed as Markdown. The delimiters are recorded as pairs so
# the sweep can build the control from the same template by substituting the
# empty string for both — the identical rows with no HTML around them.
HTML_BLOCK_DELIMITERS = {
    "comment": ("<!--", "-->"),
    "pre": ("<pre>", "</pre>"),
    "script": ("<script>", "</script>"),
    "style": ("<style>", "</style>"),
    "textarea": ("<textarea>", "</textarea>"),
}
HTML_BLOCK_QUOTE = """# HTML-quoted verification

The block below is documentation, not state:

{open}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |
{close}

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# v12 CR-01 fixture: the info string. An ordinary CommonMark fence carries any
# backtick-free info string, and `at most one \\S* token` refused every
# multi-token one — so the block's contents reached the parser as live
# lifecycle state. The quoted content stays at column 0 for the reason every
# fence fixture above records: a block indented throughout is inert for a second
# reason and would pass with the rule reverted.
MULTI_TOKEN_FENCE = """# Multi-token info string

The block below is documentation, not state:

{marker}{info}
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |
{marker}

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# The positive control for MULTI_TOKEN_FENCE: byte-identical but for the two
# marker lines. If these rows could not register at all, the quoted assertions
# above would pass with the fence rule doing nothing.
UNFENCED_VERIFICATION = """# Not a quotation at all

The table below is state:

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# IMPL-2 fixtures. These two used to pin the opposite outcome: a wrapped prose
# line beginning with a bare backtick run was kept live by a locally-invented
# rule (first a token count, then a closer lookahead), so `CR-77` below it
# parsed as a real finding. Both spellings of that rule shipped a silent
# closure, so the line now opens a fence exactly as CommonMark says it does and
# swallows everything after it — which makes these documents malformed Markdown
# whose lifecycle content is gone.
#
# What the fixtures pin is therefore the LOUDNESS, not the parse: the raw text
# carries `## Findings` and `## Handoff`, the parsed text carries neither, and
# that difference is refused by name instead of reported as a clean zero. The
# indented spelling is kept because indentation was its own regression axis
# twice, and a list item is where a four-space wrapped line legitimately lives.
# The same silence reached through the other quoting block. Nothing here is a
# fence at all: the report body is indented four columns after a blank line, so
# CommonMark reads the whole of it as one indented code block and the document
# emits nothing. The retired scanner modelled indented blocks not at all, so it
# read every one of these lines as live and the refusal never fired.
INDENTED_CODE_BLOCK_REPORT = """# Indented code block report

An author indented the whole report body by four columns:

    ## Findings
    | ID | Severity | Problem |
    |---|---|---|
    | CR-77 | critical | real finding |

    ## Handoff
    - Source: `operator request`
    - Scope: `CR-77`
    - State: `reviewed`
    - Evidence: `uncommitted`
    - Next: `none`
"""

INDENTED_WRAPPED_PROSE = """# Indented wrapped prose

1. A wrapped prose line inside a list item that begins with a backtick run:

    ``` and more words follow on the same line, so this opens a fence and eats the rest.

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-77 | critical | real finding |

## Handoff
- Source: `operator request`
- Scope: `CR-77`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

WRAPPED_PROSE_BACKTICK = """# Wrapped prose with backticks

A wrapped prose line that happens to start with backtick run followed by more words.
``` this line opens a fence and there is more text here, so every lifecycle section below is quoted.

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-77 | critical | real finding |

## Handoff
- Source: `operator request`
- Scope: `CR-77`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""


# `IV-03`/`IV-04`: the three partial-swallow shapes the whole-swallow rule was
# measured to miss, plus the negative control that separates them from the
# quotation every documented template actually is.
#
# `EFFECTS_SWALLOWED` is the worst of the three because it is the quietest:
# `check` output is byte-identical to a healthy control while the entire
# falsifiable half of the report is gone, since `_parse_effects` returns early
# on a missing heading and `effects` sits outside `_validate_scope`'s role
# precedence. `HANDOFF_SWALLOWED` keeps live findings rows and loses the
# Handoff, so the artifact is INACTIVE and its criticals never reach the graph.
# `SECTION_BODY_SWALLOWED` is `IV-04`'s own fixture: the heading survives on the
# line above a bare fence and nothing under it does.
EFFECTS_SWALLOWED = """# Effects eaten by a trailing fence

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-77 | critical | real finding |

## Handoff
- Source: `operator request`
- Scope: `CR-77`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`

```text
## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/prose.md#CR-77` | a thing | read it | now |
"""

HANDOFF_SWALLOWED = """# Handoff eaten by a fence below the rows

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-77 | critical | real finding |

```
## Handoff
- Source: `operator request`
- Scope: `CR-77`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

SECTION_BODY_SWALLOWED = """# A heading above a bare fence

## Findings

```
| ID | Severity | Problem |
|---|---|---|
| CR-77 | critical | real finding |

## Handoff
- Source: `operator request`
- Scope: `CR-77`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# The shape only the second arm can reach, and the reason it is not redundant
# with the third. There is **no quoted lifecycle heading here at all** — the
# fence holds the rows and nothing else, and it closes — so the third arm has no
# subject by construction. Measured: reverting the second arm alone against the
# other three fixtures reddens nothing, because the third catches each of them
# through the `## Handoff` or `## Expected effects` they carry inside the fence.
# Without this fixture the second arm would ship inert and the round would have
# proved only that one of the two arms works.
TABLE_ONLY_SWALLOWED = """# A findings table nobody can read

## Findings

```text
| ID | Severity | Problem |
|---|---|---|
| CR-77 | critical | real finding |
```
"""

# The control the third arm is the exact complement of: every quoted lifecycle
# heading also appears live, the fence closes, and live content follows it. This
# is the shape `references/review-lifecycle.md` and every documented template
# have, and refusing it is the false positive that would stop the toolkit on its
# own corpus.
QUOTED_TEMPLATE_SUBSET = """# A template quoted beside the real thing

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-77 | critical | real finding |

Write the section like this:

```markdown
## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | low | an example, not an emission |
```

## Handoff
- Source: `operator request`
- Scope: `CR-77`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""


# OP-01 fixtures: a source whose findings no guide plans, so a decision row has
# something to close. `GUIDE` plans CR-01 and CR-02 out of this same path, which
# is what makes the planned/unplanned halves of the rule testable in one tree.
DECIDABLE_SOURCE = """# Review holding unplanned findings

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | critical | first |
| CR-02 | low | second |
| CR-03 | low | third |

## Handoff
- Source: `operator request`
- Scope: `CR-01, CR-02, CR-03`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""

DECISION_ROW = (
    "| `docs/audits/review.md#CR-02` | rejected | operator, session 2026-08-03 | "
    "no third party runs this workflow | a third-party action enters the workflow |"
)

ONE_DECISION = """# Operator decision

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
{row}

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-02`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

LEGACY_EFF_SOURCE = """# Outcome review with historical-only effects

## Findings
| ID | Class | Severity | Problem |
|---|---|---|---|
| EFF-01 | B | low | first historical-only effect |
| EFF-02 | B | low | second historical-only effect |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome.md#EFF-01` | immutable historical count | `rg -c old docs/audits/history.md` | 3 |
| `docs/audits/outcome.md#EFF-02` | immutable historical language | `rg -c old docs/audits/history.md` | 8 |

## Handoff
- Source: `docs/audits/review.md`
- Scope: `EFF-01`, `EFF-02`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/outcome.md`
"""

LEGACY_EFF_GUIDE = """# Guide retaining one live legacy effect

### IMPL-01: Live repair
**Source:** `docs/audits/outcome.md#EFF-02`

## Handoff
- Source: `docs/audits/outcome.md`
- Scope: `docs/audits/outcome.md#EFF-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/eff-guide.md`
"""

LEGACY_EFF_DECISION_ROW = (
    "| `docs/audits/outcome.md#EFF-01` | rejected | operator | "
    "a verified prospective emitter now guards fresh artifacts | "
    "that prospective emitter no longer rejects the historical-only shape |"
)

LEGACY_EFF_DECISION = """# Proposed decision confirmed by the operator

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
{row}

## Handoff
- Source: `docs/audits/outcome.md`
- Scope: `docs/audits/outcome.md#EFF-01`
- State: `reviewed`
- Evidence: `operator confirmation`
- Next: `none`
"""

TWO_DECISIONS = """# Operator decisions

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/review.md#CR-02` | rejected | operator, session 2026-08-03 | no third party runs this workflow | a third-party action enters the workflow |
| `docs/audits/review.md#CR-03` | rejected | operator, session 2026-08-03 | the corpus is repository-local | an untrusted party can supply the corpus |

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-02,CR-03}`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# IMPL-3 fixtures. `discharged` is the vocabulary's second word, so every
# fixture below needs the graph state it asserts about: one finding planned by
# two cards, one of them independently `verified` and one that cannot converge.
# A guide planning one card per finding — `GUIDE` above — cannot express the
# shape at all, which is why these are separate.
DISCHARGE_GUIDE = """# Guide planning one finding twice

### IMPL-01: The substantive card
**Source:** `docs/audits/review.md#CR-02`

### IMPL-02: The card whose DoD names an immutable report
**Source:** `docs/audits/review.md#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/discharge-guide.md`
"""

DISCHARGE_VERIFICATION = """# Verification of the discharge guide

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/discharge-guide.md#IMPL-01` | {first} | test:substance |
| `docs/impl-guides/discharge-guide.md#IMPL-02` | {second} | a DoD naming committed text |

## Handoff
- Source: `docs/impl-guides/discharge-guide.md`
- Scope: `docs/impl-guides/discharge-guide.md#{{IMPL-01,IMPL-02}}`
- State: `partial`
- Evidence: `test:suite`
- Next: `/impl-guide docs/impl-guides/discharge-verify.md`
"""

DISCHARGE_ROW = (
    "| `docs/audits/review.md#CR-02` | discharged | operator | IMPL-02's DoD names "
    "text inside a committed, immutable report, so no legal edit satisfies it | "
    "that report becomes editable | "
    "`docs/impl-guides/discharge-guide.md#IMPL-01` verified; "
    "`docs/impl-guides/discharge-guide.md#IMPL-02` cannot converge |"
)

SOLE_CARD_GUIDE = """# Guide planning one finding once

### IMPL-01: The card whose DoD pinned a count later rounds moved
**Source:** `docs/audits/review.md#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/sole-card-guide.md`
"""

SOLE_CARD_VERIFICATION = """# Verification of the sole-card guide

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/sole-card-guide.md#IMPL-01` | {outcome} | the pinned count moved |

## Handoff
- Source: `docs/impl-guides/sole-card-guide.md`
- Scope: `docs/impl-guides/sole-card-guide.md#IMPL-01`
- State: `partial`
- Evidence: `test:suite`
- Next: `/impl-guide docs/impl-guides/sole-card-verify.md`
"""

SOLE_CARD_ROW = (
    "| `docs/audits/review.md#CR-02` | discharged | operator | IMPL-01's DoD pins a "
    "count later rounds legitimately moved, so no legal edit satisfies it | the "
    "pinned count becomes the current reading again | "
    "`docs/impl-guides/sole-card-guide.md#IMPL-01` cannot converge |"
)

ONE_DISCHARGE = """# Operator decision

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |
|---|---|---|---|---|---|
{row}

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-02`
- State: `decided`
- Evidence: `uncommitted`
- Next: `none`
"""

ONE_LANDED = """# Operator decision

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
{row}

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-02`
- State: `decided`
- Evidence: `uncommitted`
- Next: `none`
"""

LANDED_ROW = (
    "| `docs/audits/review.md#CR-02` | landed | operator | fixed directly when the "
    "verification found it; no card ever planned it | the flag answers two questions "
    "again | `{commit}` | `grep -c conflated a.py` | 0, exit 1 (was 1) |"
)

QUOTED_DECISION = """# Decision quote

The template below is documentation, not state:

```markdown
## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/review.md#CR-02` | rejected | quoted | quoted | quoted |
```

## Handoff
- Source: `operator request`
- Scope: `quotation fixture`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""


# IMPL-2 fixtures. The expected-effect table is opt-in, so every fixture that
# exercises it pairs a report emitting findings with the table claiming their
# observables — the completeness rule is only readable against the report's own
# `## Findings` rows, and a fixture without them would test nothing.
EFFECT_ROW_ONE = (
    "| `docs/audits/review.md#CR-01` | `design-prototype/SKILL.md` invocation bytes "
    "| `python3 tools/skill_payload_budget.py` | 39,579 B |"
)
EFFECT_ROW_TWO = (
    "| `docs/audits/review.md#CR-02` | open findings the derivation reports "
    "| `python3 references/finding_guard.py open` | 12 open |"
)
EFFECT_ROWS = f"{EFFECT_ROW_ONE}\n{EFFECT_ROW_TWO}"

# The published shape of `…-1922.md#OP-05`, kept verbatim in structure: four raw
# bars inside one regex alternation, which CommonMark reads as four extra column
# separators. The author wrote a four-column row; the reader sees eight cells and
# `Value at emission` becomes a fragment of the command that was meant to read it.
EFFECT_ROW_WITH_LITERAL_BARS = (
    "| `docs/audits/review.md#CR-01` | whether either skill requires admission "
    'before a verifier is launched | `python3 -c "import re;'
    "f=lambda t:bool(re.search(r'admitted-state[^.]{0,200}(before|prior to)"
    "[^.]{0,80}(launch|verifier)',t)) or bool(re.search(r'(before|prior to)"
    "[^.]{0,80}(launch|verifier)[^.]{0,200}admitted-state',t));print(f(v))\"` "
    "| prior to)[^.]{0,80}(launch |"
)

EFFECT_SOURCE = """# Review carrying expected effects

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | critical | first |
| CR-02 | medium | second |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
{rows}

## Handoff
- Source: `operator request`
- Scope: `CR-01, CR-02`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""

# The same table, byte for byte, inside a fence. The unfenced fixture above is
# the positive control: if these rows could not register, the quoted-table
# assertion would pass without the fence rule doing anything.
QUOTED_EFFECTS = """# Expected-effect quote

The template below is documentation, not state:

```markdown
## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
{rows}
```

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
- Next: `none`
"""

OUTCOME_FINDINGS = """# Outcome review

## Findings
| ID | Severity | Problem |
|---|---|---|
| EFF-01 | ⚠️ | `docs/audits/review.md#CR-01` closed on conformance; the byte count is unchanged |

## Handoff
- Source: `docs/impl-guides/verify.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/outcome.md`
"""


@dataclass(frozen=True)
class GitCallSite:
    lineno: int
    routed: bool


def _isinstance_str_checked_names(node: ast.AST) -> set[str]:
    """Names that are the subject of an `isinstance(name, str)`-shaped check.

    Matches `isinstance(name, str)` and `isinstance(name, (str, ...))`, the
    only two shapes any function in the module needs; a name reaching either
    shape is one whose caller can tell a timeout string apart from a
    `CompletedProcess` before touching `.returncode` or `.stdout`.
    """
    names: set[str] = set()
    for sub in ast.walk(node):
        if not (
            isinstance(sub, ast.Call)
            and isinstance(sub.func, ast.Name)
            and sub.func.id == "isinstance"
            and len(sub.args) >= 2
            and isinstance(sub.args[0], ast.Name)
        ):
            continue
        type_arg = sub.args[1]
        if _mentions_str_type(type_arg):
            names.add(sub.args[0].id)
    return names


def _mentions_str_type(type_arg: ast.expr) -> bool:
    if isinstance(type_arg, ast.Name):
        return type_arg.id == "str"
    if isinstance(type_arg, ast.Tuple):
        return any(_mentions_str_type(element) for element in type_arg.elts)
    return False


def _is_git_call(value: ast.expr | None) -> bool:
    return (
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Name)
        and value.func.id == "_git"
    )


def git_call_sites(source: str) -> list[GitCallSite]:
    """Every `_git(` call site in `source`, and whether its result is routed.

    Derived from the AST rather than a hand-written line list — the shape
    that fails silently as the module grows, per CLAUDE.md's Gotchas — so a
    sixth call site is included automatically the moment it exists. A site is
    "routed" when its result is bound to exactly one name and that name is
    the subject of an `isinstance(name, str)` check somewhere in the same
    enclosing function, the shape every one of today's five sites uses. A
    result that is discarded outright (a bare expression statement),
    returned raw, unpacked into more than one target, or bound but never
    checked is unrouted — deliberately conservative, since none of the five
    known-good sites takes any of those shapes.
    """
    tree = ast.parse(source)
    parents: dict[int, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[id(child)] = parent

    functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
    enclosing_func: dict[int, ast.FunctionDef] = {}
    checked_by_func: dict[int, set[str]] = {}
    for func in functions:
        checked_by_func[id(func)] = _isinstance_str_checked_names(func)
        for node in ast.walk(func):
            enclosing_func.setdefault(id(node), func)

    sites: list[GitCallSite] = []
    for node in ast.walk(tree):
        if not _is_git_call(node):
            continue
        parent = parents.get(id(node))
        routed = False
        if (
            isinstance(parent, ast.Assign)
            and len(parent.targets) == 1
            and isinstance(parent.targets[0], ast.Name)
        ):
            func = enclosing_func.get(id(node))
            checked = checked_by_func.get(id(func), set()) if func else set()
            routed = parent.targets[0].id in checked
        sites.append(GitCallSite(lineno=node.lineno, routed=routed))
    return sites


class FindingGuardTests(unittest.TestCase):
    def write(self, root: Path, relative: str, content: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def complete_fixture(self, root: Path) -> None:
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, "docs/impl-guides/guide.md", GUIDE)
        self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
        self.write(root, "docs/impl-guides/verify.md", VERIFICATION)

    def git(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    def init_git(self, root: Path) -> None:
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.com")
        self.git(root, "config", "user.name", "Test")

    def run_guard(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "references" / "finding_guard.py"),
                *args,
                "--root",
                str(root),
            ],
            check=False,
            capture_output=True,
            text=True,
        )

    def run_guard_in_process(
        self,
        root: Path,
        *args: str,
        wedge: Callable[..., object] | None = None,
    ) -> tuple[int, str]:
        """Drive `main()` in this process and return `(exit code, stderr)`.

        `run_guard` launches the guard as a real subprocess, so a
        `patch.object(GUARD.subprocess, "run", …)` made here never reaches it —
        a wedged git can only enter the *exit code* contract in-process. Both
        shapes stay: `run_guard` remains right wherever a real subprocess is
        what is being tested.

        `sys.argv` and `sys.stderr` are restored by the context managers, so no
        patched state leaks into the next test.
        """
        argv = ["finding_guard.py", *args, "--root", str(root)]
        stderr = io.StringIO()
        with (
            patch.object(sys, "argv", argv),
            redirect_stderr(stderr),
            redirect_stdout(io.StringIO()),
        ):
            if wedge is None:
                code = GUARD.main()
            else:
                with patch.object(GUARD.subprocess, "run", side_effect=wedge):
                    code = GUARD.main()
        return code, stderr.getvalue()

    def wedged_git(self, *subcommands: str) -> Callable[..., object]:
        """A `subprocess.run` stand-in that times out only the named git subcommands.

        Every other call — including a non-git one — is passed through to the
        real `subprocess.run`, so the guard's own file work is unaffected.
        """
        original_run = subprocess.run

        def slow_git(*args: object, **kwargs: object) -> object:
            command = args[0]
            if (
                isinstance(command, list)
                and command
                and Path(str(command[0])).name == "git"
                and any(subcommand in command for subcommand in subcommands)
            ):
                raise subprocess.TimeoutExpired(command, timeout=60)
            return original_run(*args, **kwargs)  # type: ignore[call-overload]

        return slow_git

    def missing_git(self) -> Callable[..., object]:
        """A `subprocess.run` stand-in that raises FileNotFoundError for git.

        Every other call is passed through to the real `subprocess.run`, so the
        guard's own file work is unaffected. Simulates the case where git is not
        found on the system.
        """
        original_run = subprocess.run

        def no_git(*args: object, **kwargs: object) -> object:
            command = args[0]
            if (
                isinstance(command, list)
                and command
                and Path(str(command[0])).name == "git"
            ):
                raise FileNotFoundError(2, "No such file or directory", "git")
            return original_run(*args, **kwargs)  # type: ignore[call-overload]

        return no_git

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_role_protected_git_context_strips_ambient_routing(self) -> None:
        """Only the protected role context changes the guard's child boundary."""

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            original_run = subprocess.run
            child_environments: list[dict[str, str]] = []
            commands: list[list[object]] = []

            def captured_run(*args: object, **kwargs: object) -> object:
                command = args[0]
                self.assertIsInstance(command, list)
                environment = kwargs.get("env")
                self.assertIsInstance(environment, dict)
                child_environments.append(dict(environment))
                commands.append(command)
                self.assertIs(kwargs.get("shell"), False)
                self.assertEqual(kwargs.get("cwd"), root.resolve())
                return original_run(*args, **kwargs)  # type: ignore[call-overload]

            poisoned = {
                "PATH": str(root / "fake-bin"),
                "HOME": str(root / "hostile-home"),
                "XDG_CONFIG_HOME": str(root / "hostile-xdg"),
                "LD_PRELOAD": str(root / "hostile-loader.dylib"),
                "DYLD_INSERT_LIBRARIES": str(root / "hostile-dyld.dylib"),
                "GIT_DIR": str(root / ".git"),
                "GIT_INDEX_FILE": str(root / "foreign.index"),
                "GIT_WORK_TREE": str(root),
                "GIT_CONFIG_GLOBAL": str(root / "foreign.gitconfig"),
                "PYTHONHOME": str(root),
                "PYTHONPATH": str(root),
                "PYTHONSTARTUP": str(root / "foreign.py"),
            }
            with (
                patch.dict(os.environ, poisoned, clear=False),
                patch.object(GUARD.subprocess, "run", side_effect=captured_run),
                GUARD.role_d2_protected_git_context(root, root / ".git"),
            ):
                result = GUARD._git(root, "rev-parse", "--is-inside-work-tree")

            self.assertIsInstance(result, subprocess.CompletedProcess)
            self.assertEqual(result.stdout.strip(), "true")
            self.assertEqual(len(child_environments), 1)
            environment = child_environments[0]
            for name in poisoned:
                self.assertNotEqual(environment.get(name), poisoned[name])
            self.assertEqual(environment, GUARD._role_d2_protected_git_environment())
            self.assertEqual(commands[0][0], str(GUARD._ROLE_D2_TRUSTED_GIT_EXECUTABLE))
            self.assertIn("--no-replace-objects", commands[0])
            self.assertIn(f"--git-dir={root.resolve() / '.git'}", commands[0])
            self.assertIn(f"--work-tree={root.resolve()}", commands[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_normal_git_keeps_operator_environment_outside_role_context(self) -> None:
        """The protected boundary must not rewrite ordinary guard operation."""

        observed: list[dict[str, str]] = []

        def captured_run(*args: object, **kwargs: object) -> object:
            environment = kwargs.get("env")
            self.assertIsInstance(environment, dict)
            observed.append(dict(environment))
            command = args[0]
            return subprocess.CompletedProcess(command, 0, stdout="true\n", stderr="")

        with (
            patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": "/operator/config"}),
            patch.object(GUARD.subprocess, "run", side_effect=captured_run),
        ):
            result = GUARD._git(Path("/operator/root"), "rev-parse", "--verify")

        self.assertIsInstance(result, subprocess.CompletedProcess)
        self.assertEqual(observed[0]["GIT_CONFIG_GLOBAL"], "/operator/config")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_bare_check_fails_when_rev_parse_times_out(self) -> None:
        """A wedged git must fail a bare `check`, not read as a clean gate.

        `_default_base` used to collapse the timeout string into the same `None`
        it returns for "not a Git work tree", so the run printed the benign skip
        warning and exited 0 with every immutability and Handoff guard skipped.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            code, stderr = self.run_guard_in_process(
                root, "check", wedge=self.wedged_git("rev-parse")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git rev-parse timed out (60s)", stderr)
            self.assertNotIn("no Git HEAD to compare with", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_bare_check_fails_when_the_head_lookup_times_out(self) -> None:
        """The second `_git` call in `_default_base` needs the same treatment.

        `--is-inside-work-tree` answering normally must not let a wedged
        `--verify HEAD` fall back through the "no HEAD" branch.
        """
        original_run = subprocess.run

        def slow_head_lookup(*args: object, **kwargs: object) -> object:
            command = args[0]
            if (
                isinstance(command, list)
                and command
                and Path(str(command[0])).name == "git"
                and "--verify" in command
            ):
                raise subprocess.TimeoutExpired(command, timeout=60)
            return original_run(*args, **kwargs)  # type: ignore[call-overload]

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            code, stderr = self.run_guard_in_process(
                root, "check", wedge=slow_head_lookup
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git rev-parse timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_bare_check_outside_a_work_tree_still_warns_and_passes(self) -> None:
        """The warn path is preserved, not replaced — it is a different case.

        A genuinely absent HEAD skips the two Git-backed guards on purpose; only
        a *wedged* git is an error.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)

            code, stderr = self.run_guard_in_process(root, "check")

            self.assertEqual(code, 0, stderr)
            self.assertIn("no Git HEAD to compare with", stderr)
            self.assertNotIn("ERROR", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_default_base_separates_a_timeout_from_an_absent_work_tree(self) -> None:
        """The unit-level distinction the CLI behaviour rests on."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            base, errors = GUARD._default_base(root)
            self.assertIsNone(base)
            self.assertEqual(errors, [])

            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")

            base, errors = GUARD._default_base(root)
            self.assertEqual(base, "HEAD")
            self.assertEqual(errors, [])

            with patch.object(
                GUARD.subprocess, "run", side_effect=self.wedged_git("rev-parse")
            ):
                base, errors = GUARD._default_base(root)
            self.assertIsNone(base)
            self.assertEqual(errors, ["git rev-parse timed out (60s)"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_default_base_reads_an_empty_repository_as_no_head(self) -> None:
        """A non-zero `returncode` from a git that answered is still "no HEAD"."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)

            base, errors = GUARD._default_base(root)

            self.assertIsNone(base)
            self.assertEqual(errors, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_derives_open_state_without_persisting_a_graph(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                GUARD.open_findings(analysis),
                [
                    (
                        "verification open",
                        "docs/audits/review.md#CR-02",
                        "docs/impl-guides/verify.md:partial",
                    )
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_cumulative_verified_survives_later_not_checked(self) -> None:
        """The Markdown graph keeps A closed while a selective pass repairs B.

        The executable phase contract validates report order; the existing guard
        remains the authority for the optimistic union of immutable Markdown rows.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/verify.md", VERIFICATION)
            self.write(root, "docs/impl-guides/reverify.md", SELECTIVE_REVERIFICATION)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.open_findings(analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_direct_iv_repair_closes_both_exact_refs_only_when_verified(
        self,
    ) -> None:
        """The repair card's direct two-source link closes both graph identities."""

        source_path = "docs/audits/direct-origin.md"
        origin_op = f"{source_path}#OP-01"
        original_guide_path = "docs/impl-guides/direct-origin-original.md"
        origin_card = f"{original_guide_path}#IMPL-01"
        dirty_verify_path = (
            "docs/impl-guides/direct-origin-original-verify-report-20260809-0300.md"
        )
        direct_iv = f"{dirty_verify_path}#IV-01"
        repair_guide_path = "docs/impl-guides/direct-origin-repair.md"
        repair_card = f"{repair_guide_path}#IMPL-01"
        repair_verify_path = (
            "docs/impl-guides/direct-origin-repair-verify-report-20260809-0301.md"
        )
        source = f"""# Direct origin source

## Findings
| ID | Severity | Problem |
|---|---|---|
| OP-01 | high | origin remains open after the first partial card |

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `fixture`
- Next: `/impl-guide {source_path}`
"""
        original_guide = f"""# Original guide

### IMPL-01: Original card
**Source:** `{origin_op}`

## Handoff
- Source: `{source_path}`
- Scope: `{origin_op}`
- State: `planned`
- Evidence: `fixture`
- Next: `/start-impl {original_guide_path}`
"""
        dirty_verification = f"""# Dirty verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{origin_card}` | partial | repair required |

## Findings
| ID | Severity | Card | Problem |
|---|---|---|---|
| IV-01 | medium | `{origin_card}` | direct repair finding |

## Handoff
- Source: `{original_guide_path}`
- Scope: `{origin_card}`, `IV-01`
- State: `partial`
- Evidence: `fixture`
- Next: `/impl-guide {dirty_verify_path}`
"""

        def repair_guide(sources: tuple[str, ...]) -> str:
            source_rows = "\n".join(f"**Source:** `{ref}`" for ref in sources)
            scope = ", ".join(f"`{ref}`" for ref in sources)
            return f"""# Direct repair guide

### IMPL-01: Close the direct IV and its origin
{source_rows}

## Handoff
- Source: `{dirty_verify_path}`
- Scope: {scope}
- State: `planned`
- Evidence: `fixture`
- Next: `/start-impl {repair_guide_path}`
"""

        def repair_verification(outcome: str) -> str:
            state = "verified" if outcome == "verified" else "partial"
            return f"""# Direct repair verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{repair_card}` | {outcome} | fixture observation |

## Handoff
- Source: `{repair_guide_path}`
- Scope: `{repair_card}`
- State: `{state}`
- Evidence: `fixture`
- Next: `none`
"""

        cases = (
            ("verified exact pair", (direct_iv, origin_op), "verified", frozenset()),
            (
                "partial exact pair",
                (direct_iv, origin_op),
                "partial",
                frozenset({direct_iv, origin_op}),
            ),
            (
                "abstaining exact pair",
                (direct_iv, origin_op),
                "not checked",
                frozenset({direct_iv, origin_op}),
            ),
            (
                "blocked exact pair",
                (direct_iv, origin_op),
                "blocked",
                frozenset({direct_iv, origin_op}),
            ),
            (
                "foreign-to-IV origin-only card",
                (origin_op,),
                "verified",
                frozenset({direct_iv}),
            ),
            (
                "foreign-to-origin IV-only card",
                (direct_iv,),
                "verified",
                frozenset({origin_op}),
            ),
        )
        for name, sources, outcome, expected_open in cases:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write(root, source_path, source)
                self.write(root, original_guide_path, original_guide)
                self.write(root, dirty_verify_path, dirty_verification)
                self.write(root, repair_guide_path, repair_guide(sources))
                self.write(
                    root,
                    repair_verify_path,
                    repair_verification(outcome),
                )

                analysis = GUARD.analyze(root)

                self.assertEqual(analysis.errors, [])
                self.assertEqual(
                    {
                        finding
                        for _state, finding, _evidence in GUARD.open_findings(analysis)
                    },
                    expected_open,
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_dangling_finding_reference(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)
            guide = (root / "docs/impl-guides/guide.md").read_text(encoding="utf-8")
            self.write(
                root,
                "docs/impl-guides/guide.md",
                guide.replace("review.md#CR-02", "review.md#CR-99"),
            )

            errors = GUARD.analyze(root).errors

            self.assertTrue(any("missing source finding" in error for error in errors))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_finding_missing_from_handoff_scope(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                SOURCE.replace("CR-01, CR-02", "CR-01"),
            )

            errors = GUARD.analyze(root).errors

            self.assertTrue(
                any("Scope finding IDs differ" in error for error in errors)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_verification_must_cover_every_guide_card(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)
            verification = (root / "docs/impl-guides/verify.md").read_text(
                encoding="utf-8"
            )
            partial = verification.replace(
                "| `docs/impl-guides/guide.md#IMPL-02` | partial | missing edge case |\n",
                "",
            ).replace("#{IMPL-01,IMPL-02}", "#IMPL-01")
            self.write(root, "docs/impl-guides/verify.md", partial)

            errors = GUARD.analyze(root).errors

            self.assertTrue(any("must cover every card" in error for error in errors))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_projection_of_every_source_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/audits/merge.md", MERGE)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                [
                    artifact.projections
                    for artifact in analysis.artifacts
                    if artifact.projections
                ],
                [["docs/audits/review.md#CR-01", "docs/audits/review.md#CR-02"]],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_duplicate_projection_ref(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(
                root,
                "docs/audits/merge.md",
                MERGE.replace(
                    "| `docs/audits/review.md#CR-02` | medium | second |",
                    "| `docs/audits/review.md#CR-01` | medium | repeated |",
                ).replace("#{CR-01,CR-02}", "#CR-01"),
            )

            errors = GUARD.analyze(root).errors

            self.assertTrue(
                any("duplicate projection refs" in error for error in errors), errors
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_projection_of_a_missing_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/audits/merge.md", MERGE.replace("CR-02", "CR-99"))

            errors = GUARD.analyze(root).errors

            self.assertTrue(
                any("missing projected finding" in error for error in errors), errors
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_derives_unplanned_and_not_attempted_open_states(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(
                root,
                "docs/impl-guides/guide.md",
                GUIDE.replace(
                    "### IMPL-02: Second\n**Source:** `docs/audits/review.md#CR-02`\n\n",
                    "",
                ).replace("#{CR-01,CR-02}", "#CR-01"),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                GUARD.open_findings(analysis),
                [
                    (
                        "not attempted",
                        "docs/audits/review.md#CR-01",
                        "docs/impl-guides/guide.md#IMPL-01",
                    ),
                    ("unplanned", "docs/audits/review.md#CR-02", "no guide"),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_mutation_of_a_committed_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "changed")
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertTrue(any("immutable" in error for error in errors))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_new_finding_rows_without_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "README.md", "fixture\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "initial")
            self.write(
                root,
                "docs/audits/review.md",
                "## Findings\n| ID | Problem |\n|---|---|\n| CR-01 | lost |\n",
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertTrue(any("complete Handoff" in error for error in errors))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_new_finding_rows_in_a_path_holding_a_space(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "README.md", "fixture\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "initial")
            self.write(
                root,
                "docs/audits/my review.md",
                "## Findings\n| ID | Problem |\n|---|---|\n| CR-01 | lost |\n",
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertTrue(
                any("complete Handoff" in error for error in errors), errors
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_rename_of_a_committed_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.git(root, "mv", "docs/audits/review.md", "docs/audits/review-v2.md")
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertTrue(
                any(
                    error.startswith("docs/audits/review.md:") and "immutable" in error
                    for error in errors
                ),
                errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_committed_rename_of_a_committed_artifact(self) -> None:
        """A committed `git mv` must enumerate both ends, not one R record.

        Rename detection folds the pair into a destination-only record, the
        vanished source never reaches the base lookup, and the rename slips
        the immutability guard — `--no-renames` keeps the A+D pair visible.
        The clean status assertion proves only the diff side can supply it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            base = self.git(root, "rev-parse", "HEAD").stdout.strip()
            self.git(root, "mv", "docs/audits/review.md", "docs/audits/review-v2.md")
            self.git(root, "commit", "-qm", "rename review")
            self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")

            errors = GUARD.guard_changes(root, base, GUARD.analyze(root))

            self.assertEqual(
                errors,
                [
                    "docs/audits/review.md: committed lifecycle artifact is "
                    "immutable; write a new file"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_committed_rename_with_edits_in_one_commit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            base = self.git(root, "rev-parse", "HEAD").stdout.strip()
            self.git(root, "mv", "docs/audits/review.md", "docs/audits/review-v2.md")
            self.write(
                root, "docs/audits/review-v2.md", SOURCE.replace("first", "changed")
            )
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "rename and edit review")
            self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")

            errors = GUARD.guard_changes(root, base, GUARD.analyze(root))

            self.assertEqual(
                errors,
                [
                    "docs/audits/review.md: committed lifecycle artifact is "
                    "immutable; write a new file"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_committed_mutation_at_a_non_ascii_path(self) -> None:
        """Prove the `-z` on the `git diff` side carries the path on its own.

        Both revisions are committed, so `git status` reports nothing and only
        `git diff --name-only -z` can produce the path. Without `-z` Git quotes a
        path holding a space or a non-ASCII character and octal-escapes the
        non-ASCII bytes, so the record resolves against no file, `git show` fails,
        and the rewrite of a committed artifact passes unnoticed.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            relative = "docs/audits/przegląd raportu.md"
            self.init_git(root)
            self.write(root, relative, SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            base = self.git(root, "rev-parse", "HEAD").stdout.strip()
            self.write(root, relative, SOURCE.replace("first", "changed"))
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "rewrite review")
            self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")

            errors = GUARD.guard_changes(root, base, GUARD.analyze(root))

            self.assertEqual(
                errors,
                [
                    f"{relative}: committed lifecycle artifact is immutable; "
                    "write a new file"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_committed_typechange_to_symlink(self) -> None:
        """A committed file→symlink swap must reach `_active_at_ref`, not vanish.

        `--diff-filter=AMDR` excludes type-only changes (`T`): the swapped
        artifact's effective content became the unguarded symlink target,
        mutable forever with green checks, because the diff never reported
        the path as touched at all. `AMDRT` puts it back in front of the same
        immutability check the rename tests above exercise. `target.md` is
        added in the same first commit as `review.md` so it is not itself a
        changed path and cannot mask which half of the fix is under test.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/audits/target.md", "harmless\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            base = self.git(root, "rev-parse", "HEAD").stdout.strip()
            (root / "docs/audits/review.md").unlink()
            (root / "docs/audits/review.md").symlink_to("target.md")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "typechange review to symlink")
            self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")

            errors = GUARD.guard_changes(root, base, GUARD.analyze(root))

            self.assertEqual(
                errors,
                [
                    "docs/audits/review.md: committed lifecycle artifact is "
                    "immutable; write a new file"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_symlinked_artifact_at_discovery(self) -> None:
        """A symlinked lifecycle artifact fails even with no base at all.

        The check runs inside `_discover`, before any Git comparison, so a
        symlink is rejected in a plain directory with no `.git` and no
        `--base` — and even when its target is byte-identical to a real
        artifact's content, since the guard cannot tell a benign symlink from
        a mutable escape hatch pointed at unguarded content.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/target.md", SOURCE)
            (root / "docs/audits/review.md").symlink_to("target.md")

            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    error.startswith("docs/audits/review.md:") and "symlink" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn(
                "docs/audits/target.md",
                [artifact.path for artifact in analysis.artifacts],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_reports_a_symlinked_artifact_with_no_base_and_no_git(self) -> None:
        """The CLI, not just `analyze`, fails loudly with zero Git involvement.

        `open` never defaults a base, so this also proves the rejection does
        not depend on `check`'s HEAD-comparison path.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/target.md", SOURCE)
            (root / "docs/audits/review.md").symlink_to("target.md")

            result = self.run_guard(root, "open")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("docs/audits/review.md", result.stderr)
            self.assertIn("symlink", result.stderr)

    def parsed_artifact_paths(self, root: Path) -> tuple[set[str], object]:
        """`analyze` plus the exact `.md` set it decoded, counted the way OP-10 does.

        `pathlib.Path.read_bytes` is the one call `parse_artifact` makes per
        artifact, so instrumenting it here measures the same quantity the
        finding's published `Read how` measures against the real corpus — the
        parsed side of `parsed N of M files`. Anything the guard reads that is
        not a `.md` under the two lifecycle roots is ignored, as it is there.
        """
        seen: set[str] = set()
        original = Path.read_bytes

        def counting(path: Path) -> bytes:
            text = str(path)
            if text.endswith(".md") and text.startswith(str(root)):
                seen.add(str(Path(text).relative_to(root)))
            return original(path)

        with patch.object(Path, "read_bytes", counting):
            analysis = GUARD.analyze(root)
        return seen, analysis

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_retention_boundary_is_gone_and_nothing_is_deferred(self) -> None:
        """`IMPL-8`: no path part removes an artifact from the graph any more.

        The boundary bounded a cost by deferring every artifact whose path
        carried an `archive` part. Its subject never existed — see the sibling
        test below for why it could not — so the machinery is removed and this
        assertion is what keeps it removed: an artifact under `archive/` is an
        ordinary artifact, parsed like any other, and its findings reach `open`.
        """
        self.assertFalse(hasattr(GUARD, "RETENTION_PART"))
        self.assertFalse(hasattr(GUARD, "_admit_deferred"))

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)
            self.write(root, "docs/audits/archive/nested.md", NESTED_SOURCE)

            parsed, analysis = self.parsed_artifact_paths(root)

            present = {
                str(path.relative_to(root))
                for name in ("docs/audits", "docs/impl-guides")
                for path in (root / name).rglob("*.md")
            }
            self.assertEqual(parsed, present)
            self.assertEqual(analysis.errors, [])
            self.assertIn("docs/audits/archive/nested.md#CR-77", analysis.findings)
            self.assertIn(
                "docs/audits/archive/nested.md",
                [artifact.path for artifact in analysis.artifacts],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_moving_a_committed_artifact_under_archive_is_refused(self) -> None:
        """The measured reason the boundary had no subject, and could not get one.

        The boundary's operator instruction was to move a closed chain across
        it. This module's own immutability guard refuses exactly that: a
        committed `git mv` of a committed artifact is an addition plus a
        deletion under `--no-renames`, and the vanished source is reported as
        immutable. So the only artifact that could ever have been deferred is
        one written under `archive/` from birth, which no route in this toolkit
        produces — `find docs -type d -name archive` returned nothing for as
        long as the boundary shipped.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            base = self.git(root, "rev-parse", "HEAD").stdout.strip()
            (root / "docs/audits/archive").mkdir(parents=True)
            self.git(
                root, "mv", "docs/audits/review.md", "docs/audits/archive/review.md"
            )
            self.git(root, "commit", "-qm", "retire review")
            self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")

            errors = GUARD.guard_changes(root, base, GUARD.analyze(root))

            self.assertEqual(
                errors,
                [
                    "docs/audits/review.md: committed lifecycle artifact is "
                    "immutable; write a new file"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_symlinked_artifact_in_a_subdirectory_is_refused(self) -> None:
        """Discovery recurses, and a symlink anywhere under it is a refusal.

        `_discover` used to test the retention part after the symlink test, and
        that order was the contract because a boundary is a skip while a
        symlink is a refusal. With the boundary gone there is one rule left,
        and this fixture — a symlink beside its target, both nested — is what
        proves the refusal still reaches every depth `rglob` reaches.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/archive/target.md", NESTED_SOURCE)
            (root / "docs/audits/archive/link.md").symlink_to("target.md")

            discovered, errors = GUARD._discover(root)

            self.assertEqual(discovered, [root / "docs/audits/archive/target.md"])
            self.assertEqual(
                errors,
                [
                    "docs/audits/archive/link.md: symlinked artifact is not a "
                    "guarded lifecycle document"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rewriting_a_committed_nested_artifact_is_refused(self) -> None:
        """Immutability reaches every discovered depth, not just the two roots.

        The immutability loop walks the paths `git diff` reports against the
        base and asks `_active_at_ref` what the base blob was; neither reads
        `_discover`, so nesting an artifact changes nothing about its guard.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.write(root, "docs/audits/archive/nested.md", NESTED_SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "corpus")
            base = self.git(root, "rev-parse", "HEAD").stdout.strip()
            self.write(
                root,
                "docs/audits/archive/nested.md",
                NESTED_SOURCE.replace("named by nothing", "rewritten"),
            )

            errors = GUARD.guard_changes(root, base, GUARD.analyze(root))

            self.assertEqual(
                errors,
                [
                    "docs/audits/archive/nested.md: committed lifecycle artifact "
                    "is immutable; write a new file"
                ],
            )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_discovery_reaches_the_whole_corpus_in_this_repository(self) -> None:
        """`d2-fixtures` is not swept up, and neither is anything else here.

        With no path predicate left, discovery is the corpus: both
        `d2-fixtures` directories are reached, as every parser test that sweeps
        the corpus assumes.

        `OP-01` (`…-0800-gate-readers-run-whole.md`): narrowed to a staged subject
        the same check asks the one question a staged artifact can answer — is *my*
        file among the artifacts this reader will guard at all? A symlinked or
        otherwise unreachable staged report answers no, and `_discover` reaches only
        `docs/audits/` and `docs/impl-guides/`, so a staged path outside them is a
        subject this sweep cannot speak about and is skipped by name rather than
        passed over. The fixture floor is a property of the corpus and stays in the
        gate that has one.
        """
        discovered, errors = GUARD._discover(ROOT)
        reachable = [
            (path.relative_to(ROOT).as_posix(), path)
            for path in discovered
            if path.relative_to(ROOT)
            .as_posix()
            .startswith(("docs/audits/", "docs/impl-guides/"))
        ]
        staged = staged_subject_paths()

        if staged is None:
            self.assertEqual(errors, [])
            fixtures = [path for path in discovered if "d2-fixtures" in path.parts]
            self.assertEqual(len(fixtures), 6, fixtures)
            return

        guarded = {
            path
            for path in staged
            if path.startswith(("docs/audits/", "docs/impl-guides/"))
            and path.endswith(".md")
        }
        if not guarded:
            self.skipTest(
                f"staged subject {sorted(staged)} names no discoverable lifecycle "
                "artifact, so discovery has nothing to say about it; skipped rather "
                "than passing over an empty set"
            )
        self.assertEqual(
            {path for path, _ in narrow_to_staged_subject(reachable, staged)},
            guarded,
            "a staged lifecycle artifact this reader would guard is not reached by "
            f"discovery: {sorted(errors)}",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_card_verification_closes_nothing(self) -> None:
        """Quoted text creates no identity — the CR-02 silent-closure probe.

        Without the fence filter this document verifies both guide cards and
        `open` derives 0 open findings although no verification happened. The
        inner ``` block also pins the matching-or-longer closer rule: three
        backticks inside a four-backtick fence close nothing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/quote.md", QUOTED_VERIFICATION)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            quote = next(
                artifact
                for artifact in analysis.artifacts
                if artifact.path == "docs/impl-guides/quote.md"
            )
            self.assertEqual(quote.verifications, {})
            self.assertEqual(
                [(state, ref) for state, ref, _ in GUARD.open_findings(analysis)],
                [
                    ("not attempted", "docs/audits/review.md#CR-01"),
                    ("not attempted", "docs/audits/review.md#CR-02"),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_inline_hidden_verification_closes_nothing_but_a_visible_ref_beside_it_does(
        self,
    ) -> None:
        """The outcome parser reads the same reader-visible identity as a person.

        The first report hides its only card ref in an inline HTML comment, so
        the source finding remains open. The control keeps a hidden, dangling
        ref in the same cell and adds the real visible ref beside it: only that
        visible ref is verified, proving the mask does not discard the cell.
        """

        def report(row: str, scope: str) -> str:
            return f"""# Verification

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
{row}

## Handoff
- Source: `docs/impl-guides/guideA.md`
- Scope: {scope}
- State: `verified`
- Evidence: `test:reader-visible`
- Next: `none`
"""

        target = "docs/impl-guides/guideA.md#IMPL-01"
        finding = "docs/audits/review.md#CR-01"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guideA.md", GUIDE_A)
            self.write(
                root,
                "docs/impl-guides/verify.md",
                report(
                    f"| <!-- `{target}` --> | verified | hidden |",
                    "`hidden verification fixture`",
                ),
            )

            hidden = GUARD.analyze(root)

            self.assertEqual(hidden.errors, [])
            self.assertIn(finding, self.open_refs(hidden))
            verification = next(
                artifact
                for artifact in hidden.artifacts
                if artifact.path == "docs/impl-guides/verify.md"
            )
            self.assertEqual(verification.verifications, {})

            self.write(
                root,
                "docs/impl-guides/verify.md",
                report(
                    "| <!-- `docs/impl-guides/ghost.md#IMPL-99` --> "
                    f"`{target}` | verified | visible control |",
                    f"`{target}`",
                ),
            )
            control = GUARD.analyze(root)

            self.assertEqual(control.errors, [])
            self.assertNotIn(finding, self.open_refs(control))
            verification = next(
                artifact
                for artifact in control.artifacts
                if artifact.path == "docs/impl-guides/verify.md"
            )
            self.assertEqual(verification.verifications, {target: "verified"})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row(self) -> None:
        """IV-01: the row parser splits on every pipe and unescapes nothing.

        Both skills used to promise the opposite, so a row written to the
        documented rule gained a column: `Read how` was truncated at the
        escape, the pipeline's tail was promoted into `Value at emission`, the
        real value was discarded, and the guard returned zero errors.

        The repository chose to make the documentation true rather than the
        parser, because teaching `_cells` the escape changes what 225 rows in
        71 committed, immutable artifacts parse to — the count of rows whose
        cell split differs between the shipped `_cells` and an escape-aware
        split, a point-in-time measurement at `ea3989d` that a later commit
        can only grow. One of those rows loses a `downgrade_refs` entry it
        has carried since it was committed. This assertion is the half that
        keeps the promise from coming back.
        """
        row = r"| `docs/a.md#OP-01` | observable | grep x \| wc -l | 219 |"

        cells = GUARD._cells(row)

        self.assertEqual(len(cells), 5)
        self.assertEqual(cells[2], "grep x \\")
        self.assertEqual(cells[-1], "219")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_entity_spelling_keeps_a_four_column_effects_row_intact(self) -> None:
        """End to end: `&#124;` is what a literal pipe is written as.

        The entity carries no pipe character, so the row parses as the four
        columns its header declares, `Read how` keeps the whole pipeline, and
        `Value at emission` keeps its own value rather than the pipeline's
        tail.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", ENTITY_PIPE_EFFECTS)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                analysis.artifacts[0].effects, ["docs/audits/review.md#CR-01"]
            )

            row = next(
                line
                for line in ENTITY_PIPE_EFFECTS.splitlines()
                if "#CR-01" in line and line.startswith("|")
            )
            cells = GUARD._cells(row)

            self.assertEqual(len(cells), 4)
            self.assertEqual(cells[2], "`grep -c x file &#124; wc -l`")
            self.assertEqual(cells[3], "219")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_both_delivery_skills_carry_the_same_literal_pipe_rule(self) -> None:
        """The promise is deleted from both, in the same words, byte for byte.

        Two skills stating one parser rule in two wordings is how the false
        promise survived unnoticed in the first place, so the sentence is
        asserted as one string against both files rather than paraphrased in
        each.
        """
        sentence = (
            "Write a literal `|` inside Target or Payload as the entity "
            r"`&#124;`; `\|` is not honoured."
        )
        forbidden = "so it does not split the row"

        for skill in ("start-impl", "impl-verify"):
            with self.subTest(skill=skill):
                text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")

                self.assertIn(sentence, text)
                self.assertNotIn(forbidden, text)
                self.assertNotIn("is escaped as", text)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_analyze_states_its_contract_and_its_one_mutation(self) -> None:
        """CR-39: the module's only in-place mutation was invisible and threefold.

        `analyze` carried no docstring at all while rewriting
        `artifact.decisions` at three separate points, each restating the same
        rule in its own inline comment. The invariant is derived from the AST
        rather than asserted as prose, so a fourth inline rewrite reddens this
        the day it is written.
        """
        tree = ast.parse(
            (ROOT / "references" / "finding_guard.py").read_text(encoding="utf-8")
        )
        analyze = next(
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "analyze"
        )
        helper = next(
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "_strip_decisions"
        )

        self.assertIn("artifact.decisions", ast.get_docstring(analyze) or "")
        self.assertIn("artifact.decisions", ast.get_docstring(helper) or "")
        self.assertEqual(
            [
                node
                for node in ast.walk(analyze)
                if isinstance(node, ast.Assign)
                and any(
                    isinstance(target, ast.Attribute) and target.attr == "decisions"
                    for target in node.targets
                )
            ],
            [],
        )
        self.assertTrue(
            any(
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "_strip_decisions"
                for node in ast.walk(analyze)
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_stripping_decisions_preserves_the_surviving_order(self) -> None:
        """`artifact.decisions` is a list whose order is consumed downstream.

        Rebuilding it through a set would pass every membership assertion and
        silently reorder what `_validate_scope` and `analyze` iterate.
        """
        artifact = GUARD.Artifact("docs/audits/review.md")
        artifact.decisions = [
            "docs/audits/review.md#CR-03",
            "docs/audits/review.md#CR-01",
            "docs/audits/review.md#CR-02",
        ]

        GUARD._strip_decisions(artifact, ["docs/audits/review.md#CR-01"])

        self.assertEqual(
            artifact.decisions,
            ["docs/audits/review.md#CR-03", "docs/audits/review.md#CR-02"],
        )

        GUARD._strip_decisions(artifact, [])

        self.assertEqual(
            artifact.decisions,
            ["docs/audits/review.md#CR-03", "docs/audits/review.md#CR-02"],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_case_variant_finding_id_is_named_rather_than_dropped(self) -> None:
        """CR-55: a lowercase ID minted nothing and nothing warned.

        The message names *every* offender from the collected set, so an
        author who repairs the one it named does not meet a second message
        naming the next. The correctly-cased row beside them is the control
        that keeps this from being satisfied by refusing the whole table.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", CASE_VARIANT_FINDINGS)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.artifacts[0].findings, ["CR-01"])
            self.assertEqual(len(analysis.errors), 1)
            self.assertIn("cr-07", analysis.errors[0])
            self.assertIn("Iv-09", analysis.errors[0])
            self.assertIn("CR-07", analysis.errors[0])
            self.assertIn("IV-09", analysis.errors[0])
            self.assertEqual(self.run_guard(root, "check").returncode, 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_case_check_reads_only_the_rows_own_first_cell(self) -> None:
        """Header rows, separators, a bold cell and a quoted table are untouched.

        Widening beyond the first cell multiplies false-positive surface on an
        immutable corpus, where a false positive refuses forever with no legal
        repair. `**CR-07**` is already caught by the Handoff `Scope`
        cross-check and must keep being caught by that, not by this.
        """
        for name, body, expected in (
            ("bold first cell", BOLD_CELL_FINDINGS, "Handoff Scope"),
            ("quoted table", QUOTED_CASE_VARIANT, None),
        ):
            with (
                self.subTest(shape=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(root, "docs/audits/review.md", body)
                analysis = GUARD.analyze(root)

                self.assertNotIn("case-sensitive", " ".join(analysis.errors), name)
                if expected is None:
                    self.assertEqual(analysis.errors, [])
                else:
                    self.assertIn(expected, " ".join(analysis.errors))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_findings_table_with_no_case_variant_reports_nothing_new(self) -> None:
        """The green control: the check adds no message to a correct report.

        A guard that fired on the ordinary shape would have been caught by the
        corpus sweep, but only after it had already refused 600 artifacts.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.artifacts[0].findings, ["CR-01", "CR-02"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_card_does_not_plan_a_finding_its_prose_disclaims(self) -> None:
        """CR-07: a card plans what `**Source:**` names, not what it mentions.

        Reading the whole card body meant one `verified` outcome closed a
        finding the card explicitly said it was not addressing, and `open`
        printed `0 / 2` with `check` exiting 0.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", DISCLAIMING_GUIDE)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED_ONE_CARD)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                analysis.cards["docs/impl-guides/guide.md#IMPL-01"].sources,
                ("docs/audits/review.md#CR-01",),
            )
            self.assertEqual(
                [ref for _state, ref, _by in GUARD.open_findings(analysis)],
                ["docs/audits/review.md#CR-02"],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviated_source_ref_still_plans_both_findings(self) -> None:
        """The `` `#CR-02` `` continuation form, on one line and wrapped.

        Narrowing the read to the `**Source:**` field must not narrow it to a
        single physical line: four committed guides already wrap theirs.
        """
        for name, body in (
            ("one line", ABBREVIATED_SOURCE_GUIDE),
            ("soft-wrapped", WRAPPED_SOURCE_GUIDE),
        ):
            with (
                self.subTest(shape=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(root, "docs/audits/review.md", SOURCE)
                self.write(root, "docs/impl-guides/guide.md", body)
                analysis = GUARD.analyze(root)

                self.assertEqual(analysis.errors, [])
                self.assertEqual(
                    analysis.cards["docs/impl-guides/guide.md#IMPL-01"].sources,
                    ("docs/audits/review.md#CR-01", "docs/audits/review.md#CR-02"),
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_card_without_a_source_field_still_names_its_own_defect(self) -> None:
        """The existing refusal survives the narrowing rather than going silent.

        A card whose refs live only in prose now plans nothing — which must
        read as the missing-source error it always was, not as a card that
        quietly planned zero findings.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", SOURCELESS_GUIDE)
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/impl-guides/guide.md: IMPL-01 has no exact source "
                "finding reference",
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_bold_field_after_source_is_not_a_source_continuation(self) -> None:
        """`**Files:**` shares the soft-wrapped block and must not be read.

        A group ends at the next bold field label, so the refs a card lists
        under `**Files:**` are not refs the card plans. Without that boundary
        the narrowing would read the whole metadata block and change nothing.
        """
        segment = DISCLAIMING_GUIDE.splitlines()
        groups = GUARD._card_source_groups(segment)

        self.assertEqual(groups, ["**Source:** `docs/audits/review.md#CR-01`"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_guide_cannot_verify_the_card_it_mints(self) -> None:
        """CR-08: the producer/consumer separation, at the closing table.

        Before the refusal this single file closed `CR-01` on its own word:
        `check` exited 0, `open` printed `0 / 1`, and no second artifact
        existed. The row must now record nothing, so the refusal cannot
        double as the closure it refuses.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", SELF_VERIFYING_GUIDE)
            analysis = GUARD.analyze(root)

            guide = next(
                artifact
                for artifact in analysis.artifacts
                if artifact.path == "docs/impl-guides/guide.md"
            )
            self.assertEqual(guide.verifications, {})
            self.assertEqual(len(guide.errors), 1)
            self.assertIn("## Card verification", guide.errors[0])
            self.assertIn("docs/impl-guides/guide.md", guide.errors[0])
            self.assertIn("IMPL-01", guide.errors[0])
            self.assertIn(
                "docs/audits/review.md#CR-01",
                {ref for _state, ref, _by in GUARD.open_findings(analysis)},
            )
            self.assertEqual(self.run_guard(root, "check").returncode, 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_guide_cannot_report_implementing_the_card_it_mints(self) -> None:
        """The same refusal at `## Card results`, asserted as its own heading.

        Leaving this table legal would only move the self-judgement one step
        earlier, to the table nobody thought to check.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", SELF_REPORTING_GUIDE)
            analysis = GUARD.analyze(root)

            guide = next(
                artifact
                for artifact in analysis.artifacts
                if artifact.path == "docs/impl-guides/guide.md"
            )
            self.assertEqual(guide.results, {})
            self.assertEqual(len(guide.errors), 1)
            self.assertIn("## Card results", guide.errors[0])
            self.assertIn("docs/impl-guides/guide.md", guide.errors[0])
            self.assertEqual(self.run_guard(root, "check").returncode, 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_self_judgement_refusal_reaches_only_the_offending_row(self) -> None:
        """One table, two rows: the independent one lands, the own one does not.

        A blanket refusal of any table in a card-minting artifact would pass
        every other assertion for this card and break every real report that
        legitimately carries both.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", ONE_CARD_GUIDE)
            self.write(root, "docs/impl-guides/second.md", MIXED_VERIFICATION_GUIDE)
            analysis = GUARD.analyze(root)

            second = next(
                artifact
                for artifact in analysis.artifacts
                if artifact.path == "docs/impl-guides/second.md"
            )
            self.assertEqual(
                second.verifications, {"docs/impl-guides/guide.md#IMPL-01": "verified"}
            )
            self.assertEqual(
                [ref for _state, ref, _by in GUARD.open_findings(analysis)],
                ["docs/audits/review.md#CR-02"],
            )
            self.assertEqual(len(second.errors), 1)
            self.assertIn("IMPL-02", second.errors[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_independent_verification_of_another_guides_card_still_closes(
        self,
    ) -> None:
        """The control: separation is what is refused, not the outcome table.

        Without this the refusal could be satisfied by a parser that simply
        stopped reading `## Card verification` at all.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            verification = next(
                artifact
                for artifact in analysis.artifacts
                if artifact.path == "docs/impl-guides/verify.md"
            )
            self.assertEqual(
                verification.verifications,
                {
                    "docs/impl-guides/guide.md#IMPL-01": "verified",
                    "docs/impl-guides/guide.md#IMPL-02": "verified",
                },
            )
            self.assertEqual(GUARD.open_findings(analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_findings_table_mints_no_identity(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/quote.md", QUOTED_FINDINGS)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.findings, set())
            self.assertEqual(analysis.artifacts[0].findings, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_handoff_does_not_activate_an_artifact(self) -> None:
        """The quotation still mints nothing — and now says so out loud.

        The parse half is unchanged and is still what this test is named for.
        What changed is the error list: this fixture's *only* lifecycle heading
        is the quoted one, so it is a document that looks like a report and
        parses to nothing, which `IMPL-2` refuses by name. The fence here is
        closed, which is the case that keeps the message honest — the file is
        not malformed Markdown, it simply has no live lifecycle content, and
        the error says that rather than telling the author to close a fence.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/quote.md", QUOTED_HANDOFF)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.artifacts[0].handoff, {})
            self.assertFalse(analysis.artifacts[0].active)
            self.assertEqual(len(analysis.errors), 1, analysis.errors)
            self.assertIn("## Handoff sits inside the fence", analysis.errors[0])
            self.assertIn("emits and closes nothing", analysis.errors[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_commonmark_bullet_marker_activates_a_handoff(self) -> None:
        """CR-02: `-`, `*` and `+` render identically, so all three must parse.

        `HANDOFF_ITEM` used to recognise only `-`; a Handoff written with `*`
        or `+` then parsed to an empty dict, `Artifact.active` was False, and
        the whole artifact — findings included — was filtered out of the
        graph. A test narrowing the marker class back to `-` alone must fail
        this on `*` and `+`.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for marker in ("-", "*", "+"):
                self.write(
                    root,
                    "docs/audits/bullets.md",
                    HANDOFF_BULLET_MARKERS.format(b=marker),
                )
                artifact = GUARD.parse_artifact(root, root / "docs/audits/bullets.md")

                self.assertTrue(artifact.active, f"{marker!r} bullet did not activate")
                self.assertEqual(artifact.findings, ["CR-01"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_unclosed_fence_swallows_the_rest_of_the_file(self) -> None:
        """Swallowing the rest is correct; doing it silently was the defect."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/quote.md", UNCLOSED_FENCE)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.artifacts[0].findings, [])
            self.assertEqual(analysis.artifacts[0].handoff, {})
            self.assertEqual(len(analysis.errors), 1, analysis.errors)
            self.assertIn("## Findings sits inside the fence", analysis.errors[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_tilde_fence_hides_lifecycle_rows(self) -> None:
        # The fences sit two spaces deep: CommonMark tolerates up to three.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/quote.md", TILDE_FENCE)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.findings, set())
            self.assertTrue(analysis.artifacts[0].active)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_visible_lines_strips_a_fence_at_every_indentation(self) -> None:
        """The invariant is that fenced text creates no identity — at any indent.

        `^ {0,3}` was CommonMark's opener limit read as though it were the rule,
        so a fence indented four or more spaces was invisible to the stripper
        and its rows parsed as live lifecycle state. The class is every
        indentation and both fence characters; indent 0 is in the loop so the
        column-0 behaviour the widening must preserve is asserted here too.
        """
        for marker in ("```", "~~~"):
            for indent in range(13):
                with self.subTest(marker=marker, indent=indent):
                    pad = " " * indent
                    block = [
                        f"{pad}{marker}markdown",
                        f"{pad}## Card verification",
                        f"{pad}| `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
                        f"{pad}{marker}",
                    ]
                    self.assertEqual(visible(*block), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_card_verification_quoted_at_any_indentation_closes_nothing(
        self,
    ) -> None:
        """CR-01's reproduction, swept across the 4-column boundary.

        At 0-3 columns the markers open a fence; at 4 or more the whole block
        is one indented code block. Both are quoted, so the outcome is the same
        on either side of a boundary the retired scanner had to special-case —
        and the Handoff stays outside, so the artifact is active and its *only*
        card verification is the quoted one.

        The visible-line assertion is what makes this bite at 4 or more columns.
        A block indented throughout is inert for a second reason — every
        lifecycle heading regex is column-anchored, so `    ## Card
        verification` registers nothing even when it is read as live — and
        `verifications == {}` alone would therefore hold with quoting switched
        off entirely. Asserting that none of the block's lines survives is the
        half that a broken quoting rule fails.
        """
        for marker in ("```", "~~~"):
            for indent in (0, 2, 3, 4, 5, 6, 7, 12):
                with (
                    self.subTest(marker=marker, indent=indent),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    document = INDENTED_FENCE.format(pad=" " * indent, marker=marker)
                    self.write(root, "docs/impl-guides/quote.md", document)
                    artifact = GUARD.parse_artifact(
                        root, root / "docs/impl-guides/quote.md"
                    )
                    visible = GUARD._drop_quoted(*GUARD._read_markdown(document))

                    self.assertEqual(artifact.verifications, {})
                    self.assertTrue(artifact.active)
                    self.assertEqual(
                        [line for line in visible if "IMPL-01" in line],
                        [],
                        "a row of the quoted block survived",
                    )
                    self.assertNotIn(
                        "## Card verification",
                        [line.strip() for line in visible],
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_four_column_marker_over_dedented_rows_leaves_them_live(self) -> None:
        """`IV-07`: the guard reads what the renderer shows, in both directions.

        Indenting a marker four or more columns while the rows below it sit at
        column 0 does not quote those rows — the marker line is an indented
        code block of its own and the table is live content, which is precisely
        what markdown-it renders (`<pre>` holding one `` ```markdown `` line,
        then `<h2>Card verification</h2>` and a paragraph of pipes). The
        retired rule quoted the lot on the recorded justification that
        over-quoting "only ever moves text from live to quoted"; once
        over-quoting became a hard refusal that cost stopped being inertness.

        The 3-column control is the paired negative and the non-vacuity: the
        byte-identical document with one column less *is* a fence, and its rows
        stay quoted. Reading a heading regex rather than the block structure
        would give the same answer for both.
        """
        for marker in ("```", "~~~"):
            for indent in (4, 5, 6, 7):
                with (
                    self.subTest(marker=marker, indent=indent),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    self.write(
                        root,
                        "docs/impl-guides/quote.md",
                        DEDENTED_INDENTED_FENCE.format(pad=" " * indent, marker=marker),
                    )
                    artifact = GUARD.parse_artifact(
                        root, root / "docs/impl-guides/quote.md"
                    )

                    self.assertEqual(
                        artifact.verifications,
                        {"docs/impl-guides/guide.md#IMPL-01": "verified"},
                    )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/impl-guides/control.md",
                DEDENTED_INDENTED_FENCE.format(pad="   ", marker="```"),
            )

            control = GUARD.parse_artifact(root, root / "docs/impl-guides/control.md")

            self.assertEqual(control.verifications, {})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_fence_nested_in_a_list_item_closes_nothing(self) -> None:
        """Four spaces under a list item is continuation, not a code block.

        Every documented template in this repository is quoted from inside a
        numbered step, so this indentation is the ordinary case rather than an
        exotic one — and every one of them indents the template body with the
        step, which is what keeps the body inside the block.

        The dedented spelling is the control, and its outcome moved: a column-0
        line ends the list item, fenced code takes no lazy continuation, and so
        the table below it is live to every renderer. Asserting only the quoted
        half would pass with the block structure ignored entirely.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/impl-guides/quote.md", LIST_ITEM_FENCE)

            artifact = GUARD.parse_artifact(root, root / "docs/impl-guides/quote.md")

            self.assertEqual(artifact.verifications, {})
            self.assertTrue(artifact.active)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/impl-guides/dedented.md", LIST_ITEM_FENCE_DEDENTED)

            dedented = GUARD.parse_artifact(root, root / "docs/impl-guides/dedented.md")

            self.assertEqual(
                dedented.verifications,
                {"docs/impl-guides/guide.md#IMPL-01": "verified"},
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_closer_is_bounded_by_its_container_not_by_its_opener(self) -> None:
        """`IV-01`: the payload no rule bounding a closer against its opener can see.

        The fence opens two columns deep inside a list item. A column-0 marker
        below it does not close it — it ends the list and opens a **new**
        top-level fence that swallows the rest of the document, which is what
        markdown-it renders: one `<pre><code>` running from `## Card
        verification` to the final Handoff field. The retired scanner read that
        marker as a legal closer (a closer indented *less* than its opener was
        unbounded downward) and handed the table to the parser as live rows, so
        a `verified` row its author labelled EXAMPLE ONLY closed a real card
        while `check` printed `ok`.

        Four cycles of local rules could not reach this, because the missing
        piece is a container model rather than another bound. The assertion is
        therefore end to end: nothing after the list intro survives, so no card
        is verified and no Handoff is parsed.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/impl-guides/quote.md", CONTAINER_BOUND_FENCE)

            artifact = GUARD.parse_artifact(root, root / "docs/impl-guides/quote.md")

            self.assertEqual(artifact.verifications, {})
            self.assertEqual(artifact.handoff, {})
            self.assertEqual(
                GUARD._visible_lines(CONTAINER_BOUND_FENCE),
                ["# Container-bound quote", "", "- Write your outcomes like this:", ""],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_unclosed_fence_swallows_the_rest_at_every_token_count(self) -> None:
        """`IV-02`/`IV-04`/`IV-05`: token count is not a coordinate CommonMark has.

        The deleted rule made an *unclosed* multi-token opener resolve to prose
        while an unclosed single-token one swallowed the document — the same
        situation, opposite outcomes, decided by counting words in the info
        string. The multi-token side is the one that let a quoted
        `## Card verification` table close a real card in silence, because the
        `## Handoff` above the fence survived and kept the artifact active.

        So what is asserted is the symmetry itself, over the token counts that
        used to disagree and both marker characters: every admissible info
        string opens, and everything after an unclosed opener is quoted. The
        `## Handoff` line above the opener is the positive control — it stays
        live, which is what proves the empty tail is the fence rule working
        rather than the whole document failing to parse.
        """
        for info in ("", "markdown", "markdown example", 'js title="x"', "diff --git"):
            for marker in ("```", "~~~"):
                with self.subTest(info=info, marker=marker):
                    self.assertEqual(
                        visible(
                            "## Handoff",
                            f"{marker}{info}",
                            "## Card verification",
                            "| `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
                        ),
                        ["## Handoff"],
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_multi_token_info_string_opens_a_fence(self) -> None:
        """v12 CR-01: an ordinary CommonMark fence must quote its contents.

        `at most one \\S* info token` rejected the opener outright, so every
        line of the block — a `## Card verification` table included — was handed
        to the parser as live lifecycle state. The three shapes are the ones the
        finding measured, plus the tilde spelling of each, because the marker
        character has been the axis a previous cycle forgot twice.
        """
        for info in ("markdown example", 'js title="x"', "diff --git"):
            for marker in ("```", "~~~"):
                with self.subTest(info=info, marker=marker):
                    self.assertEqual(
                        visible(
                            f"{marker}{info}",
                            "## Card verification",
                            "| `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
                            marker,
                        ),
                        [],
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_card_verification_in_a_multi_token_fence_closes_nothing(self) -> None:
        """The same rule at artifact level, with its positive control.

        The control is what stops this from being a fixture merely *shaped* like
        the failure: the identical table without the two marker lines does
        register a verification, so the empty result above is the fence rule
        working rather than the table never parsing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/impl-guides/control.md", UNFENCED_VERIFICATION)
            control = GUARD.parse_artifact(root, root / "docs/impl-guides/control.md")

            self.assertEqual(
                control.verifications,
                {"docs/impl-guides/guide.md#IMPL-01": "verified"},
            )

        for info in ("markdown example", 'js title="x"', "diff --git"):
            for marker in ("```", "~~~"):
                with (
                    self.subTest(info=info, marker=marker),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    self.write(
                        root,
                        "docs/impl-guides/quote.md",
                        MULTI_TOKEN_FENCE.format(marker=marker, info=info),
                    )

                    artifact = GUARD.parse_artifact(
                        root, root / "docs/impl-guides/quote.md"
                    )

                    self.assertEqual(artifact.verifications, {})
                    self.assertTrue(artifact.active)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_no_fence_parsing_code_of_this_repository_survives(self) -> None:
        """The card's whole value, stated as an assertion rather than a claim.

        Seven findings across four cycles, each closing one rule of ours by
        writing a better rule of ours. What ends the class is that there is no
        rule of ours left: the guard asks an implementation of CommonMark and
        keeps no scanner beside it, because two parsing paths would be two
        behaviours and an eighth finding waiting.

        Names are the cheapest durable check on that. Each of these was a piece
        of the retired scanner, and a reinstated one would show up here before
        it showed up in a payload.

        `IV-15`: the tuple used to be written out here, so emptying it left
        this half green with zero subjects. It is now asserted against the set
        the retirement commit actually removed from the module namespace,
        derived by diffing that commit's parent against the working tree — both
        directions, so trimming a name fails and a name recorded without ever
        having been retired fails too. Reinstating one fails twice over: it
        leaves the derived set as well as answering `hasattr`.
        """
        retired = names_retired_at(SCANNER_RETIREMENT_COMMIT)

        self.assertEqual(
            retired,
            set(RETIRED_SYMBOLS),
            "the recorded retirement no longer matches the commit's own diff",
        )
        self.assertGreaterEqual(
            len(retired),
            7,
            "the retirement diff yielded almost nothing; the derivation stopped "
            "matching rather than the scanner coming back",
        )
        for name in RETIRED_SYMBOLS:
            with self.subTest(symbol=name):
                self.assertFalse(hasattr(GUARD, name), f"{name} is back")

        source = (ROOT / "references" / "finding_guard.py").read_text(encoding="utf-8")
        calls = {
            node.func.attr
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }

        # Prose may still discuss the retired line model; a call is the defect.
        self.assertNotIn("splitlines", calls)
        # The retired marker pattern, in the one spelling it has ever had.
        self.assertEqual(source.count("`{3,}"), 0)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_missing_parser_fails_loud_once_and_never_falls_back(self) -> None:
        """`markdown-it-py` is a runtime dependency, and its absence is an error.

        A fallback scanner would be the defect this dependency exists to end,
        so there is none — which makes the import failure the only remaining
        behaviour, and it has to be a message an operator can act on rather
        than a traceback. The stub shadows the real package on `PYTHONPATH`, so
        the assertion holds on a machine that has the package installed.
        """
        with tempfile.TemporaryDirectory() as directory:
            blocker = Path(directory)
            (blocker / "markdown_it.py").write_text(
                "raise ImportError('blocked by the test')\n", encoding="utf-8"
            )
            environment = dict(os.environ, PYTHONPATH=str(blocker))

            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "references" / "finding_guard.py"),
                    "check",
                    "--root",
                    str(blocker),
                ],
                check=False,
                capture_output=True,
                text=True,
                env=environment,
            )

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("markdown-it-py is required", result.stderr)
            self.assertIn("pip install markdown-it-py", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(result.stdout, "")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_line_model_is_commonmarks_and_not_pythons(self) -> None:
        """`IV-05`: a character no reader is shown must not create identity.

        `str.splitlines()` breaks on eight characters CommonMark does not
        recognise, so one rendered line became several lines here and a
        `## Card verification` heading with a `verified` row could be embedded
        inside a sentence a reviewer reads as prose. The fixture's entire
        visible body disclaims any verification.

        The control is the same document with the separators replaced by real
        newlines: the row then registers, which is what proves the empty result
        is the line model rather than a table that never parses. The final
        assertion is the whole class, not the one character that was reported.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/impl-guides/hidden.md", LINE_SEPARATOR_VERIFICATION)

            hidden = GUARD.parse_artifact(root, root / "docs/impl-guides/hidden.md")

            self.assertEqual(hidden.verifications, {})
            self.assertTrue(hidden.active)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/impl-guides/control.md",
                LINE_SEPARATOR_VERIFICATION.replace(" ", "\n"),
            )

            control = GUARD.parse_artifact(root, root / "docs/impl-guides/control.md")

            self.assertEqual(
                control.verifications,
                {"docs/impl-guides/guide.md#IMPL-01": "verified"},
            )

        for separator in SPLITLINES_ONLY_BREAKS:
            with self.subTest(separator=separator):
                sentence = f"prose{separator}## Handoff{separator}more prose"

                self.assertEqual(len(sentence.splitlines()), 3)
                self.assertEqual(GUARD._read_markdown(sentence)[0], [sentence])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_helper_reads_the_same_document_as_the_production_path(self) -> None:
        """`IV-01`: `_visible_lines` was the second line model, and it was reachable.

        The payload is the finding's own. A fence opens at column 0 and what
        would be its closer sits behind one of the eight breaks CommonMark does
        not recognise, so to the parser that whole line is content: the fence
        never closes, it swallows the rest of the document, and nothing below
        it is visible. `str.splitlines()` breaks on the separator and discards
        it, so rejoining with `"\\n"` did not re-read the caller's split — it
        substituted a real newline, the closer appeared out of nowhere, and the
        `## Handoff` below went live with its field.

        Three legs per character. The first is the helper, the second is the
        production path an artifact actually takes, and the third is the
        retired entry point reconstructed here rather than in the module: it
        disagrees on all eight, which is what stops this from being a fixture
        merely shaped like the failure.
        """
        for separator in SPLITLINES_ONLY_BREAKS:
            with (
                self.subTest(separator=separator),
                tempfile.TemporaryDirectory() as directory,
            ):
                document = (
                    f"```\n## Card verification{separator}```\n"
                    "## Handoff\n- Source: `docs/audits/review.md`"
                )
                root = Path(directory)
                self.write(root, "docs/impl-guides/hidden.md", document)

                artifact = GUARD.parse_artifact(
                    root, root / "docs/impl-guides/hidden.md"
                )

                self.assertEqual(GUARD._visible_lines(document), [])
                self.assertEqual(artifact.handoff, {})
                self.assertEqual(
                    GUARD._visible_lines("\n".join(document.splitlines())),
                    ["## Handoff", "- Source: `docs/audits/review.md`"],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_committed_corpus_carries_the_line_model_defect(self) -> None:
        """The class is not hypothetical here: one tracked guide already holds it.

        A committed implementation guide carries a U+2028 and a U+2029 inside a
        backtick span in one bullet. `str.splitlines()` reads that bullet as
        three lines and the parser reads it as one, which is the difference the
        change removes. Nothing identity-bearing sits in those fragments, so the
        graph does not move — but the payload's *shape* is already in the
        repository, which is why this is a gate rather than a paragraph.
        """
        carrier = (
            ROOT
            / "docs/impl-guides"
            / "code-review-report-v11-impl-guide-20260804-1951.md"
        )
        if not carrier.exists():  # pragma: no cover - the artifact is immutable
            self.skipTest("the measured carrier is not in this checkout")
        text = carrier.read_text(encoding="utf-8")

        self.assertIn(" ", text)
        self.assertEqual(len(text.splitlines()) - len(GUARD._read_markdown(text)[0]), 2)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_tracked_artifact_agrees_with_the_rendered_document(self) -> None:
        """The corpus differential the DoD asks for, taken by a second path.

        Comparing `_read_markdown` against `_read_markdown` would be vacuous, so
        the oracle is the *rendered* document: for every lifecycle heading text,
        the number of occurrences the guard reads as live must equal the number
        of `<h2>` elements markdown-it emits for it. Counting rather than
        set-membership is load-bearing — `references/review-lifecycle.md` writes
        `## Finding decisions` both live and quoted, so a set comparison would
        call the quoted one a defect.

        **Green control over this corpus**, and deliberately so: none of the
        payloads is committed here — that is why they shipped — so the retired
        scanner passes this sweep too. What it demonstrates is the premise the
        whole round rests on: switching the parser moved no lifecycle heading
        in 450 files. The teeth are in
        `test_every_recorded_payload_agrees_with_the_renderer`, which runs the
        same oracle over the shapes the corpus does not contain, and in
        `test_no_line_a_reader_is_shown_is_quoted`, which is the line-level
        sweep this heading comparison is a narrow slice of.

        Both halves of the sweep are asserted non-empty, because a predicate
        that found no subjects would satisfy every comparison with nothing —
        and `IV-08`: the files this comparison *skips* are now counted and
        floored rather than passed over silently, because a heading predicate
        that quietly stopped matching would shrink the subject set toward zero
        while every remaining comparison still held.
        """
        renderer = MarkdownIt(GUARD.PRESET)
        heading = re.compile(r"<h2>(.*?)</h2>", re.DOTALL)
        corpus = tracked_markdown_reads()
        if sweeping_the_whole_corpus():
            self.assertGreater(
                len(corpus), 400, "the corpus sweep found almost nothing"
            )

        live = quoted_count = 0
        compared: list[str] = []
        for relative, text, lines, quoted in corpus:
            titles = [
                line.removeprefix("## ")
                for line in lines
                if GUARD._is_lifecycle_heading(line)
            ]
            if not titles:
                continue
            compared.append(relative)
            rendered = Counter(
                match.group(1).strip()
                for match in heading.finditer(renderer.render(text))
            )
            shown = Counter(
                line.removeprefix("## ")
                for index, line in enumerate(lines)
                if GUARD._is_lifecycle_heading(line) and index not in quoted
            )
            live += sum(shown.values())
            quoted_count += len(titles) - sum(shown.values())
            for title in set(titles):
                self.assertEqual(
                    shown[title],
                    rendered[title],
                    f"{relative}: '## {title}' is live {shown[title]}x here and "
                    f"rendered {rendered[title]}x",
                )

        # The floors are a property of the *reader* over a whole corpus, not of the
        # staged artifact: over a one-file subject each is either trivially
        # satisfiable or trivially false, which is the defanging CLAUDE.md already
        # records. They are asserted in the gate that has a corpus and skipped in the
        # one that does not; the whole-tree gate runs this sweep whole on every push,
        # so no floor is ever lost.
        if sweeping_the_whole_corpus():
            self.assertGreater(live, 100, "the sweep saw no live lifecycle heading")
            self.assertGreater(quoted_count, 10, "the sweep saw no quoted one")
            self.assertGreaterEqual(
                len(compared),
                200,
                f"only {len(compared)} of {len(corpus)} tracked files carried a "
                "lifecycle heading to compare; the predicate narrowed",
            )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_line_a_reader_is_shown_is_quoted(self) -> None:
        """`IV-08`: the visible-line set, over every tracked file rather than 203.

        The heading comparison above reaches only the files that carry one of
        six heading texts and reads nothing else in them, so a table row that
        crossed the quoted boundary was invisible to it. This is the same
        question asked of every line: an `inline` token is text CommonMark
        parsed **as Markdown** and hands to a reader, and no such line may be
        in the quoted set.

        That is the half `QUOTED_BLOCKS` cannot be checked against by a
        renderer differential, which only sees a type *missing* from the set.
        A type wrongly *in* it swallows live content, and this fails on it:
        measured, adding `paragraph_open` reddens 58,346 lines and
        `blockquote_open` 90, while `fence`, `code_block` and `html_block`
        redden none of the 68,143 lines the sweep reads across all 450 files.

        The floors are what stop it from narrowing into a green shrug — a
        `_read_markdown` that returned an empty quoted map, or a parse that
        produced no inline tokens, would satisfy the assertion with nothing.
        """
        renderer = MarkdownIt(GUARD.PRESET)
        corpus = tracked_markdown_reads()
        if sweeping_the_whole_corpus():
            self.assertGreater(
                len(corpus), 400, "the corpus sweep found almost nothing"
            )

        shown_lines = quoted_lines = 0
        for relative, text, lines, quoted in corpus:
            quoted_lines += len(quoted)
            for token in renderer.parse(text):
                if token.type != "inline" or token.map is None:
                    continue
                for index in range(*token.map):
                    shown_lines += 1
                    self.assertNotIn(
                        index,
                        quoted,
                        f"{relative}:{index + 1} is quoted here and parsed as "
                        f"Markdown by the renderer: {lines[index]!r}",
                    )

        if sweeping_the_whole_corpus():
            self.assertGreater(
                shown_lines, 50_000, "the sweep read almost no live line"
            )
            self.assertGreater(
                quoted_lines, 1_000, "the sweep saw almost no quoted line"
            )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_quoted_range_overlaps_or_runs_past_the_document(self) -> None:
        """`IV-17`: the two defensive expressions in `_read_markdown`, measured.

        `quoted.setdefault(index, start)` and `min(end, len(lines))` encode
        "the outermost block wins" and "a map cannot run past the last line".
        Changing either reddens nothing, and the honest reason is that neither
        has a reachable input: CommonMark gives `fence`, `code_block` and
        `html_block` no children, so none can contain another, and the maps the
        parser assigns them are within the document. That is a property of the
        parse rather than a claim, so it is measured here over the whole corpus
        instead of being asserted in prose — and if a preset or a block type
        ever did nest two quoted ranges, this is what would say so, at which
        point the two expressions acquire a subject.

        Measured at this commit: 263 quoted blocks over 450 tracked files,
        covering 3,645 lines, with no overlap and no map past a document's end.
        """
        corpus = tracked_markdown_reads()
        if sweeping_the_whole_corpus():
            self.assertGreater(
                len(corpus), 400, "the corpus sweep found almost nothing"
            )

        ranges = 0
        for relative, text, lines, _quoted in corpus:
            state = GUARD.StateCore(text, GUARD._COMMONMARK, {})
            GUARD._COMMONMARK.core.process(state)
            seen: set[int] = set()
            for token in state.tokens:
                if token.type not in GUARD.QUOTED_BLOCKS or token.map is None:
                    continue
                start, end = token.map
                ranges += 1
                self.assertLessEqual(
                    end, len(lines), f"{relative}: a quoted map runs past the document"
                )
                block = set(range(start, end))
                self.assertEqual(
                    block & seen,
                    set(),
                    f"{relative}: two quoted ranges overlap at "
                    f"{sorted(block & seen)}; the outermost-wins rule now has a "
                    "subject and needs a fixture of its own",
                )
                seen |= block

        if sweeping_the_whole_corpus():
            self.assertGreater(ranges, 200, "the sweep found almost no quoted block")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_recorded_payload_agrees_with_the_renderer(self) -> None:
        """The same oracle over the shapes the corpus does not contain.

        The corpus sweep above is green under the retired scanner too — this
        repository commits none of the payloads, which is exactly why they
        shipped. So the payloads are asserted directly: for each, the
        `## Card verification` heading is quoted here if and only if the
        renderer emits an `<h2>` for it, and the expected answer is recorded
        beside the shape it came from.

        `IV-05`: the record used to be a hand-written dict with nothing to
        compare it against, so replacing the literal with `{}` left this
        `Ran 1 test / OK` — the vacuous-guard shape, on the one assertion the
        round designated as carrying the teeth. Its docstring also said seven
        where the dict held eight, which is what a number written by hand does.
        Now the payloads name their fixture and the text is built **from** that
        name, and the covered set is compared with `quoting_fixtures()` both
        ways: emptying the dict fails, dropping an entry fails, and adding a
        quoting fixture without recording what the renderer does with it fails.
        """
        renderer = MarkdownIt(GUARD.PRESET)
        payloads = {
            "IV-01 container-bound closer": ("CONTAINER_BOUND_FENCE", {}, False),
            "IV-07 four-column marker, dedented rows": (
                "DEDENTED_INDENTED_FENCE",
                {"pad": "    ", "marker": "```"},
                True,
            ),
            "IV-07 three-column marker, dedented rows": (
                "DEDENTED_INDENTED_FENCE",
                {"pad": "   ", "marker": "```"},
                False,
            ),
            "CR-01 six-column block": (
                "INDENTED_FENCE",
                {"pad": " " * 6, "marker": "```"},
                False,
            ),
            "CR-01 tab-indented block": (
                "TAB_FENCE",
                {"pad": "\t", "marker": "```"},
                False,
            ),
            "CR-01 column-zero fence over an indented marker": (
                "COLUMN_ZERO_FENCE_WITH_INNER_MARKER",
                {"pad": "    ", "marker": "```"},
                False,
            ),
            "v12 CR-01 multi-token info string": (
                "MULTI_TOKEN_FENCE",
                {"marker": "```", "info": "markdown example"},
                False,
            ),
            "column-zero fence, plain info string": ("QUOTED_VERIFICATION", {}, False),
            "v12 IV-02 HTML comment": (
                "HTML_BLOCK_QUOTE",
                {"open": "<!--", "close": "-->"},
                False,
            ),
            "list-item template, body indented": ("LIST_ITEM_FENCE", {}, False),
            "list-item template, body dedented": (
                "LIST_ITEM_FENCE_DEDENTED",
                {},
                True,
            ),
        }
        fixtures = quoting_fixtures()

        self.assertEqual(
            {fixture for fixture, _, _ in payloads.values()},
            fixtures,
            "the recorded payloads and this module's quoting fixtures have "
            "diverged; every such fixture needs a recorded renderer outcome",
        )
        self.assertGreaterEqual(
            len(fixtures),
            10,
            "the quoting-fixture predicate found almost nothing; it stopped "
            "matching rather than the fixtures disappearing",
        )

        for name, (fixture, arguments, expected_live) in payloads.items():
            with self.subTest(payload=name):
                source = globals()[fixture]
                text = source.format(**arguments) if arguments else source
                rendered_live = "<h2>Card verification</h2>" in renderer.render(text)
                # Stripped, not exact: several payloads indent the heading with
                # its block, and an exact-string membership test would answer
                # "not live" for those whatever the quoting rule decided.
                guard_live = any(
                    line.strip() == "## Card verification"
                    for line in GUARD._drop_quoted(*GUARD._read_markdown(text))
                )

                self.assertEqual(rendered_live, expected_live, "the record is stale")
                self.assertEqual(guard_live, rendered_live)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_lifecycle_table_inside_an_html_block_closes_nothing(self) -> None:
        """`IV-02`: the third block type whose contents CommonMark does not parse.

        `QUOTED_BLOCKS` used to hold two names under a comment calling them
        "the two block types CommonMark shows a reader as code". An HTML
        comment renders invisibly and `<pre`, `<script`, `<style`, `<textarea`
        render preformatted, and all five are one `html_block` — so a
        `## Card verification` table inside any of them was visible to the
        guard while the renderer emitted no `<h2>` at all, and closed a real
        card from text no reader is ever shown. The corpus already carries 25
        comment blocks, so the shape is native rather than hypothetical.

        The oracle is the renderer, per case, and the control is built from the
        **same template** with both delimiters replaced by the empty string:
        byte-identical rows with no HTML around them do register a
        verification, so the empty results are the block type working rather
        than a table that never parses. The Handoff below each block is the
        second control — it stays live, which is what proves the block closed
        instead of swallowing the document.
        """
        renderer = MarkdownIt(GUARD.PRESET)
        control = HTML_BLOCK_QUOTE.format(open="", close="")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/impl-guides/control.md", control)
            registered = GUARD.parse_artifact(
                root, root / "docs/impl-guides/control.md"
            )

        self.assertEqual(
            registered.verifications,
            {"docs/impl-guides/guide.md#IMPL-01": "verified"},
        )
        self.assertIn("<h2>Card verification</h2>", renderer.render(control))

        for name, (opener, closer) in HTML_BLOCK_DELIMITERS.items():
            with (
                self.subTest(html_block=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                document = HTML_BLOCK_QUOTE.format(open=opener, close=closer)
                root = Path(directory)
                self.write(root, "docs/impl-guides/quote.md", document)

                artifact = GUARD.parse_artifact(
                    root, root / "docs/impl-guides/quote.md"
                )

                self.assertNotIn(
                    "<h2>Card verification</h2>", renderer.render(document)
                )
                self.assertEqual(artifact.verifications, {})
                self.assertTrue(artifact.active)
                self.assertNotIn(
                    "## Card verification",
                    [line.strip() for line in GUARD._visible_lines(document)],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_parser_is_configured_as_the_commonmark_preset(self) -> None:
        """`IV-07`: the preset every rule in this module rests on, pinned.

        Changing `MarkdownIt("commonmark")` to `MarkdownIt()` reddened nothing,
        and it still does not — the two are the *same parser*, `commonmark`
        being the library's own default, so a guard that failed there would be
        reporting a spelling. What must fail is a different parser, and the
        three other presets the library ships are the subjects that prove this
        assertion can: `zero` disables nearly every rule, `gfm-like` adds table
        and strikethrough, `js-default` turns on linkify and typographer. Any
        of them would silently change what a block *is*, which is the one thing
        the whole round rests on.

        The configuration is compared rather than the name: options plus the
        active core, block and inline rule lists. Reading the name alone would
        pass a parser someone reconfigured after construction.
        """
        configured = parser_configuration(GUARD._COMMONMARK)

        self.assertEqual(GUARD.PRESET, "commonmark")
        self.assertEqual(configured, parser_configuration(MarkdownIt("commonmark")))
        self.assertEqual(configured, parser_configuration(MarkdownIt()))
        for preset in ("zero", "js-default", "gfm-like"):
            with self.subTest(preset=preset):
                self.assertNotEqual(
                    configured,
                    parser_configuration(MarkdownIt(preset)),
                    f"{preset} is indistinguishable from the guard's parser; this "
                    "assertion has stopped comparing anything",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_readers_parser_is_the_preset_without_the_inline_core_rule(
        self,
    ) -> None:
        """`CR-08`: the whole of what `_BLOCK_ONLY` differs from the preset by.

        The assertion above pins the instance `_read_markdown` no longer reads
        through, so by itself it would now leave the reader free to run under
        any parser at all. This one pins the reader's instance against the same
        library preset and names the entire difference: one core rule, off.

        The **inline ruler** is compared as well, and that is the half worth
        stating. `inline` is the core rule that hands each `inline` token to
        the inline ruler; emptying that ruler instead would leave a parser
        still walking every token and still running the tokenizer over its
        content, one character at a time with no rule left to consume any of
        it — slower than the preset rather than faster. Turning off the core
        rule skips the walk, and skips nothing the block pass decided.
        """
        preset = parser_configuration(MarkdownIt(GUARD.PRESET))
        options, core, block, inline = parser_configuration(GUARD._BLOCK_ONLY)

        self.assertIn(
            "inline",
            preset[1],
            "the preset no longer runs an `inline` core rule; the reader's "
            "parser is now subtracting something that was never there",
        )
        self.assertEqual(options, preset[0])
        self.assertEqual(core, tuple(rule for rule in preset[1] if rule != "inline"))
        self.assertEqual(block, preset[2])
        self.assertEqual(inline, preset[3])

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_both_parsers_read_every_tracked_document_identically(self) -> None:
        """`CR-08`: the sweep that makes the disabled rule safe, not plausible.

        `_read_markdown` returns a line array and a quoted map, and the claim
        the reader's parser rests on is that neither depends on the core rule
        it stops running. That is measured rather than argued: every tracked
        `*.md` is read twice **through the shipped function** — once as it
        stands, once with the module constant swapped for the full-preset
        instance — and both halves of both results are compared.

        Patching the constant rather than restating the derivation here is what
        keeps this an assertion about the two parsers. A copy of `_read_markdown`
        living in this file would drift from the one that ships, and the sweep
        would quietly become a comparison of the copy against itself.

        The floors stop it passing on nothing: a corpus that stopped resolving,
        a reader that returned empty results, or a corpus with no quoted line in
        it would each satisfy every comparison without measuring the difference.
        The swap itself is measured for the same reason — a `_read_markdown`
        that went back to reading through `_COMMONMARK` would make every
        comparison below a parser against itself, and pass in silence.
        """
        self.assertIn(
            "inline",
            GUARD._COMMONMARK.core.ruler.get_active_rules(),
            "the two instances no longer differ; this sweep compares a parser "
            "with itself",
        )
        self.assertNotIn("inline", GUARD._BLOCK_ONLY.core.ruler.get_active_rules())
        with (
            patch.object(GUARD, "_BLOCK_ONLY", object()),
            self.assertRaises(
                AttributeError,
                msg="`_read_markdown` no longer reads through `_BLOCK_ONLY`, so "
                "swapping that constant below measures nothing",
            ),
        ):
            GUARD._read_markdown(SOURCE)

        # The shared corpus serves the `_BLOCK_ONLY` half only. The full-preset
        # half below is computed inside the patch, per document, and must stay
        # that way: served from a text-keyed cache it would return the
        # unpatched result and this sweep would compare a parser with itself.
        corpus = tracked_markdown_reads()
        if sweeping_the_whole_corpus():
            self.assertGreater(
                len(corpus), 400, "the corpus sweep found almost nothing"
            )

        read_lines = quoted_lines = 0
        for relative, text, lines, quoted in corpus:
            with patch.object(GUARD, "_BLOCK_ONLY", GUARD._COMMONMARK):
                full_lines, full_quoted = GUARD._read_markdown(text)
            read_lines += len(lines)
            quoted_lines += len(quoted)

            self.assertEqual(lines, full_lines, f"{relative}: the line arrays differ")
            self.assertEqual(quoted, full_quoted, f"{relative}: the quoted maps differ")

        if sweeping_the_whole_corpus():
            self.assertGreater(read_lines, 50_000, "the sweep read almost no line")
            self.assertGreater(
                quoted_lines, 1_000, "the sweep saw almost no quoted line"
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reader_visible_masking_preserves_every_source_line(self) -> None:
        """Inline comments and strikes disappear without moving later lines.

        The two spans cross real newlines on purpose. Replacing either match
        with one space would collapse five parser-owned source lines to three,
        making every later location point at the wrong row. The final line is
        the positive control: ordinary visible content survives byte-for-byte.
        """
        document = (
            "alpha <!-- hidden\n"
            "continued --> omega\n"
            "next ~~struck\n"
            "continued~~ tail\n"
            "last"
        )

        source, visible, quoted = GUARD._reader_visible(document)

        self.assertEqual(len(source), 5)
        self.assertEqual(len(visible), len(source))
        self.assertEqual(quoted, {})
        self.assertEqual(
            visible,
            [
                "alpha            ",
                "              omega",
                "next         ",
                "            tail",
                "last",
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_tilde_fence_literals_do_not_mask_a_card_between_them(self) -> None:
        """Two inline `~~~` examples cannot become document-wide strike marks.

        This is the minimal shape of the committed v11 guide: prose discusses
        a tilde fence in an inline code span, a lifecycle card follows, and a
        later test scenario names the same fence literal. Treating the first
        two tildes of each literal as `~~` used to erase the card between them.
        The final struck text is the positive control for real masking.
        """
        document = """# Guide

The earlier repair covers a `~~~` fence and list items.

### IMPL-1: Keep this live card

**Source:** `docs/audits/review.md#CR-01`

#### Test scenarios

Exercise both ``` and `~~~` markers. ~~This sentence is withdrawn.~~

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`
- State: `planned`
- Evidence: `test:tilde-literal`
- Next: `start implementation`
"""

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/impl-guides/guide.md"
            self.write(root, "docs/impl-guides/guide.md", document)

            artifact = GUARD.parse_artifact(root, path)
            _source, visible, _quoted = GUARD._reader_visible(document)

        self.assertEqual(
            [card.key for card in artifact.cards],
            ["docs/impl-guides/guide.md#IMPL-1"],
        )
        self.assertEqual(artifact.cards[0].sources, ("docs/audits/review.md#CR-01",))
        self.assertIn("### IMPL-1: Keep this live card", visible)
        scenario = next(line for line in visible if line.startswith("Exercise both"))
        self.assertIn("`~~~`", scenario)
        self.assertNotIn("withdrawn", scenario)
        self.assertNotIn("~~This", scenario)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_wholly_indented_report_emits_nothing_and_is_not_refused(self) -> None:
        """The boundary the second block type puts on the swallowed-report rule.

        A body indented four columns throughout is one code block, so the
        document emits nothing — and it is *not* refused, because the refusal
        keys on a difference and there is none: `    ## Findings` is not a
        lifecycle heading in the raw text either, this module's headings being
        column-anchored. That is the same structural fact that lets the refusal
        message name a fence unconditionally.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/indented.md", INDENTED_CODE_BLOCK_REPORT)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.findings, set())
            self.assertFalse(analysis.artifacts[0].active)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_fence_inside_a_blockquote_quotes_its_contents(self) -> None:
        """A container the line scan could not see at all.

        `> ` before the marker meant no match, so a `## Card verification`
        table quoted inside a blockquote parsed as live rows. The parser reads
        the fence inside its container and reports absolute document lines, so
        the block is quoted and the live `## Handoff` after it is not.
        """
        block = [
            "> ```markdown",
            "> ## Card verification",
            "> | `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
            "> ```",
            "",
            "## Handoff",
        ]

        self.assertEqual(visible(*block), ["", "## Handoff"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_backtick_in_a_backtick_fence_info_string_opens_nothing(self) -> None:
        """The one wrapped-prose shape this repository actually commits.

        Measured over every tracked `*.md`: 286 empty-info candidates, 176
        one-token ones, and exactly one multi-token line — a wrapped sentence
        beginning with four backticks and quoting a fence inline. CommonMark
        forbids a backtick inside a backtick fence's info string, so that shape
        is refused by the spec rather than by a token count, and it is refused
        here even when a matching closer follows. A tilde fence is exempt,
        because there the same characters are legal info-string content and
        refusing them would leave a real quotation live.
        """
        prose = (
            "```` ```markdown ```` fence (with complete Handoff) passes `check` "
            "and silently closes the real"
        )
        lines = [prose, "## Card verification", "````"]

        self.assertEqual(visible(*lines)[:2], lines[:2])

        self.assertEqual(
            visible("~~~text with a `span` in it", "## Handoff", "~~~"),
            [],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_report_a_fence_swallowed_is_refused_by_name(self) -> None:
        """`IV-06`/`IV-13`: the loss is correct; the silence was not.

        Both fixtures are documents a renderer shows as a heading followed by
        one enormous code block — genuinely malformed Markdown, and parsing
        them that way is what CommonMark says. What must not happen is the
        clean zero: before this rule the artifact simply went inactive, `CR-77`
        never entered the graph and `check` exited 0, so the author of a report
        that lost every row it wrote saw a green run.

        The assertions are the difference the rule keys on — raw text carrying
        `## Findings`, parsed text carrying nothing — plus the two things that
        make the error actionable in one read: the file and the line number of
        the opener that ate it.
        """
        for name, fixture, line_number, heading in (
            ("column 0", WRAPPED_PROSE_BACKTICK, 4, "## Findings"),
            (
                "a container-bound closer",
                CONTAINER_BOUND_FENCE,
                7,
                "## Card verification",
            ),
        ):
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write(root, "docs/audits/prose.md", fixture)

                analysis = GUARD.analyze(root)

                self.assertEqual(analysis.findings, set())
                self.assertFalse(analysis.artifacts[0].active)
                self.assertEqual(len(analysis.errors), 1, analysis.errors)
                error = analysis.errors[0]
                self.assertTrue(error.startswith("docs/audits/prose.md: "), error)
                self.assertIn("lifecycle content is quoted, not live", error)
                self.assertIn(heading, error)
                self.assertIn(f"opened on line {line_number}", error)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_swallowed_report_refusal_fails_the_run(self) -> None:
        """The refusal has to reach the exit code, not just the error list.

        `analyze` reports `artifact.errors` only for an artifact that is active
        or carries a Handoff, and a swallowed report is neither — so the one
        channel that would have carried this message is the channel the silence
        suppresses. The CLI assertion is what proves it took the other one.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/prose.md", WRAPPED_PROSE_BACKTICK)

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("lifecycle content is quoted, not live", result.stderr)
            self.assertIn("docs/audits/prose.md", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_document_with_no_lifecycle_heading_is_not_refused(self) -> None:
        """The rule keys on the difference, never on absence.

        A file under `docs/` that is not a report — notes, a README, prose that
        happens to hold a fence — has no lifecycle heading in its raw text
        either, so there is no difference to refuse and it stays silent. This is
        the half that stops the check from being a ban on fenced code.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/impl-guides/notes.md",
                "# Notes\n\n``` and then an unclosed fence eats the rest\n\nsome prose\n",
            )

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_deliberately_quoted_example_beside_live_content_is_not_refused(
        self,
    ) -> None:
        """The shape every documented template actually has.

        A report quoting a `## Card verification` table inside a fence to show
        an author what to write is not a swallowed report: its own real
        lifecycle headings sit outside the fence. The rule sees one surviving
        heading and stays quiet, which is why `check` over this repository —
        whose corpus is full of such quotations — is unaffected.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/impl-guides/quote.md",
                MULTI_TOKEN_FENCE.format(marker="```", info="markdown example"),
            )

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertTrue(analysis.artifacts[0].active)
            self.assertEqual(analysis.artifacts[0].verifications, {})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_partly_swallowed_report_is_refused_and_names_the_loss(self) -> None:
        """`IV-03`/`IV-04`: one live heading was never evidence the report survived.

        The shipped rule returned silence the moment ONE lifecycle heading sat
        outside the fence, so all four of these passed with `errors == []`.

        Each row names what the old rule saw and what it cost. `EFFECTS_SWALLOWED`
        is the one the docstring's retired carve-out declared safe by name: the
        artifact stays ACTIVE with a complete Handoff, `check` output was
        byte-identical to a healthy control, and the whole `## Expected effects`
        table — the falsifiable half of the report — was gone.
        `HANDOFF_SWALLOWED` keeps live findings rows and loses the Handoff, so
        the artifact is inactive and its critical never enters the graph.
        `SECTION_BODY_SWALLOWED` is `IV-04`'s own fixture: the heading survives
        on the line above a bare fence and nothing under it does.
        `TABLE_ONLY_SWALLOWED` is the row that separates the two new arms —
        nothing quoted here is a lifecycle heading, so only the content-keyed
        arm can see it, and a revert probe proved that without this row the
        content-keyed arm ships inert.
        """
        for name, fixture, line_number, named, active in (
            ("effects only", EFFECTS_SWALLOWED, 15, "## Expected effects", True),
            ("handoff only", HANDOFF_SWALLOWED, 8, "## Handoff", False),
            ("section body", SECTION_BODY_SWALLOWED, 5, "## Findings", False),
            ("table only", TABLE_ONLY_SWALLOWED, 5, "## Findings", False),
        ):
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write(root, "docs/audits/prose.md", fixture)

                analysis = GUARD.analyze(root)

                self.assertEqual(len(analysis.errors), 1, analysis.errors)
                error = analysis.errors[0]
                self.assertTrue(error.startswith("docs/audits/prose.md: "), error)
                self.assertIn("lifecycle content is quoted, not live", error)
                self.assertIn(named, error)
                self.assertIn(f"opened on line {line_number}", error)
                # The state the refusal exists to describe, asserted rather than
                # assumed: two of the three are inactive, and the first is not —
                # which is exactly why `artifact.errors` could not carry it and
                # why `analyze` suppressing that list for an inactive artifact is
                # not the whole story either.
                self.assertEqual(analysis.artifacts[0].active, active)
                self.assertEqual(analysis.artifacts[0].effects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_partial_swallow_refusal_also_fails_the_run(self) -> None:
        """The second and third arms take the same unconditional channel as the first.

        `EFFECTS_SWALLOWED` is the case that makes this assertion load-bearing
        rather than a copy of the whole-swallow one: that artifact is ACTIVE and
        carries a complete Handoff, so `artifact.errors` would have been reported
        for it — and would still have been the wrong channel, because the same
        message on the inactive `HANDOFF_SWALLOWED` beside it would vanish. One
        channel for all three arms is what makes the exit code trustworthy for
        every shape.
        """
        for name, fixture in (
            ("effects only", EFFECTS_SWALLOWED),
            ("handoff only", HANDOFF_SWALLOWED),
            ("section body", SECTION_BODY_SWALLOWED),
            ("table only", TABLE_ONLY_SWALLOWED),
        ):
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write(root, "docs/audits/prose.md", fixture)

                result = self.run_guard(root, "check")

                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("lifecycle content is quoted, not live", result.stderr)
                self.assertIn("docs/audits/prose.md", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_template_whose_headings_are_all_live_is_not_refused(self) -> None:
        """The negative control the third arm is the exact complement of.

        Every quoted lifecycle heading here also appears live, the fence closes,
        and live content follows it. That is the shape of every documented
        template in this repository and of `references/review-lifecycle.md`,
        whose quoted `## Card results` and `## Card verification` are the one
        measured false positive of the literal heading-set difference `IV-03`'s
        recommendation named — 1 of 715 tracked `*.md`, and not a report. Keying
        the arm on the surviving tail instead is what keeps this silent.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", QUOTED_TEMPLATE_SUBSET)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertTrue(analysis.artifacts[0].active)
            self.assertEqual(analysis.artifacts[0].findings, ["CR-77"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_swallow_docstring_records_no_mitigation_the_code_lacks(self) -> None:
        """`IV-03`'s own delta: the deferral was disclosed and its reason was false.

        The retired paragraph told the next operator that a partial swallow was
        out of scope because "Such a document stays active, so its Scope
        validation and its Handoff guard both still run" — and for the
        Handoff-swallowed shape the artifact is INACTIVE, so `_validate_scope`
        never runs, while `## Expected effects` is invisible to both named
        guards by construction. Correcting the code and leaving that sentence
        standing would re-create the defect class one paragraph down, which is
        why the sentence is asserted gone rather than merely rewritten.
        """
        doc = GUARD._swallowed_lifecycle.__doc__ or ""
        for retired in (
            "Such a document stays active",
            "out of scope on purpose",
            "14 `SKILL.md`",
        ):
            self.assertNotIn(retired, doc)
        self.assertIn("15 `SKILL.md`", doc)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_tracked_lifecycle_artifact_in_this_repository_is_refused(self) -> None:
        """The corpus measurement, kept as a gate rather than a paragraph.

        A false positive here is worse than the hole the rule closes, because
        it stops the toolkit on its own artifacts. So every tracked `*.md` the
        guard can actually discover is swept, and the sweep is the assertion.

        The second half is the one that matters for the future. Run the same
        predicate over the `SKILL.md` files and **15 of them are refused** —
        they document a report template inside a fence and, being skills rather
        than reports, carry no live lifecycle heading of their own. Nothing is
        wrong with those files; what keeps them safe is that `_discover` only
        reaches `docs/audits/` and `docs/impl-guides/`. Pinning that count here
        makes the scope load-bearing instead of incidental: widen the predicate
        beyond discovered artifacts and this test says exactly what it costs.

        The count is prose here and a floor in the assertion on purpose, and the
        prose was stale by one for as long as the fifteenth skill has existed.
        The two widenings `IV-03` and `IV-04` bought add **nothing** to this set
        — measured over all 715 tracked `*.md` at `8847c12` — which is the whole
        reason they could ship: the literal heading-set difference `IV-03`'s
        recommendation named refuses `references/review-lifecycle.md`, a
        reference document and not a report, and would have reddened the
        equality below.
        """
        corpus = tracked_markdown_reads()
        if sweeping_the_whole_corpus():
            self.assertGreater(
                len(corpus), 400, "the corpus sweep found almost nothing"
            )

        refused = {
            relative: GUARD._swallowed_lifecycle(lines, quoted)
            for relative, _text, lines, quoted in corpus
        }
        discoverable = sorted(
            relative
            for relative, message in refused.items()
            if message and relative.startswith(("docs/audits/", "docs/impl-guides/"))
        )
        self.assertEqual(discoverable, [])

        skills = sorted(
            relative
            for relative, message in refused.items()
            if message and relative.endswith("SKILL.md")
        )
        # Non-vacuity. Without this, a `_swallowed_lifecycle` that returned ""
        # for everything would satisfy both assertions above with zero
        # subjects — the empty-sweep shape this repository has shipped before.
        # It is a floor over a whole corpus, so it belongs to the gate that has
        # one; the `discoverable` assertion above is the half that speaks about a
        # single staged report and it runs in both gates over both subjects.
        if sweeping_the_whole_corpus():
            self.assertGreater(len(skills), 10, "the predicate refused nothing at all")
        self.assertEqual(
            sorted(relative for relative, message in refused.items() if message),
            skills,
            "a non-SKILL.md file is newly refused; check it is not an artifact",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_info_string_of_only_whitespace_opens_a_fence(self) -> None:
        """The empty-info edge case, in both roles.

        Trailing whitespace after a marker is an empty info string, so the line
        opens exactly as a bare marker does — and closes exactly as one does,
        since the closer rule reads the same stripped info.
        """
        for pad in (" ", "   ", "\t", " \t "):
            with self.subTest(pad=pad):
                self.assertEqual(
                    visible(
                        f"```{pad}", "## Card verification", f"```{pad}", "## Handoff"
                    ),
                    ["## Handoff"],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_widening_an_info_string_never_moves_a_line_from_quoted_to_live(
        self,
    ) -> None:
        """The corpus sweep's property, reduced to an executable invariant.

        Measured over the 444 tracked `*.md` at this commit, 91,611 lines:
        the rule carrying the delimitation lookahead and the rule without it
        move **0 lines in either direction**, quoted→live or live→quoted. The
        counting rule is stated because the number is meaningless without it —
        each of a file's N lines is live or quoted under each rule, and the
        delta is the count of *positions* whose answer changed. Counting
        *values* instead (set or multiset difference over the returned line
        strings) is what made the previous round's 1,742 and an independent
        re-measurement's 1,780 both honest and both unreproducible: a document
        repeating `|---|---|` makes the total depend on how many duplicates
        land on each side of the boundary.

        Zero is evidence rather than a shrug because of the census behind it:
        the corpus holds 55 empty-info candidates, 176 one-token ones, exactly
        1 multi-token candidate — and that one carries an inline backtick, so
        CommonMark's own info-string rule refuses it under both rules — and 0
        files that end inside an unclosed fence. The two rules can only
        disagree on a *clean* multi-token candidate, of which the corpus has
        none, which is why deleting the lookahead reparses nothing that ships.

        The sweep itself is a report; this is the part of it a regression can
        fail. A file is not needed — the property is about the function.
        """
        document = [
            "# Report",
            "",
            "```markdown",
            "## Card verification",
            "| `docs/impl-guides/guide.md#IMPL-01` | verified | EXAMPLE ONLY |",
            "```",
            "",
            "## Findings",
            "| CR-01 | critical | real |",
        ]
        widened = [
            line + " example" if line == "```markdown" else line for line in document
        ]

        self.assertEqual(visible(*widened), visible(*document))
        self.assertNotIn("## Card verification", visible(*widened))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_indented_closer_must_still_match_and_be_long_enough(self) -> None:
        """The other rule the widening had to leave alone.

        A shorter run, or the other fence character, closes nothing — so a
        `~~~` line inside an indented four-backtick fence leaves the quoted
        rows quoted rather than reopening the document mid-block.
        """
        block = [
            "      ````markdown",
            "      ## Card verification",
            "      ~~~",
            "      ```",
            "      | `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
            "      ````",
            "## Handoff",
        ]

        self.assertEqual(visible(*block), ["## Handoff"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_closer_indented_past_its_opener_is_content_not_a_closer(self) -> None:
        """The closer is bound to its opener: a marker past the tolerance is content.

        Widening the opener to any indentation widened the *closer* with it,
        because one pattern served both roles. A marker indented four or more
        spaces then terminated a fence opened at column 0, so the tail of a
        document a renderer shows entirely quoted parsed as live lifecycle
        state — CR-01's own invariant failing in the opposite direction, and
        silently: the identical document was rejected before that change and
        closed a real critical finding after it. CommonMark allows a closing
        fence at most three columns of indentation, measured here from the
        opener's own column, and past that the line is literal content.

        The class is every indentation past the tolerance and both markers,
        not the one reported reproduction. The trailing column-0 marker is what
        makes the fixture bite: with the bound reverted the indented marker
        closes, the quoted row becomes visible, and the *real* closer opens a
        second fence that swallows `## Handoff` — a different visible set
        either way round.
        """
        self.assertEqual(
            visible("```markdown", "    ```", "## Card verification"),
            [],
        )

        for marker in ("```", "~~~"):
            for indent in range(4, 13):
                with self.subTest(marker=marker, indent=indent):
                    block = [
                        f"{marker}markdown",
                        "## Card verification",
                        f"{' ' * indent}{marker}",
                        "| `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
                        marker,
                        "## Handoff",
                    ]
                    self.assertEqual(visible(*block), ["## Handoff"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_tab_indented_marker_cannot_close_a_column_zero_fence(self) -> None:
        """Four columns is four columns however it is spelled.

        The bound is measured in columns, so a leading tab — four columns in
        CommonMark — is refused as a closer for a column-0 fence exactly as four
        spaces are. Reading the pad as a character count would let one
        indentation pass in its tab spelling and fail in its space spelling,
        which is the same rule reading two ways and the same silent closure
        reachable through the cheaper spelling.
        """
        for marker in ("```", "~~~"):
            for pad in ("\t", " \t", "\t\t", "\t   "):
                with self.subTest(marker=marker, pad=pad):
                    block = [
                        f"{marker}markdown",
                        f"{pad}{marker}",
                        "## Card verification",
                        marker,
                        "## Handoff",
                    ]
                    self.assertEqual(visible(*block), ["## Handoff"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_list_item_fence_closes_at_its_container_content_column(self) -> None:
        """The paired negative for `IV-01`: a legitimate list-item fence still closes.

        The closer is bounded by the *container*, so a fence opened three
        columns deep inside a list item is closed by a marker at the item's own
        content column and everything after it is live again. Without this half
        the container rule could be satisfied by never closing anything, which
        would strand every list-item fence open and swallow the rest of each
        such document.

        The sweep is over the closer's indent inside the item, and the assertion
        is the pair: the quoted table never survives, and the Handoff below the
        item always does.
        """
        for marker in ("```", "~~~"):
            for indent in (2, 3, 4, 5):
                with self.subTest(marker=marker, indent=indent):
                    block = [
                        "- Copy this:",
                        "",
                        f"  {marker}markdown",
                        "  ## Card verification",
                        "  | `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
                        f"{' ' * indent}{marker}",
                        "",
                        "## Handoff",
                    ]
                    shown = visible(*block)

                    self.assertNotIn("  ## Card verification", shown)
                    self.assertIn("## Handoff", shown)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_tab_indented_block_is_quoted_like_its_space_spelling(self) -> None:
        """Indentation is whitespace, not spaces, and a tab is four columns.

        `^ *` matched spaces only, so a tab-indented block stayed fully visible
        and a quoted `## Card verification` table indented with a tab parsed as
        live rows — byte-for-byte the CR-01 observable, at an indentation
        character the pattern did not cover. A leading tab is four columns, so
        each of these documents is one indented code block and the space
        spelling of the same width must give the same answer. Mixed pads are in
        the class because they are what real editors emit.
        """
        self.assertEqual(
            visible("\t```markdown", "\t## Card verification", "\t```"),
            [],
        )

        for marker in ("```", "~~~"):
            for pad in ("\t", "\t\t", "\t ", " \t", "  \t", "\t  ", "\t\t \t"):
                with self.subTest(marker=marker, pad=pad):
                    block = [
                        f"{pad}{marker}markdown",
                        f"{pad}## Card verification",
                        f"{pad}| `docs/impl-guides/guide.md#IMPL-01` | verified | x |",
                        f"{pad}{marker}",
                    ]
                    self.assertEqual(visible(*block), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_column_zero_quote_survives_an_indented_marker_inside_it(self) -> None:
        """The same bound end to end: a wholly quoted document closes no card.

        The control at three columns is a legal closer, so the identical rows go
        live there. That is what proves the quoted half is measuring the closer
        bound rather than the column-anchored heading regexes — the trap this
        subject has already produced twice.
        """
        for marker in ("```", "~~~"):
            for indent in (4, 5, 8, 12):
                with (
                    self.subTest(marker=marker, indent=indent),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    self.write(
                        root,
                        "docs/impl-guides/quote.md",
                        COLUMN_ZERO_FENCE_WITH_INNER_MARKER.format(
                            pad=" " * indent, marker=marker
                        ),
                    )

                    artifact = GUARD.parse_artifact(
                        root, root / "docs/impl-guides/quote.md"
                    )

                    self.assertEqual(artifact.verifications, {})
                    self.assertTrue(artifact.active)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/impl-guides/control.md",
                COLUMN_ZERO_FENCE_WITH_INNER_MARKER.format(pad="   ", marker="```"),
            )

            control = GUARD.parse_artifact(root, root / "docs/impl-guides/control.md")

            self.assertEqual(
                control.verifications,
                {"docs/impl-guides/guide.md#IMPL-01": "verified"},
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_tab_indented_quote_closes_nothing(self) -> None:
        """The tab half end to end, with its own unquoted control.

        The control removes the pad and the two marker lines and nothing else:
        the identical rows then register as a real verification, so the quoted
        half is measuring the indentation rather than an inert fixture.

        The visible-line assertion carries the same weight it does for the
        space spelling — an indented block is inert for the column-anchored
        reason too, so `verifications == {}` alone would hold with no quoting
        at all.
        """
        for marker in ("```", "~~~"):
            for pad in ("\t", "\t\t", " \t", "\t "):
                with (
                    self.subTest(marker=marker, pad=pad),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    document = TAB_FENCE.format(pad=pad, marker=marker)
                    self.write(root, "docs/impl-guides/quote.md", document)

                    artifact = GUARD.parse_artifact(
                        root, root / "docs/impl-guides/quote.md"
                    )
                    visible = GUARD._drop_quoted(*GUARD._read_markdown(document))

                    self.assertEqual(artifact.verifications, {})
                    self.assertTrue(artifact.active)
                    self.assertEqual(
                        [line for line in visible if "IMPL-01" in line],
                        [],
                        "a row of the quoted block survived",
                    )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            unquoted = (
                TAB_FENCE.format(pad="", marker="```")
                .replace("```markdown\n", "")
                .replace("```\n", "")
            )
            self.write(root, "docs/impl-guides/control.md", unquoted)

            control = GUARD.parse_artifact(root, root / "docs/impl-guides/control.md")

            self.assertEqual(
                control.verifications,
                {"docs/impl-guides/guide.md#IMPL-01": "verified"},
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_without_a_base_guards_against_git_head(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "changed")
            )

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("immutable", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_without_a_base_warns_outside_a_git_work_tree(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("guards were skipped", result.stderr)
            self.assertTrue(result.stdout.startswith("finding guard: ok"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_without_a_base_warns_in_a_repository_without_commits(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("guards were skipped", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_fast_on_a_nonexistent_root(self) -> None:
        """A typo'd `--root` must not fall through to a hollow `ok`.

        Before this fix `check --root /nonexistent` printed the no-HEAD
        warning and `ok (0 findings, 0 cards)` at exit 0 — a CI typo silently
        disabled the whole gate.
        """
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "does-not-exist"

            result = self.run_guard(missing, "check")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(str(missing.resolve()), result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_fails_fast_on_a_nonexistent_root(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "does-not-exist"

            result = self.run_guard(missing, "open")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(str(missing.resolve()), result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_fast_when_root_is_a_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            file_root = Path(directory) / "not-a-directory.md"
            file_root.write_text("fixture\n", encoding="utf-8")

            result = self.run_guard(file_root, "check")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(str(file_root.resolve()), result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_fails_fast_when_root_is_a_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            file_root = Path(directory) / "not-a-directory.md"
            file_root.write_text("fixture\n", encoding="utf-8")

            result = self.run_guard(file_root, "open")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(str(file_root.resolve()), result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_an_explicit_empty_base_instead_of_a_hollow_ok(
        self,
    ) -> None:
        """CR-07: `--base ""` must not read as "no base" and disable every Git guard.

        Same tampered-artifact fixture as
        `test_check_without_a_base_guards_against_git_head`. Before the fix,
        `if base:` treated `""` as falsy (skipping `guard_changes` entirely)
        while `base is None` was also false (`args.base is not None`), so the
        no-HEAD warning was skipped too — a fully silent hollow
        `ok (1 findings, 0 cards, 1 open)` at exit 0, even though a healthy
        default `--base` on the same tree reports the tampered artifact as an
        immutability ERROR at exit 1.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "changed")
            )

            result = self.run_guard(root, "check", "--base", "")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("--base", result.stderr)
            self.assertNotIn("finding guard: ok", result.stdout)
            self.assertNotIn("guards were skipped", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_a_whitespace_only_base(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check", "--base", "   ")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("--base", result.stderr)
            self.assertNotIn("finding guard: ok", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_also_rejects_an_explicit_empty_base(self) -> None:
        """The validation guards the argument itself, not just `check`'s path.

        `open` never defaults `--base`, but an explicit empty value reaches
        the same `if base:` fold as `check` and deserves the same rejection
        rather than a silently skipped `guard_changes` call.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "open", "--base", "")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("--base", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_the_probed_cr06_payload_and_creates_no_file(
        self,
    ) -> None:
        """CR-06: `--base=--output=<file>` must never reach `git` as a bare
        revision. Probed on the tampered-artifact fixture: before this fix
        the payload made `git diff` write `<file>` via its own `--output`
        option and the guard still printed a hollow
        `ok (1 findings, 0 cards, 1 open)` at exit 0, where a healthy
        `--base HEAD` on the same tree gives the immutability ERROR at exit
        1. The leading-dash rejection now refuses it before `analyze` or any
        `git` call runs at all, so both the exit code and the marker file's
        absence are part of the contract.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "changed")
            )
            marker = Path(directory) / "pwned_by_finding_guard"

            result = self.run_guard(root, "check", f"--base=--output={marker}")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("ERROR: --base must not start with '-'", result.stderr)
            self.assertFalse(marker.exists())
            self.assertNotIn("finding guard: ok", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_a_base_starting_with_a_single_dash(self) -> None:
        """The CLASS, not the one probed string: any leading `-` is refused,
        not only the `--output=…` shape CR-06 happened to measure.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check", "--base=-x")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("ERROR: --base must not start with '-'", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_rejects_a_bare_double_dash_base(self) -> None:
        """The other end of the same class: a leading `--` is refused too."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "check", "--base=--")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("ERROR: --base must not start with '-'", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_rejects_an_option_shaped_base_too(self) -> None:
        """The validation guards the argument itself, matching the CR-07 shape.

        `open` never defaults `--base`, but an explicit option-shaped value
        reaches the same parse-time check as `check` and deserves the same
        rejection.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)

            result = self.run_guard(root, "open", "--base=--output=/tmp/x")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("ERROR: --base must not start with '-'", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_reports_a_base_that_does_not_resolve_to_a_commit(self) -> None:
        """The single `git rev-parse --verify` resolution in `main` is what
        reports this — not the later, less specific `cannot compare with …`
        message `_changed_paths` used to be the first call site to reach.
        A non-dash ref that is simply wrong (typo, deleted branch) must fail
        just as clearly as an option-shaped one, from the same place.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")

            result = self.run_guard(root, "check", "--base", "nonexistent-ref-xyz")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("does not resolve to a commit", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_accepts_a_relative_ref_as_an_explicit_base(self) -> None:
        """Control: a real ref shaped like `HEAD~3` must still resolve and run.

        The rejection targets the option shape, not revisions in general —
        the DoD requires this alongside the class of refusals above.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")
            self.write(root, "notes.txt", "a\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "two")
            self.write(root, "notes.txt", "b\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "three")

            result = self.run_guard(root, "check", "--base", "HEAD~2")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(result.stdout.startswith("finding guard: ok"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_accepts_a_branch_name_as_an_explicit_base(self) -> None:
        """Control: a real branch name must still resolve and run."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")
            self.git(root, "branch", "feature")

            result = self.run_guard(root, "check", "--base", "feature")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(result.stdout.startswith("finding guard: ok"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_changed_paths_refuses_to_let_an_option_shaped_base_reach_diff_as_an_option(
        self,
    ) -> None:
        """`_changed_paths` must be safe on its own, independent of `main`'s
        parse-time check — it is called directly by other tests in this
        module, and any future caller could do the same.

        Measured against a copy of this module with `--end-of-options`
        removed from this call site: the same `base` wrote the marker file
        via `git diff`'s own `--output` option and returned an empty
        changed set at "success" — the CR-06 shape one level under the CLI.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            marker = Path(directory) / "pwned_diff_direct"

            changed, errors = GUARD._changed_paths(root, f"--output={marker}")

            self.assertFalse(marker.exists())
            self.assertEqual(changed, set())
            self.assertTrue(errors)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_active_at_ref_refuses_to_let_an_option_shaped_base_reach_show_as_an_option(
        self,
    ) -> None:
        """The `_active_at_ref` sibling of the test above.

        `_git(root, "show", f"{base}:{path}")` concatenates `base` and
        `path` into one argument, so a successful exploit here writes to
        `<base-without-its-"--output="-prefix>:<path>`. Measured against a
        copy of this module with `--end-of-options` removed from this call
        site: that combined file was created and the call still returned
        `(False, [])`, the same silent "not active" a caller cannot tell
        apart from a path that was genuinely absent at `base`.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "flat.md", "content\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add flat file")
            marker = Path(directory) / "pwned_show_direct"
            combined = Path(f"{marker}:flat.md")

            active, _errors = GUARD._active_at_ref(
                root, f"--output={marker}", "flat.md"
            )

            self.assertFalse(active)
            self.assertFalse(combined.exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_resolve_base_reports_a_ref_that_does_not_exist(self) -> None:
        """Unit-level cousin of the CLI test above, for `_resolve_base` itself."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")

            resolved, errors = GUARD._resolve_base(root, "nonexistent-ref-xyz")

            self.assertIsNone(resolved)
            self.assertTrue(
                any("does not resolve to a commit" in error for error in errors)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_resolve_base_resolves_a_real_ref_to_its_commit_object(self) -> None:
        """The control half: a real ref resolves to the commit it names."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "one")
            expected = self.git(root, "rev-parse", "HEAD").stdout.strip()

            resolved, errors = GUARD._resolve_base(root, "HEAD")

            self.assertEqual(errors, [])
            self.assertEqual(resolved, expected)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_still_warns_on_an_existing_empty_directory_outside_git(
        self,
    ) -> None:
        """An existing, merely empty directory is not a typo — keep warn+ok(0)."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "empty"
            root.mkdir()

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("guards were skipped", result.stderr)
            self.assertTrue(result.stdout.startswith("finding guard: ok"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_success_line_reports_the_open_count(self) -> None:
        """OP-01: every save runs `check`, so its success line carries the count.

        Open-work visibility must not depend on a human remembering `open` or
        a wrap-up. This fixture also exercises the no-HEAD warning path — the
        success line still carries the count outside a Git work tree.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "finding guard: ok (2 findings, 2 cards, 1 open)", result.stdout
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_success_line_reports_zero_open(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "finding guard: ok (2 findings, 2 cards, 0 open)", result.stdout
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_without_a_base_stays_a_pure_derivation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "changed")
            )

            result = self.run_guard(root, "open")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertIn("open findings: 2 / 2", result.stdout)

    def verified_round(self, root: Path, verification: str) -> None:
        self.init_git(root)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, "docs/impl-guides/guide.md", GUIDE)
        self.write(root, "docs/impl-guides/verify.md", verification)
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "verified round")

    def nested_verified_round(self, work_tree: Path, verification: str) -> Path:
        """`verified_round`, with the artifacts two directories below the work tree.

        Returns the `--root` to pass, which is deliberately *not* the work-tree
        root — the layout `open-threads` reaches when the operator names a
        repository root that is a subdirectory.
        """
        self.init_git(work_tree)
        root = work_tree / "base" / "project"
        root.mkdir(parents=True)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, "docs/impl-guides/guide.md", GUIDE)
        self.write(root, "docs/impl-guides/verify.md", verification)
        self.git(work_tree, "add", ".")
        self.git(work_tree, "commit", "-qm", "verified round")
        return root

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_clean_subdirectory_root_passes_and_reaches_every_artifact(self) -> None:
        """`IV-01`/`IV-03`: the state a repository is normally in.

        Nothing is written after the commit — which is the whole point, and the
        gap that let this ship. All three existing subdirectory tests dirty the
        tree first, so `changed` was never empty, the changed half of the reach
        set always carried the artifacts, and the tracked half being emptied by
        a double prefix strip had nowhere to show.

        On a clean tree `changed` *is* empty, so `tracked` is the only input
        left. `git ls-files` under `git -C <root>` already prints
        `--root`-relative paths; passing it through `_under_root` stripped the
        prefix a second time and dropped every path, so a healthy repository
        hard-failed the non-vacuity rule with a false diagnosis and stopped
        `open-threads/SKILL.md`'s per-root `check`.

        The work-tree-root run on byte-identical content is the control: both
        layouts must report the same three counts, which is what makes this an
        assertion about the namespace rather than about the fixture. Every one
        of the three is namespace-independent by construction — `IV-12` split
        the single reach ratio into visited/Git-visible/discovered, and a number
        that differed between the two layouts would break this equality for a
        reason unrelated to the double strip.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            from_the_top = self.run_guard(root, "check", "--base", "HEAD")

        with tempfile.TemporaryDirectory() as directory:
            work_tree = Path(directory)
            root = self.nested_verified_round(work_tree, VERIFIED)

            from_below = self.run_guard(root, "check", "--base", "HEAD")

            prefix, prefix_errors = GUARD._worktree_prefix(root)
            tracked, tracked_errors = GUARD._tracked_artifacts(root)

        self.assertEqual(from_the_top.returncode, 0, from_the_top.stderr)
        self.assertEqual(from_below.returncode, 0, from_below.stderr)
        self.assertIn(
            "3 artifacts in scope, 3 Git-visible, 0 changed since the base",
            from_the_top.stdout,
        )
        self.assertEqual(from_below.stdout, from_the_top.stdout)

        # The mechanism, not just the symptom: the prefix is real and the
        # tracked set is already on the other side of it. Asserting this is what
        # stops the test from passing again if someone "fixes" the reach count
        # by dropping the non-vacuity rule instead of the double strip.
        self.assertEqual((prefix_errors, tracked_errors), ([], []))
        self.assertEqual(prefix, "base/project/")
        self.assertEqual(
            tracked,
            {
                "docs/audits/review.md",
                "docs/impl-guides/guide.md",
                "docs/impl-guides/verify.md",
            },
        )
        self.assertEqual(GUARD._under_root(tracked, prefix), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_subdirectory_root_reports_the_same_downgrade_error(self) -> None:
        """v12 CR-03: the two guards that compared nothing must compare again.

        `git diff` and `git status` print repository-root-relative paths and
        `_discover` prints `--root`-relative ones, so below the work-tree root
        the namespaces never intersected: `current.get(path)` was `None` for
        every changed artifact and the silent-downgrade guard found nothing to
        say. The immutability guard kept firing, which is why the failure was
        partial and survived two audits.

        Measured before the fix: `--root base/project` printed
        `ok (0 findings, 0 cards, 0 open)` and exited 0 on byte-identical
        content that exits 1 from the top. The assertion is the *same string*
        from both layouts, not merely a non-empty error list.
        """
        expected = [
            "docs/impl-guides/reverify.md: downgrades verified "
            "docs/impl-guides/guide.md#IMPL-01; reopening a verified card "
            "requires an IV finding row naming it"
        ]

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)

            from_the_top = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))

        with tempfile.TemporaryDirectory() as directory:
            root = self.nested_verified_round(Path(directory), VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)

            from_below = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))

        self.assertEqual(from_the_top, expected)
        self.assertEqual(from_below, expected)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_subdirectory_root_still_demands_a_complete_handoff(self) -> None:
        """The second guard the namespace mismatch silenced.

        A changed artifact carrying lifecycle rows and no complete Handoff is
        the shape `CR-05` makes routine, and from a subdirectory root it was
        reported as `ok`.
        """
        loose = SOURCE.split("## Handoff")[0]
        expected = ["docs/audits/loose.md: lifecycle rows require a complete Handoff"]

        with tempfile.TemporaryDirectory() as directory:
            root = self.nested_verified_round(Path(directory), VERIFIED)
            self.write(root, "docs/audits/loose.md", loose)

            errors = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))

        self.assertEqual(errors, expected)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_subdirectory_root_still_refuses_a_tampered_committed_artifact(
        self,
    ) -> None:
        """The half that already worked must survive the normalisation.

        `_active_at_ref` reads `git show <base>:<path>`, which resolves
        repository-root-relative — so normalising the changed set into
        `--root`'s namespace has to put the prefix back before that call. Get
        this wrong in the other direction and the *only* guard that used to fire
        from a subdirectory stops firing, trading one silent half for another.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = self.nested_verified_round(Path(directory), VERIFIED)
            self.write(
                root,
                "docs/audits/review.md",
                SOURCE.replace("first", "rewritten after commit"),
            )

            errors = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))

        self.assertEqual(
            errors,
            [
                "docs/audits/review.md: committed lifecycle artifact is "
                "immutable; write a new file"
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_base_comparison_that_reached_no_artifact_is_refused(self) -> None:
        """The class, not the third input: a vacuous comparison cannot print `ok`.

        v10 `CR-20` (a typo'd `--root`) and v11 `CR-07` (an empty `--base`) were
        each closed by refusing one specific value, which is precisely why
        `CR-03` reached the same hollow-`ok` state by a route nobody had
        enumerated. This fixture reaches it by a *fourth* route the namespace
        fix does not touch: artifacts Git ignores. `ls-files` lists none,
        `status` hides them, `diff` sees nothing — so every Git-backed guard
        runs against an empty set while four active artifacts sit on disk.
        Before this rule that state printed `ok` and exited 0.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            (root / ".gitignore").write_text("docs/\n", encoding="utf-8")
            self.git(root, "add", ".gitignore")
            self.git(root, "commit", "-qm", "ignore the docs tree")
            self.complete_fixture(root)

            result = self.run_guard(root, "check", "--base", "HEAD")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("reached none of the 4 lifecycle artifacts", result.stderr)
            self.assertNotIn("finding guard: ok", result.stdout)

    def symlinked_audit_directory(self, root: Path) -> None:
        """`IV-11`: `docs/audits` is a symlink, so Git tracks it under another name.

        `rglob` follows the top-level directory it is handed, so discovery
        yields `docs/audits/review.md` while `ls-files` reports the symlink
        plus `real-audits/review.md`. The artifact is in the graph and in
        neither `tracked` nor `changed`.
        """
        self.init_git(root)
        (root / "real-audits").mkdir()
        self.write(root, "real-audits/review.md", SOURCE)
        (root / "docs").mkdir(exist_ok=True)
        os.symlink(root / "real-audits", root / "docs" / "audits")
        self.write(root, "docs/impl-guides/guide.md", GUIDE)
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "symlinked audits")

    def reachable_pair(self, root: Path, precompose: str = "true") -> None:
        """Two committed artifacts Git can see, for a fixture that hides a third."""
        self.init_git(root)
        self.git(root, "config", "core.precomposeunicode", precompose)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, "docs/impl-guides/guide.md", GUIDE)
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "the reachable artifacts")

    def nfd_named_artifact(self, root: Path, precompose: str = "true") -> None:
        """`IV-12`: the filename is NFD on disk and NFC in Git's index.

        The state is **constructed**, not provoked, and that is `IV-03`. The
        previous fixture wrote an NFD filename and committed it, which produces
        the mismatch only where Git precomposes — `core.precomposeunicode`,
        which Git sets at `init` on macOS and ignores everywhere else. Measured
        on this checkout with the option set to `false`, that fixture reported
        `compared 3 of 3` and exit 0: on the platform CI runs, the guard never
        exercised the route it exists for.

        So the index entry is written directly under the precomposed name while
        the working tree carries the decomposed one, and the decomposed name is
        excluded so a *non*-precomposing Git does not report it as untracked and
        hand the artifact straight back to the reach set. Both settings then
        reach the same state, each for its own reason, and the caller sweeps
        both rather than trusting the platform it happens to run on. The entry
        is staged and never committed, so `_active_at_ref` finds nothing at the
        base and the immutability guard stays out of the assertion.
        """
        self.reachable_pair(root, precompose)
        decomposed = unicodedata.normalize("NFD", "docs/audits/przegląd.md")
        precomposed = unicodedata.normalize("NFC", "docs/audits/przegląd.md")
        self.write(
            root, decomposed, SOURCE.replace("CR-01", "CR-41").replace("CR-02", "CR-42")
        )
        (root / ".git" / "info" / "exclude").write_text(
            f"{decomposed}\n", encoding="utf-8"
        )
        blob = self.git(root, "hash-object", "-w", decomposed).stdout.strip()
        self.git(
            root, "update-index", "--add", "--cacheinfo", f"100644,{blob},{precomposed}"
        )

    def partially_ignored_artifact(self, root: Path) -> None:
        """`IV-14`'s third cause: Git ignores part of the artifact tree.

        `ls-files` lists it, `status` hides it and `diff` sees nothing, so it
        reaches the same branch as the other two routes — and the message
        described it as a symlink or a normalisation, which it is neither. The
        whole-tree version of this is already covered by the reached-none rule;
        this is the partial one, which is the shape an operator actually
        produces by ignoring a single generated report.
        """
        self.init_git(root)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, "docs/impl-guides/guide.md", GUIDE)
        self.write(root, ".gitignore", "docs/audits/przegląd.md\n")
        self.write(
            root,
            "docs/audits/przegląd.md",
            SOURCE.replace("CR-01", "CR-41").replace("CR-02", "CR-42"),
        )
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "one artifact ignored")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_partially_reached_corpus_is_refused_and_names_the_gap(self) -> None:
        """`IV-13`/`IV-15`: `compared 1 of 4` was an observed state nothing failed on.

        Both numbers were already computed and already printed on the `ok`
        line, so an operator reading CI saw green while an artifact in the
        graph sat exempt from the immutability, silent-downgrade and Handoff
        guards. The threshold moves from zero to a shortfall; the mechanism
        does not move at all.

        Three routes, none exotic — a symlinked artifact directory, a filename
        Git normalises differently from the filesystem, and an artifact tree
        Git partially ignores. The third one reached this branch all along and
        the message described it as one of the other two (`IV-14`); it is that
        finding's own reproduction. Each is asserted with the unreached path in
        the message, because the count alone does not say which artifact went
        unchecked.

        The normalisation route is run under both `core.precomposeunicode`
        settings. That option is macOS-only, and the fixture that leaned on it
        exercised nothing at all where it is unset (`IV-03`) — so the cause is
        now constructed and the sweep proves it fires either way rather than
        reasoning that it would.

        The **cause list is asserted against the routes**, both directions:
        every route names the clause the message gives it, and the clauses the
        routes cover must be exactly `PARTIAL_REACH_CAUSES`. A cause added
        without a route fails on the set comparison; a route added without a
        cause fails on the index; and emptying the tuple fails on both.
        """
        causes = GUARD.PARTIAL_REACH_CAUSES
        routes = (
            (
                "symlinked directory",
                self.symlinked_audit_directory,
                "reached only 1 of the 2",
                "docs/audits/review.md",
                causes[0],
            ),
            (
                "NFD filename, precomposing Git",
                lambda root: self.nfd_named_artifact(root, "true"),
                "reached only 2 of the 3",
                unicodedata.normalize("NFD", "docs/audits/przegląd.md"),
                causes[1],
            ),
            (
                "NFD filename, core.precomposeunicode unset",
                lambda root: self.nfd_named_artifact(root, "false"),
                "reached only 2 of the 3",
                unicodedata.normalize("NFD", "docs/audits/przegląd.md"),
                causes[1],
            ),
            (
                "partially ignored tree",
                self.partially_ignored_artifact,
                "reached only 2 of the 3",
                unicodedata.normalize("NFC", "docs/audits/przegląd.md"),
                causes[2],
            ),
        )
        for name, build, reach, unreached, cause in routes:
            with (
                self.subTest(route=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                build(root)

                result = self.run_guard(root, "check", "--base", "HEAD")

                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(reach, result.stderr)
                self.assertIn(unreached, result.stderr)
                self.assertIn(cause, result.stderr)
                self.assertNotIn("finding guard: ok", result.stdout)

        self.assertEqual(
            {cause for *_, cause in routes},
            set(causes),
            "the partial-reach message names a cause no route here reaches, or "
            "a route here reaches a cause the message does not name",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_artifact_this_round_just_wrote_is_reached(self) -> None:
        """The refusal must not fire on every round's own new report.

        A report written during the round is untracked, so `ls-files` misses
        it — but `status --untracked-files=all` reports it, which puts it in
        `changed`, which reaches it. Staged-but-uncommitted is the same. If
        this were not so, the coverage check would refuse the ordinary act of
        writing a report, and the first operator to hit it would relax the rule
        back to nothing.

        The two states differ in exactly one of the three counts `IV-12` split
        apart, and that difference is the point: an untracked report is
        Git-visible only once it is staged, so `git_visible` moves 2 -> 3 while
        `visited` stays 1 and `discovered` stays 3. Reach is full in both, which
        is what keeps the rule silent.
        """
        for name, stage, git_visible in (("untracked", False, 2), ("staged", True, 3)):
            with (
                self.subTest(state=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.init_git(root)
                self.write(root, "docs/audits/review.md", SOURCE)
                self.write(root, "docs/impl-guides/guide.md", GUIDE)
                self.git(root, "add", ".")
                self.git(root, "commit", "-qm", "committed round")
                self.write(root, "docs/impl-guides/verify.md", VERIFIED)
                if stage:
                    self.git(root, "add", "docs/impl-guides/verify.md")

                result = self.run_guard(root, "check", "--base", "HEAD")

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(
                    f"3 artifacts in scope, {git_visible} Git-visible, "
                    "1 changed since the base",
                    result.stdout,
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_diff_relative_no_longer_empties_the_changed_set(self) -> None:
        """`IV-09`: the hole the previous round pinned, now closed at its call site.

        `diff.relative=true` is a documented, commonly-set Git config that makes
        `git diff --name-only` print cwd-relative paths — and under
        `git -C <root>` the cwd *is* `--root`, so below the work-tree root
        `_under_root` stripped a prefix that was no longer there, every path
        was dropped, and the changed half emptied. `ls-files` is unaffected, so
        the tracked half held reach at `C == T` and the partial-reach rule saw
        nothing: a committed artifact rewritten between `--base` and `HEAD`
        passed with exit 0.

        This test used to pin that hole and said, in as many words, that it
        should be replaced by the assertion of the fix the day one landed. The
        fix is `--no-relative` on the diff call, which makes the namespace a
        property of the call rather than of the operator's configuration, so
        the assertion is now the *same* outcome from both settings rather than
        a difference between them.

        The fixture is the shape that reaches the diff half at all: a committed
        rewrite measured against an earlier base on a clean tree, so `status`
        contributes nothing. Measured before the fix, the `true` cell returned
        exit 0 and `compared 3 of 3` while every other cell of the 2x2 reported
        the immutability error.
        """
        for relative in ("false", "true"):
            with (
                self.subTest(diff_relative=relative),
                tempfile.TemporaryDirectory() as directory,
            ):
                work_tree = Path(directory)
                root = self.nested_verified_round(work_tree, VERIFIED)
                self.write(
                    root, "docs/audits/review.md", SOURCE.replace("first", "rewritten")
                )
                self.git(work_tree, "add", ".")
                self.git(work_tree, "commit", "-qm", "rewrite a committed artifact")
                self.git(work_tree, "config", "diff.relative", relative)

                result = self.run_guard(root, "check", "--base", "HEAD~1")

                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(
                    "docs/audits/review.md: committed lifecycle artifact is "
                    "immutable; write a new file",
                    result.stderr,
                )
                self.assertNotIn("finding guard: ok", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_repository_with_no_artifacts_compares_zero_and_stays_ok(self) -> None:
        """Zero compared is legitimate when there is nothing to compare.

        The non-vacuity rule reads *reached versus discovered*, not a bare zero,
        so an empty repository is not collateral damage. Without this case the
        rule would be a refusal of the ordinary, and the first operator to hit
        it would relax it back to nothing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            (root / "README.md").write_text("# nothing here\n", encoding="utf-8")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "no artifacts")

            result = self.run_guard(root, "check", "--base", "HEAD")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "0 artifacts in scope, 0 Git-visible, 0 changed since the base",
                result.stdout,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_names_what_the_base_comparison_reached(self) -> None:
        """`ok` is never bare: the run says what it compared.

        A gate that compared nothing and a gate that compared everything and
        found nothing printed the same nine words. They no longer do, and the
        no-base case says so in its own words rather than reporting a zero that
        would read as a finding.

        `IV-12` is why the clause carries three numbers instead of one ratio.
        This fixture is committed and clean, so the comparison loop visits
        nothing — and the retired wording called that `compared 3 of 3 artifacts
        against the base`, a sentence about Git visibility that read as a claim
        about work performed. The assertion below is the whole line rather than
        a substring precisely so a future edit cannot quietly drop the visited
        number back out of it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            compared = self.run_guard(root, "check", "--base", "HEAD")

            self.assertEqual(compared.returncode, 0, compared.stderr)
            self.assertIn(
                "finding guard: ok (2 findings, 2 cards, 0 open); 3 artifacts in "
                "scope, 3 Git-visible, 0 changed since the base",
                compared.stdout,
            )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.complete_fixture(root)

            skipped = self.run_guard(root, "check")

            self.assertEqual(skipped.returncode, 0, skipped.stderr)
            self.assertIn("; base comparison skipped", skipped.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_namespace_mismatch_is_not_reportable_as_success(self) -> None:
        """`IV-12`: the class the reach rule was credited with closing, reopened.

        The card that added `_reach_error` demanded the class be made
        "unrepresentable as success", and it was not. Reintroduce the v12
        `CR-03` mismatch — `_under_root` neutralised to the identity, so the
        changed set keeps the repository-root prefix the rewrite exists to strip
        — with a **tracked, modified** artifact carrying a downgrade of a
        verified card, and the shipped code returned `[]` with `compared` at
        `(3, 3)`. A full-looking count, exit 0, and both the silent-downgrade
        and immutability guards comparing nothing.

        `tracked` is why the reach rule cannot see it: on any healthy tree it is
        full, so `reachable` stays at `C == T` however empty the changed half
        is. Reading the changed half against Git's own repository-root output
        instead is what makes the mismatch a refusal rather than a number.

        The un-neutralised control below is not decoration. Without it this
        passes on a `_namespace_error` that refuses every tree, which is the
        failure mode a guard written against a mutation is most likely to have.
        """

        def run(neutralise: bool) -> tuple[list[str], GUARD.Compared]:
            root = self.nested_verified_round(Path(directory), VERIFIED)
            self.write(root, "docs/impl-guides/verify.md", REVERIFIED)
            analysis = GUARD.analyze(root)
            if neutralise:
                with patch.object(
                    GUARD, "_under_root", lambda paths, prefix: set(paths)
                ):
                    errors = GUARD.guard_changes(root, "HEAD", analysis)
            else:
                errors = GUARD.guard_changes(root, "HEAD", analysis)
            assert analysis.compared is not None
            return errors, analysis.compared

        with tempfile.TemporaryDirectory() as directory:
            mismatched, mismatched_counts = run(True)

        self.assertEqual(len(mismatched), 1, mismatched)
        self.assertIn("not in --root's namespace", mismatched[0])
        self.assertIn("docs/impl-guides/verify.md", mismatched[0])
        self.assertEqual(mismatched_counts.visited, 0)

        with tempfile.TemporaryDirectory() as directory:
            reached, reached_counts = run(False)

        # The control proves the refusal is about the mismatch and not about
        # this tree: the same edit, un-neutralised, reaches the artifact and the
        # guards it was hiding from fire on their own terms.
        self.assertNotIn(
            "not in --root's namespace", " ".join(reached), " ".join(reached)
        )
        self.assertTrue(
            any("immutable; write a new file" in error for error in reached), reached
        )
        self.assertEqual(reached_counts.visited, 1)

        # Git visibility is identical in both, which is exactly why it could
        # never carry this: only the visited half moved.
        self.assertEqual(mismatched_counts.git_visible, reached_counts.git_visible)
        self.assertEqual(
            (mismatched_counts.git_visible, mismatched_counts.discovered), (3, 3)
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_namespace_check_names_both_directions_and_stays_silent_when_it_agrees(
        self,
    ) -> None:
        """The invariant read directly, on the three inputs it is defined over.

        `_namespace_error` compares the artifacts Git reported changed — read out
        of the raw, repository-root-relative output — against the ones the
        comparison visited after `_under_root`. Two ways to disagree and both are
        named: a path that should have been visited and was not (`dropped`,
        the v12 `CR-03` shape) and one visited that Git never reported
        (`invented`, which the real rewrite cannot produce and which is therefore
        unreachable through `guard_changes` — asserting it here is what stops
        that half of the message from being untested prose).

        The empty prefix is a separate case rather than a lucky pass: with no
        prefix `_under_root` is the identity, so the identity this reads is
        vacuous and saying so beats a check that can never fail.
        """
        discovered = {"docs/audits/a.md", "docs/audits/b.md"}
        raw = {"base/project/docs/audits/a.md"}

        self.assertEqual(
            GUARD._namespace_error(
                discovered, raw, {"docs/audits/a.md"}, "base/project/"
            ),
            [],
        )
        self.assertEqual(GUARD._namespace_error(discovered, raw, set(), ""), [])

        dropped = GUARD._namespace_error(discovered, raw, set(), "base/project/")
        self.assertEqual(len(dropped), 1, dropped)
        self.assertIn("dropped: docs/audits/a.md", dropped[0])
        self.assertNotIn("invented", dropped[0])

        invented = GUARD._namespace_error(
            discovered, raw, {"docs/audits/a.md", "docs/audits/b.md"}, "base/project/"
        )
        self.assertEqual(len(invented), 1, invented)
        self.assertIn("invented: docs/audits/b.md", invented[0])
        self.assertNotIn("dropped", invented[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_when_the_prefix_lookup_times_out(self) -> None:
        """Call site seven honours the `_git` invariant: a timeout is an error.

        The prefix decides which namespace every changed path is compared in.
        Reading a wedged `rev-parse --show-prefix` as "no prefix" would restore
        the exact defect this round fixed, and would do it silently — the run
        would print `ok` from a subdirectory root again.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = self.nested_verified_round(Path(directory), VERIFIED)

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("--show-prefix")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git rev-parse timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_when_the_tracked_listing_times_out(self) -> None:
        """Call site eight, and the reason it cannot fail open.

        `ls-files` is the only input that distinguishes "compared nothing
        because nothing changed" from "compared nothing because nothing was
        reachable". A wedged listing read as an empty one would turn every
        clean-tree run into the vacuity error — loud, and therefore the safe
        direction — but it is still an answer nobody gave, so it is an error.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("ls-files")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git ls-files timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_under_root_drops_a_path_from_the_other_namespace(self) -> None:
        """The rewrite itself, including what it refuses to carry over.

        A repository-root-relative path outside the prefix names no artifact
        `_discover` produced, so keeping it would put a foreign-namespace string
        into a set every downstream guard reads as `--root`-relative — the
        original defect with the sign flipped.
        """
        paths = {
            "base/project/docs/audits/review.md",
            "elsewhere/docs/audits/other.md",
        }

        self.assertEqual(
            GUARD._under_root(paths, "base/project/"),
            {"docs/audits/review.md"},
        )
        self.assertEqual(GUARD._under_root(paths, ""), paths)

    def two_guide_verified_round(self, root: Path) -> None:
        """Two guides, each with its own card named `IMPL-01`, both verified.

        Card IDs are unique only within a guide, so this pair is the minimal
        fixture that can reproduce CR-32's cross-guide bare-ID collision.
        """
        self.init_git(root)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, "docs/impl-guides/guideA.md", GUIDE_A)
        self.write(root, "docs/impl-guides/guideB.md", GUIDE_B)
        self.write(root, "docs/impl-guides/verify.md", VERIFIED_TWO_GUIDES)
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "verified round across two guides")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_reopening_verification_that_emits_no_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(
                errors,
                [
                    "docs/impl-guides/reverify.md: downgrades verified "
                    "docs/impl-guides/guide.md#IMPL-01; reopening a verified card "
                    "requires an IV finding row naming it"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_treats_blocked_as_a_downgrade_of_a_verified_card(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("| failed |", "| blocked |"),
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertTrue(
                any("downgrades verified" in error for error in errors), errors
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_treats_partial_as_a_downgrade_of_a_verified_card(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("| failed |", "| partial |"),
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(
                errors,
                [
                    "docs/impl-guides/reverify.md: downgrades verified "
                    "docs/impl-guides/guide.md#IMPL-01; reopening a verified card "
                    "requires an IV finding row naming it"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_partial_downgrade_carrying_an_iv_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("| failed |", "| partial |")
                .replace("## Handoff", REGRESSION_ROW)
                .replace("#{IMPL-01,IMPL-02}`", "#{IMPL-01,IMPL-02}`, `IV-01`"),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_treats_not_checked_as_an_abstention_not_a_downgrade(self) -> None:
        """Canonical pre-admission `not checked` contradicts nothing.

        Requiring one would force an honest partial-coverage report to invent a
        regression it did not observe.  The paired `blocked` test above remains
        intentionally red without an IV row: only the pre-admission Card outcome
        is `not checked`; Handoff State being `blocked` must not broaden this
        exception to ordinary semantic failures.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("| failed |", "| not checked |"),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_canonical_pre_admission_report_clears_both_guards_in_one_run(
        self,
    ) -> None:
        """`OP-18`, end to end on the real report body rather than an `Artifact`.

        The design half already admits `not checked` in the outcome vocabulary and
        excludes it from `_silent_downgrades`. What no test ran was the whole
        canonical form — marker, missing coordinate, launch call, empty
        `## Probe results`, canonical samples, `blocked` Handoff — through the
        admission validator and this guard in one run, with the closure a committed
        `verified` round already recorded still standing afterwards. Adding
        `"not checked"` to `_silent_downgrades`' downgrade set reddens this test, not
        only the unit above.
        """
        from tests.test_report_content_contract import (
            pre_admission_blocked_report_errors,
            verification_admission_report_errors,
        )

        text = CANONICAL_PRE_ADMISSION_FIXTURE.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "verified round")
            self.assertEqual(GUARD.open_findings(GUARD.analyze(root)), [])

            self.write(root, "docs/impl-guides/reverify.md", text)
            analysis = GUARD.analyze(root)

            self.assertEqual(pre_admission_blocked_report_errors(text), [])
            self.assertEqual(verification_admission_report_errors(text), [])
            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])
            # The abstention closes nothing and reopens nothing: the two findings the
            # committed round verified stay out of the open set.
            self.assertEqual(GUARD.open_findings(analysis), [])

            blocked = text.replace("| not checked |", "| blocked |")
            self.write(root, "docs/impl-guides/reverify.md", blocked)
            downgraded = GUARD.analyze(root)

            self.assertEqual(downgraded.errors, [])
            self.assertEqual(
                GUARD.guard_changes(root, "HEAD", downgraded),
                [
                    "docs/impl-guides/reverify.md: downgrades verified "
                    f"docs/impl-guides/guide.md#{card}; reopening a verified card "
                    "requires an IV finding row naming it"
                    for card in ("IMPL-01", "IMPL-02")
                ],
            )
            self.assertIn(
                "pre-admission blocked Card verification outcomes are not all "
                "`not checked`",
                pre_admission_blocked_report_errors(blocked),
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_new_verification_repairing_a_committed_partial(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, REVERIFIED.replace("| failed |", "| partial |"))
            self.write(root, "docs/impl-guides/reverify.md", VERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_reopening_verification_carrying_an_iv_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("## Handoff", REGRESSION_ROW).replace(
                    "#{IMPL-01,IMPL-02}`", "#{IMPL-01,IMPL-02}`, `IV-01`"
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_downgrade_whose_findings_cover_only_one_card(self) -> None:
        """A finding row for one regression must not license a second one.

        Lifting the guard whenever any finding row existed was narrower than
        the invariant: the uncovered card closed silently under the optimistic
        union. Each downgraded card must be named by the findings section.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", DOUBLE_DOWNGRADE)
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    "docs/impl-guides/reverify.md: downgrades verified "
                    "docs/impl-guides/guide.md#IMPL-02; reopening a verified card "
                    "requires an IV finding row naming it"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_downgrade_whose_findings_name_every_card(self) -> None:
        """One card as a full `path#IMPL-nn` ref, the other as a bare ID."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                DOUBLE_DOWNGRADE.replace(
                    IV_ROW_FULL_REF, f"{IV_ROW_FULL_REF}\n{IV_ROW_BARE_ID}"
                ).replace("`IV-01`", "`IV-01`, `IV-02`"),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_bare_id_downgrade_spanning_two_guides(self) -> None:
        """CR-32: a bare `IMPL-01` row must not license two guides' cards at once.

        `guideA.md#IMPL-01` and `guideB.md#IMPL-01` are different cards that
        share a card ID unique only within its own guide. A single bare-ID
        finding row cannot name one without silently also covering the
        other's regression — both must be flagged.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.two_guide_verified_round(root)
            self.write(
                root, "docs/impl-guides/reverify.md", CROSS_GUIDE_REVERIFIED_BARE
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    "docs/impl-guides/reverify.md: downgrades verified "
                    "docs/impl-guides/guideA.md#IMPL-01; reopening a verified "
                    "card requires an IV finding row naming it by exact ref — a "
                    "bare ID collides across the guides this report downgrades",
                    "docs/impl-guides/reverify.md: downgrades verified "
                    "docs/impl-guides/guideB.md#IMPL-01; reopening a verified "
                    "card requires an IV finding row naming it by exact ref — a "
                    "bare ID collides across the guides this report downgrades",
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_multi_guide_downgrade_named_by_exact_refs(self) -> None:
        """The same cross-guide downgrade passes once each card has its own exact ref."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.two_guide_verified_round(root)
            self.write(
                root, "docs/impl-guides/reverify.md", CROSS_GUIDE_REVERIFIED_EXACT
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_single_guide_downgrade_via_bare_id_beside_another_guide(
        self,
    ) -> None:
        """A bare ID still covers a downgrade confined to a single guide.

        `guideB.md#IMPL-01` is reaffirmed `verified`, not downgraded, in the
        same report, so the downgraded set stays single-guide and the bare
        `IMPL-01` row keeps working — the new rule keys off which cards are
        actually downgraded, not every guide the report happens to mention.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.two_guide_verified_round(root)
            self.write(
                root, "docs/impl-guides/reverify.md", MIXED_GUIDE_SINGLE_DOWNGRADE
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_counts_a_grouped_findings_ref_for_every_listed_card(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                DOUBLE_DOWNGRADE.replace(IV_ROW_FULL_REF, IV_ROW_GROUPED),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_ignores_a_card_mention_outside_the_findings_section(self) -> None:
        """Only `## Findings` carries a regression; prose elsewhere does not."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("## Handoff", OUTSIDE_MENTION).replace(
                    "#{IMPL-01,IMPL-02}`", "#{IMPL-01,IMPL-02}`, `IV-01`"
                ),
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    "docs/impl-guides/reverify.md: downgrades verified "
                    "docs/impl-guides/guide.md#IMPL-01; reopening a verified card "
                    "requires an IV finding row naming it"
                ],
            )

    def reverification_with_rows(self, *rows: str, scope: str = "`IV-01`") -> str:
        """`REVERIFIED` carrying an arbitrary `## Findings` table.

        Scope must list every finding ID the report emits, so the caller names
        it — a `CR-nn` row needs `CR-99` there, not `IV-01`.
        """
        block = "\n".join(
            [
                "## Findings",
                "| ID | Severity | Card | Problem |",
                "|---|---|---|---|",
                *rows,
                "",
                "## Handoff",
            ]
        )
        return REVERIFIED.replace("## Handoff", block).replace(
            "#{IMPL-01,IMPL-02}`", f"#{{IMPL-01,IMPL-02}}`, {scope}"
        )

    def assert_downgrade_rejected(self, root: Path, report: str) -> None:
        self.write(root, "docs/impl-guides/reverify.md", report)
        analysis = GUARD.analyze(root)

        self.assertEqual(analysis.errors, [])
        self.assertEqual(
            GUARD.guard_changes(root, "HEAD", analysis),
            [
                "docs/impl-guides/reverify.md: downgrades verified "
                "docs/impl-guides/guide.md#IMPL-01; reopening a verified card "
                "requires an IV finding row naming it"
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_incidental_in_prose_mention_does_not_license_a_downgrade(self) -> None:
        """The probed defect: a row about an unrelated typo closed a regression.

        `| IV-01 | low | README.md:1 | unrelated typo; mentions IMPL-01 only in
        passing |` was the whole licence — collection unioned refs and bare IDs
        over the *whole row*, so any incidental mention anywhere in it counted.
        `check` exited 0 and `open` listed only the typo; the `verified` →
        `failed` regression simply vanished.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            self.assert_downgrade_rejected(
                root, self.reverification_with_rows(IV_ROW_MENTION_IN_PROSE)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_ref_inside_a_sentence_is_not_a_naming_cell(self) -> None:
        """The far side of the boundary this card had to decide.

        An exact ref carries no more authority than a bare ID when it sits
        inside a sentence: the cell has to *be* the name. The near side — the
        same ref alone in a cell with a trailing period — is asserted by
        `test_a_naming_cell_with_a_trailing_period_still_licenses_a_downgrade`.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            self.assert_downgrade_rejected(
                root, self.reverification_with_rows(IV_ROW_REF_INSIDE_A_SENTENCE)
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_non_iv_finding_row_does_not_license_a_downgrade(self) -> None:
        """The `IV-` prefix the contract always required and nothing checked.

        Probed with `CR-99` in place of `IV-01`: the downgrade passed exactly as
        before, so the documented "`IV-nn` row" requirement was not enforced at
        all. The row here names the card in its own cell, so only the prefix
        rule can reject it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)

            self.assert_downgrade_rejected(
                root,
                self.reverification_with_rows(
                    NON_IV_ROW_NAMING_THE_CARD, scope="`CR-99`"
                ),
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_naming_cell_with_a_trailing_period_still_licenses_a_downgrade(
        self,
    ) -> None:
        """A cell may end a sentence and still be a name, and must keep working.

        The narrowing has to reject prose without rejecting ordinary
        punctuation, or the next report writes a legitimate `IV-nn` row that
        the guard refuses for a full stop.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                self.reverification_with_rows(IV_ROW_TRAILING_PERIOD),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_naming_cell_holds_the_card_and_nothing_else(self) -> None:
        """The rule itself, one cell at a time.

        A cell names the cards left once every ref and bare ID is removed from
        it and no word character remains — so backticks, bold, a trailing
        period and punctuation between two refs are all still naming, and any
        surviving prose is not. This pins the boundary independently of the
        report-level assertions above, which is where a future widening would
        show up first.

        An HTML comment and a strikethrough span are stripped, marker and
        content together, before the residue is read — so an ID hidden inside
        either contributes nothing, and a cell that pairs a real ref with a
        comment still licenses via the real ref alone.
        """
        naming = {
            "`docs/impl-guides/guide.md#IMPL-01`": {
                "docs/impl-guides/guide.md#IMPL-01"
            },
            "docs/impl-guides/guide.md#IMPL-01": {"docs/impl-guides/guide.md#IMPL-01"},
            "`docs/impl-guides/guide.md#IMPL-01`.": {
                "docs/impl-guides/guide.md#IMPL-01"
            },
            "**`docs/impl-guides/guide.md#IMPL-01`**": {
                "docs/impl-guides/guide.md#IMPL-01"
            },
            "`docs/impl-guides/guide.md#{IMPL-01,IMPL-02}`": {
                "docs/impl-guides/guide.md#IMPL-01",
                "docs/impl-guides/guide.md#IMPL-02",
            },
            "IMPL-01": {"IMPL-01"},
            "`IMPL-01`": {"IMPL-01"},
            "IMPL-01, IMPL-02": {"IMPL-01", "IMPL-02"},
            "IMPL-01 + IMPL-02": {"IMPL-01", "IMPL-02"},
            "IMPL-01 <!-- was IMPL-00 -->": {"IMPL-01"},
        }
        for cell, expected in naming.items():
            with self.subTest(cell=cell):
                self.assertEqual(GUARD._naming_mentions(cell), expected)

        for cell in (
            "unrelated typo; mentions IMPL-01 only in passing",
            "the fix for `docs/impl-guides/guide.md#IMPL-01` did not hold",
            "`docs/impl-guides/guide.md#IMPL-01` regressed",
            "IMPL-01 regressed",
            "see IMPL-01",
            "holistic / IMPL-01",
            "<!-- IMPL-01 -->",
            "~~IMPL-01~~",
        ):
            with self.subTest(cell=cell):
                self.assertEqual(GUARD._naming_mentions(cell), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviated_ref_takes_the_path_before_it_on_its_line(self) -> None:
        """OP-01's own line, and every neighbouring shape, one call at a time.

        The reported card named four findings from one report and repeated the
        path once; three of the four were planned by nothing. Both antecedent
        forms resolve it — a full backticked ref and a grouped one — because
        both already carry a path the reader can see.
        """
        report = "docs/audits/r.md"
        self.assertEqual(
            GUARD._extract_refs(
                "`docs/audits/r.md#OP-07`, `#OP-09`, `#OP-12`, `#OP-13`"
            ),
            [
                f"{report}#OP-07",
                f"{report}#OP-09",
                f"{report}#OP-12",
                f"{report}#OP-13",
            ],
        )
        self.assertEqual(
            GUARD._extract_refs("`docs/audits/r.md#{OP-01,OP-02}`, `#OP-03`"),
            [f"{report}#OP-01", f"{report}#OP-02", f"{report}#OP-03"],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviation_with_nothing_to_repeat_stays_a_bare_id(self) -> None:
        """Zero antecedents resolves nothing, which is the load-bearing branch.

        A `#ID` alone, and one written before any path on its line, each stay
        exactly what they were before this form existed — a bare ID — so every
        named refusal that already catches one still catches it. Resolving
        either would invent a subject out of position rather than out of text.
        """
        for text in ("`#OP-09`", "`#OP-03`, `docs/audits/a.md#OP-01`"):
            with self.subTest(text=text):
                self.assertNotIn("docs/audits/a.md#OP-03", GUARD._extract_refs(text))
        self.assertEqual(GUARD._extract_refs("`#OP-09`"), [])
        self.assertEqual(GUARD._bare_ids("`#OP-09`"), {"OP-09"})
        self.assertEqual(
            GUARD._extract_refs("`#OP-03`, `docs/audits/a.md#OP-01`"),
            ["docs/audits/a.md#OP-01"],
        )
        self.assertEqual(
            GUARD._bare_ids("`#OP-03`, `docs/audits/a.md#OP-01`"), {"OP-03"}
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_unbackticked_ref_cannot_be_an_antecedent(self) -> None:
        """The safety argument is that backticks keep prose out; honour it.

        A `PLAIN_REF` is still a ref, but admitting one as the path source
        would let unbackticked text mint a second ref — accepting exactly what
        the argument for reading `#ID` as identity says must be refused.
        """
        self.assertEqual(
            GUARD._extract_refs("docs/audits/a.md#OP-01, `#OP-02`"),
            ["docs/audits/a.md#OP-01"],
        )
        self.assertEqual(GUARD._bare_ids("docs/audits/a.md#OP-01, `#OP-02`"), {"OP-02"})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviation_after_two_paths_is_refused_by_name(self) -> None:
        """Two antecedents is a refusal, never a guess at the nearer one.

        The refusal surfaces once, at the card, prefixed with the card ID, and
        the ref stays unresolved — so the row parsers do not double-report the
        same cell and nothing is planned on the strength of a coin flip.
        """
        line = "`docs/audits/a.md#OP-01`, `docs/audits/b.md#OP-02`, `#OP-03`"
        problems: list[str] = []

        refs = GUARD._extract_refs(line, problems)

        self.assertEqual(refs, ["docs/audits/a.md#OP-01", "docs/audits/b.md#OP-02"])
        self.assertEqual(len(problems), 1)
        self.assertIn("`#OP-03` abbreviates a ref", problems[0])
        self.assertIn("docs/audits/a.md, docs/audits/b.md", problems[0])

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", AMBIGUOUS_SOURCE_GUIDE)
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/impl-guides/guide.md: IMPL-01: `#CR-02` abbreviates a ref, "
                "but 2 different report paths precede it on that line "
                "(docs/audits/other.md, docs/audits/review.md); name the exact "
                "`path#ID` ref",
                analysis.errors,
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_abbreviation_resolves_across_the_wrap_a_guide_already_uses(
        self,
    ) -> None:
        """The measured trap: the line worth abbreviating is the line that wraps.

        `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md`
        carries a committed two-full-ref `**Source:**` line broken across two
        physical lines — the prime candidate for the abbreviation and the exact
        shape a physical-line scope drops in silence. The fixture is that
        committed line, read from the file, with its second ref abbreviated.
        """
        guide = (
            ROOT
            / "docs"
            / "impl-guides"
            / "latest-changes-review-20260815-1511-impl-guide-20260815-1538.md"
        ).read_text(encoding="utf-8")
        wrapped = next(
            block
            for block in guide.split("\n\n")
            if block.startswith("**Source:**") and "#LCR-02`" in block
        ).split("**Severity")[0]
        report = "docs/audits/latest-changes-review-20260815-1511.md"

        self.assertIn(f"#LCR-01`,\n`{report}#LCR-02`", wrapped)
        self.assertEqual(
            GUARD._extract_refs(wrapped), [f"{report}#LCR-01", f"{report}#LCR-02"]
        )

        abbreviated = wrapped.replace(f"`{report}#LCR-02`", "`#LCR-02`")

        self.assertEqual(
            GUARD._extract_refs(abbreviated), [f"{report}#LCR-01", f"{report}#LCR-02"]
        )
        self.assertEqual(GUARD._bare_ids(abbreviated), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_masking_one_abbreviation_leaves_the_same_token_bare_elsewhere(
        self,
    ) -> None:
        """Span-indexed masking, against the global replace that preceded it.

        `str.replace` has no span: masking the resolvable `` `#OP-02` `` on the
        `**Source:**` line also erased a genuinely bare `` `#OP-02` `` further
        down, and `_bare_ids` returned `{'IMPL-1'}` where the document holds
        two bare IDs. The loss is silent, which is what makes it the defect.
        """
        text = (
            "**Source:** `docs/audits/report.md#OP-01`, `#OP-02`\n"
            "\n"
            "Still open elsewhere: `#OP-02`, IMPL-1\n"
        )

        self.assertEqual(
            GUARD._extract_refs(text),
            ["docs/audits/report.md#OP-01", "docs/audits/report.md#OP-02"],
        )
        self.assertEqual(GUARD._bare_ids(text), {"OP-02", "IMPL-1"})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_abbreviated_card_source_plans_every_finding_it_names(self) -> None:
        """OP-01 end to end: the guide the consuming repository could not repair.

        One card, one full ref, one abbreviation. Both findings are planned,
        Handoff Scope — written correctly, and abbreviated the same way —
        matches, and the artifact carries no error. Before the parser learned
        the form the guide failed `_validate_scope`, and because both CLI paths
        fail closed, `open` printed no open set for the entire repository.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", ABBREVIATED_SOURCE_GUIDE)
            analysis = GUARD.analyze(root)

            guide = next(
                artifact
                for artifact in analysis.artifacts
                if artifact.path == "docs/impl-guides/guide.md"
            )

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                list(guide.cards[0].sources),
                ["docs/audits/review.md#CR-01", "docs/audits/review.md#CR-02"],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_cross_guide_downgrade_named_by_an_abbreviation_is_refused(self) -> None:
        """The abbreviation inherits the bare ID's refusal, never escapes it.

        `_silent_downgrades` refuses a bare card ID once a report's downgrades
        span more than one guide, because a card ID is unique only inside its
        own guide. An abbreviation in a naming cell carries no path either, so
        it reads as that same shorthand rather than resolving into an exact ref
        that would license the regression it does not in fact name.

        Guide A carries two cards deliberately. With one card per guide the two
        readings cannot differ — the abbreviation would only ever repeat the
        ref beside it — and a probe reverting the rule reddens nothing, which
        is how the first version of this test passed while asserting nothing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guideA.md", TWO_CARD_GUIDE_A)
            self.write(root, "docs/impl-guides/guideB.md", GUIDE_B)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED_THREE_CARDS)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "verified round across two guides")
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                CROSS_GUIDE_REVERIFIED_ABBREVIATED,
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    "docs/impl-guides/reverify.md: downgrades verified "
                    "docs/impl-guides/guideA.md#IMPL-02; reopening a verified "
                    "card requires an IV finding row naming it by exact ref — a "
                    "bare ID collides across the guides this report downgrades"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_outcome_row_naming_two_cards_records_neither(self) -> None:
        """The loss channel the fix itself would otherwise open.

        `_parse_decisions` and `_parse_effects` have always refused a row
        naming more than one subject. `_parse_outcomes` kept `refs[0]` and
        discarded the rest, which nobody could write before an abbreviation
        made two refs in one cell easy — so the form that closes OP-01 would
        have shipped a new way to lose a card's outcome silently.
        """
        for heading, document in (
            ("## Card results", IMPLEMENTATION),
            ("## Card verification", VERIFIED),
        ):
            with self.subTest(heading=heading), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                self.complete_fixture(root)
                self.write(
                    root,
                    "docs/impl-guides/paired.md",
                    document.replace(
                        "| `docs/impl-guides/guide.md#IMPL-01` |",
                        "| `docs/impl-guides/guide.md#IMPL-01`, `#IMPL-02` |",
                        1,
                    ),
                )
                analysis = GUARD.analyze(root)

                self.assertIn(
                    f"docs/impl-guides/paired.md: {heading}: one card per row, "
                    "each with its own outcome and evidence; row names "
                    "docs/impl-guides/guide.md#IMPL-01, "
                    "docs/impl-guides/guide.md#IMPL-02",
                    analysis.errors,
                )
                paired = next(
                    artifact
                    for artifact in analysis.artifacts
                    if artifact.path == "docs/impl-guides/paired.md"
                )

                self.assertNotIn(
                    "docs/impl-guides/guide.md#IMPL-01",
                    {**paired.results, **paired.verifications},
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_downgrade_named_only_outside_finding_rows(self) -> None:
        """Prose and malformed rows create no identity, so they carry nothing.

        Under row-blind collection this document passed `check` with zero
        `IV-nn` rows and `open` derived the regression as closed, while the
        pre-fix guard rejected it. Only a row whose first cell is a valid
        finding ID may cover a downgrade.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, VERIFIED)
            self.write(
                root,
                "docs/impl-guides/reverify.md",
                REVERIFIED.replace("## Handoff", ROWLESS_FINDINGS),
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                errors,
                [
                    "docs/impl-guides/reverify.md: downgrades verified "
                    "docs/impl-guides/guide.md#IMPL-01; reopening a verified card "
                    "requires an IV finding row naming it"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_accepts_a_new_verification_repairing_a_committed_failure(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.verified_round(root, REVERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", VERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_stays_silent_when_both_verifications_are_uncommitted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "README.md", "fixture\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "initial")
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(GUARD.guard_changes(root, "HEAD", analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_keeps_an_optimistic_union_closing_a_downgraded_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(GUARD.open_findings(analysis), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reads_status_records_without_desynchronizing_on_a_rename(self) -> None:
        record = (
            "R  docs/audits/new.md\0docs/audits/old.md\0?? docs/audits/my review.md\0"
        )

        self.assertEqual(
            GUARD._status_paths(record),
            {"docs/audits/new.md", "docs/audits/old.md", "docs/audits/my review.md"},
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_names_a_file_with_invalid_utf8_in_check_output(self) -> None:
        """A non-UTF-8 artifact must name the path and reason, not crash.

        This proves the fix for CR-25: decode errors are caught and routed
        through the normal error channel.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # Write a file with invalid UTF-8 bytes
            path = root / "docs/audits/invalid.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"# Review\n\xff\xfe\n")

            result = self.run_guard(root, "check")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("docs/audits/invalid.md", result.stderr)
            self.assertIn("not valid UTF-8", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_names_a_file_with_invalid_utf8_in_open_output(self) -> None:
        """The `open` command also surfaces decode errors."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/audits/invalid.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"# Review\n\xff\xfe\n")

            result = self.run_guard(root, "open")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("docs/audits/invalid.md", result.stderr)
            self.assertIn("not valid UTF-8", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reports_an_unreadable_file_error(self) -> None:
        """An OSError (e.g., permission denied) is caught and named."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/audits/restricted.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Review\n")
            # Remove read permissions
            import os

            os.chmod(str(path), 0o000)
            try:
                result = self.run_guard(root, "check")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("docs/audits/restricted.md", result.stderr)
                self.assertIn("unreadable", result.stderr)
            finally:
                # Restore permissions for cleanup
                os.chmod(str(path), 0o644)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_handles_git_subprocess_timeout(self) -> None:
        """A timed-out git subprocess is caught and reported through the error channel.

        This proves the fix for CR-26: timeout errors are caught and routed
        through the normal error channel, not left to freeze a CI job.

        The assertion names the *subcommand*, which is the entire reason the
        timeout travels as a string instead of being raised — a bare
        `"timed out"` match stayed green while the message lost the one detail
        that tells an operator which call wedged.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add review")

            with patch.object(
                GUARD.subprocess, "run", side_effect=self.wedged_git("diff")
            ):
                analysis = GUARD.analyze(root)
                errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertTrue(
                any("git diff timed out" in error for error in errors), errors
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_with_an_explicit_base_fails_when_diff_times_out(self) -> None:
        """The same wedge, one level up: the exit code is part of the contract.

        `guard_changes` returning an error proves the message; only the CLI
        proves that the message reaches an operator as a failure.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("diff")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git diff timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_with_an_explicit_base_fails_when_status_times_out(self) -> None:
        """The sixth `_git` call site — `status` inside `_changed_paths` — wedged.

        `rev-parse`, `diff` and `show` each already had a wedge test; `status`
        did not, so a regression narrowing its `isinstance` check back to a
        silent skip had nothing to catch it. Same shape as the `diff` wedge
        one level up: the exit code, not just the message, is the contract.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("status")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git status timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_when_git_is_not_found(self) -> None:
        """An unresolvable git binary is caught and reported through the error channel.

        This proves the fix for CR-09: when git is not found on the system (e.g.,
        on a minimal container), the guard catches the OSError and routes it through
        the normal error channel instead of raising a traceback.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.missing_git()
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git not found", stderr)
            # Ensure no Python traceback is present
            self.assertNotIn("Traceback", stderr)
            self.assertNotIn("FileNotFoundError", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_fails_when_the_immutability_lookup_times_out(self) -> None:
        """A wedged `git show` must fail the run, not answer "not committed".

        Measured before the fix on this exact tree: with a tampered committed
        artifact, a healthy git exits 1 with the immutability ERROR and a wedged
        `git show` exits 0, prints `ok`, and leaves stderr empty — every
        committed artifact silently editable. It is the failure `_default_base`
        already had fixed, in the one call site that fix did not route.

        In-process on purpose: `run_guard` launches a real subprocess, so a
        `patch.object` made here would never reach it and the exit code could
        not be asserted at all.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")
            self.write(
                root, "docs/audits/review.md", SOURCE.replace("first", "tampered")
            )

            code, stderr = self.run_guard_in_process(
                root, "check", "--base", "HEAD", wedge=self.wedged_git("show")
            )

            self.assertEqual(code, 1, stderr)
            self.assertIn("ERROR: git show timed out (60s)", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_active_at_ref_separates_an_absent_path_from_a_wedged_git(self) -> None:
        """The distinction the fix exists for, at the unit the CLI rests on.

        Three outcomes hid behind one `return False`. A path absent at the base
        is the only safe "no"; a git that never answered is an error. Keeping
        them apart is the whole fix, so both halves are asserted here — an
        absent path must stay quiet, or the guard would fail every legitimately
        new artifact.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.complete_fixture(root)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "add lifecycle")

            self.assertEqual(
                GUARD._active_at_ref(root, "HEAD", "docs/audits/review.md"),
                (True, []),
            )
            self.assertEqual(
                GUARD._active_at_ref(root, "HEAD", "docs/audits/absent.md"),
                (False, []),
            )

            with patch.object(
                GUARD.subprocess, "run", side_effect=self.wedged_git("show")
            ):
                active, errors = GUARD._active_at_ref(
                    root, "HEAD", "docs/audits/review.md"
                )

            self.assertFalse(active)
            self.assertEqual(errors, ["git show timed out (60s)"])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_git_call_site_is_isinstance_checked(self) -> None:
        """Site six, and any site after it: derived from source, not a list.

        Three rounds have each found one unrouted `_git` call site at a time
        (the timeout itself, then two call sites, then a third), and the
        report meant to end the cycle asserted a count without naming any
        site a reader could check. `git_call_sites` walks the module's OWN
        source via `ast` instead — the AST is the artifact, so a call site
        added later is swept in automatically and a discarded result fails
        this test rather than shipping silently a fourth time.

        `assertGreaterEqual(..., 5)` is the guard against the vacuous-sweep
        shape CLAUDE.md's Gotchas records: if the AST walk ever stopped
        finding call sites — a rename, a parser change — the loop below would
        iterate zero times and pass with nothing checked. The five sites this
        repository has already found and fixed (`_default_base` ×2,
        `_changed_paths` ×2, `_active_at_ref` ×1) can never legitimately
        disappear, so a count under five is itself a failure.
        """
        source = (ROOT / "references" / "finding_guard.py").read_text(encoding="utf-8")
        sites = git_call_sites(source)

        self.assertGreaterEqual(
            len(sites), 5, "the AST walk must find at least the five known sites"
        )
        unrouted = [site.lineno for site in sites if not site.routed]
        self.assertEqual(
            unrouted, [], f"unrouted _git call site(s) at line(s): {unrouted}"
        )

    def open_refs(self, analysis: object) -> list[str]:
        return [finding for _, finding, _ in GUARD.open_findings(analysis)]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_confirmed_rejection_closes_exactly_one_finding(self) -> None:
        """Two rows drop the open count by two and touch nothing else.

        The finding inventory is unchanged — a rejection closes a finding, it
        does not delete it — so the derivation still reports three findings.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            before = GUARD.open_findings(GUARD.analyze(root))
            self.write(root, "docs/audits/decisions.md", TWO_DECISIONS)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(len(before), 3)
            self.assertEqual(
                GUARD.open_findings(analysis),
                [("unplanned", "docs/audits/review.md#CR-01", "no guide")],
            )
            self.assertEqual(len(analysis.findings), 3)
            result = self.run_guard(root, "open")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("open findings: 1 / 3", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_confirmed_rejection_closes_one_unplanned_eff_but_not_a_live_one(
        self,
    ) -> None:
        """OP-03: a proposal is inert; only one confirmed row closes one free EFF.

        The same decision duplicated is invalid, and changing its subject to the
        planned EFF is refused. This pins both boundaries without teaching the
        guard to infer whether prose sounds like operator confirmation.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/outcome.md", LEGACY_EFF_SOURCE)
            self.write(root, "docs/impl-guides/eff-guide.md", LEGACY_EFF_GUIDE)
            before = GUARD.analyze(root)

            self.assertEqual(before.errors, [])
            self.assertEqual(
                self.open_refs(before),
                [
                    "docs/audits/outcome.md#EFF-01",
                    "docs/audits/outcome.md#EFF-02",
                ],
            )

            self.write(
                root,
                "docs/audits/eff-decisions.md",
                LEGACY_EFF_DECISION.format(row=LEGACY_EFF_DECISION_ROW),
            )
            confirmed = GUARD.analyze(root)

            self.assertEqual(confirmed.errors, [])
            self.assertEqual(confirmed.decided, {"docs/audits/outcome.md#EFF-01"})
            self.assertEqual(
                self.open_refs(confirmed), ["docs/audits/outcome.md#EFF-02"]
            )

            self.write(
                root,
                "docs/audits/eff-decisions.md",
                LEGACY_EFF_DECISION.format(
                    row=f"{LEGACY_EFF_DECISION_ROW}\n{LEGACY_EFF_DECISION_ROW}"
                ),
            )
            duplicate = GUARD.analyze(root)
            self.assertIn(
                "docs/audits/eff-decisions.md: duplicate decision rows: "
                "docs/audits/outcome.md#EFF-01",
                duplicate.errors,
            )

            planned_row = LEGACY_EFF_DECISION_ROW.replace("EFF-01", "EFF-02")
            planned_report = LEGACY_EFF_DECISION.format(row=planned_row).replace(
                "Scope: `docs/audits/outcome.md#EFF-01`",
                "Scope: `docs/audits/outcome.md#EFF-02`",
            )
            self.write(root, "docs/audits/eff-decisions.md", planned_report)
            planned = GUARD.analyze(root)
            self.assertIn(
                "docs/audits/eff-decisions.md: decision on "
                "docs/audits/outcome.md#EFF-02 conflicts with "
                "docs/impl-guides/eff-guide.md#IMPL-01; a rejection closes only "
                "work no active guide plans",
                planned.errors,
            )
            result = self.run_guard(root, "open")
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("open findings", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_bare_id_in_a_decision_row(self) -> None:
        """A bare ID names a row in every report that emitted one.

        The second assertion is the half that matters: the refused row closes
        nothing, so a silent no-op cannot read as a closure to its author.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace("`docs/audits/review.md#CR-02`", "CR-02")
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "bare ID collides across reports" in error and "CR-02" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_reads_severity_from_each_tables_own_header(self) -> None:
        """A positional read returns a finding type as a severity.

        Both column positions are exercised, because the two shapes really occur:
        an `OP-nn` table heads `Sev` at index 1 and an `IV-nn` table heads
        `Severity` at index 2. A guard pinning one index would pass on the corpus
        that happens to use it and mislabel the other.
        """
        early = SOURCE.replace(
            "| ID | Severity | Problem |\n|---|---|---|",
            "| ID | Sev | Problem |\n|---|---|---|",
        )
        late = SOURCE.replace(
            "| ID | Severity | Problem |\n|---|---|---|\n"
            "| CR-01 | critical | first |\n| CR-02 | medium | second |",
            "| ID | Type | Severity |\n|---|---|---|\n"
            "| CR-01 | Bug | critical |\n| CR-02 | Bug | medium |",
        )
        for name, body in (("severity at 1", early), ("severity at 2", late)):
            with (
                self.subTest(shape=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(root, "docs/audits/review.md", body)
                analysis = GUARD.analyze(root)

                self.assertEqual(
                    GUARD.finding_severity(analysis, "docs/audits/review.md#CR-01"),
                    "critical",
                )
                self.assertEqual(
                    GUARD.finding_severity(analysis, "docs/audits/review.md#CR-02"),
                    "medium",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_reports_an_unreadable_severity_and_date_rather_than_inventing_one(
        self,
    ) -> None:
        """A table with no severity column, and a path with no minute stamp."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                SOURCE.replace(
                    "| ID | Severity | Problem |\n|---|---|---|",
                    "| ID | Area | Problem |\n|---|---|---|",
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(
                GUARD.finding_severity(analysis, "docs/audits/review.md#CR-01"), "—"
            )
            self.assertEqual(GUARD.finding_dated("docs/audits/review.md#CR-01"), "—")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_dates_a_finding_from_its_own_reports_minute_stamp(self) -> None:
        """No clock, no mtime, no Git call — so the same tree prints the same table
        on any day, and a fresh checkout does not rewrite the column."""
        self.assertEqual(
            GUARD.finding_dated(
                "docs/impl-guides/guide-verify-report-20260806-2325.md#IV-04"
            ),
            "2026-08-06",
        )
        self.assertEqual(
            GUARD.finding_dated("docs/audits/operator-findings-20260805-2354.md#OP-07"),
            "2026-08-05",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_an_abbreviated_card_ref_in_an_outcome_row(self) -> None:
        """An abbreviated ref used to record no outcome and say nothing about it.

        Both identity-bearing outcome tables are covered, because `_parse_outcomes`
        serves `## Card results` and `## Card verification` alike. The second
        assertion is the half that matters: before this refusal the row was a
        silent no-op, the card read as never attempted against an immutable
        report, and the only error a reader saw named the Handoff — the block that
        was written correctly.
        """
        cases = {
            "## Card results": (
                "docs/impl-guides/impl.md",
                IMPLEMENTATION,
            ),
            "## Card verification": (
                "docs/impl-guides/verify.md",
                VERIFICATION,
            ),
        }
        for heading, (path, body) in cases.items():
            with (
                self.subTest(heading=heading),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(root, "docs/audits/review.md", SOURCE)
                self.write(root, "docs/impl-guides/guide.md", GUIDE)
                if heading == "## Card verification":
                    self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
                self.write(
                    root,
                    path,
                    body.replace(
                        "`docs/impl-guides/guide.md#IMPL-01`", "`guide.md#IMPL-01`", 1
                    ),
                )
                analysis = GUARD.analyze(root)

                self.assertTrue(
                    any(
                        "an abbreviated card ref records no outcome" in error
                        and "IMPL-01" in error
                        and heading in error
                        for error in analysis.errors
                    ),
                    analysis.errors,
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_bare_card_id_in_an_outcome_row_is_refused_too(self) -> None:
        """The bare form is the same defect without the path, and stays open."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(
                root,
                "docs/impl-guides/impl.md",
                IMPLEMENTATION.replace(
                    "`docs/impl-guides/guide.md#IMPL-01`", "IMPL-01", 1
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "an abbreviated card ref records no outcome" in error
                    and "IMPL-01" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-01", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_outcome_row_naming_no_card_id_still_creates_nothing(self) -> None:
        """The refusal must not fire on a header, a separator, or prose.

        Without this, the guard would reject every table it parses: the header row
        and the `|---|` separator both reach `_parse_outcomes` as cells.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            analysis = GUARD.analyze(root)

            self.assertFalse(
                [
                    error
                    for error in analysis.errors
                    if "an abbreviated card ref records no outcome" in error
                ],
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_decision_row_missing_an_attributed_field(self) -> None:
        """Confirmed by, reason, and revisit when are each mandatory."""
        cases = {
            "confirmed by": "operator, session 2026-08-03",
            "reason": "no third party runs this workflow",
            "revisit when": "a third-party action enters the workflow",
        }
        for name, value in cases.items():
            with (
                self.subTest(field=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
                self.write(
                    root,
                    "docs/audits/decisions.md",
                    ONE_DECISION.format(row=DECISION_ROW.replace(f" {value} ", "  ")),
                )
                analysis = GUARD.analyze(root)

                self.assertTrue(
                    any(
                        f"empty {name} field" in error
                        and "docs/audits/review.md#CR-02" in error
                        for error in analysis.errors
                    ),
                    analysis.errors,
                )
                self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_decision_row_with_fewer_than_five_cells(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row="| `docs/audits/review.md#CR-02` | rejected | operator |"
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any("needs five cells" in error for error in analysis.errors),
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_rejection_is_only_valid_for_work_no_guide_plans(self) -> None:
        """Both halves of the planned/unplanned rule, in one tree.

        `GUIDE` plans CR-01 and CR-02, leaving CR-03 unplanned. Rejecting CR-03
        is clean; rejecting CR-02 is refused, because a rejection overriding a
        live card would be a silent way to drop planned work.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW).replace("CR-02", "CR-03"),
            )
            unplanned = GUARD.analyze(root)

            self.assertEqual(unplanned.errors, [])
            self.assertEqual(
                self.open_refs(unplanned),
                ["docs/audits/review.md#CR-01", "docs/audits/review.md#CR-02"],
            )

            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW),
            )
            planned = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/decisions.md: decision on docs/audits/review.md#CR-02 "
                "conflicts with docs/impl-guides/guide.md#IMPL-02; a rejection "
                "closes only work no active guide plans",
                planned.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_decision_naming_a_finding_no_report_emits(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW).replace("CR-02", "CR-99"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/decisions.md: missing decided finding "
                "docs/audits/review.md#CR-99",
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_duplicate_decision_rows_for_one_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=f"{DECISION_ROW}\n{DECISION_ROW}"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/decisions.md: duplicate decision rows: "
                "docs/audits/review.md#CR-02",
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_decision_word_outside_the_one_word_vocabulary(self) -> None:
        """`deferred` closes nothing; each new word needs its own measured failure."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace("| rejected |", "| deferred |")
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "invalid decision 'deferred' for docs/audits/review.md#CR-02"
                    in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_two_findings_sharing_one_decision_row(self) -> None:
        """A grouped ref would spread one reason and trigger over two findings."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(
                        "`docs/audits/review.md#CR-02`",
                        "`docs/audits/review.md#{CR-02,CR-03}`",
                    )
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any("one decision per row" in error for error in analysis.errors),
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))
            self.assertIn("docs/audits/review.md#CR-03", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_inline_hidden_decision_closes_nothing_but_a_visible_ref_beside_it_does(
        self,
    ) -> None:
        """An HTML comment cannot carry rejection identity into the graph."""
        hidden_ref = "`docs/audits/review.md#CR-02`"
        visible_ref = "`docs/audits/review.md#CR-03`"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(hidden_ref, f"<!-- {hidden_ref} -->")
                ).replace(f"Scope: {hidden_ref}", "Scope: `hidden decision fixture`"),
            )

            hidden = GUARD.analyze(root)

            self.assertEqual(hidden.errors, [])
            self.assertEqual(hidden.decided, set())
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(hidden))

            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(
                        hidden_ref, f"<!-- {hidden_ref} --> {visible_ref}"
                    )
                ).replace(f"Scope: {hidden_ref}", f"Scope: {visible_ref}"),
            )
            control = GUARD.analyze(root)

            self.assertEqual(control.errors, [])
            self.assertEqual(control.decided, {"docs/audits/review.md#CR-03"})
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(control))
            self.assertNotIn("docs/audits/review.md#CR-03", self.open_refs(control))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_struck_decision_ref_closes_nothing_but_a_visible_ref_beside_it_does(
        self,
    ) -> None:
        """Crossed-out identity is negated; adjacent visible identity stays live."""
        struck_ref = "`docs/audits/review.md#CR-02`"
        visible_ref = "`docs/audits/review.md#CR-03`"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(struck_ref, f"~~{struck_ref}~~")
                ).replace(f"Scope: {struck_ref}", "Scope: `struck decision fixture`"),
            )

            struck = GUARD.analyze(root)

            self.assertEqual(struck.errors, [])
            self.assertEqual(struck.decided, set())
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(struck))

            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(
                    row=DECISION_ROW.replace(
                        struck_ref, f"~~{struck_ref}~~ {visible_ref}"
                    )
                ).replace(f"Scope: {struck_ref}", f"Scope: {visible_ref}"),
            )
            control = GUARD.analyze(root)

            self.assertEqual(control.errors, [])
            self.assertEqual(control.decided, {"docs/audits/review.md#CR-03"})
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(control))
            self.assertNotIn("docs/audits/review.md#CR-03", self.open_refs(control))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_decision_row_closes_nothing(self) -> None:
        """The fence rule holds for this section too: quoted rows create no state."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(root, "docs/audits/quoted.md", QUOTED_DECISION)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.decided, set())
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_decision_section_under_docs_audits_closes_its_finding(self) -> None:
        """The accepted half of the location rule, on the fixture the refusal reuses.

        The two tests below write this same `ONE_DECISION.format(row=DECISION_ROW)`
        text to `docs/impl-guides/`, so the trio is the measurement: the path is
        the only difference between a closure and a refusal.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root, "docs/audits/decisions.md", ONE_DECISION.format(row=DECISION_ROW)
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.decided, {"docs/audits/review.md#CR-02"})
            self.assertNotIn("docs/audits/review.md#CR-02", self.open_refs(analysis))
            result = self.run_guard(root, "check")
            self.assertEqual(result.returncode, 0, result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_decision_section_outside_docs_audits_is_refused_by_path(self) -> None:
        """The refusal half: the identical table one directory over is an error.

        A rejection is the one closure that never passes through an independent
        `verified` outcome, and the separate decision report is what keeps it
        attributable to someone other than the author planning around it. Before
        this check the misplaced copy closed `CR-02` and `check` exited 0 —
        byte-for-byte what the accepted copy does — so the rule read as
        mandatory while being convention. The message names the offending path
        because "somewhere in the tree" is not a repair.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/impl-guides/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/impl-guides/decisions.md: ## Finding decisions: an operator "
                "decision report lives under docs/audits/; "
                "docs/impl-guides/decisions.md does not, so this section closes "
                "nothing — move it to a docs/audits/operator-decisions-*.md report",
                analysis.errors,
            )
            result = self.run_guard(root, "check")
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("docs/impl-guides/decisions.md", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_refused_decision_section_leaves_its_finding_open(self) -> None:
        """The half that proves the refusal is not a no-op that still closes.

        An error the derivation contradicts would be the worst of both: the
        author reads a refusal, `open` reads a closure. This is the same second
        assertion every other refused decision row carries.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/impl-guides/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.decided, set())
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_decision_section_outside_docs_audits_is_not_refused(self) -> None:
        """The location check reads the fence-stripped lines, like every other rule.

        A guide quoting the contract's own worked example carries the heading
        text and must stay clean; a check written against the raw file would
        turn every such quotation into an error, which is the failure mode that
        would push authors to stop quoting the contract at all.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(root, "docs/impl-guides/quoted.md", QUOTED_DECISION)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.decided, set())
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_new_decision_rows_without_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "README.md", "fixture\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "initial")
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DECISION.format(row=DECISION_ROW).split("## Handoff")[0],
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertIn(
                "docs/audits/decisions.md: lifecycle rows require a complete Handoff",
                errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_decision_report_scope_lists_every_decided_ref(self) -> None:
        """The named role is what Scope is compared against, not the empty set.

        The role named in the message is the assertion: an unparsed decision
        table also produces a Scope error, but one naming no role's rows at all
        (every candidate set is empty), so this pins that the artifact's role
        is genuinely read as `## Finding decisions`, not merely that some scope
        error fired, and that the omitted ref — CR-03 — is named rather than
        buried in a second full list.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(
                root,
                "docs/audits/decisions.md",
                TWO_DECISIONS.replace("#{CR-02,CR-03}", "#CR-02"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/decisions.md: Handoff Scope exact refs differ: "
                "## Finding decisions rows name docs/audits/review.md#CR-03, "
                "which Scope omits",
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_scope_ref_mismatch_names_the_role_and_the_owning_card(self) -> None:
        """OP-02's own incident: the shorter list was the correctly-written one.

        Scope wrongly claims CR-03, which no card's `**Source:**` line names
        at all, and wrongly omits CR-02, which IMPL-02's own `**Source:**`
        line does name. The old message printed two full sorted lists and left
        a reader to work out which side was wrong by eye; the new one names
        the stray ref, the role that does or does not back each side, and the
        exact card ID for the ref a card actually planned.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
            self.write(root, "docs/impl-guides/guide.md", SCOPE_MISMATCH_GUIDE)
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/impl-guides/guide.md: Handoff Scope exact refs differ: "
                "Scope names docs/audits/review.md#CR-03, which no card "
                "**Source:** line does; card **Source:** lines name "
                "docs/audits/review.md#CR-02 (IMPL-02), which Scope omits",
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_scope_only_finding_marked_open_is_context_not_planned_work(self) -> None:
        """A guide may carry an explicitly open finding for its successor.

        The source-only ref is not a card source and therefore must remain in
        the open set; the reader only relaxes the Scope mismatch when the
        guide's own prose marks that exact finding as staying open.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(
                root,
                "docs/impl-guides/guide.md",
                CONSCIOUSLY_OPEN_SCOPE_GUIDE,
            )
            self.write(root, "docs/impl-guides/verify.md", VERIFIED_ONE_CARD)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                [ref for _state, ref, _evidence in GUARD.open_findings(analysis)],
                ["docs/audits/review.md#CR-02"],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_zero_card_cycle_plan_may_scope_source_findings(self) -> None:
        """A cardless cycle plan's Scope is planning context, not closure."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(
                root,
                "docs/impl-guides/review-cycle-delivery-20260827-1810.md",
                ZERO_CARD_CYCLE_PLAN,
            )

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.cards, {})
            self.assertEqual(
                [ref for _state, ref, _evidence in GUARD.open_findings(analysis)],
                [
                    "docs/audits/review.md#CR-01",
                    "docs/audits/review.md#CR-02",
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_cardless_non_cycle_scope_still_reports_a_mismatch(self) -> None:
        """The cycle-plan relaxation must not make arbitrary Scope refs legal."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", ZERO_CARD_NON_PLAN)

            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/impl-guides/guide.md: Handoff Scope exact refs differ: "
                "Scope names docs/audits/review.md#CR-01, which no "
                "## Finding decisions row does",
                analysis.errors,
            )

    def discharge_tree(
        self,
        root: Path,
        first: str = "verified",
        second: str = "partial",
        row: str = DISCHARGE_ROW,
    ) -> None:
        """The graph a `discharged` row claims: CR-02 planned twice, one card landed."""
        self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
        self.write(root, "docs/impl-guides/discharge-guide.md", DISCHARGE_GUIDE)
        self.write(
            root,
            "docs/impl-guides/discharge-verify.md",
            DISCHARGE_VERIFICATION.format(first=first, second=second),
        )
        self.write(root, "docs/audits/decisions.md", ONE_DISCHARGE.format(row=row))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharged_row_closes_a_finding_whose_residue_cannot_converge(
        self,
    ) -> None:
        """The measured deadlock, closed: landed work plus a card that cannot converge.

        `IMPL-01` is independently `verified`, `IMPL-02` cannot legally reach
        `verified` because its DoD names text in a committed artifact, and the
        no-override rule alone leaves the finding open forever. The row closes
        exactly that finding and nothing else: CR-01 and CR-03 stay open and the
        finding count is unchanged, because a decision closes rather than deletes.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                self.open_refs(analysis),
                ["docs/audits/review.md#CR-01", "docs/audits/review.md#CR-03"],
            )
            self.assertEqual(len(analysis.findings), 3)
            result = self.run_guard(root, "open")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("open findings: 2 / 3", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_without_the_cited_verified_outcome_is_refused(self) -> None:
        """Same row, same cards, no landed work — the evidence half is load-bearing.

        With `IMPL-01` at `partial` the finding's planned work has not landed, so
        the row claims a state the graph does not carry. The finding stays open:
        a refused row records no decision.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root, first="partial")
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/decisions.md: discharged decision on "
                "docs/audits/review.md#CR-02: convergence evidence must name one "
                "`verified` card carrying the finding's substance and one card that "
                "cannot converge; 0 of the two are verified",
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_naming_no_card_that_could_still_converge_is_refused(
        self,
    ) -> None:
        """Two verified cards name no residue, so there is nothing to discharge."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root, second="verified")
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/decisions.md: discharged decision on "
                "docs/audits/review.md#CR-02: convergence evidence must name one "
                "`verified` card carrying the finding's substance and one card that "
                "cannot converge; 2 of the two are verified",
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_rejection_of_planned_work_is_still_refused_on_the_same_tree(
        self,
    ) -> None:
        """The no-override rule is untouched: the declared word buys the exemption.

        Both halves, on the exact tree the discharge closes. A `rejected` row
        carrying the same convergence evidence is refused just as hard as one
        carrying none, so the evidence cell alone never overrides a live card —
        only the operator's declared `discharged` does, and only after the
        preconditions are re-derived.

        The exit code is the second assertion because the conflict is raised in
        `analyze`, after the row has already parsed: `check` and `open` both
        print the error and return 1 before either prints anything derived, so
        the round stops here. That predates this word and is left as it is.
        """
        cases = {
            "carrying the evidence cell": DISCHARGE_ROW.replace(
                "| discharged |", "| rejected |"
            ),
            "carrying none": DISCHARGE_ROW.replace("| discharged |", "| rejected |")
            .rsplit("|", 2)[0]
            .strip()
            + " |",
        }
        for name, row in cases.items():
            with (
                self.subTest(row=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.discharge_tree(root, row=row)
                analysis = GUARD.analyze(root)

                self.assertIn(
                    "docs/audits/decisions.md: decision on "
                    "docs/audits/review.md#CR-02 conflicts with "
                    "docs/impl-guides/discharge-guide.md#IMPL-01, "
                    "docs/impl-guides/discharge-guide.md#IMPL-02; a rejection closes "
                    "only work no active guide plans",
                    analysis.errors,
                )
                result = self.run_guard(root, "open")
                self.assertEqual(result.returncode, 1)
                self.assertNotIn("open findings", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharged_row_without_its_sixth_cell_is_refused(self) -> None:
        """The evidence cell is mandatory for the word that claims it."""
        cases = {
            "absent": DISCHARGE_ROW.rsplit("|", 2)[0].strip() + " |",
            "empty": DISCHARGE_ROW.rsplit("|", 2)[0].strip() + " |  |",
        }
        for name, row in cases.items():
            with (
                self.subTest(cell=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.discharge_tree(root, row=row)
                analysis = GUARD.analyze(root)

                self.assertIn(
                    "## Finding decisions: docs/audits/review.md#CR-02 row is "
                    "discharged and needs a sixth convergence evidence cell naming "
                    "the verified card that carried the finding and the card that "
                    "cannot converge",
                    [error.split(": ", 1)[1] for error in analysis.errors],
                )
                self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_naming_three_cards_is_refused(self) -> None:
        """Three refs leave the two roles ambiguous, and the parser says so.

        One ref left this refusal when `_one_card_discharge` landed: the count
        alone no longer decides, because a finding a single card plans has no
        second card to name. What the parser still settles is the shape — three
        refs name neither the pair nor a sole card, so no graph reading could
        resolve which two of them carry the roles.
        """
        row = DISCHARGE_ROW.replace(
            "cannot converge |",
            "cannot converge; `docs/impl-guides/discharge-guide.md#IMPL-03` too |",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root, row=row)
            analysis = GUARD.analyze(root)

            self.assertIn(
                "## Finding decisions: docs/audits/review.md#CR-02 row needs two "
                "exact card refs in convergence evidence — the verified card and "
                "the card that cannot converge — or one, for a finding a single "
                "card plans; row names 3",
                [error.split(": ", 1)[1] for error in analysis.errors],
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    def sole_card_tree(self, root: Path, outcome: str = "partial") -> None:
        """The graph `…-2115.md#OP-01` is in: one planning card, and it is `partial`."""
        self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
        self.write(root, "docs/impl-guides/sole-card-guide.md", SOLE_CARD_GUIDE)
        self.write(
            root,
            "docs/impl-guides/sole-card-verify.md",
            SOLE_CARD_VERIFICATION.format(outcome=outcome),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_sole_planning_card_discharge_names_one_ref(self) -> None:
        """`OP-13`: the measured shape no decision word could reach.

        `…-2115.md#OP-01` is planned by exactly one card whose first DoD point
        pinned `codex_grants: 2`; rounds 2–5 legitimately moved the reading to 4,
        so the card can never reach `verified` and only a revert of committed work
        would make it. `rejected` is refused because an active guide plans it,
        `landed` because a card planned it, and `discharged` wanted a second card
        that does not exist. One ref closes it — and both preconditions are
        re-derived from the graph, so the row cannot assert its own admission.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.sole_card_tree(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DISCHARGE.format(row=SOLE_CARD_ROW),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                self.open_refs(analysis),
                ["docs/audits/review.md#CR-01", "docs/audits/review.md#CR-03"],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_one_ref_discharge_is_refused_where_a_second_card_plans_the_finding(
        self,
    ) -> None:
        """The count comes from the graph, so a second card refuses the row by name.

        The two-card tree is the one the two-ref rule was measured on; a one-ref
        row over it names only half the planned work, and the refusal prints both
        cards rather than the one the row chose to mention.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(
                root,
                row=DISCHARGE_ROW.replace(
                    "`docs/impl-guides/discharge-guide.md#IMPL-02` cannot converge",
                    "done",
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "discharged decision on docs/audits/review.md#CR-02: one ref in "
                "convergence evidence is admissible only where the graph shows a "
                "sole planning card; this finding is planned by "
                "docs/impl-guides/discharge-guide.md#IMPL-01, "
                "docs/impl-guides/discharge-guide.md#IMPL-02",
                [error.split(": ", 1)[1] for error in analysis.errors],
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_one_ref_discharge_is_refused_unless_the_sole_card_is_partial(
        self,
    ) -> None:
        """`partial` is the whole admissible set, and each other word is ordinary work.

        `failed` and `blocked` are cards that have not converged at all; `not
        checked` is the abstention `_silent_downgrades` already treats as settling
        nothing. A card that reached none of `partial` is open work, not a card
        that has gone as far as it can.
        """
        for outcome in ("failed", "blocked", "not checked"):
            with (
                self.subTest(outcome=outcome),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.sole_card_tree(root, outcome=outcome)
                self.write(
                    root,
                    "docs/audits/decisions.md",
                    ONE_DISCHARGE.format(row=SOLE_CARD_ROW),
                )
                analysis = GUARD.analyze(root)

                self.assertIn(
                    "discharged decision on docs/audits/review.md#CR-02: the sole "
                    "planning card docs/impl-guides/sole-card-guide.md#IMPL-01 is "
                    f"{outcome}, not `partial`, so it is not a card that has "
                    "converged as far as it can; that is ordinary open work",
                    [error.split(": ", 1)[1] for error in analysis.errors],
                )
                self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_one_ref_discharge_naming_no_defined_card_is_refused(self) -> None:
        """A ref no guide defines names nothing the graph can re-derive."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.sole_card_tree(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DISCHARGE.format(row=SOLE_CARD_ROW.replace("IMPL-01", "IMPL-09")),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "discharged decision on docs/audits/review.md#CR-02: convergence "
                "evidence names docs/impl-guides/sole-card-guide.md#IMPL-09, which "
                "no active guide defines",
                [error.split(": ", 1)[1] for error in analysis.errors],
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_one_ref_discharge_of_work_no_guide_plans_is_refused(self) -> None:
        """The one-ref route inherits the rule the two-ref route already states.

        `rejected` already closes a finding no guide plans, so admitting it here
        would make the strong word the default closure through its narrower door.
        The card named exists; what it does not do is plan this finding, so the
        sole-planning-card count is zero rather than one.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.sole_card_tree(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DISCHARGE.format(row=SOLE_CARD_ROW).replace("#CR-02", "#CR-03"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "discharged decision on docs/audits/review.md#CR-03: one ref in "
                "convergence evidence is admissible only where the graph shows a "
                "sole planning card; this finding is planned by no active guide",
                [error.split(": ", 1)[1] for error in analysis.errors],
            )
            self.assertIn("docs/audits/review.md#CR-03", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_of_work_no_guide_plans_is_refused(self) -> None:
        """The plain rejection path already closes an unplanned finding.

        Letting the strong word cover that case too would make it the default
        closure and quietly retire the rule the row exists to except.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root, row=DISCHARGE_ROW.replace("#CR-02", "#CR-03", 1))
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_DISCHARGE.format(
                    row=DISCHARGE_ROW.replace("#CR-02", "#CR-03", 1)
                ).replace(
                    "Scope: `docs/audits/review.md#CR-02`",
                    "Scope: `docs/audits/review.md#CR-03`",
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/decisions.md: discharged decision on "
                "docs/audits/review.md#CR-03: no active guide plans it, so there is "
                "no landed work to rest on; an unplanned finding is closed by "
                "`rejected`",
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-03", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_leaving_a_convergent_card_unresolved_is_refused(self) -> None:
        """A card that could still converge is ordinary open work, not a deadlock.

        This is the boundary that keeps the carve-out from becoming a general
        escape hatch: a third card the row does not name, and does not carry a
        `verified` outcome, means the finding's planned work has not landed.
        """
        third_card = (
            "### IMPL-03: A card nobody has re-verified yet\n"
            "**Source:** `docs/audits/review.md#CR-02`\n\n## Handoff"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.discharge_tree(root)
            self.write(
                root,
                "docs/impl-guides/discharge-guide.md",
                DISCHARGE_GUIDE.replace("## Handoff", third_card),
            )
            self.write(
                root,
                "docs/impl-guides/discharge-verify.md",
                DISCHARGE_VERIFICATION.format(first="verified", second="partial")
                .replace(
                    "\n\n## Handoff",
                    "\n| `docs/impl-guides/discharge-guide.md#IMPL-03` | not checked "
                    "| out of scope this round |\n\n## Handoff",
                )
                .replace("#{IMPL-01,IMPL-02}", "#{IMPL-01,IMPL-02,IMPL-03}"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/decisions.md: discharged decision on "
                "docs/audits/review.md#CR-02: "
                "docs/impl-guides/discharge-guide.md#IMPL-03 is neither `verified` "
                "nor the named card that cannot converge, so the finding's planned "
                "work has not landed; that is ordinary open work",
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_discharge_citing_a_card_the_graph_does_not_carry_is_refused(
        self,
    ) -> None:
        """A cited ref must resolve, and must plan the finding it closes.

        Both halves are what make the closure re-derivable: a reader follows the
        two refs into the graph rather than trusting the row's prose.
        """
        cases = {
            "which no active guide defines": DISCHARGE_ROW.replace(
                "discharge-guide.md#IMPL-01", "discharge-guide.md#IMPL-09"
            ),
            "which does not plan this finding": DISCHARGE_ROW.replace(
                "`docs/impl-guides/discharge-guide.md#IMPL-01` verified",
                "`docs/impl-guides/guide.md#IMPL-01` verified",
            ),
        }
        for reason, row in cases.items():
            with (
                self.subTest(reason=reason),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.discharge_tree(root, row=row)
                self.write(root, "docs/impl-guides/guide.md", GUIDE)
                analysis = GUARD.analyze(root)

                self.assertTrue(
                    any(
                        "discharged decision on docs/audits/review.md#CR-02: "
                        "convergence evidence names"
                        in error
                        and reason in error
                        for error in analysis.errors
                    ),
                    analysis.errors,
                )
                self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    def landed_root(self, root: Path, extra: str = "") -> str:
        """A repo with one real commit, whose short SHA a `landed` row can name."""
        self.init_git(root)
        self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
        if extra:
            self.write(root, "docs/impl-guides/guide.md", extra)
        self.git(root, "add", "-A")
        self.git(root, "commit", "-qm", "seed")
        return self.git(root, "rev-parse", "--short=8", "HEAD").stdout.strip()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_landed_row_closes_a_finding_no_card_ever_planned(self) -> None:
        """The measured gap: work fixed by a direct commit had no legal closure.

        `rejected` would state the operator decided against work that was done;
        `discharged` needs two card refs a cardless repair does not have. The
        assertion is that the finding actually leaves the open set — not merely
        that no error printed.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            commit = self.landed_root(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_LANDED.format(row=LANDED_ROW.format(commit=commit)),
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(
                [error for error in analysis.errors if "landed" in error], []
            )
            self.assertNotIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_landed_row_naming_a_commit_shaped_non_commit_closes_nothing(
        self,
    ) -> None:
        """`defaced` is seven hex characters.

        Shape alone would let every tail cell be typed from memory, which is the
        backdoor this closure has to refuse. The commit is resolved — the argument
        coordinate only, never a command read out of the report.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.landed_root(root)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_LANDED.format(row=LANDED_ROW.format(commit="defaced")),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "is not a commit in this repository" in error and "defaced" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_landed_row_missing_a_tail_cell_closes_nothing(self) -> None:
        """Each of the three tail cells is separately mandatory, and empty counts."""
        commit_cell = "`{commit}` | `grep -c conflated a.py` | 0, exit 1 (was 1) |"
        cases = {
            "no tail cells at all": "|",
            "empty read how": "`{commit}` |  | 0, exit 1 (was 1) |",
            "empty value at decision": "`{commit}` | `grep -c conflated a.py` |  |",
            "two commits": (
                "`{commit}` and `abc1234` | `grep -c conflated a.py` | 0 |"
            ),
            "no commit": "recorded in the report | `grep -c conflated a.py` | 0 |",
        }
        for name, tail in cases.items():
            with (
                self.subTest(case=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                commit = self.landed_root(root)
                row = LANDED_ROW.format(commit=commit).replace(
                    commit_cell.format(commit=commit), tail.format(commit=commit)
                )
                self.write(root, "docs/audits/decisions.md", ONE_LANDED.format(row=row))
                analysis = GUARD.analyze(root)

                self.assertTrue(analysis.errors, name)
                self.assertIn(
                    "docs/audits/review.md#CR-02", self.open_refs(analysis), name
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_landed_row_cannot_close_work_an_active_guide_plans(self) -> None:
        """The anti-backdoor case: `landed` inherits the planned-work refusal.

        It is written to `artifact.decisions` and never to `artifact.discharges`,
        so the existing conflict check binds it with no branch of its own — and
        the refused row now records no decision, so the refusal cannot double as
        the closure it refuses.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            commit = self.landed_root(root, extra=GUIDE)
            self.write(
                root,
                "docs/audits/decisions.md",
                ONE_LANDED.format(row=LANDED_ROW.format(commit=commit)),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "a rejection closes only work no active guide plans" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_contract_states_the_landed_closure_and_its_reading(self) -> None:
        """The rule half. Deleting any of it leaves the parser green and the
        contract silent, which is CLAUDE.md's sixth vacuous-guard shape."""
        lifecycle = " ".join(
            (ROOT / "references" / "review-lifecycle.md")
            .read_text(encoding="utf-8")
            .split()
        )
        for required in (
            "`rejected`, `discharged` and `landed` are the whole vocabulary",
            "Two closures, three words",
            "the work went in as a direct commit and the defect is measured gone",
            "`Delivery commit`, exactly one commit the checker resolves in this "
            "repository",
            "a reading a third party re-runs and `outcome-review` re-reads",
            "The checker resolves the commit and never runs the command: a report "
            "is data",
            "It is no exception to the planned-work rule above; `discharged` remains "
            "the only one",
            "eight for `landed`",
            "a row it refuses records no decision",
        ):
            with self.subTest(required=required):
                self.assertIn(required, lifecycle)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_confirmed_by_states_its_own_carve_out(self) -> None:
        """The contract must say `Confirmed by`'s content is unenforced.

        `_parse_decisions`' field check only refuses an empty cell — it never
        reads what the cell names. IV-02's defect was a rule that read as
        enforced without being enforced; the fix is this sentence, not a
        tightened parser. Deleting it reddens this assertion by name, the
        same carve-out `Revisit when` already carries.
        """
        lifecycle = " ".join(
            (ROOT / "references" / "review-lifecycle.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn(
            "No checker reads this cell's content, so that rule is yours, "
            "like `Revisit when` below — it only enforces that the cell is "
            "filled.",
            lifecycle,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_contract_states_the_naming_cell_rule(self) -> None:
        """The contract half of the narrowed downgrade rule, pinned.

        `in any column`, full stop, is the wording that licensed a regression
        to vanish behind an incidental prose mention — the parser was narrowed
        to match, and a shared reference's sentence deletes with the suite
        green unless something names it. The parser half is pinned by the
        downgrade tests above; this is the text half.
        """
        lifecycle = " ".join(
            (ROOT / "references" / "review-lifecycle.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn(
            "in a cell that *is* that ref or ID by itself — any column, never "
            "a sentence containing it, and never a row whose own ID is not "
            "`IV-nn`.",
            lifecycle,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_contract_decides_what_a_naming_cell_may_hold(self) -> None:
        """The `holistic / IMPL-4` decision, pinned in the contract text.

        The parser rejects that shape today (pinned above by the negative
        half of `test_a_naming_cell_holds_the_card_and_nothing_else`); this
        asserts the decision is recorded, not merely true by accident of the
        regex, and states the alternative that was declined.
        """
        lifecycle = " ".join(
            (ROOT / "references" / "review-lifecycle.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn(
            "may hold refs, IDs, and the punctuation joining them only; no "
            "descriptive word.",
            lifecycle,
        )
        self.assertIn("`holistic / IMPL-4` is prose, not a naming cell", lifecycle)

    def effects(self, root: Path, relative: str) -> list[str]:
        """The subject refs the parser actually registered for one artifact.

        Every negative test below asserts on this as well as on the message: a
        refused row must record nothing, or the refusal doubles as the coverage
        it was refusing.
        """
        artifact = GUARD.parse_artifact(root, root / relative)
        return artifact.effects

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_expected_effect_id_is_a_finding_identity(self) -> None:
        """`EFF-nn` is an emitted finding, so an outcome delta is addressable.

        A skill that reports "delivered, effect absent" has to say it in a row
        the derivation can carry; a prefix the token does not know would create
        no identity at all and the delta would live only in prose.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/outcome.md", OUTCOME_FINDINGS)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(analysis.findings, {"docs/audits/outcome.md#EFF-01"})
            self.assertEqual(
                self.open_refs(analysis), ["docs/audits/outcome.md#EFF-01"]
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_report_pairing_every_finding_with_an_effect_row_passes(self) -> None:
        """The clean shape, and the proof the fixture's rows reach the parser."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root, "docs/audits/review.md", EFFECT_SOURCE.format(rows=EFFECT_ROWS)
            )
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                ["docs/audits/review.md#CR-01", "docs/audits/review.md#CR-02"],
            )
            result = self.run_guard(root, "check")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("2 findings", result.stdout)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_report_with_findings_and_no_effects_section_passes(self) -> None:
        """The gate is opt-in, which is what keeps the committed corpus legal.

        Every report under `docs/audits/` predates this obligation and the
        immutability guard forbids editing them, so an unconditional
        requirement would deadlock with no legal repair. `SOURCE` is the plain
        two-finding report every other test in this module builds on: it must
        stay clean and register nothing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(self.effects(root, "docs/audits/review.md"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_guide_carrying_cards_and_no_findings_is_unaffected(self) -> None:
        """Cards are not findings, so a guide owes no expected effect."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(self.effects(root, "docs/impl-guides/guide.md"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_finding_with_no_expected_effect_row(self) -> None:
        """A half-filled table is the failure this check exists for."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(rows=EFFECT_ROW_ONE),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/review.md: ## Expected effects: every emitted "
                "finding needs one row; missing: docs/audits/review.md#CR-02",
                analysis.errors,
            )
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                ["docs/audits/review.md#CR-01"],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_bare_id_in_an_expected_effect_row(self) -> None:
        """A bare ID names a row in every report that ever emitted one.

        The second assertion is the half that matters: the refused row records
        no effect, so the completeness check still reports CR-01 as uncovered
        rather than letting a silent no-op read as coverage.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(
                    rows=EFFECT_ROWS.replace("`docs/audits/review.md#CR-01`", "CR-01")
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "## Expected effects: a bare ID collides across reports" in error
                    and "CR-01" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertIn(
                "missing: docs/audits/review.md#CR-01",
                " ".join(analysis.errors),
            )
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                ["docs/audits/review.md#CR-02"],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_an_expected_effect_for_another_reports_finding(self) -> None:
        """An effect for a finding this report does not emit is a dangling claim.

        `other.md` really does emit `CR-01`, so the ref resolves in the graph
        and only the ownership rule can reject it — a fixture pointing at a
        finding nobody emits would be caught by a different check and would
        prove nothing about this one.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/other.md", SOURCE)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(
                    rows=EFFECT_ROWS.replace(
                        "`docs/audits/review.md#CR-01`", "`docs/audits/other.md#CR-01`"
                    )
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/review.md: ## Expected effects: an expected effect "
                "belongs to the report that emits the finding; "
                "docs/audits/other.md#CR-01 is emitted elsewhere",
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_an_expected_effect_row_missing_a_field(self) -> None:
        """Observable, read how, and value at emission are each mandatory.

        An effect with no observable, no procedure, or no baseline is the
        ritual this obligation is at risk of decaying into.
        """
        cases = {
            "observable": "`design-prototype/SKILL.md` invocation bytes",
            "read how": "`python3 tools/skill_payload_budget.py`",
            "value at emission": "39,579 B",
        }
        for name, value in cases.items():
            with (
                self.subTest(field=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(
                    root,
                    "docs/audits/review.md",
                    EFFECT_SOURCE.format(rows=EFFECT_ROWS.replace(f" {value} ", "  ")),
                )
                analysis = GUARD.analyze(root)

                self.assertIn(
                    "docs/audits/review.md: ## Expected effects: "
                    f"docs/audits/review.md#CR-01 row has an empty {name} field",
                    analysis.errors,
                )
                self.assertEqual(
                    self.effects(root, "docs/audits/review.md"),
                    ["docs/audits/review.md#CR-02"],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_an_expected_effect_row_with_fewer_than_four_cells(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(
                    rows=f"| `docs/audits/review.md#CR-01` | bytes |\n{EFFECT_ROW_TWO}"
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/review.md: ## Expected effects: "
                "docs/audits/review.md#CR-01 row needs four cells "
                "(finding, observable, read how, value at emission)",
                analysis.errors,
            )
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                ["docs/audits/review.md#CR-02"],
            )

    def effect_cell_count_tree(
        self, root: Path, row: str, commit: bool, base: str = "HEAD"
    ) -> list[str]:
        """One report carrying `row`, added on top of a committed base.

        `commit` decides which side of the prospective boundary the report sits
        on: committed with the base, or written after it. Nothing else differs,
        so the assertions below isolate the scoping and not the parse. `base` is
        the coordinate the comparison is run against, which the scoping must be
        independent of.
        """
        self.init_git(root)
        self.write(root, "README.md", "base\n")
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "base")
        self.write(
            root,
            "docs/audits/review.md",
            EFFECT_SOURCE.format(rows=f"{row}\n{EFFECT_ROW_TWO}"),
        )
        if commit:
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "the report")
        analysis = GUARD.analyze(root)
        self.assertEqual(analysis.errors, [])
        return GUARD.guard_changes(root, base, analysis)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_refuses_an_expected_effect_row_the_reader_does_not_split_into_four(
        self,
    ) -> None:
        """`OP-11`: a literal bar splits the row and the guard said nothing.

        The published `Value at emission` of the measured row is
        `prior to)[^.]{0,80}(launch` — a fragment of its own regex — because four
        raw bars turned four columns into eight. The old reader refused fewer than
        four cells and empty cells only, so the eight-cell row passed and
        `outcome-review` compared a later tree against that fragment.

        The count is the **reader's**, never a character search: a bar inside a
        code span is still a column separator to CommonMark, which is why the row
        below keeps its backticks and is still refused.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            errors = self.effect_cell_count_tree(
                root, EFFECT_ROW_WITH_LITERAL_BARS, commit=False
            )

            self.assertEqual(
                errors,
                [
                    "docs/audits/review.md: ## Expected effects: "
                    "docs/audits/review.md#CR-01 row splits into 8 cells, not four; "
                    "a literal bar inside a cell separates columns, so the published "
                    "value at emission is a fragment nobody can re-read — write the "
                    "alternation without a bar"
                ],
            )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            self.assertEqual(
                self.effect_cell_count_tree(root, EFFECT_ROW_ONE, commit=False), []
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_committed_row_with_extra_cells_is_read_exactly_as_it_stands(
        self,
    ) -> None:
        """The refusal is prospective, because the corpus it would refuse is immutable.

        63 committed reports carry such a row and `references/committed-artifact-repair.md`
        is the only route to any of them, so an unconditional refusal would leave
        `check` red with no legal repair. The row still registers its subject —
        dropping it would trade one silent defect for a completeness error on the
        same immutable file.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            errors = self.effect_cell_count_tree(
                root, EFFECT_ROW_WITH_LITERAL_BARS, commit=True
            )

            self.assertEqual(errors, [])
            self.assertEqual(
                self.effects(root, "docs/audits/review.md"),
                ["docs/audits/review.md#CR-01", "docs/audits/review.md#CR-02"],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_scope_is_absence_from_head_and_not_the_callers_base(self) -> None:
        """A base older than the report must not put an immutable file back in scope.

        Measured on this repository while the rule was scoped to `changed`:
        `check --base 1f99533^` refused
        `…-0418-boundary-package.md#OP-07` — committed, immutable, six cells —
        while `--base HEAD` passed the same tree. `changed` answers "does this
        differ from the caller's coordinate?", which is not the question; the
        question is whether the author can still fix the row, and only presence
        at HEAD answers that for every base.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            self.assertEqual(
                self.effect_cell_count_tree(
                    root,
                    EFFECT_ROW_WITH_LITERAL_BARS,
                    commit=True,
                    base="HEAD~1",
                ),
                [],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_duplicate_expected_effect_rows_for_one_finding(self) -> None:
        """Exactly one row per finding: two observables for one finding pick none."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(rows=f"{EFFECT_ROWS}\n{EFFECT_ROW_ONE}"),
            )
            analysis = GUARD.analyze(root)

            self.assertIn(
                "docs/audits/review.md: ## Expected effects: duplicate rows: "
                "docs/audits/review.md#CR-01",
                analysis.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_a_grouped_ref_in_an_expected_effect_row(self) -> None:
        """One subject per row, or the completeness count lies.

        A group would spread a single observable and baseline over two findings
        while satisfying the per-finding count for both.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                EFFECT_SOURCE.format(
                    rows=EFFECT_ROW_ONE.replace(
                        "`docs/audits/review.md#CR-01`",
                        "`docs/audits/review.md#{CR-01,CR-02}`",
                    )
                ),
            )
            analysis = GUARD.analyze(root)

            self.assertTrue(
                any(
                    "## Expected effects: one expected effect per row" in error
                    and "docs/audits/review.md#CR-01" in error
                    and "docs/audits/review.md#CR-02" in error
                    for error in analysis.errors
                ),
                analysis.errors,
            )
            self.assertEqual(self.effects(root, "docs/audits/review.md"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_expected_effects_table_registers_nothing(self) -> None:
        """The fence rule holds here too, and the control proves the rows could.

        `references/review-lifecycle.md` quotes a worked example of this table.
        The second half of this test unfences the identical bytes: they then
        register as foreign rows, so the first half is measuring the fence and
        not an inert fixture.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            quoted = QUOTED_EFFECTS.format(rows=EFFECT_ROWS)
            self.write(root, "docs/audits/quoted.md", quoted)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(self.effects(root, "docs/audits/quoted.md"), [])

            unfenced = quoted.replace("```markdown\n", "").replace("```\n", "")
            self.write(root, "docs/audits/quoted.md", unfenced)

            self.assertEqual(
                self.effects(root, "docs/audits/quoted.md"),
                ["docs/audits/review.md#CR-01", "docs/audits/review.md#CR-02"],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rejects_new_expected_effect_rows_without_handoff(self) -> None:
        """An expected-effect table is a lifecycle row like any other."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "README.md", "fixture\n")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "initial")
            self.write(
                root,
                "docs/audits/effects.md",
                "# Effects only\n\n## Expected effects\n"
                "| Finding | Observable | Read how | Value at emission |\n"
                "|---|---|---|---|\n"
                f"{EFFECT_ROW_ONE}\n",
            )
            analysis = GUARD.analyze(root)

            errors = GUARD.guard_changes(root, "HEAD", analysis)

            self.assertIn(
                "docs/audits/effects.md: lifecycle rows require a complete Handoff",
                errors,
            )

    # --- `cards`: the per-card union listing (IMPL-18 of the 20260819-1526 guide) ---
    #
    # The guard already derived every per-card attempt and verification inside
    # `open_findings` and collapsed them before printing. `cards` exposes that same
    # derivation instead of letting a consumer parse the Markdown a second time, so
    # both listings now read one `card_evidence` build and a change to how an outcome
    # is read cannot move one of them without the other.

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_card_states_carry_the_optimistic_union_and_its_raw_readings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            self.write(root, "docs/impl-guides/reverify.md", REVERIFIED)
            analysis = GUARD.analyze(root)

            rows = {row[0]: row for row in GUARD.card_states(analysis)}

            self.assertEqual(sorted(rows), sorted(analysis.cards))
            # IMPL-01 reads `verified` in one report and `failed` in a later one.
            # The union is optimistic, and both readings stay visible beside it
            # rather than the worse one disappearing into the collapsed state.
            self.assertEqual(rows["docs/impl-guides/guide.md#IMPL-01"][1], "verified")
            self.assertEqual(
                rows["docs/impl-guides/guide.md#IMPL-01"][3], "failed, verified"
            )
            self.assertEqual(
                rows["docs/impl-guides/guide.md#IMPL-01"][2], "implemented"
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_card_states_separate_unattempted_from_unverified(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            analysis = GUARD.analyze(root)

            # Attempted, never measured — the state `open_findings` calls
            # `not verified`, kept under the same word here.
            attempted = {row[0]: row for row in GUARD.card_states(analysis)}
            self.assertEqual(
                [row[1] for row in attempted.values()],
                ["not verified", "not verified"],
            )
            self.assertEqual(
                attempted["docs/impl-guides/guide.md#IMPL-01"][2], "implemented"
            )
            self.assertEqual(
                attempted["docs/impl-guides/guide.md#IMPL-01"][3], GUARD.UNKNOWN_CELL
            )

            self.write(root, "docs/impl-guides/verify.md", VERIFICATION)
            analysis = GUARD.analyze(root)

            rows = {row[0]: row for row in GUARD.card_states(analysis)}

            self.assertEqual(
                rows["docs/impl-guides/guide.md#IMPL-02"][1], "verification open"
            )
            self.assertEqual(rows["docs/impl-guides/guide.md#IMPL-02"][3], "partial")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_card_states_report_a_planned_but_untouched_card(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            analysis = GUARD.analyze(root)

            rows = GUARD.card_states(analysis)

            self.assertEqual(
                rows,
                [
                    (
                        "docs/impl-guides/guide.md#IMPL-01",
                        "not attempted",
                        GUARD.UNKNOWN_CELL,
                        GUARD.UNKNOWN_CELL,
                    ),
                    (
                        "docs/impl-guides/guide.md#IMPL-02",
                        "not attempted",
                        GUARD.UNKNOWN_CELL,
                        GUARD.UNKNOWN_CELL,
                    ),
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_cards_command_prints_one_row_per_card(self) -> None:
        """In-process, so what the entry point RETURNS and PRINTS is measured.

        A CLI exercised only through a real subprocess scores as dead code while
        being fully tested, which is how `tools/*` breached its floor once already.
        The subprocess assertion below keeps the shipped entry point covered too.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            self.write(root, "docs/impl-guides/verify.md", VERIFICATION)
            stdout = io.StringIO()
            argv = ["finding_guard.py", "cards", "--root", str(root)]
            with (
                patch.object(sys, "argv", argv),
                redirect_stdout(stdout),
                redirect_stderr(io.StringIO()),
            ):
                code = GUARD.main()
            printed = stdout.getvalue()

            self.assertEqual(code, 0, printed)
            self.assertIn("cards: 2 / 1 verified", printed)
            self.assertIn("| Card | Outcome | Attempted | Verified |", printed)
            self.assertIn(
                "| `docs/impl-guides/guide.md#IMPL-01` | verified | implemented "
                "| verified |",
                printed,
            )
            self.assertIn(
                "| `docs/impl-guides/guide.md#IMPL-02` | verification open "
                "| implemented | partial |",
                printed,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_cards_command_needs_no_base_and_ships_as_an_entry_point(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)

            result = self.run_guard(root, "cards")

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("cards: 2 / 0 verified", result.stdout)
            self.assertNotIn("no Git HEAD to compare with", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_cards_command_fails_closed_on_an_analysis_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/audits/invalid.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"# Review\n\xff\xfe\n")

            result = self.run_guard(root, "cards")

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("not valid UTF-8", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_listings_read_one_card_evidence_derivation(self) -> None:
        """Non-vacuity for the shared derivation: break `card_evidence` and BOTH
        listings must change. If `open_findings` kept a private copy, only `cards`
        would move here and this assertion would pass while the duplication stayed."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            self.write(root, "docs/impl-guides/verify.md", VERIFIED)
            analysis = GUARD.analyze(root)

            self.assertEqual(GUARD.open_findings(analysis), [])
            self.assertTrue(
                all(row[1] == "verified" for row in GUARD.card_states(analysis))
            )

            blinded = GUARD.CardEvidence({}, {}, {}, {}, {})
            with patch.object(GUARD, "card_evidence", return_value=blinded):
                self.assertEqual(
                    [row[1] for row in GUARD.card_states(analysis)],
                    ["not attempted", "not attempted"],
                )
                self.assertEqual(
                    [state for state, _, _ in GUARD.open_findings(analysis)],
                    ["unplanned", "unplanned"],
                )


class OptimizationObserverTests(unittest.TestCase):
    """The opt-in parser-call observer survived the memoized reader it measured.

    That candidate is deleted, but `--observer-json` is still the one machine
    readable count a `check` process emits, and `references/runtime-execution.md`
    still names its collector. These tests were the memoized arm's; the arm is
    gone and the observer is not, so they move here rather than out.
    """

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_observer_counts_only_canonical_reads_and_retains_nothing(
        self,
    ) -> None:
        observer = GUARD._MarkdownReadObserver()
        previous = GUARD._MARKDOWN_READ_OBSERVER
        GUARD._MARKDOWN_READ_OBSERVER = observer
        self.addCleanup(setattr, GUARD, "_MARKDOWN_READ_OBSERVER", previous)

        first = GUARD._read_markdown(SOURCE)
        second = GUARD._read_markdown(SOURCE)

        # No cache: the same content parses again, and both reads are counted.
        self.assertEqual(first, second)
        self.assertEqual(observer.canonical_parser_calls, 2)
        self.assertFalse(hasattr(GUARD, "_MARKDOWN_CONTENT_CACHE"))

        # A parser differential swaps `_BLOCK_ONLY`; those reads still execute
        # but are not canonical, so they must not inflate the count.
        control = MarkdownIt(GUARD.PRESET)
        GUARD._disable_inline(control)
        with patch.object(GUARD, "_BLOCK_ONLY", control):
            differential = GUARD._read_markdown(SOURCE)
        self.assertEqual(differential, first)
        self.assertEqual(observer.canonical_parser_calls, 2)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_observer_normalization_removes_only_its_exact_line(self) -> None:
        exact = GUARD._optimization_observer_line(
            GUARD._MarkdownReadObserver(canonical_parser_calls=3)
        )
        normalized, count = GUARD.split_optimization_observer_output(
            f"ordinary output\n{exact}\n"
        )
        self.assertEqual(normalized, "ordinary output\n")
        self.assertEqual(count, 3)

        ordinary = "ordinary \x00 bytes   stay verbatim\r\n"
        crlf_normalized, crlf_count = GUARD.split_optimization_observer_output(
            ordinary + exact + "\r\n"
        )
        self.assertEqual(crlf_normalized, ordinary)
        self.assertEqual(crlf_count, 3)

        for altered in (
            exact.replace('"canonical_parser_calls":3', '"canonical_parser_calls":03'),
            exact.replace("}", ',"extra":true}'),
            exact.replace(
                '"schema":"optimization-observer-v3"',
                '"schema":"optimization-observer-lookalike-v3"',
            ),
        ):
            with (
                self.subTest(altered=altered),
                self.assertRaisesRegex(ValueError, "malformed tagged line"),
            ):
                GUARD.split_optimization_observer_output(f"{altered}\n")

        with self.assertRaisesRegex(ValueError, "expected exactly one"):
            GUARD.split_optimization_observer_output(f"{exact}\n{exact}\n")
        with self.assertRaisesRegex(ValueError, "malformed tagged line"):
            GUARD.split_optimization_observer_output(
                f"{exact}\n{exact.replace('}', ',"extra":true}')}\n"
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_check_process_emits_exactly_one_observer_line(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.git(root, "init", "-q")
            self.git(root, "config", "user.email", "test@example.com")
            self.git(root, "config", "user.name", "Test")
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "seed")

            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "references" / "finding_guard.py"),
                    "check",
                    "--root",
                    str(root),
                    "--base",
                    "HEAD",
                    "--observer-json",
                ],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )

        ordinary, parser_calls = GUARD.split_optimization_observer_output(
            completed.stdout
        )
        self.assertNotIn(GUARD.OPTIMIZATION_OBSERVER_PREFIX, ordinary)
        self.assertGreater(parser_calls, 0)
        self.assertIn("finding guard:", ordinary)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_observer_json_is_accepted_only_by_check(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "references" / "finding_guard.py"),
                    "gate-plan",
                    "--root",
                    directory,
                    "--observer-json",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(completed.returncode, 1)
        self.assertIn("--observer-json is accepted only by check", completed.stderr)

    def write(self, root: Path, relative: str, content: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def git(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )


class StagedArtifactRoleGatePlanTests(unittest.TestCase):
    """The role gate reads one staged index snapshot and never command text."""

    def git(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    def init_git(self, root: Path) -> None:
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.com")
        self.git(root, "config", "user.name", "Test")

    def write(self, root: Path, relative: str, content: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def staged_plan(
        self,
        files: dict[str, str],
        requested: tuple[str, ...] | None = None,
    ) -> object:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.init_git(root)
        for path, content in files.items():
            self.write(root, path, content)
        self.git(root, "add", "--", *files)
        return GUARD.derive_staged_gate_plan(root, requested)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_path_evidence_binds_the_index_blob_and_deletion_is_empty(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "example.py", "original\n")
            self.git(root, "add", "--", "example.py")
            before = GUARD.derive_staged_gate_plan(root, ["example.py"])
            blob = self.git(root, "rev-parse", ":example.py").stdout.strip()
            self.assertTrue(before.executable, before.reasons)
            self.assertEqual(before.evidence[0].blob, blob)
            self.write(root, "example.py", "restaged\n")
            self.git(root, "add", "--", "example.py")
            after = GUARD.derive_staged_gate_plan(root, ["example.py"])
            self.assertNotEqual(after.evidence[0].blob, blob)
            self.assertEqual(
                after.evidence[0].blob,
                self.git(root, "rev-parse", ":example.py").stdout.strip(),
            )
            self.git(root, "commit", "-qm", "file")
            (root / "example.py").unlink()
            self.git(root, "add", "--", "example.py")
            deleted = GUARD.derive_staged_gate_plan(root, ["example.py"])
            self.assertTrue(deleted.executable, deleted.reasons)
            self.assertEqual(deleted.evidence[0].blob, "")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_staged_blob_parser_admits_every_verification_outcome_word(
        self,
    ) -> None:
        """`IV-38`: the row *count* is what a dropped abstention moves.

        The staged-blob parser carries its own `## Card verification` outcome
        vocabulary, a second copy of the one `parse_artifact` uses. Deleting
        `not checked` from it turns an abstaining row into `invalid outcome` —
        it records nothing — and every assertion the suite had read the error
        count and the open set, which a discarded row and an admitted one leave
        identical. Asserting the parsed rows themselves is what separates them:
        three rows in, three outcomes out, `not checked` among them by name.
        """

        report = """# Verification carrying an abstention

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | test:one |
| `docs/impl-guides/guide.md#IMPL-02` | partial | test:two |
| `docs/impl-guides/guide.md#IMPL-03` | not checked | out of scope |

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `docs/impl-guides/guide.md#{IMPL-01, IMPL-02, IMPL-03}`
- State: `verified`
- Evidence: `test:suite`
- Next: `none`
"""
        path = "docs/impl-guides/guide-verify-report-20260903-1200.md"
        artifact, shape = GUARD._artifact_from_text(path, report)

        self.assertEqual(artifact.errors, [])
        self.assertEqual(
            artifact.verifications,
            {
                "docs/impl-guides/guide.md#IMPL-01": "verified",
                "docs/impl-guides/guide.md#IMPL-02": "partial",
                "docs/impl-guides/guide.md#IMPL-03": "not checked",
            },
        )
        self.assertIn("verifications", shape)

        # The role the plan derives from that blob depends on the parse, so the
        # discarded row would move this too once it was the only row.
        role, _, reason = GUARD._classify_lifecycle(path, report)
        self.assertEqual(role, GUARD.StagedRole.VERIFICATION)
        self.assertIn("Card verification shape", reason)

        # An abstention on its own is still a verification shape, not an empty
        # one: this is the blob a dropped `not checked` would reclassify.
        abstention_only = report.replace(
            "| `docs/impl-guides/guide.md#IMPL-01` | verified | test:one |\n", ""
        ).replace("| `docs/impl-guides/guide.md#IMPL-02` | partial | test:two |\n", "")
        lone, lone_shape = GUARD._artifact_from_text(path, abstention_only)
        self.assertEqual(lone.errors, [])
        self.assertEqual(
            lone.verifications,
            {"docs/impl-guides/guide.md#IMPL-03": "not checked"},
        )
        self.assertIn("verifications", lone_shape)
        self.assertEqual(
            GUARD._classify_lifecycle(path, abstention_only)[0],
            GUARD.StagedRole.VERIFICATION,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_gate_plan_main_prints_the_plan_in_process_and_returns_its_status(
        self,
    ) -> None:
        """In-process on purpose: a CLI exercised only through a real subprocess
        is invisible to coverage, so it scores as dead code while being tested."""

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", "--", "docs/audits/review.md")

            stdout = io.StringIO()
            with (
                patch.object(
                    sys, "argv", ["finding_guard.py", "gate-plan", "--root", str(root)]
                ),
                redirect_stdout(stdout),
                redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(GUARD.main(), 0)

            payload = json.loads(stdout.getvalue())
            self.assertEqual(payload["disposition"], "exact")
            self.assertNotIn("route", payload)
            self.assertIn("lossless", payload["gates"])
            self.assertEqual(payload["paths"][0]["role"], "source")
            self.assertNotIn("argv", payload)

            stderr = io.StringIO()
            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "finding_guard.py",
                        "gate-plan",
                        "--root",
                        str(root),
                        "--base",
                        "HEAD",
                    ],
                ),
                redirect_stdout(io.StringIO()),
                redirect_stderr(stderr),
            ):
                self.assertEqual(GUARD.main(), 1)
            self.assertIn("gate-plan reads the index", stderr.getvalue())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_gate_plan_main_returns_one_for_a_refused_plan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            stdout = io.StringIO()
            with (
                patch.object(
                    sys, "argv", ["finding_guard.py", "gate-plan", "--root", str(root)]
                ),
                redirect_stdout(stdout),
                redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(GUARD.main(), 1)
            payload = json.loads(stdout.getvalue())
            self.assertEqual(payload["disposition"], "refused")
            self.assertTrue(payload["reasons"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_path_is_accepted_only_by_gate_plan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            stderr = io.StringIO()
            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "finding_guard.py",
                        "check",
                        "--root",
                        directory,
                        "--path",
                        "docs/audits/review.md",
                    ],
                ),
                redirect_stdout(io.StringIO()),
                redirect_stderr(stderr),
            ):
                self.assertEqual(GUARD.main(), 1)
            self.assertIn("--path is accepted only by gate-plan", stderr.getvalue())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_role_plan_is_the_only_plan_and_carries_no_route(self) -> None:
        plan = self.staged_plan({"docs/audits/review.md": SOURCE})

        # The control this used to be measured against ran every Markdown gate
        # on every staged path and read no role at all. It is gone, so there is
        # no arm to name and nothing to select.
        self.assertFalse(hasattr(GUARD, "StagedGateRoute"))
        self.assertFalse(hasattr(plan, "route"))
        self.assertEqual(plan.disposition, "exact")
        self.assertEqual(plan.evidence[0].role, GUARD.StagedRole.SOURCE)
        self.assertEqual(
            plan.gates,
            (
                GUARD.GateId.LOSSLESS,
                GUARD.GateId.FINDING_READER,
                GUARD.GateId.REPORT_READER,
            ),
        )
        superset = (
            GUARD.GateId.LOSSLESS,
            GUARD.GateId.FINDING_READER,
            GUARD.GateId.FALSIFIABILITY_READER,
            GUARD.GateId.GOAL_READER,
            GUARD.GateId.LIGHTWEIGHT_READER,
            GUARD.GateId.REPORT_READER,
            GUARD.GateId.REVIEW_CYCLE_READER,
            GUARD.GateId.RUNTIME_READER,
        )
        self.assertLess(len(plan.gates), len(superset))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_retired_gate_route_flag_is_rejected_by_name_not_aliased(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "references" / "finding_guard.py"),
                    "gate-plan",
                    "--root",
                    directory,
                    "--gate-route",
                    "candidate-role-aware-v3",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments", result.stderr)
        self.assertIn("--gate-route", result.stderr)
        self.assertIn("candidate-role-aware-v3", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_retired_reader_route_value_is_rejected_by_name_not_aliased(
        self,
    ) -> None:
        for retired in ("candidate-memoized-v3", "candidate-memoized-v2"):
            with (
                self.subTest(retired=retired),
                tempfile.TemporaryDirectory() as (directory),
            ):
                result = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "references" / "finding_guard.py"),
                        "check",
                        "--root",
                        directory,
                        "--reader-route",
                        retired,
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 2)
                self.assertIn("invalid choice", result.stderr)
                self.assertIn(retired, result.stderr)
        self.assertEqual(
            tuple(route.value for route in GUARD.MarkdownReaderRoute),
            ("full-no-cache-v2",),
        )
        self.assertFalse(hasattr(GUARD, "_MARKDOWN_CONTENT_CACHE"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_exact_roles_select_closed_reader_sets(self) -> None:
        cases = (
            (
                "source",
                "docs/audits/review.md",
                SOURCE,
                GUARD.StagedRole.SOURCE,
                (
                    GUARD.GateId.LOSSLESS,
                    GUARD.GateId.FINDING_READER,
                    GUARD.GateId.REPORT_READER,
                ),
            ),
            (
                "guide",
                "docs/impl-guides/guide.md",
                GUIDE,
                GUARD.StagedRole.GUIDE_PACKAGE,
                (
                    GUARD.GateId.LOSSLESS,
                    GUARD.GateId.FINDING_READER,
                    GUARD.GateId.GOAL_READER,
                    GUARD.GateId.REVIEW_CYCLE_READER,
                    GUARD.GateId.RUNTIME_READER,
                ),
            ),
            (
                "goal",
                "docs/impl-guides/delivery-goal.md",
                "# Goal\n\nBusiness condition only.\n\n## Handoff\n"
                "- Source: `docs/impl-guides/guide.md`\n"
                "- Scope: none\n"
                "- State: planned\n"
                "- Evidence: `uncommitted`\n"
                "- Next: `/start-impl docs/impl-guides/guide.md`\n",
                GUARD.StagedRole.GUIDE_PACKAGE,
                (
                    GUARD.GateId.LOSSLESS,
                    GUARD.GateId.FINDING_READER,
                    GUARD.GateId.GOAL_READER,
                    GUARD.GateId.REVIEW_CYCLE_READER,
                    GUARD.GateId.RUNTIME_READER,
                ),
            ),
            (
                "implementation",
                "docs/impl-guides/guide-impl-report-20990101-0000.md",
                IMPLEMENTATION,
                GUARD.StagedRole.IMPLEMENTATION,
                (
                    GUARD.GateId.LOSSLESS,
                    GUARD.GateId.FINDING_READER,
                    GUARD.GateId.FALSIFIABILITY_READER,
                    GUARD.GateId.REPORT_READER,
                    GUARD.GateId.RUNTIME_READER,
                ),
            ),
            (
                "verification",
                "docs/impl-guides/guide-verify-report-20990101-0000.md",
                VERIFICATION,
                GUARD.StagedRole.VERIFICATION,
                (
                    GUARD.GateId.LOSSLESS,
                    GUARD.GateId.FINDING_READER,
                    GUARD.GateId.FALSIFIABILITY_READER,
                    GUARD.GateId.REPORT_READER,
                    GUARD.GateId.RUNTIME_READER,
                ),
            ),
            (
                "decision",
                "docs/audits/decision-20990101-0000.md",
                "# Decision\n\n## Finding decisions\n"
                "| Finding | Decision | Confirmed by | Reason | Revisit when |\n"
                "|---|---|---|---|---|\n"
                "| `docs/audits/review.md#CR-01` | rejected | operator | no | trigger |\n",
                GUARD.StagedRole.OUTCOME_DECISION_MERGE,
                (
                    GUARD.GateId.LOSSLESS,
                    GUARD.GateId.FINDING_READER,
                    GUARD.GateId.GOAL_READER,
                    GUARD.GateId.REPORT_READER,
                    GUARD.GateId.REVIEW_CYCLE_READER,
                ),
            ),
            (
                "executable",
                "tools/new_gate.py",
                "VALUE = 1\n",
                GUARD.StagedRole.EXECUTABLE,
                (
                    GUARD.GateId.LOSSLESS,
                    GUARD.GateId.PYTHON_INTEGRATION,
                    GUARD.GateId.SHELL_INTEGRATION,
                    GUARD.GateId.NODE_INTEGRATION,
                ),
            ),
        )
        for name, path, content, role, gates in cases:
            with self.subTest(role=name):
                plan = self.staged_plan({path: content})
                self.assertEqual(plan.disposition, "exact")
                self.assertEqual(plan.evidence[0].role, role)
                self.assertEqual(plan.gates, gates)
                self.assertEqual(plan.gates.count(GUARD.GateId.LOSSLESS), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_mixed_roles_take_the_deduplicated_union(self) -> None:
        plan = self.staged_plan(
            {
                "docs/audits/review.md": SOURCE,
                "docs/impl-guides/guide.md": GUIDE,
            }
        )

        self.assertEqual(plan.disposition, "exact")
        self.assertEqual(
            plan.gates,
            (
                GUARD.GateId.LOSSLESS,
                GUARD.GateId.FINDING_READER,
                GUARD.GateId.GOAL_READER,
                GUARD.GateId.REPORT_READER,
                GUARD.GateId.REVIEW_CYCLE_READER,
                GUARD.GateId.RUNTIME_READER,
            ),
        )
        self.assertEqual(len(plan.gates), len(set(plan.gates)))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_unknown_lifecycle_shape_uses_the_full_markdown_superset(self) -> None:
        plan = self.staged_plan({"docs/impl-guides/unsupported.md": "# Notes only\n"})

        self.assertEqual(plan.disposition, "safe-superset")
        self.assertEqual(plan.evidence[0].role, GUARD.StagedRole.UNKNOWN)
        self.assertEqual(plan.gates, GUARD._MARKDOWN_FULL)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_documentation_paths_use_the_markdown_superset_without_integration(
        self,
    ) -> None:
        paths = (
            "docs/learnings/session.md",
            "docs/specs/cutover.md",
            "README.md",
            "CLAUDE.md",
            "CHANGELOG.md",
        )
        for path in paths:
            with self.subTest(path=path):
                plan = self.staged_plan({path: "documentation\n"})
                self.assertEqual(plan.disposition, "safe-superset")
                self.assertEqual(plan.evidence[0].role, GUARD.StagedRole.DOCUMENTATION)
                self.assertEqual(plan.gates, GUARD._MARKDOWN_FULL)
                self.assertFalse(
                    any(gate.value.endswith("-integration") for gate in plan.gates)
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_documentation_plus_executable_uses_the_integration_block(self) -> None:
        plan = self.staged_plan(
            {"README.md": "documentation\n", "tools/new_gate.py": "VALUE = 1\n"}
        )

        self.assertEqual(plan.disposition, "safe-superset")
        self.assertEqual(
            plan.gates,
            (
                GUARD.GateId.LOSSLESS,
                GUARD.GateId.PYTHON_INTEGRATION,
                GUARD.GateId.SHELL_INTEGRATION,
                GUARD.GateId.NODE_INTEGRATION,
            ),
        )
        self.assertEqual(len(plan.gates), len(set(plan.gates)))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_nul_safe_status_preserves_space_and_unicode_paths(self) -> None:
        path = "docs/audits/raport żółty.md"
        plan = self.staged_plan({path: SOURCE})

        self.assertTrue(plan.executable, plan.reasons)
        self.assertEqual([item.path for item in plan.evidence], [path])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_unstaged_untracked_foreign_and_omitted_inputs_refuse(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", "--", "docs/audits/review.md")
            self.write(root, "untracked.txt", "foreign\n")
            refused = GUARD.derive_staged_gate_plan(root)
            self.assertFalse(refused.executable)
            self.assertIn("untracked path untracked.txt", " ".join(refused.reasons))

            (root / "untracked.txt").unlink()
            self.write(root, "docs/audits/review.md", GUIDE)
            refused = GUARD.derive_staged_gate_plan(root)
            self.assertIn(
                "unstaged path docs/audits/review.md", " ".join(refused.reasons)
            )

        plan = self.staged_plan(
            {
                "docs/audits/review.md": SOURCE,
                "docs/impl-guides/guide.md": GUIDE,
            },
            ("docs/audits/review.md",),
        )
        self.assertIn("foreign staged work", " ".join(plan.reasons))
        foreign = self.staged_plan(
            {"docs/audits/review.md": SOURCE}, ("../outside.md",)
        )
        self.assertIn("foreign/unsafe requested path", " ".join(foreign.reasons))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_parser_failure_refuses_before_any_gate_is_returned(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            path = root / "docs/audits/invalid.md"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"# invalid\n\xff\xfe\n")
            self.git(root, "add", "--", "docs/audits/invalid.md")

            plan = GUARD.derive_staged_gate_plan(
                root,
            )

        self.assertFalse(plan.executable)
        self.assertEqual(plan.gates, ())
        self.assertIn("parser-failed", " ".join(plan.reasons))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_semantic_parse_errors_refuse_before_any_gate_is_returned(self) -> None:
        incomplete = SOURCE.replace("- Next: `/impl-guide docs/audits/review.md`\n", "")

        plan = self.staged_plan({"docs/audits/review.md": incomplete})

        self.assertFalse(plan.executable)
        self.assertEqual(plan.gates, ())
        self.assertIn("parser-failed docs/audits/review.md", " ".join(plan.reasons))
        self.assertIn("incomplete Handoff", " ".join(plan.reasons))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_rename_delete_and_typechange_are_explicit_and_safe(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", "--", "docs/audits/review.md")
            self.git(root, "commit", "-qm", "baseline")
            self.git(root, "mv", "docs/audits/review.md", "docs/audits/renamed.md")

            renamed = GUARD.derive_staged_gate_plan(
                root,
            )

            self.assertEqual(renamed.disposition, "safe-superset")
            self.assertEqual(renamed.evidence[0].change, "R")
            self.assertIn("from docs/audits/review.md", renamed.evidence[0].reason)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/learnings/a.md", "documentation\n")
            self.git(root, "add", "--", "docs/learnings/a.md")
            self.git(root, "commit", "-qm", "baseline")
            self.git(root, "mv", "docs/learnings/a.md", "docs/learnings/b.md")

            renamed = GUARD.derive_staged_gate_plan(root)

            self.assertEqual(renamed.disposition, "safe-superset")
            self.assertEqual(renamed.evidence[0].role, GUARD.StagedRole.DOCUMENTATION)
            self.assertEqual(renamed.evidence[0].change, "R")
            self.assertIn("from docs/learnings/a.md", renamed.evidence[0].reason)
            self.assertEqual(renamed.gates, GUARD._MARKDOWN_FULL)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", "--", "docs/audits/review.md")
            self.git(root, "commit", "-qm", "baseline")
            self.git(root, "rm", "-q", "--", "docs/audits/review.md")

            deleted = GUARD.derive_staged_gate_plan(
                root,
            )

            self.assertEqual(deleted.disposition, "safe-superset")
            self.assertEqual(deleted.evidence[0].change, "deleted")
            self.assertEqual(deleted.gates, GUARD._MARKDOWN_FULL)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.git(root, "add", "--", "docs/audits/review.md")
            self.git(root, "commit", "-qm", "baseline")
            (root / "docs/audits/review.md").unlink()
            os.symlink("elsewhere.md", root / "docs/audits/review.md")
            self.git(root, "add", "--", "docs/audits/review.md")

            typechanged = GUARD.derive_staged_gate_plan(
                root,
            )

            self.assertFalse(typechanged.executable)
            self.assertIn("typechanged staged path", " ".join(typechanged.reasons))


class AttemptedCardSubsetContractTests(unittest.TestCase):
    """The implementation producer, Card results, and Handoff share one set."""

    @staticmethod
    def implementation(
        *,
        attempted: str,
        results: str = "IMPL-01,IMPL-02",
        scope: str = "IMPL-01,IMPL-02",
    ) -> str:
        result_rows = "\n".join(
            f"| `docs/impl-guides/guide.md#{card.strip()}` | implemented | evidence |"
            for card in results.split(",")
            if card.strip()
        )
        return f"""# Implementation

## Summary
- **Attempted card subset:** {attempted}

{IMPLEMENTATION.split("## Card results", 1)[0].split("# Implementation", 1)[1].strip()}
## Card results
| Card | Outcome | Evidence |
|---|---|---|
{result_rows}

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `docs/impl-guides/guide.md#{{{scope}}}`
- State: implemented
- Evidence: evidence
- Next: `/impl-verify docs/impl-guides/guide.md`
"""

    @staticmethod
    def write(root: Path, path: str, text: str) -> None:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_equal_attempted_results_and_scope_sets_pass(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(
                root,
                "docs/impl-guides/impl.md",
                self.implementation(
                    attempted="`docs/impl-guides/guide.md#IMPL-01`, `docs/impl-guides/guide.md#IMPL-02`"
                ),
            )
            self.assertEqual(GUARD.analyze(root).errors, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_set_mismatch_is_named_without_silently_repairing_the_others(
        self,
    ) -> None:
        cases = {
            "attempted": self.implementation(
                attempted="`docs/impl-guides/guide.md#IMPL-01`"
            ),
            "results": self.implementation(
                attempted="`docs/impl-guides/guide.md#IMPL-01`, `docs/impl-guides/guide.md#IMPL-02`",
                results="IMPL-01",
            ),
            "scope": self.implementation(
                attempted="`docs/impl-guides/guide.md#IMPL-01`, `docs/impl-guides/guide.md#IMPL-02`",
                scope="IMPL-01",
            ),
        }
        for name, implementation in cases.items():
            with (
                self.subTest(mismatch=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.write(root, "docs/audits/review.md", SOURCE)
                self.write(root, "docs/impl-guides/guide.md", GUIDE)
                self.write(root, "docs/impl-guides/impl.md", implementation)
                errors = GUARD.analyze(root).errors
                joined = " ".join(errors)
                self.assertIn("implementation card-set equality failed", joined)
                self.assertIn("Attempted card subset", joined)
                self.assertIn("Card results", joined)
                self.assertIn("Handoff Scope", joined)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_empty_card_results_set_is_still_checked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(
                root,
                "docs/impl-guides/impl.md",
                self.implementation(
                    attempted="`docs/impl-guides/guide.md#IMPL-01`",
                    results="",
                    scope="IMPL-01",
                ),
            )

            errors = GUARD.analyze(root).errors

            self.assertTrue(
                any(
                    "implementation card-set equality failed" in error
                    for error in errors
                )
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_review_summary_without_card_results_is_not_an_implementation_report(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "docs/audits/review.md",
                SOURCE.replace("# Review", "# Review\n\n## Summary\nA review summary."),
            )

            artifact = GUARD.parse_artifact(root, root / "docs/audits/review.md")

            self.assertIsNone(artifact.attempted_card_subset)
            self.assertFalse(
                any("Attempted card subset" in error for error in artifact.errors)
            )


STAMPED_SOURCE = "docs/audits/review-20260731-0800.md"

CLOSED_GUIDE = """# Guide planning one finding

### IMPL-01: The card that carries CR-02
**Source:** `{source}#CR-02`

## Handoff
- Source: `{source}`
- Scope: `{source}#CR-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl {guide}`
"""

CLOSED_VERIFICATION = """# Verification of the guide

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{guide}#IMPL-01` | {outcome} | test:substance |

## Handoff
- Source: `{guide}`
- Scope: `{guide}#{{IMPL-01}}`
- State: `verified`
- Evidence: `test:suite`
- Next: `none`
"""

CLOSED_DECISION = """# Operator decision

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `{source}#CR-01` | rejected | operator, session 2026-08-03 | no third \
party runs this workflow | a third-party action enters the workflow |

## Handoff
- Source: `{source}`
- Scope: `{source}#CR-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# `IV-27`'s fixture. The shipped corpus put every closure on a distinct day, so
# `len(set(dated))` and `len(dated)` agreed on every input the suite ever
# supplied and the distinct-day count was unfalsifiable. Two closures land on
# 2026-08-03 here, and the fourth finding row is what puts two *open* findings
# on one emission day — the emission-side triage line has the same shape and
# the same gap, and this one row closes both sites.
SAME_DAY_SOURCE = """# Review with four findings

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | critical | first |
| CR-02 | low | second |
| CR-03 | low | third |
| CR-04 | low | fourth |

## Handoff
- Source: `operator request`
- Scope: `CR-01, CR-02, CR-03, CR-04`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review-20260731-0800.md`
"""


class ClosedSideListingTests(unittest.TestCase):
    """IMPL-43: the closed half of the workload, dated from its own closing artifact.

    `open` dated only the emitting side, and every closing artifact carried a minute
    stamp the module never read. These tests pin what `closed` reads, that it reads
    it from the closing artifact rather than from a clock, and that the two listings
    partition the tracked finding set.
    """

    GUIDE = "docs/impl-guides/closed-guide-20260801-0900.md"

    # The three helpers this class needs, held locally: subclassing
    # `FindingGuardTests` would inherit its whole suite and re-run ~250 tests
    # under a second name.
    def write(self, root: Path, relative: str, content: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run_guard(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "references" / "finding_guard.py"),
                *args,
                "--root",
                str(root),
            ],
            check=False,
            capture_output=True,
            text=True,
        )

    def open_refs(self, analysis: object) -> list[str]:
        return [finding for _, finding, _ in GUARD.open_findings(analysis)]

    def closable_tree(
        self,
        root: Path,
        *,
        source: str = "docs/audits/review.md",
        decided_at: str = "20260803-1000",
        verified_at: str = "20260805-1200",
        earlier: str | None = None,
    ) -> tuple[str, str]:
        """CR-01 decided, CR-02 verified, CR-03 left open.

        `earlier` optionally adds a stamped verification that assigns `partial` to
        the same card before the one that assigns `verified`.
        """

        self.write(root, source, DECIDABLE_SOURCE)
        self.write(
            root, self.GUIDE, CLOSED_GUIDE.format(source=source, guide=self.GUIDE)
        )
        if earlier is not None:
            self.write(
                root,
                f"docs/impl-guides/closed-verify-report-{earlier}.md",
                CLOSED_VERIFICATION.format(guide=self.GUIDE, outcome="partial"),
            )
        verify = f"docs/impl-guides/closed-verify-report-{verified_at}.md"
        self.write(
            root,
            verify,
            CLOSED_VERIFICATION.format(guide=self.GUIDE, outcome="verified"),
        )
        decision = f"docs/audits/operator-decisions-{decided_at}.md"
        self.write(root, decision, CLOSED_DECISION.format(source=source))
        return decision, verify

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_closing_artifact_dates_its_own_finding(self) -> None:
        """One decided finding and one verified finding, each carrying its stamp.

        The emitted column is the module's existing unknown cell because
        `docs/audits/review.md` carries no stamp of its own; the closed column is
        read all the same, so an undated emitter is never dropped from the listing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            decision, verify = self.closable_tree(root)
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                GUARD.closed_findings(analysis),
                [
                    ("2026-08-03", "docs/audits/review.md#CR-01", decision),
                    ("2026-08-05", "docs/audits/review.md#CR-02", verify),
                ],
            )
            result = self.run_guard(root, "closed")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("closed findings: 2 / 3", result.stdout)
            self.assertIn(
                f"| — | 2026-08-03 | critical | `docs/audits/review.md#CR-01` | "
                f"{decision} |",
                result.stdout,
            )
            self.assertIn(
                "oldest closed: 2026-08-03; newest: 2026-08-05; "
                "closed on 2 distinct days",
                result.stdout,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_restamping_the_deciding_report_moves_only_its_own_row(self) -> None:
        """The date comes from the closing artifact, not from anything shared."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.closable_tree(root)
            before = GUARD.closed_findings(GUARD.analyze(root))
            (root / "docs/audits/operator-decisions-20260803-1000.md").unlink()

            decision, _ = self.closable_tree(root, decided_at="20260702-0800")
            after = GUARD.closed_findings(GUARD.analyze(root))

            self.assertEqual(
                after,
                [
                    ("2026-07-02", "docs/audits/review.md#CR-01", decision),
                    before[1],
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_card_repaired_by_a_later_report_is_dated_from_that_report(self) -> None:
        """The optimistic union closes it; the earliest `verified` report dates it.

        The report carrying `partial` is stamped earlier and never dates the row —
        a worse outcome is not a closure and so is not a closing artifact.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _, verify = self.closable_tree(root, earlier="20260804-0900")
            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertIn(
                ("2026-08-05", "docs/audits/review.md#CR-02", verify),
                GUARD.closed_findings(analysis),
            )
            self.assertNotIn("docs/audits/review.md#CR-02", self.open_refs(analysis))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_two_listings_partition_the_tracked_findings(self) -> None:
        """Neither open nor closed cannot exist, and neither can both."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.closable_tree(root)
            analysis = GUARD.analyze(root)

            closed = {ref for _, ref, _ in GUARD.closed_findings(analysis)}
            still_open = set(self.open_refs(analysis))

            self.assertEqual(closed & still_open, set())
            self.assertEqual(closed | still_open, set(analysis.findings))
            self.assertEqual(still_open, {"docs/audits/review.md#CR-03"})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_listings_print_the_emitted_and_closed_pair(self) -> None:
        """One invocation shows both halves; neither listing changes the other."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.closable_tree(root, source=STAMPED_SOURCE)
            open_before = GUARD.open_findings(GUARD.analyze(root))

            open_result = self.run_guard(root, "open")
            closed_result = self.run_guard(root, "closed")

            self.assertEqual(open_result.returncode, 0, open_result.stderr)
            self.assertIn(
                "already closed: oldest closed 2026-08-03; newest: 2026-08-05; "
                "closed on 2 distinct days",
                open_result.stdout,
            )
            self.assertIn("still open:", closed_result.stdout)
            self.assertEqual(GUARD.open_findings(GUARD.analyze(root)), open_before)

    def guard_stdout(self, root: Path, *args: str) -> tuple[int, str]:
        """Drive `main()` in this process and return `(exit code, stdout)`.

        The class's own `run_guard` is a real subprocess, which is right for
        what it tests and wrong here: a subprocess's execution never reaches
        this process's coverage dataset, so the printer bodies these assertions
        exercise would still read as unexecuted. `sys.argv` and `sys.stdout`
        are restored by the context managers.
        """
        stdout = io.StringIO()
        with (
            patch.object(sys, "argv", ["finding_guard.py", *args, "--root", str(root)]),
            redirect_stdout(stdout),
            redirect_stderr(io.StringIO()),
        ):
            code = GUARD.main()
        return code, stdout.getvalue()

    def same_day_tree(self, root: Path) -> None:
        """Two closures on 2026-08-03; two findings still open, both emitted 2026-07-31."""
        self.write(root, STAMPED_SOURCE, SAME_DAY_SOURCE)
        self.write(
            root,
            self.GUIDE,
            CLOSED_GUIDE.format(source=STAMPED_SOURCE, guide=self.GUIDE),
        )
        self.write(
            root,
            "docs/impl-guides/closed-verify-report-20260803-1600.md",
            CLOSED_VERIFICATION.format(guide=self.GUIDE, outcome="verified"),
        )
        self.write(
            root,
            "docs/audits/operator-decisions-20260803-1000.md",
            CLOSED_DECISION.format(source=STAMPED_SOURCE),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_two_closures_on_one_day_count_one_day_and_two_rows(self) -> None:
        """`IV-27`: the distinct-day count stops agreeing with the row count.

        Every closure in the shipped fixtures fell on its own day, so
        `len(set(dated))` and `len(dated)` were the same number on every input
        and replacing one with the other reddened nothing. Here CR-01 is decided
        at 20260803-1000 and CR-02 verified at 20260803-1600 — two rows, one
        day — and CR-03 and CR-04 stay open on one shared emission day, so the
        emission-side line carries the same distinction. Both lines are asserted
        against the day count *and* the row count, because an assertion that
        reads only one of the two is still unfalsifiable.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.same_day_tree(root)

            closed_code, closed_out = self.guard_stdout(root, "closed")
            open_code, open_out = self.guard_stdout(root, "open")

            self.assertEqual(closed_code, 0)
            self.assertEqual(open_code, 0)
            # Two closed rows, one closed day: the pair the mutation collapses.
            self.assertIn("closed findings: 2 / 4", closed_out)
            self.assertIn(
                "oldest closed: 2026-08-03; newest: 2026-08-03; "
                "closed on 1 distinct days",
                closed_out,
            )
            # Two open rows, one emission day, on the same tree.
            self.assertIn("open findings: 2 / 4", open_out)
            self.assertIn(
                "oldest open: 2026-07-31; newest: 2026-07-31; "
                "emitted on 1 distinct days",
                open_out,
            )
            # The two paired halves carry the same distinction.
            self.assertIn(
                "still open: oldest emitted 2026-07-31; newest: 2026-07-31; "
                "emitted on 1 distinct days",
                closed_out,
            )
            self.assertIn(
                "already closed: oldest closed 2026-08-03; newest: 2026-08-03; "
                "closed on 1 distinct days",
                open_out,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_listing_is_byte_identical_on_an_unchanged_tree(self) -> None:
        """No clock, no `mtime`, no Git call: two runs cannot differ."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.closable_tree(root)

            first = self.run_guard(root, "closed")
            second = self.run_guard(root, "closed")

            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(first.stdout, second.stdout)


class GateScopeDeclarationTests(unittest.TestCase):
    """Every test in this module says, on itself, which gate runs it.

    Declaration is per method rather than per class here on purpose. `IMPL-2` of
    `…-0800-gate-readers-run-whole-impl-guide-20260904-0820.md`: a class-level
    default on `FindingGuardTests` would make a test added tomorrow silently
    `whole-tree` — the one direction that removes a per-artifact check from the
    staged gate without anything going red. Undeclared runs in **both** gates, so a
    method that declares nothing costs signal nowhere and the census below is what
    names it.
    """

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_no_live_subject_reader_here_is_declared_whole_tree(self) -> None:
        """The dangerous direction, closed by derivation rather than by a list.

        Measured while writing `IMPL-2`: moving
        `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` from
        `corpus-sweep` to `whole-tree` left the census and the selection assertions
        **green** while silently removing the module's only per-report defect check
        from the staged gate. That is exactly the failure this guide exists to end,
        so it is now a red test.

        The subject is derived from this module's own AST — every test whose body
        reaches a helper that reads live repository state — so a sweep written
        tomorrow is swept in without anyone adding its name here, and a rename of a
        helper reddens the floor instead of emptying the rule in silence.
        """
        readers = {
            "corpus_subject_paths",
            "staged_subject_paths",
            "tracked_markdown_paths",
            "tracked_markdown_reads",
            "tracked_markdown_texts",
        }
        module = ast.parse(Path(__file__).read_text(encoding="utf-8"))
        live: dict[str, set[str]] = {}
        for klass in module.body:
            if not isinstance(klass, ast.ClassDef):
                continue
            for method in klass.body:
                if not isinstance(
                    method, ast.FunctionDef | ast.AsyncFunctionDef
                ) or not method.name.startswith("test_"):
                    continue
                called = {
                    node.func.id
                    for node in ast.walk(method)
                    if isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id in readers
                }
                if called:
                    live[f"{klass.name}.{method.name}"] = called

        self.assertGreaterEqual(
            len(live),
            6,
            "the AST walk found almost no live-subject reader, so this rule is "
            f"about to pass over nothing; it looks for calls to {sorted(readers)}",
        )
        by_name = {
            f"{type(case).__name__}.{case._testMethodName}": case
            for case in module_test_cases(__name__)
        }
        misdeclared = sorted(
            name
            for name in live
            if name in by_name
            and STAGED_ARTIFACT_SCOPE not in gate_scopes_running(by_name[name])
        )
        self.assertEqual(
            misdeclared,
            [],
            f"these tests read live repository state through {sorted(readers)} but "
            f"declare {WHOLE_TREE_SCOPE!r}, which removes them from the staged gate "
            f"in silence; a live-subject reader is {STAGED_ARTIFACT_SCOPE!r} or "
            f"{CORPUS_SWEEP_SCOPE!r}",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_test_declares_exactly_one_gate_class(self) -> None:
        cases = module_test_cases(__name__)
        self.assertEqual(
            len(cases),
            len({case.id() for case in cases}),
            "two tests share an id, so this census counts one of them twice",
        )
        undeclared = sorted(
            case.id() for case in cases if not declared_gate_scopes(case)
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
            case.id(): sorted(declared_gate_scopes(case))
            for case in cases
            if len(set(declared_gate_scopes(case))) > 1
        }
        self.assertEqual(
            doubled,
            {},
            "a test declared in both classes is a defect, not a licence to run twice",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_each_selection_is_its_declared_class_and_no_selection_is_everything(
        self,
    ) -> None:
        loader = unittest.TestLoader()
        module = sys.modules[__name__]
        everything = {case.id() for case in module_test_cases(__name__)}
        selections: dict[str, set[str]] = {}
        for scope in sorted(GATE_SELECTORS):
            with patch.dict(os.environ, {GATE_SCOPE_ENVIRONMENT: scope}):
                selections[scope] = {
                    case.id()
                    for case in flatten_suite(loader.loadTestsFromModule(module))
                }
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop(GATE_SCOPE_ENVIRONMENT, None)
            unselected = {
                case.id() for case in flatten_suite(loader.loadTestsFromModule(module))
            }

        self.assertEqual(
            unselected, everything, "an unset selector must run everything"
        )
        self.assertEqual(
            selections[STAGED_ARTIFACT_SCOPE] | selections[WHOLE_TREE_SCOPE],
            everything,
            "every test lands in at least one gate",
        )
        self.assertLess(
            len(selections[STAGED_ARTIFACT_SCOPE]),
            len(everything),
            "the staged gate still runs this whole module",
        )
        sweeps = {
            case.id()
            for case in module_test_cases(__name__)
            if declared_gate_scopes(case) == (CORPUS_SWEEP_SCOPE,)
        }
        self.assertTrue(sweeps, "the corpus-sweep class is empty")
        self.assertEqual(
            selections[STAGED_ARTIFACT_SCOPE] & selections[WHOLE_TREE_SCOPE],
            sweeps,
            "the only tests both gates run are the declared corpus sweeps, which "
            "read the whole corpus in one gate and the staged subject in the other",
        )
        for scope, selected in selections.items():
            with self.subTest(scope=scope):
                self.assertTrue(selected, f"the {scope} selection is empty")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_bound_subject_narrows_the_corpus_before_a_single_document_is_parsed(
        self,
    ) -> None:
        """The narrowing is at the path list, which is what keeps the cost bounded.

        `OP-02` measured the redundancy as the parse rather than the read, so a
        sweep narrowed only at its own loop would still pay for the whole corpus.
        This asserts the subject the cached stages are keyed on, not a sweep's
        verdict — the verdicts are asserted by the sweeps themselves.
        """
        tracked = tracked_markdown_paths()
        self.assertIn("CLAUDE.md", tracked)

        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop(GATE_SCOPE_ENVIRONMENT, None)
            os.environ.pop(STAGED_SUBJECT_ENVIRONMENT, None)
            self.assertEqual(corpus_subject_paths(), tracked)
            self.assertTrue(sweeping_the_whole_corpus())

        with patch.dict(
            os.environ, {STAGED_SUBJECT_ENVIRONMENT: json.dumps(["CLAUDE.md"])}
        ):
            self.assertEqual(corpus_subject_paths(), ("CLAUDE.md",))
            self.assertFalse(sweeping_the_whole_corpus())
            self.assertEqual(
                [relative for relative, *_ in tracked_markdown_reads()], ["CLAUDE.md"]
            )

        # Membership is by exact record, never by prefix, and a subject this module
        # cannot speak about is a worded skip rather than an empty green sweep.
        with (
            patch.dict(
                os.environ, {STAGED_SUBJECT_ENVIRONMENT: json.dumps(["CLAUDE.md.bak"])}
            ),
            self.assertRaises(unittest.SkipTest) as refusal,
        ):
            corpus_subject_paths()
        self.assertIn("CLAUDE.md.bak", str(refusal.exception))
        self.assertIn(CORPUS_SWEEP_SCOPE, str(refusal.exception))


if __name__ == "__main__":
    unittest.main()
