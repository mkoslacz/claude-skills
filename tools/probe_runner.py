#!/usr/bin/env python3
"""Validate a revert-probe spec against the working tree, then measure it.

A probe applies one byte-exact replacement to a target, runs its declared test command, and compares the reddened test identities with the prediction. The spec is input data; results go to stdout. No archive, registry, cache, or run history is written.

Spec and validation
------------------
The spec is one JSON object with a `probes` list. Each probe names `probe_id`, `target_path`, `payload_old`, `payload_new`, `command`, and `predicted_reddened_tests`; `card` is optional provenance. `payload_old` must occur verbatim exactly once, and applying `payload_new` must change the file bytes. An empty `payload_new` deletes the old text. An empty prediction is valid only when the spec declares a `green_control` and says what it demonstrates.

The target must be a regular file. Both root and target are resolved before containment is checked, so an absolute path, `..`, or a symlink at any level cannot escape the root. A probe command is lexed with shell quoting rules but is never passed through a shell. Its first word must name an allowed test runner (`python`, `node`, `npm`, `npx`, `pytest`, `swift`, or `xcrun`), with a trailing version removed and a venv's executable accepted by basename. An unquoted shell operator is refused; `&&` alone is allowed as sequencing between argument lists, stopping on the first failure. Quoted operators remain one argument.

Predicted names must resolve to tests declared in the repository. Python predictions use full unittest identities; Node predictions use statically readable `test`/`it` title strings, and dynamic template titles are omitted. Swift predictions use XCTest declarations in test sources. PHPUnit predictions may use `Class::method with data set #N` or a named data set; exported argument text is discarded when matching identities.

Every refusal code emitted by this module is named here: `target-missing:`, `target-outside-root:`, `payload-absent:`, `payload-ambiguous:`, `payload-inert:`, `predicted-test-unknown:`, `undeclared-green-prediction:`, `command-refused:`, `command-unrunnable:`, `command-timeout:`, `mutation-failed:`, `baseline-uncollected:`, `probed-uncollected:`, `command-signalled:`, `phpunit-status-contradiction:`, `swift-unrelated-failure:`, `swift-sdk-unavailable:`, `swift-ui-harness-unavailable:`, `swift-tool-write-refused:`, `scenario-uncollected:`, `scenario-output-empty:`, `temp-root-contained:`, `group-discrimination-mismatch:`, `grouped-fail-stop:`, `grouped-run-skipped:`, `grouped-plan-refused:`, `collection-shrunk:`, `probe-raised:`, `tree-left-mutated:`, `run-abandoned:`, and `incomplete-prediction:`. These codes describe refused or incomplete measurements; a refusal is never converted to an ordinary mismatch.

Measurement
-----------
The runner executes the same command once before and once after a mutation. It accepts a run as collected only when output proves that the suite actually ran: unittest's completion line must account for at least one test beyond any loader substitute, and PHPUnit's collection must agree with the child status. A mutated run whose collected count shrinks below its baseline is refused, because deleted or undiscovered tests can hide a regression. The reddened set is the normalized difference between the two runs, not the raw failure total, so known failures remain outside the probe's result.

A matching result requires the observed reddened identities to equal the prediction. If the set strictly contains the prediction, `incomplete-prediction:` names the extra tests for the card to account for. A predicted failure that stays green remains a mismatch. A green control is evidence only after a real mutation and two collected runs establish an empty difference; a payload that changes no bytes is refused as inert. When the effective temporary root is inside the probe tree and the difference is empty, the runner refuses as `temp-root-contained:` because it cannot distinguish a valid temporary-storage-dependent test from a missing predicted failure. A probe may request external temporary storage through `run-probes --capability external-temporary-storage`; a green control carries that caveat in its result.

If consecutive probes use the same command and target, the next baseline may inherit the previous baseline only after that probe's restore was verified byte for byte. A changed command, changed target, or unverified restore forces a fresh baseline. Each result names `baseline_source` as `measured` or `inherited`.

Grouped evidence
----------------
Without a top-level `evidence_plan`, each Probe is measured singly. With one, the plan is validated before any checkout is allocated; an invalid plan does not degrade into singleton execution. `grouping_route` is retired and refused by name. A valid plan records raw assertion count, ordered selected assertions, one or two compile-safe pilot groups, and ordered groups. Each group names one probe and members whose assertion IDs and predicted red sets union exactly to that probe's prediction. Predictions are full test IDs, member red sets are disjoint across the batch, and each observation must discriminate every member.

The plan also records the command group, measured or inherited baseline source, one mutation action, and planned total actions for each group and the batch. The runner checks these against consecutive exact command-and-target identities before acting. A grouped mismatch, neutral result, uncollected run, compile/refusal, or restore failure stops the batch; remaining probes are reported skipped, with no singleton fallback. A discrimination failure is refused as `group-discrimination-mismatch:`.

Mutation window and closeout
----------------------------
Immediately before changing a target, the runner snapshots the working-tree bytes, not `HEAD`: the measured round may contain uncommitted changes. It writes through a temporary file and atomic replacement, then verifies the working tree against the snapshot after each probe. The child is bounded by the command timeout. On timeout, signal, exception, or normal completion, the child is ended before restoration; temporary files are removed, the snapshot is restored, and exact bytes are checked. The signal path covers a second signal during closeout as well as the first, so no child can overwrite a completed restore. A failed restore reports the affected path and abandons remaining probes instead of measuring against a changed tree.

A probe exception is converted into a result so the remaining report can be printed; the runner then checks whether the target survived. The working tree must equal the bytes found before mutation. The runner never repairs the checkout with Git and never uses `HEAD` as a restore source.

Example
-------

    {"probes": [{
        "probe_id": "PROBE-1",
        "card": "IMPL-3",
        "target_path": "references/finding_guard.py",
        "payload_old": "    if x:\\n        return 1\\n",
        "payload_new": "",
        "command": "python3 -m unittest tests.test_finding_guard",
        "predicted_reddened_tests": ["test_something"]
    }]}

`payload_new: ""` deletes the payload. A probe predicting an empty set adds `green_control` with its rationale. Run `python3 tools/probe_runner.py --spec probes.json [--root .] [--validate-only] [--timeout 900]`. Exit code 0 means every probe was executable and matched its prediction."""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import hashlib
import json
import math
import os
import re
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import time
from collections import Counter
from collections.abc import Callable, Mapping
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
from functools import partial
from pathlib import Path
from types import FrameType
from typing import Any

REQUIRED_FIELDS = (
    "probe_id",
    "target_path",
    "payload_old",
    "payload_new",
    "command",
    "predicted_reddened_tests",
)
RETIRED_GROUPING_ROUTE_KEY = "grouping_route"
"""The retired arm selector. Its presence is an error, never a silent alias."""

GROUPING_SELECTION_SCHEMA_VERSION = 2


# Two fields are legitimately empty and must not read as missing: `payload_new`
# is empty whenever the probe deletes its payload, and an empty prediction is how
# a declared green control says it expects nothing to redden.
NON_EMPTY_FIELDS = ("probe_id", "target_path", "payload_old", "command")
FAILING_TEST = re.compile(r"^(?:FAIL|ERROR):\s+(\S+)(?:\s+\(([\w.]+)\))?")
CANONICAL_TEST_ID = re.compile(r"^(?:[A-Za-z_]\w*\.){2,}test_\w+$")
TEST_DEFINITION = re.compile(r"^\s*def (test_\w+)\s*\(")
SWIFT_TEST_DEFINITION = re.compile(r"^[ \t]*func[ \t]+(test\w*)[ \t]*\(", re.MULTILINE)
SWIFT_TEST_CASE = re.compile(
    r"^Test Case '-\[(?P<type>[A-Za-z_][\w.]*) (?P<test>test\w*)\]' "
    r"(?P<status>passed|failed)(?: \((?P<duration>\d+(?:\.\d+)? seconds)\))?\.?$"
)
SWIFT_UI_TEST_NAME = re.compile(r"ui[ _-]?tests?", re.IGNORECASE)
SWIFT_TERMINAL_CASE = re.compile(
    r"^Test Case .*\b(?:passed|failed)(?: \([^()\r\n]*\))?\.?$"
)

# A `node:test` identity is the *title string* of a `test(...)`/`it(...)` call,
# never an identifier, so it is read out of the source rather than derived from
# a naming convention the way `TEST_DEFINITION` derives a Python method name.
#
# Anchored to a statement start — leading whitespace only, optionally `await`
# and one of the runner's own modifiers — because the loose form matches far too
# much: `[^\s](test|it)\s*\(` finds the `it(` inside `split('…')` and the
# `.test(` of a bare `RegExp.prototype.test` call, both of which would plant a
# name in the inventory that no runner will ever report. The separate awaited
# receiver form admits literal `await t.test(...)` titles while still excluding
# ordinary predicate calls such as `PATTERN.test(...)`.
#
# `\s*` after the paren spans a newline, which is what makes the multi-line form
# the repository actually uses enumerable:
#
#     test(
#       'the outer Node test bound fails by name and escalates to a …',
#       { timeout: 30000 },
#       async () => { … },
#     );
#
# Measured over the committed tree: 40 files, 365 statement-start declarations,
# 364 static titles — the one gap is a template literal carrying `${…}`, which
# `_node_test_names` drops because its title is not knowable without executing
# the suite, and executing it is exactly what this enumeration may not cost.
NODE_TEST_DEFINITION = re.compile(
    r"^[ \t]*(?:await[ \t]+)?(?:test|it)(?:\.(?:only|skip|todo))?[ \t]*\(\s*"
    r"(?P<quote>['\"`])(?P<title>(?:\\.|(?!(?P=quote))[^\\])*)(?P=quote)",
    re.MULTILINE,
)
NODE_SUBTEST_DEFINITION = re.compile(
    r"^[ \t]*await[ \t]+[A-Za-z_$][\w$]*\.test[ \t]*\(\s*"
    r"(?P<quote>['\"`])(?P<title>(?:\\.|(?!(?P=quote))[^\\])*)(?P=quote)",
    re.MULTILINE,
)

NODE_TEST_SUFFIXES = frozenset({".js", ".cjs", ".mjs", ".ts", ".cts", ".mts"})
"""The extensions `node --test` itself collects, and no others."""

SWIFT_TEST_SUFFIX = ".swift"
"""Swift sources in `Tests/` or files ending in `Tests.swift` are inventoried."""

UNWALKED_DIRECTORIES = frozenset({".git", "node_modules"})
"""Never descended when enumerating Node tests.

`node_modules` is not a scruple about speed: this repository vendors 43
test-shaped files under it, so walking in would enumerate third-party titles as
though this project declared them and hand a typo'd prediction somewhere to
land. A dot-directory is skipped for the same reason plus the obvious one.
"""

JS_SIMPLE_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v"}
"""The escapes a title may carry whose expansion is not the escaped character.

Every other `\\x` expands to `x`, which is JavaScript's own rule for an
unrecognised escape and covers the `\\'` and `\\\\` that a title realistically
carries. A `\\u`/`\\x` numeric escape is *not* decoded: no committed title uses
one, and a wrong expansion would refuse a real test, so it is left alone and
simply fails to resolve — a refusal a reader can act on rather than a silent
mismatch.
"""

RAN_TESTS = re.compile(r"^Ran (\d+) tests?", re.MULTILINE)
PHPUNIT_OK_SUMMARY = re.compile(r"^OK \((\d+) tests?, \d+ assertions?\)$", re.MULTILINE)
PHPUNIT_TESTS_SUMMARY = re.compile(
    r"^Tests:\s*(\d+),\s*Assertions:\s*\d+(?:,\s*[^\r\n]+)?$", re.MULTILINE
)
PHPUNIT_FAILURE = re.compile(
    r"^\s*\d+\)\s+"
    r"([A-Za-z_]\w*(?:\\[A-Za-z_]\w*)*::[A-Za-z_]\w*"
    r"""(?: with data set (?:#\d+|"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'))?)"""
    r"(?: \([^\r\n]*\))?\s*$",
    re.MULTILINE,
)
PHPUNIT_FAILURE_COUNT = re.compile(r"(?:Failures|Errors):\s*(\d+)")
PHP_INI_SETTING = re.compile(r"^[A-Za-z0-9_.-]+=\S+$")
# The loader's stand-in for a module it could not import. Anchored to the report
# line rather than searched loose, so a test whose own output mentions the class
# does not read as a collapse of the run that printed it — and counted rather
# than merely found, because one stand-in among hundreds of real tests is not a
# collapsed run.
COLLECTION_FAILURE = re.compile(
    r"^(?:FAIL|ERROR):\s+\S+\s+\(unittest\.loader\._FailedTest", re.MULTILINE
)

NODE_TAP_HEADER = "TAP version 13"
NODE_TAP_OUTCOME = re.compile(
    r"^(?P<indent> *)(?P<status>not ok|ok) (?P<number>[1-9]\d*) - (?P<tail>.*)$"
)
NODE_TAP_SUBTEST = re.compile(r"^(?P<indent> *)# Subtest: ?(?P<title>.*)$")
NODE_TAP_DIRECTIVE = re.compile(r" # (?P<value>SKIP|TODO)(?: .*)?$")
NODE_TAP_SUMMARY_KEYS = (
    "tests",
    "suites",
    "pass",
    "fail",
    "cancelled",
    "skipped",
    "todo",
)
NODE_TAP_DURATION = re.compile(r"^# duration_ms \d+(?:\.\d+)?$")


@dataclass(frozen=True)
class _NodeTapRecord:
    indent: int
    status: str
    number: int
    title: str
    directive: str | None
    kind: str
    failure_type: str | None
    file_exit: bool


@dataclass(frozen=True)
class _NodeTapReading:
    recognized: bool
    count: int | None = None
    failures: frozenset[str] = frozenset()
    titles: tuple[str, ...] = ()
    error: str = ""


@dataclass(frozen=True)
class _SwiftTestReading:
    recognized: bool
    identities: frozenset[str] = frozenset()
    failures: frozenset[str] = frozenset()
    error: str = ""
    unsupported_ui_case: str = ""


COMMAND_PUNCTUATION = "();<>|&"
"""The characters `shlex` lexes as shell operators rather than as word text.

`shlex`'s own default for `punctuation_chars=True`, named here so the rule below
reads against a constant rather than against a `True` whose meaning lives in
another library's documentation. Quoting still wins: `-c "a; b"` is one
argument, and only an *unquoted* operator becomes a token of its own.
"""

COMMAND_SEPARATOR = "&&"
"""The one shell operator a probe command may carry — see the module docstring."""

SWIFT_COMMAND_NAMES = frozenset({"swift", "xcrun"})
_MANAGED_TEMP: ContextVar[Path | None] = ContextVar("managed_probe_temp", default=None)
_SWIFT_TEMP_SELECTORS = (
    "TMPDIR",
    "CLANG_MODULE_CACHE_PATH",
    "SWIFTPM_MODULECACHE_OVERRIDE",
    "XDG_CACHE_HOME",
)
_XCRUN_NO_CACHE = "--no-cache"
_SWIFT_SCRATCH = "--scratch-path"
_SWIFT_DISABLE_SANDBOX = "--disable-sandbox"
_SWIFT_DIAGNOSTIC_LIMIT = 512
ALLOWED_COMMAND_NAMES = (
    frozenset({"python", "node", "npm", "npx", "pytest"}) | SWIFT_COMMAND_NAMES
)
"""The programs a probe may start, matched on the first word's basename.

A probe measures a test suite, so this is the list of things that run one. It is
matched after a trailing version is stripped (`python3`, `python3.14` and a
venv's `python` are one entry) and on the basename alone, because
`sys.executable` is an absolute path in every spec this repository writes. It is
reviewed rather than derived: adding an entry admits every program of that name
on the integrator's `PATH`, with the integrator's privileges.
"""

_VERSION_SUFFIX = re.compile(r"\d+(?:\.\d+)*$")
_SHELL_OPERATOR = re.compile(f"^[{re.escape(COMMAND_PUNCTUATION)}]+$")

COMMAND_TIMEOUT_SECONDS = 900.0
"""Seconds a probe's command may run before it is killed and the probe refused.

The bound exists because the command runs *inside* the window where the target
already carries bytes this runner wrote, so a command that never returns holds
the working tree hostage for as long as it hangs. That is measured, not
hypothetical: an audit wedged a probe with `payload_new: ""` and
`command: "sleep 10"`, read the target as `[]` at t=13 s, and a `kill -TERM`
left it `[]` permanently — and because the restore is from a **working-tree**
snapshot on an uncommitted round, `git checkout` was not a recovery, since the
destroyed content existed nowhere else.

It is therefore a safety backstop, not a performance budget, and it is sized
against the slowest legitimate command rather than the typical one. A probe
command here is usually an entire test suite: this repository's own full-suite
probes run at `ran=314` in roughly 75-105 s. 900 s is about nine times the
slowest of those — enough headroom for a loaded machine and for a suite that
keeps growing, while still bounding a wedged command at fifteen minutes.
`references/finding_guard.py` bounds a git plumbing call at 60 s; that number is
not transferable here, because that call should answer in milliseconds and this
one legitimately takes minutes. A genuinely slower suite raises the bound with
`--timeout`; removing it reinstates the measured failure above.
"""

TERMINATION_GRACE_SECONDS = 10.0
"""Seconds a command killed for exceeding the bound may take to die.

`SIGTERM` first, so a test runner gets to flush its output — the partial output
is still read and reported. `SIGKILL` after this grace, because a command that
ignores `SIGTERM` must not become the unbounded wait the bound exists to
prevent.
"""

_SIGNAL_REAP_SECONDS = 1.0
"""How long the signal path waits for a killed command before restoring anyway.

`os.killpg` returns before the command has actually died, so a command that
writes to the target could still land a write between the kill and the restore.
Reaping first closes that race; the wait is bounded because a process wedged in
an uninterruptible state must not stop the restore from happening at all.
"""


@dataclass(frozen=True)
class Probe:
    probe_id: str
    target_path: str
    payload_old: str
    payload_new: str
    command: str
    predicted: tuple[str, ...]
    card: str = ""
    green_control: str = ""
    canonical_predictions: bool = False
    scenario_identity: str | None = None
    scenario_count: int | None = None


def baseline_inheritance_allowed(
    command: str,
    target_path: str,
    scenario_identity: str | None,
    previous_command: str | None,
    previous_target_path: str | None,
    previous_scenario_identity: str | None,
) -> bool:
    """Return whether a probe can reuse the immediately preceding test baseline."""
    return (
        scenario_identity is None
        and previous_scenario_identity is None
        and command == previous_command
        and target_path == previous_target_path
    )


