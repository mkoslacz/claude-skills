"""Contract tests for the runtime adapter and the execution-plan tier notation it governs.

One third of a three-file split — see `tests/contract_support.py`'s module docstring for
the complete seven-property list this family pins and how the split was drawn. This file
carries properties 4-6:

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

Two classes here sit outside that numbered list, the way
`test_report_content_contract.py` already carries two of its own:
`ManagedProbeWorkspaceContractTests` and `ProbeResultsReportTests`. Both cover the
rules a round's own probe *execution* owes, which is execution contract but not tier
resolution. They live in this module rather than in
`test_lightweight_contract.py` because that file was owned by another workstream in the
round that added them; if this module is ever split again, they belong wherever the
probe contract's readers do.
"""

from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from markdown_it import MarkdownIt

from references import scratch_workspace
from tests.contract_support import (
    ROOT,
    TEMPLATE_MARKERS,
    VENDOR_MODEL_NAMES,
    active_instruction_markdown,
    markdown_blocks,
    section_body,
    tracked_markdown_records,
)
from tools import probe_runner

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

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Guard** — IMPL-1, IMPL-4 — files: `src/guard/*` —
  complexity: M — reasoning: economy → high
- **Agent 2 — Workstream B: API** — IMPL-2 — files: `src/api/*` — complexity: S —
  reasoning: standard
"""

# Shaped after the worked example IMPL-25 names: tier-first guide execution waves, a wrapped agent
# entry, a knowingly-kept bundle whose resolved tier is stated with the mixture in a
# parenthetical, and a rationale paragraph naming two tiers in prose.
PLAN_TIER_FIRST = """## Execution plan

### Guide execution wave 1 — `economy` (2 agents, parallel)
- **Agent 1 — Workstream A: Guard** — IMPL-1, IMPL-4 — files: `src/guard/*` —
  complexity: S — reasoning: economy
- **Agent 2 — Workstream B: API** — IMPL-2 — files: `src/api/*` — complexity: S —
  reasoning: economy

### Guide execution wave 2 — `standard` (1 agent; after wave 1)
- **Agent 3 — Workstream C: Reports** — IMPL-3, IMPL-6 — requires: Workstream A —
  files: `src/reports/*`, `tests/test_reports.py` — complexity: M —
  reasoning: standard (resolved from economy+standard; IMPL-3 pays the uplift, and
  splitting it out would have cost one more guide-execution-wave boundary)

