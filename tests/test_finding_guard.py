from __future__ import annotations

import ast
import functools
import importlib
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

from tests.artifact_layout import identity
from tests.gate_scope import (
    CORPUS_SWEEP_SCOPE,
    E2E_LEVEL,
    GATE_SCOPE_ENVIRONMENT,
    GATE_SELECTORS,
    PROSE_CONTRACT_SUBJECT,
    STAGED_ARTIFACT_SCOPE,
    STAGED_SUBJECT_ENVIRONMENT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    declared_gate_scopes,
    flatten_suite,
    gate_document_subjects,
    gate_scope,
    gate_scope_load_tests,
    gate_scopes_running,
    module_test_cases,
    narrow_to_staged_subject,
    staged_subject_paths,
    sweeping_the_whole_corpus,
    test_level,
)
from tests.support import load_guard


ROOT = Path(__file__).resolve().parents[1]

GUARD = load_guard("finding_guard")


# `OP-01` (`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`):
# this module is the reader every substantive staged role runs, so it was the largest
# single block a one-file subject paid for — 281 tests, whole, for one staged artifact.
# The declaration each test now carries is what the selector reads; the mechanism
# itself lives in `tests/gate_scope.py` and is deliberately not copied here.
#
# IMPL-24 (`…-2147-verify-report-20260907-0845.md#IV-02`, the durable half):
# `IMPL-5`'s shard split moved `FindingGuardTestsShard2` into
# `tests/test_finding_guard_2.py` with no re-export from this module, so a `Read how`
# cell naming it by attribute here would raise `AttributeError`. Re-exported below by
# plain module-level assignment, mirroring `tests/test_report_content_contract.py`'s
# own `ShardTwoReExportTests` repair. Default module-loading would otherwise collect
# the re-exported class here too and run it twice — once here, once in its own
# module — so `load_tests` drops every collected test whose class is not natively
# `__module__ == __name__` before delegating to the shared gate-scope selector.
def load_tests(
    loader: unittest.TestLoader,
    standard_tests: unittest.TestSuite,
    pattern: str | None,
) -> unittest.TestSuite:
    native = unittest.TestSuite()
    for test in flatten_suite(standard_tests):
        if type(test).__module__ == __name__:
            native.addTest(test)
    return gate_scope_load_tests()(loader, native, pattern)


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


LIFECYCLE_DOCUMENT_PREFIX = "docs/"


def corpus_subject_paths() -> tuple[str, ...]:
    """What this run's `corpus-sweep` checks read: shipped Markdown plus one document.

    Operator decisions D1-A, D2-A and D3-A (2026-11-27): the shipped Markdown — every
    tracked `*.md` outside `docs/`, the skills, references, `CLAUDE.md` and the frozen
    fixtures — stays the parser's subject, while the committed lifecycle corpus under
    `docs/` is read as exactly one document: the newest by its own minute stamp
    (`tests.gate_scope.gate_document_subjects`). The historical corpus is never swept.

    `OP-01` (`…-0800-gate-readers-run-whole.md`): in the staged gate the subject is the
    staged path alone. The narrowing has to happen **here**, at the path list, and not
    at the far end of the three cached stages below: `OP-02` measured the redundancy as
    the *parse*, so narrowing after `_read_markdown` would hand the cost back.

    A bound subject naming no tracked `*.md` raises `SkipTest` naming the paths and
    the class: never an empty green sweep. A tracked path deleted from the work tree
    is not a subject, because there is no text to parse.
    """

    tracked = tuple(
        path for path in tracked_markdown_paths() if (ROOT / path).is_file()
    )
    staged = staged_subject_paths()
    if staged is None:
        shipped = tuple(
            path for path in tracked if not path.startswith(LIFECYCLE_DOCUMENT_PREFIX)
        )
        newest = gate_document_subjects(
            [
                (path, path)
                for path in tracked
                if path.startswith(LIFECYCLE_DOCUMENT_PREFIX)
            ],
            role="lifecycle document under docs/",
            staged=None,
        )
        return shipped + tuple(path for path, _ in newest)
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


class _FindingGuardSupport:
    """Shared fixture helpers for every `FindingGuardTests` shard.

    Extracted so a shard never subclasses `FindingGuardTests` itself —
    `ClosedSideListingTests` already documents why: subclassing the test
    class would inherit its whole suite and re-run it under a second name.
    """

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
        (root / "docs/audits").parent.mkdir(parents=True, exist_ok=True)
        os.symlink(root / "real-audits", root / "docs/audits")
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
                f"{identity('docs/impl-guides/guide.md#IMPL-01')}; reopening a verified card "
                "requires an IV finding row naming it"
            ],
        )

    def open_refs(self, analysis: object) -> list[str]:
        return [finding for _, finding, _ in GUARD.open_findings(analysis)]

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

    def sole_card_tree(self, root: Path, outcome: str = "partial") -> None:
        """The graph `…-2115.md#OP-01` is in: one planning card, and it is `partial`."""
        self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
        self.write(root, "docs/impl-guides/sole-card-guide.md", SOLE_CARD_GUIDE)
        self.write(
            root,
            "docs/impl-guides/sole-card-verify.md",
            SOLE_CARD_VERIFICATION.format(outcome=outcome),
        )

    def landed_root(self, root: Path, extra: str = "") -> str:
        """A repo with one real commit, whose short SHA a `landed` row can name."""
        self.init_git(root)
        self.write(root, "docs/audits/review.md", DECIDABLE_SOURCE)
        if extra:
            self.write(root, "docs/impl-guides/guide.md", extra)
        self.git(root, "add", "-A")
        self.git(root, "commit", "-qm", "seed")
        return self.git(root, "rev-parse", "--short=8", "HEAD").stdout.strip()

    def effects(self, root: Path, relative: str) -> list[str]:
        """The subject refs the parser actually registered for one artifact.

        Every negative test below asserts on this as well as on the message: a
        refused row must record nothing, or the refusal doubles as the coverage
        it was refusing.
        """
        artifact = GUARD.parse_artifact(root, root / relative)
        return artifact.effects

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