@dataclass(frozen=True)
class EvidenceMember:
    """One selected assertion and the red tests that directly discriminate it."""

    assertion_id: str
    predicted: tuple[str, ...]


@dataclass(frozen=True)
class EvidenceGroup:
    """One mutation/command Probe and every selected assertion it covers."""

    group_id: str
    probe_id: str
    members: tuple[EvidenceMember, ...]
    pilot_compile_safety: str = ""
    command_group_id: str = ""
    planned_baseline_source: str = ""
    planned_mutation_actions: int = 0
    planned_total_actions: int = 0


@dataclass(frozen=True)
class EvidencePlan:
    """Ephemeral grouping metadata validated against the ordinary Probe list."""

    raw_assertion_count: int
    sample_size: int
    selected_assertions: tuple[str, ...]
    groups: tuple[EvidenceGroup, ...]
    pilot_group_ids: tuple[str, ...]
    planned_total_actions: int


@dataclass(frozen=True)
class GroupingSelection:
    """A pure, pre-allocation reading of the spec bytes, bound to their digest.

    The caller can compare this compact echo with the child JSON without trusting
    a top-level `evidence_plan` key or a worker's interpretation of it.  The
    digest intentionally covers only the stable selection fields: it is not a
    lifecycle receipt and it never persists outside the emitted evidence.

    ``mode`` is what the spec says to measure, not which arm won a comparison:
    ``grouped`` when a valid evidence plan is present, ``singleton`` when none
    is, and ``refused`` when the spec cannot be executed at all.
    """

    mode: str
    reason: str
    input_sha256: str
    evidence_plan_sha256: str | None

    def as_dict(self) -> dict[str, Any]:
        payload = {
            "schema_version": GROUPING_SELECTION_SCHEMA_VERSION,
            "mode": self.mode,
            "reason": self.reason,
            "input_sha256": self.input_sha256,
            "evidence_plan_sha256": self.evidence_plan_sha256,
        }
        encoded = json.dumps(
            payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        return {**payload, "sha256": hashlib.sha256(encoded).hexdigest()}


@dataclass(frozen=True)
class Result:
    probe_id: str
    verdict: str
    reasons: tuple[str, ...] = ()
    reddened: tuple[str, ...] = ()
    healed: tuple[str, ...] = ()
    baseline: tuple[str, ...] = ()
    ran: str = ""
    baseline_ran: str = ""
    scenario_result: tuple[int, int, tuple[str, ...]] | None = None
    baseline_scenario_result: tuple[int, int, tuple[str, ...]] | None = None
    baseline_steps: tuple[_RunStep, ...] = ()
    mutation_steps: tuple[_RunStep, ...] = ()
    # "measured" or "inherited" once this probe reached a baseline at all —
    # set on every outcome that used one, including a refusal, so a reader
    # of the printed table can always tell where the number came from
    # (`report`). That includes a refusal that lands *after* the baseline is
    # in hand but before (or during) the mutated run — `payload-inert:` and
    # `mutation-failed:` in `measure()` are exactly that shape, and both
    # carry it. Empty only when this probe never reached a baseline at all:
    # a validation/containment refusal, or the baseline run itself failing
    # or not collecting (`baseline-uncollected:`).
    baseline_source: str = ""
    # True once this probe's own restore was independently confirmed
    # byte-for-byte against the snapshot `measure` took before mutating
    # anything. The one signal `_carry_forward` reads to decide whether the
    # *next* probe may inherit this probe's baseline.
    restore_verified: bool = False
    # A named qualification that is not a refusal: today only
    # `temp-root-contained:` on a declared green control, whose empty difference
    # was produced with the effective temporary root inside the probe root. It
    # rides here rather than in `reddened`, which the report contract requires to
    # print as exactly `—` for a green control with nothing beside it.
    caveat: str = ""
    # Ephemeral economics evidence. One action is one invocation of the Probe's
    # complete command; an inherited baseline therefore contributes zero here.
    baseline_actions: int = 0
    mutation_actions: int = 0
    baseline_duration_seconds: float = 0.0
    mutation_duration_seconds: float = 0.0

    @property
    def ok(self) -> bool:
        return self.verdict in {"match", "green-control"}


@dataclass(frozen=True)
class _RunStep:
    argv: tuple[str, ...]
    output: str
    returncode: int | None
    stdout_bytes: bytes | None = None
    stderr_bytes: bytes | None = None
    managed_environment: Mapping[str, str] | None = None


@dataclass(frozen=True)
class Run:
    """One execution of a probe's command.

    `error` is empty when the command completed on its own. When it is not, the
    run produced no usable measurement and the caller turns it into a verdict
    rather than raising — an exception thrown from inside the mutation window is
    exactly what left a target destroyed once already.
    """

    output: str
    error: str = ""
    duration_seconds: float = 0.0
    steps: tuple[_RunStep, ...] = ()

    @property
    def returncode(self) -> int | None:
        return self.steps[-1].returncode if self.steps else None

    @property
    def returncodes(self) -> tuple[int | None, ...]:
        return tuple(step.returncode for step in self.steps)

    @property
    def test_output(self) -> str:
        if not self.steps:
            return self.output
        return "\n".join(
            step.output
            for step in self.steps
            if not _is_swift_step(step) or _swift_action(step.argv) != "build"
        )


@dataclass
class Spec:
    probes: list[Probe] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    evidence_plan: EvidencePlan | None = None
    plan_errors: list[str] = field(default_factory=list)
    grouping_requested: bool = False
    selection: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class BatchEvidence:
    """One ephemeral execution envelope; it is printed and never persisted."""

    spec: Spec
    results: tuple[Result, ...]
    started_monotonic_seconds: float
    ended_monotonic_seconds: float

    @property
    def ok(self) -> bool:
        accepted = (
            {"match", "valid"}
            if self.spec.grouping_requested
            else {"match", "green-control", "valid"}
        )
        return (
            not self.spec.errors
            and not self.spec.plan_errors
            and all(result.verdict in accepted for result in self.results)
        )

    def as_dict(self) -> dict[str, Any]:
        return _batch_evidence_payload(self)


def _ceil_sqrt(value: int) -> int:
    """Return ``ceil(sqrt(value))`` using integer arithmetic only."""
    return 0 if value == 0 else math.isqrt(value - 1) + 1


def _parse_non_empty_names(
    raw: object, *, field_name: str, owner: str, errors: list[str]
) -> tuple[str, ...] | None:
    if not isinstance(raw, list):
        errors.append(f"{owner}: {field_name} must be a list")
        return None
    if any(not isinstance(item, str) for item in raw):
        errors.append(f"{owner}: {field_name} entries must be strings")
        return None
    names = tuple(raw)
    if any(not name.strip() for name in names):
        errors.append(f"{owner}: {field_name} entries must be non-empty strings")
        return None
    if len(set(names)) != len(names):
        errors.append(f"{owner}: {field_name} entries must be unique")
        return None
    return names


def _parse_evidence_plan(
    raw: object, probes: list[Probe], source: str | Path, errors: list[str]
) -> EvidencePlan | None:
    """Validate grouping without consulting the filesystem or executing commands."""
    owner = f"{source}: evidence_plan"
    if not isinstance(raw, dict):
        errors.append(f"{owner} must be an object")
        return None
    raw_count = raw.get("raw_assertion_count")
    if isinstance(raw_count, bool) or not isinstance(raw_count, int) or raw_count < 1:
        errors.append(f"{owner}: raw_assertion_count must be a positive integer")
        return None
    planned_total_raw = raw.get("planned_total_actions")
    if (
        isinstance(planned_total_raw, bool)
        or not isinstance(planned_total_raw, int)
        or planned_total_raw < 1
    ):
        errors.append(f"{owner}: planned_total_actions must be a positive integer")
        planned_total_raw = 0
    selected = _parse_non_empty_names(
        raw.get("selected_assertions"),
        field_name="selected_assertions",
        owner=owner,
        errors=errors,
    )
    raw_groups = raw.get("groups")
    pilot_ids = _parse_non_empty_names(
        raw.get("pilot_group_ids"),
        field_name="pilot_group_ids",
        owner=owner,
        errors=errors,
    )
    if selected is None or pilot_ids is None:
        return None
    sample_size = _ceil_sqrt(raw_count)
    if len(selected) != sample_size:
        errors.append(
            f"{owner}: selected_assertions has {len(selected)} entries; "
            f"S=ceil(sqrt(A)) with raw A={raw_count} requires {sample_size}"
        )
    if not isinstance(raw_groups, list) or not raw_groups:
        errors.append(f"{owner}: groups must be a non-empty list")
        return None

    groups: list[EvidenceGroup] = []
    for index, raw_group in enumerate(raw_groups):
        label = f"{owner}: group {index}"
        if not isinstance(raw_group, dict):
            errors.append(f"{label} must be an object")
            continue
        group_id_raw = raw_group.get("group_id")
        probe_id_raw = raw_group.get("probe_id")
        if not isinstance(group_id_raw, str) or not isinstance(probe_id_raw, str):
            errors.append(f"{label}: group_id and probe_id must be strings")
            continue
        group_id = group_id_raw
        probe_id = probe_id_raw
        if not group_id.strip() or not probe_id.strip():
            errors.append(f"{label} requires non-empty group_id and probe_id")
            continue
        raw_members = raw_group.get("members")
        if not isinstance(raw_members, list) or not raw_members:
            errors.append(f"{group_id}: members must be a non-empty list")
            continue
        members: list[EvidenceMember] = []
        for member_index, raw_member in enumerate(raw_members):
            member_label = f"{group_id}: member {member_index}"
            if not isinstance(raw_member, dict):
                errors.append(f"{member_label} must be an object")
                continue
            assertion_id_raw = raw_member.get("assertion_id")
            if not isinstance(assertion_id_raw, str):
                errors.append(f"{member_label}: assertion_id must be a string")
                continue
            assertion_id = assertion_id_raw
            if not assertion_id.strip():
                errors.append(f"{member_label} requires a non-empty assertion_id")
                continue
            predicted = _parse_non_empty_names(
                raw_member.get("predicted_reddened_tests"),
                field_name="predicted_reddened_tests",
                owner=member_label,
                errors=errors,
            )
            if predicted is None or not predicted:
                if predicted == ():
                    errors.append(
                        f"{member_label}: predicted_reddened_tests must not be empty"
                    )
                continue
            if any(not CANONICAL_TEST_ID.fullmatch(name) for name in predicted):
                errors.append(
                    f"{member_label}: grouped predicted_reddened_tests require "
                    "full unittest IDs (module.Class.test_method)"
                )
                continue
            members.append(EvidenceMember(assertion_id, predicted))
        safety_raw = raw_group.get("pilot_compile_safety", "")
        if not isinstance(safety_raw, str):
            errors.append(f"{group_id}: pilot_compile_safety must be a string")
            safety_raw = ""
        command_group_raw = raw_group.get("command_group_id")
        baseline_source_raw = raw_group.get("planned_baseline_source")
        mutation_actions_raw = raw_group.get("planned_mutation_actions")
        group_total_raw = raw_group.get("planned_total_actions")
        if not isinstance(command_group_raw, str) or not command_group_raw.strip():
            errors.append(f"{group_id}: command_group_id must be a non-empty string")
            command_group_raw = ""
        if baseline_source_raw not in {"measured", "inherited"}:
            errors.append(
                f"{group_id}: planned_baseline_source must be measured or inherited"
            )
            baseline_source_raw = ""
        if (
            isinstance(mutation_actions_raw, bool)
            or not isinstance(mutation_actions_raw, int)
            or mutation_actions_raw != 1
        ):
            errors.append(f"{group_id}: planned_mutation_actions must equal 1")
            mutation_actions_raw = 0
        if (
            isinstance(group_total_raw, bool)
            or not isinstance(group_total_raw, int)
            or group_total_raw < 1
        ):
            errors.append(
                f"{group_id}: planned_total_actions must be a positive integer"
            )
            group_total_raw = 0
        groups.append(
            EvidenceGroup(
                group_id,
                probe_id,
                tuple(members),
                safety_raw,
                command_group_raw,
                baseline_source_raw,
                mutation_actions_raw,
                group_total_raw,
            )
        )

    probe_by_id = {probe.probe_id: probe for probe in probes}
    group_ids = tuple(group.group_id for group in groups)
    group_probe_ids = tuple(group.probe_id for group in groups)
    if len(probe_by_id) != len(probes):
        errors.append(f"{owner}: grouped probes require unique probe_id values")
    if len(set(group_ids)) != len(group_ids):
        errors.append(f"{owner}: group_id values must be unique")
    if len(set(group_probe_ids)) != len(group_probe_ids):
        errors.append(f"{owner}: every Probe must belong to exactly one group")
    if set(group_probe_ids) != set(probe_by_id) or len(groups) != len(probes):
        errors.append(
            f"{owner}: groups and probes must be a one-to-one membership with no gaps"
        )
    if group_probe_ids != tuple(probe.probe_id for probe in probes):
        errors.append(
            f"{owner}: group order must equal Probe execution order so pilots and "
            "fail-stop evidence are unambiguous"
        )
    flattened = tuple(
        member.assertion_id for group in groups for member in group.members
    )
    if flattened != selected:
        errors.append(
            f"{owner}: group members must cover selected_assertions exactly once "
            "and in their recorded order"
        )
    if not 1 <= len(pilot_ids) <= 2:
        errors.append(f"{owner}: pilot_group_ids must name one or two pilots")
    elif group_ids[: len(pilot_ids)] != pilot_ids:
        errors.append(
            f"{owner}: pilot_group_ids must be the first one or two groups in order"
        )
    errors.extend(
        f"{group.group_id}: every pilot requires a non-empty "
        "pilot_compile_safety rationale"
        for group in groups
        if group.group_id in pilot_ids and not group.pilot_compile_safety.strip()
    )
    previous_probe: Probe | None = None
    previous_command_group = ""
    command_groups_seen: set[str] = set()
    computed_total_actions = 0
    for group in groups:
        probe = probe_by_id.get(group.probe_id)
        if probe is None:
            previous_probe = None
            previous_command_group = ""
            continue
        expected_source = (
            "inherited"
            if previous_probe is not None
            and baseline_inheritance_allowed(
                probe.command,
                probe.target_path,
                probe.scenario_identity,
                previous_probe.command,
                previous_probe.target_path,
                previous_probe.scenario_identity,
            )
            else "measured"
        )
        if group.planned_baseline_source != expected_source:
            errors.append(
                f"{group.group_id}: planned_baseline_source must be {expected_source} "
                "for this exact consecutive command+target sequence"
            )
        if expected_source == "inherited":
            if group.command_group_id != previous_command_group:
                errors.append(
                    f"{group.group_id}: an inherited baseline must retain its "
                    "predecessor's command_group_id"
                )
        elif group.command_group_id in command_groups_seen:
            errors.append(
                f"{group.group_id}: a measured baseline starts a new unique "
                "command_group_id"
            )
        command_groups_seen.add(group.command_group_id)
        expected_group_total = 1 + (expected_source == "measured")
        if group.planned_total_actions != expected_group_total:
            errors.append(
                f"{group.group_id}: planned_total_actions must equal its planned "
                "baseline action plus planned_mutation_actions"
            )
        computed_total_actions += expected_group_total
        previous_probe = probe
        previous_command_group = group.command_group_id
    if planned_total_raw != computed_total_actions:
        errors.append(
            f"{owner}: planned_total_actions must equal the pre-run measured "
            "baselines plus mutation actions"
        )
    batch_member_owners: dict[str, set[tuple[str, str]]] = {}
    batch_normalized_identities: dict[str, set[str]] = {}
    for group in groups:
        for member in group.members:
            for name in member.predicted:
                normalized_name = method_name(name)
                batch_member_owners.setdefault(normalized_name, set()).add(
                    (group.group_id, member.assertion_id)
                )
                batch_normalized_identities.setdefault(normalized_name, set()).add(name)
    if any(len(owners) > 1 for owners in batch_member_owners.values()):
        errors.append(
            f"{owner}: member predicted red sets must be batch-wide disjoint after "
            "normalization; one observed test cannot discriminate two selected "
            "assertions or groups"
        )
    if any(len(names) > 1 for names in batch_normalized_identities.values()):
        errors.append(
            f"{owner}: distinct predicted identities across evidence_plan must not "
            "collapse to the same normalized test name"
        )
    for group in groups:
        probe = probe_by_id.get(group.probe_id)
        if probe is None:
            continue
        member_names = {name for member in group.members for name in member.predicted}
        probe_names = set(probe.predicted)
        probe_normalized: dict[str, set[str]] = {}
        for name in probe_names:
            probe_normalized.setdefault(method_name(name), set()).add(name)
        if any(len(names) > 1 for names in probe_normalized.values()):
            errors.append(
                f"{group.group_id}: distinct Probe predicted identities must not "
                "collapse to the same normalized test name"
            )
        if not probe_names or probe.green_control:
            errors.append(
                f"{group.group_id}: grouped evidence requires a non-neutral Probe "
                "with a predicted red set"
            )
        if member_names != probe_names:
            errors.append(
                f"{group.group_id}: the direct union of member predicted red sets "
                "must exactly equal its Probe predicted_reddened_tests identities"
            )
    if errors:
        return None
    return EvidencePlan(
        raw_assertion_count=raw_count,
        sample_size=sample_size,
        selected_assertions=selected,
        groups=tuple(groups),
        pilot_group_ids=pilot_ids,
        planned_total_actions=planned_total_raw,
    )


def _canonical_json_sha256(value: object) -> str | None:
    """Digest one JSON value exactly as the route-selection echo does."""
    try:
        encoded = json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError):
        return None
    return hashlib.sha256(encoded).hexdigest()


def _selection_from_spec(spec: Spec, data: bytes) -> dict[str, Any]:
    """Build the one pure selection echo from an already-parsed spec."""
    input_sha256 = hashlib.sha256(data).hexdigest()
    evidence_plan_sha256: str | None = None
    try:
        raw = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        raw = None
    if isinstance(raw, dict) and "evidence_plan" in raw:
        evidence_plan_sha256 = _canonical_json_sha256(raw["evidence_plan"])

    if spec.plan_errors:
        selection = GroupingSelection(
            mode="refused",
            reason="evidence-plan-invalid-before-allocation",
            input_sha256=input_sha256,
            evidence_plan_sha256=evidence_plan_sha256,
        )
    elif spec.errors:
        selection = GroupingSelection(
            mode="refused",
            reason="invalid-or-unknown-evidence-plan-or-probe",
            input_sha256=input_sha256,
            evidence_plan_sha256=evidence_plan_sha256,
        )
    elif spec.grouping_requested:
        selection = GroupingSelection(
            mode="grouped",
            reason="valid-attributable-evidence-plan",
            input_sha256=input_sha256,
            evidence_plan_sha256=evidence_plan_sha256,
        )
    else:
        selection = GroupingSelection(
            mode="singleton",
            reason="evidence-plan-omitted",
            input_sha256=input_sha256,
            evidence_plan_sha256=evidence_plan_sha256,
        )
    return selection.as_dict()


