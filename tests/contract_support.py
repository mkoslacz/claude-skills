"""Shared helpers and constants for the contract-test family.

`test_lightweight_contract.py`, `test_runtime_execution_contract.py`, and
`test_report_content_contract.py` are one suite split across three files along the seams
the test classes already drew. This module holds only what genuinely crosses that split:
a helper or constant two or more of those three files actually call or read. A helper
used by exactly one of them lives in that file instead, not here — moving it here would
just relocate the reading cost without buying any sharing.

This is a sibling to `tests/support.py` (which holds `load_guard`/`GUARD_SOURCE` for the
lifecycle-guard tests across `test_finding_guard.py`, `test_lightweight_contract.py`, and
`test_skill_behaviour.py`), not a merge target for it — the two modules serve disjoint
sets of readers.

The module name is deliberately not `test_*`, so `unittest discover` never collects it.

Together, the three sibling files pin these seven properties. Every one is derived from
the artifact's own structure — a heading, a table row, a tracked-file sweep — so an edit
that drops a rule reddens a test without anyone remembering to update a list here. Where
`test_skill_behaviour.py` measures what one invocation costs and which skill claims a
brief, this family pins the mechanics: the wiring a skill declares, the templates it
documents, and the rules the runtime adapter states.

1. **Skill wiring** — frontmatter, the shared `references` link, one text lifecycle per
   workflow skill, and no surviving reference to a retired runtime.
   (`test_lightweight_contract.py`: `LightweightContractTests`)
2. **Documented templates** — the report formats the delivery skills carry as fenced
   blocks survive `finding_guard.analyze()` unchanged, and only the planner mints cards.
   (`test_lightweight_contract.py`: `DocumentedTemplateTests`)
3. **Repeatable artifacts** — every role that can legitimately run twice over one scope
   documents a minute-stamped path instead of deadlocking on the immutability guard.
   (`test_lightweight_contract.py`: `RepeatableArtifactTests`)
4. **Runtime adapter** — every declared runtime gets a tier mapping, every execution path
   its own section, and the three-tier vocabulary reaches planner, executor and verifier.
   (`test_runtime_execution_contract.py`: `RuntimeExecutionContractTests`)
5. **Tier resolution** — the three invariants that make the adapter's tier rules
   falsifiable: **symmetry**, a tier is two coordinates and every declared runtime's
   Step 2 row resolves both at per-agent granularity; **provenance**, the effort
   coordinate ends with a named value and a named origin, one the chosen call cannot
   carry is a stated decision with a stated outcome, and the report records both
   coordinates and which was inherited; **call selection**, every call that launches a
   sub-agent is enumerated with its own parameter set, the choice of call is itself a
   tier lever, and the retired singular framing stays gone.
   (`test_runtime_execution_contract.py`: `RuntimeExecutionContractTests`,
   `ExecutionPlanTierTests`)
6. **One home per rule** — the uplift rule and the effort rule are each stated once
   across every tracked active instruction, and cited rather than restated elsewhere.
   (`test_runtime_execution_contract.py`: `ExecutionPlanTierTests`)
7. **Report content** — the named-model rule read out of what a committed implementation
   or verification report's `Reasoning tier applied` field actually says, gated on the
   commit that landed the rule and waived only by a self-invalidating exception.
   (`test_report_content_contract.py`: `NamedModelInReportsTests`)

`test_report_content_contract.py` also carries two classes outside the numbered properties
above: `ReviewCycleTerminationContractTests` (`review-cycle/SKILL.md`'s termination
contract, outside them because it predates them) and `SubjectRecurrenceContractTests` (the
subject-recurrence rule, whose one home is `impl-guide/SKILL.md` Step 1 and whose citation
is that termination contract's fifth element). See each class's own docstring where it is
defined.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# --- documented lifecycle templates -------------------------------------------------
#
# The three delivery skills carry their report formats as fenced ```markdown blocks.
# Those blocks are the literal instruction a producing agent follows, so they must
# survive `finding_guard.analyze()` unchanged. Selecting them by a role marker rather
# than by position means a template that is added, moved, or renamed fails loudly here
# instead of quietly escaping the check. `TEMPLATE_MARKERS` and `markdown_blocks` are
# the shared half of that convention: `test_lightweight_contract.py` sweeps every
# marker across every documented template in one guide, while
# `test_runtime_execution_contract.py` picks a single named template out of a skill's
# fenced blocks by the marker it carries — both need the same marker-to-role mapping
# and the same block extractor, or "the" template could mean two different things.
TEMPLATE_MARKERS = {
    "card": "### IMPL-{NR}:",
    "execution-plan": "## Execution plan",
    "implementation-report": "## Card results",
    "verification-report": "## Card verification",
}
# Two extractors, one home, and the difference between them is a decision rather than an
# accident (`…-verify-report-20260804-2256.md#IV-24`: they had drifted apart in two files,
# which is what lets a template satisfy one sweep and escape the other).
#
# `MARKDOWN_BLOCK` is deliberately the narrow one. Its readers — `DocumentedTemplateTests`
# and the runtime-execution contract — select a template by its role marker and require
# each block to match exactly one role, so widening it would pull prose fences and shell
# fences into that set and turn a precise assertion into an ambiguous one.
# `ANY_FENCED_BLOCK` is the wide one, and it exists because five of the ten
# findings-emitting skills open their report template with a bare ``` fence: the narrow
# pattern silently sees no template at all for half that corpus.
MARKDOWN_BLOCK = re.compile(r"^```markdown\n(.*?)^```", re.MULTILINE | re.DOTALL)
ANY_FENCED_BLOCK = re.compile(r"^```[^\n`]*\n(.*?)^```", re.MULTILINE | re.DOTALL)

# Shared because both `test_runtime_execution_contract.py` (the vendor-neutrality sweeps
# over the planner and the adapter) and `test_report_content_contract.py`
# (`names_a_model`, read against report content) need one answer to "what is a model
# name" — a forked second list would let the two readers disagree about it. The matcher
# is token-boundary-safe: `sol` is a model token, but the `sol` inside `resolve` is not.
VENDOR_MODEL_NAMES = (
    "opus",
    "sonnet",
    "haiku",
    "fable",
    "gpt-",
    "luna",
    "terra",
    "sol",
    "o3",
    "gemini",
)
_VENDOR_MODEL_TOKENS = tuple(name.rstrip("-") for name in VENDOR_MODEL_NAMES)
VENDOR_MODEL_PATTERN = re.compile(
    rf"(?<!\w)(?:{'|'.join(re.escape(name) for name in _VENDOR_MODEL_TOKENS)})(?!\w)",
    re.IGNORECASE,
)


def contains_vendor_model(text: str) -> bool:
    """Return whether *text* contains a calibrated vendor-model token.

    A boundary is required on both sides so a short model name such as ``sol`` does
    not match an ordinary word such as ``resolve``. The shared pattern deliberately
    matches the model family prefix in names such as ``gpt-5.6-sol`` as well.
    """
    return VENDOR_MODEL_PATTERN.search(text) is not None


def markdown_blocks(path: Path) -> list[str]:
    return MARKDOWN_BLOCK.findall(path.read_text(encoding="utf-8"))


def tracked_records(*pathspec: str) -> list[str] | None:
    """Tracked paths as NUL records, or None when there is no Git work tree.

    Read as `-z` records for the reason CLAUDE.md documents: line splitting mangles
    paths holding a space or a non-ASCII character, and here that decides whether a
    file is inspected at all. A filesystem walk would also reach ignored agent
    worktrees under `.claude/`, whose stale copies of these same skills still carry
    retired wording.

    `pathspec` is the narrowing, and omitting it is a deliberate choice rather than an
    oversight: `tracked_markdown_records` below wants `*.md`, while the path-component
    ceiling (v12 `IV-01`) is a property of *every* tracked path — a `*.md` narrowing
    there would exempt exactly the tooling and fixture names a chained artifact name is
    about to collide with. One home for the `-z` reading either way.
    """
    listed = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", *pathspec],
        check=False,
        capture_output=True,
        text=True,
    )
    if listed.returncode:
        return None
    return [record for record in listed.stdout.split("\0") if record]


def tracked_markdown_records() -> list[str] | None:
    """Tracked `*.md` paths as NUL records, or None when there is no Git work tree."""
    return tracked_records("*.md")


def active_instruction_markdown(records: list[str]) -> list[Path]:
    """The tracked Markdown that carries active instructions.

    The exemption is a class, not a directory list: a historical record legitimately
    names retired paths and quotes replaced wording, because describing what changed
    means naming the thing that changed. `docs/` holds committed lifecycle artifacts,
    `CHANGELOG.md` holds the same class at the repository root, and `tests/` holds
    those patterns as fixture constants.

    `CHANGELOG.md` was added after this sweep flagged a 5.7.0 entry describing the
    `max()` rule it had just retired — the filter had the concept right in its prose
    and enumerated locations in its code, which is this repository's recorded
    narrow-guard failure in miniature. Nothing outside the class is exempt: a real
    fourth home in any skill or reference still reddens the sweep.
    """
    excluded_prefixes = ("docs/", "tests/")
    excluded_files = ("CHANGELOG.md",)
    return [
        ROOT / record
        for record in records
        if not record.startswith(excluded_prefixes)
        and record not in excluded_files
        and (ROOT / record).is_file()
    ]


def section_body(text: str, heading: str) -> str:
    lines = text.splitlines()
    start = lines.index(heading)
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])
