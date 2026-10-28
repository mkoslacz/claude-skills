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

### Gate scope

`tools/lifecycle_gate_dispatch.py` launches this module for a staged guide package,
implementation report or verification report. Every test below therefore declares, on
itself, which gate runs it — the vocabulary lives once in `tests/gate_scope.py` and is
imported, never restated here (`OP-01`,
`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`):

- `staged-artifact` — the test reads one artifact's own text, so a file that was just
  staged can change its verdict. This module's contract-text readings over
  `references/runtime-execution.md`, the delivery skills and the top-level entrypoints
  are all of this class: any of them can itself be the staged file under the
  documentation role.
- `corpus-sweep` — the test's subject is a *set* of live tracked paths. It runs in both
  gates: whole in the whole-tree gate, narrowed to the staged subject in the staged
  gate, by exact record. The guide-plan sweeps are the headline members — their composed
  scope (committed additions **plus** guide-shaped paths staged as new in the index) is
  narrowed as a subject list and never as a rule, so a staged-new guide is still read
  against the full execution-plan template header, the empty-cell rule and its own
  per-guide ceiling, which stays empty for a subject with no adding commit.
- `whole-tree` — the test's subject is the reader itself: synthetic plan fixtures,
  mutation controls, and the pre-rule floors over the immutable committed corpus.
  Nothing it asserts changes because a file was staged.

An undeclared test runs in BOTH gates, never neither.
"""

from __future__ import annotations

import ast
import contextlib
import functools
import importlib
import inspect
import io
import json
import os
from collections import Counter
from collections.abc import Collection, Mapping
from datetime import UTC, datetime
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from unittest.mock import patch
from typing import Any, NamedTuple, cast

from markdown_it import MarkdownIt

from references import finding_guard, scratch_workspace
from tests.gate_scope import (
    CORPUS_SWEEP_SCOPE,
    PROSE_CONTRACT_SUBJECT,
    STAGED_ARTIFACT_SCOPE,
    STAGED_SUBJECT_ENVIRONMENT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    declared_gate_scopes,
    gate_scope,
    gate_scope_load_tests,
    module_test_cases,
    narrow_to_staged_subject,
    staged_subject_paths,
    sweeping_the_whole_corpus,
)
from tests.contract_support import (
    ROOT,
    TEMPLATE_MARKERS,
    active_instruction_markdown,
    contains_vendor_model,
    markdown_blocks,
    section_body,
    tracked_markdown_records,
    tracked_records,
)
from tools import (
    lifecycle_gate_dispatch,
    probe_runner,
    protected_runtime_record,
    round_evidence,
    worker_terminal_record,
)
from tools import tier_honouring as tier_read

# The one line that installs the shared selection. With no selector bound the standard
# suite is returned untouched, so `tools/concurrent_test_run.py` keeps running all of it.
load_tests = gate_scope_load_tests()


def narrowed_records(records: list[str]) -> list[str]:
    """`records` restricted to the bound staged subject, order preserved.

    The pure seam every `corpus-sweep` below reads. With no subject bound the list comes
    back unchanged — "no subject is bound" and "the bound subject is empty" are different
    states, and only the first may leave a sweep reading the whole corpus. Membership is
    by exact record, so a staged `docs/impl-guides/a.md` never narrows in `a.md.bak` or a
    longer path sharing its prefix.
    """

    return [
        record
        for record, _ in narrow_to_staged_subject(
            [(record, record) for record in records], staged_subject_paths()
        )
    ]


def empty_staged_subject_reason(kind: str) -> str:
    """The worded skip a sweep owes when its narrowed subject holds no subject at all.

    Never an empty green: the staged path and the declared class are both named, so a
    reader of the gate log can tell "this sweep had nothing of its kind staged" from
    "this sweep passed".
    """

    staged = staged_subject_paths()
    return (
        f"the staged subject {sorted(staged) if staged else []} holds no {kind}, so "
        f"this {CORPUS_SWEEP_SCOPE} has nothing to read in the staged gate; the "
        "whole-tree gate still sweeps the corpus"
    )


def gate_command_test_modules() -> tuple[str, ...]:
    """Every ``tests.*`` module named in ``tools.lifecycle_gate_dispatch.GATE_COMMANDS``.

    Derived from the dispatcher's own table rather than a written list, so an eighth
    reader (or a retired one) moves this set with no edit here — the same shape
    `tests/test_gate_reader_scope_contract.py`'s own `gate_reader_modules` uses,
    duplicated rather than imported because that module imports from this one and a
    reverse import would cycle.
    """

    modules: list[str] = []
    for command in lifecycle_gate_dispatch.GATE_COMMANDS.values():
        argv = [str(part) for part in command.argv]
        if "unittest" not in argv:
            continue
        for dotted in argv[argv.index("unittest") + 1 :]:
            if dotted.startswith("tests.") and dotted not in modules:
                modules.append(dotted)
    return tuple(modules)


# --- runtime execution contract -----------------------------------------------------
RUNTIME_REFERENCE = ROOT / "references" / "runtime-execution.md"
FIXTURES = ROOT / "tests" / "fixtures" / "runtime-execution"
GUIDE_PLAN_BASELINE_FIXTURE = FIXTURES / "guide-plan-defect-baseline.json"
GUIDE_PLAN_BASELINE_MEASURED_AT_COMMIT = "7caa24a1df736bde07e37f52c1731486a9e38a2a"
# The second mapping in that same fixture was measured later, so it carries its own
# commit: every guide it records must be reachable from *this* one, and the newest
# guides it holds post-date the plan mapping's measurement entirely.
GUIDE_WAVE_DEPENDENCY_BASELINE_MEASURED_AT_COMMIT = (
    "1b6aba4370186a887d1718b4438395aa8d681663"
)
# The three guide-content readers added to the dependency sweep share its subject
# derivation but retain independent ceilings.  This commit is the last committed
# guide corpus measured when those cells were introduced; a staged-new guide can
# never enter any of the mappings because it has no adding commit.
GUIDE_CONTENT_READER_BASELINE_MEASURED_AT_COMMIT = (
    "c39821c7e9684ef059e495cf3c77f9761aa79334"
)
# Last toolkit commit whose immutable guide corpus predates the live creation-owner
# sweep.  New staged guides and later committed additions receive no historical
# ceiling.  A foreign target cannot contain this toolkit commit, so all of its
# committed guide additions are prospective subjects.
GUIDE_CREATION_OWNERSHIP_BOUNDARY_COMMIT = "861b47ff9a85c977a169945759d3b1d7b8fea838"
ARTIFACT_TARGET_ROOT_ENVIRONMENT = "LIFECYCLE_GATE_TARGET_ROOT"
PROTECTED_ADMISSION_HEADING = "## Protected independent admission"
LAUNCHED_ADMISSION_PHRASES = (
    "freshly launched sub-agent",
    "explicit model and effort selectors",
    "an inline top-level session cannot satisfy this requirement",
)
DIRECT_PROTECTED_ADMISSION_HEADING = "### Direct protected-admission record"
# The record, receipt and writer-row members have exactly one spelling — the producer's.
# A second copy here would let a producer-side rename pass this consumer unchanged, which is
# the drift `references/runtime-execution.md`'s "verbatim code-owned receipt" exists to stop.
DIRECT_PROTECTED_ADMISSION_SCHEMA_PREAMBLE = (
    "schema = direct-protected-admission-v1",
    "verifier_resolved_model",
    "verifier_resolved_effort",
    "admission_started_at",
)
DIRECT_PROTECTED_RECORD_FIELDS = protected_runtime_record.RECORD_FIELDS
DIRECT_LAUNCH_RECEIPT_FIELDS = protected_runtime_record.RECEIPT_FIELDS
DIRECT_RECEIPT_ENVELOPE_BINDINGS = (
    "expected_base",
    "no_history_run_id",
    "execution_owner",
    "verdict_owner",
)
DIRECT_VERIFIER_ENVELOPE_BINDINGS = (
    ("verifier_resolved_model", "resolved_model"),
    ("verifier_resolved_effort", "resolved_effort"),
)
DIRECT_WRITER_ROW_FIELDS = protected_runtime_record.WRITER_FIELDS
# The document keeps its own fixed, human-readable order; only these comparisons derive, and
# they compare sets, so reordering the document alone never reddens.
DIRECT_PROTECTED_ADMISSION_SCHEMA_KEY_SETS = (
    ("direct_launch_receipt", DIRECT_LAUNCH_RECEIPT_FIELDS),
    ("admitted_writer_rows", DIRECT_WRITER_ROW_FIELDS),
)
DIRECT_SCHEMA_KEY_LINE_RE = re.compile(
    r"(?P<name>[a-z_]+) = (?:\{(?P<object>[^{}]*)\}|\[\{(?P<rows>[^{}]*)\}, \.\.\.\])\Z"
)
DIRECT_TEMPLATE_SOURCE = "**Source:** `{guide}`, `{impl report}`, `{prior head|`none`}`"
DIRECT_TEMPLATE_ADMISSION_SECTION = "## Protected independent admission"
DIRECT_TEMPLATE_ADMISSION_INSTRUCTION = (
    "Emit exactly one canonical lower-case `json` fence with `schema` "
    "`direct-protected-admission-v1`, following `references/runtime-execution.md`; no prose, "
    "implementation metadata, inherited setting, or default substitutes a field."
)
DIRECT_TEMPLATE_JSON_FENCE_REQUIREMENT = (
    "Emit exactly one canonical lower-case `json` fence with `schema`"
)
DIRECT_TEMPLATE_ADMISSION_BLOCK = (
    "## Protected independent admission\n\n"
    "Emit exactly one canonical lower-case `json` fence with `schema`"
)
PRE_ADMISSION_BLOCKED_MARKER = "pre-admission-blocked-v1"
PRE_ADMISSION_BLOCKED_RUNTIME_FRAGMENTS = (
    "### Pre-admission blocked disposition",
    "Before semantics, unavailable direct facts permit only:",
    "The missing-coordinate field occurs exactly once and carries one non-blank, backticked top-level",
    "receipt-producing launch-call field occurs exactly once",
    "- **Missing admission coordinate:** `{exact direct-record or direct_launch_receipt key}`",
    "- **Receipt-producing launch call:** `{exact selected preflight launch call}`",
    "No direct section/JSON; real 40-hex `Commit`.",
    "Only nonempty `Card verification` table",
    "empty `Probe results`",
    "nonempty `Falsifiability samples`",
    "Card Outcome is `not checked`",
    "Handoff State is `blocked`",
    "Evidence is `Admission facts unavailable.`",
    "one canonical no-measurement row/card.",
    "No other heading/prose, `IV-nn`, nonempty `Findings`, expected effect, or semantic verdict.",
    "Unmarked reports use direct record above.",
)
PRE_ADMISSION_BLOCKED_VERIFIER_FRAGMENTS = (
    "## PRE-ADMISSION BLOCKED FORM",
    "exactly one `Missing admission coordinate` field naming a non-blank top-level direct-record or",
    "exactly one `Receipt-producing launch call` field bound to the selected preflight route",
    "sole `pre-admission-blocked-v1` field in `## Verification moment`",
    "no direct section/JSON.",
    "Card verification, Probe results, Falsifiability samples, and Handoff follow",
    "Card Evidence is `Admission facts unavailable.`",
    "Card Outcome is `not checked`",
    "Handoff State is `blocked`",
    "Probe has no rows, samples canonical.",
    "No other heading/prose, semantic verdict/finding, or `IV-nn`.",
    "- **Protected admission:** `pre-admission-blocked-v1`",
)
GENERIC_MECHANICAL_ENVELOPE_REQUIREMENT = (
    "Its separate mechanical envelope carries base/recovery, routing, owners, workspace, "
    "fallback, and escalation."
)
DIRECT_PROTECTED_REQUIRED_FRAGMENTS = (
    "one complete **Markdown** record",
    "exact `## Protected independent admission` section",
    "not a sidecar, cache, registry, or an inferred session property",
    "exactly one lower-case `json` fence holding one canonical compact object",
    "duplicate keys, another fence, or prose substituted for a field is `BLOCKED`.",
    "`schema` is exactly `direct-protected-admission-v1`.",
    "`direct_launch_receipt` is the verbatim code-owned receipt",
    "not report prose or an implementation report.",
    "It supplements, never narrows or replaces, the existing complete `mechanical_launch_envelope`.",
    "Its `accepted_model` and `accepted_effort` equal the separate verifier fields;",
    "sorted, duplicate-free complete set",
    "`admitted_writer_rows` are sorted uniquely by `owner`",
    "owner set equals that receipt set exactly",
    "no missing, extra, duplicate, or shared row",
    "terminal state `complete` or `blocked`",
    "`expected_base` and every `final_head` are full lowercase 40-character commit SHAs",
    "`final_head` is bound to the writer's own terminal receipt, not the integrated commit's SHA.",
    "RFC 3339 `joined_at` strictly before `admission_started_at`",
    "clean `workspace_closeout`.",
    "The existing `Protected admission` line carries exactly one parseable, backticked value for each of",
    "`resolved_model`, `resolved_effort`, `expected_base`, `no_history_run_id`, `execution_owner`, and `verdict_owner`.",
    "Those six values exactly equal the direct record/current complete envelope; its code-owned RFC 3339 `issued_at` exactly equals `admission_started_at`.",
    "A prior or copied receipt is not reusable.",
    "fresh verifier with explicit model and effort selectors accepted by that launch call",
    "retain its launch receipt.",
    "configuration default, inherited session setting, implementation rung, or prose assertion never proves either verifier coordinate.",
    "cannot expose the accepted model, effort, receipt, writer set, or any equality/timing/HEAD fact, the report is `BLOCKED` before semantic verification",
    "it does not infer or degrade the missing value.",
    "A later R2 verifier cites immutable R1 B0 only as prior evidence; it never copies, re-seals, or treats it as its direct-admission record.",
)
RETAINED_IMPL_VERIFY_CONTRACTS = (
    (
        "## MUTATION-PROBE WORKSPACE",
        (
            "real active installed skill path, not the target repository/current directory.",
            "all implementation owners are terminal",
            "fresh verifier one unique `verifier:<identity>` for its serial spec batch at the exact 40-character target commit; specs and overlays are target-relative:",
            "JSON admission, result, and exact owner-local closeout evidence.",
            "source status, tracked/untracked bytes, index, local/shared Git configuration, refs, and Git administration unchanged",
            "limits, conservative estimate/method, observed pre/post bytes, live owner concurrency, refusal, closeout, source integrity, and final audit.",
            "Never fall back to source execution, another checkout route, or a private object store.",
            "`## Managed mutation-probe worktrees` boundary: macOS-only; otherwise refuse before allocation and record that refusal.",
        ),
    ),
    (
        "## INPUT",
        (
            "Input is fail-closed; there is no omitted-path mode and no automatic selection.",
            "both exact grammar arguments; reject a missing path, discovery syntax, multiple candidates, pre-5.0 lineage that needs guessing, or a guide/report pair that fails validation.",
            "Load only source reports and the implementation report linked from those exact inputs.",
            "A re-measurement names the same original guide: a `partial`, `failed`, or `blocked` card repaired later can converge, never discover/create a replacement guide.",
        ),
    ),
    (
        "## REPORT FORMAT",
        (
            "minute stamp identifies the round: re-verification writes a **new** file, never editing/overwriting a committed one.",
            "`Source:` names exact guide, implementation-report, and `Previous verification-chain head` paths (`none` first pass).",
            "Same-minute rounds collide; immutability guard fails closed. Write the next minute.",
            "previous attempt's exact path, never discovered/latest.",
            "**No short form:** the per-card narrative is the audit trail a reader checks without re-running.",
        ),
    ),
)
RFC3339_INSTANT = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})"
)
LOWERCASE_FULL_HEAD = re.compile(r"[0-9a-f]{40}")
RUNTIME_LABELS = {"claude": "Claude Code", "codex": "Codex"}
INSTALL_TARGET = re.compile(r"\$HOME/\.([a-z0-9-]+)/skills")
STEP_ONE_HEADING = "## Step 1 — detect the runtime"
STEP_TWO_HEADING = "## Step 2 — map the reasoning tier"
EXECUTOR_AXIS_HEADING = "## Orchestrating runtime and execution runtime"
# IMPL-14 / OP-02 (…-1449). The finding's own `Read how`, kept as the regular
# expression it names rather than a paraphrase: the adapter modelled which runtime it
# *is* and never which runtime a card is dispatched to, and this reader returned `0` at
# emission. It is asserted non-zero here so the DoD's own observable is a test, not a
# number somebody re-typed into a report.
EXECUTOR_AXIS_READER = re.compile(
    r"execution runtime|dispatch(?:ed)? to (?:another|a different) runtime|delegat",
    re.IGNORECASE,
)
# The two halves of the axis. Both are asserted, because a file naming only one of them
# reads as a rename of Step 1 rather than as a second coordinate.
EXECUTOR_AXIS_ROLES = (
    "**orchestrating runtime**",
    "**execution runtime**",
)
# IMPL-84 / OP-04 (…-1656). The operator turned IMPL-14's fixed ceiling into a scope the
# dispatching turn selects, so the ceiling sentence is gone and its two constants with
# it. Each fragment is asserted on its own: a file that names the wide scope and drops
# the default sentence leaves a reader unable to say which scope is in force, and a file
# that keeps the scope words while restoring the ceiling wording is IMPL-14 again.
DELEGATION_SCOPE_CLAUSE = "**Delegation scope.**"
DELEGATION_SCOPE_FRAGMENTS = (
    "exactly one of two scopes and no third",
    "**all implementation tiers**",
    "**`economy` and `standard` only**",
    "The second is the scope in force whenever the operator enables delegation without "
    "naming one.",
)
DELEGATION_ORTHOGONALITY = "Delegation selects the executing process, never the rung"
DELEGATION_NO_TIER_MOVE = (
    "no scope demotes or promotes a card's tier in either direction"
)
DELEGATION_RETAINED_ECONOMY_FLOOR = (
    "the `independent verification` and `outcome measurement` rows of `## Task-class "
    "routing policy` still read `never economy` under both scopes"
)
# The exact ceiling wording IMPL-14 shipped, asserted **absent**. This is the one
# assertion that separates this contract from its predecessor: every other sentence of
# the axis is compatible with a file that still forbids delegating a named tier.
IMPL_14_CEILING_WORDING = (
    "`economy` and `standard` cards may resolve to a delegated execution runtime"
)
# The lifetime clause, one fragment per source the choice is forbidden to be inherited
# from. Deleting any single one of them reddens: a list that survives losing "a Goal
# package" is a list nobody is checking.
EXECUTOR_LIFETIME_CLAUSE = "**The choice lasts one Review Cycle invocation.**"
EXECUTOR_LIFETIME_FRAGMENTS = (
    "structured operator act",
    "every `/start-impl` dispatch inside that invocation",
    "Each dispatch cites the act and active invocation ID",
    "never inherited by a new invocation",
    "not from a guide",
    "a Goal package",
    "`Start profile`",
    "a previous cycle",
    "never a change of executor",
    "standalone `/start-impl` dispatch",
)
EXECUTOR_START_PROFILE_PROHIBITION = (
    "`Start profile` admits exactly `default` and `promoted`"
)
EXECUTOR_WORKSPACE_CLAUSE = (
    "**The workspace mode is unchanged and still resolved by Step 3.**"
)
EXECUTOR_STEP_ONE_SENTENCE = (
    "Step 1 answers the orchestrating half of the axis above and only that half"
)
REPORT_RECORD_HEADING = (
    "## What the implementation report and verification report must record"
)
# IMPL-15 / OP-04 (…-1449). The admission contract already demanded a launch receipt and
# a terminal writer record, and the runtime record map already named both halves for
# Codex — what was missing is the binding that makes a delegated card's own report cite
# them. Each fragment is asserted separately because the load-bearing half is the last
# one: a bullet that demands the receipt but lets the report name the model the plan
# asked for proves nothing about what actually ran.
DELEGATED_REPORT_FRAGMENTS = (
    "for a **delegated card**",
    "an implementation card whose execution owner is another runtime",
    "the exact launch receipt and writer terminal record",
    "the `Runtime record map` above names for that execution runtime",
    "cited by that map's row for the runtime",
    "the model and effort **that record actually carries**",
    "never the pair the plan requested",
)
# The map is cited, not copied. A literal rollout path inside the report-record list
# would be a second copy of the map's Codex row, free to age away from the row itself.
DELEGATED_REPORT_FORBIDDEN_LITERALS = (
    "rollout-",
    "$CODEX_HOME",
    ".jsonl",
    "session_meta",
    "task_complete",
)
# The wave half. One constant per clause, because the rule has three independent ways of
# being hollowed out: dropping the split-or-refuse resolution, dropping the demotion
# prohibition, and dropping the promotion prohibition.
DELEGATED_WAVE_RESOLUTION = (
    "A guide execution wave that mixes **delegated cards** with a card whose tier the "
    "delegation scope in force does not admit is that plan defect at wave scale, and it "
    "splits into separate waves or refuses."
)
# IMPL-84 keeps the rule and makes its condition scope-aware. Without this branch the
# rule reads as an unconditional `high` ban again, which is the wording it replaced.
DELEGATED_WAVE_SCOPES = (
    "Under the default narrow scope the unadmitted tier is `high`; under the wide scope "
    "every implementation tier is admitted and no such pairing arises."
)
DELEGATED_WAVE_NO_DEMOTION = (
    "Demoting the unadmitted card into the delegated executor is forbidden."
)
DELEGATED_WAVE_NO_PROMOTION = (
    "Promoting a delegated card to the unadmitted card's tier to keep the bundle "
    "together is forbidden too."
)
# Step 2's per-turn multi-agent opt-in bullet. It has nothing to do with delegation and
# is pinned here precisely for that reason: it is the only `never does` left inside the
# routing-policy span the OP-04 reader slices, so a reword of it would move that
# finding's ceiling count without touching the contract the count is about.
STEP_TWO_OPT_IN_PIN = (
    "Merely emitting a condition in `plan-only` or standalone goal mode never does"
)
DELEGATED_WAVE_NOT_MAX = "The `max()` uplift above cannot resolve it"
DELEGATED_WAVE_INERT = "A wave carrying no delegated card reaches none of this rule"
# IMPL-18 / OP-01 (…-2154). A live read-only probe answered three questions, returned two
# correctly, and returned `VERSION=1.0.1` against a true `12.0.1` — after printing the
# correct value itself one command earlier. Exit status `0`, well-formed output, nothing
# in the reply distinguishing the wrong field. `impl-verify` already gives an
# implementation report exactly this standing; nothing gave it to a delegated runtime.
DELEGATED_EXECUTION_HEADING = "## Delegated execution"
PARALLEL_DELEGATED_WAVE_SENTENCES = {
    "references/runtime-execution.md": (
        "A guide wave launches delegated agents in parallel with one thread per agent "
        "and one worktree per agent, each with its own launch context; collection then "
        "takes N+1 captures (N agents plus the orchestrator)."
    ),
    "start-impl/SKILL.md": (
        "Run `python3 <resolved-toolkit>/tools/codex_wave.py --guide <guide> --wave "
        "<N> --base <SHA> --prompt-file <brief>…`: parallel agents, each with one thread, "
        "worktree and launch context; N+1 captures (agents plus orchestrator)."
    ),
}
DELEGATED_CLAIM_SET_RULE = (
    "A delegated runtime's returned values are a **claim set to re-measure, never "
    "evidence**"
)
# Each clause is asserted on its own: the rule survives being hollowed out one clause at
# a time, and the clean-exit clause is the one the measured failure actually needed.
DELEGATED_CLAIM_SET_CLAUSES = (
    (
        "re-measurement standing",
        "the orchestrator's own independent re-measurement is the admissible reading",
    ),
    (
        "clean-exit case",
        "Exit status `0` and well-formed output in the requested shape are not "
        "admission",
    ),
    (
        "values, not the task",
        "Re-measure the **values**, not the delegated task",
    ),
    (
        "unmeasured return is a defect",
        "A card recording a delegated return without that re-measure is a defect this "
        "contract names",
    ),
)
# IMPL-19 / IV-07. The bypass flag was never the only exposure: `approval: never` and
# `sandbox: danger-full-access` live in the operator's own config, so the launch must pin
# its own sandbox. IMPL-1 (…-2155): one exact value per task class, never a free choice
# and never the widest one — a delegated round that produces artifacts cannot run under
# a read-only sandbox at all, which is why the pin is now class-indexed rather than
# scalar.
DELEGATED_SANDBOX_PIN = (
    "pins its sandbox explicitly, and **the task class decides which value is "
    "admissible**"
)
# Each admitted value is read together with the class that may use it, so naming the
# writing value on its own — or dropping the class it belongs to — reddens by name.
DELEGATED_SANDBOX_TASK_CLASSES = (
    (
        "read-only task class",
        "a launch that only asks a question or runs a probe pins `--sandbox read-only`",
    ),
    (
        "artifact-producing task class",
        "a launch that produces artifacts pins `--sandbox workspace-write`",
    ),
)
# IMPL-1 (…-2155). A linked worktree's index lock lives in the primary checkout, outside
# what `--sandbox workspace-write` makes writable, so the executor cannot commit even
# when it can write. The orchestrator commits on its behalf.
DELEGATED_NEVER_COMMITS = (
    "A delegated runtime never commits, and the orchestrating session commits on its "
    "behalf"
)
# IMPL-1 (…-0421) / OP-01. The section already decided a probe's sandbox and said
# nothing about its pair, so every probe ran on whatever model the recipe typed. The
# tier is now stated beside the sandbox rule it completes, and the resolver — not the
# recipe — answers it.
DELEGATED_PROBE_TASK_CLASS = (
    "A probe — a question, a smoke turn, a child-thread check — is the `economy` task "
    "class, and it resolves its pair through the resolver exactly as a card does, never "
    "from a literal model typed into a recipe: `resolve_codex_pair('probe', 'default', "
    "<catalogue>)` is that resolution, and `--task-class probe` on either launch route "
    "performs it and pins the read-only sandbox above."
)
# IMPL-3 (…-0836) / OP-03. The probe rule above decided a probe's tier and sandbox while
# every launch route still demanded a guide wave to declare against, so a question with no
# guide behind it was refused before the daemon was reached. This sentence is the other
# half: the context a probe launches with, and the declaration it does not owe.
DELEGATED_GUIDE_LESS_PROBE = (
    "A probe or a read-only listing launches with a probe context that names no guide "
    "wave: its `task_class` is that probe class, its pair is resolved through the "
    "resolver above, and its call is recorded with `provenance` naming the probe, no "
    "wave being declared because a probe has none."
)
# IMPL-7 (…-0421) / OP-07. The adapter reads child rollouts by `parentThreadId`; the
# contract called their admission eventual until this sentence bound it to a writer row
# and named the refusal a launch owes when the children cannot be read.
DELEGATED_CHILD_EVIDENCE = (
    "A `multi_agent` child's rollout is a writer row of its own: it carries its own "
    "accepted pair, is read by `parentThreadId` from the root thread, and a launch "
    "whose children cannot be read refuses `DELEGATED_CHILDREN_UNREADABLE` before any "
    "child row is admitted."
)
DELEGATED_SANDBOX_CORRECTIONS = (
    (
        "not-a-CLI-default correction",
        "are **not** CLI defaults but settings in the operator's own "
        "`~/.codex/config.toml`",
    ),
    (
        "measured override evidence",
        "zsh:1: operation not permitted: ps",
    ),
)

DELEGATED_COORDINATE_CLAUSES = (
    (
        "model/effort invocation pin",
        "pins model and effort explicitly on the invocation with `--model` and `-c model_reasoning_effort=<resolved effort>`",
    ),
    (
        "unreachable model preflight",
        "queries every `model/list` page with hidden models included, and refuses an unavailable pair as `DELEGATED_MODEL_UNREACHABLE`.",
    ),
    ("minimum CLI version", "requires at least **codex-cli 0.153.3**"),
    (
        "per-child coordinate resolution",
        "Where an in-session Codex multi-agent call exposes per-sub-task model and "
        "reasoning selectors, resolve and record both for each child rather than "
        "inheriting a wave-wide pair.",
    ),
)

DELEGATED_GATE_CLAUSES = (
    (
        "process-inspection denial",
        "`--sandbox workspace-write` forbids process inspection, so tests that invoke `ps` can be refused by the harness independently of product correctness",
    ),
    (
        "whole-tree verdict owner",
        "A delegated runtime does not take the whole-tree verdict; the orchestrator runs the integrated whole-tree gate outside the delegated sandbox, and a gate owner resolved under `## Independent judgment routing` interprets it",
    ),
    (
        "unavailable gate disposition",
        "When a delegated gate is unavailable, report the refusal and its cause and continue; never convert an unavailable gate into a card outcome or silently ignore a failing gate",
    ),
)

DELEGATED_LAUNCH_ROUTE_CLAUSES = (
    (
        "resolved executable",
        "**The launch resolves the executable it runs.** Select the newest valid executable from `PATH` or the `CODEX_HOME` standalone, skipping the toolkit wrapper; PATH order breaks ties. Log resolved absolute path/version. `PLUMBRULE_CODEX_BINARY` optionally pins an exact path; a missing target refuses. A newer npm outranks stale standalone. Fresh servers run that binary; catalogues bind to their process identity. Historical/foreign-process catalogues cannot establish live availability. Disk updates do not update daemon identity: observe its server version. Do not substitute models/profiles or ask operators to select transport. Grants stay repository-relative, never an operator's absolute home path.",
    ),
    (
        "exec source-kind visibility",
        '**Exec visibility.** `codex exec` does not attach to the local daemon; `thread/list` needs `sourceKinds: ["exec"]` and returns `notLoaded`. Claude Workflow\'s launcher is the visible waiter.',
    ),
    (
        "daemon-hosted thread",
        "**Other CLI/app-server hosts.** Watchable daemon threads use the uid-gated control socket `${CODEX_HOME:-$HOME/.codex}/app-server-control/app-server-control.sock`, WebSocket path `/`; `app-server proxy` does not upgrade bare JSON. Use initialize → initialized → thread/start → turn/start → turn/completed. Pin thread/start.model, turn/start.effort and read-only or workspace-write sandbox; refuse danger-full-access. Locate the native rollout through thread/read.",
    ),
    (
        "uid-gated control socket",
        "**Socket grants.** The socket carries no token; uid access can spend the account. Keep argv-shaped model/sandbox grants; wildcard client grants are as broad as `Bash(codex *)` and are refused.",
    ),
)

DELEGATED_CATALOGUE_CLAUSES = (
    (
        "historical seven-model catalogue and current targets",
        "The historical 2026-09-05 catalogue listed `gpt-6-astra` (the catalogue default), "
        "`gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna`, `gpt-5.5`, `gpt-5.4-mini`, and "
        "`gpt-5.3-codex-spark`. It proves no current availability. Targets are `gpt-6-astra`, "
        "`gpt-6.1-sol`, `gpt-6-luna`; resolve both coordinates against each dispatch's "
        "complete live `model/list`. An absent model or effort is a named refusal, never a fallback.",
    ),
    (
        "GPT-6 advisory routing",
        "The GPT-6 column governs routes, never the catalogue-default label. Record the exact accepted "
        "effort. Codex child `model` and `reasoning` selectors follow Step 2's live capability resolution; "
        "the resolver, grants and evidence contract admit each child under `## Delegated execution`.",
    ),
)
DELEGATED_SINGLE_MODEL_PREMISE = re.compile(
    r"\b(?:one|single) model\b|`gpt-6-(?:astra|sol|luna)` alone", re.IGNORECASE
)

ROUND_DELIVERY_CONTRACT_CLAUSES = (
    (
        "runtime producing-commit workspace sentence",
        "references/runtime-execution.md",
        "The writer's producing commit is made in the writer's own workspace from the "
        "captured bytes, and the orchestrator cherry-picks it onto the primary "
        "checkout; `collect` resolves `final_head` from that clean workspace.",
    ),
    (
        "runtime two-commit and closeout paragraph",
        "references/runtime-execution.md",
        "The first commit is byte-verbatim: delegated bytes are committed verbatim "
        "first as the writer's own commit. Any defect found by the orchestrator's "
        "re-measurement belongs to a second "
        "integration-writer commit with the round reports and is never folded into "
        "the writer commit. After the verbatim commit, take a refreshed "
        "`retained-clean` capture and only then run `git worktree remove "
        "<worker-checkout>`; the order matters because a capture stores Git object "
        "IDs rather than file bytes.",
    ),
    (
        "runtime integration amendment paragraph",
        "references/runtime-execution.md",
        "An integration amendment to a writer-owned path is admissible only when "
        "the structurally marked integration capture claims that path; the caller "
        "cannot obtain the role by choosing an owner name. Collection also emits "
        "`writers`, the exact receipt-backed projection consumed by admission.",
    ),
    (
        "runtime admitted-state and native-writer paragraph",
        "references/runtime-execution.md",
        "Turn the collection into the verifier's state only with `python3 "
        "<resolved-toolkit>/tools/round_evidence.py admitted-state --root "
        "<target-repository> --collected <collection.json> --guide <guide> --runtime <verifier "
        "runtime> --orchestrator-runtime <host runtime> --native <verifier record> "
        "--execution-owner <id> --verdict-owner <id> --output <state.json>`; the "
        "command derives every writer row from "
        "`writers` and the verifier coordinates from that native record. A collected "
        "row carrying its code-owned `terminal_receipt` and "
        "capture-derived `joined_at` needs no native writer record, including the "
        "integration writer. If native writer records are supplied, enumerate each "
        "file with one paired, repeatable `--writer-runtime <runtime> "
        "--writer-native <path>`; their writer rows are unioned and a duplicate owner "
        "refuses.",
    ),
    (
        "runtime isolated delegated exception paragraph",
        "references/runtime-execution.md",
        "That commit block is carried only for a harness-managed card worker. It is "
        "not carried for a delegated execution runtime: that runtime never commits, "
        "even when its checkout is isolated.",
    ),
    (
        "runtime delegated workspace closeout paragraph",
        "references/runtime-execution.md",
        "For delegated closeout, the orchestrator commits the returned bytes "
        "verbatim, takes the refreshed `retained-clean` capture, and then runs "
        "`git worktree remove <worker-checkout>`; the delegated runtime does not run "
        "the commit, tag, or removal steps itself.",
    ),
    (
        "wave-close two-commit, closeout, and launch paragraph",
        "references/runtime-execution.md",
        "Here `re-measured output` means the returned byte set after its claims were "
        "checked, not a repaired set: commit delegated bytes verbatim first as the "
        "writer's own commit. A defect found by that re-measurement is repaired only "
        "in a second "
        "integration-writer commit together with the round reports, never folded "
        "into the writer commit. After the verbatim commit, refresh the capture to "
        "record `retained-clean`, then run `git worktree remove <worker-checkout>`; a "
        "capture stores object IDs, so closing the workspace before that commit "
        "exists is forbidden. Resolve the delegated route with `python3 "
        "<resolved-toolkit>/tools/codex_thread.py --resolve`: use the daemon-hosted "
        "`<resolved-toolkit>/tools/codex_thread.py` route when watchability is required, and its explicit "
        "`tools/codex exec` fallback otherwise; never let a bare `codex` chosen from "
        "`PATH` stand in for either route.",
    ),
    (
        "wave-gate subject paragraph",
        "start-impl/SKILL.md",
        "The subject of wave *N*'s entry is the gate run over wave *N*'s own writer "
        "set at `<wave N base>..<wave N integration commit>`, taken before any "
        "report, worker-report, stage-table, `CLAUDE.md` or version commit. "
        "The regenerated post-report collection is a different subject and is never "
        "recorded in this field.",
    ),
    (
        "context-budget integration paragraph",
        "start-impl/SKILL.md",
        "When mandatory-path prose changed, commit those inputs, then run `python3 "
        "<resolved-toolkit>/tools/context_budget_rerecord.py apply --advance-provenance` "
        "before the whole-tree run. Declare its three outputs — "
        "`tests/fixtures/skill-behaviour/context-budget.json`, "
        "`tests/test_skill_behaviour.py`, and `CLAUDE.md` — in the integration "
        "writer's owned set. If the tool requires an output commit, commit its generated "
        "outputs and repeat that same command: the second pass derives provenance from "
        "the existing commit, never a future SHA. This intermediate state is not verified. "
        "Never hand-edit the fixture; require the final verified result and run "
        "`python3 <resolved-toolkit>/tools/context_budget_rerecord.py check` before the "
        "final output commit.",
    ),
    (
        "card-carrying receipt scope",
        "start-impl/SKILL.md",
        "- **Worker terminal receipts:** {one canonical "
        "worker-terminal-receipt-v1 per card-carrying worker, or the exact blocked "
        "reason}",
    ),
    (
        "integration-writer report field",
        "start-impl/SKILL.md",
        "- **Integration writer:** {the exact `round_evidence.py capture "
        "--integration-owner …` command and the base it will be taken from; the "
        "capture necessarily follows this commit | `not applicable`}",
    ),
    (
        "verifier generated-bundle and admitted-state paragraph",
        "impl-verify/SKILL.md",
        "The verifier is handed the unchanged collection JSON (`manifest`, "
        "`terminal_records`, `receipts`, and `writers`), the pre-launch declaration, "
        "its own native verifier record, and one paired `--writer-runtime` / "
        "`--writer-native` value for each native writer record that remains necessary. "
        "Derive the only admissible `--state` file with `python3 "
        "<resolved-toolkit>/tools/round_evidence.py admitted-state --root "
        "<target-repository> --collected <collection.json> --guide <guide> "
        "--cards <attempted IDs> --runtime <verifier "
        "runtime> --orchestrator-runtime <host runtime> --native <verifier record> "
        "--execution-owner <id> --verdict-owner <id> --output <state.json>`, then "
        "pass that output unchanged to "
        "`protected_runtime_record.py --state`; no writer row or verifier coordinate "
        "is hand-authored.",
    ),
    (
        "verification collection field",
        "impl-verify/SKILL.md",
        "- **Round evidence collection:** {the exact `round_evidence.py collect` "
        "command, its exit status, and the admitted HEAD it ran against}",
    ),
    (
        "protocol delegated commit-scope paragraph",
        "references/worker-execution-protocol.md",
        "This commit obligation applies only to a card-carrying harness worker. It "
        "does not apply to a delegated execution runtime, which never commits; the "
        "orchestrator owns that runtime's verbatim writer commit, integration-writer "
        "repair commit, refreshed capture, and workspace closeout.",
    ),
)


def writer_provenance_defects(runtime: str, executor: str) -> list[str]:
    """Read each provenance obligation, including the caller's commit barrier."""
    clauses = {
        "barrier": "No commit may land between the last writer's terminal event and admission",
        "writer binding": "`final_head` is bound to the writer's own terminal receipt",
        "complete union": "must be contained in the union of terminal writer paths, and every other union path must hold a value an admitted, re-read writer produced",
        "produced bytes": "path's mode, type and object ID",
        "report writer": "Report and stage-table commits need their own terminal evidence writers",
    }
    body = " ".join(section_body(runtime, PROTECTED_ADMISSION_HEADING).split())
    errors = [
        f"writer provenance omits {name}"
        for name, clause in clauses.items()
        if clause not in body
    ]
    if clauses["barrier"] not in " ".join(executor.split()):
        errors.append("executor omits writer provenance barrier")
    return errors


def delegated_execution_defects(text: str) -> list[str]:
    """IMPL-18 / IMPL-19: delegated returns are a claim set, and the launch pins a
    sandbox.  Both live in one section and are read separately from the rung rule under
    `## What the implementation report and verification report must record`.
    """

    try:
        body = " ".join(section_body(text, DELEGATED_EXECUTION_HEADING).split())
    except ValueError:
        return ["the `## Delegated execution` section is missing"]
    defects: list[str] = []
    if " ".join(DELEGATED_CLAIM_SET_RULE.split()) not in body:
        defects.append("the claim-set rule is missing")
    for label, clause in (
        DELEGATED_CLAIM_SET_CLAUSES
        + DELEGATED_SANDBOX_CORRECTIONS
        + DELEGATED_COORDINATE_CLAUSES
        + DELEGATED_LAUNCH_ROUTE_CLAUSES
        + DELEGATED_GATE_CLAUSES
    ):
        if " ".join(clause.split()) not in body:
            defects.append(f"the delegated-execution contract omits the {label}")
    if " ".join(DELEGATED_SANDBOX_PIN.split()) not in body:
        defects.append("the delegated launch contract pins no exact sandbox value")
    for label, clause in DELEGATED_SANDBOX_TASK_CLASSES:
        if " ".join(clause.split()) not in body:
            defects.append(f"the delegated launch contract omits the {label}")
    if " ".join(DELEGATED_NEVER_COMMITS.split()) not in body:
        defects.append("the delegated-execution contract omits the never-commits rule")
    if " ".join(DELEGATED_PROBE_TASK_CLASS.split()) not in body:
        defects.append("the delegated-execution contract routes no probe to a tier")
    if " ".join(DELEGATED_GUIDE_LESS_PROBE.split()) not in body:
        defects.append(
            "the delegated-execution contract launches no probe outside a guide wave"
        )
    if " ".join(DELEGATED_CHILD_EVIDENCE.split()) not in body:
        defects.append(
            "the delegated-execution contract binds no child rollout to a writer row"
        )
    return defects


def parallel_delegated_wave_defects(texts: Mapping[str, str]) -> list[str]:
    """IMPL-2: both operator surfaces pin one concurrent N-agent launch."""

    return [
        f"{path} omits the parallel delegated-wave sentence"
        for path, sentence in PARALLEL_DELEGATED_WAVE_SENTENCES.items()
        if path not in texts
        or " ".join(sentence.split()) not in " ".join(texts[path].split())
    ]


def delegated_catalogue_defects(text: str) -> list[str]:
    """Keep the dated Codex calibration on the measured catalogue and live routing."""

    collapsed = " ".join(text.split())
    defects = [
        f"the delegated Codex calibration omits the {label}"
        for label, clause in DELEGATED_CATALOGUE_CLAUSES
        if " ".join(clause.split()) not in collapsed
    ]
    if DELEGATED_SINGLE_MODEL_PREMISE.search(collapsed):
        defects.append(
            "the delegated Codex calibration restores a single-model premise"
        )
    return defects


def round_delivery_contract_defects(texts: Mapping[str, str]) -> list[str]:
    """Read the two-commit, closeout, admission, and report-field contract as one set."""

    collapsed = {name: " ".join(text.split()) for name, text in texts.items()}
    return [
        f"{path} omits the {label}"
        for label, path, clause in ROUND_DELIVERY_CONTRACT_CLAUSES
        if path not in collapsed or " ".join(clause.split()) not in collapsed[path]
    ]


# IMPL-24 / OP-01 (…-1713). The dispatch reference specified isolation only *inside* one
# `/start-impl` wave; a heading sweep for concurrency returned `[]` at emission, so the
# operator-facing question of what may overlap a running invocation had no written answer.
CROSS_INVOCATION_HEADING = "## Cross-invocation concurrency"
# The finding's own `Read how`, kept as the expression it names rather than a paraphrase.
CROSS_INVOCATION_READER = re.compile(
    r"concurren|overlap|simultan|schedul", re.IGNORECASE
)
# The two dimensions and the remedy each one actually has. They are asserted by separate
# tests below, never by one assertion either could satisfy, because the whole finding is
# that a reader who is told only one of them still hits the failure the other names.
TREE_COLLISION_LEAD = "**Tree/HEAD collision.**"
TREE_COLLISION_REMEDY = "**Remedy: isolation**"
MACHINE_CONTENTION_LEAD = "**Machine contention.**"
MACHINE_CONTENTION_REMEDY = "**Remedy: serialization**"
MACHINE_CONTENTION_ISOLATION_LIMIT = "Isolation does not cure this"
# IMPL-25 / OP-02 (…-1713). The rule about two measuring runs lived only in
# `docs/impl-guides/handover-20260819-1630.md`, a session artifact written for one
# successor, and welded together two causes its own evidence separates. These are the two
# sentences that carry it, asserted separately so deleting either reddens a test naming
# that cause alone. The reader below is the finding's own `Read how`, kept verbatim.
TWO_MEASURING_RUNS_RULE = "two measuring runs never share one checkout"
TWO_GATE_BLOCKS_RULE = "two full gate blocks never run at once regardless of checkout"
TWO_MEASURING_RUNS_READER = re.compile(
    r"two verifications|two measuring runs|second measurement into", re.IGNORECASE
)
BINDING_RULE_FILES = ("*/SKILL.md", "references/*.md", "CLAUDE.md", "AGENTS.md")
# The measured evidence for the machine half, cited by the name of the constant that
# owns the figure rather than by the figure, which goes stale on the next re-measurement.
MACHINE_CONTENTION_BUDGET_CONSTANTS = (
    "NODE_TEST_BUDGET_MS",
    "COVERAGE_PACKAGE_BUDGET_MS",
)
CROSS_INVOCATION_PAIRS = (
    "implementation beside verification",
    "two verifications",
    "two independent guides' attempts",
    "outcome review beside anything",
)
# `## Isolated workspace` owns the per-agent commit rule; this fragment of it is the
# duplicate the concurrency section must never grow.
ISOLATED_COMMIT_RULE_FRAGMENT = "When all your work is done you MUST commit it with"
RUNTIME_REFERENCE_SECTIONS = (
    EXECUTOR_AXIS_HEADING,
    STEP_ONE_HEADING,
    STEP_TWO_HEADING,
    "## Step 3 — choose the workspace mode",
    CROSS_INVOCATION_HEADING,
    "## Isolated workspace",
    "## Shared working directory",
    "## Single-agent sequential fallback",
    "## Mandatory HEAD precondition",
)
STALE_BASE_COMMIT = "8c86eae"
# The mandatory guide-level Start profile rule landed at this commit. Guides added before it
# are immutable historical artifacts; only guides whose adding commit descends from this boundary
# can be required to satisfy the checker.
GUIDE_START_PROFILE_BOUNDARY_COMMIT = "f2ee32e"
GUIDE_BASENAME = re.compile(r"(?:-impl-guide-|^guide-)(\d{8})-(\d{4})\.md$")
# The producing base of the removal-ownership and post-removal-wave rules. The guide
# committed at this boundary is their immutable measured fixture; guides added after
# it, including a staged-new guide with no adding commit yet, must satisfy both readers.
GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT = "d5faab98b7dcb1ab346ce6a3fb939103da04cf7b"
# The producing base of the modification-ownership rule, kept separate from the removal
# boundary above on purpose: round 16's guide is committed, immutable, and carries the
# breaches this rule measures, so appending the new reader to the removal sweep would
# redden on artifacts nobody may edit. Guides added after this boundary, a staged-new
# guide included, must satisfy `card_required_modification_path_defects`.
GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT = (
    "d885d8bdbadc1199c42ee02b3a02fdeaf8198c26"
)
# The producing base of the source-finding Scope-floor rule. It is the commit that adds
# round 18's own guide, and `boundary_skipped_guide_defects` below is what makes that
# admissible: the three defects that guide carries under the new reader are pinned by
# `BoundarySkippedGuideTests`, so the artifact this boundary can never sweep is recorded
# rather than invisible. Guides added after it, a staged-new guide included, must satisfy
# `card_source_finding_path_defects`.
GUIDE_SOURCE_FINDING_RULE_BOUNDARY_COMMIT = "27d449607cfd8d476a31c88c10edfa41792df442"
# The producing base of the guide-time-reading ownership rule. Round 25's guide is
# the clean boundary fixture: earlier guides carrying the measured defect are immutable,
# while guides added after this commit (and staged-new guides) must satisfy the reader.
GUIDE_READING_SCOPE_RULE_BOUNDARY_COMMIT = "29ffd1dc31f33fb0260b31f64227bd8ca5e75cfe"
# The 2026-08-17 recurrence, which is what separates prevention from detection: the
# precondition fired and the wave was wasted anyway, because "stop" was the only
# prescribed outcome. Pinned the way the first incident's commit is — the rule stays
# evidenced, not merely asserted.
SECOND_INCIDENT_EVIDENCE = "547,175 subagent tokens"
PRE_DISPATCH_STEP = re.compile(
    r"\bbefore launching\b[^.]{0,120}?\borchestrator\b", re.IGNORECASE
)
WORKER_BASE_MISMATCH_STOP = re.compile(
    r"any mismatch\b.*?\b(?:stops?|blocked)\b", re.IGNORECASE | re.DOTALL
)

# IMPL-2 (round 27): literal output from this card's 2026-09-09 measurement in
# the active linked worktree under `workspace-write`.  The expected base is a
# same-tree child of `started_head`, supplied from a temporary object directory;
# `git merge-base --is-ancestor HEAD <expected base>` exited 0 before each
# candidate.  Each command was issued alone.  All three failed before moving
# HEAD, and the source worktree remained clean.
WORKSPACE_WRITE_RECOVERY_MEASUREMENT = {
    "started_head": "9ef3905b3270a3a32aea544ac200e7b5f7d4fe28",
    "expected_base": "a199af195db908dad75df9a161492d9f494fcb41",
    "ancestor_proof_exit": 0,
    "head_after": "9ef3905b3270a3a32aea544ac200e7b5f7d4fe28",
    "status_after": "",
    "candidates": (
        (
            "git merge --ff-only a199af195db908dad75df9a161492d9f494fcb41",
            128,
            "",
            "fatal: update_ref failed for ref 'ORIG_HEAD': cannot lock ref "
            "'ORIG_HEAD': Unable to create "
            "'/Users/botmateusz/workspaces/claude/claude-skills/.git/worktrees/"
            "agent-23/ORIG_HEAD.lock': Operation not permitted\n",
        ),
        (
            "git reset --hard a199af195db908dad75df9a161492d9f494fcb41",
            128,
            "",
            "fatal: Unable to create '/Users/botmateusz/workspaces/claude/"
            "claude-skills/.git/worktrees/agent-23/index.lock': Operation not "
            "permitted\n",
        ),
        (
            "git checkout --detach a199af195db908dad75df9a161492d9f494fcb41",
            128,
            "",
            "fatal: Unable to create '/Users/botmateusz/workspaces/claude/"
            "claude-skills/.git/worktrees/agent-23/index.lock': Operation not "
            "permitted\n",
        ),
    ),
}

# --- what the canonical worker protocol tells a wave agent to run -------------------
#
# OP-02 (…-2339): the block later moved from `start-impl/SKILL.md` to the one canonical
# on-demand protocol told each agent "Run tests — all must pass (not just new ones)", so a wave of
# N agents ran the whole suite N + 1 times, N of them concurrently on one machine —
# measured at 985 tests and ~28 minutes a run. The obligation moves to the integrator;
# it does not disappear.
#
# The class is closed BY INVERSION, never by a phrase denylist. A denylist of
# whole-suite spellings ("all must pass", "full test suite", …) is the exact shape
# `tests/test_lightweight_contract.py` records as IV-07 and closes with
# `APPROVED_GUARD_BASE_ASSIGNMENTS`: it can only ever name the spellings someone
# already thought of. Here the subject set is derived instead — every instruction unit
# of the copied section that speaks about tests, suites or coverage at all — and each
# one must be a member of the approved scoped set below. Any other instruction, however
# spelled, fails by construction, because it is absent from a set rather than present
# on a list.
WORKER_PROTOCOL_HEADING = "## HOW TO IMPLEMENT A CARD"
WORKER_PROTOCOL = ROOT / "references" / "worker-execution-protocol.md"
# The single home each of the two one-home sweeps below asserts. Held as a name
# because both gates now read it: the staged gate asks whether any subject in view
# is a *second* home, the whole-tree gate that the home itself is still there.
UPLIFT_RULE_HOME = "references/runtime-execution.md"
EFFORT_RULE_HOME = "references/runtime-execution.md"
# The one active instruction allowed to mention `git clone`, for the same reason.
CLONE_MENTION_HOME = "references/managed-probe-worktrees.md"
EXECUTOR_SKILL = ROOT / "start-impl" / "SKILL.md"
VERIFIER_SKILL = ROOT / "impl-verify" / "SKILL.md"
TESTING_SUBJECT = re.compile(r"\b(tests?|testing|suites?|coverage)\b", re.IGNORECASE)
MARKDOWN_LIST_ITEM = re.compile(r"^\s*(?:\d+\.|[-*])\s+")

# The one instruction that carries the scoping rule. It is named apart from the set so
# the actor-scoping assertions run against the live derived text: the copied block's
# own header says its rules apply "whether executed by you or by a sub-agent", so an
# unconditional "run targeted tests" would also reach a solo orchestrator, whose full
# sweep lives in a section the agent prompt never carries.
AGENT_TEST_SCOPE_INSTRUCTION = (
    "6. **Run tests scoped to your role.** A wave agent runs only what its own "
    "modules and declared file scope reach, never the whole suite — the integrator "
    "runs that once (`AFTER ALL CARDS`). Solo, you are that integrator and still "
    "owe it. Neither scopes a fresh `/impl-verify`, where the full test suite, the "
    "full quality-gate block, and the holistic regression audit cover the whole "
    "tree, every time. Claiming a gate that was not run is a reporting defect."
)
INTEGRATOR_SWEEP_SECTION = "## AFTER ALL CARDS"
WAVE_ACTOR = "wave agent"
SOLO_ACTOR = "Solo, you are that integrator"

APPROVED_AGENT_TESTING_INSTRUCTIONS = frozenset(
    {
        "5. **Write tests** — match project conventions. For shared mechanisms: test "
        "the mechanism AND at least one consumer.",
        AGENT_TEST_SCOPE_INSTRUCTION,
        "This is the **fast tier** run — unit tests + coverage on changed files. "
        "Target: <30s. Mutation testing runs only in the final check (full tier), not "
        "per-card.",
        "1. **Determine what's available** — follow Fallback Hierarchy (coverage "
        "exists → run coverage; neither → skip).",
        "2. **Run fast test suite** (unit tests — no I/O, no network). If >1 min, "
        "profile slowest tests and optimize (max 2 iterations).",
        "3. **Run coverage** scoped to changed files.",
        "- **Don't skip tests.**",
    }
)

# The verifier carve-out is pinned as an AGREEMENT, not as two independent literals:
# the claim is read out of `impl-verify/SKILL.md` and then required verbatim in
# `start-impl/SKILL.md`. A fresh verifier still measures the whole tree — that single
# measurement is what makes verification independent — so wording readable as scoping
# a verifier's gates would be a worse regression than the duplicated suite runs the
# scoping rule removes. `impl-verify/SKILL.md` is deliberately left unedited by the
# card that added this guard, which is what makes the agreement a check on two
# independently authored files rather than on one round's phrasing.
WHOLE_TREE_MARKER = "cover the whole tree, every time"
VERIFIER_CLAIMS_EVIDENCE_SENTENCE = (
    "Treat the implementation report as a claim set to re-measure, not current "
    "evidence. Run the readings yourself; where your current measurement disagrees, "
    "your measurement is the finding."
)
EFF_02_READER_START = "1. **Group the cards by"
EFF_02_READER_END = "2. **Split each guide"
EFF_02_READER_START_LINE = re.compile(r"^1\. \*\*Group the cards by", re.MULTILINE)
EFF_02_READER_END_LINE = re.compile(r"^2\. \*\*Split each guide", re.MULTILINE)
EFF_03_READER_PHRASES = (
    "your measurement is the finding",
    "run the readings yourself",
    "never evidence that",
)
EFF_04_READER_START = "**Launch one agent per workstream**"
EFF_04_READER_END = "3. **Verify each workspace"
EFF_04_OPERATIVE_ITEM = re.compile(
    r"^3\. \*\*Verify each workspace\*\* at its applicable boundary: "
    r"verify an existing shared/sequential$"
)
EFF_04_HOST_FACTS = (
    "PATH",
    "wall clock",
    "node_modules",
    "interpreter",
    "timeout",
    "minutes",
)


def bounded_effect_reader(text: str, start: str, end: str) -> str:
    """Use an outcome reader's own immutable anchors, never a broader skill slice."""

    return text[text.index(start) : text.index(end)]


def effect_reader_per_agent_count(text: str) -> int:
    """Faithfully apply EFF-02's line-anchored awk range."""

    start = EFF_02_READER_START_LINE.search(text)
    end = EFF_02_READER_END_LINE.search(text, start.end() if start else 0)
    if start is None or end is None:
        raise ValueError("the published EFF-02 reader boundary is missing")
    lines = text.splitlines(keepends=True)
    tokens = MarkdownIt("commonmark").parse(text)
    boundary_items = [
        token
        for token in tokens
        if token.type == "list_item_open"
        and token.markup == "."
        and token.map is not None
        and (
            EFF_02_READER_START_LINE.match(lines[token.map[0]]) is not None
            or EFF_02_READER_END_LINE.match(lines[token.map[0]]) is not None
        )
    ]
    operative_starts = {token.map[0] for token in boundary_items if token.map}
    raw_starts = {
        text.count("\n", 0, start.start()),
        text.count("\n", 0, end.start()),
    }
    if operative_starts != raw_starts:
        raise ValueError("the published EFF-02 boundaries are not operative list items")
    raw_count = text[start.start() : end.end()].count("per-agent")
    item_spans = tuple(token.map for token in boundary_items if token.map is not None)
    operative_count = sum(
        sum(
            child.content.count("per-agent")
            for child in token.children or ()
            if child.type == "text"
        )
        for token in tokens
        if token.type == "inline"
        and token.map is not None
        and any(
            item_start <= token.map[0] < item_end for item_start, item_end in item_spans
        )
    )
    if operative_count != raw_count:
        raise ValueError(
            "the published EFF-02 policy is not operative list-item content"
        )
    return raw_count


def effect_reader_claim_evidence(text: str) -> bool:
    return any(phrase in text for phrase in EFF_03_READER_PHRASES)


def effect_reader_launch_brief(text: str) -> tuple[int, bool]:
    brief = bounded_effect_reader(text, EFF_04_READER_START, EFF_04_READER_END)
    return brief.count("\n - "), any(fact in brief for fact in EFF_04_HOST_FACTS)


def instruction_units(section: str) -> list[str]:
    """The section's instruction units, whitespace-normalized.

    A unit is one Markdown list item together with the lines wrapped under it, or one
    paragraph. Folding continuations into their own item is what stops an instruction
    from hiding on a continuation line, where a physical-line scan would miss it.
    """
    units: list[list[str]] = []
    current: list[str] = []
    for line in section.splitlines():
        if not line.strip():
            if current:
                units.append(current)
                current = []
            continue
        if MARKDOWN_LIST_ITEM.match(line):
            if current:
                units.append(current)
            current = [line]
            continue
        current.append(line)
    if current:
        units.append(current)
    return [" ".join(" ".join(unit).split()) for unit in units]


VERIFIER_CLAIM_EVIDENCE_INVERSES = (
    (
        re.compile(
            r"\btreat the implementation report as (?:the )?"
            r"(?:current|accepted) evidence\b",
            re.IGNORECASE,
        ),
        "the verifier treats an implementation report as current evidence",
    ),
    (
        re.compile(
            r"\b(?:do not|don't|skip)\s+(?:re-?run|run)\s+"
            r"(?:its|the)\s+readings\b",
            re.IGNORECASE,
        ),
        "the verifier permits skipping its independent readings",
    ),
    (
        re.compile(
            r"\baccept the report\s+(?:when|if)\s+(?:the\s+)?"
            r"(?:measurements|readings)\s+disagree\b",
            re.IGNORECASE,
        ),
        "the verifier permits accepting a report over a disagreeing measurement",
    ),
)


def verifier_claim_evidence_defects(section: str) -> tuple[str, ...]:
    """Reject direct inverse grants inside the operative Step 2c instructions."""

    units = "\n".join(instruction_units(section))
    return tuple(
        defect
        for prohibited, defect in VERIFIER_CLAIM_EVIDENCE_INVERSES
        if prohibited.search(units)
    )


def operative_workspace_verification_item_span(text: str) -> tuple[int, int]:
    """Locate the real numbered workspace-boundary item, never a fenced marker."""

    lines = text.splitlines(keepends=True)
    matches = [
        token
        for token in MarkdownIt("commonmark").parse(text)
        if token.type == "list_item_open"
        and token.map is not None
        and EFF_04_OPERATIVE_ITEM.fullmatch(lines[token.map[0]].rstrip("\n"))
    ]
    if len(matches) != 1:
        raise ValueError(
            f"expected one operative workspace verification item, found {len(matches)}"
        )
    match_map = matches[0].map
    if match_map is None:
        raise ValueError("operative workspace verification item has no source map")
    start_line, end_line = match_map
    return sum(map(len, lines[:start_line])), sum(map(len, lines[:end_line]))


def operative_workspace_verification_item(text: str) -> str:
    """Return the complete Markdown item that owns the real mode split."""

    start, end = operative_workspace_verification_item_span(text)
    return " ".join(text[start:end].split())


def agent_testing_instructions(section: str) -> list[str]:
    """Every instruction unit of the copied executor section that speaks about tests."""
    return [unit for unit in instruction_units(section) if TESTING_SUBJECT.search(unit)]


def cross_invocation_paragraph(body: str, lead: str) -> str:
    """The one paragraph of the concurrency section that opens with `lead`.

    Deleting that paragraph raises here, so each dimension is pinned by the test that
    names it instead of by a shared assertion the surviving dimension would satisfy.
    """
    for block in body.split("\n\n"):
        if block.lstrip().startswith(lead):
            return " ".join(block.split())
    raise AssertionError(f"{lead} paragraph missing from {CROSS_INVOCATION_HEADING}")


def ordered_steps(section: str) -> list[str]:
    """The section's numbered steps, in the order the procedure runs them."""
    return [unit for unit in instruction_units(section) if re.match(r"\d+\.\s", unit)]


def verifier_whole_tree_claim(text: str) -> str:
    """The verifier's own fragment naming what it measures whole.

    Read out of `impl-verify/SKILL.md` rather than written here, so the two skills are
    checked against each other instead of against this file's memory of them.
    """
    collapsed = " ".join(text.split())
    starts = [
        match.start() for match in re.finditer(re.escape(WHOLE_TREE_MARKER), collapsed)
    ]
    if len(starts) != 1:
        raise ValueError(
            f"expected exactly one {WHOLE_TREE_MARKER!r} claim, found {len(starts)}"
        )
    end = starts[0] + len(WHOLE_TREE_MARKER)
    return collapsed[collapsed.rfind(":", 0, starts[0]) + 1 : end].strip()


# OP-05: both emitters carry one short invocation pointer; the role/gate detail has
# one home in review-lifecycle rather than three lexical-union copies.
REPORT_STAGING_ANCHOR = "Stage this report by exact path"
REPORT_STAGING_MARKER = "tools/lifecycle_gate_dispatch.py"


def report_staging_claim(text: str) -> str:
    """The complete emitter pointer, independent of wrapping."""

    return " ".join(report_staging_paragraph(text).split())


def report_staging_paragraph(text: str) -> str:
    """The exact paragraph carrying the report-staging rule."""
    matches = [
        paragraph
        for paragraph in re.split(r"\n\s*\n", text)
        if REPORT_STAGING_ANCHOR in paragraph and REPORT_STAGING_MARKER in paragraph
    ]
    if len(matches) != 1:
        raise ValueError(
            f"expected exactly one report-staging paragraph, found {len(matches)}"
        )
    return matches[0]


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

# IMPL-80: Step 1 discharged its enumeration obligation with one worked example while
# the Step 2 tier-mapping table enumerates three runtimes, so a session on either of
# the other two was told to enumerate something it had never been shown. The coverage
# needle is deliberately derived from that table rather than from the literal three
# runtimes shipped today: a fourth table row with no matching Step 1 example is the
# same defect one level up, and a pinned triple would stay green on it. The needle
# itself is the source finding's own reader — the runtime's first word followed, inside
# one sentence, by "exposes".
RUNTIME_EXAMPLE_NEEDLE = r"[^.]{0,40}exposes"
TIER_MAPPING_TABLE_HEADER = "Runtime"
CONCLUDED_ABSENCE_BRANCH = (
    "**A concluded absence asks the same question, not a shorter one.**"
)
AMBIGUITY_BRANCH = (
    "If detection stays ambiguous after (1), **ask the user one question**"
)
LAUNCH_CALL_NAME_BOUNDARY = (
    "Naming a launch call does not reopen this file's opening rule against vendor "
    "model names."
)

# IMPL-11: every rule in Step 2 resolved the tier of a *card*, so an agent launched
# without one — a review, research or evidence fan-out — resolved nothing and inherited
# the orchestrating session's rung. These needles are the clause's load-bearing halves:
# the per-agent resolution itself, the routing of a read-only agent through the
# `mechanical evidence gathering` row, and the recording of an inherited rung as a
# resolution rather than a default.
NON_CARD_RUNG_CLAUSE = (
    "**A rung resolves per launched agent, from that agent's task class, whether or "
    "not a card names it.**"
)
NON_CARD_RUNG_FRAGMENTS = (
    "carries no card at all",
    "**before launch**",
    "`## Task-class routing policy`",
)
CARDLESS_READ_ONLY_ROUTE = (
    "a read-only enumeration or evidence-gathering agent is `mechanical evidence "
    "gathering`, so it resolves to `economy`, `evidence-only`"
)
CARDLESS_CLASS_KEYING = (
    "The rule keys on the task class and never on whether the agent mutates anything"
)
# Defect C: the cardless-rung clause names the executable that performs its
# resolution, as `tools/<module>.py <subcommand>` right after "**before launch**".
CARDLESS_RUNG_POINTER = re.compile(
    r"\*\*before launch\*\* via `tools/([a-z_]+)\.py ([a-z-]+)`"
)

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
# field is a different agent-line shape and is not read here; card metadata has its own
# parser below and must always name one valid tier.
#
# Committed guides are immutable, so this can never sweep `docs/impl-guides/`: it reads
# the shipped template and the fixtures below, both of which a future edit can still fix.
TIER_WORDS = ("economy", "standard", "high")
PROFILE_WORDS = ("default", "promoted")
AGENT_ENTRY = re.compile(r"^- \*\*Agent\b")
PARENTHETICAL = re.compile(r"\([^()]*\)")
REASONING_FIELD = re.compile(r"reasoning:\s*(.*)$", re.IGNORECASE)
STARTING_PROFILE_FIELD = re.compile(r"starting profile:\s*(.*)$", re.IGNORECASE)
GUIDE_START_PROFILE_FIELD = re.compile(
    r"^\*\*Start profile:\*\*\s*(.*?)\s*$", re.MULTILINE
)
WAVE_HEADING = re.compile(r"^### Guide execution wave\s+(\d+)\b")
CARD_HEADING = re.compile(r"^###\s+(IMPL-\d+):\s+.+$", re.MULTILINE)
CARD_REASONING_FIELD = re.compile(r"^\*\*Reasoning tier:\*\*\s*(.*?)\s*$", re.MULTILINE)
CARD_STARTING_PROFILE_FIELD = re.compile(
    r"^\*\*Starting profile:\*\*\s*(.*?)\s*$", re.MULTILINE
)
AGENT_CARD_LIST = re.compile(r"\*\*\s+—\s*(IMPL-\d+(?:\s*,\s*IMPL-\d+)*)\s+—")
PROFILE_LABEL = re.compile(r"`(default|promoted)`")
STANDARD_RETRY_LADDER = re.compile(
    r"^- Both `standard` arrows are ordered, never alternatives\.\s*(.*?)"
    r"(?=^- |\Z)",
    re.MULTILINE | re.DOTALL,
)
ADVISORY_CALIBRATION_SECTION = re.compile(
    r"^## Advisory calibration\b.*?(?=^## |\Z)", re.MULTILINE | re.DOTALL
)
RETRY_RUNTIME_LABEL = re.compile(r"\b(Claude|Codex):")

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

**Start profile:** default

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

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 2 parallel | 3 | S | economy | default | none |
| 2 | 1 | 2 | M | standard | default | wave 1 |
"""

PLAN_WITH_MIXED_START_PROFILE = """## Execution plan

**Start profile:** promoted

### Guide execution wave 1 — `standard` (2 agents, parallel)
- **Agent 1 — Workstream A: Guard** — IMPL-1 — files: `src/guard/*` —
  complexity: S — reasoning: standard — starting profile: promoted
- **Agent 2 — Workstream B: API** — IMPL-2 — files: `src/api/*` — complexity: S —
  reasoning: standard — starting profile: default

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 2 parallel | 2 | S | standard | promoted | none |
"""

PLAN_WITH_MISSING_PROMOTED_PROFILE = """## Execution plan

**Start profile:** promoted

### Guide execution wave 1 — `standard` (1 agent)
- **Agent 1 — Workstream A: Guard** — IMPL-1 — files: `src/guard/*` —
  complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 1 | 1 | S | standard | promoted | none |
"""

PROMOTED_GUIDE_WITHOUT_STANDARD = """# Implementation Guide

**Start profile:** promoted

### IMPL-1: Fixture

**Reasoning tier:** economy

### IMPL-2: Guard

**Reasoning tier:** high

## Execution plan

### Guide execution wave 1 — `economy` (1 agent)
- **Agent 1 — Workstream A: Fixture** — IMPL-1 — files: `src/fixture.py` —
  complexity: S — reasoning: economy

### Guide execution wave 2 — `high` (1 agent; after wave 1)
- **Agent 2 — Workstream B: Guard** — IMPL-2 — files: `src/guard.py` —
  complexity: M — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 1 | 1 | S | economy | default | none |
| 2 | 1 | 1 | M | high | default | wave 1 |
"""

PROMOTED_GUIDE_CARD_ASSIGNMENTS = """# Implementation Guide

**Start profile:** promoted

### IMPL-1: Fixture

**Reasoning tier:** economy

### IMPL-2: Adapter

**Reasoning tier:** standard
**Starting profile:** promoted

### IMPL-3: Guard

**Reasoning tier:** high

## Execution plan

### Guide execution wave 1 — `economy` (1 agent)
- **Agent 1 — Workstream A: Fixture** — IMPL-1 — files: `src/fixture.py` —
  complexity: S — reasoning: economy

### Guide execution wave 2 — `standard` (1 agent; after wave 1)
- **Agent 2 — Workstream B: Adapter** — IMPL-2 — files: `src/adapter.py` —
  complexity: M — reasoning: standard — starting profile: promoted

### Guide execution wave 3 — `high` (1 agent; after wave 2)
- **Agent 3 — Workstream C: Guard** — IMPL-3 — files: `src/guard.py` —
  complexity: M — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 1 | 1 | S | economy | default | none |
| 2 | 1 | 1 | M | standard | promoted | wave 1 |
| 3 | 1 | 1 | M | high | default | wave 2 |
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


def agent_entries_by_wave(plan: str) -> dict[int, list[str]]:
    """Agent bullets keyed by the numbered guide execution wave containing them."""
    entries: dict[int, list[str]] = {}
    current_wave: int | None = None
    current_entry: str | None = None

    def flush() -> None:
        nonlocal current_entry
        if current_wave is not None and current_entry is not None:
            entries.setdefault(current_wave, []).append(current_entry)
        current_entry = None

    for line in plan.splitlines():
        heading = WAVE_HEADING.match(line)
        if heading:
            flush()
            current_wave = int(heading.group(1))
        elif AGENT_ENTRY.match(line):
            flush()
            current_entry = line.strip()
        elif current_entry is not None and line.startswith(" ") and line.strip():
            current_entry += " " + line.strip()
        else:
            flush()
    flush()
    return entries


def single_named_value(value: str, vocabulary: tuple[str, ...]) -> str | None:
    """Return the sole vocabulary token in a field, never a guessed default."""
    named = [word for word in vocabulary if re.search(rf"\b{word}\b", value)]
    return named[0] if len(named) == 1 else None


def named_value_sequence(value: str, vocabulary: tuple[str, ...]) -> list[str]:
    """Every vocabulary word a field names, in reading order and without repeats.

    A guide execution wave is bounded by ownership and dependencies, never by tier,
    so one wave may carry agents at different tiers and its table cell has to be able
    to say so. ``single_named_value`` stays the agent-line reader: one agent line
    still resolves to exactly one tier.
    """
    named: list[str] = []
    pattern = r"\b(?:" + "|".join(vocabulary) + r")\b"
    for match in re.finditer(pattern, value):
        if match.group(0) not in named:
            named.append(match.group(0))
    return named


def ordered_subsequence(named: list[str], carried: list[str]) -> bool:
    """True when every named value is carried, in the order the carriers name it."""
    position = 0
    for value in named:
        if value not in carried[position:]:
            return False
        position = carried.index(value, position) + 1
    return True


def exact_named_value(value: str, vocabulary: tuple[str, ...]) -> str | None:
    """Read one canonical metadata value, allowing only its optional code span."""
    normalized = value.strip()
    if normalized.startswith("`") and normalized.endswith("`"):
        normalized = normalized[1:-1].strip()
    return normalized if normalized in vocabulary else None


def guide_start_profile(guide: str) -> str | None:
    """The guide-level profile is mandatory and may never default by omission."""
    fields = GUIDE_START_PROFILE_FIELD.findall(guide)
    if len(fields) != 1:
        return None
    return exact_named_value(fields[0], PROFILE_WORDS)


def implementation_card_blocks(guide: str) -> list[tuple[str, str]]:
    """Return each ``IMPL-*`` card's identifier and metadata/body block."""
    headings = list(CARD_HEADING.finditer(guide))
    blocks = []
    for index, heading in enumerate(headings):
        next_card = (
            headings[index + 1].start() if index + 1 < len(headings) else len(guide)
        )
        next_section = re.search(r"^#{1,2}\s", guide[heading.end() :], re.MULTILINE)
        end = (
            min(next_card, heading.end() + next_section.start())
            if next_section is not None
            else next_card
        )
        blocks.append((heading.group(1), guide[heading.end() : end]))
    return blocks


def implementation_card_assignments(
    guide: str,
) -> tuple[dict[str, tuple[str, str]], list[str]]:
    """Parse card metadata into one resolved ``(tier, profile)`` pair per card."""
    defects: list[str] = []
    guide_profile = guide_start_profile(guide)
    if guide_profile is None:
        defects.append("guide has no single mandatory Start profile")
        guide_profile = "default"

    cards = implementation_card_blocks(guide)
    if not cards:
        return {}, [*defects, "guide has no implementation cards"]

    assignments: dict[str, tuple[str, str]] = {}
    for identifier, block in cards:
        if identifier in assignments:
            defects.append(f"guide declares duplicate card {identifier}")
            continue

        tier_fields = CARD_REASONING_FIELD.findall(block)
        tier = (
            exact_named_value(tier_fields[0], TIER_WORDS)
            if len(tier_fields) == 1
            else None
        )
        if tier is None:
            defects.append(f"card {identifier} has no single valid reasoning tier")
            continue

        profile_fields = CARD_STARTING_PROFILE_FIELD.findall(block)
        if not profile_fields:
            start_profile = "default"
            if tier == "standard" and guide_profile == "promoted":
                defects.append(
                    f"card {identifier} promoted standard card omits Starting profile"
                )
        elif len(profile_fields) != 1:
            defects.append(f"card {identifier} has no single valid Starting profile")
            continue
        else:
            parsed_profile = exact_named_value(profile_fields[0], PROFILE_WORDS)
            if parsed_profile is None:
                defects.append(
                    f"card {identifier} has no single valid Starting profile"
                )
                continue
            start_profile = parsed_profile
            if start_profile == "default":
                defects.append(
                    f"card {identifier} must omit Starting profile for default"
                )

        expected_profile = guide_profile if tier == "standard" else "default"
        assignment = (tier, start_profile)
        assignments[identifier] = assignment
        if start_profile != expected_profile:
            defects.append(
                f"card {identifier} resolves {assignment!r}, expected "
                f"{(tier, expected_profile)!r}"
            )
        if profile_fields and not (tier == "standard" and guide_profile == "promoted"):
            defects.append(
                f"card {identifier} may project Starting profile only as promoted "
                "standard work in a promoted guide"
            )

    return assignments, defects


def execution_plan_card_assignments(
    plan: str,
    agent_assignments: dict[int, list[tuple[str, str]]],
) -> tuple[dict[str, tuple[int, tuple[str, str]]], list[str]]:
    """Bind every card listed by an execution-plan agent to that agent's resolved pair."""
    assignments: dict[str, tuple[int, tuple[str, str]]] = {}
    defects: list[str] = []
    for wave, entries in agent_entries_by_wave(plan).items():
        resolved_agents = agent_assignments.get(wave, [])
        if len(entries) != len(resolved_agents):
            defects.append(
                f"wave {wave} cannot bind cards because an agent has no valid assignment"
            )
            continue
        for entry, agent_assignment in zip(entries, resolved_agents, strict=True):
            card_list = AGENT_CARD_LIST.search(entry)
            if card_list is None:
                defects.append(f"wave {wave} agent has no explicit IMPL card list")
                continue
            for identifier in card_list.group(1).replace(" ", "").split(","):
                if identifier in assignments:
                    defects.append(
                        f"execution plan assigns card {identifier} to more than one agent"
                    )
                    continue
                assignments[identifier] = (wave, agent_assignment)
    return assignments, defects


def guide_card_plan_assignments(
    guide: str,
) -> tuple[
    dict[str, tuple[str, str]],
    dict[str, tuple[int, tuple[str, str]]],
    list[str],
]:
    """Reconcile card metadata with its named agent and wave assignment."""
    cards, defects = implementation_card_assignments(guide)
    _, agents, plan_defects = execution_plan_assignments(guide)
    planned, membership_defects = execution_plan_card_assignments(guide, agents)
    defects.extend(plan_defects)
    defects.extend(membership_defects)

    for identifier, assignment in cards.items():
        planned_assignment = planned.get(identifier)
        if planned_assignment is None:
            defects.append(
                f"card {identifier} is not assigned to an execution-plan agent"
            )
            continue
        wave, agent_assignment = planned_assignment
        if assignment != agent_assignment:
            defects.append(
                f"card {identifier} resolves {assignment!r}, but wave {wave} agent "
                f"resolves {agent_assignment!r}"
            )
    for identifier in planned:
        if identifier not in cards:
            defects.append(f"execution plan assigns unknown card {identifier}")

    return cards, planned, defects


CARD_WAVE_FIELD = re.compile(r"\*\*Wave:\*\*\s*(\d+)")
CARD_BLOCKED_BY_FIELD = re.compile(r"(?m)^- Blocked by:(.*)$")
CARD_BLOCKS_FIELD = re.compile(r"(?m)^- Blocks:(.*)$")
CARD_REFERENCE = re.compile(r"IMPL-\d+")


class GuideDependencyReading(NamedTuple):
    """What a plan's own declared dependency graph says about its wave order."""

    inverted_occurrences: tuple[tuple[str, str], ...]
    inverted_edges: tuple[tuple[str, str], ...]
    asymmetric_edges: tuple[tuple[str, str], ...]
    defects: tuple[str, ...]


def guide_wave_dependency_reading(guide: str) -> GuideDependencyReading:
    """Refuse a plan whose dependency graph disagrees with its own wave order.

    A packer reading only ``- Blocked by:`` cannot see a card declaring
    ``- Blocks:`` a card an earlier wave already ran, so both directions are read.
    ``inverted_occurrences`` keeps every ``- Blocked by:`` declaration that inverts,
    including a repeat, because the count a planner is shown is of declarations;
    ``inverted_edges`` is the distinct union of both directions. A pair declared on
    one side only is asymmetric, which is how an inversion hides from either reader.
    """
    waves: dict[str, int] = {}
    blocked_by: dict[str, list[str]] = {}
    blocks: dict[str, list[str]] = {}
    for identifier, block in implementation_card_blocks(guide):
        wave = CARD_WAVE_FIELD.search(block)
        if wave is not None:
            waves[identifier] = int(wave.group(1))
        declared_blockers = CARD_BLOCKED_BY_FIELD.search(block)
        blocked_by[identifier] = (
            CARD_REFERENCE.findall(declared_blockers.group(1))
            if declared_blockers is not None
            else []
        )
        declared_blocked = CARD_BLOCKS_FIELD.search(block)
        blocks[identifier] = (
            CARD_REFERENCE.findall(declared_blocked.group(1))
            if declared_blocked is not None
            else []
        )

    def inverted(edge: tuple[str, str]) -> bool:
        blocker, blocked = edge
        return blocker in waves and blocked in waves and waves[blocker] > waves[blocked]

    occurrences = tuple(
        edge
        for blocked, blockers in blocked_by.items()
        for edge in ((blocker, blocked) for blocker in blockers)
        if inverted(edge)
    )
    declared = [
        (blocker, blocked)
        for blocked, blockers in blocked_by.items()
        for blocker in blockers
    ] + [
        (blocker, blocked)
        for blocker, all_blocked in blocks.items()
        for blocked in all_blocked
    ]
    edges: list[tuple[str, str]] = []
    for edge in declared:
        if inverted(edge) and edge not in edges:
            edges.append(edge)

    blocked_edges = {
        (blocker, blocked)
        for blocked, blockers in blocked_by.items()
        for blocker in blockers
    }
    blocks_edges = {
        (blocker, blocked)
        for blocker, all_blocked in blocks.items()
        for blocked in all_blocked
    }
    asymmetric = tuple(
        sorted(
            edge
            for edge in blocked_edges ^ blocks_edges
            if edge[0] in blocked_by and edge[1] in blocked_by
        )
    )
    defects = tuple(
        f"card {blocked} is blocked by {blocker}, which sits in a later wave "
        f"({waves[blocker]} after {waves[blocked]})"
        for blocker, blocked in edges
    ) + tuple(
        f"cards {blocker} and {blocked} declare an asymmetric dependency"
        for blocker, blocked in asymmetric
    )
    return GuideDependencyReading(occurrences, tuple(edges), asymmetric, defects)


# `OP-02` (round-12 package): an agent line's `files:` cell is written by hand and can
# omit a path one of its own cards names, so a correct writer is refused at integration
# as `changed outside guide ownership` (`F-34`, round-10's Agent 9 line against
# `IMPL-12`'s Scope). Only exact backtick-quoted paths (or the literal `none`) are read
# on either side — a free-form prose `files:` cell, or a free-form prose card `- Files:`
# line, is a different, pre-existing convention this reader does not touch, the same way
# every other relation in this module fails closed only where it can be derived.
AGENT_FILES_FIELD = re.compile(
    r"files:\s*(.*?)(?:\s+—\s*(?:complexity|reasoning|requires|starting profile|"
    r"dependencies):|$)",
    re.IGNORECASE,
)
CARD_FILES_LINE = re.compile(r"(?m)^- Files:(.*)$")
CARD_NEW_FILES_LINE = re.compile(r"(?m)^- New files:(.*)$")


def _backtick_paths(segment: str) -> list[str]:
    """Every exact backtick-quoted path in one field's raw text, in order."""
    return re.findall(r"`([^`]+)`", segment)


def _is_none_field(segment: str) -> bool:
    return segment.strip().strip("`").strip().casefold() == "none"


def _path_covered(path: str, declared: Collection[str]) -> bool:
    """A path is covered by an exact match or a trailing-slash directory prefix.

    The relation reads both ways: an agent line naming a directory covers every file
    under it, and a card whose own `- Files:` names a directory is covered by an agent
    line naming that same directory or any file inside it.
    """
    if path in declared:
        return True
    for entry in declared:
        if entry.endswith("/") and path.startswith(entry):
            return True
        if path.endswith("/") and entry.startswith(path):
            return True
    return False


_READING_PATH_CHARACTERS = r"A-Za-z0-9_.\-/~+@"
_READING_DOTTED_MODULE_CHARACTERS = r"A-Za-z0-9_./~+@-"


def _reading_names_scope_path(reading: str, path: str) -> bool:
    """Whether one guide-time reading names one path owned by its card.

    An exact repository path names itself, with an optional leading ``./``. A ``.py``
    path may also be named by its dotted import module or a fully-qualified member below
    it, because both address the same tracked file without spelling ``tests/test_x.py``.
    A trailing slash declares a directory boundary: the reading may name that literal
    entry or any slash-path or dotted Python-module descendant, but a neighbouring prefix
    such as ``testsupport/`` is outside the boundary.
    """
    path_suffix = "" if path.endswith("/") else rf"(?![{_READING_PATH_CHARACTERS}])"
    representations = [
        (
            name,
            _READING_PATH_CHARACTERS,
            path_suffix,
        )
        for name in (path, "./" + path)
    ]
    if path.endswith(".py"):
        module = path[:-3].replace("/", ".")
        representations.extend(
            (
                (
                    module,
                    _READING_DOTTED_MODULE_CHARACTERS,
                    rf"(?![{_READING_DOTTED_MODULE_CHARACTERS}])",
                ),
                (module + ".", _READING_DOTTED_MODULE_CHARACTERS, r"[A-Za-z_]"),
            )
        )
    elif path.endswith("/"):
        representations.append(
            (
                path[:-1].replace("/", ".") + ".",
                _READING_DOTTED_MODULE_CHARACTERS,
                r"[A-Za-z_]",
            )
        )
    return any(
        re.search(
            rf"(?<![{characters}]){re.escape(name)}{suffix}",
            reading,
        )
        is not None
        for name, characters, suffix in representations
    )


def agent_line_omits_card_path(guide: str) -> list[str]:
    """Cards whose declared files are not covered by their own agent line.

    A line naming zero backtick paths and not the literal `none` is unparseable prose,
    not this reader's subject, and is skipped rather than flagged.
    """
    blocks = dict(implementation_card_blocks(guide))
    defects: list[str] = []
    for entries in agent_entries_by_wave(guide).values():
        for entry in entries:
            files_field = AGENT_FILES_FIELD.search(entry)
            if files_field is None:
                continue
            raw = files_field.group(1)
            if _is_none_field(raw):
                declared: set[str] = set()
            else:
                found = _backtick_paths(raw)
                if not found:
                    continue
                declared = set(found)

            card_list = AGENT_CARD_LIST.search(entry)
            if card_list is None:
                continue
            for identifier in card_list.group(1).replace(" ", "").split(","):
                block = blocks.get(identifier)
                if block is None:
                    continue
                card_paths: list[str] = []
                for field in (CARD_FILES_LINE, CARD_NEW_FILES_LINE):
                    match = field.search(block)
                    if match is not None and not _is_none_field(match.group(1)):
                        card_paths.extend(_backtick_paths(match.group(1)))
                defects.extend(
                    f"card {identifier} names `{path}`, but its agent line omits it"
                    for path in card_paths
                    if not _path_covered(path, declared)
                )
    return defects


# `OP-12` (round-13 package): the plan section is sliced at a **line start** and the
# **last** occurrence is taken. A card that quotes the heading sits earlier in the guide,
# so an unanchored search — or an anchored first-occurrence one — returns that card's
# body, and every agent line, wave and relation read out of it belongs to the wrong text.
# `impl-guide/SKILL.md`'s `## EXECUTION PLAN` section states the rule; `rindex` over the
# anchored marker is the whole of it.
PLAN_SECTION_HEADING = "## Execution plan"


def execution_plan_section(guide: str) -> str:
    """The guide's plan section, anchored at a line start and taken **last**.

    Empty when the guide carries no line-anchored plan heading at all, so a caller
    that reads no agents is reading a guide without a plan rather than a card body
    that happened to quote the heading.
    """
    body = "\n" + guide
    marker = "\n" + PLAN_SECTION_HEADING
    if marker not in body:
        return ""
    start = body.rindex(marker) + 1
    section = body[start:]
    end = section.find("\n## ", len(PLAN_SECTION_HEADING))
    return section if end == -1 else section[:end]


# `OP-09` (round-13 package): a card's `- New files:` is a path the card must create, and
# an agent line built by filtering the card's files against what exists on disk drops
# exactly that path. Measured: round 12's wave 3 was refused by `round_evidence.py
# collect` because `IMPL-67`'s writer created `references/managed-probe-worktrees.md`, a
# path its own `#### What to do` requires while its `#### Scope` and its agent line both
# omitted it. The required path is therefore derived from the card's own instruction — a
# repository-shaped path a creation verb introduces — and never from what happens to be
# on disk when this reader runs, which is the filter that caused the defect.
# `OP-01` (round-20 package): the vocabulary above led with the preposition `into`,
# matched anywhere in a card's prose, so the reader claimed a creation from a sentence
# whose own step opens `7. Do **not** move` — 260 characters upstream of the `into` that
# claimed it — and from a step describing what other files commit. `REMOVAL_TARGET`
# already ships the discriminator for exactly this: the step's own governing imperative,
# read at the step's line start. Creation is anchored the same way, and what the verb
# then governs is read by `modification_relation` below, so `change`, `cite` and
# `do-not-touch` separate a creation obligation from a mention of one.
CREATION_TARGET = re.compile(
    r"^(?:(?:[-*]|\d+\.)\s+)?"
    r"(?:(?:create|creates|creating)\b"
    r"|(?:move|moves|moving|extract|extracts|extracting)\b[^`\n]{0,80}?\binto\b)"
    r"(?:\s+(?:a|an|the|new|file)\b){0,3}\s+`([^`]+)`",
    re.IGNORECASE | re.MULTILINE,
)
# The bullet or numbered prefix the anchor admits, trimmed off before the lead reaches
# `modification_relation`: that reader takes the verb as the lead's own first token.
CREATION_STEP_PREFIX = re.compile(r"^(?:[-*]|\d+\.)\s+")
# A run in a claimed file name that stands for a value the writer does not have yet, so
# no writer can produce the name: `impl-guide/SKILL.md` already names `YYYYMMDD-HHMM`
# this way and `NN-NN` is the round-18 instance. A creation obligation derived from one
# can never be satisfied, so the reader refuses the claim and names the class instead.
UNPRODUCIBLE_PLACEHOLDER = re.compile(r"\b(?:NN(?:-NN)?|YYYYMMDD(?:-HHMM)?|HHMM)\b")
REMOVAL_TARGET = re.compile(
    r"^(?:(?:[-*]|\d+\.)\s+)?(?:delete|remove)\b[^`\n]{0,80}`([^`]+)`"
    r"|\bRepair shape:\s+(?:delete|remove)\b[^`\n]{0,80}`([^`]+)`"
    r"|\bno tracked\b[^.\n]{0,200}\bunder\s+`([^`]+)`\s+any more",
    re.IGNORECASE | re.MULTILINE,
)
POST_REMOVAL_SUBJECT = re.compile(
    r"\blos(?:e|es|t)\s+(?:its|their)\s+(?:whole\s+)?subject\s+"
    r"(?:with|after)\s+(?:the\s+)?(?:extraction|removal|deletion)\b"
    r"|\bwhen\b[^.\n]{0,120}\b(?:leaves?|is\s+(?:removed|deleted))\b"
    r"|\bonly\s+exists?\s+after\b[^.\n]{0,120}\b(?:removal|deletion)\b",
    re.IGNORECASE,
)
REPOSITORY_PATH = re.compile(r"^(?:[A-Za-z0-9_.\-]+/)+(?:[A-Za-z0-9_.\-]+)?$")


def card_subsection(block: str, title: str) -> str:
    """One `#### {title}` subsection of a card block, or an empty string."""
    match = re.search(
        rf"^#### {re.escape(title)}\s*$(.*?)(?=^#### |\Z)",
        block,
        re.MULTILINE | re.DOTALL,
    )
    return match.group(1) if match is not None else ""


def reading_at_guide_time_scope_defects(guide: str) -> list[str]:
    """Cards whose guide-time reading names none of their owned paths.

    Parseable ``- Files:`` and ``- New files:`` paths form one ownership set. Literal
    ``none`` fields contribute no path, so a measure-only card whose set stays empty has
    no ownership path for its reading to name and is deliberately skipped.
    """
    defects: list[str] = []
    for identifier, block in implementation_card_blocks(guide):
        scope = card_subsection(block, "Scope")
        owned_paths = [
            path
            for field in (CARD_FILES_LINE, CARD_NEW_FILES_LINE)
            if (line := field.search(scope)) is not None
            and not _is_none_field(line.group(1))
            for path in _backtick_paths(line.group(1))
        ]
        if not owned_paths:
            continue
        reading = card_subsection(block, "Reading at guide time")
        if any(_reading_names_scope_path(reading, path) for path in owned_paths):
            continue
        names = ", ".join(f"`{path}`" for path in owned_paths)
        defects.append(
            f"card {identifier}'s `#### Reading at guide time` names none of its "
            f"own `#### Scope` paths: {names}"
        )
    return defects


def guide_time_source_finding_floor_defects(
    guide: str,
    *,
    open_findings: Mapping[str, str],
    source_texts: Mapping[str, str],
) -> list[str]:
    """Source findings open when the guide was added need a floor disposition.

    The finding/severity grammar already has one public reader in the report-contract
    module.  Importing it lazily avoids a module cycle: that module imports public
    runtime helpers while test discovery is loading.  More importantly, the caller
    supplies the open set from the guide's own adding commit.  A finding closed by a
    later report therefore cannot disappear from this historical reading, while a
    narrow repair is not forced to re-card findings already closed when it is written.
    """
    from tests.test_report_content_contract_2 import guide_floor_coverage_errors

    return guide_floor_coverage_errors(
        guide,
        open_findings=open_findings,
        source_texts=source_texts,
    )


class PythonPlanOwner(NamedTuple):
    """One execution-plan agent and the wave in which it owns Python files."""

    wave: int
    agent: str


AGENT_NUMBER = re.compile(r"^- \*\*Agent\s+(\d+)\b")


def _owned_python_files(
    root: Path,
    declared: str,
    available: Collection[str] | None = None,
) -> set[str]:
    """Existing Python files denoted by one exact, directory, or glob ownership path."""
    relative = Path(declared)
    if relative.is_absolute() or ".." in relative.parts:
        return set()
    if available is not None:
        prefix = declared.rstrip("/") + "/"
        return {
            path
            for path in available
            if path.endswith(".py")
            and (
                path == declared
                or path.startswith(prefix)
                or (
                    any(character in declared for character in "*?[")
                    and Path(path).match(declared)
                )
            )
        }
    candidates: list[Path]
    if any(character in declared for character in "*?["):
        candidates = list(root.glob(declared))
    else:
        candidate = root / relative
        candidates = [candidate] if candidate.exists() else []

    files: set[str] = set()
    for candidate in candidates:
        expanded = candidate.rglob("*.py") if candidate.is_dir() else (candidate,)
        for path in expanded:
            if path.is_file() and path.suffix == ".py":
                files.add(path.relative_to(root).as_posix())
    return files


def _python_module_name(path: str) -> tuple[str, bool]:
    """Return the importable module name and whether ``path`` is a package file."""
    parts = list(Path(path).with_suffix("").parts)
    package = bool(parts and parts[-1] == "__init__")
    if package:
        parts.pop()
    return ".".join(parts), package


def _ast_import_modules(tree: ast.Module, importer: str, package: bool) -> list[str]:
    """Module-scope imports, preserving repeated base and submodule candidates.

    Imports under module-level control flow execute while the module loads, so ``if``
    and ``try`` bodies remain in the graph. A function or class body executes in a
    different scope and is pruned. For ``from package import member`` both candidates
    survive: ``package`` preserves a function/attribute import, while
    ``package.member`` resolves when the member is itself one of the known modules.
    """
    imported: list[str] = []
    importer_parts = importer.split(".") if importer else []
    package_parts = importer_parts if package else importer_parts[:-1]

    pending: list[ast.AST] = list(reversed(tree.body))
    while pending:
        node = pending.pop()
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
            continue
        if isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda),
        ):
            continue
        if not isinstance(node, ast.ImportFrom):
            children = list(ast.iter_child_nodes(node))
            pending.extend(reversed(children))
            continue
        if node.level:
            ascend = node.level - 1
            if ascend > len(package_parts):
                continue
            base_parts = package_parts[: len(package_parts) - ascend]
        else:
            base_parts = []
        if node.module:
            if node.level:
                base_parts.extend(node.module.split("."))
            else:
                base_parts = node.module.split(".")
        base = ".".join(base_parts)
        if base:
            imported.append(base)
            imported.extend(
                f"{base}.{alias.name}" for alias in node.names if alias.name != "*"
            )
    return imported


def cross_owner_import_relation_defects(
    guide: str,
    *,
    root: Path = ROOT,
    python_texts: Mapping[str, str] | None = None,
) -> list[str]:
    """Python import edges whose importing plan owner is not in a later wave.

    Relation 1 is derived from executable structure, not a card's prose: agent-line
    ``files:`` ownership is expanded against ``root``, each owned Python test module is
    parsed with ``ast``, and an import reaching a different owner requires the importer
    to run after that dependency. New files that do not exist at guide time contribute
    no invented edge. Two owners in the same wave and invalid Python fail closed because
    both make the relation impossible to derive safely; serial ownership in different
    waves remains valid and is compared as separate ownership events.
    """
    owners_by_path: dict[str, set[PythonPlanOwner]] = {}
    available = None if python_texts is None else python_texts.keys()
    for wave, entries in agent_entries_by_wave(execution_plan_section(guide)).items():
        for position, entry in enumerate(entries, start=1):
            number = AGENT_NUMBER.search(entry)
            owner = PythonPlanOwner(
                wave,
                number.group(1) if number is not None else f"{wave}.{position}",
            )
            files_field = AGENT_FILES_FIELD.search(entry)
            if files_field is None or _is_none_field(files_field.group(1)):
                continue
            for declared in _backtick_paths(files_field.group(1)):
                for path in _owned_python_files(root, declared, available):
                    owners_by_path.setdefault(path, set()).add(owner)

    conflicting_paths: set[str] = set()
    defects: list[str] = []
    for path, owners in sorted(owners_by_path.items()):
        for wave in sorted({owner.wave for owner in owners}):
            parallel = sorted(owner for owner in owners if owner.wave == wave)
            if len(parallel) <= 1:
                continue
            conflicting_paths.add(path)
            defects.append(
                f"`{path}` has multiple execution-plan owners in wave {wave}: "
                + ", ".join(f"agent {owner.agent}" for owner in parallel)
            )
    usable_owners = {
        path: owners
        for path, owners in owners_by_path.items()
        if path not in conflicting_paths
    }
    modules: dict[str, set[str]] = {}
    module_shapes: dict[str, tuple[str, bool]] = {}
    for path in usable_owners:
        module, package = _python_module_name(path)
        if not module:
            continue
        modules.setdefault(module, set()).add(path)
        module_shapes[path] = (module, package)

    edges: list[tuple[str, PythonPlanOwner, str, PythonPlanOwner]] = []
    for importer, importer_owners in sorted(usable_owners.items()):
        importer_name = Path(importer).name
        if not (
            "tests" in Path(importer).parts
            or importer_name.startswith("test_")
            or importer_name.endswith("_test.py")
        ):
            continue
        shape = module_shapes.get(importer)
        if shape is None:
            continue
        try:
            source = (
                (root / importer).read_text(encoding="utf-8")
                if python_texts is None
                else python_texts[importer]
            )
            tree = ast.parse(source)
        except (OSError, SyntaxError, UnicodeDecodeError) as error:
            defects.append(
                f"cannot derive relation 1 from `{importer}`: {type(error).__name__}"
            )
            continue
        module, package = shape
        for imported in _ast_import_modules(tree, module, package):
            targets = modules.get(imported, set())
            if len(targets) != 1:
                continue
            target = next(iter(targets))
            if target == importer:
                continue
            edges.extend(
                (importer, importer_owner, target, target_owner)
                for importer_owner in importer_owners
                for target_owner in usable_owners[target]
                if target_owner != importer_owner
                and importer_owner.wave <= target_owner.wave
            )

    for importer, importer_owner, target, target_owner in sorted(edges):
        defects.append(
            f"agent {importer_owner.agent} in wave {importer_owner.wave} owns "
            f"`{importer}`, which imports `{target}` owned by agent "
            f"{target_owner.agent} in wave {target_owner.wave}; relation 1 requires "
            "the importer to run later"
        )
    return defects


def agent_declared_paths_by_card(guide: str) -> dict[str, set[str] | None]:
    """Each card's owning agent-line file set, `None` where the line is free prose.

    One derivation for the four instruction-derived path readers below, which
    otherwise carried four byte-identical copies of it.
    """
    declared_by_card: dict[str, set[str] | None] = {}
    for entries in agent_entries_by_wave(execution_plan_section(guide)).values():
        for entry in entries:
            files_field = AGENT_FILES_FIELD.search(entry)
            card_list = AGENT_CARD_LIST.search(entry)
            if files_field is None or card_list is None:
                continue
            raw = files_field.group(1)
            if _is_none_field(raw):
                declared: set[str] | None = set()
            else:
                found = _backtick_paths(raw)
                declared = set(found) if found else None
            for identifier in card_list.group(1).replace(" ", "").split(","):
                declared_by_card[identifier] = declared
    return declared_by_card


def card_required_new_path_defects(
    guide: str, *, target_root: Path | None = None
) -> list[str]:
    """Every path a card's own instruction requires it to create and does not declare.

    One defect per missing side, named with the card and the path: absent from the
    card's `#### Scope`, absent from its agent line, or both.

    A match is a creation obligation only where the step's own governing verb introduces
    it and `modification_relation` reads that lead as a change; a path whose name carries
    an unproducible placeholder run is refused by name instead, because no writer can
    create it.
    """
    tracked = tracked_repository_paths(target_root)
    declared_by_card = agent_declared_paths_by_card(guide)

    defects: list[str] = []
    for identifier, block in implementation_card_blocks(guide):
        scope = set(_backtick_paths(card_subsection(block, "Scope")))
        line = declared_by_card.get(identifier)
        for match in CREATION_TARGET.finditer(card_subsection(block, "What to do")):
            path = match.group(1)
            if REPOSITORY_PATH.match(path) is None:
                continue
            lead = CREATION_STEP_PREFIX.sub(
                "", match.group(0)[: -(len(path) + 2)], count=1
            )
            if modification_relation(lead, tracked) != CHANGE_RELATION:
                continue
            missing = []
            if not _path_covered(path, scope):
                missing.append("`#### Scope` omits it")
            if line is not None and not _path_covered(path, line):
                missing.append("agent line omits it")
            if not missing:
                continue
            placeholder = UNPRODUCIBLE_PLACEHOLDER.search(path)
            if placeholder is not None:
                defects.append(
                    f"card {identifier} names `{path}` as a path to create, but "
                    f"`{placeholder.group(0)}` is a placeholder run no writer can "
                    "produce; no creation obligation is derived"
                )
                continue
            defects.extend(
                f"card {identifier} must create `{path}`, but its {side}"
                for side in missing
            )
    return defects


def required_removal_paths(block: str) -> list[str]:
    """Repository paths the card's own instruction explicitly makes absent."""
    paths: list[str] = []
    instruction = card_subsection(block, "What to do")
    for match in REMOVAL_TARGET.finditer(instruction):
        path = next(group for group in match.groups() if group is not None)
        if REPOSITORY_PATH.fullmatch(path) is not None and path not in paths:
            paths.append(path)
    return paths


def card_required_removal_path_defects(guide: str) -> list[str]:
    """Every required removal path missing from Scope or the owning agent line."""
    declared_by_card = agent_declared_paths_by_card(guide)

    defects: list[str] = []
    for identifier, block in implementation_card_blocks(guide):
        scope = set(_backtick_paths(card_subsection(block, "Scope")))
        line = declared_by_card.get(identifier)
        for path in required_removal_paths(block):
            if not _path_covered(path, scope):
                defects.append(
                    f"card {identifier} must remove `{path}`, but its "
                    "`#### Scope` omits it"
                )
            if line is not None and not _path_covered(path, line):
                defects.append(
                    f"card {identifier} must remove `{path}`, but its agent line "
                    "omits it"
                )
    return defects


# `OP-03` (round-17 package): creation and removal were the only two path kinds derived
# from a card's own instruction, so a card could be handed a `#### Scope` its own
# `#### What to do` cannot be executed inside — and no reader could see it. Measured on
# round 16's committed guide: the two readers above report 0 defects while 5 of its 10
# cards name a tracked repository path in `#### What to do` that their own `#### Scope`
# does not cover, two of `IMPL-1`'s unambiguously ("Make `impl-verify/SKILL.md:385`
# route its pre-launch check …", "Add a `--capture-owner` argument to
# `tools/lifecycle_gate_dispatch.py`'s dispatch parser"). Modification is therefore the
# third instruction-derived kind, read exactly as the other two are.
#
# The intervening text may carry a backticked span that is not a path — `--capture-owner`
# sits between the verb and the module in the second measured case — so a non-path span
# does not break the run between a change verb and the path it introduces. A tracked
# path is the whole subject: an untracked name in an instruction is a creation, which
# `CREATION_TARGET` above already owns.
MODIFICATION_TARGET = re.compile(
    r"(?<!no )(?<!not )(?<!never )(?<!nothing )"
    r"\b(?:add|adds|adding|amend|amends|change|changes|edit|edits|extend|extends|"
    r"give|gives|make|makes|modify|modifies|parameterise|parameterize|replace|"
    r"replaces|rewrite|rewrites|update|updates)\b"
    r"(?:[^`\n.;—]|`[^`/\n]*`){0,120}?`([^`\n]*/[^`\n]*)`",
    re.IGNORECASE,
)


def tracked_repository_paths(root: Path | None = None) -> frozenset[str]:
    """Every path `git ls-files` reports, empty outside a Git work tree."""
    return frozenset(git_lines("ls-files", "-z", root=root or ROOT) or ())


def _instruction_path(span: str) -> str:
    """A backticked instruction target reduced to the repository path it names.

    Instructions address a file by line (`impl-verify/SKILL.md:385`) or by symbol
    (`tools/round_close.py::integrate`); both are the same path to a `#### Scope`.
    """
    return span.split("::")[0].split(":")[0].strip()


# `OP-02` (round-19 package): the four lookbehinds above inspect only what precedes the
# verb, so the reader caught "no edit to `X`" and missed "Add no entry to `X`" — the
# negation that follows the verb it negates. Citation had no handling at all: any listed
# verb within 120 units of a backticked path claimed that path as a change obligation,
# so "the floor cited verbatim to `D-42` of `docs/audits/…md`" required the register to
# be edited. Both cost a correct instruction its exact referent: round 18's guide states
# its prohibition with the fixture path deleted, and `tools/skill_payload_budget.py`
# records its floor cited to a register it cannot name. The relation is therefore read
# from the clause between the verb and the path — change, cite, or do not touch — and
# the lookbehinds stay for the shape they already catch.
# The negation must be the determiner the verb's own object takes, so it is read
# immediately after the verb the span starts at — never anywhere in the clause. Round
# 17's `IMPL-8` is the control: "Amend the writer-facing contract so the refusal is not
# a surprise: `start-impl/SKILL.md`" carries `not` under a different verb, and it is a
# true change obligation whose recorded defect must survive this repair.
# `OP-01` (round-20 package): the negation is written as `Do **not** move` as often as
# `Do not move`, and emphasis markers are the whole byte difference between the two
# forms of one prohibition — `Do not move` matched and `Do **not** move` returned None.
POST_VERB_NEGATION = re.compile(
    r"^\S+\s+(?:\*\*|__|\*|_)?(?:no longer|no|not|never|nothing)\b", re.IGNORECASE
)
CITATION_CONNECTIVE = re.compile(
    r"\b(?:cited(?:\s+verbatim)?\s+to|recorded\s+in|stated\s+in|named\s+in"
    r"|sourced\s+to|per)\s*$",
    re.IGNORECASE,
)
# A bare `of` introducing the path, immediately after a backticked span that is not
# itself a repository path — `` `D-42` of `docs/audits/…md` ``, the shape a decision
# register is cited by.
CITED_SPAN_OF = re.compile(r"`([^`\n]*)`[,\s]*\bof\s*$", re.IGNORECASE)

CHANGE_RELATION = "change"


def modification_relation(lead: str, tracked: Collection[str]) -> str:
    """`change`, `do-not-touch` or `cite`, read from the clause the verb governs.

    `lead` is the matched span from the change verb up to (not including) the
    backticked path it reaches — `MODIFICATION_TARGET.finditer`'s own `group(0)` with
    that path trimmed off, never a second regex walking the instruction again.
    """
    if POST_VERB_NEGATION.search(lead):
        return "do-not-touch"
    if CITATION_CONNECTIVE.search(lead):
        return "cite"
    quoted = CITED_SPAN_OF.search(lead)
    if quoted is not None and _instruction_path(quoted.group(1)) not in tracked:
        return "cite"
    return CHANGE_RELATION


def required_modification_paths(block: str, tracked: Collection[str]) -> list[str]:
    """Tracked repository paths the card's own instruction requires it to change."""
    paths: list[str] = []
    instruction = card_subsection(block, "What to do")
    for match in MODIFICATION_TARGET.finditer(instruction):
        path = _instruction_path(match.group(1))
        lead = match.group(0)[: -(len(match.group(1)) + 2)]
        if modification_relation(lead, tracked) != CHANGE_RELATION:
            continue
        if (
            REPOSITORY_PATH.fullmatch(path) is not None
            and path in tracked
            and path not in paths
        ):
            paths.append(path)
    return paths


def card_required_modification_path_defects(guide: str) -> list[str]:
    """Every required modification path missing from Scope or the owning agent line."""
    tracked = tracked_repository_paths()
    declared_by_card = agent_declared_paths_by_card(guide)

    defects: list[str] = []
    for identifier, block in implementation_card_blocks(guide):
        scope = set(_backtick_paths(card_subsection(block, "Scope")))
        line = declared_by_card.get(identifier)
        for path in required_modification_paths(block, tracked):
            if not _path_covered(path, scope):
                defects.append(
                    f"card {identifier} must change `{path}`, but its "
                    "`#### Scope` omits it"
                )
            if line is not None and not _path_covered(path, line):
                defects.append(
                    f"card {identifier} must change `{path}`, but its agent line "
                    "omits it"
                )
    return defects


# `OP-02` (round-18 package): the three readers above derive a card's required paths
# from the card's own instruction. None of them opens the finding the card cites, so a
# `#### Scope` typed shorter than its source's own `Area` cell reaches nobody. Measured
# on round 17's committed guide: `IMPL-8` granted two of `OP-06`'s five tracked names
# and omitted three, its own steps enumerated all three in plain English, and the card
# still verified `partial` with one of the omitted files byte-unchanged.
SOURCE_REF_LINE = re.compile(r"(?m)^\*\*Source:\*\*\s*(\S+)\s*$")


def card_source_finding_paths(block: str, tracked: Collection[str]) -> list[str]:
    """Tracked paths named by the `Area` cell of the card's own `**Source:**` finding.

    Empty by construction for the two shapes this reader must not judge: a ref whose
    report is not on disk, and a findings table carrying no `Area` header — an `IV-nn`
    verification table has none, and reading that column by position instead of by name
    is how a card citing one would collect a neighbouring cell's text as paths.
    """
    match = SOURCE_REF_LINE.search(block)
    if match is None or "#" not in match.group(1):
        return []
    report, identifier = match.group(1).rsplit("#", 1)
    source = ROOT / report
    if not source.is_file():
        return []
    header, rows = markdown_table(
        section_by_title(source.read_text(encoding="utf-8"), "Findings"), "ID"
    )
    if "Area" not in header:
        return []
    column = header.index("Area")
    cell = next(
        (
            row[column]
            for row in rows
            if row and row[0] == identifier and len(row) > column
        ),
        None,
    )
    if cell is None:
        return []
    return [path for path in dict.fromkeys(_backtick_paths(cell)) if path in tracked]


def card_source_finding_path_defects(guide: str) -> list[str]:
    """Every source-finding path missing from a card's Scope or its owning agent line.

    A card whose `- Files:` field reads `none` is a record-only card that changes no
    byte, so its Scope has no floor to meet and it is skipped rather than reported.
    """
    tracked = tracked_repository_paths()
    declared_by_card = agent_declared_paths_by_card(guide)
    defects: list[str] = []
    for identifier, block in implementation_card_blocks(guide):
        section = card_subsection(block, "Scope")
        files_line = CARD_FILES_LINE.search(section)
        if files_line is not None and _is_none_field(files_line.group(1)):
            continue
        scope = set(_backtick_paths(section))
        line = declared_by_card.get(identifier)
        for path in card_source_finding_paths(block, tracked):
            if not _path_covered(path, scope):
                defects.append(
                    f"card {identifier}'s source finding names `{path}`, but its "
                    "`#### Scope` omits it"
                )
            if line is not None and not _path_covered(path, line):
                defects.append(
                    f"card {identifier}'s source finding names `{path}`, but its "
                    "agent line omits it"
                )
    return defects


def boundary_skipped_guide_defects() -> dict[str, list[str]]:
    """What the module's live guide readers report on each boundary-skipped guide.

    A `*_BOUNDARY_COMMIT` set to a commit that itself adds a guide makes that guide the
    one artifact its own sweep can never reach: `tracked_guides_added_after` drops it as
    an ancestor of the boundary. Running the module's own single-`guide` readers over
    exactly those guides is what turns that silence into a number a test can pin.

    The constants are named here rather than derived by suffix, so this is the
    module-level function that reads them; `BoundarySkippedGuideTests` derives the
    complete set from the module and fails when one is missing from this tuple.
    """
    boundaries = (
        GUIDE_START_PROFILE_BOUNDARY_COMMIT,
        GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT,
        GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT,
        GUIDE_SOURCE_FINDING_RULE_BOUNDARY_COMMIT,
        GUIDE_READING_SCOPE_RULE_BOUNDARY_COMMIT,
        GUIDE_CREATION_OWNERSHIP_BOUNDARY_COMMIT,
    )
    additions = tracked_guide_additions()
    if additions is None:
        return {}
    readers = [
        function
        for name, function in sorted(globals().items())
        if inspect.isfunction(function)
        and name.endswith("_defects")
        and list(inspect.signature(function).parameters) == ["guide"]
    ]
    skipped: dict[str, list[str]] = {}
    for boundary in boundaries:
        resolved = git_lines("rev-parse", boundary)
        if not resolved:
            continue
        commit = resolved[0].strip()
        for path, adding in sorted(additions.items()):
            if adding != commit:
                continue
            text = (ROOT / path).read_text(encoding="utf-8")
            skipped[path] = [defect for reader in readers for defect in reader(text)]
    return skipped


def card_post_removal_wave_defects(guide: str) -> list[str]:
    """Post-removal subjects that do not run after the card removing their path."""
    cards = dict(implementation_card_blocks(guide))
    waves = {
        identifier: int(match.group(1))
        for identifier, block in cards.items()
        if (match := CARD_WAVE_FIELD.search(block)) is not None
    }
    removals = [
        (identifier, path)
        for identifier, block in cards.items()
        for path in required_removal_paths(block)
    ]
    defects: list[str] = []
    for identifier, block in cards.items():
        instruction = card_subsection(block, "What to do")
        if POST_REMOVAL_SUBJECT.search(instruction) is None:
            continue
        for remover, path in removals:
            if (
                remover == identifier
                or path.rstrip("/").casefold() not in instruction.casefold()
            ):
                continue
            if identifier not in waves or remover not in waves:
                continue
            if waves[identifier] <= waves[remover]:
                defects.append(
                    f"card {identifier}'s subject exists only after `{path}` is removed "
                    f"by {remover}, but wave {waves[identifier]} is not later than "
                    f"wave {waves[remover]}"
                )
    return defects


# `OP-03` (round-12 package): a card's `**Test baseline:**` line may carry an optional
# `modules: name seconds, …` tail naming, for every module the card's DoD runs, that
# module's measured seconds from the same whole-tree runner output (or `unmeasured` for
# one the runner never timed). A guide without the tail is unaffected; a tail present
# but malformed — seconds with no module name beside them — is refused by name.
CARD_TEST_BASELINE_FIELD = re.compile(r"^\*\*Test baseline:\*\*\s*(.*)$", re.MULTILINE)
MODULES_TAIL = re.compile(r"modules:\s*(.*)$")
MODULE_TAIL_ENTRY = re.compile(r"^[\w./-]+\s+(?:\d+(?:\.\d+)?\s*s?|unmeasured)$")


def guide_plan_baseline_module_tail_defects(guide: str) -> list[str]:
    """A card's optional `modules:` tail names seconds beside a module, never bare."""
    defects: list[str] = []
    for identifier, block in implementation_card_blocks(guide):
        field = CARD_TEST_BASELINE_FIELD.search(block)
        if field is None:
            continue
        tail = MODULES_TAIL.search(field.group(1))
        if tail is None:
            continue
        entries = [entry.strip() for entry in re.split(r"[,;]", tail.group(1))]
        entries = [entry for entry in entries if entry]
        if not entries:
            defects.append(f"card {identifier} names an empty modules: tail")
            continue
        defects.extend(
            f"card {identifier} modules: tail entry {entry!r} names no module beside "
            "its seconds"
            for entry in entries
            if not MODULE_TAIL_ENTRY.match(entry)
        )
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
    return cast(
        dict[str, Any],
        json.loads(
            (FIXTURES / name).read_text(encoding="utf-8"),
            object_pairs_hook=_json_object_without_duplicate_keys,
        ),
    )


def guide_plan_baseline_failures(
    record: str, live: list[str], recorded: list[str]
) -> list[str]:
    """Return one failure for each defect whose live multiplicity exceeds its ceiling."""
    live_counts = Counter(live)
    recorded_counts = Counter(recorded)
    return [
        f"{record}: defect {defect!r} occurs {live_counts[defect]} time(s), "
        f"exceeding recorded ceiling {recorded_counts[defect]}"
        for defect in live_counts
        if live_counts[defect] > recorded_counts[defect]
    ]


def trimmed_guide_plan_baseline(
    baseline: Mapping[str, list[str]], live: Mapping[str, list[str]]
) -> dict[str, list[str]]:
    """Drop recorded defect strings that no longer occur in the live guide corpus."""
    trimmed: dict[str, list[str]] = {}
    for record, defects in baseline.items():
        live_defects = set(live.get(record, []))
        remaining = [defect for defect in defects if defect in live_defects]
        if remaining:
            trimmed[record] = remaining
    return trimmed


def guide_plan_baseline_fixture_errors(
    baseline: Mapping[str, Any],
    in_scope: Collection[str],
    additions: Mapping[str, str | None],
    measured_ancestors: Collection[str],
) -> list[str]:
    """Validate fixture guide keys against the live scope and recorded ancestry."""
    raw_guides = baseline.get("guides")
    if not isinstance(raw_guides, Mapping):
        return ["guide-plan baseline fixture has no object-valued guides mapping"]

    errors: list[str] = []
    scope = set(in_scope)
    ancestors = set("\n".join(measured_ancestors).split())
    for raw_record in sorted(raw_guides, key=str):
        if not isinstance(raw_record, str):
            errors.append(f"fixture guide key {raw_record!r} is not a path string")
            continue
        if raw_record not in scope:
            errors.append(
                f"fixture guide {raw_record!r} is outside the in-scope corpus"
            )
            continue

        adding_commit = additions.get(raw_record)
        if adding_commit is None:
            errors.append(f"fixture guide {raw_record!r} has no adding commit")
        elif adding_commit not in ancestors:
            errors.append(
                f"fixture guide {raw_record!r} adding commit {adding_commit} is not "
                f"reachable from measured_at_commit {baseline.get('measured_at_commit')!r}"
            )

        defects = raw_guides[raw_record]
        if not isinstance(defects, list) or not all(
            isinstance(defect, str) for defect in defects
        ):
            errors.append(
                f"fixture guide {raw_record!r} does not contain defect strings"
            )
    return errors


def newest_tracked_guides(additions: Mapping[str, str | None]) -> list[str]:
    """Return every tracked guide carrying the newest basename minute stamp."""
    stamped = []
    for record in additions:
        match = GUIDE_BASENAME.search(Path(record).name)
        if match is not None:
            stamped.append((match.group(1), match.group(2), record))
    if not stamped:
        return []
    newest = max((date, minute) for date, minute, _ in stamped)
    return sorted(
        record for date, minute, record in stamped if (date, minute) == newest
    )


def guide_execution_plan_anchor_failures(
    record: str,
    guide: str,
    composed_scope: Collection[str],
    template_header: list[str],
) -> list[str]:
    """Validate one newest guide against the composed scope and live plan template."""
    failures: list[str] = []
    if record not in composed_scope:
        failures.append(f"{record}: newest tracked guide is outside the composed scope")

    plan_defects = guide_card_plan_assignments(guide)[2]
    if plan_defects:
        failures.append(f"{record}: plan defects {plan_defects}")

    header, rows = markdown_table(guide, "Guide execution wave")
    if header != template_header:
        failures.append(
            f"{record}: execution-plan header {header!r} does not match template "
            f"{template_header!r}"
        )
    for row_number, row in enumerate(rows, start=1):
        if len(row) != len(header):
            failures.append(
                f"{record}: execution-plan row {row_number} has {len(row)} cells; "
                f"expected {len(header)}"
            )
        for cell_number, cell in enumerate(row):
            if not cell:
                cell_name = (
                    header[cell_number] if cell_number < len(header) else cell_number
                )
                failures.append(
                    f"{record}: execution-plan row {row_number} has empty cell "
                    f"{cell_name!r}"
                )
    return failures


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
# `IMPL-37` of `v11-v12-kept-backlog-impl-guide-20260818-2235.md`, itself `IV-01` of
# `…-verify-report-20260818-2233.md`: `NAMED_MEMBER` used to be `` `[^`]+` `` — *any*
# backticked span — so a cell naming only a backticked refusal code
# (`` `mutation-failed:` ``) passed it, though the reddened set it stood for named two
# tests and the cell named neither. Widened to require the backticked token itself be
# shaped like a real test id: `test_[A-Za-z0-9_]+`, optionally module/class-qualified
# with dots, optionally followed by the `bare (qualified)` form `unittest` itself prints
# on a failure line. `test_named_member_accepts_every_form_probe_runner_reports` below
# exercises this vocabulary through `tools/probe_runner.py`'s own `failing_tests`/
# `method_name`, so a future change to what the runner recognises as a test id cannot
# silently diverge from what this guard accepts. The existing weaker direction is kept
# unchanged: `.search` still passes a cell the moment *any one* backticked span matches,
# so a row naming several tests (only one of which is checked here) still clears it.
_TEST_ID = r"(?:[A-Za-z_][A-Za-z0-9_]*\.)*test_[A-Za-z0-9_]+"
NAMED_MEMBER = re.compile(rf"`{_TEST_ID}(?:\s*\({_TEST_ID}\))?`")
# What a reddened cell may say instead of naming a member: a declared green control has
# an empty set, and there is no way to name the members of nothing.
EMPTY_SET_MARKERS = frozenset({"", "-", "—", "–", "n/a", "none", "nothing"})

# `IV-04` of `…-verify-report-20260819-0202.md`. The widening above is right for Python
# and unwritable for Node: `tools/probe_runner.py` is unittest-only by design, `CLAUDE.md`
# prescribes hand-measuring a Node probe, and a `node --test` title is a free-form
# sentence that can never match `_TEST_ID`. `—` is reserved for a declared green control,
# so a Node probe with a real, non-empty reddened set had **no legal spelling** at all and
# the rule pushed its author toward the two dishonest escapes the widening exists to stop:
# claim an empty set, or invent a Python-looking name. Measured live — 11 committed
# reports carry Node rows that name their titles honestly and were flagged for it.
#
# The vocabulary below is derived from what the reporter prints, not from a list of
# spellings. Run against a file with three failing tests, `node --test` prints the title
# **verbatim** and nothing else: TAP emits `not ok 1 - <title>`, the spec reporter
# `✖ <title> (3.3ms)`. There is no token grammar to key on — the only checkable property
# is that the cell *quotes* the sentence, and the only cell-level axis separating that
# sentence from the two offender shapes is length.
#
# `IMPL-01` of `…-impl-guide-20260819-0314-verify-report-20260819-0450.md` measured that
# the first calibration of this floor read the wrong corpus. "346 titles across 36 files,
# shortest six words" counts literal-string titles in the source; the runner prints
# **357**, and four of them — `generated`, `asset`, `capture`, `fig` — are **one word**,
# the subtests `test/implementation-package/implementation-package.test.js` opens with
# `await t.test(label, …)` over a literal array.
#
# Those four stay outside the span vocabulary, deliberately, and this is the whole of the
# reason: inside a single quoted span nothing separates `asset` from a count word (`two`)
# or from a bare refusal token, so any rule admitting the first admits the other two and
# hands back exactly the `IV-12` defect this vocabulary exists to catch — a cell
# reporting a number instead of the set it stands for. Length is the only axis a cell
# offers and it is the axis that fails here, so there is no sound cell-level rule for a
# one-word title and none is claimed.
#
# What makes the exclusion sound is the runner rather than the cell, measured on Node
# v22.22.3: a failing subtest is never printed alone. Every ancestor fails with it,
# `failureType: 'subtestsFailed'`, each on its own `not ok` line — so a probe reddening
# `asset` reddens the ten-word root above it too, and a cell naming a whole reddened set
# **of tests** always carries an admitted member. Every root title this suite declares is
# at least six words. *That* invariant, not "every printed title is a legal span" and not
# "every reddened set has a legal cell", is the rule this constant encodes. The test that
# calibrated it against a live corpus (`test_every_reddened_test_set_the_node_runner_
# prints_has_an_admitted_member`) left with design-prototype's own Node suite in round 13
# (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`); nothing in
# this repository's own tree checks the invariant any more, so raising this constant now
# empties the vocabulary silently until a target repository's own Node corpus is the
# anchor again.
#
# "Of tests" is the exact scope, not a hedge (`IV-02` of `…-verify-report-20260819-0700.md`).
# A file whose module load throws prints one root-level `not ok 1 - <file path>` and no
# test title at all, and a bare path is one word, so this vocabulary refuses it — pinned
# deliberately by `test_the_node_vocabulary_narrows_nothing_it_widens`'s
# `converter-policy.js` control. That run collected nothing rather than reddening
# something: it is the Node-side twin of `tools/probe_runner.py`'s `probed-uncollected:`
# refusal, its `Verdict` is `refused`, and `EMPTY_SET_MARKERS` is the legal spelling of
# its `Reddened` cell. `test_a_module_that_throws_on_load_is_refused_not_reddened` holds
# that route open, so the scope above is a checked claim rather than a narrower promise.
NODE_TITLE_MIN_WORDS = 5
# The key: the row's own `Command` cell. A row that is not a Node probe never gains the
# looser vocabulary, which `test_the_node_vocabulary_reaches_only_a_node_test_row` pins.
NODE_TEST_COMMAND = re.compile(r"\bnode\b[^\n]{0,120}?--test\b")
# A CommonMark code span: a run of backticks closed by an equal run. The doubled form is
# not decorative — one real title (`a class the pages toggle through `hidden` actually
# hides`) itself contains backticks and can only be quoted that way.
CODE_SPAN = re.compile(r"(`+)([^\n]+?)\1")
PHPUNIT_REDDENED_MEMBER = re.compile(
    r"(?:[A-Za-z_][A-Za-z0-9_]*\\)+[A-Za-z_][A-Za-z0-9_]*"
    r"::[A-Za-z_][A-Za-z0-9_]*(?: with data set .+)?"
)
SCENARIO_REDDENED_MEMBER = re.compile(
    r"[a-z0-9]+(?:-[a-z0-9]+)+(?::[a-z0-9]+(?:-[a-z0-9]+)*)?"
)
ALPHABETIC_WORD = re.compile(r"[A-Za-z]{2,}")
# `design-prototype/`'s own Node corpus — the live anchor this vocabulary was calibrated
# against — left this repository in round 13
# (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`). No in-tree
# suite remains to rediscover or measure titles from, so the pathspecs and floors that once
# did that live measurement (`NODE_DISCOVERY_PATHSPECS`, `NODE_TITLE_FILE_FLOOR`,
# `NODE_TITLE_CORPUS_FLOOR`, `NODE_DYNAMIC_TITLE_SITE_FLOOR`, `NODE_SUBTEST_SITE_FLOOR`) are
# retired with it; the extraction and matching vocabulary below stays for a future target
# repository's own Node corpus.
# `IV-01` of `…-verify-report-20260819-0700.md`. A JavaScript member call is written on
# one line: the `.` binds a receiver to the call it precedes, and nothing that ended a
# *previous* line is that receiver. The prefix's whitespace was `\s*`, which spans a
# newline, so a module-level `test(` under a comment sentence ending in a word and a full
# stop took that word as its receiver and was classified a subtest — 21 of the suite's 22
# recorded subtests, all of them real roots. `[^\S\n]*` is `\s*` minus the line break, on
# both sides of the `.`, which is the rule stated rather than the comment shape patched:
# any prefix shape that has to cross a line break stops binding, not just this one.
NODE_TITLE_CALL = re.compile(
    r"(?:^|[\s(;{])((?:[A-Za-z_$][A-Za-z0-9_$]*[^\S\n]*\.[^\S\n]*)?)"
    r"(?:test|it|describe)\s*\(",
    re.MULTILINE,
)
# A title computed at run time: the argument is a bare identifier and the call moves on.
# `regex.test(email.toLowerCase())` and the prose `'…must declare at least one test()
# call'` both match the call shape above and neither passes a title; requiring the comma
# is what tells the three apart without a JavaScript parser.
NODE_TITLE_IDENTIFIER = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*\s*,")


class NodeTitleSite(NamedTuple):
    """One `test`/`it`/`describe` call the Node runner can print a title for.

    `receiver` is empty for a root call and names the test context for a subtest, which
    is the distinction the anchor turns on: a root prints alone, a subtest never does.
    A receiver binds only within the call's own source line — `IV-01` of
    `…-verify-report-20260819-0700.md` measured 21 real roots recorded as subtests
    because the prefix's whitespace crossed a line break into a comment above them.
    `line` is therefore the line the call keyword itself sits on, not wherever the
    regex's leading boundary character happened to fall.
    `title` is `None` when the title is computed at run time and its printed text is
    therefore not in the source.
    """

    path: str
    line: int
    receiver: str
    title: str | None


def max_backtick_run(text: str) -> int:
    """The longest run of consecutive backticks in `text`; 0 when it carries none."""
    return max((len(run) for run in re.findall(r"`+", text)), default=0)


def node_title_members(cell: str) -> list[str]:
    """The quoted spans in `cell` shaped like a title `node --test` can print.

    A member is a code span of at least `NODE_TITLE_MIN_WORDS` words, at least two of
    them carrying a real alphabetic run — so a span of digits and punctuation cannot
    stand in for a sentence. Deliberately the same weak direction as `NAMED_MEMBER`: one
    qualifying span clears the cell, because the failure this rule catches is a cell
    naming *none* of the reddened members, and a stricter rule would start refusing
    honest rows on their prose.
    """
    named = []
    for _, span in CODE_SPAN.findall(cell):
        words = span.split()
        if len(words) < NODE_TITLE_MIN_WORDS:
            continue
        if sum(1 for word in words if ALPHABETIC_WORD.search(word)) < 2:
            continue
        named.append(span)
    return named


def as_code_span(text: str) -> str:
    """`text` quoted the way a report cell must quote it.

    A title carrying backticks can only be closed by a longer run of them, which is not
    hypothetical: one real title quotes `hidden` inside itself.
    """
    fence = "`" * (max_backtick_run(text) + 1)
    return f"{fence}{text}{fence}"


def string_literal(argument: str) -> str:
    """The contents of the JavaScript string literal `argument` starts with."""
    quote = argument[0]
    index = 1
    while index < len(argument):
        if argument[index] == "\\":
            index += 2
            continue
        if argument[index] == quote:
            break
        index += 1
    return argument[1:index]


def node_title_calls(text: str) -> list[tuple[re.Match[str], str]]:
    """Every `test`/`it`/`describe` call in `text` that passes a title, with its argument.

    One home for "is this a title site", used consistently by every reader of a Node call
    site so two readers of the same source cannot disagree about which calls they mean.
    A call qualifies when its first argument is a string literal — the title — or a bare
    identifier followed by a comma, which is a title the runner computes and prints and
    no source scan can read. Everything else matching the call shape passes no title at
    all: `regex.test(value)` is the RegExp method and `'…at least one test() call'` is
    prose, and admitting either would put noise into a corpus whose only job is to be
    exhaustive.
    """
    found = []
    for match in NODE_TITLE_CALL.finditer(text):
        argument = text[match.end() :].lstrip()
        if argument[:1] in ("'", '"', "`") or NODE_TITLE_IDENTIFIER.match(argument):
            found.append((match, argument))
    return found


def node_title_sites(path: str, text: str) -> list[NodeTitleSite]:
    """Every title-bearing `test`/`it`/`describe` call in one discovered file."""
    sites: list[NodeTitleSite] = []
    for match, argument in node_title_calls(text):
        receiver = re.sub(r"\s+", "", match.group(1)).rstrip(".")
        # The keyword's own offset: `end(1)` is where the optional receiver prefix
        # stops, which is the keyword whether or not that prefix matched anything.
        line = text.count("\n", 0, match.end(1)) + 1
        title = string_literal(argument) if argument[:1] in ("'", '"', "`") else None
        sites.append(NodeTitleSite(path, line, receiver, title))
    return sites


# The anti-collapse anchor for `documented_probe_columns()`. Every field
# `tools/probe_runner.py` requires of a spec must be reported by the table that reports
# the run, so the requirement has a source outside the artifact it is applied to: the
# documented header cannot narrow to nothing and take the report rule down with it, and
# a new required field fails here until the table gains its column. Asserted against
# `REQUIRED_FIELDS` both ways, because a mapping that is only iterated is a mapping that
# can be emptied — this repository's recorded fourth vacuous-guard shape.

# `IV-01` of `…-verify-report-20260819-0645.md`. The delivery pair, in one place, because
# both probe-prose rules below are asserted over both halves of it. The previous round
# taught only `start-impl` that a `Command` cell is the `run-probes` invocation and a
# `Reddened` cell the runner's own output, so the exact defect stayed reachable through
# the *verification* half — the template that generates the probe table of the report
# that found it. `documented_probe_columns()` already required the two headers identical
# and read this same pairing from its own inline copy; one tuple is what stops the column
# rule and the prose rule from disagreeing about which files "both templates" names.
DELIVERY_TEMPLATES = (
    ("start-impl", "implementation-report"),
    ("impl-verify", "verification-report"),
)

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
# The lifecycle reference owns the complete grammar; the canonical worker protocol and verifier
# sections carry it because each launched process needs a target-layout-independent route.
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
MARKDOWN_SECTION = re.compile(r"(?m)^#{1,6} ")
GLOBAL_ZERO_ROUTE = re.compile(
    r"scratch_workspace\.py\s+audit\s+--repo\s+\S+\s+--assert-clean\b"
)
MANAGED_RUN_PROBES_ROUTE = re.compile(
    r"python3\s+<resolved-toolkit>/references/scratch_workspace\.py\s+"
    r"run-probes\b.*?--json"
)
MANAGED_PROBE_ROW_COMMAND = re.compile(
    r"python3\s+\S*references/scratch_workspace\.py\s+run-probes\b.*\s--json"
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

    Three admitted row vocabularies, not one. `NAMED_MEMBER` is the Python direction and
    is unchanged. `IV-04` of `…-verify-report-20260819-0202.md` measured that it leaves a
    hand-measured Node probe with nothing legal to say, so a row whose **own `Command`
    cell** names `node --test` may instead quote the titles that reddened. The key is
    the row's, never the reader's: a Python row keeps the strict vocabulary even when
    its reddened cell would satisfy the looser one. PHPUnit rows use the runner's argv
    reader; canonical managed-probe rows may also name declared scenario identities.
    """
    index = next(
        (i for i, cell in enumerate(header) if cell.lower().startswith("reddened")),
        None,
    )
    if index is None:
        return []
    command = next(
        (i for i, cell in enumerate(header) if cell.lower().startswith("command")),
        None,
    )
    offenders = []
    for row in rows:
        if index >= len(row):
            continue
        residue = RAN_COUNT.sub("", row[index]).strip()
        if NAMED_MEMBER.search(residue):
            continue
        if (
            command is not None
            and command < len(row)
            and NODE_TEST_COMMAND.search(row[command])
            and node_title_members(residue)
        ):
            continue
        if command is not None and command < len(row):
            command_text = row[command].strip()
            code_span = CODE_SPAN.fullmatch(command_text)
            if code_span is not None:
                command_text = code_span[2].strip()
            refusal, segments = probe_runner.command_argv(command_text)
            is_phpunit_command = (
                not refusal
                and len(segments) == 1
                and probe_runner._is_phpunit_argv(segments[0])
            )
            is_managed_probe_command = (
                MANAGED_PROBE_ROW_COMMAND.fullmatch(command_text) is not None
            )
            if (is_phpunit_command or is_managed_probe_command) and any(
                PHPUNIT_REDDENED_MEMBER.fullmatch(span[2].strip())
                or SCENARIO_REDDENED_MEMBER.fullmatch(span[2].strip())
                for span in CODE_SPAN.finditer(residue)
            ):
                continue
        if residue.strip("* _").lower() in EMPTY_SET_MARKERS:
            continue
        offenders.append(row)
    return offenders


def artifact_target_root() -> Path:
    """Return the dispatcher-bound artifact root, distinct from toolkit code root."""

    raw = os.environ.get(ARTIFACT_TARGET_ROOT_ENVIRONMENT, "").strip()
    if not raw:
        return ROOT
    candidate = Path(raw)
    if not candidate.is_absolute() or not candidate.is_dir():
        raise RuntimeError(
            f"{ARTIFACT_TARGET_ROOT_ENVIRONMENT} must name an existing absolute directory"
        )
    resolved = candidate.resolve()
    result = subprocess.run(
        ["git", "-C", str(resolved), "rev-parse", "--show-toplevel"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode or Path(result.stdout.strip()).resolve() != resolved:
        raise RuntimeError(
            f"{ARTIFACT_TARGET_ROOT_ENVIRONMENT} must name the exact Git worktree root"
        )
    return resolved


def git_lines(*arguments: str, root: Path | None = None) -> list[str] | None:
    result = subprocess.run(
        ["git", "-C", str(root or ROOT), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        return None
    return [record for record in result.stdout.split("\0") if record]


def guide_additions_from_git_records(
    log: Collection[str], staged: Collection[str]
) -> dict[str, str | None]:
    """Map guide-shaped paths to their adding commit, or `None` when only staged.

    This is the single subject derivation the guide-header sweep and the newest-guide
    execution-plan anchor both read, so widening it widens both. Subjects are the
    commit-history additions **plus** the guide-shaped paths staged as new in the index,
    because staging is the last moment a guide is still editable: once committed it is
    immutable, so its defect can neither be fixed in place nor added to
    `guide-plan-defect-baseline.json`, whose keys must carry an adding commit reachable
    from the pinned `measured_at_commit`. A staged subject therefore carries `None`,
    which is exactly what makes `guide_plan_baseline_fixture_errors` refuse it as a
    fixture key rather than accept it as a ceiling.

    An untracked, unstaged guide-shaped path is deliberately **not** a subject. That is
    narrower than the precedent in this module,
    `test_a_probe_table_written_since_head_carries_the_documented_columns`, which also
    sweeps `git ls-files --others`: that test asks what this round is *writing* and
    wants every new draft in view, while this one asks what is about to become
    immutable. An unstaged draft is in no commit being made, can still be edited or
    deleted freely, and would only make the gate refuse work nobody has committed to.
    Do not "fix" this back to the probe-table shape.
    """
    added: dict[str, str] = {}
    commit: str | None = None
    for record in log:
        if re.fullmatch(r"[0-9a-f]{40}", record):
            commit = record
        elif commit is not None:
            # Newest commit first, so the last write for a path is its earliest add.
            added[record.strip("\n")] = commit

    subjects: dict[str, str | None] = {
        path: adding_commit
        for path, adding_commit in added.items()
        if GUIDE_BASENAME.search(Path(path).name)
    }
    for record in staged:
        path = record.strip("\n")
        if path and path not in subjects and GUIDE_BASENAME.search(Path(path).name):
            subjects[path] = None
    return subjects


def tracked_guide_additions(root: Path | None = None) -> dict[str, str | None] | None:
    """Return guide-shaped subjects: commit-history additions plus staged-new paths."""
    target = root or ROOT
    log = git_lines(
        "log",
        "--diff-filter=A",
        "--format=%H",
        "--name-only",
        "-z",
        "--",
        "docs/impl-guides",
        "docs/plumbrule/impl-guides",
        root=target,
    )
    staged = git_lines(
        "diff",
        "--name-only",
        "-z",
        "--diff-filter=A",
        "HEAD",
        "--",
        "docs/impl-guides",
        "docs/plumbrule/impl-guides",
        root=target,
    )
    if log is None or staged is None:
        return None

    return guide_additions_from_git_records(log, staged)


def tracked_guides_added_after(
    boundary: str,
    additions: Mapping[str, str | None] | None = None,
    *,
    root: Path | None = None,
) -> list[str] | None:
    """Return guide-shaped subjects added after ``boundary``, staged-new ones included.

    A staged subject has no adding commit, so it is never an ancestor of the boundary
    and is always in scope.
    """
    target = root or ROOT
    ancestors = git_lines("rev-list", boundary, root=target)
    if additions is None:
        additions = tracked_guide_additions(target)
    if additions is None:
        return None

    # A foreign repository has no toolkit-history boundary. Its entire committed
    # guide corpus is prospective to this installed reader; the staged subject still
    # narrows the staged gate to only the paths the dispatcher validated.
    if ancestors is None:
        if target.resolve() == ROOT.resolve():
            return None
        return sorted(additions)

    ancestor_commits = set("\n".join(ancestors).split())
    return sorted(
        path
        for path, adding_commit in additions.items()
        if adding_commit not in ancestor_commits
    )


def guide_subject_text(root: Path, path: str) -> str:
    """Read a guide's staged blob when present, otherwise its committed HEAD blob."""

    staged = subprocess.run(
        ["git", "-C", str(root), "show", f":{path}"],
        check=False,
        capture_output=True,
    )
    if staged.returncode == 0:
        return staged.stdout.decode("utf-8")
    committed = subprocess.run(
        ["git", "-C", str(root), "show", f"HEAD:{path}"],
        check=False,
        capture_output=True,
    )
    if committed.returncode:
        raise RuntimeError(f"cannot read staged or committed guide `{path}`")
    return committed.stdout.decode("utf-8")


def cut_reading_cards(guide_text: str) -> list[str]:
    import tools.wave_driver
    from tools.round_evidence import card_sections

    sections = card_sections(guide_text)
    readings = tools.wave_driver.guide_readings(guide_text)
    cut_cards = set()
    for card, reading in readings:
        if reading.startswith("manual — "):
            continue
        try:
            shlex.split(reading)
        except ValueError:
            cut_cards.add(card)

    return [card for card in sections if card in cut_cards]


def unrecognised_reading_cards(guide_text: str) -> list[str]:
    import tools.wave_driver
    from tools.round_evidence import card_sections

    sections = card_sections(guide_text)
    readable_cards = {
        card for card, _reading in tools.wave_driver.guide_readings(guide_text)
    }
    unrecognised_cards = {
        card
        for card, body in sections.items()
        if tools.wave_driver.READING_BLOCK.search(body) is not None
        and card not in readable_cards
    }
    return [card for card in sections if card in unrecognised_cards]


class IndexedLifecycleSnapshot(NamedTuple):
    """Index-authoritative lifecycle bytes and their immutable adding commits."""

    artifacts: tuple[finding_guard.Artifact, ...]
    source_texts: dict[str, str]
    adding_commits: dict[str, str | None]


def _indexed_lifecycle_texts() -> dict[str, str] | None:
    """Read all stage-0 lifecycle Markdown blobs in one ``cat-file`` transaction."""
    records = git_lines(
        "ls-files",
        "--stage",
        "-z",
        "--",
        "docs/audits",
        "docs/impl-guides",
    )
    if records is None:
        return None
    entries: list[tuple[str, str]] = []
    seen: set[str] = set()
    for record in records:
        metadata, separator, path = record.partition("\t")
        fields = metadata.split()
        if not separator or len(fields) != 3:
            return None
        mode, object_id, stage = fields
        if stage != "0" or mode not in {"100644", "100755"} or not path.endswith(".md"):
            continue
        if path in seen:
            return None
        seen.add(path)
        entries.append((object_id, path))
    if not entries:
        return {}

    result = subprocess.run(
        ["git", "-C", str(ROOT), "cat-file", "--batch"],
        input="".join(f"{object_id}\n" for object_id, _path in entries).encode("ascii"),
        check=False,
        capture_output=True,
    )
    if result.returncode:
        return None
    output = result.stdout
    offset = 0
    texts: dict[str, str] = {}
    for expected, path in entries:
        header_end = output.find(b"\n", offset)
        if header_end < 0:
            return None
        header = output[offset:header_end].split()
        if len(header) != 3:
            return None
        try:
            actual = header[0].decode("ascii")
            object_type = header[1].decode("ascii")
            size = int(header[2])
        except (UnicodeDecodeError, ValueError):
            return None
        content_start = header_end + 1
        content_end = content_start + size
        if (
            actual != expected
            or object_type != "blob"
            or content_end >= len(output)
            or output[content_end : content_end + 1] != b"\n"
        ):
            return None
        try:
            texts[path] = output[content_start:content_end].decode("utf-8")
        except UnicodeDecodeError:
            return None
        offset = content_end + 1
    return texts if offset == len(output) else None


@functools.lru_cache(maxsize=1)
def indexed_lifecycle_snapshot() -> IndexedLifecycleSnapshot | None:
    """Parse the exact index corpus once for historical guide-time open readings."""
    texts = _indexed_lifecycle_texts()
    log = git_lines(
        "log",
        "--diff-filter=A",
        "--format=%H",
        "--name-only",
        "-z",
        "--",
        "docs/audits",
        "docs/impl-guides",
    )
    if texts is None or log is None:
        return None

    committed: dict[str, str] = {}
    commit: str | None = None
    for record in log:
        if re.fullmatch(r"[0-9a-f]{40}", record):
            commit = record
        elif commit is not None:
            committed[record.strip("\n")] = commit

    artifacts = tuple(
        finding_guard._artifact_from_text(path, text)[0]
        for path, text in sorted(texts.items())
    )
    source_texts = {
        finding_guard._canonical_artifact_path(path): text
        for path, text in texts.items()
    }
    additions = {path: committed.get(path) for path in texts}
    return IndexedLifecycleSnapshot(artifacts, source_texts, additions)


def _open_findings_in_reachable_snapshot(
    snapshot: IndexedLifecycleSnapshot, reachable: Collection[str] | None
) -> dict[str, str]:
    """Open findings after filtering immutable artifacts to reachable additions."""
    artifacts = [
        artifact
        for artifact in snapshot.artifacts
        if reachable is None or snapshot.adding_commits.get(artifact.path) in reachable
    ]
    analysis = finding_guard.Analysis(artifacts, [])
    return {
        ref: finding_guard.finding_severity(analysis, ref)
        for _state, ref, _evidence in finding_guard.open_findings(analysis)
    }


def guide_time_open_findings(
    snapshot: IndexedLifecycleSnapshot, adding_commit: str | None
) -> dict[str, str] | None:
    """Open findings in the index corpus as of one guide's own adding commit."""
    if adding_commit is None:
        reachable = None
    else:
        ancestors = git_lines("rev-list", adding_commit)
        if ancestors is None:
            return None
        reachable = set("\n".join(ancestors).split())
    return _open_findings_in_reachable_snapshot(snapshot, reachable)


@functools.lru_cache(maxsize=128)
def _python_texts_at_revision(
    revision: str, declared_paths: tuple[str, ...]
) -> tuple[tuple[str, str], ...] | None:
    """Owned Python bytes at one immutable guide commit, fetched in one batch."""
    tree_paths = git_lines("ls-tree", "-r", "-z", "--name-only", revision, "--")
    if tree_paths is None:
        return None
    available = set(tree_paths)
    selected = sorted(
        {
            path
            for declared in declared_paths
            for path in _owned_python_files(ROOT, declared, available)
        }
    )
    if not selected:
        return ()
    result = subprocess.run(
        ["git", "-C", str(ROOT), "cat-file", "--batch"],
        input="".join(f"{revision}:{path}\n" for path in selected).encode("utf-8"),
        check=False,
        capture_output=True,
    )
    if result.returncode:
        return None
    output = result.stdout
    offset = 0
    texts: list[tuple[str, str]] = []
    for path in selected:
        header_end = output.find(b"\n", offset)
        if header_end < 0:
            return None
        header = output[offset:header_end].split()
        if len(header) != 3 or header[1] != b"blob":
            return None
        try:
            size = int(header[2])
        except ValueError:
            return None
        content_start = header_end + 1
        content_end = content_start + size
        if content_end >= len(output) or output[content_end : content_end + 1] != b"\n":
            return None
        try:
            text = output[content_start:content_end].decode("utf-8")
        except UnicodeDecodeError:
            return None
        texts.append((path, text))
        offset = content_end + 1
    return tuple(texts) if offset == len(output) else None


def guide_python_texts_at_revision(guide: str, revision: str) -> dict[str, str] | None:
    """Python source for all plan-owned paths at the guide's adding commit."""
    declared = tuple(
        sorted(
            {
                path
                for entries in agent_entries_by_wave(
                    execution_plan_section(guide)
                ).values()
                for entry in entries
                if (field := AGENT_FILES_FIELD.search(entry)) is not None
                for path in _backtick_paths(field.group(1))
            }
        )
    )
    texts = _python_texts_at_revision(revision, declared)
    return None if texts is None else dict(texts)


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


def markdown_table(body: str, first_header: str) -> tuple[list[str], list[list[str]]]:
    """Return one Markdown table selected by its first header cell."""
    lines = body.splitlines()
    for index, line in enumerate(lines[:-1]):
        if not line.startswith("|"):
            continue
        header = markdown_cells(line)
        if not header or header[0] != first_header:
            continue
        if not TABLE_SEPARATOR.match(lines[index + 1].strip()):
            return header, []
        rows = []
        for row_line in lines[index + 2 :]:
            if not row_line.startswith("|"):
                break
            rows.append(markdown_cells(row_line))
        return header, rows
    return [], []


def ordered_profile_rungs(cell: str) -> list[tuple[str | None, str]]:
    """Split an advisory cell into ordered rungs bound to their profile labels."""
    rungs = []
    for raw_rung in cell.split("→"):
        labels = PROFILE_LABEL.findall(raw_rung)
        rungs.append((labels[0] if len(labels) == 1 else None, raw_rung.strip()))
    return rungs


CLAUDE_MODEL_RESOLUTION_PARAGRAPH = (
    "Claude launches use canonical IDs, never aliases. `tools/claude_models.py` resolves newest-in-family "
    "and per-model efforts from fresh `~/.claude/cache/model-catalog` (`refresh` renews it), else "
    "`record-probes` JSONL probes (`--claude-probes`); retain evidence in launch input/resolution. "
    "Missing evidence, older models and unmeasured efforts are named refusals, including under overrides."
)


def standard_retry_ladders(
    reference: str,
) -> tuple[dict[str, tuple[str, str]], list[str]]:
    """Read the one authoritative two-rung retry statement for each runtime.

    The advisory table owns initial rung selection, while this adjacent statement
    maps failure out of each standard rung.  It owns Claude's entire non-table
    advisory surface: a second bullet or paragraph could contradict it in arbitrary
    wording.
    """
    defects: list[str] = []
    sections = ADVISORY_CALIBRATION_SECTION.findall(reference)
    if len(sections) != 1:
        return {}, ["runtime adapter has no single Advisory calibration section"]
    advisory = sections[0]
    advisory_non_table = "\n".join(
        line for line in advisory.splitlines() if not line.lstrip().startswith("|")
    )
    # Exclude only the exact availability rule, never arbitrary non-ladder prose.
    advisory_non_table = " ".join(advisory_non_table.split()).replace(
        CLAUDE_MODEL_RESOLUTION_PARAGRAPH, "", 1
    )
    if len(re.findall(r"\bClaude\b", advisory_non_table, re.IGNORECASE)) != 1:
        defects.append(
            "Advisory calibration names Claude outside its canonical standard retry ladder"
        )
    advisory_bullets = list(
        re.finditer(
            r"^- .*?(?=^(?:- |#{1,6}\s)|\Z)",
            advisory,
            re.MULTILINE | re.DOTALL,
        )
    )
    claude_bullets = [
        bullet for bullet in advisory_bullets if "Claude" in bullet.group(0)
    ]
    if len(claude_bullets) != 1:
        defects.append(
            "runtime adapter has no single authoritative runtime standard ladder statement"
        )

    matches = list(STANDARD_RETRY_LADDER.finditer(advisory))
    if len(matches) != 1:
        return {}, [*defects, "standard retry ladder statement is not unique"]
    if claude_bullets and " ".join(claude_bullets[0].group(0).split()) != " ".join(
        matches[0].group(0).split()
    ):
        defects.append(
            "the sole Claude advisory bullet is not the canonical standard retry ladder"
        )

    reference_without_canonical_ladder = reference.replace(matches[0].group(0), "", 1)
    prose_without_tables = "\n".join(
        line
        for line in reference_without_canonical_ladder.splitlines()
        if not line.lstrip().startswith("|")
    )
    external_runtime_routing = []
    for token in MarkdownIt("commonmark").parse(prose_without_tables):
        if token.type != "inline":
            continue
        block = token.content.casefold()
        has_runtime = bool(re.search(r"\b(?:claude|codex)\b", block))
        has_standard_default = "standard/default" in block
        has_routing_semantics = "standard" in block and any(
            marker in block
            for marker in (
                "promoted",
                "retry",
                "re-attempt",
                "unsuccessful",
                "failure",
                "failed",
                "rung",
            )
        )
        if has_runtime and (has_standard_default or has_routing_semantics):
            external_runtime_routing.append(token.content)
    if external_runtime_routing:
        defects.append(
            "runtime reference has runtime-specific standard/default routing outside "
            "its canonical advisory ladder"
        )

    statement = " ".join(matches[0].group(1).split())
    labels = list(RETRY_RUNTIME_LABEL.finditer(statement))
    if [label.group(1) for label in labels] != ["Claude", "Codex"]:
        return {}, [*defects, "standard retry ladder names each runtime exactly once"]

    ladders: dict[str, tuple[str, str]] = {}
    for index, label in enumerate(labels):
        end = labels[index + 1].start() if index + 1 < len(labels) else len(statement)
        clauses = statement[label.end() : end].strip().rstrip(".")
        rungs = tuple(clause.strip() for clause in clauses.split(";"))
        if len(rungs) != 2:
            defects.append(
                f"{label.group(1)} standard retry ladder has no two ordered rungs"
            )
            continue
        if not rungs[0].startswith("default ") or not rungs[1].startswith(
            "promoted starts on "
        ):
            defects.append(
                f"{label.group(1)} standard retry ladder does not order default then promoted"
            )
            continue
        if any("→ sole retry " not in rung for rung in rungs):
            defects.append(
                f"{label.group(1)} standard retry ladder does not name one sole retry per rung"
            )
            continue
        ladders[label.group(1)] = rungs
    return ladders, defects


def execution_plan_assignments(
    plan: str,
) -> tuple[
    dict[int, tuple[str, str]],
    dict[int, list[tuple[str, str]]],
    list[str],
]:
    """Parse and cross-check every wave/agent ``(tier, start-profile)`` pair."""
    defects: list[str] = []
    profile = guide_start_profile(plan)
    if profile is None:
        defects.append("guide has no single mandatory Start profile")
        profile = "default"

    header, rows = markdown_table(plan, "Guide execution wave")
    if not header:
        return {}, {}, [*defects, "execution plan has no wave assignment table"]
    try:
        wave_index = header.index("Guide execution wave")
        tier_index = header.index("Reasoning")
        profile_index = header.index("Start profile")
    except ValueError:
        return {}, {}, [*defects, "wave table lacks tier/profile columns"]

    wave_assignments: dict[int, tuple[str, str]] = {}
    for row in rows:
        if len(row) != len(header):
            defects.append("wave table row does not match its header")
            continue
        try:
            wave = int(row[wave_index])
        except ValueError:
            defects.append(f"wave table has a non-numeric identity: {row[wave_index]}")
            continue
        tiers = named_value_sequence(
            PARENTHETICAL.sub(" ", row[tier_index]), TIER_WORDS
        )
        start_profile = exact_named_value(row[profile_index], PROFILE_WORDS)
        if not tiers:
            defects.append(f"wave {wave} has no single reasoning tier")
            continue
        if start_profile is None:
            defects.append(f"wave {wave} has no single start profile")
            continue
        tier = ", ".join(tiers)
        expected_profile = profile if tiers == ["standard"] else "default"
        if start_profile != expected_profile:
            defects.append(
                f"wave {wave} resolves {(tier, start_profile)!r}, expected "
                f"{(tier, expected_profile)!r}"
            )
        wave_assignments[wave] = (tier, start_profile)

    agent_assignments: dict[int, list[tuple[str, str]]] = {}
    for wave, entries in agent_entries_by_wave(plan).items():
        for entry in entries:
            reasoning = REASONING_FIELD.search(entry)
            tier = (
                None
                if reasoning is None
                else single_named_value(
                    PARENTHETICAL.sub(" ", reasoning.group(1)), TIER_WORDS
                )
            )
            if tier is None:
                defects.append(f"wave {wave} agent has no single reasoning tier")
                continue

            profile_field = STARTING_PROFILE_FIELD.search(entry)
            if profile_field is None:
                start_profile = "default"
                if tier == "standard" and profile == "promoted":
                    defects.append(
                        f"wave {wave} promoted standard agent omits Starting profile"
                    )
            else:
                parsed_profile = exact_named_value(
                    profile_field.group(1), PROFILE_WORDS
                )
                if parsed_profile is None:
                    defects.append(f"wave {wave} agent has no single start profile")
                    continue
                start_profile = parsed_profile

            assignment = (tier, start_profile)
            agent_assignments.setdefault(wave, []).append(assignment)
            expected_profile = profile if tier == "standard" else "default"
            if start_profile != expected_profile:
                defects.append(
                    f"wave {wave} agent resolves {assignment!r}, expected "
                    f"{(tier, expected_profile)!r}"
                )

        profiles = {assignment[1] for assignment in agent_assignments.get(wave, [])}
        if len(profiles) > 1:
            defects.append(f"wave {wave} mixes agent start profiles")

    heading_waves = {
        int(match.group(1))
        for line in plan.splitlines()
        if (match := WAVE_HEADING.match(line))
    }
    if heading_waves != set(wave_assignments):
        defects.append("wave headings and assignment-table rows do not match")
    for wave, assignments in agent_assignments.items():
        wave_assignment = wave_assignments.get(wave)
        if wave_assignment is None:
            continue
        agent_tiers: list[str] = []
        for tier, _ in assignments:
            if tier not in agent_tiers:
                agent_tiers.append(tier)
        agent_assignment = (", ".join(agent_tiers), assignments[0][1])
        # The cell may resolve a mixed wave to fewer names than its agents carry,
        # but never to a tier no agent carries and never out of agent order.
        if agent_assignment[1] != wave_assignment[1] or not ordered_subsequence(
            wave_assignment[0].split(", "), agent_tiers
        ):
            defects.append(
                f"wave {wave} agent assignment {agent_assignment!r} disagrees with "
                f"wave assignment {wave_assignment!r}"
            )

    return wave_assignments, agent_assignments, defects


TASK_CLASS_POLICY_HEADING = "## Task-class routing policy"
CYCLE_ECONOMICS_HEADING = "## Cycle economics receipt and admission"
OPTIMIZATION_SHADOW_REFERENCE = ROOT / "references" / "optimization-shadow-contract.md"
OPTIMIZATION_SHADOW_CITATION = "`references/optimization-shadow-contract.md`"
# The closed eight-scenario table that used to be pinned here went out with the
# apparatus that would have filled it: every candidate arm was enabled by deleting
# its control or deleted on measurement, and every producer, inventory reader and
# comparator was removed. Zero observations were ever recorded against it. What is
# still checkable is the surviving procedure, and it now lives off the mandatory
# invocation path in its own conditionally-cited reference.
OPTIMIZATION_SHADOW_FRAGMENTS = (
    "Read this only when a card proposes replacing a default route with a cheaper candidate.",
    "It creates evidence only; it does not admit a candidate, switch a selector, or change a default.",
    "Before either arm starts, the implementation report freezes and commits one prospective B0 declaration",
    "`schema = optimization-shadow-v3`",
    "the exact `source_b64`/`source_sha256`",
    "`assertion_b64`/`assertion_sha256`, and `seed_b64`/`seed_sha256`",
    "`route = {control, candidate}`, the ordered `argv_sha256 = {control, candidate}`",
    "`primary_metric = {id, evidence_extractor, noise = 0, strictly_lower = true}`, a closed `semantic_projection = {schema, adapter, input}`, `comparison = shadow-cost-comparison-v2`, `tolerances`, and `one_shadow`",
    "The declaration deliberately omits execution `head`, `head_tree`, `index_tree`, `base_clean_before_seed`, and `base_detached`",
    "The four `tolerances` name exactly `tokens`, `money`, `wall clock`, and `coordination`",
    "either `{kind: unavailable}` (only genuinely unavailable tokens or money) or `{kind: delta, absolute, relative_ppm}`.",
    "For a measured dimension the fixed allowance is `max(absolute, ceil(control * relative_ppm / 1_000_000))`",
    "A missing field, non-zero primary noise, arbitrary metric/extractor/adapter, implicit value, or result-selected field refuses.",
    "`seed_b64` is not an opaque patch: it is canonical `optimization-shadow-seed-v3` JSON",
    "path-ordered safe repository-relative `replace` entries.",
    "`expected_base_sha256` and its staged bytes as `staged_b64`/`staged_sha256`",
    "unsafe paths, another action, an unordered entry, or a bare arbitrary seed refuses.",
    "Once that exact implementation report is committed, its commit is objectively the B0 execution `head`.",
    "a clean detached checkout starts at that report `head`",
    "same deliberately seeded `index_tree`, produced from the frozen `seed_b64` bytes and required to differ from `head_tree`.",
    "There is no retry, replacement arm, or second observation.",
    "an observation cannot add, replace, or relax its source, assertion, seed, revision, route, argv, semantic input, primary metric/noise, or tolerance.",
    "Only a changed revision or an operator-recorded repeat decision can make a new B0 declaration.",
    "Each arm repeats the exact `head`/`head_tree`/`index_tree`/`seed_sha256` and its frozen `argv_sha256`",
    "a `primary_evidence` object using that scenario's closed metric/extractor.",
    "`coordination` is absent from the caller cost map: it is derived as `processes + actions + aborted_actions + cleanup_actions`.",
    "`overhead = {candidate_attributed: {counters, costs}}`",
    "`candidate_total = candidate + candidate_attributed_overhead`",
    "`primary_evidence = {id, evidence_extractor, value, raw_sha256}` is only a pointer to that arm's raw stdout",
    "the value is re-extracted from the closed producer output",
    "a self-authored evidence payload, a raw-SHA mismatch, or a caller value that differs from the extraction is refused.",
    "`finding_guard.py check --observer-json` appends one exact `optimization-observer-v3` parser-count line and `split_optimization_observer_output` strips it",
    "`split_executed_gate_observer_output` strips that one",
    "Each refuses a missing, duplicate, lookalike, or malformed observer line and retains every other byte",
    "a lower count is allowed while raw output provenance remains intact",
    "a digest of the normalized observer-stripped stdout plus normalized stderr.",
    "`semantic_parity_b64` and `semantic_parity_sha256` are not an admission input.",
    "`semantic_projection = {schema, adapter, binding_sha256, projection_sha256, admission_ready = false}`",
    "`binding_sha256` is rederived from adapter, scenario, route, exact raw stdout hash, and the observed head/tree/index/seed facts",
    "setting `admission_ready = true` by hand is `BLOCKED`",
    "No adapter can return an admission bit: every serialized arm remains evidence-only even when its code-derived projection matches.",
    "An adapter receives one canonical producer payload plus `route`, `head`, `head_tree`, `index_tree`, `seed_sha256`, declared `seed_entries`, and the declaration's frozen scenario input, and produces a canonical projection.",
    "The fresh no-history protected verifier, not the declaration or economy helper, proves Git provenance:",
    "requires observation `head` to equal that exact report commit",
    "recomputes `head_tree` as `HEAD^{tree}`",
    "declared seed manifest: it reads every named report-HEAD blob, checks each `expected_base_sha256`,",
    "applies the exact staged bytes, and recomputes the distinct staged `index_tree`.",
    "A missing path/base mismatch, unsafe action, or seed replay mismatch is `BLOCKED`.",
    "It then requires both arms to bind those same facts.",
    "Thus there is no parent-head loophole and no post-commit declaration reseal.",
    "The result transport is mandatory and ephemeral for every successful observed envelope",
    "create one external `mktemp -d` directory",
    "mode-0600 result file atomically and fsync it",
    "raw JSON and its SHA-256 verbatim into the immutable verification report",
    "before deleting that exact directory.",
    "`external_result.used` must be `true`",
    "a missing, unreadable, malformed, or SHA-mismatched handoff is `BLOCKED`",
    "external result's `declaration_sha256` must match the committed report declaration before it is accepted",
    "an arm substitution or post-result resealing is `BLOCKED`",
    "neither a lifecycle store, registry, sidecar, nor cache.",
    "An economy runner may collect mechanics but cannot issue the economy verdict, an admission, or a default claim.",
    "Only that fresh protected verifier can say a revision is eligible for a later selector-only re-plan.",
    "A mechanical comparison returns only `preliminary` or `blocked`, never an eligibility decision:",
    "`preliminary` means the closed primary, four-dimensional cost rule, and projection hashes mechanically match.",
    "Raw logs retain provenance but need not be byte-identical.",
    "The primary passes only when `candidate < control` under the frozen zero-noise rule",
    "`candidate + candidate_attributed_overhead - control <= max(absolute, ceil(control * relative_ppm / 1_000_000))`.",
    "A missing, malformed, neutral, retrying, mismatched, semantically-unready, or materially regressive observation is `BLOCKED` for admission",
    "Even a passing protected observation does not cut over the current default",
)
TASK_CLASSES = (
    "coordination",
    "planning",
    "implementation",
    "mechanical evidence gathering",
    "research and drafting",
    "semantic review",
    "independent verification",
    "outcome measurement",
    "synthesis/integration",
    "gates",
)
COST_DIMENSIONS = ("tokens", "money", "wall clock", "coordination")


def optimization_shadow_contract_defects(text: str) -> list[str]:
    """Read the on-demand optimization-observation procedure as a closed shape.

    The whole file is the subject: it is cited conditionally from
    `references/runtime-execution.md` and reached by no skill's mandatory
    invocation path, so there is no parent section to carve a body out of.
    """

    collapsed = " ".join(text.split())
    return [
        f"optimization shadow contract missing {fragment}"
        for fragment in OPTIMIZATION_SHADOW_FRAGMENTS
        if fragment not in collapsed
    ]


def replace_one_normalized_phrase(text: str, old: str, new: str) -> str:
    """Replace one phrase while treating document wrapping as insignificant."""

    pattern = re.compile(r"\s+".join(re.escape(part) for part in old.split()))
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError(f"expected one occurrence of {old!r}, found {len(matches)}")
    match = matches[0]
    return f"{text[: match.start()]}{new}{text[match.end() :]}"


def task_class_policy_defects(text: str) -> list[str]:
    body = section_body(text, TASK_CLASS_POLICY_HEADING)
    collapsed = " ".join(body.split())
    header, rows = markdown_table(body, "Task class")
    defects: list[str] = []
    if header != ["Task class", "Minimum route, authority, capability"]:
        defects.append("task-class table header is not canonical")
    names = tuple(row[0] for row in rows if len(row) == 2)
    if names != TASK_CLASSES:
        defects.append("task-class rows are not the exact ordered class set")
    cells = {row[0]: row[1] for row in rows if len(row) == 2}
    requirements = {
        "coordination": (
            "`standard/default`",
            "`advisory`",
            "delegated coordination child",
        ),
        "planning": ("`standard/promoted`", "`final`", "`high`"),
        "implementation": ("card route", "`advisory`", "verification closes"),
        "mechanical evidence gathering": ("`economy`", "`evidence-only`"),
        "research and drafting": (
            "`standard/default`",
            "`advisory`",
            "every claim the orchestrator or a judgment owner re-verifies",
            "never signs",
            "measures an outcome",
            "plans a guide",
            "owns a gate",
        ),
        "semantic review": (
            "`standard/promoted`",
            "`final`",
            "seeded-defect miss",
            "fresh stronger review",
            "operator gate",
        ),
        "independent verification": (
            "max(standard/promoted, strongest judged rung)",
            "`final`",
            "never economy",
        ),
        "outcome measurement": (
            "max(standard/promoted, strongest measured verification rung)",
            "`final`",
            "never economy",
        ),
        "synthesis/integration": (
            "`standard/promoted`",
            "`final`",
            "preserve stronger judged/input",
        ),
        "gates": (
            "economy runner",
            "`standard/promoted`",
            "`final` owner",
        ),
    }
    for task_class, fragments in requirements.items():
        cell = cells.get(task_class, "")
        defects.extend(
            f"{task_class} missing {fragment}"
            for fragment in fragments
            if fragment not in cell
        )
    policy_fragments = (
        "Never downshift a stronger judged rung.",
        "Economy never signs `clean`, `verified`, `achieved`, security, lifecycle "
        "closure, synthesis, or gate meaning.",
        "Duration/price never select a tier.",
        "means `BLOCKED`, never downgrade",
        "only equivalent mechanics may fall back",
    )
    defects.extend(
        f"task-class policy missing {fragment}"
        for fragment in policy_fragments
        if fragment not in collapsed
    )
    return defects


def cycle_economics_defects(text: str) -> list[str]:
    body = section_body(text, CYCLE_ECONOMICS_HEADING)
    collapsed = " ".join(body.split())
    header, rows = markdown_table(body, "Dimension")
    defects: list[str] = []
    if header != ["Dimension", "Value"]:
        defects.append("cost-vector table header is not canonical")
    dimensions = tuple(row[0] for row in rows if len(row) == 2)
    if dimensions != COST_DIMENSIONS:
        defects.append("cost vector is not the exact four-dimension set")
    cells = {row[0]: row[1] for row in rows if len(row) == 2}
    cell_requirements = {
        "tokens": ("uncached/cached input", "output", "literal `unavailable`"),
        "money": (
            "cached pricing/retries",
            "literal `unavailable`",
            "never estimate",
        ),
        "wall clock": ("Local timings/critical path", "never a reasoning signal"),
        "coordination": ("launches", "handoffs", "waits", "retries"),
    }
    for dimension, fragments in cell_requirements.items():
        cell = cells.get(dimension, "")
        defects.extend(
            f"{dimension} missing {fragment}"
            for fragment in fragments
            if fragment not in cell
        )
    receipt_fragments = (
        "launch/inline protected action records",
        "sources/assertions/seeded defects/open set",
        "actions/critical path",
        "neutral tier/profile/capability",
        "actual call/model/effort",
        "expected/started HEAD",
        "execution/verdict owners",
        "fallback/escalation",
        "Missing telemetry erases none.",
        "Never score, omit retry, or route by price.",
    )
    defects.extend(
        f"receipt missing {fragment}"
        for fragment in receipt_fragments
        if fragment not in collapsed
    )
    always_count = collapsed.partition("Always count ")[2].partition(
        " Missing telemetry"
    )[0]
    local_counters = (
        "installs",
        "builds",
        "suites",
        "baselines",
        "mutations",
        "retries",
        "readers",
        "aborted actions",
        "prompt/context bytes",
        "timings",
        "exits",
    )
    defects.extend(
        f"local counters omit {counter}"
        for counter in local_counters
        if counter not in always_count
    )
    d2_fragments = (
        "Before optimization, B0 (no production-edit claim)",
        "same commit/defect",
        "one closed primary metric",
        "primary noise rule",
        "written materiality tolerance for **every** reported cost dimension",
        "recover same-run overhead",
        "one controlled shadow per unchanged revision",
        "repeat only after revision change/operator decision",
        "Post-result primary-metric/noise/tolerance selection refuses",
        "failed pilot/shadow keeps full route",
        "B1/B2 observations made before a durable B0 receipt",
        "historical and inadmissible for cutover",
        "former `candidate-memoized-v2` and `candidate-role-aware-v2` observations remain historical",
        "Neither a legacy candidate, its shadow, nor this implementation changes a default",
        "distinct observed and admitted transition",
    )
    defects.extend(
        f"D2 admission missing {fragment}"
        for fragment in d2_fragments
        if fragment not in collapsed
    )
    # The V3 contract is no longer folded in here. It moved off the mandatory
    # invocation path into `references/optimization-shadow-contract.md`, and its
    # pins moved with it: `OptimizationShadowContractTests` reads that file
    # directly rather than making every cycle-economics test pin it transitively.
    return defects


def measurement_barrier_defects(text: str) -> list[str]:
    body = " ".join(section_body(text, PROTECTED_ADMISSION_HEADING).split())
    return [
        f"protected measurement barrier omits {fragment}"
        for fragment in (
            "All implementation/evidence writers join in a terminal state before protected measurement begins",
            "After that writer barrier",
            "global gates that read one checkout's tree/index run serially on that same tree",
            "no same-tree global gate overlaps a writer or another global gate",
            "economy runner still cannot own their meaning or final verdict",
        )
        if fragment not in body
    ]


def direct_protected_admission_body(text: str) -> str:
    """Read only the direct-record subsection of protected admission."""

    lines = text.splitlines()
    try:
        start = lines.index(DIRECT_PROTECTED_ADMISSION_HEADING)
    except ValueError:
        return ""
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("## ") or lines[index].startswith("### ")
        ),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def documented_direct_schema_defect(block: str) -> str | None:
    """Bind the documented schema block to the producer's own field sets.

    The four scalar lines are matched verbatim; the two brace lines are parsed into key
    sets and compared against `tools.protected_runtime_record`, so a producer-side rename
    or addition reddens the document contract instead of leaving a stale sentence.
    """

    lines = tuple(block.splitlines())
    preamble = DIRECT_PROTECTED_ADMISSION_SCHEMA_PREAMBLE
    if (
        len(lines) != len(preamble) + len(DIRECT_PROTECTED_ADMISSION_SCHEMA_KEY_SETS)
        or lines[: len(preamble)] != preamble
    ):
        return "direct admission schema is not canonical"
    for line, (name, fields) in zip(
        lines[len(preamble) :], DIRECT_PROTECTED_ADMISSION_SCHEMA_KEY_SETS, strict=True
    ):
        match = DIRECT_SCHEMA_KEY_LINE_RE.fullmatch(line)
        if match is None or match.group("name") != name:
            return f"direct admission schema has no canonical {name} line"
        body = match.group("object")
        if body is None:
            body = match.group("rows")
        documented = frozenset(part.strip() for part in body.split(","))
        if documented != fields:
            missing = sorted(fields - documented)
            unexpected = sorted(documented - fields)
            return (
                f"documented {name} keys do not match the producer: "
                f"missing {missing}, unexpected {unexpected}"
            )
    return None


def direct_protected_admission_document_defects(
    runtime_text: str, verifier_text: str
) -> list[str]:
    """Keep the Markdown schema/template contract mutation-sensitive.

    This test-layer reader deliberately does not parse staged reports: the prospective
    report gate owns parsing their one canonical JSON fence. The record tests below
    exercise that parsed payload's semantics without introducing a runtime API/store.
    """

    body = direct_protected_admission_body(runtime_text)
    collapsed = " ".join(body.split())
    protected_admission = " ".join(
        section_body(runtime_text, PROTECTED_ADMISSION_HEADING).split()
    )
    defects: list[str] = []
    if GENERIC_MECHANICAL_ENVELOPE_REQUIREMENT not in protected_admission:
        defects.append(
            "protected admission no longer retains its complete mechanical envelope"
        )
    schema_blocks = [
        block
        for block in re.findall(r"^```text\n(.*?)^```", body, re.MULTILINE | re.DOTALL)
        if block.startswith("schema = direct-protected-admission-v1\n")
    ]
    if len(schema_blocks) != 1:
        defects.append("direct admission has no single Markdown schema")
    elif (
        schema_defect := documented_direct_schema_defect(schema_blocks[0])
    ) is not None:
        defects.append(schema_defect)
    defects.extend(
        f"direct admission omits {fragment}"
        for fragment in DIRECT_PROTECTED_REQUIRED_FRAGMENTS
        if fragment not in collapsed
    )

    templates = [
        block
        for block in re.findall(
            r"^```markdown\n(.*?)^```", verifier_text, re.MULTILINE | re.DOTALL
        )
        if block.startswith("# Implementation Verification Report\n")
    ]
    if len(templates) != 1:
        return [*defects, "impl-verify has no single verification-report template"]
    lines = templates[0].splitlines()
    delivery_rows = [
        index
        for index, line in enumerate(lines)
        if line.startswith("**Delivery round:**")
    ]
    if len(delivery_rows) != 1:
        defects.append("verification template has no single delivery-round row")
    elif (
        delivery_rows[0] + 1 >= len(lines)
        or lines[delivery_rows[0] + 1] != DIRECT_TEMPLATE_SOURCE
    ):
        defects.append("verification template lacks its standalone source row")
    if lines.count(DIRECT_TEMPLATE_SOURCE) != 1:
        defects.append("verification template source row is not unique")
    if lines.count(DIRECT_TEMPLATE_ADMISSION_SECTION) != 1:
        defects.append("verification template has no single direct-admission section")
    else:
        admission = " ".join(
            section_body(templates[0], DIRECT_TEMPLATE_ADMISSION_SECTION).split()
        )
        if DIRECT_TEMPLATE_ADMISSION_INSTRUCTION not in admission:
            defects.append(
                "verification template omits canonical direct-admission JSON"
            )
    return defects


def pre_admission_blocked_document_defects(
    runtime_text: str, verifier_text: str
) -> list[str]:
    """Pin the narrow blocked form without weakening the direct-record form."""
    runtime = " ".join(runtime_text.split())
    verifier = " ".join(verifier_text.split())
    defects = [
        f"runtime pre-admission disposition omits {fragment}"
        for fragment in PRE_ADMISSION_BLOCKED_RUNTIME_FRAGMENTS
        if " ".join(fragment.split()) not in runtime
    ]
    defects.extend(
        f"impl-verify pre-admission form omits {fragment}"
        for fragment in PRE_ADMISSION_BLOCKED_VERIFIER_FRAGMENTS
        if " ".join(fragment.split()) not in verifier
    )
    if runtime.count(PRE_ADMISSION_BLOCKED_MARKER) < 1:
        defects.append("runtime pre-admission disposition has no exact marker")
    return defects


def retained_impl_verify_contract_defects(text: str) -> list[str]:
    """Pin the pre-existing verifier obligations compacted around the new fields."""

    defects: list[str] = []
    for heading, fragments in RETAINED_IMPL_VERIFY_CONTRACTS:
        try:
            body = " ".join(section_body(text, heading).split())
        except ValueError:
            defects.append(f"impl-verify omits {heading}")
            continue
        defects.extend(
            f"{heading} omits {fragment}"
            for fragment in fragments
            if fragment not in body
        )
    return defects


def rfc3339_instant(value: object) -> datetime | None:
    """Return one timezone-aware RFC 3339 instant, otherwise no instant."""

    if not isinstance(value, str) or RFC3339_INSTANT.fullmatch(value) is None:
        return None
    try:
        parsed = datetime.fromisoformat(
            f"{value[:-1]}+00:00" if value.endswith("Z") else value
        )
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo is not None else None


def direct_protected_admission_record_defects(
    record: Mapping[str, object],
    *,
    admitted_head: str,
    full_envelope: Mapping[str, object],
    implementation_rung: Mapping[str, object],
) -> list[str]:
    """Exercise the documented record shape without creating a runtime parser or store.

    `implementation_rung` is intentionally received and never used as a fallback. The
    fixture models the report reader's crucial negative: implementation metadata cannot
    fill the fresh verifier's missing model or effort.
    """

    del implementation_rung
    defects: list[str] = []
    if set(record) != DIRECT_PROTECTED_RECORD_FIELDS:
        defects.append("direct record fields are not exact")
    if record.get("schema") != "direct-protected-admission-v1":
        defects.append("direct record schema is not canonical")

    verifier_model = record.get("verifier_resolved_model")
    verifier_effort = record.get("verifier_resolved_effort")
    if not isinstance(verifier_model, str) or not verifier_model:
        defects.append("verifier resolved model is missing")
    if not isinstance(verifier_effort, str) or not verifier_effort:
        defects.append("verifier resolved effort is missing")
    admission_started_at = rfc3339_instant(record.get("admission_started_at"))
    if admission_started_at is None:
        defects.append("admission start is not RFC 3339")

    receipt = record.get("direct_launch_receipt")
    owners: tuple[str, ...] | None = None
    expected_base: str | None = None
    if not isinstance(receipt, Mapping):
        defects.append("direct launch receipt is not structured")
    else:
        if set(receipt) != DIRECT_LAUNCH_RECEIPT_FIELDS:
            defects.append("launch receipt fields are not exact")
        accepted_model = receipt.get("accepted_model")
        accepted_effort = receipt.get("accepted_effort")
        if not isinstance(accepted_model, str) or not accepted_model:
            defects.append("launch receipt accepted model is missing")
        elif accepted_model != verifier_model:
            defects.append("launch receipt model differs from verifier model")
        if not isinstance(accepted_effort, str) or not accepted_effort:
            defects.append("launch receipt accepted effort is missing")
        elif accepted_effort != verifier_effort:
            defects.append("launch receipt effort differs from verifier effort")
        for record_field, envelope_field in DIRECT_VERIFIER_ENVELOPE_BINDINGS:
            envelope_value = full_envelope.get(envelope_field)
            if not isinstance(envelope_value, str) or not envelope_value:
                defects.append(f"current envelope {envelope_field} is missing")
            elif record.get(record_field) != envelope_value:
                defects.append(
                    f"{record_field} differs from current envelope {envelope_field}"
                )
        issued_at = receipt.get("issued_at")
        if rfc3339_instant(issued_at) is None:
            defects.append("direct launch receipt issued at is not RFC 3339")
        elif issued_at != record.get("admission_started_at"):
            defects.append(
                "direct launch receipt issued at differs from admission start"
            )
        for field in DIRECT_RECEIPT_ENVELOPE_BINDINGS:
            envelope_value = full_envelope.get(field)
            if not isinstance(envelope_value, str) or not envelope_value:
                defects.append(f"current envelope {field} is missing")
            elif receipt.get(field) != envelope_value:
                defects.append(
                    f"direct launch receipt {field} differs from current envelope"
                )
        candidate_base = receipt.get("expected_base")
        if (
            not isinstance(candidate_base, str)
            or LOWERCASE_FULL_HEAD.fullmatch(candidate_base) is None
        ):
            defects.append("launch receipt expected base is not a full lowercase HEAD")
        elif candidate_base != admitted_head:
            defects.append("admitted HEAD differs from launch receipt expected base")
        else:
            expected_base = candidate_base
        raw_owners = receipt.get("admitted_writer_owners")
        if not isinstance(raw_owners, (list, tuple)) or any(
            not isinstance(owner, str) or not owner for owner in raw_owners
        ):
            defects.append("launch receipt admitted writer owners are malformed")
        else:
            owners = tuple(raw_owners)
            if not owners:
                defects.append("launch receipt has no admitted writer owners")
            elif owners != tuple(sorted(set(owners))):
                defects.append("launch receipt writer owners are not sorted uniquely")

    raw_rows = record.get("admitted_writer_rows")
    if not isinstance(raw_rows, (list, tuple)):
        return [*defects, "admitted writer rows are not structured"]
    if not raw_rows:
        defects.append("direct record has no admitted writer rows")
    row_owners: list[str] = []
    for row in raw_rows:
        if not isinstance(row, Mapping):
            defects.append("admitted writer row is not structured")
            continue
        if set(row) != DIRECT_WRITER_ROW_FIELDS:
            defects.append("admitted writer row fields are not exact")
        owner = row.get("owner")
        if not isinstance(owner, str) or not owner:
            defects.append("admitted writer owner is missing")
        else:
            row_owners.append(owner)
        if row.get("terminal_state") not in {"complete", "blocked"}:
            defects.append("admitted writer is not terminal")
        final_head = row.get("final_head")
        if not isinstance(final_head, str) or final_head != expected_base:
            defects.append("writer final HEAD differs from expected/admitted HEAD")
        joined_at = rfc3339_instant(row.get("joined_at"))
        if joined_at is None:
            defects.append("writer join time is not RFC 3339")
        elif admission_started_at is not None and joined_at >= admission_started_at:
            defects.append("writer joins at or after admission start")
        if row.get("workspace_closeout") != "clean":
            defects.append("writer workspace closeout is not clean")

    if tuple(row_owners) != tuple(sorted(set(row_owners))):
        defects.append("writer rows are not sorted uniquely by owner")
    if owners is not None and tuple(row_owners) != owners:
        defects.append("writer rows do not equal admitted writer owners")
    if owners is not None and isinstance(receipt, Mapping):
        protected_owners = {
            value
            for value in (receipt.get("execution_owner"), receipt.get("verdict_owner"))
            if isinstance(value, str) and value
        }
        if protected_owners & set(owners):
            defects.append("writer owners overlap protected verifier identities")
    return defects


def top_level_runtime_pointer_defects(claude: str, agents: str) -> list[str]:
    defects: list[str] = []
    for name, text in (("CLAUDE.md", claude), ("AGENTS.md", agents)):
        if contains_vendor_model(text):
            defects.append(f"{name} duplicates a vendor/model routing table")
        defects.extend(
            f"{name} omits neutral pointer {pointer}"
            for pointer in (
                "references/runtime-execution.md",
                "references/review-lifecycle.md",
                "references/prototype-delivery-phase-machine.md",
            )
            if pointer not in text
        )
    if (
        "owned solely by" not in claude
        or "keeps no vendor or retry matrix" not in agents
    ):
        defects.append("top-level one-home boundary is missing")
    return defects


class TaskClassRoutingPolicyTests(unittest.TestCase):
    def reference(self) -> str:
        return RUNTIME_REFERENCE.read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_policy_names_each_task_class_exactly_once(self) -> None:
        self.assertEqual(task_class_policy_defects(self.reference()), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_research_and_drafting_resolves_advisory_on_both_runtimes(self) -> None:
        from tests.claude_model_fixture import write_cache
        from tests.test_launch_preconditions import model_catalogue_fixture
        from tools import launch_preconditions

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            claude_cache = write_cache(
                root / ".claude/cache/model-catalog/fixture.json"
            )
            codex_cache = root / "codex-catalogue.json"
            codex_cache.write_text(
                json.dumps(
                    {
                        "status": "ready",
                        "version": "codex-cli 0.157.1",
                        "catalogue": model_catalogue_fixture(),
                    }
                ),
                encoding="utf-8",
            )
            with patch("tools.claude_models.Path.home", return_value=root):
                for runtime, catalogue, expected in (
                    (
                        "claude-code",
                        claude_cache,
                        ("claude-sonnet-5-5", "high"),
                    ),
                    ("codex", codex_cache, ("gpt-6-luna", "max")),
                ):

                    def resolve(
                        task_class: str,
                        runtime: str = runtime,
                        catalogue: Path = catalogue,
                    ) -> dict[str, Any]:
                        out, err = io.StringIO(), io.StringIO()
                        with (
                            contextlib.redirect_stdout(out),
                            contextlib.redirect_stderr(err),
                        ):
                            status = launch_preconditions.main(
                                [
                                    "rung",
                                    "--task-class",
                                    task_class,
                                    "--runtime",
                                    runtime,
                                    "--selectors",
                                    "model,effort",
                                    "--catalogue",
                                    str(catalogue),
                                ]
                            )
                        self.assertEqual((status, err.getvalue()), (0, ""))
                        return json.loads(out.getvalue())

                    with self.subTest(runtime=runtime):
                        route = resolve("research and drafting")
                        self.assertEqual(
                            (
                                route["task_class"],
                                route["tier"],
                                route["profile"],
                                route["authority"],
                                route["resolved"]["model"],
                                route["resolved"]["effort"],
                            ),
                            (
                                "research and drafting",
                                "standard",
                                "default",
                                "advisory",
                                *expected,
                            ),
                        )
                        semantic = resolve("semantic review")
                        semantic_pair = (
                            ("claude-opus-5-5", "xhigh")
                            if runtime == "claude-code"
                            else ("gpt-6.1-sol", "ultra")
                        )
                        semantic_route = (
                            ("standard", "promoted")
                            if runtime == "claude-code"
                            else ("high", "default")
                        )
                        self.assertEqual(
                            (
                                semantic["tier"],
                                semantic["profile"],
                                semantic["authority"],
                                semantic["resolved"]["model"],
                                semantic["resolved"]["effort"],
                            ),
                            (*semantic_route, "final", *semantic_pair),
                        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_task_class_census_rejects_an_omitted_research_row(self) -> None:
        reference = self.reference()
        row = next(
            line
            for line in reference.splitlines()
            if line.startswith("| research and drafting |")
        )
        self.assertEqual(task_class_policy_defects(reference), [])
        self.assertIn(
            "task-class rows are not the exact ordered class set",
            task_class_policy_defects(reference.replace(row + "\n", "", 1)),
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_protected_work_starts_promoted_and_preserves_stronger_rungs(self) -> None:
        reference = self.reference()
        self.assertEqual(task_class_policy_defects(reference), [])
        body = section_body(reference, TASK_CLASS_POLICY_HEADING)
        _, rows = markdown_table(body, "Task class")
        cells = {row[0]: row[1] for row in rows}
        for task_class in (
            "planning",
            "semantic review",
            "synthesis/integration",
            "gates",
        ):
            with self.subTest(task_class=task_class):
                self.assertIn("`standard/promoted`", cells[task_class])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_coordination_and_evidence_cannot_become_protected_verdict_owners(
        self,
    ) -> None:
        reference = self.reference()
        for before, after in (
            ("`standard/default`, `advisory`", "`standard/default`, `final`"),
            ("`economy`, `evidence-only`", "`economy`, `final`"),
        ):
            with self.subTest(route=before):
                mutated = reference.replace(before, after, 1)
                self.assertNotEqual(mutated, reference)
                self.assertNotEqual(task_class_policy_defects(mutated), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_wall_clock_waits_do_not_change_the_reasoning_floor(self) -> None:
        reference = self.reference()
        mutated = reference.replace(
            "Duration/price never select a tier.",
            "Duration selects a cheaper tier.",
            1,
        )
        self.assertNotEqual(task_class_policy_defects(mutated), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_missing_capability_records_a_fallback_or_blocks(self) -> None:
        reference = self.reference()
        mutated = reference.replace(
            "never downgrade",
            "downgrade to economy",
            1,
        )
        self.assertNotEqual(task_class_policy_defects(mutated), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_semantic_inadequacy_escalates_to_a_fresh_stronger_reviewer(
        self,
    ) -> None:
        reference = self.reference()
        mutated = reference.replace("seeded-defect miss", "seeded-defect pass", 1)
        self.assertNotEqual(task_class_policy_defects(mutated), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_coordination_row_binds_a_delegated_child_not_the_main_session(
        self,
    ) -> None:
        # LCR-18: the row's `standard/default` minimum contradicted a coordinator that
        # may stay on the operator-selected model, which is a main session and no child.
        reference = self.reference()
        clause = "; binds a delegated coordination child, not the main session the operator chose"
        self.assertEqual(task_class_policy_defects(reference), [])
        self.assertEqual(reference.count(clause), 1)
        self.assertEqual(
            task_class_policy_defects(reference.replace(clause, "", 1)),
            ["coordination missing delegated coordination child"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject("prose-contract")
    def test_a_top_rung_seeded_defect_miss_stops_at_an_operator_gate(self) -> None:
        # LCR-11: Codex semantic review starts at Astra, the top rung, so "fresh
        # stronger review" had nowhere to escalate. The row and the skill that runs the
        # seeded-defect check both state the case, and the Claude path is unchanged.
        reference = self.reference()
        gate = ", or at the runtime's top rung an operator gate carrying the miss"
        self.assertEqual(task_class_policy_defects(reference), [])
        self.assertEqual(reference.count(gate), 1)
        self.assertEqual(
            task_class_policy_defects(reference.replace(gate, "", 1)),
            ["semantic review missing operator gate"],
        )
        redo = (ROOT / "redo-code-review" / "SKILL.md").read_text(encoding="utf-8")
        paragraph = " ".join(
            next(part for part in redo.split("\n\n") if "seeded defect" in part).split()
        )
        self.assertIn("one fresh stronger semantic review", paragraph)
        self.assertIn(
            "When no stronger rung exists, the miss stops at an operator gate "
            "carrying the recorded miss; never retry at the same rung or downgrade.",
            paragraph,
        )
        self.assertIn("report `BLOCKED`", paragraph)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_measurement_waits_for_writers_and_serializes_same_tree_global_gates(
        self,
    ) -> None:
        reference = self.reference()
        self.assertEqual(measurement_barrier_defects(reference), [])
        for old, new in (
            (
                "writers join in a terminal state before protected measurement begins",
                "writers may remain live during protected measurement",
            ),
            (
                "run serially on that\nsame tree",
                "may overlap on the same tree",
            ),
            (
                "no same-tree global gate overlaps a writer or another global gate",
                "same-tree global gates may overlap",
            ),
        ):
            with self.subTest(mutation=old):
                self.assertEqual(reference.count(old), 1)
                self.assertNotEqual(
                    measurement_barrier_defects(reference.replace(old, new, 1)),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_top_level_entrypoints_are_neutral_pointers_not_routing_tables(
        self,
    ) -> None:
        claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual(top_level_runtime_pointer_defects(claude, agents), [])
        missing = claude.replace("references/runtime-execution.md", "runtime adapter")
        self.assertNotEqual(top_level_runtime_pointer_defects(missing, agents), [])
        duplicated = agents + "\nstandard/default routes to Luna, then Sol.\n"
        self.assertNotEqual(top_level_runtime_pointer_defects(claude, duplicated), [])


JUDGMENT_ROUTING_PATH = ROOT / "references" / "judgment-routing.md"
#: Each obligation the handoff procedure binds, as the key terms one sentence keeps
#: together: a reworded sentence that keeps them passes, a deleted one is named.
JUDGMENT_ROUTING_OBLIGATIONS = (
    (
        "a coordinator's summary cannot replace or narrow the originals",
        ("summary", "cannot replace or narrow"),
    ),
    (
        "the owner's artifact and verdict return unchanged",
        ("artifact and verdict", "unchanged"),
    ),
    (
        "the main session owns a judgment action only at its resolved floor",
        (
            "main session",
            "observed model and effort",
            "resolved floor",
            "role-specific owner",
        ),
    ),
    (
        "a missing capability blocks without a cheaper substitute",
        ("missing capability blocks", "without a cheaper substitute"),
    ),
    (
        "an owner's operator-gate question is relayed verbatim to the operator",
        ("operator-gate question", "verbatim", "asks the operator"),
    ),
    (
        "the operator-selected main-session coordinator is exempt from the "
        "coordination row",
        ("operator-selected", "main-session coordinator", "exempt", "coordination"),
    ),
)
JUDGMENT_ROUTING_CITING_SKILLS = ("impl-guide", "start-impl", "review-cycle")
JUDGMENT_ROUTING_CITATIONS = (
    "## Independent judgment routing",
    "references/judgment-routing.md",
)


def judgment_sentences(text: str) -> list[str]:
    return re.split(r"(?<=[.!?])\s+", " ".join(text.split()))


def judgment_routing_defects(text: str, skills: Mapping[str, str]) -> list[str]:
    """Each judgment obligation or consumer citation the shipped text lost, by name."""

    sentences = [sentence.lower() for sentence in judgment_sentences(text)]
    defects = [
        f"judgment-routing.md omits: {name}"
        for name, terms in JUDGMENT_ROUTING_OBLIGATIONS
        if not any(all(term in sentence for term in terms) for sentence in sentences)
    ]
    for skill, body in skills.items():
        collapsed = " ".join(body.split())
        defects.extend(
            f"{skill}/SKILL.md omits the citation {citation!r}"
            for citation in JUDGMENT_ROUTING_CITATIONS
            if citation not in collapsed
        )
    return defects


@assertion_subject("prose-contract")
class JudgmentRoutingContractTests(unittest.TestCase):
    """LCR-15: replacing judgment-routing.md with a stub passed 555 tests.

    The handoff obligations and the three skills' citations of the judgment section are
    contract text, so the text is the subject and each loss is named.
    """

    def shipped(self) -> tuple[str, dict[str, str]]:
        return (
            JUDGMENT_ROUTING_PATH.read_text(encoding="utf-8"),
            {
                skill: (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                for skill in JUDGMENT_ROUTING_CITING_SKILLS
            },
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_shipped_obligations_and_citations_are_all_present(self) -> None:
        self.assertEqual(judgment_routing_defects(*self.shipped()), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_stub_in_place_of_the_procedure_names_every_obligation(self) -> None:
        _, skills = self.shipped()
        stub = "# Coordination and judgment owners\n\nRead when coordinating a cycle.\n"
        self.assertEqual(
            judgment_routing_defects(stub, skills),
            [
                f"judgment-routing.md omits: {name}"
                for name, _ in JUDGMENT_ROUTING_OBLIGATIONS
            ],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_deleting_one_obligation_names_that_obligation_alone(self) -> None:
        text, skills = self.shipped()
        sentences = judgment_sentences(text)
        for name, terms in JUDGMENT_ROUTING_OBLIGATIONS:
            with self.subTest(obligation=name):
                kept = [
                    sentence
                    for sentence in sentences
                    if not all(term in sentence.lower() for term in terms)
                ]
                self.assertLess(len(kept), len(sentences))
                self.assertEqual(
                    judgment_routing_defects(" ".join(kept), skills),
                    [f"judgment-routing.md omits: {name}"],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_reworded_obligation_that_keeps_its_terms_passes(self) -> None:
        text, skills = self.shipped()
        sentence = (
            "Return its artifact and verdict unchanged; semantic amendments return to "
            "that owner."
        )
        flat = " ".join(text.split())
        self.assertEqual(flat.count(sentence), 1)
        reworded = (
            "The artifact and verdict come back unchanged, and a semantic amendment "
            "goes to that owner."
        )
        self.assertEqual(
            judgment_routing_defects(flat.replace(sentence, reworded), skills), []
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_skill_that_stops_citing_the_judgment_section_is_named(self) -> None:
        text, skills = self.shipped()
        for skill in JUDGMENT_ROUTING_CITING_SKILLS:
            for citation in JUDGMENT_ROUTING_CITATIONS:
                with self.subTest(skill=skill, citation=citation):
                    mutated = dict(skills)
                    mutated[skill] = " ".join(skills[skill].split()).replace(
                        citation, ""
                    )
                    self.assertEqual(
                        judgment_routing_defects(text, mutated),
                        [f"{skill}/SKILL.md omits the citation {citation!r}"],
                    )


class DirectProtectedAdmissionRecordTests(unittest.TestCase):
    """A direct verifier needs its own receipt, not implementation-shaped prose."""

    HEAD = "a" * 40

    def writer_rows(self) -> tuple[dict[str, str], ...]:
        return (
            {
                "owner": "writer-a",
                "terminal_state": "complete",
                "final_head": self.HEAD,
                "joined_at": "2026-08-23T09:59:58Z",
                "workspace_closeout": "clean",
            },
            {
                "owner": "writer-b",
                "terminal_state": "blocked",
                "final_head": self.HEAD,
                "joined_at": "2026-08-23T09:59:59Z",
                "workspace_closeout": "clean",
            },
        )

    def record(self) -> dict[str, object]:
        return {
            "schema": "direct-protected-admission-v1",
            "verifier_resolved_model": "accepted-verifier-model",
            "verifier_resolved_effort": "accepted-verifier-effort",
            "admission_started_at": "2026-08-23T10:00:00Z",
            "direct_launch_receipt": {
                "accepted_model": "accepted-verifier-model",
                "accepted_effort": "accepted-verifier-effort",
                "expected_base": self.HEAD,
                "admitted_writer_owners": ("writer-a", "writer-b"),
                "no_history_run_id": "fresh-no-history-run",
                "execution_owner": "execution:fresh-verifier",
                "verdict_owner": "verdict:fresh-verifier",
                "issued_at": "2026-08-23T10:00:00Z",
            },
            "admitted_writer_rows": self.writer_rows(),
        }

    @staticmethod
    def full_envelope() -> dict[str, str]:
        return {
            "resolved_model": "accepted-verifier-model",
            "resolved_effort": "accepted-verifier-effort",
            "expected_base": "a" * 40,
            "no_history_run_id": "fresh-no-history-run",
            "execution_owner": "execution:fresh-verifier",
            "verdict_owner": "verdict:fresh-verifier",
        }

    @staticmethod
    def implementation_rung() -> dict[str, str]:
        # Deliberately identical values: origin, not a spelling mismatch, makes this
        # insufficient verifier evidence.
        return {
            "model": "accepted-verifier-model",
            "effort": "accepted-verifier-effort",
        }

    def record_defects(
        self,
        record: Mapping[str, object],
        *,
        full_envelope: Mapping[str, object] | None = None,
    ) -> list[str]:
        return direct_protected_admission_record_defects(
            record,
            admitted_head=self.HEAD,
            full_envelope=self.full_envelope()
            if full_envelope is None
            else full_envelope,
            implementation_rung=self.implementation_rung(),
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_documented_direct_record_and_verifier_template_are_complete(self) -> None:
        self.assertEqual(
            direct_protected_admission_document_defects(
                RUNTIME_REFERENCE.read_text(encoding="utf-8"),
                VERIFIER_SKILL.read_text(encoding="utf-8"),
            ),
            [],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_documented_schema_names_the_key_the_producer_added(self) -> None:
        """A producer key the document never gained is named, not merely counted."""
        block = "\n".join(
            (
                *DIRECT_PROTECTED_ADMISSION_SCHEMA_PREAMBLE,
                "direct_launch_receipt = {"
                + ", ".join(sorted(DIRECT_LAUNCH_RECEIPT_FIELDS))
                + "}",
                "admitted_writer_rows = [{"
                + ", ".join(sorted(DIRECT_WRITER_ROW_FIELDS))
                + "}, ...]",
            )
        )
        self.assertIsNone(documented_direct_schema_defect(block))
        with mock.patch.object(
            sys.modules[__name__],
            "DIRECT_PROTECTED_ADMISSION_SCHEMA_KEY_SETS",
            (
                (
                    "direct_launch_receipt",
                    DIRECT_LAUNCH_RECEIPT_FIELDS | {"issued_by"},
                ),
                ("admitted_writer_rows", DIRECT_WRITER_ROW_FIELDS),
            ),
        ):
            defect = documented_direct_schema_defect(block)
        self.assertIsNotNone(defect)
        assert defect is not None
        self.assertIn("issued_by", defect)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_pre_admission_block_is_narrow_and_mutually_exclusive(self) -> None:
        reference = RUNTIME_REFERENCE.read_text(encoding="utf-8")
        verifier = VERIFIER_SKILL.read_text(encoding="utf-8")
        self.assertEqual(
            pre_admission_blocked_document_defects(reference, verifier), []
        )
        for target, fragment in (
            *(("runtime", item) for item in PRE_ADMISSION_BLOCKED_RUNTIME_FRAGMENTS),
            *(("verifier", item) for item in PRE_ADMISSION_BLOCKED_VERIFIER_FRAGMENTS),
        ):
            with self.subTest(target=target, removed=fragment):
                if target == "runtime":
                    mutated_reference = replace_one_normalized_phrase(
                        reference, fragment, "removed"
                    )
                    mutated_verifier = verifier
                else:
                    mutated_reference = reference
                    mutated_verifier = replace_one_normalized_phrase(
                        verifier, fragment, "removed"
                    )
                self.assertNotEqual(
                    pre_admission_blocked_document_defects(
                        mutated_reference, mutated_verifier
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_compaction_retains_the_prior_verifier_obligations(self) -> None:
        verifier = VERIFIER_SKILL.read_text(encoding="utf-8")
        self.assertEqual(retained_impl_verify_contract_defects(verifier), [])
        for heading, fragments in RETAINED_IMPL_VERIFY_CONTRACTS:
            for fragment in fragments:
                with self.subTest(heading=heading, removed=fragment):
                    self.assertNotEqual(
                        retained_impl_verify_contract_defects(
                            replace_one_normalized_phrase(
                                verifier, fragment, "removed verifier obligation"
                            )
                        ),
                        [],
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_static_contract_rejects_missing_receipt_fields_or_resealed_r2(
        self,
    ) -> None:
        reference = RUNTIME_REFERENCE.read_text(encoding="utf-8")
        verifier = VERIFIER_SKILL.read_text(encoding="utf-8")
        mutations = (
            (
                "canonical direct schema",
                "runtime",
                "schema = direct-protected-admission-v1",
                "schema = implementation-admission-v1",
            ),
            (
                "distinct direct receipt schema",
                "runtime",
                "direct_launch_receipt = {accepted_effort, accepted_model, admitted_writer_owners, execution_owner, expected_base, issued_at, no_history_run_id, verdict_owner}",
                "mechanical_launch_envelope = {accepted_model}",
            ),
            (
                "code-owned receipt",
                "runtime",
                "verbatim code-owned receipt",
                "free-form report prose",
            ),
            (
                "accepted selectors",
                "runtime",
                "fresh verifier with explicit model and effort selectors accepted by that launch call",
                "fresh verifier with an unobserved configuration",
            ),
            (
                "join timing",
                "runtime",
                "strictly before",
                "at any time",
            ),
            (
                "canonical commit heads",
                "runtime",
                "full lowercase 40-character commit SHAs",
                "arbitrary commit identifiers",
            ),
            (
                "R2 immutable prior evidence",
                "runtime",
                "never copies, re-seals",
                "may copy and re-seal",
            ),
            (
                "complete mechanical envelope",
                "runtime-normalized",
                GENERIC_MECHANICAL_ENVELOPE_REQUIREMENT,
                "The old envelope is optional.",
            ),
            (
                "current envelope receipt binding",
                "runtime-normalized",
                "The existing `Protected admission` line carries exactly one parseable, backticked value for each of `resolved_model`, `resolved_effort`, `expected_base`, `no_history_run_id`, `execution_owner`, and `verdict_owner`. Those six values exactly equal the direct record/current complete envelope; its code-owned RFC 3339 `issued_at` exactly equals `admission_started_at`.",
                "Receipt values may be copied from an earlier envelope.",
            ),
            (
                "standalone source",
                "template",
                DIRECT_TEMPLATE_SOURCE,
                "**Source:** `{guide}`",
            ),
            (
                "canonical template section",
                "template",
                DIRECT_TEMPLATE_ADMISSION_BLOCK,
                "## Admission notes\n\nEmit exactly one canonical lower-case `json` fence with `schema`",
            ),
            (
                "canonical JSON fence instruction",
                "template",
                DIRECT_TEMPLATE_JSON_FENCE_REQUIREMENT,
                "Emit a free-text admission summary",
            ),
        )
        for name, target, old, new in mutations:
            with self.subTest(mutation=name):
                if target == "runtime":
                    self.assertEqual(reference.count(old), 1)
                    mutated_reference = reference.replace(old, new, 1)
                    mutated_verifier = verifier
                elif target == "runtime-normalized":
                    mutated_reference = replace_one_normalized_phrase(
                        reference, old, new
                    )
                    mutated_verifier = verifier
                else:
                    self.assertEqual(verifier.count(old), 1)
                    mutated_reference = reference
                    mutated_verifier = verifier.replace(old, new, 1)
                self.assertNotEqual(
                    direct_protected_admission_document_defects(
                        mutated_reference, mutated_verifier
                    ),
                    [],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_complete_direct_record_passes(self) -> None:
        self.assertEqual(self.record_defects(self.record()), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_implementation_values_cannot_mask_missing_verifier_coordinates(
        self,
    ) -> None:
        for field, expected in (
            ("verifier_resolved_model", "verifier resolved model is missing"),
            ("verifier_resolved_effort", "verifier resolved effort is missing"),
        ):
            with self.subTest(field=field):
                record = self.record()
                record[field] = ""
                defects = self.record_defects(record)
                self.assertIn(expected, defects)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_missing_late_duplicate_or_shared_writer_evidence_refuses(self) -> None:
        first, second = self.writer_rows()
        free_text_receipt = self.record()
        free_text_receipt["direct_launch_receipt"] = "claimed launch"
        missing_writer = self.record()
        missing_writer["admitted_writer_rows"] = (first,)
        late_writer = self.record()
        late_writer["admitted_writer_rows"] = (
            first,
            {**second, "joined_at": "2026-08-23T10:00:01Z"},
        )
        duplicate_writer = self.record()
        duplicate_writer["admitted_writer_rows"] = (first, second, dict(first))
        shared_writer = self.record()
        shared_writer["admitted_writer_rows"] = (
            first,
            {**second, "owner": "writer-a"},
        )
        empty_writers = self.record()
        empty_receipt = empty_writers["direct_launch_receipt"]
        assert isinstance(empty_receipt, dict)
        empty_receipt["admitted_writer_owners"] = ()
        empty_writers["admitted_writer_rows"] = ()
        verifier_as_writer = self.record()
        verifier_receipt = verifier_as_writer["direct_launch_receipt"]
        assert isinstance(verifier_receipt, dict)
        verifier_receipt["admitted_writer_owners"] = (
            "execution:fresh-verifier",
            "writer-b",
        )
        verifier_as_writer["admitted_writer_rows"] = (
            {**first, "owner": "execution:fresh-verifier"},
            second,
        )
        mutations = (
            (
                "free-text receipt",
                free_text_receipt,
                "direct launch receipt is not structured",
            ),
            (
                "missing writer",
                missing_writer,
                "writer rows do not equal admitted writer owners",
            ),
            ("late writer", late_writer, "writer joins at or after admission start"),
            (
                "duplicate writer",
                duplicate_writer,
                "writer rows are not sorted uniquely by owner",
            ),
            (
                "shared writer evidence",
                shared_writer,
                "writer rows do not equal admitted writer owners",
            ),
            (
                "empty writer evidence",
                empty_writers,
                "launch receipt has no admitted writer owners",
            ),
            (
                "verifier used as writer",
                verifier_as_writer,
                "writer owners overlap protected verifier identities",
            ),
        )
        for name, record, expected in mutations:
            with self.subTest(mutation=name):
                self.assertIn(expected, self.record_defects(record))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_direct_receipt_binds_current_envelope_and_admission_start(self) -> None:
        receipt = self.record()["direct_launch_receipt"]
        self.assertIsInstance(receipt, dict)
        assert isinstance(receipt, dict)
        mutations = (
            (
                "issued-at",
                {**receipt, "issued_at": "2026-08-23T10:00:01Z"},
                self.full_envelope(),
                "direct launch receipt issued at differs from admission start",
            ),
            (
                "no-history run",
                {**receipt, "no_history_run_id": "replayed-run"},
                self.full_envelope(),
                "direct launch receipt no_history_run_id differs from current envelope",
            ),
            (
                "execution owner",
                {**receipt, "execution_owner": "execution:prior-verifier"},
                self.full_envelope(),
                "direct launch receipt execution_owner differs from current envelope",
            ),
            (
                "verdict owner",
                {**receipt, "verdict_owner": "verdict:prior-verifier"},
                self.full_envelope(),
                "direct launch receipt verdict_owner differs from current envelope",
            ),
            (
                "expected base",
                {**receipt, "expected_base": "b" * 40},
                self.full_envelope(),
                "admitted HEAD differs from launch receipt expected base",
            ),
        )
        for name, mutated_receipt, envelope, expected in mutations:
            with self.subTest(mutation=name):
                record = self.record()
                record["direct_launch_receipt"] = mutated_receipt
                self.assertIn(
                    expected, self.record_defects(record, full_envelope=envelope)
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_verifier_coordinates_must_match_the_current_envelope(self) -> None:
        for field, value, expected in (
            (
                "resolved_model",
                "unavailable",
                "verifier_resolved_model differs from current envelope resolved_model",
            ),
            (
                "resolved_effort",
                "low",
                "verifier_resolved_effort differs from current envelope resolved_effort",
            ),
        ):
            with self.subTest(field=field):
                envelope = self.full_envelope()
                envelope[field] = value
                self.assertIn(
                    expected, self.record_defects(self.record(), full_envelope=envelope)
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_writer_final_head_must_equal_the_admitted_base(self) -> None:
        first, second = self.writer_rows()
        record = self.record()
        record["admitted_writer_rows"] = (
            first,
            {**second, "final_head": "b" * 40},
        )
        self.assertIn(
            "writer final HEAD differs from expected/admitted HEAD",
            self.record_defects(record),
        )


DELEGATION_BASELINE_HEADING_PREFIX = "### Delegation cost baseline"
DELEGATION_BASELINE_DATE = re.compile(
    r"^### Delegation cost baseline "
    r"\((?:recorded|measured|none recorded as of) \d{4}-\d{2}-\d{2}\)$",
    re.MULTILINE,
)
# IMPL-20 / IV-10. A block that formats eight absences as a table certifies nothing
# while looking like a record, and `outcome-review` reads the certifying test as the
# observable. Either the cells carry data or the block says in one sentence that no
# baseline exists; there is no third shape.
DELEGATION_BASELINE_NO_RECORD = "No delegation cost baseline exists"
DELEGATION_BASELINE_HEADER = [
    "Cost dimension",
    "In-session executor",
    "Delegated executor",
]
# Neither a reading nor the literal `unavailable`: these are a blank somebody left
# behind. `unavailable` is refused separately and by its own name, because a data cell
# in a baseline carries data.
DELEGATION_BASELINE_PLACEHOLDERS = (
    "",
    "-",
    "\u2014",
    "n/a",
    "na",
    "tbd",
    "?",
    "unknown",
    "none",
    "pending",
)
DELEGATION_BASELINE_ESTIMATES = (
    "~",
    "approx",
    "estimate",
    "roughly",
    "about ",
    "circa",
)
# The block records; it never ranks. A comparative word here would be the verdict the
# card forbids, written before any second reading exists to support it.
DELEGATION_BASELINE_COMPARATIVES = (
    "cheaper",
    "costlier",
    "faster",
    "slower",
    "saving",
    "savings",
    "advantage",
    "outperform",
    "beats",
    "more expensive",
    "less expensive",
    "better",
    "worse",
)


def delegation_scope_defects(text: str) -> list[str]:
    """IMPL-84 / OP-04: the delegated tier set is a scope, not a hard-coded ceiling."""

    axis = " ".join(section_body(text, EXECUTOR_AXIS_HEADING).split())
    step_two = " ".join(section_body(text, STEP_TWO_HEADING).split())
    defects: list[str] = []
    if DELEGATION_SCOPE_CLAUSE not in axis:
        defects.append("the axis names no delegation scope")
    defects.extend(
        f"scope clause missing {fragment}"
        for fragment in DELEGATION_SCOPE_FRAGMENTS
        if fragment not in axis
    )
    for label, fragment in (
        ("orthogonality sentence", DELEGATION_ORTHOGONALITY),
        ("tier-move prohibition", DELEGATION_NO_TIER_MOVE),
        ("retained economy floor", DELEGATION_RETAINED_ECONOMY_FLOOR),
    ):
        if fragment not in axis:
            defects.append(f"scope clause missing the {label}")
    if IMPL_14_CEILING_WORDING in axis:
        defects.append("the axis still carries the hard-coded tier ceiling")
    for label, fragment in (
        ("resolution", DELEGATED_WAVE_RESOLUTION),
        ("max() exclusion", DELEGATED_WAVE_NOT_MAX),
        ("scope branches", DELEGATED_WAVE_SCOPES),
        ("demotion prohibition", DELEGATED_WAVE_NO_DEMOTION),
        ("promotion prohibition", DELEGATED_WAVE_NO_PROMOTION),
        ("inert condition", DELEGATED_WAVE_INERT),
    ):
        if fragment not in step_two:
            defects.append(f"delegated-wave rule missing the {label}")
    if STEP_TWO_OPT_IN_PIN not in step_two:
        defects.append("Step 2's per-turn opt-in bullet is reworded or gone")
    return defects


def delegation_baseline_defects(text: str) -> list[str]:
    """IMPL-17 / OP-05: the delegation cost baseline exists and is well-formed."""

    lines = section_body(text, CYCLE_ECONOMICS_HEADING).splitlines()
    start = next(
        (
            index
            for index, line in enumerate(lines)
            if line.startswith(DELEGATION_BASELINE_HEADING_PREFIX)
        ),
        None,
    )
    if start is None:
        return ["the delegation cost baseline block is missing"]
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("### ")
        ),
        len(lines),
    )
    block = "\n".join(lines[start:end])
    defects: list[str] = []
    if not DELEGATION_BASELINE_DATE.search(block):
        defects.append("the baseline block carries no recording date")
    header, rows = markdown_table(block, "Cost dimension")
    if not header:
        # IMPL-20 / IV-10: the honest shape when the A/B has not been authorized. It is
        # admitted, and it is not a baseline — nothing downstream may read it as one.
        if DELEGATION_BASELINE_NO_RECORD not in " ".join(block.split()):
            defects.append(
                "the block carries neither a baseline table nor the statement that no "
                "baseline exists"
            )
        return defects + delegation_baseline_comparatives(block)
    if header != DELEGATION_BASELINE_HEADER:
        defects.append("the baseline table does not name the two executor sides")
    dimensions = tuple(row[0] for row in rows if len(row) == 3)
    if dimensions != COST_DIMENSIONS:
        defects.append(
            f"the baseline is not the four-dimension vector: {list(dimensions)}"
        )
    enumerates_launch = re.search(r"\b[1-9]\d* launch", block) is not None
    for row in rows:
        if len(row) != 3:
            defects.append(f"a baseline row does not carry both sides: {row}")
            continue
        dimension, *sides = row
        for side, cell in zip(DELEGATION_BASELINE_HEADER[1:], sides, strict=True):
            bare = cell.strip("`$ ").casefold()
            if bare == "unavailable":
                defects.append(
                    f"{dimension} on the {side} is `unavailable`: a baseline cell "
                    "carries data, and a table of absences is not a baseline"
                )
                continue
            if bare in DELEGATION_BASELINE_PLACEHOLDERS:
                defects.append(
                    f"{dimension} on the {side} is neither a reading nor `unavailable`"
                )
                continue
            if any(mark in cell.casefold() for mark in DELEGATION_BASELINE_ESTIMATES):
                defects.append(f"{dimension} on the {side} is an estimate")
                continue
            if not any(character.isdigit() for character in cell):
                defects.append(f"{dimension} on the {side} carries no runtime reading")
                continue
            if dimension == "money" and re.fullmatch(r"0(?:\.0+)?", bare):
                defects.append(f"money on the {side} is a typed zero, not a spend")
            if dimension == "coordination" and bare == "0" and enumerates_launch:
                defects.append(
                    f"coordination on the {side} is a typed zero while the block "
                    "enumerates a launch"
                )
    commits = set(LOWERCASE_FULL_HEAD.findall(block))
    if len(commits) != 1:
        defects.append(
            f"the two sides do not name one identical base commit: {sorted(commits)}"
        )
    return defects + delegation_baseline_comparatives(block)


def delegation_baseline_comparatives(block: str) -> list[str]:
    """Every sentence in the block that ranks one executor against the other."""

    defects: list[str] = []
    for sentence in re.split(r"(?<=[.;])\s+", " ".join(block.split())):
        lowered = sentence.casefold()
        if any(word in lowered for word in DELEGATION_BASELINE_COMPARATIVES):
            defects.append(f"comparative claim in the baseline block: {sentence}")
    return defects


DELEGATION_BASELINE_FIXTURE_ROWS = (
    "| tokens | 412,088 in / 18,904 out | 388,201 in / 21,447 out |\n"
    "| money | $6.41 | $5.88 |\n"
    "| wall clock | 47 min | 61 min |\n"
    "| coordination | 1 launch, 2 handoffs | 3 launches, 2 handoffs |\n"
)


def delegation_baseline_fixture(rows: str = DELEGATION_BASELINE_FIXTURE_ROWS) -> str:
    """A minimal document carrying one delegation cost baseline table.

    The reference itself records no baseline, so every table-shape assertion needs a
    record to mutate.  Building one here keeps those assertions alive without
    reintroducing a table of nothing into the shipped contract.
    """

    return (
        f"{CYCLE_ECONOMICS_HEADING}\n\n"
        "### Delegation cost baseline (measured 2026-09-02)\n\n"
        "- Base commit both sides start from: "
        "`a1638b6d9903e98b638a06666dad3cb2ece33f5f`.\n"
        "- Workspace mode: isolated workspace, one detached worktree per side.\n\n"
        "| Cost dimension | In-session executor | Delegated executor |\n"
        "|---|---|---|\n"
        f"{rows}"
        "\nThis block records no comparison and no verdict.\n\n"
        "## Protected independent admission\n"
    )


GENERATED_ROUND_INPUTS_HEADING = "### Generated round inputs"


def generated_round_inputs_body(text: str) -> str:
    """Read only the `### Generated round inputs` section.

    IMPL-10: the dirty repair of round 10's `IMPL-3` landed `--cards` on `declare`,
    `collect` and `tier_honouring report` as an integration-writer repair
    (`047dc95`) because neither this contract nor `start-impl/SKILL.md` described the
    subset form; the next repair would have rediscovered it by refusal.
    """

    lines = text.splitlines()
    try:
        start = lines.index(GENERATED_ROUND_INPUTS_HEADING)
    except ValueError:
        return ""
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("## ") or lines[index].startswith("### ")
        ),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def repair_card_subset_defects(body: str) -> list[str]:
    """The repair `--cards` form must sit beside the wave form, named exactly."""

    flat = " ".join(body.split())
    required = (
        "A dirty repair's declaration, collection and tier-honouring report take "
        "`--cards IMPL-a,IMPL-b` beside the wave form, naming the exact card ids its "
        "admission used",
        "`declare`, `collect` and `tier_honouring report` each refuse a call set "
        "that covers neither the whole wave nor that exact subset",
    )
    return [
        f"repair card-subset paragraph omits: {fragment}"
        for fragment in required
        if fragment not in flat
    ]


# New launches cite the one canonical-model owner and retain its evidence.
PROTECTED_MODEL_LAUNCH_SENTENCE = "Resolve via the advisory calibration below; retain its `model_evidence` on the selected call."
PROTECTED_MODEL_LAUNCH_DEFECT = (
    "protected launch omits its canonical resolution/evidence citation"
)


def protected_model_launch_defects(reference: str) -> list[str]:
    body = " ".join(direct_protected_admission_body(reference).split())
    if body.count(PROTECTED_MODEL_LAUNCH_SENTENCE) == 1:
        return []
    return [PROTECTED_MODEL_LAUNCH_DEFECT]


# OP-05: every documented new-admission producer invocation names `--launch-context`
# with the launch context it takes. A paragraph counts once when it names the producer
# with `--state`, `--dispatch-calls` or `--native`; `--preflight` and `--validate`
# owe no flag. Sections are cut at heading text exactly as OP-05's reading cuts them,
# so a renamed heading raises rather than reading as an empty section.
LAUNCH_CONTEXT_PRODUCER_SECTIONS = (
    ("references/runtime-execution.md", "### Code-owned capability preflight"),
    ("references/runtime-execution.md", "### Protected dispatch payload"),
    ("references/runtime-execution.md", "### Direct protected-admission record"),
    ("impl-verify/SKILL.md", "## FRESH SESSION REQUIREMENT"),
)
PRODUCER_INVOCATION = re.compile(r"--(?:state|dispatch-calls|native)\b")
LAUNCH_CONTEXT_ARGUMENT = re.compile(r"--launch-context\s+<[^<>`]+>")


def launch_context_producer_defects(texts: Mapping[str, str]) -> list[str]:
    """Name each section holding a producer invocation without its launch context."""

    defects: list[str] = []
    counted = 0
    for path, heading in LAUNCH_CONTEXT_PRODUCER_SECTIONS:
        section = texts[path].split(f"\n{heading}\n", 1)[1]
        for paragraph in re.split(r"\n#{2,3} ", section, maxsplit=1)[0].split("\n\n"):
            if "protected_runtime_record.py" not in paragraph:
                continue
            if PRODUCER_INVOCATION.search(paragraph) is None:
                continue
            counted += 1
            if LAUNCH_CONTEXT_ARGUMENT.search(paragraph) is None:
                defects.append(
                    f"{path} {heading} names a producer invocation without "
                    "--launch-context"
                )
    if counted < 2:
        defects.append(f"the named sections carry {counted} producer invocations")
    return defects


class ProtectedLaunchDocumentationTests(unittest.TestCase):
    """OP-03 and OP-05: the protected Claude selector and the producer's context."""

    def shipped(self) -> dict[str, str]:
        return {
            path: (ROOT / path).read_text(encoding="utf-8")
            for path in sorted({path for path, _ in LAUNCH_CONTEXT_PRODUCER_SECTIONS})
        }

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_protected_launch_cites_canonical_resolution_and_retains_evidence(
        self,
    ) -> None:
        reference = RUNTIME_REFERENCE.read_text(encoding="utf-8")
        self.assertEqual(protected_model_launch_defects(reference), [])
        self.assertEqual(
            protected_model_launch_defects(
                replace_one_normalized_phrase(
                    reference, PROTECTED_MODEL_LAUNCH_SENTENCE, ""
                )
            ),
            [PROTECTED_MODEL_LAUNCH_DEFECT],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_every_documented_producer_invocation_names_its_launch_context(
        self,
    ) -> None:
        shipped = self.shipped()
        self.assertEqual(launch_context_producer_defects(shipped), [])
        for path, heading in (
            ("impl-verify/SKILL.md", "## FRESH SESSION REQUIREMENT"),
            ("references/runtime-execution.md", "### Protected dispatch payload"),
        ):
            with self.subTest(section=heading):
                flagless = LAUNCH_CONTEXT_ARGUMENT.sub("", shipped[path])
                self.assertEqual(
                    launch_context_producer_defects({**shipped, path: flagless}),
                    [
                        f"{path} {heading} names a producer invocation without "
                        "--launch-context"
                    ],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_reader_counts_producer_paragraphs_not_forms_or_mentions(
        self,
    ) -> None:
        producer = "`<resolved-toolkit>/tools/protected_runtime_record.py"
        context = " --launch-context <launch-context.json>"

        def texts(dispatch: str, fresh: str) -> dict[str, str]:
            return {
                "references/runtime-execution.md": (
                    "\n### Code-owned capability preflight\n\n"
                    f"{producer} --preflight <inventory.json>`\n\n"
                    f"### Protected dispatch payload\n\n{dispatch}\n\n"
                    "### Direct protected-admission record\n\n"
                    f"{producer} --validate <record>` re-reads it.\n\n## Next\n"
                ),
                "impl-verify/SKILL.md": (
                    f"\n## FRESH SESSION REQUIREMENT\n\n{fresh}\n\n## Next\n"
                ),
            }

        two_forms = (
            f"{producer} --dispatch-calls <calls.json>{context}` or "
            f"{producer} --state <state.json> --native <record>{context}`"
        )
        named = f"{producer} --state <state.json>{context}`"
        self.assertEqual(launch_context_producer_defects(texts(two_forms, named)), [])
        twice = f"{named}, again{context}."
        self.assertEqual(launch_context_producer_defects(texts(named, twice)), [])
        # The source's negative control: the flag named only outside the sections.
        bare = f"{producer} --state <state.json>`"
        outside = texts(bare, bare)
        outside["impl-verify/SKILL.md"] += f"\n## MUTATION-PROBE WORKSPACE\n\n{named}\n"
        self.assertEqual(
            launch_context_producer_defects(outside),
            [
                "references/runtime-execution.md ### Protected dispatch payload names "
                "a producer invocation without --launch-context",
                "impl-verify/SKILL.md ## FRESH SESSION REQUIREMENT names a producer "
                "invocation without --launch-context",
            ],
        )
        self.assertEqual(
            launch_context_producer_defects(texts("prose only", "prose only")),
            ["the named sections carry 0 producer invocations"],
        )


class RepairCardSubsetDeclarationTests(unittest.TestCase):
    """IMPL-10: the contract describes the repair's `--cards` form beside the wave form."""

    def reference(self) -> str:
        return RUNTIME_REFERENCE.read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_generated_round_inputs_names_the_repair_subset_form(self) -> None:
        body = generated_round_inputs_body(self.reference())
        self.assertTrue(body, "### Generated round inputs section not found")
        self.assertEqual(repair_card_subset_defects(body), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_dropping_the_repair_subset_paragraph_reddens(self) -> None:
        text = self.reference()
        body = generated_round_inputs_body(text)
        self.assertEqual(repair_card_subset_defects(body), [])
        marker = "Collection also emits `writers`, the exact receipt-backed projection consumed by admission.\n\n"
        self.assertIn(marker, text, "mutation subject disappeared")
        paragraph_end = text.index("\n\n**Wave close.**")
        paragraph_start = text.index(marker) + len(marker)
        mutated = text[:paragraph_start] + text[paragraph_end + 2 :]
        mutated_body = generated_round_inputs_body(mutated)
        self.assertTrue(
            repair_card_subset_defects(mutated_body),
            "dropping the repair-subset paragraph left the contract green",
        )


def sibling_closed_repair_defects(body: str) -> list[str]:
    """IMPL-13 (OP-18): the cross-wave repair form and its sibling-closed card.

    `admitted_state` pinned exactly one `--collected` while `generate_round` selected
    agents by wave before the `--cards` filter, so a repair spanning waves — like the
    round-12 repair's own `IMPL-60`/`IMPL-62`, closed by a sibling agent's bytes with
    no writer of their own — could be implemented and gated green and never verified:
    the fresh verifier returned `PRE-ADMISSION BLOCKED` for want of `admitted_writer_rows`.
    """

    flat = " ".join(body.split())
    required = (
        "A subset spanning more than one wave collects once per wave, each "
        "against that wave's own producing head — the cross-wave form",
        "a card whose sibling's bytes close it without its own writer takes "
        "`collect`'s repeatable `--closed-by <card>=<sibling>` and needs no "
        "capture, `declare`, or launch record of its own",
        "`admitted-state`'s own repeatable `--collected` then merges every "
        "wave's collection into one admission, validating their union against "
        "the checkout's actual HEAD; a non-empty integration capture belongs "
        "to exactly one of them.",
    )
    return [
        f"sibling-closed repair sentence omits: {fragment}"
        for fragment in required
        if fragment not in flat
    ]


class SiblingClosedRepairDeclarationTests(unittest.TestCase):
    """IMPL-13: the cross-wave `collect`/`--closed-by`/`admitted-state` repair shape."""

    def reference(self) -> str:
        return RUNTIME_REFERENCE.read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_generated_round_inputs_names_the_cross_wave_and_closed_by_forms(
        self,
    ) -> None:
        body = generated_round_inputs_body(self.reference())
        self.assertTrue(body, "### Generated round inputs section not found")
        self.assertEqual(sibling_closed_repair_defects(body), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_dropping_the_sibling_closed_sentences_reddens(self) -> None:
        text = self.reference()
        body = generated_round_inputs_body(text)
        self.assertEqual(sibling_closed_repair_defects(body), [])
        sentences = (
            " A subset spanning more than one wave collects once per wave, each against\n"
            "that wave's own producing head — the cross-wave form; a card whose sibling's "
            "bytes close it\nwithout its own writer takes `collect`'s repeatable "
            "`--closed-by <card>=<sibling>` and needs no\ncapture, `declare`, or launch "
            "record of its own. `admitted-state`'s own repeatable `--collected`\nthen "
            "merges every wave's collection into one admission, validating their union "
            "against the\ncheckout's actual HEAD; a non-empty integration capture belongs "
            "to exactly one of them."
        )
        self.assertIn(sentences, text, "mutation subject not found verbatim")
        mutated = text.replace(sentences, "", 1)
        mutated_body = generated_round_inputs_body(mutated)
        self.assertTrue(
            sibling_closed_repair_defects(mutated_body),
            "dropping the sibling-closed repair sentences left the contract green",
        )
        # The neighbouring repair-subset paragraph must survive this mutation intact,
        # so this test is independent of `test_dropping_the_repair_subset_paragraph_reddens`.
        self.assertEqual(repair_card_subset_defects(mutated_body), [])


def sibling_closed_start_impl_defects(text: str) -> list[str]:
    """IMPL-13: `start-impl/SKILL.md`'s own sentence for the sibling-closed card."""

    flat = " ".join(text.split())
    required = (
        "A repair card closed entirely by a sibling's bytes, with no writer of its "
        "own, is declared with `--closed-by <card>=<sibling>` and needs no launch "
        "record; note which sibling's closure covers it in the report.",
    )
    return [
        f"repair admission omits: {fragment}"
        for fragment in required
        if fragment not in flat
    ]


class SiblingClosedStartImplDeclarationTests(unittest.TestCase):
    """IMPL-13: `start-impl/SKILL.md` names the sibling-closed repair card too."""

    def reference(self) -> str:
        return (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_repair_admission_names_the_sibling_closed_card(self) -> None:
        self.assertEqual(sibling_closed_start_impl_defects(self.reference()), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_dropping_the_sentence_reddens(self) -> None:
        text = self.reference()
        self.assertEqual(sibling_closed_start_impl_defects(text), [])
        sentence = (
            " A repair card closed entirely by a sibling's bytes, with no writer of "
            "its own, is\ndeclared with `--closed-by <card>=<sibling>` and needs no "
            "launch record; note which sibling's\nclosure covers it in the report."
        )
        self.assertIn(sentence, text, "mutation subject not found verbatim")
        mutated = text.replace(sentence, "", 1)
        self.assertTrue(
            sibling_closed_start_impl_defects(mutated),
            "dropping the sentence left start-impl green",
        )


class SiblingClosedCardMechanismTests(unittest.TestCase):
    """IMPL-13: `wave_card_subset`/`generate_round`/`merge_collections` themselves.

    Synthetic plan fixtures throughout — this class's subject is the reader
    (`tools/round_evidence.py`), never the committed guide corpus, matching this
    module's own `whole-tree` gate-scope class.
    """

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "repo"
        self.root.mkdir()
        round_evidence.git(self.root, "init", "-q")
        round_evidence.git(self.root, "config", "user.email", "t@example.invalid")
        round_evidence.git(self.root, "config", "user.name", "fixture")
        (self.root / "base").write_text("base\n")
        round_evidence.git(self.root, "add", "-A")
        round_evidence.git(self.root, "commit", "-qm", "base")
        self.base = round_evidence.git(self.root, "rev-parse", "HEAD").decode().strip()

    def native(self, owner: str) -> Path:
        path = Path(self.directory.name) / f"{owner.replace(':', '-')}.jsonl"
        records = [
            {
                "type": "session_meta",
                "timestamp": "2026-09-05T10:00:00Z",
                "payload": {"session_id": owner},
            },
            {"type": "event_msg", "payload": {"type": "task_complete"}},
        ]
        path.write_text("\n".join(json.dumps(row) for row in records))
        return path

    @staticmethod
    def plan() -> str:
        # Wave 3's Agent 18 owns IMPL-60/IMPL-62 but is never launched here — the
        # exact round-12 shape: closed entirely by wave 1's own writer.
        return (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 4 — Workstream X: fixture** — IMPL-14, IMPL-15 — files: "
            "`a.py` — complexity: M — reasoning: high\n"
            "### Guide execution wave 3 (parallel; after wave 1)\n"
            "- **Agent 18 — Workstream Z: fixture** — IMPL-60, IMPL-62 — files: "
            "`c.py` — complexity: M — reasoning: high\n"
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_wave_card_subset_admits_a_card_closed_by_an_owned_sibling(self) -> None:
        agents = [a for a in tier_read.read_plan(self.plan()) if a.wave == 1]
        selected = round_evidence.wave_card_subset(
            agents,
            ["IMPL-14", "IMPL-15", "IMPL-60", "IMPL-62"],
            1,
            {"IMPL-60": "IMPL-15", "IMPL-62": "IMPL-15"},
        )
        self.assertEqual([a.name for a in selected], ["Agent 4"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_wave_card_subset_refuses_an_unowned_sibling_or_a_bare_closed_by(
        self,
    ) -> None:
        agents = [a for a in tier_read.read_plan(self.plan()) if a.wave == 1]
        with self.assertRaisesRegex(round_evidence.RoundEvidenceError, "not owned"):
            round_evidence.wave_card_subset(
                agents, ["IMPL-14", "IMPL-60"], 1, {"IMPL-60": "IMPL-99"}
            )
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "explicit card subset"
        ):
            round_evidence.wave_card_subset(agents, None, 1, {"IMPL-60": "IMPL-14"})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_parse_closed_by_rejects_malformed_and_duplicate_entries(self) -> None:
        self.assertEqual(
            round_evidence.parse_closed_by(["IMPL-60=IMPL-15", " IMPL-62 = IMPL-15 "]),
            {"IMPL-60": "IMPL-15", "IMPL-62": "IMPL-15"},
        )
        with self.assertRaisesRegex(round_evidence.RoundEvidenceError, "malformed"):
            round_evidence.parse_closed_by(["IMPL-60"])
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "more than one sibling"
        ):
            round_evidence.parse_closed_by(["IMPL-60=IMPL-15", "IMPL-60=IMPL-14"])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_generate_round_folds_the_closed_card_into_its_sibling_writer(self) -> None:
        worker = Path(self.directory.name) / "worker"
        round_evidence.git(
            self.root, "worktree", "add", "--detach", str(worker), self.base
        )
        (worker / "a.py").write_text("agent 4\n")
        snapshot = round_evidence.capture(
            worker,
            self.base,
            agent="Agent 4",
            runtime="codex",
            record=self.native("Agent-4"),
        )
        round_evidence.git(worker, "add", "-A")
        round_evidence.git(worker, "commit", "-qm", "Agent 4 writes a.py")
        produced = round_evidence.git(worker, "rev-parse", "HEAD").decode().strip()
        round_evidence.git(self.root, "merge", "--ff-only", produced)

        collection = round_evidence.generate_round(
            self.root,
            self.plan(),
            1,
            [snapshot],
            produced,
            ["IMPL-14", "IMPL-15", "IMPL-60", "IMPL-62"],
            {"IMPL-60": "IMPL-15", "IMPL-62": "IMPL-15"},
        )
        self.assertEqual(
            collection["closed"], {"IMPL-60": "IMPL-15", "IMPL-62": "IMPL-15"}
        )
        self.assertEqual(len(collection["manifest"]["workers"]), 1)
        self.assertEqual(
            sorted(collection["manifest"]["workers"][0]["cards"]),
            ["IMPL-14", "IMPL-15", "IMPL-60", "IMPL-62"],
        )
        # No card of the closed pair required its own capture, declaration, or
        # launch: Agent 18 (their real owner) never appears anywhere above.
        self.assertNotIn("Agent 18", json.dumps(collection))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_merge_collections_unions_writers_and_refuses_a_duplicate_owner(
        self,
    ) -> None:
        one = {
            "writers": [
                {
                    "owner": "worker:A",
                    "final_head": "a" * 40,
                    "workspace_closeout": "clean",
                    "joined_at": "2026-09-05T10:00:00Z",
                    "terminal_receipt": {"owner": "worker:A"},
                }
            ],
            "receipts": [{"owner": "worker:A"}],
        }
        two = {
            "writers": [
                {
                    "owner": "worker:B",
                    "final_head": "b" * 40,
                    "workspace_closeout": "clean",
                    "joined_at": "2026-09-05T10:05:00Z",
                    "terminal_receipt": {"owner": "worker:B"},
                }
            ],
            "receipts": [{"owner": "worker:B"}],
        }
        merged = round_evidence.merge_collections([one, two])
        self.assertEqual(
            [w["owner"] for w in merged["writers"]], ["worker:A", "worker:B"]
        )
        self.assertEqual(
            {r["owner"] for r in merged["receipts"]}, {"worker:A", "worker:B"}
        )
        # A bare single mapping — the ordinary one-collection round — is the
        # trivial one-member merge, unchanged.
        self.assertEqual(round_evidence.merge_collections(one), one)
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "more than one collection"
        ):
            round_evidence.merge_collections([one, one])
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "at least one collection"
        ):
            round_evidence.merge_collections([])


class CycleEconomicsReceiptTests(unittest.TestCase):
    def reference(self) -> str:
        return RUNTIME_REFERENCE.read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_receipt_keeps_four_budgets_as_a_vector(self) -> None:
        self.assertEqual(cycle_economics_defects(self.reference()), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_delegation_baseline_is_recorded_and_well_formed(self) -> None:
        # IMPL-17 / OP-05. Nothing asserted that a delegation cost baseline exists, so a
        # later finding could claim "delegation is cheaper" against no recorded prior
        # value and the suite would stay green. The block is the `Value at emission`
        # such a finding has to be compared against; this is the guard that makes its
        # absence, and its malformation, visible.
        self.assertEqual(delegation_baseline_defects(self.reference()), [])
        self.assertEqual(delegation_baseline_defects(delegation_baseline_fixture()), [])
        self.assertNotEqual(
            delegation_baseline_defects(
                replace_one_normalized_phrase(
                    self.reference(),
                    "### Delegation cost baseline (none recorded as of 2026-09-03)",
                    "### Delegation cost notes",
                )
            ),
            [],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_baseline_of_absences_is_refused_and_the_absence_is_stated_instead(
        self,
    ) -> None:
        # IMPL-20 / IV-10. The shipped block used to be four rows of `unavailable`, and
        # the guard certified it — so `outcome-review` would read OP-05's observable as
        # achieved against a record containing no data. Two halves: an all-absent table
        # is refused, and a table with seven readings and one absence is refused too,
        # because the rule is that a data cell carries data, not that the majority do.
        empty = delegation_baseline_fixture(
            "| tokens | `unavailable` | `unavailable` |\n"
            "| money | `unavailable` | `unavailable` |\n"
            "| wall clock | `unavailable` | `unavailable` |\n"
            "| coordination | `unavailable` | `unavailable` |\n"
        )
        defects = delegation_baseline_defects(empty)
        self.assertEqual(len(defects), 8, defects)
        self.assertTrue(
            all(
                "a table of absences is not a baseline" in defect for defect in defects
            ),
            defects,
        )
        one_absent = delegation_baseline_fixture(
            DELEGATION_BASELINE_FIXTURE_ROWS.replace(
                "| wall clock | 47 min | 61 min |",
                "| wall clock | 47 min | `unavailable` |",
            )
        )
        self.assertNotEqual(delegation_baseline_defects(one_absent), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_no_baseline_statement_is_admitted_and_is_not_a_baseline(self) -> None:
        # The honest artifact while the A/B is unauthorized: one sentence, no table. It
        # is admitted, it still may not rank the two executors, and dropping the
        # sentence leaves a block that records nothing and says nothing.
        reference = self.reference()
        self.assertEqual(delegation_baseline_defects(reference), [])
        self.assertNotEqual(
            delegation_baseline_defects(
                replace_one_normalized_phrase(
                    reference,
                    "No delegation cost baseline exists: the A/B has never been run.",
                    "The A/B is pending.",
                )
            ),
            [],
        )
        # And the single-sample probe reading is labelled as one sample: no test reads
        # it as the A/B delta the finding's own DoD asks for.
        block = section_body(reference, CYCLE_ECONOMICS_HEADING)
        self.assertIn("**Single sample, not an A/B.**", block)
        self.assertIn("it satisfies no reading that names a delta", block)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_baseline_side_that_is_neither_reading_nor_unavailable_is_rejected(
        self,
    ) -> None:
        # A dimension dropped on one side only is the shape that survives a
        # presence-only check: the row is still there, the vector still has four names,
        # and one executor simply has no money figure. Each mutation targets one cell.
        for old, new in (
            ("| money | $6.41 | $5.88 |", "| money | $6.41 |  |"),
            (
                "| tokens | 412,088 in / 18,904 out | 388,201 in / 21,447 out |",
                "| tokens | 412,088 in / 18,904 out | n/a |",
            ),
            ("| wall clock | 47 min | 61 min |", "| wall clock | 47 min | ~40 min |"),
            (
                "| coordination | 1 launch, 2 handoffs | 3 launches, 2 handoffs |",
                "| coordination | 1 launch, 2 handoffs | derived locally |",
            ),
        ):
            with self.subTest(cell=new):
                self.assertNotEqual(
                    delegation_baseline_defects(
                        delegation_baseline_fixture(
                            DELEGATION_BASELINE_FIXTURE_ROWS.replace(old, new, 1)
                        )
                    ),
                    [],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_baseline_typed_zero_and_a_fifth_dimension_are_rejected(self) -> None:
        # The section's own rule — coordination is derived from local launches and
        # actions, never typed as a convenient manual zero — becomes an assertion here,
        # and money gets the same treatment. The fifth-dimension case is separate: an
        # extra row would silently fork the cost vector this file fixes at four.
        typed_coordination = delegation_baseline_fixture(
            DELEGATION_BASELINE_FIXTURE_ROWS.replace(
                "| coordination | 1 launch, 2 handoffs | 3 launches, 2 handoffs |",
                "| coordination | 0 | 0 |",
                1,
            )
        ).replace(
            "- Workspace mode: isolated workspace, one detached worktree per side.",
            "- Coordination sources: 1 launch, 0 handoffs, 0 waits, 0 retries.",
            1,
        )
        self.assertNotEqual(delegation_baseline_defects(typed_coordination), [])
        typed_money = delegation_baseline_fixture(
            DELEGATION_BASELINE_FIXTURE_ROWS.replace(
                "| money | $6.41 | $5.88 |", "| money | 0 | 0 |", 1
            )
        )
        self.assertNotEqual(delegation_baseline_defects(typed_money), [])
        forked = delegation_baseline_fixture(
            DELEGATION_BASELINE_FIXTURE_ROWS + "| context bytes | 41,002 | 38,110 |\n"
        )
        self.assertNotEqual(delegation_baseline_defects(forked), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_baseline_with_two_base_commits_is_rejected_by_name(self) -> None:
        # An A/B whose two sides start from different trees measures two trees, not two
        # executors. The defect names the commits it found rather than only failing, so
        # the reader is told which pair broke the comparison.
        mismatched = delegation_baseline_fixture().replace(
            "- Workspace mode: isolated workspace, one detached worktree per side.",
            "- Workspace mode: isolated workspace; the delegated side started from "
            "`0123456789abcdef0123456789abcdef01234567`.",
            1,
        )
        defects = delegation_baseline_defects(mismatched)
        self.assertTrue(
            any("one identical base commit" in defect for defect in defects),
            defects,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_baseline_carrying_a_comparative_claim_names_the_sentence(self) -> None:
        # This round records the baseline and nothing else; whether one executor costs
        # what the other does is a later reading taken against these cells. A verdict
        # written here would be that reading asserted before it exists.
        claimed = replace_one_normalized_phrase(
            self.reference(),
            "a single observation, and it satisfies no reading that names a delta.",
            "the delegated side is cheaper.",
        )
        defects = delegation_baseline_defects(claimed)
        self.assertTrue(
            any("the delegated side is cheaper." in defect for defect in defects),
            defects,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_hidden_telemetry_is_unavailable_and_never_guessed(self) -> None:
        reference = self.reference()
        mutated = reference.replace("never estimate.", "estimate when hidden.", 1)
        self.assertNotEqual(cycle_economics_defects(mutated), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_retries_and_aborted_actions_are_always_counted(self) -> None:
        reference = self.reference()
        for old, new in (
            ("mutations/retries/readers", "mutations/readers"),
            ("readers/aborted actions", "readers"),
        ):
            with self.subTest(removed=old):
                self.assertEqual(reference.count(old), 1)
                self.assertNotEqual(
                    cycle_economics_defects(reference.replace(old, new, 1)),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_every_forbidden_d2_shortcut_is_rejected(self) -> None:
        reference = self.reference()
        mutations = (
            ("same commit/defect", "different commits/defects"),
            ("written materiality tolerance", "observed materiality"),
            (
                "one controlled shadow per unchanged revision",
                "repeat shadows for an unchanged revision",
            ),
            (
                "Post-result primary-metric/noise/tolerance selection",
                "Post-result selection is accepted",
            ),
            (
                "failed pilot/shadow keeps full route",
                "failed shadow keeps optimization",
            ),
            (
                "historical and inadmissible for\ncutover",
                "historical and admitted for cutover",
            ),
            (
                "Neither a legacy candidate, its shadow, nor this implementation "
                "changes a default",
                "A legacy candidate changes the default",
            ),
        )
        for old, new in mutations:
            with self.subTest(shortcut=old):
                self.assertNotEqual(
                    cycle_economics_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )


class OptimizationShadowContractTests(unittest.TestCase):
    """The observation procedure is evidence transport, never a hidden default switch."""

    def reference(self) -> str:
        return OPTIMIZATION_SHADOW_REFERENCE.read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_surviving_b0_procedure_is_closed(self) -> None:
        self.assertEqual(optimization_shadow_contract_defects(self.reference()), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_contract_left_the_mandatory_invocation_path(self) -> None:
        """A file-content trim, not a reconditioned citation.

        The runtime adapter must no longer carry the contract's own text, and the
        citation that replaces it must be conditional — an unconditional `Read`
        sentence here would put 10 kB back on five skills' mandatory path through
        the adapter the moment anything started following reference citations.
        """
        runtime = RUNTIME_REFERENCE.read_text(encoding="utf-8")
        self.assertNotIn("### V3 prospective B0 shadow contract", runtime)
        self.assertIn(OPTIMIZATION_SHADOW_CITATION, runtime)
        citation = next(
            paragraph
            for paragraph in runtime.split("\n\n")
            if OPTIMIZATION_SHADOW_CITATION in paragraph
        )
        collapsed = " ".join(citation.split())
        self.assertIn("on-demand procedure", collapsed)
        self.assertIn("when a card", collapsed)
        self.assertIn("Skip it otherwise.", collapsed)
        self.assertTrue(OPTIMIZATION_SHADOW_REFERENCE.is_file())

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_no_deleted_apparatus_is_described_as_if_it_still_ran(self) -> None:
        """Relocating dead text is the failure this card exists to avoid.

        Every name below belonged to a tool, module or route literal that the
        cutover deleted. A sentence about any of them would be a procedure with no
        subject — indistinguishable, to a reader, from one that still works.
        """
        reference = self.reference()
        for absent in (
            "tools/optimization_shadow.py",
            "tools/node_gate_evidence.py",
            "tools/review_shadow_evidence.py",
            "tests.role_d2_integration",
            "read_generic_b0_inventory",
            "compare_role_d2_direct_captures",
            "capture_role_d2_fixture",
            "issue_role_d2_committed_b0_proof",
            "CommittedB0DeclarationProof",
            "compare_envelope",
            "node-gate-evidence-v3",
            "compact-transport-index-v3",
            "role-gate-fixture-v3",
            "candidate-memoized-v3",
            "candidate-role-aware-v3",
            "candidate-node-reuse-v3",
            "candidate-compact-transport-v3",
            "candidate-grouped-v3",
            "full-staged-v2",
            "full-singleton",
            "full-extended-review-v2",
        ):
            with self.subTest(deleted=absent):
                self.assertNotIn(absent, reference)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_two_surviving_observer_splitters_are_still_named(self) -> None:
        """The one half of the apparatus that outlived it is code, so it is checked
        against the code rather than against the prose that describes it."""
        reference = self.reference()
        guard = (ROOT / "references" / "finding_guard.py").read_text(encoding="utf-8")
        dispatch = (ROOT / "tools" / "lifecycle_gate_dispatch.py").read_text(
            encoding="utf-8"
        )
        for symbol, source in (
            ("split_optimization_observer_output", guard),
            ("split_executed_gate_observer_output", dispatch),
        ):
            with self.subTest(symbol=symbol):
                self.assertIn(f"def {symbol}(", source)
                self.assertIn(symbol, reference)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_missing_b0_route_primary_metric_or_tolerance_refuses(self) -> None:
        reference = self.reference()
        mutations = (
            (
                "`route = {control, candidate}`, the ordered `argv_sha256 = {control, candidate}`",
                "`scenario`, `revision`, and a selected candidate",
            ),
            (
                "`primary_metric = {id, evidence_extractor, noise = 0, strictly_lower = true}`, a closed `semantic_projection = {schema, adapter, input}`, `comparison = shadow-cost-comparison-v2`, `tolerances`, and `one_shadow`",
                "`primary_metric = {id}`, an arbitrary semantic claim, and `one_shadow`",
            ),
            (
                "The four `tolerances` name exactly `tokens`, `money`, `wall clock`, and `coordination`",
                "only a reported dimension needs a tolerance",
            ),
            (
                "For a measured dimension the fixed allowance is `max(absolute, ceil(control * relative_ppm / 1_000_000))`",
                "the allowance is whatever the run turned out to need",
            ),
        )
        for old, new in mutations:
            with self.subTest(removed=old):
                self.assertNotEqual(
                    optimization_shadow_contract_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_comparator_and_candidate_overhead_cannot_be_described_away(self) -> None:
        reference = self.reference()
        mutations = (
            (
                "`coordination` is absent from the caller cost map: it is derived as `processes + actions + aborted_actions + cleanup_actions`.",
                "`coordination` is whatever the caller reports.",
            ),
            (
                "`candidate_total = candidate + candidate_attributed_overhead`",
                "`candidate_total = candidate`",
            ),
            (
                "The primary passes only when `candidate < control` under the frozen zero-noise rule",
                "The primary passes when the candidate looks lower",
            ),
            (
                "`candidate + candidate_attributed_overhead - control <= max(absolute, ceil(control * relative_ppm / 1_000_000))`.",
                "the reviewer judges each cost dimension by eye.",
            ),
            (
                "A mechanical comparison returns only `preliminary` or `blocked`, never an eligibility decision:",
                "A mechanical comparison returns an eligibility decision:",
            ),
            (
                "A missing, malformed, neutral, retrying, mismatched, semantically-unready, or materially regressive observation is `BLOCKED` for admission",
                "A neutral or retrying observation may still be admitted",
            ),
        )
        for old, new in mutations:
            with self.subTest(removed=old):
                self.assertNotEqual(
                    optimization_shadow_contract_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_semantic_projection_cannot_become_a_caller_assertion(self) -> None:
        reference = self.reference()
        mutations = (
            (
                "`semantic_parity_b64` and `semantic_parity_sha256` are not an admission input.",
                "`semantic_parity_b64` and `semantic_parity_sha256` admit a candidate.",
            ),
            (
                "`semantic_projection = {schema, adapter, binding_sha256, projection_sha256, admission_ready = false}`",
                "`semantic_projection = {schema, adapter, admission_ready}`",
            ),
            (
                "`binding_sha256` is rederived from adapter, scenario, route, exact raw stdout hash, and the observed head/tree/index/seed facts",
                "`binding_sha256` is copied from the arm",
            ),
            (
                "No adapter can return an admission bit: every serialized arm remains evidence-only even when its code-derived projection matches.",
                "An adapter returns an admission bit when its projection matches.",
            ),
        )
        for old, new in mutations:
            with self.subTest(removed=old):
                self.assertNotEqual(
                    optimization_shadow_contract_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_retry_or_post_result_binding_cannot_be_relaxed(self) -> None:
        reference = self.reference()
        mutations = (
            (
                "There is no retry, replacement arm, or second observation.",
                "A failed arm may be retried once.",
            ),
            (
                "an observation cannot add, replace, or relax its source, assertion, seed, revision, route, argv, semantic input, primary metric/noise, or tolerance.",
                "an observation may relax any declared field it needs to.",
            ),
            (
                "Only a changed revision or an operator-recorded repeat decision can make a new B0 declaration.",
                "A new B0 declaration may be written at any time.",
            ),
            (
                "an arm substitution or post-result resealing is `BLOCKED`",
                "an arm substitution or post-result resealing is accepted",
            ),
        )
        for old, new in mutations:
            with self.subTest(removed=old):
                self.assertNotEqual(
                    optimization_shadow_contract_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_successful_observation_requires_external_raw_result_handoff(self) -> None:
        reference = self.reference()
        mutations = (
            (
                "The result transport is mandatory and ephemeral for every successful observed envelope",
                "The result transport is optional",
            ),
            (
                "`external_result.used` must be `true`",
                "`external_result.used` may be absent",
            ),
            (
                "a missing, unreadable, malformed, or SHA-mismatched handoff is `BLOCKED`",
                "a missing handoff is tolerated",
            ),
            (
                "neither a lifecycle store, registry, sidecar, nor cache.",
                "a durable lifecycle store.",
            ),
        )
        for old, new in mutations:
            with self.subTest(removed=old):
                self.assertNotEqual(
                    optimization_shadow_contract_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_protected_verifier_recomputes_the_clean_base_and_seed_bindings(
        self,
    ) -> None:
        reference = self.reference()
        mutations = (
            (
                "The fresh no-history protected verifier, not the declaration or economy helper, proves Git provenance:",
                "The declaration proves its own Git provenance:",
            ),
            (
                "requires observation `head` to equal that exact report commit",
                "accepts any ancestor of the report commit",
            ),
            (
                "A missing path/base mismatch, unsafe action, or seed replay mismatch is `BLOCKED`.",
                "A seed replay mismatch is recorded and accepted.",
            ),
            (
                "Thus there is no parent-head loophole and no post-commit declaration reseal.",
                "A parent head may stand in for the report commit.",
            ),
        )
        for old, new in mutations:
            with self.subTest(removed=old):
                self.assertNotEqual(
                    optimization_shadow_contract_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_report_head_is_derived_after_commit_not_self_referential(self) -> None:
        reference = self.reference()
        mutations = (
            (
                "The declaration deliberately omits execution `head`, `head_tree`, `index_tree`, `base_clean_before_seed`, and `base_detached`",
                "The declaration carries its own execution `head`",
            ),
            (
                "Once that exact implementation report is committed, its commit is objectively the B0 execution `head`.",
                "The declaration names the B0 execution `head` in advance.",
            ),
            (
                "same deliberately seeded `index_tree`, produced from the frozen `seed_b64` bytes and required to differ from `head_tree`.",
                "an index tree of the arm's choosing.",
            ),
        )
        for old, new in mutations:
            with self.subTest(removed=old):
                self.assertNotEqual(
                    optimization_shadow_contract_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_producer_observer_lines_cannot_be_hidden_or_malformed(self) -> None:
        reference = self.reference()
        mutations = (
            (
                "Each refuses a missing, duplicate, lookalike, or malformed observer line and retains every other byte",
                "A duplicate or lookalike observer line is stripped too",
            ),
            (
                "a lower count is allowed while raw output provenance remains intact",
                "a lower count is reported as a parity failure",
            ),
            (
                "the value is re-extracted from the closed producer output",
                "the caller's value is taken as given",
            ),
            (
                "a self-authored evidence payload, a raw-SHA mismatch, or a caller value that differs from the extraction is refused.",
                "a caller may author its own evidence payload.",
            ),
        )
        for old, new in mutations:
            with self.subTest(removed=old):
                self.assertNotEqual(
                    optimization_shadow_contract_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_economy_and_candidate_cannot_own_the_verdict_or_default(self) -> None:
        reference = self.reference()
        mutations = (
            (
                "An economy runner may collect mechanics but cannot issue the economy verdict, an admission, or a default claim.",
                "An economy runner may issue the economy verdict and admission.",
            ),
            (
                "Only that fresh protected verifier can say a revision is eligible for a later selector-only re-plan.",
                "Any reader of the result may call a revision eligible.",
            ),
            (
                "Even a passing protected observation does not cut over the current default",
                "A passing observation cuts over the current default",
            ),
            (
                "It creates evidence only; it does not admit a candidate, switch a selector, or change a default.",
                "It admits the candidate it observes.",
            ),
        )
        for old, new in mutations:
            with self.subTest(removed=old):
                self.assertNotEqual(
                    optimization_shadow_contract_defects(
                        replace_one_normalized_phrase(reference, old, new)
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_lifecycle_second_policy_left_with_the_contract(self) -> None:
        """`### V3 shadow-result handoff` described a helper, a marker reader and an
        eight-row fallback table that no longer exist. It was the second home for a
        policy this reference owns, so it is deleted rather than relocated."""
        lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("### V3 shadow-result handoff", lifecycle)
        self.assertNotIn("### V3 prospective B0 shadow contract", lifecycle)
        self.assertNotIn("tools/optimization_shadow.py", lifecycle)
        self.assertNotIn("tools/node_gate_evidence.py", lifecycle)


class RuntimeExecutionContractTests(unittest.TestCase):
    """The planning and execution contract must be expressible in every declared runtime."""

    def runtime_reference(self) -> str:
        return RUNTIME_REFERENCE.read_text(encoding="utf-8")

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_guide_satisfies_header_contract(self) -> None:
        """Every editable guide stays at or below its recorded defect ceiling.

        The composed scope — committed additions plus guide-shaped paths staged as new
        in the index — is derived whole and then narrowed as a **subject list**: the
        rules each surviving subject is read against are untouched, and so is the
        per-guide ceiling, which `recorded_guides.get(record, [])` still resolves. A
        staged-new guide has no adding commit and therefore no fixture key, so its
        ceiling is empty in both gates; narrowing cannot turn that empty ceiling into
        an unchecked one, because the comparison still runs over it.

        The fixture-integrity half is the opposite kind of check: it asks whether every
        *recorded* key is still inside the live scope, which is only answerable against
        the whole corpus. It stays in the gate that has one.
        """
        additions = tracked_guide_additions()
        guides = tracked_guides_added_after(
            GUIDE_START_PROFILE_BOUNDARY_COMMIT, additions
        )
        if additions is None or guides is None:
            self.skipTest(
                "no Git work tree, or the guide-header boundary is unavailable"
            )

        baseline = load_fixture(GUIDE_PLAN_BASELINE_FIXTURE.name)
        self.assertEqual(
            set(baseline),
            {
                "version",
                "measured_at_commit",
                "note",
                "guides",
                "wave_dependency",
                "reading_scope",
                "source_finding_floor",
                "cross_owner_import",
                "wave_gate_field",
            },
            "guide-plan baseline fixture has unexpected top-level fields",
        )
        # `wave_dependency` is the second reader's own mapping, with its own
        # measurement commit and its own trim command. This gate never reads it, and
        # its own gate never reads `guides`: one file, two ceilings, no shared cell.
        measured_at = baseline.get("measured_at_commit")
        if not isinstance(measured_at, str) or not measured_at:
            self.fail(f"baseline measured_at_commit {measured_at!r} cannot be resolved")
        self.assertEqual(
            measured_at,
            GUIDE_PLAN_BASELINE_MEASURED_AT_COMMIT,
            "baseline must retain the exact historical measurement commit",
        )
        if sweeping_the_whole_corpus():
            measured_ancestors = git_lines("rev-list", measured_at)
            if measured_ancestors is None:
                self.fail(
                    f"baseline measured_at_commit {measured_at!r} cannot be resolved"
                )
            fixture_errors = guide_plan_baseline_fixture_errors(
                baseline, guides, additions, measured_ancestors
            )
            self.assertEqual(fixture_errors, [], "\n".join(fixture_errors))
            self.assertGreater(
                len(guides), 0, "the post-rule guide corpus must be non-empty"
            )

        subjects = narrowed_records(guides)
        if not subjects:
            self.skipTest(
                empty_staged_subject_reason("guide inside the post-rule composed scope")
            )

        recorded_guides = baseline["guides"]
        self.assertIsInstance(recorded_guides, dict)
        live_by_guide = {
            record: guide_card_plan_assignments(
                (ROOT / record).read_text(encoding="utf-8")
            )[2]
            for record in subjects
        }
        for record in subjects:
            with self.subTest(record=record):
                failures = guide_plan_baseline_failures(
                    record, live_by_guide[record], recorded_guides.get(record, [])
                )
                self.assertEqual(failures, [], "\n".join(failures))

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_guide_stays_inside_its_wave_dependency_ceiling(
        self,
    ) -> None:
        """`guide_wave_dependency_reading` over the corpus, not over two named guides.

        The card that added that reader declared this sweep as its own Integration
        scenario and shipped without it, so the refusal reached exactly the two guides
        its assertions named and no other: the v6 guide's own 9 asymmetric edges were
        reported by the reader and enforced by nothing (`IV-05`). The subject list here
        is the same composed scope the header sweep above reads — committed additions
        plus guide-shaped paths staged as new — and the ceiling is the same fixture
        file under its own `wave_dependency` key. A second mapping rather than a second
        file, because the subjects are the same immutable guides: a committed guide can
        no longer be edited to drop an inversion, so a ceiling is the only admissible
        disposition for one. The two mappings stay apart because a ceiling belongs to
        the reader that produced it, and the documented trim command for either one
        would otherwise delete the other's lines.

        The non-vacuity floor is the `trimmed_guide_plan_baseline` equality, not the
        corpus size: a ceiling comparison passes for free when the live reading is
        empty, so every recorded line must still be produced live. A reader that stops
        seeing `- Blocks:`, or a derivation that silently matches no guide at all,
        reddens by name here instead of turning 17 ceilings green at once.
        """
        additions = tracked_guide_additions()
        guides = tracked_guides_added_after(
            GUIDE_START_PROFILE_BOUNDARY_COMMIT, additions
        )
        if additions is None or guides is None:
            self.skipTest(
                "no Git work tree, or the guide-header boundary is unavailable"
            )

        baseline = load_fixture(GUIDE_PLAN_BASELINE_FIXTURE.name).get("wave_dependency")
        self.assertIsInstance(baseline, dict)
        assert isinstance(baseline, dict)
        self.assertEqual(
            set(baseline),
            {"version", "measured_at_commit", "note", "guides"},
            "wave-dependency baseline has unexpected fields",
        )
        measured_at = baseline.get("measured_at_commit")
        if not isinstance(measured_at, str) or not measured_at:
            self.fail(f"baseline measured_at_commit {measured_at!r} cannot be resolved")
        self.assertEqual(
            measured_at,
            GUIDE_WAVE_DEPENDENCY_BASELINE_MEASURED_AT_COMMIT,
            "baseline must retain the exact historical measurement commit",
        )
        recorded_guides = baseline["guides"]
        self.assertIsInstance(recorded_guides, dict)

        subjects = narrowed_records(guides)
        live_by_guide = {
            record: list(
                guide_wave_dependency_reading(
                    (ROOT / record).read_text(encoding="utf-8")
                ).defects
            )
            for record in subjects
        }
        if sweeping_the_whole_corpus():
            measured_ancestors = git_lines("rev-list", measured_at)
            if measured_ancestors is None:
                self.fail(
                    f"baseline measured_at_commit {measured_at!r} cannot be resolved"
                )
            fixture_errors = guide_plan_baseline_fixture_errors(
                baseline, guides, additions, measured_ancestors
            )
            self.assertEqual(fixture_errors, [], "\n".join(fixture_errors))
            self.assertGreater(
                len(guides), 0, "the post-rule guide corpus must be non-empty"
            )
            self.assertGreater(
                len(recorded_guides),
                0,
                "the wave-dependency ceiling cannot be empty while the corpus that "
                "produced it is immutable",
            )
            self.assertEqual(
                trimmed_guide_plan_baseline(recorded_guides, live_by_guide),
                recorded_guides,
                "every recorded wave-dependency ceiling must still be produced by the "
                "live reading; a ceiling nothing reaches is a blinded reader, not a "
                "clean corpus",
            )

        if not subjects:
            self.skipTest(
                empty_staged_subject_reason("guide inside the post-rule composed scope")
            )
        for record in subjects:
            with self.subTest(record=record):
                failures = guide_plan_baseline_failures(
                    record, live_by_guide[record], recorded_guides.get(record, [])
                )
                self.assertEqual(failures, [], "\n".join(failures))

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_post_rule_guide_stays_inside_its_content_reader_ceilings(
        self,
    ) -> None:
        """Three guide readers share the dependency sweep's composed subject scope.

        Each reader retains its own measured ceiling.  Whole-corpus execution proves
        every recorded line is still live; staged execution narrows only the subjects,
        so a staged-new guide still has the empty ceiling its missing adding commit
        requires.  Source coverage is evaluated at each guide's adding commit, which
        preserves an omission after later work closes the finding and admits a narrow
        repair when its other source findings were already closed before guide time.
        """
        additions = tracked_guide_additions()
        guides = tracked_guides_added_after(
            GUIDE_START_PROFILE_BOUNDARY_COMMIT, additions
        )
        snapshot = indexed_lifecycle_snapshot()
        if additions is None or guides is None or snapshot is None:
            self.skipTest(
                "no Git/index lifecycle corpus, or the guide-header boundary is "
                "unavailable"
            )
        subjects = narrowed_records(guides)
        if not subjects:
            self.skipTest(
                empty_staged_subject_reason("guide inside the post-rule composed scope")
            )

        document = load_fixture(GUIDE_PLAN_BASELINE_FIXTURE.name)
        texts = {
            record: (ROOT / record).read_text(encoding="utf-8") for record in subjects
        }
        open_by_commit: dict[str | None, dict[str, str]] = {}
        source_live: dict[str, list[str]] = {}
        for record in subjects:
            commit = additions[record]
            if commit not in open_by_commit:
                derived = guide_time_open_findings(snapshot, commit)
                if derived is None:
                    self.fail(
                        f"cannot derive guide-time open findings at {commit!r} for "
                        f"{record}"
                    )
                open_by_commit[commit] = derived
            source_live[record] = guide_time_source_finding_floor_defects(
                texts[record],
                open_findings=open_by_commit[commit],
                source_texts=snapshot.source_texts,
            )

        import_live: dict[str, list[str]] = {}
        for record in subjects:
            commit = additions[record]
            historical_texts = (
                None
                if commit is None
                else guide_python_texts_at_revision(texts[record], commit)
            )
            if commit is not None and historical_texts is None:
                self.fail(
                    f"cannot read plan-owned Python files at {commit} for {record}"
                )
            import_live[record] = cross_owner_import_relation_defects(
                texts[record], python_texts=historical_texts
            )

        live_readings = {
            "reading_scope": {
                record: reading_at_guide_time_scope_defects(texts[record])
                for record in subjects
            },
            "source_finding_floor": source_live,
            "cross_owner_import": import_live,
        }
        for reader, live_by_guide in live_readings.items():
            with self.subTest(reader=reader):
                baseline = document.get(reader)
                self.assertIsInstance(baseline, dict)
                assert isinstance(baseline, dict)
                self.assertEqual(
                    set(baseline),
                    {"version", "measured_at_commit", "note", "guides"},
                    f"{reader} baseline has unexpected fields",
                )
                measured_at = baseline.get("measured_at_commit")
                self.assertEqual(
                    measured_at,
                    GUIDE_CONTENT_READER_BASELINE_MEASURED_AT_COMMIT,
                    f"{reader} baseline must retain its historical measurement commit",
                )
                recorded = baseline.get("guides")
                self.assertIsInstance(recorded, dict)
                assert isinstance(recorded, dict)
                if sweeping_the_whole_corpus():
                    measured_ancestors = git_lines("rev-list", str(measured_at))
                    if measured_ancestors is None:
                        self.fail(
                            f"baseline measured_at_commit {measured_at!r} cannot be "
                            "resolved"
                        )
                    fixture_errors = guide_plan_baseline_fixture_errors(
                        baseline, guides, additions, measured_ancestors
                    )
                    self.assertEqual(fixture_errors, [], "\n".join(fixture_errors))
                    self.assertGreater(
                        len(recorded),
                        0,
                        f"the {reader} ceiling cannot be empty for its measured "
                        "legacy defects",
                    )
                    self.assertEqual(
                        trimmed_guide_plan_baseline(recorded, live_by_guide),
                        recorded,
                        f"every recorded {reader} ceiling must still be produced by "
                        "the live reader",
                    )
                for record in subjects:
                    failures = guide_plan_baseline_failures(
                        record, live_by_guide[record], recorded.get(record, [])
                    )
                    self.assertEqual(failures, [], "\n".join(failures))

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_prospective_guide_declares_each_required_creation_owner(
        self,
    ) -> None:
        """Run the creation reader on the live staged-plus-committed guide corpus."""

        target = artifact_target_root()
        additions = tracked_guide_additions(target)
        guides = tracked_guides_added_after(
            GUIDE_CREATION_OWNERSHIP_BOUNDARY_COMMIT,
            additions,
            root=target,
        )
        if additions is None or guides is None:
            self.skipTest(
                "no Git work tree, or the creation-owner boundary is unavailable"
            )
        subjects = narrowed_records(guides)
        if staged_subject_paths() is not None and not subjects:
            self.skipTest(empty_staged_subject_reason("prospective guide"))

        defects = []
        for record in subjects:
            text = guide_subject_text(target, record)
            _assignments, _agents, header_defects = guide_card_plan_assignments(text)
            defects.extend(f"{record}: {defect}" for defect in header_defects)
            defects.extend(
                f"{record}: {defect}"
                for defect in card_required_new_path_defects(text, target_root=target)
            )
        self.assertEqual(defects, [], "\n".join(defects))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_guide_subject_derivation_admits_a_staged_new_guide(self) -> None:
        commit = "a" * 40
        committed = "docs/impl-guides/old-impl-guide-20260101-0000.md"
        staged_guide = "docs/impl-guides/new-impl-guide-20260902-0939.md"
        staged_other = "docs/impl-guides/notes.md"
        subjects = guide_additions_from_git_records(
            [commit, committed], [staged_guide, staged_other]
        )
        self.assertEqual(subjects, {committed: commit, staged_guide: None})
        # One derivation, so the execution-plan anchor sees the staged guide too.
        self.assertEqual(newest_tracked_guides(subjects), [staged_guide])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_guide_subject_derivation_excludes_untracked_unstaged_guides(self) -> None:
        untracked = "docs/impl-guides/draft-impl-guide-20260902-1000.md"
        self.assertEqual(guide_additions_from_git_records([], []), {})
        self.assertNotIn(untracked, guide_additions_from_git_records(["b" * 40], []))
        # Only the index widens the corpus: the same path staged is a subject.
        self.assertEqual(
            guide_additions_from_git_records([], [untracked]), {untracked: None}
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_sweep_subjects_narrow_to_the_staged_records_and_never_by_prefix(
        self,
    ) -> None:
        """The seam every `corpus-sweep` above reads, without a fixture repository.

        Three cases, because each is a different way the narrowing can go wrong: an
        unbound subject that silently narrows to nothing would delete the whole-tree
        sweep; a bound subject that keeps a non-member would hand back the cost; and a
        prefix match would pull `…-impl-guide-20260904-0820.md.bak` in behind the real
        guide and read a file the gate was never launched about.
        """
        committed = "docs/impl-guides/old-impl-guide-20260101-0000.md"
        staged_guide = "docs/impl-guides/new-impl-guide-20260904-0939.md"
        backup = f"{staged_guide}.bak"
        composed = [committed, staged_guide, backup]

        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(STAGED_SUBJECT_ENVIRONMENT, None)
            self.assertIsNone(staged_subject_paths())
            self.assertTrue(sweeping_the_whole_corpus())
            self.assertEqual(narrowed_records(composed), composed)

        with mock.patch.dict(
            os.environ, {STAGED_SUBJECT_ENVIRONMENT: json.dumps([staged_guide])}
        ):
            self.assertEqual(staged_subject_paths(), frozenset({staged_guide}))
            self.assertFalse(sweeping_the_whole_corpus())
            self.assertEqual(narrowed_records(composed), [staged_guide])
            reason = empty_staged_subject_reason("newest stamped tracked guide")
            self.assertIn(staged_guide, reason)
            self.assertIn(CORPUS_SWEEP_SCOPE, reason)

        # A staged subject holding no member of the sweep's own kind narrows to the
        # empty list, which every sweep above turns into that worded skip.
        with mock.patch.dict(
            os.environ,
            {
                STAGED_SUBJECT_ENVIRONMENT: json.dumps(
                    ["docs/audits/operator-findings-20260904-0800-report.md"]
                )
            },
        ):
            self.assertEqual(narrowed_records(composed), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_guide_is_never_accepted_as_a_baseline_ceiling(self) -> None:
        staged = "docs/impl-guides/new-impl-guide-20260902-0939.md"
        defect = "guide has no single mandatory Start profile"
        failures = guide_plan_baseline_failures(staged, [defect] * 2, [])
        self.assertEqual(len(failures), 1)
        self.assertIn(staged, failures[0])
        self.assertIn("2 time(s)", failures[0])
        errors = guide_plan_baseline_fixture_errors(
            {"measured_at_commit": "c" * 40, "guides": {staged: [defect]}},
            {staged},
            {staged: None},
            {"c" * 40},
        )
        self.assertTrue(
            any(
                staged in error and "has no adding commit" in error for error in errors
            ),
            errors,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_guide_plan_baseline_comparator_counts_multiplicity(self) -> None:
        self.assertEqual(
            guide_plan_baseline_failures("g.md", ["a", "b"], ["a", "b", "c"]),
            [],
        )
        failures = guide_plan_baseline_failures("g.md", ["a", "z"], ["a", "b"])
        self.assertEqual(len(failures), 1)
        self.assertIn("g.md", failures[0])
        self.assertIn("'z'", failures[0])
        duplicate = guide_plan_baseline_failures("g.md", ["a", "a"], ["a"])
        self.assertEqual(len(duplicate), 1)
        missing = guide_plan_baseline_failures("g.md", ["a"], [])
        self.assertEqual(len(missing), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_trimmed_guide_plan_baseline_drops_only_absent_defects(self) -> None:
        self.assertEqual(
            trimmed_guide_plan_baseline({"g": ["a", "b"]}, {"g": ["a"]}),
            {"g": ["a"]},
        )
        self.assertEqual(trimmed_guide_plan_baseline({"g": ["a"]}, {"g": []}), {})

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_guide_plan_baseline_fixture_guard_rejects_scope_and_ancestry_drift(
        self,
    ) -> None:
        outside = "docs/impl-guides/not-a-tracked-guide-20260101-0000.md"
        unreachable = (
            "docs/impl-guides/tracked-guide-20260101-0001-impl-guide-20260101-0001.md"
        )
        baseline = {
            "measured_at_commit": "measured",
            "guides": {outside: ["a"], unreachable: ["b"]},
        }
        errors = guide_plan_baseline_fixture_errors(
            baseline,
            {unreachable},
            {unreachable: "b" * 40},
            {"a" * 40},
        )
        self.assertTrue(any(outside in error for error in errors), errors)
        self.assertTrue(any(unreachable in error for error in errors), errors)
        self.assertTrue(any("not reachable" in error for error in errors), errors)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_guide_plan_fixture_loader_rejects_duplicate_guide_keys(self) -> None:
        duplicate = '{\n  "guides": {\n    "g.md": ["a"],\n    "g.md": ["b"]\n  }\n}'
        with self.assertRaisesRegex(ValueError, r"duplicate JSON key 'g\.md'"):
            json.loads(
                duplicate,
                object_pairs_hook=_json_object_without_duplicate_keys,
            )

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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_runtime_adapter_exists_and_is_reachable(self) -> None:
        self.assertTrue(RUNTIME_REFERENCE.is_file())
        start_impl = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/runtime-execution.md", start_impl)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_impl_verify_requires_a_launched_verifier_with_explicit_selectors(
        self,
    ) -> None:
        verifier = (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8")
        body = section_body(verifier, "## FRESH SESSION REQUIREMENT")
        self.assertIn("freshly launched sub-agent", body)
        self.assertIn("explicit model and effort selectors", body)
        self.assertIn(
            "an inline top-level session cannot satisfy this requirement", body
        )
        self.assertNotIn(
            "**Run this skill in a fresh session**, never the implementation session.",
            body,
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_admission_mandating_skill_requires_a_launched_sub_agent(
        self,
    ) -> None:
        # The sibling above pins `impl-verify` by name, and is kept that way because
        # committed implementation and verification reports name it as their probe
        # evidence. Pinning one file was never the invariant, though: the rule binds
        # every skill that mandates the same admission, and for as long as only that
        # one assertion existed, two others mandated it while stating no launch
        # requirement at all — `docs/audits/operator-findings-20260827-1404-learning-ingest.md#OP-01`.
        # So the subject set here is derived from the tracked skill inventory crossed
        # with the contract heading, never a literal list, and a skill that starts
        # mandating admission tomorrow is answered the day it does.
        records = tracked_records("*/SKILL.md")
        if records is None:
            self.skipTest("no Git work tree")
        narrowed = narrowed_records(records)
        if not narrowed:
            self.skipTest(empty_staged_subject_reason("tracked `*/SKILL.md`"))
        subjects: dict[str, str] = {}
        for record in narrowed:
            text = (ROOT / record).read_text(encoding="utf-8")
            if PROTECTED_ADMISSION_HEADING not in text:
                continue
            heading = next(
                (
                    line
                    for line in text.splitlines()
                    if line.startswith("## ")
                    and line[3:].strip().lower().startswith("fresh session")
                ),
                None,
            )
            if heading is None:
                self.fail(
                    f"{record}: mandates `{PROTECTED_ADMISSION_HEADING}` but has no "
                    "fresh-session section to carry the launch requirement"
                )
            subjects[record] = section_body(text, heading)
        # A floor, not an equality: the set grows the moment another skill starts
        # mandating admission. What the floor still catches is the failure this whole
        # test exists to prevent — a derivation that quietly stops matching and leaves
        # every assertion below iterating nothing. It is a property of the corpus, so
        # it is asserted in the gate that has one; a narrowed subject of one staged
        # skill can never reach three and the floor would only be a false refusal.
        if sweeping_the_whole_corpus():
            self.assertGreaterEqual(
                len(subjects),
                3,
                f"only {len(subjects)} skill(s) resolved as mandating "
                f"`{PROTECTED_ADMISSION_HEADING}` — the derivation has stopped "
                "matching and this guard is reading nothing",
            )
        for record, body in subjects.items():
            with self.subTest(skill=record):
                for phrase in LAUNCHED_ADMISSION_PHRASES:
                    self.assertIn(
                        phrase,
                        body,
                        f"{record}: mandates admission whose `direct_launch_receipt` "
                        f"only a launched sub-agent can produce, but its fresh-session "
                        f"section never says {phrase!r} — a run that satisfies the "
                        "skill's words inline still fails the contract it invokes",
                    )
                for span in re.findall(r"\*\*(.+?)\*\*", body, re.S):
                    if "session" in span.lower():
                        self.assertIn(
                            "launch",
                            " ".join(span.split()).lower(),
                            f"{record}: the bolded mandate {' '.join(span.split())!r} "
                            "states a fresh session without stating the launch",
                        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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
        self.assertFalse(
            contains_vendor_model(outside),
            "runtime adapter contains a calibrated vendor-model token outside its "
            "dated advisory calibration",
        )
        self.assertIn("run time", reference)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject("prose-contract")
    def test_the_adapter_calibrates_three_tiers_with_a_dated_table(self) -> None:
        # OP-02: the vocabulary gains `economy`, and the calibration is dated
        # advisory that never overrides what the runtime enumerates.
        reference = self.runtime_reference()
        self.assertIn("high | standard | economy", reference)
        heading = self.advisory_heading(reference)
        self.assertIsNotNone(heading, "dated advisory calibration section missing")
        body = section_body(reference, str(heading))
        collapsed_body = " ".join(body.split())
        self.assertIn("Claude family", body)
        self.assertIn("GPT-6 family", body)
        self.assertIn("Haiku 5.5 at `low` (`claude-haiku-5-5`)", body)
        header, rows = markdown_table(body, "Tier")
        self.assertEqual(len(rows), 3, rows)
        standard = next(row for row in rows if row[0] == "`standard`")
        expected_bindings = {
            "Claude family ($/MTok in/out)": (
                ("default", "Sonnet 5.5 at `high`"),
                ("promoted", "Opus 5.5 at `xhigh`"),
            ),
            "GPT-6 family ($/MTok in/out)": (
                ("default", "Luna at its strongest accepted effort"),
                ("promoted", "Sol at its strongest accepted effort"),
            ),
        }
        for runtime_column, expected in expected_bindings.items():
            with self.subTest(runtime_column=runtime_column):
                cell = standard[header.index(runtime_column)]
                rungs = ordered_profile_rungs(cell)
                self.assertEqual(
                    [label for label, _ in rungs],
                    [label for label, _ in expected],
                )
                self.assertEqual(len(rungs), len(expected))
                for (_, rung), (_, combination) in zip(rungs, expected, strict=True):
                    self.assertIn(combination, rung)
        gpt_high = table_rows(body)["`high`"]
        self.assertIn("Astra at its strongest accepted effort", gpt_high)
        self.assertIn(
            "GPT-6 effort values are read from the active Codex call", collapsed_body
        )
        self.assertNotIn("deliberately skipped", body)
        self.assertIn("enumerated", body)
        self.assertIn("always win", body)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_economy_codex_row_is_runtime_neutral_and_keeps_both_tiers(self) -> None:
        reference = self.runtime_reference()
        heading = self.advisory_heading(reference)
        self.assertIsNotNone(heading, "dated advisory calibration section missing")
        body = section_body(reference, str(heading))
        header, rows = markdown_table(body, "Tier")
        by_tier = {row[0]: row for row in rows}
        self.assertIn("`economy`", by_tier)
        self.assertIn("`standard`", by_tier)
        economy = by_tier["`economy`"]
        claude = economy[header.index("Claude family ($/MTok in/out)")]
        codex = economy[header.index("GPT-6 family ($/MTok in/out)")]
        self.assertEqual(
            claude,
            "Haiku 5.5 at `low` (`claude-haiku-5-5`) or Sonnet 5.5 at `low` (`claude-sonnet-5-5`; report drafter effort `medium`)",
        )
        self.assertEqual(
            codex, "Luna at its strongest accepted effort (`max` measured; $0.10/$0.50)"
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_standard_claude_cell_scopes_the_signer_effort_to_the_promoted_rung(
        self,
    ) -> None:
        # The note moves report signing alone: the rung's own pair stays Opus `xhigh`.
        reference = self.runtime_reference()
        heading = self.advisory_heading(reference)
        self.assertIsNotNone(heading, "dated advisory calibration section missing")
        header, rows = markdown_table(section_body(reference, str(heading)), "Tier")
        standard = next(row for row in rows if row[0] == "`standard`")
        self.assertEqual(
            standard[header.index("Claude family ($/MTok in/out)")],
            "Sonnet 5.5 at `high` (`claude-sonnet-5-5`; `default`; $2/$10) → "
            "Opus 5.5 at `xhigh` (`promoted`; report signer effort `high`)",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_direct_admission_maps_both_runtimes_without_vendor_models(self) -> None:
        reference = self.runtime_reference()
        body = direct_protected_admission_body(reference)
        self.assertIn("Runtime record map (measured 2026-08-26)", body)
        self.assertIn("| Claude Code |", body)
        self.assertIn("| Codex |", body)
        self.assertIn("agent-<id>.jsonl", body)
        self.assertIn("rollout-*-<threadId>.jsonl", body)
        self.assertFalse(
            contains_vendor_model(body),
            "the dated runtime record map must not become a second model calibration table",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_admission_forbids_a_commit_between_writer_barrier_and_admission(
        self,
    ) -> None:
        body = " ".join(
            section_body(self.runtime_reference(), PROTECTED_ADMISSION_HEADING).split()
        )
        self.assertIn(
            "No commit may land between the last writer's terminal event and admission",
            body,
        )
        self.assertIn(
            "Recover with a fresh implementation report from a writer",
            body,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_writer_provenance_barrier_and_each_guarantee_are_read(self) -> None:
        runtime = self.runtime_reference()
        executor = (ROOT / "start-impl/SKILL.md").read_text()
        self.assertEqual(writer_provenance_defects(runtime, executor), [])
        for fragment in (
            "No commit may land between the last writer",
            "`final_head` is bound to the writer's own terminal receipt",
            "must be contained in the union of terminal writer paths, and every other union path must hold a value an admitted, re-read writer produced",
            "path's mode, type and object ID",
            "Report and stage-table commits need their own",
        ):
            with self.subTest(fragment=fragment):
                self.assertTrue(
                    writer_provenance_defects(
                        runtime.replace(fragment, "omitted", 1), executor
                    )
                )
        self.assertEqual(
            writer_provenance_defects(
                runtime,
                executor.replace(
                    "No commit may land between the last writer", "omitted", 1
                ),
            ),
            ["executor omits writer provenance barrier"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_no_intervening_commit_barrier_is_a_caller_checked_precondition(
        self,
    ) -> None:
        body = " ".join(
            section_body(self.runtime_reference(), PROTECTED_ADMISSION_HEADING).split()
        )
        for fragment in (
            "That barrier is a precondition its caller checks",
            "The caller is the session about to commit",
            "Before committing, that caller checks whether a protected verification is pending",
            "refuses the commit and waits for admission to finish",
        ):
            self.assertIn(
                fragment,
                body,
                f"`{PROTECTED_ADMISSION_HEADING}` must state the no-intervening-commit "
                f"barrier as a precondition its caller checks before committing: {fragment!r}",
            )
        for caller in (
            "the orchestrator integrating a wave",
            "any other session committing into the same checkout",
        ):
            self.assertIn(
                caller,
                body,
                f"`{PROTECTED_ADMISSION_HEADING}` precondition must name who performs "
                f"the check, not merely that one exists: {caller!r}",
            )
        self.assertIn(
            "Recover with a fresh implementation report from a writer",
            body,
            f"`{PROTECTED_ADMISSION_HEADING}` must keep the recovery sentence beside "
            "the precondition, not replace it",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_standard_start_profile_is_explicit_runtime_neutral_and_bounded(
        self,
    ) -> None:
        planner = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        collapsed_planner = " ".join(planner.split())
        self.assertIn("--runtime-profile promoted", planner)
        self.assertIn("**Start profile:** {default | promoted}", planner)
        self.assertIn("**Starting profile:** promoted", planner)
        self.assertIn("invalid outside `standard`", collapsed_planner)
        self.assertIn("Never infer it from severity", planner)
        self.assertIn("| Start profile |", planner)

        reference = " ".join(self.runtime_reference().split())
        self.assertIn("standard/default", reference)
        self.assertIn("standard/promoted", reference)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_standard_retry_ladder_is_unique_and_matches_every_runtime_rung(
        self,
    ) -> None:
        reference = self.runtime_reference()
        ladders, defects = standard_retry_ladders(reference)
        self.assertEqual(defects, [])
        self.assertEqual(
            ladders,
            {
                "Claude": (
                    "default Sonnet 5.5 `high` → sole retry Opus 5.5 `xhigh`",
                    "promoted starts on Opus 5.5 `xhigh` → sole retry high/Opus 5.5 "
                    "`max`",
                ),
                "Codex": (
                    "default Luna → sole retry Sol 6.1 (also economy, advancing past the identical "
                    "standard/default pair to standard/promoted)",
                    "promoted starts on Sol 6.1 → sole retry high/Astra",
                ),
            },
        )

        contradictory = reference.replace(
            "Codex: default Luna → sole retry Sol 6.1 (also economy, advancing past the identical\n"
            "  standard/default pair to standard/promoted); promoted starts on Sol 6.1 → sole retry high/Astra.",
            "Claude: default Sonnet 5.5 `xhigh` → sole retry high/Opus 5.5 `max`; "
            "promoted starts on Opus 5.5 `xhigh` → sole retry high/Opus 5.5 `max`. "
            "Codex: default Luna → sole retry Sol; promoted starts on Sol → sole "
            "retry high/Astra.",
        )
        _, contradictory_defects = standard_retry_ladders(contradictory)
        self.assertIn(
            "standard retry ladder names each runtime exactly once",
            contradictory_defects,
        )

        alternate_bullet = reference.replace(
            "- A runtime exposing neither family",
            "- Contradictory override: a Claude `standard/default` card may instead "
            "be re-attempted with Sonnet 5.5 at `xhigh`.\n"
            "- A runtime exposing neither family",
            1,
        )
        _, alternate_defects = standard_retry_ladders(alternate_bullet)
        self.assertIn(
            "runtime adapter has no single authoritative runtime standard ladder statement",
            alternate_defects,
        )

        exception_paragraph = reference.replace(
            "\n## Step 3 — choose the workspace mode",
            "\n### Exception\n\nClaude `standard/default` moves to Sonnet 5.5 at "
            "`xhigh` after an unsuccessful first attempt.\n\n"
            "## Step 3 — choose the workspace mode",
            1,
        )
        _, exception_defects = standard_retry_ladders(exception_paragraph)
        self.assertIn(
            "Advisory calibration names Claude outside its canonical standard retry ladder",
            exception_defects,
        )

        outside_advisory = reference.replace(
            "## Step 3 — choose the workspace mode",
            "## Step 3 — choose the workspace mode\n\nClaude standard/default cards "
            "skip the promoted rung after an unsuccessful first attempt.",
            1,
        )
        _, outside_defects = standard_retry_ladders(outside_advisory)
        self.assertIn(
            "runtime reference has runtime-specific standard/default routing outside "
            "its canonical advisory ladder",
            outside_defects,
        )

        for runtime in ("Claude", "Codex"):
            with self.subTest(runtime=runtime):
                standard_failure = reference.replace(
                    "## Step 3 — choose the workspace mode",
                    "## Step 3 — choose the workspace mode\n\n"
                    f"{runtime} standard cards skip their retry after a failed attempt.",
                    1,
                )
                _, standard_failure_defects = standard_retry_ladders(standard_failure)
                self.assertIn(
                    "runtime reference has runtime-specific standard/default routing "
                    "outside its canonical advisory ladder",
                    standard_failure_defects,
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_promoted_guide_with_zero_standard_cards_keeps_global_profile(
        self,
    ) -> None:
        planner = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        blocks = markdown_blocks(ROOT / "impl-guide" / "SKILL.md")
        metadata = section_body(planner, "### Step 6: Save and display")
        self.assertIn("`**Severity filter:** {critical | medium | low}`", metadata)
        self.assertEqual(
            metadata.count("`**Start profile:** {default | promoted}`"),
            1,
            "an emitted guide has exactly one global Start profile row",
        )

        card_templates = [
            block
            for block in blocks
            if "**Reasoning tier:** {high OR standard OR economy}" in block
        ]
        self.assertEqual(len(card_templates), 1, card_templates)
        self.assertIn(
            "**Starting profile:** promoted {optional; standard only; omit for default}",
            card_templates[0],
        )
        cards, planned_cards, defects = guide_card_plan_assignments(
            PROMOTED_GUIDE_WITHOUT_STANDARD
        )
        self.assertEqual(defects, [])
        self.assertEqual(
            cards,
            {"IMPL-1": ("economy", "default"), "IMPL-2": ("high", "default")},
        )
        self.assertEqual(
            planned_cards,
            {
                "IMPL-1": (1, ("economy", "default")),
                "IMPL-2": (2, ("high", "default")),
            },
        )

        missing_metadata = PROMOTED_GUIDE_WITHOUT_STANDARD.replace(
            "**Start profile:** promoted\n", "", 1
        )
        self.assertIn(
            "guide has no single mandatory Start profile",
            execution_plan_assignments(missing_metadata)[2],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_duplicate_guide_start_profile_is_a_plan_defect(self) -> None:
        """LCR-04: a repeated guide field must not silently select either value."""
        duplicate_metadata = PROMOTED_GUIDE_WITHOUT_STANDARD.replace(
            "**Start profile:** promoted\n",
            "**Start profile:** promoted\n**Start profile:** promoted\n",
            1,
        )
        self.assertIsNone(guide_start_profile(duplicate_metadata))
        self.assertIn(
            "guide has no single mandatory Start profile",
            execution_plan_assignments(duplicate_metadata)[2],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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
        self.assertIn(
            "at least as strong as the card's final implementation rung", verifier
        )
        self.assertIn("tier/start-profile/model/effort", verifier)
        self.assertIn("never `economy`", verifier)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_adapter_states_the_verification_tier_floor(self) -> None:
        # OP-02: the citation in impl-verify/SKILL.md must resolve to real text here,
        # not just to the file that owns tier resolution in general. Normalized before
        # matching so this pins the rule, not its physical line break (IMPL-7).
        reference = " ".join(self.runtime_reference().split())
        self.assertIn(
            "A verification card resolves at a rung at least as strong as the final "
            "tier/profile/model/effort rung used to implement the card",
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_delegated_routing_authority_refuses_inheritance(self) -> None:
        reference = " ".join(
            section_body(
                self.runtime_reference(), "## Delegated routing authority"
            ).split()
        )
        self.assertIn("only the orchestrating session", reference)
        self.assertIn("ROUTING_EXPLICIT_PAIR_REQUIRED", reference)
        self.assertIn("structured operator act", reference)
        self.assertIn("strongest-judged-rung floor", reference)
        self.assertIn("even for a single-tier wave", reference)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_orchestrating_session_pair_is_its_observed_live_value(self) -> None:
        authority = " ".join(
            section_body(
                self.runtime_reference(), "## Delegated routing authority"
            ).split()
        )
        for clause in (
            "orchestrating session's own model/effort pair is its observed live value",
            "never inferred from a configuration file",
            "ask the operator and record the answer when either coordinate cannot be observed",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, authority)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_dispatch_skills_cite_binding_delegated_execution_sections(self) -> None:
        required = (
            "`references/runtime-execution.md`",
            "`## Delegated routing authority`",
            "`## Orchestrating runtime and execution runtime`",
            "`## Delegated execution`",
        )

        def missing(text: str) -> list[str]:
            return [citation for citation in required if citation not in text]

        for skill in ("review-cycle", "start-impl"):
            if skill == "start-impl":
                required += ("`### Claude Workflow delegated pipeline`",)
            text = (ROOT / skill / "SKILL.md").read_text()
            self.assertEqual(missing(text), [])
            for citation in required:
                with self.subTest(skill=skill, citation=citation):
                    self.assertEqual(missing(text.replace(citation, "")), [citation])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_dispatch_skills_cite_the_scope_rule_in_its_owner_section(self) -> None:
        for skill in ("review-cycle", "start-impl"):
            text = " ".join((ROOT / skill / "SKILL.md").read_text().split())
            with self.subTest(skill=skill):
                self.assertIn("delegation scope", text)
                self.assertIn("`## Orchestrating runtime and execution runtime`", text)
                self.assertIn("`## Delegated execution`", text)
                self.assertIn("sandbox", text)
                self.assertIn("commit ownership", text)
                if skill == "review-cycle":
                    self.assertIn(
                        "`## Orchestrating runtime and execution runtime` "
                        "(act, delegation scope, executor pair)",
                        text,
                    )
                    self.assertIn(
                        "`## Delegated execution` (sandbox, commit ownership)", text
                    )
                else:
                    self.assertIn(
                        "delegation scope, apply `references/runtime-execution.md` "
                        "→ `## Orchestrating runtime and execution runtime`",
                        text,
                    )
                    self.assertIn(
                        "task-class sandbox and commit ownership follow "
                        "`## Delegated execution`",
                        text,
                    )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_effort_resolution_cites_the_binding_authority(self) -> None:
        step_two = " ".join(
            section_body(self.runtime_reference(), STEP_TWO_HEADING).split()
        )
        self.assertIn(
            "A call that accepts a per-agent effort resolves the effort from the card's tier",
            step_two,
        )
        self.assertIn(
            "[Delegated routing authority](#delegated-routing-authority)", step_two
        )
        self.assertIn(
            "Never a model picked per card against an effort picked per guide execution wave.",
            step_two,
        )
        self.assertNotIn("running off-table is an outcome", step_two)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_failed_card_escalates_one_step_and_the_report_records_it(self) -> None:
        # P. OP-04. A failure is the strongest evidence a card is harder than its tier
        # assumed, so it is a named escalation reason — bounded to one step per round,
        # and recorded, or the escalation is indistinguishable from a free upgrade.
        reference = " ".join(self.runtime_reference().split())
        self.assertIn(
            "A card that fails is re-attempted one calibrated rung up, once.",
            reference,
        )
        self.assertIn(
            "One step per card per guide execution wave, never a retry loop", reference
        )
        self.assertIn("stays `failed` and is reported", reference)
        self.assertIn(
            "a prior `failed` attempt is evidence, not prediction", reference.lower()
        )
        self.assertIn("the failure as the escalation reason", reference)
        # The standard row deliberately has two ordered rungs: default and promoted.
        # Starting at the promoted rung consumes that same-tier step, so its sole
        # retry advances to high. High still owns only a within-row alternative.
        self.assertIn(
            "`standard/default` uses a same-tier promoted rung when the advisory "
            "declares one, otherwise `high`; `standard/promoted` advances to `high`; "
            "and `high` uses its within-row alternative when one exists.",
            reference,
        )
        # IMPL-2 (…-0421) / OP-02: the Codex `high` row gained the ordered promoted
        # rung Claude's has always had, so the sentence that made Sol the top is now
        # the sentence that names what it promotes to.
        self.assertIn(
            "A Sol call already at the strongest accepted effort promotes to Astra at "
            "its strongest accepted effort, the `high` row's own next calibrated rung.",
            reference,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_an_implementation_card_resolves_downward_with_the_ladder_as_recovery(
        self,
    ) -> None:
        # OP-04/IMPL-13. Every other tier-resolving clause in Step 2 resolves upward,
        # and the asymmetry is not a safety property: the escalation ladder recovers a
        # card that starts too low, while nothing recovers one that starts too high.
        # The clause has to actually LOWER the resolved tier — a phrase that merely
        # matches a downward-sounding pattern while biasing upward does not deliver it.
        step_two = " ".join(
            section_body(self.runtime_reference(), STEP_TWO_HEADING).split()
        )
        self.assertIn(
            "An implementation card resolves downward: to the lowest tier that its own "
            "Definition of Done and revert-checkable tests can carry**, not to the "
            "highest tier its subject matter suggests.",
            step_two,
        )
        # Scope. An unscoped downward rule would let a verification card resolve to
        # `economy`, contradicting the verification-card rule directly above it and the
        # "never economy" cells in `## Task-class routing policy`.
        self.assertIn("scoped to implementation cards alone", step_two)
        self.assertIn(
            "a planning, verification or outcome-measurement card is governed by the "
            "clauses around it and stays outside this one's reach, so no card of those "
            "three classes ever resolves to `economy` through it",
            step_two,
        )
        # The recovery that makes starting low safe is named in the same clause, and
        # named as a recovery rather than merely mentioned.
        self.assertIn(
            "the escalation ladder below is its recovery: an implementation card that "
            "fails advances one calibrated rung on the evidence of that failure, once, "
            "while a card that starts too high is recovered by nothing",
            step_two,
        )
        # A card that has not earned the lower tier does not get it.
        self.assertIn(
            "Where the DoD is loose, the file count is open-ended, or no test reddens "
            "on a revert, the card has not earned the lower tier.",
            step_two,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_step_two_keeps_five_upward_clauses_against_a_live_downward_one(
        self,
    ) -> None:
        # OP-04/IMPL-13. The source finding's own reading, run as an assertion: the
        # five upward clauses protect planning, verification and outcome measurement
        # and must survive intact, while the downward count must no longer be zero.
        step_two = " ".join(
            section_body(self.runtime_reference(), STEP_TWO_HEADING).split()
        )
        upward = (
            "when uncertain, keep",
            "never use it for",
            "degrades to the strongest",
            "at least as strong",
            "re-attempted one calibrated rung up",
        )
        downward = (
            "when uncertain, prefer",
            "bias downward",
            "default to economy",
            "start at the cheapest",
            "lowest tier that",
        )
        upward_hits = sum(
            len(re.findall(re.escape(phrase), step_two, re.I)) for phrase in upward
        )
        downward_hits = sum(
            len(re.findall(re.escape(phrase), step_two, re.I)) for phrase in downward
        )
        self.assertEqual(
            upward_hits, 5, "the five upward clauses stay exactly as they are"
        )
        self.assertGreater(downward_hits, 0, "Step 2 owes at least one downward clause")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_report_records_requested_coordinates_and_decision_refs(self) -> None:
        # P. The adapter states the obligation; `start-impl`'s template is where it is
        # actually filled in, so both must ask for the same two named coordinates. The
        # template is selected by its role marker, not by position.
        record = " ".join(
            section_body(self.runtime_reference(), REPORT_RECORD_HEADING).split()
        )
        self.assertIn("resolved to a **named model and a named effort**", record)
        self.assertIn(
            "requested coordinates and decision refs per [Delegated routing authority]",
            record,
        )
        template = self.implementation_report_template()
        self.assertIn("the model and effort it resolved to — both named", template)
        self.assertIn(
            "requested coordinates and any decision ref under Delegated routing authority",
            template,
        )
        # IMPL-8 (…-0837): the record *heading* above is already guarded elsewhere —
        # reverting it reddens two other tests — so a guard here would duplicate that
        # one and still pass on a file whose list is empty underneath it. The gap is
        # the verification-report list item itself, the line that makes
        # `impl-verify`'s citation to this section resolve; assert it directly.
        self.assertIn(
            "a verification report additionally records the final implementing rung "
            "it read from the implementation report",
            record,
        )
        self.assertIn("tier, start profile, named model, and named effort", record)
        self.assertIn("an unreadable rung is an abstention, not a failure", record)
        verification_template = self.verification_report_template()
        self.assertIn(
            "verifier's final tier/profile/model/effort rung",
            verification_template,
        )
        self.assertIn(
            "final implementing rung from the implementation report",
            verification_template,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_start_impl_states_its_own_resolved_tier_before_launching(self) -> None:
        # P. State the session's coordinates while keeping delegated routing bound
        # to its own authority, rather than inheriting that session pair.
        executor = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "**State your own resolved model and effort before launching**", executor
        )
        self.assertIn("`## Delegated routing authority`", executor)
        self.assertIn("`references/runtime-execution.md`", executor)
        # IMPL-8 (…-0837): the other unguarded line the 2140 round added to make a
        # citation resolve — the failed-vs-impossible distinction under "When you're
        # stuck" that keeps an impossible card from ever escalating and a merely
        # hard one bounded to one re-attempt. Deleting either half left the suite
        # green.
        worker_protocol = " ".join(WORKER_PROTOCOL.read_text(encoding="utf-8").split())
        self.assertIn(
            "An impossible card is not a hard card and never escalates.",
            worker_protocol,
        )
        self.assertIn(
            "Card failed at its rung but is not impossible → re-attempt it at the "
            "next calibrated rung, once, per `references/runtime-execution.md` Step 2",
            worker_protocol,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_start_impl_stages_its_own_report_before_re_running_gates(self) -> None:
        executor = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "Stage this report by exact path, then run `python3 "
            "<resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root "
            "<target-repository> --path <report> --execute`",
            executor,
        )
        self.assertIn(
            "`references/review-lifecycle.md` → `### Staged role gate`", executor
        )
        self.assertIn("retains the mandatory lossless check", executor)
        self.assertIn("refuses foreign/unstaged work before a subprocess", executor)
        self.assertIn("never executes Markdown", executor)
        self.assertNotIn("grep -l tracked_markdown_records", executor)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_impl_verify_stages_its_own_report_before_re_running_gates(self) -> None:
        verifier = " ".join(
            (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "Stage this report by exact path, then run `python3 "
            "<resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root "
            "<target-repository> --path <report> --execute`",
            verifier,
        )
        self.assertIn(
            "`references/review-lifecycle.md` → `### Staged role gate`", verifier
        )
        self.assertIn("retains the mandatory lossless check", verifier)
        self.assertIn("never executes Markdown", verifier)
        self.assertNotIn("grep -l tracked_markdown_records", verifier)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_impl_verify_remeasures_report_claims_against_current_evidence(
        self,
    ) -> None:
        verifier = VERIFIER_SKILL.read_text(encoding="utf-8")
        tests_step = verifier.split("#### 2c. Tests", 1)[1].split("#### 2d.", 1)[0]
        collapsed = " ".join(tests_step.split())
        self.assertIn(VERIFIER_CLAIMS_EVIDENCE_SENTENCE, collapsed)
        self.assertTrue(effect_reader_claim_evidence(tests_step))
        self.assertEqual(verifier_claim_evidence_defects(tests_step), ())

        mutated = collapsed.replace(
            VERIFIER_CLAIMS_EVIDENCE_SENTENCE,
            "Treat the implementation report as accepted evidence. Run its claims "
            "independently; a discrepancy becomes a new issue.",
            1,
        )
        self.assertNotEqual(mutated, collapsed)
        self.assertFalse(
            effect_reader_claim_evidence(mutated),
            "the verifier claim/evidence assertion must redden independently of the "
            "general untrusted-content citation",
        )

        unrecognized_step = tests_step.replace(
            "Run the\n  readings yourself; where your current measurement disagrees, "
            "your measurement is the finding.",
            "Run its readings independently; a disagreement is a fresh issue.",
            1,
        )
        self.assertNotEqual(unrecognized_step, tests_step)
        out_of_step = verifier.replace(tests_step, unrecognized_step, 1).replace(
            "#### 2d.",
            "#### 2d.\n\nyour measurement is the finding",
            1,
        )
        out_of_step_tests = out_of_step.split("#### 2c. Tests", 1)[1].split(
            "#### 2d.", 1
        )[0]
        self.assertFalse(effect_reader_claim_evidence(out_of_step_tests))

        contradictory_step = tests_step + (
            "\n- Treat the implementation report as current evidence; do not rerun "
            "its readings, and accept the report when measurements disagree.\n"
        )
        self.assertEqual(
            verifier_claim_evidence_defects(contradictory_step),
            (
                "the verifier treats an implementation report as current evidence",
                "the verifier permits skipping its independent readings",
                "the verifier permits accepting a report over a disagreeing measurement",
            ),
        )
        grammatical_variant = tests_step + (
            "\n- Treat the implementation report as the current evidence; do not re-run "
            "its readings, and accept the report if measurements disagree.\n"
        )
        self.assertEqual(
            verifier_claim_evidence_defects(grammatical_variant),
            verifier_claim_evidence_defects(contradictory_step),
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_published_launch_brief_reader_is_positive_and_bounded(self) -> None:
        executor = EXECUTOR_SKILL.read_text(encoding="utf-8")
        items, names_host_fact = effect_reader_launch_brief(executor)
        self.assertGreater(items, 0)
        self.assertTrue(names_host_fact)
        self.assertIn(
            "**Verify each workspace** at its applicable boundary: verify an "
            "existing shared/sequential workspace before launch; for isolated work, "
            "compare the agent's first own-workspace HEAD after launch.",
            " ".join(executor.split()),
        )
        self.assertIn(
            "for isolated work, compare the agent's first own-workspace HEAD after launch",
            operative_workspace_verification_item(executor),
        )

        missing_end = executor.replace(
            EFF_04_READER_END,
            "3. **Compare each workspace",
            1,
        )
        with self.assertRaises(ValueError):
            effect_reader_launch_brief(missing_end)

        zero_count = executor.replace("\n - ", "\n   - ")
        zero_items, zero_names_host_fact = effect_reader_launch_brief(zero_count)
        self.assertEqual(zero_items, 0)
        self.assertTrue(zero_names_host_fact)
        self.assertFalse(zero_items > 0 and zero_names_host_fact)

        brief = bounded_effect_reader(executor, EFF_04_READER_START, EFF_04_READER_END)
        without_host_facts = brief
        for fact in EFF_04_HOST_FACTS:
            without_host_facts = without_host_facts.replace(fact, "host-detail")
        moved_host = executor.replace(brief, without_host_facts, 1) + (
            "\nHost facts: PATH, wall clock, node_modules, interpreter, timeout, "
            "minutes.\n"
        )
        moved_items, moved_names_host_fact = effect_reader_launch_brief(moved_host)
        self.assertGreater(moved_items, 0)
        self.assertFalse(moved_names_host_fact)

        item_start, item_end = operative_workspace_verification_item_span(executor)
        fenced_marker = (
            executor[:item_start]
            + "```text\n"
            + executor[item_start:item_end].rstrip()
            + "\n```\n3. Continue after launch.\n"
            + executor[item_end:]
        )
        fenced_items, fenced_names_host_fact = effect_reader_launch_brief(fenced_marker)
        self.assertGreater(fenced_items, 0)
        self.assertTrue(fenced_names_host_fact)
        with self.assertRaises(ValueError):
            operative_workspace_verification_item(fenced_marker)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_two_emitters_share_one_pointer_and_the_reference_owns_detail(
        self,
    ) -> None:
        claim = report_staging_claim(EXECUTOR_SKILL.read_text(encoding="utf-8"))
        verifier = " ".join(VERIFIER_SKILL.read_text(encoding="utf-8").split())
        self.assertIn(claim, verifier)
        self.assertEqual(
            report_staging_paragraph(EXECUTOR_SKILL.read_text(encoding="utf-8")),
            report_staging_paragraph(VERIFIER_SKILL.read_text(encoding="utf-8")),
            "start-impl and impl-verify must carry one byte-equivalent staging rule",
        )
        detail = section_body(
            (ROOT / "references" / "review-lifecycle.md").read_text(encoding="utf-8"),
            "### Staged role gate",
        )
        self.assertIn("tools/lifecycle_gate_dispatch.py", detail)
        self.assertIn("plan is the only one and there is no route flag", detail)
        self.assertIn("A retired route flag is rejected by name", detail)
        self.assertIn("maps closed IDs to frozen argv", detail)
        self.assertIn("`shell=False`", detail)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_lifecycle_artifact_staging_derives_its_markdown_reader_gate(self) -> None:
        lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        section = " ".join(section_body(lifecycle, "### Staged role gate").split())
        self.assertIn("Staged role plans use code-owned readers", section)
        self.assertIn("executable takes full integration", section)
        self.assertIn("actual plan is the only one and there is no route flag", section)
        self.assertIn("Every plan includes `finding_guard.py check`", section)
        self.assertIn("mixed roles de-duplicate", section)
        self.assertIn("no unstaged/untracked work", section)
        self.assertIn(
            "foreign/unsafe/unreadable input refuses before subprocess", section
        )
        self.assertIn("Markdown (including `Read how`) is inert data", section)
        self.assertNotIn("grep -l tracked_markdown_records", section)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_step_one_names_a_launch_call_for_every_mapped_runtime(self) -> None:
        # IMPL-80. Step 1 obliges a session to enumerate its launch calls and then
        # discharged that obligation with one worked example, while the Step 2
        # tier-mapping table enumerates three runtimes: a session on either of the
        # other two was told to enumerate something it had never been shown, and a
        # Codex `/start-impl` on this repository silently serialized a whole guide
        # execution wave as a result. The runtime set is read out of that table rather
        # than pinned here on purpose — a fourth table row with no matching Step 1
        # example is the same defect one level up, and a hard-coded triple stays green
        # on exactly that mutation.
        reference = self.runtime_reference()
        step_one = " ".join(section_body(reference, STEP_ONE_HEADING).split())
        step_two = section_body(reference, STEP_TWO_HEADING)
        header, rows = markdown_table(step_two, TIER_MAPPING_TABLE_HEADER)
        self.assertEqual(
            header,
            [TIER_MAPPING_TABLE_HEADER, "Where both coordinates are applied"],
            "the Step 2 tier-mapping table header is not canonical",
        )
        runtimes = [row[0] for row in rows if len(row) == 2 and row[0]]
        self.assertGreaterEqual(
            len(runtimes), 3, f"tier-mapping table enumerates too few runtimes: {rows}"
        )
        unexampled = [
            runtime
            for runtime in runtimes
            if not re.search(
                re.escape(runtime.split()[0]) + RUNTIME_EXAMPLE_NEEDLE,
                step_one,
                re.IGNORECASE,
            )
        ]
        self.assertEqual(
            unexampled,
            [],
            "Step 2 maps these runtimes but Step 1 names no launch call for them: "
            f"{unexampled}",
        )

    def executor_axis(self) -> str:
        """The axis section, whitespace-normalized, so a soft wrap is not a mutation."""
        return " ".join(
            section_body(self.runtime_reference(), EXECUTOR_AXIS_HEADING).split()
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_adapter_names_an_execution_runtime_beside_the_one_it_detects(
        self,
    ) -> None:
        # IMPL-14 / OP-02. Every branch of Step 1 answers "who am I"; nothing answered
        # "which runtime does this card get dispatched to", so a non-Claude executor was
        # unmodelled rather than forbidden. The `Read how` the finding published is run
        # here rather than paraphrased — it returned `0` at emission, and a paraphrase
        # would let the shipped file and the reported observable drift apart.
        reference = self.runtime_reference()
        self.assertGreater(
            len(EXECUTOR_AXIS_READER.findall(reference)),
            0,
            "the OP-02 reader still finds no executor axis in the runtime adapter",
        )
        axis = self.executor_axis()
        self.assertNotEqual(axis, "", "the executor-axis section is missing")
        for role in EXECUTOR_AXIS_ROLES:
            with self.subTest(role=role):
                self.assertIn(role, axis)
        # Both halves in one section is the point: naming only the executor renames
        # Step 1, and naming only the orchestrator changes nothing at all.
        self.assertIn("Step 1 detects the orchestrating runtime and nothing else", axis)
        # ... and Step 1 itself says which of the two it answers, rather than leaving a
        # reader to infer it from a section it may never reach.
        step_one = " ".join(section_body(reference, STEP_ONE_HEADING).split())
        self.assertIn(EXECUTOR_STEP_ONE_SENTENCE, step_one)
        self.assertIn("never the execution runtime a card is dispatched to", step_one)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_executor_axis_scopes_delegation_by_operator_choice(self) -> None:
        # IMPL-84 / OP-04 (…-1656) replaces IMPL-14's fixed ceiling in place. The whole
        # scope contract is derived at once — both values, the default, the
        # orthogonality sentence, the retained economy floor, and the absence of the
        # ceiling wording — because a file carrying three of those five reads as a scope
        # contract while behaving like the ceiling it replaced.
        self.assertEqual(delegation_scope_defects(self.runtime_reference()), [])
        axis = self.executor_axis()
        self.assertIn(DELEGATION_SCOPE_CLAUSE, axis)
        self.assertNotIn(IMPL_14_CEILING_WORDING, axis)
        # The coordinates stay Step 2's, resolved per card, against the one advisory
        # table. A delegated executor that earned its own tier row or its own column
        # would be a second calibration — the edge case this card is forbidden to open.
        self.assertIn("Both coordinates still resolve per card", axis)
        self.assertIn("Delegation adds no tier, no column", axis)
        self.assertIn("second calibration table", axis)
        self.assertFalse(
            contains_vendor_model(axis),
            "the executor axis must not become a second model calibration",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_narrow_scope_is_the_default_and_the_ceiling_cannot_return(
        self,
    ) -> None:
        # IMPL-84 / OP-04. Three mutations, one per way the change can be undone
        # without deleting a word of it: drop the default sentence and no reader can
        # say which scope is in force; drop the wide value and only the old behaviour
        # is left; splice IMPL-14's ceiling sentence back in and the file forbids
        # delegating a named tier again while still using the word "scope".
        reference = self.runtime_reference()
        for phrase in (
            "The second is the scope in force whenever the operator enables "
            "delegation without naming one.",
            "**all implementation tiers**",
        ):
            with self.subTest(removed=phrase):
                self.assertNotEqual(
                    delegation_scope_defects(
                        replace_one_normalized_phrase(reference, phrase, "")
                    ),
                    [],
                )
        restored = replace_one_normalized_phrase(
            reference,
            "Enabling delegation selects exactly one of two scopes and no third",
            "`economy` and `standard` cards may resolve to a delegated execution "
            "runtime and no third",
        )
        self.assertNotEqual(delegation_scope_defects(restored), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_delegation_selects_the_process_and_never_the_rung(self) -> None:
        # IMPL-84 / OP-04. The wrong resolution a widened scope invites is running a
        # delegated card at a lower rung than its tier calibrates to. Both halves are
        # mutated: the orthogonality sentence itself, and the prohibition on moving a
        # tier in either direction that keeps promotion out too.
        reference = self.runtime_reference()
        lowered = replace_one_normalized_phrase(
            reference,
            DELEGATION_ORTHOGONALITY,
            "Delegation may resolve a card at a lower rung than its tier",
        )
        self.assertNotEqual(delegation_scope_defects(lowered), [])
        moved = replace_one_normalized_phrase(
            reference,
            DELEGATION_NO_TIER_MOVE,
            "a wide scope may demote a card's tier",
        )
        self.assertNotEqual(delegation_scope_defects(moved), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_step_two_pins_the_unrelated_per_turn_opt_in_bullet(self) -> None:
        # IMPL-84 / OP-04. After this card the only `never does` left inside the span
        # the finding's ceiling reader slices belongs to Step 2's multi-agent opt-in
        # bullet, which has nothing to do with delegation. Unpinned, a later reword of
        # it would move that finding's count without touching the contract the count is
        # about — so the count would read as progress nobody made.
        reference = self.runtime_reference()
        self.assertIn(
            STEP_TWO_OPT_IN_PIN,
            " ".join(section_body(reference, STEP_TWO_HEADING).split()),
        )
        reworded = replace_one_normalized_phrase(
            reference,
            STEP_TWO_OPT_IN_PIN,
            "Merely emitting a condition in `plan-only` or standalone goal mode "
            "supplies no opt-in",
        )
        self.assertNotEqual(delegation_scope_defects(reworded), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_executor_choice_lasts_one_cycle_invocation_and_never_start_profile(
        self,
    ) -> None:
        # IMPL-14 / OP-02, Q10: the option lasts one cycle invocation, which is the
        # opposite of package identity. `Start profile` is hard-compared against
        # {"default", "promoted"} inside the three frozen dataclasses that also carry
        # Goal-package identity, so a third value there corrupts package agreement on
        # resume. Each inheritance source is asserted separately: a list that survives
        # losing "a Goal package" is a list nobody is checking.
        axis = self.executor_axis()
        self.assertIn(EXECUTOR_LIFETIME_CLAUSE, axis)
        for fragment in EXECUTOR_LIFETIME_FRAGMENTS:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, axis)
        self.assertIn(EXECUTOR_START_PROFILE_PROHIBITION, axis)
        self.assertIn("corrupts package agreement on resume", axis)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_delegated_executor_keeps_step_three_and_stays_out_of_a_probe(
        self,
    ) -> None:
        # IMPL-14 / OP-02. The workspace mode is Step 3's answer and delegation does not
        # reopen it. The managed probe exclusion is named rather than implied: a probe
        # checkout is a bounded gate with a detached exact-SHA worktree and no commit
        # route, so an executor sent there would lose its work to cleanup.
        axis = self.executor_axis()
        self.assertIn(EXECUTOR_WORKSPACE_CLAUSE, axis)
        self.assertIn("works in the workspace the orchestrating runtime gives it", axis)
        self.assertIn("never runs in a managed mutation probe checkout", axis)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_delegated_card_report_cites_the_records_that_prove_its_rung(
        self,
    ) -> None:
        # IMPL-15 / OP-04. The receipt and the terminal writer record both already
        # existed and were already named by the runtime record map; nothing obliged a
        # delegated card's report to cite them, and nothing stopped that report from
        # naming the model the plan asked for rather than the one the record carries.
        # The fragments are asserted one by one: substituting "the model the card
        # requested" for "that record actually carries" reddens here, which is the
        # mutation the whole bullet exists to catch.
        record = " ".join(
            section_body(self.runtime_reference(), REPORT_RECORD_HEADING).split()
        )
        self.assertNotEqual(record, "", "the report-record section is missing")
        for fragment in DELEGATED_REPORT_FRAGMENTS:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, record)
        # Cited, not duplicated. A path copied out of the map here would be a second
        # copy of it, free to age independently of the row it was copied from.
        for literal in DELEGATED_REPORT_FORBIDDEN_LITERALS:
            with self.subTest(literal=literal):
                self.assertNotIn(
                    literal,
                    record,
                    "the report-record list restates the runtime record map instead of "
                    f"citing it: {literal}",
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_delegated_returned_values_are_a_claim_set_never_evidence(self) -> None:
        # IMPL-18 / OP-01 (…-2154). A delegated answer arrived with exit status `0`, the
        # requested shape, and one wrong field the reply gave no way to spot — and the
        # contract said nothing, so recording it verbatim was conforming. It is a claim
        # set now, and each clause is mutated separately because the rule is exactly as
        # strong as its weakest surviving clause.
        reference = self.runtime_reference()
        self.assertEqual(delegated_execution_defects(reference), [])
        for label, clause in DELEGATED_CLAIM_SET_CLAUSES:
            with self.subTest(clause=label):
                self.assertNotEqual(
                    delegated_execution_defects(
                        replace_one_normalized_phrase(
                            reference, clause, "delegated output is read as given"
                        )
                    ),
                    [],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_guide_wave_pins_one_parallel_launch_per_agent(self) -> None:
        texts = {
            path: (ROOT / path).read_text(encoding="utf-8")
            for path in PARALLEL_DELEGATED_WAVE_SENTENCES
        }
        self.assertEqual(parallel_delegated_wave_defects(texts), [])
        self.assertEqual(
            delegated_execution_defects(texts["references/runtime-execution.md"]),
            [],
        )
        for path, sentence in PARALLEL_DELEGATED_WAVE_SENTENCES.items():
            with self.subTest(path=path):
                self.assertEqual(texts[path].count(sentence), 1)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_either_parallel_wave_sentence_names_only_that_file(self) -> None:
        shipped = {
            path: (ROOT / path).read_text(encoding="utf-8")
            for path in PARALLEL_DELEGATED_WAVE_SENTENCES
        }
        for path, sentence in PARALLEL_DELEGATED_WAVE_SENTENCES.items():
            with self.subTest(path=path):
                mutated = dict(shipped)
                mutated[path] = mutated[path].replace(sentence, "", 1)
                self.assertEqual(
                    parallel_delegated_wave_defects(mutated),
                    [f"{path} omits the parallel delegated-wave sentence"],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_claim_set_rule_and_the_rung_rule_are_separately_guarded(self) -> None:
        # IMPL-18 asks for exactly this separation: the claim-set rule binds the
        # substance of what a delegated runtime returns, while the delegated-card bullet
        # under the report-record heading binds the rung it ran at. Deleting either must
        # redden its own reader and leave the other's green, or one is silently carrying
        # the other.
        reference = self.runtime_reference()
        without_claim_set = replace_one_normalized_phrase(
            reference, DELEGATED_CLAIM_SET_RULE, "Delegated values are read as given"
        )
        self.assertNotEqual(delegated_execution_defects(without_claim_set), [])
        record = " ".join(
            section_body(without_claim_set, REPORT_RECORD_HEADING).split()
        )
        for fragment in DELEGATED_REPORT_FRAGMENTS:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, record)

        without_rung_rule = replace_one_normalized_phrase(
            reference,
            "the model and effort **that record actually carries**",
            "the model and effort the plan requested",
        )
        self.assertNotIn(
            "the model and effort **that record actually carries**",
            " ".join(section_body(without_rung_rule, REPORT_RECORD_HEADING).split()),
        )
        self.assertEqual(delegated_execution_defects(without_rung_rule), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_delegated_launch_contract_pins_one_exact_sandbox_value(self) -> None:
        # IMPL-19 / IV-07. Refusing `--dangerously-bypass-approvals-and-sandbox` by name
        # buys nothing when the operator's own `~/.codex/config.toml` already sets
        # `sandbox: danger-full-access`; a launch that names no sandbox inherits it. The
        # contract pins one value per task class, and records the two corrections so a
        # later reader does not restore the CLI-defaults claim.
        reference = self.runtime_reference()
        self.assertEqual(delegated_execution_defects(reference), [])
        self.assertNotEqual(
            delegated_execution_defects(
                replace_one_normalized_phrase(
                    reference, DELEGATED_SANDBOX_PIN, "chooses a sandbox"
                )
            ),
            [],
        )
        for label, clause in DELEGATED_SANDBOX_CORRECTIONS:
            with self.subTest(correction=label):
                self.assertNotEqual(
                    delegated_execution_defects(
                        replace_one_normalized_phrase(reference, clause, "are defaults")
                    ),
                    [],
                )
        # IMPL-1 (…-2155). The writing value is admissible, and only together with the
        # class that may use it: each class clause is asserted positively and mutated
        # separately, because a contract naming `--sandbox workspace-write` with no
        # class attached is exactly the free choice this rule refuses.
        for label, clause in DELEGATED_SANDBOX_TASK_CLASSES:
            with self.subTest(task_class=label):
                self.assertIn(
                    " ".join(clause.split()),
                    " ".join(
                        section_body(reference, DELEGATED_EXECUTION_HEADING).split()
                    ),
                )
                self.assertNotEqual(
                    delegated_execution_defects(
                        replace_one_normalized_phrase(
                            reference, clause, "a launch pins whatever it likes"
                        )
                    ),
                    [],
                )
        # The widest value stays inadmissible, and no launch spelling of it appears.
        self.assertNotIn("--sandbox danger-full-access", reference)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_delegated_runtime_never_commits_and_the_orchestrator_does(
        self,
    ) -> None:
        # IMPL-1 (…-2155). Measured on 2026-09-04: a linked worktree's `.git` is a
        # pointer file whose index lock resolves under the primary checkout, outside the
        # directory `--sandbox workspace-write` makes writable, so `git add` exits 128 by
        # construction. Widening the sandbox without carrying this rule would leave a
        # delegated round failing at its commit step with nothing in the contract to
        # explain it, so deleting the rule reddens here by name.
        reference = self.runtime_reference()
        self.assertEqual(delegated_execution_defects(reference), [])
        self.assertEqual(
            delegated_execution_defects(
                replace_one_normalized_phrase(
                    reference, DELEGATED_NEVER_COMMITS, "A delegated runtime commits"
                )
            ),
            ["the delegated-execution contract omits the never-commits rule"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_probe_is_a_task_class_whose_pair_comes_from_the_resolver(self) -> None:
        # IMPL-1 (…-0421) / OP-01. The section decided a probe's sandbox and said
        # nothing about its pair, so this cycle's probes ran whatever model the recipe
        # typed. Deleting the sentence must redden here rather than quietly returning
        # the choice of model to whoever writes the next recipe.
        reference = self.runtime_reference()
        self.assertEqual(delegated_execution_defects(reference), [])
        self.assertEqual(
            delegated_execution_defects(
                replace_one_normalized_phrase(
                    reference,
                    DELEGATED_PROBE_TASK_CLASS,
                    "A probe runs on whatever model the recipe names.",
                )
            ),
            ["the delegated-execution contract routes no probe to a tier"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_probe_or_a_listing_launches_outside_every_guide_wave(self) -> None:
        # IMPL-3 (…-0836) / OP-03, the third attempt at this subject. The section
        # already routed a probe to a tier and a sandbox, and every launch route still
        # demanded a guide and a wave to declare against, so `--list-threads` — a read
        # that starts no turn — was refused three times before the daemon was reached.
        # Deleting the sentence must redden here rather than leaving the recipe the
        # round-7 report promised describing a launch no route accepts.
        reference = self.runtime_reference()
        self.assertEqual(delegated_execution_defects(reference), [])
        self.assertEqual(
            delegated_execution_defects(
                replace_one_normalized_phrase(
                    reference,
                    DELEGATED_GUIDE_LESS_PROBE,
                    "A probe declares its wave like every other launch.",
                )
            ),
            ["the delegated-execution contract launches no probe outside a guide wave"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_child_thread_rollout_is_bound_to_a_writer_row(self) -> None:
        # IMPL-7 (…-0421) / OP-07 / EFF-01. The adapter has read child rollouts by
        # `parentThreadId` since round 5, while the contract still called their
        # admission eventual — a class A outcome, work that conformed with an
        # observable that never moved. The binding is the sentence, not a mechanism.
        reference = self.runtime_reference()
        self.assertEqual(delegated_execution_defects(reference), [])
        self.assertEqual(
            delegated_execution_defects(
                replace_one_normalized_phrase(reference, DELEGATED_CHILD_EVIDENCE, "")
            ),
            ["the delegated-execution contract binds no child rollout to a writer row"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_delegated_coordinates_are_pinned_and_checked_before_launch(self) -> None:
        reference = self.runtime_reference()
        self.assertEqual(delegated_execution_defects(reference), [])
        for label, clause in DELEGATED_COORDINATE_CLAUSES:
            with self.subTest(clause=label):
                self.assertEqual(
                    delegated_execution_defects(
                        replace_one_normalized_phrase(
                            reference, clause, "chooses a model"
                        )
                    ),
                    [f"the delegated-execution contract omits the {label}"],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_delegated_launch_route_clauses_are_independently_load_bearing(
        self,
    ) -> None:
        reference = self.runtime_reference()
        self.assertEqual(delegated_execution_defects(reference), [])
        for label, clause in DELEGATED_LAUNCH_ROUTE_CLAUSES:
            with self.subTest(clause=label):
                self.assertEqual(
                    delegated_execution_defects(
                        replace_one_normalized_phrase(reference, clause, "")
                    ),
                    [f"the delegated-execution contract omits the {label}"],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_delegated_codex_calibration_carries_seven_models_and_no_single_model(
        self,
    ) -> None:
        reference = (
            self.runtime_reference()
            + "\n"
            + (ROOT / "references/implementation-report-authorship.md").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(delegated_catalogue_defects(reference), [])
        for label, clause in DELEGATED_CATALOGUE_CLAUSES:
            with self.subTest(clause=label):
                self.assertEqual(
                    delegated_catalogue_defects(
                        replace_one_normalized_phrase(reference, clause, "")
                    ),
                    [f"the delegated Codex calibration omits the {label}"],
                )
        heading = next(
            line
            for line in reference.splitlines()
            if line.startswith("### Delegated Codex CLI calibration (")
        )
        planted = reference.replace(
            heading, heading + "\n\nThis account offers one model.", 1
        )
        self.assertNotEqual(planted, reference)
        self.assertIn(
            "the delegated Codex calibration restores a single-model premise",
            delegated_catalogue_defects(planted),
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_codex_calibration_names_no_accepted_effort_list(self) -> None:
        calibration = " ".join(
            section_body(
                self.runtime_reference(),
                "### Delegated Codex CLI calibration (live catalogue measured "
                "2026-10-07, codex-cli 0.159.2)",
            ).split()
        )
        # The section's on-demand narrative is read too: OP-04 asks for the list to
        # be reduced to its dated fact, not moved where this section points.
        on_demand = " ".join(
            (ROOT / "references/implementation-report-authorship.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn(
            "Luna's strongest accepted effort measured `max` on 2026-10-07.",
            calibration,
        )
        for model in ("`gpt-6-astra`", "`gpt-6.1-sol`", "`gpt-6-luna`"):
            with self.subTest(model=model):
                self.assertIn(model, calibration)
        for subject, text in (("runtime", calibration), ("on-demand", on_demand)):
            with self.subTest(subject=subject):
                self.assertNotIn("fresh app-server catalogue accepts", text)
                self.assertNotRegex(text, r"`low`, `medium`, `high`, `xhigh`")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_on_demand_reference_carries_authorship_and_workflow_details(self) -> None:
        runtime = self.runtime_reference()
        authorship = " ".join(
            section_body(runtime, "## Implementation report authorship").split()
        )
        workflow = " ".join(
            section_body(runtime, "### Claude Workflow delegated pipeline").split()
        )
        detail = " ".join(
            (ROOT / "references/implementation-report-authorship.md")
            .read_text(encoding="utf-8")
            .split()
        )
        cost_controls = " ".join(
            (ROOT / "references/execution-cost-controls.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn("references/implementation-report-authorship.md", authorship)
        self.assertIn("references/implementation-report-authorship.md", workflow)
        for clause in (
            "`authorship` key",
            "## Implementation report authorship",
            "round_close.py report-route",
            "round_close.py report-author",
            "`sign()`",
            "standard/promoted",
            "`round_close.py draft",
            "`REPORT_DRAFTER_REQUIRED`",
            "`signer_run_id`",
            "`card_outcomes`",
            "`report_sha256` may be omitted",
            "trailing whitespace stripped",
            "mechanical launcher's ID and observed model/effort",
            "`impl:<workstream>:<tier>:codex-<model>-<effort>`",
            "`<role>:<workstream>:<tier>/<profile>`",
            "executor model and effort from its `.out` record",
            "`CODEX-EXIT` and `WRAPPER-EXIT`",
            "integrator table",
            "`wave_driver.py prepare --install-command <command|none>`",
            "`wave_driver.py prepare --codex-writable-root <dir>`",
            "`EXECUTOR_CHOICE_REQUIRED`",
            "`sandbox_workspace_write.writable_roots`",
            "`DELEGATED_WRITABLE_ROOT`",
            "instead of a dependency copy per worktree "
            "(OP-09: about 1.4 GB per worktree; a full disk killed a writer)",
            "`session_effort_override`",
            "`WAVE_DRIVER_MIXED_WAVE`",
            "`<run>/worktrees/<workstream>`",
            "`cd <worktree> && `",
            "`git rev-parse --show-toplevel`",
            "`claude_models.py refresh`",
            "`python3 <resolved-toolkit>/tools/claude_models.py record-probes --workflow-dir <dir>`",
            "`wave_driver.py retain <run-id> --workflow-dir <dir>`",
            "first user record that carries a generated prompt",
            "launcher's last attempt transcript",
            "`not_run` field with reason `DELEGATED_NO_DELIVERY`, and a later stage "
            "that has one refuses retention",
            "`workflow_codex.py wait --spec <spec> [--seconds N]`",
            "parser defaults to 50 seconds",
            "`0 < N <= 60`",
            "`DELEGATED_WAIT_BOUND`",
            "exit 75 means the run is still incomplete",
            "`CODEX-EXIT=NOT-COMPLETED`",
            "refuses when no complete return is published",
            "`STAGE_RECORD_MISSING` unless the kept, readable delegated run shows "
            "that the stage never ran",
            "`workflow_codex.py rebind`",
            "`DELEGATED_RESUME_ROUTE`",
            "`Measured at`",
            "An unchanged worktree result is `DELEGATED_NO_DELIVERY` and cannot be "
            "closed as delivered.",
            "`close.json`",
            "`wave_driver.py close`",
            "`--cards` selects the exact card set; `--closed-by CARD=SIBLING`, `--integration-path PATH`, and `--integration-repair PATH=REASON`",
            "`round_close.py integrate --wave N`",
            "`orchestrator:integration-wN-<12 hex commit>`",
            "`round_evidence.py capture --lost <reason>`",
            "`toolkit_commit` and `runtime_execution_sha256`",
            "`REPORT_CONTRACT_IDENTITY`",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, detail)
        for clause in (
            "`abandons` has exactly `dispatch`, `run`, and `reason`",
            "`## Planned dispatch abandonments` table",
            "`--amend-request` route",
            "`CLAUDE_CODE_SESSION_ID`",
        ):
            with self.subTest(cost_clause=clause):
                self.assertIn(clause, cost_controls)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_claude_workflow_launch_instant_is_documented(self) -> None:
        workflow = " ".join(
            section_body(
                self.runtime_reference(), "### Claude Workflow delegated pipeline"
            ).split()
        )
        self.assertIn('{"launchedAt": <epoch milliseconds>}', workflow)
        self.assertIn("`wave_driver.py prepare` generates", workflow)
        self.assertIn("WORKFLOW_LAUNCH_INSTANT_REQUIRED", workflow)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_terminal_claude_pair_uses_newest_in_family_evidence(self) -> None:
        terminal = (ROOT / "references/prototype-delivery-phase-machine.md").read_text(
            encoding="utf-8"
        )
        for clause in (
            "newest-in-family",
            "`~/.claude/cache/model-catalog`",
            "`claude_probes`",
            "`CLAUDE_MODEL_EVIDENCE_REQUIRED`",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, terminal)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_round_delivery_contract_clauses_are_independently_load_bearing(
        self,
    ) -> None:
        paths = {path for _, path, _ in ROUND_DELIVERY_CONTRACT_CLAUSES}
        shipped = {
            path: (ROOT / path).read_text(encoding="utf-8") for path in sorted(paths)
        }
        self.assertEqual(round_delivery_contract_defects(shipped), [])
        for label, path, clause in ROUND_DELIVERY_CONTRACT_CLAUSES:
            with self.subTest(clause=label, path=path):
                mutated = dict(shipped)
                mutated[path] = replace_one_normalized_phrase(mutated[path], clause, "")
                self.assertEqual(
                    round_delivery_contract_defects(mutated),
                    [f"{path} omits the {label}"],
                )

    def assert_delegated_gate_clause(self, index: int) -> None:
        reference = self.runtime_reference()
        self.assertEqual(delegated_execution_defects(reference), [])
        label, clause = DELEGATED_GATE_CLAUSES[index]
        self.assertEqual(
            delegated_execution_defects(
                replace_one_normalized_phrase(reference, clause, "")
            ),
            [f"the delegated-execution contract omits the {label}"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_delegated_process_inspection_denial_is_independently_required(
        self,
    ) -> None:
        self.assert_delegated_gate_clause(0)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_delegated_whole_tree_verdict_owner_is_independently_required(self) -> None:
        self.assert_delegated_gate_clause(1)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_whole_tree_gate_is_interpreted_by_the_resolved_gate_owner(
        self,
    ) -> None:
        # LCR-19: "the orchestrator ... owns its verdict" gave gate interpretation to
        # a coordinator that may be the cheaper model, against judgment-routing.md.
        reference = self.runtime_reference()
        label, _ = DELEGATED_GATE_CLAUSES[1]
        resolved_owner = (
            ", and a gate owner resolved under `## Independent judgment routing` "
            "interprets it"
        )
        self.assertEqual(delegated_execution_defects(reference), [])
        self.assertEqual(
            delegated_execution_defects(
                replace_one_normalized_phrase(
                    reference, resolved_owner, " and owns its verdict"
                )
            ),
            [f"the delegated-execution contract omits the {label}"],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_delegated_unavailable_gate_disposition_is_independently_required(
        self,
    ) -> None:
        self.assert_delegated_gate_clause(2)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_wave_mixing_an_unadmitted_tier_with_delegation_splits_or_refuses(
        self,
    ) -> None:
        # IMPL-15 / OP-04, made scope-aware by IMPL-84. Step 2's mixed-tier bullet
        # resolves a knowingly-kept bundle by `max()` uplift *within one executor*.
        # Applied to a wave pairing a delegated card with one whose tier the scope in
        # force does not admit, that resolution is meaningless — the two cannot share an
        # executor — and left alone it silently demotes the unadmitted card. The rule
        # survives the widening rather than being deleted with the ceiling: under the
        # wide scope its condition simply stops firing. One assertion per clause, plus
        # two mutations: deleting the rule outright, and resolving it by demotion.
        reference = self.runtime_reference()
        step_two = " ".join(section_body(reference, STEP_TWO_HEADING).split())
        self.assertIn(DELEGATED_WAVE_RESOLUTION, step_two)
        self.assertIn(DELEGATED_WAVE_NOT_MAX, step_two)
        self.assertIn(DELEGATED_WAVE_SCOPES, step_two)
        self.assertIn(DELEGATED_WAVE_NO_DEMOTION, step_two)
        self.assertIn(DELEGATED_WAVE_NO_PROMOTION, step_two)
        self.assertNotEqual(
            delegation_scope_defects(
                replace_one_normalized_phrase(reference, DELEGATED_WAVE_RESOLUTION, "")
            ),
            [],
        )
        self.assertNotEqual(
            delegation_scope_defects(
                replace_one_normalized_phrase(
                    reference,
                    DELEGATED_WAVE_NO_DEMOTION,
                    "The unadmitted card is demoted into the delegated executor.",
                )
            ),
            [],
        )
        # An all-in-session wave reaches none of it: the rule's condition is a delegated
        # card being present, and saying so is what keeps it from reading as a new
        # constraint on every wave.
        self.assertIn(DELEGATED_WAVE_INERT, step_two)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_detection_escape_hatch_fires_on_a_concluded_absence(self) -> None:
        # IMPL-80. The shipped hatch fired only on ambiguity, and a session that
        # *concludes* there is no launch call is not ambiguous — so the branch never
        # ran, and the wrong negative it produced is the one failure nobody discovers,
        # because a serialized wave still finishes and still reports success. Both
        # branches are asserted: replacing one with the other is the regression.
        step_one = " ".join(
            section_body(self.runtime_reference(), STEP_ONE_HEADING).split()
        )
        self.assertIn(AMBIGUITY_BRANCH, step_one)
        self.assertIn(CONCLUDED_ABSENCE_BRANCH, step_one)
        self.assertIn("exposes no launch call at all is not ambiguous", step_one)
        self.assertIn(
            "quotes in the implementation report the enumeration that returned nothing",
            step_one,
        )
        self.assertIn("a wrong negative is never discovered at all", step_one)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_step_one_separates_a_launch_call_name_from_a_model_name(self) -> None:
        # IMPL-80. Naming concrete launch calls sits next to this file's opening rule
        # against vendor model names, so the distinction has to be written down rather
        # than assumed: a model name is a value handed to the runtime (a stale one is
        # sent and silently downgrades a card), while a call name is only matched
        # against the session's own live enumeration (a stale one matches nothing and
        # returns the session to step (1)). The vendor-neutrality sweep in
        # `test_the_adapter_resolves_tiers_against_the_live_environment` enforces the
        # other half.
        step_one = " ".join(
            section_body(self.runtime_reference(), STEP_ONE_HEADING).split()
        )
        self.assertIn(LAUNCH_CALL_NAME_BOUNDARY, step_one)
        self.assertIn("**value this file hands the runtime**", step_one)
        self.assertIn(
            "**string the session matches its own live enumeration against**", step_one
        )
        self.assertIn(
            "Verify every one of them against the live session, not these sentences",
            step_one,
            "the live-session instruction no longer covers all of the worked examples",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_step_two_resolves_a_rung_for_an_agent_that_carries_no_card(self) -> None:
        # IMPL-11. Every rule in Step 2 resolved the tier of a *card*; a review,
        # research or evidence fan-out carries none, so the orchestrator launching it
        # was told to resolve nothing and every agent inherited the orchestrating
        # session's own rung. This guards the resolution half only — the routing table
        # is unchanged, and `task_class_policy_defects` still owns that half, so
        # deleting this clause reddens here and nowhere else.
        step_two = " ".join(
            section_body(self.runtime_reference(), STEP_TWO_HEADING).split()
        )
        self.assertIn(NON_CARD_RUNG_CLAUSE, step_two)
        for fragment in NON_CARD_RUNG_FRAGMENTS:
            self.assertIn(
                fragment,
                step_two,
                f"the cardless-agent rung rule no longer states {fragment!r}",
            )
        self.assertEqual(
            task_class_policy_defects(self.runtime_reference()),
            [],
            "the cardless-agent rule was added as a routing-table row rather than "
            "as a Step 2 rule",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_cardless_read_only_agent_routes_through_the_mechanical_row(self) -> None:
        # IMPL-11. The routing table already carried the row such a fan-out needs, so
        # the rule wires it rather than adding a ninth class. Two halves are asserted:
        # the read-only enumeration agent lands on `mechanical evidence gathering`, and
        # the rule keys on the task class rather than on whether the agent mutates —
        # otherwise a cardless `independent verification` agent would fall to `economy`
        # on the strength of writing nothing, against that row's standing "never
        # economy".
        step_two = " ".join(
            section_body(self.runtime_reference(), STEP_TWO_HEADING).split()
        )
        self.assertIn(CARDLESS_READ_ONLY_ROUTE, step_two)
        self.assertIn(CARDLESS_CLASS_KEYING, step_two)
        self.assertIn(
            "a cardless agent whose class is `independent verification` or "
            "`outcome measurement` resolves above `economy`",
            step_two,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_cardless_missing_selectors_use_the_same_authority(self) -> None:
        step_two = " ".join(
            section_body(self.runtime_reference(), STEP_TWO_HEADING).split()
        )
        self.assertIn(
            "Missing selectors follow [Delegated routing authority]", step_two
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_cardless_rung_clause_names_a_resolver_that_runs(self) -> None:
        # Defect C (2026-09-28). IMPL-11 fixed the cardless rung in prose only, and it
        # recurred: an evidence fan-out launched on a model-only call inherited the
        # session's effort and ran one tier above `economy`, undisclosed. The clause
        # now names the resolver that performs the resolution. The pointer is read out
        # of the clause and run with the clause's own read-only route, so a pointer to
        # a missing tool, an unknown subcommand, or a resolver answering another route
        # reddens here — a prose match alone never does.
        step_two = " ".join(
            section_body(self.runtime_reference(), STEP_TWO_HEADING).split()
        )
        clause = step_two[step_two.index(NON_CARD_RUNG_CLAUSE) :]
        clause = clause[: clause.index(" - **")]
        pointers = CARDLESS_RUNG_POINTER.findall(clause)
        self.assertEqual(
            len(pointers), 1, f"the clause names no single resolver: {clause}"
        )
        module_name, subcommand = pointers[0]
        task_class, tier, authority = re.findall(r"`([^`]+)`", CARDLESS_READ_ONLY_ROUTE)
        resolver = importlib.import_module(f"tools.{module_name}")
        out, err = io.StringIO(), io.StringIO()
        from tests.claude_model_fixture import write_cache

        with tempfile.TemporaryDirectory() as directory:
            catalogue = write_cache(Path(directory) / "catalogue.json")
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = resolver.main(
                    [
                        subcommand,
                        "--task-class",
                        task_class,
                        "--runtime",
                        "claude-code",
                        "--selectors",
                        "model,effort",
                        "--catalogue",
                        str(catalogue),
                    ]
                )
        self.assertEqual((code, err.getvalue()), (0, ""))
        record = json.loads(out.getvalue())
        self.assertEqual(
            (record["task_class"], record["tier"], record["authority"]),
            (task_class, tier, authority),
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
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
            "the guide execution wave is single-tier → apply [Delegated routing authority]",
            step_two,
        )
        self.assertIn("The opt-in is per turn", step_two)
        self.assertIn(
            "An active Review Cycle `run` directive explicitly authorizing bounded "
            "multi-agent orchestration",
            step_two,
        )
        self.assertIn("Merely emitting a condition in `plan-only`", step_two)
        self.assertIn(
            "later explicit operator activation is a new run request", step_two
        )
        record = " ".join(section_body(reference, REPORT_RECORD_HEADING).split())
        self.assertIn("which sub-agent launch call was used, and why", record)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_cards_and_execution_plans_carry_no_vendor_model_name(self) -> None:
        planner = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        self.assertFalse(
            contains_vendor_model(planner),
            "planner/card text contains a calibrated vendor-model token",
        )
        self.assertIn("**Reasoning tier:**", planner)
        self.assertIn("**Requires:**", planner)
        self.assertIn("| Reasoning |", planner)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_shared_directory_path_is_a_first_class_option(self) -> None:
        reference = self.runtime_reference()
        shared = section_body(reference, "## Shared working directory")
        # Disjoint ownership plus serialized integration is what makes a runtime
        # without isolation safe; both halves must survive an edit of this file.
        self.assertIn("disjoint", shared.lower())
        self.assertIn("serially", shared.lower())
        self.assertIn("first-class", shared.lower())

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_workspace_mode_binds_verification_and_launch_environment(self) -> None:
        step_three = " ".join(
            section_body(
                self.runtime_reference(), "## Step 3 — choose the workspace mode"
            ).split()
        )
        self.assertIn(
            "binds every parallel dispatch, verification included", step_three
        )
        self.assertIn("checkout's index its measurement state", step_three)
        self.assertIn("two `/impl-verify` agents never share one checkout", step_three)
        self.assertIn(
            "give each an isolated workspace or run them sequentially", step_three
        )
        self.assertIn(
            "inherits none of the orchestrator's environment knowledge", step_three
        )
        self.assertIn("required toolchain on `PATH`", step_three)
        self.assertIn("each mandated gate's measured wall clock", step_three)
        self.assertIn("A bound-kill is not a gate failure", step_three)

        executor = EXECUTOR_SKILL.read_text(encoding="utf-8")
        launch = executor[
            executor.index("Each agent gets, in this order:") : executor.index(
                EFF_04_READER_END
            )
        ]
        items = re.findall(r"(?m)^\s+- .+$", launch)
        self.assertEqual(len(items), 16, items)
        collapsed_launch = " ".join(launch.split())
        self.assertIn("toolchain resolution on `PATH`", collapsed_launch)
        self.assertIn("mandated-gate wall clocks", collapsed_launch)
        self.assertIn("explicit bounds above the harness default", collapsed_launch)
        self.assertIn("a bound-kill is not a gate failure", collapsed_launch)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject("prose-contract")
    def test_isolated_workspace_owns_stale_base_and_build_input_setup(self) -> None:
        isolated_body = section_body(self.runtime_reference(), "## Isolated workspace")
        isolated = " ".join(re.sub(r"(?m)^> ?", "", isolated_body).split())
        self.assertIn("expected base before launch", isolated)
        self.assertIn("30 of 54 agents", isolated)
        self.assertIn("remote tracking ref", isolated)
        self.assertIn("provisioning defect", isolated)
        self.assertIn("reports blocked", isolated)
        self.assertIn("never a recovery it attempts", isolated)
        self.assertIn("materializes tracked files only", isolated)
        self.assertIn("Gitignored build inputs", isolated)
        for build_input in ("`node_modules`", "virtualenvs", "caches"):
            with self.subTest(build_input=build_input):
                self.assertIn(build_input, isolated)
        self.assertIn("project's own install command", isolated)
        self.assertIn("an install failure is a reported blocker", isolated)
        self.assertIn("Never copy or symlink those directories", isolated)

        reference = self.runtime_reference()
        self.assertNotIn("git -C", reference)
        precondition = " ".join(
            section_body(reference, "## Mandatory HEAD precondition").split()
        )
        self.assertIn("plain `git rev-parse HEAD`", precondition)
        self.assertIn(
            "reporting its own workspace rather than the shared checkout", precondition
        )

    def isolated_blocks(self, text: str | None = None) -> list[str]:
        """The verbatim block quotes an isolated agent's prompt must carry."""
        blocks: list[str] = []
        current: list[str] = []
        for line in section_body(
            text if text is not None else self.runtime_reference(),
            "## Isolated workspace",
        ).splitlines():
            if line.startswith(">"):
                current.append(re.sub(r"^> ?", "", line))
            elif current:
                blocks.append("\n".join(current))
                current = []
        if current:
            blocks.append("\n".join(current))
        return blocks

    def mismatch_stop_blocks(self, text: str | None = None) -> list[str]:
        """The exact-base stop blocks an isolated agent receives."""
        blocks = self.isolated_blocks(text)
        return [
            block.replace("*", "")
            for block in blocks
            if WORKER_BASE_MISMATCH_STOP.search(block)
        ]

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject("prose-contract")
    def test_isolated_workspace_carries_the_agent_facing_exact_base_stop(self) -> None:
        """IMPL-2: a sandboxed writer stops instead of attempting a Git state write."""
        blocks = self.isolated_blocks()
        stop_blocks = self.mismatch_stop_blocks()
        self.assertEqual(
            1,
            len(stop_blocks),
            "`## Isolated workspace` must carry exactly one exact-base stop block; "
            f"found {len(stop_blocks)} in {blocks}",
        )
        stop = stop_blocks[0]
        for required in (
            "`git rev-parse HEAD`",
            "`git status --porcelain`",
            "Proceed only when HEAD equals the expected base",
            "clean ancestor",
            "divergent/ahead HEAD",
            "dirty",
            "stops",
            "reports `blocked`",
            "do not run a recovery command",
            "discard work",
        ):
            with self.subTest(required=required):
                self.assertIn(required, stop)
        for rejected in (
            "git merge --ff-only",
            "git reset --hard",
            "git checkout --detach",
        ):
            with self.subTest(rejected=rejected):
                self.assertNotIn(rejected, stop)
        self.assertNotIn("$(", stop)
        self.assertNotIn("git -C", stop)

        commit_rules = [b for b in blocks if "impl-save/" in b]
        self.assertEqual(
            1,
            len(commit_rules),
            "the isolated setup/commit block must still be present beside the "
            f"base stop; found {len(commit_rules)} in {blocks}",
        )
        self.assertNotIn(
            "impl-save/",
            stop,
            "the base stop and commit rule must be two independent blocks",
        )
        section = " ".join(
            section_body(self.runtime_reference(), "## Isolated workspace").split()
        )
        self.assertIn("remote tracking ref", section)
        self.assertIn("provisioning defect", section)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_exact_base_stop_negative_control_rejects_mismatch_proceed(self) -> None:
        """The live reader must reject a clause that lets a mismatched worker proceed."""
        text = self.runtime_reference()
        live = "**stops** and reports `blocked`; do not run a recovery command or discard work."
        permissive = "**proceeds** after changing HEAD."
        self.assertEqual(1, text.count(live), "the mutation target must be unique")
        self.assertEqual(1, len(self.mismatch_stop_blocks(text)))
        self.assertEqual(
            [],
            self.mismatch_stop_blocks(text.replace(live, permissive, 1)),
            "the same reader used by the live assertion accepted mismatch proceed",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject("prose-contract")
    def test_isolated_workspace_reader_excludes_unexecutable_candidates(self) -> None:
        """IMPL-2's observable: the worker-facing section names no rejected command."""
        observed = section_body(self.runtime_reference(), "## Isolated workspace")
        self.assertRegex(observed, WORKER_BASE_MISMATCH_STOP)
        for rejected in (
            "git merge --ff-only",
            "git reset --hard",
            "git checkout --detach",
        ):
            with self.subTest(rejected=rejected):
                self.assertNotIn(rejected, observed)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_workspace_write_measurement_rejected_every_candidate(self) -> None:
        """The decision is pinned to the card's literal linked-worktree measurement."""
        measurement = WORKSPACE_WRITE_RECOVERY_MEASUREMENT
        self.assertNotEqual(measurement["started_head"], measurement["expected_base"])
        self.assertEqual(0, measurement["ancestor_proof_exit"])
        self.assertEqual(measurement["started_head"], measurement["head_after"])
        self.assertEqual("", measurement["status_after"])
        self.assertEqual(
            [
                "git merge --ff-only",
                "git reset --hard",
                "git checkout --detach",
            ],
            [
                " ".join(command.split()[:3])
                for command, _, _, _ in measurement["candidates"]
            ],
        )
        for command, exit_code, stdout, stderr in measurement["candidates"]:
            with self.subTest(command=command):
                self.assertEqual(128, exit_code)
                self.assertEqual("", stdout)
                self.assertIn("Operation not permitted", stderr)
                self.assertRegex(stderr, r"(?:ORIG_HEAD|index)\.lock")

    def cross_invocation_body(self) -> str:
        return section_body(self.runtime_reference(), CROSS_INVOCATION_HEADING)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_cross_invocation_section_answers_the_findings_own_reader(self) -> None:
        """OP-01 (…-1713): the reader that returned `[]` at emission now names the section.

        Run as the finding wrote it — a heading sweep of the whole reference — so this
        stays the finding's observable rather than a restatement of it.
        """
        headings = [
            line
            for line in self.runtime_reference().splitlines()
            if re.match(r"#{2,3} ", line) and CROSS_INVOCATION_READER.search(line)
        ]
        self.assertTrue(
            headings,
            "the dispatch reference still has no cross-invocation concurrency heading",
        )
        self.assertIn(CROSS_INVOCATION_HEADING, headings)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_cross_invocation_tree_collision_is_remedied_by_isolation(self) -> None:
        """The first dimension, pinned alone: deleting its paragraph reddens only this."""
        paragraph = cross_invocation_paragraph(
            self.cross_invocation_body(), TREE_COLLISION_LEAD
        )
        self.assertIn(
            "commit land on the branch a running measurement is reading", paragraph
        )
        self.assertIn("never let two writers share one checkout", paragraph)
        self.assertIn(TREE_COLLISION_REMEDY, paragraph)
        # Its remedy is the one the other dimension does not have.
        self.assertNotIn(MACHINE_CONTENTION_REMEDY, paragraph)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_cross_invocation_machine_contention_is_not_cured_by_isolation(
        self,
    ) -> None:
        """The second dimension, pinned alone, with the asymmetry that is the whole point.

        A separate worktree fixes the collision above and does nothing here, so a reader
        obeying only the isolation remedy still walks into the starvation.
        """
        paragraph = cross_invocation_paragraph(
            self.cross_invocation_body(), MACHINE_CONTENTION_LEAD
        )
        self.assertIn("Never run two full gate blocks at once", paragraph)
        self.assertIn(MACHINE_CONTENTION_ISOLATION_LIMIT, paragraph)
        self.assertIn(
            "a second worktree buys a second tree, not a second machine", paragraph
        )
        self.assertIn(MACHINE_CONTENTION_REMEDY, paragraph)
        # Naming isolation as this dimension's remedy is the defect the finding measured.
        self.assertNotIn(TREE_COLLISION_REMEDY, paragraph)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_two_measuring_runs_rule_now_lives_in_exactly_one_binding_file(
        self,
    ) -> None:
        """OP-02 (…-1713): the reader that returned `[]` at emission names this reference.

        Run as the finding wrote it, over the same binding-file set, so this stays the
        finding's observable. More than one hit fails too: a second home is the shape the
        finding refuses, and the handover's immutable copy under `docs/` is out of scope
        by construction because `docs/` is not in the swept set.
        """
        hits = sorted(
            path.relative_to(ROOT).as_posix()
            for pattern in BINDING_RULE_FILES
            for path in ROOT.glob(pattern)
            if TWO_MEASURING_RUNS_READER.search(path.read_text(encoding="utf-8"))
        )
        self.assertEqual(["references/runtime-execution.md"], hits)
        # And inside that file it lives in one section: strip the concurrency section and
        # the reader goes back to its emission value, which is what "appears once" means.
        reference = self.runtime_reference()
        without_section = reference.replace(self.cross_invocation_body(), "")
        self.assertFalse(TWO_MEASURING_RUNS_READER.search(without_section))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_cross_invocation_tree_collision_carries_the_checkout_half_of_the_rule(
        self,
    ) -> None:
        """The checkout cause, named alone: deleting its sentence reddens only this test."""
        paragraph = cross_invocation_paragraph(
            self.cross_invocation_body(), TREE_COLLISION_LEAD
        )
        self.assertIn(TWO_MEASURING_RUNS_RULE, paragraph)
        self.assertIn("makes that checkout's index", paragraph)
        self.assertIn("read the other's uncommitted report", paragraph)
        # The machine half's sentence is not restated here: one cause per paragraph is
        # exactly what the welded original sentence failed to do.
        self.assertNotIn(TWO_GATE_BLOCKS_RULE, paragraph)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_cross_invocation_machine_contention_carries_the_gate_half_and_its_evidence(
        self,
    ) -> None:
        """The machine cause, named alone, with the measurement that produced it.

        The figure itself is deliberately absent: it is cited by the constant that owns
        it, so a re-measurement does not leave a stale number in the contract.
        """
        paragraph = cross_invocation_paragraph(
            self.cross_invocation_body(), MACHINE_CONTENTION_LEAD
        )
        self.assertIn(TWO_GATE_BLOCKS_RULE, paragraph)
        self.assertIn("the suites starve each other", paragraph)
        for constant in MACHINE_CONTENTION_BUDGET_CONSTANTS:
            with self.subTest(constant=constant):
                self.assertIn(constant, paragraph)
        self.assertNotIn(TWO_MEASURING_RUNS_RULE, paragraph)
        # Isolation is never offered as this cause's cure, in this sentence or any other.
        self.assertNotRegex(paragraph, r"[Ii]solation (?:fixes|cures|answers) this")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_cross_invocation_table_classifies_each_pair_under_both_dimensions(
        self,
    ) -> None:
        body = self.cross_invocation_body()
        header, rows = markdown_table(body, "Invocation pair")
        self.assertEqual(
            header,
            ["Invocation pair", "Tree/HEAD collision", "Machine contention"],
        )
        by_pair = {row[0]: row for row in rows}
        self.assertEqual(sorted(by_pair), sorted(CROSS_INVOCATION_PAIRS))
        for pair in CROSS_INVOCATION_PAIRS:
            with self.subTest(pair=pair):
                row = by_pair[pair]
                for column in header[1:]:
                    cell = row[header.index(column)]
                    # Every cell carries a verdict, so no pair is silently unclassified
                    # under one of the two dimensions.
                    self.assertRegex(cell, r"\b(?:un)?safe\b")
        # The one pair that is free under both dimensions, and the one that never is.
        self.assertNotIn(
            "unsafe", " ".join(by_pair["outcome review beside anything"][1:])
        )
        self.assertIn(
            "unsafe", by_pair["two verifications"][header.index("Machine contention")]
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_cross_invocation_section_does_not_restate_per_agent_isolation(
        self,
    ) -> None:
        """Two homes, one rule each: the commit block stays in `## Isolated workspace`."""
        body = self.cross_invocation_body()
        reference = self.runtime_reference()
        self.assertIn(ISOLATED_COMMIT_RULE_FRAGMENT, reference)
        self.assertNotIn(ISOLATED_COMMIT_RULE_FRAGMENT, body)
        self.assertNotIn("git tag impl-save/", body)
        self.assertIn("`## Isolated workspace`", body)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_head_precondition_is_mandatory_and_evidenced(self) -> None:
        precondition = section_body(
            self.runtime_reference(), "## Mandatory HEAD precondition"
        )
        self.assertIn("rev-parse HEAD", precondition)
        # The incident that made this mandatory rather than advisory.
        self.assertIn(STALE_BASE_COMMIT, precondition)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject("prose-contract")
    def test_the_head_precondition_prescribes_pre_dispatch_verification_and_stop(
        self,
    ) -> None:
        """IMPL-2: pre-dispatch proof precedes an exact-base worker stop."""
        precondition = section_body(
            self.runtime_reference(), "## Mandatory HEAD precondition"
        )
        steps = ordered_steps(precondition)
        self.assertTrue(steps, "the precondition states no numbered procedure")

        verifications = [
            index
            for index, step in enumerate(steps)
            if PRE_DISPATCH_STEP.search(step.replace("*", ""))
        ]
        self.assertEqual(
            len(verifications),
            1,
            "exactly one step must have the orchestrator verify an agent's base "
            f"before that agent is launched; found {len(verifications)} in {steps}",
        )
        stops = [
            index
            for index, step in enumerate(steps)
            if WORKER_BASE_MISMATCH_STOP.search(step.replace("*", ""))
        ]
        self.assertEqual(
            len(stops),
            1,
            "exactly one step must stop every mismatched or dirty worker; found "
            f"{len(stops)} in {steps}",
        )
        self.assertLess(
            verifications[0],
            stops[0],
            "the pre-dispatch verification must come before the worker stop",
        )

        stop = steps[stops[0]].replace("*", "")
        for element in ("clean", "ancestor", "divergent", "ahead", "dirty", "blocked"):
            with self.subTest(refusal=element):
                self.assertRegex(stop, rf"\b{element}\b")
        self.assertRegex(
            stop, r"\bstops?\b", "every mismatched or dirty tree must stop"
        )
        self.assertIn("`git status --porcelain`", stop)
        self.assertIn("runs no repository-state recovery command", stop)
        self.assertIn("discards no work", stop)
        for rejected in (
            "git merge --ff-only",
            "git reset --hard",
            "git checkout --detach",
        ):
            with self.subTest(rejected=rejected):
                self.assertNotIn(rejected, precondition)
        collapsed = " ".join(precondition.split())
        self.assertIn("Before launching work in any mode", collapsed.replace("*", ""))
        self.assertIn("verbatim stdout of `git rev-parse HEAD`", collapsed)
        self.assertIn(
            "pastes it without re-typing or expanding an abbreviation", collapsed
        )
        self.assertIn("`git cat-file -e <expected base>^{commit}`", collapsed)
        self.assertIn("Bare `git rev-parse --verify <40-hex>` is not proof", collapsed)
        self.assertIn("sandbox refuses command substitution", collapsed)
        self.assertIn("directory-redirection flag (`-C`)", collapsed)
        self.assertIn("plain and single-purpose", collapsed)
        self.assertIn(SECOND_INCIDENT_EVIDENCE, collapsed)
        self.assertIn("linked-worktree measurement", collapsed)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_worker_protocol_scopes_every_testing_instruction(self) -> None:
        """OP-02 (…-2339): a wave of N agents must not run the whole suite N times.

        Closed by inversion. Every instruction unit in the one worker protocol that
        speaks about tests, suites or coverage is
        derived, and each must be a member of the approved scoped set. A phrase
        denylist is what IV-07 records as the failing shape and is deliberately not
        used. The positive assertions run first: an empty derivation, or one that has
        lost the scoping instruction, would make every membership check below vacuous.
        """
        section = section_body(
            WORKER_PROTOCOL.read_text(encoding="utf-8"), WORKER_PROTOCOL_HEADING
        )
        instructions = agent_testing_instructions(section)
        self.assertTrue(
            instructions,
            "no testing instruction derived from the worker protocol — the "
            "membership check below would pass on any text at all",
        )
        self.assertIn(
            AGENT_TEST_SCOPE_INSTRUCTION,
            instructions,
            "the worker protocol no longer scopes what a wave agent runs",
        )
        for instruction in instructions:
            with self.subTest(instruction=instruction):
                self.assertIn(
                    instruction,
                    APPROVED_AGENT_TESTING_INSTRUCTIONS,
                    "an agent prompt may only carry a scoped testing instruction; "
                    f"{instruction!r} is not one of the approved ones, so a wave of "
                    "N agents would run it N times",
                )
        self.assertEqual(
            set(instructions),
            APPROVED_AGENT_TESTING_INSTRUCTIONS,
            "the worker protocol must retain every approved scoped testing "
            "instruction, the scoping rule included",
        )

        # Actor scoping: the block's header applies its rules "whether executed by
        # you or by a sub-agent", so the scoping instruction must name the wave agent
        # it constrains *and* leave a solo orchestrator its own full sweep, in a
        # section that actually exists in the same file.
        scoped = instructions[instructions.index(AGENT_TEST_SCOPE_INSTRUCTION)]
        executor = EXECUTOR_SKILL.read_text(encoding="utf-8")
        self.assertIn(WAVE_ACTOR, scoped)
        self.assertIn(SOLO_ACTOR, scoped)
        self.assertIn(INTEGRATOR_SWEEP_SECTION.removeprefix("## "), scoped)
        self.assertIn(
            INTEGRATOR_SWEEP_SECTION,
            executor,
            "the scoping instruction points a solo orchestrator at a section this "
            "skill does not have",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_workstream_report_derives_one_run_versus_integration_gate_field(
        self,
    ) -> None:
        executor = EXECUTOR_SKILL.read_text(encoding="utf-8")
        region = executor[
            executor.index("### Workstream report format") : executor.index(
                "### Single-workstream fallback"
            )
        ]
        blocks = re.findall(r"```\n(.*?)\n```", region, flags=re.DOTALL)
        self.assertEqual(
            len(blocks), 1, "the workstream report format must be one block"
        )
        fields = re.findall(r"(?m)^([A-Z][^:\n]*):", blocks[0])
        self.assertEqual(len(fields), len(set(fields)), fields)
        self.assertEqual(len(fields), 9, fields)
        gate_fields = [field for field in fields if "gate" in field.casefold()]
        self.assertEqual(len(gate_fields), 1, fields)
        self.assertEqual(fields.index(gate_fields[0]), fields.index("Summary") + 1)
        self.assertIn("Gates: {run by me} / {left to integration}", blocks[0])
        self.assertIn(
            "Claiming a gate that was not run is a reporting defect",
            " ".join(WORKER_PROTOCOL.read_text(encoding="utf-8").split()),
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_executor_and_verifier_agree_the_verifier_measures_the_whole_tree(
        self,
    ) -> None:
        """The scoping rule must not be readable as scoping a verifier's gates.

        A fresh `/impl-verify` still measures the whole tree, and that single
        measurement is what makes verification independent. Pinned as an agreement
        rather than as two literals: the claim is read out of `impl-verify/SKILL.md`
        and required verbatim in `start-impl/SKILL.md`, so the two skills are checked
        against each other and either one drifting reddens this test.
        """
        claim = verifier_whole_tree_claim(VERIFIER_SKILL.read_text(encoding="utf-8"))
        self.assertGreater(
            claim.count(","),
            1,
            f"the verifier's whole-tree claim collapsed to {claim!r}; an agreement on "
            "a fragment this short would hold for almost any wording",
        )
        worker_protocol = " ".join(WORKER_PROTOCOL.read_text(encoding="utf-8").split())
        self.assertIn(
            claim,
            worker_protocol,
            "the canonical worker protocol and impl-verify disagree about what a fresh verifier "
            f"measures: impl-verify says {claim!r}",
        )
        sentence = worker_protocol[: worker_protocol.index(claim) + len(claim)].rsplit(
            ". ", 1
        )[-1]
        self.assertIn(
            "/impl-verify",
            sentence,
            "start-impl repeats the verifier's claim without saying whose it is",
        )


# --- IMPL-2 (merged-review-v7): the plan's tier is the launch value, not a suggestion ---
#
# `…-0932#OP-01`'s own sibling finding (`…-0840#OP-01`) built the comparison
# (`tools/tier_honouring.py`); this card is the written rule that makes the wave boundary
# actually run it. Two halves, each anchored to its own artifact: `references/
# runtime-execution.md` `## Step 2` states record-before-launch / compare-at-the-boundary
# / stop-on-difference plus both invariants (agreement costs nothing extra; a recorded
# deliberate uplift is not a mismatch); `start-impl/SKILL.md` step 6 runs the tool as its
# own command, with its own recorded exit status, never chained into the worker-terminal
# wave gate's own fenced invocation.
TIER_GATE_INVOCATION = (
    "python3 <resolved-toolkit>/tools/tier_honouring.py check --guide"
)
WORKER_GATE_MARKER = "worker_terminal_record.py --manifest"


def tier_gate_chaining_defects(text: str) -> list[str]:
    """Defects in how `start-impl/SKILL.md` relates the tier gate to the worker gate.

    The only fenced command naming the worker-terminal wave gate must never also name
    the tier-honouring check: that is exactly what "as its own command" and "never
    chained" forbid at wave-gate scale, and the fence is the one place a future edit
    could join them without the prose noticing.
    """

    defects: list[str] = []
    fences = re.findall(
        r"^[ \t]*```(?:text)?\n(.*?)\n[ \t]*```", text, re.DOTALL | re.MULTILINE
    )
    worker_fences = [fence for fence in fences if WORKER_GATE_MARKER in fence]
    if not worker_fences:
        defects.append("no wave-gate fenced command found")
    elif any("tier_honouring.py" in fence for fence in worker_fences):
        defects.append(
            "the tier gate is chained inside the worker-gate's own fenced command"
        )
    return defects


class TierEnforcedAtTheWaveTests(unittest.TestCase):
    """IMPL-2 (merged-review-v7): a launch that ignores its own plan is refused."""

    def runtime_reference(self) -> str:
        return RUNTIME_REFERENCE.read_text(encoding="utf-8")

    def executor_text(self) -> str:
        return EXECUTOR_SKILL.read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_step_two_states_the_record_compare_stop_tier_enforcement_clauses(
        self,
    ) -> None:
        """Scoped to `## Step 2` by construction (`section_body`) — never a substring
        anywhere in the file, per this card's own test scenario."""
        step_two = " ".join(
            section_body(self.runtime_reference(), STEP_TWO_HEADING).split()
        )
        self.assertIn(
            "The plan's tier is the launch value, not a suggestion.", step_two
        )
        # Part 1: record, per agent, before launch.
        self.assertIn(
            "the orchestrator records, per agent, the `(model, effort)` pair it "
            "resolved that agent's assigned tier to",
            step_two,
        )
        self.assertIn("tier-resolution-v1", step_two)
        self.assertIn("tools/tier_honouring.py", step_two)
        # Part 2: compare at the wave boundary.
        self.assertIn(
            "compares that declared record against each agent's own launch record",
            step_two,
        )
        # Part 3: a difference stops the wave, named.
        self.assertIn(
            "a difference **stops the wave**, naming the agent, its assigned tier, "
            "and both resolved coordinates",
            step_two,
        )
        # Invariant: agreement costs nothing extra.
        self.assertIn(
            "A guide execution wave whose recorded resolution and launch records "
            "agree integrates with no additional ceremony",
            step_two,
        )
        # Invariant: a deliberately recorded uplift is not a mismatch.
        self.assertIn(
            "a deliberately uplifted bundle whose reason is recorded (the "
            "mixed-tier-agent rule above) is not a mismatch: that agent's assigned "
            "tier is the resolved one",
            step_two,
        )
        # Still matrix-free.
        self.assertIn("This stays matrix-free", step_two)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_step_six_names_the_tier_gate_separately_with_its_own_exit_status(
        self,
    ) -> None:
        text = self.executor_text()
        collapsed = " ".join(text.split())
        self.assertIn(TIER_GATE_INVOCATION, collapsed)
        self.assertIn("--records <records dir>", collapsed)
        self.assertIn("as its own command", collapsed)
        self.assertIn("record its own exit status", collapsed)
        self.assertEqual(tier_gate_chaining_defects(text), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_version_chaining_the_two_gates_into_one_command_fails(self) -> None:
        """Negative control: joining the tier check into the worker-gate's own fenced
        command must be caught rather than read as satisfying "its own command"."""
        text = self.executor_text()
        fence_line = next(
            line for line in text.splitlines() if WORKER_GATE_MARKER in line
        )
        chained_line = fence_line.rstrip() + " && " + TIER_GATE_INVOCATION
        mutated = text.replace(fence_line, chained_line, 1)
        self.assertNotEqual(tier_gate_chaining_defects(mutated), [])


class ExecutionPlanTierTests(unittest.TestCase):
    """Wave composition follows ownership plus the selected call's tier capability."""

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

    def implementation_card_template(self) -> str:
        blocks = [
            block
            for block in markdown_blocks(ROOT / "impl-guide" / "SKILL.md")
            if TEMPLATE_MARKERS["card"] in block
        ]
        self.assertEqual(len(blocks), 1, "one implementation-card template, no more")
        return blocks[0]

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_card_template_records_an_optional_test_baseline(self) -> None:
        template = self.implementation_card_template()
        fields = re.findall(r"(?m)^\*\*([^*]+):\*\*", template)
        self.assertEqual(len(fields), 10, fields)
        self.assertEqual(
            [field for field in fields if field.casefold() == "gate reader"],
            ["Gate reader"],
            fields,
        )
        baseline_fields = [
            field for field in fields if field.casefold() == "test baseline"
        ]
        self.assertEqual(baseline_fields, ["Test baseline"], fields)
        self.assertIn(
            "recorded whole-tree suite count, exact command, and commit measured at",
            template,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_start_impl_reads_baselines_and_falls_back_for_legacy_guides(self) -> None:
        executor = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        before_start = executor[
            executor.index("## BEFORE YOU START") : executor.index(
                "## PARALLEL EXECUTION"
            )
        ]
        collapsed = " ".join(before_start.split())
        self.assertIn(
            "Read each selected card's recorded **Test baseline**", before_start
        )
        self.assertIn(
            "If a selected card carries no baseline, run the existing whole-tree test command once",
            collapsed,
        )
        self.assertNotIn("Run the existing tests; record count", before_start)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_start_impl_admits_a_recorded_baseline_on_exactly_two_conditions(
        self,
    ) -> None:
        executor = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        before_start = executor[
            executor.index("## BEFORE YOU START") : executor.index(
                "## PARALLEL EXECUTION"
            )
        ]
        collapsed = " ".join(before_start.split())
        self.assertIn(
            "The recorded baseline is admitted as the before-side **without a re-run** "
            "only when *both* hold: its exact command equals the whole-tree command this "
            "invocation would run, and its measurement commit is reachable from this "
            "attempt's starting HEAD (`git merge-base --is-ancestor {commit} HEAD`, exit 0).",
            collapsed,
        )
        self.assertIn(
            "there is no third one, and a docs-only interval between the two commits is "
            "not an admission ground",
            collapsed,
        )
        self.assertIn(
            "record **both** values in the implementation report with the mismatch class "
            "named — `command drift` or `commit unreachable`; the live value is the "
            "comparison point",
            collapsed,
        )
        self.assertIn(
            "a recorded baseline may only let a role skip a measurement; it never "
            "overrides one that was taken",
            collapsed,
        )
        self.assertIn(
            "the live value still wins and the divergence goes to "
            "`## Deviations from plan` as a defect of the guide",
            collapsed,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_wave_reconcile_names_the_admitted_baseline_as_its_before_side(
        self,
    ) -> None:
        executor = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        collapsed = " ".join(executor.split())
        self.assertIn(
            "Run the full test suite to catch cross-workstream issues; this is the "
            "`full` depth.",
            collapsed,
        )
        self.assertIn(
            "Compare that count against the recorded baseline admitted in "
            "`## BEFORE YOU START` step 4, never against a separately derived "
            "before-value. Where no baseline was admitted, record the before-side as "
            "unknown and never guess it.",
            collapsed,
        )
        self.assertIn(
            "- **Baseline tests:** {the admitted recorded baseline — count, exact command,",
            executor,
        )
        write_cells = re.findall(r"(?m)^- \*\*Baseline[^*]*:\*\*", executor)
        self.assertEqual(write_cells, ["- **Baseline tests:**"], write_cells)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject("prose-contract")
    def test_worker_protocol_separates_integrator_reuse_from_fresh_verification(
        self,
    ) -> None:
        protocol = (ROOT / "references" / "worker-execution-protocol.md").read_text(
            encoding="utf-8"
        )
        collapsed = " ".join(protocol.split())
        self.assertIn(
            "Baseline citation for item 6: the integrator reads the recorded baseline "
            "of each selected card as that one run's before-side, admitted under the "
            "rule in `start-impl/SKILL.md` `## BEFORE YOU START` step 4.",
            collapsed,
        )
        self.assertIn(
            "reads the recorded baseline only as a declared value to check its own "
            "result against; an admitted baseline never shortens its whole-tree gate",
            collapsed,
        )
        self.assertIn(
            "the full test suite, the full quality-gate block, and the holistic "
            "regression audit cover the whole tree, every time",
            collapsed,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_baseline_reader_counts_across_the_three_role_facing_contracts(
        self,
    ) -> None:
        files = [
            ROOT / "impl-guide" / "SKILL.md",
            ROOT / "start-impl" / "SKILL.md",
            ROOT / "references" / "worker-execution-protocol.md",
        ]
        collapsed = {
            path: re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))
            for path in files
        }
        suite_runs = re.compile(
            "|".join(
                (
                    "Run the existing tests",
                    "Run the full test suite",
                    "the integrator runs that once",
                    "full test suite, the full quality-gate block",
                )
            )
        )
        baseline_reads = re.compile(
            "|".join(
                (
                    r"recorded (?:test )?baseline",
                    r"baseline recorded",
                    r"(?:read|reuse|inherit|cite)[a-z]* the [a-z ]*baseline",
                )
            ),
            re.IGNORECASE,
        )
        template = self.implementation_card_template()
        card_fields = re.findall(r"(?m)^\*\*([^*]+):\*\*", template)
        reading = {
            "suite_run_orders": sum(
                len(suite_runs.findall(text)) for text in collapsed.values()
            ),
            "baseline_read_sites": sum(
                len(baseline_reads.findall(text)) for text in collapsed.values()
            ),
            "card_fields": len(card_fields),
            "card_baseline_fields": len(
                [field for field in card_fields if re.search("baseline", field, re.I)]
            ),
            "impl_report_baseline_write_cells": len(
                re.findall(
                    r"(?m)^- \*\*Baseline[^*]*:\*\*",
                    (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8"),
                )
            ),
        }
        self.assertGreaterEqual(reading["baseline_read_sites"], 2, reading)
        self.assertEqual(reading["suite_run_orders"], 3, reading)
        self.assertEqual(reading["card_fields"], 10, reading)
        self.assertEqual(reading["card_baseline_fields"], 1, reading)
        self.assertEqual(reading["impl_report_baseline_write_cells"], 1, reading)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_execution_plan_template_records_all_target_test_lanes(self) -> None:
        template = self.execution_plan_template()
        for cell in ("Target repository", "Fast lane", "Wave lane", "Full lane"):
            with self.subTest(cell=cell):
                self.assertIn(cell, template)
        planner = " ".join(self.planner().split())
        self.assertIn(
            "missing, unreadable, or malformed declaration is fail-closed", planner
        )
        self.assertIn("records `full` plus the reason", planner)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template(
        self,
    ) -> None:
        additions = tracked_guide_additions()
        scope = tracked_guides_added_after(
            GUIDE_START_PROFILE_BOUNDARY_COMMIT, additions
        )
        if additions is None or scope is None:
            self.skipTest("no Git work tree; cannot enumerate tracked guides")

        newest = newest_tracked_guides(additions)
        if sweeping_the_whole_corpus():
            self.assertTrue(newest, "no stamped tracked guide was discovered")
        # `scope` stays the whole composed scope: it is the membership set this rule
        # tests each subject against, not a subject list. Narrowing it would make
        # "inside the composed scope" trivially true for whatever was staged.
        subjects = narrowed_records(newest)
        if not subjects:
            self.skipTest(empty_staged_subject_reason("newest stamped tracked guide"))
        template_header, template_rows = markdown_table(
            self.execution_plan_template(), "Guide execution wave"
        )
        self.assertTrue(template_header, "execution-plan template has no wave table")
        self.assertTrue(template_rows, "execution-plan template has no data rows")
        for record in subjects:
            with self.subTest(record=record):
                text = (ROOT / record).read_text(encoding="utf-8")
                failures = guide_execution_plan_anchor_failures(
                    record, text, scope, template_header
                )
                self.assertEqual(failures, [], "\n".join(failures))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_newest_tracked_guide_selector_keeps_same_stamp_ties(self) -> None:
        newest = "docs/impl-guides/new-impl-guide-20260901-1905.md"
        tie = "docs/impl-guides/other-impl-guide-20260901-1905.md"
        older = "docs/impl-guides/old-impl-guide-20260901-1904.md"
        self.assertEqual(
            newest_tracked_guides({older: "a" * 40, tie: "b" * 40, newest: "c" * 40}),
            [newest, tie],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_newest_guide_anchor_names_a_boundary_exclusion(self) -> None:
        record = "docs/impl-guides/new-impl-guide-20260901-1905.md"
        failures = guide_execution_plan_anchor_failures(
            record,
            "## Execution plan\n\n| Guide execution wave |\n|---|\n| 1 |\n",
            set(),
            ["Guide execution wave"],
        )
        self.assertTrue(any(record in failure for failure in failures), failures)
        self.assertTrue(
            any("outside the composed scope" in failure for failure in failures),
            failures,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_newest_guide_anchor_rejects_missing_fast_lane_and_empty_cells(
        self,
    ) -> None:
        template = self.execution_plan_template()
        header, rows = markdown_table(template, "Guide execution wave")
        self.assertTrue(header and rows)
        current_additions = tracked_guide_additions()
        current_newest = newest_tracked_guides(current_additions or {})
        self.assertTrue(current_newest, "no newest guide available for anchor fixtures")
        record = current_newest[0]
        source = (ROOT / record).read_text(encoding="utf-8")

        missing_fast_lane = source.replace(
            "| Target repository | Fast lane |",
            "| Target repository | Removed lane |",
            1,
        )
        missing_failures = guide_execution_plan_anchor_failures(
            record, missing_fast_lane, [record], header
        )
        self.assertTrue(
            any(
                "header" in failure and "Fast lane" in failure
                for failure in missing_failures
            ),
            missing_failures,
        )

        table_start = source.index("| Guide execution wave |")
        table_lines = source[table_start:].splitlines(keepends=True)
        self.assertGreaterEqual(len(table_lines), 3)
        first_row_start = table_start + len(table_lines[0]) + len(table_lines[1])
        first_row = table_lines[2]
        first_row_content = first_row.rstrip("\r\n")
        row_cells = first_row_content.strip().strip("|").split("|")
        row_cells[0] = " "
        empty_cell = (
            source[:first_row_start]
            + "|"
            + "|".join(row_cells)
            + "|"
            + first_row[len(first_row_content) :]
            + source[first_row_start + len(first_row) :]
        )
        empty_failures = guide_execution_plan_anchor_failures(
            record, empty_cell, [record], header
        )
        self.assertTrue(
            any("empty cell" in failure for failure in empty_failures),
            empty_failures,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_fast_lane_requires_opt_in_and_falls_back_without_it(self) -> None:
        executor = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "recorded `Fast lane` cell only when this invocation carries the explicit project-execution opt-in",
            executor,
        )
        self.assertIn(
            "Without that opt-in, treat the recorded command as inert data", executor
        )
        self.assertIn("fast lane falls back to `full`", executor)
        self.assertIn("do not place the recorded string in launched argv", executor)
        self.assertIn("`--allow-package-scripts`", executor)
        self.assertIn("`REFRESH_ALLOW_PACKAGE_SCRIPTS`", executor)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_bare_tier_range_in_an_agent_line_is_a_plan_defect(self) -> None:
        defects = bare_tier_ranges(PLAN_WITH_TIER_RANGE)
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("Workstream A", defects[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_tier_first_plan_carries_no_bare_range(self) -> None:
        # Non-vacuity: the fixture must actually contain agent lines, or "no
        # defects" would be true of any text at all.
        self.assertEqual(len(agent_entries(PLAN_TIER_FIRST)), 3)
        self.assertEqual(bare_tier_ranges(PLAN_TIER_FIRST), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_plan_resolves_one_tier_profile_pair_per_agent_and_wave(self) -> None:
        waves, agents, defects = execution_plan_assignments(PLAN_TIER_FIRST)
        self.assertEqual(defects, [])
        self.assertEqual(
            waves,
            {1: ("economy", "default"), 2: ("standard", "default")},
        )
        self.assertEqual(
            agents,
            {
                1: [("economy", "default"), ("economy", "default")],
                2: [("standard", "default")],
            },
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_mixed_start_profiles_in_one_wave_are_a_plan_defect(self) -> None:
        _, _, defects = execution_plan_assignments(PLAN_WITH_MIXED_START_PROFILE)
        self.assertIn("wave 1 mixes agent start profiles", defects)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_promoted_standard_agent_cannot_omit_its_profile(self) -> None:
        _, _, defects = execution_plan_assignments(PLAN_WITH_MISSING_PROMOTED_PROFILE)
        self.assertIn("wave 1 promoted standard agent omits Starting profile", defects)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_agent_and_table_start_profiles_must_be_exact_values(self) -> None:
        qualified_agent_profile = PLAN_WITH_MISSING_PROMOTED_PROFILE.replace(
            "  complexity: S — reasoning: standard\n",
            "  complexity: S — reasoning: standard — starting profile: promoted "
            "if capacity allows\n",
            1,
        )
        _, _, agent_defects = execution_plan_assignments(qualified_agent_profile)
        self.assertIn("wave 1 agent has no single start profile", agent_defects)

        qualified_table_profile = PLAN_WITH_MISSING_PROMOTED_PROFILE.replace(
            "| 1 | 1 | 1 | S | standard | promoted | none |",
            "| 1 | 1 | 1 | S | standard | promoted if capacity allows | none |",
            1,
        )
        _, _, table_defects = execution_plan_assignments(qualified_table_profile)
        self.assertIn("wave 1 has no single start profile", table_defects)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_card_metadata_reconciles_with_its_agent_and_wave(self) -> None:
        cards, planned_cards, defects = guide_card_plan_assignments(
            PROMOTED_GUIDE_CARD_ASSIGNMENTS
        )
        self.assertEqual(defects, [])
        self.assertEqual(
            cards,
            {
                "IMPL-1": ("economy", "default"),
                "IMPL-2": ("standard", "promoted"),
                "IMPL-3": ("high", "default"),
            },
        )
        self.assertEqual(
            planned_cards,
            {
                "IMPL-1": (1, ("economy", "default")),
                "IMPL-2": (2, ("standard", "promoted")),
                "IMPL-3": (3, ("high", "default")),
            },
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_card_must_name_one_tier_and_cannot_project_promoted_to_high(self) -> None:
        ambiguous_tier = PROMOTED_GUIDE_CARD_ASSIGNMENTS.replace(
            "**Reasoning tier:** economy",
            "**Reasoning tier:** economy | high",
            1,
        )
        _, _, ambiguous_defects = guide_card_plan_assignments(ambiguous_tier)
        self.assertIn(
            "card IMPL-1 has no single valid reasoning tier", ambiguous_defects
        )

        high_with_promoted = PROMOTED_GUIDE_CARD_ASSIGNMENTS.replace(
            "### IMPL-3: Guard\n\n**Reasoning tier:** high\n",
            "### IMPL-3: Guard\n\n**Reasoning tier:** high\n"
            "**Starting profile:** promoted\n",
            1,
        )
        _, _, high_defects = guide_card_plan_assignments(high_with_promoted)
        self.assertIn(
            "card IMPL-3 resolves ('high', 'promoted'), expected ('high', 'default')",
            high_defects,
        )
        self.assertIn(
            "card IMPL-3 may project Starting profile only as promoted standard work "
            "in a promoted guide",
            high_defects,
        )
        self.assertIn(
            "card IMPL-3 resolves ('high', 'promoted'), but wave 3 agent resolves "
            "('high', 'default')",
            high_defects,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_shipped_plan_template_resolves_one_tier_per_agent(self) -> None:
        template = self.execution_plan_template()
        self.assertTrue(agent_entries(template), "the template shows no agent line")
        self.assertEqual(bare_tier_ranges(template), [])
        # Tier-first means the template demonstrates the ordering, not just the absence
        # of a range: a reader copies this block.
        for tier in TIER_WORDS:
            with self.subTest(tier=tier):
                self.assertIn(f"reasoning: {tier}", template)
        template_with_profile = "**Start profile:** default\n\n" + template
        waves, agents, defects = execution_plan_assignments(template_with_profile)
        self.assertEqual(defects, [])
        self.assertEqual(
            waves,
            {
                1: ("economy", "default"),
                2: ("standard", "default"),
                3: ("high", "default"),
                4: ("high", "default"),
            },
        )
        self.assertEqual(
            agents,
            {
                1: [("economy", "default")],
                2: [("standard", "default")],
                3: [("high", "default")],
            },
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_planner_conditions_tier_boundaries_on_the_launch_call(
        self,
    ) -> None:
        planner = " ".join(self.planner().split())
        ownership = "**Group the cards by file ownership and dependencies.**"
        selectors = (
            "Consult `references/runtime-execution.md` Step 1 for the chosen launch "
            "call's selectors."
        )
        self.assertIn(ownership, planner)
        self.assertIn(selectors, planner)
        self.assertLess(planner.index(ownership), planner.index(selectors))
        self.assertIn(
            "With per-agent model and reasoning-effort selectors, distinct "
            "tier/profile pairs use separate agents in the same guide execution "
            "wave and do not split "
            "otherwise-independent work into another wave",
            planner,
        )
        self.assertIn(
            "Only a call with one session-wide tier puts them in separate guide "
            "execution waves",
            planner,
        )
        self.assertIn(
            "A bare tier range or mixed start profile in an agent line is a plan defect",
            planner,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_published_wave_reader_stays_inside_ownership_first_planning(self) -> None:
        planner = self.planner()
        self.assertGreater(effect_reader_per_agent_count(planner), 0)

        missing_start = planner.replace(
            EFF_02_READER_START,
            "1. **Assemble the cards by",
            1,
        )
        with self.assertRaises(ValueError):
            effect_reader_per_agent_count(missing_start)

        missing_end = planner.replace(
            EFF_02_READER_END,
            "2. **Arrange each guide",
            1,
        )
        with self.assertRaises(ValueError):
            effect_reader_per_agent_count(missing_end)

        missing_clause = planner.replace("per-agent", "per-worker", 1)
        self.assertEqual(effect_reader_per_agent_count(missing_clause), 0)

        prefixed_boundaries = planner.replace(
            EFF_02_READER_START,
            f"Compatibility marker: {EFF_02_READER_START}",
            1,
        ).replace(
            EFF_02_READER_END,
            f"Compatibility marker: {EFF_02_READER_END}",
            1,
        )
        with self.assertRaises(ValueError):
            effect_reader_per_agent_count(prefixed_boundaries)

        start = EFF_02_READER_START_LINE.search(planner)
        end = EFF_02_READER_END_LINE.search(planner, start.end() if start else 0)
        self.assertIsNotNone(start)
        self.assertIsNotNone(end)
        assert start is not None and end is not None
        end_of_range = planner.find("\n", end.end())
        self.assertGreater(end_of_range, end.end())
        fenced_boundaries = (
            planner[: start.start()]
            + "```text\n"
            + planner[start.start() : end_of_range]
            + "\n```"
            + planner[end_of_range:]
        )
        with self.assertRaises(ValueError):
            effect_reader_per_agent_count(fenced_boundaries)

        start_line_end = planner.find("\n", start.end())
        self.assertGreater(start_line_end, start.end())
        fenced_continuation = (
            planner[: start_line_end + 1]
            + "```text\n"
            + planner[start_line_end + 1 : end.start()]
            + "```\n"
            + planner[end.start() :]
        )
        with self.assertRaises(ValueError):
            effect_reader_per_agent_count(fenced_continuation)

        commented_clause = planner.replace(
            "With per-agent model and reasoning-effort selectors,",
            "<!-- With per-agent model and reasoning-effort selectors, -->",
            1,
        )
        with self.assertRaises(ValueError):
            effect_reader_per_agent_count(commented_clause)

        only_outside_clause = missing_clause + "\nper-agent\n"
        self.assertEqual(effect_reader_per_agent_count(only_outside_clause), 0)

        session_wide_clause = planner.replace(
            "With per-agent model and reasoning-effort selectors,",
            "With one session-wide model and reasoning-effort selector,",
            1,
        )
        self.assertEqual(effect_reader_per_agent_count(session_wide_clause), 0)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_planner_and_adapter_share_the_tier_boundary_policy(self) -> None:
        planner = " ".join(self.planner().split())
        adapter = " ".join(
            section_body(
                (ROOT / "references" / "runtime-execution.md").read_text(
                    encoding="utf-8"
                ),
                "## Step 2 — map the reasoning tier",
            ).split()
        )
        shared_policy = (
            "With per-agent model and reasoning-effort selectors,",
            "use separate agents in the same guide execution wave",
            "Only a call with one session-wide tier puts them in separate guide "
            "execution waves",
        )
        for clause in shared_policy:
            with self.subTest(clause=clause):
                self.assertIn(clause, planner)
                self.assertIn(clause, adapter)
        self.assertIn(
            "Default and `promoted` standard cards are distinct pairs", adapter
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_card_template_carries_the_source_reading_and_emission_value(self) -> None:
        template = self.implementation_card_template()
        headings = re.findall(r"(?m)^#### (.+)$", template)
        self.assertEqual(headings.count("Reading at guide time"), 1, headings)
        collapsed_template = " ".join(template.split())
        self.assertIn(
            "self-contained `## Expected effects` `Read how` cell verbatim",
            collapsed_template,
        )
        self.assertIn("its `Value at emission`", collapsed_template)
        self.assertIn(
            "either an exact executable command or a named manual observation",
            collapsed_template,
        )
        self.assertIn("says who reads which observable", collapsed_template)
        self.assertIn("`source carries no expected-effect row`", collapsed_template)
        planner = " ".join(self.planner().split())
        self.assertIn(
            "A card's `#### Context` may not assert a measurement unless `#### "
            "Reading at guide time` carries the self-contained reading that produced "
            "it",
            planner,
        )
        executor = " ".join(
            (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(
            "measured claims carry the verbatim self-contained `Read how` cell "
            "(exact command or named manual observation) and emission value",
            executor,
        )

    # IMPL-83 — the provenance rule bound `#### Context` alone, so a Definition of
    # Done bullet could promise an end state nobody had measured (the IMPL-77 /
    # IV-01 regression). Both halves now live in the card-format span, and this
    # reads the span rather than `self.planner()`: the older whole-file assertion
    # stays green when a correct clause drifts out of the span the source's own
    # reader slices, which is exactly how the first key could silently drop to 0.
    CARD_FORMAT_SPAN_BOUNDS = (
        "## IMPLEMENTATION CARD FORMAT",
        "## New Patterns This Guide Introduces",
    )
    CARD_FORMAT_PROVENANCE_CLAUSES = (
        "`#### Context` may not assert a measurement unless `#### Reading at guide "
        "time` carries the self-contained reading that produced it",
        "`Definition of Done` bullet may not assert one either when the tree, not "
        "the card's own work, makes it true",
        "is a standing obligation and owes no reading",
        # IMPL-3 (round-16 package, OP-03): a corpus sweep's subject is a set of
        # live tracked paths rather than the editing card's files, so the
        # `**Gate reader:**` derivation from `#### Scope` above reaches it never
        # rather than sometimes. This fourth clause is the only one of the four
        # a card's own file set cannot answer by itself.
        "a card whose final `#### Scope` names any file a declared `corpus-sweep` "
        "reads owes that sweep's module a named line in its `#### Definition of "
        "Done`",
        # Round 18 (asystent-2 IMPL-114): a green suite and 78 of 78 stood in for the
        # inherited one-per-request effect, and a DoD planned fewer cases than IMPL-42.
        "A green suite or probe-count bullet never replaces the expected-effect bullet",
        "Planning fewer cases than the source is a narrowing: it needs a `**Decision "
        "needed:**` the operator answers, or leaves the uncovered cases open findings, "
        "never a silently smaller DoD",
    )

    def card_format_span(self, planner: str) -> str:
        start, end = (planner.index(bound) for bound in self.CARD_FORMAT_SPAN_BOUNDS)
        self.assertLess(start, end, "the card-format span bounds are out of order")
        return " ".join(planner[start:end].split())

    def assert_card_format_binds_context_and_dod(self, planner: str) -> None:
        span = self.card_format_span(planner)
        for clause in self.CARD_FORMAT_PROVENANCE_CLAUSES:
            self.assertIn(
                clause,
                span,
                "the card-format span must bind both `#### Context` and `#### "
                "Definition of Done` to a recorded reading, and name the bullet "
                f"shape that owes none; missing: {clause!r}",
            )

    def without_clause(self, planner: str, clause: str) -> str:
        pattern = re.compile(r"\s+".join(re.escape(word) for word in clause.split()))
        mutated, hits = pattern.subn("", planner)
        self.assertEqual(hits, 1, f"expected exactly one {clause!r} to splice out")
        return mutated

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_card_format_span_binds_both_context_and_definition_of_done(self) -> None:
        planner = self.planner()
        self.assert_card_format_binds_context_and_dod(planner)

        for clause in self.CARD_FORMAT_PROVENANCE_CLAUSES:
            with self.assertRaises(AssertionError, msg=clause):
                self.assert_card_format_binds_context_and_dod(
                    self.without_clause(planner, clause)
                )

        # A correct rule written outside the span leaves the source reader at 0.
        # Index 2 ("is a standing obligation...") is not self-contained outside
        # its sentence and is deliberately excluded here, as it always was.
        for clause in (
            self.CARD_FORMAT_PROVENANCE_CLAUSES[:2]
            + self.CARD_FORMAT_PROVENANCE_CLAUSES[3:]
        ):
            relocated = self.without_clause(planner, clause).replace(
                "## GUIDELINES", f"## GUIDELINES\n\n{clause}\n", 1
            )
            self.assertIn(clause, " ".join(relocated.split()), clause)
            with self.assertRaises(AssertionError, msg=clause):
                self.assert_card_format_binds_context_and_dod(relocated)

    # IMPL-2 (round-17 package, OP-03): modification joins creation and removal as the
    # third instruction-derived path kind. Its clause lives in the agent-line section,
    # before `## IMPLEMENTATION CARD FORMAT` and beside the two derivation sentences it
    # extends, so it is deliberately **not** an entry in
    # `CARD_FORMAT_PROVENANCE_CLAUSES` above — that reader slices the card-format span
    # and a clause outside it fails by construction. It carries the same
    # presence-plus-mutation pair here instead.
    SCOPE_MODIFICATION_CLAUSES = (
        "A tracked path a card's own `#### What to do` requires it to change is "
        "derived from that instruction and unioned into the card's `#### Scope` and "
        "its agent line too",
        "where a scoped file's target bytes are asserted by a test module, that "
        "module is unioned in as well, derived by reading which tracked `tests/*.py` "
        "name that path, never from a written list",
    )

    def assert_agent_line_derives_a_modification(self, planner: str) -> None:
        prose = " ".join(planner.split())
        for clause in self.SCOPE_MODIFICATION_CLAUSES:
            self.assertIn(
                clause,
                prose,
                "the agent-line section must derive a required modification path "
                "from the card's own instruction, and union in the module that pins "
                f"the scoped file's bytes; missing: {clause!r}",
            )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_agent_line_section_derives_a_required_modification_path(self) -> None:
        planner = self.planner()
        self.assert_agent_line_derives_a_modification(planner)
        for clause in self.SCOPE_MODIFICATION_CLAUSES:
            with self.assertRaises(AssertionError, msg=clause):
                self.assert_agent_line_derives_a_modification(
                    self.without_clause(planner, clause)
                )

    # IMPL-3 (round-16 package, OP-03): the fourth provenance clause above obliges
    # a card to name a `corpus-sweep`'s module in its own DoD, but that obligation
    # is satisfiable only while some `GATE_COMMANDS` module still declares one. This
    # reader derives the live census rather than trusting the prose, so the clause
    # can never be silently satisfied by a repository that has no sweeps left.
    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_declared_corpus_sweep_still_exists_among_the_gate_command_modules(
        self,
    ) -> None:
        modules = gate_command_test_modules()
        self.assertGreater(
            len(modules),
            0,
            "GATE_COMMANDS names no tests.* module any more; the census below "
            "would then be vacuously zero rather than a real absence",
        )

        sweeping = 0
        for dotted in modules:
            importlib.import_module(dotted)
            for case in module_test_cases(dotted):
                if CORPUS_SWEEP_SCOPE in declared_gate_scopes(case):
                    sweeping += 1
        self.assertGreater(
            sweeping,
            0,
            "no GATE_COMMANDS module declares a corpus-sweep test any more; the "
            "card-format's fourth provenance clause would then bind a class with "
            "nothing left to name",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_planner_costs_a_kept_bundle_in_wave_boundaries(self) -> None:
        planner = " ".join(self.planner().split())
        self.assertIn("extra guide-execution-wave boundary", planner)
        self.assertIn("names the cards paying the uplift", planner)
        # The escape clause OP-01 (1413) removed: ownership never forces the mixture.
        self.assertIn("may **not** cite file ownership as the reason", planner)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_the_uplift_rule_has_exactly_one_home(self) -> None:
        # Planner, adapter and executor must agree with one statement and two
        # citations. Derived from the invariant, so a fourth home anywhere in the
        # active instructions reddens this — not only in the three files the cards
        # happened to touch.
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(narrowed_records(records))
        if not paths:
            self.skipTest(empty_staged_subject_reason("active-instruction Markdown"))
        if sweeping_the_whole_corpus():
            self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        wording = re.compile(r"max\(\)|take the highest", re.IGNORECASE)
        homes = sorted(
            path.relative_to(ROOT).as_posix()
            for path in paths
            if wording.search(path.read_text(encoding="utf-8"))
        )
        # Narrowed, the answerable half is "no subject in view is a second home"; the
        # existence half needs the corpus and is asserted where the corpus is.
        self.assertEqual([home for home in homes if home != UPLIFT_RULE_HOME], [])
        if sweeping_the_whole_corpus():
            self.assertEqual(homes, [UPLIFT_RULE_HOME])

    @gate_scope(CORPUS_SWEEP_SCOPE)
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
        paths = active_instruction_markdown(narrowed_records(records))
        if not paths:
            self.skipTest(empty_staged_subject_reason("active-instruction Markdown"))
        if sweeping_the_whole_corpus():
            self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        wording = re.compile(
            r"An omitted model or effort \(silent inheritance\) is",
            re.IGNORECASE,
        )
        homes = sorted(
            path.relative_to(ROOT).as_posix()
            for path in paths
            # Normalized: the statement wraps mid-phrase in the adapter as shipped, so
            # matching raw text would pin a line break rather than the rule (IMPL-7).
            if wording.search(" ".join(path.read_text(encoding="utf-8").split()))
        )
        self.assertEqual([home for home in homes if home != EFFORT_RULE_HOME], [])
        if sweeping_the_whole_corpus():
            self.assertEqual(homes, [EFFORT_RULE_HOME])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_adapter_owns_the_kept_bundle_resolution(self) -> None:
        reference = " ".join(RUNTIME_REFERENCE.read_text(encoding="utf-8").split())
        self.assertIn("runs at the strongest tier among its cards", reference)
        self.assertIn(
            "the guide-execution-wave boundary the split would have cost", reference
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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


# --- the wave axis: five logical relations, and a dependency graph read both ways -----
#
# `docs/audits/operator-findings-20260903-2109-wave-axis-logic.md#OP-01`/`#OP-02` and
# `…-1818-verify-report-20260903-2044.md#IV-11`. File ownership is not the whole axis:
# five relations a path-disjointness packer cannot see decide wave order, and one of
# them decides that two cards share an agent rather than an order at all.
STEP_FOUR_EXTENDS_SENTENCE = (
    "**A card extends an artifact a sibling creates this round** — both go to the "
    "**same agent**, never"
)
STEP_FOUR_FAIL_CLOSED_SENTENCE = (
    "**Fail closed.** A pair whose relation cannot be derived from those declarations "
    "shares one agent or"
)
# The fourth relation. `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-03`:
# `IMPL-45` and `IMPL-61` of the `…-1818` guide both wrote
# `tests/fixtures/skill-behaviour/context-budget.json`, which neither card names anywhere, so a
# packer reading only declarations called them disjoint and they collided on cherry-pick.
STEP_FOUR_BOUND_MEASUREMENT_SENTENCE = (
    "4. **A card's edit moves a value recorded elsewhere** — this repository binds "
    "recorded byte counts,\n"
    "   fixtures and baselines to the files they measure, so the paths its tests "
    "actually touch\n"
    "   beyond its declared list are that card's too, and two cards forced to rewrite "
    "one recorded\n"
    "   value take an **ordered wave**."
)
STEP_FOUR_CONTEXT_BUDGET_EXCEPTION = (
    "The context-budget re-record is the integration writer's step, so two cards "
    "that both grow a mandatory-path file are not ordered by this relation; the "
    "integration writer reconciles their combined effect once, and the relation "
    "stays unchanged for every other recorded value."
)
STEP_FOUR_POST_REMOVAL_SENTENCE = (
    "5. **A card whose subject exists only after a sibling's removal** — it takes a "
    "**later wave** than\n"
    "   the removal card; an isolated worktree cannot measure that post-removal "
    "subject before the\n"
    "   sibling's deletion has been integrated."
)
MIXED_TIER_TABLE_HEADER = (
    "| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile "
    "| Dependencies | Target repository | Fast lane | Wave lane | Full lane |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|\n"
)
SYNTHETIC_DEPENDENCY_GUIDE = """### IMPL-9: Earlier card

**Wave:** 1

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: Later card

**Wave:** 2

#### Dependencies
- Blocked by: none
- Blocks: IMPL-9
"""


def step_four_relation_reading(planner: str) -> dict[str, int]:
    """`#OP-01`'s own reader, kept verbatim so the card stays falsifiable here."""
    section = planner.split("### Step 4:")[1].split("### Step 5:")[0]

    def count(pattern: str) -> int:
        return len(re.findall(pattern, section, re.IGNORECASE))

    return {
        "reads_a_file_it_does_not_own": count("does not own") + count("not its own"),
        "measures_a_siblings_bytes": count(r"measure[^.]{0,80}byte")
        + count(r"record[^.]{0,80}byte"),
        "extends_a_created_artifact": count(r"extend[^.]{0,90}creat"),
        "same_agent_packing_rule": count(r"same agent[^.]{0,120}extend")
        + count(r"extend[^.]{0,120}same agent")
        + count(r"same agent[^.]{0,120}immutab"),
        "binds_a_recorded_measurement": count(r"bind[^.]{0,90}measure")
        + count(r"actually touch[^.]{0,60}declared"),
        "post_removal_subject": count(r"remov[^.]{0,200}(?:later|subsequent) wave"),
        "fail_closed": count("fail clos"),
    }


def execution_plan_relation_fields(planner: str) -> int:
    """`#OP-02`'s own reader: the emitted plan names the relation that forced it."""
    section = planner.split("## EXECUTION PLAN")[1]

    def count(pattern: str) -> int:
        return len(re.findall(pattern, section, re.IGNORECASE))

    return count("relation") + count("forced by") + count("ordered because")


def mixed_tier_plan(first: str, second: str, cell: str) -> str:
    """One wave, two agent lines, and the table cell a planner writes for them."""
    return (
        "**Start profile:** default\n\n"
        "## Execution plan\n\n"
        "### Guide execution wave 1 (parallel)\n"
        f"- **Agent 1 — Workstream A: a** — IMPL-1 — files: `a` — complexity: M — "
        f"reasoning: {first}\n"
        f"- **Agent 2 — Workstream B: b** — IMPL-2 — files: `b` — complexity: M — "
        f"reasoning: {second}\n\n"
        + MIXED_TIER_TABLE_HEADER
        + f"| 1 | 2 | 2 | M | {cell} | default | none | `r` | `full` | `full` | `cmd` |\n"
    )


class WaveAxisRelationTests(unittest.TestCase):
    """The wave axis is disjointness plus logic, and tier is an agent property."""

    def planner(self) -> str:
        return (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_step_four_names_five_derivable_wave_relations(self) -> None:
        reading = step_four_relation_reading(self.planner())
        for key, value in reading.items():
            with self.subTest(relation=key):
                self.assertGreater(value, 0, reading)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_same_agent_and_fail_closed_sentences_are_load_bearing(self) -> None:
        planner = self.planner()
        self.assertIn(STEP_FOUR_EXTENDS_SENTENCE, planner)
        self.assertIn(STEP_FOUR_FAIL_CLOSED_SENTENCE, planner)
        without_same_agent = planner.replace(STEP_FOUR_EXTENDS_SENTENCE, "", 1)
        self.assertEqual(
            step_four_relation_reading(without_same_agent)["same_agent_packing_rule"],
            0,
        )
        without_fail_closed = planner.replace(STEP_FOUR_FAIL_CLOSED_SENTENCE, "", 1)
        self.assertEqual(
            step_four_relation_reading(without_fail_closed)["fail_closed"], 0
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_bound_measurement_sentence_is_load_bearing(self) -> None:
        # The relation a declaration-only packer cannot reach: the card's own text names
        # no fixture, so only the binding between a file and the value recorded over it
        # puts the two cards in an order. Deleting the sentence must lose the key, not
        # leave it standing on some other paragraph's wording.
        planner = self.planner()
        self.assertIn(STEP_FOUR_BOUND_MEASUREMENT_SENTENCE, planner)
        self.assertGreater(
            step_four_relation_reading(planner)["binds_a_recorded_measurement"], 0
        )
        without_binding = planner.replace(STEP_FOUR_BOUND_MEASUREMENT_SENTENCE, "", 1)
        self.assertEqual(
            step_four_relation_reading(without_binding)["binds_a_recorded_measurement"],
            0,
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_context_budget_rerecord_is_the_relation_four_integration_exception(
        self,
    ) -> None:
        planner = self.planner()
        self.assertIn(STEP_FOUR_CONTEXT_BUDGET_EXCEPTION, planner)
        without_exception = planner.replace(STEP_FOUR_CONTEXT_BUDGET_EXCEPTION, "", 1)
        self.assertNotIn(STEP_FOUR_CONTEXT_BUDGET_EXCEPTION, without_exception)
        self.assertGreater(
            step_four_relation_reading(without_exception)[
                "binds_a_recorded_measurement"
            ],
            0,
            "the exception must not erase relation four itself",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_post_removal_relation_sentence_is_load_bearing(self) -> None:
        planner = self.planner()
        self.assertIn(STEP_FOUR_POST_REMOVAL_SENTENCE, planner)
        self.assertGreater(
            step_four_relation_reading(planner)["post_removal_subject"], 0
        )
        without_relation = planner.replace(STEP_FOUR_POST_REMOVAL_SENTENCE, "", 1)
        self.assertEqual(
            step_four_relation_reading(without_relation)["post_removal_subject"], 0
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_extends_relation_never_resolves_to_a_later_wave(self) -> None:
        section = self.planner().split("### Step 4:")[1].split("### Step 5:")[0]
        extends = section[section.index("**A card extends an artifact") :]
        extends = extends[: extends.index("**Fail closed.**")]
        self.assertIn("same agent", extends)
        self.assertIn("never", extends[: extends.index("later wave")])
        self.assertIn("immutable", extends)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_emitted_plan_names_the_relation_that_forced_each_ordering(
        self,
    ) -> None:
        planner = self.planner()
        self.assertGreater(execution_plan_relation_fields(planner), 0)
        blocks = [
            block
            for block in markdown_blocks(ROOT / "impl-guide" / "SKILL.md")
            if TEMPLATE_MARKERS["execution-plan"] in block
        ]
        self.assertEqual(len(blocks), 1)
        self.assertIn(
            "Name, for every ordered wave pair and every shared agent, which relation "
            "forced it",
            " ".join(blocks[0].split()),
        )
        # Every ordered wave in the template demonstrates the field, so deleting any
        # one of them reddens this rather than leaving a count that still passes.
        lines = blocks[0].splitlines()
        ordered = [
            index
            for index, line in enumerate(lines)
            if WAVE_HEADING.match(line) is not None and "after wave" in line
        ]
        self.assertTrue(ordered, "the template shows no ordered wave")
        for index in ordered:
            with self.subTest(wave=lines[index]):
                self.assertTrue(
                    lines[index + 1].startswith("- Relation forced by:"),
                    lines[index + 1],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_template_wave_headings_no_longer_carry_a_tier(self) -> None:
        blocks = [
            block
            for block in markdown_blocks(ROOT / "impl-guide" / "SKILL.md")
            if TEMPLATE_MARKERS["execution-plan"] in block
        ]
        self.assertEqual(len(blocks), 1)
        headings = [
            line
            for line in blocks[0].splitlines()
            if WAVE_HEADING.match(line) is not None
        ]
        self.assertTrue(headings)
        for heading in headings:
            with self.subTest(heading=heading):
                self.assertEqual(named_value_sequence(heading, TIER_WORDS), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_wave_carries_its_agent_tiers_in_agent_order(self) -> None:
        single = execution_plan_assignments(
            mixed_tier_plan("standard", "standard", "standard")
        )
        self.assertEqual(single[2], [])
        for cell in ("standard", "standard, high"):
            with self.subTest(cell=cell):
                waves, agents, defects = execution_plan_assignments(
                    mixed_tier_plan("standard", "high", cell)
                )
                self.assertEqual(defects, [])
                self.assertEqual(waves, {1: (cell, "default")})
                self.assertEqual(
                    agents, {1: [("standard", "default"), ("high", "default")]}
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_wave_cell_out_of_agent_order_is_a_plan_defect(self) -> None:
        _, _, defects = execution_plan_assignments(
            mixed_tier_plan("economy", "standard", "standard, economy")
        )
        self.assertIn(
            "wave 1 agent assignment ('economy, standard', 'default') disagrees with "
            "wave assignment ('standard, economy', 'default')",
            defects,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_wave_cell_naming_a_tier_no_agent_carries_is_a_plan_defect(self) -> None:
        _, _, defects = execution_plan_assignments(
            mixed_tier_plan("economy", "standard", "high")
        )
        self.assertIn(
            "wave 1 agent assignment ('economy, standard', 'default') disagrees with "
            "wave assignment ('high', 'default')",
            defects,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_one_agent_line_still_resolves_to_exactly_one_tier(self) -> None:
        _, _, defects = execution_plan_assignments(
            mixed_tier_plan("standard, high", "standard", "standard")
        )
        self.assertIn("wave 1 agent has no single reasoning tier", defects)
        self.assertEqual(
            len(
                bare_tier_ranges(mixed_tier_plan("economy → high", "standard", "high"))
            ),
            1,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_wave_cell_naming_no_tier_at_all_is_still_a_plan_defect(self) -> None:
        _, _, defects = execution_plan_assignments(
            mixed_tier_plan("economy", "standard", "mixed — see below")
        )
        self.assertIn("wave 1 has no single reasoning tier", defects)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_wave_dependency_reading_counts_the_1818_inversions(self) -> None:
        record = "docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md"
        reading = guide_wave_dependency_reading(
            (ROOT / record).read_text(encoding="utf-8")
        )
        self.assertEqual(len(reading.inverted_occurrences), 21)
        self.assertEqual(len(set(reading.inverted_occurrences)), 20)
        # One further edge is visible only through `- Blocks:`, which is exactly the
        # declaration a `- Blocked by:`-only packer cannot see.
        self.assertEqual(len(reading.inverted_edges), 21)
        self.assertEqual(len(reading.asymmetric_edges), 11)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_this_guide_declares_no_inverted_dependency(self) -> None:
        record = "docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md"
        reading = guide_wave_dependency_reading(
            (ROOT / record).read_text(encoding="utf-8")
        )
        self.assertEqual(reading.inverted_occurrences, ())
        self.assertEqual(reading.inverted_edges, ())

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_blocks_only_inversion_is_one_defect_naming_both_cards(self) -> None:
        reading = guide_wave_dependency_reading(SYNTHETIC_DEPENDENCY_GUIDE)
        self.assertEqual(reading.inverted_occurrences, ())
        self.assertEqual(reading.inverted_edges, (("IMPL-12", "IMPL-9"),))
        inversions = [defect for defect in reading.defects if "later wave" in defect]
        self.assertEqual(len(inversions), 1)
        self.assertIn("IMPL-12", inversions[0])
        self.assertIn("IMPL-9", inversions[0])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_none_and_nothing_declare_no_edge_and_one_wave_is_no_inversion(
        self,
    ) -> None:
        same_wave = SYNTHETIC_DEPENDENCY_GUIDE.replace(
            "### IMPL-12: Later card\n\n**Wave:** 2",
            "### IMPL-12: Later card\n\n**Wave:** 1",
            1,
        )
        reading = guide_wave_dependency_reading(same_wave)
        self.assertEqual(reading.inverted_edges, ())
        cardless = SYNTHETIC_DEPENDENCY_GUIDE.replace(
            "- Blocks: IMPL-9", "- Blocks: nothing", 1
        )
        self.assertEqual(guide_wave_dependency_reading(cardless).defects, ())


# `OP-02` (round-12 package) fixture: one agent line per case. Agent 1's card is fully
# named; Agent 2's line omits one of its card's two files; Agent 3's line names a file
# inside the directory its card declares (the trailing-slash prefix relation reads both
# ways); Agent 4's line is free-form prose and is not this reader's subject; Agent 5's
# line is the literal `none` while its card names a real file.
SYNTHETIC_COVERAGE_GUIDE = """## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: covered** — IMPL-1 — files: `a/one.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: omitted** — IMPL-2 — files: `b/two.py` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: directory** — IMPL-3 — files: `docs/reports/summary.md` — complexity: S — reasoning: standard
- **Agent 4 — Workstream D: prose** — IMPL-4 — files: the shared conversion helpers — complexity: S — reasoning: standard
- **Agent 5 — Workstream E: none** — IMPL-5 — files: none — complexity: S — reasoning: standard

### IMPL-1: Covered card

**Wave:** 1

#### Scope
- Files: `a/one.py`
- New files: none

### IMPL-2: Omitted card

**Wave:** 1

#### Scope
- Files: `b/two.py`, `b/three.py`
- New files: none

### IMPL-3: Directory card

**Wave:** 1

#### Scope
- Files: `docs/reports/`
- New files: none

### IMPL-4: Prose card

**Wave:** 1

#### Scope
- Files: `some/real/path.py`
- New files: none

### IMPL-5: None-declared card

**Wave:** 1

#### Scope
- Files: `c/five.py`
- New files: none
"""


BLOCKED_ROUND_RECARD_HEADING = (
    "### Blocked-round re-carding route (only when the prior round's verification "
    "was blocked)"
)
RECORD_ONLY_CLOSES_ON_READING_SENTENCE = (
    "A record-only re-card closes its finding on the reading, not on new bytes:"
)


class BlockedRoundRecardingContractTests(unittest.TestCase):
    """`impl-guide` documents the blocked-round re-carding route, and
    `references/review-lifecycle.md` states that a record-only re-card closes its
    finding on the reading, not on new bytes — this pins both (`OP-03` of round 15,
    `IMPL-19`)."""

    def planner(self) -> str:
        return (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")

    def lifecycle(self) -> str:
        return (ROOT / "references" / "review-lifecycle.md").read_text(encoding="utf-8")

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_impl_guide_documents_the_blocked_round_re_carding_route(self) -> None:
        planner = self.planner()
        self.assertIn(BLOCKED_ROUND_RECARD_HEADING, planner)
        self.assertRegex(planner, re.compile(r"blocked[^.]{0,200}re-card", re.S | re.I))
        without_route = planner.replace(BLOCKED_ROUND_RECARD_HEADING, "", 1)
        self.assertNotIn(BLOCKED_ROUND_RECARD_HEADING, without_route)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_lifecycle_states_a_record_only_re_card_closes_on_the_reading(
        self,
    ) -> None:
        lifecycle = self.lifecycle()
        self.assertIn(RECORD_ONLY_CLOSES_ON_READING_SENTENCE, lifecycle)
        self.assertRegex(
            lifecycle, re.compile(r"record-only[^.]{0,200}reading", re.S | re.I)
        )
        without_sentence = lifecycle.replace(
            RECORD_ONLY_CLOSES_ON_READING_SENTENCE, "", 1
        )
        self.assertNotIn(RECORD_ONLY_CLOSES_ON_READING_SENTENCE, without_sentence)


class AgentLineCardPathCoverageTests(unittest.TestCase):
    """OP-02 (round-12 package): an agent line's files are its cards' own union."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_round_10_guide_agent_line_covers_every_card_file_except_one(self) -> None:
        record = (
            "docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-"
            "package-impl-guide-20260906-1410.md"
        )
        defects = agent_line_omits_card_path(
            (ROOT / record).read_text(encoding="utf-8")
        )
        self.assertEqual(
            defects,
            [
                "card IMPL-12 names "
                "`docs/cycle-state/worker-reports/README-round10-iv09-1301.md`, "
                "but its agent line omits it"
            ],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_this_guides_own_agent_lines_cover_every_card_file(self) -> None:
        record = (
            "docs/impl-guides/operator-findings-20260906-1952-round-12-package-"
            "impl-guide-20260906-2147.md"
        )
        defects = agent_line_omits_card_path(
            (ROOT / record).read_text(encoding="utf-8")
        )
        self.assertEqual(defects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_directory_prefix_and_prose_are_handled_while_none_still_omits(
        self,
    ) -> None:
        """Agent 2 omits one path, Agent 3's directory prefix reads both ways,
        Agent 4's prose line is not this reader's subject, and Agent 5's literal
        `none` covers nothing its card names."""
        defects = agent_line_omits_card_path(SYNTHETIC_COVERAGE_GUIDE)
        self.assertEqual(
            defects,
            [
                "card IMPL-2 names `b/three.py`, but its agent line omits it",
                "card IMPL-5 names `c/five.py`, but its agent line omits it",
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_agent_line_of_none_omits_every_real_card_file(self) -> None:
        guide = SYNTHETIC_COVERAGE_GUIDE.replace(
            "- **Agent 1 — Workstream A: covered** — IMPL-1 — files: `a/one.py` — "
            "complexity: S — reasoning: standard",
            "- **Agent 1 — Workstream A: covered** — IMPL-1 — files: none — "
            "complexity: S — reasoning: standard",
            1,
        )
        defects = agent_line_omits_card_path(guide)
        self.assertIn(
            "card IMPL-1 names `a/one.py`, but its agent line omits it", defects
        )


QUOTED_PLAN_HEADING_GUIDE = """### IMPL-1: A card that quotes the plan heading

**Wave:** 1

#### What to do

Slice the guide at the heading it writes:

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 9 — Workstream Z: decoy** — IMPL-9 — files: `z/decoy.py` — complexity: S \
— reasoning: economy

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: real** — IMPL-1 — files: `a/one.py` — complexity: S \
— reasoning: standard

## Handoff
- Next: `none`
"""


REQUIRED_NEW_PATH_GUIDE = """### IMPL-1: Declared on both sides

**Wave:** 1

#### What to do

Move the section verbatim into `tools/made.py`, cited by the three skills that reach it.

#### Scope
- Files: `tools/other.py`
- New files: `tools/made.py`

### IMPL-2: Declared on neither side

**Wave:** 1

#### What to do

Move the section verbatim into `references/moved.md`, cited conditionally.

#### Scope
- Files: `tools/existing.py`
- New files: none

### IMPL-3: Names no path to create

**Wave:** 1

#### What to do

Rewrite the sentence in `tools/third.py` so it states the rule.

#### Scope
- Files: `tools/third.py`
- New files: none

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: declared** — IMPL-1 — files: `tools/other.py`, \
`tools/made.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: undeclared** — IMPL-2 — files: `tools/existing.py` \
— complexity: S — reasoning: standard
- **Agent 3 — Workstream C: no new path** — IMPL-3 — files: `tools/third.py` \
— complexity: S — reasoning: standard
"""


REQUIRED_REMOVAL_PATH_GUIDE = """### IMPL-1: Declared removal

**Wave:** 1

#### What to do

Delete `legacy/declared/` after moving its supported entry point.

#### Scope
- Files: `legacy/declared/`
- New files: none

### IMPL-2: Undeclared removal

**Wave:** 1

#### What to do

Remove `legacy/omitted/` from this repository.

#### Scope
- Files: `tools/existing.py`
- New files: none

### IMPL-3: Post-removal subject too early

**Wave:** 1

#### What to do

The checker loses its subject with the removal of `legacy/declared/`.

#### Scope
- Files: `tests/test_checker.py`
- New files: none

### IMPL-4: Post-removal subject ordered

**Wave:** 2

#### What to do

The fixture loses its subject with the removal of `legacy/declared/`.

#### Scope
- Files: `tests/test_fixture.py`
- New files: none

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: declared** — IMPL-1 — files: `legacy/declared/` \
— complexity: S — reasoning: standard
- **Agent 2 — Workstream B: undeclared** — IMPL-2 — files: `tools/existing.py` \
— complexity: S — reasoning: standard
- **Agent 3 — Workstream C: too early** — IMPL-3 — files: `tests/test_checker.py` \
— complexity: S — reasoning: standard

### Guide execution wave 2 (after wave 1)
- **Agent 4 — Workstream D: ordered** — IMPL-4 — files: `tests/test_fixture.py` \
— complexity: S — reasoning: standard
"""


class ExecutionPlanAnchoringTests(unittest.TestCase):
    """OP-12 (round-13 package): the plan slice anchors, and takes the last one."""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_card_quoting_the_heading_is_not_the_plan(self) -> None:
        section = execution_plan_section(QUOTED_PLAN_HEADING_GUIDE)
        self.assertIn("Agent 1 — Workstream A: real", section)
        self.assertNotIn("decoy", section)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_fixture_discriminates_because_a_first_slice_reads_the_card(
        self,
    ) -> None:
        """The negative case the rule exists for: the naive slice returns the card."""
        first = QUOTED_PLAN_HEADING_GUIDE.index(PLAN_SECTION_HEADING)
        last = QUOTED_PLAN_HEADING_GUIDE.rindex("\n" + PLAN_SECTION_HEADING) + 1
        self.assertLess(first, last, "the fixture no longer quotes the heading twice")
        self.assertIn("decoy", QUOTED_PLAN_HEADING_GUIDE[first:last])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_section_stops_at_the_next_top_level_heading(self) -> None:
        self.assertNotIn(
            "## Handoff", execution_plan_section(QUOTED_PLAN_HEADING_GUIDE)
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_guide_with_no_line_anchored_heading_yields_nothing(self) -> None:
        self.assertEqual(
            execution_plan_section("a sentence naming `## Execution plan` inline\n"), ""
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_this_guides_own_plan_slice_carries_its_waves(self) -> None:
        record = (
            "docs/impl-guides/operator-findings-20260907-1003-round-13-package-"
            "impl-guide-20260907-1127.md"
        )
        section = execution_plan_section((ROOT / record).read_text(encoding="utf-8"))
        self.assertIn("### Guide execution wave 1 (parallel)", section)
        self.assertNotIn("#### Definition of Done", section)


class ForeignCreationOwnershipGateTests(unittest.TestCase):
    """`#OP-03` (round 29): the creation-owner reader runs through the real staged gate.

    F-136 measured the false green: a foreign target whose staged guide required a
    creation declared on neither side passed the dispatcher-produced runtime reader
    with exit 0, because the reader inspected the toolkit checkout. These controls
    build a real foreign repository, bind it exactly as `tools/lifecycle_gate_dispatch.py`
    binds a staged subject — `LIFECYCLE_GATE_TARGET_ROOT` beside the validated staged
    path list — and run the live sweep in a fresh interpreter under that environment.
    The defective guide refuses naming the card and the path, the corrected
    declarations pass the same route, a defective guide already committed is found by
    the committed prospective sweep, and a quoted creation that is no instruction stays
    clean. The subprocess runs the `tests.test_runtime_execution_contract` half of the
    dispatcher's own `argv`, so every reading here is the reader's, never a
    re-derivation of it.
    """

    SWEEP = (
        "tests.test_runtime_execution_contract.RuntimeExecutionContractTests."
        "test_every_prospective_guide_declares_each_required_creation_owner"
    )
    GUIDE_PATH = "docs/impl-guides/guide-20260101-0900.md"
    CREATION = "Move the section verbatim into `src/new_guard.py`, cited conditionally."
    WAVE_TABLE = (
        "| Guide execution wave | Agents | Cards | Complexity | Reasoning "
        "| Start profile | Dependencies | Target repository | Fast lane | Wave lane "
        "| Full lane |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|\n"
        "| 1 | 1 | 1 | S | standard | default | none | `.` | `full` | `full` "
        "| `python3 -m unittest` |\n"
    )

    def setUp(self) -> None:
        from tests.test_foreign_repo_gate import GUIDE, REPORT

        self.base_guide = GUIDE
        self._tmp = tempfile.TemporaryDirectory(prefix="plumbrule-foreign-gate-")
        self.addCleanup(self._tmp.cleanup)
        self.target = Path(self._tmp.name) / "target"
        self.target.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Disposable target")
        self.git("config", "user.email", "target@example.invalid")
        report = self.target / "docs" / "audits" / "code-review-report-v1.md"
        report.parent.mkdir(parents=True)
        report.write_text(REPORT, encoding="utf-8")
        (self.target / "src").mkdir()
        (self.target / "src" / "billing.py").write_text(
            "def charge(amount):\n    return amount\n", encoding="utf-8"
        )
        self.git("add", ".")
        self.git("-c", "core.hooksPath=/dev/null", "commit", "-qm", "baseline")

    def git(self, *arguments: str) -> str:
        return subprocess.run(
            ["git", *arguments],
            cwd=self.target,
            check=True,
            text=True,
            capture_output=True,
        ).stdout

    def guide(self, *, scope: bool, agent: bool, step: str | None = None) -> str:
        """The fixture guide with the creation declared on the requested sides."""

        files = "`src/billing.py`" + (", `src/new_guard.py`" if scope else "")
        new_files = "`src/new_guard.py`" if scope else "none"
        agent_files = "`src/billing.py`" + (", `src/new_guard.py`" if agent else "")
        text = self.base_guide.replace(
            "# Guide", "# Guide\n\n**Start profile:** default", 1
        )
        text = text.replace(
            "**Source:** `docs/audits/code-review-report-v1.md#CR-01`",
            "**Source:** `docs/audits/code-review-report-v1.md#CR-01`\n"
            "**Wave:** 1\n**Reasoning tier:** standard",
            1,
        )
        text = text.replace(
            "#### Definition of Done",
            f"#### What to do\n\n{step or self.CREATION}\n\n#### Scope\n"
            f"- Files: {files}\n- New files: {new_files}\n\n#### Definition of Done",
            1,
        )
        return text.replace(
            "## Handoff",
            "## Execution plan\n\n### Guide execution wave 1 (sequential)\n"
            f"- **Agent 1 — Workstream A: billing** — IMPL-1 — files: {agent_files} "
            f"— complexity: S — reasoning: standard\n\n{self.WAVE_TABLE}\n## Handoff",
            1,
        )

    def stage(self, text: str) -> None:
        path = self.target / self.GUIDE_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.git("add", "--", self.GUIDE_PATH)

    def bound_environment(self, staged: tuple[str, ...]) -> dict[str, str]:
        """The exact environment the dispatcher binds for the runtime reader."""

        command = lifecycle_gate_dispatch.commands_for_gate_ids(
            (lifecycle_gate_dispatch.GateId.RUNTIME_READER,),
            target_root=self.target,
            staged_paths=staged,
        )[0]
        self.assertIn("tests.test_runtime_execution_contract", command.argv)
        bound = dict(command.env)
        self.assertEqual(
            bound[lifecycle_gate_dispatch.ARTIFACT_TARGET_ROOT_ENVIRONMENT],
            str(self.target.resolve()),
        )
        if staged:
            self.assertEqual(
                json.loads(bound[lifecycle_gate_dispatch.STAGED_SUBJECT_ENVIRONMENT]),
                list(staged),
            )
        else:
            self.assertNotIn(lifecycle_gate_dispatch.STAGED_SUBJECT_ENVIRONMENT, bound)
        inherited = {
            name: value
            for name, value in os.environ.items()
            if not name.startswith("LIFECYCLE_GATE_")
        }
        return {**inherited, **bound}

    def run_sweep(
        self, environment: dict[str, str]
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "unittest", self.SWEEP],
            cwd=ROOT,
            env=environment,
            text=True,
            capture_output=True,
            check=False,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_staged_guide_declaring_no_creation_owner_is_refused_by_the_live_gate(
        self,
    ) -> None:
        self.stage(self.guide(scope=False, agent=False))
        before = self.git("status", "--porcelain")
        result = self.run_sweep(self.bound_environment((self.GUIDE_PATH,)))
        self.assertNotEqual(0, result.returncode, result.stderr[-1500:])
        for fragment in (
            self.GUIDE_PATH,
            "card IMPL-1 must create `src/new_guard.py`",
            "`#### Scope` omits it",
            "agent line omits it",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, result.stderr)
        self.assertEqual(before, self.git("status", "--porcelain"))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_declaring_the_creation_on_both_sides_passes_the_same_gate(self) -> None:
        text = self.guide(scope=True, agent=True)
        # The fixture is header-clean by construction, so a refusal below is the
        # creation reader's own and never a plan-shape defect of this fixture.
        self.assertEqual([], guide_card_plan_assignments(text)[2])
        self.stage(text)
        result = self.run_sweep(self.bound_environment((self.GUIDE_PATH,)))
        self.assertEqual(0, result.returncode, result.stderr[-1500:])
        self.assertIn("\nOK", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_defective_guide_already_committed_is_found_by_the_committed_sweep(
        self,
    ) -> None:
        self.stage(self.guide(scope=False, agent=False))
        self.git("-c", "core.hooksPath=/dev/null", "commit", "-qm", "defective guide")
        # A foreign repository carries no toolkit-history boundary, so its whole
        # committed guide corpus is prospective to the installed reader.
        additions = tracked_guide_additions(self.target)
        self.assertIsNotNone(additions)
        guides = tracked_guides_added_after(
            GUIDE_CREATION_OWNERSHIP_BOUNDARY_COMMIT, additions, root=self.target
        )
        self.assertIsNotNone(guides)
        self.assertIn(self.GUIDE_PATH, guides or [])
        result = self.run_sweep(self.bound_environment(()))
        self.assertNotEqual(0, result.returncode, result.stderr[-1500:])
        self.assertIn("card IMPL-1 must create `src/new_guard.py`", result.stderr)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_quoted_creation_that_is_no_instruction_stays_clean(self) -> None:
        step = (
            'The sibling card reads "move the section into `src/new_guard.py`"; '
            "leave that to it."
        )
        text = self.guide(scope=False, agent=False, step=step)
        self.assertEqual(
            [], card_required_new_path_defects(text, target_root=self.target)
        )
        self.stage(text)
        result = self.run_sweep(self.bound_environment((self.GUIDE_PATH,)))
        self.assertEqual(0, result.returncode, result.stderr[-1500:])


class RequiredNewPathTests(unittest.TestCase):
    """OP-09 (round-13 package): a required new path is in the scope and the line."""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_declared_new_path_is_clean_and_an_undeclared_one_names_both_sides(
        self,
    ) -> None:
        self.assertEqual(
            card_required_new_path_defects(REQUIRED_NEW_PATH_GUIDE),
            [
                "card IMPL-2 must create `references/moved.md`, but its "
                "`#### Scope` omits it",
                "card IMPL-2 must create `references/moved.md`, but its agent line "
                "omits it",
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_declaring_the_path_in_the_scope_alone_still_names_the_agent_line(
        self,
    ) -> None:
        guide = REQUIRED_NEW_PATH_GUIDE.replace(
            "- Files: `tools/existing.py`\n- New files: none",
            "- Files: `tools/existing.py`\n- New files: `references/moved.md`",
            1,
        )
        self.assertEqual(
            card_required_new_path_defects(guide),
            [
                "card IMPL-2 must create `references/moved.md`, but its agent line "
                "omits it"
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_card_naming_no_creation_target_is_not_this_readers_subject(self) -> None:
        guide = REQUIRED_NEW_PATH_GUIDE.replace(
            "Move the section verbatim into `references/moved.md`, cited conditionally.",
            "Rewrite the sentence in `tools/existing.py` so it states the rule.",
            1,
        )
        self.assertEqual(card_required_new_path_defects(guide), [])

    def stepped(self, step: str) -> str:
        """`REQUIRED_NEW_PATH_GUIDE` with `IMPL-2`'s step replaced, nothing else.

        `IMPL-2` is the card that declares the path on neither side, so whatever this
        reader still derives from the substituted step shows up as a defect.
        """
        return REQUIRED_NEW_PATH_GUIDE.replace(
            "Move the section verbatim into `references/moved.md`, cited conditionally.",
            step,
            1,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_mention_downstream_of_a_prohibition_is_not_a_creation(self) -> None:
        """`OP-01` (round-20 package): round 18's shape, restated as a fixture.

        The step opens `Do **not** move` and the `into` that claimed a path sits 260
        characters downstream of that prohibition, inside a sentence deferring the work
        outright. The guide itself is immutable, so the shape is measured here.
        """
        step = (
            "7. Do **not** move `TARGET_BYTES`. Shrinking `impl-guide/SKILL.md` into "
            "`references/impl-guide-areas-NN-NN.md` is the content answer D-42 names "
            "and stays its own card."
        )
        self.assertEqual(card_required_new_path_defects(self.stepped(step)), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_creation_lead_mid_clause_is_not_the_steps_governing_verb(self) -> None:
        """Round 17's `IMPL-9` shape: the step's own verb is `add one corpus sweep`,
        and its `into` describes what other files commit, not what the card creates."""
        step = (
            "3. In `tests/test_lightweight_contract.py`, add one corpus sweep. Derive, "
            "for every tracked Python file, the records that file commits into "
            "`docs/audits/`, and assert the role resolves."
        )
        self.assertEqual(card_required_new_path_defects(self.stepped(step)), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_prohibited_creation_is_not_an_obligation(self) -> None:
        """The lead the governing verb produces is read by `modification_relation`, so
        a negated creation is a `do-not-touch`, in either emphasis form."""
        for step in (
            "1. Move no section into `references/moved.md`; the sibling card owns it.",
            "1. Move **no** section into `references/moved.md`; a sibling owns it.",
        ):
            with self.subTest(step=step):
                self.assertEqual(card_required_new_path_defects(self.stepped(step)), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_placeholder_run_is_refused_by_name_not_turned_into_an_obligation(
        self,
    ) -> None:
        """A name no writer can produce carries no creation obligation, and the class
        that was rejected is named where the obligation would otherwise have been."""
        for path, run in (
            ("docs/audits/operator-decisions-YYYYMMDD-HHMM.md", "YYYYMMDD-HHMM"),
            ("references/impl-guide-areas-NN-NN.md", "NN-NN"),
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    card_required_new_path_defects(
                        self.stepped(f"1. Create `{path}` as this round's record.")
                    ),
                    [
                        f"card IMPL-2 names `{path}` as a path to create, but "
                        f"`{run}` is a placeholder run no writer can produce; no "
                        "creation obligation is derived"
                    ],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_governing_creation_verb_still_names_both_missing_sides(self) -> None:
        """The anchor's own floor: a step whose governing verb introduces the path is
        still read, with or without a numbered prefix."""
        for step in (
            "1. Create `references/moved.md`, cited conditionally.",
            "Create the new file `references/moved.md`, cited conditionally.",
        ):
            with self.subTest(step=step):
                self.assertEqual(
                    card_required_new_path_defects(self.stepped(step)),
                    [
                        "card IMPL-2 must create `references/moved.md`, but its "
                        "`#### Scope` omits it",
                        "card IMPL-2 must create `references/moved.md`, but its "
                        "agent line omits it",
                    ],
                )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_round_12_guide_carries_the_measured_defect(self) -> None:
        """`IMPL-67`'s writer created a path its own scope and agent line omitted."""
        record = (
            "docs/impl-guides/operator-findings-20260906-1952-round-12-package-"
            "impl-guide-20260906-2147.md"
        )
        self.assertEqual(
            card_required_new_path_defects((ROOT / record).read_text(encoding="utf-8")),
            [
                "card IMPL-67 must create `references/managed-probe-worktrees.md`, "
                "but its `#### Scope` omits it",
                "card IMPL-67 must create `references/managed-probe-worktrees.md`, "
                "but its agent line omits it",
            ],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_this_guide_declares_every_path_its_cards_must_create(self) -> None:
        record = (
            "docs/impl-guides/operator-findings-20260907-1003-round-13-package-"
            "impl-guide-20260907-1127.md"
        )
        self.assertEqual(
            card_required_new_path_defects((ROOT / record).read_text(encoding="utf-8")),
            [],
        )


class RequiredRemovalPathTests(unittest.TestCase):
    """F-54/F-55: removals are owned, and post-removal subjects run later."""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_undeclared_removal_names_both_missing_ownership_sides(self) -> None:
        self.assertEqual(
            card_required_removal_path_defects(REQUIRED_REMOVAL_PATH_GUIDE),
            [
                "card IMPL-2 must remove `legacy/omitted/`, but its `#### Scope` "
                "omits it",
                "card IMPL-2 must remove `legacy/omitted/`, but its agent line "
                "omits it",
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_post_removal_subject_must_take_a_later_wave(self) -> None:
        self.assertEqual(
            card_post_removal_wave_defects(REQUIRED_REMOVAL_PATH_GUIDE),
            [
                "card IMPL-3's subject exists only after `legacy/declared/` is "
                "removed by IMPL-1, but wave 1 is not later than wave 1"
            ],
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_round_13_guide_is_the_measured_removal_fixture(self) -> None:
        record = (
            "docs/impl-guides/operator-findings-20260907-1003-round-13-package-"
            "impl-guide-20260907-1127.md"
        )
        guide = (ROOT / record).read_text(encoding="utf-8")
        self.assertEqual(
            card_required_removal_path_defects(guide),
            [
                "card IMPL-1 must remove `design-prototype/`, but its `#### Scope` "
                "omits it",
                "card IMPL-1 must remove `design-prototype/`, but its agent line "
                "omits it",
            ],
        )
        self.assertEqual(
            card_post_removal_wave_defects(guide),
            [
                "card IMPL-7's subject exists only after `design-prototype/` is "
                "removed by IMPL-1, but wave 1 is not later than wave 1",
                "card IMPL-8's subject exists only after `design-prototype/` is "
                "removed by IMPL-1, but wave 1 is not later than wave 1",
            ],
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_guide_after_the_rule_satisfies_both_removal_readers(self) -> None:
        additions = tracked_guide_additions()
        guides = tracked_guides_added_after(
            GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT, additions
        )
        if additions is None or guides is None:
            self.skipTest(
                "no Git work tree, or the removal-rule boundary is unavailable"
            )
        subjects = narrowed_records(guides)
        if staged_subject_paths() is not None and not subjects:
            self.skipTest(empty_staged_subject_reason("post-removal-rule guide"))
        defects = []
        for record in subjects:
            guide = (ROOT / record).read_text(encoding="utf-8")
            defects.extend(
                f"{record}: {defect}"
                for defect in (
                    *card_required_removal_path_defects(guide),
                    *card_post_removal_wave_defects(guide),
                )
            )
        self.assertEqual(defects, [])


MODIFICATION_PATH_GUIDE_TEMPLATE = """### IMPL-1: A card that changes a file

**Wave:** 1

#### What to do

1. Add a `--capture-owner` argument to `{target}`'s dispatch parser.

#### Scope
- Files: `{owned}`
- New files: none

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: dispatch** — IMPL-1 — files: `{owned}` \
— complexity: S — reasoning: standard
"""


class RequiredModificationPathTests(unittest.TestCase):
    """OP-03 (round-17 package): a card's Scope must reach the bytes it must change."""

    MEASURED_GUIDE = (
        "docs/impl-guides/operator-findings-20260907-2340-round-16-package-"
        "impl-guide-20260908-0007.md"
    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_undeclared_modification_names_both_missing_ownership_sides(
        self,
    ) -> None:
        guide = MODIFICATION_PATH_GUIDE_TEMPLATE.format(
            target="tools/lifecycle_gate_dispatch.py", owned="tools/round_close.py"
        )
        self.assertEqual(
            card_required_modification_path_defects(guide),
            [
                "card IMPL-1 must change `tools/lifecycle_gate_dispatch.py`, but its "
                "`#### Scope` omits it",
                "card IMPL-1 must change `tools/lifecycle_gate_dispatch.py`, but its "
                "agent line omits it",
            ],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_path_the_scope_and_agent_line_grant_is_not_a_defect(self) -> None:
        guide = MODIFICATION_PATH_GUIDE_TEMPLATE.format(
            target="tools/lifecycle_gate_dispatch.py",
            owned="tools/lifecycle_gate_dispatch.py",
        )
        self.assertEqual(card_required_modification_path_defects(guide), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_untracked_name_is_a_creation_and_not_this_readers_business(
        self,
    ) -> None:
        guide = MODIFICATION_PATH_GUIDE_TEMPLATE.format(
            target="tools/no_such_module_here.py", owned="tools/round_close.py"
        )
        self.assertEqual(card_required_modification_path_defects(guide), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_negated_instruction_names_no_modification(self) -> None:
        """`No entry in X is needed` is the shape a planner uses to say a path is
        deliberately untouched; reading it as a change obligation would oblige every
        such card to grant a file nothing edits."""
        guide = MODIFICATION_PATH_GUIDE_TEMPLATE.format(
            target="tools/lifecycle_gate_dispatch.py", owned="tools/round_close.py"
        ).replace(
            "1. Add a `--capture-owner` argument to "
            "`tools/lifecycle_gate_dispatch.py`'s dispatch parser.",
            "1. Widen the parser here only; no edit to "
            "`tools/lifecycle_gate_dispatch.py` is needed.",
        )
        self.assertEqual(card_required_modification_path_defects(guide), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_round_16_guide_carries_the_measured_modification_defect(self) -> None:
        guide = (ROOT / self.MEASURED_GUIDE).read_text(encoding="utf-8")
        defects = card_required_modification_path_defects(guide)
        for path in ("impl-verify/SKILL.md", "tools/lifecycle_gate_dispatch.py"):
            self.assertIn(
                f"card IMPL-1 must change `{path}`, but its `#### Scope` omits it",
                defects,
            )
            self.assertIn(
                f"card IMPL-1 must change `{path}`, but its agent line omits it",
                defects,
            )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_guide_after_the_rule_satisfies_the_modification_reader(self) -> None:
        additions = tracked_guide_additions()
        guides = tracked_guides_added_after(
            GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT, additions
        )
        if additions is None or guides is None:
            self.skipTest(
                "no Git work tree, or the modification-rule boundary is unavailable"
            )
        subjects = narrowed_records(guides)
        if staged_subject_paths() is not None and not subjects:
            self.skipTest(empty_staged_subject_reason("post-modification-rule guide"))
        defects = []
        for record in subjects:
            guide = (ROOT / record).read_text(encoding="utf-8")
            defects.extend(
                f"{record}: {defect}"
                for defect in card_required_modification_path_defects(guide)
            )
        self.assertEqual(defects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_round_16_guide_is_outside_the_prospective_sweep(self) -> None:
        """The measured fixture is immutable, so the boundary must exclude it — the
        sweep above would otherwise be permanently red with no legal repair."""
        guides = tracked_guides_added_after(
            GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT
        )
        if guides is None:
            self.skipTest("no Git work tree: the guide corpus cannot be partitioned")
        self.assertNotIn(self.MEASURED_GUIDE, guides)


class ModificationRelationTests(unittest.TestCase):
    """OP-02 (round-19 package): change, cite and do-not-touch are three relations.

    One frame, the module's own `MODIFICATION_PATH_GUIDE_TEMPLATE`, with one numbered
    step substituted — the same way the finding measured the defect, so the frame
    cannot drift from the one the readers run over.
    """

    STEP = (
        "1. Add a `--capture-owner` argument to "
        "`tools/lifecycle_gate_dispatch.py`'s dispatch parser."
    )
    PROHIBITED = "tests/fixtures/runtime-execution/guide-plan-defect-baseline.json"
    CITED = "docs/audits/operator-decisions-20260906-1254-round-9-walkthrough.md"

    def framed(self, step: str) -> str:
        return MODIFICATION_PATH_GUIDE_TEMPLATE.format(
            target="tools/lifecycle_gate_dispatch.py", owned="tools/round_close.py"
        ).replace(self.STEP, step)

    def card(self, step: str) -> str:
        return implementation_card_blocks(self.framed(step))[0][1]

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_prohibition_after_the_verb_requires_no_change(self) -> None:
        """Round 18's `IMPL-2` step 5 verbatim: the negation follows the verb it
        negates, which the four pre-verb lookbehinds cannot see."""
        step = (
            f"1. Add no entry to `{self.PROHIBITED}`, the boundary is the mechanism, "
            "not a ceiling"
        )
        tracked = tracked_repository_paths()
        self.assertIn(self.PROHIBITED, tracked)
        self.assertEqual(required_modification_paths(self.card(step), tracked), [])
        self.assertEqual(card_required_modification_path_defects(self.framed(step)), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_cited_path_requires_no_change(self) -> None:
        """Round 18's `IMPL-3` step 1 verbatim: the register is the floor's source,
        and a step that names it is not a step that edits it."""
        step = (
            "1. In `tools/skill_payload_budget.py`, beside `TARGET_BYTES`, add "
            "`HEADROOM_FLOOR_BYTES = 500`, the floor cited verbatim to `D-42` of "
            f"`{self.CITED}`, not chosen here"
        )
        tracked = tracked_repository_paths()
        self.assertIn(self.CITED, tracked)
        self.assertNotIn(
            self.CITED, required_modification_paths(self.card(step), tracked)
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_genuine_change_step_still_derives_its_two_defects(self) -> None:
        step = "1. Add a new argument to `tools/lifecycle_gate_dispatch.py` dispatch parser"
        self.assertEqual(
            len(card_required_modification_path_defects(self.framed(step))), 2
        )

    TARGET = "tools/lifecycle_gate_dispatch.py"
    # `IV-03` (round-19 verification): one shape per admitted alternation of
    # `CITATION_CONNECTIVE`, each with the connective immediately before the path,
    # which is where the reader requires it.
    CONNECTIVE_STEPS = (
        ("cited to", "1. Add the floor, cited to `{path}`"),
        ("cited verbatim to", "1. Add the floor, cited verbatim to `{path}`"),
        ("recorded in", "1. Add the wave-gate field, recorded in `{path}`"),
        ("stated in", "1. Add the rule, stated in `{path}`"),
        ("named in", "1. Add the argument, named in `{path}`"),
        ("sourced to", "1. Add the ceiling, sourced to `{path}`"),
        ("per", "1. Add the argument per `{path}`"),
    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_admitted_connective_derives_a_citation(self) -> None:
        """`IV-03` (round-19 verification): the seven alternations shipped with nothing
        distinguishing them from an empty pattern. Instrumented across the module's own
        284 tests, `CITATION_CONNECTIVE.search` was called 70 times and matched 0, while
        its two siblings matched 2 and 1 in the same run — so deleting the branch left
        the module green. One case per alternation is what makes that deletion visible.
        """
        tracked = tracked_repository_paths()
        self.assertIn(self.TARGET, tracked)
        for connective, template in self.CONNECTIVE_STEPS:
            with self.subTest(connective=connective):
                step = template.format(path=self.TARGET)
                self.assertIn(connective, step)
                self.assertEqual(
                    required_modification_paths(self.card(step), tracked), []
                )
                self.assertEqual(
                    card_required_modification_path_defects(self.framed(step)), []
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_per_inside_a_change_step_does_not_swallow_the_obligation(self) -> None:
        """`per` is the broadest alternation, so its blast radius is measured rather
        than hoped for: it decides nothing unless it is the connective the path takes.
        """
        step = f"1. Add one row per wave to `{self.TARGET}`, keyed by the wave number"
        tracked = tracked_repository_paths()
        self.assertEqual(
            required_modification_paths(self.card(step), tracked), [self.TARGET]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_emphasised_negation_is_the_same_prohibition(self) -> None:
        """`OP-01` (round-20 package): `Do not move` matched and `Do **not** move` did
        not, and the emphasis markers were the whole byte difference between the two
        forms of one prohibition."""
        self.assertIsNotNone(POST_VERB_NEGATION.search("Do not move"))
        self.assertIsNotNone(POST_VERB_NEGATION.search("Do **not** move"))
        step = (
            f"1. Add **no** entry to `{self.PROHIBITED}`, the boundary is the "
            "mechanism, not a ceiling"
        )
        tracked = tracked_repository_paths()
        self.assertEqual(required_modification_paths(self.card(step), tracked), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_negation_under_another_verb_is_still_a_change_obligation(self) -> None:
        """Round 17's `IMPL-8` is the control the repair must not suppress: its `not`
        governs `a surprise`, not the path, and its recorded defect stays recorded."""
        step = (
            "1. Amend the writer-facing contract so the refusal is not a surprise: "
            "`tools/lifecycle_gate_dispatch.py`"
        )
        tracked = tracked_repository_paths()
        self.assertEqual(
            required_modification_paths(self.card(step), tracked),
            ["tools/lifecycle_gate_dispatch.py"],
        )


SOURCE_FINDING_GUIDE_TEMPLATE = """### IMPL-1: A card citing an operator finding

**Source:** {source}
**Wave:** 1

#### What to do

1. Do what the finding asks, here.

#### Scope
- Files: {owned}
- New files: none

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: scope** — IMPL-1 — files: {owned} \
— complexity: S — reasoning: standard
"""


class SourceFindingScopeFloorTests(unittest.TestCase):
    """OP-02 (round-18 package): a card's Scope floor is derived, never typed.

    The floor is every tracked path the card's own `**Source:**` finding names in its
    `Area` cell. Round 17's `IMPL-8` granted two of five and verified `partial` with one
    omitted file byte-unchanged, and the three readers that existed then all derive from
    the card's own instruction, so none of them could see it.
    """

    MEASURED_GUIDE = (
        "docs/impl-guides/operator-findings-20260908-0227-round-17-package-"
        "impl-guide-20260908-0241.md"
    )
    BOUNDARY_GUIDE = (
        "docs/impl-guides/operator-findings-20260908-0419-round-18-package-"
        "impl-guide-20260908-0438.md"
    )
    SOURCE = "docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-01"
    AREA_PATHS = (
        "impl-guide/SKILL.md",
        "tests/test_falsifiable_card_contract.py",
        "tests/test_runtime_execution_contract.py",
    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_an_omitted_area_path_names_both_missing_ownership_sides(self) -> None:
        guide = SOURCE_FINDING_GUIDE_TEMPLATE.format(
            source=self.SOURCE, owned="`impl-guide/SKILL.md`"
        )
        defects = card_source_finding_path_defects(guide)
        for path in self.AREA_PATHS[1:]:
            self.assertIn(
                f"card IMPL-1's source finding names `{path}`, but its "
                "`#### Scope` omits it",
                defects,
            )
            self.assertIn(
                f"card IMPL-1's source finding names `{path}`, but its agent line "
                "omits it",
                defects,
            )
        self.assertEqual(len(defects), 4, defects)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_scope_granting_every_area_path_is_clean(self) -> None:
        owned = ", ".join(f"`{path}`" for path in self.AREA_PATHS)
        guide = SOURCE_FINDING_GUIDE_TEMPLATE.format(source=self.SOURCE, owned=owned)
        self.assertEqual(card_source_finding_path_defects(guide), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_record_only_card_has_no_scope_floor(self) -> None:
        """A card whose `- Files:` reads `none` changes no byte, so it owes no path."""
        guide = SOURCE_FINDING_GUIDE_TEMPLATE.format(source=self.SOURCE, owned="none")
        self.assertEqual(card_source_finding_path_defects(guide), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_source_whose_table_has_no_area_column_is_not_judged(self) -> None:
        """An `IV-nn` verification table carries no `Area` header, and reading that
        column by position instead of by name is how such a card would collect a
        neighbouring cell's text as repository paths."""
        source = (
            "docs/impl-guides/operator-findings-20260908-0227-round-17-package-"
            "impl-guide-20260908-0241-verify-report-20260908-0355.md#IV-01"
        )
        guide = SOURCE_FINDING_GUIDE_TEMPLATE.format(source=source, owned="`a/b.py`")
        self.assertEqual(card_source_finding_path_defects(guide), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_source_ref_naming_no_report_on_disk_is_not_judged(self) -> None:
        guide = SOURCE_FINDING_GUIDE_TEMPLATE.format(
            source="docs/audits/no-such-report.md#OP-01", owned="`a/b.py`"
        )
        self.assertEqual(card_source_finding_path_defects(guide), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_round_17_guide_carries_the_measured_scope_floor_defects(self) -> None:
        guide = (ROOT / self.MEASURED_GUIDE).read_text(encoding="utf-8")
        defects = card_source_finding_path_defects(guide)
        for path in (
            "tests/test_round_close.py",
            "start-impl/SKILL.md",
            "references/review-lifecycle.md",
        ):
            self.assertIn(
                f"card IMPL-8's source finding names `{path}`, but its "
                "`#### Scope` omits it",
                defects,
            )
            self.assertIn(
                f"card IMPL-8's source finding names `{path}`, but its agent line "
                "omits it",
                defects,
            )
        self.assertEqual(len(defects), 6, defects)

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_guide_after_the_rule_satisfies_the_source_finding_reader(
        self,
    ) -> None:
        additions = tracked_guide_additions()
        guides = tracked_guides_added_after(
            GUIDE_SOURCE_FINDING_RULE_BOUNDARY_COMMIT, additions
        )
        if additions is None or guides is None:
            self.skipTest(
                "no Git work tree, or the source-finding boundary is unavailable"
            )
        subjects = narrowed_records(guides)
        if staged_subject_paths() is not None and not subjects:
            self.skipTest(empty_staged_subject_reason("post-source-finding guide"))
        defects = []
        for record in subjects:
            guide = (ROOT / record).read_text(encoding="utf-8")
            defects.extend(
                f"{record}: {defect}"
                for defect in card_source_finding_path_defects(guide)
            )
        self.assertEqual(defects, [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_boundary_guide_is_outside_the_prospective_sweep(self) -> None:
        """The boundary is round 18's own guide-adding commit, which is legal only
        because `BoundarySkippedGuideTests` pins what that guide carries."""
        guides = tracked_guides_added_after(GUIDE_SOURCE_FINDING_RULE_BOUNDARY_COMMIT)
        if guides is None:
            self.skipTest("no Git work tree: the guide corpus cannot be partitioned")
        self.assertNotIn(self.BOUNDARY_GUIDE, guides)


READING_SCOPE_GUIDE_TEMPLATE = """### IMPL-1: A card with a guide-time reading

#### Reading at guide time

`python3 -c "import pathlib;print(pathlib.Path('{reading_path}').exists())"`

#### Scope

- Files: {owned}
- New files: {new_owned}
- Dependencies: none
"""


class ReadingAtGuideTimeScopeTests(unittest.TestCase):
    """OP-04 (round-25 package): a card measures at least one path it owns."""

    ROUND_23_GUIDE = (
        "docs/impl-guides/operator-findings-20260908-1720-round-23-package-"
        "impl-guide-20260908-1745.md"
    )
    ROUND_25_GUIDE = (
        "docs/impl-guides/operator-findings-20260908-2230-round-25-package-"
        "impl-guide-20260908-2245.md"
    )
    OWNED = "tests/test_runtime_execution_contract.py"

    @staticmethod
    def guide(reading: str, owned: str | None, new_owned: str | None = None) -> str:
        return READING_SCOPE_GUIDE_TEMPLATE.format(
            reading_path=reading,
            owned="none" if owned is None else f"`{owned}`",
            new_owned="none" if new_owned is None else f"`{new_owned}`",
        )

    @staticmethod
    def defect(*paths: str) -> str:
        names = ", ".join(f"`{path}`" for path in paths)
        return (
            "card IMPL-1's `#### Reading at guide time` names none of its "
            f"own `#### Scope` paths: {names}"
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_owned_and_disjoint_readings_are_opposite_directions(self) -> None:
        defect = [self.defect(self.OWNED)]
        cases = [
            (self.OWNED, self.OWNED, None, []),
            ("./" + self.OWNED, self.OWNED, None, []),
            ("tests/test_report_content_contract.py", self.OWNED, None, defect),
            ("tools/new_reader.py", None, "tools/new_reader.py", []),
            (
                "tools/other_reader.py",
                None,
                "tools/new_reader.py",
                [self.defect("tools/new_reader.py")],
            ),
            (
                "tests.test_runtime_execution_contract.ReaderTests.test_owned",
                self.OWNED,
                None,
                [],
            ),
            ("tests.test_runtime_execution_contract-extra", self.OWNED, None, defect),
            ("tests.test_runtime_execution_contract/extra", self.OWNED, None, defect),
            ("tests.test_runtime_execution_contract.-extra", self.OWNED, None, defect),
            ("tests.test_runtime_execution_contract./extra", self.OWNED, None, defect),
            *[
                (self.OWNED + suffix, self.OWNED, None, defect)
                for suffix in ("~", "+backup", "@other")
            ],
        ]
        self.assertEqual(
            [
                reading_at_guide_time_scope_defects(self.guide(reading, owned, new))
                for reading, owned, new, _ in cases
            ],
            [expected for _, _, _, expected in cases],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_measure_only_and_directory_boundaries_keep_their_exact_meaning(
        self,
    ) -> None:
        defect = [self.defect("tests/")]
        cases = [
            ("tests/test_report_content_contract.py", None, []),
            ("tests/", "tests/", []),
            (self.OWNED, "tests/", []),
            ("testsupport/test_reader.py", "tests/", defect),
        ]
        self.assertEqual(
            [
                reading_at_guide_time_scope_defects(self.guide(reading, owned))
                for reading, owned, _ in cases
            ],
            [expected for _, _, expected in cases],
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_round_23_retains_the_three_measured_defects(self) -> None:
        defects = reading_at_guide_time_scope_defects(
            (ROOT / self.ROUND_23_GUIDE).read_text(encoding="utf-8")
        )
        self.assertEqual(
            [defect.split("'s", 1)[0].removeprefix("card ") for defect in defects],
            ["IMPL-1", "IMPL-7", "IMPL-8"],
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_round_23_defects_live_in_the_shared_composed_scope_ceiling(self) -> None:
        additions = tracked_guide_additions()
        guides = tracked_guides_added_after(
            GUIDE_START_PROFILE_BOUNDARY_COMMIT, additions
        )
        if additions is None or guides is None:
            self.skipTest(
                "no Git work tree, or the shared guide boundary is unavailable"
            )
        baseline = load_fixture(GUIDE_PLAN_BASELINE_FIXTURE.name)["reading_scope"]
        live = reading_at_guide_time_scope_defects(
            (ROOT / self.ROUND_23_GUIDE).read_text(encoding="utf-8")
        )
        self.assertEqual(
            {
                "round_23_in_scope": self.ROUND_23_GUIDE in guides,
                "round_25_in_scope": self.ROUND_25_GUIDE in guides,
                "recorded": baseline["guides"].get(self.ROUND_23_GUIDE),
            },
            {
                "round_23_in_scope": True,
                "round_25_in_scope": True,
                "recorded": live,
            },
        )


class CutGuideReadingTests(unittest.TestCase):
    @staticmethod
    def guide_card(identifier: str, reading: str | None = None) -> str:
        card = f"### {identifier}: card"
        if reading is None:
            return card
        return f"{card}\n\n#### Reading at guide time\n\n{reading}"

    @staticmethod
    def command_reading(finding: str, command: str, fence: str = "`") -> str:
        return (
            f"`docs/audits/a.md#{finding}` — From the repository root: "
            f"{fence}{command}{fence}"
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_cut_reading_cards_names_only_shell_split_failures_in_guide_order(
        self,
    ) -> None:
        complete = self.guide_card(
            "IMPL-1", self.command_reading("OP-01", "python3 -c 'print(1)'")
        )
        cut = self.guide_card(
            "IMPL-2",
            self.command_reading("OP-02", "python3 -c 'print(`x`)'"),
        )
        self.assertEqual(
            ["IMPL-2"],
            cut_reading_cards(f"{complete}\n\n{cut}"),
        )
        self.assertEqual(cut_reading_cards(complete), [])
        self.assertEqual(unrecognised_reading_cards(complete), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_cut_reading_cards_accepts_longer_fences_and_escaped_quotes(self) -> None:
        nested = self.guide_card(
            "IMPL-1",
            self.command_reading("OP-01", "python3 -c 'print(`x`)'", "``"),
        )
        escaped = self.guide_card(
            "IMPL-2",
            self.command_reading("OP-02", 'python3 -c "print(\\"x\\")"'),
        )
        self.assertEqual(
            [],
            cut_reading_cards(f"{nested}\n\n{escaped}"),
        )
        self.assertEqual(unrecognised_reading_cards(f"{nested}\n\n{escaped}"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_cut_reading_cards_ignores_manual_and_missing_readings(self) -> None:
        manual = self.guide_card(
            "IMPL-1", "`docs/audits/a.md#OP-01` — Read how: compare manually."
        )
        empty = self.guide_card("IMPL-2")
        self.assertEqual(
            [],
            cut_reading_cards(f"{manual}\n\n{empty}"),
        )
        self.assertEqual(unrecognised_reading_cards(f"{manual}\n\n{empty}"), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_cut_reading_cards_names_reading_blocks_without_readings(self) -> None:
        unreadable = self.guide_card("IMPL-1", "Prose with no recognized reading lead.")
        self.assertEqual(
            [],
            cut_reading_cards(unreadable),
        )
        self.assertEqual(unrecognised_reading_cards(unreadable), ["IMPL-1"])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_staged_new_guides_refuse_cut_readings(self) -> None:
        target = artifact_target_root()
        staged = staged_subject_paths()
        if staged is None:
            self.skipTest("committed guides are not swept")
        additions = tracked_guide_additions(target)
        if additions is None:
            self.skipTest("no Git work tree; cannot enumerate staged guides")
        guides = narrowed_records(
            sorted(path for path, commit in additions.items() if commit is None)
        )
        if not guides:
            self.skipTest(empty_staged_subject_reason("staged guide"))

        defects = []
        for path in guides:
            guide_text = guide_subject_text(target, path)
            defects.extend(
                f"{path}: card {card} has a cut guide-time command; fence the command "
                "with a backtick run longer than any run inside it"
                for card in cut_reading_cards(guide_text)
            )
            defects.extend(
                f"{path}: card {card} has an unrecognised guide-time reading; accepted "
                "leads are Read how:, - Read how:, **Read how:**, **Read how "
                "(verbatim):**, `ref` — Read how:, and `ref` — From the … root; the "
                "exact absent sentence is source carries no expected-effect row"
                for card in unrecognised_reading_cards(guide_text)
            )
        self.assertEqual(defects, [], "\n".join(defects))

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_staged_guide_gate_names_the_cut_card_and_remedy(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary)

            def git(*arguments: str) -> None:
                subprocess.run(
                    [
                        "git",
                        "-C",
                        str(target),
                        "-c",
                        "user.name=Test",
                        "-c",
                        "user.email=test@example.com",
                        *arguments,
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )

            git("init", "-q")
            (target / "README.md").write_text("base\n", encoding="utf-8")
            git("add", "README.md")
            git("commit", "-qm", "base")

            path = "docs/impl-guides/new-impl-guide-20261018-0000.md"
            staged_guide = target / path
            staged_guide.parent.mkdir(parents=True)
            staged_guide.write_text(
                self.guide_card("IMPL-1", "Prose with no recognized reading lead.")
                + "\n\n"
                + self.guide_card(
                    "IMPL-2",
                    self.command_reading("OP-02", "python3 -c 'print(`x`)'"),
                )
                + "\n\n"
                + self.guide_card("IMPL-3", "source carries no expected-effect row")
                + "\n",
                encoding="utf-8",
            )
            git("add", path)

            with (
                mock.patch.dict(
                    os.environ,
                    {
                        ARTIFACT_TARGET_ROOT_ENVIRONMENT: str(target),
                        STAGED_SUBJECT_ENVIRONMENT: json.dumps([path]),
                    },
                ),
                self.assertRaises(AssertionError) as raised,
            ):
                self.test_staged_new_guides_refuse_cut_readings()

        self.assertIn(f"{path}: card IMPL-2", str(raised.exception))
        self.assertIn(f"{path}: card IMPL-1", str(raised.exception))
        self.assertIn(
            "backtick run longer than any run inside it", str(raised.exception)
        )
        self.assertIn("has an unrecognised guide-time reading", str(raised.exception))
        self.assertIn("accepted leads are Read how:", str(raised.exception))
        self.assertNotIn(f"{path}: card IMPL-3", str(raised.exception))


SOURCE_FLOOR_GUIDE_TEMPLATE = """# Implementation Guide

**Source:** `{source}`
**Severity filter:** medium

## Triage notes

{triage}

### IMPL-1: The carried finding

**Source:** {card_source}
"""


class GuideTimeSourceFindingFloorTests(unittest.TestCase):
    """IV-08: coverage is frozen at the guide's own source/open moment."""

    SOURCE = "docs/audits/operator-findings-20990101-0000-source.md"
    MEDIUM_ONE = f"{SOURCE}#OP-01"
    MEDIUM_TWO = f"{SOURCE}#OP-02"
    LOW = f"{SOURCE}#OP-03"
    ROUND_23_GUIDE = ReadingAtGuideTimeScopeTests.ROUND_23_GUIDE
    ROUND_23_SOURCE = "docs/audits/operator-findings-20260908-1720-round-23-package.md"
    ROUND_23_OMISSION = f"{ROUND_23_SOURCE}#OP-04"

    def guide(self, *, omitted: bool = False) -> str:
        triage = (
            "**Deliberately not carded here, and named so the absence is not read "
            f"as completion.** `{self.MEDIUM_TWO}`"
            if omitted
            else "Every eligible source finding needs a disposition."
        )
        return SOURCE_FLOOR_GUIDE_TEMPLATE.format(
            source=self.SOURCE,
            triage=triage,
            card_source=self.MEDIUM_ONE,
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_floor_omission_is_refused_and_an_exact_deliberate_omission_passes(
        self,
    ) -> None:
        source = (
            "## Findings\n\n"
            "| ID | Severity | Finding |\n"
            "|---|---|---|\n"
            "| OP-01 | medium | carried |\n"
            "| OP-02 | medium | omitted |\n"
            "| OP-03 | low | below floor |\n"
        )
        inputs = {
            "open_findings": {
                self.MEDIUM_ONE: "medium",
                self.MEDIUM_TWO: "medium",
                self.LOW: "low",
            },
            "source_texts": {self.SOURCE: source},
        }
        defects = guide_time_source_finding_floor_defects(self.guide(), **inputs)
        self.assertEqual(len(defects), 1, defects)
        self.assertIn(self.MEDIUM_TWO, defects[0])
        self.assertEqual(
            guide_time_source_finding_floor_defects(self.guide(omitted=True), **inputs),
            [],
        )

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_round_23_op_04_is_read_at_its_adding_commit(self) -> None:
        additions = tracked_guide_additions()
        snapshot = indexed_lifecycle_snapshot()
        if additions is None or snapshot is None:
            self.skipTest("no Git/index lifecycle corpus")
        open_findings = guide_time_open_findings(
            snapshot, additions[self.ROUND_23_GUIDE]
        )
        if open_findings is None:
            self.skipTest("the round-23 adding commit cannot be resolved")
        defects = guide_time_source_finding_floor_defects(
            (ROOT / self.ROUND_23_GUIDE).read_text(encoding="utf-8"),
            open_findings=open_findings,
            source_texts=snapshot.source_texts,
        )
        matching = [defect for defect in defects if self.ROUND_23_OMISSION in defect]
        self.assertEqual(len(matching), 1, defects)
        self.assertEqual(matching[0].split(", ")[1], "at or above guide floor `medium`")


IMPORT_RELATION_GUIDE_TEMPLATE = """## Execution plan

### Guide execution wave {importer_wave} (parallel)
- **Agent 1 — importer** — IMPL-1 — files: `pkg/test_a.py` — complexity: S — reasoning: economy

### Guide execution wave {target_wave} (parallel)
- **Agent 2 — dependency** — IMPL-2 — files: `pkg/b.py` — complexity: S — reasoning: economy

#### Test scenarios

{prose}
"""


class CrossOwnerImportRelationTests(unittest.TestCase):
    """IV-02 (round 25): relation 1 follows Python AST edges, not card prose."""

    @staticmethod
    def guide(importer_wave: int, target_wave: int, prose: str = "") -> str:
        return IMPORT_RELATION_GUIDE_TEMPLATE.format(
            importer_wave=importer_wave,
            target_wave=target_wave,
            prose=prose,
        )

    @staticmethod
    def implementation_guide() -> str:
        return CrossOwnerImportRelationTests.guide(1, 1).replace(
            "pkg/b.py", "pkg/implementation.py"
        )

    @staticmethod
    def implementation_defect() -> str:
        return (
            "agent 1 in wave 1 owns `pkg/test_a.py`, which imports "
            "`pkg/implementation.py` owned by agent 2 in wave 1; relation 1 "
            "requires the importer to run later"
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_same_wave_cross_owner_import_is_refused_from_the_ast(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pkg").mkdir()
            (root / "pkg" / "test_a.py").write_text(
                "from .b import VALUE\n", encoding="utf-8"
            )
            (root / "pkg" / "b.py").write_text("VALUE = 1\n", encoding="utf-8")
            self.assertEqual(
                cross_owner_import_relation_defects(self.guide(1, 1), root=root),
                [
                    "agent 1 in wave 1 owns `pkg/test_a.py`, which imports `pkg/b.py` "
                    "owned by agent 2 in wave 1; relation 1 requires the importer "
                    "to run later"
                ],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_later_importer_passes_and_card_prose_cannot_invent_an_edge(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pkg").mkdir()
            importer = root / "pkg" / "test_a.py"
            (root / "pkg" / "b.py").write_text("VALUE = 1\n", encoding="utf-8")
            importer.write_text("import pkg.b\n", encoding="utf-8")
            self.assertEqual(
                cross_owner_import_relation_defects(self.guide(2, 1), root=root),
                [],
            )
            importer.write_text("VALUE = 2\n", encoding="utf-8")
            guide = self.guide(
                1,
                1,
                prose="The test imports `pkg/b.py` while exercising `pkg/test_a.py`.",
            )
            self.assertEqual(cross_owner_import_relation_defects(guide, root=root), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_from_import_candidates_resolve_modules_without_losing_the_base(
        self,
    ) -> None:
        cases = (
            "from pkg import implementation as subject\n",
            "from . import implementation\n",
            "from pkg.implementation import build\n",
        )
        for source in cases:
            with (
                self.subTest(source=source),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                (root / "pkg").mkdir()
                (root / "pkg" / "test_a.py").write_text(source, encoding="utf-8")
                (root / "pkg" / "implementation.py").write_text(
                    "def build(): return 1\n", encoding="utf-8"
                )
                self.assertEqual(
                    cross_owner_import_relation_defects(
                        self.implementation_guide(), root=root
                    ),
                    [self.implementation_defect()],
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_module_if_and_try_imports_count_but_function_bodies_do_not(self) -> None:
        source = """if True:
    import pkg.implementation
try:
    from pkg import implementation
except ImportError:
    pass
def deferred_test_helper():
    import pkg.implementation
"""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pkg").mkdir()
            (root / "pkg" / "test_a.py").write_text(source, encoding="utf-8")
            (root / "pkg" / "implementation.py").write_text(
                "VALUE = 1\n", encoding="utf-8"
            )
            self.assertEqual(
                cross_owner_import_relation_defects(
                    self.implementation_guide(), root=root
                ),
                [self.implementation_defect(), self.implementation_defect()],
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_serial_shared_file_ownership_is_compared_per_wave(self) -> None:
        guide = """## Execution plan

### Guide execution wave 1 (sequential)
- **Agent 1 — dependency** — IMPL-1 — files: `pkg/b.py` — complexity: S — reasoning: economy

### Guide execution wave 2 (sequential)
- **Agent 2 — first importer edit** — IMPL-2 — files: `pkg/test_a.py` — complexity: S — reasoning: economy

### Guide execution wave 3 (sequential)
- **Agent 3 — second importer edit** — IMPL-3 — files: `pkg/test_a.py` — complexity: S — reasoning: economy
"""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pkg").mkdir()
            (root / "pkg" / "test_a.py").write_text("import pkg.b\n", encoding="utf-8")
            (root / "pkg" / "b.py").write_text("VALUE = 1\n", encoding="utf-8")
            self.assertEqual(cross_owner_import_relation_defects(guide, root=root), [])


class BoundarySkippedGuideTests(unittest.TestCase):
    """OP-02 (round-18 package): what a boundary skips is recorded, not invisible.

    Several boundary constants are set to a commit that itself adds a guide,
    which makes that guide the one artifact its own sweep can never reach. Nothing read
    those guides, so their live defects were nowhere — round 17's `IV-01` had to be
    written by hand for exactly that reason. These figures are the record, and a repair
    lands as a later card against the guide's own successor, never as an edit of an
    immutable artifact.
    """

    ROUND_14_GUIDE = (
        "docs/impl-guides/operator-findings-20260907-1545-round-14-package-"
        "impl-guide-20260907-1549.md"
    )
    ROUND_17_GUIDE = (
        "docs/impl-guides/operator-findings-20260908-0227-round-17-package-"
        "impl-guide-20260908-0241.md"
    )
    ROUND_18_GUIDE = (
        "docs/impl-guides/operator-findings-20260908-0419-round-18-package-"
        "impl-guide-20260908-0438.md"
    )
    ROUND_25_GUIDE = ReadingAtGuideTimeScopeTests.ROUND_25_GUIDE

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_each_boundary_skipped_guide_carries_its_recorded_defects(self) -> None:
        skipped = boundary_skipped_guide_defects()
        if not skipped:
            self.skipTest("no Git work tree: guide additions cannot be resolved")
        self.assertEqual(
            sorted(skipped),
            sorted(
                (
                    self.ROUND_14_GUIDE,
                    self.ROUND_17_GUIDE,
                    self.ROUND_18_GUIDE,
                    self.ROUND_25_GUIDE,
                )
            ),
        )
        self.assertEqual(skipped[self.ROUND_14_GUIDE], [])
        # `OP-01` (round-20 package) re-measured both figures once `CREATION_TARGET`
        # was anchored at its step's own line start: round 17 falls 10 -> 8 as
        # `IMPL-9`'s `docs/audits/` pair leaves, and round 18 first fell 5 -> 3 as its
        # `references/impl-guide-areas-NN-NN.md` pair did. The reading-scope reader
        # later records three different boundary-only defects there, so its complete
        # live boundary record is 6; neither set enters that reader's prospective sweep.
        self.assertEqual(len(skipped[self.ROUND_17_GUIDE]), 8)
        self.assertEqual(len(skipped[self.ROUND_18_GUIDE]), 6)
        self.assertEqual(skipped[self.ROUND_25_GUIDE], [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_round_17_record_names_the_iv_01_pairs_and_no_creation_pair(
        self,
    ) -> None:
        """`OP-01` (round-20 package): the creation pair this test once pinned is gone.

        `IMPL-9`'s step opens `3. In tests/test_lightweight_contract.py, add one corpus
        sweep` and the `into` that claimed `docs/audits/` describes what other files
        commit, not what the card creates — so an anchored `CREATION_TARGET` reports it
        no more. The record is decided here rather than left to fail as a side effect
        of the repair, and the `IV-01` change pair beside it must still be reported.
        """
        skipped = boundary_skipped_guide_defects()
        if not skipped:
            self.skipTest("no Git work tree: guide additions cannot be resolved")
        recorded = skipped[self.ROUND_17_GUIDE]
        for side in ("`#### Scope` omits it", "agent line omits it"):
            self.assertIn(
                f"card IMPL-8 must change `start-impl/SKILL.md`, but its {side}",
                recorded,
            )
            self.assertNotIn(
                f"card IMPL-9 must create `docs/audits/`, but its {side}", recorded
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_round_18_record_names_its_own_scope_floor_defects(self) -> None:
        skipped = boundary_skipped_guide_defects()
        if not skipped:
            self.skipTest("no Git work tree: guide additions cannot be resolved")
        recorded = skipped[self.ROUND_18_GUIDE]
        self.assertIn(
            "card IMPL-1's source finding names "
            "`tests/test_runtime_execution_contract.py`, but its `#### Scope` omits it",
            recorded,
        )
        for side in ("`#### Scope` omits it", "agent line omits it"):
            self.assertIn(
                "card IMPL-4's source finding names "
                f"`tests/test_report_content_contract.py`, but its {side}",
                recorded,
            )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_every_boundary_constant_is_read_by_the_skipped_guide_reader(self) -> None:
        """The tuple inside the reader is explicit so the module-level read is visible;
        this is what stops it going stale when a fifth boundary ships."""
        module = ast.parse(Path(__file__).read_text(encoding="utf-8"))
        function = next(
            node
            for node in module.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "boundary_skipped_guide_defects"
        )
        named = {
            node.id
            for node in ast.walk(function)
            if isinstance(node, ast.Name) and node.id.endswith("_BOUNDARY_COMMIT")
        }
        declared = {
            name
            for name, value in globals().items()
            if name.endswith("_BOUNDARY_COMMIT") and isinstance(value, str)
        }
        self.assertEqual(named, declared)


class ModulesTailAdmissionTests(unittest.TestCase):
    """OP-03 (round-12 package): the optional `modules:` tail is admitted or refused."""

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_well_formed_tail_is_clean(self) -> None:
        guide = (
            "### IMPL-1: Title\n\n"
            "**Test baseline:** `Ran 10 tests`, `cmd`, measured at `abc`, "
            "modules: tests.test_a 297 s, tests.test_b unmeasured\n"
        )
        self.assertEqual(guide_plan_baseline_module_tail_defects(guide), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_guide_without_the_tail_is_unaffected(self) -> None:
        guide = (
            "### IMPL-1: Title\n\n"
            "**Test baseline:** `Ran 10 tests`, `cmd`, measured at `abc`\n"
        )
        self.assertEqual(guide_plan_baseline_module_tail_defects(guide), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_seconds_with_no_module_beside_them_is_refused_by_name(self) -> None:
        guide = (
            "### IMPL-1: Title\n\n"
            "**Test baseline:** `Ran 10 tests`, `cmd`, measured at `abc`, "
            "modules: 297, 293\n"
        )
        defects = guide_plan_baseline_module_tail_defects(guide)
        self.assertIn(
            "card IMPL-1 modules: tail entry '297' names no module beside its seconds",
            defects,
        )
        self.assertIn(
            "card IMPL-1 modules: tail entry '293' names no module beside its seconds",
            defects,
        )


class ManagedProbeWorkspaceContractTests(unittest.TestCase):
    """IMPL-02 — active instructions route every generic probe through one CLI.

    The canonical lifecycle owns the grammar. The on-demand worker protocol and the fresh
    verifier section each carry it without exposing the child runner or
    the low-level workspace API. Owner-local closeout deliberately precedes the one global
    audit, which belongs only after the join.
    """

    @staticmethod
    def lifecycle_contract() -> str:
        text = (ROOT / "references" / "managed-probe-worktrees.md").read_text(
            encoding="utf-8"
        )
        body = section_by_title(text, MANAGED_PROBE_HEADING)
        if not body:
            raise AssertionError(
                "managed-probe-worktrees carries no managed probe-worktree contract"
            )
        return " ".join(body.split())

    @staticmethod
    def worker_protocol_section() -> str:
        text = WORKER_PROTOCOL.read_text(encoding="utf-8")
        body = section_by_title(text, WORKER_PROTOCOL_HEADING.removeprefix("## "))
        if not body:
            raise AssertionError("the canonical worker procedure is missing")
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
        joined = " ".join(text.split())
        defects = []
        if DIRECT_PROBE_RUNNER.search(joined):
            defects.append("direct-runner")
        if CALLER_WORKSPACE_BYPASS.search(joined):
            defects.append("workspace-bypass")
        # A clone is an alternative *probe route* only where it sits beside the probe
        # subject, so this reads one Markdown section at a time rather than the whole
        # document joined into a single string.  Document scope was over-broad: it
        # cannot tell the toolkit's own `git clone` install instruction from a probe
        # bypass once any other section names the module — which the published
        # coverage-floor line now does, in a block three files must keep byte-identical.
        for section in MARKDOWN_SECTION.split(text):
            block = " ".join(section.split())
            if (
                "scratch_workspace.py" in block or "mutation-probe" in block
            ) and EXECUTABLE_CLONE_ROUTE.search(block):
                defects.append("clone-route")
                break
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_worker_and_verifier_receive_distinct_owner_invocations(self) -> None:
        worker = self.worker_protocol_section()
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

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_active_instructions_expose_no_lower_level_probe_route(self) -> None:
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(narrowed_records(records))
        if not paths:
            self.skipTest(empty_staged_subject_reason("active-instruction Markdown"))
        defects = {}
        for path in paths:
            found = self.active_probe_route_defects(path.read_text(encoding="utf-8"))
            if found:
                defects[path.relative_to(ROOT).as_posix()] = found
        self.assertEqual(defects, {})

        worker = self.worker_protocol_section()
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

        # Section scope must stay load-bearing in both directions: a clone beside the
        # probe subject is still a route, while one in an unrelated section is not.
        same_section = "## Probe\nRun `git clone --local <target> /tmp/p` for scratch_workspace.py.\n"
        split_sections = (
            "## Install\nRun `git clone https://example.invalid/toolkit.git ~/toolkit`.\n"
            "\n## Quality gates\nRun `coverage report --include='references/scratch_workspace.py'`.\n"
        )
        self.assertIn("clone-route", self.active_probe_route_defects(same_section))
        self.assertNotIn("clone-route", self.active_probe_route_defects(split_sections))

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_every_documented_managed_route_uses_the_fixed_grammar(self) -> None:
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(narrowed_records(records))
        if not paths:
            self.skipTest(empty_staged_subject_reason("active-instruction Markdown"))
        routes = []
        for path in paths:
            text = " ".join(path.read_text(encoding="utf-8").split())
            routes.extend(MANAGED_RUN_PROBES_ROUTE.findall(text))
        grammar = {
            MANAGED_PROBE_COMMAND,
            INTEGRATOR_PROBE_COMMAND,
            VERIFIER_PROBE_COMMAND,
        }
        # Narrowed, a subject may legitimately document none of the three; what it may
        # never do is document a fourth spelling. The equality needs the corpus.
        self.assertEqual(set(routes) - grammar, set())
        if sweeping_the_whole_corpus():
            self.assertEqual(set(routes), grammar)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_owner_local_closeout_precedes_the_post_join_global_audit(self) -> None:
        worker = self.worker_protocol_section()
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(CORPUS_SWEEP_SCOPE)
    def test_no_active_instruction_contains_an_executable_clone_route(self) -> None:
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(narrowed_records(records))
        if not paths:
            self.skipTest(empty_staged_subject_reason("active-instruction Markdown"))
        mentions = {
            path.relative_to(ROOT).as_posix(): " ".join(
                path.read_text(encoding="utf-8").split()
            )
            for path in paths
            if "`git clone`" in path.read_text(encoding="utf-8")
        }
        self.assertEqual(set(mentions) - {CLONE_MENTION_HOME}, set())
        if sweeping_the_whole_corpus():
            self.assertEqual(set(mentions), {CLONE_MENTION_HOME})
        if CLONE_MENTION_HOME in mentions:
            self.assertEqual(
                mentions[CLONE_MENTION_HOME].count("Never invoke `git clone`"),
                1,
            )
        self.assertNotIn("git clone --", "\n".join(mentions.values()))

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_managed_route_preserves_the_shared_directory_boundary(self) -> None:
        adapter = " ".join(RUNTIME_REFERENCE.read_text(encoding="utf-8").split())
        self.assertTrue(
            NO_WRITE_VERBS.search(adapter),
            "runtime adapter no longer states the shared working-directory write ban",
        )
        self.assertTrue(
            NO_WRITE_VERBS.search(self.worker_protocol_section()),
            "worker brief no longer preserves the shared working-directory write ban",
        )
        self.assertIn(
            "common git administration is shared", self.lifecycle_contract().casefold()
        )

    @gate_scope(WHOLE_TREE_SCOPE)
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


class HarnessConstraintInstructionTests(unittest.TestCase):
    """IMPL-06 — refusal evidence has one explicit target-owned carrier route."""

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_worker_and_fresh_verifier_contracts_carry_the_carrier_gate(self) -> None:
        protocol = (ROOT / "references" / "worker-execution-protocol.md").read_text(
            encoding="utf-8"
        )
        verifier = (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8")
        required = (
            "## Harness constraints",
            "target-owned",
            "carrier path",
            "carrier commit",
            "carrier digest",
            "exact refusal evidence",
            "safe route / limit",
            "revisit condition",
            "validate-constraints",
            "BLOCKED — unresolved operator gate",
            "before probe allocation",
            "never auto-write",
        )
        for document in (protocol, verifier):
            with self.subTest(
                document="protocol" if document is protocol else "verifier"
            ):
                collapsed = " ".join(document.split())
                for clause in required:
                    self.assertIn(clause.casefold(), collapsed.casefold(), clause)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_carrier_receipt_schema_names_every_identity_and_row_field(self) -> None:
        self.assertEqual(
            worker_terminal_record.HARNESS_CONSTRAINT_COLUMNS,
            (
                "Constraint",
                "Exact refusal evidence",
                "Safe route / limit",
                "Revisit condition",
            ),
        )
        self.assertEqual(
            worker_terminal_record.HARNESS_CONSTRAINT_SCHEMA,
            "harness-constraint-receipt-v1",
        )

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_mutating_the_carrier_gate_text_is_not_silent(self) -> None:
        protocol = (ROOT / "references" / "worker-execution-protocol.md").read_text(
            encoding="utf-8"
        )
        verifier = (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8")
        for document in (protocol, verifier):
            mutated = document.replace("validate-constraints", "validate-carrier", 1)
            self.assertNotIn(
                "validate-constraints",
                " ".join(mutated.split()),
                "the contract test must notice a removed validator command",
            )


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
        for skill, marker in DELIVERY_TEMPLATES:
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_documented_columns_cannot_collapse(self) -> None:
        # The pair itself, first. `DELIVERY_TEMPLATES` is what "both delivery templates"
        # means for the column rule and for the two prose rules below, so a tuple that
        # named one skill twice — or dropped one — would let every one of them pass while
        # checking a single file. Both halves are derived: the roles are exactly the two
        # report markers `contract_support` declares, and the skills are distinct.
        self.assertEqual(
            {marker for _, marker in DELIVERY_TEMPLATES},
            {role for role in TEMPLATE_MARKERS if role.endswith("-report")},
            "DELIVERY_TEMPLATES no longer covers exactly the two report templates",
        )
        skills = [skill for skill, _ in DELIVERY_TEMPLATES]
        self.assertEqual(
            len(set(skills)), len(skills), f"a skill is named twice: {skills}"
        )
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

    @gate_scope(STAGED_ARTIFACT_SCOPE)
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

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_cell_naming_only_a_refusal_code_is_rejected(self) -> None:
        """`IV-01` of `…-verify-report-20260818-2233.md`, the measured cell verbatim.

        This round's own `PROBE-R2a` row passed the previous `NAMED_MEMBER` (any
        backticked span) because its one backticked token was a refusal code, not a
        test name, while the measured set held two tests and the cell named neither.
        The widened rule must reject it — the rejecting-direction fixture the DoD asks
        for.
        """
        header = ["Probe", "Reddened (set difference)"]
        row = ["`P1`", "the provenance test for the `mutation-failed:` path"]
        self.assertEqual(rows_recording_a_count(header, [row]), [row])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_correctly_formatted_row_is_still_accepted(self) -> None:
        """The accepting-direction fixture: one real test name in backticks passes."""
        header = ["Probe", "Reddened (set difference)"]
        row = [
            "`P1`",
            "`test_a_mutation_failed_refusal_still_shows_which_baseline_it_used`",
        ]
        self.assertEqual(rows_recording_a_count(header, [row]), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_bare_count_control_still_flags(self) -> None:
        """Widening `NAMED_MEMBER` must not narrow the rule it widens.

        `14 reddened, 9 predicted` carries no backtick at all, so it was always the
        weakest possible offender; keeping it flagged proves the repair only tightened
        what counts as a *named* member and did not accidentally loosen the guard.
        """
        header = ["Probe", "Reddened (set difference)"]
        row = ["`P1`", "14 reddened, 9 predicted"]
        self.assertEqual(rows_recording_a_count(header, [row]), [row])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_named_member_accepts_every_form_probe_runner_reports(self) -> None:
        """`NAMED_MEMBER`'s test-id shape is exercised through the runner's own
        vocabulary rather than a second, independently-typed one.

        `tools/probe_runner.py`'s `failing_tests()` recognises a bare method name, a
        dotted `module.Class.test_x` id, and the `bare (module.Class.bare)` form
        `unittest` itself prints on a failure line — reducing all three to the same
        bare name via `method_name`. This test drives `failing_tests()` on synthetic
        `FAIL:` lines in each of those three shapes and checks that a backticked
        instance of the same candidate independently satisfies `NAMED_MEMBER`, so a
        future change to what the runner recognises as a test id cannot silently
        diverge from what this guard accepts.
        """
        bare = "test_a_mutation_failed_refusal_still_shows_which_baseline_it_used"
        qualified = f"tests.test_probe_runner.BaselineReuseTests.{bare}"
        printed = f"{bare} ({qualified})"
        for candidate in (bare, qualified, printed):
            with self.subTest(candidate=candidate):
                self.assertEqual(
                    probe_runner.failing_tests(f"FAIL: {candidate}"), {bare}
                )
                self.assertTrue(NAMED_MEMBER.search(f"`{candidate}`"), f"`{candidate}`")

    NODE_COMMAND_CELL = "`node --test test/conversion/converter-policy.test.js`"
    NODE_TITLE_CELL = (
        "`no pipeline tool re-implements the containment check "
        "converter-policy.js owns`, `the use-case matrix refuses a screen that "
        "escapes the prototype root through a symlink`"
    )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_node_test_row_may_name_its_reddened_titles(self) -> None:
        """`IV-04` — both directions of the second vocabulary, each on its own.

        The accepted cell is `IV-PROBE-N1`'s, copied from the report whose placement of
        it *outside* `## Probe results` was the finding. The rejected one is the same
        row saying how many titles reddened instead of which — the `IV-12` shape, in
        Node clothing. Widening the vocabulary must not widen it to that.
        """
        header = ["Probe", "Command", "Reddened (set difference)"]
        naming = ["`N1`", self.NODE_COMMAND_CELL, self.NODE_TITLE_CELL]
        silent = ["`N2`", self.NODE_COMMAND_CELL, "2 titles reddened, 1 predicted"]
        for label, row, expected in (
            ("names its reddened titles", naming, []),
            ("names none of them", silent, [silent]),
        ):
            with self.subTest(row=label):
                self.assertEqual(rows_recording_a_count(header, [row]), expected)

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_phpunit_row_may_name_tests_with_or_without_data_sets(self) -> None:
        header = ["Probe", "Command", "Reddened"]
        command = "php ./lib/vendor/bin/phpunit -c phpunit-mobile.xml"
        base = "Tests\\Unit\\AccountTest::testRejectsExpiredToken"
        rows = [
            ["P1", command, f"`{base}`"],
            ["P2", command, f"`{base} with data set #0`"],
        ]
        self.assertEqual(rows_recording_a_count(header, rows), [])

        count = ["P3", command, "1 test failed, 0 predicted"]
        self.assertEqual(rows_recording_a_count(header, [count]), [count])
        prose = ["P4", command, base]
        self.assertEqual(rows_recording_a_count(header, [prose]), [prose])
        for marker in EMPTY_SET_MARKERS:
            with self.subTest(marker=marker or "(blank)"):
                row = ["P5", command, marker]
                self.assertEqual(rows_recording_a_count(header, [row]), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_managed_probe_rows_may_name_phpunit_and_scenario_members(self) -> None:
        header = ["Probe", "Command", "Reddened"]
        command = (
            "python3 <toolkit>/references/scratch_workspace.py run-probes "
            "--spec probes/c26.json --overlay lib/vendor --json"
        )
        rows = [
            [
                "P1",
                command,
                "`Tests\\Mobile\\Production\\ReservationCommitBoundaryTest::"
                "testPostEffectFailureKeepsLegacyRowsWrittenThroughTheSharedConnection`",
            ],
            ["P2", command, "`mobile-mysql-concurrency:payment`"],
            ["P3", command, "`mobile-phpstan`"],
        ]
        self.assertEqual(rows_recording_a_count(header, rows), [])

        python_rows = [
            [row[0], "python3 -m unittest tests.test_x", row[2]] for row in rows
        ]
        self.assertEqual(rows_recording_a_count(header, python_rows), python_rows)
        count = ["P4", command, "1 scenario failed, 0 predicted"]
        self.assertEqual(rows_recording_a_count(header, [count]), [count])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_phpunit_command_uses_the_runner_reader_and_one_complete_cell(self) -> None:
        header = ["Probe", "Command", "Reddened"]
        member = "`Tests\\Unit\\AccountTest::testRejectsExpiredToken`"
        commands = (
            "php ./lib/vendor/bin/phpunit -c phpunit-mobile.xml",
            "/usr/local/opt/php@8.2/bin/php -d display_errors=stderr "
            "./lib/vendor/bin/phpunit -c phpunit-mobile.xml",
            "`php ./lib/vendor/bin/phpunit -c phpunit-mobile.xml`",
        )
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(
                    rows_recording_a_count(header, [["P1", command, member]]), []
                )

        python = [
            "P2",
            "`python3 -m unittest tests.test_x`",
            member,
        ]
        self.assertEqual(rows_recording_a_count(header, [python]), [python])
        prose_command = ["P3", "Run php ./lib/vendor/bin/phpunit here", member]
        self.assertEqual(
            rows_recording_a_count(header, [prose_command]), [prose_command]
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_node_vocabulary_reaches_only_a_node_test_row(self) -> None:
        """The key is the row's own `Command` cell, not the reader's charity.

        One reddened cell, three rows. Only the row that says it ran `node --test` may
        quote a sentence; a `python3 -m unittest` row and a table with no `Command`
        column at all keep the strict vocabulary. Without this direction the repair
        would not be a second vocabulary but a hole in the first.
        """
        for label, header, row, expected_offenders in (
            (
                "node --test",
                ["Probe", "Command", "Reddened (set difference)"],
                ["`N1`", self.NODE_COMMAND_CELL, self.NODE_TITLE_CELL],
                0,
            ),
            (
                "python3 -m unittest",
                ["Probe", "Command", "Reddened (set difference)"],
                [
                    "`P1`",
                    "`python3 -m unittest tests.test_runtime_execution_contract`",
                    self.NODE_TITLE_CELL,
                ],
                1,
            ),
            (
                "no Command column",
                ["Probe", "Reddened (set difference)"],
                ["`P1`", self.NODE_TITLE_CELL],
                1,
            ),
        ):
            with self.subTest(command=label):
                self.assertEqual(
                    len(rows_recording_a_count(header, [row])), expected_offenders
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_node_vocabulary_narrows_nothing_it_widens(self) -> None:
        """The three controls `IMPL-37` and `IV-12` left behind, re-run on a Node row.

        A widening is only safe if the offenders it inherited stay offenders on the new
        path too — otherwise `node --test` in a `Command` cell becomes a way to buy the
        old any-backticked-span rule back. So the bare count, the `mutation-failed:`
        refusal code and a lone backticked identifier are asserted here *with* the Node
        key present, not only on the Python rows above.
        """
        header = ["Probe", "Command", "Reddened (set difference)"]
        for label, reddened in (
            ("the bare count control", "14 reddened, 9 predicted"),
            (
                "the refusal-code cell",
                "the provenance test for the `mutation-failed:` path",
            ),
            ("a lone backticked identifier", "`converter-policy.js`"),
        ):
            with self.subTest(cell=label):
                row = ["`N1`", self.NODE_COMMAND_CELL, reddened]
                self.assertEqual(rows_recording_a_count(header, [row]), [row])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_the_python_direction_is_byte_identical_to_what_shipped(self) -> None:
        """`NAMED_MEMBER` is asserted as a constant, not exercised and assumed.

        The card's first DoD bullet is that nothing about a Python row changes, and the
        cheapest way to break it silently is to relax `_TEST_ID` while adding the Node
        branch — every Node fixture would still pass. The pattern is therefore pinned
        verbatim, and the guide's own reading is re-run as the behavioural half: a
        `node --test` title must still be no `NAMED_MEMBER` at all, which is what makes
        the `Command` key load-bearing rather than redundant.
        """
        self.assertEqual(
            NAMED_MEMBER.pattern,
            "`(?:[A-Za-z_][A-Za-z0-9_]*\\.)*test_[A-Za-z0-9_]+"
            "(?:\\s*\\((?:[A-Za-z_][A-Za-z0-9_]*\\.)*test_[A-Za-z0-9_]+\\))?`",
        )
        self.assertIsNone(
            NAMED_MEMBER.search("`the ignore guard covers an explicit --out`")
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_receiver_binds_only_within_the_calls_own_line(self) -> None:
        """`IV-01` of `…-verify-report-20260819-0700.md`, both directions, as fixtures.

        The shape that exposed it, verbatim in form: a comment sentence ending in a word
        and a full stop, immediately above a module-level `test(`. The real ones are
        `converter-policy.test.js` (comment ends "…merely a defined one.") and
        `readme-quality-floors.test.js` ("…and reddens this test."), and 21 sites of this
        shape were recorded as subtests of that last word. The site's `line` is the second
        one here for the same reason the receiver is empty: the record must name the call,
        not the comment the pattern's leading boundary happened to reach back into.

        The opposite direction is what stops the repair from degenerating into "never
        record a receiver": a genuine `await t.test(` — one line, one call — must still
        come back a subtest with its receiver intact.
        """
        root_source = (
            "// The refusal is not a decision the operator makes, merely a defined one.\n"
            "test('the execution opt-in is granted by the invocation', async () => {});\n"
        )
        roots = node_title_sites("fixture.test.js", root_source)
        self.assertEqual(len(roots), 1, roots)
        self.assertEqual(
            roots[0].receiver,
            "",
            "the last word of the comment above bound as a receiver, so a module-level "
            "test( is still read as a subtest",
        )
        self.assertEqual(roots[0].line, 2, "the site names the comment, not the call")

        nested_source = (
            "  await t.test('the package writes its own manifest', async () => {});\n"
        )
        nested = node_title_sites("fixture.test.js", nested_source)
        self.assertEqual(len(nested), 1, nested)
        self.assertEqual(
            nested[0].receiver,
            "t",
            "a real member call on one line lost its receiver, so every site now reads "
            "as a root and the anchor's subtest half is vacuous",
        )
        self.assertEqual(nested[0].line, 1)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_module_that_throws_on_load_is_refused_not_reddened(self) -> None:
        """The class the anchor's old name covered and its body never checked.

        `IV-02` of `…-verify-report-20260819-0700.md`. Measured on Node v22.22.3, a file
        whose module load throws is reported as a single root-level
        `not ok 1 - <file path>` with no ancestor: no test ran, there is no title to
        quote, and the bare path is refused by both vocabularies. That run collected
        nothing rather than reddening something — the Node-side twin of
        `tools/probe_runner.py`'s `probed-uncollected:` refusal, which is unittest-only
        and reaches no Node probe — so its row is `refused` over the empty set.

        Three halves, because words alone would move the over-claim rather than repair
        it: the path has no legal reddened cell, the empty set is the legal spelling of
        that row, and `refused` is a verdict both shipped delivery templates already
        offer. The vocabulary gains nothing here — admitting a path is exactly the
        `IV-12` defect `test_the_node_vocabulary_narrows_nothing_it_widens` controls for
        with this same `converter-policy.js`.
        """
        # Relative to wherever `npm test` runs, matching `NODE_COMMAND_CELL` above —
        # not the `design-prototype/tools/` prefix this fixture carried before that
        # project moved to its own repository in round 13
        # (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`).
        printed = "test/conversion/converter-policy.js"
        cell = as_code_span(printed)
        header = ["Probe", "Command", "Verdict", "Reddened (set difference)"]
        offender = ["`N1`", self.NODE_COMMAND_CELL, "refused", cell]
        self.assertIsNone(NAMED_MEMBER.search(cell))
        self.assertEqual(node_title_members(cell), [])
        self.assertEqual(
            rows_recording_a_count(header, [offender]),
            [offender],
            "a bare module path became an admitted reddened cell, which is the "
            "vocabulary buying back exactly what IV-12 closed",
        )
        for marker in sorted(EMPTY_SET_MARKERS):
            with self.subTest(marker=marker or "(blank)"):
                row = ["`N1`", self.NODE_COMMAND_CELL, "refused", marker]
                self.assertEqual(
                    rows_recording_a_count(header, [row]),
                    [],
                    "a non-measurement has no legal row left, so its author is back to "
                    "the two dishonest escapes this vocabulary exists to remove",
                )
        for skill, _ in DELIVERY_TEMPLATES:
            with self.subTest(skill=skill):
                prose, _, _ = self.delivery_probe_template(skill)
                self.assertIn(
                    "`refused`",
                    " ".join(prose.split()),
                    f"{skill}/SKILL.md no longer offers the verdict this class routes "
                    "to, so the scope stated above is a promise nothing keeps",
                )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_a_one_word_title_is_refused(self) -> None:
        """The deliberate exclusion, pinned on the four real titles that motivated it.

        A one-word span is the same shape as a count word and a bare refusal token, so
        admitting it would reopen `IV-12`. This card's other half — that every
        run-time-titled site in the live suite sat under an admitted root, so the
        exclusion caused no false rejection — needed design-prototype's own Node corpus
        to check against; that corpus retired with the extraction
        (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`), so
        only the exclusion rule itself remains checkable here, on the four one-word
        titles that corpus once printed.
        """
        for title in ("generated", "asset", "capture", "fig"):
            with self.subTest(title=title):
                self.assertEqual(node_title_members(as_code_span(title)), [])

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_documented_template_row_passes_both_predicates(self) -> None:
        # The other direction, without which the two predicates could simply refuse
        # everything: the worked row the templates ship must be clean under both.
        header = self.documented_probe_columns()
        self.assertEqual(missing_columns(header, column_keywords(header)), [])
        for skill, marker in DELIVERY_TEMPLATES:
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

    def delivery_probe_template(
        self, skill: str
    ) -> tuple[str, list[str], list[list[str]]]:
        """One delivery template's own `## Probe results` section and its worked row.

        Parameterized by skill because the two rules below hold of the **pair**, not of
        `start-impl` alone: `IV-01` of `…-verify-report-20260819-0645.md` measured that a
        helper reading one file taught one file, and the defect stayed reachable through
        the other. Every caller iterates `DELIVERY_TEMPLATES`, in the same shape
        `documented_probe_columns()` already uses for the headers.

        Anchored on the **last** heading of that name, not the first. `start-impl` carries
        two — Step 4's managed-probe prose names one inline, and the report template opens
        the real one — and a forward split reads the prose and answers a different
        question about a different text. That is not a hypothetical: it was measured while
        the previous card was written, and it inverted two of the three readings. The
        table this returns is the anchor's own proof: only the template section carries a
        worked row, so a section chosen the other way fails here rather than passing
        quietly. Where a file carries more than one such heading the anchor is checked
        rather than assumed — the earlier section must *not* carry a worked row, so a
        second template appearing above the real one fails here instead of silently
        becoming the subject.

        The prose is returned with the table's own lines removed. Without that the worked
        row satisfies every token check by itself — it carries the full invocation — and a
        caller asserting the section *states* a rule would be reading the example instead.
        """
        text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
        occurrences = text.count(PROBE_RESULTS_HEADING)
        self.assertGreaterEqual(
            occurrences,
            1,
            f"{skill}/SKILL.md documents no `{PROBE_RESULTS_HEADING}` section",
        )
        tail = text.rsplit(PROBE_RESULTS_HEADING, 1)[1].split("\n## ", 1)[0]
        table = probe_table(f"{PROBE_RESULTS_HEADING}{tail}")
        assert table is not None
        self.assertTrue(
            table[1], f"{skill}'s last probe section carries no worked probe row"
        )
        if occurrences > 1:
            forward = text.split(PROBE_RESULTS_HEADING, 1)[1].split("\n## ", 1)[0]
            earlier = probe_table(f"{PROBE_RESULTS_HEADING}{forward}")
            self.assertFalse(
                earlier is not None and earlier[1],
                f"{skill}/SKILL.md's first `{PROBE_RESULTS_HEADING}` section now shows a "
                "worked row too, so 'the last one' no longer identifies the template",
            )
        prose = "\n".join(
            line for line in tail.splitlines() if not line.startswith("|")
        )
        return prose, table[0], table[1]

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_the_probe_row_names_the_run_probes_invocation_that_produced_it(
        self,
    ) -> None:
        """`IV-01` of `…-verify-report-20260819-0450.md` — a row nobody could re-run.

        Every `Command` cell in the first table the previous round made mandatory named
        the inner `python3 -m unittest …` command instead of the `run-probes` invocation
        the template's own worked row shows, and the `Reddened` cell carried a set derived
        by hand. Re-executed under the mandated CLI with that exact payload the measured
        set was three tests, not the two recorded, and the runner returned `mismatch`.

        Both halves are derived rather than spelled out here. The route comes from the
        managed command this module already pins and is checked against the worked row, so
        prose and row cannot drift apart; the field a `Reddened` cell may not carry comes
        from `tools/probe_runner.py`'s own spec contract, so renaming it fails here instead
        of leaving the skill quietly stale.

        Asserted over **both** delivery templates (`IV-01` of `…-0645.md`): the round that
        landed this rule wrote it into `start-impl` only, and the verification half — the
        template that generates the probe table of the report that found the defect — kept
        none of it. Each skill is its own `subTest`, so removing the clause from one
        reddens exactly that one.
        """
        route = MANAGED_PROBE_COMMAND.split("scratch_workspace.py ", 1)[1].split()[0]
        predicted = next(
            field
            for field in probe_runner.REQUIRED_FIELDS
            if field.startswith("predicted")
        )
        for skill, _ in DELIVERY_TEMPLATES:
            with self.subTest(skill=skill):
                prose, header, rows = self.delivery_probe_template(skill)
                collapsed = " ".join(prose.split())
                command = next(
                    index
                    for index, cell in enumerate(header)
                    if cell.lower().startswith("command")
                )
                self.assertIn(route, rows[0][command])
                self.assertIn(route, collapsed)
                self.assertIn(f"`{predicted}`", collapsed)
                for clause in ("never the spec's", "not the inner test command"):
                    with self.subTest(clause=clause):
                        self.assertIn(clause, collapsed)

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_a_probe_row_whose_set_moves_with_the_index_records_the_tree_state(
        self,
    ) -> None:
        """`IV-01`'s second half: the same payload measured two, three and four.

        A probe whose command reads staged or untracked artifacts has a reddened set that
        is a function of the index as well as of the payload, so a row that does not say
        what was staged reproduces nowhere. The three readings asserted here are the
        card's own, measured `True`/`False`/`False` before the edit — pinning the
        measurement rather than a paraphrase of it is what keeps this from drifting into
        a check on wording.

        Both templates, for `IV-01` of `…-0645.md`'s reason: the verification half read
        `{'run-probes': True, 'predicted': False, 'staged': False, 'index': False}` while
        this test was green, because the helper it used read `start-impl` alone.
        """
        for skill, _ in DELIVERY_TEMPLATES:
            with self.subTest(skill=skill):
                prose, _, _ = self.delivery_probe_template(skill)
                collapsed = " ".join(prose.split()).lower()
                for reading in ("run-probes", "predicted", "staged", "index"):
                    with self.subTest(reading=reading):
                        self.assertIn(reading, collapsed)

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

    @gate_scope(WHOLE_TREE_SCOPE)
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

    @gate_scope(CORPUS_SWEEP_SCOPE)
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
        subjects = narrowed_records(sorted(set(added) | set(untracked)))
        # An empty subject is normal here with no selector bound — the docstring above
        # says so — but with one bound it means nothing of this kind was staged, and
        # that is a worded skip rather than a green over nothing.
        if staged_subject_paths() is not None and not subjects:
            self.skipTest(empty_staged_subject_reason("new `docs/*.md` artifact"))
        required = column_keywords(self.documented_probe_columns())
        for record in subjects:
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


# --- OP-01 (round 21): the integration capture must sequence with the round's commits ---
#
# `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-01` measured round 20
# paying for this twice in one round: `F-95` captured the integration state right after the
# context re-record, then let the implementation report and stage row land above it, so
# `round_evidence.py admitted-state --probe` refused at `472b235`; `F-96` had the outcome
# review's admission return `BLOCKED` on writer provenance because `af74806` and `491a6b0`
# carried no terminal-evidence writer. Both files describing the integration capture must
# state, in one sentence, that it is taken after every orchestrator commit the delegation it
# feeds will run above, and that a further capture is owed before each admission-requiring
# delegation of the round. Both copies are asserted as a pair, in the shape of
# `gate_repetition_defects` in `tests/test_lightweight_contract.py`: deleting the sentence
# from either file must redden by name.
INTEGRATION_CAPTURE_ORDERING_FILES = ("start-impl/SKILL.md", "impl-verify/SKILL.md")
INTEGRATION_CAPTURE_ORDERING_SENTENCE = (
    "The integration capture is taken after every orchestrator commit the delegation "
    "it feeds will run above, and a further integration capture is owed before each "
    "admission-requiring delegation of the round, so a round with a verification and "
    "an outcome review takes two."
)


def integration_capture_ordering_defects(texts: Mapping[str, str]) -> list[str]:
    """Defects in the integration-capture ordering and per-delegation rule.

    Soft wraps are collapsed first, exactly as `gate_repetition_defects` does: both
    copies wrap, and a Markdown soft wrap is one line to a reader.
    """
    defects: list[str] = []
    for name in INTEGRATION_CAPTURE_ORDERING_FILES:
        if name not in texts:
            defects.append(
                f"{name} omits the integration-capture ordering and per-delegation "
                "obligation"
            )
            continue
        collapsed = " ".join(texts[name].split())
        if INTEGRATION_CAPTURE_ORDERING_SENTENCE not in collapsed:
            defects.append(
                f"{name} omits the integration-capture ordering and per-delegation "
                "obligation"
            )
    return defects


class IntegrationCaptureOrderingContractTests(unittest.TestCase):
    """OP-01 (round 21): the capture sequences with commits, once per admission-requiring delegation.

    Fixtures: round 20's `F-95` (captured too early, refused at `472b235`) and `F-96`
    (outcome-review admission `BLOCKED` on writer provenance for `af74806`/`491a6b0`).
    """

    def shipped(self) -> dict[str, str]:
        return {
            name: (ROOT / name).read_text(encoding="utf-8")
            for name in INTEGRATION_CAPTURE_ORDERING_FILES
        }

    @gate_scope(STAGED_ARTIFACT_SCOPE)
    def test_both_skill_files_state_the_ordering_and_per_delegation_obligation(
        self,
    ) -> None:
        self.assertEqual(integration_capture_ordering_defects(self.shipped()), [])

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_removing_the_sentence_from_each_file_names_only_that_file(self) -> None:
        shipped = self.shipped()
        for name in INTEGRATION_CAPTURE_ORDERING_FILES:
            with self.subTest(name=name):
                mutated = dict(shipped)
                collapsed = " ".join(mutated[name].split())
                mutated[name] = collapsed.replace(
                    INTEGRATION_CAPTURE_ORDERING_SENTENCE, "", 1
                )
                self.assertEqual(
                    integration_capture_ordering_defects(mutated),
                    [
                        f"{name} omits the integration-capture ordering and "
                        "per-delegation obligation"
                    ],
                )


class IntegrationCaptureFreshnessContractTests(unittest.TestCase):
    """EFF-01: admission refuses a collection left behind by later commits."""

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "repo"
        self.root.mkdir()
        round_evidence.git(self.root, "init", "-q")
        round_evidence.git(self.root, "config", "user.email", "test@example.invalid")
        round_evidence.git(self.root, "config", "user.name", "fixture")
        (self.root / "base").write_text("base\n", encoding="utf-8")
        self.base = self.commit("base")

    def commit(self, message: str) -> str:
        round_evidence.git(self.root, "add", "-A")
        round_evidence.git(self.root, "commit", "-qm", message)
        return round_evidence.git(self.root, "rev-parse", "HEAD").decode().strip()

    def native(self) -> Path:
        path = Path(self.directory.name) / "worker.jsonl"
        path.write_text(
            "\n".join(
                json.dumps(row)
                for row in (
                    {
                        "type": "session_meta",
                        "timestamp": "2026-09-05T10:00:00Z",
                        "payload": {"session_id": "worker:A"},
                    },
                    {"type": "event_msg", "payload": {"type": "task_complete"}},
                )
            ),
            encoding="utf-8",
        )
        return path

    @staticmethod
    def plan() -> str:
        return (
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream X: fixture** — IMPL-1 — files: "
            "`code/a.py` — complexity: M — reasoning: high\n"
        )

    @gate_scope(WHOLE_TREE_SCOPE)
    def test_two_late_commits_refuse_then_fresh_capture_admits(self) -> None:
        (self.root / "code").mkdir()
        (self.root / "code" / "a.py").write_text("writer\n", encoding="utf-8")
        worker_head = self.commit("worker output")
        worker = round_evidence.capture(
            self.root,
            self.base,
            agent="Agent 1",
            runtime="codex",
            record=self.native(),
        )

        (self.root / "docs" / "audits").mkdir(parents=True)
        (self.root / "docs" / "audits" / "report.md").write_text(
            "initial integration\n", encoding="utf-8"
        )
        initial_head = self.commit("initial integration")
        integration = round_evidence.capture(
            self.root,
            worker_head,
            integration_owner="orchestrator:integration",
        )
        collected = round_evidence.generate_round(
            self.root, self.plan(), 1, [worker, integration], initial_head
        )

        (self.root / "docs" / "cycle-state").mkdir(parents=True)
        (self.root / "docs" / "cycle-state" / "first.md").write_text(
            "first later commit\n", encoding="utf-8"
        )
        self.commit("first later integration commit")
        (self.root / "docs" / "cycle-state" / "second.md").write_text(
            "second later commit\n", encoding="utf-8"
        )
        stale_head = self.commit("second later integration commit")

        with self.assertRaisesRegex(
            round_evidence.WorkerReceiptError,
            "admitted tree changed paths differ from terminal writer union",
        ):
            round_evidence.admitted_probe(self.root, collected, stale_head)

        refreshed_integration = round_evidence.capture(
            self.root,
            worker_head,
            integration_owner="orchestrator:integration",
        )
        refreshed = round_evidence.generate_round(
            self.root,
            self.plan(),
            1,
            [worker, refreshed_integration],
            stale_head,
        )
        admitted = round_evidence.admitted_probe(self.root, refreshed, stale_head)
        self.assertEqual(admitted["expected_base"], stale_head)
        self.assertEqual(admitted["writers"], refreshed["writers"])


class ReportReadingsInstructionTests(unittest.TestCase):
    @gate_scope(STAGED_ARTIFACT_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_report_template_and_authorship_route_require_per_card_readings(
        self,
    ) -> None:
        template = " ".join(
            (ROOT / "start-impl/SKILL.md").read_text(encoding="utf-8").split()
        )
        preflight = " ".join(
            (ROOT / "references/report-draft-preflight.md")
            .read_text(encoding="utf-8")
            .split()
        )
        authorship = " ".join(
            (ROOT / "references/implementation-report-authorship.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn(
            "Each attempted card's `Read how` command and its literal result at the result commit go in the Evidence cell.",
            template,
        )
        self.assertIn(
            "For each attempted card, record its literal `Read how` command and full literal "
            "result measured at the report's `Result` commit in that card's `Card results` "
            "Evidence cell or detailed `### IMPL-nn` section.",
            authorship,
        )
        self.assertIn("round_close.py preflight --required-readings", preflight)
        self.assertIn(
            "An empty list means there are no recording obligations", preflight
        )
        self.assertIn("round_close.py report-author --role signer", authorship)
        self.assertIn(
            "--decisions <decisions.json> --required-readings <readings.json>",
            authorship,
        )


if __name__ == "__main__":
    unittest.main()