def parse_spec_bytes(data: bytes, source: str | Path) -> Spec:
    """Purely parse and validate one spec payload without filesystem access."""
    spec = Spec()
    try:
        raw = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError) as error:
        spec.errors.append(f"{source}: unreadable probe spec ({error})")
        spec.selection = _selection_from_spec(spec, data)
        return spec
    if not isinstance(raw, dict) or not isinstance(raw.get("probes"), list):
        spec.errors.append(f"{source}: spec must be an object with a `probes` list")
        spec.selection = _selection_from_spec(spec, data)
        return spec
    if RETIRED_GROUPING_ROUTE_KEY in raw:
        # Rejected by name rather than aliased to the surviving behaviour: a
        # spec that still asks for an arm was written against a world with two
        # of them, and silently running the other one hides that from its author.
        spec.errors.append(
            f"{source}: {RETIRED_GROUPING_ROUTE_KEY} is retired; a top-level "
            f"evidence_plan selects grouped execution and "
            f"{raw[RETIRED_GROUPING_ROUTE_KEY]!r} names no route"
        )
    grouped_requested = "evidence_plan" in raw
    grouped_plan_errors: list[str] = []
    for index, item in enumerate(raw["probes"]):
        if not isinstance(item, dict):
            spec.errors.append(f"{source}: probe {index} is not an object")
            continue
        missing = [
            name
            for name in REQUIRED_FIELDS
            if item.get(name) is None
            or (name in NON_EMPTY_FIELDS and not str(item[name]).strip())
        ]
        if missing:
            named = item.get("probe_id", f"probe {index}")
            spec.errors.append(
                f"{named}: malformed spec; missing {', '.join(missing)}. A probe "
                "needs a target, a byte-exact payload, a command, and a predicted "
                "reddened set"
            )
            continue
        predicted = item["predicted_reddened_tests"]
        if not isinstance(predicted, list):
            spec.errors.append(
                f"{item['probe_id']}: malformed spec; predicted_reddened_tests must "
                "be a list of test names"
            )
            continue
        if any(not isinstance(name, str) for name in predicted):
            spec.errors.append(
                f"{item['probe_id']}: malformed spec; predicted_reddened_tests "
                "entries must be strings"
            )
            continue
        has_scenario_identity = "scenario_identity" in item
        has_scenario_count = "scenario_count" in item
        scenario_identity = item.get("scenario_identity")
        scenario_count = item.get("scenario_count")
        if has_scenario_identity != has_scenario_count:
            spec.errors.append(
                f"{item['probe_id']}: malformed spec; both scenario_identity and "
                "scenario_count must be declared together"
            )
            continue
        if has_scenario_identity and (
            not isinstance(scenario_identity, str) or not scenario_identity.strip()
        ):
            spec.errors.append(
                f"{item['probe_id']}: malformed spec; scenario_identity must be "
                "a non-empty string"
            )
            continue
        if has_scenario_count and (
            not isinstance(scenario_count, int)
            or isinstance(scenario_count, bool)
            or scenario_count < 1
        ):
            spec.errors.append(
                f"{item['probe_id']}: malformed spec; scenario_count must be a "
                "positive integer"
            )
            continue
        if has_scenario_identity:
            scenario_probe = Probe(
                probe_id=str(item["probe_id"]),
                target_path=str(item["target_path"]),
                payload_old=str(item["payload_old"]),
                payload_new=str(item["payload_new"]),
                command=str(item["command"]),
                predicted=tuple(str(name) for name in predicted),
                scenario_identity=scenario_identity,
                scenario_count=scenario_count,
            )
            scenario_refusal, _ = scenario_command_argv(scenario_probe)
            if scenario_refusal:
                spec.errors.append(
                    f"{item['probe_id']}: malformed scenario command; "
                    f"{scenario_refusal}"
                )
                continue
        if grouped_requested:
            string_fields = (
                "probe_id",
                "target_path",
                "payload_old",
                "payload_new",
                "command",
            )
            if any(not isinstance(item[name], str) for name in string_fields):
                grouped_plan_errors.append(
                    f"probe {index}: grouped Probe identity, target, payload, and "
                    "command fields must be strings"
                )
            if any(not CANONICAL_TEST_ID.fullmatch(name) for name in predicted):
                grouped_plan_errors.append(
                    f"{item['probe_id']}: grouped predicted_reddened_tests require "
                    "full unittest IDs (module.Class.test_method)"
                )
        spec.probes.append(
            Probe(
                probe_id=str(item["probe_id"]),
                target_path=str(item["target_path"]),
                payload_old=str(item["payload_old"]),
                payload_new=str(item["payload_new"]),
                command=str(item["command"]),
                predicted=tuple(str(name) for name in predicted),
                card=str(item.get("card", "")),
                green_control=str(item.get("green_control", "")),
                canonical_predictions=any(
                    _runner_name(argv[0]) in SWIFT_COMMAND_NAMES
                    for argv in (
                        command_argv(str(item["command"]))[1]
                        or command_argv(str(item["command"]), managed=True)[1]
                    )
                ),
                scenario_identity=scenario_identity,
                scenario_count=scenario_count,
            )
        )
    if grouped_requested and not spec.errors:
        plan_errors = list(grouped_plan_errors)
        if not plan_errors:
            spec.evidence_plan = _parse_evidence_plan(
                raw.get("evidence_plan"), spec.probes, source, plan_errors
            )
        if spec.evidence_plan is not None:
            spec.probes = [
                replace(probe, canonical_predictions=True) for probe in spec.probes
            ]
            spec.grouping_requested = True
        else:
            # An invalid static plan is refused before any checkout exists.  It
            # used to select an ordinary singleton batch instead, which was the
            # one automatic fallback in this runner: the author asked for grouped
            # evidence, wrote the plan wrong, and got a different measurement
            # back under a verdict vocabulary that could not say so.
            spec.plan_errors.extend(plan_errors)
    spec.selection = _selection_from_spec(spec, data)
    return spec


def read_grouping_selection(data: bytes, source: str | Path) -> dict[str, Any]:
    """Read what the spec asks to measure, without a checkout or a command.

    This is deliberately exported for ``scratch_workspace``.  It is the one
    source of the pre-allocation reading and the child emits the exact same JSON
    object, including the digest, after its pinned source has been materialised.
    """
    return parse_spec_bytes(data, source).selection