@test_level(E2E_LEVEL)
class LegacyCardGrammarTests(_FindingGuardSupport, unittest.TestCase):
    PRODUCTION_GUIDE = """# Production composition

## Implementation cards

### IMPL-01 — Prepare production composition
- Source: `docs/audits/operator-findings-20260906-0010-production-composition.md#OP-01`

### IMPL-02 — Complete production composition
- Source: `docs/audits/operator-findings-20260906-0010-production-composition.md#OP-02`
- Dependencies: IMPL-01

## Handoff
- Source: `docs/audits/operator-findings-20260906-0010-production-composition.md`
- Scope: `docs/audits/operator-findings-20260906-0010-production-composition.md#OP-01`, `docs/audits/operator-findings-20260906-0010-production-composition.md#OP-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/production-composition-impl-guide-20260906-0025.md`
"""

    NEUTRAL_ACCOUNT_GUIDE = """# Neutral account

### IMPL-01 — Preserve a neutral account
- Source: `docs/impl-guides/operator-findings-20260831-1007-buildable-brands-and-account-surface-impl-guide-20260831-1055-verify-report-20260831-1810.md#IV-01`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260831-1007-buildable-brands-and-account-surface-impl-guide-20260831-1055-verify-report-20260831-1810.md`
- Scope: `docs/impl-guides/operator-findings-20260831-1007-buildable-brands-and-account-surface-impl-guide-20260831-1055-verify-report-20260831-1810.md#IV-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/neutral-account-IV-01-impl-guide-20260906-0010.md`
"""

    SOURCE_REPORT = """# Review

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| CR-01 | high | behavior | first finding |
| CR-02 | medium | behavior | second finding |

## Handoff
- Source: `operator request`
- Scope: CR-01, CR-02
- State: `reviewed`
- Evidence: `fixture`
- Next: `/impl-guide docs/audits/review.md`
"""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_consumer_guide_shapes_parse_with_their_exact_sources(self) -> None:
        fixtures = (
            (
                "docs/impl-guides/production-composition-impl-guide-20260906-0025.md",
                self.PRODUCTION_GUIDE,
                {
                    "IMPL-01": (
                        "docs/audits/operator-findings-20260906-0010-production-composition.md#OP-01",
                    ),
                    "IMPL-02": (
                        "docs/audits/operator-findings-20260906-0010-production-composition.md#OP-02",
                    ),
                },
            ),
            (
                "docs/impl-guides/neutral-account-IV-01-impl-guide-20260906-0010.md",
                self.NEUTRAL_ACCOUNT_GUIDE,
                {
                    "IMPL-01": (
                        "docs/impl-guides/operator-findings-20260831-1007-buildable-brands-and-account-surface-impl-guide-20260831-1055-verify-report-20260831-1810.md#IV-01",
                    )
                },
            ),
            (
                "docs/impl-guides/chained-verify-report-replan-impl-guide-20261020-2240.md",
                self.NEUTRAL_ACCOUNT_GUIDE,
                {
                    "IMPL-01": (
                        "docs/impl-guides/operator-findings-20260831-1007-buildable-brands-and-account-surface-impl-guide-20260831-1055-verify-report-20260831-1810.md#IV-01",
                    )
                },
            ),
        )
        for path, content, expected in fixtures:
            with self.subTest(path=path), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write(root, path, content)

                artifact = GUARD.parse_artifact(root, root / path)
                staged, _shape = GUARD._artifact_from_text(path, content)

                self.assertEqual(artifact.errors, [])
                self.assertEqual(staged.errors, [])
                self.assertEqual(
                    {
                        card.key.rsplit("#", 1)[1]: card.sources
                        for card in artifact.cards
                    },
                    expected,
                )
                self.assertEqual(
                    [(card.key, card.sources) for card in staged.cards],
                    [(card.key, card.sources) for card in artifact.cards],
                )

    def legacy_guide(self, cards: str, scope: str) -> str:
        return f"""# Legacy guide

{cards}

## Handoff
- Source: `docs/audits/review.md`
- Scope: {scope}
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/legacy-guide.md`
"""

    def local_production_guide(self) -> str:
        guide = (
            self.PRODUCTION_GUIDE.replace(
                "docs/audits/operator-findings-20260906-0010-production-composition.md#OP-01",
                "docs/audits/review.md#CR-01",
            )
            .replace(
                "docs/audits/operator-findings-20260906-0010-production-composition.md#OP-02",
                "docs/audits/review.md#CR-02",
            )
            .replace(
                "docs/audits/operator-findings-20260906-0010-production-composition.md",
                "docs/audits/review.md",
            )
        )
        for root in ("docs/audits/", "docs/plumbrule/audits/"):
            guide = guide.replace(root, identity("docs/audits") + "/")
        for root in ("docs/impl-guides/", "docs/plumbrule/impl-guides/"):
            guide = guide.replace(root, identity("docs/impl-guides") + "/")
        return guide

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_legacy_refusals_name_cards_and_plan_no_sources(self) -> None:
        source_one = "- Source: `docs/audits/review.md#CR-01`"
        source_two = "- Source: `docs/audits/review.md#CR-02`"
        fixtures = (
            (
                "mixed",
                self.legacy_guide(
                    "### IMPL-01: Current grammar\n**Source:** `docs/audits/review.md#CR-01`\n\n"
                    "### IMPL-02 — Legacy grammar\n- Source: `docs/audits/review.md#CR-02`",
                    "`docs/audits/review.md#CR-01`, `docs/audits/review.md#CR-02`",
                ),
                "IMPL-02",
                "IMPL-02",
            ),
            (
                "duplicate",
                self.legacy_guide(
                    f"### IMPL-01 — First\n{source_one}\n\n### IMPL-01 — Second\n{source_two}",
                    "`docs/audits/review.md#CR-01`, `docs/audits/review.md#CR-02`",
                ),
                "IMPL-01",
                "IMPL-01",
            ),
            (
                "missing-source",
                self.legacy_guide(
                    "### IMPL-01 — Missing source", "`docs/audits/review.md#CR-01`"
                ),
                "IMPL-01",
                "IMPL-01",
            ),
            (
                "two-sources",
                self.legacy_guide(
                    f"### IMPL-01 — Two source bullets\n{source_one}\n{source_two}",
                    "`docs/audits/review.md#CR-01`, `docs/audits/review.md#CR-02`",
                ),
                "IMPL-01",
                "IMPL-01",
            ),
            (
                "inexact-source",
                self.legacy_guide(
                    "### IMPL-01 — Inexact source\n- Source: CR-01 of the review",
                    "`docs/audits/review.md#CR-01`",
                ),
                "IMPL-01",
                "IMPL-01",
            ),
            (
                "abbreviated-source",
                self.legacy_guide(
                    "### IMPL-01 — Abbreviated source\n- Source: `#CR-01`",
                    "`docs/audits/review.md#CR-01`",
                ),
                "IMPL-01",
                "IMPL-01",
            ),
            (
                "card-ref-source",
                self.legacy_guide(
                    "### IMPL-01 — Card ref source\n- Source: `docs/impl-guides/legacy-guide.md#IMPL-01`",
                    "`docs/audits/review.md#CR-01`",
                ),
                "IMPL-01",
                "IMPL-01",
            ),
            (
                "grouped-source",
                self.legacy_guide(
                    "### IMPL-01 — Grouped source\n- Source: `docs/audits/review.md#{CR-01,CR-02}`",
                    "`docs/audits/review.md#{CR-01,CR-02}`",
                ),
                "IMPL-01",
                "IMPL-01",
            ),
            (
                "two-refs",
                self.legacy_guide(
                    "### IMPL-01 — Two refs\n- Source: `docs/audits/review.md#CR-01`, `docs/audits/review.md#CR-02`",
                    "`docs/audits/review.md#CR-01`, `docs/audits/review.md#CR-02`",
                ),
                "IMPL-01",
                "IMPL-01",
            ),
            (
                "contradicting-fields",
                self.legacy_guide(
                    f"### IMPL-01 — Contradicting sources\n{source_one}\n**Source:** `docs/audits/other.md#CR-02`",
                    "`docs/audits/review.md#CR-01`",
                ),
                "IMPL-01",
                "IMPL-01",
            ),
        )
        for name, content, refused_id, source_id in fixtures:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                path = "docs/impl-guides/legacy-guide.md"
                self.write(root, path, content)

                artifact = GUARD.parse_artifact(root, root / path)

                self.assertTrue(
                    any(refused_id in error for error in artifact.errors),
                    artifact.errors,
                )
                refused = [
                    card
                    for card in artifact.cards
                    if card.key.endswith(f"#{source_id}")
                ]
                self.assertTrue(refused)
                self.assertTrue(all(card.sources == () for card in refused))

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = "docs/impl-guides/legacy-guide.md"
            self.write(root, "docs/audits/review.md", self.SOURCE_REPORT)
            mismatch = self.legacy_guide(
                "### IMPL-01 — Scope mismatch\n- Source: `docs/audits/review.md#CR-02`",
                "`docs/audits/review.md#CR-01`",
            )
            self.write(root, path, mismatch)

            errors = GUARD.analyze(root).errors

            self.assertTrue(
                any(path in error and "IMPL-01" in error for error in errors), errors
            )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = "docs/impl-guides/legacy-guide.md"
            source_one = self.SOURCE_REPORT.replace(
                "| CR-02 | medium | behavior | second finding |\n", ""
            ).replace("CR-01, CR-02", "CR-01")
            self.write(root, "docs/audits/review.md", source_one)
            unknown = self.legacy_guide(
                "### IMPL-01 — Unknown finding\n- Source: `docs/audits/review.md#CR-02`",
                "`docs/audits/review.md#CR-02`",
            )
            self.write(root, path, unknown)

            errors = GUARD.analyze(root).errors

            self.assertTrue(
                any(
                    "legacy-guide.md#IMPL-01: missing source finding" in error
                    for error in errors
                ),
                errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_non_guide_role_shapes_do_not_mint_legacy_cards(self) -> None:
        legacy = "### IMPL-01 — A section, not a card\n- Source: `docs/audits/review.md#CR-01`\n"
        handoff = """## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#CR-01`
- State: `reviewed`
- Evidence: `fixture`
- Next: `none`
"""
        role_shapes = (
            "## Card results\n| Card | Outcome |\n|---|---|\n",
            "## Card verification\n| Card | Outcome |\n|---|---|\n",
            "## Findings\n| ID | Severity | Area | Finding |\n|---|---|---|---|\n| CR-01 | high | behavior | finding |\n",
            "## Finding decisions\n| Finding | Decision |\n|---|---|\n",
            "## Finding projection\n| Finding | Evidence |\n|---|---|\n",
            "## Expected effects\n| Finding | Observable | Read how | Value at emission |\n|---|---|---|---|\n",
        )
        fixtures = [
            (f"role-{index}", f"# Report\n\n{legacy}\n{handoff}\n{shape}")
            for index, shape in enumerate(role_shapes)
        ]
        fixtures.append(("handoff-less", f"# Document\n\n{legacy}"))
        for name, content in fixtures:
            with self.subTest(shape=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                path = "docs/impl-guides/document.md"
                self.write(root, path, content)

                artifact = GUARD.parse_artifact(root, root / path)

                self.assertEqual(artifact.cards, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_open_attributes_valid_legacy_cards_and_refuses_mixed_grammar(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", self.SOURCE_REPORT)
            self.write(
                root,
                "docs/impl-guides/legacy-guide.md",
                self.local_production_guide(),
            )

            opened = self.run_guard(root, "open")

            self.assertEqual(opened.returncode, 0, opened.stdout + opened.stderr)
            for finding, card in (
                (identity("docs/audits/review.md#CR-01"), "IMPL-01"),
                (identity("docs/audits/review.md#CR-02"), "IMPL-02"),
            ):
                rows = [
                    line
                    for line in opened.stdout.splitlines()
                    if f"`{finding}`" in line
                ]
                self.assertEqual(len(rows), 1, opened.stdout)
                self.assertIn(
                    f"{identity('docs/impl-guides/legacy-guide.md#')}{card}", rows[0]
                )

            mixed = self.legacy_guide(
                "### IMPL-01: Current grammar\n**Source:** `docs/audits/review.md#CR-01`\n\n"
                "### IMPL-02 — Legacy grammar\n- Source: `docs/audits/review.md#CR-02`",
                "`docs/audits/review.md#CR-01`, `docs/audits/review.md#CR-02`",
            )
            self.write(root, "docs/impl-guides/legacy-guide.md", mixed)

            refused = self.run_guard(root, "open")

            self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
            self.assertIn("IMPL-02", refused.stdout + refused.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_accepts_a_committed_legacy_guide(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", self.SOURCE_REPORT)
            guide = self.local_production_guide()
            self.write(root, "docs/impl-guides/legacy-guide.md", guide)
            self.git(root, "add", "-A")
            self.git(root, "commit", "-qm", "commit legacy guide fixture")

            checked = self.run_guard(root, "check", "--base", "HEAD")

            self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)


@test_level(E2E_LEVEL)
class FindingGuardTests(_FindingGuardSupport, unittest.TestCase):
    @gate_scope(WHOLE_TREE_SCOPE)
    def test_inline_repair_bounds_test_removals_separately_from_production(
        self,
    ) -> None:
        named = "tools/a.py tests/test_a.py"
        production = ("2", "1", "tools/a.py")
        for removed in ("0", "1", "2", "3"):
            with self.subTest(removed=removed):
                test = ("12", removed, "tests/test_a.py")
                self.assertIsNone(GUARD.inline_repair_bound([production, test], named))
                self.assertIsNone(GUARD.inline_repair_bound([test], named))
        for rows in (
            [("1", "21", "tests/test_a.py")],
            [production, ("12", "4", "tests/test_a.py")],
            [("21", "4", "tests/test_a.py")],
            [("12", "4", "tests/test_b.py")],
            [("-", "-", "tests/test_a.py")],
            [("1", "0", "tests/test_b.py"), ("1", "1", "tests/test_c.py")],
            [("21", "1", "tools/a.py"), ("12", "3", "tests/test_a.py")],
            [("2", "21", "tools/a.py"), ("12", "3", "tests/test_a.py")],
        ):
            with self.subTest(rows=rows):
                self.assertIsNotNone(GUARD.inline_repair_bound(rows, named))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_naming_cells_preserve_prefix_related_cards(self) -> None:
        cards = {"IMPL-2", "IMPL-7", "IMPL-8", "IMPL-20"}
        cases = {
            "IMPL-2, IMPL-7, IMPL-8, IMPL-20": cards,
            "IMPL-20, IMPL-8, IMPL-7, IMPL-2": cards,
            "IMPL-2, IMPL-21": {"IMPL-2", "IMPL-21"},
            "IMPL-2, IMPL-2": {"IMPL-2"},
            "IMPL-2, IMPL-20 extra": set(),
            "see IMPL-2 for details": set(),
            "see `docs/impl-guides/guide.md#IMPL-2` for details": set(),
        }
        for cell, expected in cases.items():
            with self.subTest(cell=cell):
                self.assertEqual(expected, GUARD._naming_mentions(cell))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_prefix_related_card_names_license_both_downgrades(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            guide_path = "docs/impl-guides/guide.md"
            report_path = "docs/impl-guides/reverify.md"
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(
                root,
                guide_path,
                GUIDE.replace("IMPL-01", "IMPL-2").replace("IMPL-02", "IMPL-20"),
            )
            self.write(
                root,
                "docs/impl-guides/verify.md",
                VERIFIED.replace("IMPL-01", "IMPL-2").replace("IMPL-02", "IMPL-20"),
            )
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "verified prefix-related cards")

            report = (
                DOUBLE_DOWNGRADE.replace(
                    IV_ROW_FULL_REF,
                    "| IV-01 | critical | IMPL-2, IMPL-20 | regressed |",
                )
                .replace("IMPL-01", "IMPL-2")
                .replace("IMPL-02", "IMPL-20")
            )
            self.write(root, report_path, report)
            accepted = GUARD.analyze(root)
            self.assertEqual([], accepted.errors)
            self.assertEqual([], GUARD.guard_changes(root, "HEAD", accepted))

            self.write(
                root,
                report_path,
                report.replace("IMPL-2, IMPL-20 |", "IMPL-2, IMPL-20 regressed |"),
            )
            refused = GUARD.analyze(root)
            self.assertEqual([], refused.errors)
            self.assertEqual(
                [
                    f"{report_path}: downgrades verified {identity(f'{guide_path}#{card}')}; "
                    "reopening a verified card requires an IV finding row naming it"
                    for card in ("IMPL-2", "IMPL-20")
                ],
                GUARD.guard_changes(root, "HEAD", refused),
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_immutability_bullet_states_the_handoff_scope_the_guard_enforces(
        self,
    ) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        legacy_path = "docs/audits/legacy.md"
        guarded_path = history_report_path("absent-field")
        self.init_git(root)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, HISTORY_GUIDE_PATH, HISTORY_GUIDE)
        self.write(root, legacy_path, "# Legacy report\n\nNo five-field Handoff.\n")
        self.write(root, guarded_path, history_report("baseline"))
        self.git(root, "add", "--", "docs")
        self.git(root, "commit", "-qm", "source, guide and both reports")

        for path in (legacy_path, guarded_path):
            with (root / path).open("a", encoding="utf-8") as report:
                report.write("\nedited\n")
            self.git(root, "add", "--", path)

        status = self.git(
            root, "status", "--porcelain", "--", legacy_path, guarded_path
        ).stdout
        self.assertEqual(status, f"M  {legacy_path}\nM  {guarded_path}\n")
        check = self.run_guard(root, "check", "--base", "HEAD")
        self.assertEqual(check.returncode, 1, check.stderr)
        immutability_errors = [
            line
            for line in check.stderr.splitlines()
            if "committed lifecycle artifact is immutable" in line
        ]
        self.assertEqual(len(immutability_errors), 1)
        self.assertIn(
            f"{guarded_path}: committed lifecycle artifact is immutable",
            immutability_errors[0],
        )
        self.assertNotIn(legacy_path, "\n".join(immutability_errors))

        lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        guarantee = lifecycle.split("## Guarantee and boundary\n", 1)[1].split(
            "\n## ", 1
        )[0]
        lines = guarantee.splitlines()
        self.assertIn("`references/committed-artifact-repair.md`", guarantee)
        start = next(
            (
                index
                for index, line in enumerate(lines)
                if line.startswith("- a committed lifecycle artifact is immutable")
            ),
            None,
        )
        bullet_lines: list[str] = []
        if start is not None:
            for line in lines[start:]:
                if bullet_lines and "`references/committed-artifact-repair.md`" in line:
                    break
                if bullet_lines and not line.startswith("  "):
                    break
                bullet_lines.append(line)
        bullet = " ".join(" ".join(bullet_lines).split())
        expected = (
            "- a committed lifecycle artifact is immutable — corrections create a new "
            "linked file. Legacy documents without the five-field Handoff remain readable "
            "but are outside automatic state."
        )
        self.assertEqual(bullet, expected)
        self.assertEqual(
            " ".join(lifecycle.split()).count(
                "Legacy documents without the five-field Handoff"
            ),
            1,
        )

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
                        identity("docs/audits/review.md#CR-02"),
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
                frozenset({identity(direct_iv), identity(origin_op)}),
            ),
            (
                "abstaining exact pair",
                (direct_iv, origin_op),
                "not checked",
                frozenset({identity(direct_iv), identity(origin_op)}),
            ),
            (
                "blocked exact pair",
                (direct_iv, origin_op),
                "blocked",
                frozenset({identity(direct_iv), identity(origin_op)}),
            ),
            (
                "foreign-to-IV origin-only card",
                (origin_op,),
                "verified",
                frozenset({identity(direct_iv)}),
            ),
            (
                "foreign-to-origin IV-only card",
                (direct_iv,),
                "verified",
                frozenset({identity(origin_op)}),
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
                [
                    [
                        identity("docs/audits/review.md#CR-01"),
                        identity("docs/audits/review.md#CR-02"),
                    ]
                ],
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
                        identity("docs/audits/review.md#CR-01"),
                        identity("docs/impl-guides/guide.md#IMPL-01"),
                    ),
                    ("unplanned", identity("docs/audits/review.md#CR-02"), "no guide"),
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
            self.assertIn(
                identity("docs/audits/archive/nested.md#CR-77"), analysis.findings
            )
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
                    ("not attempted", identity("docs/audits/review.md#CR-01")),
                    ("not attempted", identity("docs/audits/review.md#CR-02")),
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
            self.assertIn(identity(finding), self.open_refs(hidden))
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
            self.assertNotIn(identity(finding), self.open_refs(control))
            verification = next(
                artifact
                for artifact in control.artifacts
                if artifact.path == "docs/impl-guides/verify.md"
            )
            self.assertEqual(verification.verifications, {identity(target): "verified"})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_inline_hidden_verification_with_escaped_backticks_closes_nothing(
        self,
    ) -> None:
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
        escaped_tick = "\\" + "`"
        hidden_comment = "<" + "!-- " + target + " --" + ">"
        hidden_cell = escaped_tick + hidden_comment + escaped_tick
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guideA.md", GUIDE_A)
            self.write(
                root,
                "docs/impl-guides/verify.md",
                report(
                    f"| {hidden_cell} | verified | hidden |",
                    "`hidden verification fixture`",
                ),
            )

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                self.open_refs(analysis),
                [identity(finding), identity("docs/audits/review.md#CR-02")],
            )
            verification = next(
                artifact
                for artifact in analysis.artifacts
                if artifact.path == "docs/impl-guides/verify.md"
            )
            self.assertEqual(verification.verifications, {})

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
                analysis.artifacts[0].effects, [identity("docs/audits/review.md#CR-01")]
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

    @gate_scope(WHOLE_TREE_SCOPE)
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

    @gate_scope(WHOLE_TREE_SCOPE)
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
                analysis.cards[identity("docs/impl-guides/guide.md#IMPL-01")].sources,
                (identity("docs/audits/review.md#CR-01"),),
            )
            self.assertEqual(
                [ref for _state, ref, _by in GUARD.open_findings(analysis)],
                [identity("docs/audits/review.md#CR-02")],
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
                    analysis.cards[
                        identity("docs/impl-guides/guide.md#IMPL-01")
                    ].sources,
                    (
                        identity("docs/audits/review.md#CR-01"),
                        identity("docs/audits/review.md#CR-02"),
                    ),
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
                identity("docs/audits/review.md#CR-01"),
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
                second.verifications,
                {identity("docs/impl-guides/guide.md#IMPL-01"): "verified"},
            )
            self.assertEqual(
                [ref for _state, ref, _by in GUARD.open_findings(analysis)],
                [identity("docs/audits/review.md#CR-02")],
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
                    identity("docs/impl-guides/guide.md#IMPL-01"): "verified",
                    identity("docs/impl-guides/guide.md#IMPL-02"): "verified",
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
                        {identity("docs/impl-guides/guide.md#IMPL-01"): "verified"},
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
                {identity("docs/impl-guides/guide.md#IMPL-01"): "verified"},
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
                {identity("docs/impl-guides/guide.md#IMPL-01"): "verified"},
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

    @gate_scope(WHOLE_TREE_SCOPE)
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
                {identity("docs/impl-guides/guide.md#IMPL-01"): "verified"},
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
                len(corpus), 100, "the corpus sweep found almost nothing"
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
            self.assertGreater(live, 10, "the sweep saw no live lifecycle heading")
            self.assertGreater(quoted_count, 10, "the sweep saw no quoted one")
            self.assertGreaterEqual(
                len(compared),
                20,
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
                len(corpus), 100, "the corpus sweep found almost nothing"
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
                shown_lines, 10_000, "the sweep read almost no live line"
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
                len(corpus), 100, "the corpus sweep found almost nothing"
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
            self.assertGreater(ranges, 100, "the sweep found almost no quoted block")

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
            {identity("docs/impl-guides/guide.md#IMPL-01"): "verified"},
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
                len(corpus), 100, "the corpus sweep found almost nothing"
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
            self.assertGreater(read_lines, 20_000, "the sweep read almost no line")
            self.assertGreater(
                quoted_lines, 1_000, "the sweep saw almost no quoted line"
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reader_cache_reuses_parse_and_isolates_results(self) -> None:
        document = "cached ~~hidden~~ text\n\n```\nquoted\n```\n"
        same_text = document.encode().decode()
        with patch.object(GUARD, "_read_markdown", wraps=GUARD._read_markdown) as parse:
            source, visible, quoted = GUARD._reader_visible(document)
            expected = source.copy(), visible.copy(), quoted.copy()
            source[0] = "changed source"
            visible[0] = "changed visible line"
            quoted.clear()

            self.assertEqual(GUARD._reader_visible(same_text), expected)
            self.assertEqual(parse.call_count, 1)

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
    def test_reader_visible_keeps_comment_text_inside_a_code_span(self) -> None:
        comment = "<" + "!-- quoted --" + ">"
        cell = "`" + comment + "`"
        row = f"| {cell} | note |"

        source, visible, _quoted = GUARD._reader_visible(row)

        self.assertEqual(visible, source)
        self.assertEqual(len(visible[0]), len(source[0]))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reader_visible_keeps_strikethrough_text_inside_a_code_span(self) -> None:
        pair = "~" * 2
        code = "`" + pair + "x" + pair + "`"
        document = f"A {code} stays visible."

        source, visible, _quoted = GUARD._reader_visible(document)

        self.assertEqual(visible, source)
        self.assertEqual(len(visible[0]), len(source[0]))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reader_visible_masks_constructs_between_escaped_backticks(self) -> None:
        escaped_tick = "\\" + "`"
        comment = "<" + "!-- IMPL-9 --" + ">"
        pair = "~" * 2
        struck = pair + "IMPL-9" + pair
        document = "\n".join(
            (
                "a " + escaped_tick + comment + escaped_tick + " b",
                "c " + escaped_tick + struck + escaped_tick + " d",
            )
        )

        source, visible, _quoted = GUARD._reader_visible(document)

        expected = [
            "a " + escaped_tick + " " * len(comment) + escaped_tick + " b",
            "c " + escaped_tick + " " * len(struck) + escaped_tick + " d",
        ]
        self.assertEqual(visible, expected)
        self.assertEqual(
            [len(line) for line in visible], [len(line) for line in source]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reader_visible_keeps_a_span_after_even_backslashes(self) -> None:
        even_backslashes = "\\" * 2
        comment = "<" + "!-- IMPL-9 --" + ">"
        code = even_backslashes + "`" + comment + "`"

        source, visible, _quoted = GUARD._reader_visible(code)

        self.assertEqual(visible, source)
        self.assertEqual(len(visible[0]), len(source[0]))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reader_visible_does_not_pair_comments_across_code_spans(self) -> None:
        comment_open = "<" + "!--"
        comment_close = "--" + ">"
        opening = "`" + comment_open + " inside`"
        heading = "### IMPL-1: Keep this live card"
        closing = "`" + comment_close + "`"
        document = "\n".join((opening, heading, closing))

        source, visible, _quoted = GUARD._reader_visible(document)

        self.assertEqual(visible, source)
        self.assertEqual(visible[1], heading)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reader_visible_still_masks_comments_and_strikes_outside_code(self) -> None:
        pair = "~" * 2
        comment = "<" + "!-- hidden " + pair + " --" + ">"
        struck = pair + "withdrawn" + pair
        document = "before " + comment + " between " + struck + " after"

        source, visible, _quoted = GUARD._reader_visible(document)

        expected = (
            "before " + " " * len(comment) + " between " + " " * len(struck) + " after"
        )
        self.assertEqual(visible, [expected])
        self.assertEqual(len(visible[0]), len(source[0]))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_reader_visible_matches_backtick_run_length_within_each_paragraph(
        self,
    ) -> None:
        tick = "`"
        comment = "<" + "!-- hidden --" + ">"
        code = tick * 2 + "a" + tick + "b" + tick * 3 + "c" + tick * 2
        document = code + " " + comment

        source, visible, _quoted = GUARD._reader_visible(document)

        self.assertEqual(visible, [code + " " + " " * len(comment)])
        self.assertEqual(len(visible[0]), len(source[0]))

        unmatched = "first " + tick + " unmatched\n\n" + comment
        source, visible, _quoted = GUARD._reader_visible(unmatched)

        self.assertEqual(
            visible, ["first " + tick + " unmatched", "", " " * len(comment)]
        )
        self.assertEqual(
            [len(line) for line in visible], [len(line) for line in source]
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
            [identity("docs/impl-guides/guide.md#IMPL-1")],
        )
        self.assertEqual(
            artifact.cards[0].sources, (identity("docs/audits/review.md#CR-01"),)
        )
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
                len(corpus), 100, "the corpus sweep found almost nothing"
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
            if message
            and relative.endswith(("SKILL.md", "references/toolkit-defect-report.md"))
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
            "a file without a report template is refused; check it is not an artifact",
        )


@test_level(E2E_LEVEL)
class NamingMentionsEdgeCellTests(unittest.TestCase):
    @gate_scope(WHOLE_TREE_SCOPE)
    def test_naming_mentions_matches_reader_visible_on_commonmark_edge_cells(
        self,
    ) -> None:
        edge_cells = (
            " \tIMPL-1",
            "  \tIMPL-1",
            "   \tIMPL-1",
            ">     IMPL-1",
            "-     IMPL-1",
            "*     IMPL-1",
            "+     IMPL-1",
            "> ```IMPL-1",
            "- ```IMPL-1",
        )
        for cell in edge_cells:
            with self.subTest(cell=cell):
                _source, visible_lines, quoted = GUARD._reader_visible(cell)
                visible = "\n".join(GUARD._drop_quoted(visible_lines, quoted))
                expected = set(GUARD.ANY_ID.findall(visible))
                self.assertEqual(set(), expected)
                self.assertEqual(expected, GUARD._naming_mentions(cell))


#: Run in a *fresh* interpreter, because that is the only place the pool route is
#: reachable from this suite: `load_guard` registers the guard under a name no
#: spawned child can import, so an in-process pool would refuse itself (which is
#: its own test below). `-c` also keeps `spawn` from re-importing a `__main__`,
#: so the program never needs its own guard. It runs the same corpus twice —
#: once with the shipped threshold, once with the threshold raised out of reach
#: — and reports whether the pool was actually constructed and whether the two
#: routes agree on the artifacts and the errors.
PARSE_ROUTE_DIFFERENTIAL = """
import json, sys
sys.path.insert(0, {root!r})
import references.finding_guard as FG
from pathlib import Path

root = Path({corpus!r})
constructed = []
original = FG.ProcessPoolExecutor


def recording(*args, **kwargs):
    constructed.append(True)
    return original(*args, **kwargs)


FG.ProcessPoolExecutor = recording
pooled = FG.analyze(root)
FG.ProcessPoolExecutor = original
FG._PARALLEL_PARSE_MINIMUM = 10 ** 9
serial = FG.analyze(root)
print(json.dumps({{
    "pool_constructed": bool(constructed),
    "artifacts_equal": pooled.artifacts == serial.artifacts,
    "errors_equal": pooled.errors == serial.errors,
    "artifacts": len(pooled.artifacts),
    "findings": sorted(
        f"{{a.path}}#{{f}}" for a in pooled.artifacts for f in a.findings
    )[:2],
}}))
"""


@test_level(E2E_LEVEL)
class CorpusParseFanOutTests(unittest.TestCase):
    """`analyze` parses across processes and answers exactly as it did serially.

    `OP-04` (`…-20260907-1910-round-15-package.md`) asked for the ~13 s
    whole-corpus parse attacked without touching the rule that makes it whole.
    The fan-out is therefore only ever a **cost** route: these tests pin that
    both routes return the same parse, that anything which stops the pool
    returns the serial one rather than a smaller answer, and that the two ways
    a pool can be wrong here — a child opening its own pool, and a module name
    a child cannot import — are refused before a process is spawned.
    """

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_pool_route_and_the_serial_route_return_the_same_parse(self) -> None:
        # The corpus this writes is the shipped threshold, so an implausible
        # threshold is refused *before* a file is created rather than measured.
        # Measured while writing this: raising the constant to 10**9 as a
        # falsification turned this test into 518,066 files and 2.0 GB of
        # temporary directory before it was killed.
        threshold = GUARD._PARALLEL_PARSE_MINIMUM
        self.assertLessEqual(
            threshold,
            512,
            "the fan-out threshold is the corpus this test writes; a value this "
            "large says the constant moved, not that the route is broken",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for index in range(threshold + 4):
                (root / "docs/audits").mkdir(parents=True, exist_ok=True)
                (root / "docs/audits" / f"review-{index:03d}.md").write_text(
                    SOURCE, encoding="utf-8"
                )
            program = PARSE_ROUTE_DIFFERENTIAL.format(root=str(ROOT), corpus=str(root))
            completed = subprocess.run(
                [sys.executable, "-c", program],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(completed.stderr, "", "the fan-out wrote to stderr")
        measured = json.loads(completed.stdout)
        self.assertTrue(
            measured["pool_constructed"],
            "the pool route was never taken, so this compares the serial route "
            "with itself",
        )
        self.assertTrue(measured["artifacts_equal"], measured)
        self.assertTrue(measured["errors_equal"], measured)
        self.assertEqual(measured["artifacts"], threshold + 4)
        self.assertEqual(
            measured["findings"],
            ["docs/audits/review-000.md#CR-01", "docs/audits/review-000.md#CR-02"],
            "the fan-out returned something other than what the corpus says",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_pool_that_cannot_start_falls_back_to_the_whole_serial_parse(
        self,
    ) -> None:
        def refuse(*_args: object, **_kwargs: object) -> object:
            raise OSError("no process could be started")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/audits/second.md", SOURCE)
            discovered, _errors = GUARD._discover(root)
            with (
                patch.object(GUARD, "_PARALLEL_PARSE_MINIMUM", 1),
                patch.object(GUARD, "_child_can_import_this_module", return_value=True),
                patch.object(GUARD, "ProcessPoolExecutor", refuse),
            ):
                parsed = GUARD._parse_corpus(root, discovered)

        self.assertEqual(
            [item.artifact.path for item in parsed],
            ["docs/audits/review.md", "docs/audits/second.md"],
            "a refused pool must still parse the whole corpus, in order",
        )
        self.assertEqual([item.errors for item in parsed], [(), ()])
        self.assertEqual(
            [sorted(item.artifact.findings) for item in parsed],
            [["CR-01", "CR-02"], ["CR-01", "CR-02"]],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_pool_child_never_opens_a_pool_of_its_own(self) -> None:
        """The bound on the fan-out an unguarded caller would otherwise multiply.

        Measured while building this: a probe script that called `analyze` at
        module level with no `if __name__ == "__main__":` guard was still
        multiplying spawned processes at 120 s and had to be killed, because
        `spawn` re-imports `__main__` in every child. `parent_process()` is what
        makes a child parse serially instead of opening its own pool.
        """

        def forbidden(*_args: object, **_kwargs: object) -> object:
            raise AssertionError("a child opened a pool")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "docs/audits/review.md", SOURCE)
            discovered, _errors = GUARD._discover(root)
            with (
                patch.object(GUARD, "_PARALLEL_PARSE_MINIMUM", 1),
                patch.object(GUARD, "_child_can_import_this_module", return_value=True),
                patch.object(GUARD, "ProcessPoolExecutor", forbidden),
                patch.object(
                    GUARD.multiprocessing, "parent_process", return_value=object()
                ),
            ):
                parsed = GUARD._parse_corpus(root, discovered)

        self.assertEqual(
            [item.artifact.path for item in parsed], ["docs/audits/review.md"]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_fan_out_refuses_a_module_name_a_child_cannot_import(self) -> None:
        """Resolved without `sys.modules`, which is where the alias is registered.

        This suite's own guard is `load_guard("finding_guard")` — a file loader
        registering the module under a name that resolves nowhere on `sys.path`.
        Before this check, that name reached a pool and every child died with
        `ModuleNotFoundError`: 30.1 s and twelve tracebacks to reach an answer
        the serial route produces on its own.
        """
        self.assertEqual(GUARD.__name__, "finding_guard")
        self.assertFalse(GUARD._child_can_import_this_module())

        importable = importlib.import_module("references.finding_guard")
        self.assertEqual(importable.__file__, GUARD.__file__)
        self.assertTrue(importable._child_can_import_this_module())

    def write(self, root: Path, relative: str, content: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


@test_level(E2E_LEVEL)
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
                identity("docs/impl-guides/guide.md#IMPL-01"): "verified",
                identity("docs/impl-guides/guide.md#IMPL-02"): "partial",
                identity("docs/impl-guides/guide.md#IMPL-03"): "not checked",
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
            {identity("docs/impl-guides/guide.md#IMPL-03"): "not checked"},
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
                GUARD.GateId.LIGHTWEIGHT_READER,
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
                    GUARD.GateId.LIGHTWEIGHT_READER,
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
                    GUARD.GateId.FALSIFIABILITY_READER,
                    GUARD.GateId.GOAL_READER,
                    GUARD.GateId.LIGHTWEIGHT_READER,
                    GUARD.GateId.REPORT_READER,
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
                    GUARD.GateId.FALSIFIABILITY_READER,
                    GUARD.GateId.GOAL_READER,
                    GUARD.GateId.LIGHTWEIGHT_READER,
                    GUARD.GateId.REPORT_READER,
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
                    GUARD.GateId.GOAL_READER,
                    GUARD.GateId.LIGHTWEIGHT_READER,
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
                    GUARD.GateId.GOAL_READER,
                    GUARD.GateId.LIGHTWEIGHT_READER,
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
                    GUARD.GateId.FALSIFIABILITY_READER,
                    GUARD.GateId.GOAL_READER,
                    GUARD.GateId.LIGHTWEIGHT_READER,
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
    def test_every_lifecycle_role_runs_the_readers_whose_sweeps_read_its_path(
        self,
    ) -> None:
        # IV-01: a receipt only vouches for the readers its role selected, so a
        # lifecycle role that omits a reader whose whole-tree sweep reads its path
        # gets a reusable receipt for a path the whole-tree gate would reject.
        lifecycle = (
            GUARD.StagedRole.SOURCE,
            GUARD.StagedRole.GUIDE_PACKAGE,
            GUARD.StagedRole.IMPLEMENTATION,
            GUARD.StagedRole.VERIFICATION,
            GUARD.StagedRole.OUTCOME_DECISION_MERGE,
        )
        for role in lifecycle:
            with self.subTest(role=role.value, reader="lightweight"):
                self.assertIn(
                    GUARD.GateId.LIGHTWEIGHT_READER,
                    GUARD._gates_for_path_role("docs/audits/x.md", role),
                )
        # Reading every other reader the same way found only these three pairs:
        # the report reader's `Read how` sweeps and the falsifiability reader's
        # command-parse sweep each cover `docs/*.md` these roles did not run them for.
        # OP-01 (`…-1616-verifier-gate-reuse-effect.md`): the goal reader's sweep
        # reads every report path, so both report roles run it too.
        for role, gate in (
            (GUARD.StagedRole.GUIDE_PACKAGE, GUARD.GateId.REPORT_READER),
            (GUARD.StagedRole.GUIDE_PACKAGE, GUARD.GateId.FALSIFIABILITY_READER),
            (
                GUARD.StagedRole.OUTCOME_DECISION_MERGE,
                GUARD.GateId.FALSIFIABILITY_READER,
            ),
            (GUARD.StagedRole.IMPLEMENTATION, GUARD.GateId.GOAL_READER),
            (GUARD.StagedRole.VERIFICATION, GUARD.GateId.GOAL_READER),
        ):
            with self.subTest(role=role.value, reader=gate.value):
                self.assertIn(
                    gate, GUARD._gates_for_path_role("docs/audits/x.md", role)
                )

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
                GUARD.GateId.FALSIFIABILITY_READER,
                GUARD.GateId.GOAL_READER,
                GUARD.GateId.LIGHTWEIGHT_READER,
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
    def test_retained_evidence_publication_keeps_readers_without_toolkit_integration(
        self,
    ) -> None:
        # The measured publication: 82 JSON, 92 TXT, 10 retained MD and two
        # Markdown registers. A copy of data must not retest the toolkit.
        prefix = "docs/cycle-state/evidence/round-1/"
        files = {f"{prefix}capture-{i}.json": '{"captured": true}\n' for i in range(82)}
        files.update({f"{prefix}gate-{i}.txt": "PASS\n" for i in range(92)})
        files.update({f"{prefix}reading-{i}.md": "# Reading\n" for i in range(10)})
        files.update(
            {
                "docs/cycle-state/ledger.md": "# Cost ledger\n",
                "docs/cycle-state/stages.md": "# Stages\n",
            }
        )
        plan = self.staged_plan(files)
        self.assertEqual(len(plan.evidence), 186)
        self.assertEqual(plan.gates, GUARD._MARKDOWN_FULL)
        self.assertEqual(
            Counter(item.role.value for item in plan.evidence),
            {"retained-evidence": 184, "documentation": 2},
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_retained_data_is_flat_bounded_and_root_specific(self) -> None:
        for prefix in ("docs/", "docs/plumbrule/"):
            with self.subTest(prefix=prefix):
                plan = self.staged_plan(
                    {
                        f"{prefix}cycle-state/evidence/round-0/open-refs-0.json": "{}\n",
                        f"{prefix}cycle-state/evidence/round-2/calls.json": "[]\n",
                        f"{prefix}cycle-state/evidence/round-2/empty.txt": "",
                        f"{prefix}cycle-state/evidence/round-2/status.txt": "exit=0\n",
                        f"{prefix}cycle-state/evidence/round-2/boundary.txt": "a"
                        * GUARD._RETAINED_EVIDENCE_BYTES,
                    }
                )
                self.assertEqual(plan.disposition, "exact")
                self.assertEqual(plan.gates, GUARD._MARKDOWN_FULL)
                self.assertTrue(
                    all(
                        item.role == GUARD.StagedRole.RETAINED_EVIDENCE
                        for item in plan.evidence
                    )
                )
        for path in (
            "docs/cycle-state/evidence/round-01/capture.json",
            "docs/cycle-state/evidence/round-00/capture.json",
            "docs/cycle-state/evidence/round-1/nested/capture.json",
            "docs/cycle-state/evidence/round-1/.hidden.json",
            "docs/evidence/round-1/capture.json",
            "docs/cycle-state/evidence/round-1/capture.jsonl",
            "docs/notes.txt",
        ):
            with self.subTest(path=path):
                plan = self.staged_plan({path: "{}\n"})
                self.assertIn(GUARD.GateId.PYTHON_INTEGRATION, plan.gates)
                self.assertNotEqual(
                    plan.evidence[0].role, GUARD.StagedRole.RETAINED_EVIDENCE
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_root_evidence_json_is_retained_and_nested_is_not(self) -> None:
        plan = self.staged_plan({"docs/cycle-state/evidence/capture.json": "{}\n"})
        self.assertEqual(plan.evidence[0].role, GUARD.StagedRole.RETAINED_EVIDENCE)
        self.assertNotIn(GUARD.GateId.PYTHON_INTEGRATION, plan.gates)

        nested_path = "docs/cycle-state/evidence/topic/x.json"
        nested = self.staged_plan({nested_path: "{}\n"})
        self.assertEqual(nested.evidence[0].role, GUARD._fallback_role(nested_path))
        self.assertNotEqual(nested.evidence[0].role, GUARD.StagedRole.RETAINED_EVIDENCE)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_retained_evidence_never_hides_executables_or_configuration(self) -> None:
        prefix = "docs/cycle-state/evidence/round-1/"
        for path, content in (
            (f"{prefix}payload.sh", "echo execution\n"),
            (f"{prefix}payload.py", "print('execution')\n"),
            (f"{prefix}payload.txt", "#!/bin/sh\necho execution\n"),
            (
                f"{prefix}payload.txt",
                "\ufeff#!/usr/bin/env python3\nprint('execution')\n",
            ),
            (f"{prefix}payload.txt", "import os\nos.system('echo execution')\n"),
            (f"{prefix}payload.txt", "echo execution\n"),
            (f"{prefix}payload.txt", "set -eu\necho execution\n"),
            (f"{prefix}payload.txt", "SETTING = True\n"),
            (f"{prefix}payload.md", "  #!/usr/bin/env python3\nprint('execution')\n"),
            ("tools/check.py", "raise SystemExit(1)\n"),
            ("package.json", '{"scripts":{"test":"node test.js"}}\n'),
            ("pyproject.toml", "[project]\nname = 'changed'\n"),
        ):
            with self.subTest(path=path):
                plan = self.staged_plan(
                    {f"{prefix}capture.json": "{}\n", path: content}
                )
                # A temporary repository is never this toolkit's checkout, so the
                # retained data keeps its readers beside the integration block.
                self.assertEqual(
                    plan.gates, GUARD._MARKDOWN_FULL + GUARD._EXECUTABLE_FULL[1:]
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_retained_gate_plan_cli_preserves_script_class_after_leading_comments(
        self,
    ) -> None:
        cases = (
            ("payload.txt", "printf 'execution\\n'\n", True),
            (
                "payload.txt",
                "# diagnostic script\nprintf 'execution\\n'\n",
                True,
            ),
            (
                "payload.txt",
                "\ufeff  # diagnostic script\r\n\n\t# another comment\r\n"
                "\tprintf 'execution\\n'\n",
                True,
            ),
            ("capture.json", '{"status": "PASS"}\n', False),
            ("gate.txt", "# diagnostic output\nPASS\n", False),
            ("gate.txt", "# diagnostic output\n", False),
        )
        for prefix in ("docs/", "docs/plumbrule/"):
            for name, content, script in cases:
                with (
                    self.subTest(prefix=prefix, content=content),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    self.init_git(root)
                    path = f"{prefix}cycle-state/evidence/round-1/{name}"
                    self.write(root, path, content)
                    self.git(root, "add", "--", path)
                    result = subprocess.run(
                        [
                            sys.executable,
                            str(ROOT / "references" / "finding_guard.py"),
                            "gate-plan",
                            "--root",
                            str(root),
                        ],
                        check=False,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    plan = json.loads(result.stdout)
                    self.assertEqual(
                        plan["paths"][0]["role"],
                        "executable" if script else "retained-evidence",
                    )
                    gates = GUARD._EXECUTABLE_FULL if script else GUARD._MARKDOWN_FULL
                    self.assertEqual(plan["gates"], [gate.value for gate in gates])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_malformed_unsafe_or_oversized_retained_evidence_is_refused(self) -> None:
        for name, content in (
            ("capture.json", "not JSON"),
            ("capture.json", '{"a": 1, "a": 2}'),
            ("capture.json", '{"cost": NaN}'),
            ("capture.json", '{"cost": 1e9999}'),
            ("capture.json", "true"),
            ("capture.json", "[" * 2000 + "]" * 2000),
            ("gate.txt", "PASS\x00hidden"),
            ("gate.txt", "PASS\x1b[0m"),
            ("capture.json", " " * (GUARD._RETAINED_EVIDENCE_BYTES + 1)),
        ):
            with self.subTest(name=name, content=content[:40]):
                plan = self.staged_plan(
                    {f"docs/cycle-state/evidence/round-1/{name}": content}
                )
                self.assertFalse(plan.executable)
                self.assertEqual(plan.gates, ())
                self.assertIn("invalid retained evidence", " ".join(plan.reasons))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_retained_index_mode_and_unreadable_blob_are_not_exempted(self) -> None:
        for kind in ("executable", "symlink", "invalid-utf8"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.init_git(root)
                relative = "docs/cycle-state/evidence/round-1/gate.txt"
                path = root / relative
                path.parent.mkdir(parents=True)
                if kind == "symlink":
                    path.symlink_to("../../../../README.md")
                else:
                    path.write_bytes(b"\xff" if kind == "invalid-utf8" else b"PASS\n")
                    if kind == "executable":
                        path.chmod(0o755)
                self.git(root, "add", "--", relative)
                plan = GUARD.derive_staged_gate_plan(root)
                if kind == "executable":
                    self.assertEqual(plan.gates, GUARD._EXECUTABLE_FULL)
                else:
                    self.assertFalse(plan.executable)
                    self.assertEqual(plan.gates, ())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_retained_measurement_failure_refuses_before_reading(self) -> None:
        for measured in (
            "git cat-file timed out (60s)",
            subprocess.CompletedProcess([], 1, "", "missing blob"),
            subprocess.CompletedProcess([], 0, "not-a-size", ""),
        ):
            with (
                self.subTest(measured=measured),
                patch.object(GUARD, "_git", return_value=measured),
                patch.object(GUARD, "_index_text") as read,
                self.assertRaises(ValueError),
            ):
                GUARD._classify_retained_evidence(
                    Path("."),
                    "docs/cycle-state/evidence/round-1/gate.txt",
                    "100644",
                    "a",
                )
            read.assert_not_called()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_documentation_plus_executable_keeps_readers_off_the_toolkit(
        self,
    ) -> None:
        # The dedup used to drop every reader whenever the integration gate was
        # selected, on the premise that "the integration suite reads every
        # Markdown contract module". That premise is only this checkout's: another
        # repository's integration gate reads none of them.
        plan = self.staged_plan(
            {"README.md": "documentation\n", "tools/new_gate.py": "VALUE = 1\n"}
        )

        self.assertEqual(plan.disposition, "safe-superset")
        self.assertEqual(
            plan.gates,
            (
                GUARD.GateId.LOSSLESS,
                GUARD.GateId.FINDING_READER,
                GUARD.GateId.FALSIFIABILITY_READER,
                GUARD.GateId.GOAL_READER,
                GUARD.GateId.LIGHTWEIGHT_READER,
                GUARD.GateId.REPORT_READER,
                GUARD.GateId.REVIEW_CYCLE_READER,
                GUARD.GateId.RUNTIME_READER,
                GUARD.GateId.PYTHON_INTEGRATION,
                GUARD.GateId.SHELL_INTEGRATION,
                GUARD.GateId.NODE_INTEGRATION,
            ),
        )
        self.assertEqual(len(plan.gates), len(set(plan.gates)))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_only_this_toolkit_checkout_folds_readers_into_its_own_suite(
        self,
    ) -> None:
        union = GUARD._MARKDOWN_FULL + GUARD._EXECUTABLE_FULL
        self.assertEqual(GUARD._ordered_gates(union, ROOT), GUARD._EXECUTABLE_FULL)
        # A symlink to the checkout is the checkout; the comparison is resolved.
        with tempfile.TemporaryDirectory() as directory:
            alias = Path(directory) / "alias"
            alias.symlink_to(ROOT, target_is_directory=True)
            self.assertEqual(GUARD._ordered_gates(union, alias), GUARD._EXECUTABLE_FULL)
            # A target carrying this toolkit's own file names is still a target.
            lookalike = Path(directory) / "lookalike"
            for relative in ("references/finding_guard.py", "tools/new_gate.py"):
                self.write(lookalike, relative, "raise SystemExit(1)\n")
            self.assertEqual(
                GUARD._ordered_gates(union, lookalike),
                GUARD._MARKDOWN_FULL + GUARD._EXECUTABLE_FULL[1:],
            )
        # Without the integration gate there is nothing to fold, even here.
        self.assertEqual(
            GUARD._ordered_gates(GUARD._MARKDOWN_FULL, ROOT), GUARD._MARKDOWN_FULL
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_program_kept_as_text_is_executable_by_its_extension_chain(
        self,
    ) -> None:
        for path in (
            "docs/cycle-state/evidence/s/repro/read.py.txt",
            "docs/plumbrule/cycle-state/evidence/s/repro/run.sh.txt",
            "scripts/probe.ts.txt",
            "READ.PY.TXT",
            # DIX is a Swift consumer: its reproductions keep their language too.
            "docs/cycle-state/evidence/s/repro/probe.swift.txt",
        ):
            with self.subTest(path=path):
                # Prose bytes: the extension chain alone decides the role.
                plan = self.staged_plan({path: "not a program at all\n"})
                self.assertEqual(plan.disposition, "exact")
                self.assertEqual(
                    [(item.role, item.reason) for item in plan.evidence],
                    [
                        (
                            GUARD.StagedRole.EXECUTABLE,
                            "recognized executable path selects the full "
                            "integration block",
                        )
                    ],
                )
                self.assertEqual(plan.gates, GUARD._EXECUTABLE_FULL)
        for path in (
            "docs/notes.txt",
            "notes.md.txt",
            "archive.txt.gz",
            "read.pytxt",
            "draft-1.diff.txt",
            "Sources/App/main.swift",
        ):
            with self.subTest(path=path):
                self.assertNotEqual(
                    GUARD._fallback_role(path), GUARD.StagedRole.EXECUTABLE
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_program_in_the_flat_round_directory_is_never_retained_data(
        self,
    ) -> None:
        prefix = "docs/cycle-state/evidence/round-1/"
        for name, content, reason in (
            # Neither script reading matches these bytes: only the name can tell.
            (
                "probe.swift.txt",
                'import Foundation\nlet url = URL(string: "a")\n',
                "retained path names a program",
            ),
            ("probe.ts.txt", "const n: number = 1\n", "retained path names a program"),
            ("repro.txt", "cd app\nnpm test\n", "retained path contains a script"),
            (
                "rerun.txt",
                "git checkout abc\nswift test\n",
                "retained path contains a script",
            ),
        ):
            with self.subTest(name=name):
                plan = self.staged_plan({prefix + name: content})
                self.assertEqual(
                    [(item.role, item.reason) for item in plan.evidence],
                    [(GUARD.StagedRole.EXECUTABLE, reason)],
                )
        # Data in the same directory stays data, including a diff kept as text.
        for name, content in (
            ("draft-1.diff.txt", "--- a/x\n+++ b/x\n"),
            ("gate.txt", "make: *** [test] Error 1\n"),
        ):
            with self.subTest(data=name):
                plan = self.staged_plan({prefix + name: content})
                self.assertEqual(
                    [item.role for item in plan.evidence],
                    [GUARD.StagedRole.RETAINED_EVIDENCE],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_deleted_or_renamed_program_kept_as_text_stays_executable(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            program = "docs/cycle-state/evidence/s/repro/read.py.txt"
            self.write(root, program, "print(1)\n")
            self.git(root, "add", "--", program)
            self.git(root, "commit", "-qm", "seed program")
            self.git(root, "rm", "-q", "--", program)

            deleted = GUARD.derive_staged_gate_plan(root)

            self.assertEqual(
                [(item.path, item.change, item.role) for item in deleted.evidence],
                [(program, "deleted", GUARD.StagedRole.EXECUTABLE)],
            )
            self.assertEqual(deleted.gates, GUARD._EXECUTABLE_FULL)

            self.git(root, "reset", "-q", "--hard")
            destination = "docs/cycle-state/evidence/s/repro/read.md"
            self.git(root, "mv", "--", program, destination)
            renamed = GUARD.derive_staged_gate_plan(root)
            self.assertEqual(
                [(item.path, item.change, item.role) for item in renamed.evidence],
                [(destination, "R", GUARD.StagedRole.DOCUMENTATION)],
            )
            # The former program's path still selects the integration block.
            self.assertEqual(
                renamed.gates, GUARD._MARKDOWN_FULL + GUARD._EXECUTABLE_FULL[1:]
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_evidence_text_blob_holding_a_script_is_executable_at_any_depth(
        self,
    ) -> None:
        program = "import json\nprint(json.dumps({'finding': 'OP-01'}))\n"
        for path, content, role, reason in (
            (
                "docs/cycle-state/evidence/x/repro/read.txt",
                program,
                GUARD.StagedRole.EXECUTABLE,
                "recognized script syntax",
            ),
            (
                "docs/plumbrule/cycle-state/evidence/read.txt",
                "set -eu\ncp a b\n",
                GUARD.StagedRole.EXECUTABLE,
                "recognized script syntax",
            ),
            (
                "docs/cycle-state/evidence/x/repro/notes.txt",
                "PASS\n",
                GUARD.StagedRole.UNKNOWN,
                "unknown path selects the generic full safe superset",
            ),
            (
                "docs/notes.txt",
                program,
                GUARD.StagedRole.UNKNOWN,
                "unknown path selects the generic full safe superset",
            ),
            (
                "docs/cycle-state/evidence/x/repro/read.log",
                program,
                GUARD.StagedRole.UNKNOWN,
                "unknown path selects the generic full safe superset",
            ),
        ):
            with self.subTest(path=path, content=content):
                plan = self.staged_plan({path: content})
                self.assertEqual(
                    [(item.role, item.reason) for item in plan.evidence],
                    [(role, reason)],
                )
                self.assertEqual(
                    plan.gates,
                    GUARD._EXECUTABLE_FULL
                    if role == GUARD.StagedRole.EXECUTABLE
                    else GUARD._MARKDOWN_FULL + GUARD._EXECUTABLE_FULL[1:],
                )
        # The flat round-N branch is unchanged: its data stays retained evidence.
        flat = self.staged_plan(
            {"docs/cycle-state/evidence/round-1/gate.txt": "PASS\n"}
        )
        self.assertEqual(
            [item.role for item in flat.evidence], [GUARD.StagedRole.RETAINED_EVIDENCE]
        )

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


@test_level(E2E_LEVEL)
class AttemptedCardSubsetContractTests(_FindingGuardSupport, unittest.TestCase):
    """The implementation producer, Card results, and Handoff share one set.

    The equality is prospective: it binds a report that is not active at HEAD,
    so each case runs the public `check` over an untracked report in a real
    repository — the path a new report actually meets. `analyze` alone no
    longer carries it;
    committed history is read by its Card results instead
    (`AttemptedCardSubsetHistoryTests`).
    """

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

    def check_untracked(self, implementation: str) -> subprocess.CompletedProcess[str]:
        """`check --base HEAD` with the source and guide committed, the report new."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.init_git(root)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, "docs/impl-guides/guide.md", GUIDE)
        self.git(root, "add", "--", "docs")
        self.git(root, "commit", "-qm", "source and guide")
        self.write(root, "docs/impl-guides/impl.md", implementation)
        return self.run_guard(root, "check", "--base", "HEAD")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_equal_attempted_results_and_scope_sets_pass(self) -> None:
        result = self.check_untracked(
            self.implementation(
                attempted="`docs/impl-guides/guide.md#IMPL-01`, `docs/impl-guides/guide.md#IMPL-02`"
            )
        )
        self.assertEqual(result.returncode, 0, result.stderr)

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
            with self.subTest(mismatch=name):
                result = self.check_untracked(implementation)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("implementation card-set equality failed", result.stderr)
                self.assertIn("Attempted card subset", result.stderr)
                self.assertIn("Card results", result.stderr)
                self.assertIn("Handoff Scope", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_empty_card_results_set_is_still_checked(self) -> None:
        result = self.check_untracked(
            self.implementation(
                attempted="`docs/impl-guides/guide.md#IMPL-01`",
                results="",
                scope="IMPL-01",
            )
        )

        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("implementation card-set equality failed", result.stderr)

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
            self.assertEqual(artifact.attempted_card_subset_errors, [])
            self.assertFalse(
                any("Attempted card subset" in error for error in artifact.errors)
            )


HISTORY_GUIDE_PATH = "docs/impl-guides/guide.md"
HISTORY_GUIDE = GUIDE.replace(
    "\n## Handoff",
    "\n### IMPL-03: Third\n**Source:** `docs/audits/review.md#CR-02`\n\n## Handoff",
)
ALL_HISTORY_CARDS = ("IMPL-01", "IMPL-02", "IMPL-03")
INITIAL_MODE = "- **Invocation mode:** initial"


def history_report(summary: str, cards: tuple[str, ...] = ALL_HISTORY_CARDS) -> str:
    """An implementation report whose Card results and Handoff Scope agree."""
    rows = "\n".join(
        f"| `{HISTORY_GUIDE_PATH}#{card}` | implemented | abc123 |" for card in cards
    )
    return f"""# Implementation

## Summary
{summary}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
{rows}

## Handoff
- Source: `{HISTORY_GUIDE_PATH}`
- Scope: `{HISTORY_GUIDE_PATH}#{{{",".join(cards)}}}`
- State: `implemented`
- Evidence: `abc123`
- Next: `/impl-verify {HISTORY_GUIDE_PATH}`
"""


# Each historical field shape an implementation report was committed with, as
# (Summary, Card results cards, what a *new* report of that shape is refused for,
# whether that refusal is a field problem rather than the set equality). Card
# results equals Handoff Scope in every one — that is the set history is read by.
# A card ID the ref grammar does not resolve is prose, never a ref, so every
# pathless shape parses to an incomplete set and the equality is what refuses it.
ATTEMPTED_SUBSET_SHAPES: dict[str, tuple[str, tuple[str, ...], str, bool]] = {
    "bare-ids": (
        f"{INITIAL_MODE}\n- **Attempted card subset:** `IMPL-01`, `IMPL-02`, `IMPL-03`",
        ALL_HISTORY_CARDS,
        "implementation card-set equality failed",
        False,
    ),
    # A naive IMPL-n scrape reads three cards here; the report attempted one.
    "bare-id-plus-prose": (
        "- **Invocation mode:** repair\n"
        "- **Attempted card subset:** `IMPL-03` only. `IMPL-01` and `IMPL-02` are unchanged since\n"
        "  the earlier round and were not re-run.",
        ("IMPL-03",),
        "implementation card-set equality failed",
        False,
    ),
    "prose": (
        f"{INITIAL_MODE}\n- **Attempted card subset:** all three",
        ALL_HISTORY_CARDS,
        "implementation card-set equality failed",
        False,
    ),
    "pathless-range": (
        f"{INITIAL_MODE}\n"
        "- **Attempted card subset:** the complete guide, `#IMPL-01` through `#IMPL-03`",
        ALL_HISTORY_CARDS,
        "implementation card-set equality failed",
        False,
    ),
    "finding-ref": (
        f"{INITIAL_MODE}\n- **Attempted card subset:** `docs/audits/review.md#CR-01`, "
        + ", ".join(f"`{HISTORY_GUIDE_PATH}#{card}`" for card in ALL_HISTORY_CARDS),
        ALL_HISTORY_CARDS,
        "exact implementation card refs only",
        True,
    ),
    "elided-path": (
        f"{INITIAL_MODE}\n- **Attempted card subset:** `…/guide.md#IMPL-01`, "
        f"`{HISTORY_GUIDE_PATH}#IMPL-02`, `{HISTORY_GUIDE_PATH}#IMPL-03`",
        ALL_HISTORY_CARDS,
        "names a path finding_guard cannot resolve",
        True,
    ),
    "full-ref-ellipsis": (
        f"{INITIAL_MODE}\n- **Attempted card subset:** "
        f"`{HISTORY_GUIDE_PATH}#IMPL-01` … `{HISTORY_GUIDE_PATH}#IMPL-03`",
        ALL_HISTORY_CARDS,
        "implementation card-set equality failed",
        False,
    ),
    "absent-field": (
        INITIAL_MODE,
        ALL_HISTORY_CARDS,
        "exactly one Attempted card subset field",
        True,
    ),
    "empty-value": (
        f"{INITIAL_MODE}\n- **Attempted card subset:**",
        ALL_HISTORY_CARDS,
        "implementation card-set equality failed",
        False,
    ),
    "incomplete-subset": (
        f"{INITIAL_MODE}\n- **Attempted card subset:** "
        f"`{HISTORY_GUIDE_PATH}#IMPL-01`, `{HISTORY_GUIDE_PATH}#IMPL-02`",
        ALL_HISTORY_CARDS,
        "implementation card-set equality failed",
        False,
    ),
    "duplicate-field-lines": (
        f"{INITIAL_MODE}\n"
        f"- **Attempted card subset:** `{HISTORY_GUIDE_PATH}#{{IMPL-01,IMPL-02,IMPL-03}}`\n"
        f"- **Attempted card subset:** `{HISTORY_GUIDE_PATH}#{{IMPL-01,IMPL-02,IMPL-03}}`",
        ALL_HISTORY_CARDS,
        "exactly one Attempted card subset field",
        True,
    ),
    "duplicate-refs": (
        f"{INITIAL_MODE}\n- **Attempted card subset:** "
        f"`{HISTORY_GUIDE_PATH}#IMPL-01`, `{HISTORY_GUIDE_PATH}#IMPL-01`, "
        f"`{HISTORY_GUIDE_PATH}#IMPL-02`, `{HISTORY_GUIDE_PATH}#IMPL-03`",
        ALL_HISTORY_CARDS,
        "duplicate refs",
        True,
    ),
}
WELL_FORMED_SUBSET = f"{INITIAL_MODE}\n- **Attempted card subset:** " + ", ".join(
    f"`{HISTORY_GUIDE_PATH}#{card}`" for card in ALL_HISTORY_CARDS
)
# The toolkit's own valid form: exact refs, then prose that names card IDs —
# the same ones again, or a card the round did not attempt. An ID in prose is
# not a ref, so neither is read as one and a *new* report of either shape passes.
ACCEPTED_ATTEMPTED_SUBSETS: dict[str, tuple[str, tuple[str, ...]]] = {
    "well-formed": (WELL_FORMED_SUBSET, ALL_HISTORY_CARDS),
    "exact-refs-plus-prose-repeating-them": (
        f"{WELL_FORMED_SUBSET} — IMPL-01, IMPL-02 and IMPL-03, every card the guide plans",
        ALL_HISTORY_CARDS,
    ),
    "exact-refs-plus-a-deferred-card": (
        "- **Invocation mode:** repair\n- **Attempted card subset:** "
        f"`{HISTORY_GUIDE_PATH}#IMPL-01`, `{HISTORY_GUIDE_PATH}#IMPL-02` (IMPL-03 deferred)",
        ("IMPL-01", "IMPL-02"),
    ),
}


def history_report_path(shape: str) -> str:
    return f"docs/impl-guides/guide-impl-report-{shape}.md"


# The attempted-card contract's names: the declared set, its field problems, the
# effective-set helper and the prospective validator. A reader of any of them is
# a decision about new versus committed reports, so each must be enumerated.
ATTEMPTED_CONTRACT_ATTRIBUTES = frozenset(
    {"attempted_card_subset", "attempted_card_subset_errors"}
)
ATTEMPTED_CONTRACT_FUNCTIONS = frozenset(
    {"effective_attempted_cards", "_attempted_card_set_errors"}
)


def _reads_attempted_contract(node: ast.AST) -> bool:
    names = ATTEMPTED_CONTRACT_ATTRIBUTES | ATTEMPTED_CONTRACT_FUNCTIONS
    if isinstance(node, ast.Attribute):
        if node.attr in ATTEMPTED_CONTRACT_FUNCTIONS:
            return True
        return node.attr in ATTEMPTED_CONTRACT_ATTRIBUTES and isinstance(
            node.ctx, ast.Load
        )
    if isinstance(node, ast.Name):
        return node.id in ATTEMPTED_CONTRACT_FUNCTIONS and isinstance(
            node.ctx, ast.Load
        )
    # `getattr(artifact, "attempted_card_subset")` reads the field too.
    return isinstance(node, ast.Constant) and node.value in names


def attempted_contract_readers() -> set[str]:
    """Every `path::function` in `references/*.py` and `tools/*.py` reading the contract.

    Derived from the AST, as `git_call_sites` is, so a reader added later is swept
    in the moment it exists. The enclosing scope is the innermost function; a read
    at module level is `<module>`. A plain assignment to the field is a write and
    reads nothing.
    """
    readers: set[str] = set()
    for path in sorted([*ROOT.glob("references/*.py"), *ROOT.glob("tools/*.py")]):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        readers.update(
            f"{path.relative_to(ROOT).as_posix()}::{scope}"
            for scope in _attempted_contract_scopes(tree, "<module>")
        )
    return readers


def _attempted_contract_scopes(node: ast.AST, scope: str) -> set[str]:
    """The innermost enclosing function of every contract read below `node`."""
    scopes: set[str] = set()
    for child in ast.iter_child_nodes(node):
        if _reads_attempted_contract(child):
            scopes.add(scope)
        inner = (
            child.name
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
            else scope
        )
        scopes |= _attempted_contract_scopes(child, inner)
    return scopes


@test_level(E2E_LEVEL)
class AttemptedCardSubsetHistoryTests(_FindingGuardSupport, unittest.TestCase):
    """Committed implementation reports are history read by their Card results.

    The attempted-card field became a contract after reports had already been
    committed with other shapes of it, and a report active at HEAD is immutable.
    So the field and the three-way equality bind only a report that is not —
    untracked, staged-new, a draft or a committed inactive stub completed later —
    while `open`, `cards`, `closed` and a `check` against any base read an active
    committed one by its Card results.
    """

    def corpus(self, state: str) -> tuple[Path, str]:
        """Every shape plus each accepted one, `committed`, `staged` or `untracked`.

        Returns the root and the commit before any report existed.
        """
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.init_git(root)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, HISTORY_GUIDE_PATH, HISTORY_GUIDE)
        self.git(root, "add", "--", "docs")
        self.git(root, "commit", "-qm", "source and guide")
        base = self.git(root, "rev-parse", "HEAD").stdout.strip()
        for shape, (
            summary,
            cards,
            _problem,
            _field,
        ) in ATTEMPTED_SUBSET_SHAPES.items():
            self.write(root, history_report_path(shape), history_report(summary, cards))
        for shape, (summary, cards) in ACCEPTED_ATTEMPTED_SUBSETS.items():
            self.write(root, history_report_path(shape), history_report(summary, cards))
        if state in ("committed", "staged"):
            self.git(root, "add", "--", "docs")
        if state == "committed":
            self.git(root, "commit", "-qm", "reports")
        return root, base

    @staticmethod
    def error_lines(stderr: str, path: str) -> list[str]:
        return [
            line for line in stderr.splitlines() if line.startswith(f"ERROR: {path}:")
        ]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_committed_legacy_shapes_are_read_by_card_results(self) -> None:
        root, base = self.corpus("committed")
        runs = {
            "open": self.run_guard(root, "open"),
            "check --base HEAD": self.run_guard(root, "check", "--base", "HEAD"),
            "cards": self.run_guard(root, "cards"),
            "closed": self.run_guard(root, "closed"),
            # A base older than every report puts each of them in `changed`; the
            # rule's scope is "not active at HEAD", so none comes back into it.
            "check --base <before the reports>": self.run_guard(
                root, "check", "--base", base
            ),
        }
        for command, result in runs.items():
            with self.subTest(command=command):
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("Attempted card subset", result.stderr)
        self.assertEqual(runs["open"].stdout.splitlines()[0], "open findings: 2 / 2")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_parse_paths_agree_and_history_is_the_card_results_set(
        self,
    ) -> None:
        root, _base = self.corpus("untracked")
        shapes = {
            **{
                shape: (cards, field)
                for shape, (_summary, cards, _problem, field) in (
                    ATTEMPTED_SUBSET_SHAPES.items()
                )
            },
            **{
                shape: (cards, False)
                for shape, (_summary, cards) in ACCEPTED_ATTEMPTED_SUBSETS.items()
            },
        }
        for shape, (cards, field_problem) in shapes.items():
            with self.subTest(shape=shape):
                path = history_report_path(shape)
                text = (root / path).read_text(encoding="utf-8")
                parsed = GUARD.parse_artifact(root, root / path)
                derived, _shape = GUARD._artifact_from_text(path, text)
                self.assertEqual(
                    parsed.attempted_card_subset, derived.attempted_card_subset
                )
                self.assertEqual(
                    parsed.attempted_card_subset_errors,
                    derived.attempted_card_subset_errors,
                )
                self.assertEqual(
                    bool(parsed.attempted_card_subset_errors), field_problem
                )
                # Field problems never reach the channel `analyze` reports.
                self.assertEqual(parsed.errors, [])
                self.assertEqual(derived.errors, [])
                results = frozenset(
                    identity(f"{HISTORY_GUIDE_PATH}#{card}") for card in cards
                )
                self.assertEqual(
                    GUARD.effective_attempted_cards(parsed, committed=True), results
                )
                self.assertEqual(
                    GUARD.effective_attempted_cards(parsed, committed=False),
                    frozenset(parsed.attempted_card_subset or ()),
                )
        # The one naive reading this contract refuses to take: three IDs are named
        # in the prose, one card was attempted.
        parsed = GUARD.parse_artifact(
            root, root / history_report_path("bare-id-plus-prose")
        )
        self.assertEqual(
            GUARD.effective_attempted_cards(parsed, committed=True),
            frozenset({identity(f"{HISTORY_GUIDE_PATH}#IMPL-03")}),
        )
        # An accepted shape's declared set is its exact refs alone: prose naming
        # the same IDs again, or a card the round deferred, adds nothing to it.
        for shape, (_summary, cards) in ACCEPTED_ATTEMPTED_SUBSETS.items():
            with self.subTest(accepted=shape):
                parsed = GUARD.parse_artifact(root, root / history_report_path(shape))
                self.assertEqual(
                    parsed.attempted_card_subset,
                    {identity(f"{HISTORY_GUIDE_PATH}#{card}") for card in cards},
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_new_legacy_shapes_are_refused_untracked_and_staged(self) -> None:
        for state in ("untracked", "staged"):
            root, _base = self.corpus(state)
            result = self.run_guard(root, "check", "--base", "HEAD")
            with self.subTest(state=state):
                self.assertEqual(result.returncode, 1, result.stderr)
            for shape in ACCEPTED_ATTEMPTED_SUBSETS:
                with self.subTest(state=state, accepted=shape):
                    self.assertEqual(
                        self.error_lines(result.stderr, history_report_path(shape)), []
                    )
            for shape, (_s, _c, problem, _f) in ATTEMPTED_SUBSET_SHAPES.items():
                with self.subTest(state=state, shape=shape):
                    lines = self.error_lines(result.stderr, history_report_path(shape))
                    self.assertTrue(
                        any(problem in line for line in lines),
                        f"{shape}: {problem!r} not in {lines}",
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_gate_plan_refuses_a_staged_new_malformed_field(self) -> None:
        """The plan refuses field problems only; `check`, which every plan runs, the rest.

        Duplicate field lines, a repeated ref, a non-card ref and a path the
        reader cannot resolve are problems of the field itself. A pathless or
        prose declaration is not: it parses to an incomplete set, and the
        three-way equality `check` applies is what refuses it.
        """
        root, _base = self.corpus("staged")
        plan = GUARD.derive_staged_gate_plan(root)
        self.assertFalse(plan.executable)
        field_shapes = {
            shape
            for shape, (_s, _c, _p, field_problem) in ATTEMPTED_SUBSET_SHAPES.items()
            if field_problem
        }
        self.assertEqual(
            field_shapes,
            {"absent-field", "duplicate-field-lines", "duplicate-refs"}
            | {"finding-ref", "elided-path"},
        )
        for shape, (_s, _c, problem, field_problem) in ATTEMPTED_SUBSET_SHAPES.items():
            with self.subTest(shape=shape):
                named = [
                    reason
                    for reason in plan.reasons
                    if reason.startswith(f"parser-failed {history_report_path(shape)}:")
                ]
                if field_problem:
                    self.assertTrue(any(problem in reason for reason in named), named)
                else:
                    self.assertEqual(named, [])
        for shape in ACCEPTED_ATTEMPTED_SUBSETS:
            with self.subTest(accepted=shape):
                self.assertFalse(
                    any(
                        history_report_path(shape) in reason for reason in plan.reasons
                    ),
                    plan.reasons,
                )
        cli = self.run_guard(root, "gate-plan")
        self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
        self.assertIn(history_report_path("duplicate-refs"), cli.stdout + cli.stderr)
        # End to end: the staged-new bare-ID report the plan admits as a parse is
        # refused by the `check --base HEAD` every plan runs.
        check = self.run_guard(root, "check", "--base", "HEAD")
        self.assertEqual(check.returncode, 1, check.stderr)
        self.assertTrue(
            any(
                "implementation card-set equality failed" in line
                for line in self.error_lines(
                    check.stderr, history_report_path("bare-ids")
                )
            ),
            check.stderr,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_committed_stub_completed_later_is_held_to_the_new_contract(
        self,
    ) -> None:
        """Committed history is a report *active* at HEAD, not merely present there.

        A Handoff-less stub is committed but inactive, so the immutability guard
        lets its author complete it — and a report still editable is a new one.
        Reading presence instead let the completed report carry any malformed
        field past `check` and the staged plan alike.
        """
        stub = (
            "# Implementation\n\nIn progress; the Handoff is written at round close.\n"
        )
        for shape in ("duplicate-refs", "bare-ids"):
            summary, cards, problem, field_problem = ATTEMPTED_SUBSET_SHAPES[shape]
            with self.subTest(shape=shape):
                directory = tempfile.TemporaryDirectory()
                self.addCleanup(directory.cleanup)
                root = Path(directory.name)
                path = history_report_path(shape)
                self.init_git(root)
                self.write(root, "docs/audits/review.md", SOURCE)
                self.write(root, HISTORY_GUIDE_PATH, HISTORY_GUIDE)
                self.write(root, path, stub)
                self.git(root, "add", "--", "docs")
                self.git(root, "commit", "-qm", "source, guide and a report stub")
                self.write(root, path, history_report(summary, cards))

                unstaged = self.run_guard(root, "check", "--base", "HEAD")
                self.git(root, "add", "--", path)
                # The index column says HEAD already carries the path.
                self.assertEqual(
                    self.git(root, "status", "--porcelain", "--", path).stdout,
                    f"M  {path}\n",
                )
                plan = GUARD.derive_staged_gate_plan(root)
                staged = self.run_guard(root, "check", "--base", "HEAD")

                for result in (unstaged, staged):
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertTrue(
                        any(
                            problem in line
                            for line in self.error_lines(result.stderr, path)
                        ),
                        result.stderr,
                    )
                    self.assertNotIn(
                        "committed lifecycle artifact is immutable", result.stderr
                    )
                named = [
                    reason
                    for reason in plan.reasons
                    if reason.startswith(f"parser-failed {path}:")
                ]
                if field_problem:
                    self.assertFalse(plan.executable)
                    self.assertTrue(any(problem in reason for reason in named), named)
                else:
                    self.assertEqual(named, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_committed_stub_completed_with_a_split_effect_row_is_refused(
        self,
    ) -> None:
        """The expected-effects rule shares the scope: an inactive stub is not history."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.init_git(root)
        self.write(root, "docs/audits/review.md", "# Review\n\nDraft in progress.\n")
        self.git(root, "add", "--", "docs")
        self.git(root, "commit", "-qm", "a review stub")
        self.write(
            root,
            "docs/audits/review.md",
            EFFECT_SOURCE.format(
                rows=f"{EFFECT_ROW_WITH_LITERAL_BARS}\n{EFFECT_ROW_TWO}"
            ),
        )
        analysis = GUARD.analyze(root)
        self.assertEqual(analysis.errors, [])

        errors = GUARD.guard_changes(root, "HEAD", analysis)
        source_path = analysis.artifacts[0].path

        self.assertIn(
            (
                f"{source_path}"
                + ": ## Expected effects: "
                + identity("docs/audits/review.md#CR-01")
                + " row splits into 8 cells, not four; a literal bar inside a cell separates columns, so the published value at emission is a fragment nobody can re-read — write the alternation without a bar"
            ),
            errors,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_edit_of_a_committed_report_is_refused_as_immutable(
        self,
    ) -> None:
        root, _base = self.corpus("committed")
        path = history_report_path("absent-field")
        with (root / path).open("a", encoding="utf-8") as report:
            report.write("\nedited\n")
        self.git(root, "add", "--", path)

        plan = GUARD.derive_staged_gate_plan(root)
        check = self.run_guard(root, "check", "--base", "HEAD")

        # Its field is history at HEAD, so the plan reads it as a parse; the edit
        # itself is what `check` refuses.
        self.assertTrue(plan.executable, plan.reasons)
        self.assertEqual(check.returncode, 1, check.stderr)
        self.assertIn(
            f"{path}: committed lifecycle artifact is immutable", check.stderr
        )
        self.assertNotIn("exactly one Attempted card subset field", check.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_unrelated_errors_on_a_committed_report_still_fail(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.init_git(root)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, HISTORY_GUIDE_PATH, HISTORY_GUIDE)
        summary = ATTEMPTED_SUBSET_SHAPES["bare-ids"][0]
        duplicate_row = history_report(summary).replace(
            f"| `{HISTORY_GUIDE_PATH}#IMPL-01` | implemented | abc123 |",
            f"| `{HISTORY_GUIDE_PATH}#IMPL-01` | implemented | abc123 |\n"
            f"| `{HISTORY_GUIDE_PATH}#IMPL-01` | implemented | abc123 |",
        )
        missing_next = history_report(summary).replace(
            f"- Next: `/impl-verify {HISTORY_GUIDE_PATH}`\n", ""
        )
        self.write(root, history_report_path("duplicate-row"), duplicate_row)
        self.write(root, history_report_path("missing-next"), missing_next)
        self.git(root, "add", "--", "docs")
        self.git(root, "commit", "-qm", "reports")

        for command in (("open",), ("check", "--base", "HEAD")):
            with self.subTest(command=command):
                result = self.run_guard(root, *command)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(
                    f"{history_report_path('duplicate-row')}: ## Card results: "
                    "duplicate row for",
                    result.stderr,
                )
                self.assertIn(
                    f"{history_report_path('missing-next')}: incomplete Handoff; "
                    "missing: Next",
                    result.stderr,
                )
                self.assertNotIn("Attempted card subset", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_wedged_head_lookup_is_an_error_never_absence(self) -> None:
        for state in ("committed", "untracked"):
            with self.subTest(state=state):
                root, _base = self.corpus(state)
                code, stderr = self.run_guard_in_process(
                    root,
                    "check",
                    "--base",
                    "HEAD",
                    wedge=self.wedged_git("show"),
                )
                self.assertEqual(code, 1, stderr)
                self.assertIn(
                    f"{history_report_path('bare-ids')}: git show timed out (60s)",
                    stderr,
                )
                # Silence read as absence would have produced the refusal itself.
                self.assertNotIn("implementation card-set equality failed", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_wedged_head_lookup_refuses_the_gate_plan(self) -> None:
        """A staged edit asks HEAD whether it is history; a silent git is no answer."""
        root, _base = self.corpus("committed")
        path = history_report_path("absent-field")
        with (root / path).open("a", encoding="utf-8") as report:
            report.write("\nedited\n")
        self.git(root, "add", "--", path)

        with patch.object(
            GUARD.subprocess,
            "run",
            side_effect=self.wedged_git("HEAD:" + path),
        ):
            plan = GUARD.derive_staged_gate_plan(root)

        self.assertFalse(plan.executable)
        self.assertIn(f"{path}: git show timed out (60s)", plan.reasons)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_reader_of_the_attempted_contract_is_enumerated(self) -> None:
        """A new reader must say whether it binds new reports or reads history.

        The enumeration lives in `effective_attempted_cards`'s docstring; this
        walks `references/*.py` and `tools/*.py` for every read of the declared
        set, its field problems, the effective-set helper and the prospective
        validator, and fails on a reader the list does not name — or a name the
        list keeps after its reader is gone. The floor guards the vacuous sweep:
        the validator, the helper, `check`, the staged plan, draft preflight and
        resume can never legitimately stop reading it.
        """
        documented = {
            "::".join(match)
            for match in re.findall(
                r"^\s*- `([\w./-]+\.py)::([\w<>]+)`",
                GUARD.effective_attempted_cards.__doc__ or "",
                re.MULTILINE,
            )
        }
        readers = attempted_contract_readers()

        self.assertGreaterEqual(len(readers), 6, readers)
        self.assertEqual(
            sorted(readers - documented), [], "readers the enumeration does not name"
        )
        self.assertEqual(
            sorted(documented - readers), [], "enumerated names that read nothing"
        )


@test_level(E2E_LEVEL)
class HeadlessAttemptedCardSubsetTests(_FindingGuardSupport, unittest.TestCase):
    """With no HEAD at all every report is new, so bare `check` still binds it.

    An unborn repository and a root outside Git both leave `check` with nothing
    to compare against, so the base comparison is skipped and says so. The
    attempted-card contract is not a comparison: it binds whatever is absent
    from HEAD, which is every report here. `open` stays a lenient derivation.
    """

    MISMATCHED = AttemptedCardSubsetContractTests.implementation(
        attempted="`IMPL-01`, `IMPL-02`"
    )
    WELL_FORMED = AttemptedCardSubsetContractTests.implementation(
        attempted="`docs/impl-guides/guide.md#IMPL-01`, "
        "`docs/impl-guides/guide.md#IMPL-02`"
    )

    def headless_root(self, where: str, report: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        if where == "unborn repository":
            self.init_git(root)
        self.write(root, "docs/audits/review.md", SOURCE)
        self.write(root, "docs/impl-guides/guide.md", GUIDE)
        self.write(root, "docs/impl-guides/impl.md", report)
        return root

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_bare_check_without_head_refuses_a_mismatched_new_report(self) -> None:
        for where in ("unborn repository", "outside Git"):
            with self.subTest(where=where):
                root = self.headless_root(where, self.MISMATCHED)

                check = self.run_guard(root, "check")
                opened = self.run_guard(root, "open")

                self.assertEqual(check.returncode, 1, check.stderr)
                self.assertIn(
                    "ERROR: docs/impl-guides/impl.md: implementation card-set "
                    "equality failed",
                    check.stderr,
                )
                self.assertIn("no Git HEAD to compare with", check.stderr)
                self.assertIn(
                    "the attempted-card contract was applied to every report",
                    check.stderr,
                )
                self.assertEqual(opened.returncode, 0, opened.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_bare_check_without_head_accepts_a_well_formed_new_report(self) -> None:
        for where in ("unborn repository", "outside Git"):
            with self.subTest(where=where):
                root = self.headless_root(where, self.WELL_FORMED)

                check = self.run_guard(root, "check")

                self.assertEqual(check.returncode, 0, check.stderr)
                self.assertIn("no Git HEAD to compare with", check.stderr)
                self.assertTrue(check.stdout.startswith("finding guard: ok"))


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


@test_level(E2E_LEVEL)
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
                    ("2026-08-03", identity("docs/audits/review.md#CR-01"), decision),
                    ("2026-08-05", identity("docs/audits/review.md#CR-02"), verify),
                ],
            )
            result = self.run_guard(root, "closed")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("closed findings: 2 / 3", result.stdout)
            self.assertIn(
                f"| — | 2026-08-03 | critical | `{identity('docs/audits/review.md#CR-01')}` | "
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
                    ("2026-07-02", identity("docs/audits/review.md#CR-01"), decision),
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
                ("2026-08-05", identity("docs/audits/review.md#CR-02"), verify),
                GUARD.closed_findings(analysis),
            )
            self.assertNotIn(
                identity("docs/audits/review.md#CR-02"), self.open_refs(analysis)
            )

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
            self.assertEqual(still_open, {identity("docs/audits/review.md#CR-03")})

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


@test_level(E2E_LEVEL)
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

    @gate_scope(WHOLE_TREE_SCOPE)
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

        # Re-derived on 2026-11-27 (D1-A/D3-A): the five converted sweeps plus the
        # narrowing test are the six readers left once the discovery sweep went.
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

    @gate_scope(WHOLE_TREE_SCOPE)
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

    @gate_scope(WHOLE_TREE_SCOPE)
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

        # D3-A: unbound, the subject is the shipped Markdown plus exactly one
        # lifecycle document — the newest under `docs/` by its own minute stamp.
        on_disk = [path for path in tracked if (ROOT / path).is_file()]
        lifecycle = [path for path in on_disk if path.startswith("docs/")]
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop(GATE_SCOPE_ENVIRONMENT, None)
            os.environ.pop(STAGED_SUBJECT_ENVIRONMENT, None)
            subject = corpus_subject_paths()
            self.assertTrue(sweeping_the_whole_corpus())
        self.assertEqual(
            subject[:-1],
            tuple(path for path in on_disk if not path.startswith("docs/")),
        )
        self.assertEqual(
            subject[-1:],
            tuple(
                path
                for path, _ in gate_document_subjects(
                    [(path, path) for path in lifecycle], role="document", staged=None
                )
            ),
        )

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


@test_level(E2E_LEVEL)
class ArtifactRootTests(_FindingGuardSupport, unittest.TestCase):
    """IMPL-5: an artifact resolves under either root, and the move is opt-in.

    A repository the toolkit newly enters is born under `docs/plumbrule/`; one
    that already carries its artifacts under the bare `docs/` keeps them, because
    every committed artifact is immutable. The four scenarios the card names are
    one test each, and the two migration outcomes are the last two.
    """

    TOOLKIT = "docs/plumbrule"

    def under_toolkit_root(self, root: Path) -> None:
        """The same fixture, written under the toolkit root and cited under the bare one."""

        self.write(root, f"{self.TOOLKIT}/audits/review.md", SOURCE)
        self.write(root, f"{self.TOOLKIT}/impl-guides/guide.md", GUIDE)
        self.write(root, f"{self.TOOLKIT}/impl-guides/impl.md", IMPLEMENTATION)
        self.write(root, f"{self.TOOLKIT}/impl-guides/verify.md", VERIFICATION)

    def under_bare_root(self, root: Path) -> None:
        def legacy_content(text: str) -> str:
            return text.replace(
                "docs/plumbrule/audits/", identity("docs/audits") + "/"
            ).replace("docs/plumbrule/impl-guides/", identity("docs/impl-guides") + "/")

        self.write(root, identity("docs/audits/review.md"), legacy_content(SOURCE))
        self.write(root, identity("docs/impl-guides/guide.md"), legacy_content(GUIDE))
        self.write(
            root,
            identity("docs/impl-guides/impl.md"),
            legacy_content(IMPLEMENTATION),
        )
        self.write(
            root,
            identity("docs/impl-guides/verify.md"),
            legacy_content(VERIFICATION),
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_repository_holding_only_the_toolkit_root_resolves_every_citation(
        self,
    ) -> None:
        """The unit scenario: the file moved, the citation did not.

        Every `**Source:**`, Scope and outcome ref in this fixture still names
        `docs/audits/…` and `docs/impl-guides/…`, exactly as a committed,
        immutable report would after a migration. Nothing was rewritten, so the
        graph must be identical to the one the bare root produces — which the
        last assertion states as an equality rather than as two counts.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.under_toolkit_root(root)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                analysis.findings,
                {
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-02"),
                },
            )
            self.assertEqual(
                set(analysis.cards),
                {
                    identity("docs/impl-guides/guide.md#IMPL-01"),
                    identity("docs/impl-guides/guide.md#IMPL-02"),
                },
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_repository_holding_only_the_bare_root_is_unchanged(self) -> None:
        """The established repository, which is this one: nothing about it moves."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.under_bare_root(root)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                analysis.findings,
                {
                    identity("docs/audits/review.md#CR-01"),
                    identity("docs/audits/review.md#CR-02"),
                },
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_repository_holding_both_roots_discovers_both_without_doubling_one(
        self,
    ) -> None:
        """Both roots are walked; the same name under both is one identity too many.

        The legal half puts the source under the toolkit root and the delivery
        chain under the bare one, which is what a half-migrated repository looks
        like. The refused half is the collision: two files claiming one ref.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, f"{self.TOOLKIT}/audits/review.md", SOURCE)
            self.write(root, identity("docs/impl-guides/guide.md"), GUIDE)
            self.write(root, identity("docs/impl-guides/impl.md"), IMPLEMENTATION)
            self.write(root, identity("docs/impl-guides/verify.md"), VERIFICATION)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(len(analysis.findings), 2)
            self.assertEqual(len(analysis.cards), 2)

            self.write(root, identity("docs/audits/review.md"), SOURCE)
            collided = GUARD.analyze(root)

            self.assertTrue(
                any(
                    ("already holds the identity " + identity("docs/audits/review.md"))
                    in error
                    for error in collided.errors
                ),
                collided.errors,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_ref_written_under_either_root_names_the_same_finding(self) -> None:
        """The other direction: the citation moved, the file did not.

        A guide authored in a migrated repository writes its refs under
        `docs/plumbrule/`, and it must still name a source that physically sits
        at the bare root — otherwise the two roots resolve only when the writer
        happened to pick the one the file is under, which is not resolution.

        Measured while walking this card: narrowing the ref pattern back to the
        bare root alone left every other test here green, because they all cite
        in bare form. This is the assertion that reddens on it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, identity("docs/audits/review.md"), SOURCE)
            self.write(
                root,
                "docs/plumbrule/impl-guides/guide.md",
                "# Guide written after a migration\n"
                "\n"
                "### IMPL-01: First\n"
                "**Source:** `docs/plumbrule/audits/review.md#CR-01`\n"
                "\n"
                "## Handoff\n"
                "- Source: `docs/plumbrule/audits/review.md`\n"
                "- Scope: `docs/plumbrule/audits/review.md#CR-01`\n"
                "- State: `planned`\n"
                "- Evidence: `uncommitted`\n"
                "- Next: `/start-impl docs/plumbrule/impl-guides/guide.md`\n",
            )

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                analysis.cards[identity("docs/impl-guides/guide.md#IMPL-01")].sources,
                (identity("docs/audits/review.md#CR-01"),),
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_migration_refuses_and_names_the_first_committed_citation(
        self,
    ) -> None:
        """The established repository's honest answer, and it moves nothing.

        `docs/audits/review.md` is read first and cites nothing under the roots;
        the guide is next and its `**Source:**` ref is the first citation a move
        would strand. Naming it is the whole value of the refusal — an operator
        who is told only "no" cannot check the claim.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.under_bare_root(root)
            self.git(root, "add", "-A")
            self.git(root, "commit", "-qm", "artifacts")

            code, stderr = self.run_guard_in_process(root, "migrate")

            self.assertEqual(code, 1, stderr)
            self.assertIn((identity("docs/impl-guides/guide.md") + " cites"), stderr)
            self.assertIn(identity("docs/audits/review.md#CR-01"), stderr)
            self.assertTrue((root / identity("docs/audits/review.md")).is_file())
            self.assertFalse((root / self.TOOLKIT).exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_migration_succeeds_where_no_committed_citation_would_move(
        self,
    ) -> None:
        """The repository the toolkit newly enters: nothing is frozen yet, so it moves."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.under_bare_root(root)

            code, stderr = self.run_guard_in_process(root, "migrate")

            self.assertEqual(code, 0, stderr)
            for relative in (
                "audits/review.md",
                "impl-guides/guide.md",
                "impl-guides/impl.md",
                "impl-guides/verify.md",
            ):
                with self.subTest(relative=relative):
                    self.assertTrue((root / self.TOOLKIT / relative).is_file())
                    self.assertFalse((root / "docs" / relative).exists())

            analysis = GUARD.analyze(root)
            self.assertEqual(analysis.errors, [])
            self.assertEqual(len(analysis.findings), 2)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_other_migration_refusal_stops_before_a_rename(self) -> None:
        """The three remaining ways to say no, and none of them moves anything.

        A discovery error is not a migration input. An already-occupied
        destination needs no check of its own — the occupying file is an
        artifact carrying the moving file's identity, so `_discover`'s collision
        refusal reaches it first, which is why this asserts that message rather
        than one the migration would have had to restate. And `--base` names a
        commit for a command that compares nothing.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.under_bare_root(root)
            (root / identity("docs/audits/link.md")).symlink_to(
                root / identity("docs/audits/review.md")
            )

            refused = GUARD.migrate_to_toolkit_root(root)

            self.assertTrue(
                any("symlinked artifact" in error for error in refused.refusals),
                refused.refusals,
            )
            self.assertEqual(refused.moved, ())
            (root / identity("docs/audits/link.md")).unlink()

            self.write(root, f"{self.TOOLKIT}/impl-guides/impl.md", IMPLEMENTATION)
            occupied = GUARD.migrate_to_toolkit_root(root)

            self.assertEqual(occupied.moved, ())
            self.assertTrue(
                any(
                    (
                        "already holds the identity "
                        + identity("docs/impl-guides/impl.md")
                    )
                    in error
                    for error in occupied.refusals
                ),
                occupied.refusals,
            )
            self.assertTrue((root / identity("docs/impl-guides/guide.md")).is_file())

            code, stderr = self.run_guard_in_process(root, "migrate", "--base", "HEAD")
            self.assertEqual(code, 1)
            self.assertIn("does not accept --base", stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_git_that_cannot_answer_refuses_rather_than_migrating_blind(
        self,
    ) -> None:
        """The two reads the refusal rests on, each wedged in turn.

        Whether a committed citation exists is derived from `ls-tree` and
        `show`. A migration that could not run either has not established that
        no citation would be stranded, and moving files on that silence is the
        one outcome worse than refusing — so each wedge must refuse, and the
        bare root must still hold every artifact afterwards.
        """
        for subcommand in ("ls-tree", "show"):
            with (
                self.subTest(subcommand=subcommand),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.init_git(root)
                self.under_bare_root(root)
                self.git(root, "add", "-A")
                self.git(root, "commit", "-qm", "artifacts")

                code, stderr = self.run_guard_in_process(
                    root, "migrate", wedge=self.wedged_git(subcommand)
                )

                self.assertEqual(code, 1, stderr)
                self.assertIn("timed out", stderr)
                self.assertTrue((root / identity("docs/audits/review.md")).is_file())
                self.assertFalse((root / self.TOOLKIT).exists())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_repository_already_under_the_toolkit_root_has_nothing_to_move(
        self,
    ) -> None:
        """Idempotence, and the reason it is not a special case.

        Nothing sits under a bare root, so the planned move is empty and the run
        succeeds having done nothing — the answer a second invocation must give.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.under_toolkit_root(root)

            migration = GUARD.migrate_to_toolkit_root(root)

            self.assertEqual((migration.moved, migration.refusals), ((), ()))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_no_ordinary_command_moves_a_file(self) -> None:
        """The migration is never implicit — the edge case, read as a measurement.

        `check`, `open` and `cards` are the commands every skill actually runs.
        Running all three and then finding the tree byte-identical is what makes
        "opt-in" a fact rather than a claim about call sites.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.under_bare_root(root)
            before = sorted(
                path.relative_to(root).as_posix()
                for path in (root / "docs").rglob("*.md")
            )

            for command in ("check", "open", "cards"):
                with self.subTest(command=command):
                    code, stderr = self.run_guard_in_process(root, command)
                    self.assertEqual(code, 0, stderr)

            self.assertEqual(
                sorted(
                    path.relative_to(root).as_posix()
                    for path in (root / "docs").rglob("*.md")
                ),
                before,
            )
            self.assertFalse((root / self.TOOLKIT).exists())


# --- IMPL-24 repair: re-export what IMPL-5's shard split moved -----------------------
#
# `IV-02` (`…-2147-verify-report-20260907-0845.md`): `IMPL-5`'s shard split moved
# `FindingGuardTestsShard2` into `tests/test_finding_guard_2.py` with no re-export, so a
# committed `Read how` cell naming it on this module by attribute would raise
# `AttributeError` instead of measuring. Bound as a plain, top-level `NAME = ...`
# assignment, never a `from ... import`, matching
# `tests/test_report_content_contract.py`'s `ShardTwoReExportTests` precedent exactly.
#
# The sibling module imports names back from this one, near its own top, so when *it*
# is the process's entry point (`tools/concurrent_test_run.py` runs every module in its
# own subprocess, so this genuinely happens) this module is pulled in as its dependency
# before it has bound anything of its own; grabbing its class eagerly here in that one
# pass would recurse into a module still mid-import and raise. `sys.modules` already
# holds it, partial, in exactly that pass — nothing further is imported there, and
# `getattr(..., None)` reads whatever is actually bound instead of raising. This block
# sits at the end of the file, after every name the sibling module could need from this
# one is already defined, for the same reason.
_shard_2 = sys.modules.get("tests.test_finding_guard_2")
if _shard_2 is None:
    _shard_2 = importlib.import_module("tests.test_finding_guard_2")

FindingGuardTestsShard2 = getattr(_shard_2, "FindingGuardTestsShard2", None)


@gate_scope(WHOLE_TREE_SCOPE)
class ProspectiveProxyReadingGuardTests(_FindingGuardSupport, unittest.TestCase):
    """`check` refuses an undeclared proxy reading in a report its author can still edit.

    A consumer's staged gates run only the lossless check, so this is the one
    place the rule reaches them before commit; the 61 committed reports that carry
    such a row stay admitted because the scope is `_active_at_head`.
    """

    PATH = "docs/audits/review.md"
    UNDECLARED = "`grep -rn foo src`"
    DECLARED = (
        "`grep -rn foo src` proxy: matches the text foo; "
        "negative control: src/bar.py \u2192 0 matches"
    )
    EXACT = "`python3 references/finding_guard.py open`"

    def row(self, read_how: str) -> str:
        return f"| `{self.PATH}#CR-01` | x | {read_how} | 1; target: 0 |"

    def report(self, read_how: str) -> str:
        return EFFECT_SOURCE.format(rows=f"{self.row(read_how)}\n{EFFECT_ROW_TWO}")

    def repository(self, root: Path, committed: str | None = None) -> None:
        """A base commit, plus `committed` at the report path when given."""
        self.init_git(root)
        self.write(root, "README.md", "base\n")
        if committed is not None:
            self.write(root, self.PATH, committed)
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "base")

    def refusals(self, root: Path, base: str = "HEAD") -> list[str]:
        analysis = GUARD.analyze(root)
        self.assertEqual(analysis.errors, [])
        return GUARD.guard_changes(root, base, analysis)

    @staticmethod
    def proxy(errors: list[str]) -> list[str]:
        return [error for error in errors if "proxy" in error.split()]

    def test_an_undeclared_row_is_refused_and_a_declared_or_exact_one_is_not(
        self,
    ) -> None:
        for name, read_how, refused in (
            ("undeclared", self.UNDECLARED, True),
            ("declared", self.DECLARED, False),
            ("exact", self.EXACT, False),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.write(root, self.PATH, self.report(read_how))
                code, stderr = self.run_guard_in_process(
                    root, "check", "--base", "HEAD"
                )
                self.assertEqual(refused, code != 0, stderr)
                self.assertEqual(refused, bool(self.proxy(stderr.splitlines())))

    def test_the_same_text_at_a_committed_path_is_history(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.write(root, self.PATH, self.report(self.UNDECLARED))
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "the report")
            # `HEAD~1` keeps the committed report in `changed`: only the scope by
            # `_active_at_head` admits it, as for the cell-count rule.
            self.assertEqual([], self.refusals(root, base="HEAD~1"))

    def test_a_completed_handoff_less_stub_is_read_as_new(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root, committed="# Review\n\nDraft.\n")
            self.write(root, self.PATH, self.report(self.UNDECLARED))
            self.assertEqual(1, len(self.proxy(self.refusals(root))))

    def test_a_git_that_never_answers_is_an_error_naming_the_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.write(root, self.PATH, self.report(self.UNDECLARED))
            current = {a.path: a for a in GUARD.analyze(root).artifacts}
            with patch.object(
                GUARD.subprocess, "run", side_effect=self.wedged_git("show")
            ):
                errors = GUARD._proxy_reading_errors(root, {self.PATH}, current, "")
        self.assertEqual([f"{self.PATH}: git show timed out (60s)"], errors)

    def test_the_toolkit_root_is_imported_only_for_a_candidate(self) -> None:
        toolkit = str(ROOT)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.write(root, self.PATH, self.report(self.EXACT))
            current = {a.path: a for a in GUARD.analyze(root).artifacts}
            for changed, inserted in ((set(), False), ({self.PATH}, True)):
                with patch.object(
                    sys, "path", [p for p in sys.path if p != toolkit]
                ) as path:
                    self.assertEqual(
                        [], GUARD._proxy_reading_errors(root, changed, current, "")
                    )
                    self.assertEqual(inserted, toolkit in path)

    def test_a_script_run_imports_the_reader_without_the_repository_on_the_path(
        self,
    ) -> None:
        """Script mode puts `references/` alone on `sys.path`, so `tools` needs the insert."""
        inherited = os.environ.get("PYTHONPATH", "")
        kept = [
            entry
            for entry in inherited.split(os.pathsep)
            if entry and Path(entry).resolve() != ROOT
        ]
        environment = dict(os.environ, PYTHONPATH=os.pathsep.join(kept))
        for name, read_how, refused in (
            ("undeclared", self.UNDECLARED, True),
            ("declared", self.DECLARED, False),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.write(root, self.PATH, self.report(read_how))
                result = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "references" / "finding_guard.py"),
                        "check",
                        "--root",
                        str(root),
                        "--base",
                        "HEAD",
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                    cwd=root,
                    env=environment,
                )
                output = result.stdout + result.stderr
                self.assertNotIn("ModuleNotFoundError", output)
                self.assertEqual(refused, result.returncode != 0, output)
                self.assertEqual(refused, bool(self.proxy(output.split("\n"))))


@gate_scope(WHOLE_TREE_SCOPE)
class ProspectiveNegativeControlGuardTests(_FindingGuardSupport, unittest.TestCase):
    PATH = "docs/audits/review.md"
    BAD = (
        '`python3 -c 1` — proxy: printed keys; negative control: alt → {"a": 0, "b": 1}'
    )
    NAMED = BAD + "; unreached: {b}"
    GOOD = (
        '`python3 -c 1` — proxy: printed keys; negative control: alt → {"a": 0, "b": 0}'
    )

    def row(self, read_how: str) -> str:
        return f'| `{self.PATH}#CR-01` | x | {read_how} | {{"a": 1, "b": 1}} |'

    def report(self, read_how: str) -> str:
        return EFFECT_SOURCE.format(rows=f"{self.row(read_how)}\n{EFFECT_ROW_TWO}")

    @staticmethod
    def control(errors: list[str] | str) -> list[str]:
        return [error for error in errors.splitlines() if "control" in error.split()]

    def repository(self, root: Path, committed: str | None = None) -> None:
        self.init_git(root)
        self.write(root, "README.md", "base\n")
        if committed is not None:
            self.write(root, self.PATH, committed)
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "base")

    def test_new_control_rows_refuse_unmoved_keys_and_admit_the_other_cases(
        self,
    ) -> None:
        for name, read_how, refused in (
            ("unmoved", self.BAD, True),
            ("named", self.NAMED, False),
            ("reaches every key", self.GOOD, False),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.write(root, self.PATH, self.report(read_how))

                code, stderr = self.run_guard_in_process(
                    root, "check", "--base", "HEAD"
                )

                self.assertEqual(refused, code != 0, stderr)
                self.assertEqual(refused, bool(self.control(stderr)))

    def test_the_same_text_at_a_committed_path_is_history(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.write(root, self.PATH, self.report(self.BAD))
            self.git(root, "add", self.PATH)
            self.git(root, "commit", "-qm", "the report")

            code, stderr = self.run_guard_in_process(root, "check", "--base", "HEAD~1")

        self.assertEqual(0, code, stderr)
        self.assertEqual([], self.control(stderr))

    def test_the_real_script_imports_both_readers_without_the_root_on_pythonpath(
        self,
    ) -> None:
        inherited = os.environ.get("PYTHONPATH", "")
        kept = [
            entry
            for entry in inherited.split(os.pathsep)
            if entry and Path(entry).resolve() != ROOT
        ]
        environment = dict(os.environ, PYTHONPATH=os.pathsep.join(kept))
        for name, read_how, refused in (
            ("unmoved", self.BAD, True),
            ("named", self.NAMED, False),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.write(root, self.PATH, self.report(read_how))
                result = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "references" / "finding_guard.py"),
                        "check",
                        "--root",
                        str(root),
                        "--base",
                        "HEAD",
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                    cwd=root,
                    env=environment,
                )
                output = result.stdout + result.stderr

                self.assertNotIn("ModuleNotFoundError", output)
                self.assertEqual(refused, result.returncode != 0, output)
                self.assertEqual(refused, bool(self.control(output)))


@gate_scope(WHOLE_TREE_SCOPE)
class IdenticalNegativeControlGuardTests(_FindingGuardSupport, unittest.TestCase):
    PATH = "docs/audits/review.md"
    BAD = "`python3 -c 1` — proxy: output; negative control: alt → True False"
    GOOD = "`python3 -c 1` — proxy: output; negative control: alt → False False"
    VALUE = "True False"

    def row(self, read_how: str) -> str:
        return f"| `{self.PATH}#CR-01` | x | {read_how} | {self.VALUE} |"

    def report(self, read_how: str) -> str:
        return EFFECT_SOURCE.format(rows=f"{self.row(read_how)}\n{EFFECT_ROW_TWO}")

    @staticmethod
    def control(errors: list[str] | str) -> list[str]:
        return [error for error in errors.splitlines() if "control" in error.split()]

    def repository(self, root: Path) -> None:
        self.init_git(root)
        self.write(root, "README.md", "base\n")
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "base")

    def test_in_process_guard_refuses_identical_and_admits_discriminating_rows(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.write(root, self.PATH, self.report(self.BAD))

            code, stderr = self.run_guard_in_process(root, "check", "--base", "HEAD")

            self.assertNotEqual(0, code, stderr)
            self.assertTrue(self.control(stderr), stderr)

            self.write(root, self.PATH, self.report(self.GOOD))
            code, stderr = self.run_guard_in_process(root, "check", "--base", "HEAD")

            self.assertEqual(0, code, stderr)
            self.assertEqual([], self.control(stderr))

    def test_an_identical_row_is_admitted_once_committed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.write(root, self.PATH, self.report(self.BAD))
            self.git(root, "add", self.PATH)
            self.git(root, "commit", "-qm", "the report")

            code, stderr = self.run_guard_in_process(root, "check", "--base", "HEAD~1")

        self.assertEqual(0, code, stderr)
        self.assertEqual([], self.control(stderr))

    def test_real_script_imports_the_reader_without_repository_pythonpath(self) -> None:
        inherited = os.environ.get("PYTHONPATH", "")
        kept = [
            entry
            for entry in inherited.split(os.pathsep)
            if entry and Path(entry).resolve() != ROOT
        ]
        environment = dict(os.environ, PYTHONPATH=os.pathsep.join(kept))
        for name, read_how, refused in (
            ("identical", self.BAD, True),
            ("discriminating", self.GOOD, False),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.write(root, self.PATH, self.report(read_how))
                result = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "references" / "finding_guard.py"),
                        "check",
                        "--root",
                        str(root),
                        "--base",
                        "HEAD",
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                    cwd=root,
                    env=environment,
                )
                output = result.stdout + result.stderr

                self.assertNotIn("ModuleNotFoundError", output)
                self.assertEqual(refused, result.returncode != 0, output)
                self.assertEqual(refused, bool(self.control(output)))


@gate_scope(WHOLE_TREE_SCOPE)
class StrictSubsetNegativeControlGuardTests(_FindingGuardSupport, unittest.TestCase):
    PATH = "docs/audits/review.md"
    BAD = '`python3 -c 1` — proxy: printed keys; negative control: alt → {"b": False}'
    EMPTY_CONTROL = "`python3 -c 1` — proxy: printed keys; negative control: alt → {}"
    EMPTY_UNREACHED = BAD + "; unreached: {}"
    NAMED = BAD + "; unreached: {a}"
    EXTRA_KEY = (
        "`python3 -c 1` — proxy: printed keys; negative control: alt → "
        '{"b": False, "c": True}'
    )

    def row(self, read_how: str) -> str:
        return f'| `{self.PATH}#CR-01` | x | {read_how} | {{"a": 1, "b": 1}} |'

    def report(self, read_how: str) -> str:
        return EFFECT_SOURCE.format(rows=f"{self.row(read_how)}\n{EFFECT_ROW_TWO}")

    @staticmethod
    def control(errors: list[str] | str) -> list[str]:
        return [error for error in errors.splitlines() if "control" in error.split()]

    def repository(self, root: Path, committed: str | None = None) -> None:
        self.init_git(root)
        self.write(root, "README.md", "base\n")
        if committed is not None:
            self.write(root, self.PATH, committed)
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "base")

    def test_new_control_rows_refuse_unreached_keys_and_admit_boundaries(
        self,
    ) -> None:
        for name, read_how, refused in (
            ("strict subset", self.BAD, True),
            ("empty unreached", self.EMPTY_UNREACHED, True),
            ("named absent key", self.NAMED, False),
            ("extra control key", self.EXTRA_KEY, False),
            ("empty control", self.EMPTY_CONTROL, False),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.write(root, self.PATH, self.report(read_how))

                code, stderr = self.run_guard_in_process(
                    root, "check", "--base", "HEAD"
                )

                self.assertEqual(refused, code != 0, stderr)
                self.assertEqual(refused, bool(self.control(stderr)))

    def test_the_same_text_at_a_committed_path_is_history(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.write(root, self.PATH, self.report(self.BAD))
            self.git(root, "add", self.PATH)
            self.git(root, "commit", "-qm", "the report")

            code, stderr = self.run_guard_in_process(root, "check", "--base", "HEAD~1")

        self.assertEqual(0, code, stderr)
        self.assertEqual([], self.control(stderr))

    def test_the_real_script_imports_both_readers_without_the_root_on_pythonpath(
        self,
    ) -> None:
        inherited = os.environ.get("PYTHONPATH", "")
        kept = [
            entry
            for entry in inherited.split(os.pathsep)
            if entry and Path(entry).resolve() != ROOT
        ]
        environment = dict(os.environ, PYTHONPATH=os.pathsep.join(kept))
        for name, read_how, refused in (
            ("strict subset", self.BAD, True),
            ("named absent key", self.NAMED, False),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.write(root, self.PATH, self.report(read_how))
                result = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "references" / "finding_guard.py"),
                        "check",
                        "--root",
                        str(root),
                        "--base",
                        "HEAD",
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                    cwd=root,
                    env=environment,
                )
                output = result.stdout + result.stderr

                self.assertNotIn("ModuleNotFoundError", output)
                self.assertEqual(refused, result.returncode != 0, output)
                self.assertEqual(refused, bool(self.control(output)))


class ShardTwoReExportTests(unittest.TestCase):
    """IMPL-24: names `IMPL-5`'s shard split moved off this module resolve again here."""

    RE_EXPORTED_NAMES = ("FindingGuardTestsShard2",)

    @gate_scope(WHOLE_TREE_SCOPE)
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

    @gate_scope(WHOLE_TREE_SCOPE)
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


class HistoricalNotReadRecoveryTests(_FindingGuardSupport, unittest.TestCase):
    SOURCE_PATH = "docs/audits/outcome-a.md"
    RECOVERY_PATH = "docs/audits/history.md"
    RECOVERY = """# Outcome review recovery
- **Mode:** not-read-recovery

## Recovery evidence
Recovered reading.

## Handoff
- Source: `docs/audits/outcome-a.md`
- Scope: `docs/audits/outcome-a.md#EFF-01`
- State: reviewed
- Evidence: recovered reading
- Next: done
"""

    def source_report(self) -> str:
        return """# Outcome review

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| EFF-01 | medium | app | Gap |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-a.md#EFF-01` | x | `echo 1` | 1; target: 0 |

## Handoff
- Source: source
- Scope: EFF-01
- State: reviewed
- Evidence: reading
- Next: done
"""

    def repository(self, root: Path) -> None:
        self.init_git(root)
        self.write(root, self.SOURCE_PATH, self.source_report())
        self.write(root, self.RECOVERY_PATH, self.RECOVERY)
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "historical outcome recovery")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_conventional_recovery_names_keep_the_same_history_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.RECOVERY_PATH = "docs/audits/outcome-rec-old.md"
            self.repository(root)
            historical = self.run_guard(root, "check", "--base", "HEAD")
            self.assertEqual(0, historical.returncode, historical.stderr)
            path = "docs/audits/outcome-rec-new.md"
            self.write(root, path, self.RECOVERY)
            prospective = self.run_guard(root, "check", "--base", "HEAD")
            self.assertNotEqual(0, prospective.returncode)
            reason = "not-read-recovery reports are historical only"
            self.assertIn(reason, prospective.stderr)
            self.git(root, "add", path)
            plan = GUARD.derive_staged_gate_plan(root)
            self.assertFalse(plan.executable)
            self.assertIn(reason, " ".join(plan.reasons))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_cli_admits_committed_recovery_and_refuses_a_new_copy(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)

            historical = self.run_guard(root, "check", "--base", "HEAD")

            self.assertEqual(0, historical.returncode, historical.stderr)
            new_path = "docs/audits/prospective.md"
            for scope_ref in (f"{self.SOURCE_PATH}#EFF-01", "none"):
                with self.subTest(scope_ref=scope_ref):
                    self.write(
                        root,
                        new_path,
                        self.RECOVERY.replace(
                            f"`{self.SOURCE_PATH}#EFF-01`", scope_ref
                        ),
                    )
                    prospective = self.run_guard(root, "check", "--base", "HEAD")
                    self.assertNotEqual(0, prospective.returncode, prospective.stderr)
                    self.assertIn(
                        "not-read-recovery reports are historical only",
                        prospective.stderr,
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_mode_spelling_reads_committed_history_and_refuses_a_new_copy(
        self,
    ) -> None:
        bulleted = "- **Mode:** not-read-recovery"
        for spelling in (
            "**Mode:** not-read-recovery",
            "- **Mode:** `not-read-recovery`",
            "**Mode:** `not-read-recovery`",
        ):
            with (
                self.subTest(spelling=spelling),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.RECOVERY = type(self).RECOVERY.replace(bulleted, spelling)
                self.repository(root)
                for command in (("check", "--base", "HEAD"), ("open",)):
                    historical = self.run_guard(root, *command)
                    self.assertEqual(0, historical.returncode, historical.stderr)
                self.write(root, "docs/audits/prospective.md", self.RECOVERY)
                prospective = self.run_guard(root, "check", "--base", "HEAD")
                self.assertEqual(
                    (1, True),
                    (
                        prospective.returncode,
                        "not-read-recovery reports are historical only"
                        in prospective.stderr,
                    ),
                    prospective.stderr,
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_committed_recovery_scope_must_resolve_to_source_findings(self) -> None:
        for missing_ref in (
            f"{self.SOURCE_PATH}#EFF-99",
            "docs/audits/unrelated.md#EFF-01",
        ):
            with (
                self.subTest(missing_ref=missing_ref),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.init_git(root)
                self.write(root, self.SOURCE_PATH, self.source_report())
                self.write(
                    root,
                    self.RECOVERY_PATH,
                    self.RECOVERY.replace(f"{self.SOURCE_PATH}#EFF-01", missing_ref),
                )
                self.git(root, "add", ".")
                self.git(root, "commit", "-qm", "invalid historical recovery")
                result = self.run_guard(root, "check", "--base", "HEAD")
                self.assertNotEqual(0, result.returncode, result.stderr)
                self.assertIn(
                    f"Handoff Scope names missing source finding {GUARD._canonical_artifact_path(missing_ref)}",
                    result.stderr,
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_editing_a_historical_recovery_report_stays_immutable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.write(
                root,
                self.RECOVERY_PATH,
                self.RECOVERY.replace("Recovered reading.", "Edited reading."),
            )

            result = self.run_guard(root, "check", "--base", "HEAD")

        self.assertNotEqual(0, result.returncode, result.stderr)
        self.assertIn("committed lifecycle artifact is immutable", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_gate_refuses_a_new_recovery_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            new_path = "docs/audits/prospective.md"
            for scope_ref in (f"{self.SOURCE_PATH}#EFF-01", "none"):
                with self.subTest(scope_ref=scope_ref):
                    self.write(
                        root,
                        new_path,
                        self.RECOVERY.replace(
                            f"`{self.SOURCE_PATH}#EFF-01`", scope_ref
                        ),
                    )
                    self.git(root, "add", new_path)
                    plan = GUARD.derive_staged_gate_plan(root)
                    self.assertFalse(plan.executable)
                    self.assertIn(
                        "not-read-recovery reports are historical only",
                        " ".join(plan.reasons),
                    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_nonlegacy_shapes_get_no_scope_exemption(self) -> None:
        variants = (
            self.RECOVERY.replace("## Recovery evidence\nRecovered reading.\n\n", ""),
            self.RECOVERY.replace("not-read-recovery", "read-recovery"),
            self.RECOVERY.replace("not-read-recovery", "closing").replace(
                "## Recovery evidence\nRecovered reading.\n\n", ""
            ),
            self.RECOVERY.replace("`docs/audits/outcome-a.md#EFF-01`", "EFF-01"),
        )
        for index, content in enumerate(variants):
            with self.subTest(index=index), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.init_git(root)
                self.write(root, "README.md", "base\n")
                self.git(root, "add", "README.md")
                self.git(root, "commit", "-qm", "base")
                self.write(root, f"docs/audits/outcome-rec-{index}.md", content)

                result = self.run_guard(root, "check", "--base", "HEAD")

                self.assertNotEqual(0, result.returncode, result.stderr)
                self.assertIn("Handoff Scope", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_incomplete_handoff_still_fails_for_a_recovery_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "README.md", "base\n")
            self.git(root, "add", "README.md")
            self.git(root, "commit", "-qm", "base")
            incomplete = self.RECOVERY.replace("- Evidence: recovered reading\n", "")
            self.write(root, self.RECOVERY_PATH, incomplete)

            result = self.run_guard(root, "check", "--base", "HEAD")

        self.assertNotEqual(0, result.returncode, result.stderr)
        self.assertIn("incomplete Handoff", result.stderr)


class OrdinaryAchievedMeasurementTests(_FindingGuardSupport, unittest.TestCase):
    SOURCE_PATH = "docs/audits/outcome-review-original-20261002-1200.md"
    REPORT_PATH = "docs/audits/outcome-review-closing-20261002-1201.md"

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_ordinary_achieved_row_adds_no_error_and_leaves_its_eff_open(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, self.SOURCE_PATH, SOURCE.replace("CR-", "EFF-"))
            refs = {
                identity(f"{self.SOURCE_PATH}#EFF-01"),
                identity(f"{self.SOURCE_PATH}#EFF-02"),
            }
            self.write(
                root,
                self.REPORT_PATH,
                f"""# Outcome Review
- **Mode:** closing
## Measurements
| Finding | Class |
|---|---|
| `{min(refs)}` | achieved |
## Handoff
- Source: `{self.SOURCE_PATH}`
- Scope: none
- State: reviewed
- Evidence: reading
- Next: none
""",
            )
            analysis = GUARD.analyze(root)
            self.assertEqual(analysis.errors, [])
            self.assertEqual({ref for _, ref, _ in GUARD.open_findings(analysis)}, refs)


@test_level(E2E_LEVEL)
class RootRetainedEvidenceTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    def staged_plan(
        self, path: str, content: str, *, executable: bool = False
    ) -> object:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.com")
        self.git(root, "config", "user.name", "Test")
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        if executable:
            target.chmod(0o755)
        self.git(root, "add", "--", path)
        return GUARD.derive_staged_gate_plan(root)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_root_json_uses_the_retained_evidence_classifier(self) -> None:
        for prefix in ("docs/", "docs/plumbrule/"):
            with self.subTest(prefix=prefix):
                path = f"{prefix}cycle-state/evidence/outcome-accounting.json"
                plan = self.staged_plan(path, '{"schema":"ok","count":1}\n')
                self.assertEqual(
                    plan.evidence[0].role, GUARD.StagedRole.RETAINED_EVIDENCE
                )

        malformed = self.staged_plan("docs/cycle-state/evidence/bad.json", "{broken\n")
        self.assertFalse(malformed.executable)
        self.assertIn("invalid retained JSON", " ".join(malformed.reasons))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_root_json_preserves_mode_script_size_and_path_boundaries(self) -> None:
        executable = self.staged_plan(
            "docs/cycle-state/evidence/executable.json",
            '{"ok":true}\n',
            executable=True,
        )
        self.assertEqual(executable.evidence[0].role, GUARD.StagedRole.EXECUTABLE)

        script = self.staged_plan(
            "docs/cycle-state/evidence/script.json", "#!/bin/sh\necho unsafe\n"
        )
        self.assertEqual(script.evidence[0].role, GUARD.StagedRole.EXECUTABLE)

        oversized = self.staged_plan(
            "docs/cycle-state/evidence/large.json",
            " " * (GUARD._RETAINED_EVIDENCE_BYTES + 1),
        )
        self.assertFalse(oversized.executable)
        self.assertIn("exceeds the", " ".join(oversized.reasons))

        for path in (
            "docs/cycle-state/evidence/notes.txt",
            "docs/cycle-state/evidence/topic/x.json",
        ):
            with self.subTest(path=path):
                plan = self.staged_plan(path, "{}\n")
                self.assertEqual(plan.evidence[0].role, GUARD._fallback_role(path))


@gate_scope(WHOLE_TREE_SCOPE)
class ProspectiveGuideReadingGuardTests(_FindingGuardSupport, unittest.TestCase):
    """`check` refuses a new guide card whose guide-time reading yields none.

    The final close reads the same block hours later and refuses a selected
    card without a reading; a consumer's staged gate runs only this check, so
    this is the refusal that reaches it at commit. Committed guides predate the
    lead patterns, so the scope is `_active_at_head`.
    """

    SOURCE = (
        "# Operator findings\n\n## Findings\n\n"
        "| ID | Severity | Area | Finding |\n|---|---|---|---|\n"
        "| OP-01 | medium | a | gap |\n\n## Handoff\n- Source: op\n- Scope: OP-01\n"
        "- State: reviewed\n- Evidence: seed\n- Next: plan\n"
    )
    PATH = "docs/impl-guides/g.md"
    FENCED = "**Read how** (the source cell, verbatim):\n```bash\necho ok\n```"
    PROSE = "prose without any reading lead"
    DEFINITION = "- [ ] reading: `echo bullet`\n"

    def guide(self, block: str | None, definition: str = "- [ ] judgment: ok\n") -> str:
        section = "" if block is None else f"#### Reading at guide time\n{block}\n\n"
        return (
            "# Implementation guide\n\n**Source:** docs/audits/src.md\n\n## Cards\n\n"
            "### IMPL-1: a\n\n**Source:** docs/audits/src.md#OP-01\n**Wave:** 1\n\n"
            f"{section}#### Definition of Done\n{definition}\n"
            "## Handoff\n- Source: docs/audits/src.md\n"
            "- Scope: docs/audits/src.md#OP-01\n- State: planned\n"
            "- Evidence: seed\n- Next: /start-impl docs/impl-guides/g.md\n"
        )

    def repository(self, root: Path, committed: str | None = None) -> None:
        self.init_git(root)
        self.write(root, "docs/audits/src.md", self.SOURCE)
        if committed is not None:
            self.write(root, self.PATH, committed)
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "seed")

    def stage(self, root: Path, text: str) -> None:
        self.write(root, self.PATH, text)
        self.git(root, "add", self.PATH)

    def refusals(
        self, root: Path, base: str = "HEAD", what: str = "yields no reading"
    ) -> list[str]:
        analysis = GUARD.analyze(root)
        self.assertEqual(analysis.errors, [])
        return [
            error
            for error in GUARD.guard_changes(root, base, analysis)
            if what in error
        ]

    def test_a_new_guide_that_rejects_something_shows_a_second_reading(self) -> None:
        def triaged(*lines: str) -> str:
            notes = "\n".join(("## Triage notes\n", *lines, "\n## Cards"))
            return self.guide(None).replace("## Cards", notes)

        table = "| Finding | Basket |\n|---|---|\n| CR-01 | repair |"
        rejected = f"{table}\n| `IV-02` | **known limitation** |"
        line = "\n**Second reading:** {}; agrees: {}; repair: none"
        glossary = "| Term | Meaning |\n|---|---|\n| KL | known limitation |"
        without_cards = triaged(rejected).partition("### IMPL-1")[0]
        without_cards += (
            "## Handoff\n- Source: docs/audits/src.md\n- Scope: none\n"
            "- State: planned\n- Evidence: seed\n- Next: none\n"
        )
        for name, guide, refused in (
            ("no agent", self.guide(None), 0),
            ("a glossary", triaged(glossary), 0),
            ("nothing rejected", triaged(table), 0),
            ("line there", triaged(rejected, line.format("a-model", "IV-02")), 0),
            ("line missing", triaged(rejected), 1),
            ("line missing, no cards", without_cards, 1),
            ("the form not filled in", triaged(rejected, line.format("a", "<ID>")), 1),
            ("no list", triaged(rejected, line.format("a", "all but CR-01")), 1),
            (
                "another word for repair",
                triaged(
                    rejected, "\n**Second reading:** a; agrees: none; disputes: IV-02"
                ),
                1,
            ),
            (
                "a row the line leaves out",
                triaged(rejected, line.format("a", "none"), table, rejected),
                1,
            ),
            (
                "the namesake of another report",
                triaged(
                    rejected.replace("IV-02", "docs/audits/src.md#IV-02"),
                    line.format("a", "docs/audits/other.md#IV-02"),
                ),
                1,
            ),
            (
                "one bare ID for two reports",
                triaged(
                    f"{table}\n| `docs/audits/src.md#IV-02` | known limitation |"
                    "\n| `docs/audits/other.md#IV-02` | known limitation |",
                    line.format("a", "IV-02"),
                ),
                2,
            ),
            ("no name", triaged(rejected, line.format(" ", "IV-02")), 1),
            (
                "a third table",
                triaged(*[f"{rejected}\n"] * 3, line.format("a", "IV-02")),
                1,
            ),
            (
                "a bare ID for an exact ref",
                triaged(
                    rejected.replace("IV-02", "docs/audits/src.md#IV-02"),
                    line.format("a", "IV-02"),
                ),
                0,
            ),
            ("two lines", triaged(rejected, *[line.format("a", "IV-02")] * 2), 1),
            ("no model", triaged(rejected, line.format("no second model", "none")), 0),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.stage(root, guide)
                refusals = self.refusals(root, what="")
                self.assertEqual(refused, len(refusals), refusals)
                self.git(root, "commit", "-qm", "the guide")
                self.assertEqual([], self.refusals(root, "HEAD~1", ""))

    def test_a_restoration_that_would_restore_nothing_is_refused(self) -> None:
        for name, ref, basket, refused in (
            (
                "operator-decisions-20260101-1000.md",
                "docs/audits/src.md#OP-01",
                "repair",
                0,
            ),
            (
                "operator-decisions-20260101-1000.md",
                "docs/plumbrule/audits/src.md#OP-01",
                "repair",
                0,
            ),
            ("operator-decisions-20260101-1000.md", "OP-01", "repair", 1),
            (
                "operator-decisions-20260101-1000.md",
                "docs/audits/scr.md#OP-01",
                "repair",
                1,
            ),
            (
                "operator-decisions-20260101-1000.md",
                "docs/audits/src.md#OP-01",
                "restore",
                1,
            ),
            ("answers-20260101-1000.md", "docs/audits/src.md#OP-01", "repair", 1),
        ):
            with (
                self.subTest(name=name, ref=ref, basket=basket),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.repository(root)
                path = f"docs/audits/{name}"
                self.write(
                    root,
                    path,
                    "## Triage notes\n\n|  Finding | Basket |\n|---|---|\n"
                    f"| `{ref}` | {basket} |\n\n## Handoff\n- Source: operator\n"
                    "- Scope: none\n- State: approved\n- Evidence: operator\n- Next: none\n",
                )
                self.git(root, "add", path)
                refusals = self.refusals(root, what="restores nothing")
                self.assertEqual(refused, len(refusals), refusals)

    def test_a_restoration_in_another_shape_is_refused(self) -> None:
        row = "| `docs/audits/src.md#OP-01` | repair |\n"
        table = f"| Finding | Basket |\n|---|---|\n{row}"
        for name, body, refused in (
            (
                "other header",
                f"## Triage notes\n\n{table.replace('Basket', 'Decision')}",
                1,
            ),
            ("other heading", f"## Triage\n\n{table}", 1),
            (
                "blank line",
                f"## Triage notes\n\n{table.replace(row, chr(10) + row)}",
                1,
            ),
            ("fenced", f"## Triage notes\n\n```text\n{table}```\n\nRestored.\n", 1),
            ("list", "## Triage notes\n\n- `docs/audits/src.md#OP-01`: repair\n", 1),
            ("prose", "## Answer\n\nThe triage may start tomorrow.\n", 0),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                path = "docs/audits/operator-decisions-20260101-1000.md"
                self.write(
                    root,
                    path,
                    f"{body}\n## Handoff\n- Source: operator\n- Scope: none\n"
                    "- State: approved\n- Evidence: operator\n- Next: none\n",
                )
                self.git(root, "add", path)
                refusals = self.refusals(root, what="restores nothing")
                self.assertEqual(refused, len(refusals), refusals)

    def test_a_staged_fenced_guide_is_admitted_and_a_prose_one_refused(self) -> None:
        for name, block, refused in (
            ("fenced", self.FENCED, False),
            ("prose", self.PROSE, True),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.stage(root, self.guide(block))
                result = self.run_guard(root, "check", "--base", "HEAD")
                self.assertEqual(refused, result.returncode != 0, result.stderr)
                if refused:
                    line = next(
                        line
                        for line in result.stderr.splitlines()
                        if "yields no reading" in line
                    )
                    self.assertIn(f"{self.PATH}: card IMPL-1 ", line)
                    self.assertIn("source carries no expected-effect row", line)

    def test_an_empty_tail_followed_by_prose_is_refused_not_read_as_manual(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.stage(root, self.guide("**Read how:**\nthe reader compares by eye"))
            self.assertEqual(1, len(self.refusals(root)))

    def test_a_card_without_the_section_or_with_a_definition_reading_is_admitted(
        self,
    ) -> None:
        for name, block, definition in (
            ("no section", None, "- [ ] judgment: ok\n"),
            ("definition reading", self.PROSE, self.DEFINITION),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.repository(root)
                self.stage(root, self.guide(block, definition))
                self.assertEqual([], self.refusals(root))

    def test_a_committed_guide_is_never_refused_whatever_the_base(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.stage(root, self.guide(self.PROSE))
            self.git(root, "commit", "-qm", "the guide")
            # `HEAD~1` keeps the committed guide in `changed`: only the scope by
            # `_active_at_head` admits it.
            for base in ("HEAD", "HEAD~1"):
                with self.subTest(base=base):
                    self.assertEqual([], self.refusals(root, base=base))

    def test_a_completed_handoff_less_stub_is_read_as_new(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root, committed="# Guide\n\nDraft.\n")
            self.stage(root, self.guide(self.PROSE))
            self.assertEqual(1, len(self.refusals(root)))

    def test_a_git_that_never_answers_is_an_error_naming_the_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.stage(root, self.guide(self.PROSE))
            current = {a.path: a for a in GUARD.analyze(root).artifacts}
            with patch.object(
                GUARD.subprocess, "run", side_effect=self.wedged_git("show")
            ):
                errors = GUARD._guide_reading_errors(root, {self.PATH}, current, "")
        self.assertEqual([f"{self.PATH}: git show timed out (60s)"], errors)

    def test_the_toolkit_root_is_imported_only_for_a_candidate(self) -> None:
        toolkit = str(ROOT)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.repository(root)
            self.stage(root, self.guide(self.FENCED))
            current = {a.path: a for a in GUARD.analyze(root).artifacts}
            for changed, inserted in ((set(), False), ({self.PATH}, True)):
                with patch.object(
                    sys, "path", [p for p in sys.path if p != toolkit]
                ) as path:
                    self.assertEqual(
                        [], GUARD._guide_reading_errors(root, changed, current, "")
                    )
                    self.assertEqual(inserted, toolkit in path)


if __name__ == "__main__":
    unittest.main()