Agent 3 is `standard` and not `high` under the file-count rule: the third file is
propagation, not cross-module reasoning.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 2 parallel | 3 | S | economy | none |
| 2 | 1 | 2 | M | standard | wave 1 |
"""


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


# --- probe execution and the probe-results table -------------------------------------
#
# `IV-12` and `IV-18` of `…-verify-report-20260805-1535.md`, one subject: the rules a
# round's own probe execution has to obey. The boundary against
# `tests/test_skill_behaviour.py` is deliberate and load-bearing.
# `ProbeResultsTemplateTests` there pins the *template's* seven column names. What
# nothing read was a **report's** table — which is how a four-column one carrying two
# count rows shipped and was caught by a reader rather than by the suite. So the subject
# here is the report, and the vocabulary it is measured against is read out of the two
# documented templates instead of listed a second time in this file.
PROBE_RESULTS_HEADING = "## Probe results"
TABLE_SEPARATOR = re.compile(r"^\|[-|: ]+\|$")
# A literal `|` inside a cell is escaped as `\|` by both templates' own instruction, so
# splitting on a bare `|` would tear such a cell in half and shift every column after it.
UNESCAPED_PIPE = re.compile(r"(?<!\\)\|")
# `(ran=119)` is provenance for the set, not a member of it, and both forms occur.
RAN_COUNT = re.compile(r"\(?\s*ran\s*=\s*\d+\s*\)?", re.IGNORECASE)
NAMED_MEMBER = re.compile(r"`[^`]+`")
# What a reddened cell may say instead of naming a member: a declared green control has
# an empty set, and there is no way to name the members of nothing.
EMPTY_SET_MARKERS = frozenset({"", "-", "—", "–", "n/a", "none", "nothing"})

# The anti-collapse anchor for `documented_probe_columns()`. Every field
# `tools/probe_runner.py` requires of a spec must be reported by the table that reports
# the run, so the requirement has a source outside the artifact it is applied to: the
# documented header cannot narrow to nothing and take the report rule down with it, and
# a new required field fails here until the table gains its column. Asserted against
# `REQUIRED_FIELDS` both ways, because a mapping that is only iterated is a mapping that
# can be emptied — this repository's recorded fourth vacuous-guard shape.
SPEC_FIELD_COLUMNS = {
    "probe_id": ("probe",),
    "target_path": ("target",),
    "payload_old": ("payload", "old"),
    "payload_new": ("payload", "new"),
    "command": ("command",),
    "predicted_reddened_tests": ("reddened", "set difference"),
}

# The four-column table `IV-12` measured, and the two rows it names. Read from the
# committed artifact rather than pasted, so the fixture is the measured defect itself.
IV12_REPORT = (
    "docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-"
    "verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-"
    "impl-guide-20260805-1306-impl-report-20260805-1435.md"
)
# Floors, not equalities: `docs/` is immutable, so these can only grow, and what a floor
# still catches is a parser that quietly stops matching and collapses the subject set
# toward zero. Measured at emission over 448 tracked files: 16 carriers, all 16 missing
# `Target`/`Payload`/`Command`, 9 of them recording at least one count.
COMMITTED_PROBE_TABLE_FLOOR = 16
COMMITTED_COLUMN_DEFECT_FLOOR = 16
COMMITTED_COUNT_DEFECT_FLOOR = 9

# IMPL-02 makes one capacity-aware CLI the only active generic mutation-probe route.
# The lifecycle reference owns the complete grammar; executor and verifier sections repeat
# it because each launched process must receive an executable, target-layout-independent route.
BRIEF_COPIED_SECTION = re.compile(
    r"\"([^\"\n]+)\"[^\"\n]{0,40}?copy it into the agent prompt", re.IGNORECASE
)
MANAGED_PROBE_HEADING = "Managed mutation-probe worktrees"
VERIFIER_PROBE_HEADING = "MUTATION-PROBE WORKSPACE"
MANAGED_PROBE_COMMAND = (
    "python3 <resolved-toolkit>/references/scratch_workspace.py run-probes "
    "--repo <target-repository> --ref <exact-40-character-commit-sha> "
    "--owner <worker|integrator|verifier>:<identity> "
    "--spec <source-relative-spec-path> [--spec <path> ...] "
    "[--overlay <source-relative-path> ...] "
    "--max-live-owners <positive-integer> "
    "--max-managed-bytes <positive-integer> "
    "--min-free-bytes <positive-integer> --json"
)
GLOBAL_PROBE_AUDIT_COMMAND = (
    "python3 <resolved-toolkit>/references/scratch_workspace.py audit "
    "--repo <target-repository> --assert-clean --json"
)
INTEGRATOR_PROBE_COMMAND = MANAGED_PROBE_COMMAND.replace(
    "<worker|integrator|verifier>:<identity>", "integrator:<identity>"
)
VERIFIER_PROBE_COMMAND = MANAGED_PROBE_COMMAND.replace(
    "<worker|integrator|verifier>:<identity>", "verifier:<identity>"
)
MANAGED_PROBE_CLAUSES = (
    "one sole generic entry point",
    MANAGED_PROBE_COMMAND,
    "real path of the active installed skill",
    "validated target-repository-relative paths",
    "unique role-qualified `worker:<identity>` owner",
    "`integrator:<identity>` for integrated-wave evidence",
    "`verifier:<identity>` for fresh verification",
    "never reuse one identity across agents",
    "exact owner-local closeout",
    "conservative estimate and method",
    "observed pre/post managed bytes",
    "`git -c core.symlinks=true`",
    "Never invoke `git clone`",
    "create a private object store",
    "may not mutate configuration, refs, hooks, worktree administration, reflogs, or object maintenance",
    "Git-cleans only that checkout while its exact valid row is registered",
    "Unregistered children such as `.DS_Store` stay foreign",
    "Never use broad recursive cleanup or `git worktree prune`",
    "PID and process-start identity prove it dead",
    "waits until every worker has joined or reached a terminal state",
    GLOBAL_PROBE_AUDIT_COMMAND,
    "fresh verifier first establishes exclusive ownership",
)
DIRECT_PROBE_RUNNER = re.compile(
    r"(?:python3\s+)?(?:\S*/)?(?:probe_runner\.py|tools\.probe_runner)\s+"
    r"(?:\\\s*)?--spec"
)
CALLER_WORKSPACE_BYPASS = re.compile(
    r"ScratchWorkspace\s*\(|(?:workspace|verifier)\s*\.\s*operation\s*\("
)
EXECUTABLE_CLONE_ROUTE = re.compile(r"(?<![A-Za-z])git\s+clone\s+(?:--\S+\s+)*\S+")
GLOBAL_ZERO_ROUTE = re.compile(
    r"scratch_workspace\.py\s+audit\s+--repo\s+\S+\s+--assert-clean\b"
)
MANAGED_RUN_PROBES_ROUTE = re.compile(
    r"python3\s+<resolved-toolkit>/references/scratch_workspace\.py\s+"
    r"run-probes\b.*?--json"
)
REPORT_PROBE_FIELDS = (
    "**Managed-probe capacity evidence:**",
    "**Managed-probe owner closeout:**",
    "**Source-integrity evidence:**",
    "**Final post-join global audit:**",
)
# The shared tree's write ban is independent of probe ownership and must continue to
# reach the copied executor section.  A managed worktree widens no operation there.
NO_WRITE_VERBS = re.compile(
    r"commit, stash, checkout, branch,? or reset", re.IGNORECASE
)


def section_by_title(text: str, title: str) -> str:
    """The body of the `##` section whose heading matches `title`, case-insensitively.

    Read through markdown-it because `start-impl`
    fences whole report templates whose lines start with `## `, and a scanner keyed on
    line starts ends the file at the first of them.
    """
    lines = text.splitlines()
    tokens = MarkdownIt("commonmark").parse(text)
    headings = [
        (token.map[0], tokens[index + 1].content)
        for index, token in enumerate(tokens)
        if token.type == "heading_open" and token.tag == "h2" and token.map
    ]
    for position, (start, content) in enumerate(headings):
        if content.casefold() == title.casefold():
            end = (
                headings[position + 1][0]
                if position + 1 < len(headings)
                else len(lines)
            )
            return "\n".join(lines[start:end])
    return ""


def markdown_cells(line: str) -> list[str]:
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    return [cell.strip() for cell in UNESCAPED_PIPE.split(inner)]


def probe_table(text: str) -> tuple[list[str], list[list[str]]] | None:
    """The `## Probe results` table in `text` as (header cells, data rows).

    `None` when the text carries no such section at all — most artifacts do not, and
    an absent section is explicitly allowed by both templates ("omit the whole section
    when no card specified one"). A section with no table at all comes back as an empty
    header, which every caller reads as a defect rather than as an absence: the heading
    is a claim that probe results follow.

    Both templates put a paragraph between the heading and the table, so the table is
    found by scanning the section for a header line followed by a separator row rather
    than by requiring it to be adjacent to the heading.
    """
    lines = text.splitlines()
    if PROBE_RESULTS_HEADING not in lines:
        return None
    start = lines.index(PROBE_RESULTS_HEADING)
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    for index in range(start + 1, end - 1):
        if lines[index].startswith("|") and TABLE_SEPARATOR.match(
            lines[index + 1].strip()
        ):
            rows = []
            for line in lines[index + 2 : end]:
                if not line.startswith("|"):
                    break
                rows.append(markdown_cells(line))
            return markdown_cells(lines[index]), rows
    return [], []


def column_keywords(header: list[str]) -> list[str]:
    """One matching word per documented column, derived from the header itself."""
    return [cell.split()[0].strip("(*`").lower() for cell in header if cell.split()]


def missing_columns(header: list[str], required: list[str]) -> list[str]:
    lowered = [cell.lower() for cell in header]
    return [word for word in required if not any(word in cell for cell in lowered)]


def rows_recording_a_count(header: list[str], rows: list[list[str]]) -> list[list[str]]:
    """Rows whose reddened cell reports a number instead of the set it stands for.

    `IV-12`'s second half. The predicate is deliberately the weaker direction — a cell
    naming even one member passes — because the failure mode measured was a cell naming
    *none* of them ("14 reddened, 9 predicted"), and a stricter rule would start
    refusing legitimate rows on their formatting.
    """
    index = next(
        (i for i, cell in enumerate(header) if cell.lower().startswith("reddened")),
        None,
    )
    if index is None:
        return []
    offenders = []
    for row in rows:
        if index >= len(row):
            continue
        residue = RAN_COUNT.sub("", row[index]).strip()
        if NAMED_MEMBER.search(residue):
            continue
        if residue.strip("* _").lower() in EMPTY_SET_MARKERS:
            continue
        offenders.append(row)
    return offenders


def git_lines(*arguments: str) -> list[str] | None:
    result = subprocess.run(
        ["git", "-C", str(ROOT), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        return None
    return [record for record in result.stdout.split("\0") if record]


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
            "Never a model picked per card against an effort picked per guide execution wave",
            step_two,
        )
        self.assertIn(
            "One session-wide effort is a constraint to check, not a default to accept.",
            step_two,
        )
        self.assertIn("a single-tier guide execution wave needs no check", step_two)
        self.assertIn("name which cards resolve off-table and to what", step_two)

    def test_a_failed_card_escalates_one_step_and_the_report_records_it(self) -> None:
        # P. OP-04. A failure is the strongest evidence a card is harder than its tier
        # assumed, so it is a named escalation reason — bounded to one step per round,
        # and recorded, or the escalation is indistinguishable from a free upgrade.
        reference = " ".join(self.runtime_reference().split())
        self.assertIn("A card that fails is re-attempted one step up, once.", reference)
        self.assertIn(
            "One step per card per guide execution wave, never a retry loop", reference
        )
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

    def test_start_impl_announces_wave_place_and_reprints_progress_at_boundaries(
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
            "**state the guide execution wave's place in the whole plan before launching "
            "anything** — cards done of total, wave N of M, and this wave's "
            "agents with their card IDs.",
            executor,
        )
        self.assertIn(
            "After completing each card (or merged group), and again at every "
            "guide-execution-wave boundary, print:",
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
            "Any gate whose input includes the implementation wave's own artifacts is measured "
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
            "the guide execution wave is single-tier → proceed on the simpler call and "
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


class ExecutionPlanTierTests(unittest.TestCase):
    """Tier assigns guide execution waves, an agent line resolves to one tier, and the two rules that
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

    def test_the_planner_composes_execution_waves_by_tier_then_by_ownership(
        self,
    ) -> None:
        planner = " ".join(self.planner().split())
        self.assertIn("Tier is a **guide-execution-wave assignment key**", planner)
        self.assertIn("one tier per guide execution wave, cheapest first", planner)
        self.assertIn("A bare tier range in an agent line is a plan defect", planner)

    def test_the_planner_costs_a_kept_bundle_in_wave_boundaries(self) -> None:
        planner = " ".join(self.planner().split())
        self.assertIn("extra guide-execution-wave boundary", planner)
        self.assertIn("names the cards paying the uplift", planner)
        # The escape clause OP-01 (1413) removed: ownership never forces the mixture.
        self.assertIn("may **not** cite file ownership as the reason", planner)

    def test_guide_execution_waves_do_not_consume_delivery_rounds(self) -> None:
        planner = " ".join(self.planner().split())
        executor = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "MUST NOT consume or increment the Review Cycle's cycle-wide `delivery_round`",
            planner,
        )
        self.assertIn(
            "All waves remain inside this guide's initial `/start-impl` attempt",
            planner,
        )
        self.assertIn(
            "That attempt's fresh verify completes one round; a dirty exact repair starts the next one",
            planner,
        )
        self.assertIn(
            "attempt starts a Review Cycle `delivery_round` and its fresh independent `/impl-verify` ends it",
            executor,
        )

    def test_runtime_uses_guide_execution_waves_not_rounds_for_scheduling(self) -> None:
        reference = " ".join(RUNTIME_REFERENCE.read_text(encoding="utf-8").split())
        required = (
            "Runtime guide execution waves schedule one `/start-impl` attempt",
            "never define or consume a Review Cycle `delivery_round` by themselves",
            "each dirty repair attempt count separately, while a clean outcome does not",
        )
        for token in required:
            with self.subTest(token=token):
                self.assertIn(token, reference)
        for retired in (
            "effort picked per round",
            "the round is single-tier",
            "One step per card per round",
            "move the card into its own round",
            "After the round",
            "next round starts",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, reference)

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
        self.assertIn(
            "the guide-execution-wave boundary the split would have cost", reference
        )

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