def spec_requirements(
    data: bytes, source: str | Path
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return pure schema errors and target paths needed to build a virtual tree."""
    spec = parse_spec_bytes(data, source)
    if not spec.errors and not spec.probes:
        return (f"{source}: no probes specified",), ()
    return tuple(spec.errors), tuple(probe.target_path for probe in spec.probes)


def load_spec(path: Path) -> Spec:
    """Read the spec, reporting one error per unusable probe rather than raising."""
    try:
        data = path.read_bytes()
    except OSError as error:
        spec = Spec()
        spec.errors.append(f"{path}: unreadable probe spec ({error})")
        spec.selection = _selection_from_spec(spec, b"")
        return spec
    return parse_spec_bytes(data, path)


def method_name(test: str) -> str:
    """The legacy comparison name of a test id, however the id was written.

    `unittest` prints `FAIL: test_x (module.Class.test_x)` and a ledger may
    record either form. PHPUnit separates class and method at the first `::`; keep
    its data-set key attached to the method because the key may contain dots or
    another `::`, and ignore PHPUnit's displayed argument export. Other dotted IDs
    keep their last segment.
    """
    identity, dataset_separator, dataset = test.strip().partition(" with data set ")
    if "::" in identity:
        method = identity.split("::", 1)[1]
    else:
        method = identity.rsplit(".", 1)[-1]
    if dataset_separator:
        key = re.match(
            r"""(#\d+|"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')""",
            dataset,
        )
        if key:
            dataset = key.group(1)
    return f"{method}{dataset_separator}{dataset}".strip()


def _python_test_names(text: str) -> set[str]:
    """Every `test_*` method one Python source declares."""
    return {
        match.group(1)
        for line in text.splitlines()
        if (match := TEST_DEFINITION.match(line))
    }


def _swift_test_names(text: str) -> set[str]:
    """Every XCTest-style `func testName()` declaration in a test source."""
    return {match.group(1) for match in SWIFT_TEST_DEFINITION.finditer(text)}


def _unescape_js_title(raw: str) -> str:
    """One `node:test` title as the runner will print it, from its source form."""
    if "\\" not in raw:
        return raw
    out: list[str] = []
    index = 0
    while index < len(raw):
        char = raw[index]
        if char == "\\" and index + 1 < len(raw):
            following = raw[index + 1]
            out.append(JS_SIMPLE_ESCAPES.get(following, following))
            index += 2
            continue
        out.append(char)
        index += 1
    return "".join(out)


def _node_test_names(text: str) -> set[str]:
    """Every statically knowable `node:test` title one JavaScript source declares."""
    names: set[str] = set()
    for pattern in (NODE_TEST_DEFINITION, NODE_SUBTEST_DEFINITION):
        for match in pattern.finditer(text):
            raw = match.group("title")
            # An interpolated template literal has no title until the suite runs, and
            # running it is the one cost this enumeration exists to avoid.
            if match.group("quote") == "`" and "${" in raw:
                continue
            names.add(_unescape_js_title(raw))
    return names


def is_node_test_path(relative: Path) -> bool:
    """Whether `node --test` would collect this source-relative path.

    The patterns are the runner's own documented defaults, not a list of this
    repository's directories: a hard-coded location would enumerate nothing in
    the next project, which is the failure the card names.
    """
    if relative.suffix not in NODE_TEST_SUFFIXES:
        return False
    parents = relative.parts[:-1]
    if any(part in UNWALKED_DIRECTORIES or part.startswith(".") for part in parents):
        return False
    if "test" in parents:
        return True
    stem = relative.name[: -len(relative.suffix)]
    return (
        stem == "test"
        or stem.startswith("test-")
        or stem.endswith((".test", "-test", "_test"))
    )


def is_swift_test_path(relative: Path) -> bool:
    """Whether this is a Swift Package Manager or XCTest test source."""
    if relative.suffix != SWIFT_TEST_SUFFIX:
        return False
    parents = relative.parts[:-1]
    if any(part in UNWALKED_DIRECTORIES or part.startswith(".") for part in parents):
        return False
    if any(part.casefold() in {"uitests", "ui tests"} for part in parents):
        return False
    if "uitests" in relative.stem.casefold():
        return False
    return "Tests" in parents or relative.name.endswith("Tests.swift")


def is_python_test_path(relative: Path) -> bool:
    """Whether this path matches `tests/**/*.py` or unittest's `test*.py` pattern."""
    if relative.suffix != ".py" or not relative.parts:
        return False
    parents = relative.parts[:-1]
    if any(part in UNWALKED_DIRECTORIES or part.startswith(".") for part in parents):
        return False
    return relative.parts[0] == "tests" or relative.name.startswith("test")


def _test_files(root: Path, path_predicate: Callable[[Path], bool]) -> list[Path]:
    """Collect matching sources through the inventory's pruned tree walk."""
    found: list[Path] = []
    for current, directories, files in os.walk(root):
        directories[:] = sorted(
            name
            for name in directories
            if name not in UNWALKED_DIRECTORIES and not name.startswith(".")
        )
        base = Path(current)
        for name in sorted(files):
            candidate = base / name
            if path_predicate(candidate.relative_to(root)):
                found.append(candidate)
    return found


def _inventory(
    root: Path, predicate: Callable[[Path], bool], extract: Callable[[str], set[str]]
) -> set[str]:
    names: set[str] = set()
    for path in _test_files(root, predicate):
        try:
            names.update(extract(path.read_text(encoding="utf-8")))
        except (OSError, UnicodeDecodeError):
            continue
    return names


def python_test_inventory(root: Path) -> set[str]:
    return _inventory(root, is_python_test_path, _python_test_names)


def node_test_inventory(root: Path) -> set[str]:
    return _inventory(root, is_node_test_path, _node_test_names)


def swift_test_inventory(root: Path) -> set[str]:
    return _inventory(root, is_swift_test_path, _swift_test_names)


def test_inventory(root: Path) -> set[str]:
    """The prediction check is disabled only if all supported source inventories are empty."""
    return (
        python_test_inventory(root)
        | node_test_inventory(root)
        | swift_test_inventory(root)
    )


def _node_tap_terminal_summary(
    lines: list[str],
) -> tuple[int | None, dict[str, int], str]:
    """Read the one complete top-level terminal summary in a TAP document."""
    summaries: list[tuple[int, dict[str, int]]] = []
    for index, line in enumerate(lines):
        plan_match = re.fullmatch(r"1\.\.(\d+)", line)
        if plan_match is None or index + len(NODE_TAP_SUMMARY_KEYS) + 1 >= len(lines):
            continue
        values: dict[str, int] = {}
        for offset, key in enumerate(NODE_TAP_SUMMARY_KEYS, start=1):
            value = re.fullmatch(rf"# {key} (\d+)", lines[index + offset])
            if value is None:
                break
            values[key] = int(value.group(1))
        if len(values) != len(NODE_TAP_SUMMARY_KEYS):
            continue
        duration = lines[index + len(NODE_TAP_SUMMARY_KEYS) + 1]
        if NODE_TAP_DURATION.fullmatch(duration) is None:
            continue
        summaries.append((int(plan_match.group(1)), values))
    if not summaries:
        return None, {}, "missing a complete terminal summary"
    if len(summaries) != 1:
        return None, {}, "carried more than one terminal summary"
    plan_count, values = summaries[0]
    return plan_count, values, ""


def _node_tap_title_and_directive(tail: str) -> tuple[str, str | None]:
    directive = NODE_TAP_DIRECTIVE.search(tail)
    if directive is None:
        return _unescape_js_title(tail), None
    return _unescape_js_title(tail[: directive.start()]), directive.group("value")


def _node_tap_records(
    lines: list[str],
) -> tuple[list[_NodeTapRecord], str]:
    """Parse Node's TAP result blocks without treating diagnostics as results."""
    records: list[_NodeTapRecord] = []
    for index, line in enumerate(lines):
        outcome = NODE_TAP_OUTCOME.fullmatch(line)
        if outcome is None:
            continue
        indent = len(outcome.group("indent"))
        if indent % 4:
            return [], f"result line {index + 1} has unsupported indentation"
        field_indent = " " * (indent + 2)
        if index + 1 >= len(lines) or lines[index + 1] != field_indent + "---":
            return [], f"result line {index + 1} has no metadata block"
        close = next(
            (
                cursor
                for cursor in range(index + 2, len(lines))
                if lines[cursor] == field_indent + "..."
            ),
            None,
        )
        if close is None:
            return [], f"result line {index + 1} has an unterminated metadata block"
        metadata = lines[index + 2 : close]
        type_prefix = field_indent + "type: "
        types = [
            item[len(type_prefix) :]
            for item in metadata
            if item.startswith(type_prefix)
        ]
        if len(types) != 1 or re.fullmatch(r"'(?:test|suite)'", types[0]) is None:
            return [], f"result line {index + 1} has no unique test/suite type"
        failure_prefix = field_indent + "failureType: "
        failure_types = [
            item[len(failure_prefix) :]
            for item in metadata
            if item.startswith(failure_prefix)
        ]
        if (
            len(failure_types) > 1
            or failure_types
            and re.fullmatch(r"'[^']+'", failure_types[0]) is None
        ):
            return [], f"result line {index + 1} has malformed failure metadata"
        title, directive = _node_tap_title_and_directive(outcome.group("tail"))
        records.append(
            _NodeTapRecord(
                indent=indent,
                status=outcome.group("status"),
                number=int(outcome.group("number")),
                title=title,
                directive=directive,
                kind=types[0][1:-1],
                failure_type=(failure_types[0][1:-1] if failure_types else None),
                file_exit=any(
                    item.startswith(field_indent + "exitCode: ") for item in metadata
                ),
            )
        )
    subtests = Counter(
        (len(match.group("indent")), _unescape_js_title(match.group("title")))
        for line in lines
        if (match := NODE_TAP_SUBTEST.fullmatch(line)) is not None
    )
    outcomes = Counter((record.indent, record.title) for record in records)
    if subtests != outcomes:
        return [], "subtest declarations and result records do not agree"
    return records, ""


def _node_tap_parent(records: list[_NodeTapRecord], index: int) -> int | None:
    child_indent = records[index].indent
    return next(
        (
            candidate
            for candidate in range(index + 1, len(records))
            if records[candidate].indent < child_indent
        ),
        None,
    )


def _node_tap_failed_test(record: _NodeTapRecord) -> bool:
    return (
        record.kind == "test"
        and record.status == "not ok"
        and record.directive is None
        and not (record.failure_type or "").casefold().startswith("cancelled")
    )


def _node_tap_document(lines: list[str]) -> _NodeTapReading:
    plan, summary, error = _node_tap_terminal_summary(lines)
    if error:
        return _NodeTapReading(True, error=error)
    records, error = _node_tap_records(lines)
    if error:
        return _NodeTapReading(True, error=error)
    assert plan is not None
    top_level = [record for record in records if record.indent == 0]
    if len(top_level) != plan or [record.number for record in top_level] != list(
        range(1, plan + 1)
    ):
        return _NodeTapReading(True, error="top-level plan and results do not agree")

    for index, record in enumerate(records):
        if record.indent == 0:
            continue
        parent = _node_tap_parent(records, index)
        if parent is None or records[parent].indent != record.indent - 4:
            return _NodeTapReading(
                True, error=f"nested result {record.title!r} has no stable parent"
            )
        if _node_tap_failed_test(record) and records[parent].status != "not ok":
            return _NodeTapReading(
                True,
                error=f"failed nested result {record.title!r} has a passing parent",
            )

    tests = [record for record in records if record.kind == "test"]
    suites = [record for record in records if record.kind == "suite"]
    duplicate_titles = sorted(
        title
        for title, count in Counter(record.title for record in tests).items()
        if count > 1
    )
    if duplicate_titles:
        return _NodeTapReading(
            True,
            error="duplicate Node test titles are ambiguous: "
            + ", ".join(repr(title) for title in duplicate_titles),
        )
    if any(record.file_exit for record in records):
        return _NodeTapReading(
            True, error="a test file exited before its declared tests completed"
        )
    independent_suite_failures = [
        record.title
        for record in suites
        if record.status == "not ok"
        and record.directive is None
        and record.failure_type != "subtestsFailed"
    ]
    if independent_suite_failures:
        return _NodeTapReading(
            True,
            error="suite wrapper failed independently of a test result: "
            + ", ".join(repr(title) for title in independent_suite_failures),
        )

    observed = {
        "tests": len(tests),
        "suites": len(suites),
        "pass": sum(
            record.status == "ok" and record.directive is None for record in tests
        ),
        "fail": sum(_node_tap_failed_test(record) for record in tests),
        "cancelled": sum(
            (record.failure_type or "").casefold().startswith("cancelled")
            for record in tests
        ),
        "skipped": sum(record.directive == "SKIP" for record in tests),
        "todo": sum(record.directive == "TODO" for record in tests),
    }
    if observed != summary:
        differences = ", ".join(
            f"{key}={summary[key]} (records {observed[key]})"
            for key in NODE_TAP_SUMMARY_KEYS
            if summary[key] != observed[key]
        )
        return _NodeTapReading(
            True, error=f"terminal summary disagrees with result records: {differences}"
        )
    if summary["cancelled"]:
        return _NodeTapReading(
            True,
            error=f"the runner cancelled {summary['cancelled']} tests before completion",
        )

    failures = {record.title for record in records if _node_tap_failed_test(record)}
    return _NodeTapReading(
        True,
        count=summary["tests"],
        failures=frozenset(failures),
        titles=tuple(record.title for record in tests),
    )


def _node_tap_reading(output: str) -> _NodeTapReading:
    """Read one or more complete Node TAP documents in concatenated output."""
    lines = output.splitlines()
    starts = [index for index, line in enumerate(lines) if line == NODE_TAP_HEADER]
    if not starts:
        return _NodeTapReading(False)
    readings: list[_NodeTapReading] = []
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(lines)
        reading = _node_tap_document(lines[start:end])
        if reading.error:
            return _NodeTapReading(
                True, error=f"document {position + 1}: {reading.error}"
            )
        readings.append(reading)
    titles = tuple(title for reading in readings for title in reading.titles)
    duplicates = sorted(title for title, count in Counter(titles).items() if count > 1)
    if duplicates:
        return _NodeTapReading(
            True,
            error="chained documents repeat ambiguous Node test titles: "
            + ", ".join(repr(title) for title in duplicates),
        )
    return _NodeTapReading(
        True,
        count=sum(reading.count or 0 for reading in readings),
        failures=frozenset(
            failure for reading in readings for failure in reading.failures
        ),
        titles=titles,
    )


def _swift_test_reading(output: str) -> _SwiftTestReading:
    """Read terminal XCTest records, refusing unsupported terminal case shapes."""
    identities: set[str] = set()
    failures: set[str] = set()
    for line in output.splitlines():
        if not SWIFT_TERMINAL_CASE.fullmatch(line):
            continue
        match = SWIFT_TEST_CASE.fullmatch(line)
        if match is None:
            return _SwiftTestReading(
                True, error="terminal XCTest case line has an unsupported shape"
            )
        if SWIFT_UI_TEST_NAME.search(match.group("type")):
            return _SwiftTestReading(
                True,
                error="Xcode UI test orchestration is outside the supported shape",
                unsupported_ui_case=line,
            )
        identity = f"{match.group('type')}.{match.group('test')}"
        if identity in identities:
            return _SwiftTestReading(True, error="duplicate XCTest case identity")
        identities.add(identity)
        if match.group("status") == "failed":
            failures.add(identity)
    return _SwiftTestReading(
        bool(identities), frozenset(identities), frozenset(failures)
    )


def failing_test_identities(output: str) -> set[str]:
    """The fullest unambiguous IDs a supported runner reported."""
    found: set[str] = set()
    for line in output.splitlines():
        match = FAILING_TEST.match(line.strip())
        if match:
            found.add((match.group(2) or match.group(1)).strip())
    found.update(match.group(1).strip() for match in PHPUNIT_FAILURE.finditer(output))
    node = _node_tap_reading(output)
    if not node.error:
        found.update(node.failures)
    swift = _swift_test_reading(output)
    if not swift.error:
        found.update(swift.failures)
    return found


def failing_tests(output: str) -> set[str]:
    """Legacy bare method names reported as FAIL or ERROR in ``output``."""
    return {method_name(name) for name in failing_test_identities(output)}


def _resolves(name: str, inventory: set[str]) -> bool:
    """Whether one predicted identity names something the inventory declares.

    The complete string is compared *first* and the bare method name only after.
    A Python identity may legitimately be recorded as `module.Class.test_x`,
    which is why `method_name` exists at all — but a `node:test` title is free
    prose, and 20 of this repository's 364 carry a `.`: `method_name` truncates
    `proto-tools.js applies a URL-overridden switch …` to `js applies a
    URL-overridden switch …` and refuses a test the repository really declares.
    Asking for the whole name first costs the Python arm nothing, because a
    dotted Python identity still falls through to the same comparison it always
    made.
    """
    return name in inventory or method_name(name) in inventory


def _probe_failures(probe: Probe, output: str) -> set[str]:
    """Use canonical IDs for grouped opt-in and historical names for legacy specs."""
    if probe.canonical_predictions:
        return failing_test_identities(output)
    return failing_tests(output)


def _phpunit_summary_count(output: str) -> int | None:
    counts = [
        *(int(count) for count in PHPUNIT_OK_SUMMARY.findall(output)),
        *(int(count) for count in PHPUNIT_TESTS_SUMMARY.findall(output)),
    ]
    if not counts or len(set(counts)) > 1:
        return None
    return counts[0]


def _reported_test_count_text(output: str) -> int | None:
    counts = [int(count) for count in RAN_TESTS.findall(output)]
    node = _node_tap_reading(output)
    if node.error:
        return None
    if node.recognized:
        assert node.count is not None
        counts.append(node.count)
    swift = _swift_test_reading(output)
    if swift.error:
        return None
    if swift.recognized:
        counts.append(len(swift.identities))
    has_phpunit = bool(
        PHPUNIT_OK_SUMMARY.search(output) or PHPUNIT_TESTS_SUMMARY.search(output)
    )
    phpunit = _phpunit_summary_count(output)
    if has_phpunit:
        if phpunit is None or counts:
            return None
        return phpunit
    if not counts:
        return None
    return sum(counts)


def _is_swift_step(step: _RunStep) -> bool:
    return bool(step.argv) and _runner_name(step.argv[0]) in SWIFT_COMMAND_NAMES


def _swift_steps(steps: tuple[_RunStep, ...]) -> tuple[_SwiftTestReading, ...]:
    return tuple(
        _swift_test_reading(step.output)
        for step in steps
        if _is_swift_step(step) and _swift_action(step.argv) != "build"
    )


def reported_test_count(output: str | Run) -> int | None:
    """How many tests the run reported executing, or `None` if it never said.

    `None` is not zero, and the distinction is the whole of `IV-04`: zero is a
    run that reached the loader and selected nothing, while `None` is output
    that says nothing about a suite at all. A command may report more than once
    — two chained `unittest` invocations do — so the counts are summed rather
    than read off the first line, and `ran_count` reads the same number this
    function does, because "how many tests ran" must have one answer.
    """
    if isinstance(output, Run):
        total = 0
        remaining = []
        for step in output.steps:
            if _is_swift_step(step):
                if _swift_action(step.argv) == "build":
                    continue
                count = len(_swift_test_reading(step.output).identities) or None
            elif _is_phpunit_argv(step.argv):
                count = _phpunit_summary_count(step.output)
            else:
                remaining.append(step.output)
                continue
            if not count:
                return count
            total += count
        if total or any(_is_swift_step(step) for step in output.steps):
            return total + (_reported_test_count_text("".join(remaining)) or 0)
    return _reported_test_count_text(
        output.output if isinstance(output, Run) else output
    )


def uncollected_reason(output: str | Run) -> str:
    """Require positive evidence of collection before comparing failure sets.

    For unittest, refuse missing completion, zero cases or loader stand-ins for
    every case. A partial import failure still measures the other cases (IV-10).
    Node TAP and XCTest require case records, not just aggregate summaries.
    """
    output_text = output.test_output if isinstance(output, Run) else output
    node = _node_tap_reading(output_text)
    if node.error:
        return f"the Node TAP output is incomplete or inconsistent: {node.error}"
    readings = (
        _swift_steps(output.steps)
        if isinstance(output, Run) and output.steps
        else (_swift_test_reading(output_text),)
    )
    for swift in readings:
        if swift.error:
            return f"the XCTest output is unsupported: {swift.error}"
    ran = reported_test_count(output)
    if ran is None:
        return (
            "the command printed no `Ran N tests` line, so nothing in its output "
            "reports that a suite ran at all — an absent interpreter, a shell "
            "error, a killed process and a non-`unittest` runner all reach here"
        )
    if ran == 0:
        return "the command selected no tests at all"
    collapsed = len(COLLECTION_FAILURE.findall(output_text))
    if collapsed >= ran:
        return (
            f"the suite failed to import rather than running — all {ran} of the "
            "tests it reported were the loader's stand-in for a module that raised"
        )
    return ""


def ran_count(output: str | Run) -> str:
    count = reported_test_count(output)
    return "?" if count is None else str(count)


def temp_root_containment(root: Path) -> str:
    """The `temp-root-contained:` sentence, or empty when the temp root is outside.

    Read from the environment this process will hand the probe command, in the
    same order Python itself reads it: `TMPDIR`, then `TMP`/`TEMP`, then
    `tempfile.gettempdir()`. This function establishes only whether that root
    resolves inside the probe root; the caller separately observes whether any
    test reddened. It cannot tell whether an empty result means the subject
    needed temporary storage outside a Git work tree or the predicted failure
    did not occur. A probe with the former requirement may request
    `run-probes --capability external-temporary-storage`.

    Both sides are resolved before they are compared, for the same reason
    `containment_refusal` resolves them: a temporary root that is a symlink into
    the worktree is inside it, whatever the path reads like. A path that cannot
    be resolved names nothing, so nothing is claimed about it.
    """
    raw = os.environ.get("TMPDIR") or os.environ.get("TMP") or os.environ.get("TEMP")
    candidate = Path(raw) if raw else Path(tempfile.gettempdir())
    try:
        temp_root = candidate.resolve()
        probe_root = root.resolve()
    except OSError:
        return ""
    if temp_root != probe_root and probe_root not in temp_root.parents:
        return ""
    return (
        "temp-root-contained: no test reddened while the effective temporary root "
        f"{os.fspath(temp_root)} resolves inside the probe root "
        f"{os.fspath(probe_root)}, so this empty difference cannot be told from a "
        "suppressed one; possible causes: a subject that must live outside a Git "
        "work tree (run-probes --capability external-temporary-storage), or a "
        "predicted failure that did not occur"
    )


def containment_refusal(target: Path, root: Path) -> str:
    """Empty when `target` resolves under `root`, the refusal reason otherwise.

    Both sides are resolved before they are compared, because the question is
    what the filesystem will do with this path, not what it reads like:
    `root / "../outside/victim.txt"` and `root / "/etc/passwd"` are both outside
    a root they textually contain, and so is any path whose leaf *or parent
    directory* is a symlink pointing out. Resolving the root as well is what
    keeps the legitimate cases — a relative `--root`, and a root reached through
    a symlink, which every temporary directory on macOS is — from reading as
    escapes.

    A path that cannot be resolved at all is refused rather than admitted: the
    runner is about to write to it, and an unanswerable containment question is
    not a yes.
    """
    try:
        resolved_root = root.resolve()
        resolved = target.resolve()
    except OSError as error:
        return (
            f"target-outside-root: {target} could not be resolved against {root} "
            f"({error}), so containment cannot be established"
        )
    if resolved.is_relative_to(resolved_root):
        return ""
    return (
        f"target-outside-root: {target} resolves to {resolved}, outside the root "
        f"{resolved_root}; a probe may only mutate a file under the root it was "
        "given"
    )


def _runner_name(word: str) -> str:
    """The allowlist key of a command word: its basename, without a version."""
    name = Path(word).name
    return _VERSION_SUFFIX.sub("", name) or name


def _lex_command(command: str) -> tuple[str, tuple[tuple[str, ...], ...]]:
    lexer = shlex.shlex(command, posix=True, punctuation_chars=COMMAND_PUNCTUATION)
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError as error:
        return (
            f"command-refused: {command!r} cannot be read as an argument list "
            f"({error}); the runner starts a command without a shell",
            (),
        )
    segments: list[list[str]] = [[]]
    for token in tokens:
        if token == COMMAND_SEPARATOR:
            segments.append([])
            continue
        if _SHELL_OPERATOR.match(token):
            return (
                f"command-refused: {command!r} carries the shell operator {token!r}; "
                f"only {COMMAND_SEPARATOR!r} is sequenced",
                (),
            )
        segments[-1].append(token)
    if any(not segment for segment in segments):
        return (
            f"command-refused: {command!r} has an empty command; every "
            f"{COMMAND_SEPARATOR!r} segment must name a program to run",
            (),
        )
    return "", tuple(tuple(segment) for segment in segments)


def _checkout_relative_script_path(value: str) -> bool:
    path = Path(value)
    return (
        bool(value)
        and not path.is_absolute()
        and not any(part in {"..", ".git"} for part in path.parts)
    )


def _phpunit_script_index(argv: tuple[str, ...]) -> int | None:
    if not argv:
        return None
    if (
        Path(argv[0]).name == "phpunit"
        and "/" in argv[0]
        and _checkout_relative_script_path(argv[0])
    ):
        return 0
    if _runner_name(argv[0]) != "php":
        return None
    index = 1
    while index < len(argv) and argv[index] == "-d":
        if index + 1 >= len(argv) or not PHP_INI_SETTING.fullmatch(argv[index + 1]):
            return None
        index += 2
    if (
        index < len(argv)
        and Path(argv[index]).name == "phpunit"
        and "/" in argv[index]
        and _checkout_relative_script_path(argv[index])
    ):
        return index
    return None


def _is_phpunit_argv(argv: tuple[str, ...]) -> bool:
    return _phpunit_script_index(argv) is not None


def _checkout_script_refusal(argv: tuple[str, ...], root: Path, index: int) -> str:
    """Prove a runner-owned script path is a regular file inside the checkout."""
    raw = Path(argv[index])
    candidate = root / raw
    current = root
    try:
        for part in raw.parts:
            current /= part
            info = current.lstat()
            if stat.S_ISLNK(info.st_mode):
                return (
                    f"command-refused: script path is symlinked inside checkout: {raw}"
                )
        resolved_root = root.resolve()
        resolved = candidate.resolve(strict=True)
    except OSError as error:
        return (
            f"command-refused: script path is not readable in checkout: {raw} ({error})"
        )
    if not resolved.is_relative_to(resolved_root) or not resolved.is_file():
        return f"command-refused: script path is not a regular checkout file: {raw}"
    return ""


def _runtime_command_refusal(argv: tuple[str, ...], root: Path, probe: Probe) -> str:
    if probe.scenario_identity is not None:
        refusal, scenario_segments = scenario_command_argv(probe)
        if refusal:
            return refusal
        scenario_argv = scenario_segments[0]
        if scenario_argv[0] == "bash" or _runner_name(scenario_argv[0]) == "php":
            index = 1
            while index < len(scenario_argv) and scenario_argv[index] == "-d":
                index += 2
            return _checkout_script_refusal(scenario_argv, root, index)
        refusal = _checkout_script_refusal(scenario_argv, root, 0)
        if refusal:
            return refusal
        if not os.access(root / scenario_argv[0], os.X_OK):
            return (
                f"command-refused: declared program is not executable in checkout: "
                f"{scenario_argv[0]}"
            )
        return ""
    if _is_phpunit_argv(argv):
        phpunit_index = _phpunit_script_index(argv)
        assert phpunit_index is not None
        refusal = _checkout_script_refusal(argv, root, phpunit_index)
        if refusal:
            return refusal
        if phpunit_index == 0 and not os.access(root / argv[0], os.X_OK):
            return f"command-refused: PHPUnit program is not executable: {argv[0]}"
    return ""


def _swift_action(argv: tuple[str, ...]) -> str:
    if _runner_name(argv[0]) == "swift":
        arguments = ("swift", *argv[1:])
    else:
        arguments = argv[1:]
        if arguments[:1] == (_XCRUN_NO_CACHE,):
            arguments = arguments[1:]
    if arguments[:2] == ("xcodebuild", "test"):
        return "xcode-test"
    if arguments[:2] in {("swift", "test"), ("swift", "build")}:
        return arguments[1]
    return ""


def command_argv(
    command: str, *, managed: bool = False
) -> tuple[str, tuple[tuple[str, ...], ...]]:
    """The argument lists `command` names, or the refusal that stops it running.

    Exactly one of the two is ever non-empty. The refusal is what `validate`
    reports and what `_run` returns instead of starting anything; the argument
    lists are what `_run` starts, in order, stopping at the first non-zero exit
    (`&&`). Both come from one function because a command admitted by one rule
    and executed by another is the shape that produced `IV-06`: the containment
    the docstring declared was checked in one place and the command was started
    in another, with nothing in between.
    """
    refusal, segments = _lex_command(command)
    if refusal:
        return refusal, ()
    for segment in segments:
        if _is_phpunit_argv(segment):
            continue
        runner = _runner_name(segment[0])
        if runner in SWIFT_COMMAND_NAMES:
            args = segment[1:] if runner == "xcrun" else ("swift", *segment[1:])
            supported = (
                _swift_action(segment)
                if managed
                else (
                    args[:2] == ("swift", "test")
                    or (
                        runner == "xcrun"
                        and args[:1] == ("xcodebuild",)
                        and "test" in args[1:]
                    )
                )
            )
            if not supported:
                return "command-refused: expected swift test or xcrun test runner", ()
        if runner not in ALLOWED_COMMAND_NAMES:
            return (
                f"command-refused: {segment[0]!r} is not one of the test runners a "
                f"probe may start ({', '.join(sorted(ALLOWED_COMMAND_NAMES))}); a "
                "probe measures a suite, and every other program a spec can name "
                "would run here with the integrator's own privileges",
                (),
            )
    return "", segments


def scenario_command_argv(
    probe: Probe,
) -> tuple[str, tuple[tuple[str, ...], ...]]:
    if probe.scenario_identity is None or probe.scenario_count is None:
        return "command-refused: scenario command needs a declared scenario", ()
    refusal, segments = _lex_command(probe.command)
    if refusal:
        return refusal, ()
    if len(segments) != 1:
        return "command-refused: a declared script must be one command", ()
    argv = segments[0]
    if argv[0] == "bash":
        if len(argv) == 2 and _checkout_relative_script_path(argv[1]):
            return "", (argv,)
        return (
            "command-refused: declared bash needs exactly one relative script path",
            (),
        )
    if _runner_name(argv[0]) == "php":
        index = 1
        while index < len(argv) and argv[index] == "-d":
            if index + 1 >= len(argv) or not PHP_INI_SETTING.fullmatch(argv[index + 1]):
                return (
                    "command-refused: declared php accepts only -d key=value options",
                    (),
                )
            index += 2
        if (
            index == len(argv)
            or argv[index].startswith("-")
            or not _checkout_relative_script_path(argv[index])
        ):
            return "command-refused: declared php needs a relative script path", ()
        return "", (argv,)
    if _checkout_relative_script_path(argv[0]):
        return "", (argv,)
    return (
        "command-refused: declared script program must be relative to the checkout",
        (),
    )


def script_scenario_result(
    status: int, probe: Probe
) -> tuple[int, int, tuple[str, ...]]:
    """Read a declared scenario outcome without treating its scope as test collection."""
    if probe.scenario_identity is None or probe.scenario_count is None:
        raise ValueError("scenario result requires a declared identity and count")
    reddened = (probe.scenario_identity,) if status != 0 else ()
    return status, probe.scenario_count, reddened


def command_refusal(command: str) -> str:
    """Empty when `command` may be started, the refusal reason otherwise."""
    return command_argv(command)[0]


def _probe_command_refusal(probe: Probe, *, managed: bool = False) -> str:
    if probe.scenario_identity is not None or probe.scenario_count is not None:
        return scenario_command_argv(probe)[0]
    return command_argv(
        probe.command, managed=managed or _MANAGED_TEMP.get() is not None
    )[0]


def validate(probe: Probe, root: Path) -> list[str]:
    """Every refusal that must happen before the tree is touched."""
    target = root / probe.target_path
    # Containment is asked first, so that an escaping symlink is refused for the
    # reason that is true of it rather than for the incidental one: the
    # `is_symlink` rule below would report `target-missing` for a link to
    # `/etc/passwd` and say nothing about the file the spec was actually aimed at.
    outside = containment_refusal(target, root)
    if outside:
        return [outside]
    if not target.is_file() or target.is_symlink():
        return [
            f"target-missing: {probe.target_path} is not a regular file under {root}"
        ]
    try:
        content = target.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return [f"target-missing: {probe.target_path} is not readable UTF-8 text"]
    return validate_probe_content(probe, content, test_inventory(root))


def validate_probe_content(
    probe: Probe, content: str, inventory: set[str], *, managed: bool = False
) -> list[str]:
    """Pure semantic checks shared by filesystem execution and virtual preflight."""
    reasons: list[str] = []
    # Asked first, and asked here rather than only at execution, for the reason
    # the DoD names: a spec whose command may not be started must be refused by
    # `--validate-only` too, before a snapshot is taken or a byte is written.
    # This is also the one check the virtual preflight can make about the
    # command — it needs no filesystem, only the spec.
    inadmissible = _probe_command_refusal(probe, managed=managed)
    if inadmissible:
        reasons.append(inadmissible)
    occurrences = content.count(probe.payload_old)
    if occurrences == 0:
        reasons.append(
            f"payload-absent: payload_old is not present verbatim in "
            f"{probe.target_path}; {_divergence(content, probe.payload_old)}"
        )
    elif occurrences > 1:
        reasons.append(
            f"payload-ambiguous: payload_old occurs {occurrences} times in "
            f"{probe.target_path}; extend it until it names one site"
        )
    elif content.replace(probe.payload_old, probe.payload_new, 1) == content:
        reasons.append(
            "payload-inert: applying this payload leaves "
            f"{probe.target_path} byte-identical, so the probe exercises neither "
            "the old rule nor the new one"
        )
    _, argument_lists = command_argv(probe.command)
    is_phpunit = any(_is_phpunit_argv(argv) for argv in argument_lists)
    unknown = sorted(
        name
        for name in probe.predicted
        if probe.scenario_identity is None
        and inventory
        and not is_phpunit
        and not _resolves(name, inventory)
    )
    if unknown:
        reasons.append(
            f"predicted-test-unknown: {', '.join(unknown)} names no test this "
            "repository declares — no Python `test_*` method under tests/, no "
            "`node:test` title in a file `node --test` collects, and no XCTest "
            "declaration in an inventoried Swift test source; the prediction "
            "describes code that has since been revised"
        )
    if (
        probe.scenario_identity is None
        and not probe.predicted
        and not probe.green_control
    ):
        reasons.append(
            "undeclared-green-prediction: a probe predicting no reddened test must "
            "declare `green_control` and say what staying green demonstrates; "
            "otherwise a green run cannot be told from a probe that missed"
        )
    return reasons


def _virtual_inventory(files: Mapping[str, tuple[str, bytes]]) -> set[str]:
    """The same inventory as `test_inventory`, over an admitted virtual tree.

    Whether a Node source ever reaches this mapping is the *caller's* choice —
    `references/scratch_workspace.py` decides which pinned blobs to materialise
    — so this reads whatever it is handed and never assumes the corpus is
    complete.
    """
    names: set[str] = set()
    for path, (kind, data) in files.items():
        relative = Path(path)
        if kind != "regular" or not relative.parts:
            continue
        python = is_python_test_path(relative)
        node = is_node_test_path(relative)
        swift = is_swift_test_path(relative)
        if not python and not node and not swift:
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if python:
            names.update(_python_test_names(text))
        elif node:
            names.update(_node_test_names(text))
        else:
            names.update(_swift_test_names(text))
    return names


def _virtual_target(
    target_path: str, files: Mapping[str, tuple[str, bytes]]
) -> tuple[str | None, str | None]:
    relative = Path(target_path)
    if (
        not target_path
        or relative.is_absolute()
        or any(part in {"", ".", "..", ".git"} for part in relative.parts)
    ):
        return (
            f"target-outside-root: {target_path!r} is not a safe source-relative path",
            None,
        )
    current = Path()
    for component in relative.parts[:-1]:
        current /= component
        parent = files.get(current.as_posix())
        if parent is not None and parent[0] != "missing" and parent[0] != "directory":
            return (
                f"target-outside-root: {target_path} crosses a non-directory or symlink "
                f"virtual parent {current.as_posix()}",
                None,
            )
    entry = files.get(relative.as_posix())
    if entry is None or entry[0] != "regular":
        return (
            f"target-missing: {target_path} is not a regular file in the admitted tree",
            None,
        )
    try:
        return None, entry[1].decode("utf-8")
    except UnicodeDecodeError:
        return f"target-missing: {target_path} is not readable UTF-8 text", None


def validate_preflight_spec_bytes(
    data: bytes,
    source: str | Path,
    files: Mapping[str, tuple[str, bytes]],
    *,
    managed: bool = False,
) -> tuple[str, ...]:
    """Validate a spec semantically against an immutable virtual admitted tree."""
    spec = parse_spec_bytes(data, source)
    if spec.errors:
        return tuple(spec.errors)
    inventory = _virtual_inventory(files)
    errors: list[str] = []
    for probe in spec.probes:
        target_error, content = _virtual_target(probe.target_path, files)
        if target_error is not None:
            errors.append(f"{probe.probe_id}: {target_error}")
            continue
        assert content is not None
        errors.extend(
            f"{probe.probe_id}: {reason}"
            for reason in validate_probe_content(
                probe, content, inventory, managed=managed
            )
        )
    return tuple(errors)


def _divergence(content: str, payload: str) -> str:
    """Where a payload stops matching the file — the trailing-prose diagnostic."""
    lines = payload.splitlines()
    matched = 0
    for count in range(1, len(lines) + 1):
        if "\n".join(lines[:count]) in content:
            matched = count
        else:
            break
    if not matched:
        return "no leading line of the payload occurs in the target"
    if matched == len(lines):
        return "every line matches, so the payload's own leading or trailing whitespace is what does not"
    return (
        f"its first {matched} line(s) match, and line {matched + 1} "
        f"({lines[matched].strip()!r}) does not — prose does not belong in a payload"
    )


def matches_snapshot(target: Path, snapshot: bytes, mode: int) -> bool:
    """Whether `target` is exactly the bytes and mode a snapshot holds.

    Shared by the mutation window and by the wrapper that catches an exception
    escaping a probe, because both are asking the same question — is the tree
    still the one the runner was handed — and a second implementation of it
    would be a second chance to answer it differently.
    """
    try:
        return (
            target.read_bytes() == snapshot
            and stat.S_IMODE(target.stat().st_mode) == mode
        )
    except OSError:
        return False


def _atomic_write(
    target: Path, data: bytes, mode: int, window: _MutationWindow | None = None
) -> None:
    """Replace the target's contents in one step, never truncating it in place.

    `Path.write_bytes` opens the target for truncation, so between the open and
    the write the file is empty on disk — and if the runner dies in that
    interval, it stays empty. `os.replace` is atomic within a filesystem, so a
    reader (including the probe's own command) sees either the whole old file or
    the whole new one and never a partial state. The temporary file is created
    in the target's own directory so the rename cannot cross a filesystem, and
    the target's mode is carried over, because `mkstemp` creates `0600` and a
    restore that silently disarmed an executable would be a state the runner
    created just as much as wrong bytes would.

    The temporary is announced to the window for the length of that interval.
    Cleaning it in `except BaseException` covers every ending that unwinds this
    frame, and a signal is the one that does not: `_on_signal` re-raises with
    `os.kill`, so the process dies inside the handler and never returns here.
    The target is fine in that instant — the replace has not happened, so the
    snapshot is still what is on disk — but an orphan `.{target}.XXXXXX.probe`
    left in the tree is a state the runner created just the same.
    """
    handle, temporary = tempfile.mkstemp(
        dir=str(target.parent), prefix=f".{target.name}.", suffix=".probe"
    )
    path = Path(temporary)
    if window is not None:
        window.adopt_temporary(path)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(path, mode)
        os.replace(path, target)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    finally:
        if window is not None:
            window.forget_temporary()


class _MutationWindow:
    """The interval in which the target carries bytes the runner wrote.

    Every exit from the interval — normal completion, an exception, `SIGTERM`,
    `SIGINT` — goes through `close`, which stops the command, drops any
    temporary an interrupted write left behind, and then restores the snapshot.
    `close` runs its body once, so the signal path and the `finally` path cannot
    fight: whichever runs first does the work and the other returns.

    Order inside `close` is load-bearing. The command is stopped **before** the
    restore, because a command that writes to the target itself would otherwise
    be free to overwrite the restored bytes a millisecond after they land. The
    signal path kills with `SIGKILL` and reaps with raw `os.waitpid` rather than
    `Popen.wait`/`communicate`: the handler runs on the main thread while that
    same thread is blocked inside `communicate`, and re-entering either of those
    can deadlock on `Popen`'s own lock — a deadlock here would mean the restore
    never happens, which is the failure being fixed.

    "Runs its body once" needs two flags rather than one, because a signal can
    arrive *during* that body: `_closing` says the restore has started and
    `_closed` says it has landed, and only the pair can tell those apart. With a
    single flag set on entry, a second signal read the window as already closed,
    restored the default disposition and killed the process while the first
    restore was still in flight — leaving the mutated bytes on the target, since
    `_atomic_write` writes a temporary and only then replaces.

    Installing handlers requires the main thread. Off it, `signal.signal` raises
    `ValueError` and the window degrades to the `finally` path alone, which is
    still bounded by the command timeout.
    """

    def __init__(self, target: Path, snapshot: bytes, mode: int) -> None:
        self.target = target
        self.snapshot = snapshot
        self.mode = mode
        self._process_group: int | None = None
        self._previous: dict[int, Any] = {}
        self._temporary: Path | None = None
        self.command_temporary_cleanup: Callable[[], None] | None = None
        self._closing = False
        self._closed = False
        self._pending: int | None = None

    def __enter__(self) -> _MutationWindow:
        for number in (signal.SIGTERM, signal.SIGINT):
            try:
                self._previous[number] = signal.signal(number, self._on_signal)
            except (ValueError, OSError):  # not the main thread
                continue
        return self

    def __exit__(self, *_: object) -> None:
        # The dispositions are put back even when `close` raises. A restore that
        # fails is exactly the case that raises here, and leaving this window's
        # handler installed on a dead window would make the *next* signal the
        # process receives run a close that returns immediately — the handler
        # outliving the interval it exists to guard.
        try:
            self.close()
        finally:
            for number, original in self._previous.items():
                with contextlib.suppress(ValueError, OSError, TypeError):
                    signal.signal(number, original)
            self._previous.clear()

    def track(self, process: subprocess.Popen[bytes]) -> None:
        """Adopt the running command, so a signal can stop it before restoring."""
        self._process_group = process.pid

    def release(self) -> None:
        self._process_group = None

    def adopt_temporary(self, path: Path) -> None:
        """Record a temporary that is written but not yet renamed into place.

        The two statements between `mkstemp` returning and this call are the one
        interval no cleanup covers. Closing it would mean choosing the name
        before the file exists, which is the race `mkstemp` is used to avoid, so
        the gap is narrowed rather than removed.
        """
        self._temporary = path

    def forget_temporary(self) -> None:
        """Release a temporary whose write has finished, either way it ended."""
        self._temporary = None

    def close(self) -> None:
        """Stop the command, drop the in-flight temporary, restore — body once.

        `_closing` is set on entry and `_closed` only once the restore has
        landed, so a signal arriving between them is answerable: `_on_signal`
        records it and this frame delivers it below, with the tree already back
        the way it was found.
        """
        if self._closing:
            return
        self._closing = True
        try:
            self._stop_command()
            self._discard_temporary()
            self.restore()
        finally:
            if self.command_temporary_cleanup is not None:
                with contextlib.suppress(OSError):
                    self.command_temporary_cleanup()
            self._closed = True
        pending, self._pending = self._pending, None
        if pending is not None:
            self._deliver(pending)

    def matches_snapshot(self) -> bool:
        """Whether the target is already exactly what the snapshot holds."""
        return matches_snapshot(self.target, self.snapshot, self.mode)

    def restore(self) -> None:
        """Put the snapshot back; never raise, because the caller verifies it.

        A target that already matches the snapshot is left completely alone —
        not rewritten with identical bytes. The window opens before the baseline
        run, which mutates nothing, so most closes have nothing to undo, and a
        restore that rewrote anyway would replace the file's inode and touch its
        mtime for every probe: a state the runner created, in the weaker sense
        this whole module exists to avoid.
        """
        if self.matches_snapshot():
            return
        try:
            _atomic_write(self.target, self.snapshot, self.mode, self)
        except OSError:
            # A non-atomic rewrite is still better than leaving the runner's
            # bytes in place. If this fails too, `measure` reports
            # `restore-failed` from its own byte comparison.
            with contextlib.suppress(OSError):
                self.target.write_bytes(self.snapshot)
                os.chmod(self.target, self.mode)

    def _stop_command(self) -> None:
        group = self._process_group
        self._process_group = None
        if group is None:
            return
        with contextlib.suppress(OSError):
            os.killpg(group, signal.SIGKILL)
        deadline = time.monotonic() + _SIGNAL_REAP_SECONDS
        while time.monotonic() < deadline:
            try:
                if os.waitpid(group, os.WNOHANG)[0]:
                    return
            except OSError:
                return
            time.sleep(0.01)

    def _discard_temporary(self) -> None:
        """Unlink a temporary whose write will never reach `os.replace`."""
        path, self._temporary = self._temporary, None
        if path is None:
            return
        with contextlib.suppress(OSError):
            path.unlink(missing_ok=True)

    def _on_signal(self, number: int, frame: FrameType | None) -> None:
        if self._closing and not self._closed:
            # This handler interrupted a close that has not finished restoring.
            # Delivering now would kill the process on top of the runner's own
            # bytes, so the signal is recorded and the interrupted frame
            # delivers it once the tree is back. Waiting here instead would
            # deadlock: a signal handler runs on the thread it interrupted, so
            # that frame cannot make progress while this one spins.
            self._pending = number
            return
        self.close()
        self._deliver(number)

    def _deliver(self, number: int) -> None:
        """Re-raise a signal against the disposition this window replaced."""
        with contextlib.suppress(ValueError, OSError, TypeError):
            signal.signal(number, self._previous.get(number, signal.SIG_DFL))
        os.kill(os.getpid(), number)


def _left_mutated(
    probe: Probe,
    target: Path,
    detail: str,
    carried: tuple[str, ...] = (),
    *,
    baseline_actions: int = 0,
    mutation_actions: int = 0,
    baseline_duration_seconds: float = 0.0,
    mutation_duration_seconds: float = 0.0,
    baseline_steps: tuple[_RunStep, ...] = (),
    mutation_steps: tuple[_RunStep, ...] = (),
) -> Result:
    """The verdict for a tree the runner could not put back the way it found it.

    The path is in the message because the whole point of the verdict is that
    someone has to go and fix that file: the reproduction in `CR-10` ended with
    a raw traceback that named the exception and not the target, on a round
    whose content existed nowhere else, since the snapshot is of the *working
    tree*.

    `carried` is the reason the probe had already measured inside the window —
    a timeout, a collapse, a failed write. It is carried *alongside* the mutated
    tree rather than replacing it, and never the other way round: the probe's own
    refusal is still true and still worth printing, but the tree is what stops
    the rest of the run (`IV-04`), so it leads.
    """
    return Result(
        probe.probe_id,
        "restore-failed",
        (
            f"tree-left-mutated: working tree left mutated at {target}: {detail}; "
            "restore that file before measuring anything else",
            *carried,
        ),
        baseline_actions=baseline_actions,
        mutation_actions=mutation_actions,
        baseline_duration_seconds=baseline_duration_seconds,
        mutation_duration_seconds=mutation_duration_seconds,
        baseline_steps=baseline_steps,
        mutation_steps=mutation_steps,
    )


def _restore_divergence(target: Path, snapshot: bytes, mode: int) -> str:
    """Empty when the tree is what the runner found, the difference otherwise.

    The one read-back `measure` performs, for every way its mutation window can
    end. Two answers rather than `matches_snapshot`'s boolean, because the
    verdict has to name what happened to the file someone now has to restore,
    and "gone" and "different" are different errands.
    """
    try:
        restored = target.read_bytes()
        restored_mode = stat.S_IMODE(target.stat().st_mode)
    except OSError as error:
        return f"it is no longer readable ({error})"
    if restored != snapshot or restored_mode != mode:
        return (
            "the bytes or mode on disk differ from the snapshot the runner took "
            "before it mutated anything"
        )
    return ""


@dataclass(frozen=True)
class _Windowed:
    """What one probe's mutation window produced, before the tree is re-read.

    Nothing in here is a verdict yet, and that is the whole point. Returning a
    `Result` from inside the window is what let five exits skip the read-back
    below it: a probe whose command destroyed its own target reported
    `refused / mutation-failed`, the tree stayed destroyed, no
    `tree-left-mutated:` reason was emitted, and the next probe was measured
    against the corrupted tree and printed as `green-control`
    (`docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-04`).

    So `refusal` is the reason as measured *inside* the window, and it says
    nothing about the tree. `clean_tail` is the claim about the tree that only a
    read-back may add — the old messages asserted `carries no probe mutation`
    unconditionally, and asserted it in the very case where the file had been
    deleted.
    """

    refusal: str = ""
    clean_tail: str = ""
    run: Run | None = None
    baseline: frozenset[str] = frozenset()
    baseline_count: int = 0
    baseline_scenario_result: tuple[int, int, tuple[str, ...]] | None = None
    baseline_steps: tuple[_RunStep, ...] = ()
    baseline_source: str = ""
    baseline_actions: int = 0
    mutation_actions: int = 0
    baseline_duration_seconds: float = 0.0
    mutation_duration_seconds: float = 0.0


@dataclass(frozen=True)
class _CarriedBaseline:
    """A measured baseline forwarded from one probe to the next in a batch.

    `execute()` builds one of these from a probe's own `Result` once
    `_carry_forward` confirms that probe's restore was independently
    verified byte-for-byte, and offers it to the probe that follows.
    `measure()` re-checks eligibility itself (`_reuse_eligible`) rather than
    trusting the caller with it, because the properties that make reuse safe
    — the command and the target both provably unchanged, the tree provably
    back exactly where the last probe found it — are exactly the properties
    a caller could get wrong.
    """

    command: str
    target_path: str
    count: int
    failing: frozenset[str]
    steps: tuple[_RunStep, ...] = ()


def _reuse_eligible(probe: Probe, carried: _CarriedBaseline | None) -> bool:
    """Whether `probe` may adopt `carried` instead of measuring its own baseline.

    Both conditions the card asks for, checked together rather than either
    alone: the command must be the one the carried baseline was measured
    with, and the target must be the same file — OP-01's own batch (six
    probes, one command, one target) is the case this exists to speed up, and
    a shared command against a *different* target is not the same baseline
    question. `carried is None` covers the first probe of every batch and
    every probe following one whose restore this runner did not itself
    verify (`_carry_forward` below) — either failing re-measures.
    """
    return (
        probe.scenario_count is None
        and carried is not None
        and baseline_inheritance_allowed(
            probe.command,
            probe.target_path,
            probe.scenario_identity,
            carried.command,
            carried.target_path,
            None,
        )
    )


def _carry_forward(probe: Probe, result: Result) -> _CarriedBaseline | None:
    """The baseline `probe`'s successor may inherit, or `None` if none may.

    Gated on `result.restore_verified` alone, never on `result.verdict`: a
    probe whose own mutated run was refused (`probed-uncollected:`,
    `collection-shrunk:`, a timeout after the mutation) still hands its
    baseline on, because those refusals are about the mutated run, not about
    whether the baseline this probe measured or inherited was trustworthy, or
    whether the tree came back exactly as this probe found it — restore
    verification answers that question on its own, independent of what this
    probe's command happened to report. A probe that never reached that
    check at all — a validation refusal, a stale or inert payload, a failed
    write, `restore-failed` itself — hands nothing on, and the probe after it
    re-measures from scratch.
    """
    if (
        not result.restore_verified
        or probe.scenario_identity is not None
        or probe.scenario_count is not None
    ):
        return None
    return _CarriedBaseline(
        command=probe.command,
        target_path=probe.target_path,
        count=int(result.baseline_ran),
        failing=frozenset(result.baseline),
        steps=result.baseline_steps,
    )


def measure(
    probe: Probe,
    root: Path,
    timeout: float = COMMAND_TIMEOUT_SECONDS,
    carried: _CarriedBaseline | None = None,
) -> Result:
    """Run the baseline (or reuse one), mutate, run again, restore, verify.

    `carried` is the previous probe's baseline in the same batch, offered by
    `execute()`. Eligibility is re-checked here, not assumed from the
    caller — `_reuse_eligible` — and when it holds the baseline run for this
    probe is skipped entirely rather than run and discarded, which is the
    whole saving OP-01 asked for. Every returned `Result` says which
    happened in `baseline_source` (`"measured"` or `"inherited"`), and
    `restore_verified` records whether this probe's own restore was
    independently confirmed byte-for-byte — the one signal `_carry_forward`
    uses to decide what the probe after this one may inherit.
    """
    target = root / probe.target_path
    # `execute` validates first, so these are the second answer to the same two
    # questions — kept because containment and the command boundary both belong
    # where the write and the execution actually happen, and `measure` is called
    # directly by every caller that skips the CLI.
    outside = containment_refusal(target, root)
    if outside:
        return Result(probe.probe_id, "refused", (outside,))
    inadmissible = _probe_command_refusal(probe)
    if inadmissible:
        return Result(probe.probe_id, "refused", (inadmissible,))
    snapshot = target.read_bytes()
    mode = stat.S_IMODE(target.stat().st_mode)
    windowed: _Windowed | None = None
    try:
        with _MutationWindow(target, snapshot, mode) as window:
            windowed = _inside_the_window(
                probe, root, target, snapshot, mode, timeout, carried, window
            )
    except Exception as error:
        divergence = _restore_divergence(target, snapshot, mode)
        if windowed is None or not divergence:
            raise
        return _left_mutated(
            probe,
            target,
            f"restore raised {type(error).__name__}: {error}; {divergence}",
            (windowed.refusal,) if windowed.refusal else (),
            baseline_actions=windowed.baseline_actions,
            mutation_actions=windowed.mutation_actions,
            baseline_duration_seconds=windowed.baseline_duration_seconds,
            mutation_duration_seconds=windowed.mutation_duration_seconds,
            baseline_steps=windowed.baseline_steps,
            mutation_steps=windowed.run.steps if windowed.run is not None else (),
        )
    assert windowed is not None
    # ONE read-back, on every path out of the window — the refusals included.
    # `IV-04`: five of them used to return straight from inside it, so a command
    # that destroyed its own target was reported as a plain refusal, the tree
    # stayed destroyed, and the next probe was measured against it.
    divergence = _restore_divergence(target, snapshot, mode)
    if divergence:
        return _left_mutated(
            probe,
            target,
            divergence,
            (windowed.refusal,) if windowed.refusal else (),
            baseline_actions=windowed.baseline_actions,
            mutation_actions=windowed.mutation_actions,
            baseline_duration_seconds=windowed.baseline_duration_seconds,
            mutation_duration_seconds=windowed.mutation_duration_seconds,
            baseline_steps=windowed.baseline_steps,
            mutation_steps=windowed.run.steps if windowed.run is not None else (),
        )
    if windowed.refusal:
        # Only now may the reason say what it says about the tree. And
        # `restore_verified` stays `False` whatever the read-back found: a
        # refusal that never wrote a mutation has no restore of its own for it to
        # confirm, so `_carry_forward` must not let a successor inherit one.
        return Result(
            probe.probe_id,
            "refused",
            (windowed.refusal + windowed.clean_tail,),
            baseline_source=windowed.baseline_source,
            restore_verified=False,
            baseline_actions=windowed.baseline_actions,
            mutation_actions=windowed.mutation_actions,
            baseline_duration_seconds=windowed.baseline_duration_seconds,
            mutation_duration_seconds=windowed.mutation_duration_seconds,
            baseline_steps=windowed.baseline_steps,
            mutation_steps=windowed.run.steps if windowed.run is not None else (),
        )
    return _measured(probe, root, windowed)


def _inside_the_window(
    probe: Probe,
    root: Path,
    target: Path,
    snapshot: bytes,
    mode: int,
    timeout: float,
    carried: _CarriedBaseline | None,
    window: _MutationWindow,
) -> _Windowed:
    """Everything that happens while the target may be carrying the runner's bytes.

    Split out of `measure` so that leaving the window has exactly one exit and
    the read-back below it cannot be skipped — the defect `IV-04` measured was
    five `return`s, not a missing check. Nothing here reads the tree back or
    decides a verdict; it reports what it did and lets `measure` measure.
    """
    reusable = _reuse_eligible(probe, carried)
    # The window opened before the baseline run, not just around the mutation:
    # the baseline runs the same command, and a command that writes to the target
    # is the one case where even an unmutated run can leave the tree changed.
    # When `reusable`, that run never happens for this probe at all.
    baseline_count: int
    baseline_scenario_result: tuple[int, int, tuple[str, ...]] | None = None
    if reusable:
        assert carried is not None  # `_reuse_eligible` just confirmed this
        baseline_count = carried.count
        baseline = set(carried.failing)
        baseline_source = "inherited"
        baseline_steps = carried.steps
        baseline_actions = 0
        baseline_duration_seconds = 0.0
    else:
        baseline_run = _run(probe.command, root, timeout, window, probe)
        baseline_steps = baseline_run.steps
        baseline_actions = 1
        baseline_duration_seconds = baseline_run.duration_seconds
        if baseline_run.error:
            return _Windowed(
                refusal=f"{baseline_run.error}; this was the baseline run",
                clean_tail=f", so {probe.target_path} carries no probe mutation",
                baseline_actions=baseline_actions,
                baseline_duration_seconds=baseline_duration_seconds,
                baseline_steps=baseline_steps,
            )
        if probe.scenario_identity is not None:
            if baseline_run.returncode is None:
                return _Windowed(
                    refusal="baseline-uncollected: declared script has no exit status",
                    clean_tail=f"; {probe.target_path} carries no probe mutation",
                    baseline_actions=baseline_actions,
                    baseline_duration_seconds=baseline_duration_seconds,
                    baseline_steps=baseline_steps,
                )
            baseline_scenario_result = script_scenario_result(
                baseline_run.returncode, probe
            )
            baseline_count = baseline_scenario_result[1]
            baseline = set(baseline_scenario_result[2])
        else:
            uncollected = uncollected_reason(baseline_run)
            if uncollected:
                return _Windowed(
                    refusal=(
                        f"baseline-uncollected: {uncollected}, so this command cannot "
                        "ground a set difference"
                    ),
                    clean_tail=f"; {probe.target_path} carries no probe mutation",
                    baseline_actions=baseline_actions,
                    baseline_duration_seconds=baseline_duration_seconds,
                    baseline_steps=baseline_steps,
                )
            measured_count = reported_test_count(baseline_run)
            assert measured_count is not None
            baseline_count = measured_count
            baseline = _probe_failures(probe, baseline_run.test_output)
        baseline_source = "measured"
    # The replacement is done on bytes, not on decoded text. `validate` reads
    # the target with universal newlines, so on a CRLF file a multi-line
    # payload can match there and match nothing at all in the bytes actually
    # on disk; writing the decoded text back would then either rewrite every
    # line ending or apply no change while still reporting a measurement.
    # Refusing here keeps the inert-payload rule true of what is written
    # rather than of what was read.
    mutated = snapshot.replace(
        probe.payload_old.encode("utf-8"), probe.payload_new.encode("utf-8"), 1
    )
    if mutated == snapshot:
        # The baseline above was already reached — measured or inherited — so it
        # is visible on the refusal too, per the invariant on the field itself: a
        # refusal after the baseline is in hand still says where the number came
        # from. No tree claim rides along: nothing was written here, but "nothing
        # was written" is not the same statement as "the tree is as we found it",
        # and only `measure`'s read-back can make the second one.
        return _Windowed(
            refusal=(
                "payload-inert: applying this payload leaves "
                f"{probe.target_path} byte-identical on disk, so the probe "
                "exercises neither the old rule nor the new one"
            ),
            baseline_source=baseline_source,
            baseline_actions=baseline_actions,
            baseline_duration_seconds=baseline_duration_seconds,
            baseline_steps=baseline_steps,
        )
    try:
        _atomic_write(target, mutated, mode, window)
    except OSError as error:
        # Same reasoning as `payload-inert:` above, and one degree worse: the
        # write into the target failed part-way for all this frame knows, so the
        # read-back is the only thing that can say whether the tree survived it.
        return _Windowed(
            refusal=(
                f"mutation-failed: {probe.target_path} could not be rewritten ({error})"
            ),
            baseline_source=baseline_source,
            baseline_actions=baseline_actions,
            baseline_duration_seconds=baseline_duration_seconds,
            baseline_steps=baseline_steps,
        )
    run = _run(probe.command, root, timeout, window, probe)
    return _Windowed(
        run=run,
        baseline=frozenset(baseline),
        baseline_count=baseline_count,
        baseline_scenario_result=baseline_scenario_result,
        baseline_steps=baseline_steps,
        baseline_source=baseline_source,
        baseline_actions=baseline_actions,
        mutation_actions=1,
        baseline_duration_seconds=baseline_duration_seconds,
        mutation_duration_seconds=run.duration_seconds,
    )


def _measured(probe: Probe, root: Path, windowed: _Windowed) -> Result:
    """The verdict for a probe whose restore `measure` has just confirmed.

    Reached only after the read-back came back clean, which is what makes every
    `was restored byte-for-byte` below a measured statement rather than a claim.
    Every return carries `restore_verified=True` and the baseline this probe
    used — measured fresh or inherited, `baseline_source` says which — whatever
    this probe's own mutated run turns out to report. `_carry_forward` is what
    turns that into the next probe's option to reuse it; this function only ever
    reports its own truth.
    """
    run = windowed.run
    assert run is not None  # a successful mutation window includes the mutated run
    baseline = windowed.baseline
    baseline_count = windowed.baseline_count
    scenario = probe.scenario_identity is not None
    restored = partial(
        Result,
        baseline=tuple(sorted(baseline)),
        baseline_ran="" if scenario else str(baseline_count),
        baseline_scenario_result=windowed.baseline_scenario_result,
        baseline_source=windowed.baseline_source,
        baseline_steps=windowed.baseline_steps,
        mutation_steps=run.steps,
        restore_verified=True,
        baseline_actions=windowed.baseline_actions,
        mutation_actions=windowed.mutation_actions,
        baseline_duration_seconds=windowed.baseline_duration_seconds,
        mutation_duration_seconds=windowed.mutation_duration_seconds,
    )
    if run.error:
        return restored(
            probe.probe_id,
            "refused",
            (
                f"{run.error}; this was the mutation run; "
                f"{probe.target_path} was restored byte-for-byte",
            ),
        )
    scenario_result: tuple[int, int, tuple[str, ...]] | None = None
    if scenario:
        if run.returncode is None:
            return restored(
                probe.probe_id,
                "refused",
                ("scenario-uncollected: declared script has no exit status",),
            )
        scenario_result = script_scenario_result(run.returncode, probe)
        probed = set(scenario_result[2])
    else:
        uncollected = uncollected_reason(run)
        if uncollected:
            return restored(
                probe.probe_id,
                "refused",
                (
                    f"probed-uncollected: under the mutation {uncollected}, so the "
                    "difference would name that collapse rather than the assertion; "
                    f"{probe.target_path} was restored byte-for-byte",
                ),
            )
        probed_count = reported_test_count(run)
        assert probed_count is not None
        if probed_count < baseline_count:
            return restored(
                probe.probe_id,
                "refused",
                (
                    f"collection-shrunk: the mutation collected {probed_count} tests "
                    f"where the baseline collected {baseline_count}, so a set "
                    "difference taken now would be grounded on a suite the mutation "
                    "shrank rather than on the assertion — the loss can hide the very "
                    "failure the probe exists to surface; "
                    f"{probe.target_path} was restored byte-for-byte",
                ),
                ran=ran_count(run),
            )
        probed = _probe_failures(probe, run.test_output)
    reddened = tuple(sorted(probed - baseline))
    healed = tuple(sorted(baseline - probed))
    predicted = (
        set(probe.predicted)
        if probe.canonical_predictions
        else {method_name(name) for name in probe.predicted}
    )
    reasons: tuple[str, ...] = ()
    # `IV-04`: an empty difference measured with the temporary root inside the
    # probe root is unobservability, not a reading. Only the empty case is
    # touched — anything that reddened was plainly observable.
    contained = temp_root_containment(root) if not reddened and not scenario else ""
    caveat = ""
    if predicted:
        if contained:
            return restored(
                probe.probe_id,
                "refused",
                (f"{contained}; {probe.target_path} was restored byte-for-byte",),
                ran=ran_count(run),
                healed=healed,
                scenario_result=scenario_result,
            )
        verdict = "match" if set(reddened) == predicted else "mismatch"
        # An overshoot — every predicted test reddened and more with it — is the
        # incomplete prediction `references/review-lifecycle.md` amends and
        # re-runs; a prediction with an unreddened member stays a plain mismatch.
        # The discrimination rides in the reason so the published verdict
        # vocabulary both delivery skills assert stays closed.
        if verdict == "mismatch" and predicted < set(reddened):
            extra = ", ".join(sorted(set(reddened) - predicted))
            reasons = (
                "incomplete-prediction: every predicted test reddened and these "
                f"reddened with them: {extra}; amend the predicted set and "
                "re-run the probe inside the card",
            )
    else:
        verdict = "green-control" if not reddened else "mismatch"
        caveat = contained
    if set(reddened) - predicted and _swift_test_reading(run.test_output).recognized:
        verdict = "refused"
        reasons = ("swift-unrelated-failure: unexpected XCTest failures",)
    elif swift := _swift_steps(windowed.baseline_steps):
        before = {name for reading in swift for name in reading.identities}
        after = {
            name for reading in _swift_steps(run.steps) for name in reading.identities
        }
        collected = (
            before
            if probe.canonical_predictions
            else {method_name(name) for name in before}
        )
        if predicted - collected:
            verdict = "refused"
            reasons = ("baseline-uncollected: predicted XCTest case absent",)
        elif before - after:
            verdict = "refused"
            reasons = ("collection-shrunk: baseline XCTest case absent after mutation",)
    return restored(
        probe_id=probe.probe_id,
        verdict=verdict,
        reasons=reasons,
        caveat=caveat,
        reddened=reddened,
        healed=healed,
        ran="" if scenario else ran_count(run),
        scenario_result=scenario_result,
    )


def _read_managed_handoff(root: Path) -> Path:
    if sys.platform != "darwin" or not stat.S_ISFIFO(
        os.fstat(sys.stdin.fileno()).st_mode
    ):
        raise ValueError("the managed probe runner requires a native child handoff")
    handoff = json.loads(sys.stdin.read(16_384))
    lease = json.loads(handoff["lease"])
    temp = Path(handoff["temp"])
    temp_info = temp.stat()
    common = Path(handoff["common"])
    git_file = root / ".git"
    gitdir_line = git_file.read_text(encoding="utf-8").strip()
    gitdir = (root / gitdir_line.removeprefix("gitdir: ")).resolve(strict=True)
    if (
        handoff["parent"] != os.getppid()
        or lease["pid"] != os.getppid()
        or Path(handoff["runner"]) != Path(__file__).resolve()
        or Path(handoff["root"]) != root
        or Path.cwd().resolve() != root
        or not gitdir_line.startswith("gitdir: ")
        or gitdir.parent != common / "worktrees"
        or (gitdir / "locked").read_text(encoding="utf-8").strip() != handoff["lease"]
        or temp.resolve(strict=True) != temp
        or temp != Path(os.environ["TMPDIR"]).resolve(strict=True)
        or [temp_info.st_dev, temp_info.st_ino] != handoff["temp_identity"]
        or (
            temp != root / ".scratch-child-tmp"
            and lease.get("external_temp_identity") != handoff["temp_identity"]
        )
        or not stat.S_ISDIR(temp_info.st_mode)
        or temp_info.st_uid != os.geteuid()
        or stat.S_IMODE(temp_info.st_mode) != 0o700
    ):
        raise ValueError(
            "managed probe runner, checkout, lease or temp identity differs"
        )

    check = ctypes.CDLL("/usr/lib/libSystem.B.dylib").sandbox_check
    check.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
    check.restype = ctypes.c_int
    for path, denied in (
        (root, 0),
        (temp, 0),
        (git_file, 1),
        (common, 1),
        (Path(handoff["source"]), 1),
        (Path("/"), 1),
    ):
        if (
            check(
                os.getpid(), b"file-write-data", 1, ctypes.c_char_p(os.fsencode(path))
            )
            != denied
        ):
            raise ValueError(f"managed native write boundary differs at {path}")
    return temp


def _managed_output_option(
    argv: tuple[str, ...], option: str, root: Path, temp: Path
) -> bool:
    values = []
    for index, word in enumerate(argv):
        if word == option:
            values.append(argv[index + 1] if index + 1 < len(argv) else "")
        elif word.startswith(f"{option}="):
            values.append(word.partition("=")[2])
    if len(values) > 1:
        raise ValueError(f"duplicate {option}")
    if not values:
        return False
    value = values[0]
    if not value or value.startswith("-"):
        raise ValueError(f"missing path for {option}")
    destination = (root / value).resolve()
    if (
        (not destination.is_relative_to(root) and not destination.is_relative_to(temp))
        or destination in {root, temp}
        or destination.is_relative_to(root / ".git")
        or (destination.exists() and not destination.is_dir())
    ):
        raise ValueError(
            f"{option} must resolve to lease-owned writable storage: {value!r}"
        )
    return True


def _managed_swift_command(
    argv: tuple[str, ...],
    root: Path,
    temp: Path,
    segment_temp: Path,
    swift_scratch: Path,
) -> tuple[tuple[str, ...], dict[str, str]]:
    action = _swift_action(argv)
    delimiter = argv.index("--") if "--" in argv else len(argv)
    argv, trailing = argv[:delimiter], argv[delimiter:]
    option = "-derivedDataPath" if action == "xcode-test" else _SWIFT_SCRATCH
    output = segment_temp / "derived" if action == "xcode-test" else swift_scratch
    if not _managed_output_option(argv, option, root, temp):
        argv = (*argv, option, os.fspath(output))
    if action != "xcode-test":
        if not _managed_output_option(argv, "--cache-path", root, temp):
            argv = (*argv, "--cache-path", os.fspath(segment_temp / "package-cache"))
        if not any(word.partition("=")[0] == "--build-system" for word in argv):
            # Swift Build's service can leave the child's temporary environment behind.
            # The native SwiftPM backend performs its build writes in the confined child.
            argv = (*argv, "--build-system", "native")
        if argv.count(_SWIFT_DISABLE_SANDBOX) > 1 or any(
            word.startswith(f"{_SWIFT_DISABLE_SANDBOX}=") for word in argv
        ):
            raise ValueError(f"invalid or duplicate {_SWIFT_DISABLE_SANDBOX}")
        if _SWIFT_DISABLE_SANDBOX not in argv:
            argv = (*argv, _SWIFT_DISABLE_SANDBOX)
    elif any(
        word.partition("=")[0] in {_SWIFT_SCRATCH, _SWIFT_DISABLE_SANDBOX}
        for word in argv
    ):
        raise ValueError(
            "SwiftPM scratch and sandbox options do not apply to xcodebuild"
        )
    if _runner_name(argv[0]) == "xcrun" and argv[1] != _XCRUN_NO_CACHE:
        argv = (argv[0], _XCRUN_NO_CACHE, *argv[1:])
    managed_environment = {"TMPDIR": os.fspath(segment_temp)}
    for selector, directory in zip(
        _SWIFT_TEMP_SELECTORS[1:], ("clang", "swiftpm", "xdg"), strict=True
    ):
        destination = segment_temp / directory
        destination.mkdir(mode=0o700)
        managed_environment[selector] = os.fspath(destination)
    return (*argv, *trailing), managed_environment


def _managed_swift_failure(step: _RunStep) -> str:
    action = _swift_action(step.argv)
    tool = "xcodebuild" if action == "xcode-test" else "SwiftPM"
    lines = step.output.splitlines()
    for line in lines:
        if re.fullmatch(
            r'(?:xcrun|xcodebuild): error: SDK "[^"]+" cannot be located\.?', line
        ):
            return f"swift-sdk-unavailable: {line[:_SWIFT_DIAGNOSTIC_LIMIT]}; select an installed SDK and rerun the managed probe"
        if action == "xcode-test" and re.fullmatch(
            r"(?:xcodebuild: error: )?(?:UI testing is not supported on .+|Failed to authorize for UI automation\..*)",
            line,
        ):
            return f"swift-ui-harness-unavailable: {line[:_SWIFT_DIAGNOSTIC_LIMIT]}; provide a supported UI test destination and rerun the managed probe"
    if "error: permissionDenied" in lines and any(
        line.startswith("error: Ld ") for line in lines
    ):
        return "swift-tool-write-refused: SwiftPM linker: error: permissionDenied; select the native SwiftPM build system and rerun the managed probe"
    for line in reversed(lines):
        if re.fullmatch(
            r"error: encountered an I/O error \(code: 1\) while reading .+/output-file-map\.json",
            line,
        ) or re.fullmatch(
            r"(?:(?:xcrun|swift|xcodebuild): )?error: (?:unable to open output file .+|could not create .+|couldn't create cache file .+|failed to write .+|unable to open .*xcrun_db.*|unexpected service error: build aborted due to an internal error: unable to write manifest .+).*(?:Operation not permitted|Permission denied)[\"' .)}]*",
            line,
        ):
            reporter = line.partition(":")[0]
            if reporter != "error":
                tool = reporter
            return f"swift-tool-write-refused: {tool}: {line[:_SWIFT_DIAGNOSTIC_LIMIT]}; select a toolchain that uses the lease-local output and cache paths and rerun the managed probe"
    if action != "build":
        ui_case = _swift_test_reading(step.output).unsupported_ui_case
        if ui_case:
            return f"swift-ui-harness-unavailable: {tool}: {ui_case[:_SWIFT_DIAGNOSTIC_LIMIT]}; select ordinary XCTest cases or use a supported UI test harness"
    return ""


def _run(
    command: str,
    root: Path,
    timeout: float = COMMAND_TIMEOUT_SECONDS,
    window: _MutationWindow | None = None,
    probe: Probe | None = None,
) -> Run:
    """Run one probe command under a bound, reporting failure rather than raising.

    The command is started from an argument list and never through a shell
    (`command_argv`), so a metacharacter in the spec is an argument rather than a
    second statement, and `--root` bounds what the probe can write in fact and
    not only in the docstring.

    It still gets its own session, and the rationale is no longer the shell. The
    direct child is a test runner, and a test runner forks: `unittest` starts
    subprocesses, an `npm` script starts node, a fixture starts whatever it
    measures. Killing only the pid this function holds would leave those alive —
    still able to write to a target the runner has already restored — so
    `_terminate` and `_MutationWindow._stop_command` signal the whole group. The
    fixture that clobbers its target from a surviving grandchild is what measures
    it.

    Each `&&` segment is run in turn under one shared deadline, because the
    bound exists to bound the *window*, not one process inside it, and a chain
    that renewed the bound per segment would be unbounded in the only sense that
    matters. Their outputs are concatenated: `reported_test_count` already sums
    the `Ran N tests` lines of a chained command.
    """
    managed_temp = _MANAGED_TEMP.get()
    if probe is not None and probe.scenario_identity is not None:
        refusal, segments = scenario_command_argv(probe)
    else:
        refusal, segments = command_argv(command, managed=managed_temp is not None)
    if refusal:
        return Run("", refusal)
    started = time.monotonic()
    steps: list[_RunStep] = []

    def finished(output: str, error: str = "") -> Run:
        return Run(output, error, time.monotonic() - started, tuple(steps))

    deadline = time.monotonic() + timeout
    outputs: list[str] = []
    command_temp: Path | None = None
    with contextlib.ExitStack() as cleanup:
        for argv in segments:
            if probe is not None:
                refusal = _runtime_command_refusal(argv, root, probe)
                if refusal:
                    return finished("\n".join(outputs), refusal)
            child_env = None
            managed_environment = None
            if (
                managed_temp is not None
                and _runner_name(argv[0]) in SWIFT_COMMAND_NAMES
            ):
                try:
                    if command_temp is None:
                        command_directory = tempfile.TemporaryDirectory(
                            prefix="swift-probe-", dir=managed_temp
                        )
                        if window is not None:
                            cleanup.callback(
                                setattr, window, "command_temporary_cleanup", None
                            )
                            window.command_temporary_cleanup = command_directory.cleanup
                        command_temp = Path(cleanup.enter_context(command_directory))
                    segment_temp = Path(
                        tempfile.mkdtemp(prefix="step-", dir=command_temp)
                    )
                    argv, managed_environment = _managed_swift_command(
                        argv,
                        root.resolve(),
                        managed_temp,
                        segment_temp,
                        swift_scratch=command_temp / "scratch",
                    )
                    child_env = {
                        **os.environ,
                        **managed_environment,
                        "TMP": os.fspath(segment_temp),
                        "TEMP": os.fspath(segment_temp),
                        # A path is not a valid single-component dirhelper suffix. Swift's
                        # non-platform executables fall back to TMPDIR for Foundation's
                        # atomic build writes when dirhelper cannot supply its own path.
                        "DIRHELPER_USER_DIR_SUFFIX": os.fspath(segment_temp),
                        "xcrun_verbose": "1",
                        "xcrun_nocache": "1",
                    }
                except (RuntimeError, ValueError) as error:
                    return finished(
                        "\n".join(outputs), f"command-refused: {argv[0]}: {error}"
                    )
                except OSError as error:
                    return finished(
                        "\n".join(outputs),
                        f"swift-tool-write-refused: {argv[0]}: {error}; check the lease temp root",
                    )
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return finished(
                    "\n".join(outputs),
                    f"command-timeout: {command!r} did not finish within the "
                    f"{timeout:g}s bound and was killed, so no measurement was taken",
                )
            try:
                process = subprocess.Popen(
                    argv,
                    cwd=str(root),
                    env=child_env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    start_new_session=True,
                )
            except OSError as error:
                return finished(
                    "\n".join(outputs),
                    f"command-unrunnable: {command!r} could not be started ({error})",
                )
            if window is not None:
                window.track(process)
            try:
                stdout, stderr = process.communicate(timeout=remaining)
            except subprocess.TimeoutExpired:
                stdout, stderr = _terminate(process)
                stdout_text = stdout.decode("utf-8", errors="replace")
                stderr_text = stderr.decode("utf-8", errors="replace")
                step_output = f"{stdout_text}\n{stderr_text}"
                outputs.append(step_output)
                retain_streams = (
                    managed_environment is not None
                    or _is_phpunit_argv(argv)
                    or (probe is not None and probe.scenario_identity is not None)
                )
                steps.append(
                    _RunStep(
                        argv,
                        step_output,
                        process.returncode,
                        stdout if retain_streams else None,
                        stderr if retain_streams else None,
                        managed_environment,
                    )
                )
                return finished(
                    "\n".join(outputs),
                    f"command-timeout: {command!r} did not finish within the "
                    f"{timeout:g}s bound and was killed, so no measurement was taken",
                )
            except BaseException:
                if process.returncode is None and (
                    window is None or window._process_group
                ):
                    _terminate(process)
                raise
            finally:
                if window is not None:
                    window.release()
            returncode = process.returncode
            assert returncode is not None
            stdout_text = stdout.decode("utf-8", errors="replace")
            stderr_text = stderr.decode("utf-8", errors="replace")
            step_output = f"{stdout_text}\n{stderr_text}"
            outputs.append(step_output)
            retain_streams = (
                managed_environment is not None
                or _is_phpunit_argv(argv)
                or (probe is not None and probe.scenario_identity is not None)
            )
            steps.append(
                _RunStep(
                    argv,
                    step_output,
                    returncode,
                    stdout if retain_streams else None,
                    stderr if retain_streams else None,
                    managed_environment,
                )
            )
            if managed_environment is not None and returncode >= 0:
                diagnostic = _managed_swift_failure(steps[-1])
                if diagnostic:
                    return finished("\n".join(outputs), diagnostic)
                if returncode and _swift_action(argv) == "build":
                    return finished(
                        "\n".join(outputs),
                        f"command-refused: {argv[0]} build exited {returncode}; inspect the recorded tool output",
                    )
            if returncode < 0:
                return finished(
                    "\n".join(outputs),
                    f"command-signalled: {argv[0]!r} ended from signal "
                    f"{-returncode}; no measurement was taken",
                )
            if (
                probe is not None
                and probe.scenario_identity is not None
                and not stdout
                and not stderr
            ):
                return finished(
                    "\n".join(outputs),
                    f"scenario-output-empty: {argv[0]!r} printed nothing on stdout "
                    "or stderr, so no declared scenario result was collected",
                )
            if _is_phpunit_argv(argv):
                has_ok = bool(PHPUNIT_OK_SUMMARY.search(step_output))
                has_failure_count = any(
                    int(value) > 0
                    for value in PHPUNIT_FAILURE_COUNT.findall(step_output)
                )
                has_failure_entries = bool(PHPUNIT_FAILURE.search(step_output))
                if (returncode != 0 and has_ok) or (
                    returncode == 0 and (has_failure_count or has_failure_entries)
                ):
                    return finished(
                        "\n".join(outputs),
                        "phpunit-status-contradiction: PHPUnit summary and child "
                        f"exit status disagree for {argv[0]!r}",
                    )
            # `&&`, and the only place a segment's exit status is read at all: a
            # chain whose first half failed never ran its second, so the output the
            # caller classifies must not contain the second half's completion line.
            if returncode != 0:
                break
    return finished("\n".join(outputs))


def _terminate(process: subprocess.Popen[bytes]) -> tuple[bytes, bytes]:
    """Kill a command's whole process group and collect whatever it printed."""
    for number in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(process.pid, number)
        except OSError:
            break
        try:
            return process.communicate(timeout=TERMINATION_GRACE_SECONDS)
        except subprocess.TimeoutExpired:
            continue
    try:
        return process.communicate(timeout=TERMINATION_GRACE_SECONDS)
    except subprocess.TimeoutExpired:
        for stream in (process.stdout, process.stderr):
            if stream is not None:
                with contextlib.suppress(OSError):
                    stream.close()
        return b"", b""


def _escaped(
    probe: Probe,
    target: Path,
    snapshot: bytes | None,
    mode: int,
    error: BaseException,
) -> Result:
    """Turn an exception that escaped one probe into that probe's verdict.

    The tree state is measured rather than assumed, because the two cases want
    different endings: an exception raised before anything was written leaves a
    tree the next probe can still be measured against, and one raised out of the
    restore leaves the runner's own bytes on disk. Reporting the first as
    `restore-failed` would abandon a run for nothing; reporting the second as
    anything else is the defect being fixed.
    """
    detail = f"{type(error).__name__}: {error}"
    if snapshot is None:
        return Result(
            probe.probe_id,
            "refused",
            (
                f"probe-raised: {detail}; this landed before {target} was "
                "snapshotted, so no mutation was ever written",
            ),
        )
    if matches_snapshot(target, snapshot, mode):
        return Result(
            probe.probe_id,
            "refused",
            (
                f"probe-raised: {detail}; {target} is byte-identical to the state "
                "the runner found, so the measurement was lost and the tree was not",
            ),
        )
    return _left_mutated(
        probe, target, f"a probe raised past its own restore ({detail})"
    )


def _abandoned(mutated_by: Probe, target: Path, remaining: list[Probe]) -> list[Result]:
    """One verdict per probe that must not run against a tree the runner changed."""
    return [
        Result(
            probe.probe_id,
            "abandoned",
            (
                f"run-abandoned: {mutated_by.probe_id} left the working tree mutated "
                f"at {target}, so this probe was not measured — a reddened set taken "
                "against a tree the runner changed measures the runner, not the fix",
            ),
        )
        for probe in remaining
    ]


def _run_probe(
    probe: Probe,
    root: Path,
    validate_only: bool,
    timeout: float,
    carried: _CarriedBaseline | None = None,
) -> Result:
    """Validate and measure one probe, converting every ending into a verdict.

    The wrapper is per probe rather than per run because the results already
    measured are the evidence the round paid for: an exception crossing
    `execute` discarded all of them before `report` could print a single row.
    """
    target = root / probe.target_path
    snapshot: bytes | None = None
    mode = 0
    try:
        reasons = validate(probe, root)
        if reasons:
            return Result(probe.probe_id, "refused", tuple(reasons))
        if validate_only:
            return Result(probe.probe_id, "valid")
        # Independent of the snapshot `measure` takes for itself: this one is
        # what makes "the tree was left mutated" a measurement rather than a
        # guess when `measure` ends by raising instead of by returning.
        snapshot = target.read_bytes()
        mode = stat.S_IMODE(target.stat().st_mode)
        return measure(probe, root, timeout, carried)
    except Exception as error:
        return _escaped(probe, target, snapshot, mode, error)


def _group_discriminates(group: EvidenceGroup, result: Result) -> bool:
    observed = set(result.reddened)
    return all(set(member.predicted).issubset(observed) for member in group.members)


def _grouped_skipped(
    failed_group: EvidenceGroup, remaining: list[Probe]
) -> list[Result]:
    """Record every action barred by grouped fail-stop; execute no fallback."""
    return [
        Result(
            probe.probe_id,
            "skipped",
            (
                f"grouped-run-skipped: {failed_group.group_id} did not produce "
                "accepted mutation evidence, so this action was not executed; "
                "run a singleton plan separately — no automatic fallback "
                "was executed in this run",
            ),
        )
        for probe in remaining
    ]


def execute_with_evidence(
    spec: Spec,
    root: Path,
    validate_only: bool = False,
    timeout: float = COMMAND_TIMEOUT_SECONDS,
) -> BatchEvidence:
    """Execute serially and retain the ephemeral plan, counters, and timings."""
    started = time.monotonic()
    results: list[Result] = []
    if spec.plan_errors or (spec.grouping_requested and spec.evidence_plan is None):
        results.extend(
            Result(
                probe.probe_id,
                "refused",
                (
                    "grouped-plan-refused: evidence_plan validation failed before "
                    "execution, so nothing was measured; correct the plan or "
                    "remove it — no automatic fallback was executed",
                ),
            )
            for probe in spec.probes
        )
        return BatchEvidence(spec, tuple(results), started, time.monotonic())

    grouped = spec.evidence_plan is not None
    carried: _CarriedBaseline | None = None
    for index, probe in enumerate(spec.probes):
        result = _run_probe(probe, root, validate_only, timeout, carried)
        if grouped and not validate_only:
            plan = spec.evidence_plan
            assert plan is not None
            group = plan.groups[index]
            if result.verdict == "match" and not _group_discriminates(group, result):
                result = replace(
                    result,
                    verdict="mismatch",
                    reasons=(
                        *result.reasons,
                        "group-discrimination-mismatch: the observed red set did not "
                        "discriminate every mapped assertion",
                    ),
                )
        results.append(result)
        if grouped and not validate_only and result.verdict != "match":
            plan = spec.evidence_plan
            assert plan is not None
            failed_group = plan.groups[index]
            results[-1] = replace(
                result,
                reasons=(
                    *result.reasons,
                    "grouped-fail-stop: remaining actions were skipped; execute a "
                    "singleton plan only in a separate run — no automatic "
                    "fallback was executed",
                ),
            )
            results.extend(_grouped_skipped(failed_group, spec.probes[index + 1 :]))
            break
        if result.verdict == "restore-failed":
            results.extend(
                _abandoned(probe, root / probe.target_path, spec.probes[index + 1 :])
            )
            break
        carried = _carry_forward(probe, result)
    return BatchEvidence(spec, tuple(results), started, time.monotonic())


def execute(
    spec: Spec,
    root: Path,
    validate_only: bool = False,
    timeout: float = COMMAND_TIMEOUT_SECONDS,
) -> list[Result]:
    """Compatibility API returning rows while grouped specs use fail-stop.

    Legacy specs still execute every Probe as one singleton group and retain
    their historical restore-failure behavior. Only the explicit top-level
    ``evidence_plan`` activates grouped fail-stop.
    """
    return list(execute_with_evidence(spec, root, validate_only, timeout).results)


def _legacy_planned_groups(probes: list[Probe]) -> list[EvidenceGroup]:
    """Build the singleton pre-run action plan before any command executes."""
    previous_probe: Probe | None = None
    command_group_number = 0
    command_group_id = ""
    groups: list[EvidenceGroup] = []
    for probe in probes:
        baseline_source = (
            "inherited"
            if previous_probe is not None
            and probe.scenario_count is None
            and baseline_inheritance_allowed(
                probe.command,
                probe.target_path,
                probe.scenario_identity,
                previous_probe.command,
                previous_probe.target_path,
                previous_probe.scenario_identity,
            )
            else "measured"
        )
        if baseline_source == "measured":
            command_group_number += 1
            command_group_id = f"C{command_group_number}"
        baseline_actions = baseline_source == "measured"
        groups.append(
            EvidenceGroup(
                group_id=probe.probe_id,
                probe_id=probe.probe_id,
                members=(EvidenceMember(probe.probe_id, probe.predicted),),
                command_group_id=command_group_id,
                planned_baseline_source=baseline_source,
                planned_mutation_actions=1,
                planned_total_actions=1 + baseline_actions,
            )
        )
        previous_probe = probe
    return groups


def _result_payload(result: Result) -> dict[str, Any]:
    def stream_payload(data: bytes) -> dict[str, Any]:
        details: dict[str, Any] = {
            "byte_count": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        if len(data) <= 65_536:
            details["text"] = data.decode("utf-8", errors="replace")
        else:
            details["first_32768"] = data[:32_768].decode("utf-8", errors="replace")
            details["last_32768"] = data[-32_768:].decode("utf-8", errors="replace")
        return details

    def command_steps_payload(steps: tuple[_RunStep, ...]) -> list[dict[str, Any]]:
        payload: list[dict[str, Any]] = []
        for step in steps:
            stdout, stderr = step.stdout_bytes, step.stderr_bytes
            if stdout is None or stderr is None:
                continue
            payload.append(
                {
                    "argv": list(step.argv),
                    "exit_status": step.returncode,
                    "stdout": stream_payload(stdout),
                    "stderr": stream_payload(stderr),
                    **(
                        {"managed_environment": dict(step.managed_environment)}
                        if step.managed_environment is not None
                        else {}
                    ),
                }
            )
        return payload

    def scenario_payload(
        value: tuple[int, int, tuple[str, ...]] | None,
    ) -> dict[str, Any] | None:
        if value is None:
            return None
        status, count, reddened = value
        return {
            "status": status,
            "declared_scope_count": count,
            "reddened": list(reddened),
        }

    return {
        "probe_id": result.probe_id,
        "verdict": result.verdict,
        "reasons": list(result.reasons),
        "predicted_observed": list(result.reddened),
        "reddened": list(result.reddened),
        "healed": list(result.healed),
        "baseline": list(result.baseline),
        "ran": result.ran,
        "baseline_ran": result.baseline_ran,
        "scenario_result": scenario_payload(result.scenario_result),
        "baseline_scenario_result": scenario_payload(result.baseline_scenario_result),
        "baseline_steps": command_steps_payload(result.baseline_steps),
        "mutation_steps": command_steps_payload(result.mutation_steps),
        "baseline_source": result.baseline_source,
        "restore_verified": result.restore_verified,
        "caveat": result.caveat,
        "actions": {
            "baseline": result.baseline_actions,
            "mutation": result.mutation_actions,
            "total": result.baseline_actions + result.mutation_actions,
        },
        "duration": {
            "clock": "time.monotonic",
            "baseline_seconds": result.baseline_duration_seconds,
            "mutation_seconds": result.mutation_duration_seconds,
            "total_seconds": (
                result.baseline_duration_seconds + result.mutation_duration_seconds
            ),
        },
    }


def _batch_evidence_payload(batch: BatchEvidence) -> dict[str, Any]:
    spec = batch.spec
    results = batch.results
    result_by_probe = {result.probe_id: result for result in results}
    plan = spec.evidence_plan
    grouping_requested = spec.grouping_requested
    grouped_plan_valid = plan is not None
    if grouped_plan_valid:
        assert plan is not None
        selected: list[str] = list(plan.selected_assertions)
        raw_count: int | None = plan.raw_assertion_count
        sample_size = plan.sample_size
        formula = "S=ceil(sqrt(A)) (integer arithmetic)"
        planned_groups = list(plan.groups)
        pilot_ids = set(plan.pilot_group_ids)
        planned_total_actions = plan.planned_total_actions
    elif grouping_requested:
        selected = []
        raw_count = None
        sample_size = 0
        formula = "S=ceil(sqrt(A)) unavailable: invalid evidence_plan"
        planned_groups = []
        pilot_ids = set()
        planned_total_actions = 0
    else:
        selected = [probe.probe_id for probe in spec.probes]
        raw_count = None
        sample_size = len(spec.probes)
        formula = "singleton (no evidence plan; raw A unavailable)"
        planned_groups = _legacy_planned_groups(spec.probes)
        pilot_ids = set()
        planned_total_actions = sum(
            group.planned_total_actions for group in planned_groups
        )

    probe_by_id = {probe.probe_id: probe for probe in spec.probes}
    group_rows: list[dict[str, Any]] = []
    failed_group_id: str | None = None
    for group in planned_groups:
        probe = probe_by_id[group.probe_id]
        result = result_by_probe.get(group.probe_id)
        observed = set(result.reddened) if result is not None else set()
        member_rows = [
            {
                "assertion_id": member.assertion_id,
                "predicted_reddened_tests": list(member.predicted),
                "observed_discrimination": set(member.predicted).issubset(observed),
            }
            for member in group.members
        ]
        predicted_union = sorted(
            {name for member in group.members for name in member.predicted}
        )
        if (
            grouping_requested
            and result is not None
            and result.verdict not in {"match", "valid", "skipped"}
            and failed_group_id is None
        ):
            failed_group_id = group.group_id
        group_rows.append(
            {
                "group_id": group.group_id,
                "probe_id": group.probe_id,
                "pilot": group.group_id in pilot_ids,
                "pilot_compile_safety": group.pilot_compile_safety,
                "members": member_rows,
                "target_path": probe.target_path,
                "command": probe.command,
                "scenario_identity": probe.scenario_identity,
                "command_group_id": group.command_group_id,
                "planned_actions": {
                    "baseline_source": group.planned_baseline_source,
                    "baseline": int(group.planned_baseline_source == "measured"),
                    "mutation": group.planned_mutation_actions,
                    "total": group.planned_total_actions,
                },
                "predicted_reddened_tests": list(probe.predicted),
                "direct_member_prediction_union": predicted_union,
                "observed_reddened_tests": list(result.reddened) if result else [],
                "verdict": result.verdict if result else "unreported",
                "baseline_source": result.baseline_source if result else "",
                "restore_verified": result.restore_verified if result else False,
                "actions": (
                    {
                        "baseline": result.baseline_actions,
                        "mutation": result.mutation_actions,
                        "total": result.baseline_actions + result.mutation_actions,
                    }
                    if result
                    else {"baseline": 0, "mutation": 0, "total": 0}
                ),
            }
        )

    started_results = [result for result in results if result.verdict != "skipped"]
    skipped_results = [result for result in results if result.verdict == "skipped"]
    valid_groups = sum(result.verdict == "match" for result in results)
    failed_pilots = sum(
        result_by_probe[group.probe_id].verdict not in {"match", "valid", "skipped"}
        for group in planned_groups
        if group.group_id in pilot_ids and group.probe_id in result_by_probe
    )
    baseline_actions = sum(result.baseline_actions for result in results)
    mutation_actions = sum(result.mutation_actions for result in results)
    baselines_measured = sum(result.baseline_source == "measured" for result in results)
    baselines_inherited = sum(
        result.baseline_source == "inherited" for result in results
    )
    planned_c = sum(
        group.planned_baseline_source == "measured" for group in planned_groups
    )
    planned_inherited = sum(
        group.planned_baseline_source == "inherited" for group in planned_groups
    )
    planned_mutations = sum(group.planned_mutation_actions for group in planned_groups)
    fail_stop = grouping_requested and (
        bool(spec.errors) or failed_group_id is not None or bool(skipped_results)
    )
    return {
        "schema_version": 1,
        "mode": "grouped" if grouping_requested else "singleton",
        "errors": list(spec.errors),
        "plan_errors": list(spec.plan_errors),
        "selection": spec.selection,
        "plan": {
            # A plan that failed static validation is not valid just because
            # no grouped run was attempted: `plan_errors` above is exactly why
            # nothing ran, and reporting `valid: true` beside it would let a
            # reader take the refusal for an ordinary singleton batch.
            "valid": grouped_plan_valid if grouping_requested else not spec.plan_errors,
            "grouping_requested": grouping_requested,
            "raw_assertion_count": raw_count,
            "sample_formula": formula,
            "sample_size": sample_size,
            "selected_assertions": selected,
            "G": len(planned_groups),
            "C": planned_c,
            "pilot_group_ids": list(plan.pilot_group_ids) if plan else [],
        },
        "pre_run_action_plan": {
            "basis": "declared-and-validated-before-execution",
            "groups": [
                {
                    "group_id": group.group_id,
                    "probe_id": group.probe_id,
                    "command_group_id": group.command_group_id,
                    "planned_baseline_source": group.planned_baseline_source,
                    "planned_baseline_actions": int(
                        group.planned_baseline_source == "measured"
                    ),
                    "planned_mutation_actions": group.planned_mutation_actions,
                    "planned_total_actions": group.planned_total_actions,
                }
                for group in planned_groups
            ],
            "planned_measured_baselines": planned_c,
            "planned_inherited_baselines": planned_inherited,
            "planned_baseline_actions": planned_c,
            "planned_mutation_actions": planned_mutations,
            "planned_total_actions": planned_total_actions,
        },
        "economics": {
            "A": raw_count,
            "formula": formula,
            "S": sample_size,
            "G": valid_groups,
            "G_planned": len(planned_groups),
            "C": planned_c,
            "F": failed_pilots,
            "planned_grouped_actions_C_plus_G": planned_total_actions,
            "full_singleton_actions_2S": 2 * sample_size,
            "observed_command_actions": baseline_actions + mutation_actions,
        },
        "counters": {
            "groups_planned": len(planned_groups),
            "groups_started": len(started_results),
            "groups_matched": valid_groups,
            "groups_skipped": len(skipped_results),
            "baselines_measured": baselines_measured,
            "baselines_inherited": baselines_inherited,
            "baseline_actions": baseline_actions,
            "mutation_actions": mutation_actions,
            "command_actions": baseline_actions + mutation_actions,
            "restorations_verified": sum(result.restore_verified for result in results),
        },
        "groups": group_rows,
        "results": [_result_payload(result) for result in results],
        "fail_stop": {
            "triggered": fail_stop,
            "failed_group_id": failed_group_id,
            "remaining_skipped": len(skipped_results),
            "recommendation": "singleton" if fail_stop else None,
            "automatic_fallback_executed": False,
        },
        "duration": {
            "clock": "time.monotonic",
            "started_seconds": batch.started_monotonic_seconds,
            "ended_seconds": batch.ended_monotonic_seconds,
            "total_seconds": (
                batch.ended_monotonic_seconds - batch.started_monotonic_seconds
            ),
            "baseline_seconds": sum(
                result.baseline_duration_seconds for result in results
            ),
            "mutation_seconds": sum(
                result.mutation_duration_seconds for result in results
            ),
        },
        "success": batch.ok,
    }


def report(results: list[Result], spec: Spec) -> None:
    for error in spec.errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if not spec.probes:
        print("no probes specified; nothing to measure")
        return
    print("| Probe | Verdict | Reddened (set difference) | Detail |")
    print("|---|---|---|---|")
    group_by_probe = (
        {group.probe_id: group for group in spec.evidence_plan.groups}
        if spec.evidence_plan is not None
        else {}
    )
    for result in results:
        reddened = ", ".join(result.reddened) or "—"
        # Both counts print whenever both are known — including alongside a
        # refusal reason — so a mutation that shrank the collected set (`LCR-12`)
        # shows the drop in the evidence table instead of only in prose.
        parts = list(result.reasons)
        # The caveat rides in the detail column, never beside the `—` the report
        # contract requires of a green control's `Reddened` cell (`IV-04`).
        if result.caveat:
            parts.append(result.caveat)
        if result.ran:
            parts.append(
                f"ran={result.ran}/{result.baseline_ran}"
                if result.baseline_ran
                else f"ran={result.ran}"
            )
        # Visible provenance for a reused baseline (`OP-01`): a reader must be
        # able to tell a measured baseline from a carried one from the table
        # alone, never only from re-reading `measure`'s source.
        if result.baseline_source:
            parts.append(f"baseline {result.baseline_source}")
        if result.healed:
            parts.append(f"healed {', '.join(result.healed)}")
        group = group_by_probe.get(result.probe_id)
        if group is not None:
            parts.extend(
                (
                    f"group={group.group_id}",
                    f"actions={result.baseline_actions + result.mutation_actions}",
                    "duration="
                    f"{result.baseline_duration_seconds + result.mutation_duration_seconds:.6f}s",
                    "restore="
                    f"{'verified' if result.restore_verified else 'unverified'}",
                )
            )
        detail = "; ".join(parts) or "—"
        probe_cell = (
            f"{result.probe_id}/{group.group_id}"
            if group is not None
            else result.probe_id
        )
        print(f"| `{probe_cell}` | {result.verdict} | {reddened} | {detail} |")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run revert probes against a spec.")
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--managed-handoff", action="store_true", help=argparse.SUPPRESS
    )
    parser.add_argument(
        "--json", action="store_true", help="emit one stdout-only JSON evidence object"
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="refuse a stale, inert or malformed payload without running anything",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=COMMAND_TIMEOUT_SECONDS,
        help=(
            "seconds one probe command may run before it is killed and the probe "
            f"refused (default {COMMAND_TIMEOUT_SECONDS:g}); raise it for a slower "
            "suite rather than removing the bound, which is what keeps a wedged "
            "command from holding a mutated target"
        ),
    )
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        message = f"--root {root} is not an existing directory"
        if args.json:
            print(
                json.dumps({"schema_version": 1, "errors": [message], "success": False})
            )
        else:
            print(f"ERROR: {message}", file=sys.stderr)
        return 1
    if args.timeout <= 0:
        message = (
            f"--timeout {args.timeout:g} must be a positive number of seconds; "
            "the bound is what bounds the mutation window"
        )
        if args.json:
            print(
                json.dumps({"schema_version": 1, "errors": [message], "success": False})
            )
        else:
            print(f"ERROR: {message}", file=sys.stderr)
        return 1
    managed_temp = None
    if args.managed_handoff:
        try:
            managed_temp = _read_managed_handoff(root)
        except (AttributeError, KeyError, OSError, TypeError, ValueError) as error:
            message = f"command-refused: managed Swift confinement unavailable: {error}"
            if args.json:
                print(
                    json.dumps(
                        {"schema_version": 1, "errors": [message], "success": False}
                    )
                )
            else:
                print(message, file=sys.stderr)
            return 1
    token = _MANAGED_TEMP.set(managed_temp)
    try:
        spec = load_spec(args.spec)
        batch = execute_with_evidence(spec, root, args.validate_only, args.timeout)
    finally:
        _MANAGED_TEMP.reset(token)
    if args.json:
        print(json.dumps(batch.as_dict(), sort_keys=True, separators=(",", ":")))
    else:
        report(list(batch.results), spec)
    return 0 if batch.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
