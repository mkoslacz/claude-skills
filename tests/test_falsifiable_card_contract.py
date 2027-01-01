"""One derived guard per obligation the falsifiable-card-contract round added.

Five prose cards landed obligations into five files
(`docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md`,
`IMPL-01` … `IMPL-06`, from
`docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md`,
`OP-01` … `OP-06`). Without a guard, each obligation is a sentence that cannot
fail — which is the defect the round exists to end, reproduced one level up. The
source report states the constraint in its own `## Boundary`: *the rule against
assertions that cannot fail must not itself be a rule that cannot fail.* This
module is where that stops being an intention.

Every subject set below is **derived**, never listed: the documents carrying the
mirrored quality-gate block are found by the fence that runs coverage, the skills
suggesting a test command by the command they suggest, the card points by the
template's own list regions, and the verification bullets by the heading above
them. A skill or a document added later is covered the moment it exists, and a
literal count over any of those sets would be the regression smell `CLAUDE.md`
names. Where a floor is used it is non-emptiness, because each corpus can grow.

Two shapes recur and are deliberate:

* **Cross-reference resolution.** Several obligations name a report section —
  `## Card walk`, `## Falsifiability samples`, `## Deviations from plan`. The
  guard extracts those references from the prose that makes the obligation and
  resolves each against the headings the skill actually documents, so deleting
  either half reddens. A pointer nobody resolves is the same class of defect as
  an assertion nobody can fail.
* **Truth conditions, not recitals.** Where prose makes a checkable claim, the
  guard checks the claim and not only its presence: the coverage sentence is
  paired with a sweep proving no documented floor includes a test path, and the
  batched-probe rule is paired with proof that the managed CLI still batches, so
  neither is left asserting something about a world that has moved on.

Markdown soft-wraps, so every phrase-level assertion runs against whitespace-
normalized text; a rule split across two source lines is the same rule.
"""

from __future__ import annotations

import ast
import inspect
import json
from functools import partial
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
import warnings
from collections.abc import Callable
from pathlib import Path, PurePosixPath
from unittest import mock

from references import finding_guard as GUARD
from tests.artifact_layout import identity
from tests.contract_support import (
    ROOT,
    TEMPLATE_MARKERS,
    active_instruction_markdown,
    contains_vendor_model,
    markdown_blocks,
    tracked_markdown_records,
    tracked_records,
)
from tests.gate_scope import (
    CORPUS_SWEEP_SCOPE,
    PROSE_CONTRACT_SUBJECT,
    STAGED_ARTIFACT_SCOPE,
    WHOLE_TREE_SCOPE,
    artifact_minute_stamp,
    assertion_subject,
    gate_document_subjects,
    gate_scope,
    gate_scope_load_tests,
    narrow_to_staged_subject,
    staged_subject_paths,
    sweeping_the_whole_corpus,
)
from tests.test_report_content_contract_2 import (
    canonical_pre_admission_report,
    probe_naming_dod_bullets,
    restated_verification,
)
from tools import critical_paths, probe_runner, report_preflight
from tools.pre_admission_report import (
    pre_admission_blocked_report_errors,
    selects_pre_admission_blocked_form,
)
from tools.report_preflight import (  # noqa: F401
    FENCE_OPENER,
    INLINE_CODE_SPAN,
    NEGATIVE_CONTROL_CLAUSE,
    PROXY_COMMAND_HEADS,
    PROXY_DECLARATION,
    PROXY_ORDINAL_METHODS,
    PROXY_SUBSTRING_METHODS,
    READ_HOW_COMMAND_HEADS,
    UNREACHED_KEYS_CLAUSE,
    _BALANCED_DICT_LITERAL,
    _dash_c_payload,
    _literal_dicts,
    expected_effect_rows,
    fenced_line_indices,
    negative_control_key_coverage_defect,
    negative_control_key_coverage_defects,
    proxy_declaration_defect,
    proxy_reading_defects,
    proxy_reading_reasons,
    read_how_command,
)

# OP-01 (`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`):
# this reader's 107 tests ran whole for every staged artifact, including the 745
# unscoped tests six sibling gate readers carried before `tests/gate_scope.py`
# landed the shared mechanism. Every class below now declares one of the three
# scopes that module defines; `load_tests` is the one line a module installs to
# let `tools/lifecycle_gate_dispatch.py`'s staged-artifact selector narrow the
# suite it runs. Leaving a test undeclared is safe — it runs in both gates — so
# only a genuine per-artifact/whole-tree/corpus-sweep judgement is recorded here,
# never a guess.
load_tests = gate_scope_load_tests()

WORKER_PROTOCOL = ROOT / "references" / "worker-execution-protocol.md"

CLASS_HISTORY_SEEDS = (
    {
        "commit": "9c90028983151bfe82bc9425d0b3796473add058",
        "paths": ("impl-guide/SKILL.md",),
        "sites": (
            "impl-guide/SKILL.md:489",
            "impl-guide/SKILL.md:490",
            "impl-guide/SKILL.md:491",
            "impl-guide/SKILL.md:492",
        ),
    },
)


def class_history_sites(root: Path) -> list[str]:
    """List unmarked checklist sites in the template's first DoD block."""
    relative = "impl-guide/SKILL.md"
    lines = (root / relative).read_text(encoding="utf-8").splitlines()
    try:
        start = lines.index("#### Definition of Done")
    except ValueError:
        return []
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith(("### ", "#### "))
        ),
        len(lines),
    )
    section = lines[start + 1 : end]
    return [
        f"{relative}:{start + 2 + line}"
        for line, bullet in report_preflight._dod_checkbox_bullets(section)
        if report_preflight._dod_reading_command(bullet) is None
        and not report_preflight._dod_has_judgment(bullet)
    ]


@gate_scope(WHOLE_TREE_SCOPE)
class DoDTemplateCensusTests(unittest.TestCase):
    def test_template_has_no_unmarked_dod_bullets(self) -> None:
        self.assertEqual([], class_history_sites(ROOT))

    def test_seeded_history_contains_the_pre_fix_template_sites(self) -> None:
        for seed in CLASS_HISTORY_SEEDS:
            for relative in seed["paths"]:
                historical = subprocess.run(
                    [
                        "git",
                        "-C",
                        str(ROOT),
                        "show",
                        f"{seed['commit']}:{relative}",
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                ).stdout
                with tempfile.TemporaryDirectory() as directory:
                    historical_root = Path(directory)
                    path = historical_root / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(historical, encoding="utf-8")
                    self.assertEqual(
                        list(seed["sites"]), class_history_sites(historical_root)
                    )


def worker_protocol_text() -> str:
    return WORKER_PROTOCOL.read_text(encoding="utf-8")


HEADING = re.compile(r"^(#{1,6}) +(\S.*?)\s*$")
BULLET = re.compile(r"^\s*[-*] +")
BACKTICKED_HEADING = re.compile(r"`(#{2,6} [^`]+)`")
BASH_FENCE = re.compile(r"^```bash\n(.*?)^```", re.MULTILINE | re.DOTALL)
COVERAGE_FLOOR = re.compile(r"coverage report[^\n]*--fail-under")
COVERAGE_INCLUDE = re.compile(r"--include=(?:'([^']*)'|\"([^\"]*)\"|(\S+))")
TEST_PATH = re.compile(r"(?i)(^|/)tests?(/|$)|(^|/)test_")
IV_REACH_CLASSES = ("production", "reachable", "synthetic", "none", "pipeline")
IV_REACH_LABEL = re.compile(r"(?i)\breach:")
IV_REACH_DECLARATION = re.compile(
    r"(?i)\breach:\s*(?P<reach>[^;]*?)\s*;\s*trigger:\s*(?P<trigger>.*?)\s*;"
    r"\s*evidence:\s*(?P<evidence>.*?)\s*$",
    re.DOTALL,
)
IV_REACH_PLACEHOLDERS = frozenset(
    {"", "-", "—", "none", "n/a", "unknown", "todo", "tbd", "pending"}
)


def normalized(text: str) -> str:
    """Whitespace-collapsed text, so a soft-wrapped rule reads as one rule."""
    return " ".join(text.split())


def iv_problem_cells(text: str) -> list[tuple[str, str | None]]:
    rows: list[tuple[str, str | None]] = []
    columns: list[str] = []
    for line in GUARD._finding_sections(GUARD._visible_lines(text)):
        cells = GUARD._cells(line)
        if not cells:
            continue
        if not GUARD.FINDING_ID.fullmatch(cells[0]):
            heading = [cell.strip("* `").lower() for cell in cells]
            if heading[0] == "id":
                columns = heading
            continue
        if not cells[0].startswith(GUARD.DOWNGRADE_PREFIX):
            continue
        row = dict(zip(columns, cells, strict=False))
        rows.append((cells[0], row.get("problem")))
    return rows


def iv_reach_declaration_defect(cell: str) -> str | None:
    labels = len(IV_REACH_LABEL.findall(cell))
    if labels > 1:
        return f"declares its reach {labels} times; keep one `Reach:` clause"
    match = IV_REACH_DECLARATION.search(cell)
    if match is None:
        return (
            "declares no reach: end its Problem cell with `Reach: "
            "{production|reachable|synthetic|none}; trigger: {input}; "
            "evidence: {source}`"
        )
    reach = match["reach"].strip(" `*").casefold()
    if reach not in IV_REACH_CLASSES:
        return (
            f"declares unknown reach class `{match['reach'].strip()}`; use "
            + ", ".join(IV_REACH_CLASSES)
        )
    if match["trigger"].strip(" `*.").casefold() in IV_REACH_PLACEHOLDERS:
        return f"declares reach `{reach}` but names no trigger that reaches the defect"
    if match["evidence"].strip(" `*.").casefold() in IV_REACH_PLACEHOLDERS:
        return f"declares reach `{reach}` but records no evidence for it"
    return None


def iv_reach_defects(text: str) -> list[str]:
    defects: list[str] = []
    for identifier, problem in iv_problem_cells(text):
        defect = (
            "its Findings table has no Problem column to carry the reach declaration"
            if problem is None
            else iv_reach_declaration_defect(problem)
        )
        if defect is not None:
            defects.append(f"{identifier}: {defect}")
    return defects


def iv_findings_table(
    rows: tuple[tuple[str, str | None], ...],
    columns: tuple[str, ...] = ("ID", "Type", "Problem"),
) -> str:
    lines = [
        "## Findings",
        "|" + "|".join(columns) + "|",
        "|" + "|".join("---" for _ in columns) + "|",
    ]
    for identifier, problem in rows:
        fields = {
            "ID": identifier,
            "Type": "Regression",
            "Severity": "low",
            "Problem": problem or "",
        }
        lines.append("|" + "|".join(fields.get(column, "") for column in columns) + "|")
    return "\n".join(lines)


def unfenced_headings(text: str) -> set[str]:
    """Every heading a reader sees as a section of *text*."""
    lines = text.splitlines()
    fenced = fenced_line_indices(lines)
    return {
        line.strip()
        for index, line in enumerate(lines)
        if index not in fenced and HEADING.match(line.strip())
    }


def section_outside_fences(text: str, heading: str) -> str:
    """The body under *heading*, bounded by the next heading of the same depth."""
    lines = text.splitlines()
    fenced = fenced_line_indices(lines)
    depth = len(heading) - len(heading.lstrip("#"))
    starts = [
        index
        for index, line in enumerate(lines)
        if line.strip() == heading and index not in fenced
    ]
    if len(starts) != 1:
        raise AssertionError(
            f"expected exactly one unfenced {heading!r}, found {len(starts)}"
        )
    start = starts[0]
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if index in fenced:
            continue
        match = HEADING.match(lines[index].strip())
        if match and len(match.group(1)) <= depth:
            end = index
            break
    return "\n".join(lines[start + 1 : end])


def section_of_block(block: str, heading: str) -> str:
    """The body under *heading* inside an already-extracted template block."""
    lines = block.splitlines()
    depth = len(heading) - len(heading.lstrip("#"))
    start = lines.index(heading)
    end = len(lines)
    for index in range(start + 1, len(lines)):
        match = HEADING.match(lines[index].strip())
        if match and len(match.group(1)) <= depth:
            end = index
            break
    return "\n".join(lines[start + 1 : end])


def joined_bullets(section: str) -> list[str]:
    """Bullets of *section*, soft-wrapped continuations joined, fences skipped."""
    lines = section.splitlines()
    fenced = fenced_line_indices(lines)
    bullets: list[str] = []
    current: list[str] | None = None

    def flush() -> None:
        nonlocal current
        if current is not None:
            bullets.append(" ".join(current))
            current = None

    for index, line in enumerate(lines):
        if index in fenced:
            flush()
            continue
        if BULLET.match(line):
            flush()
            current = [line.strip()]
        elif current is not None:
            if line.strip():
                current.append(line.strip())
            else:
                flush()
    flush()
    return bullets


def numbered_steps(section: str) -> list[str]:
    """Every numbered step of *section*, ended by the next step or sub-heading.

    The card procedure interleaves numbered lists with `###` sub-headings, so a
    naive split on the next number swallows whatever prose follows the last item
    of a list and reads it as part of that step.
    """
    lines = section.splitlines()
    fenced = fenced_line_indices(lines)
    steps: list[str] = []
    current: list[str] | None = None
    for index, line in enumerate(lines):
        if index in fenced:
            if current is not None:
                current.append(line)
            continue
        if re.match(r"^\d+\. ", line):
            if current is not None:
                steps.append("\n".join(current))
            current = [line]
        elif HEADING.match(line.strip()):
            if current is not None:
                steps.append("\n".join(current))
                current = None
        elif current is not None:
            current.append(line)
    if current is not None:
        steps.append("\n".join(current))
    return [step.strip() for step in steps if step.strip()]


def sections_with_headings(text: str) -> list[tuple[str, str]]:
    """(heading, chunk) for every section of *text*, preamble included."""
    lines = text.splitlines()
    fenced = fenced_line_indices(lines)
    starts = [
        index
        for index, line in enumerate(lines)
        if index not in fenced and HEADING.match(line.strip())
    ]
    bounds = [0, *starts, len(lines)]
    chunks: list[tuple[str, str]] = []
    for first, last in zip(bounds, bounds[1:], strict=False):
        if first == last:
            continue
        chunk = "\n".join(lines[first:last])
        head = lines[first].strip() if HEADING.match(lines[first].strip()) else ""
        chunks.append((head, chunk))
    return chunks


def skill_text(skill: str) -> str:
    return (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")


def template_block(skill: str, role: str) -> str:
    """The single documented template of *role* carried by *skill*."""
    marker = TEMPLATE_MARKERS[role]
    blocks = [
        block for block in markdown_blocks(ROOT / skill / "SKILL.md") if marker in block
    ]
    if len(blocks) != 1:
        raise AssertionError(
            f"{skill}/SKILL.md: expected exactly one {role} template, "
            f"found {len(blocks)}"
        )
    return blocks[0]


def block_headings(block: str) -> set[str]:
    return {line.strip() for line in block.splitlines() if HEADING.match(line.strip())}


def table_header_cells(section: str) -> list[str]:
    """The header cells of the first GFM table in *section*."""
    rows = [
        line.strip() for line in section.splitlines() if line.strip().startswith("|")
    ]
    if not rows:
        return []
    return [cell.strip() for cell in rows[0].strip("|").split("|")]


def read_how_defect(command: str) -> str | None:
    """Why *command* cannot run as written, or None when it parses.

    Syntax only: no path is resolved and nothing is executed, because the obligation
    the round added is on the author's own execution and a checker that resolved
    subjects would refuse a reading whose subject the fix has not created yet.
    """
    try:
        argv = shlex.split(command)
    except ValueError as error:
        return f"unbalanced quote: {error}"
    payload = _dash_c_payload(argv)
    if payload is None:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        try:
            ast.parse(payload)
        except SyntaxError as error:
            return f"unbalanced bracket or quote in the -c payload: {error}"
    return None


#: Pinned fixture documents kept under `docs/` for the finding guard's discovery test.
#: They carry a far-future minute stamp (`…-20990101-0000.md`) on purpose, so they are
#: never a role's newest document: a one-document check skips the directory.
PINNED_FIXTURE_DIRECTORY = "/d2-fixtures/"


def is_pinned_fixture_document(record: str) -> bool:
    """True for a tracked pinned fixture under `docs/`, never a lifecycle artifact."""
    return PINNED_FIXTURE_DIRECTORY in f"/{record}"


def read_how_cells(text: str) -> list[tuple[int, str]]:
    """Every `Read how` cell outside a fence, as (1-based line number, cell) pairs."""
    lines = text.splitlines()
    fenced = fenced_line_indices(lines)
    cells: list[tuple[int, str]] = []
    column: int | None = None
    width = 0
    for index, line in enumerate(lines):
        stripped = line.strip()
        if index in fenced or not (
            stripped.startswith("|") and stripped.endswith("|") and len(stripped) > 1
        ):
            column = None
            continue
        row = [cell.strip() for cell in stripped.strip("|").split("|")]
        if "Read how" in row:
            column = row.index("Read how")
            width = len(row)
            continue
        if column is None or len(row) != width:
            continue
        cell = row[column]
        if not cell or set(cell) <= set("-: "):
            continue
        cells.append((index + 1, cell))
    return cells


AFTER_FINDING_VALUE = re.compile(
    r"(?i)\bafter this finding:\s*(?P<after>.*)$", re.DOTALL
)
POSITIVE_CONTROL_LABEL = re.compile(r"(?i)\bpositive control:")
BESPOKE_READ_COMMAND = re.compile(r"(?i)^python3?\s+(?:-B\s+)?(?:-\s+\S+\s*<|-c\b)")


def positive_control_defect(read_how: str, value: str) -> str | None:
    """Why a bespoke reading's declared control does not support its after-value."""
    command = read_how_command(read_how)
    if command is None or not BESPOKE_READ_COMMAND.search(command):
        return None
    after = AFTER_FINDING_VALUE.search(value)
    if after is None:
        return None
    metadata = read_how[read_how.find(command) + len(command) :]
    declaration = POSITIVE_CONTROL_LABEL.search(metadata)
    if declaration is None:
        return (
            "predicts an after-value from a bespoke reader without `positive control:`"
        )
    stand_in, arrow, result = metadata[declaration.end() :].partition("→")
    if not arrow:
        return "declares a positive control without its `→` result"
    if not stand_in.strip():
        return "declares a positive control with an empty stand-in"
    if not result.strip():
        return "declares a positive control with an empty result"
    if normalized(result) not in normalized(after.group("after")):
        return "positive-control result is not a whitespace-normalised substring of the after-clause"
    return None


def positive_control_reading_defects(text: str) -> list[str]:
    """Every expected-effects row whose bespoke reading misdeclares its after-value."""
    defects: list[str] = []
    for finding, read_how, value in expected_effect_rows(text):
        defect = positive_control_defect(read_how, value)
        if defect is not None:
            defects.append(f"{finding}: {defect}")
    return defects


# `OP-06` (`docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-06`,
# evidence `E-07`): a `Read how` may reproduce the finding's defect standalone
# instead of ever opening the finding's own subject, so it returns the same value
# before and after a correct repair. The check is deliberately narrow and
# mechanical: does the command name at least one path or symbol the finding's own
# Area/Location cell also names? An Area cell that names no checkable path or
# symbol at all (a bare descriptive label) gives the rule nothing to compare, so
# that case is not this defect — a stricter cross-reference is a different rule.
SUBJECT_SPAN = re.compile(r"`([^`]+)`")


def subject_reading_defect(area: str, command: str) -> str | None:
    """Why *command* names none of *area*'s own paths or symbols, or None.

    *area* is the finding's own `Area`/`Location` cell text. `command` is the
    `Read how` command. A cell that names no path or symbol at all gives the
    rule nothing to check the command against, so it is not flagged: the rule
    catches a standalone reproduction, not every reading a broader
    cross-reference might someday also want.
    """
    subjects = [subject for subject in SUBJECT_SPAN.findall(area) if subject.strip()]
    if not subjects or any(subject in command for subject in subjects):
        return None
    named = ", ".join(subjects)
    return (
        "reproduces the finding standalone: its command names none of the "
        f"finding's own paths or symbols ({named})"
    )


# Three round-10 cells `E-07` names, quoted verbatim as fixtures — never edited,
# since the rule is prospective and sweeps no committed report.
#
# Fixture 1 — `docs/audits/tests-review-report-v1.md#CR-01` (`IMPL-19`'s source):
# the Location cell names the module and function; the Read how never opens
# either, reproducing the old bracketing with its own synthetic child instead.
SUBJECT_FIXTURE_CR01_LOCATION = "`tools/concurrent_test_run.py`, function `run_module`"
SUBJECT_FIXTURE_CR01_READ_HOW = (
    'python3 -c "import time,subprocess,sys;'
    "cpu_before=time.process_time();"
    "subprocess.run([sys.executable,'-c','sum(i*i for i in range(60000000))'],"
    "check=False);"
    "cpu_after=time.process_time();"
    "print('cpu_seconds recorded for a real CPU-bound child:',"
    'round(cpu_after-cpu_before,4))"'
)

# Fixture 2 — `docs/audits/operator-findings-20260827-1604-node-runtime-support.md
# #OP-02` (`IMPL-16`'s source): the Area cell is a bare label naming no path or
# symbol, so the rule has nothing to check the command against — clean, but not
# because the command is right (it greps a phrase this round already retired).
SUBJECT_FIXTURE_OP02_AREA = "Contract accuracy"
SUBJECT_FIXTURE_OP02_READ_HOW = (
    'python3 -c "import re,subprocess as s;'
    "t=s.run(['git','grep','-h','-A2','-F','Node 22 is mandatory','--','CLAUDE.md'],"
    "capture_output=True,text=True).stdout;"
    "m=re.search(r'Node 26 changes ([^.]+)\\.',' '.join(t.split()));"
    "print(m.group(1) if m else 'NOT-FOUND')\""
)

# Fixture 3 — `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-
# verify-report-20260819-1707.md#IV-02` (`IMPL-4`'s additional source): the
# Location cell names `references/runtime-execution.md`, and the command opens
# that same file — clean by this narrow rule, even though the phrase it then
# searches for went stale, a defect this mechanical check does not claim to
# catch.
SUBJECT_FIXTURE_IV02_LOCATION = (
    "`references/runtime-execution.md`, the wave-cleanup paragraph; "
    "`start-impl/SKILL.md` Source-integrity template"
)
SUBJECT_FIXTURE_IV02_READ_HOW = (
    'python3 -c "import pathlib,re;'
    "rt=pathlib.Path('references/runtime-execution.md').read_text(encoding='utf-8');"
    "para=next(b for b in rt.split(chr(10)+chr(10)) if 'delete the ' "
    "+ chr(96) + 'impl-save/*' + chr(96) + ' tags' in b);"
    "cats={'impl-save/* tag':r'impl-save','worktree':r'\\bworktree\\b',"
    "'worktree-wf_* branch':r'worktree-wf_'};"
    "print('required removed:',"
    "sorted(c for c,p in cats.items() if re.search(p,para)));"
    "print('required counted:',sorted(cats))\""
)


def gate_documents() -> dict[str, str]:
    """{document: quality-gate fence} for every active instruction document.

    Derived by content — the fence that runs a coverage floor — over the tracked
    active-instruction Markdown, so a fourth copy is in scope the day it lands
    and the immutable `docs/` corpus, which quotes older copies verbatim, is not.
    """
    records = tracked_markdown_records()
    if records is None:
        raise AssertionError("no Git work tree: the gate documents cannot be derived")
    documents: dict[str, str] = {}
    for path in active_instruction_markdown(records):
        fences = [
            fence
            for fence in BASH_FENCE.findall(path.read_text(encoding="utf-8"))
            if COVERAGE_FLOOR.search(fence)
        ]
        if not fences:
            continue
        if len(fences) != 1:
            raise AssertionError(
                f"{path}: expected exactly one quality-gate fence, found {len(fences)}"
            )
        documents[path.relative_to(ROOT).as_posix()] = fences[0]
    return documents


def prose_beside_gate_fence(path: Path) -> str:
    """The document's own prose from the end of its gate fence to the next section."""
    text = path.read_text(encoding="utf-8")
    matches = [
        match
        for match in BASH_FENCE.finditer(text)
        if COVERAGE_FLOOR.search(match.group(1))
    ]
    if len(matches) != 1:
        raise AssertionError(f"{path}: expected exactly one quality-gate fence")
    lines = text[matches[0].end() :].splitlines()
    fenced = fenced_line_indices(lines)
    kept: list[str] = []
    for index, line in enumerate(lines):
        if index not in fenced and re.match(r"^#{1,2} ", line):
            break
        kept.append(line)
    return "\n".join(kept)


@gate_scope(WHOLE_TREE_SCOPE)
class CardPointStatesAClaimTests(unittest.TestCase):
    """IMPL-01 / OP-01 — the card template asks for a claim, not a circumstance.

    The defect this covers is minted in `impl-guide/SKILL.md`: `#### Edge cases`
    prompted `- [What happens when...]` and `#### Test scenarios` prompted
    `- **Unit:** [inputs, expected outputs]`. Neither asks for anything that can
    be contradicted, so every downstream skill inherited a point no test could
    die on. The subject set is the bullets of the template's two list regions —
    derived from the template, so a fourth placeholder added later is checked
    too.
    """

    # The word family a bullet must reach for a reader to be able to construct a
    # failing test from it. It is the source report's own observable for `OP-01`
    # (`Value at emission`: `[]`), applied here to every bullet rather than to a
    # sample, so a single circumstance-shaped placeholder reddens.
    FALSIFIABLE = re.compile(r"(?i)falsif|redden|fail|claim|contradict|must be true")
    OWNER_REFERENCE = re.compile(r"`([a-z][a-z0-9-]*)`'s `(#{2,6} [^`]+)`")

    @classmethod
    def setUpClass(cls) -> None:
        cls.template = template_block("impl-guide", "card")
        cls.region = cls.template.split("#### Edge cases", 1)[1].split(
            "#### Dependencies", 1
        )[0]
        cls.points = joined_bullets(cls.region)

    def test_both_card_lists_survive_as_headings_of_the_template(self) -> None:
        # Heading lines, not substrings. The rule paragraph this card added also
        # *mentions* `#### Test scenarios` inside the region, so a substring check
        # stays green with the heading renamed away — measured: `PROBE-04` of this
        # card reddened nothing until this assertion was rewritten.
        headings = block_headings(self.template)
        for heading in ("#### Edge cases", "#### Test scenarios", "#### Dependencies"):
            with self.subTest(heading=heading):
                self.assertIn(
                    heading,
                    headings,
                    "the card template lost a heading the point regions are sliced "
                    "between; every other assertion here would then read a runaway "
                    "or empty span",
                )

    def test_every_card_point_placeholder_asks_for_something_a_test_can_fail_on(
        self,
    ) -> None:
        self.assertTrue(self.points, "the card template lists no point placeholders")
        for point in self.points:
            with self.subTest(point=point):
                self.assertRegex(
                    normalized(point),
                    self.FALSIFIABLE,
                    "a card point placeholder asks for a circumstance; it must ask "
                    "for a claim a test can be contradicted by",
                )

    def test_the_template_admits_the_untestable_point_as_its_own_declared_shape(
        self,
    ) -> None:
        # The honest case needs a spelling, or a planner disguises it as a claim
        # to satisfy the rule — which is the defect wearing the cure's clothes.
        self.assertIn("not testable, and why", normalized(self.region))

    def test_a_point_in_neither_shape_is_a_defect_of_the_plan_with_a_named_owner(
        self,
    ) -> None:
        prose = normalized(self.region)
        self.assertRegex(
            prose,
            r"(?i)defect of (?:this|the) \*\*plan\*\*",
            "the template must call an unfalsifiable point a defect of the plan",
        )
        self.assertRegex(prose, r"(?i)not of the implementation")
        owners = self.OWNER_REFERENCE.findall(prose)
        self.assertTrue(
            owners,
            "the template names no skill and section where an unfalsifiable point "
            "is reported, so the obligation has no owner",
        )
        for skill, heading in owners:
            with self.subTest(skill=skill, heading=heading):
                path = ROOT / skill / "SKILL.md"
                self.assertTrue(path.is_file(), f"{skill} is not a skill in this tree")
                text = path.read_text(encoding="utf-8")
                reachable = unfenced_headings(text) | block_headings(text)
                self.assertIn(
                    heading,
                    reachable,
                    f"{skill}/SKILL.md documents no {heading!r} for the report",
                )


def card_walk_step(steps: list[str]) -> str:
    """The one numbered step of the card procedure that walks the card's points."""
    walking = [
        normalized(step)
        for step in steps
        if re.search(r"(?i)redden", step) and "walk" in step.lower()
    ]
    if len(walking) != 1:
        raise AssertionError(
            f"expected one card-walk step in the procedure, found {len(walking)}"
        )
    return walking[0]


@gate_scope(WHOLE_TREE_SCOPE)
class MandatoryCardWalkTests(unittest.TestCase):
    """IMPL-02 / OP-02 — a walk is a measurement, never a prediction.

    `redden` used to occur once in the whole of `## HOW TO IMPLEMENT A CARD`,
    inside a step that fired only "where a DoD names a revert probe": whether
    falsifiability was ever checked was a property of the planner, and the
    measurement in `OP-02` says planners did not. Which cards owe the walk is
    `ProbeConditionedWalkTests`' subject; what a walk is, and the rows it leaves,
    stay here. The subject set is the numbered steps of that procedure, derived
    from the section itself.
    """

    FALSIFIABILITY = re.compile(r"(?i)redden")

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = worker_protocol_text()
        # The slice is `OP-02`'s own observable, now in the canonical protocol:
        # `## HOW TO IMPLEMENT A CARD`
        # through the next section. It carries several numbered lists across its
        # `### Step` sub-headings, and every one of them is a step this procedure
        # makes mandatory, so none is narrowed away here.
        procedure = section_outside_fences(cls.text, "## HOW TO IMPLEMENT A CARD")
        cls.steps = numbered_steps(procedure)
        cls.report = template_block("start-impl", "implementation-report")
        cls.walk_step = card_walk_step(cls.steps)
        cls.report_walk = normalized(section_of_block(cls.report, "## Card walk"))
        cls.walk_clauses = tuple(
            clause for clause in re.split(r"(?<=[.!?])\s+", cls.walk_step) if clause
        )

    def test_the_walk_step_demands_an_applied_result_rather_than_a_prediction(
        self,
    ) -> None:
        walking = [
            normalized(step)
            for step in self.steps
            if self.FALSIFIABILITY.search(step) and "walk" in step.lower()
        ]
        self.assertTrue(walking, "no step walks the card's points")
        self.assertTrue(
            any(
                re.search(r"(?i)what applying that change actually did", step)
                and re.search(r"(?i)predicted redden is not a measured one", step)
                for step in walking
            ),
            "the walk step must demand the result of applying the change, and say "
            "in words a skimmer cannot misread that a prediction is not that",
        )

    def test_the_walk_step_names_both_disposals(self) -> None:
        walking = " ".join(
            normalized(step)
            for step in self.steps
            if self.FALSIFIABILITY.search(step) and "walk" in step.lower()
        )
        self.assertTrue(walking)
        self.assertIn(
            "cited, not covered",
            walking,
            "a point no single change can redden needs its named disposal",
        )
        self.assertRegex(
            walking,
            r"(?i)no falsifying change can be named.{0,100}visibly non-satisfied "
            r"`unnameable` row",
            "a point whose falsifying change cannot be named needs a visible, "
            "non-satisfied row",
        )

    def test_step_nine_owns_the_unnameable_row_rule_and_the_report_points_to_it(
        self,
    ) -> None:
        row_rule = re.compile(
            r"(?i)\b(?:each|every)(?: attempted)? bullet (?:gets|has) exactly one"
            r"(?: `## Card walk`)? row\b"
        )
        unnameable_rule = re.compile(
            r"(?i)^if no falsifying change can be named, write a visibly non-satisfied "
            r"`([^`]+)` row and repeat why in `## Deviations from plan`\.$"
        )
        self.assertRegex(self.walk_step, row_rule)
        unnameable_clauses = [
            clause
            for clause in self.walk_clauses
            if "`unnameable`" in clause or "no falsifying change can be named" in clause
        ]
        self.assertEqual(
            len(unnameable_clauses),
            1,
            "the card procedure must have exactly one unnameable disposition "
            f"clause, found {unnameable_clauses!r}",
        )
        match = unnameable_rule.fullmatch(unnameable_clauses[0])
        self.assertIsNotNone(
            match,
            "the card procedure does not keep an unnameable bullet in a visibly "
            "non-satisfied row and repeat its reason in deviations",
        )
        assert match is not None
        self.assertEqual(match.group(1), "unnameable")
        # The report format restates nothing: one owner, so the two cannot drift.
        self.assertRegex(
            self.report_walk,
            r"Step 9 of `references/worker-execution-protocol\.md` owns the verdict "
            r"vocabulary and the `unnameable` and `cited, not covered` rows\.",
        )
        self.assertNotIn("no falsifying change can be named", self.report_walk)
        self.assertNotIn("runner-derived verdict vocabulary", self.report_walk)

    def test_runner_vocabulary_excludes_both_non_runner_dispositions(self) -> None:
        # The card procedure and the `## Probe results` verdict list are the two
        # authored surfaces that name the runner's verdicts; they must agree.
        surfaces = {
            "card procedure": (
                self.walk_step,
                r"runner-derived verdict vocabulary:\s*(.*?)\. ",
            ),
            "report format": (
                normalized(section_of_block(self.report, "## Probe results")),
                r"Verdicts:\s*(.*?)\. ",
            ),
        }
        vocabularies: dict[str, frozenset[str]] = {}
        for name, (surface, pattern) in surfaces.items():
            with self.subTest(surface=name):
                match = re.search(pattern, surface)
                self.assertIsNotNone(
                    match, f"{name} does not identify its runner-derived vocabulary"
                )
                assert match is not None
                vocabulary = frozenset(re.findall(r"`([^`]+)`", match.group(1)))
                self.assertTrue(vocabulary, f"{name} has an empty runner vocabulary")
                self.assertIn("green-control", vocabulary)
                self.assertNotIn("cited, not covered", vocabulary)
                self.assertNotIn("unnameable", vocabulary)
                vocabularies[name] = vocabulary
        self.assertEqual(
            len(set(vocabularies.values())),
            1,
            f"runner vocabulary drifted between authored surfaces: {vocabularies}",
        )
        green_control_clauses = [
            clause for clause in self.walk_clauses if "`green-control`" in clause
        ]
        cited_not_covered_clauses = [
            clause for clause in self.walk_clauses if "`cited, not covered`" in clause
        ]
        self.assertEqual(
            len(green_control_clauses),
            2,
            "the card procedure must have exactly one vocabulary clause and one "
            f"meaning clause for `green-control`, found {green_control_clauses!r}",
        )
        self.assertEqual(
            len(cited_not_covered_clauses),
            1,
            "the card procedure must have exactly one `cited, not covered` meaning "
            f"clause, found {cited_not_covered_clauses!r}",
        )
        self.assertFalse(
            set(green_control_clauses) & set(cited_not_covered_clauses),
            "the card procedure puts the runner verdict and dual-mechanism disposal "
            "in one clause",
        )
        self.assertRegex(
            self.walk_step,
            r"(?i)`green-control` means a named mutation ran from a "
            r"collected baseline and the runner recorded an empty reddened set.{0,120}"
            r"non-satisfied assertion gap.{0,80}independent verifier "
            r"follow-up.{0,40}never a pass",
        )
        self.assertRegex(
            self.walk_step,
            r"(?i)two named independent mechanisms hold the bullet.{0,160}"
            r"separate non-runner disposition `cited, not covered`.{0,100}"
            r"never call it a runner verdict",
        )

    def test_every_section_the_walk_step_names_is_documented_somewhere(self) -> None:
        # The step points in two directions at once: at the card lists the walk
        # reads (`impl-guide`'s card template, IMPL-01) and at the report table
        # its rows land in. Both halves are resolved, so renaming either end
        # reddens rather than leaving a pointer nobody follows.
        walking = " ".join(
            normalized(step)
            for step in self.steps
            if self.FALSIFIABILITY.search(step) and "walk" in step.lower()
        )
        referenced = set(BACKTICKED_HEADING.findall(walking))
        self.assertTrue(
            referenced,
            "the walk step names neither a card list nor a report section, so its "
            "rows have neither a subject nor anywhere to go",
        )
        documented = (
            block_headings(self.report)
            | unfenced_headings(self.text)
            | block_headings(template_block("impl-guide", "card"))
        )
        for heading in sorted(referenced):
            with self.subTest(heading=heading):
                self.assertIn(
                    heading,
                    documented,
                    f"the walk step names {heading!r}, which neither the card "
                    "template nor the report format documents",
                )

    def test_the_card_walk_table_records_a_measured_result_per_point(self) -> None:
        self.assertIn("## Card walk", block_headings(self.report))
        section = section_of_block(self.report, "## Card walk")
        cells = table_header_cells(section)
        self.assertTrue(cells, "the card walk section carries no table")
        joined = " | ".join(cells).lower()
        for column in ("test", "applied"):
            with self.subTest(column=column):
                self.assertIn(
                    column,
                    joined,
                    f"the card walk table has no column naming the {column}",
                )
        prose = normalized(section)
        self.assertRegex(
            prose,
            r"(?i)what the change did when it ran, never a prediction",
            "the applied result must be stated as a measurement",
        )

    def test_an_empty_card_walk_table_is_distinguishable_from_a_missing_one(
        self,
    ) -> None:
        prose = self.report_walk
        self.assertRegex(
            prose,
            r"(?i)every other card, and a probe-naming card with zero bullets, "
            r"leaves an \*\*empty table\*\*, the default",
            'without this, "nothing to walk" and "walk not done" read alike — the '
            "defect this round exists to end, one level up",
        )
        self.assertRegex(prose, r"(?i)a missing row is a skipped walk")


@gate_scope(WHOLE_TREE_SCOPE)
class ProbeConditionedWalkTests(unittest.TestCase):
    """IMPL-2 / OP-02 — the walk binds a card whose DoD names a probe, and only it.

    `OP-02` of `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md`
    measured 370 of 1,379 writer minutes after the writer's last product edit, the
    unconditional walk duplicating the verifier's own probes and falsifiability
    samples. The walk therefore follows the `## Probe results` rule, whose reader is
    `probe_naming_dod_bullets`: a card whose DoD names no probe outside backticks
    runs its scoped run, its reading and the modules its change reaches, and leaves
    mutation and falsifiability checks to the verifier. The obligation itself is
    unchanged for a card that does name one, so each test below fails by name when
    its half of that sentence is removed.
    """

    CONDITION = re.compile(
        r"(?i)\bonly a card whose DoD names a probe outside backticks "
        r"\(the `## Probe results` rule\) walks;"
    )
    OBLIGATION = re.compile(r"(?i)\beach bullet gets exactly one `## Card walk` row\.")
    OTHER_CARDS = re.compile(
        r"(?i)\bany other card runs item 6's scoped run, its reading and the modules "
        r"its change reaches, leaves `## Card walk` empty, and leaves mutation and "
        r"falsifiability checks to the verifier\."
    )

    @classmethod
    def setUpClass(cls) -> None:
        procedure = section_outside_fences(
            worker_protocol_text(), "## HOW TO IMPLEMENT A CARD"
        )
        cls.steps = numbered_steps(procedure)
        cls.walk_step = card_walk_step(cls.steps)
        cls.report = template_block("start-impl", "implementation-report")

    @classmethod
    def condition_defects(cls, step: str) -> list[str]:
        """What is wrong with how *step* scopes the walk and keeps its obligation."""
        condition = cls.CONDITION.search(step)
        obligation = cls.OBLIGATION.search(step)
        defects: list[str] = []
        if condition is None:
            defects.append("the walk is not bound to a card whose DoD names a probe")
        if obligation is None:
            defects.append("a probe-naming card is no longer owed one row per bullet")
        if condition and obligation and obligation.start() < condition.start():
            defects.append(
                "the per-bullet obligation precedes the condition scoping it"
            )
        return defects

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_walk_step_binds_only_a_card_whose_dod_names_a_probe(self) -> None:
        self.assertEqual(self.condition_defects(self.walk_step), [])
        for part in (self.CONDITION, self.OBLIGATION):
            with self.subTest(removed=part.pattern[:40]):
                self.assertTrue(
                    self.condition_defects(part.sub("", self.walk_step)),
                    "removing half of the rule must be visible to this reader",
                )
        # The `## Probe results` rule the step names is the one the report gate
        # reads: a probe word inside backticks binds nothing, outside it binds.
        self.assertEqual(
            probe_naming_dod_bullets(
                [
                    "The reading prints `{'run': 2}`",
                    "A revert probe reddens the named set",
                    "Quote `--spec probe.json` and nothing else",
                    "The card is probe-naming",
                ]
            ),
            [2, 4],
        )
        report = normalized(self.report)
        self.assertRegex(
            report,
            r"Each probe-naming DoD bullet owns one `## Probe results` row or a "
            r"stated no-probe reason; a missing row is a skipped probe\.",
        )
        card_walk = normalized(section_of_block(self.report, "## Card walk"))
        self.assertRegex(
            card_walk,
            r"Rows exist only for a card whose DoD names a probe;.*"
            r"A probe-naming card has exactly one row per attempted bullet, and",
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_card_without_a_probe_owes_targeted_tests_and_its_reading(self) -> None:
        self.assertRegex(self.walk_step, self.OTHER_CARDS)
        scoped = [
            normalized(step)
            for step in self.steps
            if step.startswith("6. **Run tests scoped to your role.**")
        ]
        self.assertEqual(
            len(scoped),
            1,
            f"item 6's scoped run must be one numbered step, found {scoped!r}",
        )
        self.assertRegex(
            scoped[0],
            r"A wave agent runs only what its own modules and declared file scope "
            r"reach, never the whole suite",
        )
        # What the writer stops doing is not lost: the verifier still samples it.
        verification = normalized(
            section_outside_fences(skill_text("impl-verify"), "#### 2c. Tests")
        )
        self.assertRegex(
            verification,
            r"\*\*Can they fail\?\*\* A green test that cannot be reddened clears "
            r"those checks; sample it\.",
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class CardWalkEvidenceGroupTests(unittest.TestCase):
    """IMPL-04: card-walk grouping is explicit, attributable, and fail-stopped."""

    RULES = {
        "opt-in": (
            r"a valid ephemeral top-level `evidence_plan` selects grouped evidence"
        ),
        "singletons": r"a spec without one measures every `Probe` singly",
        "static-refusal": (
            r"a statically invalid plan is refused before allocation rather than "
            r"degraded into that singleton batch"
        ),
        "retired-key": r"the retired `grouping_route` key is refused by name",
        "integer-sample": r"raw `A`, integer `S = ceil\(sqrt\(A\)\)`",
        "ordered-membership": (
            r"full ordered assertion IDs, exactly-once membership and disjoint "
            r"member red sets"
        ),
        "one-probe-one-group": (
            r"each `Probe` is one evidence group/product mutation/command/"
            r"predicted red set"
        ),
        "direct-observed": (
            r"direct member union, and observation must discriminate all members"
        ),
        "pilots": r"first one or two compile-safe groups",
        "baseline": r"exact command\+target\+verified restore",
        "fail-stop": (
            r"grouped mismatch, neutral, uncollected, compile/refusal or restore "
            r"failure stops"
        ),
        "no-fallback": r"record remaining `skipped`.*never fallback in-run",
    }

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = worker_protocol_text()
        procedure = section_outside_fences(cls.text, "## HOW TO IMPLEMENT A CARD")
        walking = [
            normalized(step)
            for step in numbered_steps(procedure)
            if "walk" in step.lower() and "redden" in step.lower()
        ]
        if len(walking) != 1:
            raise AssertionError(f"expected one card-walk step, found {len(walking)}")
        cls.walk = walking[0]
        cls.report = template_block("start-impl", "implementation-report")

    @classmethod
    def missing_rules(cls, text: str) -> set[str]:
        return {
            name
            for name, pattern in cls.RULES.items()
            if re.search(pattern, text, re.IGNORECASE) is None
        }

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_live_walk_carries_every_grouping_truth_condition(self) -> None:
        self.assertEqual(self.missing_rules(self.walk), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_grouping_rule_is_independently_load_bearing(self) -> None:
        for name, pattern in self.RULES.items():
            with self.subTest(rule=name):
                mutated, count = re.subn(
                    pattern, "REMOVED", self.walk, count=1, flags=re.IGNORECASE
                )
                self.assertEqual(count, 1, f"fixture cannot isolate {name}")
                self.assertEqual(self.missing_rules(mutated), {name})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_group_ids_and_counters_use_existing_card_walk_cells(self) -> None:
        section = section_of_block(self.report, "## Card walk")
        self.assertEqual(
            table_header_cells(section),
            [
                "Point",
                "Card",
                "Test",
                "Change applied (old → new)",
                "Applied result",
            ],
        )
        self.assertRegex(
            normalized(section),
            r"(?i)group IDs/counters go in existing cells",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_probe_results_header_is_unchanged_and_skipped_is_a_verdict(self) -> None:
        section = section_of_block(self.report, "## Probe results")
        self.assertEqual(
            table_header_cells(section),
            [
                "Probe",
                "Card",
                "Target",
                "Payload (old → new)",
                "Command",
                "Verdict",
                "Reddened (set difference)",
            ],
        )
        self.assertRegex(normalized(section), r"Verdicts:.*`skipped`")


@gate_scope(WHOLE_TREE_SCOPE)
class VerificationSamplesForFalsifiabilityTests(unittest.TestCase):
    """IMPL-03 / OP-03 — 2c asks whether a test can fail, and samples to find out.

    All four bullets of `#### 2c. Tests` used to check presence or a passing run,
    which a test that exists, passes and cannot be reddened satisfies in full.
    The subject set is the bullets under that heading, derived from the heading.
    """

    # Narrow on purpose. A bare `redden` also matches the two disposal bullets
    # below the sample paragraph, which say what an inert assertion means rather
    # than asking the question 2c exists to ask — so the wide family would keep
    # this guard green with the question deleted.
    ASKS_WHETHER_IT_CAN_FAIL = re.compile(
        r"(?i)can they fail|cannot be reddened|can be reddened"
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = skill_text("impl-verify")
        cls.region = section_outside_fences(cls.text, "#### 2c. Tests")
        cls.bullets = joined_bullets(cls.region)
        cls.report = template_block("impl-verify", "verification-report")

    def test_at_least_one_2c_bullet_asks_whether_a_test_can_fail(self) -> None:
        self.assertTrue(self.bullets, "section 2c lists no check at all")
        asking = [
            bullet
            for bullet in self.bullets
            if self.ASKS_WHETHER_IT_CAN_FAIL.search(normalized(bullet))
        ]
        self.assertTrue(
            asking,
            "every bullet of 2c is an existence or pass check — the control that "
            "already failed four consecutive verification rounds (OP-03)",
        )

    def test_the_falsifiability_sample_records_four_parts_and_a_measured_set(
        self,
    ) -> None:
        prose = normalized(self.region)
        emphasised = {
            normalized(match).lower() for match in re.findall(r"\*\*([^*]+)\*\*", prose)
        }
        for part in ("sample", "mutation", "reddened set", "restoration"):
            with self.subTest(part=part):
                self.assertIn(
                    part,
                    emphasised,
                    f"2c does not name the {part!r} as a recorded part of the sample",
                )
        self.assertRegex(
            prose,
            r"(?i)measured set difference, never a\s*prediction",
            "the reddened set must be this run's own measurement, not a prediction",
        )

    def test_the_sample_size_is_computed_from_the_assertion_count(self) -> None:
        prose = normalized(self.region)
        computed = [
            span
            for span in re.findall(r"`([^`]+)`", prose)
            if re.search(r"\bA\b", span) and "(" in span
        ]
        self.assertTrue(
            computed,
            "2c states no sample size derived from the card's assertion count, so "
            "a sample of one satisfies a card of any size",
        )
        self.assertRegex(
            prose,
            r"(?i)never fewer than 1 while `A > 0`",
            "the sample needs a floor, or `A > 0` admits a sample of zero",
        )

    def test_a_zero_sample_is_written_and_a_missing_row_is_a_skipped_sample(
        self,
    ) -> None:
        prose = normalized(self.region)
        self.assertRegex(
            prose,
            r"(?i)`A = 0`.{0,120}\*\*recorded zero\*\*",
            "a card with nothing to mutate must record a zero, not omit the row",
        )
        self.assertRegex(
            prose,
            r"(?i)\*\*no row\*\* is a \*skipped\* sample, never a passed one",
            "an unrecorded sample must read as skipped, or absence reads as benign",
        )

    def test_an_inert_sampled_assertion_has_a_legal_outcome(self) -> None:
        self.assertRegex(
            normalized(self.region),
            r"(?i)reddens nothing is a finding \*\*about that test\*\*, not a failed "
            r"verification step",
            "a verifier facing an inert guard with no legal outcome rounds it up to "
            "a pass",
        )

    def test_every_section_2c_names_is_documented_by_the_skill(self) -> None:
        referenced = set(BACKTICKED_HEADING.findall(normalized(self.region)))
        self.assertTrue(
            referenced,
            "2c names no report section and no probe CLI, so the sample it demands "
            "has neither a driver nor a place to be recorded",
        )
        documented = unfenced_headings(self.text) | block_headings(self.report)
        for heading in sorted(referenced):
            with self.subTest(heading=heading):
                self.assertIn(heading, documented, f"2c names undocumented {heading!r}")

    def test_the_sample_table_derives_its_row_set_from_another_table(self) -> None:
        self.assertIn("## Falsifiability samples", block_headings(self.report))
        section = section_of_block(self.report, "## Falsifiability samples")
        cells = [cell.lower() for cell in table_header_cells(section)]
        self.assertTrue(cells, "the falsifiability-sample section carries no table")
        joined = " | ".join(cells)
        for column in ("card", "sampled", "mutation", "reddened", "restored"):
            with self.subTest(column=column):
                self.assertIn(column, joined)
        prose = normalized(section)
        self.assertRegex(
            prose,
            r"(?i)one row per card whose `## Card verification` outcome is not "
            r"`not checked`",
            "the expected row set must derive from another table in the same "
            "report, or a third party cannot see a skipped sample",
        )
        self.assertRegex(
            prose,
            r"(?i)\*\*missing row reads as a skipped sample, not a passed one\*\*",
        )


@gate_scope(WHOLE_TREE_SCOPE)
class SelectiveIVContractTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_advisory_omissions_do_not_downgrade_at_a_medium_floor(self) -> None:
        text = (ROOT / "impl-verify/SKILL.md").read_text(encoding="utf-8")
        defects = section_outside_fences(text, "#### 2a. Implementation status")
        rule = " ".join(
            defects.split("`behavior-over-meta-iv`", 1)[1].split("\n-", 1)[0].split()
        )
        self.assertIn("Auxiliary prose or caller/route inventory omissions", rule)
        self.assertIn(
            "with no behavioral, contract, security or data-integrity defect", rule
        )
        self.assertIn("at most low advisory", rule)
        self.assertIn("cannot justify medium or partial at a medium floor", rule)
        self.assertIn("Actual defects retain their normal severity and outcome", rule)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_same_guide_closure_requires_fresh_complete_observable_evidence(
        self,
    ) -> None:
        text = (ROOT / "impl-verify/SKILL.md").read_text(encoding="utf-8")
        repair = section_outside_fences(text, "### Whole-block evidence reuse")
        self.assertIn("`same-guide-iv-closure`", repair)
        rule = " ".join(
            repair.split("`same-guide-iv-closure`", 1)[1].split("\n\n", 1)[0].split()
        )
        self.assertIn(
            "After selective repair, remeasure the carried IV's original observable at HEAD",
            rule,
        )
        self.assertIn(
            "Close it in `## Resolved prior IVs` only if the fix meets it and every bound card is freshly verified",
            rule,
        )
        self.assertIn(
            "Record the exact original ref, full card set and fresh evidence", rule
        )
        findings = text.split("\n## Findings (sorted by severity)\n", 1)[1].split(
            "\n## Expected effects\n", 1
        )[0]
        self.assertIn(
            "Keep unmeasured, partly bound, still-failing and holistic IVs open.",
            findings,
        )
        self.assertIn("Record each IV in one table.", findings)
        self.assertIn("Retain these refs in Handoff Scope.", findings)

    def test_selective_resolution_requires_both_cards_verified_in_the_repair(
        self,
    ) -> None:
        predecessor_path = identity("docs/impl-guides/verification.md")
        repair_path = identity("docs/impl-guides/reverification.md")
        finding = f"{predecessor_path}#IV-01"
        first = identity("docs/impl-guides/guide.md#IMPL-2")
        second = identity("docs/impl-guides/guide.md#IMPL-20")
        handoff = dict.fromkeys(GUARD.HANDOFF_FIELDS, "fixture")
        predecessor = GUARD.Artifact(
            predecessor_path,
            handoff=handoff,
            carried_ivs={finding: frozenset((first, second))},
            verifications={first: "verified", second: "verified"},
        )
        repair = GUARD.Artifact(
            repair_path,
            handoff=handoff,
            previous_verification=predecessor_path,
            resolved_ivs={finding: frozenset((first, second))},
            verifications={first: "verified", second: "not checked"},
        )
        closed, errors = GUARD.resolved_iv_closures([predecessor, repair], {})
        self.assertEqual({}, closed)
        self.assertEqual(
            [
                f"{repair_path}: resolved prior IV {finding} refused: every bound card must be verified in this report"
            ],
            errors,
        )
        repair.verifications[second] = "verified"
        self.assertEqual(
            ({finding: repair_path}, []),
            GUARD.resolved_iv_closures([predecessor, repair], {}),
        )


@gate_scope(WHOLE_TREE_SCOPE)
class ExhaustAllDefectsContractTests(unittest.TestCase):
    RULE = re.compile(
        r"`exhaust-all-defects`:\*{0,2} once a card is `partial` or `failed`, check every "
        r"remaining DoD criterion, edge case and test scenario; record each defect "
        r"so one repair round receives the complete list\. Never stop at the first defect\."
    )
    SPANS = {"exhaust-all-defects", "partial", "failed"}

    @classmethod
    def defects(cls, text: str) -> list[str]:
        from markdown_it import MarkdownIt

        start = text.find("### Step 2: Per-card verification")
        if start < 0:
            return ["Step 2 is missing"]
        section = text[start:].split("\n### ", 1)[0]
        spans = {
            child.content
            for token in MarkdownIt("commonmark").parse(section)
            if token.type == "inline" and token.children
            for child in token.children
            if child.type == "code_inline"
        }
        defects = [f"Step 2 is missing `{span}`" for span in sorted(cls.SPANS - spans)]
        if cls.RULE.search(normalized(section)) is None:
            defects.append("Step 2 no longer requires collecting every defect")
        return defects

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_rule_stays_in_step_two_and_covers_every_remaining_case(self) -> None:
        path = ROOT / "impl-verify" / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        rule_lines = [
            line for line in text.splitlines() if "`exhaust-all-defects`" in line
        ]
        self.assertEqual(len(rule_lines), 1)
        self.assertEqual(self.defects(text), [])

        deleted = text.replace(rule_lines[0], "", 1)
        self.assertTrue(
            self.defects(deleted), "deleting the rule must redden this reader"
        )
        moved = deleted.rstrip() + "\n\n" + rule_lines[0] + "\n"
        self.assertTrue(
            self.defects(moved), "moving the rule out of Step 2 must redden"
        )


@gate_scope(WHOLE_TREE_SCOPE)
@assertion_subject(PROSE_CONTRACT_SUBJECT)
class FiniteShapeContractTests(unittest.TestCase):
    def test_impl_guide_declares_finite_detector_shapes_when_acquiring_dod(
        self,
    ) -> None:
        text = skill_text("impl-guide")
        section = text.split("A card's `#### Context`", 1)[1].split(
            "The fourth provenance obligation", 1
        )[0]
        rule = normalized(section).casefold()
        self.assertIn("`finite-shape-contract`", rule)
        self.assertIn("closed `supported shapes` list", rule)
        self.assertIn("explicit `out-of-scope shapes`", rule)
        self.assertIn("concrete positive and negative test cases", rule)
        self.assertIn("source-mandated or inherited requirements", rule)

    def test_impl_verify_walks_in_contract_cases_and_advises_on_synthetic_extras(
        self,
    ) -> None:
        text = skill_text("impl-verify")
        start = text.index("### Step 2: Per-card verification")
        section = text[start:].split("### Step 3:", 1)[0]
        rule = normalized(section).casefold()
        self.assertLess(
            rule.index("`exhaust-all-defects`"), rule.index("`finite-shape-contract`")
        )
        for phrase in (
            "every declared shape",
            "positive and negative controls",
            "low/advisory evidence only",
            "cannot downgrade a passing card",
            "source-mandated and inherited shapes remain in scope",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, rule)


CONVERGENCE_RULE_PHRASES = {
    "structured-over-heuristics": (
        "toolkit-controlled boundary",
        "structured field",
        "literal sentinel line",
        "free-text, command-line or traceback parser",
        "finite literal `supported shapes`",
        "no open grammar category",
    ),
    "repair-verify-focus": (
        "selective repair",
        "round 2 or later",
        "each repaired defect, its class and real regressions in full",
        "synthetic edge case",
        "the declared shapes",
        "`low`",
        "critical failure",
        "security vulnerability",
        "data loss",
        "round 1 keeps full strength",
    ),
}
CONVERGENCE_POINTERS = {
    "operator-brief": "structured-over-heuristics",
    "impl-guide": "structured-over-heuristics",
    "impl-verify": "repair-verify-focus",
}


def code_spans(text: str) -> set[str]:
    from markdown_it import MarkdownIt

    return {
        child.content
        for token in MarkdownIt("commonmark").parse(text)
        if token.type == "inline" and token.children
        for child in token.children
        if child.type == "code_inline"
    }


def cap_pointer(text: str) -> str:
    """The `repair-verify-focus` bullet of impl-verify, up to its blank line."""
    return text.partition("**`repair-verify-focus`:**")[2].split("\n\n", 1)[0]


def convergence_rule_defects(lifecycle: str, skills: dict[str, str]) -> list[str]:
    """Name each token, qualifier or `low`-cap exception the rule or a pointer lost."""
    defects: list[str] = []
    spans = code_spans(lifecycle)
    for token, phrases in CONVERGENCE_RULE_PHRASES.items():
        if token not in spans:
            defects.append(f"review-lifecycle.md is missing `{token}`")
        bullet = re.search(rf"^- `{token}`:.*$", lifecycle, re.MULTILINE)
        rule = normalized(bullet.group(0)).casefold() if bullet else ""
        defects.extend(
            f"`{token}` lost {phrase!r}" for phrase in phrases if phrase not in rule
        )
    for skill, token in CONVERGENCE_POINTERS.items():
        if token not in code_spans(skills[skill]):
            defects.append(f"{skill}/SKILL.md is missing `{token}`")
    cap = normalized(cap_pointer(skills["impl-verify"])).casefold()
    defects.extend(
        f"impl-verify pointer lost {exception!r}"
        for exception in ("critical failure", "security vulnerability", "data loss")
        if exception not in cap
    )
    return defects


@gate_scope(WHOLE_TREE_SCOPE)
@assertion_subject(PROSE_CONTRACT_SUBJECT)
class ConvergenceRuleContractTests(unittest.TestCase):
    """One two-part rule in the lifecycle reference and a pointer in each skill."""

    @staticmethod
    def live() -> tuple[str, dict[str, str]]:
        lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        return lifecycle, {skill: skill_text(skill) for skill in CONVERGENCE_POINTERS}

    def test_live_files_carry_the_rule_and_every_pointer(self) -> None:
        lifecycle, skills = self.live()
        self.assertEqual(convergence_rule_defects(lifecycle, skills), [])

    def test_removing_a_token_qualifier_or_exception_is_named(self) -> None:
        lifecycle, skills = self.live()
        for token, phrases in CONVERGENCE_RULE_PHRASES.items():
            with self.subTest(token=token):
                broken = lifecycle.replace(f"`{token}`", token)
                self.assertIn(
                    f"review-lifecycle.md is missing `{token}`",
                    convergence_rule_defects(broken, skills),
                )
            bullet = re.search(rf"^- `{token}`:.*$", lifecycle, re.MULTILINE)
            assert bullet is not None
            for phrase in phrases:
                with self.subTest(token=token, phrase=phrase):
                    flat = " ".join(bullet.group(0).split())
                    start = flat.casefold().index(phrase)
                    cut = flat[:start] + flat[start + len(phrase) :]
                    broken = lifecycle.replace(bullet.group(0), cut)
                    self.assertIn(
                        f"`{token}` lost {phrase!r}",
                        convergence_rule_defects(broken, skills),
                    )

    def test_removing_a_pointer_token_or_cap_exception_is_named(self) -> None:
        lifecycle, skills = self.live()
        for skill, token in CONVERGENCE_POINTERS.items():
            with self.subTest(skill=skill):
                broken = dict(skills)
                broken[skill] = skills[skill].replace(f"`{token}`", token)
                self.assertIn(
                    f"{skill}/SKILL.md is missing `{token}`",
                    convergence_rule_defects(lifecycle, broken),
                )
        for exception in ("critical failure", "security vulnerability", "data loss"):
            with self.subTest(exception=exception):
                broken = dict(skills)
                pointer = cap_pointer(skills["impl-verify"])
                self.assertIn(exception, normalized(pointer))
                broken["impl-verify"] = skills["impl-verify"].replace(
                    pointer, normalized(pointer).replace(exception, "")
                )
                self.assertIn(
                    f"impl-verify pointer lost {exception!r}",
                    convergence_rule_defects(lifecycle, broken),
                )


@gate_scope(WHOLE_TREE_SCOPE)
@assertion_subject(PROSE_CONTRACT_SUBJECT)
class WaveWorktreeCleanupContractTests(unittest.TestCase):
    def test_cleanup_location_order_and_prune_guard_stay_explicit(self) -> None:
        text = skill_text("start-impl")
        start = text.index("### How to launch a guide execution wave")
        section = text[start:].split("For cycle guides", 1)[0]
        rule = normalized(section).casefold()
        self.assertIn("`wave-worktree-cleanup`", rule)
        self.assertIn(".plumbrule/tmp.noindex/waves/", rule)
        capture = rule.index("refreshed `retained-clean` capture")
        removal = rule.index("immediately remove that clean merged writer checkout")
        self.assertLess(capture, removal)
        self.assertIn("preserve the capture", rule)
        self.assertIn("dirty or unmerged checkout", rule)
        self.assertIn("tools/codex_wave.py close --prune --upstream", rule)
        self.assertIn("ancestor of, or patch-equivalent to", rule)
        self.assertIn("dirty, unique, and parked worktrees remain", rule)


@gate_scope(WHOLE_TREE_SCOPE)
class FalsifiabilitySampleGroupingTests(unittest.TestCase):
    """IMPL-04: verifier samples preserve identities and grouped evidence."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = skill_text("impl-verify")
        cls.region = normalized(section_outside_fences(cls.text, "#### 2c. Tests"))
        cls.report = template_block("impl-verify", "verification-report")

    def test_raw_A_ordered_identities_and_integer_S_survive_sampling(self) -> None:
        for pattern in (
            r"raw `A` new/changed assertions",
            r"retain full ordered assertion identities",
            r"integer `S = ceil\(sqrt\(A\)\)`",
            r"every identity maps once",
        ):
            with self.subTest(pattern=pattern):
                self.assertRegex(self.region, re.compile(pattern, re.IGNORECASE))

    def test_probe_group_prediction_and_observation_are_both_attributable(self) -> None:
        self.assertRegex(self.region, r"(?i)disjoint member red sets")
        self.assertRegex(
            self.region,
            r"(?i)each `Probe` is one evidence group/product mutation/command/"
            r"predicted set equal to the direct member union",
        )
        self.assertRegex(
            self.region,
            r"(?i)observation must discriminate all",
        )
        section = normalized(section_of_block(self.report, "## Falsifiability samples"))
        self.assertRegex(
            section,
            r"(?i)plan IDs, ordered membership, formula, pilots, `G/C/F`, "
            r"actions/baselines, predicted/observed, resets and restoration in "
            r"existing cells",
        )
        self.assertRegex(section, r"(?i)partial discrimination invalidates the group")

    def test_pilot_failure_is_serial_and_never_falls_back_in_the_same_run(self) -> None:
        for pattern in (
            r"one serial owner runs one or two compile-safe pilots",
            r"baseline reuse needs exact command\+target\+verified restore",
            r"unsafe spec boundaries reset",
            r"mismatch/neutral/uncollected/compile/refusal/restore failure stops",
            r"record remaining `skipped`",
            r"no in-run fallback",
        ):
            with self.subTest(pattern=pattern):
                self.assertRegex(self.region, re.compile(pattern, re.IGNORECASE))

    def test_falsifiability_sample_header_is_unchanged(self) -> None:
        section = section_of_block(self.report, "## Falsifiability samples")
        self.assertEqual(
            table_header_cells(section),
            [
                "Card",
                "`A`",
                "Sampled",
                "Mutation (old → new)",
                "Reddened (set difference)",
                "Restored",
            ],
        )


class ProbePlanCostAndPilotTests(unittest.TestCase):
    """IMPL-04: the written plan exposes integer cost and compile-safe pilots."""

    @staticmethod
    def payload() -> dict[str, object]:
        return {
            "probes": [
                {
                    "probe_id": "P1",
                    "target_path": "target.py",
                    "payload_old": "A = True\n",
                    "payload_new": "A = False\n",
                    "command": "python3 -m unittest tests.test_target",
                    "predicted_reddened_tests": [
                        "tests.test_target.TargetTests.test_a"
                    ],
                },
                {
                    "probe_id": "P2",
                    "target_path": "target.py",
                    "payload_old": "B = True\n",
                    "payload_new": "B = False\n",
                    "command": "python3 -m unittest tests.test_target",
                    "predicted_reddened_tests": [
                        "tests.test_target.TargetTests.test_b"
                    ],
                },
            ],
            "evidence_plan": {
                "raw_assertion_count": 4,
                "selected_assertions": ["assert-a", "assert-b"],
                "pilot_group_ids": ["G1"],
                "planned_total_actions": 3,
                "groups": [
                    {
                        "group_id": "G1",
                        "probe_id": "P1",
                        "command_group_id": "C1",
                        "planned_baseline_source": "measured",
                        "planned_mutation_actions": 1,
                        "planned_total_actions": 2,
                        "pilot_compile_safety": (
                            "replaces one complete assignment; syntax remains valid"
                        ),
                        "members": [
                            {
                                "assertion_id": "assert-a",
                                "predicted_reddened_tests": [
                                    "tests.test_target.TargetTests.test_a"
                                ],
                            }
                        ],
                    },
                    {
                        "group_id": "G2",
                        "probe_id": "P2",
                        "command_group_id": "C1",
                        "planned_baseline_source": "inherited",
                        "planned_mutation_actions": 1,
                        "planned_total_actions": 1,
                        "members": [
                            {
                                "assertion_id": "assert-b",
                                "predicted_reddened_tests": [
                                    "tests.test_target.TargetTests.test_b"
                                ],
                            }
                        ],
                    },
                ],
            },
        }

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_integer_ceil_sqrt_has_no_float_rounding_boundary(self) -> None:
        cases = {
            1: 1,
            2: 2,
            4: 2,
            5: 3,
            9: 3,
            10: 4,
            10**30: 10**15,
            10**30 + 1: 10**15 + 1,
        }
        for raw_a, expected_s in cases.items():
            with self.subTest(A=raw_a):
                self.assertEqual(probe_runner._ceil_sqrt(raw_a), expected_s)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_one_compile_safe_leading_pilot_is_part_of_the_valid_plan(self) -> None:
        payload = self.payload()
        spec = probe_runner.parse_spec_bytes(json.dumps(payload).encode(), "plan.json")

        self.assertEqual(spec.errors, [])
        assert spec.evidence_plan is not None
        self.assertEqual(spec.evidence_plan.sample_size, 2)
        self.assertEqual(spec.evidence_plan.pilot_group_ids, ("G1",))
        self.assertTrue(spec.evidence_plan.groups[0].pilot_compile_safety)
        self.assertEqual(spec.evidence_plan.planned_total_actions, 3)
        self.assertEqual(
            [group.planned_baseline_source for group in spec.evidence_plan.groups],
            ["measured", "inherited"],
        )

        evidence_plan = payload["evidence_plan"]
        assert isinstance(evidence_plan, dict)
        groups = evidence_plan["groups"]
        assert isinstance(groups, list) and isinstance(groups[0], dict)
        groups[0]["pilot_compile_safety"] = ""
        rejected = probe_runner.parse_spec_bytes(
            json.dumps(payload).encode(), "plan.json"
        )
        self.assertIn("pilot_compile_safety", "\n".join(rejected.plan_errors))

        action_payload = self.payload()
        action_plan = action_payload["evidence_plan"]
        assert isinstance(action_plan, dict)
        action_groups = action_plan["groups"]
        assert isinstance(action_groups, list) and isinstance(action_groups[1], dict)
        action_groups[1]["planned_baseline_source"] = "measured"
        rejected = probe_runner.parse_spec_bytes(
            json.dumps(action_payload).encode(), "plan.json"
        )
        self.assertIn("must be inherited", "\n".join(rejected.plan_errors))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_both_skill_surfaces_keep_G_C_F_actions_and_pilot_costs(self) -> None:
        procedure = section_outside_fences(
            worker_protocol_text(), "## HOW TO IMPLEMENT A CARD"
        )
        walk = normalized(
            next(step for step in numbered_steps(procedure) if "evidence_plan" in step)
        )
        verify = normalized(
            section_outside_fences(skill_text("impl-verify"), "#### 2c. Tests")
        )
        for surface_name, surface in (("start", walk), ("verify", verify)):
            with self.subTest(surface=surface_name):
                for token in ("`G`", "`C`", "`F`", "actions"):
                    self.assertIn(token, surface)
                self.assertRegex(surface, r"(?i)one or two compile-safe")
                self.assertRegex(surface, r"(?i)matches count")
                self.assertRegex(surface, r"(?i)planned.*measured/inherited")
                self.assertRegex(surface, r"(?i)planned.*total actions")


@gate_scope(WHOLE_TREE_SCOPE)
class CoverageFloorLimitTests(unittest.TestCase):
    """IMPL-04 / OP-04 — every gate document states what its floors cannot see.

    A coverage floor scoped to a source path cannot see a dead assertion in a
    test body, so a green ratchet is not evidence that a test checks anything.
    The subject set is every active instruction document carrying the mirrored
    quality-gate fence, derived by the fence's content rather than by name — a
    live corpus the staged artifact may itself be a member of, so this class is
    `corpus-sweep`: narrowed to the staged subject in the staged gate, whole in
    the whole-tree gate.
    """

    EXECUTION = re.compile(r"(?i)\bexecut(?:ed|es|ion)\b")
    NOT_A_LIVE_ASSERTION = re.compile(
        r"(?i)dead assertion|inside a test body|"
        r"does not prove the assertion|would notice if it stopped working"
    )

    @classmethod
    def narrowed_documents(cls) -> dict[str, str]:
        """`gate_documents()` restricted to the bound staged subject.

        `None` (no subject bound, i.e. the whole-tree gate) keeps every document;
        a bound subject keeps only the documents named in it, by exact record.
        """
        documents = gate_documents()
        narrowed = narrow_to_staged_subject(
            list(documents.items()), staged_subject_paths()
        )
        return dict(narrowed)

    def test_every_gate_document_states_what_its_coverage_floors_cannot_see(
        self,
    ) -> None:
        # The floor reads the ungated corpus; see `sweeping_the_whole_corpus`. In
        # the staged gate this class's own subject IS one document by construction,
        # so the floor belongs to the gate that still has a corpus to be low on.
        if sweeping_the_whole_corpus():
            self.assertTrue(
                gate_documents(),
                "no active instruction document carries the quality-gate fence, "
                "so the sweep below would pass over an empty subject set",
            )
        documents = self.narrowed_documents()
        if not documents:
            self.skipTest(
                "the staged subject names no active instruction document carrying "
                f"the quality-gate fence; {type(self).__name__} has nothing to "
                "narrow onto"
            )
        for name in sorted(documents):
            with self.subTest(document=name):
                prose = normalized(prose_beside_gate_fence(ROOT / name))
                self.assertRegex(
                    prose,
                    self.EXECUTION,
                    f"{name} never says what coverage does answer",
                )
                self.assertRegex(
                    prose,
                    self.NOT_A_LIVE_ASSERTION,
                    f"{name} lets a green ratchet be read as evidence that an "
                    "assertion is alive",
                )

    def test_the_limit_is_stated_outside_the_mirrored_block(self) -> None:
        # The fence is byte-identical across every copy and a test requires that,
        # so the sentence belongs in the surrounding prose, which already differs.
        documents = self.narrowed_documents()
        if not documents:
            self.skipTest(
                "the staged subject names no active instruction document carrying "
                f"the quality-gate fence; {type(self).__name__} has nothing to "
                "narrow onto"
            )
        for name, fence in sorted(documents.items()):
            with self.subTest(document=name):
                self.assertNotRegex(
                    fence,
                    self.NOT_A_LIVE_ASSERTION,
                    f"{name}'s mirrored gate block carries the prose; the block "
                    "must stay the commands and nothing else",
                )

    def test_no_documented_coverage_floor_includes_a_test_path(self) -> None:
        # The truth condition of the sentence above. If a floor ever did include
        # a test path the documents would be stating something false, and the
        # number would be worse rather than better — test files are executed by
        # definition. The non-vacuity floor is ungated; see `sweeping_the_whole_corpus`.
        documents = self.narrowed_documents()
        if not documents:
            self.skipTest(
                "the staged subject names no active instruction document carrying "
                f"the quality-gate fence; {type(self).__name__} has nothing to "
                "narrow onto"
            )
        includes: set[str] = set()
        for name, fence in sorted(documents.items()):
            for match in COVERAGE_INCLUDE.finditer(fence):
                value = next(group for group in match.groups() if group is not None)
                includes.add(value)
                with self.subTest(document=name, include=value):
                    self.assertNotRegex(
                        value,
                        TEST_PATH,
                        "a coverage floor including a test path contradicts the "
                        "documented limit beside it",
                    )
        if sweeping_the_whole_corpus():
            self.assertTrue(includes, "no documented coverage floor scopes an include")


@gate_scope(WHOLE_TREE_SCOPE)
class TestCommandOutputReadingTests(unittest.TestCase):
    """IMPL-05 / OP-05 — a suggested test command carries the rule for reading it.

    Reading a run from a live pipe interleaves stdout and splits result lines
    mid-token, so a grep for a failure marker reports a clean run that failed —
    recorded producing a false negative on a falsifiability probe, which is the
    worst place for it. The subject set is every tracked skill that suggests a
    test command, derived from the suggestion itself — a live corpus the staged
    artifact may itself belong to, so this class is `corpus-sweep`.
    """

    SUGGESTS = re.compile(r"`npm test`|`pytest`|`go test|`cargo test`|run if possible")
    LIVE_PIPE = re.compile(r"(?i)live pipe")
    EXIT_CODE = re.compile(r"(?i)exit code")
    FAILURE_BLOCK = re.compile(r"(?i)failure block")
    RUN_INSTRUCTION = re.compile(
        r"(?i)\brun\b[^\n]{0,120}\b(?:commands?|tests?|suite|runner)\b"
    )
    RULE_WORDING = re.compile(r"(?i)live pipe|redirect|exit code|failure block")

    @classmethod
    def setUpClass(cls) -> None:
        records = tracked_records("*/SKILL.md")
        if records is None:
            raise AssertionError("no Git work tree: the skill corpus cannot be derived")
        cls.skills = {
            record: (ROOT / record).read_text(encoding="utf-8") for record in records
        }
        cls.suggesting = sorted(
            record for record, text in cls.skills.items() if cls.SUGGESTS.search(text)
        )

    @classmethod
    def narrowed_suggesting(cls) -> list[str]:
        """`cls.suggesting` restricted to the bound staged subject, in order."""
        narrowed = narrow_to_staged_subject(
            [(record, record) for record in cls.suggesting], staged_subject_paths()
        )
        return [record for record, _ in narrowed]

    def skip_if_nothing_to_narrow_onto(self, suggesting: list[str]) -> None:
        if not suggesting:
            self.skipTest(
                "the staged subject names no tracked skill suggesting a test "
                f"command; {type(self).__name__} has nothing to narrow onto"
            )

    def test_every_skill_suggesting_a_test_command_states_the_reading_rule(
        self,
    ) -> None:
        # The non-vacuity floor reads the ungated corpus; see
        # `sweeping_the_whole_corpus`.
        if sweeping_the_whole_corpus():
            self.assertTrue(
                self.suggesting,
                "no skill suggests a test command, so this obligation has no subject",
            )
        suggesting = self.narrowed_suggesting()
        self.skip_if_nothing_to_narrow_onto(suggesting)
        stating = sorted(
            record
            for record in suggesting
            if self.LIVE_PIPE.search(self.skills[record])
            and self.EXIT_CODE.search(self.skills[record])
            and self.FAILURE_BLOCK.search(self.skills[record])
        )
        self.assertEqual(
            stating,
            suggesting,
            "a skill suggests a test command without saying how to read its "
            "output; the failure only reaches whoever follows the suggestion",
        )

    def test_the_rule_names_what_to_read_and_forbids_grepping_a_live_pipe(
        self,
    ) -> None:
        suggesting = self.narrowed_suggesting()
        self.skip_if_nothing_to_narrow_onto(suggesting)
        for record in suggesting:
            with self.subTest(skill=record):
                prose = normalized(self.skills[record])
                self.assertRegex(
                    prose,
                    r"(?i)never grep\w*\b[^.]{0,40}live pipe",
                    "the rule must forbid grepping a live pipe by name",
                )
                self.assertRegex(
                    prose,
                    r"(?i)\*\*exit code\*\*[^.]{0,80}\*\*failure block\*\*",
                    "the rule must name the exit code and the failure block as "
                    "what to read, not a marker to grep",
                )

    @classmethod
    def instructs_execution(cls, chunk: str) -> bool:
        """Whether *chunk* tells the reader to execute something, rule aside.

        The exclusion is the whole point. The rule's own wording contains "…
        reports a clean run that in fact failed. A runner that already writes a
        results file …", which satisfies a naive run-instruction search on its
        own — so the section carried the rule *because* it carried the rule.
        Measured: `PROBE-23` of this card reddened nothing until the rule's own
        sentences stopped counting as evidence for its placement.
        """
        if cls.SUGGESTS.search(chunk):
            return True
        return any(
            not cls.RULE_WORDING.search(sentence)
            and cls.RUN_INSTRUCTION.search(sentence)
            for sentence in re.split(r"(?<=[.!?;])\s+", normalized(chunk))
        )

    def test_the_rule_sits_in_a_section_that_instructs_running_something(
        self,
    ) -> None:
        # "Beside the suggestion" measured as adjacency to an execution
        # instruction rather than to a mention: `learn-project` names `npm test`
        # in a writing-style example and executes commands in `1i`, and the rule
        # belongs at the second.
        suggesting = self.narrowed_suggesting()
        self.skip_if_nothing_to_narrow_onto(suggesting)
        for record in suggesting:
            with self.subTest(skill=record):
                carrying = [
                    (heading, chunk)
                    for heading, chunk in sections_with_headings(self.skills[record])
                    if self.LIVE_PIPE.search(chunk)
                ]
                self.assertTrue(carrying, f"{record} states the rule in no section")
                for heading, chunk in carrying:
                    with self.subTest(section=heading):
                        self.assertTrue(
                            self.instructs_execution(chunk),
                            "the rule sits in a distant note rather than beside an "
                            "instruction to run something",
                        )


@gate_scope(WHOLE_TREE_SCOPE)
class BatchedProbeSpecDisjointnessTests(unittest.TestCase):
    """IMPL-06 / OP-06 — batched mutations must target disjoint assertions.

    `tools/probe_runner.py` runs specs in batches by design, and a batch whose
    two mutations redden the same test returns a confident verdict about the
    wrong mutation. The subject set is the bullets of the section where the
    revert probe is specified, derived from that section.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        cls.region = section_outside_fences(cls.text, "## Expected effects")
        cls.bullets = [normalized(bullet) for bullet in joined_bullets(cls.region)]

    def test_the_probe_specification_section_still_specifies_a_probe(self) -> None:
        specifying = [
            bullet
            for bullet in self.bullets
            if "byte-exact payload" in bullet
            and "predicted reddened test set" in bullet
        ]
        self.assertTrue(
            specifying,
            "the expected-effects section no longer specifies the revert probe, so "
            "the selection rule below has drifted away from what it selects for",
        )

    def test_batched_specs_must_target_disjoint_assertions(self) -> None:
        batching = [bullet for bullet in self.bullets if "batch" in bullet.lower()]
        self.assertTrue(
            batching,
            "nothing where probes are specified warns that two mutations in one "
            "batch can hit the same test",
        )
        joined = " ".join(batching)
        self.assertRegex(
            joined,
            r"(?i)disjoint assertions",
            "the selection rule must state disjointness",
        )
        self.assertRegex(
            joined,
            r"(?i)no two specs in the same invocation may predict the same reddened "
            r"test",
            "disjointness needs an operational reading, or it is a sentiment",
        )

    def test_an_ambiguous_attribution_is_settled_by_an_isolated_re_run(self) -> None:
        batching = " ".join(
            bullet for bullet in self.bullets if "batch" in bullet.lower()
        )
        self.assertTrue(batching)
        self.assertRegex(
            batching,
            r"(?i)re-running each mutation alone",
            "an ambiguous attribution needs a resolution that is a measurement",
        )
        self.assertRegex(
            batching,
            r"(?i)never by reasoning about which one caused it",
            "reasoning about which mutation must have caused a red is exactly the "
            "confident wrong verdict this rule exists to prevent",
        )

    def test_the_managed_probe_cli_still_batches_so_the_rule_has_a_subject(
        self,
    ) -> None:
        # A rule about batches is vacuous if one invocation can only carry one
        # spec. `--spec` being repeatable is what makes the rule live.
        source = (ROOT / "references" / "scratch_workspace.py").read_text(
            encoding="utf-8"
        )
        actions = [
            keyword.value.value
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "add_argument"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and node.args[0].value == "--spec"
            for keyword in node.keywords
            if keyword.arg == "action" and isinstance(keyword.value, ast.Constant)
        ]
        self.assertEqual(
            actions,
            ["append"],
            "the managed probe CLI no longer accepts several specs per invocation; "
            "either the batching rule lost its subject or the CLI lost a feature",
        )


@gate_scope(WHOLE_TREE_SCOPE)
class RoutingPolicyProbeContractTests(unittest.TestCase):
    """IMPL-07: every handover/routing rule has a disjoint reversible probe."""

    HANDOVER = ROOT / "handover" / "SKILL.md"
    OPERATOR = ROOT / "operator-brief" / "SKILL.md"
    CYCLE = ROOT / "review-cycle" / "SKILL.md"
    FIXTURE = ROOT / "tests" / "fixtures" / "skill-behaviour" / "routing-briefs.json"

    def defects(self, texts: dict[Path, str], fixture: dict[str, object]) -> set[str]:
        handover = texts[self.HANDOVER]
        operator = " ".join(texts[self.OPERATOR].split())
        cycle_raw = texts[self.CYCLE]
        cycle = " ".join(cycle_raw.split())
        defects: set[str] = set()
        required = {
            "precedence": "A future Review Cycle handover stays handover",
            "pre-receiving side-effect boundary": "gate run",
            "wrap-up-first preservation": "**Run `session-wrap-up` first, then this skill.**",
            "urgent exception": "**One exception: a session that has to end now**",
        }
        for invariant, required_text in required.items():
            if required_text not in handover:
                defects.add(invariant)
        if "admits no package, gate run, or lifecycle artifact" not in operator:
            defects.add("operator-brief redirect")
        if "create a package, admission, gate run, or lifecycle artifact" not in cycle:
            defects.add("review-cycle redirect")
        if (
            "references/runtime-execution.md` → `## Task-class routing policy"
            not in cycle
        ):
            defects.add("canonical policy citation")
        if "Keep model selection there" not in cycle:
            defects.add("consumer-only declaration")
        if re.search(r"(?im)^\|\s*Task class\s*\|", cycle_raw):
            defects.add("consumer-only policy")
        if "resolver" in cycle_raw:
            defects.add("local resolver")
        if "routing state" in cycle_raw:
            defects.add("routing state")
        if contains_vendor_model(cycle_raw):
            defects.add("vendor model mapping")
        rows = {
            row.get("contract"): row
            for row in fixture["briefs"]  # type: ignore[index,union-attr]
        }
        for contract in ("future-cycle-handover-en", "future-cycle-handover-pl"):
            row = rows.get(contract, {})
            if row.get("expected") != ["handover"]:
                defects.add(f"{contract} fixture")
        return defects

    def test_each_routing_invariant_has_one_byte_restored_mutation(self) -> None:
        probes = (
            (
                "text",
                self.HANDOVER,
                "A future Review Cycle handover stays handover",
                "A future Review Cycle handover may be admitted",
                "precedence",
            ),
            (
                "text",
                self.HANDOVER,
                "gate run",
                "gate-run",
                "pre-receiving side-effect boundary",
            ),
            (
                "text",
                self.HANDOVER,
                "**Run `session-wrap-up` first, then this skill.**",
                "**Run this skill first.**",
                "wrap-up-first preservation",
            ),
            (
                "text",
                self.HANDOVER,
                "**One exception: a session that has to end now**",
                "**No exception applies**",
                "urgent exception",
            ),
            (
                "text",
                self.OPERATOR,
                "it admits no package, gate run, or\nlifecycle artifact",
                "it admits no package, gate-run, or\nlifecycle artifact",
                "operator-brief redirect",
            ),
            (
                "text",
                self.CYCLE,
                "create a package, admission, gate run, or lifecycle artifact",
                "create a package, admission, gate-run, or lifecycle artifact",
                "review-cycle redirect",
            ),
            (
                "text",
                self.CYCLE,
                "references/runtime-execution.md` → `## Task-class routing policy",
                "references/runtime-execution.md` → `## Runtime notes",
                "canonical policy citation",
            ),
            (
                "text",
                self.CYCLE,
                "Keep model selection there",
                "Select models locally",
                "consumer-only declaration",
            ),
            (
                "text",
                self.CYCLE,
                "## Input",
                "| Task class | local copy |\n|---|---|\n| planning | local |\n\n## Input",
                "consumer-only policy",
            ),
            (
                "text",
                self.CYCLE,
                "## The four pipelines",
                "A local resolver selects the route.\n\n## The four pipelines",
                "local resolver",
            ),
            (
                "text",
                self.CYCLE,
                "## Termination",
                "Codex uses Luna for route selection.\n\n## Termination",
                "vendor model mapping",
            ),
            (
                "text",
                self.CYCLE,
                "## Operator gates — the loop stops and asks; it never decides",
                "Persist routing state before execution.\n\n"
                "## Operator gates — the loop stops and asks; it never decides",
                "routing state",
            ),
        )
        loci = {(kind, path, old) for kind, path, old, _, _ in probes}
        self.assertEqual(
            len(loci), len(probes), "routing probes share a mutation locus"
        )
        originals = {
            path: path.read_text(encoding="utf-8") for _, path, _, _, _ in probes
        }
        fixture = json.loads(self.FIXTURE.read_text(encoding="utf-8"))
        self.assertEqual(self.defects(originals, fixture), set())

        for _, path, old, new, invariant in probes:
            with self.subTest(invariant=invariant):
                original = originals[path]
                mutated = original.replace(old, new, 1)
                self.assertNotEqual(mutated, original)
                probed = dict(originals)
                probed[path] = mutated
                self.assertEqual(self.defects(probed, fixture), {invariant})
                self.assertIn(
                    old, path.read_text(encoding="utf-8"), "byte-restored probe"
                )

        for contract in ("future-cycle-handover-en", "future-cycle-handover-pl"):
            with self.subTest(contract=contract):
                probed_fixture = json.loads(json.dumps(fixture))
                row = next(
                    row
                    for row in probed_fixture["briefs"]
                    if row.get("contract") == contract
                )
                row["expected"] = ["review-cycle"]
                self.assertEqual(
                    self.defects(originals, probed_fixture), {f"{contract} fixture"}
                )
        self.assertEqual(
            self.defects(originals, fixture), set(), "byte-restored probes"
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class RemeasureTaskClassCitationTests(unittest.TestCase):
    """IMPL-8: the re-measure procedure's two stages resolve against the policy.

    Cross-reference resolution, the module's first recurring shape: the task-class
    names are extracted from `### Re-measuring an aged ref` itself, never listed
    here, and each is resolved against the rows `## Task-class routing policy` in
    `references/runtime-execution.md` actually carries. Deleting the citation from
    the lifecycle file or the row from the routing table reddens.
    """

    LIFECYCLE = ROOT / "references" / "review-lifecycle.md"
    RUNTIME = ROOT / "references" / "runtime-execution.md"
    POLICY_HEADING = "## Task-class routing policy"

    @staticmethod
    def remeasure_section(text: str) -> str:
        start = text.index("### Re-measuring an aged ref")
        rest = text[start:]
        return rest[: rest.index("\n## ")]

    @classmethod
    def policy_rows(cls, runtime: str) -> set[str]:
        section = runtime[runtime.index(cls.POLICY_HEADING) :]
        section = section[len(cls.POLICY_HEADING) :]
        end = re.search(r"^## ", section, re.MULTILINE)
        if end:
            section = section[: end.start()]
        rows: set[str] = set()
        for line in section.splitlines():
            if not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) < 2 or set(cells[0]) <= set("- "):
                continue
            if cells[0].lower() == "task class":
                continue
            rows.add(cells[0])
        return rows

    def cited_classes(self, section: str, rows: set[str]) -> set[str]:
        flat = normalized(section)
        return {row for row in rows if f"`{row}`" in flat}

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_remeasure_section_cites_two_resolvable_task_classes(self) -> None:
        section = self.remeasure_section(self.LIFECYCLE.read_text(encoding="utf-8"))
        rows = self.policy_rows(self.RUNTIME.read_text(encoding="utf-8"))
        self.assertIn("mechanical evidence gathering", rows)
        self.assertIn("outcome measurement", rows)
        cited = self.cited_classes(section, rows)
        unresolved = {
            name
            for name in ("mechanical evidence gathering", "outcome measurement")
            if name not in cited
        }
        self.assertEqual(
            set(),
            unresolved,
            "unresolved task class cited by the re-measure procedure: "
            f"{sorted(unresolved)}",
        )
        self.assertIn(
            self.POLICY_HEADING,
            normalized(section),
            "the re-measure section must point at the owning policy heading",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_removed_policy_row_leaves_the_citation_unresolved(self) -> None:
        runtime = self.RUNTIME.read_text(encoding="utf-8")
        section = self.remeasure_section(self.LIFECYCLE.read_text(encoding="utf-8"))
        for removed in ("mechanical evidence gathering", "outcome measurement"):
            with self.subTest(removed=removed):
                mutated = "\n".join(
                    line
                    for line in runtime.splitlines()
                    if not line.startswith(f"| {removed} ")
                )
                rows = self.policy_rows(mutated)
                self.assertNotIn(removed, rows)
                self.assertNotIn(removed, self.cited_classes(section, rows))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_lifecycle_file_does_not_answer_the_route_itself(self) -> None:
        section = self.remeasure_section(self.LIFECYCLE.read_text(encoding="utf-8"))
        flat = normalized(section)
        for leaked in ("`economy`", "`evidence-only`", "`final`", "`advisory`"):
            self.assertNotIn(
                leaked,
                flat,
                f"route vocabulary {leaked} belongs to the routing policy only",
            )
        self.assertNotRegex(section, r"(?m)^\|\s*Task class\s*\|")


@gate_scope(WHOLE_TREE_SCOPE)
class RemeasureCostBoundTests(unittest.TestCase):
    """IMPL-9: the re-measure procedure bounds its own cost.

    Truth conditions, not recitals: the deferral phrase alone is not enough —
    the sentence that makes `needs execution` a disposition *of the reading*
    must be present alongside the two unchanged verdict routes, and the
    shared-state clause must bind one pass rather than name somewhere to keep a
    result. Removing either half reddens.
    """

    LIFECYCLE = ROOT / "references" / "review-lifecycle.md"
    PERSISTED = (
        "cache",
        "registry",
        "sidecar",
        "ledger",
        "manifest",
        "event log",
        "artifact",
        "file",
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.section = RemeasureTaskClassCitationTests.remeasure_section(
            cls.LIFECYCLE.read_text(encoding="utf-8")
        )
        cls.flat = normalized(cls.section)

    def test_the_section_states_a_cheapness_condition_and_the_deferral(self) -> None:
        self.assertRegex(
            self.flat,
            r"(?i)only when .{0,20}cheap",
            "the procedure still instructs execution with no cheapness condition",
        )
        self.assertIn(
            "`needs execution`",
            self.flat,
            "an observable that is not cheap has no recorded disposition",
        )

    def test_the_deferral_is_a_reading_disposition_and_not_a_third_route(
        self,
    ) -> None:
        self.assertIn(
            "Two routes, no third.",
            self.flat,
            "the two verdict routes must survive the added cost bound",
        )
        self.assertRegex(
            self.flat,
            r"(?i)disposition of the reading,[^.]{0,60}not a third verdict route",
            "the route boundary is missing: `needs execution` reads as a third "
            "verdict rather than as a disposition of the reading",
        )

    def test_a_deferred_ref_stays_open_work_that_closed_nothing(self) -> None:
        self.assertRegex(
            self.flat,
            r"(?i)the ref stays open work",
            "a deferred ref must remain ordinary open work",
        )

    def test_the_cost_bound_does_not_restate_the_probe_batch_baseline_rule(
        self,
    ) -> None:
        """The section states a caller rule, not the other finding's contract.

        `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`
        owns baseline reuse inside one probe batch — a different layer, surface
        and consumer. IMPL-9's cost bound must not restate or implement it, so
        neither of that rule's two subject words may appear here.
        """
        for pattern, subject in (
            (r"(?i)\bbaselines?\b", "baseline"),
            (r"(?i)\bbatch(?:es)?\b", "batch"),
        ):
            self.assertNotRegex(
                self.flat,
                pattern,
                f"the cost bound names {subject!r}, restating the probe-batch "
                "baseline rule that "
                "`operator-findings-20260818-1749-probe-baseline-per-batch.md"
                "#OP-01` owns",
            )

    def test_the_shared_state_clause_binds_one_pass_and_persists_nothing(
        self,
    ) -> None:
        clause = [
            sentence
            for sentence in re.split(r"(?<=\.) ", self.flat)
            if "producer" in sentence.lower()
        ]
        self.assertTrue(
            clause,
            "nothing stops each ref, and each agent in a fan-out, from "
            "re-establishing the same expensive state",
        )
        joined = " ".join(clause)
        self.assertRegex(
            joined,
            r"(?i)bound to that pass",
            "a producer/consumer clause that outlives its pass is persisted state",
        )
        for word in self.PERSISTED:
            self.assertNotRegex(
                joined,
                rf"(?i)\b{word}s?\b",
                f"the shared-state clause names {word}, which "
                "`## Selection and cost boundary` forbids",
            )


@gate_scope(WHOLE_TREE_SCOPE)
class RemeasureExpensiveReadHowTests(unittest.TestCase):
    """IMPL-10: an expensive `Read how` is reported unread, under a named authority.

    Cross-reference resolution, the module's first recurring shape: the
    authorisation the lifecycle file names is resolved against the headings
    `references/runtime-execution.md` actually carries, and the pointer added to
    the revert-probe bullet is resolved against this file's own headings.
    """

    LIFECYCLE = ROOT / "references" / "review-lifecycle.md"
    RUNTIME = ROOT / "references" / "runtime-execution.md"

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = cls.LIFECYCLE.read_text(encoding="utf-8")
        cls.section = RemeasureTaskClassCitationTests.remeasure_section(cls.text)
        cls.flat = normalized(cls.section)

    def test_expensive_observables_are_reported_unread_by_default(self) -> None:
        self.assertRegex(
            self.flat,
            r"(?i)reported unread by default",
            "an expensive `Read how` is still inherited as an execution instruction",
        )
        for shape in ("whole suite", "UI suite", "mutation probe", "revert probe"):
            self.assertIn(
                shape,
                self.flat,
                f"{shape} is not classified by the re-measure procedure",
            )
        self.assertIn(
            "`needs execution`",
            self.flat,
            "a reported-unread observable must take IMPL-9's deferral disposition",
        )

    def test_reported_unread_and_unreadable_stay_distinguishable(self) -> None:
        self.assertRegex(
            self.flat,
            r"(?i)unlike an observable that cannot be read it is no defect",
            "policy-deferred and unreadable observables have collapsed into one "
            "disposition, and the admissibility rule reads as its opposite",
        )

    def test_the_authorisation_resolves_against_the_runtime_reference(self) -> None:
        cited = {
            match
            for match in BACKTICKED_HEADING.findall(self.section)
            if "Step" in match
        }
        self.assertTrue(
            cited,
            "no authorisation heading is cited for running an expensive observable",
        )
        headings = unfenced_headings(self.RUNTIME.read_text(encoding="utf-8"))
        unresolved = {name for name in cited if name not in headings}
        self.assertEqual(
            set(),
            unresolved,
            f"unresolved authorisation cited by the re-measure procedure: "
            f"{sorted(unresolved)}",
        )
        self.assertRegex(
            self.flat,
            r"(?i)per-turn operator opt-in",
            "the authorisation must be the existing per-turn opt-in, not a new "
            "gate, role or authority name",
        )

    def test_the_revert_probe_bullet_points_back_and_the_pointer_resolves(
        self,
    ) -> None:
        region = section_outside_fences(self.text, "## Expected effects")
        bullets = [normalized(bullet) for bullet in joined_bullets(region)]
        probe = [
            bullet
            for bullet in bullets
            if "revert the fix and confirm the test fails" in bullet
        ]
        self.assertTrue(
            probe,
            "the revert probe bullet is gone, so the pointer added here has no source",
        )
        pointer = re.search(r"bounded by `([^`]+)`", " ".join(probe))
        self.assertIsNotNone(
            pointer,
            "the sanctioned probe form and its consumption cost are not readable "
            "together",
        )
        assert pointer is not None
        titles = {
            heading.lstrip("#").strip() for heading in unfenced_headings(self.text)
        }
        self.assertIn(
            pointer.group(1),
            titles,
            "the cross-reference added to the revert-probe bullet resolves to no "
            "section of this file",
        )


@gate_scope(WHOLE_TREE_SCOPE)
class IncompletePredictionRuleTests(unittest.TestCase):
    """IMPL-57 / IV-03 — both mismatch cases are published, and once.

    Two reports committed the same night disposed of the same overshot
    prediction differently, because only half the rule was ever published: an
    imperative to report mismatches, with the amend-and-re-run half living
    inside one immutable card's DoD. The subject sets here are derived — the
    bullets of the section where the probe is specified, and every verdict
    vocabulary either delivery skill publishes — so deleting a case, or adding a
    sixth verdict word to carry the discrimination instead of the reason text,
    reddens.
    """

    SKILLS = ("start-impl", "impl-verify")
    VERDICTS = frozenset(
        {"match", "mismatch", "green-control", "refused", "restore-failed", "skipped"}
    )
    VOCABULARY = re.compile(r"(?:Verdicts|verdict vocabulary): ((?:`[^`]+`(?:, )?)+)\.")

    @classmethod
    def setUpClass(cls) -> None:
        text = (ROOT / "references" / "review-lifecycle.md").read_text(encoding="utf-8")
        cls.bullets = [
            normalized(bullet)
            for bullet in joined_bullets(
                section_outside_fences(text, "## Expected effects")
            )
        ]

    def overshoot_bullets(self) -> list[str]:
        return [
            bullet
            for bullet in self.bullets
            if "incomplete prediction" in bullet.lower()
        ]

    def unreddened_bullets(self) -> list[str]:
        return [
            bullet
            for bullet in self.bullets
            if re.search(r"did \*\*not\*\* redden", bullet)
        ]

    def test_the_overshot_prediction_is_amended_and_re_run_inside_the_card(
        self,
    ) -> None:
        bullets = self.overshoot_bullets()
        self.assertTrue(
            bullets,
            "nothing where the probe is specified says what an overshot "
            "prediction — every predicted test reddened, and more with it — is",
        )
        joined = " ".join(bullets)
        self.assertRegex(joined, r"(?i)amended and re-run")
        self.assertRegex(
            joined,
            r"(?i)`Probe results`",
        )

    def test_a_prediction_that_did_not_redden_stays_a_reported_mismatch(self) -> None:
        bullets = self.unreddened_bullets()
        self.assertTrue(
            bullets,
            "nothing where the probe is specified says that a prediction naming "
            "a test that stayed green is reported rather than amended",
        )
        joined = " ".join(bullets)
        self.assertRegex(joined, r"(?i)mismatch")
        self.assertRegex(joined, r"(?i)stays reported")

    def test_the_two_cases_are_separable_so_deleting_either_reddens_one(self) -> None:
        overshoot = set(self.overshoot_bullets())
        unreddened = set(self.unreddened_bullets())
        self.assertFalse(
            overshoot & unreddened,
            "both cases share a bullet, so deleting one deletes the other and "
            "the guard cannot say which half was lost",
        )

    def test_every_published_verdict_vocabulary_is_the_closed_runner_set(self) -> None:
        for skill in self.SKILLS:
            with self.subTest(skill=skill):
                surfaces = self.VOCABULARY.findall(normalized(skill_text(skill)))
                self.assertTrue(
                    surfaces, f"{skill}/SKILL.md publishes no verdict vocabulary"
                )
                for surface in surfaces:
                    self.assertEqual(
                        frozenset(re.findall(r"`([^`]+)`", surface)),
                        self.VERDICTS,
                        f"{skill}/SKILL.md publishes a verdict vocabulary that is "
                        "not the runner's closed set",
                    )

    def test_the_discrimination_marker_is_not_a_verdict_word(self) -> None:
        self.assertNotIn("incomplete-prediction", self.VERDICTS)
        for skill in self.SKILLS:
            with self.subTest(skill=skill):
                for surface in self.VOCABULARY.findall(normalized(skill_text(skill))):
                    self.assertNotIn("incomplete-prediction", surface)

    def test_each_delivery_skill_defers_to_the_reference_for_the_cases(self) -> None:
        for skill in self.SKILLS:
            with self.subTest(skill=skill):
                probes = normalized(
                    section_of_block(
                        template_block(
                            skill,
                            "implementation-report"
                            if skill == "start-impl"
                            else "verification-report",
                        ),
                        "## Probe results",
                    )
                )
                self.assertIn("`## Expected effects`", probes)
                self.assertNotIn("incomplete prediction", probes.lower())


@gate_scope(WHOLE_TREE_SCOPE)
class ExecutedReadingDiscriminatesTests(unittest.TestCase):
    """IMPL-28 / OP-02 — the author runs the reading before the row is committed.

    The section enumerates four inadmissible shapes, and every one of them is a
    shape a reader recognises by inspection. Nothing obliged the author to run
    the `Read how` and show it can return anything else, so two rows that
    discriminate nothing were authored, reviewed and merged, and both were
    caught a round later at outcome review — the wrong side of the commit for a
    defect of the finding itself. Judging a reading is not machine-checkable;
    executing one is, which is the half this pins.

    The subject is derived from the bullets of the section that sets the bar, so
    deleting the rule reddens rather than relocating the guard's target. The
    control is a rule on the author: the table shape is asserted unchanged at
    four cells here too, because a fifth cell would invalidate every committed
    report.
    """

    LIFECYCLE = ROOT / "references" / "review-lifecycle.md"
    HEADING = "## Expected effects"
    CELLS = ["Finding", "Observable", "Read how", "Value at emission"]

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = cls.LIFECYCLE.read_text(encoding="utf-8")
        cls.bullets = [
            normalized(bullet)
            for bullet in joined_bullets(section_outside_fences(cls.text, cls.HEADING))
        ]

    def execution_bullets(self) -> list[str]:
        return [
            bullet
            for bullet in self.bullets
            if re.search(r"(?i)discriminat", bullet)
            and re.search(r"(?i)`Read how`", bullet)
        ]

    def test_the_author_executes_the_reading_before_committing_the_row(self) -> None:
        bullets = self.execution_bullets()
        self.assertTrue(
            bullets,
            "nothing where the admissibility bar is set obliges the author to "
            "execute a `Read how` at emission and show that the reading "
            "discriminates",
        )
        joined = " ".join(bullets)
        self.assertRegex(joined, r"(?i)\*\*executes\*\*")
        self.assertRegex(joined, r"(?i)before it is committed")
        self.assertRegex(
            joined,
            r"(?i)returns a value other than the one\s+recorded",
            "the rule names no other value the reading could return, so it asks "
            "for an execution without a demonstration",
        )

    def test_a_reading_no_tree_can_move_is_named_inadmissible(self) -> None:
        joined = " ".join(self.execution_bullets())
        self.assertRegex(joined, r"(?i)inadmissible")
        self.assertRegex(
            joined,
            r"(?i)whole-graph count",
            "the rule does not tie a non-discriminating reading to the "
            "inadmissible shape it shares a failure mode with",
        )

    def test_the_existence_observable_demonstrates_with_the_revert_probe(self) -> None:
        joined = " ".join(self.execution_bullets())
        self.assertRegex(joined, r"(?i)revert probe")
        self.assertRegex(
            joined,
            r"(?i)confirm the named test fails",
            "the worked case for an existence observable does not say what the "
            "author actually runs",
        )

    def test_a_manual_reading_names_who_observed_the_other_value(self) -> None:
        joined = " ".join(self.execution_bullets())
        self.assertRegex(joined, r"(?i)manual reading")
        self.assertRegex(joined, r"(?i)who observed the other value")

    def test_the_control_adds_no_cell_to_the_four_cell_table(self) -> None:
        joined = " ".join(self.execution_bullets())
        self.assertRegex(
            joined,
            r"(?i)adds no cell",
            "the rule does not say it leaves the row shape alone, so a reader "
            "may add a fifth cell to carry the demonstration",
        )
        lines = self.text.splitlines()
        fenced = fenced_line_indices(lines)
        start = next(
            index
            for index, line in enumerate(lines)
            if line.strip() == self.HEADING and index not in fenced
        )
        end = next(
            index
            for index in range(start + 1, len(lines))
            if index not in fenced and lines[index].startswith("## ")
        )
        self.assertEqual(
            table_header_cells("\n".join(lines[start:end])),
            self.CELLS,
            "the worked table no longer carries exactly the four mandatory "
            "cells every committed report was written against",
        )


@gate_scope(WHOLE_TREE_SCOPE)
class ExecutableReadHowTests(unittest.TestCase):
    """IMPL-14 / IV-16 — a `Read how` must be provably runnable, not only falsifiable.

    Mixed subjects: most of this class's parser unit tests exercise `read_how_command`
    / `read_how_defect` against synthetic strings (`whole-tree`, the class default);
    the prose obligation reads the live `references/review-lifecycle.md`
    (`staged-artifact`); and the one-document check reads the staged `docs/`
    document, else the newest committed one (`corpus-sweep`, operator decisions D2-A
    and D3-A) — each overrides the class default on its own method.

    `IMPL-28` obliged an author to show the reading *discriminates*; it never
    obliged the reading to run. A report the same round committed carries
    `load_fixture('context-budget.json")')` — one stray quote inside the
    filename — so the cell raises `FileNotFoundError` instead of producing the
    observable, and the report is immutable, so the row can never be repaired in
    place. One second of execution would have caught it.

    Two halves, because they catch different things. The prose half is the
    obligation on the author, derived from the same bullet `IMPL-28` landed in so
    deleting it reddens rather than relocating this guard's target; it is what
    catches a cell that parses and still cannot run, which the byte sequence
    above does. The mechanical half is this module's own reader: the subclass a
    checker *can* settle without executing anything — whether the quoting and the
    brackets parse at all.

    Classification comes first and fails toward *manual*, because
    `## Expected effects` admits a named manual observation and prose is full of
    apostrophes a shell parser would call an unbalanced quote. The reader
    resolves no path and runs nothing: the obligation is on the author's
    execution, and a reading whose subject the fix has not created yet is
    admissible.
    """

    LIFECYCLE = ROOT / "references" / "review-lifecycle.md"
    HEADING = "## Expected effects"

    # The corrected reader `IV-16` recorded, and the committed cell it supersedes,
    # derived from it by the single substitution that is the whole defect.
    CORRECTED = (
        "`python3 -c \"import sys;sys.path.insert(0,'.');"
        "from tests.test_skill_behaviour import load_fixture;"
        "print(load_fixture('families.json')['families'])\"`"
    )
    STRAY_QUOTE = CORRECTED.replace(
        "load_fixture('families.json')",
        "load_fixture('families.json\")')",
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.bullets = [
            normalized(bullet)
            for bullet in joined_bullets(
                section_outside_fences(
                    cls.LIFECYCLE.read_text(encoding="utf-8"), cls.HEADING
                )
            )
        ]

    def execution_bullet(self) -> str:
        return " ".join(
            bullet
            for bullet in self.bullets
            if re.search(r"(?i)\*\*executes\*\*", bullet)
            and re.search(r"(?i)`Read how`", bullet)
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_reading_must_run_at_all_before_the_row_is_committed(self) -> None:
        bullet = self.execution_bullet()
        self.assertTrue(
            bullet,
            "nothing where the admissibility bar is set obliges the author to "
            "execute the `Read how` before the row is committed",
        )
        self.assertRegex(
            bullet,
            r"(?i)\*\*runs at all\*\*",
            "the rule still asks only that the reading discriminate, so a cell "
            "that cannot run is admissible as long as it looks falsifiable",
        )
        self.assertRegex(
            bullet,
            r"(?i)\*\*verbatim\*\*",
            "the rule does not say the author runs the cell's own bytes, so a "
            "cleaned-up retyping satisfies it and the committed cell stays unrun",
        )
        self.assertRegex(
            bullet,
            r"(?i)raises instead of returning",
            "the rule names no failure the runs-at-all half actually catches",
        )
        self.assertRegex(
            bullet,
            r"(?i)immutable",
            "the rule does not say why catching this before the commit is the "
            "only chance there is",
        )

    def test_the_reader_refuses_the_stray_quote_inside_the_filename(self) -> None:
        command = read_how_command(self.STRAY_QUOTE)
        self.assertIsNotNone(command, "the defective cell was not read as a command")
        assert command is not None
        defect = read_how_defect(command)
        self.assertIsNotNone(
            defect, "the stray quote inside the filename was not refused"
        )
        assert defect is not None
        self.assertIn(
            "quote",
            defect,
            f"the refusal does not name the unbalanced quote: {defect}",
        )

    def test_the_reader_admits_the_corrected_reading(self) -> None:
        command = read_how_command(self.CORRECTED)
        self.assertIsNotNone(command, "the corrected cell was not read as a command")
        assert command is not None
        self.assertIsNone(read_how_defect(command))
        self.assertNotEqual(
            self.CORRECTED,
            self.STRAY_QUOTE,
            "the two fixtures are the same string, so the refusal above "
            "discriminates nothing",
        )

    def test_a_named_manual_observation_is_admitted_unchanged(self) -> None:
        manual = (
            "the operator's own reading of the repository's Pages settings page, "
            "recorded by name"
        )
        self.assertIsNone(
            read_how_command(manual),
            "a named manual observation was read as a command, so an apostrophe "
            "in ordinary prose is about to be refused as an unbalanced quote",
        )

    def test_a_command_whose_subject_does_not_exist_yet_is_admitted(self) -> None:
        cell = "`grep -c 'no-such-token' tests/test_not_written_yet.py`"
        command = read_how_command(cell)
        self.assertIsNotNone(command)
        assert command is not None
        self.assertIsNone(
            read_how_defect(command),
            "the reader resolved the subject instead of parsing the command, so "
            "a reading of work this round has not landed yet is refused",
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_committed_command_shaped_reading_parses(self) -> None:
        # One document per gate (operator decisions D2-A and D3-A): the staged
        # `docs/` document, else the newest committed one by its own minute stamp.
        # An older report is immutable history and is never this check's subject,
        # so the recorded per-report census of pre-existing defects is gone with it.
        records = tracked_records("docs")
        if records is None:
            self.skipTest("no Git work tree: the committed corpus cannot be derived")
        subjects = gate_document_subjects(
            [
                (record, record)
                for record in records
                if record.endswith(".md") and not is_pinned_fixture_document(record)
            ],
            role="docs/ Markdown document",
            staged=staged_subject_paths(),
        )
        defects = [
            f"{record}:{line}: {defect}"
            for record, _ in subjects
            for line, cell in read_how_cells(
                (ROOT / record).read_text(encoding="utf-8")
            )
            if (command := read_how_command(cell)) is not None
            and (defect := read_how_defect(command)) is not None
        ]
        self.assertEqual(
            defects,
            [],
            "the newest (or staged) document carries a `Read how` command that "
            "cannot run",
        )


@gate_scope(WHOLE_TREE_SCOPE)
class ReportedArtifactObligationTests(unittest.TestCase):
    """IMPL-55 / IV-03 — a guide step naming a required report artifact is reportable.

    `IV-03` measured the whole failure mode: a card's `What to do` step ordered an
    enumeration table into the implementation report, the report carried neither the
    table nor a deviation for it, and the card was still recorded `implemented` with
    every DoD met. The only thing that noticed was a verifier who happened to re-read
    the guide's prose, which is not a mechanism.

    This is the module's cross-reference resolution shape (see the docstring): the
    obligation is extracted from `start-impl/SKILL.md`'s own implementation-report
    template, and every report section it names is resolved against that template's
    real headings, so deleting the sentence and renaming the section each redden.
    """

    OBLIGATION = re.compile(
        r"(?i)\bguide `What to do` step naming an artifact this report must carry "
        r"is reportable\b"
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.report = template_block("start-impl", "implementation-report")
        cls.headings = block_headings(cls.report)
        cls.sentences = [
            sentence
            for sentence in re.split(r"(?<=[.!?])\s+", normalized(cls.report))
            if sentence
        ]

    def obligation(self) -> str:
        carrying = [
            sentence for sentence in self.sentences if self.OBLIGATION.search(sentence)
        ]
        self.assertEqual(
            len(carrying),
            1,
            "the implementation-report template must state the reported-artifact "
            f"obligation exactly once, found {carrying!r}",
        )
        return carrying[0]

    def test_the_template_carries_the_obligation(self) -> None:
        self.assertTrue(self.obligation())

    def test_the_obligation_names_both_discharges(self) -> None:
        sentence = self.obligation()
        self.assertRegex(
            sentence,
            r"(?i)either that artifact is in the report, or one `[^`]+` entry names "
            r"the card and the step",
            "the obligation must name presence and a recorded deviation as its two "
            "discharges, and say what that deviation entry has to name",
        )

    def test_the_section_the_obligation_names_resolves_in_the_template(self) -> None:
        referenced = set(BACKTICKED_HEADING.findall(self.obligation()))
        self.assertTrue(
            referenced,
            "the obligation names no report section, so its omission has no "
            "documented destination",
        )
        self.assertFalse(
            referenced - self.headings,
            f"the obligation points at {sorted(referenced - self.headings)}, which "
            "the implementation-report template does not document",
        )

    def test_an_unreported_artifact_blocks_the_implemented_outcome(self) -> None:
        following = self.sentences[self.sentences.index(self.obligation()) + 1 :]
        self.assertTrue(
            any(
                re.search(
                    r"(?i)neither present nor deviated may not be recorded "
                    r"`implemented`",
                    sentence,
                )
                for sentence in following
            ),
            "nothing stops such a card being recorded `implemented`, which is the "
            "exact state IV-03 measured",
        )


@gate_scope(WHOLE_TREE_SCOPE)
class ProbeCoverageObligationTests(unittest.TestCase):
    """IMPL-56 / IV-03 — DoD-named probes owe a row, and the DoD figure has a ceiling.

    `IV-03` counted the gap: a guide's DoD bullets named eleven revert probes, the
    implementation report recorded five rows, and the three cards whose probes were
    specified nowhere were still recorded at full DoD. The Card-walk table already
    binds one row per attempted bullet; `## Probe results` bound only its columns and
    verdicts, and the `## Card results` DoD figure was related to nothing at all.

    Both sentences are read out of `start-impl/SKILL.md`'s own implementation-report
    template and every report section they name is resolved against that template's
    real headings, so deleting either sentence and renaming either section redden.
    """

    PROBE_RULE = re.compile(
        r"(?i)\bEach probe-naming DoD bullet owns one `[^`]+` row or a stated "
        r"no-probe reason\b"
    )
    CEILING_RULE = re.compile(
        r"(?i)\bA `[^`]+` DoD figure may not exceed the bullets evidenced\b"
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.report = template_block("start-impl", "implementation-report")
        cls.headings = block_headings(cls.report)
        cls.sentences = [
            sentence
            for sentence in re.split(r"(?<=[.!?])\s+", normalized(cls.report))
            if sentence
        ]

    def rule(self, pattern: re.Pattern[str], label: str) -> str:
        carrying = [sentence for sentence in self.sentences if pattern.search(sentence)]
        self.assertEqual(
            len(carrying),
            1,
            f"the implementation-report template must state the {label} exactly "
            f"once, found {carrying!r}",
        )
        return carrying[0]

    def probe_rule(self) -> str:
        return self.rule(self.PROBE_RULE, "per-DoD-probe row rule")

    def ceiling_rule(self) -> str:
        return self.rule(self.CEILING_RULE, "DoD-count ceiling")

    def test_the_template_states_the_per_dod_probe_row_rule(self) -> None:
        self.assertTrue(self.probe_rule())

    def test_the_template_states_the_dod_count_ceiling(self) -> None:
        self.assertTrue(self.ceiling_rule())

    def test_each_rule_names_a_section_the_template_documents(self) -> None:
        for label, sentence in (
            ("per-DoD-probe row rule", self.probe_rule()),
            ("DoD-count ceiling", self.ceiling_rule()),
        ):
            with self.subTest(rule=label):
                referenced = set(BACKTICKED_HEADING.findall(sentence))
                self.assertTrue(
                    referenced,
                    f"the {label} names no report section, so it applies to nothing "
                    "a reader can find",
                )
                self.assertFalse(
                    referenced - self.headings,
                    f"the {label} points at {sorted(referenced - self.headings)}, "
                    "which the implementation-report template does not document",
                )

    def test_the_row_rule_applies_to_the_probe_table_and_the_ceiling_to_card_results(
        self,
    ) -> None:
        self.assertIn("## Probe results", BACKTICKED_HEADING.findall(self.probe_rule()))
        self.assertIn(
            "## Card results", BACKTICKED_HEADING.findall(self.ceiling_rule())
        )

    def test_a_missing_row_is_named_a_skipped_probe(self) -> None:
        self.assertRegex(
            self.probe_rule(),
            r"(?i)a missing row is a skipped probe",
            "without this the rule states an obligation with no consequence, which is "
            "the state IV-03 measured",
        )


@gate_scope(WHOLE_TREE_SCOPE)
class InstallationObligationTests(unittest.TestCase):
    """IMPL-59 / IV-02 — installation is part of the final check and of its report.

    `IV-02` measured a round that shipped seven tracked skills invocable in neither
    agent: `./install.sh` was never run, and nothing in the delivery path asked. The
    tool itself was never the defect — `tests/test_install_contract.py` proves it links
    every skill under a throwaway `$HOME`. What was missing was the obligation to run it
    in a round that changes the skill set, and an evidence line a verifier could read.

    This is the module's cross-reference resolution shape (see the docstring): the
    obligation is read out of `start-impl/SKILL.md`'s own `### Final check`, and the
    `## Summary` field it names is resolved against the implementation-report template's
    real field labels — so deleting the sentence, dropping the field, or renaming either
    half of the pair reddens. The counts are per-machine state no committed artifact
    records, which is exactly why the sentence has to name where they get recorded.
    """

    HEADING = "### Final check"
    OBLIGATION = re.compile(r"(?i)`\./install\.sh`")
    FIELD_LABEL = re.compile(r"^- \*\*(?P<label>[^*:]+):\*\*", re.MULTILINE)
    BACKTICKED = re.compile(r"`([^`]+)`")

    @classmethod
    def setUpClass(cls) -> None:
        cls.final_check = section_outside_fences(skill_text("start-impl"), cls.HEADING)
        cls.report = template_block("start-impl", "implementation-report")
        cls.sentences = [
            sentence
            for sentence in re.split(r"(?<=[.!?])\s+", normalized(cls.final_check))
            if sentence
        ]

    def summary_field_labels(self) -> set[str]:
        """Every `- **Label:**` the implementation-report template's `## Summary` has."""
        lines = self.report.splitlines()
        starts = [
            index for index, line in enumerate(lines) if line.strip() == "## Summary"
        ]
        self.assertEqual(
            len(starts),
            1,
            "the implementation-report template no longer carries exactly one "
            "`## Summary` section for the obligation to point at",
        )
        end = next(
            (
                index
                for index in range(starts[0] + 1, len(lines))
                if lines[index].startswith("## ")
            ),
            len(lines),
        )
        section = "\n".join(lines[starts[0] : end])
        return {
            match.group("label").strip() for match in self.FIELD_LABEL.finditer(section)
        }

    def obligation(self) -> str:
        carrying = [
            sentence for sentence in self.sentences if self.OBLIGATION.search(sentence)
        ]
        self.assertEqual(
            len(carrying),
            1,
            "the final check must state the installation obligation exactly once, "
            f"found {carrying!r}",
        )
        return carrying[0]

    def test_the_final_check_carries_the_obligation(self) -> None:
        self.assertTrue(self.obligation())

    def test_the_obligation_keys_on_a_changed_skill_directory_set(self) -> None:
        self.assertRegex(
            self.obligation(),
            r"(?i)`\*/SKILL\.md`",
            "the obligation does not say which rounds owe it, so a round that "
            "renamed a skill directory without moving the count reads as exempt",
        )

    def test_the_obligation_names_the_tracked_versus_installed_counts(self) -> None:
        sentence = self.obligation()
        self.assertRegex(
            sentence,
            r"(?i)tracked",
            "the obligation records no tracked count, so nothing is comparable",
        )
        self.assertRegex(
            sentence,
            r"(?i)each agent's installed count",
            "the obligation does not name the per-agent installed count, which is "
            "the half `IV-02` measured as divergent",
        )

    def test_the_field_the_obligation_names_resolves_in_the_template(self) -> None:
        referenced = set(self.BACKTICKED.findall(self.obligation()))
        labels = self.summary_field_labels()
        self.assertTrue(
            referenced & labels,
            f"the obligation names {sorted(referenced)}, none of which is a "
            f"`## Summary` field of the implementation-report template ({sorted(labels)}); "
            "the counts then have no documented destination",
        )

    def test_the_summary_field_documents_its_not_applicable_form(self) -> None:
        labels = self.summary_field_labels()
        named = set(self.BACKTICKED.findall(self.obligation())) & labels
        self.assertTrue(named, "the obligation resolves to no `## Summary` field")
        field = sorted(named)[0]
        line = next(
            (
                candidate
                for candidate in self.report.splitlines()
                if candidate.startswith(f"- **{field}:**")
            ),
            None,
        )
        self.assertIsNotNone(line, f"`{field}` has no field line to read")
        assert line is not None
        self.assertIn(
            "not applicable",
            line,
            "the field carries no `not applicable` form, so a round that changed no "
            "skill directory has nothing valid to write",
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class WaveEvidenceDurabilityTests(unittest.TestCase):
    """OP-01 of `docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md`.

    The workstream report carries the only per-card evidence that exists, and the
    round measured for that finding kept every byte of it under a host-swept
    temporary tree: `start-impl/SKILL.md` defined the format and no rule persisted
    it, so one sweep between the last wave and the implementation report turned
    assembly into reverse engineering. The rule below is what closes that, and the
    falsification test keeps this class from passing vacuously: deleting the
    paragraph must redden every assertion that reads it.
    """

    HEADING = "### Workstream report format (returned by each agent)"

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = skill_text("start-impl")

    @classmethod
    def rule(cls, text: str) -> str:
        """The one paragraph of the section that states the durability rule."""
        section = section_outside_fences(text, cls.HEADING)
        lines = section.splitlines()
        fenced = fenced_line_indices(lines)
        paragraphs: list[str] = []
        current: list[str] = []
        for index, line in enumerate(lines):
            if index in fenced or not line.strip():
                if current:
                    paragraphs.append(" ".join(current))
                    current = []
                continue
            current.append(line.strip())
        if current:
            paragraphs.append(" ".join(current))
        carrying = [
            paragraph
            for paragraph in paragraphs
            if re.search(r"(?i)durable", paragraph)
        ]
        if len(carrying) != 1:
            raise AssertionError(
                "the workstream report format section must state the durability "
                f"rule exactly once, found {len(carrying)}"
            )
        return carrying[0]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_requires_a_durable_location_at_wave_integration(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)durable location",
            "the rule names no durable destination for the returned reports",
        )
        self.assertRegex(
            rule,
            r"(?i)integrat",
            "the rule does not bind preservation to wave integration, so it can "
            "be deferred past the sweep it exists to survive",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_defines_durable_by_what_it_survives(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)sweep",
            "`durable` is undefined against a temporary-directory sweep, which is "
            "the loss OP-01 measured",
        )
        self.assertRegex(
            rule,
            r"(?i)(?:end of this session|session end)",
            "`durable` is undefined against the session ending, so evidence held "
            "only in orchestrator context would satisfy the words",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_is_a_precondition_of_the_implementation_report(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)precondition",
            "the rule is not stated as a precondition, so it reads as advice",
        )
        self.assertRegex(
            rule,
            r"(?i)implementation report",
            "the rule does not name the artifact whose assembly depends on it",
        )
        self.assertRegex(
            rule,
            r"(?i)never from session memory|not from session memory",
            "the rule does not forbid assembling the report from session memory, "
            "which is exactly the reverse engineering OP-01 measured",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_cheap_variant_is_named_sufficient(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)sufficient",
            "the cheap copy is not named sufficient, so a rule that only reads as "
            "demanding a per-wave commit gets skipped under time pressure",
        )
        self.assertRegex(
            rule,
            r"4 seconds",
            "the rule cites no measured cost for the cheap variant",
        )
        self.assertRegex(
            rule,
            r"(?i)commit",
            "the rule does not say what committing per wave buys on top",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_mandates_the_property_and_not_a_path(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)no path is mandated|not mandate",
            "the rule does not say the property rather than a path is required",
        )
        self.assertNotRegex(
            rule,
            r"docs/",
            "the rule names a repository path, which turns a durability property "
            "into one prescribed destination",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_deleting_the_rule_reddens_this_class(self) -> None:
        """Falsification: without the paragraph, every reader above fails."""
        without = "\n".join(
            line
            for line in self.text.splitlines()
            if not re.search(r"(?i)durable", line)
        )
        with self.assertRaises(AssertionError):
            self.rule(without)


LIFECYCLE = ROOT / "references" / "review-lifecycle.md"

# A DoD bullet only makes the "stays open" claim when it names a ref *and* says the
# ref survives the card. Both halves are required: a bullet that merely cites a ref
# as context asserts nothing about the open set, and a bullet saying "stays open"
# with no ref names nothing a reader could check.
DOD_REF = re.compile(r"`?(docs/[A-Za-z0-9._/-]+\.md#[A-Za-z0-9-]+)`?")
STAYS_OPEN = re.compile(
    r"(?i)still (?:listed|open|appears)|stays open|remains open|is still (?:in|listed)"
)


def open_set_dod_defects(dod: str, open_refs: set[str]) -> list[str]:
    """IV-32: refuse a DoD bullet that requires a ref already closed at the base.

    `merged-review-v5-impl-guide-20260901-1818.md#IMPL-9` bullet 4 required
    `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`
    to still be listed by `finding_guard.py open` after the card, but the
    `…-1244` round's `IMPL-1` had already closed that ref `verified` before this
    guide's base commit. The condition was false for the whole round, so no
    reading of it could have been evidence of anything. `open_refs` is the open
    set derived **at the guide's base commit**, which is the only moment at which
    the claim is about the plan rather than about whatever the card just did.
    """
    defects = []
    for bullet in joined_bullets(dod):
        line = normalized(bullet)
        if not STAYS_OPEN.search(line):
            continue
        defects.extend(
            f"DoD bullet requires {ref} to stay open, but it is already closed in "
            "the open set derived at the guide's base commit; the condition is "
            "unsatisfiable for the whole round"
            for ref in DOD_REF.findall(line)
            if ref not in open_refs
        )
    return defects


@gate_scope(WHOLE_TREE_SCOPE)
class OpenSetDoDBulletTests(unittest.TestCase):
    """IV-32 — the base-commit check for a DoD bullet that asserts a ref stays open.

    Mixed subjects: three tests are pure unit tests of `open_set_dod_defects` against
    synthetic DoD text, and one is a mutation control on the live text (all four
    `whole-tree`, the class default); the remaining test reads the live
    `references/review-lifecycle.md` for its own current wording and overrides the
    default with `staged-artifact`.
    """

    OPEN_REF = "docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-01"
    CLOSED_REF = (
        "docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01"
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.lifecycle = normalized(LIFECYCLE.read_text(encoding="utf-8"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_lifecycle_states_the_base_commit_check(self) -> None:
        self.assertIn(
            "A DoD bullet asserting that a ref **stays open** is checked against the "
            "open set derived at the guide's own base commit",
            self.lifecycle,
        )
        self.assertIn(
            "`impl-guide` must not emit one",
            self.lifecycle,
            "the rule states the check but not the obligation it puts on the planner",
        )
        self.assertIn(
            "asserting that a ref **closes** is unaffected",
            self.lifecycle,
            "the rule must scope itself to the stays-open shape",
        )

    def test_a_bullet_naming_an_already_closed_ref_is_refused_by_name(self) -> None:
        dod = (
            f"- [ ] `{self.CLOSED_REF}` is still listed by "
            "`python3 references/finding_guard.py open --root .` after this card.\n"
        )
        (defect,) = open_set_dod_defects(dod, {self.OPEN_REF})
        self.assertIn(self.CLOSED_REF, defect)

    def test_a_bullet_naming_a_ref_open_at_the_base_is_admitted(self) -> None:
        dod = f"- [ ] `{self.OPEN_REF}` stays open after this card.\n"
        self.assertEqual(open_set_dod_defects(dod, {self.OPEN_REF}), [])

    def test_the_closes_shape_and_a_bare_citation_assert_nothing(self) -> None:
        for dod in (
            f"- [ ] `{self.CLOSED_REF}` is closed `verified` by this card.\n",
            f"- [ ] The card cites `{self.CLOSED_REF}` as its source.\n",
        ):
            with self.subTest(dod=dod):
                self.assertEqual(open_set_dod_defects(dod, {self.OPEN_REF}), [])

    def test_deleting_the_rule_from_the_lifecycle_reddens_this_class(self) -> None:
        without = normalized(
            "\n".join(
                line
                for line in LIFECYCLE.read_text(encoding="utf-8").splitlines()
                if "stays open" not in line
            )
        )
        self.assertNotIn(
            "A DoD bullet asserting that a ref **stays open** is checked against the "
            "open set derived at the guide's own base commit",
            without,
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class ProxyReadingDeclaresItselfTests(unittest.TestCase):
    """IMPL-2 / OP-02 — a proxy reading declares itself and names what it must not match.

    Mixed subjects, evenly split: six tests read the rule's own live prose out of
    `references/review-lifecycle.md` (`staged-artifact`, the class default); the
    other six exercise `proxy_reading_defects` against synthetic tables or, for the
    falsification test, a mutated copy of the live text held only in memory — a
    check on the reader's own honesty rather than on the artifact's current
    content — and each overrides the default with `whole-tree`.

    `## Expected effects` already asks an author to execute the `Read how` and show
    it discriminates. Neither obligation notices a reading that reaches its
    observable through a substring, a regex or an ordinal occurrence: the command
    runs, returns a plausible number, and keeps returning one after ordinary sibling
    work has moved what it matches. Four were measured in a single round — a
    classifier keyed on one word that a memoisation moved 17 tests across, a recipe
    that replaced the first occurrence rather than the block it meant, and two
    controls that counted a mention of a symbol as an instruction to use it — and
    three of the four were invalidated by a sibling card of the finding's own guide.
    Each cost a later repair agent a full round.

    Two halves, as the class above it. The prose half is the obligation on the
    author, derived from the bullets of the section that sets the bar, so deleting
    the rule reddens rather than relocating this guard's target. The mechanical half
    is a reader for the half a checker can settle: whether a row whose command *is*
    a proxy carries the declaration and the executed negative control.

    Scope, deliberately: the reader is never pointed at the committed report corpus.
    The rule is prospective and reaches no row committed before it landed, so every
    tracked report is out of subject by construction, and a per-report census of
    pre-existing defects would only record a pre-rule number that this round's own
    artifacts then move. Its live subject is the shipped
    `references/review-lifecycle.md` — the file that carries the rule — beside
    synthetic rows in both dispositions.
    """

    LIFECYCLE = ROOT / "references" / "review-lifecycle.md"
    HEADING = "## Expected effects"

    # One synthetic table in three dispositions. The structural row is the negative
    # control for the reader itself: it is a command, it is in the same table, and it
    # must never be named — a reader that flagged it would be refusing exactly the
    # rows the rule exempts.
    STRUCTURAL_ROW = (
        "| `docs/audits/review.md#CR-02` | mandatory invocation bytes | "
        "`python3 tools/skill_payload_budget.py` | 39,579 B |"
    )
    PROXY_COMMAND = (
        '`python3 -c "import re,pathlib;'
        "print(len(re.findall(r'launch', pathlib.Path('a/SKILL.md').read_text())))\"`"
    )
    DECLARED = (
        " — proxy: occurrences of `launch` in the file's text; negative control: "
        "`session-learnings/SKILL.md`, which only reads launch evidence and must not "
        "match → 0"
    )

    def table(self, read_how: str) -> str:
        return "\n".join(
            [
                self.HEADING,
                "| Finding | Observable | Read how | Value at emission |",
                "|---|---|---|---|",
                f"| `docs/audits/review.md#CR-01` | files instructing a launch | "
                f"{read_how} | 3 |",
                self.STRUCTURAL_ROW,
                "",
            ]
        )

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = cls.LIFECYCLE.read_text(encoding="utf-8")

    def rule(self, text: str) -> str:
        bullets = [
            normalized(bullet)
            for bullet in joined_bullets(section_outside_fences(text, self.HEADING))
            if re.search(r"(?i)negative control", bullet)
        ]
        self.assertEqual(
            len(bullets),
            1,
            "the admissibility bar carries no single bullet obliging a proxy "
            "reading to declare itself and name a negative control",
        )
        return bullets[0]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_names_the_proxy_shapes_and_the_negative_control(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)\*\*substring\*\*, regex, first-occurrence or\s+ordinal proxy",
            "the rule does not name the reading shapes it applies to, so an "
            "ordinal reading escapes it by not being called a substring",
        )
        self.assertRegex(
            rule,
            r"(?i)\*\*declares\*\*",
            "the rule does not ask the reading to declare that it is a proxy",
        )
        self.assertRegex(
            rule,
            r"(?i)named input the reading must not match",
            "the negative control is not defined as an input the reading must "
            "not match, so a second positive example would satisfy the words",
        )
        self.assertRegex(
            rule,
            r"(?i)executed at emission with its result",
            "the control may be named without ever being run, which is the "
            "unfalsifiable half of the defect this rule exists to end",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_leaves_the_row_at_four_cells(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)keeps its four cells",
            "the rule does not say where the declaration rides, so a reader may "
            "add a fifth cell and invalidate every committed report",
        )
        lines = self.text.splitlines()
        fenced = fenced_line_indices(lines)
        start = next(
            index
            for index, line in enumerate(lines)
            if line.strip() == self.HEADING and index not in fenced
        )
        end = next(
            index
            for index in range(start + 1, len(lines))
            if index not in fenced and lines[index].startswith("## ")
        )
        self.assertEqual(
            table_header_cells("\n".join(lines[start:end])),
            ["Finding", "Observable", "Read how", "Value at emission"],
            "the worked table no longer carries exactly the four mandatory cells",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_exact_structural_reading_is_exempt_by_name(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)structural reading[^.]{0,120}is exempt from both",
            "the rule does not exempt an exact structural reading, so it will "
            "start refusing rows that were never at risk",
        )
        self.assertRegex(
            rule,
            r"(?i)parsing a table",
            "the exemption names no worked shape a reader can recognise",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_matched_negative_control_is_a_defect_at_emission(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(rule, r"(?i)defect of the row at emission, not a warning")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_reaches_no_row_committed_before_it_landed(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)reaches no row committed before it landed",
            "the rule states no boundary, so it applies to an immutable corpus "
            "nobody can edit",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_deleting_the_rule_reddens_this_class(self) -> None:
        """Falsification: without the two labels, every reader above fails."""
        without = "\n".join(
            line
            for line in self.text.splitlines()
            if not re.search(r"(?i)negative control", line)
        )
        with self.assertRaises(AssertionError):
            self.rule(without)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_undeclared_substring_row_is_the_only_defect_named(self) -> None:
        table = self.table(self.PROXY_COMMAND)
        self.assertEqual(
            len(expected_effect_rows(table)),
            2,
            "the synthetic table lost a row, so `exactly one defect` no longer "
            "says the structural row was spared",
        )
        (defect,) = proxy_reading_defects(table)
        self.assertTrue(
            defect.startswith("`docs/audits/review.md#CR-01`"),
            f"the defect does not name the row it belongs to: {defect}",
        )
        self.assertIn("re.findall", defect, f"the defect names no proxy: {defect}")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_php_one_liner_calling_preg_is_a_proxy_reading(self) -> None:
        """A `php -r` regex reading was classified manual and passed every gate."""
        preg = (
            '`php -r \'echo preg_match_all("/^interface /m", '
            'file_get_contents("src/A.php"));\'`'
        )
        (defect,) = proxy_reading_defects(self.table(preg))
        self.assertIn("preg_", defect)
        self.assertEqual(proxy_reading_defects(self.table(preg + self.DECLARED)), [])
        tokens = (
            "`php -r 'echo count(token_get_all(file_get_contents(\"src/A.php\")));'`"
        )
        self.assertEqual(proxy_reading_defects(self.table(tokens)), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_declared_row_with_an_executed_control_yields_no_defect(self) -> None:
        self.assertEqual(
            proxy_reading_defects(self.table(self.PROXY_COMMAND + self.DECLARED)), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_named_control_with_no_executed_result_is_still_a_defect(self) -> None:
        truncated = self.DECLARED.split(" → ")[0]
        (defect,) = proxy_reading_defects(self.table(self.PROXY_COMMAND + truncated))
        self.assertIn("records no result", defect)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_reader_reads_the_parsed_command_and_not_the_cell_text(self) -> None:
        """The reader's own negative control: it must not be the defect it forbids.

        Both rows below carry the word `grep` where a text search would find it,
        and neither reading is a proxy: one names a suite, the other passes the
        word as data. A reader keyed on the cell's text would flag both.
        """
        for read_how in (
            "`python3 -m unittest tests.test_grep_contract`",
            "`python3 tools/gate_depth.py --module grep`",
        ):
            with self.subTest(read_how=read_how):
                self.assertEqual(proxy_reading_defects(self.table(read_how)), [])

    # `OP-12`: each supported shape of leading assignment, `{}` being the program.
    ASSIGNMENT_SHAPES = (
        "LC_ALL=C {}",
        'LC_ALL=C PATH="/opt/x bin:$PATH" {}',
        'NOTE="a quoted value" {}',
        "LC_ALL=C && {}",
        "d=$(mktemp -d) && {}",
        'd=$(dirname "$(pwd)") && LC_ALL=C {}',
    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_program_of_a_reading_ignores_leading_assignments(self) -> None:
        programs = (
            "grep -c x f",
            'python3 -c "import re;print(re.findall(chr(120), str(1)))"',
            "python3 -m unittest tests.test_x",
            'php -r \'echo preg_match("/x/", "x");\'',
            "git log -Sfoo",
        )
        for shape in self.ASSIGNMENT_SHAPES:
            for bare in programs:
                prefixed = shape.format(bare)
                with self.subTest(prefixed=prefixed):
                    self.assertEqual(read_how_command(f"`{prefixed}`"), prefixed)
                    self.assertEqual(
                        proxy_reading_reasons(prefixed), proxy_reading_reasons(bare)
                    )
                    self.assertEqual(
                        _dash_c_payload(shlex.split(prefixed)),
                        _dash_c_payload(shlex.split(bare)),
                    )
            with self.subTest(prose=shape):
                prose = shape.format("is shown on the settings page")
                self.assertIsNone(read_how_command(f"`{prose}`"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_assignment_without_a_known_program_stays_manual(self) -> None:
        for command in (
            "LC_ALL=C",
            "LC_ALL=C &&",
            "d=$(mktemp -d)",
            "d=$(mktemp -d && grep x f",
            "LC_ALL=C grep 'x f",
            "LC_ALL=C printf x",
            "d=$(mktemp -d) && cp a b && grep x f",
            "d=out && mkdir out && grep x f",
            "LC_ALL=C .venv/bin/python -c 1",
            "env LC_ALL=C grep x f",
            "export LC_ALL=C && grep x f",
        ):
            with self.subTest(command=command):
                self.assertIsNone(read_how_command(f"`{command}`"))
                self.assertEqual(proxy_reading_reasons(command), [])
        # Only the first program is read; a later command of the chain is not.
        self.assertEqual(
            proxy_reading_reasons("LC_ALL=C python3 -m unittest t && grep x f"), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_row_behind_an_assignment_owes_the_same_declaration(self) -> None:
        command = 'LC_ALL=C PATH="/opt/x bin:$PATH" grep -c x f'
        self.assertEqual(read_how_command(f"`{command}`"), command)
        (reason,) = proxy_reading_reasons(command)
        self.assertEqual(reason.split()[0], "`grep`")
        (defect,) = proxy_reading_defects(self.table(f"`{command}`"))
        self.assertEqual(defect.split(":")[0], "`docs/audits/review.md#CR-01`")
        for read_how in (
            f"`{command}`" + self.DECLARED,
            "`LC_ALL=C python3 -m unittest tests.test_x`",
            "X=1 is shown by grep on the settings page",
        ):
            with self.subTest(read_how=read_how):
                self.assertEqual(proxy_reading_defects(self.table(read_how)), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_check_refuses_a_new_prefixed_proxy_and_admits_it_once_committed(
        self,
    ) -> None:
        path = "docs/audits/review.md"
        report = "\n".join(
            (
                "# Review",
                "",
                "## Findings",
                "| ID | Severity | Problem |",
                "|---|---|---|",
                "| CR-01 | medium | first |",
                "",
                self.HEADING,
                "| Finding | Observable | Read how | Value at emission |",
                "|---|---|---|---|",
                f"| `{path}#CR-01` | x | `LC_ALL=C grep -c x f` | 1 |",
                "",
                "## Handoff",
                "- Source: `operator request`",
                "- Scope: `CR-01`",
                "- State: `reviewed`",
                "- Evidence: `uncommitted`",
                f"- Next: `/impl-guide {path}`",
                "",
            )
        )

        def refused(root: Path, base: str) -> list[str]:
            analysis = GUARD.analyze(root)
            self.assertEqual(analysis.errors, [])
            return [
                error.split(":")[0]
                for error in GUARD.guard_changes(root, base, analysis)
                if "proxy" in error.split()
            ]

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args: str) -> None:
                identity_options = ("-c", "user.name=T", "-c", "user.email=t@x")
                subprocess.run(
                    ["git", "-C", str(root), *identity_options, *args],
                    check=True,
                    capture_output=True,
                )

            git("init", "-q")
            git("commit", "-qm", "base", "--allow-empty")
            (root / path).parent.mkdir(parents=True)
            (root / path).write_text(report, encoding="utf-8")
            self.assertEqual(refused(root, "HEAD"), [path])
            git("add", path)
            git("commit", "-qm", "the report")
            self.assertEqual(refused(root, "HEAD~1"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_outcome_measurement_of_a_source_reading_is_not_an_emission(
        self,
    ) -> None:
        """v95 CR-01: a closing outcome's `Value now` table re-runs its source's
        `Read how` verbatim, so the source's emission owns its declaration; the
        outcome's own `## Expected effects` rows are still read."""
        grep = "`grep -n extends app/A.php`"
        measured = "\n".join(
            [
                "## Measurements",
                "| Finding | Class | Observable | Value at emission | Value now "
                "| Read how |",
                "|---|---|---|---|---|---|",
                f"| `docs/audits/source.md#OP-01` | achieved | x | 1 | 2 | {grep} |",
                "",
            ]
        )
        self.assertEqual(
            [
                defect.split(":")[0]
                for defect in proxy_reading_defects(measured + self.table(grep))
            ],
            ["`docs/audits/review.md#CR-01`"],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_manual_observation_is_never_asked_for_a_control(self) -> None:
        manual = (
            "the operator's own reading of the repository's Pages settings page, "
            "recorded by name"
        )
        self.assertEqual(proxy_reading_defects(self.table(manual)), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_documented_worked_row_carries_no_defect(self) -> None:
        """The one live subject: the worked row the section teaches authors from.

        It is read out of the fenced template block on purpose. `read_how_cells`
        masks fences, so running the reader over the file as it sits would find no
        row at all and pass while measuring nothing — the shape this card exists to
        end. The row count is asserted first for the same reason.
        """
        blocks = [
            block
            for block in markdown_blocks(self.LIFECYCLE)
            if "Value at emission" in block
        ]
        self.assertEqual(len(blocks), 1, "the worked effects block is not derivable")
        rows = expected_effect_rows(blocks[0])
        self.assertEqual(
            len(rows),
            1,
            "the worked block yields no effects row, so the sweep below measures "
            "nothing",
        )
        self.assertEqual(proxy_reading_defects(blocks[0]), [])


@gate_scope(STAGED_ARTIFACT_SCOPE)
class StagedSourceProxyReadingTests(unittest.TestCase):
    """IMPL-3 / OP-03 — staged source reports run the proxy reader prospectively."""

    AUDIT_ROOTS = ("docs/audits/", "docs/plumbrule/audits/")

    @classmethod
    def staged_source_reports(cls) -> tuple[str, ...] | None:
        staged = staged_subject_paths()
        if staged is None:
            return None
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        return tuple(
            path
            for path in sorted(staged)
            if path.endswith(".md")
            and path.startswith(cls.AUDIT_ROOTS)
            and (target / path).is_file()
        )

    def _assert_staged_source_reports_have_no_undeclared_proxy_readings(self) -> None:
        reports = self.staged_source_reports()
        if reports is None:
            self.skipTest("the staged gate has no bound subject")
        if not reports:
            self.skipTest(
                "the staged subject names no readable source report under an audit root"
            )
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        defects = [
            f"{path}: {defect}"
            for path in reports
            for defect in proxy_reading_defects(
                (target / path).read_text(encoding="utf-8")
            )
        ]
        self.assertEqual(
            defects,
            [],
            "staged source report carries an undeclared proxy reading",
        )
        positive_defects = [
            f"{path}: {defect}"
            for path in reports
            for defect in positive_control_reading_defects(
                (target / path).read_text(encoding="utf-8")
            )
        ]
        self.assertEqual(
            positive_defects,
            [],
            "staged source report carries an undeclared positive control",
        )

    def test_staged_source_reports_have_no_undeclared_proxy_readings(self) -> None:
        self._assert_staged_source_reports_have_no_undeclared_proxy_readings()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_unbound_subject_stays_none(self) -> None:
        with mock.patch(f"{__name__}.staged_subject_paths", return_value=None):
            self.assertIsNone(self.staged_source_reports())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_non_audit_and_non_markdown_subjects_are_excluded(self) -> None:
        existing_paths = (
            "docs/impl-guides/consumer.md",
            "docs/audits/consumer.txt",
        )
        paths = frozenset((*existing_paths, "docs/audits/missing.md"))
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for path in existing_paths:
                report = target / path
                report.parent.mkdir(parents=True, exist_ok=True)
                report.write_text("# ignored\n", encoding="utf-8")
            with (
                mock.patch(f"{__name__}.staged_subject_paths", return_value=paths),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                self.assertEqual(self.staged_source_reports(), ())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_target_only_staged_report_is_read_by_the_proxy_reader(self) -> None:
        path = "docs/audits/operator-findings-20991231-2359-target-only.md"
        text = "# target-only\n"
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            report = target / path
            report.parent.mkdir(parents=True)
            report.write_text(text, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
                mock.patch(
                    f"{__name__}.proxy_reading_defects",
                    wraps=proxy_reading_defects,
                ) as reader,
            ):
                self.assertEqual(self.staged_source_reports(), (path,))
                self._assert_staged_source_reports_have_no_undeclared_proxy_readings()
                reader.assert_called_once_with(text)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_target_only_staged_report_with_missing_positive_control_names_row(
        self,
    ) -> None:
        path = "docs/audits/operator-findings-20991231-2359-positive-control.md"
        text = "\n".join(
            (
                "## Expected effects",
                "| Finding | Observable | Read how | Value at emission |",
                "|---|---|---|---|",
                "| `docs/audits/review.md#OP-99` | reachability | "
                "`python3 -c 'print(1)'` | At base: old; after this finding: observed output |",
                "",
            )
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            report = target / path
            report.parent.mkdir(parents=True)
            report.write_text(text, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                self.assertEqual(self.staged_source_reports(), (path,))
                with self.assertRaisesRegex(AssertionError, "OP-99"):
                    self._assert_staged_source_reports_have_no_undeclared_proxy_readings()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_target_report_wins_when_path_also_exists_in_toolkit_root(self) -> None:
        # Both roots are synthetic: the toolkit root carries the same path with other
        # bytes, so a reader resolving the staged path against it would be called with
        # the toolkit's text instead of the target's.
        path = "docs/audits/operator-findings-20991231-2359-both-roots.md"
        text = "# target wins\n"
        with (
            tempfile.TemporaryDirectory() as toolkit_directory,
            tempfile.TemporaryDirectory() as directory,
        ):
            toolkit = Path(toolkit_directory)
            (toolkit / path).parent.mkdir(parents=True)
            (toolkit / path).write_text("# toolkit copy\n", encoding="utf-8")
            target = Path(directory)
            report = target / path
            report.parent.mkdir(parents=True)
            report.write_text(text, encoding="utf-8")
            with (
                mock.patch(f"{__name__}.ROOT", toolkit),
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
                mock.patch(
                    f"{__name__}.proxy_reading_defects",
                    wraps=proxy_reading_defects,
                ) as reader,
            ):
                self.assertEqual(self.staged_source_reports(), (path,))
                self._assert_staged_source_reports_have_no_undeclared_proxy_readings()
                reader.assert_called_once_with(text)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_dispatcher_adds_this_reader_to_a_source_role_plan(self) -> None:
        from references import finding_guard
        from tools import lifecycle_gate_dispatch as dispatch

        plan = finding_guard.StagedGatePlan(
            "exact",
            (
                dispatch.GateId.LOSSLESS,
                dispatch.GateId.FINDING_READER,
                dispatch.GateId.REPORT_READER,
            ),
            (
                finding_guard.StagedPathEvidence(
                    "docs/audits/review.md",
                    "A",
                    finding_guard.StagedRole.SOURCE,
                    "handoff+findings+effects",
                    "source report",
                ),
            ),
        )

        enriched = dispatch._with_staged_source_proxy_reader(plan)

        self.assertEqual(
            enriched.gates,
            (
                dispatch.GateId.LOSSLESS,
                dispatch.GateId.FINDING_READER,
                dispatch.GateId.FALSIFIABILITY_READER,
                dispatch.GateId.REPORT_READER,
            ),
        )


@gate_scope(WHOLE_TREE_SCOPE)
class PositiveControlReadingTests(unittest.TestCase):
    """IMPL-28 / OP-11 — bespoke after-values declare a positive control."""

    BESPOKE = "`python3 -c 'print(1)'`"
    VALUE = "At base: old; after this finding: observed output"

    def table(self, read_how: str, value: str) -> str:
        return "\n".join(
            (
                "## Expected effects",
                "| Finding | Observable | Read how | Value at emission |",
                "|---|---|---|---|",
                f"| `docs/audits/review.md#OP-99` | reachability | {read_how} | {value} |",
                "",
            )
        )

    def test_empty_or_mismatched_control_fields_are_defects(self) -> None:
        cases = (
            (self.BESPOKE, "without `positive control:`"),
            (
                "`python3 -c 'print(\"positive control: fixture → observed output\")'`",
                "without `positive control:`",
            ),
            (f"{self.BESPOKE}; positive control: → observed output", "empty stand-in"),
            (f"{self.BESPOKE}; positive control: fixture →   ", "empty result"),
            (f"{self.BESPOKE}; positive control: fixture", "`→` result"),
            (
                f"{self.BESPOKE}; positive control: fixture → other output",
                "not a whitespace-normalised substring",
            ),
        )
        for read_how, expected in cases:
            with self.subTest(read_how=read_how):
                self.assertIn(
                    expected, positive_control_defect(read_how, self.VALUE) or ""
                )

    def test_whitespace_match_allows_one_standin_for_multiple_rows(self) -> None:
        stand_in = "shared fixture"
        first_how = f"{self.BESPOKE}; positive control: {stand_in} → first   output"
        second_how = f"{self.BESPOKE}; positive control: {stand_in} → second   output"
        text = self.table(
            first_how, "At base: old; after this finding: first output"
        ).rstrip()
        text += (
            "\n| `docs/audits/review.md#OP-100` | reachability | "
            f"{second_how} | At base: old; after this finding: second output |\n"
        )
        self.assertEqual(positive_control_reading_defects(text), [])

    def test_non_bespoke_and_no_after_clause_readings_are_exempt(self) -> None:
        self.assertIsNone(
            positive_control_defect(
                "`python3 tools/skill_payload_budget.py`",
                "At x: 1 B; after this finding: 2 B",
            )
        )
        self.assertIsNone(positive_control_defect(self.BESPOKE, "At base: old value"))

    def test_deleting_a_control_from_a_clean_fixture_reddens_it(self) -> None:
        clean = f"{self.BESPOKE}; positive control: fixture → observed output"
        self.assertIsNone(positive_control_defect(clean, self.VALUE))
        mutated = clean.replace("; positive control: fixture → observed output", "", 1)
        self.assertIsNotNone(positive_control_defect(mutated, self.VALUE))


@gate_scope(STAGED_ARTIFACT_SCOPE)
class SubjectReadingReadsTheFindingTests(unittest.TestCase):
    """IMPL-6 / OP-06 (`docs/audits/operator-findings-20260906-1952-round-12-
    package.md#OP-06`) — a `Read how` reads the finding's own subject, never a
    standalone reproduction that returns the same value after the repair.

    Two halves, the shape every card in this module shares. The prose half
    (`STAGED_ARTIFACT_SCOPE`, the class default) reads the rubric sentence out of
    the live `references/review-lifecycle.md`. The mechanical half exercises
    `subject_reading_defect` and is `WHOLE_TREE_SCOPE`, because its subject is
    the reader itself, not the staged artifact — against the three round-10
    cells `E-07` names: real, already-committed text quoted verbatim and never
    edited, since the rule is prospective and sweeps no committed report.
    """

    LIFECYCLE = ROOT / "references" / "review-lifecycle.md"
    HEADING = "## Expected effects"

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = cls.LIFECYCLE.read_text(encoding="utf-8")

    def rule(self, text: str) -> str:
        bullets = [
            normalized(bullet)
            for bullet in joined_bullets(section_outside_fences(text, self.HEADING))
            if re.search(r"(?i)reproduc", bullet)
            and re.search(r"(?i)standalone", bullet)
        ]
        self.assertEqual(
            len(bullets),
            1,
            "the admissibility bar carries no single bullet obliging a reading "
            "to come from the finding's own subject rather than a standalone "
            "reproduction",
        )
        return bullets[0]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_reads_the_subject_not_a_reproduction(self) -> None:
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)reproduc[^.]{0,200}(subject|observable)",
            "the rule does not say the observable comes from the finding's own "
            "subject rather than a standalone reproduction",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_states_the_mechanical_check(self) -> None:
        """`IV-04` of the round-12 verification: the verdict is pinned too.

        The shape used to end at `paths or symbols`, so replacing `is inadmissible`
        with `is fine` inverted the rule and reddened nothing — the class stayed
        `Ran 7 tests … OK`. The operative word is part of the pinned shape now, and
        `test_inverting_the_verdict_reddens_the_pinned_shape` below is the control
        that proves so.
        """
        rule = self.rule(self.text)
        self.assertRegex(
            rule,
            r"(?i)names none of the finding's own paths or symbols\s+is\s+inadmissible",
            "the rule states the mechanical check but not its verdict",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_inverting_the_verdict_reddens_the_pinned_shape(self) -> None:
        """The control the descriptive-clause shape never had."""
        inverted = self.text.replace(
            "or symbols is inadmissible", "or symbols is fine", 1
        )
        self.assertNotEqual(inverted, self.text, "the pinned verdict phrase moved")
        self.assertNotRegex(
            self.rule(inverted),
            r"(?i)names none of the finding's own paths or symbols\s+is\s+inadmissible",
            "inverting the verdict left the pinned shape matching, so the rule can "
            "still be reversed without any reader noticing",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_deleting_the_rule_reddens_this_class(self) -> None:
        """Falsification: without the sentence, the prose tests above fail."""
        without = "\n".join(
            line
            for line in self.text.splitlines()
            if not re.search(r"(?i)reproduc", line)
        )
        with self.assertRaises(AssertionError):
            self.rule(without)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_standalone_reproduction_is_flagged_by_name(self) -> None:
        """Fixture 1 — `tests-review-report-v1.md#CR-01`, `IMPL-19`'s source.

        The Location cell names the module and function; the command opens
        neither, reproducing the old bracketing with its own synthetic child.
        """
        defect = subject_reading_defect(
            SUBJECT_FIXTURE_CR01_LOCATION, SUBJECT_FIXTURE_CR01_READ_HOW
        )
        self.assertIsNotNone(
            defect, "the standalone-reproduction fixture is not flagged"
        )
        self.assertIn("run_module", defect)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_area_cell_naming_no_path_or_symbol_gives_the_rule_nothing_to_check(
        self,
    ) -> None:
        """Fixture 2 — `node-runtime-support.md#OP-02`, `IMPL-16`'s source.

        The Area cell ("Contract accuracy") names no path or symbol at all, so
        the rule has nothing to compare the command against — clean under this
        narrow check, though the command itself greps a phrase this round
        already retired (a different defect, `IMPL-16`'s own).
        """
        self.assertIsNone(
            subject_reading_defect(
                SUBJECT_FIXTURE_OP02_AREA, SUBJECT_FIXTURE_OP02_READ_HOW
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_command_naming_the_finding_own_path_is_clean(self) -> None:
        """Fixture 3 — the `delivery-chain-live` verify report's `IV-02`,
        `IMPL-4`'s additional source.

        The Location cell names `references/runtime-execution.md`, and the
        command opens that same file — clean by this rule, even though the
        phrase it then searches for went stale (a staleness defect this
        mechanical, path/symbol-only check does not claim to catch).
        """
        self.assertIsNone(
            subject_reading_defect(
                SUBJECT_FIXTURE_IV02_LOCATION, SUBJECT_FIXTURE_IV02_READ_HOW
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_cell_naming_the_finding_own_symbol_is_clean(self) -> None:
        self.assertIsNone(
            subject_reading_defect(
                "`tools/skill_payload_budget.py`",
                "python3 tools/skill_payload_budget.py",
            )
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class NegativeControlKeyCoverageTests(unittest.TestCase):
    """IMPL-7 / IV-01 (`docs/impl-guides/operator-findings-20260906-0828-round-8-
    boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01`)
    — a declared negative control reaches every printed key of its reading, or
    the row names the keys it does not reach.

    Two halves, the shape every card in this module shares. The prose half (no
    override, the class default) reads the live `references/review-lifecycle.md`
    for the sentence it must state. The mechanical half exercises
    `negative_control_key_coverage_defects` against a synthetic row of the round-8
    `IV-01` shape — two printed keys, a declared control that moves only one of
    them — against the same row with the unreached key named, and against a
    synthetic control that moves every key. Each mechanical test overrides the
    default with `whole-tree`, because its subject is the reader itself.

    Scope, deliberately: the reader is never pointed at a committed report. The
    rule is prospective and reaches no row committed before it landed.
    """

    LIFECYCLE = ROOT / "references" / "review-lifecycle.md"
    HEADING = "## Expected effects"
    # The `IV-01` shape: the reading prints two keys, and its declared negative
    # control substitutes an input that moves only the second, so the first key
    # reads the same under the control as at emission and the control never reached
    # it.
    UNREACHED_KEY = "sweep_admits_a_single_selection_lifecycle_glob"
    IV01_SHAPED_READ_HOW = (
        "``python3 -c \"print({'sweep_admits_a_single_selection_lifecycle_glob': "
        "True, 'live_single_selection_sites': 2})\"`` — run from the repository "
        "root. proxy: the second key counts call sites by a regular expression; "
        "negative control: an unrelated module in place of the subject -> "
        "``{'sweep_admits_a_single_selection_lifecycle_glob': True, "
        "'live_single_selection_sites': 0}``, executed at emission"
    )
    IV01_SHAPED_VALUE = (
        "``{'sweep_admits_a_single_selection_lifecycle_glob': True, "
        "'live_single_selection_sites': 2}``"
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = cls.LIFECYCLE.read_text(encoding="utf-8")

    def rule(self, text: str) -> str:
        bullets = [
            normalized(bullet)
            for bullet in joined_bullets(section_outside_fences(text, self.HEADING))
            if re.search(r"(?i)negative control[^.]{0,400}every (printed )?key", bullet)
        ]
        self.assertEqual(
            len(bullets),
            1,
            "no single bullet obliges a declared negative control to reach "
            "every printed key of its reading, or to name the ones it does not",
        )
        return bullets[0]

    def table(self, read_how: str, value_at_emission: str) -> str:
        return "\n".join(
            [
                self.HEADING,
                "| Finding | Observable | Read how | Value at emission |",
                "|---|---|---|---|",
                f"| `docs/audits/review.md#CR-01` | an example | {read_how} | "
                f"{value_at_emission} |",
                "",
            ]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rule_is_stated(self) -> None:
        self.rule(self.text)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_deleting_the_rule_reddens_this_class(self) -> None:
        without = "\n".join(
            line for line in self.text.splitlines() if "every printed key" not in line
        )
        with self.assertRaises(AssertionError):
            self.rule(without)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_control_that_never_moves_a_printed_key_is_flagged(self) -> None:
        table = self.table(self.IV01_SHAPED_READ_HOW, self.IV01_SHAPED_VALUE)
        self.assertEqual(
            negative_control_key_coverage_defects(table),
            [
                "`docs/audits/review.md#CR-01`: declared negative control never "
                f"moved `{self.UNREACHED_KEY}`"
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_control_naming_its_unreached_key_passes(self) -> None:
        named = self.IV01_SHAPED_READ_HOW + f"; unreached: `{self.UNREACHED_KEY}`"
        table = self.table(named, self.IV01_SHAPED_VALUE)
        self.assertEqual(negative_control_key_coverage_defects(table), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_control_reaching_every_key_is_clean(self) -> None:
        read_how = (
            "`python3 -c \"print({'a': True, 'b': 2})\"` — run from the "
            "repository root. proxy: an example; negative control: an "
            "unrelated input -> ``{'a': False, 'b': 0}``, executed at emission"
        )
        table = self.table(read_how, "``{'a': True, 'b': 2}``")
        self.assertEqual(negative_control_key_coverage_defects(table), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_single_printed_key_is_exempt(self) -> None:
        read_how = (
            "`python3 -c \"print({'a': True})\"` — run from the repository "
            "root. proxy: an example; negative control: an unrelated input -> "
            "``{'a': True}``, executed at emission"
        )
        table = self.table(read_how, "``{'a': True}``")
        self.assertEqual(negative_control_key_coverage_defects(table), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_documented_worked_row_carries_no_defect(self) -> None:
        blocks = [
            block
            for block in markdown_blocks(self.LIFECYCLE)
            if "Value at emission" in block
        ]
        self.assertEqual(len(blocks), 1, "the worked effects block is not derivable")
        self.assertEqual(negative_control_key_coverage_defects(blocks[0]), [])


# `IV-01` (`docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-
# report-20260819-1707.md#IV-01`): the lifecycle's own account of what
# `tools/probe_runner.py` refuses before any measurement had drifted from what the
# runner's source actually reaches — by the time this card measured it, the
# enumerating paragraph the finding named was gone entirely, and nothing had
# replaced it. `validate_probe_content` and `command_argv` are both pure: neither
# touches the filesystem or starts a test, so every refusal code either can ever
# return is knowable from their own source, with no execution required.
PRE_MEASUREMENT_REFUSAL_PATTERN = re.compile(
    r"(?i)refuses all (\d+) before measuring anything"
)
PRE_MEASUREMENT_REFUSAL_NAME = re.compile(r"`([a-z]+(?:-[a-z]+)+)`")


def probe_runner_pre_measurement_refusal_codes() -> set[str]:
    """Refusal codes reachable from `command_argv` and `validate_probe_content`
    before any snapshot, write, or test run — the same derivation `IV-01`'s own
    reading used, applied to each function's live source via `inspect.getsource`
    rather than a second raw-text parse of the file.
    """
    segments = "".join(
        inspect.getsource(getattr(probe_runner, name))
        for name in ("validate_probe_content", "command_argv")
    )
    return set(re.findall(r"\b([a-z]+(?:-[a-z]+)+):", segments))


def pre_measurement_refusal_bullet(text: str) -> str | None:
    """The lifecycle's own bullet stating `tools/probe_runner.py`'s
    pre-measurement refusal set, or None when no such bullet exists — the
    state `IV-01` measured before this rule landed."""
    bullets = [
        normalized(bullet)
        for bullet in joined_bullets(
            section_outside_fences(text, "## Expected effects")
        )
        if PRE_MEASUREMENT_REFUSAL_PATTERN.search(bullet)
    ]
    if len(bullets) != 1:
        return None
    return bullets[0]


def pre_measurement_refusal_defects(bullet: str, live_codes: set[str]) -> list[str]:
    """Why *bullet* no longer names exactly *live_codes* — a stale count, a code
    the runner no longer reaches, or a code the runner reaches that the bullet
    does not name."""
    match = PRE_MEASUREMENT_REFUSAL_PATTERN.search(bullet)
    if match is None:
        return ["carries no `refuses all N before measuring anything` count"]
    stated_count = int(match.group(1))
    named = set(PRE_MEASUREMENT_REFUSAL_NAME.findall(bullet))
    defects: list[str] = []
    if stated_count != len(live_codes):
        defects.append(
            f"states {stated_count} but the runner's source reaches "
            f"{len(live_codes)}: {sorted(live_codes)}"
        )
    missing = sorted(live_codes - named)
    if missing:
        defects.append(f"does not name {missing}")
    extra = sorted(named - live_codes)
    if extra:
        defects.append(f"names {extra}, which the runner's source no longer reaches")
    return defects


@gate_scope(STAGED_ARTIFACT_SCOPE)
class PreMeasurementRefusalParagraphTests(unittest.TestCase):
    """IMPL-10 / IV-01 (`docs/impl-guides/delivery-chain-live-impl-guide-20260819-
    1109-verify-report-20260819-1707.md#IV-01`) — the lifecycle's account of what
    `tools/probe_runner.py` refuses before any measurement matches what the
    runner's own source reaches today, and a reader pins the two together so they
    cannot drift apart silently a second time.

    Two halves, the shape every card in this module shares. The prose half (no
    override, the class default) reads the live `references/review-lifecycle.md`
    for the bullet it must state. The mechanical half compares that bullet
    against `tools/probe_runner.py`'s own live source and overrides the default
    with `whole-tree`, because its subject spans both files rather than the one
    staged artifact.
    """

    LIFECYCLE = ROOT / "references" / "review-lifecycle.md"

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = cls.LIFECYCLE.read_text(encoding="utf-8")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_bullet_exists(self) -> None:
        self.assertIsNotNone(
            pre_measurement_refusal_bullet(self.text),
            "no single bullet states tools/probe_runner.py's pre-measurement "
            "refusal set as `refuses all N before measuring anything`",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_bullet_matches_the_runners_live_refusal_codes(self) -> None:
        bullet = pre_measurement_refusal_bullet(self.text)
        assert bullet is not None
        self.assertEqual(
            pre_measurement_refusal_defects(
                bullet, probe_runner_pre_measurement_refusal_codes()
            ),
            [],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_deleting_the_bullet_reddens_this_class(self) -> None:
        without = "\n".join(
            line
            for line in self.text.splitlines()
            if not PRE_MEASUREMENT_REFUSAL_PATTERN.search(line)
        )
        self.assertIsNone(pre_measurement_refusal_bullet(without))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_stale_count_is_flagged(self) -> None:
        stale = (
            "the runner refuses all 3 before measuring anything: `command-refused`, "
            "`payload-absent`, `payload-ambiguous`"
        )
        self.assertTrue(
            pre_measurement_refusal_defects(
                stale, probe_runner_pre_measurement_refusal_codes()
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_renamed_code_is_flagged(self) -> None:
        codes = probe_runner_pre_measurement_refusal_codes()
        swapped = sorted(codes)
        swapped[0] = "renamed-code"
        bullet = (
            f"the runner refuses all {len(codes)} before measuring anything: "
            + ", ".join(f"`{code}`" for code in swapped)
        )
        self.assertTrue(pre_measurement_refusal_defects(bullet, codes))


IMPL_GUIDE_SKILL = ROOT / "impl-guide" / "SKILL.md"
DOD_HEADING = "#### Definition of Done"
READING_HEADING = "#### Reading at guide time"
# `len` and `sum` are the two ways this corpus counts. `.count(` is deliberately not
# here: it is a substring reading of one artifact's own text, which is the shape the
# rule *permits*.
POPULATION_COUNTERS = frozenset({"len", "sum"})
# Calls that enumerate a population rather than read one named thing.
POPULATION_ENUMERATORS = frozenset(
    {"glob", "rglob", "iterdir", "scandir", "listdir", "walk"}
)
# Wrappers that pass a population through unchanged.
POPULATION_PASSTHROUGH = frozenset({"sorted", "list", "set", "tuple", "reversed"})
# How far after a key an integer may sit and still be the value pinned for it. Both
# measured bullets pin within twenty characters (`codex_grants: 2`,
# `blocked_on_writer_owners` unchanged at 9).
PINNED_INTEGER_WINDOW = 40
PINNED_INTEGER = re.compile(r"(?<![A-Za-z0-9_.])(\d+)(?![A-Za-z0-9_.])")


def card_blocks(guide: str) -> list[tuple[str, str]]:
    """Every `### IMPL-nn` card of *guide*, as (card ID, block) pairs."""

    lines = guide.splitlines()
    fenced = fenced_line_indices(lines)
    starts = [
        index
        for index, line in enumerate(lines)
        if index not in fenced and re.match(r"^### (IMPL-[0-9]+)\b", line)
    ]
    blocks: list[tuple[str, str]] = []
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(lines)
        match = re.match(r"^### (IMPL-[0-9]+)\b", lines[start])
        assert match is not None
        blocks.append((match.group(1), "\n".join(lines[start:end])))
    return blocks


def card_reading_command(block: str) -> str | None:
    """The command a card's `Reading at guide time` prescribes, or None."""

    if READING_HEADING not in block.splitlines():
        return None
    for line in section_of_block(block, READING_HEADING).splitlines():
        command = read_how_command(line.strip())
        if command is not None:
            return command
    return None


# IV-02 (`docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-
# impl-guide-20260906-0836-verify-report-20260906-0948.md`): two of round 8's five
# reading cells carried a key named `control_…` that was the observable's own
# complement — `control_alias_pair_today` called `launch_pair` with the very alias
# the card teaches it to refuse (the exact call, `pair(a)`, that an observable key
# also called: `str(pair(a)).startswith('refused')`), and `control_glob_present_today`
# tested for the very glob the card removes (the exact membership test, negated,
# that an observable key's own first clause already ran: `'…*.md' not in t`). The
# other three cards' own `control_…` keys read the same *file* an observable key
# reads too, but a genuinely different fact about it, and stayed correctly
# unflagged. A key is not independent of the observable it is supposed to control
# for when it is, itself, that observable's own expression (or a subexpression of
# it) — verbatim, or negated one comparison-operator's polarity away (`in`/`not
# in`, `is`/`is not`, `==`/`!=`). `control_key_scope_defects` below reads for
# exactly that echo, never for which *file* a key merely touches.
_COMPARE_POLARITY_PAIRS: dict[type[ast.cmpop], type[ast.cmpop]] = {
    ast.In: ast.NotIn,
    ast.NotIn: ast.In,
    ast.Is: ast.IsNot,
    ast.IsNot: ast.Is,
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
}


def _polarity_normalized_dump(node: ast.AST) -> str:
    """`ast.dump(node)`, with a single-operator `Compare` node's operator folded to
    a fixed representative of its negation pair (`in`/`not in`, `is`/`is not`,
    `==`/`!=`) first. A reading's negated restatement of another key's own
    membership/identity/equality check still names the same left/right pair, so it
    dumps identically to the un-negated original under this normalization."""

    if (
        isinstance(node, ast.Compare)
        and len(node.ops) == 1
        and type(node.ops[0]) in _COMPARE_POLARITY_PAIRS
    ):
        normalized = ast.Compare(
            left=node.left, ops=[ast.In()], comparators=node.comparators
        )
        return ast.dump(normalized)
    return ast.dump(node)


def _echoes_another_expression(control: ast.expr, other: ast.expr) -> bool:
    """True when *control*, up to comparison polarity, is *other* itself or one of
    *other*'s own subexpressions — the shape both round-8 defects took."""

    control_dump = _polarity_normalized_dump(control)
    return any(
        isinstance(node, ast.expr) and _polarity_normalized_dump(node) == control_dump
        for node in ast.walk(other)
    )


def control_key_scope_defects(blocks: list[tuple[str, str]]) -> list[str]:
    """`card:key` for every guide-time reading whose `control`-named key is,
    verbatim or up to comparison polarity, another key's own expression (or a
    subexpression of it) printed by the same reading — a "control" that
    necessarily moves whenever the observable it sits beside does, because it
    never read anything independent of that observable to begin with.

    *blocks* is `(card ID, block)` pairs, the shape `card_blocks` returns. A card
    with no reading, or whose reading prints no dict at all, contributes nothing.
    A key is `control`-named when its first `_`-separated token is literally
    `control` — the exact shape both round-8 fixture keys and this rule's own
    negative examples use — never a looser word match inside a longer key name.
    """

    defects: list[str] = []
    for card_id, block in blocks:
        command = card_reading_command(block)
        if command is None:
            continue
        try:
            argv = shlex.split(command)
        except ValueError:
            continue
        payload = _dash_c_payload(argv)
        if payload is None:
            continue
        try:
            tree = ast.parse(payload)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "print"
            ):
                continue
            for argument in node.args:
                if not isinstance(argument, ast.Dict):
                    continue
                entries = list(zip(argument.keys, argument.values, strict=True))
                for key, value in entries:
                    if not (
                        isinstance(key, ast.Constant)
                        and isinstance(key.value, str)
                        and key.value.split("_")[0] == "control"
                    ):
                        continue
                    if any(
                        other_key is not key
                        and _echoes_another_expression(value, other_value)
                        for other_key, other_value in entries
                    ):
                        defects.append(f"{card_id}:{key.value}")
    return defects


# `IV-02` (`docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-
# impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-
# verify-report-20260906-1118.md`): `control_key_scope_defects` above has exactly
# three call sites, each with a subject pinned in this module's own text — the round-8
# guide, this round-9 guide, and one synthetic card — while 406+ tracked implementation
# guides exist. A guide written after the rule landed that repeats round 8's echo shape
# would redden nothing. The rule commit is `a3cf542` — the round-9 guide that plans
# `control_key_scope_defects` and `impl-guide/SKILL.md`'s control-key sentence into
# existence. The check reads one guide (operator decisions D2-A and D3-A): the newest
# by its own minute stamp, which must be clean; it never sweeps the older guides. A
# guide stamped at or before the rule commit's own minute (`CONTROL_KEY_RULE_STAMP`,
# the commit time of `a3cf542`, which adds the round-9 guide stamped that same minute)
# was written before the rule existed, so the check skips it by name instead of
# falling back to an older guide. The guide's own stamp decides that without a Git
# history walk: a guide cannot be committed before it is written.
CONTROL_KEY_RULE_COMMIT = "a3cf542"
CONTROL_KEY_RULE_STAMP = "202609061013"

# OP-01 (`docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`):
# a report's name extends its guide's (`…-impl-guide-<stamp>-impl-report-<stamp>.md`),
# so the `*-impl-guide-*.md` these sweeps once listed matched every implementation and
# verification report too, and a whole-tree sweep judged reports no report role's
# staged gate runs. The pathspec ends at the guide's own stamp, so Git lists guide
# names only.
GUIDE_PATHSPEC = (
    "docs/impl-guides/*-impl-guide-"
    "[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9].md"
)


def newest_post_rule_guide(rule_commit: str, rule_stamp: str) -> list[tuple[str, str]]:
    """The one guide a guide-content check reads: the newest tracked guide.

    `(path, text)`, read through `tests.gate_scope.gate_document_subjects` (operator
    decisions D2-A and D3-A). A newest guide stamped at or before *rule_stamp* — the
    minute of *rule_commit* — predates the rule and raises `SkipTest` naming it; an
    older guide is never read in its place.
    """

    records = tracked_records(GUIDE_PATHSPEC)
    if records is None:
        raise unittest.SkipTest("no Git work tree: the guide corpus cannot be derived")
    predates = frozenset(
        record
        for record in records
        if (artifact_minute_stamp(record) or "") <= rule_stamp
    )
    selected = gate_document_subjects(
        [(record, record) for record in records],
        role="implementation guide",
        staged=None,
        predates=predates,
        boundary=f"rule commit {rule_commit} (stamp {rule_stamp})",
    )
    return [
        (record, (ROOT / record).read_text(encoding="utf-8")) for record, _ in selected
    ]


def control_key_scope_corpus_defects(records: list[tuple[str, str]]) -> list[str]:
    """`path#card:key` for every echoed control key across a guide corpus.

    *records* is `(path, text)` pairs. This is the one mechanism both the live
    newest-guide check below and its own fixture test share, so a synthetic
    post-rule guide exercises the identical code the live check runs — never a
    second, only-tested-in-isolation copy of the same idea.
    """
    defects: list[str] = []
    for path, text in records:
        defects.extend(
            f"{path}#{defect}"
            for defect in control_key_scope_defects(card_blocks(text))
        )
    return defects


# OP-01 (round-17 package): a card's reading was checked for every property except the
# one that decides whether the card can ever be closed — that a correct repair moves
# it. `control_key_scope_defects` above reads a `control`-named key against its own
# siblings; nothing read any key against the card's own instructions. Round 16 paid
# three cards for the gap, and `IMPL-1` is the shape this reader names: its reading
# counted the literal `orchestrator:integration` in `tools/round_close.py` while its
# own step 4 ordered that same literal left in place ("defaulting there to
# `orchestrator:integration` so the wave path is unchanged"), so the key read 1 before
# the repair and 1 after it, and the card could never close on its own reading.
#
# The instruction side is read narrowly on purpose. A literal counts as pinned only
# where a retention word governs the backticked span inside the same instruction
# sentence and within `PINNED_LITERAL_WINDOW` characters on either side — the same
# bounded-window shape `PINNED_INTEGER_WINDOW` above already uses. Measured over the
# 430 tracked guides at the rule commit that window reports 3 defects across 2 guides,
# round-16 `IMPL-1` among them. The backward direction is narrowed below to
# state/identity markers so imperative retention verbs that govern a larger noun
# phrase do not condemn existing guides.
WHAT_TO_DO_HEADING = "#### What to do"
PINNED_LITERAL_WINDOW = 40
BACKTICKED_SPAN = re.compile(r"`([^`]+)`")
INSTRUCTION_SENTENCE = re.compile(r"(?<=[.:;])\s+")
RETENTION_MARKER = re.compile(
    r"\b(?:unchanged|untouched|unedited|identical|stays?|remains?|keeps?|keeping|"
    r"defaulting|preserved?)\b",
    re.IGNORECASE,
)
#: Before a literal, only state/identity markers are unambiguous. Imperative
#: retention verbs stay forward-only because they may govern a larger noun phrase
#: before the literal, as in "Keep the local names `open_brace`".
PRECEDING_RETENTION_MARKER = re.compile(
    r"\b(?:unchanged|untouched|unedited|identical|stays?|remains?|preserved?)\b",
    re.IGNORECASE,
)

#: A clause boundary between a literal and a retention word. Past one the verb
#: belongs to another subject and pins nothing about the literal before it.
SUBJECT_BOUNDARY = re.compile(r"\b(?:and|or|but|while|whereas)\b|[;:]")


def _string_operands(node: ast.expr) -> set[str]:
    """Every string constant *node* contributes as one side of a comparison — the
    constant itself, or the elements of a literal container compared against."""

    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return {node.value}
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return {value for element in node.elts for value in _string_operands(element)}
    return set()


def _compared_string_constants(
    node: ast.expr, assignments: dict[str, ast.expr], seen: frozenset[str]
) -> set[str]:
    """Every string constant *node* compares against, following the payload's own
    module-level assignments one name at a time.

    A reading rarely compares inline: round-16 `IMPL-1` counts through a lambda bound
    to `OW`, so the comparison lives in that lambda's body rather than in the printed
    key's own expression. *seen* bounds the walk on a self-referential assignment.
    """

    literals: set[str] = set()
    for inner in ast.walk(node):
        if isinstance(inner, ast.Compare):
            for operand in [inner.left, *inner.comparators]:
                literals |= _string_operands(operand)
        elif (
            isinstance(inner, ast.Name)
            and inner.id in assignments
            and inner.id not in seen
        ):
            literals |= _compared_string_constants(
                assignments[inner.id], assignments, seen | {inner.id}
            )
    return literals


def _literals_ordered_unchanged(section: str) -> set[str]:
    """Every backticked literal *section* orders left in place.

    A span counts only where a retention word governs it inside the same instruction
    sentence and within `PINNED_LITERAL_WINDOW` characters before or after it, so a
    step that merely names a symbol somewhere near an unrelated `Keep …` clause does
    not pin it.
    """

    pinned: set[str] = set()
    for sentence in INSTRUCTION_SENTENCE.split(normalized(section)):
        for match in BACKTICKED_SPAN.finditer(sentence):
            window = sentence[match.end() : match.end() + PINNED_LITERAL_WINDOW]
            retention = RETENTION_MARKER.search(window)
            if retention is not None:
                # The retention word must govern THIS literal. A clause boundary
                # between the two hands the verb to another subject: "born under `X`
                # and an established one keeps its root" pins nothing about `X`.
                # Reading it as a pin is the verb-blindness family (F-87, F-90, F-92,
                # F-93) aimed at this reader, and it refused a card whose key a
                # correct repair then moved 0 -> 2 — the direct falsification of
                # "no correct repair moves this key".
                if not SUBJECT_BOUNDARY.search(window[: retention.start()]):
                    pinned.add(match.group(1))
                continue

            preceding = sentence[
                max(0, match.start() - PINNED_LITERAL_WINDOW) : match.start()
            ]
            retentions = list(PRECEDING_RETENTION_MARKER.finditer(preceding))
            if not retentions:
                continue
            retention = retentions[-1]
            if SUBJECT_BOUNDARY.search(preceding[retention.end() :]):
                continue
            pinned.add(match.group(1))
    return pinned


def pinned_literal_key_defects(blocks: list[tuple[str, str]]) -> list[str]:
    """One entry per guide-time reading key comparing a literal the card pins.

    *blocks* is `(card ID, block)` pairs, the shape `card_blocks` returns and the
    signature `control_key_scope_defects` above takes; this reader consumes the same
    cell through `card_reading_command`. Where that one asks whether a `control` key
    is independent of its siblings, this one asks the forward question no reader asked
    before: can a correct repair move this key at all? A key whose compared literal a
    `#### What to do` or `#### Definition of Done` step requires to remain cannot, so
    the defect is the **card**'s — repaired by reading a key the card does move, never
    by weakening the step. A card with no reading, no printed dict, or no instruction
    section contributes nothing.
    """

    defects: list[str] = []
    for card_id, block in blocks:
        command = card_reading_command(block)
        if command is None:
            continue
        try:
            argv = shlex.split(command)
        except ValueError:
            continue
        payload = _dash_c_payload(argv)
        if payload is None:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            try:
                tree = ast.parse(payload)
            except SyntaxError:
                continue
        headings = block.splitlines()
        pinned = _literals_ordered_unchanged(
            "\n".join(
                section_of_block(block, heading)
                for heading in (WHAT_TO_DO_HEADING, DOD_HEADING)
                if heading in headings
            )
        )
        if not pinned:
            continue
        assignments: dict[str, ast.expr] = {}
        for statement in ast.walk(tree):
            if isinstance(statement, ast.Assign):
                for target in statement.targets:
                    if isinstance(target, ast.Name):
                        assignments.setdefault(target.id, statement.value)
        for node in ast.walk(tree):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "print"
            ):
                continue
            for argument in node.args:
                if not isinstance(argument, ast.Dict):
                    continue
                for key, value in zip(argument.keys, argument.values, strict=True):
                    if not (
                        isinstance(key, ast.Constant) and isinstance(key.value, str)
                    ):
                        continue
                    compared = _compared_string_constants(
                        value, assignments, frozenset()
                    )
                    defects.extend(
                        f"{card_id}:{key.value} compares {literal!r}, which this "
                        "card's own instructions order left in place; no correct "
                        "repair moves this key"
                        for literal in sorted(compared & pinned)
                    )
    return defects


# The same split the control-key rule above already carries: `pinned_literal_key_defects`
# is unconditional on any block handed to it, while the live check reads only the
# newest guide, and only when it was written after this rule's boundary. That boundary
# is `d885d8b`, round 17's base — the commit adding the round-17 guide, at the minute
# `PINNED_LITERAL_RULE_STAMP` records; a guide stamped at or before it predates the rule
# and skips by name. The synthetic-guide test beside it is what proves the check
# reddens rather than measuring nothing.
PINNED_LITERAL_RULE_COMMIT = "d885d8b"
PINNED_LITERAL_RULE_STAMP = "202609080242"


def pinned_literal_key_corpus_defects(records: list[tuple[str, str]]) -> list[str]:
    """`path#card:key …` for every pinned-literal reading key across a guide corpus.

    *records* is `(path, text)` pairs. Same single-mechanism shape as
    `control_key_scope_corpus_defects` above: the live newest-guide check and its
    own fixture test share this one function rather than a second copy of the idea.
    """

    defects: list[str] = []
    for path, text in records:
        defects.extend(
            f"{path}#{defect}"
            for defect in pinned_literal_key_defects(card_blocks(text))
        )
    return defects


def _selects_from_a_population(
    node: ast.expr, assignments: dict[str, ast.expr], seen: frozenset[str]
) -> bool:
    """True when *node* is a set of items chosen out of an enumerated population."""

    if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
        return True
    if isinstance(node, ast.Call):
        function = node.func
        if isinstance(function, ast.Attribute):
            if function.attr in POPULATION_ENUMERATORS:
                return True
            if function.attr in {"run", "check_output"} and isinstance(
                function.value, ast.Name
            ):
                # A shelled-out reading answers over the repository, never over one
                # named artifact; `finding_guard.py open` is the measured instance.
                return function.value.id == "subprocess"
        if isinstance(function, ast.Name) and function.id in POPULATION_PASSTHROUGH:
            return bool(node.args) and _selects_from_a_population(
                node.args[0], assignments, seen
            )
        return False
    if isinstance(node, ast.Name) and node.id in assignments and node.id not in seen:
        return _selects_from_a_population(
            assignments[node.id], assignments, seen | {node.id}
        )
    if isinstance(node, ast.Subscript):
        return _selects_from_a_population(node.value, assignments, seen)
    return False


def population_count_keys(command: str) -> set[str]:
    """Keys of *command*'s printed dict whose value counts an enumerated population.

    A count over one named artifact's own text — `len(re.findall(..., path.read_text()))`
    — is not one of these: that is a measurement of the card's own file, which the rule
    permits. What it catches is `len(<comprehension>)` and `len(<glob>)`, the shape
    both measured bullets pinned.
    """

    try:
        argv = shlex.split(command)
    except ValueError:
        return set()
    payload = _dash_c_payload(argv)
    if payload is None:
        return set()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        try:
            tree = ast.parse(payload)
        except SyntaxError:
            return set()
    assignments: dict[str, ast.expr] = {}
    for statement in ast.walk(tree):
        if isinstance(statement, ast.Assign):
            for target in statement.targets:
                if isinstance(target, ast.Name):
                    assignments.setdefault(target.id, statement.value)
    keys: set[str] = set()
    for node in ast.walk(tree):
        if not (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "print"
        ):
            continue
        for argument in node.args:
            if not isinstance(argument, ast.Dict):
                continue
            for key, value in zip(argument.keys, argument.values, strict=True):
                if not (isinstance(key, ast.Constant) and isinstance(key.value, str)):
                    continue
                if (
                    isinstance(value, ast.Call)
                    and isinstance(value.func, ast.Name)
                    and value.func.id in POPULATION_COUNTERS
                    and value.args
                    and _selects_from_a_population(
                        value.args[0], assignments, frozenset()
                    )
                ):
                    keys.add(key.value)
    return keys


def dod_bullet_scope_defects(block: str) -> list[str]:
    """OP-14 — every DoD bullet of *block* pinning a repository-global count.

    Two second-pass verifications each failed one correct card on this shape: round 1
    pinned `codex_grants: 2` and round 2 pinned `blocked_on_writer_owners` at 9, both
    counts over populations a later round legitimately moved (4 and 12 at HEAD). The
    work was done and could still never read `verified`, because the bullet asserted
    something about the repository rather than about the card.

    The key's own reading is what classifies it, never the wording of the bullet: a
    bullet pinning an integer for a key the card counts out of an enumerated
    population is a defect, and the same bullet shape over a key measured from one
    named artifact is not.
    """

    command = card_reading_command(block)
    if command is None:
        return []
    keys = population_count_keys(command)
    if not keys or DOD_HEADING not in block.splitlines():
        return []
    defects: list[str] = []
    for bullet in joined_bullets(section_of_block(block, DOD_HEADING)):
        line = normalized(bullet)
        for key in sorted(keys):
            for match in re.finditer(
                rf"(?<![A-Za-z0-9_]){re.escape(key)}(?![A-Za-z0-9_])", line
            ):
                window = line[match.end() : match.end() + PINNED_INTEGER_WINDOW]
                # Stop before a clause that hands its number to a different key.
                window = re.split(r"[;—]|, with ", window)[0]
                pinned = PINNED_INTEGER.search(window)
                if pinned is None:
                    continue
                defects.append(
                    f"DoD bullet pins {key} at {pinned.group(1)}, a count this "
                    "card's own reading takes over an enumerated population; a "
                    "later round moves it and the card can never converge"
                )
                break
    return defects


# IMPL-4 (round-16 package, OP-07): a whole-tree or per-module wall clock is not
# reproducible between sessions at comparable work — the same suite on the same host
# measured 189.7 s, 307.2 s and 317.2 s — so a DoD bullet comparing the result
# commit's timing against a seconds figure passes or fails on host state rather than
# on the card's own work. `WALL_CLOCK_FIGURE` and `WALL_CLOCK_COMPARATOR` are a
# duration figure (`297.4 s`, `275.4s`) and a comparison word naming it a threshold;
# both must be present in the same bullet for it to be flagged, so a bullet merely
# quoting a duration for context (no comparison) is not.
WALL_CLOCK_FIGURE = re.compile(r"\b\d+(?:\.\d+)?\s?s\b")
WALL_CLOCK_COMPARATOR = re.compile(
    r"\b(?:below|under|over|above|faster than|slower than|less than|more than|"
    r"at (?:or )?(?:under|below|most|least))\b",
    re.IGNORECASE,
)


def wall_clock_dod_defects(block: str) -> list[str]:
    """Every DoD bullet of *block* whose truth is a host wall-clock threshold.

    Same shape as `dod_bullet_scope_defects` above: a single-`str` block reader, run
    only against synthetic fixtures below rather than swept over the committed guide
    corpus, so the rule stays prospective and the two pre-rule bullets that already
    carry this shape (`operator-findings-20260906-1952-round-12-package-impl-guide-
    20260906-2147.md#IMPL-5` and its verification report's copy) are left untouched.
    """

    if DOD_HEADING not in block.splitlines():
        return []
    defects: list[str] = []
    for bullet in joined_bullets(section_of_block(block, DOD_HEADING)):
        line = normalized(bullet)
        figures = WALL_CLOCK_FIGURE.findall(line)
        if figures and WALL_CLOCK_COMPARATOR.search(line):
            defects.append(
                f"DoD bullet compares the wall clock against {figures[0].strip()}, "
                "a host-timing threshold this suite has measured differently across "
                "sessions at comparable work (189.7 s, 307.2 s, 317.2 s); use the "
                "test count, the module set, the exit status or the `Failing "
                "records:` set instead"
            )
    return defects


# IMPL-1 (round-18 package, OP-01): the sibling of `wall_clock_dod_defects` above.
# That reader refuses a DoD bullet turning on host state; nothing refused one turning
# on a gate this repository has never executed a job of. `CLAUDE.md` records every
# `tests.yml` run concluding `failure` in the same second it starts with
# `jobs.total_count: 0`, and `D-39` closed the diagnosis with Actions billing
# unconfigured — so such a bullet can be neither satisfied nor scored, and a DoD
# denominator counting it cannot separate work that fell short from work that could
# not be measured. The alternation names the gate, case-sensitively for the acronym
# so a word merely containing those two letters is not a hit.
UNEXECUTED_GATE = re.compile(
    r"(?<![A-Za-z0-9_])(?:CI|(?i:continuous integration|github actions|tests\.yml))"
    r"(?![A-Za-z0-9_])"
)


def unsatisfiable_gate_dod_defects(dod: str) -> list[str]:
    """Every DoD bullet of *dod* conditioned on a gate that has never run a job.

    Same shape as `wall_clock_dod_defects` above — a single-`str` reader, bound to
    the card template and synthetic bullets rather than swept over the committed
    corpus, where the retired bullet stands 488 times across 36 immutable artifacts
    that a retroactive sweep would redden permanently.
    """

    if DOD_HEADING not in dod.splitlines():
        return []
    defects: list[str] = []
    for bullet in joined_bullets(section_of_block(dod, DOD_HEADING)):
        line = normalized(bullet)
        match = UNEXECUTED_GATE.search(line)
        if match is None:
            continue
        defects.append(
            f"DoD bullet {line!r} turns on {match.group(0)}, a gate this repository "
            "has never executed a job of — every recorded `tests.yml` run concludes "
            "`failure` in the same second it starts with `jobs.total_count: 0` — so "
            "the bullet can be neither satisfied nor scored; name the local gate "
            "block this repository actually runs"
        )
    return defects


@gate_scope(STAGED_ARTIFACT_SCOPE)
class WallClockDoDTests(unittest.TestCase):
    """IMPL-4 / OP-07 — a DoD bullet never asserts a host wall-clock threshold.

    Same two-half shape as `DoDBulletScopeTests` above. The prose half reads the live
    `impl-guide/SKILL.md` for the rule it must state (`staged-artifact`, the class
    default); the mechanical half exercises `wall_clock_dod_defects` against synthetic
    bullets, never the committed round-12 guide, since the rule is prospective.
    """

    WALL_CLOCK_BULLET = (
        "- [ ] The whole-tree wall clock at the result commit is below round 10's "
        "297.4 s\n"
    )
    COUNT_AND_EXIT_STATUS_BULLET = (
        "- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0, "
        "with the same 3145 tests and no new `Failing records:`\n"
    )

    @staticmethod
    def card(dod: str) -> str:
        return "\n".join(["### IMPL-1: A fixture card", "", DOD_HEADING, "", dod, ""])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_wall_clock_threshold_bullet_is_flagged_by_name(self) -> None:
        defects = wall_clock_dod_defects(self.card(self.WALL_CLOCK_BULLET))
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("297.4", defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_count_and_exit_status_bullet_is_admitted(self) -> None:
        self.assertEqual(
            wall_clock_dod_defects(self.card(self.COUNT_AND_EXIT_STATUS_BULLET)), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_impl_guide_states_a_dod_bullet_may_not_be_a_host_timing_threshold(
        self,
    ) -> None:
        step = normalized(IMPL_GUIDE_SKILL.read_text(encoding="utf-8"))
        self.assertIn(
            "A `Definition of Done` bullet may also not be a host-timing threshold",
            step,
        )
        self.assertIn(
            "the reproducible substitutes are the test **count**, the module set, "
            "the exit status, and the `Failing records:` set",
            step,
        )
        self.assertIn(
            "any seconds figure here — whole-tree or per-module — is retained only "
            "to size the run and is never a threshold a card can be measured "
            "against",
            step,
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class UnsatisfiableGateDoDTests(unittest.TestCase):
    """IMPL-1 / OP-01 — a DoD bullet never turns on a gate that never runs a job.

    Same two-half shape as `WallClockDoDTests` above. The template half reads the
    live `impl-guide/SKILL.md` card template, whose fifth Definition-of-Done bullet
    is what this round replaced (`staged-artifact`, the class default); the
    mechanical half exercises `unsatisfiable_gate_dod_defects` against synthetic
    bullets, each overriding the default with `whole-tree` because its subject is
    the reader itself.

    Scope, deliberately: the reader is never pointed at the committed corpus. The
    retired bullet stands 488 times across 36 immutable artifacts, 19 of them
    guides, so a sweep would redden the whole tree permanently and repair nothing.
    """

    CI_BULLET = "- [ ] Linting / CI passes\n"
    WORKFLOW_BULLET = "- [ ] The `tests.yml` workflow is green at the result commit\n"
    LOCAL_GATE_BULLET = "- [ ] judgment: Local gate block passes\n"

    @staticmethod
    def card(dod: str) -> str:
        return "\n".join(["### IMPL-1: A fixture card", "", DOD_HEADING, "", dod, ""])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_ci_conditioned_bullet_is_flagged_and_quoted(self) -> None:
        defects = unsatisfiable_gate_dod_defects(self.card(self.CI_BULLET))
        self.assertEqual(len(defects), 1, defects)
        self.assertIn(self.CI_BULLET.strip(), defects[0])
        self.assertIn("never executed a job of", defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_workflow_conditioned_bullet_is_flagged(self) -> None:
        defects = unsatisfiable_gate_dod_defects(self.card(self.WORKFLOW_BULLET))
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("tests.yml", defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_local_gate_bullet_is_admitted(self) -> None:
        """The control: the replacement bullet this round shipped is clean."""
        self.assertEqual(
            unsatisfiable_gate_dod_defects(self.card(self.LOCAL_GATE_BULLET)), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_block_carrying_no_dod_heading_reads_nothing(self) -> None:
        self.assertEqual(unsatisfiable_gate_dod_defects(self.CI_BULLET), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_card_template_carries_no_unsatisfiable_gate_bullet(self) -> None:
        """The template is the subject: every rendered card inherits its bullets."""
        template = template_block("impl-guide", "card")
        self.assertEqual(unsatisfiable_gate_dod_defects(template), [])
        bullets = [
            normalized(bullet)
            for bullet in joined_bullets(section_of_block(template, DOD_HEADING))
        ]
        self.assertEqual(bullets[-1], "- [ ] judgment: Local gate block passes")


@gate_scope(STAGED_ARTIFACT_SCOPE)
class DoDBulletScopeTests(unittest.TestCase):
    """IMPL-14 / OP-14 — a DoD bullet never pins a repository-global count.

    Two halves, like `ProxyReadingDeclaresItselfTests` above. The prose half reads
    the live `impl-guide/SKILL.md` for the rule it must state (`staged-artifact`, the
    class default). The mechanical half exercises `dod_bullet_scope_defects` against
    the two bullets that were actually measured, held here as fixtures, and against a
    bullet over the card's own file as the negative control; each overrides the
    default with `whole-tree`, because its subject is the reader itself.

    Scope, deliberately: the reader is never pointed at the committed guide corpus.
    The rule is prospective — the guides of rounds 1 and 2 are immutable and stay as
    they are — so sweeping them would only record a pre-rule number that this round's
    own artifacts then move.
    """

    # Round 1, `…-2155.md#IMPL-1`: `codex_grants` counts a filtered comprehension over
    # the whole `permissions.allow` array, which every later round may extend.
    ROUND_ONE_READING = (
        '`python3 -c "import json,pathlib,re;'
        "allow=[a for a in json.loads(pathlib.Path('.claude/settings.json')"
        ".read_text())['permissions']['allow'] if 'codex exec' in a];"
        "print({'codex_grants':len(allow),"
        "'any_can_write':any(s!='read-only' for s in allow)})\"`"
    )
    ROUND_ONE_BULLET = (
        "- [ ] The card's own reading above returns `codex_grants: 2` and "
        "`any_can_write: True`, with `read-only` still among the pinned sandboxes\n"
    )
    # Round 2, `…-2300.md#IMPL-1`: `blocked_on_writer_owners` counts a comprehension
    # over a glob of every committed verification report.
    ROUND_TWO_READING = (
        '`python3 -c "import pathlib,re;'
        "vs=sorted(pathlib.Path('docs/impl-guides').glob('*verify-report-*.md'));"
        "blocked=[p.name for p in vs if 'pre-admission-blocked-v1' in p.read_text()];"
        "print({'verification_reports':len(vs),'blocked_on_writer_owners':len(blocked),"
        "'start_impl_states_the_writer_barrier':bool(re.search(r'No commit may land',"
        "pathlib.Path('start-impl/SKILL.md').read_text()))})\"`"
    )
    ROUND_TWO_BULLET = (
        "- [ ] The card's own reading returns "
        "`start_impl_states_the_writer_barrier: True`, with "
        "`blocked_on_writer_owners` unchanged at 9 — the nine committed reports are "
        "immutable and this card does not touch them\n"
    )
    # The negative control: an integer pinned for a key counted out of ONE named file
    # the card owns. Same bullet shape, same `len(`, and it must be admitted.
    OWN_FILE_READING = (
        '`python3 -c "import pathlib,re;'
        "t=pathlib.Path('impl-guide/SKILL.md').read_text();"
        "print({'socket_rule_sentences':len(re.findall(r'sun_path',t)),"
        "'control_read':len(t)>1000})\"`"
    )
    OWN_FILE_BULLET = (
        "- [ ] The card's own reading returns `socket_rule_sentences: 2`, control "
        "unchanged\n"
    )

    @staticmethod
    def card(reading: str, dod: str) -> str:
        return "\n".join(
            [
                "### IMPL-1: A fixture card",
                "",
                READING_HEADING,
                "",
                f"{reading} — run from the repository root.",
                "",
                DOD_HEADING,
                "",
                dod,
                "- [ ] Existing tests pass",
                "",
            ]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_two_measured_bullets_are_flagged_by_name(self) -> None:
        for reading, bullet, key in (
            (self.ROUND_ONE_READING, self.ROUND_ONE_BULLET, "codex_grants"),
            (self.ROUND_TWO_READING, self.ROUND_TWO_BULLET, "blocked_on_writer_owners"),
        ):
            with self.subTest(key=key):
                defects = dod_bullet_scope_defects(self.card(reading, bullet))
                self.assertEqual(len(defects), 1, defects)
                self.assertIn(key, defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_bullet_over_the_cards_own_file_is_admitted(self) -> None:
        self.assertEqual(
            dod_bullet_scope_defects(
                self.card(self.OWN_FILE_READING, self.OWN_FILE_BULLET)
            ),
            [],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_boolean_key_and_an_exit_status_pin_nothing(self) -> None:
        dod = (
            "- [ ] The card's own reading returns "
            "`start_impl_states_the_writer_barrier: True`\n"
            "- [ ] `python3 -m unittest tests.test_codex_thread` exits 0\n"
        )
        self.assertEqual(
            dod_bullet_scope_defects(self.card(self.ROUND_TWO_READING, dod)), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_card_without_a_readable_reading_is_not_guessed_about(self) -> None:
        # The obligation is on the author; a reader that guessed would refuse cards
        # written in good faith, the direction `read_how_command` already fails in.
        self.assertEqual(
            dod_bullet_scope_defects(
                self.card("read it by hand", self.ROUND_ONE_BULLET)
            ),
            [],
        )
        self.assertEqual(population_count_keys("`not a command"), set())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_card_of_a_guide_is_readable(self) -> None:
        # A floor on the extractor, not on the guides: `card_blocks` must still find
        # cards and `card_reading_command` must still find their readings, or the
        # reader above would be admitting everything by finding nothing.
        guide = "\n".join(
            [
                "# A synthetic guide",
                "",
                self.card(self.OWN_FILE_READING, self.OWN_FILE_BULLET),
                self.card(self.ROUND_TWO_READING, self.ROUND_TWO_BULLET).replace(
                    "### IMPL-1:", "### IMPL-2:"
                ),
            ]
        )
        blocks = card_blocks(guide)
        self.assertEqual([card for card, _ in blocks], ["IMPL-1", "IMPL-2"])
        self.assertTrue(
            all(card_reading_command(block) is not None for _, block in blocks)
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_step_three_forbids_a_dod_bullet_pinning_a_repository_global_count(
        self,
    ) -> None:
        step = normalized(IMPL_GUIDE_SKILL.read_text(encoding="utf-8"))
        self.assertIn(
            "A DoD bullet measures the card's own files or states a rule", step
        )
        self.assertIn("repository-global count no card can hold still", step)
        self.assertIn(
            "the card can then never converge",
            step,
            "the rule states the prohibition without the consequence that makes it "
            "a rule rather than a preference",
        )


# OP-05 (`docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md`):
# the repaired call above was one instance, not the whole class. `F-30` measured a
# selector that globs a name prefix under a lifecycle directory and calls the single
# result "the guide", filtered by a name check that excludes only one of the two
# report suffixes a same-round report can carry — so the excluded-looking filter
# still lets a report sort ahead of the guide it names. This sweep names every test
# module carrying that same shape.
#
# IV-01 (`docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-
# impl-guide-20260906-0836-verify-report-20260906-0948.md`): the report-suffix filter
# above was never the actual defect — a lone wildcard `next((root /
# "docs/impl-guides").glob("*impl-guide*.md"))`, with no suffix filter naming either
# report at all, sorted ahead of nothing because the sweep only looked for a
# one-of-two-suffixes filter and this statement carries zero. The rule's third arm is
# widened here to the call's own consumption shape instead: a wildcard glob reaching a
# lifecycle directory whose result is narrowed to one item — `next(...)`, an index, or
# a one-element tuple/list unpacking — is an offender whatever it filters by. A call
# whose every match is read (a `for` loop, an unwrapped comprehension assigned as a
# whole) stays a corpus sweep, exactly as before.
_LIFECYCLE_GLOB_METHODS = frozenset({"glob", "rglob"})
_LIFECYCLE_PATH_MARKERS = ("impl-guides", "docs/audits")
_GLOB_WILDCARD_CHARS = frozenset("*?[")
_TRANSPARENT_GLOB_WRAPPER_CALLS = frozenset({"sorted", "list", "tuple", "set"})


def _glob_string_constant(node: ast.expr | None) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _glob_reaches_a_lifecycle_path(call: ast.Call) -> bool:
    assert isinstance(call.func, ast.Attribute)
    receiver = ast.unparse(call.func.value)
    pattern = _glob_string_constant(call.args[0]) if call.args else None
    haystack = receiver + (pattern or "")
    return any(marker in haystack for marker in _LIFECYCLE_PATH_MARKERS)


def _glob_pattern_has_a_wildcard(call: ast.Call) -> bool:
    pattern = _glob_string_constant(call.args[0]) if call.args else None
    if pattern is None:
        # A dynamic pattern cannot be proven exact, so it is treated as if it
        # wildcarded: the one form this reader can verify as "an exact path" is a
        # literal name, spelled out.
        return True
    return any(character in pattern for character in _GLOB_WILDCARD_CHARS)


def _ast_parent_map(tree: ast.AST) -> dict[ast.AST, ast.AST]:
    parents: dict[ast.AST, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent
    return parents


def _is_single_selection_consumption(
    node: ast.AST, parents: dict[ast.AST, ast.AST]
) -> bool:
    """True when *node* (a glob call, walked outward) is narrowed to one item.

    Climbs through transparent wrappers — `sorted(...)`/`list(...)`/`tuple(...)`/
    `set(...)` around the call, and a comprehension's `for` clause up to its owning
    generator/list comprehension — to the first context that actually decides how
    many results are kept: `next(...)` (`True`), a subscript whose slice is a single
    index rather than a `a:b` slice (`True`), the value side of a one-element
    tuple/list unpacking assignment (`True`), a `for` loop's iterable or any other
    shape (`False` — every match is read, or the shape is not one this reader
    recognizes, and an unrecognized shape stays a corpus sweep rather than a false
    offender).
    """

    current = node
    while current in parents:
        parent = parents[current]
        if isinstance(parent, ast.Call):
            if isinstance(parent.func, ast.Name) and parent.func.id == "next":
                return True
            if (
                isinstance(parent.func, ast.Name)
                and parent.func.id in _TRANSPARENT_GLOB_WRAPPER_CALLS
                and current in parent.args
            ):
                current = parent
                continue
            return False
        if isinstance(parent, ast.comprehension) and parent.iter is current:
            current = parent
            continue
        if isinstance(parent, (ast.GeneratorExp, ast.ListComp)):
            current = parent
            continue
        if isinstance(parent, ast.Subscript) and parent.value is current:
            return not isinstance(parent.slice, ast.Slice)
        if isinstance(parent, ast.Assign) and parent.value is current:
            target = parent.targets[0] if len(parent.targets) == 1 else None
            return isinstance(target, (ast.Tuple, ast.List)) and len(target.elts) == 1
        if isinstance(parent, ast.For) and parent.iter is current:
            return False
        return False
    return False


def lifecycle_glob_selector_offenders(sources: list[tuple[str, str]]) -> list[str]:
    """`file:line` for every selector call `OP-05`'s bug shape reproduces.

    *sources* is `(label, text)` pairs, read as text and parsed — never imported,
    so this never executes what it inspects. A `.glob(`/`.rglob(` call whose
    receiver or pattern reaches `docs/impl-guides` or `docs/audits` is a candidate;
    a pattern with no wildcard character (`*`, `?`, `[`) is an exact path and is
    always admitted, whatever else the call does. Past that, `IV-01` widened the
    remaining question from "which report suffix does it filter by" to "how many
    results does it keep": `_is_single_selection_consumption` reads the call's own
    consumption shape, and a wildcard glob reaching a lifecycle directory whose
    result is narrowed to one item is an offender whatever it filters by — a call
    whose every match is read stays a corpus sweep exactly as before this widening.
    """

    offenders: list[str] = []
    for label, text in sources:
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        parents = _ast_parent_map(tree)
        for node in ast.walk(tree):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in _LIFECYCLE_GLOB_METHODS
            ):
                continue
            if not _glob_reaches_a_lifecycle_path(node):
                continue
            if not _glob_pattern_has_a_wildcard(node):
                continue
            if not _is_single_selection_consumption(node, parents):
                continue
            offenders.append(
                f"{label}:{node.lineno}: `.{node.func.attr}(` reaches a lifecycle "
                "directory through a wildcard pattern and its result is narrowed "
                "to one item — a same-round report can still be the selected "
                "result, whatever the call filters by"
            )
    return offenders


@gate_scope(WHOLE_TREE_SCOPE)
class LifecycleGlobSelectorSweepTests(unittest.TestCase):
    """IMPL-5 / OP-05 / IV-01 — no test selector reads a lifecycle report as a guide.

    `DoDBulletScopeTests.test_every_card_of_this_rounds_own_guide_is_readable`
    above is the repaired instance; `ROUND_SEVEN_GLOB` is a fixture copy of what it
    read before the repair (`bc38681`, this guide's own measurement commit) — a
    selector that globs a name prefix and excludes only `verify-report`, so `-`
    sorting before `.` let the round's own implementation report sort ahead of the
    guide it named (`F-30`). The corpus check below is the same reader run over the
    live tree, re-measuring that no *other* test module carries the same shape.

    `IV-01` measured that the original rule — offend only when the enclosing
    statement names exactly one of the two report suffixes — missed a selector
    naming neither: `tests/test_skill_behaviour.py`'s own two call sites had no
    suffix filter at all. The rule now reads the call's consumption shape instead,
    so `test_excluding_both_suffixes_no_longer_exempts_a_single_selection` replaces
    the old exemption this measurement retired.
    """

    # A fixture reproducing exactly the shape `F-30` measured, parsed and never
    # executed: the trailing `*` matches straight through an `-impl-report-…`
    # continuation, and the `if` clause names only one of the two report suffixes.
    # The prefix is deliberately not round 7's own literal filename — that exact
    # substring is what `IMPL-5`'s own repair, above, must stop being true of this
    # file's text, and a fixture spelling it out again would undo the repair it
    # verifies.
    ROUND_SEVEN_GLOB = (
        "guide = next(\n"
        "    path\n"
        "    for path in sorted(\n"
        '        (ROOT / "docs" / "impl-guides").glob(\n'
        '            "some-earlier-round-impl-guide-*.md"\n'
        "        )\n"
        "    )\n"
        '    if "verify-report" not in path.name\n'
        ")\n"
    )

    def test_the_lifecycle_selector_glob_sweep_names_the_round_seven_fixture(
        self,
    ) -> None:
        offenders = lifecycle_glob_selector_offenders(
            [("fixtures/round-seven-guide-selector.py", self.ROUND_SEVEN_GLOB)]
        )
        self.assertEqual(len(offenders), 1, offenders)
        self.assertIn("fixtures/round-seven-guide-selector.py:4:", offenders[0])
        self.assertIn("narrowed to one item", offenders[0])

    def test_excluding_both_suffixes_no_longer_exempts_a_single_selection(
        self,
    ) -> None:
        # IV-01: the old rule read this as `F-30`'s own repair and admitted it,
        # because it named both report suffixes. The call is still `next(...)` over
        # a wildcard glob — a single selection whatever it filters by — so the
        # widened rule still flags it, and the fixture the round-8 verifier actually
        # measured (no suffix filter at all) is covered by the next test.
        repaired = self.ROUND_SEVEN_GLOB.replace(
            '"verify-report" not in path.name',
            '"verify-report" not in path.name and "impl-report" not in path.name',
        )
        self.assertNotEqual(repaired, self.ROUND_SEVEN_GLOB)
        offenders = lifecycle_glob_selector_offenders([("f.py", repaired)])
        self.assertEqual(len(offenders), 1, offenders)
        self.assertIn("narrowed to one item", offenders[0])

    def test_a_selector_naming_neither_suffix_at_all_is_now_an_offender(
        self,
    ) -> None:
        # The round-8 verifier's exact source line (`IV-01`): no suffix filter
        # whatsoever, which is exactly why the original rule missed it — "naming
        # neither" was its own admission arm.
        source = 'guide = next((root / "docs/impl-guides").glob("*impl-guide*.md"))\n'
        offenders = lifecycle_glob_selector_offenders([("f.py", source)])
        self.assertEqual(len(offenders), 1, offenders)
        self.assertIn("narrowed to one item", offenders[0])

    def test_an_index_selection_is_an_offender_the_same_way_next_is(self) -> None:
        indexed = (
            'guide = sorted((root / "docs/impl-guides").glob("*impl-guide*.md"))[0]\n'
        )
        offenders = lifecycle_glob_selector_offenders([("f.py", indexed)])
        self.assertEqual(len(offenders), 1, offenders)
        self.assertIn("narrowed to one item", offenders[0])

    def test_a_slice_is_not_a_single_selection(self) -> None:
        # A slice can still keep every match — `[:]`, `[:2]` — so it is not the
        # narrowing shape this rule names, unlike a plain integer index.
        sliced = (
            'guides = sorted((root / "docs/impl-guides").glob("*impl-guide*.md"))[:2]\n'
        )
        self.assertEqual(lifecycle_glob_selector_offenders([("f.py", sliced)]), [])

    def test_a_one_element_unpacking_is_an_offender(self) -> None:
        unpacked = '(guide,) = (root / "docs/impl-guides").glob("*impl-guide*.md")\n'
        offenders = lifecycle_glob_selector_offenders([("f.py", unpacked)])
        self.assertEqual(len(offenders), 1, offenders)
        self.assertIn("narrowed to one item", offenders[0])

    def test_a_plain_assignment_with_no_further_narrowing_is_not_flagged(
        self,
    ) -> None:
        # The sweep is a static, single-statement-shape reader with no data-flow
        # analysis: assigning the raw iterator to one name, with no `next(`,
        # index, or unpacking visible at the call site, is not a shape it
        # recognizes as a single selection, so it stays admitted by the same
        # conservative default an unrecognized shape always gets.
        plain = 'guides = (root / "docs/impl-guides").glob("*impl-guide*.md")\n'
        self.assertEqual(lifecycle_glob_selector_offenders([("f.py", plain)]), [])

    def test_an_exact_path_is_admitted_even_with_no_filter_at_all(self) -> None:
        exact = (
            'guide = next((ROOT / "docs" / "impl-guides").glob(\n'
            '    "operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md"\n'
            "))\n"
        )
        self.assertEqual(lifecycle_glob_selector_offenders([("f.py", exact)]), [])

    def test_a_glob_naming_neither_suffix_is_a_corpus_sweep_not_a_selector(
        self,
    ) -> None:
        # The live shape `test_goal_loop_contract.py` and `test_skill_behaviour.py`
        # both carry today: every match is read, none of them singled out as "the
        # guide" by a name filter, so nothing here is the bug this sweep exists to
        # catch.
        corpus_sweep = (
            'for path in sorted((ROOT / "docs" / "impl-guides").glob("*.md")):\n'
            "    read(path)\n"
        )
        self.assertEqual(
            lifecycle_glob_selector_offenders([("f.py", corpus_sweep)]), []
        )

    def test_a_module_with_a_syntax_error_is_skipped_not_raised(self) -> None:
        self.assertEqual(
            lifecycle_glob_selector_offenders([("f.py", "def broken(:\n")]), []
        )

    def test_no_tracked_test_module_offends(self) -> None:
        records = tracked_records("tests/test_*.py")
        if records is None:
            self.skipTest("no Git work tree: the tracked test corpus cannot be derived")
        self.assertGreater(len(records), 0)
        sources = [
            (record, (ROOT / record).read_text(encoding="utf-8")) for record in records
        ]
        self.assertEqual(lifecycle_glob_selector_offenders(sources), [])


@gate_scope(STAGED_ARTIFACT_SCOPE)
class ControlKeyScopeTests(unittest.TestCase):
    """IMPL-2 / IV-02 — a guide-time reading's `control` key reads outside the card.

    Two halves, the same shape as `DoDBulletScopeTests` above. The prose half (no
    override, the class default) reads the live `impl-guide/SKILL.md` for the
    sentence it must state. The mechanical half exercises `control_key_scope_defects`
    against synthetic cards — one whose `control` key echoes a sibling key, the
    round-8 shape, and one whose control reads an unrelated reference file as the
    negative control. Each reader test overrides the default with `whole-tree`,
    because its subject is the reader itself; the live check reads the newest guide.
    """

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_control_key_reading_an_unrelated_reference_file_is_not_flagged(
        self,
    ) -> None:
        card = "\n".join(
            [
                "### IMPL-1: A fixture card",
                "",
                READING_HEADING,
                "",
                '`python3 -c "import pathlib;'
                "t=pathlib.Path('tools/round_evidence.py').read_text();"
                "g=pathlib.Path('references/version-display.md').read_text();"
                "print({'declare_reads_the_target_module':len(t)>0,"
                "'control_unrelated_reference_reads':len(g)>0})\"`"
                " — run from the repository root.",
                "",
            ]
        )
        self.assertEqual(control_key_scope_defects([("IMPL-1", card)]), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_impl_guide_documents_the_control_key_scope_rule(self) -> None:
        step = normalized(IMPL_GUIDE_SKILL.read_text(encoding="utf-8"))
        self.assertIn(
            "A reading key named `control` must read something outside the "
            "card's own scope of changes, so the repair cannot move it",
            step,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_post_rule_guide_is_swept_and_clean(self) -> None:
        # The newest guide only (operator decisions D2-A and D3-A); its name is kept
        # because the receipt-role census names it.
        sources = newest_post_rule_guide(
            CONTROL_KEY_RULE_COMMIT, CONTROL_KEY_RULE_STAMP
        )
        self.assertEqual(control_key_scope_corpus_defects(sources), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_post_rule_guide_repeating_the_echo_shape_reddens_the_sweep(self) -> None:
        """Falsification: the sweep mechanism itself, not only the underlying
        `control_key_scope_defects`, reddens on a synthetic post-rule guide that
        repeats round 8's own defect shape — a `control_…` key whose expression
        echoes a sibling key's, verbatim."""
        echo_card = "\n".join(
            [
                "### IMPL-1: A synthetic post-rule fixture card",
                "",
                READING_HEADING,
                "",
                '`python3 -c "import pathlib;'
                "g=pathlib.Path('references/version-display.md').read_text();"
                "print({'declare_refuses_a_removed_glob':'*.md' not in g,"
                "'control_glob_present_today':'*.md' not in g})\"`"
                " — run from the repository root.",
                "",
            ]
        )
        defects = control_key_scope_corpus_defects(
            [
                (
                    "docs/impl-guides/synthetic-fixture-impl-guide-99990101-0000.md",
                    echo_card,
                )
            ]
        )
        self.assertEqual(
            defects,
            [
                "docs/impl-guides/synthetic-fixture-impl-guide-99990101-0000.md#"
                "IMPL-1:control_glob_present_today"
            ],
        )


@gate_scope(STAGED_ARTIFACT_SCOPE)
class PinnedLiteralKeyTests(unittest.TestCase):
    """OP-01 (round-17 package) — a reading key the card's own steps forbid moving.

    Two halves, the same shape as `ControlKeyScopeTests` above. The prose half (no
    override, the class default) reads the live `references/review-lifecycle.md` for
    the forward half of the discrimination obligation and `impl-guide/SKILL.md` for
    the planner's per-key check. The mechanical half exercises
    `pinned_literal_key_defects` against synthetic cards of round 16's `IMPL-1` shape
    — a step ordering the compared literal left in place — and against the ways a
    mention is not a pin. Each reader test overrides the default with `whole-tree`,
    because its subject is the reader itself; the live check reads the newest guide.
    """

    SYNTHETIC_READING = (
        '`python3 -c "import pathlib;'
        "t=pathlib.Path('tools/round_close.py').read_text();"
        "print({'owner_present':'orchestrator:integration' in t})\"`"
        " — run from the repository root."
    )

    def card(self, instruction: str) -> str:
        """A minimal card whose reading compares one literal *instruction* names."""

        return "\n".join(
            [
                "### IMPL-1: A synthetic card",
                "",
                READING_HEADING,
                "",
                self.SYNTHETIC_READING,
                "",
                WHAT_TO_DO_HEADING,
                "",
                instruction,
                "",
            ]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_step_ordering_the_literal_replaced_is_not_flagged(self) -> None:
        card = self.card(
            "1. Replace every occurrence of `orchestrator:integration` in "
            "`tools/round_close.py` with the new argument value."
        )
        self.assertEqual(pinned_literal_key_defects([("IMPL-1", card)]), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_retention_word_beyond_the_window_does_not_pin_the_literal(self) -> None:
        card = self.card(
            "1. Replace `orchestrator:integration` in `tools/round_close.py` with the "
            "new argument value, and rename the sibling constant so the two names "
            "stay identical."
        )
        self.assertEqual(pinned_literal_key_defects([("IMPL-1", card)]), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_retention_reader_holds_a_five_case_control_set(self) -> None:
        self.assertEqual(
            _literals_ordered_unchanged("Keep the literal `alpha.md` unchanged."),
            {"alpha.md"},
        )
        self.assertEqual(
            _literals_ordered_unchanged(
                "`references/gate-depth.md` stays exactly as it is."
            ),
            {"references/gate-depth.md"},
        )
        self.assertEqual(
            _literals_ordered_unchanged(
                "Born under `docs/plumbrule/` and an established one keeps its root."
            ),
            set(),
        )
        self.assertEqual(
            _literals_ordered_unchanged("Replace `delta.md` with the new value."),
            set(),
        )
        self.assertEqual(
            _literals_ordered_unchanged("Leave unchanged the literal `beta.md`."),
            {"beta.md"},
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_step_ordering_the_literal_left_in_place_is_flagged(self) -> None:
        card = self.card(
            "1. Rename the owner everywhere except `tools/round_close.py`, defaulting "
            "there to `orchestrator:integration` so the wave path is unchanged."
        )
        self.assertEqual(
            pinned_literal_key_defects([("IMPL-1", card)]),
            [
                "IMPL-1:owner_present compares 'orchestrator:integration', which this "
                "card's own instructions order left in place; no correct repair moves "
                "this key"
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_post_rule_guide_is_swept_and_clean(self) -> None:
        # The newest guide only (operator decisions D2-A and D3-A); its name is kept
        # because the receipt-role census names it.
        sources = newest_post_rule_guide(
            PINNED_LITERAL_RULE_COMMIT, PINNED_LITERAL_RULE_STAMP
        )
        self.assertEqual(pinned_literal_key_corpus_defects(sources), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_post_rule_guide_pinning_its_own_key_reddens_the_sweep(self) -> None:
        """Falsification: the sweep mechanism itself, not only the underlying
        `pinned_literal_key_defects`, reddens on a synthetic post-rule guide whose
        step orders the literal its own reading compares left in place — which is
        what keeps a clean newest guide above from being a vacuous pass."""
        card = self.card(
            "1. Rename the owner everywhere except `tools/round_close.py`, defaulting "
            "there to `orchestrator:integration` so the wave path is unchanged."
        )
        defects = pinned_literal_key_corpus_defects(
            [("docs/impl-guides/synthetic-fixture-impl-guide-99990101-0000.md", card)]
        )
        self.assertEqual(
            defects,
            [
                "docs/impl-guides/synthetic-fixture-impl-guide-99990101-0000.md#"
                "IMPL-1:owner_present compares 'orchestrator:integration', which this "
                "card's own instructions order left in place; no correct repair moves "
                "this key"
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_review_lifecycle_states_the_forward_half_of_discrimination(self) -> None:
        rule = normalized(LIFECYCLE.read_text(encoding="utf-8"))
        self.assertIn(
            "the author also names the tree the *repair* produces — the same command "
            "returns a value different from the recorded one once the repair lands, "
            "and the recorded one again if the repair is reverted",
            rule,
        )
        self.assertIn(
            "A reading that samples a set the repair legitimately **widens** reports "
            "the success as a failure",
            rule,
        )
        self.assertIn(
            "A reading whose key the card's own instruction **pins** cannot move at "
            "all",
            rule,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_review_lifecycle_requires_a_positive_control_for_bespoke_readings(
        self,
    ) -> None:
        rule = normalized(LIFECYCLE.read_text(encoding="utf-8"))
        self.assertIn(
            "A bespoke `Read how` (`python3 -c` or a stdin script) whose `Value at emission` "
            "has an `after this finding:` clause declares `positive control: {stand-in} → "
            "{result}` in the same cell. The whitespace-normalised result must be a substring "
            "of that after-clause; rows from one reading file may share one stand-in, and a "
            "non-bespoke reading is exempt.",
            rule,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_impl_guide_obliges_the_planner_to_check_every_printed_key(self) -> None:
        step = normalized(IMPL_GUIDE_SKILL.read_text(encoding="utf-8"))
        self.assertIn(
            "Check every key the reading prints against the card's own `#### What to "
            "do` and `#### Definition of Done`: a key whose value a step orders left "
            "unchanged is a defect of the **card**",
            step,
        )


@gate_scope(WHOLE_TREE_SCOPE)
class GuidePathspecTests(unittest.TestCase):
    """OP-01: both guide checks list guide names only, never a report.

    `whole-tree`: the subject is the pathspec itself, read by real Git in a scratch
    repository whose guides and reports share one name stem.
    """

    def test_a_report_path_is_never_swept_or_partitioned(self) -> None:
        stem = "docs/impl-guides/x-impl-guide-20990101-0000"
        replan = f"{stem}-verify-report-20990101-0200-impl-guide-20990101-0300"
        before = {f"{stem}.md", f"{stem}-impl-report-20990101-0100.md"}
        after = {
            f"{replan}.md",
            f"{stem}-verify-report-20990101-0200.md",
            f"{replan}-impl-report-20990101-0400.md",
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args: str) -> str:
                return subprocess.run(
                    ["git", "-C", str(root), *args],
                    check=True,
                    capture_output=True,
                    text=True,
                ).stdout

            def commit(batch: set[str]) -> str:
                for record in batch:
                    (root / record).parent.mkdir(parents=True, exist_ok=True)
                    (root / record).write_text("# fixture\n", encoding="utf-8")
                git("add", "-A")
                git("commit", "-qm", "batch")
                return git("rev-parse", "HEAD").strip()

            git("init", "-q")
            git("config", "user.email", "fixture@example.invalid")
            git("config", "user.name", "fixture")
            commit(before)
            commit(after)

            def listed(pathspec: str) -> set[str]:
                return set(git("ls-files", "-z", "--", pathspec).split("\0")) - {""}

            # The pathspec the sweeps used before matched every report as well.
            self.assertEqual(
                before | after, listed("docs/impl-guides/*-impl-guide-*.md")
            )
            self.assertEqual({f"{stem}.md", f"{replan}.md"}, listed(GUIDE_PATHSPEC))


# --- OP-10 (round-13 package): a reading that did not execute is not a value ---------
#
# A `Value at emission` is the executed command's own stdout. A cell recording a
# non-zero exit, or an explicit absence of output, records a **refusal**: the verifier
# has nothing to compare against and re-derives the reading by hand a round later,
# when the row is already immutable. `OP-10` names two committed cells — `IMPL-51` and
# `IMPL-53` of the round-12 verification report, both `(exit 1, no stdout)` — and the
# reader finds two more of the same class in that same immutable report, `(exit 0, no
# stdout)`, because the rule is "exited non-zero **or** printed nothing". All four are
# read as data and never edited. The rule itself lives in
# `references/review-lifecycle.md` `## Expected effects` and `impl-guide/SKILL.md`, and
# is prospective — no live sweep demands a committed artifact be clean of it, exactly as
# the proxy-declaration rule beside it does not.
#: `exit N` and `no stdout` must be the whole part — `exit 1 was recorded for the gate`
#: is a value that mentions a status, not a status. `errored`/`command failed` carry a
#: trailing explanation by construction, so they alone admit a tail.
REFUSAL_TOKEN = re.compile(
    r"(?i)^(?:exit(?:ed)?\s+(?:status\s+)?(?P<exit>\d+)\s*$"
    r"|no\s+(?:stdout|output)\s*$"
    r"|command\s+failed\b.*$"
    r"|errored\b.*$)"
)
NO_OUTPUT_TOKEN = re.compile(
    r"(?i)^(?:no\s+(?:stdout|output)|command\s+failed|errored)\b"
)
GUIDE_VALUE_LINE = re.compile(r"^Value at emission:\s*(.*)$", re.MULTILINE)
REPORT_READING_LINE = re.compile(
    r"^\*\*Reading \(guide cell[^)]*\):\*\*\s*(.*)$", re.MULTILINE
)


def non_executing_reading_defect(card: str, value: str) -> str | None:
    """Refuse a recorded reading that says it did not run rather than what it read.

    The cell is a refusal when it is empty, or when every one of its
    comma-separated parts is a refusal token *and* at least one of them reports a
    non-zero exit or an absence of output. A value that merely contains the word
    `exit` — a printed dict, a count — is not this reader's subject, which is why
    the parts are matched whole rather than searched.
    """
    stripped = value.strip().strip("`").strip()
    if not stripped:
        return f"card {card} records an empty `Value at emission`, so nothing executed"
    body = stripped
    if body.startswith("(") and body.endswith(")"):
        body = body[1:-1].strip()
    parts = [part.strip() for part in re.split(r"[,;]", body) if part.strip()]
    matches = [REFUSAL_TOKEN.match(part) for part in parts]
    if not parts or any(match is None for match in matches):
        return None
    statuses = [
        match.group("exit")
        for match in matches
        if match is not None and match.group("exit") is not None
    ]
    non_zero = [status for status in statuses if status != "0"]
    if not non_zero and not any(NO_OUTPUT_TOKEN.match(part) for part in parts):
        return None
    quoted = f" (exit {non_zero[0]})" if non_zero else ""
    return (
        f"card {card} records `{stripped}` as its `Value at emission`, which is a "
        f"refusal and not a value{quoted}"
    )


def recorded_reading_defects(text: str) -> list[str]:
    """Every card in *text* whose recorded reading is a refusal rather than a value.

    Reads both shapes an artifact carries: a guide's own `Value at emission:` line,
    and a verification report's re-run of that same guide cell.
    """
    defects: list[str] = []
    for card, block in card_blocks(text):
        for pattern in (GUIDE_VALUE_LINE, REPORT_READING_LINE):
            for match in pattern.finditer(block):
                defect = non_executing_reading_defect(card, match.group(1))
                if defect is not None:
                    defects.append(defect)
    return defects


class NonExecutingReadingTests(unittest.TestCase):
    """OP-10 — a `Value at emission` that did not execute is refused by name."""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_report_rerun_refuses_both_halves_of_the_rule(self) -> None:
        """A verification report's re-run cells, synthetic and in the round-12 shape.

        The rule is "exited non-zero **or** printed nothing": `(exit 1, no stdout)`
        is refused with its status quoted, `(exit 0, no stdout)` is refused for the
        absent output alone, and a printed value is not. Narrowing the rule to the
        exit half alone reddens the second expectation.
        """
        report = "\n".join(
            [
                "### IMPL-1: A card whose re-run exited non-zero",
                "",
                "**Reading (guide cell, re-run at HEAD):** `(exit 1, no stdout)`",
                "",
                "### IMPL-2: A card whose re-run printed nothing",
                "",
                "**Reading (guide cell, re-run at HEAD):** `(exit 0, no stdout)`",
                "",
                "### IMPL-3: A card whose re-run printed its value",
                "",
                "**Reading (guide cell, re-run at HEAD):** ``{'present': True}``",
                "",
            ]
        )
        self.assertEqual(
            recorded_reading_defects(report),
            [
                "card IMPL-1 records `(exit 1, no stdout)` as its "
                "`Value at emission`, which is a refusal and not a value (exit 1)",
                "card IMPL-2 records `(exit 0, no stdout)` as its "
                "`Value at emission`, which is a refusal and not a value",
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_empty_cell_is_the_same_defect_with_nothing_written_in_it(self) -> None:
        defect = non_executing_reading_defect("IMPL-1", "  ")
        self.assertIsNotNone(defect)
        self.assertIn("empty", str(defect))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_zero_exit_with_output_is_a_value(self) -> None:
        self.assertIsNone(
            non_executing_reading_defect(
                "IMPL-1", "``{'harness_worktrees': 35, 'kilobytes': 2648160}``"
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_value_merely_containing_the_word_exit_is_not_a_refusal(self) -> None:
        """The reader's own negative control: a printed value is not a status."""
        for value in ("``{'exit': 1}``", "`exit 1 was recorded for the gate`", "`1`"):
            with self.subTest(value=value):
                self.assertIsNone(non_executing_reading_defect("IMPL-1", value))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_zero_exit_that_printed_nothing_is_still_a_refusal(self) -> None:
        defect = non_executing_reading_defect("IMPL-1", "`(exit 0, no stdout)`")
        self.assertIsNotNone(defect)
        self.assertIn("no stdout", str(defect))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_guides_own_value_line_is_read_too(self) -> None:
        guide = "\n".join(
            [
                "### IMPL-1: A card whose reading refused",
                "",
                READING_HEADING,
                "",
                '`python3 -c "print(1)"` — run from the repository root.',
                "",
                "Value at emission: `errored: unmatched quote`",
                "",
            ]
        )
        (defect,) = recorded_reading_defects(guide)
        self.assertIn("IMPL-1", defect)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rubric_states_the_rule_and_names_the_defect_owner(self) -> None:
        text = LIFECYCLE.read_text(encoding="utf-8")
        bullets = [
            normalized(bullet)
            for bullet in joined_bullets(
                section_outside_fences(text, "## Expected effects")
            )
            if "Value at emission" in bullet and "refusal" in bullet
        ]
        self.assertEqual(len(bullets), 1, "the rubric carries no single refusal bullet")
        self.assertRegex(bullets[0], r"(?i)defect of the finding")


# --- OP-11 (round-13 package): one helper mints every finding reference ---------------
#
# A finding reference used to be formatted by hand wherever a renderer needed one, and
# the tenth finding of a report was minted `#OP-010` instead of `#OP-10` — caught during
# the render, at the cost of a full guide re-render. The corpus count of three-digit
# references is `0` and now stays `0` for a reason rather than by luck.
FINDING_REFERENCE_FORM = "{report}#{prefix}-{number:02d}"
#: A path-qualified reference whose finding number carries a leading zero and three
#: digits. Only a `path.md#OP-0nn` resolves to anything, so a prose mention of the bad
#: shape — which the two round-13 artifacts describing this defect necessarily carry —
#: is not a reference and is not this reader's subject. The reader retains only the
#: captured ID, so one allowed path character proves the required nonempty qualifier.
THREE_DIGIT_REFERENCE = re.compile(r"[A-Za-z0-9_./-]\.md#([A-Z]{2,4}-0\d\d)")


def mint_finding_reference(report: str, number: int, prefix: str = "OP") -> str:
    """The one finding-reference form: `{report}#OP-{n:02d}`, two digits always."""
    if number < 1:
        raise ValueError(f"a finding number is positive, not {number}")
    return FINDING_REFERENCE_FORM.format(report=report, prefix=prefix, number=number)


def three_digit_reference_defects(records: list[tuple[str, str]]) -> list[str]:
    """Every path-qualified three-digit finding reference in a `(path, text)` corpus."""
    defects: list[str] = []
    for path, text in records:
        defects.extend(
            f"{path} carries the three-digit finding reference `#{reference}`"
            for reference in dict.fromkeys(THREE_DIGIT_REFERENCE.findall(text))
        )
    return defects


class FindingReferenceMintingTests(unittest.TestCase):
    """OP-11 — the two-digit form is minted once, and the corpus stays clean."""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_helper_pads_to_two_digits_and_never_to_three(self) -> None:
        report = "docs/audits/operator-findings-20260907-1003-round-13-package.md"
        self.assertEqual(mint_finding_reference(report, 9), f"{report}#OP-09")
        self.assertEqual(mint_finding_reference(report, 10), f"{report}#OP-10")
        self.assertEqual(mint_finding_reference(report, 110), f"{report}#OP-110")
        self.assertEqual(mint_finding_reference(report, 4, "IV"), f"{report}#IV-04")

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_finding_number_below_one_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            mint_finding_reference("docs/audits/report.md", 0)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_hand_formatted_shape_is_flagged_and_the_minted_one_is_not(
        self,
    ) -> None:
        report = "docs/audits/report.md"
        bad = f"**Source:** {report}#OP-010\n"
        good = f"**Source:** {mint_finding_reference(report, 10)}\n"
        self.assertEqual(
            three_digit_reference_defects([("docs/impl-guides/g.md", bad)]),
            [
                "docs/impl-guides/g.md carries the three-digit finding reference "
                "`#OP-010`"
            ],
        )
        self.assertEqual(
            three_digit_reference_defects([("docs/impl-guides/g.md", good)]), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_prose_mention_of_the_shape_is_not_a_reference(self) -> None:
        """The two round-13 artifacts describing this defect quote the bad shape."""
        prose = "the tenth finding was minted `#OP-010` instead of `#OP-10`\n"
        self.assertEqual(
            three_digit_reference_defects([("docs/audits/report.md", prose)]), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_three_digit_reader_preserves_captured_reference_semantics(self) -> None:
        first = (
            "bad first.md#OP-010; adjacent first.md#OP-010second.md#IV-011; "
            "valid valid.md#OP-10; prose #OP-012; "
            "Unicode unicode.md#EFF-0١٢; duplicate copy.md#OP-010; "
            "suffix suffix.md#CR-013.md#IV-014"
        )
        second = "the same ID remains report-local: second.md#OP-010"
        self.assertEqual(
            three_digit_reference_defects(
                [
                    ("docs/impl-guides/first.md", first),
                    ("docs/audits/second.md", second),
                ]
            ),
            [
                "docs/impl-guides/first.md carries the three-digit finding "
                "reference `#OP-010`",
                "docs/impl-guides/first.md carries the three-digit finding "
                "reference `#IV-011`",
                "docs/impl-guides/first.md carries the three-digit finding "
                "reference `#EFF-0١٢`",
                "docs/impl-guides/first.md carries the three-digit finding "
                "reference `#CR-013`",
                "docs/audits/second.md carries the three-digit finding reference "
                "`#OP-010`",
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_three_digit_reader_bounds_long_path_runs(self) -> None:
        child = (
            "import json\n"
            "from tests.test_falsifiable_card_contract import "
            "three_digit_reference_defects\n"
            'path = "docs/impl-guides/child.md"\n'
            'text = "before.md#OP-010 " + "a" * 1048576 + " after.md#IV-011"\n'
            "print(json.dumps(three_digit_reference_defects([(path, text)])))\n"
        )
        try:
            completed = subprocess.run(
                [sys.executable, "-B", "-c", child],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            observed: dict[str, object] = {
                "exit_status": completed.returncode,
                "stdout": completed.stdout,
                "error": completed.stderr,
                "timed_out": False,
            }
        except subprocess.TimeoutExpired as error:
            observed = {
                "exit_status": None,
                "stdout": error.stdout,
                "error": error.stderr,
                "timed_out": True,
            }
        self.assertEqual(
            observed,
            {
                "exit_status": 0,
                "stdout": (
                    '["docs/impl-guides/child.md carries the three-digit finding '
                    'reference `#OP-010`", "docs/impl-guides/child.md carries the '
                    'three-digit finding reference `#IV-011`"]\n'
                ),
                "error": "",
                "timed_out": False,
            },
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_lifecycle_artifact_carries_a_three_digit_reference(self) -> None:
        # One document per gate (operator decisions D2-A and D3-A): the staged
        # lifecycle artifact, else the newest committed guide or audit by its own
        # minute stamp. `impl-guide/SKILL.md` names this test as the reader of
        # `mint_finding_reference`, so its name is kept.
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked artifacts")
        subjects = gate_document_subjects(
            [
                (record, record)
                for record in records
                if record.startswith(("docs/audits/", "docs/impl-guides/"))
                and not is_pinned_fixture_document(record)
            ],
            role="lifecycle artifact under docs/audits/ or docs/impl-guides/",
            staged=staged_subject_paths(),
        )
        self.assertEqual(
            three_digit_reference_defects(
                [
                    (record, (ROOT / record).read_text(encoding="utf-8"))
                    for record, _ in subjects
                ]
            ),
            [],
        )


# --- OP-19 (round-13 package): a transcript's raw bytes are not an observable ---------
#
# The harness stores every tool result as a JSON string and escapes the quotes inside
# it, so a `Read how` that greps `agent-*.jsonl` for a quoted JSON key counts the
# transport's quoting rather than the mechanism. Measured over 940 transcripts for one
# such cell: 0 carried the bare key it required, 223 carried it escaped, 263 carried the
# schema name — and the gate it was supposed to be reading had by then run four times
# for real. `IV-08` of `…-verify-report-20260904-0305.md` is the committed fixture; its
# own cell and finding are not edited, and this rule reaches no committed row.
TRANSCRIPT_PATH = re.compile(r"(?i)agent-[^\s'\"]*\.jsonl|\.claude/projects/")
QUOTED_JSON_KEY = re.compile(r"""(?:\\?["'])[A-Za-z_][A-Za-z0-9_]*(?:\\?["'])""")


def transcript_reading_defect(cell: str) -> str | None:
    """Refuse a `Read how` that reaches its observable through transcript bytes.

    The subject is the *transport*, not the word `jsonl`: the cell is refused only
    when it reads a harness transcript path **and** matches a quoted JSON key inside
    it, which is exactly the pair the escaping breaks.
    """
    command = read_how_command(cell)
    if command is None:
        return None
    if TRANSCRIPT_PATH.search(command) is None:
        return None
    if QUOTED_JSON_KEY.search(command) is None:
        return None
    return (
        "the reading reaches its observable through a harness transcript's raw "
        "bytes, which the transport re-encodes: run the mechanism, or read the "
        "artifact the mechanism writes"
    )


class TranscriptObservableTests(unittest.TestCase):
    """OP-19 — a transcript grep measures the transport, never the mechanism."""

    IV_08_CELL = (
        "`python3 -c \"import pathlib;root=pathlib.Path('~/.claude/projects/x')"
        ".expanduser();fs=list(root.rglob('agent-*.jsonl'));"
        "print(sum(1 for f in fs if 'worker-terminal-receipt-v1' in f.read_text()"
        ' and \'\\"schema\\"\' in f.read_text()))"`'
    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_cited_cell_shape_is_flagged(self) -> None:
        defect = transcript_reading_defect(self.IV_08_CELL)
        self.assertIsNotNone(defect)
        self.assertIn("transport", str(defect))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_reading_that_runs_the_mechanism_is_not_flagged(self) -> None:
        """The negative control: the same subject, read by running the gate."""
        self.assertIsNone(
            transcript_reading_defect(
                "`python3 tools/worker_terminal_record.py --manifest m.json "
                "--terminal-records r.json --changed-inventory - "
                "--expected-base HEAD --workspace-mode isolated`"
            )
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_transcript_path_without_a_quoted_key_is_not_this_readers_subject(
        self,
    ) -> None:
        """Both halves must hold: this cell reads the transcripts and still passes.

        Counting the files themselves is not a claim about their bytes, so the
        transport's escaping cannot reach it. The pair is what makes the reader
        narrow — a rule keyed on the path alone would refuse this cell too.
        """
        cell = (
            '`python3 -c "import pathlib;'
            "print(len(list(pathlib.Path(x).rglob('agent-*.jsonl'))))\"`"
        )
        command = read_how_command(cell)
        self.assertIsNotNone(command)
        self.assertIn("agent-*.jsonl", str(command))
        self.assertIsNone(transcript_reading_defect(cell))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_rubric_states_the_rule(self) -> None:
        text = LIFECYCLE.read_text(encoding="utf-8")
        bullets = [
            normalized(bullet)
            for bullet in joined_bullets(
                section_outside_fences(text, "## Expected effects")
            )
            if re.search(r"(?i)transcript", bullet)
        ]
        self.assertEqual(len(bullets), 1, "the rubric carries no transcript bullet")
        self.assertRegex(bullets[0], r"(?i)inadmissible")
        self.assertRegex(bullets[0], r"(?i)run the mechanism")


@gate_scope(WHOLE_TREE_SCOPE)
class IvReachDeclaresItselfTests(unittest.TestCase):
    def live_template(self) -> str:
        blocks = [
            block
            for block in markdown_blocks(ROOT / "impl-verify" / "SKILL.md")
            if "## Findings (sorted by severity)" in block
        ]
        self.assertEqual(len(blocks), 1)
        return blocks[0]

    @staticmethod
    def declaration(
        reach: str = "reachable",
        trigger: str = "malformed JSON",
        evidence: str = "access log",
    ) -> str:
        return (
            f"Missing validation. Reach: {reach}; trigger: {trigger}; "
            f"evidence: {evidence}"
        )

    def assert_defect(
        self,
        identifier: str,
        problem: str,
        expected: str,
        columns: tuple[str, ...] = ("ID", "Type", "Problem"),
    ) -> None:
        (defect,) = iv_reach_defects(
            iv_findings_table(((identifier, problem),), columns=columns)
        )
        self.assertTrue(defect.startswith(f"{identifier}: "))
        self.assertIn(expected, defect)

    def test_synthetic_rows_cover_the_six_reach_defects(self) -> None:
        cases = (
            ("IV-01", "Missing validation", "declares no reach"),
            ("IV-02", self.declaration(reach="unreachable"), "unknown reach"),
            ("IV-03", self.declaration(trigger="TBD"), "no trigger"),
            ("IV-04", self.declaration(trigger=""), "no trigger"),
            ("IV-05", self.declaration(evidence="none"), "no evidence"),
            ("IV-06", self.declaration(evidence=""), "no evidence"),
            (
                "IV-07",
                f"{self.declaration()}. {self.declaration(reach='none')}",
                "declares its reach 2 times",
            ),
        )
        for identifier, problem, expected in cases:
            with self.subTest(identifier=identifier):
                self.assert_defect(identifier, problem, expected)
        self.assert_defect(
            "IV-08",
            "Missing validation",
            "has no Problem column",
            columns=("ID", "Type", "Severity"),
        )

    def test_declared_classes_and_named_problem_column_are_accepted(self) -> None:
        for reach in IV_REACH_CLASSES:
            with self.subTest(reach=reach):
                problem = self.declaration(reach, evidence="access log &#124; trace")
                report = iv_findings_table(
                    (("IV-01", problem),),
                    columns=("ID", "Problem", "Severity", "Source"),
                )
                self.assertEqual(iv_problem_cells(report), [("IV-01", problem)])
                self.assertEqual(iv_reach_defects(report), [])

    def test_pipeline_reach_is_known_and_typo_is_not(self) -> None:
        self.assertIsNone(iv_reach_declaration_defect(self.declaration("pipeline")))
        self.assert_defect(
            "IV-01", self.declaration("pipline"), "unknown reach class `pipline`"
        )

    def test_hidden_clauses_and_non_iv_rows_do_not_supply_reach(self) -> None:
        report = iv_findings_table(
            (
                (
                    "IV-01",
                    "Missing validation <!-- Reach: production; trigger: request; evidence: logs -->",
                ),
                (
                    "IV-02",
                    "Missing validation ~~Reach: production; trigger: request; evidence: logs~~",
                ),
                ("OP-01", "Informational row"),
                ("CR-01", "Review note"),
                ("EFF-01", "Outcome note"),
            )
        )
        defects = iv_reach_defects(report)
        self.assertEqual(
            [defect.split(":", 1)[0] for defect in defects], ["IV-01", "IV-02"]
        )
        self.assertTrue(all("declares no reach" in defect for defect in defects))

    def test_mutating_the_live_template_reddens_and_restoring_clears_it(self) -> None:
        template = self.live_template()
        declared = (
            "Missing input validation. First found by: review. Class: handlers "
            "validate data; sweep: `git grep -lF \"= req.body\" -- '*.ts'`; instances: 3. "
            "Reach: reachable; trigger: malformed JSON; evidence: access log"
        )
        self.assertEqual(template.count(declared), 1)
        self.assertEqual(iv_reach_defects(template), [])
        mutated = template.replace(declared, "Missing input validation", 1)
        undeclared = iv_findings_table((("IV-01", "Missing input validation"),))
        self.assertEqual(len(iv_reach_defects(undeclared)), 1)
        self.assertEqual(iv_reach_defects(mutated), iv_reach_defects(undeclared))
        restored = mutated.replace("Missing input validation", declared, 1)
        self.assertEqual(iv_reach_defects(restored), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_live_template_has_no_reach_defect(self) -> None:
        self.assertEqual(iv_reach_defects(self.live_template()), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_template_pins_the_four_reach_classes(self) -> None:
        text = normalized((ROOT / "impl-verify" / "SKILL.md").read_text())
        self.assertRegex(
            text,
            r"End each Problem cell with `Reach: \{class\}; trigger: \{input\}; "
            r"evidence: \{source\}`: `production` \(seen live\), `reachable` "
            r"\(live input exists, defect unseen\), `synthetic` \(only built or "
            r"misbehaving-agent input, or a fail-closed refusal\) or `none` "
            r"\(no runtime effect; never text an agent or tool acts on\)\.",
        )
        self.assertRegex(
            text,
            r"`pipeline` \(only the toolkit's own delivery machinery; no consumer "
            r"repository or product behaviour\)\.",
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_impl_guide_defaults_unreachable_iv_triage_to_rejected(self) -> None:
        from tests import test_report_content_contract as contract

        text = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        step_one = contract.IMPL_GUIDE_STEP_ONE.search(text)
        step_two = contract.IMPL_GUIDE_STEP_TWO.search(text)
        if step_one is None or step_two is None:
            self.fail("impl-guide Step 1 boundaries are missing")
        self.assertLess(step_one.end(), step_two.start())
        section = text[step_one.end() : step_two.start()]
        matches = list(contract.IMPL_GUIDE_TRIAGE_ITEM_SIX.finditer(section))
        self.assertEqual(len(matches), 1)
        spans = {
            child.content
            for token in contract.TABLE_MARKDOWN.parse(matches[0].group(0))
            if token.type == "inline"
            for child in token.children
            if child.type == "code_inline"
        }
        self.assertEqual(
            sorted({"Reach:", "synthetic", "none", "rejected"} - spans), []
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_falsifiability_reader_is_in_the_verification_role_gate(self) -> None:
        from tools import lifecycle_gate_dispatch as dispatch

        commands = dispatch.GATE_COMMANDS
        modules = [
            module
            for gate in dispatch._GUARD_MODULE._ROLE_GATES[
                dispatch.StagedRole.VERIFICATION
            ]
            if commands[gate].argv[2:3] == ("unittest",)
            for module in commands[gate].argv[3:]
        ]
        self.assertIn(__name__, modules)


@gate_scope(STAGED_ARTIFACT_SCOPE)
class StagedIvReachTests(unittest.TestCase):
    def test_staged_verification_reports_declare_iv_reach(self) -> None:
        staged = staged_subject_paths()
        if staged is None:
            self.skipTest("the staged gate has no bound subject")
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        subjects = [
            path
            for path in sorted(staged)
            if path.endswith(".md") and path.startswith(GUARD.ARTIFACT_ROOTS)
        ]
        defects = [
            f"{path}: {defect}"
            for path in subjects
            for defect in iv_reach_defects((target / path).read_text(encoding="utf-8"))
        ]
        self.assertEqual(defects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_non_verification_and_carried_rows_are_ignored(self) -> None:
        no_iv = iv_findings_table(
            (
                ("OP-01", "An operator finding"),
                ("CR-01", "A code review finding"),
                ("EFF-01", "An outcome finding"),
            )
        )
        guide = (
            "## Findings\n"
            "| ID | Source | Recommendation |\n|---|---|---|\n"
            "| IMPL-11 | `docs/audits/report.md#IV-12` | Add a card |\n"
        )
        implementation = (
            "# Implementation report\n\n## Card outcomes\n"
            "| Card | Finding | Outcome |\n|---|---|---|\n"
            "| IMPL-11 | `docs/audits/report.md#IV-12` | complete |\n"
        )
        carried = (
            iv_findings_table(
                (
                    (
                        "IV-01",
                        "Missing validation. Reach: production; trigger: malformed JSON; evidence: access log",
                    ),
                )
            )
            + "\n## Carried target IVs\n"
            + "| exact original report#IV-ID | exact guide#IMPL-ID |\n"
            + "|---|---|\n"
            + "| `docs/audits/old.md#IV-02` | `docs/impl-guides/old.md#IMPL-1` |\n"
        )
        for report in (no_iv, guide, implementation, carried):
            with self.subTest(report=report[:24]):
                self.assertEqual(iv_reach_defects(report), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_reader_uses_the_bound_temporary_artifact_root(self) -> None:
        record = "docs/audits/verify-report.md"
        problem = "Missing validation"
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            subprocess.run(["git", "-C", str(target), "init", "-q"], check=True)
            report_path = target / record
            report_path.parent.mkdir(parents=True)
            report_path.write_text(
                iv_findings_table((("IV-01", problem),)), encoding="utf-8"
            )
            environment = {
                "LIFECYCLE_GATE_STAGED_PATHS": json.dumps([record]),
                "LIFECYCLE_GATE_TARGET_ROOT": str(target),
            }
            with mock.patch.dict("os.environ", environment):
                reader = self.__class__()
                with self.assertRaisesRegex(AssertionError, "IV-01"):
                    reader.test_staged_verification_reports_declare_iv_reach()
                report_path.write_text(
                    iv_findings_table(
                        (
                            (
                                "IV-01",
                                "Missing validation. Reach: pipeline; trigger: toolkit delivery; evidence: delivery report",
                            ),
                        )
                    ),
                    encoding="utf-8",
                )
                reader.test_staged_verification_reports_declare_iv_reach()


CLASS_SWEEP = "grep -rn execute src"
CLASS_INSTANCES = ("src/a.py:2", "src/b.py:2", "src/c.py:2")


def class_finding_report(
    clause: str,
    read_how: str,
    value: str,
    *,
    identifier: str = "CR-01",
    path: str = "docs/audits/r.md",
    first_found_by: str = "First found by: review. ",
) -> str:
    return (
        "## Findings\n"
        "| ID | Severity | Location | Problem |\n"
        "|---|---|---|---|\n"
        f"| {identifier} | med. | `src/a.py` | f-string SQL. {first_found_by}{clause} |\n"
        "\n## Expected effects\n"
        "| Finding | Observable | Read how | Value at emission |\n"
        "|---|---|---|---|\n"
        f"| `{path}#{identifier}` | f-string queries | {read_how} | {value} |\n"
    )


def class_guide(
    source_refs: tuple[str, ...], scope: str, definition_of_done: str
) -> str:
    refs = ", ".join(f"`{ref}`" for ref in source_refs)
    return (
        "## Cards\n"
        "### IMPL-1: fix\n"
        f"**Source:** {refs}\n"
        f"#### Scope\n- Files: {scope}\n"
        f"#### Definition of Done\n- [ ] {definition_of_done}\n"
        "## Waves\n"
    )


def class_implementation_report(
    value: str | None,
    new_instances: str | None,
    *,
    sweep: str = CLASS_SWEEP,
    finding_ref: str = "docs/audits/r.md#CR-01",
) -> str:
    lines = [
        "## Card results",
        "| Card | Outcome | Evidence |",
        "|---|---|---|",
        "| `g.md#IMPL-1` | implemented | x |",
        "",
        "## Class sweeps",
        "| Card | Finding | Sweep | Value at result | New instances |",
        "|---|---|---|---|---|",
    ]
    if value is not None and new_instances is not None:
        lines.append(
            f"| `g.md#IMPL-1` | `{finding_ref}` | `{sweep}` | "
            f"{value} | {new_instances} |"
        )
    return "\n".join(lines)


def class_verification_report(
    outcome: str,
    control: tuple[str, str, str] | None,
    *,
    finding_ref: str = "docs/audits/r.md#CR-01",
) -> str:
    lines = [
        "## Card verification",
        "| Card | Outcome | Evidence |",
        "|---|---|---|",
        f"| `g.md#IMPL-1` | {outcome} | x |",
    ]
    if control is not None:
        sibling, now, with_sibling = control
        lines.extend(
            [
                "",
                "## Class negative controls",
                "| Finding | Card | Planted sibling | Value now | Value with sibling |",
                "|---|---|---|---|---|",
                f"| `{finding_ref}` | `g.md#IMPL-1` | {sibling} | "
                f"{now} | {with_sibling} |",
            ]
        )
    return "\n".join(lines)


@gate_scope(WHOLE_TREE_SCOPE)
class FindingClassReaderTests(unittest.TestCase):
    """OP-01..03 — visible class declarations bind effects, cards and controls."""

    def source(
        self,
        clause: str,
        value: str,
        *,
        path: str = "docs/audits/r.md",
        read_how: str | None = None,
        first_found_by: str = "First found by: review. ",
    ) -> str:
        return class_finding_report(
            clause,
            read_how or f"`{CLASS_SWEEP}`",
            value,
            path=path,
            first_found_by=first_found_by,
        )

    def test_op01_fixtures_pin_each_reader_value(self) -> None:
        paths = ", ".join(f"`{path}`" for path in CLASS_INSTANCES)
        two_paths = ", ".join(f"`{path}`" for path in CLASS_INSTANCES[1:])
        clause = (
            f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; "
            "instances: 3"
        )
        full_value = f"3 instances: {paths}; target: 0"
        reports = {
            "instance_only": self.source(
                "", "1", read_how="`grep -c execute src/a.py`"
            ),
            "class_effect_one_instance": class_finding_report(
                clause, "`grep -c execute src/a.py`", full_value
            ),
            "count_mismatch": self.source(
                clause, f"2 instances: {two_paths}; target: 0"
            ),
            "no_target": self.source(clause, f"3 instances: {paths}"),
            "class_wide": self.source(clause, full_value),
            "exceptions": self.source(
                clause,
                f"3 instances: {paths}; target: 1 exceptions: `src/c.py:2` (a frozen migration)",
            ),
            "singular": class_finding_report(
                "Class: singular — the one CLI entry point",
                "`grep -c main src/cli.py`",
                "1",
            ),
            "singular_no_reason": class_finding_report(
                "Class: singular —", "`grep -c main src/cli.py`", "1"
            ),
            "iv_unclassed": class_finding_report(
                "", "`grep -c execute src/a.py`", "1", identifier="IV-01"
            ),
            "op_row": class_finding_report(
                "", "`grep -c execute src/a.py`", "1", identifier="OP-01"
            ),
            "hidden_clause": self.source(f"<!-- {clause} -->", full_value),
        }
        expected = {
            "instance_only": True,
            "class_effect_one_instance": True,
            "count_mismatch": True,
            "no_target": True,
            "class_wide": False,
            "exceptions": False,
            "singular": False,
            "singular_no_reason": True,
            "iv_unclassed": True,
            "op_row": False,
            "hidden_clause": True,
        }
        self.assertEqual(
            {
                name: bool(report_preflight.finding_class_errors(text))
                for name, text in reports.items()
            },
            expected,
        )
        declared, errors = report_preflight.finding_classes(reports["class_wide"])
        self.assertEqual(errors, [])
        self.assertEqual(
            declared["CR-01"],
            report_preflight.FindingClass(
                "SQL is built by string formatting",
                CLASS_SWEEP,
                3,
                False,
                None,
                CLASS_INSTANCES,
                0,
                (),
            ),
        )

    def test_class_reader_refuses_duplicate_clauses_and_invalid_effects(self) -> None:
        clause = (
            f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; "
            "instances: 3"
        )
        paths = ", ".join(f"`{path}`" for path in CLASS_INSTANCES)
        good_value = f"3 instances: {paths}; target: 0"
        cases = {
            "duplicate clause": (
                self.source(f"{clause} {clause}", good_value),
                "CR-01: declares 2 Class clauses; expected exactly one",
            ),
            "missing invariant": (
                self.source(
                    f"Class:  ; sweep: `{CLASS_SWEEP}`; instances: 3", good_value
                ),
                "CR-01: Class clause needs a non-placeholder invariant, sweep and positive count",
            ),
            "missing sweep": (
                self.source(
                    "Class: SQL is built by string formatting; instances: 3", good_value
                ),
                "CR-01: Class clause needs an invariant, sweep and instance count",
            ),
            "effect omits sweep": (
                self.source(clause, good_value, read_how="`grep -c execute src/a.py`"),
                "CR-01: expected-effect Read how does not contain its sweep",
            ),
            "unbackticked paths": (
                self.source(
                    clause,
                    f"3 instances: {', '.join(CLASS_INSTANCES)}; target: 0",
                ),
                "CR-01: Value at emission does not list backticked paths",
            ),
            "unlisted exception": (
                self.source(
                    clause,
                    f"3 instances: {paths}; target: 1 exceptions: `src/z.py:2` (a frozen migration)",
                ),
                "CR-01: target must equal its named, justified listed exceptions",
            ),
            "target without exceptions": (
                self.source(clause, f"3 instances: {paths}; target: 1"),
                "CR-01: nonzero target needs named listed exceptions",
            ),
            "zero target with exceptions": (
                self.source(
                    clause,
                    f"3 instances: {paths}; target: 0 exceptions: `src/c.py:2` (a frozen migration)",
                ),
                "CR-01: target 0 cannot carry named exceptions",
            ),
            "iv clause after reach": (
                class_finding_report(
                    clause,
                    f"`{CLASS_SWEEP}`",
                    good_value,
                    identifier="IV-01",
                ).replace(
                    f"{clause}",
                    f"Reach: reachable; trigger: sample; evidence: test. {clause}",
                ),
                "IV-01: Class clause must precede Reach: in the Problem cell",
            ),
        }
        for name, (report, expected) in cases.items():
            with self.subTest(name=name):
                self.assertEqual(
                    report_preflight.finding_class_errors(report), [expected]
                )

    def test_first_found_by_clause_is_known_unique_visible_and_precedes_iv_reach(
        self,
    ) -> None:
        clause = "Class: singular — one named issue"
        cases = {
            "missing": (
                self.source(clause, "1", first_found_by=""),
                ["CR-01: declares no First found by clause"],
            ),
            "doubled": (
                self.source(
                    clause,
                    "1",
                    first_found_by="First found by: review. First found by: matrix. ",
                ),
                ["CR-01: declares 2 First found by clauses; expected exactly one"],
            ),
            "unknown": (
                self.source(clause, "1", first_found_by="First found by: consumers. "),
                ["CR-01: First found by clause names an unknown word"],
            ),
            "evidence suffix": (
                self.source(
                    clause, "1", first_found_by="First found by: review — reviewer. "
                ),
                [],
            ),
            "iv outside problem": (
                class_finding_report(
                    clause,
                    f"`{CLASS_SWEEP}`",
                    "1",
                    identifier="IV-01",
                    first_found_by="",
                ).replace(
                    "`src/a.py` | f-string SQL.",
                    "First found by: review. `src/a.py` | f-string SQL.",
                ),
                [
                    "IV-01: First found by clause must precede Reach: in the Problem cell"
                ],
            ),
            "iv after reach": (
                class_finding_report(
                    clause,
                    f"`{CLASS_SWEEP}`",
                    "1",
                    identifier="IV-01",
                    first_found_by="",
                ).replace(
                    f"{clause} |",
                    f"{clause}; Reach: reachable; trigger: sample; evidence: test; "
                    "First found by: review. |",
                ),
                [
                    "IV-01: First found by clause must precede Reach: in the Problem cell"
                ],
            ),
            "html comment": (
                self.source(
                    clause,
                    "1",
                    first_found_by="<!-- First found by: review --> ",
                ),
                ["CR-01: declares no First found by clause"],
            ),
            "operator row": (
                class_finding_report(
                    clause,
                    f"`{CLASS_SWEEP}`",
                    "1",
                    identifier="OP-01",
                    first_found_by="",
                ),
                [],
            ),
        }
        for name, (report, expected) in cases.items():
            with self.subTest(name=name):
                self.assertEqual(
                    report_preflight.finding_class_errors(report), expected
                )

        report = (
            "## Findings\n"
            "| ID | Severity | Location | Problem |\n"
            "|---|---|---|---|\n"
            "| CR-01 | med. | `src/a.py` | First found by: matrix. "
            "Class: singular — first row |\n"
            "| CR-02 | med. | `src/b.py` | Class: singular — second row |\n"
        )
        self.assertEqual(
            report_preflight.finding_class_errors(report),
            ["CR-02: declares no First found by clause"],
        )

    def test_prior_fix_clauses_follow_the_consumer_row_grammar(self) -> None:
        class_clause = "Class: singular — one named issue"
        relation = (
            "Prior fix: `docs/audits/previous.md#CR-02` — c: "
            '"new instance the fix did not sweep". '
        )
        census = "Prior fix: none found — `grep -rn previous docs/audits`. "
        consumer = "First found by: consumer — v163. "
        swept = f"Class: one named issue; sweep: `{CLASS_SWEEP}`; instances: 1"
        swept_value = "1 instances: `src/a.py:2`; target: 0"
        cases = {
            "consumer without prior fix": (
                self.source(class_clause, "1", first_found_by=consumer),
                ["CR-01: consumer finding requires a Prior fix clause"],
            ),
            "consumer with relation": (
                self.source(relation + swept, swept_value, first_found_by=consumer),
                [],
            ),
            "invalid relation letter": (
                self.source(
                    'Prior fix: `docs/audits/previous.md#CR-02` — z: "quote". '
                    + class_clause,
                    "1",
                    first_found_by=consumer,
                ),
                ["CR-01: Prior fix clause needs a ref, relation letter and quote"],
            ),
            "two prior relations": (
                self.source(
                    relation + "Prior fix: `docs/audits/older.md#LCR-01` — a: "
                    '"the earlier fix did not fix this". ' + swept,
                    swept_value,
                    first_found_by=consumer,
                ),
                [],
            ),
            "none found with census": (
                self.source(census + class_clause, "1", first_found_by=consumer),
                [],
            ),
            "none found without census": (
                self.source(
                    "Prior fix: none found; " + class_clause,
                    "1",
                    first_found_by=consumer,
                ),
                ["CR-01: Prior fix: none found needs a backticked census command"],
            ),
            "none found cannot be combined": (
                self.source(
                    census + relation + swept,
                    swept_value,
                    first_found_by=consumer,
                ),
                ["CR-01: Prior fix: none found must be the only clause"],
            ),
            "review without prior fix": (
                self.source(class_clause, "1"),
                [],
            ),
            "missing origin word": (
                self.source(
                    class_clause,
                    "1",
                    first_found_by="First found by: . ",
                ),
                ["CR-01: First found by clause names an unknown word"],
            ),
            "first origin decides": (
                self.source(
                    class_clause,
                    "1",
                    first_found_by="First found by: review. First found by: consumer. ",
                ),
                ["CR-01: declares 2 First found by clauses; expected exactly one"],
            ),
            "hidden html comment": (
                self.source(
                    f"<!-- {relation} -->" + class_clause,
                    "1",
                    first_found_by=consumer,
                ),
                ["CR-01: consumer finding requires a Prior fix clause"],
            ),
            "struck-through clause": (
                self.source(
                    f"~~{relation}~~" + class_clause,
                    "1",
                    first_found_by=consumer,
                ),
                ["CR-01: consumer finding requires a Prior fix clause"],
            ),
        }

        iv_before_reach = class_finding_report(
            relation + swept,
            f"`{CLASS_SWEEP}`",
            swept_value,
            identifier="IV-01",
            first_found_by=consumer,
        ).replace(
            f"{swept} |",
            f"{swept}; Reach: reachable; trigger: sample; evidence: test |",
        )
        cases["iv consumer without prior fix"] = (
            class_finding_report(
                class_clause,
                f"`{CLASS_SWEEP}`",
                "1",
                identifier="IV-01",
                first_found_by=consumer,
            ).replace(
                f"{class_clause} |",
                f"{class_clause}; Reach: reachable; trigger: sample; evidence: test |",
            ),
            ["IV-01: consumer finding requires a Prior fix clause"],
        )
        cases["iv relation before reach"] = (iv_before_reach, [])
        cases["iv relation after reach"] = (
            class_finding_report(
                swept
                + "; Reach: reachable; trigger: sample; evidence: test; "
                + relation,
                f"`{CLASS_SWEEP}`",
                swept_value,
                identifier="IV-01",
                first_found_by=consumer,
            ),
            ["IV-01: Prior fix clause must precede Reach: in the Problem cell"],
        )

        for name, (report, expected) in cases.items():
            with self.subTest(name=name):
                self.assertEqual(
                    report_preflight.finding_class_errors(report), expected
                )

    def test_no_row_is_both_singular_and_related_to_an_earlier_fix(self) -> None:
        singular = "Class: singular — one named issue"
        swept = f"Class: one named issue; sweep: `{CLASS_SWEEP}`; instances: 1"

        def read(
            identifier: str, clauses: str
        ) -> tuple[dict[str, report_preflight.FindingClass], list[str]]:
            return report_preflight.finding_classes(
                class_finding_report(
                    clauses,
                    f"`{CLASS_SWEEP}`",
                    "1 instances: `src/a.py:2`; target: 0",
                    identifier=identifier,
                )
            )

        for prefix in report_preflight.CLASS_ROW_PREFIXES:
            identifier = f"{prefix}01"
            for letter in "abc":
                relation = (
                    f'Prior fix: `docs/audits/previous.md#CR-02` — {letter}: "quote". '
                )
                with self.subTest(identifier=identifier, letter=letter):
                    declared, errors = read(identifier, relation + singular)
                    # Reported beside the declaration, never instead of it.
                    self.assertTrue(declared[identifier].singular)
                    (error,) = errors
                    self.assertEqual(error.split(":")[0], identifier)
                    self.assertIn("sweep:", error)
                    declared, errors = read(identifier, relation * 2 + swept)
                    self.assertEqual(errors, [])
                    self.assertEqual(declared[identifier].instances, 1)
            census = "Prior fix: none found — `git log --oneline`. "
            relation = 'Prior fix: `docs/audits/previous.md#CR-02` — c: "quote". '
            for name, clauses in (
                ("none found", census),
                ("hidden in a comment", f"<!-- {relation} -->"),
                ("struck through", f"~~{relation}~~"),
            ):
                with self.subTest(identifier=identifier, name=name):
                    self.assertEqual(read(identifier, clauses + singular)[1], [])
            with self.subTest(identifier=identifier, name="malformed relation"):
                malformed = relation.replace("— c:", "— z:")
                self.assertEqual(len(read(identifier, malformed + singular)[1]), 1)

    def test_op02_fixtures_pin_card_and_writer_results(self) -> None:
        scope_all = ", ".join(f"`{path.split(':', 1)[0]}`" for path in CLASS_INSTANCES)
        class_source = self.source(
            f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; instances: 3",
            f"3 instances: {', '.join(f'`{path}`' for path in CLASS_INSTANCES)}; target: 0",
        )
        singular_source = class_finding_report(
            "Class: singular — the one CLI entry point",
            "`grep -c main src/cli.py`",
            "1",
            path="docs/audits/s.md",
        )
        sources = {
            "docs/audits/r.md": class_source,
            "docs/audits/s.md": singular_source,
        }
        sweep = f"`{CLASS_SWEEP}`"
        guides = {
            "card_one_instance": class_guide(
                ("docs/audits/r.md#CR-01",), "`src/a.py`", f"run {sweep} and read 0"
            ),
            "card_no_sweep": class_guide(
                ("docs/audits/r.md#CR-01",), scope_all, "tests pass"
            ),
            "card_class_wide": class_guide(
                ("docs/audits/r.md#CR-01",), scope_all, f"run {sweep} and read 0"
            ),
            "card_singular_source": class_guide(
                ("docs/audits/s.md#CR-01",), "`src/cli.py`", "tests pass"
            ),
        }
        expected_guides = {
            "card_one_instance": True,
            "card_no_sweep": True,
            "card_class_wide": False,
            "card_singular_source": False,
        }
        self.assertEqual(
            {
                name: bool(report_preflight.class_card_errors(guide, sources))
                for name, guide in guides.items()
            },
            expected_guides,
        )

        two_sources = class_guide(
            ("docs/audits/r.md#CR-01", "docs/audits/x.md#CR-01"),
            "`src/a.py`",
            f"run {sweep} and read 0",
        )
        errors = report_preflight.class_card_errors(
            two_sources,
            {
                **sources,
                "docs/audits/x.md": class_source.replace(
                    "docs/audits/r.md", "docs/audits/x.md"
                ),
            },
        )
        self.assertEqual(
            sorted(
                path.rsplit("/", 1)[1]
                for path in ("docs/audits/r.md", "docs/audits/x.md")
                if any(identity(path) in error for error in errors)
            ),
            ["r.md", "x.md"],
        )
        self.assertEqual(
            report_preflight.class_card_errors(guides["card_class_wide"], {}),
            [f"IMPL-1: cited source {identity('docs/audits/r.md')} is not readable"],
        )

        exception_source = class_source.replace(
            "docs/audits/r.md", "docs/audits/x.md"
        ).replace(
            "; target: 0", "; target: 1 exceptions: `src/c.py:2` (a frozen migration)"
        )
        exception_guide = class_guide(
            ("docs/audits/x.md#CR-01",),
            scope_all,
            f"run {sweep} and read 1",
        )
        at_target = class_implementation_report(
            "1 instance: `src/c.py:2`",
            "none",
            finding_ref="docs/audits/x.md#CR-01",
        )
        off_target = class_implementation_report(
            "2 instances",
            "none",
            finding_ref="docs/audits/x.md#CR-01",
        )
        self.assertEqual(
            report_preflight.class_sweep_errors(
                at_target,
                role="implementation",
                guide_text=exception_guide,
                sources={"docs/audits/x.md": exception_source},
            ),
            [],
        )
        self.assertTrue(
            report_preflight.class_sweep_errors(
                off_target,
                role="implementation",
                guide_text=exception_guide,
                sources={"docs/audits/x.md": exception_source},
            )
        )

        implementation_reports = {
            "impl_no_row": class_implementation_report(None, None),
            "impl_one_fixed": class_implementation_report(
                f"2 instances: `{CLASS_INSTANCES[1]}`, `{CLASS_INSTANCES[2]}`", "none"
            ),
            "impl_reported": class_implementation_report(
                f"2 instances: `{CLASS_INSTANCES[1]}`, `{CLASS_INSTANCES[2]}`",
                f"reported: `{CLASS_INSTANCES[1]}`, `{CLASS_INSTANCES[2]}`",
            ),
            "impl_bad_outcome": class_implementation_report("0 instances", "?"),
            "impl_class_wide": class_implementation_report("0 instances", "none"),
        }
        expected_reports = {
            "impl_no_row": True,
            "impl_one_fixed": True,
            "impl_reported": False,
            "impl_bad_outcome": True,
            "impl_class_wide": False,
        }
        guide = guides["card_class_wide"]
        self.assertEqual(
            {
                name: bool(
                    report_preflight.class_sweep_errors(
                        text,
                        role="implementation",
                        guide_text=guide,
                        sources=sources,
                    )
                )
                for name, text in implementation_reports.items()
            },
            expected_reports,
        )
        wrong_sweep = class_implementation_report(
            "0 instances", "none", sweep="grep -rn another src"
        )
        self.assertEqual(
            report_preflight.class_sweep_errors(
                wrong_sweep,
                role="implementation",
                guide_text=guide,
                sources=sources,
            ),
            [
                "IMPL-1: Class sweeps row does not record sweep for "
                f"{identity('docs/audits/r.md')}#CR-01"
            ],
        )

    def test_op03_fixtures_pin_verified_controls_and_exception_targets(self) -> None:
        paths = ", ".join(f"`{path}`" for path in CLASS_INSTANCES)
        source = self.source(
            f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; instances: 3",
            f"3 instances: {paths}; target: 0",
        )
        guide = class_guide(
            ("docs/audits/r.md#CR-01",),
            ", ".join(f"`{path.split(':', 1)[0]}`" for path in CLASS_INSTANCES),
            f"run `{CLASS_SWEEP}` and read 0",
        )
        sources = {"docs/audits/r.md": source}
        controls = {
            "verified_no_control": class_verification_report("verified", None),
            "verified_one_instance_fix": class_verification_report(
                "verified",
                (
                    "`src/d.py:1`",
                    f"2 instances: `{CLASS_INSTANCES[1]}`, `{CLASS_INSTANCES[2]}`",
                    "3 instances",
                ),
            ),
            "verified_no_flip": class_verification_report(
                "verified", ("`src/d.py:1`", "0 instances", "0 instances")
            ),
            "verified_no_plant": class_verification_report(
                "verified", ("none", "0 instances", "1 instance")
            ),
            "partial_one_instance_fix": class_verification_report(
                "partial",
                (
                    "`src/d.py:1`",
                    f"2 instances: `{CLASS_INSTANCES[1]}`, `{CLASS_INSTANCES[2]}`",
                    "3 instances",
                ),
            ),
            "verified_class_wide": class_verification_report(
                "verified", ("`src/d.py:1`", "0 instances", "1 instance: `src/d.py:1`")
            ),
        }
        expected = {
            "verified_no_control": True,
            "verified_one_instance_fix": True,
            "verified_no_flip": True,
            "verified_no_plant": True,
            "partial_one_instance_fix": False,
            "verified_class_wide": False,
        }
        self.assertEqual(
            {
                name: bool(
                    report_preflight.class_sweep_errors(
                        text, role="verification", guide_text=guide, sources=sources
                    )
                )
                for name, text in controls.items()
            },
            expected,
        )

        exception_source = self.source(
            f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; instances: 3",
            f"3 instances: {paths}; target: 1 exceptions: `src/c.py:2` (a frozen migration)",
            path="docs/audits/x.md",
        )
        exception_sources = {"docs/audits/x.md": exception_source}
        exception_guide = class_guide(
            ("docs/audits/x.md#CR-01",),
            ", ".join(f"`{path.split(':', 1)[0]}`" for path in CLASS_INSTANCES),
            f"run `{CLASS_SWEEP}` and read 1",
        )
        exception_verified = class_verification_report(
            "verified",
            ("`src/d.py:1`", "1 instance: `src/c.py:2`", "2 instances"),
            finding_ref="docs/audits/x.md#CR-01",
        )
        exception_zero_now = class_verification_report(
            "verified",
            ("`src/d.py:1`", "0 instances", "1 instance"),
            finding_ref="docs/audits/x.md#CR-01",
        )
        self.assertEqual(
            report_preflight.class_sweep_errors(
                exception_verified,
                role="verification",
                guide_text=exception_guide,
                sources=exception_sources,
            ),
            [],
        )
        self.assertEqual(
            report_preflight.class_sweep_errors(
                exception_zero_now,
                role="verification",
                guide_text=exception_guide,
                sources=exception_sources,
            ),
            [],
        )
        self.assertEqual(
            [],
            report_preflight.class_sweep_errors(
                class_implementation_report(
                    "0 instances", "none", finding_ref="docs/audits/x.md#CR-01"
                ),
                guide_text=exception_guide,
                sources=exception_sources,
            ),
        )
        for value in ("1 instance", "1 instance: `src/other.py:2`"):
            with self.subTest(value=value):
                self.assertTrue(
                    report_preflight.class_sweep_errors(
                        exception_verified.replace("1 instance: `src/c.py:2`", value),
                        role="verification",
                        guide_text=exception_guide,
                        sources=exception_sources,
                    )
                )
        # The CR-20 case: the operator kept both instances and had the documents name
        # them. The target no longer binds; the sweep must still see a new sibling.
        for with_sibling, accepted in (("3 instances", True), ("2 instances", False)):
            with self.subTest(with_sibling=with_sibling):
                report = class_verification_report(
                    "verified",
                    ("`src/d.py:1`", "2 instances", with_sibling),
                    finding_ref="docs/audits/x.md#CR-01",
                )
                read = partial(
                    report_preflight.class_sweep_errors,
                    report,
                    role="verification",
                    guide_text=exception_guide,
                    sources=exception_sources,
                )
                self.assertTrue(read())
                errors = read(narrowed=["docs/audits/x.md#CR-01"])
                self.assertEqual(accepted, not errors, errors)


@gate_scope(WHOLE_TREE_SCOPE)
class FindingClassTemplateTests(unittest.TestCase):
    TEMPLATES = {
        "extended-code-review/SKILL.md": ("CR-01", "CR-02", "CR-03"),
        "references/toolkit-defect-report.md": ("CR-01", "CR-02", "CR-03"),
        "redo-code-review/SKILL.md": ("CR-01",),
        "latest-changes-review/SKILL.md": ("LCR-01", "LCR-02", "LCR-03"),
        "tests-review/SKILL.md": ("CR-01", "CR-02", "CR-03"),
        "impl-verify/SKILL.md": ("IV-01", "IV-02", "IV-03"),
    }

    @staticmethod
    def fenced_blocks(text: str) -> list[str]:
        from markdown_it import MarkdownIt

        return [
            token.content
            for token in MarkdownIt("commonmark").parse(text)
            if token.type == "fence"
        ]

    def test_each_worked_block_declares_all_rows_and_one_removed_clause_reddens(
        self,
    ) -> None:
        redo_rows: list[str] = []
        for path, expected_ids in self.TEMPLATES.items():
            with self.subTest(path=path):
                text = (ROOT / path).read_text(encoding="utf-8")
                blocks = [
                    block
                    for block in self.fenced_blocks(text)
                    if "## Findings" in block and "## Expected effects" in block
                ]
                self.assertEqual(
                    len(blocks), 1, f"{path} worked report block is not unique"
                )
                rows = report_preflight._finding_rows(blocks[0])
                identifiers = [
                    identifier
                    for identifier, _ in rows
                    if identifier.startswith(("CR-", "LCR-", "IV-"))
                ]
                self.assertEqual(
                    len(identifiers),
                    len(expected_ids),
                    f"{path} block row count changed",
                )
                self.assertEqual(identifiers, list(expected_ids))
                declarations, errors = report_preflight.finding_classes(blocks[0])
                self.assertEqual(set(declarations), set(expected_ids))
                self.assertEqual(errors, [])
                self.assertEqual(report_preflight.finding_class_errors(blocks[0]), [])

                row = next(
                    line
                    for line in blocks[0].splitlines()
                    if line.startswith(f"| {expected_ids[0]} |")
                )
                mutated = blocks[0].replace(
                    row, re.sub(r"Class:.*?; instances: \d+", "", row, count=1), 1
                )
                self.assertNotEqual(mutated, blocks[0])
                self.assertTrue(
                    any(
                        error.startswith(f"{expected_ids[0]}:")
                        for error in report_preflight.finding_class_errors(mutated)
                    )
                )
                if path == "redo-code-review/SKILL.md":
                    redo_rows = [
                        line
                        for line in blocks[0].splitlines()
                        if line.startswith("| CR-01 |")
                    ]
        self.assertEqual(len(redo_rows), 2)
        self.assertTrue(all("Class:" in row for row in redo_rows))
        self.assertEqual(
            sum(
                1
                for path in self.TEMPLATES
                for line in (ROOT / path).read_text(encoding="utf-8").splitlines()
                if line.startswith(("| CR-0", "| LCR-0", "| IV-0"))
                and "Class:" not in line
            ),
            0,
        )


# v146 CR-02: a shipped template's table rows carry as many cells as their header, and
# a worked class sweep prints the form its own `Value at emission` lists. Three instances
# shipped unread: pragmatic-review's CR-03 row (nine cells under an eight-column
# header), its CR-03 sweep (`grep -n` over one file prints `N:`, never `path:N`) and
# impl-verify's IV-01 sweep (`grep -rL` prints paths beside a `path:line` value).
TEMPLATE_TABLE_DOCUMENTS = ("*/SKILL.md", "references/*.md")


def _template_table_line(line: str) -> bool:
    return line.strip().startswith("|")


def _template_delimiter(line: str) -> bool:
    return _template_table_line(line) and set(line.strip()) <= set("|-: ")


def _template_cells(line: str) -> int:
    body = line.strip().replace("\\|", "").removeprefix("|").removesuffix("|")
    return len(body.split("|"))


def sweep_printed_form(sweep: str) -> str | None:
    """What a sweep prints per instance: `path`, `path:line`, `line`, or None if unread.

    Only `git ls-files`, `git grep` and `grep` are judged. `grep -l`/`-L` print a path;
    `grep -n` prints `path:line` when `-H`, `-r`/`-R` or a second file operand names the
    file, and a bare `N:` otherwise. `git grep` always names the file. Any other command
    is left unjudged, never guessed.
    """
    try:
        argv = shlex.split(sweep)
    except ValueError:
        return None
    if argv[:2] == ["git", "ls-files"]:
        return "path"
    if argv[:2] == ["git", "grep"]:
        short = set("".join(w[1:] for w in argv[2:] if re.match("-[^-]", w)))
        if short & set("lL"):
            return "path"
        return "path:line" if "n" in short else None
    if not argv or argv[0] != "grep":
        return None
    flags = set("".join(word[1:] for word in argv[1:] if word.startswith("-")))
    operands = [word for word in argv[1:] if not word.startswith("-")]
    if flags & set("lL"):
        return "path"
    if "n" not in flags:
        return None
    return "path:line" if flags & set("HrR") or len(operands) > 2 else "line"


def listed_value_form(listed: tuple[str, ...]) -> str:
    """The form a `Value at emission` population lists its instances in."""
    numbered = [re.search(r":\d+$", item) is not None for item in listed]
    if all(numbered):
        return "path:line"
    return "mixed" if any(numbered) else "path"


def template_table_shape_defects(root: Path = ROOT) -> list[str]:
    """`path:line` of every template row off its header or worked sweep off its value."""
    from markdown_it import MarkdownIt

    documents = sorted(
        {path for pattern in TEMPLATE_TABLE_DOCUMENTS for path in root.glob(pattern)}
    )
    defects: list[str] = []
    for path in documents:
        record = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        lines = text.split("\n")
        start: int | None = None
        for index, line in enumerate(lines):
            if not _template_table_line(line):
                start = None
                continue
            if start is None:
                start = index
                continue
            if _template_delimiter(line) or not _template_delimiter(lines[start + 1]):
                continue
            if _template_cells(line) != _template_cells(lines[start]):
                defects.append(f"{record}:{index + 1}")
        for token in MarkdownIt("commonmark").parse(text):
            if (
                token.type != "fence"
                or token.map is None
                or "## Expected effects" not in token.content
            ):
                continue
            declarations, _errors = report_preflight.finding_classes(token.content)
            block = token.content.split("\n")
            for identifier, declaration in declarations.items():
                if not declaration.sweep or not declaration.listed_instances:
                    continue
                printed = sweep_printed_form(declaration.sweep)
                if printed in (None, listed_value_form(declaration.listed_instances)):
                    continue
                defects.extend(
                    f"{record}:{token.map[0] + 2 + offset}"
                    for offset, row in enumerate(block)
                    if row.startswith("|") and f"#{identifier}`" in row
                )
    return defects


@gate_scope(WHOLE_TREE_SCOPE)
class TemplateTableShapeTests(unittest.TestCase):
    WORKED = (
        "## Findings\n\n"
        "| ID | Area | Severity | Location | Problem |\n"
        "|----|------|----------|----------|---------|\n"
        "| CR-01 | 1 | ⚠️ med. | `src/a.ts` | missing. First found by: review. Class: handlers validate; "
        'sweep: `grep -rL "validate" src`; instances: 2 |\n'
        "| CR-02 | 1 | ⚠️ med. | `src/a.ts` | eager. First found by: review. Class: parsers load lazily; "
        'sweep: `grep -n "parser" src/a.ts`; instances: 2 |\n'
        "| CR-03 | 1 | ⚠️ med. | `src/a.ts` | literal. First found by: review. Class: no day literal; "
        'sweep: `grep -rn "86400" src`; instances: 2 |\n'
        "| CR-04 | 1 | ⚠️ med. | `src/a.ts` | legacy. First found by: review. Class: no legacy module; "
        "sweep: `git ls-files 'src/legacy/*'`; instances: 2 |\n\n"
        "## Expected effects\n\n"
        "| Finding | Observable | Read how | Value at emission |\n"
        "|---|---|---|---|\n"
        "| `docs/audits/r.md#CR-01` | unvalidated handlers | "
        '`grep -rL "validate" src` | 2 instances: `src/a.ts:4`, `src/b.ts:9`; target: 0 |\n'
        "| `docs/audits/r.md#CR-02` | eager parsers | "
        '`grep -n "parser" src/a.ts` | 2 instances: `src/a.ts:3`, `src/a.ts:8`; target: 0 |\n'
        "| `docs/audits/r.md#CR-03` | day literals | "
        '`grep -rn "86400" src` | 2 instances: `src/a.ts:1`, `src/b.ts:2`; target: 0 |\n'
        "| `docs/audits/r.md#CR-04` | legacy modules | "
        "`git ls-files 'src/legacy/*'` | 2 instances: `src/legacy/a.ts`, "
        "`src/legacy/b.ts`; target: 0 |\n"
    )

    def fixture(self, text: str) -> Path:
        directory = tempfile.TemporaryDirectory(prefix="template-shape-")
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "demo").mkdir()
        (root / "demo" / "SKILL.md").write_text(text, encoding="utf-8")
        return root

    def test_shipped_templates_have_no_row_off_its_header_or_sweep_off_its_value(
        self,
    ) -> None:
        self.assertEqual(template_table_shape_defects(), [])

    def test_a_row_with_an_extra_or_a_missing_cell_is_named_by_its_line(self) -> None:
        root = self.fixture(
            "intro\n\n| A | B | C |\n|---|---|---|\n| 1 | 2 | 3 |\n"
            "| 1 | 2 | 3 | 4 |\n| 1 | 2 |\n| `a\\|b` | 2 | 3 |\n\n| no | table |\n"
        )
        self.assertEqual(
            template_table_shape_defects(root), ["demo/SKILL.md:6", "demo/SKILL.md:7"]
        )

    def test_a_worked_sweep_off_its_value_form_is_named_by_its_effect_row(
        self,
    ) -> None:
        declarations, errors = report_preflight.finding_classes(self.WORKED)
        self.assertEqual(
            (sorted(declarations), errors), (["CR-01", "CR-02", "CR-03", "CR-04"], [])
        )
        root = self.fixture("Worked:\n\n```markdown\n" + self.WORKED + "```\n")
        self.assertEqual(
            template_table_shape_defects(root), ["demo/SKILL.md:17", "demo/SKILL.md:18"]
        )

    def test_a_git_grep_path_sweep_beside_line_instances_is_reported(self) -> None:
        worked = self.WORKED.replace(
            '`grep -rn "86400" src`', "`git grep -l 86400 -- '*.ts'`"
        )
        root = self.fixture("Worked:\n\n```markdown\n" + worked + "```\n")
        self.assertEqual(
            template_table_shape_defects(root),
            ["demo/SKILL.md:17", "demo/SKILL.md:18", "demo/SKILL.md:19"],
        )

    def test_the_printed_form_follows_the_sweep_flags(self) -> None:
        sweeps = (
            'grep -rL "x" src',
            'grep -rln "x" tests/',
            'grep -n "x" src/a.ts',
            'grep -Hn "x" src/a.ts',
            'grep -rn "x" src',
            'grep -n "x" a.ts b.ts',
            "git ls-files 'src/*'",
            "git grep -lF x -- '*.ts'",
            "git grep --untracked -n x -- '*.ts'",
            "git grep x",
            'python3 -c "print(1)"',
            'grep -c "x" a.ts',
        )
        self.assertEqual(
            [sweep_printed_form(sweep) for sweep in sweeps],
            ["path", "path", "line", "path:line", "path:line", "path:line", "path"]
            + ["path", "path:line", None, None, None],
        )
        self.assertEqual(
            [listed_value_form(v) for v in (("a:1", "b:2"), ("a", "b"), ("a:1", "b"))],
            ["path:line", "path", "mixed"],
        )


@gate_scope(WHOLE_TREE_SCOPE)
class FindingClassDocumentationTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_conditional_reference_and_reader_locations_are_pinned(self) -> None:
        lifecycle = (ROOT / "references/review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        finding_class = (ROOT / "references/finding-class.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("First found by: {word}", finding_class)
        self.assertIn("`consumer`, `matrix`, `review` or `differential`", finding_class)
        self.assertIn("before `Reach:`", finding_class)
        section = section_outside_fences(lifecycle, "## Expected effects")
        self.assertIn(
            "A `CR-`, `LCR-` or `IV-` finding declares its class and reads its population, "
            "and its card, writer and verifier sweep it, per `references/finding-class.md`.",
            section,
        )
        protocol = (ROOT / "references/worker-execution-protocol.md").read_text(
            encoding="utf-8"
        )
        step = protocol.split("### Step 2: Find all occurrences", 1)[1].split(
            "### ", 1
        )[0]
        self.assertIn("references/finding-class.md", step)
        verify = (ROOT / "impl-verify/SKILL.md").read_text(encoding="utf-8")
        step_two = verify.split("### Step 2:", 1)[1].split("### Step 3:", 1)[0]

        def finding_class_heading_positions(text: str) -> list[int]:
            lines = text.splitlines()
            convention_positions = [
                index
                for index, line in enumerate(lines)
                if line.startswith("#### 2f. ")
            ]
            step_three_positions = [
                index
                for index, line in enumerate(lines)
                if line.startswith("### Step 3")
            ]
            heading_positions = [
                index
                for index, line in enumerate(lines)
                if line == "#### 2g. Finding class"
            ]
            if (
                len(convention_positions) != 1
                or len(step_three_positions) != 1
                or len(heading_positions) != 1
                or not convention_positions[0]
                < heading_positions[0]
                < step_three_positions[0]
            ):
                return []
            return heading_positions

        self.assertEqual(1, len(finding_class_heading_positions(verify)))
        renamed_verify = verify.replace(
            "\n#### 2g. Finding class\n",
            "\n#### 2g. Finding classes\n",
            1,
        )
        self.assertNotEqual(renamed_verify, verify)
        self.assertEqual(0, len(finding_class_heading_positions(renamed_verify)))
        self.assertIn("references/finding-class.md", step_two)
        self.assertLessEqual(len(verify.encode()), 48_000)
        claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        conventions = claude.split("## Conventions", 1)[1].split("## Quality gates", 1)[
            0
        ]
        self.assertIn("finding_class_errors", conventions)
        self.assertIn("class_card_errors", conventions)
        self.assertIn("class_sweep_errors", conventions)
        self.assertIn("staged-source", conventions)
        self.assertIn("staged-verification", conventions)


@gate_scope(STAGED_ARTIFACT_SCOPE)
class StagedFindingClassTests(unittest.TestCase):
    AUDIT_ROOTS = ("docs/audits/", "docs/plumbrule/audits/")
    GUIDE_ROOTS = ("docs/impl-guides/", "docs/plumbrule/impl-guides/")

    @classmethod
    def staged_artifacts(cls) -> dict[str, tuple[str, ...]] | None:
        staged = staged_subject_paths()
        if staged is None:
            return None
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        selected: dict[str, list[str]] = {
            "source": [],
            "verification": [],
            "guide": [],
            "implementation": [],
        }
        for relative in sorted(staged):
            if not relative.endswith(".md"):
                continue
            path = target / relative
            if not path.is_file():
                continue
            visible = report_preflight._visible(path.read_text(encoding="utf-8"))
            headings = {line for line in visible if line.startswith("## ")}
            if (
                relative.startswith(cls.AUDIT_ROOTS)
                and "## Findings" in headings
                and "## Expected effects" in headings
                and "## Card verification" not in headings
                and "## Card results" not in headings
            ):
                selected["source"].append(relative)
            if "## Card verification" in headings:
                selected["verification"].append(relative)
            if (
                relative.startswith(cls.GUIDE_ROOTS)
                and "## Cards" in headings
                and "## Card results" not in headings
            ):
                selected["guide"].append(relative)
            if "## Card results" in headings and "## Cards" not in headings:
                selected["implementation"].append(relative)
        return {role: tuple(paths) for role, paths in selected.items()}

    @classmethod
    def staged_outcome_reports(cls) -> tuple[str, ...] | None:
        staged = staged_subject_paths()
        if staged is None:
            return None
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        selected: list[str] = []
        for relative in sorted(staged):
            if not relative.endswith(".md") or not relative.startswith(cls.AUDIT_ROOTS):
                continue
            path = target / relative
            if not path.is_file():
                continue
            headings = {
                line
                for line in report_preflight._visible(path.read_text(encoding="utf-8"))
                if line.startswith("## ")
            }
            if "## Review moment" in headings and "## Measurements" in headings:
                selected.append(relative)
        return tuple(selected)

    @staticmethod
    def read_target_file(target: Path, relative: str) -> tuple[str | None, str | None]:
        """Read a cited artifact at its physical path under either artifact root.

        A card ref comes back from `_guide_cards` as its folded identity
        (`docs/impl-guides/…`), and a Source may be written in either spelling, so
        the file is resolved through `round_close.artifact_file`, never opened as
        written (`docs/audits/pragmatic-review-report-v149.md#CR-01`).
        """
        from tools.round_close import RoundCloseError, artifact_file

        path = PurePosixPath(relative)
        if path.is_absolute() or ".." in path.parts or "\\" in relative:
            return None, f"{relative} is not a readable file under the target root"
        try:
            return artifact_file(target.resolve(), relative).read_text(
                encoding="utf-8"
            ), None
        except (RoundCloseError, OSError, UnicodeDecodeError):
            return None, f"{relative} is not a readable file under the target root"

    @classmethod
    def guide_source_reports(
        cls, target: Path, guide_text: str
    ) -> tuple[dict[str, str], list[str]]:
        refs = {
            ref
            for card in report_preflight._guide_cards(guide_text)
            for ref in card.sources
        }
        sources: dict[str, str] = {}
        errors: list[str] = []
        for ref in sorted(refs):
            relative = ref.rsplit("#", 1)[0]
            text, error = cls.read_target_file(target, relative)
            if error is not None:
                errors.append(error)
            elif text is not None:
                sources[relative] = text
        return sources, errors

    @classmethod
    def report_guide(
        cls, target: Path, report_text: str, role: str
    ) -> tuple[str | None, dict[str, str], list[str]]:
        heading, labels = report_preflight._bindings(role)
        source_tuples = report_preflight.standalone_sources(report_text)
        errors: list[str] = []
        if not heading or not labels or len(source_tuples) != 1:
            return None, {}, [f"{role} report has no readable Source tuple"]
        from tools.round_close import source_entries

        members = source_entries(source_tuples[0])
        if not members:
            return None, {}, [f"{role} report has no readable Source tuple"]
        guide_path = members[0].split("#", 1)[0]
        guide_text, error = cls.read_target_file(target, guide_path)
        if error is not None or guide_text is None:
            return None, {}, [error or f"{guide_path} is not readable"]
        sources, source_errors = cls.guide_source_reports(target, guide_text)
        errors.extend(source_errors)
        return guide_text, sources, errors

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_unbound_subject_stays_none(self) -> None:
        with mock.patch(f"{__name__}.staged_subject_paths", return_value=None):
            self.assertIsNone(self.staged_artifacts())

    def test_staged_source_reports_have_no_class_defects(self) -> None:
        selected = self.staged_artifacts()
        if selected is None:
            self.skipTest("the staged gate has no bound subject")
        if not selected["source"]:
            self.skipTest(
                "the staged subject names no readable source report under an audit root"
            )
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        defects = [
            f"{relative}: {defect}"
            for relative in selected["source"]
            for defect in report_preflight.finding_class_errors(
                (target / relative).read_text(encoding="utf-8")
            )
        ]
        self.assertEqual(defects, [])

    def test_staged_verification_reports_have_class_and_control_readings(self) -> None:
        selected = self.staged_artifacts()
        if selected is None:
            self.skipTest("the staged gate has no bound subject")
        if not selected["verification"]:
            self.skipTest("the staged subject names no verification report")
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        defects: list[str] = []
        for relative in selected["verification"]:
            text = (target / relative).read_text(encoding="utf-8")
            if restated_verification(relative, text, root=target) is not None:
                # G-424-Q4: a proven `correct-source` restatement (v159 CR-02) is its
                # committed original but for `Source reports`, which nothing here
                # reads. Its rows are that report's history and these rules are
                # prospective, so it is judged as the original, as the admission
                # reader judges its commit.
                continue
            if selects_pre_admission_blocked_form(
                text
            ) and not pre_admission_blocked_report_errors(text):
                continue
            defects.extend(
                f"{relative}: {defect}"
                for defect in report_preflight.finding_class_errors(text)
            )
            guide, sources, binding_errors = self.report_guide(
                target, text, "verification"
            )
            defects.extend(f"{relative}: {error}" for error in binding_errors)
            if guide is not None:
                narrowings = report_preflight._guard().read_narrowings(target)
                defects.extend(
                    f"{relative}: {defect}"
                    for defect in report_preflight.class_sweep_errors(
                        text,
                        role="verification",
                        guide_text=guide,
                        sources=sources,
                        narrowed={
                            ref for ref, rest in narrowings.items() if rest.standing
                        },
                    )
                )
        self.assertEqual(defects, [])

    def test_staged_guides_check_class_scope_and_missing_sources(self) -> None:
        selected = self.staged_artifacts()
        if selected is None:
            self.skipTest("the staged gate has no bound subject")
        if not selected["guide"]:
            self.skipTest("the staged subject names no guide")
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        defects: list[str] = []
        for relative in selected["guide"]:
            guide = (target / relative).read_text(encoding="utf-8")
            sources, source_errors = self.guide_source_reports(target, guide)
            defects.extend(f"{relative}: {error}" for error in source_errors)
            defects.extend(
                f"{relative}: {error}"
                for error in report_preflight.class_card_errors(guide, sources)
            )
        self.assertEqual(defects, [])

    def test_staged_guides_check_critical_path_fields(self) -> None:
        selected = self.staged_artifacts()
        if selected is None:
            self.skipTest("the staged gate has no bound subject")
        if not selected["guide"]:
            self.skipTest("the staged subject names no guide")
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        record_path = target / "docs/plumbrule/critical-paths.md"
        record = (
            record_path.read_text(encoding="utf-8") if record_path.is_file() else None
        )
        defects = [
            f"{relative}: {error}"
            for relative in selected["guide"]
            for error in critical_paths.card_errors(
                (target / relative).read_text(encoding="utf-8"), record
            )
        ]
        self.assertEqual(defects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_critical_path_guide_reader_self_test(self) -> None:
        guide_path = "docs/impl-guides/guide.md"
        empty_guide = (
            "# Guide\n\n## Cards\n\n### IMPL-1: fixture\n\n"
            "**Source:** `docs/audits/source.md#OP-01`\n\n**Wave:** 1\n\n"
            "#### Scope\n- Files: `src/export.py`\n\n"
            "#### Definition of Done\n- [ ] unit tests pass\n"
        )
        none_record = (
            "**Running application:** none — library only\n"
            "**Running-app lane:** not applicable\n**CI:** none — none present\n"
        )
        narrowing_guide = empty_guide.replace(
            "**Wave:** 1\n\n",
            "**Wave:** 1\n\n"
            "**Critical business path:** invoice; class: C — adds a required parameter; "
            "risk: high; callers: app/export.py:88 (form), unknown: partner scripts; "
            "narrowing: yes — rejects exports without the parameter\n\n"
            "**Decision needed:** Is this behaviour change intended?\n\n",
        ).replace(
            "#### Definition of Done\n- [ ] unit tests pass",
            "#### Definition of Done\n- [ ] exercised in the running app: case S15",
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            path = target / guide_path
            path.parent.mkdir(parents=True)
            path.write_text(empty_guide, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({guide_path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                with self.assertRaisesRegex(AssertionError, "IMPL-1: missing"):
                    self.test_staged_guides_check_critical_path_fields()
                record_path = target / "docs/plumbrule/critical-paths.md"
                record_path.parent.mkdir(parents=True, exist_ok=True)
                record_path.write_text(none_record, encoding="utf-8")
                self.test_staged_guides_check_critical_path_fields()
                path.write_text(narrowing_guide, encoding="utf-8")
                self.test_staged_guides_check_critical_path_fields()

    def test_staged_verification_reports_check_critical_path_exercises(self) -> None:
        selected = self.staged_artifacts()
        if selected is None:
            self.skipTest("the staged gate has no bound subject")
        if not selected["verification"]:
            self.skipTest("the staged subject names no verification report")
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        defects: list[str] = []
        for relative in selected["verification"]:
            text = (target / relative).read_text(encoding="utf-8")
            if restated_verification(relative, text, root=target) is not None:
                continue
            if selects_pre_admission_blocked_form(
                text
            ) and not pre_admission_blocked_report_errors(text):
                continue
            guide_text, _sources, binding_errors = self.report_guide(
                target, text, "verification"
            )
            defects.extend(f"{relative}: {error}" for error in binding_errors)
            if guide_text is not None:
                defects.extend(
                    f"{relative}: {error}"
                    for error in critical_paths.verification_errors(text, guide_text)
                )
        self.assertEqual(defects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_critical_path_verification_self_test(self) -> None:
        guide_path = "docs/impl-guides/guide.md"
        report_path = "docs/impl-guides/verify.md"
        guide_text = (
            "# Guide\n\n## Cards\n\n### IMPL-1: fixture\n\n"
            "**Source:** `docs/audits/source.md#OP-01`\n\n**Wave:** 1\n\n"
            "**Critical business path:** invoice; class: A — preserves the export; "
            "risk: low; callers: app/export.py:88 (form); narrowing: no\n\n"
            "#### Definition of Done\n- [ ] exercised in the running app: case S15\n"
        )
        report_text = (
            f"**Source:** `{guide_path}`, `docs/impl-guides/implementation.md`, `none`\n\n"
            "## Card verification\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{guide_path}#IMPL-1` | verified | independent reading |\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for relative, content in (
                (guide_path, guide_text),
                (report_path, report_text),
            ):
                path = target / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({report_path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                with self.assertRaisesRegex(
                    AssertionError, "exercise table is missing"
                ):
                    self.test_staged_verification_reports_check_critical_path_exercises()
                report_path_on_disk = target / report_path
                report_path_on_disk.write_text(
                    report_text
                    + "\n## Critical path exercise\n"
                    + "| Card | Critical business path | Risk | Exercised by | State |\n"
                    + "|---|---|---|---|---|\n"
                    + f"| `{guide_path}#IMPL-1` | invoice | low | case S15 | running app |\n"
                    + "\n## Recommendation\n\n✅ **Implementation complete**: all checks passed\n",
                    encoding="utf-8",
                )
                self.test_staged_verification_reports_check_critical_path_exercises()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_pre_admission_verification_readers_self_test(self) -> None:
        guide_path = "docs/impl-guides/guide.md"
        source_path = "docs/audits/source.md"
        guide_text = (
            "# Guide\n\n## Cards\n\n"
            "### IMPL-01: invoice export\n\n"
            f"**Source:** `{source_path}#OP-01`\n\n**Wave:** 1\n\n"
            "**Critical business path:** invoice; class: A — preserves the export; "
            "risk: low; callers: app/export.py:88 (form); narrowing: no\n\n"
            "#### Definition of Done\n- [ ] exercised in the running app: case S15\n\n"
            "### IMPL-02: checkout\n\n"
            f"**Source:** `{source_path}#OP-02`\n\n**Wave:** 1\n\n"
            "**Critical business path:** checkout; class: A — preserves order placement; "
            "risk: low; callers: app/checkout.py:12 (form); narrowing: no\n\n"
            "#### Definition of Done\n- [ ] exercised in the running app: case S16\n"
        )
        canonical = canonical_pre_admission_report()
        source_preamble = canonical.replace(
            "# Implementation Verification Report\n\n",
            "# Implementation Verification Report\n\n"
            f"**Source:** `{guide_path}`, `docs/impl-guides/implementation.md`, `none`\n\n",
            1,
        )
        variants = (
            (
                "canonical",
                "docs/impl-guides/canonical.md",
                canonical,
                ("passed", "passed"),
            ),
            (
                "without-marker",
                "docs/impl-guides/without-marker.md",
                canonical.replace(
                    "- **Protected admission:** `pre-admission-blocked-v1`\n", "", 1
                ),
                ("refused", "refused"),
            ),
            (
                "with-iv",
                "docs/impl-guides/with-iv.md",
                canonical.replace(
                    "| not checked | Admission facts unavailable. |",
                    "| not checked | Admission facts unavailable. IV-01 |",
                    1,
                ),
                ("refused", "refused"),
            ),
            (
                "source-preamble",
                "docs/impl-guides/source-preamble.md",
                source_preamble,
                ("passed", "refused"),
            ),
        )

        def outcome(run_reader: Callable[[], None]) -> str:
            try:
                run_reader()
            except AssertionError:
                return "refused"
            return "passed"

        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for relative, content in (
                (guide_path, guide_text),
                (source_path, "# Source\n"),
            ):
                path = target / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            for name, relative, text, expected in variants:
                report_path = target / relative
                report_path.parent.mkdir(parents=True, exist_ok=True)
                report_path.write_text(text, encoding="utf-8")
                with (
                    mock.patch(
                        f"{__name__}.staged_subject_paths",
                        return_value=frozenset({relative}),
                    ),
                    mock.patch(
                        "tests.test_runtime_execution_contract.artifact_target_root",
                        return_value=target,
                    ),
                ):
                    self.assertEqual(
                        (
                            outcome(
                                self.test_staged_verification_reports_have_class_and_control_readings
                            ),
                            outcome(
                                self.test_staged_verification_reports_check_critical_path_exercises
                            ),
                        ),
                        expected,
                        name,
                    )
                if name == "without-marker":
                    self.assertEqual(
                        self.report_guide(target, text, "verification")[2],
                        ["verification report has no readable Source tuple"],
                    )
                if name == "source-preamble":
                    guide, _sources, binding_errors = self.report_guide(
                        target, text, "verification"
                    )
                    self.assertEqual(binding_errors, [])
                    self.assertEqual(
                        critical_paths.verification_errors(text, guide or ""),
                        [
                            "IMPL-01: ## Critical path exercise table is missing",
                            "IMPL-02: ## Critical path exercise table is missing",
                        ],
                    )

    def test_staged_implementation_reports_check_writer_sweeps(self) -> None:
        selected = self.staged_artifacts()
        if selected is None:
            self.skipTest("the staged gate has no bound subject")
        if not selected["implementation"]:
            self.skipTest("the staged subject names no implementation report")
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        defects: list[str] = []
        for relative in selected["implementation"]:
            text = (target / relative).read_text(encoding="utf-8")
            guide, sources, binding_errors = self.report_guide(
                target, text, "implementation"
            )
            defects.extend(f"{relative}: {error}" for error in binding_errors)
            if guide is not None:
                defects.extend(
                    f"{relative}: {error}"
                    for error in report_preflight.class_sweep_errors(
                        text,
                        role="implementation",
                        guide_text=guide,
                        sources=sources,
                    )
                )
        self.assertEqual(defects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_consumer_source_requires_prior_fix(self) -> None:
        path = "docs/audits/operator-findings-20991231-2359-consumer.md"
        class_clause = (
            f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; "
            "instances: 3"
        )
        value = "3 instances: `src/a.py:2`, `src/b.py:2`, `src/c.py:2`; target: 0"
        consumer = "First found by: consumer. "
        relation = (
            "Prior fix: `docs/audits/previous.md#CR-02` — c: "
            '"new instance the fix did not sweep". '
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            file_path = target / path
            file_path.parent.mkdir(parents=True)
            file_path.write_text(
                class_finding_report(
                    class_clause,
                    f"`{CLASS_SWEEP}`",
                    value,
                    first_found_by=consumer,
                ),
                encoding="utf-8",
            )
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths", return_value=frozenset({path})
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                with self.assertRaisesRegex(
                    AssertionError,
                    "CR-01: consumer finding requires a Prior fix clause",
                ):
                    self.test_staged_source_reports_have_no_class_defects()
                file_path.write_text(
                    class_finding_report(
                        relation + class_clause,
                        f"`{CLASS_SWEEP}`",
                        value,
                        first_found_by=consumer,
                    ),
                    encoding="utf-8",
                )
                self.test_staged_source_reports_have_no_class_defects()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_singular_row_with_an_earlier_fix_is_refused_only_while_new(
        self,
    ) -> None:
        path = "docs/audits/operator-findings-20991231-2359-singular.md"
        report = class_finding_report(
            'Prior fix: `docs/audits/previous.md#CR-02` — c: "quote". '
            "Class: singular — one named issue",
            "`grep -c execute src/a.py`",
            "1",
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            file_path = target / path
            file_path.parent.mkdir(parents=True)
            file_path.write_text(report, encoding="utf-8")
            with (
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
                mock.patch(f"{__name__}.staged_subject_paths") as staged,
            ):
                staged.return_value = frozenset({path})
                with self.assertRaisesRegex(AssertionError, "CR-01"):
                    self.test_staged_source_reports_have_no_class_defects()
                # A report active at HEAD is no part of the staged subject.
                staged.return_value = frozenset({"docs/audits/later.md"})
                with self.assertRaises(unittest.SkipTest):
                    self.test_staged_source_reports_have_no_class_defects()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_instance_only_source_reddens_and_class_wide_passes(self) -> None:
        path = "docs/audits/operator-findings-20991231-2359-class.md"
        report = class_finding_report("", "`grep -c execute src/a.py`", "1")
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            file_path = target / path
            file_path.parent.mkdir(parents=True)
            file_path.write_text(report, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths", return_value=frozenset({path})
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                with self.assertRaisesRegex(AssertionError, "CR-01"):
                    self.test_staged_source_reports_have_no_class_defects()
                full = f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; instances: 3"
                value = (
                    "3 instances: `src/a.py:2`, `src/b.py:2`, `src/c.py:2`; target: 0"
                )
                file_path.write_text(
                    class_finding_report(full, f"`{CLASS_SWEEP}`", value),
                    encoding="utf-8",
                )
                self.test_staged_source_reports_have_no_class_defects()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_verification_rejects_one_instance_fix_and_accepts_class_wide(
        self,
    ) -> None:
        guide_path = "docs/impl-guides/guide.md"
        source_path = "docs/audits/source.md"
        report_path = "docs/impl-guides/verify.md"
        value = "3 instances: `src/a.py:2`, `src/b.py:2`, `src/c.py:2`; target: 0"
        clause = f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; instances: 3"
        guide = class_guide(
            (f"{source_path}#CR-01",),
            "`src/a.py`, `src/b.py`, `src/c.py`",
            f"run `{CLASS_SWEEP}` and read 0",
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for relative, text in (
                (guide_path, guide),
                (
                    source_path,
                    class_finding_report(
                        clause, f"`{CLASS_SWEEP}`", value, path=source_path
                    ),
                ),
            ):
                file_path = target / relative
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(text, encoding="utf-8")
            report = target / report_path
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text(
                "**Source:** `docs/impl-guides/guide.md`, `docs/impl-guides/impl.md`, `none`\n"
                + class_verification_report(
                    "verified",
                    (
                        "`src/d.py:1`",
                        "2 instances: `src/b.py:2`, `src/c.py:2`",
                        "3 instances",
                    ),
                    finding_ref=f"{source_path}#CR-01",
                ),
                encoding="utf-8",
            )
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({report_path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                with self.assertRaisesRegex(AssertionError, "Value now"):
                    self.test_staged_verification_reports_have_class_and_control_readings()
                handoff = (
                    "\n## Handoff\n- Source: operator\n- Scope: none\n- State: approved\n"
                    "- Evidence: operator\n- Next: none\n"
                )
                decision = target / "docs/audits/operator-decisions-20260101-1500.md"
                decision.write_text(
                    "## Finding decisions\n\n| Finding | Decision | Confirmed by | Agreed | Rest |\n"
                    "|---|---|---|---|---|\n"
                    f'| `{source_path}#CR-01` | narrowed | operator, 2026-01-01: "just the first one" | '
                    "fix first | two stay |\n" + handoff,
                    encoding="utf-8",
                )
                self.test_staged_verification_reports_have_class_and_control_readings()
                decision.with_name("operator-decisions-20260101-1501.md").write_text(
                    "## Triage notes\n\n| Finding | Basket |\n|---|---|\n"
                    f"| `{source_path}#CR-01` | repair |\n" + handoff,
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(AssertionError, "Value now"):
                    self.test_staged_verification_reports_have_class_and_control_readings()
                report.write_text(
                    "**Source:** `docs/impl-guides/guide.md`, `docs/impl-guides/impl.md`, `none`\n"
                    + class_verification_report(
                        "verified",
                        ("`src/d.py:1`", "0 instances", "1 instance: `src/d.py:1`"),
                        finding_ref=f"{source_path}#CR-01",
                    ),
                    encoding="utf-8",
                )
                self.test_staged_verification_reports_have_class_and_control_readings()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_guide_checks_scope_and_refuses_an_unreadable_source(self) -> None:
        guide_path = "docs/impl-guides/guide.md"
        source_path = "docs/audits/source.md"
        source = class_finding_report(
            f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; instances: 3",
            f"`{CLASS_SWEEP}`",
            "3 instances: `src/a.py:2`, `src/b.py:2`, `src/c.py:2`; target: 0",
            path=source_path,
        )
        one_instance = class_guide(
            (f"{source_path}#CR-01",), "`src/a.py`", f"run `{CLASS_SWEEP}` and read 0"
        )
        all_instances = class_guide(
            (f"{source_path}#CR-01",),
            "`src/a.py`, `src/b.py`, `src/c.py`",
            f"run `{CLASS_SWEEP}` and read 0",
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for relative, text in ((source_path, source), (guide_path, one_instance)):
                path = target / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({guide_path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                with self.assertRaisesRegex(AssertionError, "src/b.py"):
                    self.test_staged_guides_check_class_scope_and_missing_sources()
                (target / guide_path).write_text(all_instances, encoding="utf-8")
                self.test_staged_guides_check_class_scope_and_missing_sources()
                missing = all_instances.replace(source_path, "docs/audits/missing.md")
                (target / guide_path).write_text(missing, encoding="utf-8")
                with self.assertRaisesRegex(
                    AssertionError, re.escape(identity("docs/audits/missing.md"))
                ):
                    self.test_staged_guides_check_class_scope_and_missing_sources()

    def test_staged_guides_require_dod_readings(self) -> None:
        selected = self.staged_artifacts()
        if selected is None:
            self.skipTest("the staged gate has no bound subject")
        if not selected["guide"]:
            self.skipTest("the staged subject names no guide")
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        defects = [
            f"{relative}: {error}"
            for relative in selected["guide"]
            for error in report_preflight.dod_reading_errors(
                (target / relative).read_text(encoding="utf-8")
            )
        ]
        self.assertEqual(defects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_guide_dod_reader_names_unmarked_card_and_bullet(self) -> None:
        guide_path = "docs/impl-guides/guide.md"
        guide = (
            "# Guide\n\n## Cards\n\n### IMPL-11: fixture\n\n"
            "#### Definition of Done\n- [ ] one unmarked result\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            path = target / guide_path
            path.parent.mkdir(parents=True)
            path.write_text(guide, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({guide_path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                with self.assertRaisesRegex(
                    AssertionError,
                    r"IMPL-11: Definition of Done bullet 1 .*one unmarked result",
                ):
                    self.test_staged_guides_require_dod_readings()
                path.write_text(
                    guide.replace(
                        "- [ ] one unmarked result",
                        "- [ ] judgment: one unmarked result",
                    ),
                    encoding="utf-8",
                )
                self.test_staged_guides_require_dod_readings()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_new_layout_target_opens_every_cited_artifact_under_its_root(
        self,
    ) -> None:
        """`docs/audits/pragmatic-review-report-v149.md#CR-01`, all three staged routes.

        In a target whose artifacts live under `docs/plumbrule/`, `_guide_cards`
        returns a card's ref folded to `docs/impl-guides/…`, and a writer copying
        `finding_guard open` writes that same alias. Either spelling must open the
        physical file, for a staged guide, implementation report and verification
        report alike; the folded path is an identity, never a file.
        """
        head = "docs/plumbrule/impl-guides/old-verify-report-20991231-2300.md"
        guide_path = "docs/plumbrule/impl-guides/guide.md"
        impl_path = "docs/plumbrule/impl-guides/implementation.md"
        report_path = "docs/plumbrule/impl-guides/verify.md"
        value = "3 instances: `src/a.py:2`, `src/b.py:2`, `src/c.py:2`; target: 0"
        clause = f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; instances: 3"
        source = class_finding_report(
            clause, f"`{CLASS_SWEEP}`", value, identifier="IV-01", path=head
        )

        def folded(path: str) -> str:
            return path.replace("docs/plumbrule/", "docs/", 1)

        for spelled in (head, folded(head)):
            ref = f"{spelled}#IV-01"
            guide = class_guide(
                (ref,),
                "`src/a.py`, `src/b.py`, `src/c.py`",
                f"run `{CLASS_SWEEP}` and read 0",
            )
            guide_spelled = guide_path if spelled == head else folded(guide_path)
            impl_spelled = impl_path if spelled == head else folded(impl_path)
            implementation = (
                f"**Source:** `{guide_spelled}`, `none`\n"
                + class_implementation_report("0 instances", "none", finding_ref=ref)
            )
            verification = (
                f"**Source:** `{guide_spelled}`, `{impl_spelled}`, `none`\n"
                + class_verification_report(
                    "verified",
                    ("`src/d.py:1`", "0 instances", "1 instance: `src/d.py:1`"),
                    finding_ref=ref,
                )
            )
            routes = (
                (
                    guide_path,
                    self.test_staged_guides_check_class_scope_and_missing_sources,
                ),
                (
                    impl_path,
                    self.test_staged_implementation_reports_check_writer_sweeps,
                ),
                (
                    report_path,
                    self.test_staged_verification_reports_have_class_and_control_readings,
                ),
            )
            with tempfile.TemporaryDirectory() as directory:
                target = Path(directory)
                for relative, text in (
                    (head, source),
                    (guide_path, guide),
                    (impl_path, implementation),
                    (report_path, verification),
                ):
                    path = target / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(text, encoding="utf-8")
                for staged, route in routes:
                    with (
                        self.subTest(spelled=spelled, staged=staged),
                        mock.patch(
                            f"{__name__}.staged_subject_paths",
                            return_value=frozenset({staged}),
                        ),
                        mock.patch(
                            "tests.test_runtime_execution_contract.artifact_target_root",
                            return_value=target,
                        ),
                    ):
                        route()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_new_layout_target_still_refuses_a_cited_artifact_it_lacks(
        self,
    ) -> None:
        guide_path = "docs/plumbrule/impl-guides/guide.md"
        missing = "docs/plumbrule/impl-guides/missing-verify-report-20991231-2300.md"
        guide = class_guide(
            (f"{missing}#IV-01",), "`src/a.py`", f"run `{CLASS_SWEEP}` and read 0"
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            path = target / guide_path
            path.parent.mkdir(parents=True)
            path.write_text(guide, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({guide_path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
                self.assertRaisesRegex(
                    AssertionError,
                    re.escape(identity(missing))
                    + " is not a readable file under the target root",
                ),
            ):
                self.test_staged_guides_check_class_scope_and_missing_sources()

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_implementation_report_checks_writer_resweep(self) -> None:
        guide_path = "docs/impl-guides/guide.md"
        source_path = "docs/audits/source.md"
        report_path = "docs/impl-guides/implementation.md"
        source = class_finding_report(
            f"Class: SQL is built by string formatting; sweep: `{CLASS_SWEEP}`; instances: 3",
            f"`{CLASS_SWEEP}`",
            "3 instances: `src/a.py:2`, `src/b.py:2`, `src/c.py:2`; target: 0",
            path=source_path,
        )
        guide = class_guide(
            (f"{source_path}#CR-01",),
            "`src/a.py`, `src/b.py`, `src/c.py`",
            f"run `{CLASS_SWEEP}` and read 0",
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for relative, text in ((guide_path, guide), (source_path, source)):
                path = target / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            report = target / report_path
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text(
                "**Source:** `docs/impl-guides/guide.md`, `none`\n"
                + class_implementation_report(None, None),
                encoding="utf-8",
            )
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({report_path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                with self.assertRaisesRegex(AssertionError, "missing Class sweeps row"):
                    self.test_staged_implementation_reports_check_writer_sweeps()
                report.write_text(
                    "**Source:** `docs/impl-guides/guide.md`, `none`\n"
                    + class_implementation_report(
                        "2 instances: `src/b.py:2`, `src/c.py:2`",
                        "reported: `src/b.py:2`, `src/c.py:2`",
                        finding_ref=f"{source_path}#CR-01",
                    ),
                    encoding="utf-8",
                )
                self.test_staged_implementation_reports_check_writer_sweeps()

    def test_staged_outcome_reports_check_critical_path_coverage(self) -> None:
        selected = self.staged_outcome_reports()
        if selected is None:
            self.skipTest("the staged gate has no bound subject")
        if not selected:
            self.skipTest("the staged subject names no outcome report")
        from tests.test_runtime_execution_contract import artifact_target_root
        from tools.round_close import (
            RoundCloseError,
            _package_field,
            artifact_file,
            source_entries,
        )

        target = artifact_target_root()
        defects: list[str] = []
        for relative in selected:
            text = (target / relative).read_text(encoding="utf-8")
            try:
                members = source_entries(_package_field(text, "Guide"))
                if not members:
                    defects.append(f"{relative}: Guide field has no path")
                    continue
                guide_text = artifact_file(target, members[0]).read_text(
                    encoding="utf-8"
                )
            except (RoundCloseError, OSError, UnicodeDecodeError) as error:
                defects.append(f"{relative}: guide cannot be read ({error})")
                continue
            defects.extend(
                f"{relative}: {error}"
                for error in critical_paths.outcome_errors(text, guide_text)
            )
        self.assertEqual(defects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_critical_path_outcome_self_test(self) -> None:
        guide_path = "docs/impl-guides/guide.md"
        report_path = "docs/audits/outcome.md"
        guide_text = (
            "# Guide\n\n## Cards\n\n### IMPL-1: fixture\n\n"
            "**Source:** `docs/audits/source.md#OP-01`\n\n**Wave:** 1\n\n"
            "**Critical business path:** invoice; class: A — preserves the export; "
            "risk: low; callers: app/export.py:88 (form); narrowing: no\n"
        )
        report_text = (
            "## Review moment\n\n"
            f"**Guide:** `{guide_path}`\n\n"
            "## Measurements\n\n"
            "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
            "|---|---|---|---|---|---|\n"
            "| `docs/audits/source.md#OP-01` | achieved | export | 400 | 200 | lane S15 |\n\n"
            "## Running-app coverage\n\n"
            "| Critical business path | Cards | Measured in | Evidence |\n"
            "|---|---|---|---|\n"
            "| invoice | IMPL-1 | stubs only | tests/test_export.py |\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for relative, content in (
                (guide_path, guide_text),
                (report_path, report_text),
            ):
                path = target / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({report_path}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                with self.assertRaisesRegex(AssertionError, "no running app coverage"):
                    self.test_staged_outcome_reports_check_critical_path_coverage()
                report_path_on_disk = target / report_path
                report_path_on_disk.write_text(
                    report_text.replace("stubs only", "running app"),
                    encoding="utf-8",
                )
                self.test_staged_outcome_reports_check_critical_path_coverage()


@gate_scope(STAGED_ARTIFACT_SCOPE)
class StagedFalsifiabilityZeroTests(unittest.TestCase):
    """OP-04: a staged verification report's zero sample names an admissible reason."""

    def test_staged_verification_reports_record_admissible_zero_samples(self) -> None:
        selected = StagedFindingClassTests.staged_artifacts()
        if selected is None:
            self.skipTest("the staged gate has no bound subject")
        if not selected["verification"]:
            self.skipTest("the staged subject names no verification report")
        from tests.test_runtime_execution_contract import artifact_target_root

        target = artifact_target_root()
        defects: list[str] = []
        for relative in selected["verification"]:
            text = (target / relative).read_text(encoding="utf-8")
            if restated_verification(relative, text, root=target) is not None:
                continue
            if selects_pre_admission_blocked_form(
                text
            ) and not pre_admission_blocked_report_errors(text):
                continue
            defects.extend(
                f"{relative}: {defect}"
                for defect in report_preflight.falsifiability_zero_errors(text)
            )
        self.assertEqual(defects, [])


@gate_scope(WHOLE_TREE_SCOPE)
class FalsifiabilityZeroRowTests(unittest.TestCase):
    """OP-04: the reader's unit cases and the staged test's bound-subject cases."""

    CARD = "`docs/impl-guides/guide.md#IMPL-1`"
    REPORT_PATH = "docs/impl-guides/verify.md"

    def table(self, sampled: str, *, with_a: bool = False, a: str = "9") -> str:
        header = "| Card | Sampled | Mutation | Reddened | Restored |"
        rule = "|---|---|---|---|---|"
        row = f"| {self.CARD} | {sampled} | none | none | n/a |"
        if with_a:
            header = "| Card | `A` | Sampled | Mutation | Reddened | Restored |"
            rule = "|---|---|---|---|---|---|"
            row = f"| {self.CARD} | {a} | {sampled} | none | none | n/a |"
        return f"# Verification\n\n## Falsifiability samples\n{header}\n{rule}\n{row}\n"

    def test_a_zero_without_an_admissible_reason_is_one_defect_naming_the_card(
        self,
    ) -> None:
        for sampled in (
            "0",
            "A = 0",
            "0 — nothing to mutate",
            "0 — not testable: <reason>",
            "0 — not testable: {reason}",
            "0 — not testable: …",
            "0 — not testable: TBD",
            "0 — not testable:",
            "0 — not testable: ",
        ):
            for with_a in (False, True):
                with self.subTest(sampled=sampled, with_a=with_a):
                    errors = report_preflight.falsifiability_zero_errors(
                        self.table(sampled, with_a=with_a, a="0")
                    )
                    self.assertEqual(len(errors), 1)
                    self.assertTrue(
                        errors[0].startswith("docs/impl-guides/guide.md#IMPL-1:")
                    )
        # A reason is admitted only for two distinct content words; the stand-in
        # words are a literal copy, so dropping one from the reader reddens its case.
        stand_ins = [
            "none",
            "null",
            "nothing",
            "nope",
            "nada",
            "unknown",
            "unclear",
            "undefined",
            "unspecified",
            "unset",
            "empty",
            "blank",
            "missing",
            "absent",
            "void",
            "applicable",
            "inapplicable",
            "available",
            "unavailable",
            "relevant",
            "irrelevant",
            "brak",
            "dotyczy",
            "reason",
            "reasons",
            "placeholder",
            "insert",
            "fill",
            "filled",
            "explain",
            "explanation",
            "detail",
            "details",
            "describe",
            "description",
            "todo",
            "fixme",
            "pending",
            "later",
            "determined",
            "confirmed",
            "decided",
            "provided",
            "given",
            "specified",
            "stated",
            "omitted",
            "skipped",
            "left",
            "withheld",
            "redacted",
            "elsewhere",
            "here",
            "there",
            "deliberately",
            "intentionally",
            "above",
            "below",
            "same",
            "ditto",
            "idem",
            "misc",
            "various",
            "whatever",
            "something",
            "anything",
            "stuff",
            "thing",
            "things",
            "because",
            "trivial",
            "trivially",
            "obvious",
            "obviously",
            "simple",
            "self",
            "explanatory",
            "correct",
            "fine",
            "okay",
            "works",
            "just",
            "really",
            "also",
            "blah",
            "asdf",
            "qwerty",
            "uiop",
            "lorem",
            "ipsum",
            "dolor",
            "amet",
            "dummy",
            "example",
            "foobar",
            "xyzzy",
            "test",
            "tests",
            "tested",
            "testing",
            "testable",
            "untestable",
            "untested",
            "assert",
            "assertion",
            "assertions",
            "mutate",
            "mutation",
            "mutations",
            "mutant",
            "sample",
            "samples",
            "sampled",
            "zero",
            "card",
            "cards",
            "change",
            "changes",
            "changed",
            "added",
            "code",
            "this",
            "that",
            "these",
            "those",
            "with",
            "without",
            "from",
            "into",
            "have",
            "been",
            "were",
            "will",
            "would",
            "could",
            "should",
            "does",
            "done",
            "they",
            "them",
            "then",
            "than",
            "when",
            "what",
            "which",
            "where",
            "while",
            "about",
            "after",
            "before",
            "some",
            "such",
            "each",
            "very",
            "more",
            "most",
            "much",
            "still",
            "even",
            "being",
        ]
        self.assertEqual(len(stand_ins), 160)
        reasons = (
            "—",
            "-",
            "?",
            "n/a",
            "none",
            "N/A",
            "None.",
            "(none)",
            "[n/a]",
            "`none`",
            "**n/a**",
            "n.a.",
            "n/a — none",
            "(none) (null)",
            "–",
            "―",
            "--",
            "...",
            "!?",
            "&mdash;",
            "&#8212;",
            "&nbsp;&mdash;",
            "&lt;reason&gt;",
            "<span>none</span>",
            "<explain which surface cannot run>",
            "&lt;explain which surface cannot run&gt;",
            "\u00a0",
            "\u200b",
            "ｎｏｎｅ ｎｕｌｌ",
            "0",
            "42",
            "x",
            "nil",
            "tbd",
            "tba",
            "foo bar",
            "null",
            "nothing",
            "unknown",
            "Unknown Reason",
            "Nothing Whatever",
            "not applicable",
            "no reason given",
            "same as above",
            "see above",
            "TODO: fill in later",
            "{reason}",
            "[reason]",
            "lorem ipsum",
            "blah blah",
            "brak",
            "nie dotyczy",
            "none whatsoever",
            "intentionally left blank",
            "reason pending review",
            "obviously correct",
            "works fine",
            "xxxx yyyy",
            "constant constant",
            "nothing to mutate",
            "no assertion added or changed",
            "refactoring",
            *(f"{word} constant" for word in stand_ins),
        )
        for prefix in ("0 — not testable: ", "A = 0 — not testable: "):
            for reason in reasons:
                for with_a in (False, True):
                    with self.subTest(prefix=prefix, reason=reason, with_a=with_a):
                        errors = report_preflight.falsifiability_zero_errors(
                            self.table(prefix + reason, with_a=with_a, a="0")
                        )
                        self.assertEqual(len(errors), 1)
                        self.assertTrue(
                            errors[0].startswith("docs/impl-guides/guide.md#IMPL-1:")
                        )

    def test_an_admissible_zero_a_nonzero_sample_and_a_missing_section_are_clean(
        self,
    ) -> None:
        for sampled in (
            "0 (docs-only)",
            "0 — docs-only: documentation-only card, nothing to mutate",
            "0 — record-only",
            "A = 0 — config-only",
            "0 — prose-only",
            "0 — pre-admission blocked",
            "0 — not testable: the card renames one fixture constant",
            "3 — test_a, test_b, test_c",
            "—",
        ):
            with self.subTest(sampled=sampled):
                self.assertEqual(
                    report_preflight.falsifiability_zero_errors(self.table(sampled)), []
                )
        for prefix in ("0 — not testable: ", "A = 0 — not testable: "):
            for reason in (
                "renames one constant",
                "the card renames one fixture constant",
                "Renames ONE fixture constant.",
                "`renames one fixture constant`",
                "requires a physical printer",
                "pure rename",
                "none of the fixtures exist offline",
                "declaration-only card: no assertion added or changed",
            ):
                for with_a in (False, True):
                    with self.subTest(prefix=prefix, reason=reason, with_a=with_a):
                        self.assertEqual(
                            report_preflight.falsifiability_zero_errors(
                                self.table(prefix + reason, with_a=with_a, a="0")
                            ),
                            [],
                        )
        self.assertEqual(
            report_preflight.falsifiability_zero_errors("# Verification\n\nnone\n"), []
        )

    def test_the_sampled_column_is_read_by_name_not_by_position(self) -> None:
        # Six columns: position 1 is `A`, which is zero here, and `Sampled` is nonzero.
        self.assertEqual(
            report_preflight.falsifiability_zero_errors(
                self.table("3 — test_a", with_a=True, a="0")
            ),
            [],
        )
        self.assertEqual(
            len(
                report_preflight.falsifiability_zero_errors(
                    self.table("0", with_a=True, a="9")
                )
            ),
            1,
        )

    def test_the_template_zero_example_row_is_admitted(self) -> None:
        template = (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8")
        section = template.split("## Falsifiability samples\n\n| Card", 1)[1]
        section = (
            "## Falsifiability samples\n\n| Card" + section.split("\n\nOne row", 1)[0]
        )
        zero_rows = [line for line in section.splitlines() if "| 0 | 0 " in line]
        self.assertEqual(len(zero_rows), 1)
        self.assertEqual(report_preflight.falsifiability_zero_errors(section), [])

    def staged(self, text: str) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            path = target / self.REPORT_PATH
            path.parent.mkdir(parents=True)
            path.write_text(text, encoding="utf-8")
            with (
                mock.patch(
                    f"{__name__}.staged_subject_paths",
                    return_value=frozenset({self.REPORT_PATH}),
                ),
                mock.patch(
                    "tests.test_runtime_execution_contract.artifact_target_root",
                    return_value=target,
                ),
            ):
                StagedFalsifiabilityZeroTests(
                    "test_staged_verification_reports_record_admissible_zero_samples"
                ).test_staged_verification_reports_record_admissible_zero_samples()

    def test_the_staged_test_refuses_a_bare_zero_and_names_the_card(self) -> None:
        report = "## Card verification\n\n" + self.table("0")
        with self.assertRaisesRegex(AssertionError, "guide.md#IMPL-1"):
            self.staged(report)
        self.staged(
            "## Card verification\n\n" + self.table("0 — docs-only: nothing to mutate")
        )

    def test_the_staged_test_skips_a_pre_admission_blocked_report(self) -> None:
        blocked = canonical_pre_admission_report()
        self.assertNotEqual(report_preflight.falsifiability_zero_errors(blocked), [])
        self.staged(blocked)

    def test_the_staged_test_skips_a_subject_with_no_verification_report(self) -> None:
        with self.assertRaises(unittest.SkipTest):
            self.staged("# Notes\n\nno verification heading\n")

    def test_the_unbound_whole_tree_gate_reads_no_report(self) -> None:
        with (
            mock.patch(f"{__name__}.staged_subject_paths", return_value=None),
            self.assertRaises(unittest.SkipTest),
        ):
            StagedFalsifiabilityZeroTests(
                "test_staged_verification_reports_record_admissible_zero_samples"
            ).test_staged_verification_reports_record_admissible_zero_samples()


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