class ManagedProbeWorkspaceContractTests(unittest.TestCase):
    """IMPL-02 — active instructions route every generic probe through one CLI.

    The canonical lifecycle owns the grammar. The executor section copied into a worker
    brief and the fresh verifier section each carry it without exposing the child runner or
    the low-level workspace API. Owner-local closeout deliberately precedes the one global
    audit, which belongs only after the join.
    """

    @staticmethod
    def lifecycle_contract() -> str:
        text = (ROOT / "references" / "review-lifecycle.md").read_text(encoding="utf-8")
        body = section_by_title(text, MANAGED_PROBE_HEADING)
        if not body:
            raise AssertionError(
                "review-lifecycle carries no managed probe-worktree contract"
            )
        return " ".join(body.split())

    @staticmethod
    def copied_executor_section() -> str:
        text = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        promise = BRIEF_COPIED_SECTION.search(" ".join(text.split()))
        if promise is None:
            raise AssertionError(
                "start-impl does not identify the section copied into prompts"
            )
        body = section_by_title(text, promise.group(1))
        if not body:
            raise AssertionError("the promised copied executor section is missing")
        return " ".join(body.split())

    @staticmethod
    def verifier_section() -> str:
        text = (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8")
        body = section_by_title(text, VERIFIER_PROBE_HEADING)
        if not body:
            raise AssertionError(
                "impl-verify carries no managed probe-worktree section"
            )
        return " ".join(body.split())

    @staticmethod
    def active_probe_route_defects(text: str) -> list[str]:
        """Lower-level executable routes that active instructions may never expose."""
        text = " ".join(text.split())
        defects = []
        if DIRECT_PROBE_RUNNER.search(text):
            defects.append("direct-runner")
        if CALLER_WORKSPACE_BYPASS.search(text):
            defects.append("workspace-bypass")
        if (
            "scratch_workspace.py" in text or "mutation-probe" in text
        ) and EXECUTABLE_CLONE_ROUTE.search(text):
            defects.append("clone-route")
        return defects

    @staticmethod
    def owner_and_join_contract(text: str) -> bool:
        required = (
            "unique `worker:<identity>`",
            "distinct `integrator:<identity>`",
            "owner-local closeout",
            "after every agent has joined or reached a terminal state",
            "workers never run it while peers may be live",
            GLOBAL_PROBE_AUDIT_COMMAND,
        )
        return all(clause.casefold() in text.casefold() for clause in required)

    @staticmethod
    def missing_report_probe_fields(text: str) -> list[str]:
        return [field for field in REPORT_PROBE_FIELDS if field not in text]

    @staticmethod
    def _git(*arguments: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *(os.fspath(argument) for argument in arguments)],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    @staticmethod
    def _xattr_snapshot(path: Path) -> tuple[tuple[str, bytes], ...]:
        if sys.platform != "darwin":
            return ()
        executable = "/usr/bin/xattr"
        names = subprocess.run(
            [executable, os.fspath(path)],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        ).stdout.splitlines()
        return tuple(
            (
                name,
                subprocess.run(
                    [executable, "-p", name, os.fspath(path)],
                    check=True,
                    capture_output=True,
                ).stdout,
            )
            for name in sorted(filter(None, names))
        )

    def _write_host_metadata(self, path: Path, payload: bytes) -> None:
        path.write_bytes(payload)
        if sys.platform != "darwin":
            return
        subprocess.run(
            [
                "/usr/bin/xattr",
                "-w",
                "com.openai.runtime-workspace-contract",
                "preserve-this-attribute",
                os.fspath(path),
            ],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def test_lifecycle_contract_has_all_mechanical_boundaries(self) -> None:
        lifecycle = self.lifecycle_contract()
        for clause in MANAGED_PROBE_CLAUSES:
            with self.subTest(clause=clause):
                self.assertEqual(
                    lifecycle.count(clause),
                    1,
                    f"{clause!r} must occur once in the canonical managed-worktree contract",
                )
        self.assertIn("Distinct owners may execute concurrently", lifecycle)
        self.assertIn("refusal never falls back", lifecycle)

    def test_worker_and_verifier_receive_distinct_owner_invocations(self) -> None:
        worker = self.copied_executor_section()
        verifier = self.verifier_section()
        for clause in (
            MANAGED_PROBE_COMMAND,
            "unique `worker:<identity>`",
            "exact 40-character target commit",
            "target-repository-relative",
            "owner-local closeout",
            "preserves valid live peers",
            "distinct `integrator:<identity>`",
            "after every agent has joined or reached a terminal state",
            GLOBAL_PROBE_AUDIT_COMMAND,
            "`references/review-lifecycle.md`",
        ):
            with self.subTest(worker_clause=clause):
                self.assertIn(clause, worker)
        for clause in (
            MANAGED_PROBE_COMMAND,
            "unique `verifier:<identity>`",
            "exact 40-character target commit",
            "target-relative",
            "owner-local closeout evidence",
            "all implementation owners are terminal",
            GLOBAL_PROBE_AUDIT_COMMAND,
        ):
            with self.subTest(verifier_clause=clause):
                self.assertIn(clause, verifier)

    def test_active_instructions_expose_no_lower_level_probe_route(self) -> None:
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        defects = {}
        for path in active_instruction_markdown(records):
            found = self.active_probe_route_defects(path.read_text(encoding="utf-8"))
            if found:
                defects[path.relative_to(ROOT).as_posix()] = found
        self.assertEqual(defects, {})

        worker = self.copied_executor_section()
        direct_mutation = worker.replace(
            MANAGED_PROBE_COMMAND,
            "python3 tools/probe_runner.py --spec probe.json",
            1,
        )
        bypass_mutation = worker.replace(
            MANAGED_PROBE_COMMAND,
            "ScratchWorkspace(repo, owner='worker:shared').operation()",
            1,
        )
        clone_mutation = worker.replace(
            MANAGED_PROBE_COMMAND,
            "`git clone --local <target-repository> /tmp/probe`",
            1,
        )
        self.assertIn("direct-runner", self.active_probe_route_defects(direct_mutation))
        self.assertIn(
            "workspace-bypass", self.active_probe_route_defects(bypass_mutation)
        )
        self.assertIn("clone-route", self.active_probe_route_defects(clone_mutation))

    def test_every_documented_managed_route_uses_the_fixed_grammar(self) -> None:
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        routes = []
        for path in active_instruction_markdown(records):
            text = " ".join(path.read_text(encoding="utf-8").split())
            routes.extend(MANAGED_RUN_PROBES_ROUTE.findall(text))
        self.assertEqual(
            set(routes),
            {MANAGED_PROBE_COMMAND, INTEGRATOR_PROBE_COMMAND, VERIFIER_PROBE_COMMAND},
        )

    def test_owner_local_closeout_precedes_the_post_join_global_audit(self) -> None:
        worker = self.copied_executor_section()
        join_marker = (
            "Integrate only after every agent has joined or reached a terminal state"
        )
        self.assertIn(join_marker, worker)
        before_join, after_join = worker.split(join_marker, 1)
        self.assertIsNone(GLOBAL_ZERO_ROUTE.search(before_join))
        self.assertIn("owner-local closeout", before_join)
        self.assertIn(GLOBAL_PROBE_AUDIT_COMMAND, after_join)
        self.assertEqual(worker.count(GLOBAL_PROBE_AUDIT_COMMAND), 1)
        self.assertTrue(self.owner_and_join_contract(worker))

        premature_global_zero = worker.replace(
            join_marker,
            f"{GLOBAL_PROBE_AUDIT_COMMAND} {join_marker}",
            1,
        )
        self.assertIsNotNone(
            GLOBAL_ZERO_ROUTE.search(premature_global_zero.split(join_marker, 1)[0])
        )

        for removed in (
            "unique `worker:<identity>`",
            "after every agent has joined or reached a terminal state",
            GLOBAL_PROBE_AUDIT_COMMAND,
        ):
            with self.subTest(removed=removed):
                self.assertFalse(
                    self.owner_and_join_contract(worker.replace(removed, "", 1))
                )

        verifier = self.verifier_section()
        self.assertEqual(verifier.count(GLOBAL_PROBE_AUDIT_COMMAND), 1)
        self.assertLess(
            verifier.index("owner-local closeout evidence"),
            verifier.index(GLOBAL_PROBE_AUDIT_COMMAND),
        )

    def test_delivery_report_templates_retain_probe_capacity_and_closeout(self) -> None:
        for skill in ("start-impl", "impl-verify"):
            text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=skill):
                self.assertEqual(self.missing_report_probe_fields(text), [])
                for field in REPORT_PROBE_FIELDS:
                    self.assertEqual(text.count(field), 1, field)
                    self.assertEqual(
                        self.missing_report_probe_fields(text.replace(field, "", 1)),
                        [field],
                    )
                expected_command = (
                    INTEGRATOR_PROBE_COMMAND
                    if skill == "start-impl"
                    else VERIFIER_PROBE_COMMAND
                )
                self.assertIn(expected_command, text)
                self.assertIn("observed pre/post bytes", " ".join(text.split()))
                self.assertIn("live-owner concurrency", " ".join(text.split()))

    def test_no_active_instruction_contains_an_executable_clone_route(self) -> None:
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(records)
        mentions = {
            path.relative_to(ROOT).as_posix(): " ".join(
                path.read_text(encoding="utf-8").split()
            )
            for path in paths
            if "`git clone`" in path.read_text(encoding="utf-8")
        }
        self.assertEqual(set(mentions), {"references/review-lifecycle.md"})
        self.assertEqual(
            mentions["references/review-lifecycle.md"].count(
                "Never invoke `git clone`"
            ),
            1,
        )
        self.assertNotIn("git clone --", "\n".join(mentions.values()))

    def test_managed_route_preserves_the_shared_directory_boundary(self) -> None:
        adapter = " ".join(RUNTIME_REFERENCE.read_text(encoding="utf-8").split())
        self.assertTrue(
            NO_WRITE_VERBS.search(adapter),
            "runtime adapter no longer states the shared working-directory write ban",
        )
        self.assertTrue(
            NO_WRITE_VERBS.search(self.copied_executor_section()),
            "worker brief no longer preserves the shared working-directory write ban",
        )
        self.assertIn(
            "common git administration is shared", self.lifecycle_contract().casefold()
        )

    def test_fresh_worker_and_verifier_batches_close_owned_metadata_only(
        self,
    ) -> None:
        """Owned metadata closes cleanly; root metadata remains foreign and audit-red."""
        with tempfile.TemporaryDirectory(
            prefix="runtime-managed-closeout-contract-"
        ) as temporary:
            fixture = Path(temporary)
            repository = fixture / "source"
            platform_temp = fixture / "platform-temp"
            platform_temp.mkdir()
            self._git("init", "-q", repository)
            self._git("-C", repository, "config", "user.email", "tests@example.invalid")
            self._git("-C", repository, "config", "user.name", "Runtime Contract Tests")
            (repository / "tracked.txt").write_text("base\n", encoding="utf-8")
            self._git("-C", repository, "add", "tracked.txt")
            self._git("-C", repository, "commit", "-qm", "base")
            base_sha = self._git("-C", repository, "rev-parse", "HEAD").stdout.strip()

            for owner in (
                "worker:fresh-runtime-closeout",
                "verifier:fresh-runtime-closeout",
            ):
                with (
                    scratch_workspace.ScratchWorkspace(
                        repository,
                        owner,
                        ref=base_sha,
                        temporary_root=platform_temp,
                        capacity_limits=scratch_workspace.CapacityLimits(
                            max_live_owners=2,
                            max_managed_bytes=10_000_000,
                            min_free_bytes=1,
                        ),
                    ) as workspace,
                    workspace.operation() as checkout,
                ):
                    self._write_host_metadata(
                        checkout / ".DS_Store",
                        f"owned:{owner}\x00".encode(),
                    )

            clean = scratch_workspace.audit_workspace(
                repository, temporary_root=platform_temp
            )
            self.assertTrue(clean.is_ok(assert_clean=True), clean.as_dict())
            self.assertEqual(clean.managed_registered_count, 0)
            self.assertEqual(clean.managed_path_count, 0)
            self.assertEqual(clean.logical_bytes, 0)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                clean_status = scratch_workspace.main(
                    [
                        "audit",
                        "--repo",
                        os.fspath(repository),
                        "--temporary-root",
                        os.fspath(platform_temp),
                        "--assert-clean",
                        "--json",
                    ]
                )
            self.assertEqual(clean_status, 0, output.getvalue())

            identity = scratch_workspace.resolve_repository(repository)
            root = scratch_workspace.managed_root_for(identity, platform_temp)
            root.mkdir(parents=True)
            foreign_metadata = root / ".DS_Store"
            self._write_host_metadata(foreign_metadata, b"foreign-root-metadata\x00")
            before = (
                foreign_metadata.read_bytes(),
                self._xattr_snapshot(foreign_metadata),
            )
            if sys.platform == "darwin":
                self.assertTrue(before[1])
            foreign = scratch_workspace.audit_workspace(
                repository, temporary_root=platform_temp
            )
            self.assertEqual(
                (foreign_metadata.read_bytes(), self._xattr_snapshot(foreign_metadata)),
                before,
                "the read-only audit changed foreign metadata",
            )
            self.assertFalse(foreign.is_ok(assert_clean=True), foreign.as_dict())
            self.assertEqual(foreign.managed_registered_count, 0)
            self.assertEqual(foreign.managed_path_count, 1)
            self.assertEqual(foreign.rows[0].path, os.fspath(foreign_metadata))
            self.assertIn("unregistered-path", foreign.rows[0].issues)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                foreign_status = scratch_workspace.main(
                    [
                        "audit",
                        "--repo",
                        os.fspath(repository),
                        "--temporary-root",
                        os.fspath(platform_temp),
                        "--assert-clean",
                        "--json",
                    ]
                )
            self.assertEqual(foreign_status, 1, output.getvalue())


class ProbeResultsReportTests(unittest.TestCase):
    """`IV-12` — the seven-column probe table is documented and nothing read a report.

    `tests/test_skill_behaviour.py`'s `ProbeResultsTemplateTests` already pins the two
    delivery *templates*. The half with no assertion at all was the artifact those
    templates exist to shape: the previous round's implementation report emitted four
    columns and two rows recording counts, and a reader caught it. Every subject below
    is derived — the required vocabulary from the templates, the corpus from
    `git ls-files`, the anti-collapse anchor from `tools/probe_runner.py` — so no
    constant here can be emptied into a green run with zero subjects.
    """

    def documented_probe_columns(self) -> list[str]:
        """The column vocabulary both delivery templates document, asserted identical."""
        headers = {}
        for skill, marker in (
            ("start-impl", "implementation-report"),
            ("impl-verify", "verification-report"),
        ):
            blocks = [
                block
                for block in markdown_blocks(ROOT / skill / "SKILL.md")
                if TEMPLATE_MARKERS[marker] in block
            ]
            self.assertEqual(len(blocks), 1, f"one {marker} template in {skill}")
            table = probe_table(blocks[0])
            self.assertIsNotNone(
                table, f"{skill}/SKILL.md documents no `{PROBE_RESULTS_HEADING}` table"
            )
            assert table is not None
            self.assertTrue(table[0], f"{skill}'s probe section carries no table")
            headers[skill] = table[0]
        self.assertEqual(
            headers["start-impl"],
            headers["impl-verify"],
            "the two delivery templates document different probe tables, so 'the "
            "documented columns' names two different things",
        )
        return headers["start-impl"]

    def test_the_documented_columns_cannot_collapse(self) -> None:
        # The anchor. Every field the runner requires of a spec must be reported by the
        # table that reports the run, and `REQUIRED_FIELDS` lives outside the artifact
        # being measured — so narrowing both templates together still fails here, and
        # the report rule below cannot be defanged by narrowing the vocabulary it reads.
        self.assertEqual(
            set(SPEC_FIELD_COLUMNS),
            set(probe_runner.REQUIRED_FIELDS),
            "SPEC_FIELD_COLUMNS and tools/probe_runner.py's REQUIRED_FIELDS have "
            "diverged; a probe spec field with no column is a result nobody reports",
        )
        header = [cell.lower() for cell in self.documented_probe_columns()]
        for field, words in SPEC_FIELD_COLUMNS.items():
            with self.subTest(field=field):
                matches = [
                    cell for cell in header if all(word in cell for word in words)
                ]
                self.assertEqual(
                    len(matches),
                    1,
                    f"{field} is reported by {len(matches)} documented columns, not "
                    f"one; header is {header}",
                )

    def test_a_four_column_probe_table_is_a_defect(self) -> None:
        # Non-vacuity, and the card's own words: a report emitting four columns must
        # fail. The fixture is the committed artifact IV-12 measured, read rather than
        # pasted — if that report ever stops carrying the defect, this says so instead
        # of passing on a hand-copied string.
        carrier = ROOT / IV12_REPORT
        if not carrier.exists():  # pragma: no cover - the artifact is immutable
            self.skipTest("the measured carrier is not in this checkout")
        table = probe_table(carrier.read_text(encoding="utf-8"))
        self.assertIsNotNone(table, f"{IV12_REPORT} no longer carries a probe table")
        assert table is not None
        header, rows = table
        self.assertEqual(len(header), 4, header)
        self.assertEqual(
            missing_columns(header, column_keywords(self.documented_probe_columns())),
            ["target", "payload", "command"],
        )
        # And its second half: two rows reporting a number instead of naming the set.
        offenders = rows_recording_a_count(header, rows)
        self.assertEqual(len(offenders), 2, offenders)
        self.assertTrue(all(row[0].startswith("`PROBE-P") for row in offenders))

    def test_the_documented_template_row_passes_both_predicates(self) -> None:
        # The other direction, without which the two predicates could simply refuse
        # everything: the worked row the templates ship must be clean under both.
        header = self.documented_probe_columns()
        self.assertEqual(missing_columns(header, column_keywords(header)), [])
        for skill, marker in (
            ("start-impl", "implementation-report"),
            ("impl-verify", "verification-report"),
        ):
            with self.subTest(skill=skill):
                block = next(
                    block
                    for block in markdown_blocks(ROOT / skill / "SKILL.md")
                    if TEMPLATE_MARKERS[marker] in block
                )
                table = probe_table(block)
                assert table is not None
                self.assertTrue(table[1], "the template shows no worked probe row")
                self.assertEqual(rows_recording_a_count(*table), [])

    def committed_probe_tables(self) -> list[tuple[str, list[str], list[list[str]]]]:
        records = git_lines("ls-files", "-z", "--", "docs/*.md")
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate committed reports")
        found = []
        for record in records:
            table = probe_table((ROOT / record).read_text(encoding="utf-8"))
            if table is None:
                continue
            found.append((record, table[0], table[1]))
        return found

    def test_the_committed_corpus_carries_the_defect_this_rule_post_dates(self) -> None:
        """Real subjects, and the reason this rule can only run forward.

        Every committed report carrying a probe table predates the seven-column
        template or ignores it, and `docs/` is immutable — so there is no legal repair
        and an unconditional sweep would deadlock. What the corpus *can* do is prove the
        two predicates bite on real artifacts rather than only on a fixture: the floors
        below are what a parser that quietly stopped matching would collapse through.
        """
        found = self.committed_probe_tables()
        self.assertGreaterEqual(len(found), COMMITTED_PROBE_TABLE_FLOOR, len(found))
        required = column_keywords(self.documented_probe_columns())
        column_defective = [
            record for record, header, _ in found if missing_columns(header, required)
        ]
        count_defective = [
            record
            for record, header, rows in found
            if rows_recording_a_count(header, rows)
        ]
        self.assertGreaterEqual(
            len(column_defective), COMMITTED_COLUMN_DEFECT_FLOOR, column_defective
        )
        self.assertGreaterEqual(
            len(count_defective), COMMITTED_COUNT_DEFECT_FLOOR, count_defective
        )
        self.assertIn(IV12_REPORT, column_defective)
        self.assertIn(IV12_REPORT, count_defective)

    def test_a_probe_table_written_since_head_carries_the_documented_columns(
        self,
    ) -> None:
        """The forward rule, and the only half that can still be obeyed.

        Subjects are the artifacts this round is adding — staged-new or untracked under
        `docs/` — because those are the ones still editable when the gate runs, and
        because both delivery skills already require a report to be staged before the
        suite is re-run over it. The set is empty at emission by construction: nothing
        new exists yet. Its teeth are therefore not in its subjects but in
        `missing_columns` and `rows_recording_a_count`, and the three tests above pin
        both directions of both — the four-column artifact and 16 committed reports
        fail them, the documented worked row passes them — so an empty sweep here is
        not this repository's sweep-of-already-clean-files shape.
        """
        added = git_lines(
            "diff", "--name-only", "-z", "--diff-filter=A", "HEAD", "--", "docs/*.md"
        )
        untracked = git_lines(
            "ls-files", "-z", "--others", "--exclude-standard", "--", "docs/*.md"
        )
        if added is None or untracked is None:
            self.skipTest("no Git work tree; cannot enumerate new artifacts")
        required = column_keywords(self.documented_probe_columns())
        for record in sorted(set(added) | set(untracked)):
            table = probe_table((ROOT / record).read_text(encoding="utf-8"))
            if table is None:
                continue
            header, rows = table
            with self.subTest(report=record):
                self.assertTrue(
                    header,
                    f"{record} opens a `{PROBE_RESULTS_HEADING}` section with no table",
                )
                self.assertEqual(
                    missing_columns(header, required),
                    [],
                    f"{record}'s probe table drops columns the delivery templates "
                    f"mandate; copy the documented header: {self.documented_probe_columns()}",
                )
                self.assertEqual(
                    rows_recording_a_count(header, rows),
                    [],
                    f"{record} reports a count where the template requires the set "
                    "difference — name the tests that reddened, or `—` for a declared "
                    "green control",
                )


if __name__ == "__main__":
    unittest.main()
